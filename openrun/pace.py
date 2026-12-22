"""Pace, speed and finish-time maths.

Times are handled as seconds (float) and shown as "m:ss" or "h:mm:ss".
Distances are handled as kilometres (float).
"""

from __future__ import annotations

import math

#: Named distances used by the CLI and by anyone reading this module.
NAMED_DISTANCES = {
    "mile": 1.609344,
    "5k": 5.0,
    "10k": 10.0,
    "hm": 21.0975,
    "half": 21.0975,
    "half-marathon": 21.0975,
    "fm": 42.195,
    "marathon": 42.195,
    "full": 42.195,
}


def parse_time(text: str) -> float:
    """Parse "42:30", "1:02:30" or "95" into seconds.

    The last part is always seconds; the one before it minutes; the one
    before that hours. Fractions are allowed ("1:02:30.5").
    """
    text = str(text).strip()
    if not text:
        raise ValueError("empty time")
    parts = text.split(":")
    if len(parts) > 3:
        raise ValueError(f"not a time: {text!r}")
    total = 0.0
    for part in parts:
        part = part.strip()
        if not part:
            raise ValueError(f"not a time: {text!r}")
        try:
            value = float(part)
        except ValueError:
            raise ValueError(f"not a time: {text!r}") from None
        total = total * 60 + value
    return total


def format_time(seconds: float) -> str:
    """Show seconds as "m:ss", or "h:mm:ss" once there is an hour."""
    if seconds < 0:
        raise ValueError("time cannot be negative")
    total = int(round(seconds))
    hours, rest = divmod(total, 3600)
    minutes, secs = divmod(rest, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def parse_distance(text: str) -> float:
    """Parse "10k", "21.1km", "42195m", "13.1mi" or "12.5" into kilometres.

    A bare number is read as kilometres.
    """
    raw = str(text).strip().lower().replace(" ", "")
    if not raw:
        raise ValueError("empty distance")
    if raw in NAMED_DISTANCES:
        return NAMED_DISTANCES[raw]
    for suffix, factor in (("km", 1.0), ("k", 1.0), ("mi", 1.609344), ("m", 0.001)):
        if raw.endswith(suffix) and len(raw) > len(suffix):
            number = raw[: -len(suffix)]
            try:
                return float(number) * factor
            except ValueError:
                raise ValueError(f"not a distance: {text!r}") from None
    try:
        return float(raw)
    except ValueError:
        raise ValueError(f"not a distance: {text!r}") from None


def pace_per_km(seconds: float, km: float) -> float:
    """Seconds per kilometre."""
    if km <= 0:
        raise ValueError("distance must be positive")
    return seconds / km


def pace_text(seconds: float, km: float) -> str:
    """Pace as "4:15/km"."""
    return f"{format_time(pace_per_km(seconds, km))}/km"


def speed_kmh(seconds: float, km: float) -> float:
    """Average speed in km/h."""
    return km / (seconds / 3600.0)


def riegel(seconds: float, km_done: float, km_target: float, exponent: float = 1.06) -> float:
    """Predict a finish time over another distance (Riegel's formula).

    This is a rough estimate, best over distances within a factor of two of
    the one you raced. It assumes the same training and the same day.
    """
    if km_done <= 0 or km_target <= 0:
        raise ValueError("distances must be positive")
    return seconds * (km_target / km_done) ** exponent


def splits(seconds: float, km: float, unit_km: float = 1.0) -> list[dict]:
    """Even-pace splits for a run of ``km`` kilometres.

    Returns one entry per unit (the last one may be shorter) with the split
    time, the elapsed time and both formatted.
    """
    if km <= 0:
        raise ValueError("distance must be positive")
    if unit_km <= 0:
        raise ValueError("split unit must be positive")
    pace = seconds / km
    out: list[dict] = []
    done = 0.0
    elapsed = 0.0
    while km - done > 1e-9:
        step = min(unit_km, km - done)
        step_time = step * pace
        done += step
        elapsed += step_time
        out.append(
            {
                "unit_km": round(step, 3),
                "split_s": round(step_time, 1),
                "elapsed_s": round(elapsed, 1),
                "split": format_time(step_time),
                "elapsed": format_time(elapsed),
            }
        )
    return out


def even_pace_gap(seconds: float, km: float) -> str:
    """The pace to hold for an even split, as a short line."""
    return f"{format_time(pace_per_km(seconds, km))}/km for {km:g} km, {format_time(seconds)}"


def distance_covered(seconds: float, pace_s_per_km: float) -> float:
    """How far a given pace covers in a given time."""
    if pace_s_per_km <= 0:
        raise ValueError("pace must be positive")
    return seconds / pace_s_per_km


def age_graded_percent(seconds: float, age_best_seconds: float) -> float:
    """Simple age-grading: your time as a percentage of the age best.

    Kept deliberately plain: it is only as good as the age-best time you
    pass in. Real age grading needs a full standard table.
    """
    if age_best_seconds <= 0:
        raise ValueError("age best must be positive")
    return 100.0 * age_best_seconds / seconds
