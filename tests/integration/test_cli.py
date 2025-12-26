"""Integration tests for CLI commands.

Tests cover all 5 user scenarios using typer.testing.CliRunner.
Verifies the entire path: Typer → Controller → Store.
"""

import pytest
from typer.testing import CliRunner

from app.cli import app
from app.store import store

runner = CliRunner()


@pytest.fixture(autouse=True)
def clear_store() -> None:
    """Clear store before each test for isolation."""
    store.clear()


class TestAddCommand:
    """Integration tests for 'add' command (User Story 1)."""

    def test_add_task_success(self) -> None:
        """Add command creates task and shows success message."""
        result = runner.invoke(app, ["add", "Test Task"])

        assert result.exit_code == 0
        assert "Added task" in result.stdout
        assert "1" in result.stdout
        assert "Test Task" in result.stdout
        assert "Priority: 2" in result.stdout  # Default priority

    def test_add_task_with_priority(self) -> None:
        """Add command accepts --priority option."""
        result = runner.invoke(app, ["add", "Urgent Task", "--priority", "1"])

        assert result.exit_code == 0
        assert "Priority: 1" in result.stdout

    def test_add_task_with_priority_shorthand(self) -> None:
        """Add command accepts -p shorthand for priority."""
        result = runner.invoke(app, ["add", "Low Task", "-p", "3"])

        assert result.exit_code == 0
        assert "Priority: 3" in result.stdout

    def test_add_task_empty_title_error(self) -> None:
        """Add command fails with empty title."""
        result = runner.invoke(app, ["add", ""])

        assert result.exit_code == 1
        assert "Title cannot be empty" in result.output  # Error goes to stderr/output

    def test_add_task_invalid_priority_error(self) -> None:
        """Add command fails with invalid priority (Typer validation)."""
        result = runner.invoke(app, ["add", "Task", "--priority", "5"])

        assert result.exit_code != 0  # Typer catches invalid range

    def test_add_multiple_tasks_increments_id(self) -> None:
        """Adding multiple tasks generates incrementing IDs."""
        result1 = runner.invoke(app, ["add", "Task 1"])
        result2 = runner.invoke(app, ["add", "Task 2"])

        assert result1.exit_code == 0
        assert "1" in result1.stdout
        assert result2.exit_code == 0
        assert "2" in result2.stdout


class TestListCommand:
    """Integration tests for 'list' command (User Story 2)."""

    def test_list_empty_shows_message(self) -> None:
        """List command shows friendly message when no tasks."""
        result = runner.invoke(app, ["list"])

        assert result.exit_code == 0
        assert "No tasks found" in result.stdout
        assert "add" in result.stdout

    def test_list_shows_all_tasks(self) -> None:
        """List command displays all tasks in table format."""
        runner.invoke(app, ["add", "Task 1"])
        runner.invoke(app, ["add", "Task 2"])

        result = runner.invoke(app, ["list"])

        assert result.exit_code == 0
        assert "Task 1" in result.stdout
        assert "Task 2" in result.stdout
        assert "ID" in result.stdout
        assert "Status" in result.stdout
        assert "Priority" in result.stdout
        assert "Title" in result.stdout

    def test_list_shows_completed_status(self) -> None:
        """List command shows completion status correctly."""
        runner.invoke(app, ["add", "Task 1"])
        runner.invoke(app, ["complete", "1"])

        result = runner.invoke(app, ["list"])

        assert result.exit_code == 0
        assert "✓" in result.stdout  # Completed indicator

    def test_list_shows_priority_levels(self) -> None:
        """List command shows priority labels."""
        runner.invoke(app, ["add", "High Task", "-p", "1"])
        runner.invoke(app, ["add", "Medium Task", "-p", "2"])
        runner.invoke(app, ["add", "Low Task", "-p", "3"])

        result = runner.invoke(app, ["list"])

        assert result.exit_code == 0
        assert "High" in result.stdout
        assert "Medium" in result.stdout
        assert "Low" in result.stdout


class TestCompleteCommand:
    """Integration tests for 'complete' command (User Story 3)."""

    def test_complete_task_success(self) -> None:
        """Complete command marks task as completed."""
        runner.invoke(app, ["add", "Test Task"])

        result = runner.invoke(app, ["complete", "1"])

        assert result.exit_code == 0
        assert "marked as completed" in result.stdout
        assert "Test Task" in result.stdout

    def test_complete_already_completed_task(self) -> None:
        """Complete command handles already completed task."""
        runner.invoke(app, ["add", "Test Task"])
        runner.invoke(app, ["complete", "1"])

        result = runner.invoke(app, ["complete", "1"])

        assert result.exit_code == 0
        assert "already completed" in result.stdout

    def test_complete_not_found_error(self) -> None:
        """Complete command fails for non-existent task."""
        result = runner.invoke(app, ["complete", "99"])

        assert result.exit_code == 1
        assert "Task not found: 99" in result.output  # Error goes to stderr/output


class TestDeleteCommand:
    """Integration tests for 'delete' command (User Story 4)."""

    def test_delete_task_success(self) -> None:
        """Delete command removes task."""
        runner.invoke(app, ["add", "Test Task"])

        result = runner.invoke(app, ["delete", "1"])

        assert result.exit_code == 0
        assert "deleted" in result.stdout

    def test_delete_task_removed_from_list(self) -> None:
        """Deleted task no longer appears in list."""
        runner.invoke(app, ["add", "Task 1"])
        runner.invoke(app, ["add", "Task 2"])
        runner.invoke(app, ["delete", "1"])

        result = runner.invoke(app, ["list"])

        assert "Task 1" not in result.stdout
        assert "Task 2" in result.stdout

    def test_delete_not_found_error(self) -> None:
        """Delete command fails for non-existent task."""
        result = runner.invoke(app, ["delete", "99"])

        assert result.exit_code == 1
        assert "Task not found: 99" in result.output  # Error goes to stderr/output


class TestUpdateCommand:
    """Integration tests for 'update' command (User Story 5)."""

    def test_update_title_only(self) -> None:
        """Update command can change title only."""
        runner.invoke(app, ["add", "Original Title", "-p", "2"])

        result = runner.invoke(app, ["update", "1", "--title", "Updated Title"])

        assert result.exit_code == 0
        assert "Updated Title" in result.stdout
        assert "Priority: 2" in result.stdout  # Unchanged

    def test_update_priority_only(self) -> None:
        """Update command can change priority only."""
        runner.invoke(app, ["add", "Test Task", "-p", "2"])

        result = runner.invoke(app, ["update", "1", "--priority", "1"])

        assert result.exit_code == 0
        assert "Test Task" in result.stdout  # Unchanged
        assert "Priority: 1" in result.stdout

    def test_update_both_fields(self) -> None:
        """Update command can change both title and priority."""
        runner.invoke(app, ["add", "Original", "-p", "3"])

        result = runner.invoke(
            app, ["update", "1", "--title", "Updated", "--priority", "1"]
        )

        assert result.exit_code == 0
        assert "Updated" in result.stdout
        assert "Priority: 1" in result.stdout

    def test_update_shorthand_options(self) -> None:
        """Update command accepts shorthand options."""
        runner.invoke(app, ["add", "Original"])

        result = runner.invoke(app, ["update", "1", "-t", "New", "-p", "1"])

        assert result.exit_code == 0
        assert "New" in result.stdout

    def test_update_no_args_error(self) -> None:
        """Update command fails when no updates provided."""
        runner.invoke(app, ["add", "Test Task"])

        result = runner.invoke(app, ["update", "1"])

        assert result.exit_code == 1
        assert "Nothing to update" in result.output  # Error goes to stderr/output

    def test_update_not_found_error(self) -> None:
        """Update command fails for non-existent task."""
        result = runner.invoke(app, ["update", "99", "--title", "New"])

        assert result.exit_code == 1
        assert "Task not found: 99" in result.output  # Error goes to stderr/output

    def test_update_invalid_priority_error(self) -> None:
        """Update command fails with invalid priority."""
        runner.invoke(app, ["add", "Test Task"])

        result = runner.invoke(app, ["update", "1", "--priority", "5"])

        assert result.exit_code != 0  # Typer validation


class TestHelpCommand:
    """Integration tests for help text availability."""

    def test_main_help(self) -> None:
        """Main --help shows all commands."""
        result = runner.invoke(app, ["--help"])

        assert result.exit_code == 0
        assert "add" in result.stdout
        assert "list" in result.stdout
        assert "complete" in result.stdout
        assert "delete" in result.stdout
        assert "update" in result.stdout

    def test_add_help(self) -> None:
        """Add command has help text."""
        result = runner.invoke(app, ["add", "--help"])

        assert result.exit_code == 0
        assert "title" in result.stdout.lower()
        assert "priority" in result.stdout.lower()

    def test_list_help(self) -> None:
        """List command has help text."""
        result = runner.invoke(app, ["list", "--help"])

        assert result.exit_code == 0

    def test_complete_help(self) -> None:
        """Complete command has help text."""
        result = runner.invoke(app, ["complete", "--help"])

        assert result.exit_code == 0
        assert "task_id" in result.stdout.lower()

    def test_delete_help(self) -> None:
        """Delete command has help text."""
        result = runner.invoke(app, ["delete", "--help"])

        assert result.exit_code == 0
        assert "task_id" in result.stdout.lower()

    def test_update_help(self) -> None:
        """Update command has help text."""
        result = runner.invoke(app, ["update", "--help"])

        assert result.exit_code == 0
        assert "task_id" in result.stdout.lower()
        assert "title" in result.stdout.lower()
        assert "priority" in result.stdout.lower()


class TestFullWorkflow:
    """Integration tests for complete user workflows."""

    def test_add_list_complete_delete_workflow(self) -> None:
        """Full workflow: Add → List → Complete → Delete."""
        # Add task
        add_result = runner.invoke(app, ["add", "Workflow Task", "-p", "1"])
        assert add_result.exit_code == 0

        # List shows task
        list_result = runner.invoke(app, ["list"])
        assert "Workflow Task" in list_result.stdout

        # Complete task
        complete_result = runner.invoke(app, ["complete", "1"])
        assert complete_result.exit_code == 0

        # List shows completed
        list_result2 = runner.invoke(app, ["list"])
        assert "✓" in list_result2.stdout

        # Delete task
        delete_result = runner.invoke(app, ["delete", "1"])
        assert delete_result.exit_code == 0

        # List shows empty
        list_result3 = runner.invoke(app, ["list"])
        assert "No tasks found" in list_result3.stdout

    def test_add_update_workflow(self) -> None:
        """Workflow: Add → Update → Verify."""
        # Add task
        runner.invoke(app, ["add", "Original Task", "-p", "3"])

        # Update task
        runner.invoke(app, ["update", "1", "-t", "Updated Task", "-p", "1"])

        # List shows updated
        list_result = runner.invoke(app, ["list"])
        assert "Updated Task" in list_result.stdout
        assert "High" in list_result.stdout  # Priority 1

    def test_state_persistence_within_session(self) -> None:
        """Tasks persist across multiple commands (SC-004)."""
        runner.invoke(app, ["add", "Task A"])
        runner.invoke(app, ["add", "Task B"])

        result = runner.invoke(app, ["list"])

        assert "Task A" in result.stdout
        assert "Task B" in result.stdout
