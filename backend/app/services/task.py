"""Task business logic service with data isolation.

Reference: spec.md Section 3.3 (Data Isolation), Section 4.2 (Task Endpoints)
Task: T031 (Phase 4: Scenario C - Data Isolation)
"""

from datetime import datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlmodel import select

from app.models.task import Task


class TaskService:
    """Service class for task operations with user-scoped data isolation.

    CRITICAL: All queries MUST filter by user_id to enforce data isolation.
    Reference: spec.md Section 3.3 (User sees only their own tasks)
    """

    @staticmethod
    async def get_all_tasks(session: AsyncSession, user_id: UUID) -> list[Task]:
        """Retrieve all tasks for a specific user.

        Args:
            session: Database session.
            user_id: UUID of the authenticated user.

        Returns:
            list[Task]: List of tasks owned by the user.

        Data Isolation: Only returns tasks where task.user_id == user_id
        """
        statement = select(Task).where(Task.user_id == user_id).order_by(Task.created_at.desc())
        result = await session.execute(statement)
        tasks = result.scalars().all()
        return list(tasks)

    @staticmethod
    async def get_task_by_id(
        session: AsyncSession, task_id: UUID, user_id: UUID
    ) -> Task | None:
        """Retrieve a single task by ID for a specific user.

        Args:
            session: Database session.
            task_id: UUID of the task.
            user_id: UUID of the authenticated user.

        Returns:
            Task | None: Task if found and owned by user, None otherwise.

        Data Isolation: Returns task only if task.user_id == user_id
        """
        statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
        result = await session.execute(statement)
        return result.scalar_one_or_none()

    @staticmethod
    async def create_task(
        session: AsyncSession,
        title: str,
        priority: int,
        user_id: UUID,
        description: str | None = None,
    ) -> Task:
        """Create a new task for a user.

        Args:
            session: Database session.
            title: Task title.
            priority: Task priority (1-3).
            user_id: UUID of the authenticated user.
            description: Optional task description.

        Returns:
            Task: Created task instance.

        Data Isolation: Task is created with user_id set to authenticated user
        """
        task = Task(
            title=title,
            description=description,
            priority=priority,
            user_id=user_id,
        )
        session.add(task)
        await session.commit()
        await session.refresh(task)
        return task

    @staticmethod
    async def update_task(
        session: AsyncSession,
        task_id: UUID,
        user_id: UUID,
        title: str | None = None,
        description: str | None = None,
        priority: int | None = None,
        is_complete: bool | None = None,
    ) -> Task | None:
        """Update an existing task (partial update).

        Args:
            session: Database session.
            task_id: UUID of the task to update.
            user_id: UUID of the authenticated user.
            title: Optional new title.
            description: Optional new description.
            priority: Optional new priority.
            is_complete: Optional new completion status.

        Returns:
            Task | None: Updated task if found and owned by user, None otherwise.

        Data Isolation: Only updates task if task.user_id == user_id
        """
        # Fetch task with user_id check
        task = await TaskService.get_task_by_id(session, task_id, user_id)

        if not task:
            return None

        # Apply partial updates
        if title is not None:
            task.title = title
        if description is not None:
            task.description = description
        if priority is not None:
            task.priority = priority
        if is_complete is not None:
            task.is_complete = is_complete

        # Update timestamp
        task.updated_at = datetime.utcnow()

        await session.commit()
        await session.refresh(task)
        return task

    @staticmethod
    async def delete_task(
        session: AsyncSession, task_id: UUID, user_id: UUID
    ) -> bool:
        """Delete a task.

        Args:
            session: Database session.
            task_id: UUID of the task to delete.
            user_id: UUID of the authenticated user.

        Returns:
            bool: True if task was deleted, False if not found or not owned by user.

        Data Isolation: Only deletes task if task.user_id == user_id
        """
        # Fetch task with user_id check
        task = await TaskService.get_task_by_id(session, task_id, user_id)

        if not task:
            return False

        await session.delete(task)
        await session.commit()
        return True
