"""Unit tests for MCP Tools.

Reference: spec.md Task T-007 to T-010 (MCP Tools).
Verifies security injection, business logic, and error handling.
"""

import json
import pytest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from app.services.mcp_tools import (
    create_task,
    query_tasks,
    update_task,
    delete_task,
    ToolContext,
)


@pytest.fixture
def mock_db():
    return AsyncMock()


@pytest.fixture
def user_id():
    return uuid4()


@pytest.fixture
def tool_context(mock_db, user_id):
    return ToolContext(db=mock_db, user_id=user_id)


@pytest.mark.asyncio
async def test_create_task_tool_success(tool_context, mock_db):
    """Test creating a task via tool."""
    # Execute
    result_json = await create_task(tool_context, title="Buy Milk", priority=1)
    result = json.loads(result_json)

    # Verify
    assert result["status"] == "success"
    assert "task_id" in result
    assert mock_db.add.called
    assert mock_db.commit.called


@pytest.mark.asyncio
async def test_create_task_tool_invalid_priority(tool_context):
    """Test creating a task with invalid priority."""
    result_json = await create_task(tool_context, title="Invalid", priority=5)
    result = json.loads(result_json)

    assert "error" in result
    assert "Priority" in result["error"]


@pytest.mark.asyncio
async def test_create_task_tool_temporal_parsing(tool_context, mock_db):
    """Test creating a task with natural language date."""
    result_json = await create_task(tool_context, title="Future Task", due_date_text="tomorrow")
    result = json.loads(result_json)

    assert result["status"] == "success"
    # Verify description contains parsed date
    task = mock_db.add.call_args[0][0]
    assert "Due:" in task.description


@pytest.mark.asyncio
async def test_query_tasks_tool_security(tool_context, mock_db):
    """Test that query_tasks always filters by user_id."""
    # Setup mock return
    mock_result = MagicMock()
    mock_result.scalars.return_value.all.return_value = []
    mock_db.execute.return_value = mock_result

    # Execute
    await query_tasks(tool_context)

    # Verify statement used in execute
    statement = mock_db.execute.call_args[0][0]

    # In SQLModel/SQLAlchemy, the parameters are often in compile() or similar
    # A simpler way is to check the WHERE clause contains the user_id reference
    # and the execution was successful.
    assert "task.user_id = :user_id_1" in str(statement)


@pytest.mark.asyncio
async def test_update_task_tool_success(tool_context, mock_db):
    """Test updating a task via tool."""
    # Mock return value for scalar_one_or_none
    task_id = uuid4()
    mock_task = MagicMock()
    mock_task.id = task_id
    mock_task.user_id = tool_context.user_id

    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_task
    mock_db.execute.return_value = mock_result

    # Execute
    result_json = await update_task(tool_context, task_id=str(task_id), is_completed=True)
    result = json.loads(result_json)

    # Verify
    assert result["status"] == "success"
    assert mock_task.is_complete is True
    assert mock_db.commit.called


@pytest.mark.asyncio
async def test_delete_task_tool_not_found(tool_context, mock_db):
    """Test deleting a non-existent task."""
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = None
    mock_db.execute.return_value = mock_result

    result_json = await delete_task(tool_context, task_id=str(uuid4()))
    result = json.loads(result_json)

    assert "error" in result
    assert "not found" in result["error"]


@pytest.mark.asyncio
async def test_delete_task_tool_success(tool_context, mock_db):
    """Test successful task deletion."""
    task_id = uuid4()
    mock_task = MagicMock()
    mock_result = MagicMock()
    mock_result.scalar_one_or_none.return_value = mock_task
    mock_db.execute.return_value = mock_result

    # Execute
    result_json = await delete_task(tool_context, task_id=str(task_id))
    result = json.loads(result_json)

    # Verify
    assert result["status"] == "success"
    assert mock_db.delete.called
    assert mock_db.commit.called
