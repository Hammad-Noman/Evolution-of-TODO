/**
 * Tasks hook using TanStack Query for state management.
 *
 * Reference: plan.md (R005 - TanStack Query)
 * Task: T039 (Phase 4: Scenario B & C - Task CRUD)
 */

"use client";

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { taskApi } from "@/lib/api-client";
import type { Task, TaskCreate, TaskUpdate } from "@/lib/types/task";

/**
 * Tasks hook for managing task state and CRUD operations.
 *
 * @returns Task state and CRUD methods
 *
 * Usage:
 * ```tsx
 * const { tasks, createTask, updateTask, deleteTask, isLoading } = useTasks();
 *
 * // Create task
 * await createTask({ title: "New task", priority: 2 });
 *
 * // Update task
 * await updateTask({ taskId: "uuid", data: { is_complete: true } });
 *
 * // Delete task
 * await deleteTask("uuid");
 * ```
 */
export function useTasks() {
  const queryClient = useQueryClient();

  /**
   * Query: Get all tasks for the authenticated user.
   *
   * Auto-refetches when mutations complete.
   */
  const {
    data: taskListResponse,
    isLoading,
    error,
  } = useQuery({
    queryKey: ["tasks"],
    queryFn: taskApi.getAllTasks,
    staleTime: 30 * 1000, // 30 seconds
  });

  /**
   * Mutation: Create new task.
   *
   * Optimistically updates cache and refetches on success.
   */
  const createTaskMutation = useMutation({
    mutationFn: taskApi.createTask,
    onMutate: async () => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ["tasks"] });

      // Snapshot previous value
      const previousTasks = queryClient.getQueryData(["tasks"]) as { tasks: Task[] } | undefined;

      return { previousTasks };
    },
    onError: (error, variables, context) => {
      // Rollback on error
      if (context?.previousTasks) {
        queryClient.setQueryData(["tasks"], context.previousTasks);
      }
    },
    onSuccess: () => {
      // Invalidate tasks query to refetch
      queryClient.invalidateQueries({ queryKey: ["tasks"] });
    },
  });

  /**
   * Mutation: Update existing task.
   *
   * Optimistically updates cache and refetches on success.
   */
  const updateTaskMutation = useMutation({
    mutationFn: ({ taskId, data }: { taskId: string; data: TaskUpdate }) =>
      taskApi.updateTask(taskId, data),
    onMutate: async ({ taskId, data }) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ["tasks"] });

      // Snapshot previous value
      const previousTasks = queryClient.getQueryData(["tasks"]) as { tasks: Task[] } | undefined;

      // Optimistically update
      if (previousTasks?.tasks) {
        queryClient.setQueryData(["tasks"], {
          ...previousTasks,
          tasks: previousTasks.tasks.map((task) =>
            task.id === taskId ? { ...task, ...data } : task
          ),
        });
      }

      return { previousTasks };
    },
    onError: (error, variables, context) => {
      // Rollback on error
      if (context?.previousTasks) {
        queryClient.setQueryData(["tasks"], context.previousTasks);
      }
    },
    onSuccess: () => {
      // Refetch to ensure consistency
      queryClient.invalidateQueries({ queryKey: ["tasks"] });
    },
  });

  /**
   * Mutation: Delete task.
   *
   * Optimistically removes from cache and refetches on success.
   */
  const deleteTaskMutation = useMutation({
    mutationFn: taskApi.deleteTask,
    onMutate: async (taskId: string) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ["tasks"] });

      // Snapshot previous value
      const previousTasks = queryClient.getQueryData(["tasks"]) as { tasks: Task[] } | undefined;

      // Optimistically remove task
      if (previousTasks?.tasks) {
        queryClient.setQueryData(["tasks"], {
          ...previousTasks,
          tasks: previousTasks.tasks.filter((task) => task.id !== taskId),
        });
      }

      return { previousTasks };
    },
    onError: (error, variables, context) => {
      // Rollback on error
      if (context?.previousTasks) {
        queryClient.setQueryData(["tasks"], context.previousTasks);
      }
    },
    onSuccess: () => {
      // Refetch to ensure consistency
      queryClient.invalidateQueries({ queryKey: ["tasks"] });
    },
  });

  return {
    // Task data
    tasks: taskListResponse?.tasks ?? [],
    totalTasks: taskListResponse?.total ?? 0,
    isLoading,
    error,

    // CRUD methods
    createTask: createTaskMutation.mutateAsync,
    updateTask: updateTaskMutation.mutateAsync,
    deleteTask: deleteTaskMutation.mutateAsync,

    // Mutation states
    isCreating: createTaskMutation.isPending,
    isUpdating: updateTaskMutation.isPending,
    isDeleting: deleteTaskMutation.isPending,

    // Mutation errors
    createError: createTaskMutation.error,
    updateError: updateTaskMutation.error,
    deleteError: deleteTaskMutation.error,
  };
}
