/**
 * TaskForm component for creating new tasks.
 *
 * Reference: spec.md Section 5.2 (Task Creation), plan.md (R006 - React Hook Form + Zod)
 * Task: T041 (Phase 4: Scenario D - Web CRUD UI)
 */

"use client";

import { useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Plus } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Badge } from "@/components/ui/badge";
import { toast } from "sonner";

/**
 * Zod schema for task creation form validation.
 *
 * Matches backend TaskCreate schema.
 */
const taskCreateSchema = z.object({
  title: z.string().min(1, "Title is required").max(200, "Title too long"),
  description: z.string().max(1000, "Description too long").optional().nullable(),
  priority: z.union([z.literal(1), z.literal(2), z.literal(3)]),
});

type TaskCreateFormData = z.infer<typeof taskCreateSchema>;

interface TaskFormProps {
  onSubmit: (data: TaskCreateFormData) => Promise<unknown>;
}

const priorityLabels = {
  1: "High Priority",
  2: "Medium Priority",
  3: "Low Priority",
} as const;

const priorityColors = {
  1: "bg-red-100 text-red-800 dark:bg-red-900/20 dark:text-red-400",
  2: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/20 dark:text-yellow-400",
  3: "bg-green-100 text-green-800 dark:bg-green-900/20 dark:text-green-400",
} as const;

export function TaskForm({ onSubmit }: TaskFormProps) {
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [selectedPriority, setSelectedPriority] = useState<1 | 2 | 3>(2);

  const {
    register,
    handleSubmit,
    formState: { errors },
    reset,
    setValue,
  } = useForm<TaskCreateFormData>({
    resolver: zodResolver(taskCreateSchema),
    defaultValues: {
      title: "",
      description: "",
      priority: 2,
    },
  });

  const handleFormSubmit = async (data: TaskCreateFormData) => {
    try {
      setIsSubmitting(true);
      await onSubmit(data);
      toast.success("Task created successfully");
      reset();
      setSelectedPriority(2); // Reset to medium
    } catch (error) {
      const errorMessage =
        error instanceof Error ? error.message : "Failed to create task";
      toast.error(errorMessage);
    } finally {
      setIsSubmitting(false);
    }
  };

  const handlePriorityChange = (priority: 1 | 2 | 3) => {
    setSelectedPriority(priority);
    setValue("priority", priority);
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Plus className="h-5 w-5" />
          Create New Task
        </CardTitle>
        <CardDescription>
          Add a new task with title, description, and priority level.
        </CardDescription>
      </CardHeader>
      <form onSubmit={handleSubmit(handleFormSubmit)}>
        <CardContent className="space-y-4">
          {/* Title field */}
          <div className="space-y-2">
            <Label htmlFor="title">Task Title</Label>
            <Input
              id="title"
              type="text"
              placeholder="Enter task title..."
              {...register("title")}
              disabled={isSubmitting}
            />
            {errors.title && (
              <p className="text-sm text-red-500">{errors.title.message}</p>
            )}
          </div>

          {/* Description field */}
          <div className="space-y-2">
            <Label htmlFor="description">Description (Optional)</Label>
            <Textarea
              id="description"
              placeholder="Enter task description..."
              {...register("description")}
              disabled={isSubmitting}
              rows={3}
            />
            {errors.description && (
              <p className="text-sm text-red-500">{errors.description.message}</p>
            )}
          </div>

          {/* Priority selector */}
          <div className="space-y-2">
            <Label htmlFor="priority">Priority</Label>
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button
                  type="button"
                  variant="outline"
                  className="w-full justify-between"
                  disabled={isSubmitting}
                >
                  <span>{priorityLabels[selectedPriority]}</span>
                  <Badge
                    variant="outline"
                    className={priorityColors[selectedPriority]}
                  >
                    {selectedPriority}
                  </Badge>
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent className="w-full">
                <DropdownMenuItem onClick={() => handlePriorityChange(1)}>
                  <div className="flex items-center justify-between w-full">
                    <span>High Priority</span>
                    <Badge
                      variant="outline"
                      className={priorityColors[1]}
                    >
                      1
                    </Badge>
                  </div>
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => handlePriorityChange(2)}>
                  <div className="flex items-center justify-between w-full">
                    <span>Medium Priority</span>
                    <Badge
                      variant="outline"
                      className={priorityColors[2]}
                    >
                      2
                    </Badge>
                  </div>
                </DropdownMenuItem>
                <DropdownMenuItem onClick={() => handlePriorityChange(3)}>
                  <div className="flex items-center justify-between w-full">
                    <span>Low Priority</span>
                    <Badge
                      variant="outline"
                      className={priorityColors[3]}
                    >
                      3
                    </Badge>
                  </div>
                </DropdownMenuItem>
              </DropdownMenuContent>
            </DropdownMenu>
            {errors.priority && (
              <p className="text-sm text-red-500">{errors.priority.message}</p>
            )}
          </div>

          {/* Submit button */}
          <Button type="submit" className="w-full" disabled={isSubmitting}>
            {isSubmitting ? "Creating..." : "Create Task"}
          </Button>
        </CardContent>
      </form>
    </Card>
  );
}
