from datetime import UTC, datetime, timedelta
from decimal import Decimal

import click
from flask import Flask

from app.errors import DuplicateEmailError
from app.models.event import Event, EventCategory
from app.repositories.event_repository import EventRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService

SAMPLE_EVENTS = [
    (
        "CON-101",
        "Midnight Synthwave Live",
        "Madison Square Garden",
        EventCategory.CONCERT,
        5,
        "75.00",
        120,
    ),
    (
        "CON-102",
        "Acoustic Jazz Evening",
        "Blue Note Hall",
        EventCategory.CONCERT,
        12,
        "45.00",
        8,
    ),
    (
        "CONF-201",
        "PyCon Global Summit",
        "Moscone Center",
        EventCategory.CONFERENCE,
        9,
        "199.00",
        250,
    ),
    (
        "CONF-202",
        "AI Engineering Forum",
        "TechHub Auditorium",
        EventCategory.CONFERENCE,
        18,
        "149.00",
        60,
    ),
    (
        "SPT-301",
        "Champions Derby Final",
        "National Arena",
        EventCategory.SPORTS,
        7,
        "60.00",
        500,
    ),
    (
        "SPT-302",
        "City Marathon Expo",
        "Olympic Park",
        EventCategory.SPORTS,
        21,
        "30.00",
        300,
    ),
    (
        "THT-401",
        "The Glass Orchestra",
        "Royal Opera House",
        EventCategory.THEATRE,
        14,
        "85.00",
        40,
    ),
    (
        "THT-402",
        "Hamlet Modern Staging",
        "Globe Theatre",
        EventCategory.THEATRE,
        3,
        "55.00",
        0,
    ),
]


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

    @app.cli.command("seed-events")
    def seed_events_command() -> None:
        """Seed sample upcoming events idempotently."""
        repo = EventRepository()
        now = datetime.now(UTC)
        created_count = 0
        for code, name, venue, category, days, price, seats in SAMPLE_EVENTS:
            if repo.get_by_code(code) is not None:
                continue
            repo.create(
                Event(
                    code=code,
                    name=name,
                    venue=venue,
                    category=category.value,
                    starts_at=now + timedelta(days=days),
                    ticket_price=Decimal(price),
                    seats_available=seats,
                )
            )
            created_count += 1
        click.echo(f"Seeded {created_count} sample events.")
