"""Typer CLI commands for Todo CLI Application.

This module implements the CLI layer using Typer and Rich.
Following Clean Code principles (Single Responsibility - presentation only).
"""

import typer
from rich.console import Console
from rich.table import Table

from app import controller

# Initialize Typer app with help text
app = typer.Typer(
    name="todo",
    help="Phase I Todo CLI Application - In-Memory Task Management",
    add_completion=False,
)

# Rich consoles for output
console = Console()
error_console = Console(stderr=True, style="bold red")


def _priority_label(priority: int) -> str:
    """Convert priority number to display label.

    Args:
        priority: Priority value (1, 2, or 3).

    Returns:
        Human-readable priority label.
    """
    labels = {1: "High", 2: "Medium", 3: "Low"}
    return labels.get(priority, str(priority))


@app.command()
def add(
    title: str = typer.Argument(..., help="Task title/description"),
    priority: int = typer.Option(
        2,
        "--priority",
        "-p",
        help="Task priority: 1=High, 2=Medium (default), 3=Low",
        min=1,
        max=3,
    ),
) -> None:
    """Add a new task with optional priority.

    Examples:
        todo add "Buy groceries"
        todo add "Urgent meeting" --priority 1
        todo add "Low priority task" -p 3
    """
    try:
        task = controller.add_task(title=title, priority=priority)
        console.print(
            f"Added task [bold cyan]{task.id}[/bold cyan]: "
            f"'{task.title}' (Priority: {task.priority})"
        )
    except ValueError as e:
        error_console.print(f"Error: {e}")
        raise typer.Exit(code=1) from None


@app.command(name="list")
def list_tasks() -> None:
    """List all tasks in a formatted table.

    Displays tasks with columns: ID, Status, Priority, Title.
    Shows friendly message if no tasks exist.
    """
    tasks = controller.get_all_tasks()

    if not tasks:
        console.print(
            "[yellow]No tasks found.[/yellow] Use 'add' to create one.",
        )
        return

    # Create Rich table
    table = Table(title="Todo List", show_header=True, header_style="bold magenta")
    table.add_column("ID", style="cyan", justify="right", width=4)
    table.add_column("Status", justify="center", width=8)
    table.add_column("Priority", justify="center", width=10)
    table.add_column("Title", style="white")

    for task in tasks:
        status = "[green]✓[/green]" if task.is_complete else "[ ]"
        style_map = {1: "red", 2: "yellow", 3: "blue"}
        priority_style = style_map.get(task.priority, "white")
        label = _priority_label(task.priority)
        priority_text = f"[{priority_style}]{label}[/{priority_style}]"

        table.add_row(
            str(task.id),
            status,
            priority_text,
            task.title,
        )

    console.print(table)


@app.command()
def complete(
    task_id: int = typer.Argument(..., help="ID of task to mark as complete"),
) -> None:
    """Mark a task as completed.

    Examples:
        todo complete 1
        todo complete 5
    """
    try:
        task, was_already_complete = controller.complete_task(task_id)

        if was_already_complete:
            console.print(f"[yellow]Task {task.id} was already completed.[/yellow]")
        else:
            console.print(
                f"Task [bold cyan]{task.id}[/bold cyan] '{task.title}' "
                f"[green]marked as completed.[/green]"
            )
    except ValueError as e:
        error_console.print(f"Error: {e}")
        raise typer.Exit(code=1) from None


@app.command()
def delete(
    task_id: int = typer.Argument(..., help="ID of task to delete"),
) -> None:
    """Delete a task permanently.

    Examples:
        todo delete 1
        todo delete 5
    """
    try:
        controller.delete_task(task_id)
        console.print(f"Task [bold cyan]{task_id}[/bold cyan] [red]deleted.[/red]")
    except ValueError as e:
        error_console.print(f"Error: {e}")
        raise typer.Exit(code=1) from None


@app.command()
def update(
    task_id: int = typer.Argument(..., help="ID of task to update"),
    title: str | None = typer.Option(
        None,
        "--title",
        "-t",
        help="New task title",
    ),
    priority: int | None = typer.Option(
        None,
        "--priority",
        "-p",
        help="New priority: 1=High, 2=Medium, 3=Low",
        min=1,
        max=3,
    ),
) -> None:
    """Update task title and/or priority.

    At least one of --title or --priority must be provided.

    Examples:
        todo update 1 --title "Updated task"
        todo update 1 --priority 1
        todo update 1 -t "New title" -p 2
    """
    try:
        task = controller.update_task(task_id=task_id, title=title, priority=priority)
        console.print(
            f"Updated task [bold cyan]{task.id}[/bold cyan]: "
            f"'{task.title}' (Priority: {task.priority})"
        )
    except ValueError as e:
        error_console.print(f"Error: {e}")
        raise typer.Exit(code=1) from None


if __name__ == "__main__":
    app()
