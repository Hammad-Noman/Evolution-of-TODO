"""Task request/response schemas.

Reference: spec.md Section 4.2 (Task Endpoints), Section 2.2 (Task Entity)
Task: T030 (Phase 4: Scenario B & C - Task CRUD + Data Isolation)
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class TaskCreate(BaseModel):
    """Request schema for creating a new task.

    Reference: spec.md Section 4.2 (POST /api/v1/tasks)
    """

    title: str = Field(min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    priority: int = Field(default=2, ge=1, le=3)


class TaskUpdate(BaseModel):
    """Request schema for updating an existing task.

    All fields are optional (partial update).
    Reference: spec.md Section 4.2 (PATCH /api/v1/tasks/{id})
    """

    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)
    priority: int | None = Field(default=None, ge=1, le=3)
    is_complete: bool | None = None


class TaskResponse(BaseModel):
    """Response schema for task entity.

    Matches Task SQLModel but excludes user relationship.
    Reference: spec.md Section 2.2 (Task Entity)
    """

    id: UUID
    title: str
    description: str | None
    priority: int
    is_complete: bool
    created_at: datetime
    updated_at: datetime | None
    user_id: UUID

    model_config = {"from_attributes": True}


class TaskListResponse(BaseModel):
    """Response schema for task list endpoint.

    Reference: spec.md Section 4.2 (GET /api/v1/tasks)
    """

    tasks: list[TaskResponse]
    total: int
