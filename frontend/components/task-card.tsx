/**
 * TaskCard component for displaying individual tasks.
 *
 * Reference: spec.md Section 5.2 (Task List UI)
 * Task: T040 (Phase 4: Scenario D - Web CRUD UI)
 */

"use client";

import { useState } from "react";
import { format } from "date-fns";
import { Trash2, Check, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Checkbox } from "@/components/ui/checkbox";
import type { Task } from "@/lib/types/task";
import { toast } from "sonner";

interface TaskCardProps {
  task: Task;
  onToggleComplete: (taskId: string, isComplete: boolean) => Promise<void>;
  onDelete: (taskId: string) => Promise<void>;
}

/**
 * Priority badge colors based on priority level.
 */
const priorityColors = {
  1: "bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400",
  2: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/20 dark:text-yellow-400",
  3: "bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400",
} as const;

const priorityLabels = {
  1: "High",
  2: "Medium",
  3: "Low",
} as const;

export function TaskCard({ task, onToggleComplete, onDelete }: TaskCardProps) {
  const [isToggling, setIsToggling] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);

  const handleToggleComplete = async () => {
    try {
      setIsToggling(true);
      await onToggleComplete(task.id, !task.is_complete);
      toast.success(
        task.is_complete ? "Task marked incomplete" : "Task completed!"
      );
    } catch (error) {
      toast.error("Failed to update task");
    } finally {
      setIsToggling(false);
    }
  };

  const handleDelete = async () => {
    try {
      setIsDeleting(true);
      await onDelete(task.id);
      toast.success("Task deleted");
    } catch (error) {
      toast.error("Failed to delete task");
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <Card
      className={`transition-opacity ${isDeleting ? "opacity-50" : ""} ${
        task.is_complete ? "bg-slate-50 dark:bg-slate-900/50" : ""
      }`}
    >
      <CardContent className="p-4">
        <div className="flex items-start gap-3">
          {/* Checkbox */}
          <Checkbox
            checked={task.is_complete}
            onCheckedChange={handleToggleComplete}
            disabled={isToggling || isDeleting}
            className="mt-1"
          />

          {/* Task content */}
          <div className="flex-1 min-w-0">
            <div className="flex items-start justify-between gap-2">
              <h3
                className={`text-base font-medium break-words ${
                  task.is_complete
                    ? "line-through text-slate-500 dark:text-slate-600"
                    : "text-slate-900 dark:text-slate-100"
                }`}
              >
                {task.title}
              </h3>

              {/* Priority badge */}
              <Badge
                variant="outline"
                className={`shrink-0 ${priorityColors[task.priority]}`}
              >
                {priorityLabels[task.priority]}
              </Badge>
            </div>

            {/* Description */}
            {task.description && (
              <p
                className={`mt-2 text-sm break-words ${
                  task.is_complete
                    ? "text-slate-400 dark:text-slate-600"
                    : "text-slate-600 dark:text-slate-400"
                }`}
              >
                {task.description}
              </p>
            )}

            {/* Metadata */}
            <div className="mt-2 flex items-center gap-4 text-xs text-slate-500 dark:text-slate-400">
              <span>
                Created {format(new Date(task.created_at), "MMM d, yyyy")}
              </span>
              {task.updated_at && (
                <span>
                  Updated {format(new Date(task.updated_at), "MMM d, yyyy")}
                </span>
              )}
            </div>
          </div>

          {/* Delete button */}
          <Button
            variant="ghost"
            size="icon"
            onClick={handleDelete}
            disabled={isDeleting || isToggling}
            className="shrink-0 text-red-500 hover:text-red-700 hover:bg-red-50 dark:hover:bg-red-900/20"
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>

        {/* Completion status indicator */}
        {task.is_complete && (
          <div className="mt-3 pt-3 border-t border-slate-200 dark:border-slate-700">
            <div className="flex items-center gap-2 text-sm text-green-600 dark:text-green-400">
              <Check className="h-4 w-4" />
              <span>Completed</span>
            </div>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
