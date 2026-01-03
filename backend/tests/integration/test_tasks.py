"""Integration tests for task CRUD endpoints.

Reference: spec.md Section 4.2 (Task Endpoints), tasks.md T040-T041
Scenarios: Task creation, retrieval, update, delete, and data isolation
"""

from uuid import uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.task import Task
from app.models.user import User


@pytest.mark.asyncio
class TestTaskCRUD:
    """Test cases for task CRUD operations.

    Reference: spec.md Section 2 (Scenario D), tasks.md T040
    """

    async def test_create_task_success(self, authenticated_client: AsyncClient):
        """Test successful task creation.

        Scenario: Given user clicks 'New Task',
                 When form is submitted with title and priority,
                 Then task appears in list immediately.

        Reference: spec.md Scenario D.1
        """
        response = await authenticated_client.post(
            "/api/v1/tasks",
            json={
                "title": "Buy groceries",
                "priority": 1,
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == "Buy groceries"
        assert data["priority"] == 1
        assert data["is_complete"] is False
        assert "id" in data
        assert "created_at" in data
        assert "user_id" in data

    async def test_create_task_default_priority(self, authenticated_client: AsyncClient):
        """Test task creation with default priority (2 = Medium)."""
        response = await authenticated_client.post(
            "/api/v1/tasks",
            json={
                "title": "Task with default priority",
            },
        )

        assert response.status_code == 201
        data = response.json()
        assert data["priority"] == 2  # Default priority

    async def test_create_task_empty_title(self, authenticated_client: AsyncClient):
        """Test task creation with empty title returns 400."""
        response = await authenticated_client.post(
            "/api/v1/tasks",
            json={
                "title": "",
                "priority": 1,
            },
        )

        assert response.status_code == 422  # Validation error

    async def test_create_task_invalid_priority(self, authenticated_client: AsyncClient):
        """Test task creation with invalid priority (not 1-3) returns 400."""
        response = await authenticated_client.post(
            "/api/v1/tasks",
            json={
                "title": "Invalid priority task",
                "priority": 5,
            },
        )

        assert response.status_code == 422  # Validation error

    async def test_get_all_tasks(self, authenticated_client: AsyncClient, test_user, async_session: AsyncSession):
        """Test retrieving all tasks for authenticated user.

        Scenario: Given user has tasks,
                 When dashboard loads,
                 Then all tasks display in list.

        Reference: spec.md Scenario D.2
        """
        # Create test tasks
        task1 = Task(
            id=uuid4(),
            title="Task 1",
            priority=1,
            is_complete=False,
            user_id=test_user.id,
        )
        task2 = Task(
            id=uuid4(),
            title="Task 2",
            priority=2,
            is_complete=True,
            user_id=test_user.id,
        )
        async_session.add_all([task1, task2])
        await async_session.commit()

        # Get all tasks
        response = await authenticated_client.get("/api/v1/tasks")

        assert response.status_code == 200
        data = response.json()
        assert data["total"] == 2
        assert len(data["tasks"]) == 2

        # Verify task data
        titles = [task["title"] for task in data["tasks"]]
        assert "Task 1" in titles
        assert "Task 2" in titles

    async def test_update_task_success(self, authenticated_client: AsyncClient, test_user, async_session: AsyncSession):
        """Test successful task update.

        Scenario: Given user clicks edit on task,
                 When title or priority is changed and saved,
                 Then changes reflect immediately.

        Reference: spec.md Scenario D.4
        """
        # Create test task
        task = Task(
            id=uuid4(),
            title="Original title",
            priority=2,
            is_complete=False,
            user_id=test_user.id,
        )
        async_session.add(task)
        await async_session.commit()
        await async_session.refresh(task)

        # Update task
        response = await authenticated_client.patch(
            f"/api/v1/tasks/{task.id}",
            json={
                "title": "Updated title",
                "priority": 1,
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert data["title"] == "Updated title"
        assert data["priority"] == 1
        assert "updated_at" in data

    async def test_complete_task(self, authenticated_client: AsyncClient, test_user, async_session: AsyncSession):
        """Test marking task as complete.

        Scenario: Given task is pending,
                 When user clicks checkbox,
                 Then task shows strikethrough and status updates to complete.

        Reference: spec.md Scenario D.3
        """
        # Create test task
        task = Task(
            id=uuid4(),
            title="Task to complete",
            priority=2,
            is_complete=False,
            user_id=test_user.id,
        )
        async_session.add(task)
        await async_session.commit()
        await async_session.refresh(task)

        # Mark as complete
        response = await authenticated_client.patch(
            f"/api/v1/tasks/{task.id}",
            json={"is_complete": True},
        )

        assert response.status_code == 200
        data = response.json()
        assert data["is_complete"] is True

    async def test_delete_task_success(self, authenticated_client: AsyncClient, test_user, async_session: AsyncSession):
        """Test successful task deletion.

        Scenario: Given user clicks delete,
                 When confirmation is accepted,
                 Then task is removed from list.

        Reference: spec.md Scenario D.5
        """
        # Create test task
        task = Task(
            id=uuid4(),
            title="Task to delete",
            priority=2,
            is_complete=False,
            user_id=test_user.id,
        )
        async_session.add(task)
        await async_session.commit()
        await async_session.refresh(task)

        # Delete task
        response = await authenticated_client.delete(f"/api/v1/tasks/{task.id}")

        assert response.status_code == 204

        # Verify task is deleted
        get_response = await authenticated_client.get("/api/v1/tasks")
        data = get_response.json()
        assert data["total"] == 0

    async def test_update_nonexistent_task(self, authenticated_client: AsyncClient):
        """Test updating non-existent task returns 404."""
        fake_id = uuid4()
        response = await authenticated_client.patch(
            f"/api/v1/tasks/{fake_id}",
            json={"title": "Should not work"},
        )

        assert response.status_code == 404

    async def test_delete_nonexistent_task(self, authenticated_client: AsyncClient):
        """Test deleting non-existent task returns 404."""
        fake_id = uuid4()
        response = await authenticated_client.delete(f"/api/v1/tasks/{fake_id}")

        assert response.status_code == 404


@pytest.mark.asyncio
class TestTaskAuthentication:
    """Test cases for task endpoint authentication.

    Reference: spec.md SE-P2-02 (Auth Security), tasks.md T040
    """

    async def test_create_task_unauthenticated(self, test_client: AsyncClient):
        """Test creating task without authentication returns 401."""
        response = await test_client.post(
            "/api/v1/tasks",
            json={"title": "Should fail", "priority": 1},
        )

        assert response.status_code == 401
        data = response.json()
        assert "not authenticated" in data["detail"].lower()

    async def test_get_tasks_unauthenticated(self, test_client: AsyncClient):
        """Test getting tasks without authentication returns 401.

        Reference: spec.md SE-P2-02 (Auth Security)
        """
        response = await test_client.get("/api/v1/tasks")

        assert response.status_code == 401

    async def test_update_task_unauthenticated(self, test_client: AsyncClient):
        """Test updating task without authentication returns 401."""
        fake_id = uuid4()
        response = await test_client.patch(
            f"/api/v1/tasks/{fake_id}",
            json={"title": "Should fail"},
        )

        assert response.status_code == 401

    async def test_delete_task_unauthenticated(self, test_client: AsyncClient):
        """Test deleting task without authentication returns 401."""
        fake_id = uuid4()
        response = await test_client.delete(f"/api/v1/tasks/{fake_id}")

        assert response.status_code == 401


@pytest.mark.asyncio
class TestDataIsolation:
    """Test cases for multi-tenant data isolation.

    Reference: spec.md Section 2 (Scenario C), tasks.md T041
    Critical security requirement: Users must only access their own data.
    """

    async def test_user_cannot_see_other_users_tasks(
        self,
        test_client: AsyncClient,
        async_session: AsyncSession,
    ):
        """Test users can only see their own tasks.

        Scenario: Given User A has 5 tasks and User B has 3 tasks,
                 When User A views dashboard,
                 Then only User A's 5 tasks are visible.

        Reference: spec.md Scenario C.1, SE-P2-03 (Data Isolation)
        """
        # Create User A
        from app.utils.security import hash_password

        user_a = User(
            id=uuid4(),
            email="usera@example.com",
            password_hash=hash_password("password123"),
        )
        async_session.add(user_a)
        await async_session.commit()
        await async_session.refresh(user_a)

        # Create User B
        user_b = User(
            id=uuid4(),
            email="userb@example.com",
            password_hash=hash_password("password123"),
        )
        async_session.add(user_b)
        await async_session.commit()
        await async_session.refresh(user_b)

        # Create tasks for User A (5 tasks)
        for i in range(5):
            task = Task(
                id=uuid4(),
                title=f"User A Task {i+1}",
                priority=1,
                is_complete=False,
                user_id=user_a.id,
            )
            async_session.add(task)

        # Create tasks for User B (3 tasks)
        for i in range(3):
            task = Task(
                id=uuid4(),
                title=f"User B Task {i+1}",
                priority=2,
                is_complete=False,
                user_id=user_b.id,
            )
            async_session.add(task)

        await async_session.commit()

        # Login as User A
        login_response = await test_client.post(
            "/api/v1/auth/login",
            json={"email": "usera@example.com", "password": "password123"},
        )
        assert login_response.status_code == 200

        # Get tasks as User A
        response = await test_client.get("/api/v1/tasks")
        assert response.status_code == 200

        data = response.json()
        assert data["total"] == 5  # Only User A's tasks

        # Verify all tasks belong to User A
        for task in data["tasks"]:
            assert "User A" in task["title"]
            assert task["user_id"] == str(user_a.id)

    async def test_user_cannot_modify_other_users_tasks(
        self,
        test_client: AsyncClient,
        async_session: AsyncSession,
    ):
        """Test users cannot modify tasks they don't own.

        Scenario: Given User A tries to access task belonging to User B,
                 When API request is made,
                 Then response is 403 Forbidden or 404 Not Found.

        Reference: spec.md Scenario C.2
        """
        # Create User A and User B
        from app.utils.security import hash_password

        user_a = User(
            id=uuid4(),
            email="usera2@example.com",
            password_hash=hash_password("password123"),
        )
        user_b = User(
            id=uuid4(),
            email="userb2@example.com",
            password_hash=hash_password("password123"),
        )
        async_session.add_all([user_a, user_b])
        await async_session.commit()
        await async_session.refresh(user_a)
        await async_session.refresh(user_b)

        # Create task for User B
        user_b_task = Task(
            id=uuid4(),
            title="User B's Private Task",
            priority=1,
            is_complete=False,
            user_id=user_b.id,
        )
        async_session.add(user_b_task)
        await async_session.commit()
        await async_session.refresh(user_b_task)

        # Login as User A
        login_response = await test_client.post(
            "/api/v1/auth/login",
            json={"email": "usera2@example.com", "password": "password123"},
        )
        assert login_response.status_code == 200

        # Try to update User B's task as User A
        response = await test_client.patch(
            f"/api/v1/tasks/{user_b_task.id}",
            json={"title": "Hacked by User A"},
        )

        assert response.status_code == 404  # Not found (data isolation)
        data = response.json()
        assert "not found" in data["detail"].lower() or "access denied" in data["detail"].lower()

    async def test_user_cannot_delete_other_users_tasks(
        self,
        test_client: AsyncClient,
        async_session: AsyncSession,
    ):
        """Test users cannot delete tasks they don't own.

        Scenario: Given User A tries to delete Task ID 42 (belonging to User B),
                 When DELETE request is made,
                 Then request is rejected with appropriate error.

        Reference: spec.md Scenario C.3
        """
        # Create User A and User B
        from app.utils.security import hash_password

        user_a = User(
            id=uuid4(),
            email="usera3@example.com",
            password_hash=hash_password("password123"),
        )
        user_b = User(
            id=uuid4(),
            email="userb3@example.com",
            password_hash=hash_password("password123"),
        )
        async_session.add_all([user_a, user_b])
        await async_session.commit()
        await async_session.refresh(user_a)
        await async_session.refresh(user_b)

        # Create task for User B
        user_b_task = Task(
            id=uuid4(),
            title="User B's Task to Protect",
            priority=1,
            is_complete=False,
            user_id=user_b.id,
        )
        async_session.add(user_b_task)
        await async_session.commit()
        await async_session.refresh(user_b_task)

        # Login as User A
        login_response = await test_client.post(
            "/api/v1/auth/login",
            json={"email": "usera3@example.com", "password": "password123"},
        )
        assert login_response.status_code == 200

        # Try to delete User B's task as User A
        response = await test_client.delete(f"/api/v1/tasks/{user_b_task.id}")

        assert response.status_code == 404  # Not found (data isolation)
