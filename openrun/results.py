"""Race results: read a results CSV, rank it, and say what it shows.

Most Indian races publish results as a spreadsheet or a page from the timing
agency. The columns differ every time; this module fixes one small shape and
does the arithmetic that people actually ask for: overall, gender and
category placings.

Columns (header row required):

    bib,name,gender,age,category,chip_time,gun_time,status

Only bib, name and chip_time are required. status is FINISHED, DNF, DNS or
DSQ (blank means FINISHED). Times are "m:ss" or "h:mm:ss".
"""

from __future__ import annotations

import csv
import statistics

from .pace import format_time, parse_time

FINISHED = "FINISHED"
NON_FINISH = {"DNF", "DNS", "DSQ"}


def load(path: str) -> list[dict]:
    """Read a results CSV into rows with parsed times."""
    with open(path, newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        fields = [name.strip() for name in (reader.fieldnames or [])]
        for required in ("bib", "name", "chip_time"):
            if required not in fields:
                raise ValueError(f"{path}: missing column {required!r}; found {fields}")
        rows: list[dict] = []
        seen: dict[str, int] = {}
        for line, raw in enumerate(reader, start=2):
            row = {(key or "").strip(): (value or "").strip() for key, value in raw.items()}
            bib = row.get("bib", "")
            if not bib:
                raise ValueError(f"{path} line {line}: no bib")
            if bib in seen:
                raise ValueError(f"{path} line {line}: bib {bib} already on line {seen[bib]}")
            seen[bib] = line
            status = (row.get("status") or FINISHED).upper()
            if status not in {FINISHED} | NON_FINISH:
                raise ValueError(f"{path} line {line}: unknown status {status!r}")
            row["status"] = status
            if status == FINISHED:
                row["chip_s"] = parse_time(row["chip_time"])
                row["gun_s"] = parse_time(row["gun_time"]) if row.get("gun_time") else None
            else:
                row["chip_s"] = None
                row["gun_s"] = None
            age = row.get("age", "")
            row["age"] = int(age) if age.isdigit() else None
            rows.append(row)
    return rows


def rank(rows: list[dict]) -> list[dict]:
    """Add overall_rank, gender_rank and category_rank, in finishing order."""
    finished = sorted(
        (row for row in rows if row["status"] == FINISHED),
        key=lambda row: row["chip_s"],
    )
    gender_counts: dict[str, int] = {}
    category_counts: dict[str, int] = {}
    for position, row in enumerate(finished, start=1):
        row["overall_rank"] = position
        gender = (row.get("gender") or "U").upper()
        gender_counts[gender] = gender_counts.get(gender, 0) + 1
        row["gender_rank"] = gender_counts[gender]
        category = row.get("category") or "OPEN"
        category_counts[category] = category_counts.get(category, 0) + 1
        row["category_rank"] = category_counts[category]
    for row in rows:
        if row["status"] != FINISHED:
            row["overall_rank"] = None
            row["gender_rank"] = None
            row["category_rank"] = None
    return rows


def summary(rows: list[dict]) -> dict:
    """Counts and the spread of finishing times."""
    finished = [row for row in rows if row["status"] == FINISHED]
    times = [row["chip_s"] for row in finished]
    statuses: dict[str, int] = {}
    for row in rows:
        statuses[row["status"]] = statuses.get(row["status"], 0) + 1
    result = {
        "entries": len(rows),
        "starters": len(rows) - statuses.get("DNS", 0),
        "finishers": len(finished),
        "by_status": statuses,
    }
    if times:
        result.update(
            {
                "fastest": format_time(min(times)),
                "fastest_name": next(r["name"] for r in finished if r["chip_s"] == min(times)),
                "slowest": format_time(max(times)),
                "median": format_time(statistics.median(times)),
            }
        )
    return result


def load_and_rank(path: str) -> tuple[list[dict], dict]:
    """Read, rank and summarise in one call."""
    rows = rank(load(path))
    return rows, summary(rows)


def as_rows(rows: list[dict]) -> list[dict]:
    """The fields worth printing, times formatted."""
    out = []
    for row in rows:
        out.append(
            {
                "overall": row["overall_rank"],
                "gender_rank": row["gender_rank"],
                "category_rank": row["category_rank"],
                "bib": row["bib"],
                "name": row["name"],
                "gender": row.get("gender", ""),
                "category": row.get("category", ""),
                "chip_time": format_time(row["chip_s"]) if row["chip_s"] is not None else "",
                "status": row["status"],
            }
        )
    return out
