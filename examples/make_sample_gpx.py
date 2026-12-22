"""Write examples/sample.gpx.

The track is synthetic: an ellipse of about 5 km in Pune, run at a steady
6:00/km, with a gentle made-up climb. It exists so the tools have something
real to read, and so anyone can regenerate it and see the numbers again.

    python3 examples/make_sample_gpx.py
"""

import math
import os
from datetime import datetime, timedelta, timezone

LAT0, LON0 = 18.5515, 73.9400  # Pune, near Kharadi
A_M, B_M = 890.0, 695.0        # semi-axes of the ellipse, metres
POINTS = 180
TOTAL_TIME_S = 1800.0          # 5 km at 6:00/km
START = datetime(2026, 12, 20, 0, 30, tzinfo=timezone.utc)  # 06:00 IST
M_PER_DEG_LAT = 111320.0


def point(angle):
    x = A_M * math.cos(angle)
    y = B_M * math.sin(angle)
    lat = LAT0 + y / M_PER_DEG_LAT
    lon = LON0 + x / (M_PER_DEG_LAT * math.cos(math.radians(LAT0)))
    ele = 560.0 + 2.5 * math.sin(3 * angle) + 1.2 * math.cos(5 * angle)
    return lat, lon, ele


def haversine(lat1, lon1, lat2, lon2):
    radius = 6371008.8
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(h)))


def main():
    coords = [point(2 * math.pi * i / POINTS) for i in range(POINTS + 1)]
    distance = 0.0
    lines = []
    previous = None
    for lat, lon, ele in coords:
        if previous is not None:
            distance += haversine(previous[0], previous[1], lat, lon)
        previous = (lat, lon)
        when = START + timedelta(seconds=TOTAL_TIME_S * distance / 5000.0)
        lines.append(
            "      <trkpt lat=\"{:.6f}\" lon=\"{:.6f}\">\n"
            "        <ele>{:.1f}</ele>\n"
            "        <time>{}</time>\n"
            "      </trkpt>".format(lat, lon, ele, when.strftime("%Y-%m-%dT%H:%M:%SZ"))
        )
    body = "\n".join(lines)
    document = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<gpx version="1.1" creator="openrun sample" xmlns="http://www.topografix.com/GPX/1/1">\n'
        "  <metadata>\n"
        "    <name>Sample 5K loop, Pune</name>\n"
        "    <desc>Synthetic example track. Not a real run.</desc>\n"
        "  </metadata>\n"
        "  <trk>\n"
        "    <name>Sample 5K loop</name>\n"
        "    <trkseg>\n"
        + body
        + "\n    </trkseg>\n  </trk>\n</gpx>\n"
    )
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sample.gpx")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(document)
    print(f"wrote {path}: {len(coords)} points, {distance / 1000:.3f} km")


if __name__ == "__main__":
    main()
