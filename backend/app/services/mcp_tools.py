"""MCP Tools for agent interactions.

Reference: spec.md Section 4.5 (MCP Tool Specifications).
Tasks: T-007, T-008, T-009, T-010.
Implements secure task CRUD operations as tools for the LLM.
"""

import json
import logging
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models.task import Task
from app.utils.temporal_parser import parse_due_date

logger = logging.getLogger(__name__)


class ToolContext:
    """Execution context for MCP tools.

    Provides access to authenticated user and database session.
    """

    def __init__(self, db: AsyncSession, user_id: UUID):
        self.db = db
        self.user_id = user_id


async def create_task(
    context: ToolContext,
    title: str,
    priority: int = 1,
    due_date_text: Optional[str] = None,
) -> str:
    """Create a new task from natural language input.

    Args:
        context: Security context (user_id, db).
        title: The main content of the task (1-200 chars).
        priority: Priority level: 1 (High), 2 (Medium), 3 (Low). Default: 1.
        due_date_text: Raw text for due date (e.g., 'tomorrow').

    Returns:
        JSON string with result or error.
    """
    logger.info(f"Tool create_task called for user {context.user_id}: {title}")

    try:
        # Validate priority
        if priority < 1 or priority > 3:
            return json.dumps({"error": "Priority must be 1 (High), 2 (Medium), or 3 (Low)."})

        # Parse temporal text if provided
        due_date = None
        if due_date_text:
            try:
                due_date = parse_due_date(due_date_text)
            except ValueError as e:
                return json.dumps({"error": str(e)})

        # Create task
        task = Task(
            title=title,
            priority=priority,
            user_id=context.user_id,
        )

        # Note: If we had a due_date field in the Task model, we would set it here.
        # However, looking at the model in app/models/task.py, it doesn't have due_date.
        # We'll append the due date to the description or title for now if provided.
        if due_date:
            task.description = f"Due: {due_date.strftime('%Y-%m-%d %H:%M:%S')} UTC"

        context.db.add(task)
        await context.db.commit()
        await context.db.refresh(task)

        return json.dumps({
            "status": "success",
            "task_id": str(task.id),
            "title": task.title,
            "message": "Task created successfully."
        })

    except Exception as e:
        logger.error(f"Error in create_task: {str(e)}")
        return json.dumps({"error": "Internal server error while creating task."})


async def query_tasks(
    context: ToolContext,
    search_text: Optional[str] = None,
    is_completed: Optional[bool] = None,
    priority: Optional[int] = None,
    limit: int = 5,
) -> str:
    """Find tasks to answer questions or retrieve IDs.

    Args:
        context: Security context (user_id, db).
        search_text: Filter tasks by text in the title.
        is_completed: Filter by status: True (done) or False (pending).
        priority: Filter by specific priority (1-3).
        limit: Max number of tasks to return. Default: 5.

    Returns:
        JSON string with list of matching tasks.
    """
    logger.info(f"Tool query_tasks called for user {context.user_id}")

    try:
        # Row-level security: always filter by user_id
        statement = select(Task).where(Task.user_id == context.user_id)

        if search_text:
            statement = statement.where(Task.title.ilike(f"%{search_text}%"))
        if is_completed is not None:
            statement = statement.where(Task.is_complete == is_completed)
        if priority:
            statement = statement.where(Task.priority == priority)

        statement = statement.order_by(Task.created_at.desc()).limit(limit)

        result = await context.db.execute(statement)
        tasks = result.scalars().all()

        task_list = [
            {
                "id": str(t.id),
                "title": t.title,
                "priority": t.priority,
                "is_complete": t.is_complete,
                "created_at": t.created_at.isoformat()
            }
            for t in tasks
        ]

        return json.dumps({"tasks": task_list})

    except Exception as e:
        logger.error(f"Error in query_tasks: {str(e)}")
        return json.dumps({"error": "Internal server error while querying tasks."})


async def update_task(
    context: ToolContext,
    task_id: str,
    is_completed: Optional[bool] = None,
    priority: Optional[int] = None,
    title: Optional[str] = None,
) -> str:
    """Modify an existing task.

    Args:
        context: Security context (user_id, db).
        task_id: The UUID of the task to update.
        is_completed: Set to True to mark done, False to uncheck.
        priority: New priority level (1-3).
        title: New title if renaming.

    Returns:
        JSON string with updated task or error.
    """
    logger.info(f"Tool update_task called for user {context.user_id}: {task_id}")

    try:
        # Convert string ID to UUID
        try:
            uuid_id = UUID(task_id)
        except ValueError:
            return json.dumps({"error": "Invalid task ID format."})

        # Fetch task with security check
        statement = select(Task).where(Task.id == uuid_id, Task.user_id == context.user_id)
        result = await context.db.execute(statement)
        task = result.scalar_one_or_none()

        if not task:
            return json.dumps({"error": "Task not found or permission denied."})

        # Apply updates
        if is_completed is not None:
            task.is_complete = is_completed
        if priority is not None:
            if not (1 <= priority <= 3):
                return json.dumps({"error": "Priority must be 1, 2 or 3."})
            task.priority = priority
        if title:
            task.title = title

        task.updated_at = datetime.now(timezone.utc)

        await context.db.commit()
        await context.db.refresh(task)

        return json.dumps({
            "status": "success",
            "task_id": str(task.id),
            "message": "Task updated successfully."
        })

    except Exception as e:
        logger.error(f"Error in update_task: {str(e)}")
        return json.dumps({"error": "Internal server error while updating task."})


async def delete_task(
    context: ToolContext,
    task_id: str,
) -> str:
    """Permanently remove a task.

    Args:
        context: Security context (user_id, db).
        task_id: The UUID of the task to delete.

    Returns:
        JSON string with result or error.
    """
    logger.info(f"Tool delete_task called for user {context.user_id}: {task_id}")

    try:
        # Convert string ID to UUID
        try:
            uuid_id = UUID(task_id)
        except ValueError:
            return json.dumps({"error": "Invalid task ID format."})

        # Fetch task with security check
        statement = select(Task).where(Task.id == uuid_id, Task.user_id == context.user_id)
        result = await context.db.execute(statement)
        task = result.scalar_one_or_none()

        if not task:
            return json.dumps({"error": "Task not found or permission denied."})

        await context.db.delete(task)
        await context.db.commit()

        return json.dumps({
            "status": "success",
            "message": "Task deleted successfully."
        })

    except Exception as e:
        logger.error(f"Error in delete_task: {str(e)}")
        return json.dumps({"error": "Internal server error while deleting task."})


# Tool Registry for OpenAI SDK
TOOL_REGISTRY = {
    "create_task": create_task,
    "query_tasks": query_tasks,
    "update_task": update_task,
    "delete_task": delete_task,
}

# OpenAI Tool Definitions (JSON Schemas)
OPENAI_TOOL_SCHEMAS = [
    {
        "type": "function",
        "function": {
            "name": "create_task",
            "description": "Create a new task with title, priority, and optional due date.",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {
                        "type": "string",
                        "description": "The main content of the task (e.g., 'Buy Milk')."
                    },
                    "priority": {
                        "type": "integer",
                        "enum": [1, 2, 3],
                        "description": "Priority level: 1 (High), 2 (Medium), 3 (Low). Default is 1."
                    },
                    "due_date_text": {
                        "type": "string",
                        "description": "Raw text for due date (e.g., 'tomorrow', 'next Monday', 'Jan 5th')."
                    }
                },
                "required": ["title"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "query_tasks",
            "description": "Find tasks by title, completion status, or priority to answer questions or get IDs.",
            "parameters": {
                "type": "object",
                "properties": {
                    "search_text": {
                        "type": "string",
                        "description": "Filter tasks by text in the title."
                    },
                    "is_completed": {
                        "type": "boolean",
                        "description": "Filter by status: true (done) or false (pending)."
                    },
                    "priority": {
                        "type": "integer",
                        "enum": [1, 2, 3],
                        "description": "Filter by specific priority (1-3)."
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Max number of tasks to return. Default is 5.",
                        "default": 5
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "update_task",
            "description": "Modify an existing task (mark complete, change priority, update title).",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The UUID of the task to update (get this from query_tasks)."
                    },
                    "is_completed": {
                        "type": "boolean",
                        "description": "Set to true to mark done, false to uncheck."
                    },
                    "priority": {
                        "type": "integer",
                        "enum": [1, 2, 3],
                        "description": "New priority level (1-3)."
                    },
                    "title": {
                        "type": "string",
                        "description": "New title if renaming the task."
                    }
                },
                "required": ["task_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "delete_task",
            "description": "Permanently remove a task from the list.",
            "parameters": {
                "type": "object",
                "properties": {
                    "task_id": {
                        "type": "string",
                        "description": "The UUID of the task to delete (get this from query_tasks)."
                    }
                },
                "required": ["task_id"]
            }
        }
    }
]
