"""Read a GPX track and work out what it actually was.

GPX is what most watches and phones export, and what every route planner
writes. This module reads it, measures it and splits it, using nothing but
the standard library.
"""

from __future__ import annotations

import math
import os
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from .pace import format_time, pace_text

EARTH_RADIUS_M = 6371008.8


def _local(tag: str) -> str:
    """Element tag without its XML namespace."""
    return tag.rsplit("}", 1)[-1]


def parse_timestamp(text: str) -> datetime:
    """Parse a GPX time, which is ISO 8601 in UTC ("2026-12-20T00:30:00Z")."""
    text = text.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    stamp = datetime.fromisoformat(text)
    if stamp.tzinfo is None:
        stamp = stamp.replace(tzinfo=timezone.utc)
    return stamp


def load_points(path: str) -> list[dict]:
    """Read every trkpt in the file as {lat, lon, ele, time}."""
    root = ET.parse(path).getroot()
    points: list[dict] = []
    for element in root.iter():
        if _local(element.tag) != "trkpt":
            continue
        lat = element.get("lat")
        lon = element.get("lon")
        if lat is None or lon is None:
            continue
        point = {"lat": float(lat), "lon": float(lon), "ele": None, "time": None}
        for child in element:
            name = _local(child.tag)
            if name == "ele" and child.text:
                point["ele"] = float(child.text)
            elif name == "time" and child.text:
                point["time"] = parse_timestamp(child.text)
        points.append(point)
    if not points:
        raise ValueError(f"no track points in {path}")
    return points


def haversine_m(a: dict, b: dict) -> float:
    """Great-circle distance between two points, in metres."""
    lat1 = math.radians(a["lat"])
    lat2 = math.radians(b["lat"])
    dlat = lat2 - lat1
    dlon = math.radians(b["lon"] - a["lon"])
    h = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_M * math.asin(min(1.0, math.sqrt(h)))


def total_distance_m(points: list[dict]) -> float:
    """Distance along the track, in metres."""
    return sum(haversine_m(points[i - 1], points[i]) for i in range(1, len(points)))


def elevation_gain_m(points: list[dict], threshold_m: float = 2.0) -> float:
    """Total climbing, ignoring rises smaller than ``threshold_m``.

    The climb is measured from the last low point: a rise only counts once it
    has gone ``threshold_m`` above the lowest point since the last climb. That
    keeps GPS and barometer jitter out of the total without missing a long
    gentle climb made of many small rises.
    """
    gain = 0.0
    low = None
    high = None
    for point in points:
        ele = point.get("ele")
        if ele is None:
            continue
        if low is None:
            low = high = ele
            continue
        if ele < low:
            low = high = ele
        elif ele > high:
            high = ele
            if high - low >= threshold_m:
                gain += high - low
                low = high
    return gain


def moving_time_s(points: list[dict], max_gap_s: float = 60.0) -> float:
    """Time spent moving: gaps longer than ``max_gap_s`` count as stopped.

    A watch left running at a water stop or in a car should not turn into
    moving time.
    """
    timed = [p for p in points if p.get("time") is not None]
    total = 0.0
    for previous, current in zip(timed, timed[1:]):
        gap = (current["time"] - previous["time"]).total_seconds()
        if 0 <= gap <= max_gap_s:
            total += gap
    return total


def km_splits(points: list[dict], unit_m: float = 1000.0) -> list[dict]:
    """Split times every ``unit_m`` metres, interpolating the crossing point."""
    timed = [p for p in points if p.get("time") is not None]
    if len(timed) < 2:
        return []
    cumulative = [(0.0, timed[0]["time"])]
    distance = 0.0
    for previous, current in zip(timed, timed[1:]):
        distance += haversine_m(previous, current)
        cumulative.append((distance, current["time"]))

    start = cumulative[0][1]
    previous_mark = start
    target = unit_m
    splits: list[dict] = []
    for index in range(1, len(cumulative)):
        here_m, here_t = cumulative[index]
        back_m, back_t = cumulative[index - 1]
        while here_m >= target and here_m > back_m:
            fraction = (target - back_m) / (here_m - back_m)
            cross = back_t + (here_t - back_t) * fraction
            splits.append(
                {
                    "km": len(splits) + 1,
                    "split_s": round((cross - previous_mark).total_seconds(), 1),
                    "elapsed_s": round((cross - start).total_seconds(), 1),
                    "split": format_time((cross - previous_mark).total_seconds()),
                    "elapsed": format_time((cross - start).total_seconds()),
                }
            )
            previous_mark = cross
            target += unit_m

    last_m, last_t = cumulative[-1]
    if last_m - (target - unit_m) > 1.0 and last_t > previous_mark:
        splits.append(
            {
                "km": len(splits) + 1,
                "split_s": round((last_t - previous_mark).total_seconds(), 1),
                "elapsed_s": round((last_t - start).total_seconds(), 1),
                "split": format_time((last_t - previous_mark).total_seconds()),
                "elapsed": format_time((last_t - start).total_seconds()),
                "partial_km": round(last_m / 1000.0 - (target - unit_m) / 1000.0, 3),
            }
        )
    return splits


def summarise(path: str, max_gap_s: float = 60.0) -> dict:
    """Everything worth knowing about one GPX file, as a plain dict."""
    points = load_points(path)
    distance_m = total_distance_m(points)
    timed = [p for p in points if p.get("time") is not None]
    duration = None
    if len(timed) >= 2:
        duration = (timed[-1]["time"] - timed[0]["time"]).total_seconds()
    moving = moving_time_s(points, max_gap_s=max_gap_s) if duration is not None else None
    km = distance_m / 1000.0
    summary = {
        "file": os.path.basename(path),
        "points": len(points),
        "distance_km": round(km, 3),
        "elevation_gain_m": round(elevation_gain_m(points), 1),
        "start": timed[0]["time"].isoformat() if timed else None,
        "end": timed[-1]["time"].isoformat() if timed else None,
        "duration_s": round(duration, 1) if duration is not None else None,
        "duration": format_time(duration) if duration is not None else None,
        "moving_s": round(moving, 1) if moving is not None else None,
        "moving": format_time(moving) if moving is not None else None,
        "avg_pace": pace_text(duration, km) if duration and km > 0 else None,
        "splits": km_splits(points),
    }
    return summary
