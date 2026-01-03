/**
 * Next.js middleware for route protection and authentication flow.
 *
 * Reference: spec.md Section 3.3 (Data Isolation), ADR-003 (HTTP-Only Cookies)
 * Task: T029 (Phase 3: Scenario A - Authentication Frontend)
 */

import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

/**
 * Protected routes that require authentication.
 */
const protectedRoutes = ["/dashboard"];

/**
 * Public routes that should redirect to home if authenticated.
 */
const authRoutes = ["/login", "/register"];

/**
 * Middleware function to protect routes based on authentication status.
 *
 * Logic:
 * 1. Check if user has access_token cookie (HTTP-Only cookie from backend)
 * 2. If accessing protected route without token → redirect to /login
 * 3. If accessing auth route with token → redirect to /
 * 4. Otherwise, allow access
 *
 * Reference: ADR-003 (HTTP-Only Cookie authentication)
 */
export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl;

  // Get access token from cookie
  const accessToken = request.cookies.get("access_token");
  const isAuthenticated = !!accessToken;

  // Check if current route is protected
  const isProtectedRoute = protectedRoutes.some((route) =>
    pathname.startsWith(route)
  );

  // Check if current route is an auth route
  const isAuthRoute = authRoutes.some((route) => pathname.startsWith(route));

  // Redirect unauthenticated users from protected routes to login
  if (isProtectedRoute && !isAuthenticated) {
    const loginUrl = new URL("/login", request.url);
    loginUrl.searchParams.set("redirect", pathname); // Preserve intended destination
    return NextResponse.redirect(loginUrl);
  }

  // Redirect authenticated users from auth routes to home
  if (isAuthRoute && isAuthenticated) {
    // Check for redirect parameter (e.g., /login?redirect=/tasks)
    const redirectParam = request.nextUrl.searchParams.get("redirect");
    const redirectUrl = new URL(redirectParam || "/", request.url);
    return NextResponse.redirect(redirectUrl);
  }

  // Allow access
  return NextResponse.next();
}

/**
 * Middleware configuration.
 *
 * Matcher specifies which routes should run through middleware.
 * Excludes static files, API routes, and Next.js internals.
 */
export const config = {
  matcher: [
    /*
     * Match all request paths except for:
     * - _next/static (static files)
     * - _next/image (image optimization)
     * - favicon.ico (favicon)
     * - public files (images, etc.)
     */
    "/((?!_next/static|_next/image|favicon.ico|.*\\.png$|.*\\.jpg$|.*\\.svg$).*)",
  ],
};
