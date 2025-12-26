"""Entry point for running Todo CLI as a module.

Allows running the app via: python -m app
"""

from app.cli import app

if __name__ == "__main__":
    app()
