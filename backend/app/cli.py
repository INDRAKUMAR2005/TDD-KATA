import click
from flask import Flask

from app.errors import DuplicateEmailError
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


def register_cli_commands(app: Flask) -> None:
    """Register custom Flask CLI commands on the application."""

    @app.cli.command("create-admin")
    @click.option("--name", prompt=True, help="Admin full name.")
    @click.option("--email", prompt=True, help="Admin email address.")
    @click.option(
        "--password",
        prompt=True,
        hide_input=True,
        confirmation_prompt=True,
        help="Admin password.",
    )
    def create_admin_command(name: str, email: str, password: str) -> None:
        """Create an admin user via the command line."""
        service = AuthService(UserRepository())
        try:
            admin = service.create_admin(name=name, email=email, password=password)
        except DuplicateEmailError as exc:
            raise click.ClickException(exc.message) from exc

        click.echo(f"Created admin user: {admin.email}")
