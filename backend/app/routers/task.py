"""Task router for CRUD operations with data isolation.

Reference: spec.md Section 4.2 (Task Endpoints), Section 3.3 (Data Isolation)
Task: T032-T035 (Phase 4: Scenario B & C - Task CRUD + Data Isolation)
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.dependencies.auth import get_current_user
from app.models.user import User
from app.schemas.task import TaskCreate, TaskListResponse, TaskResponse, TaskUpdate
from app.services.task import TaskService

router = APIRouter()


@router.get(
    "",
    response_model=TaskListResponse,
    status_code=status.HTTP_200_OK,
    summary="Get all tasks",
    description="Retrieve all tasks for the authenticated user.",
)
async def get_tasks(
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> TaskListResponse:
    """Get all tasks for the authenticated user.

    Args:
        current_user: Authenticated user from HTTP-Only cookie.
        session: Database session.

    Returns:
        TaskListResponse: List of tasks and total count.

    Reference: spec.md Section 4.2 (GET /api/v1/tasks)
    Data Isolation: Only returns tasks owned by current_user
    """
    tasks = await TaskService.get_all_tasks(session, current_user.id)
    return TaskListResponse(
        tasks=[TaskResponse.model_validate(task) for task in tasks],
        total=len(tasks),
    )


@router.post(
    "",
    response_model=TaskResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create new task",
    description="Create a new task for the authenticated user.",
)
async def create_task(
    task_data: TaskCreate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> TaskResponse:
    """Create a new task for the authenticated user.

    Args:
        task_data: Task creation data (title, priority).
        current_user: Authenticated user from HTTP-Only cookie.
        session: Database session.

    Returns:
        TaskResponse: Created task.

    Reference: spec.md Section 4.2 (POST /api/v1/tasks)
    Data Isolation: Task is created with user_id = current_user.id
    """
    task = await TaskService.create_task(
        session=session,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        user_id=current_user.id,
    )
    return TaskResponse.model_validate(task)


@router.patch(
    "/{task_id}",
    response_model=TaskResponse,
    status_code=status.HTTP_200_OK,
    summary="Update task",
    description="Update an existing task (partial update).",
)
async def update_task(
    task_id: UUID,
    task_data: TaskUpdate,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> TaskResponse:
    """Update an existing task (partial update).

    Args:
        task_id: UUID of the task to update.
        task_data: Task update data (optional fields).
        current_user: Authenticated user from HTTP-Only cookie.
        session: Database session.

    Returns:
        TaskResponse: Updated task.

    Raises:
        HTTPException: 404 if task not found or not owned by user.

    Reference: spec.md Section 4.2 (PATCH /api/v1/tasks/{id})
    Data Isolation: Only updates task if owned by current_user
    """
    task = await TaskService.update_task(
        session=session,
        task_id=task_id,
        user_id=current_user.id,
        title=task_data.title,
        description=task_data.description,
        priority=task_data.priority,
        is_complete=task_data.is_complete,
    )

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or access denied",
        )

    return TaskResponse.model_validate(task)


@router.delete(
    "/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete task",
    description="Delete an existing task.",
)
async def delete_task(
    task_id: UUID,
    current_user: User = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> None:
    """Delete an existing task.

    Args:
        task_id: UUID of the task to delete.
        current_user: Authenticated user from HTTP-Only cookie.
        session: Database session.

    Raises:
        HTTPException: 404 if task not found or not owned by user.

    Reference: spec.md Section 4.2 (DELETE /api/v1/tasks/{id})
    Data Isolation: Only deletes task if owned by current_user
    """
    deleted = await TaskService.delete_task(session, task_id, current_user.id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Task not found or access denied",
        )
