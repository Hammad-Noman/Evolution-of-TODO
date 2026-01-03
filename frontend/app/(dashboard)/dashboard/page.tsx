/**
 * Dashboard page with task management.
 *
 * Reference: spec.md Section 2 (Scenario D), Section 5.2 (Dashboard Page)
 * Task: T052 (Phase 5: Scenario D - Web-Based Task CRUD)
 */

"use client";

import { useTasks } from "@/hooks/use-tasks";
import { TaskCard } from "@/components/task-card";
import { TaskForm } from "@/components/task-form";
import { Skeleton } from "@/components/ui/skeleton";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { CheckCircle2, AlertCircle } from "lucide-react";
import type { TaskCreate } from "@/lib/types/task";

export default function DashboardPage() {
  const {
    tasks,
    totalTasks,
    isLoading,
    error,
    createTask,
    updateTask,
    deleteTask,
  } = useTasks();

  const handleCreateTask = async (data: TaskCreate) => {
    await createTask(data);
  };

  const handleToggleComplete = async (taskId: string, isComplete: boolean) => {
    await updateTask({ taskId, data: { is_complete: isComplete } });
  };

  const handleDeleteTask = async (taskId: string) => {
    await deleteTask(taskId);
  };

  // Calculate stats
  const completedTasks = tasks.filter((t) => t.is_complete).length;
  const pendingTasks = tasks.filter((t) => !t.is_complete).length;

  return (
    <div className="space-y-8">
      {/* Page Header */}
      <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
        <div>
          <h1 className="text-3xl font-bold tracking-tight">My Tasks</h1>
          <p className="text-muted-foreground">
            Manage your tasks and stay organized
          </p>
        </div>

        {/* Task Stats */}
        {!isLoading && (
          <div className="flex gap-4 text-sm">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="h-4 w-4 text-green-500" />
              <span className="font-medium">{completedTasks} Completed</span>
            </div>
            <div className="flex items-center gap-2">
              <AlertCircle className="h-4 w-4 text-yellow-500" />
              <span className="font-medium">{pendingTasks} Pending</span>
            </div>
            <div className="text-muted-foreground">
              Total: {totalTasks}
            </div>
          </div>
        )}
      </div>

      {/* Error Alert */}
      {error && (
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertDescription>
            Failed to load tasks. Please try refreshing the page.
          </AlertDescription>
        </Alert>
      )}

      {/* Main Content Grid */}
      <div className="grid gap-6 lg:grid-cols-[400px_1fr]">
        {/* Left Column: Task Creation Form */}
        <div className="lg:sticky lg:top-20 lg:self-start">
          <TaskForm onSubmit={handleCreateTask} />
        </div>

        {/* Right Column: Task List */}
        <div className="space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-xl font-semibold">Your Tasks</h2>
          </div>

          {/* Loading State */}
          {isLoading && (
            <div className="space-y-4">
              {[1, 2, 3].map((i) => (
                <div key={i} className="space-y-3 rounded-lg border p-4">
                  <Skeleton className="h-5 w-3/4" />
                  <Skeleton className="h-4 w-1/2" />
                </div>
              ))}
            </div>
          )}

          {/* Empty State */}
          {!isLoading && tasks.length === 0 && (
            <div className="flex flex-col items-center justify-center rounded-lg border border-dashed p-8 md:p-12 text-center">
              <div className="mx-auto flex h-10 w-10 md:h-12 md:w-12 items-center justify-center rounded-full bg-primary/10">
                <CheckCircle2 className="h-5 w-5 md:h-6 md:w-6 text-primary" />
              </div>
              <h3 className="mt-4 text-base md:text-lg font-semibold">No tasks yet</h3>
              <p className="mt-2 text-sm text-muted-foreground">
                Create your first task to get started
              </p>
            </div>
          )}

          {/* Task List */}
          {!isLoading && tasks.length > 0 && (
            <div className="space-y-4">
              {/* Pending Tasks */}
              {pendingTasks > 0 && (
                <div className="space-y-3">
                  <h3 className="text-sm font-medium text-muted-foreground">
                    Pending ({pendingTasks})
                  </h3>
                  {tasks
                    .filter((task) => !task.is_complete)
                    .map((task) => (
                      <TaskCard
                        key={task.id}
                        task={task}
                        onToggleComplete={handleToggleComplete}
                        onDelete={handleDeleteTask}
                      />
                    ))}
                </div>
              )}

              {/* Completed Tasks */}
              {completedTasks > 0 && (
                <div className="space-y-3">
                  <h3 className="text-sm font-medium text-muted-foreground">
                    Completed ({completedTasks})
                  </h3>
                  {tasks
                    .filter((task) => task.is_complete)
                    .map((task) => (
                      <TaskCard
                        key={task.id}
                        task={task}
                        onToggleComplete={handleToggleComplete}
                        onDelete={handleDeleteTask}
                      />
                    ))}
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
