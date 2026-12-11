from datetime import UTC, datetime, time, timedelta
from typing import Any

from sqlalchemy import ColumnElement

from app.models.event import Event

SORT_MAPPING: dict[str, Any] = {
    "date_asc": Event.starts_at.asc(),
    "date_desc": Event.starts_at.desc(),
    "price_asc": Event.ticket_price.asc(),
    "price_desc": Event.ticket_price.desc(),
}


def build_event_search_conditions(
    now: datetime, filters: dict[str, Any]
) -> list[ColumnElement[bool]]:
    """Build SQLAlchemy filter conditions for upcoming event search."""
    conditions: list[ColumnElement[bool]] = [Event.starts_at > now]
    _add_text_conditions(conditions, filters)
    _add_date_and_price_conditions(conditions, filters)
    return conditions


def _add_text_conditions(
    conditions: list[ColumnElement[bool]], filters: dict[str, Any]
) -> None:
    if filters.get("name"):
        conditions.append(Event.name.ilike(f"%{filters['name'].strip()}%"))
    if filters.get("venue"):
        conditions.append(Event.venue.ilike(f"%{filters['venue'].strip()}%"))
    if filters.get("category"):
        conditions.append(Event.category == filters["category"])


def _add_date_and_price_conditions(
    conditions: list[ColumnElement[bool]], filters: dict[str, Any]
) -> None:
    if filters.get("date_from"):
        start_dt = datetime.combine(filters["date_from"], time.min, tzinfo=UTC)
        conditions.append(Event.starts_at >= start_dt)
    if filters.get("date_to"):
        end_dt = datetime.combine(
            filters["date_to"] + timedelta(days=1), time.min, tzinfo=UTC
        )
        conditions.append(Event.starts_at < end_dt)
    if filters.get("min_price") is not None:
        conditions.append(Event.ticket_price >= filters["min_price"])
    if filters.get("max_price") is not None:
        conditions.append(Event.ticket_price <= filters["max_price"])
