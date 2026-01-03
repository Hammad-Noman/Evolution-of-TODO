/**
 * Authentication hook using TanStack Query for state management.
 *
 * Reference: plan.md (R005 - TanStack Query), ADR-003 (HTTP-Only Cookies)
 * Task: T025 (Phase 3: Scenario A - Authentication Frontend)
 */

"use client";

import { useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { authApi, ApiError } from "@/lib/api-client";
import type {
  User,
  LoginCredentials,
  RegisterCredentials,
} from "@/lib/types/auth";

/**
 * Authentication hook for managing user authentication state.
 *
 * @returns Authentication state and methods
 *
 * Usage:
 * ```tsx
 * const { user, login, register, logout, isLoading, error } = useAuth();
 *
 * // Login
 * await login({ email: "user@example.com", password: "password123" });
 *
 * // Check if authenticated
 * if (user) {
 *   console.log("Logged in as:", user.email);
 * }
 * ```
 */
export function useAuth() {
  const router = useRouter();
  const queryClient = useQueryClient();

  /**
   * Query: Get current authenticated user.
   *
   * This query fetches the current user profile from the backend.
   * It will fail with 401 if not authenticated (no valid cookie).
   */
  const {
    data: user,
    isLoading,
    error,
  } = useQuery<User, ApiError>({
    queryKey: ["auth", "user"],
    queryFn: authApi.getCurrentUser,
    retry: false, // Don't retry on 401 (unauthenticated)
    staleTime: 5 * 60 * 1000, // 5 minutes
  });

  /**
   * Mutation: Register new user.
   *
   * Creates a new user account. Does NOT automatically log in.
   * User must login separately after registration.
   */
  const registerMutation = useMutation({
    mutationFn: authApi.register,
    onSuccess: () => {
      // Navigate to login page after successful registration
      router.push("/login");
    },
  });

  /**
   * Mutation: Login user.
   *
   * Authenticates user and sets HTTP-Only cookie.
   * Invalidates user query to fetch fresh user data.
   */
  const loginMutation = useMutation({
    mutationFn: authApi.login,
    onSuccess: () => {
      // Invalidate user query to fetch authenticated user data
      queryClient.invalidateQueries({ queryKey: ["auth", "user"] });

      // Navigate to dashboard
      router.push("/dashboard");
    },
  });

  /**
   * Mutation: Logout user.
   *
   * Clears HTTP-Only cookie and removes user data from cache.
   */
  const logoutMutation = useMutation({
    mutationFn: authApi.logout,
    onSuccess: () => {
      // Clear all auth-related queries
      queryClient.setQueryData(["auth", "user"], null);
      queryClient.invalidateQueries({ queryKey: ["auth"] });

      // Navigate to login page
      router.push("/login");
    },
  });

  return {
    // User state
    user: user ?? null,
    isLoading,
    isAuthenticated: !!user,
    error: error instanceof ApiError ? error.detail : null,

    // Auth methods
    login: loginMutation.mutateAsync,
    register: registerMutation.mutateAsync,
    logout: logoutMutation.mutateAsync,

    // Mutation states
    isLoginLoading: loginMutation.isPending,
    isRegisterLoading: registerMutation.isPending,
    isLogoutLoading: logoutMutation.isPending,

    loginError: loginMutation.error instanceof ApiError ? loginMutation.error.detail : null,
    registerError: registerMutation.error instanceof ApiError ? registerMutation.error.detail : null,
    logoutError: logoutMutation.error instanceof ApiError ? logoutMutation.error.detail : null,
  };
}
