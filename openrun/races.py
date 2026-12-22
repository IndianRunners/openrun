"""The race calendar side: read, check and filter a list of races.

A race entry is the one record the whole running ecosystem needs to agree on:
what it is called, when and where it is, how far, where to enter. RunCal and
MarathonIndia both keep calendars; this is the smallest shape that holds one,
with a checker so a hand-edited file does not quietly break a site.
"""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta

from . import schema as schema_module


def load(path: str) -> list[dict]:
    """Read a calendar file: a JSON list, or an object with a "races" list."""
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if isinstance(data, dict):
        data = data.get("races", [])
    if not isinstance(data, list):
        raise ValueError(f"{path}: expected a list of races")
    return data


def validate(races: list[dict], schema_path: str | None = None) -> list[str]:
    """Check every race against schema/race.json."""
    if schema_path is None:
        schema_path = _default_schema("race.json")
    race_schema = schema_module.load(schema_path)
    problems: list[str] = []
    for index, race in enumerate(races):
        problems.extend(schema_module.validate(race, race_schema, f"race[{index}]"))
    problems.extend(_cross_checks(races))
    return problems


def _default_schema(name: str) -> str:
    import os

    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(here, "schema", name)


def _cross_checks(races: list[dict]) -> list[str]:
    problems: list[str] = []
    ids: dict[str, int] = {}
    for index, race in enumerate(races):
        race_id = race.get("id")
        if race_id in ids:
            problems.append(f"race[{index}]: id {race_id!r} also used by race[{ids[race_id]}]")
        elif race_id:
            ids[race_id] = index
    for index, race in enumerate(races):
        closes = race.get("registration_closes")
        starts = race.get("date")
        if closes and starts and closes > starts:
            problems.append(f"race[{index}]: registration closes after the race itself")
    return problems


def upcoming(races: list[dict], today: date | None = None, within_days: int = 90) -> list[dict]:
    """Races on or after ``today`` and no further out than ``within_days``."""
    if today is None:
        today = date.today()
    limit = today + timedelta(days=within_days)
    picked = []
    for race in races:
        start = race.get("date")
        if not start:
            continue
        try:
            when = date.fromisoformat(start)
        except ValueError:
            continue
        if today <= when <= limit:
            picked.append(race)
    return sorted(picked, key=lambda race: race["date"])


def duplicates(races: list[dict]) -> list[tuple[dict, dict]]:
    """Pairs that look like the same race entered twice."""
    pairs: list[tuple[dict, dict]] = []
    for index, first in enumerate(races):
        for second in races[index + 1 :]:
            same_name = str(first.get("name", "")).strip().lower() == str(second.get("name", "")).strip().lower()
            same_date = first.get("date") == second.get("date")
            same_city = str(first.get("city", "")).strip().lower() == str(second.get("city", "")).strip().lower()
            if same_name and same_date and same_city:
                pairs.append((first, second))
    return pairs


def days_until(race: dict, today: date | None = None) -> int | None:
    """Days from today to the race; negative once it has passed."""
    if today is None:
        today = date.today()
    start = race.get("date")
    if not start:
        return None
    try:
        when = datetime.strptime(start, "%Y-%m-%d").date()
    except ValueError:
        return None
    return (when - today).days
