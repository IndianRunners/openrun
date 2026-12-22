"""Command line: python3 -m openrun <command>

Commands
  pace     pace, speed and splits for a time over a distance
  predict  predict a finish time over another distance
  gpx      measure and split a GPX track
  results  rank a race results CSV
  races    check and filter a race calendar JSON file
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date

from . import gpx as gpx_module
from . import pace as pace_module
from . import races as races_module
from . import results as results_module


def _print_table(header: list[str], rows: list[list[str]]) -> None:
    widths = [len(title) for title in header]
    for row in rows:
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], len(str(cell)))
    line = "  ".join(title.ljust(widths[index]) for index, title in enumerate(header))
    print(line)
    print("  ".join("-" * width for width in widths))
    for row in rows:
        print("  ".join(str(cell).ljust(widths[index]) for index, cell in enumerate(row)))


def cmd_pace(args: argparse.Namespace) -> int:
    seconds = pace_module.parse_time(args.time)
    km = pace_module.parse_distance(args.distance)
    split_rows = pace_module.splits(seconds, km, pace_module.parse_distance(args.split) if args.split else 1.0)
    if args.json:
        print(
            json.dumps(
                {
                    "distance_km": km,
                    "time": pace_module.format_time(seconds),
                    "pace_per_km": pace_module.pace_text(seconds, km),
                    "speed_kmh": round(pace_module.speed_kmh(seconds, km), 2),
                    "splits": split_rows,
                },
                indent=2,
            )
        )
        return 0
    print(f"{km:g} km in {pace_module.format_time(seconds)}")
    print(f"pace  {pace_module.pace_text(seconds, km)}")
    print(f"speed {pace_module.speed_kmh(seconds, km):.2f} km/h")
    print()
    _print_table(
        ["split", "time", "elapsed"],
        [[row["unit_km"], row["split"], row["elapsed"]] for row in split_rows],
    )
    return 0


def cmd_predict(args: argparse.Namespace) -> int:
    seconds = pace_module.parse_time(args.time)
    from_km = pace_module.parse_distance(args.from_distance)
    to_km = pace_module.parse_distance(args.to_distance)
    predicted = pace_module.riegel(seconds, from_km, to_km, args.exponent)
    if args.json:
        print(
            json.dumps(
                {
                    "from": {"distance_km": from_km, "time": pace_module.format_time(seconds)},
                    "to": {
                        "distance_km": to_km,
                        "time": pace_module.format_time(predicted),
                        "pace_per_km": pace_module.pace_text(predicted, to_km),
                    },
                    "exponent": args.exponent,
                },
                indent=2,
            )
        )
        return 0
    print(f"{pace_module.format_time(seconds)} over {from_km:g} km")
    print(
        f"predicts {pace_module.format_time(predicted)} over {to_km:g} km "
        f"({pace_module.pace_text(predicted, to_km)})"
    )
    print("A prediction, not a promise: same training, same day, same course type.")
    return 0


def cmd_gpx(args: argparse.Namespace) -> int:
    summary = gpx_module.summarise(args.path, max_gap_s=args.max_gap)
    if args.json:
        print(json.dumps(summary, indent=2))
        return 0
    print(f"{summary['file']}")
    print(f"  distance   {summary['distance_km']:.2f} km")
    print(f"  climb      {summary['elevation_gain_m']:g} m")
    print(f"  time       {summary['duration']} (moving {summary['moving']})")
    print(f"  pace       {summary['avg_pace']}")
    print(f"  points     {summary['points']}")
    if summary["splits"]:
        print()
        _print_table(
            ["km", "split", "elapsed"],
            [[row["km"], row["split"], row["elapsed"]] for row in summary["splits"]],
        )
    return 0


def cmd_results(args: argparse.Namespace) -> int:
    rows, summary = results_module.load_and_rank(args.path)
    if args.json:
        print(json.dumps({"summary": summary, "results": results_module.as_rows(rows)}, indent=2))
        return 0
    print(f"{summary['entries']} entries, {summary['finishers']} finishers")
    if "fastest" in summary:
        print(f"fastest {summary['fastest']} ({summary['fastest_name']}), median {summary['median']}")
    print()
    _print_table(
        ["#", "bib", "name", "cat", "chip", "cat#"],
        [
            [
                row["overall"] or "-",
                row["bib"],
                row["name"],
                row["category"] or "-",
                row["chip_time"] or row["status"],
                row["category_rank"] or "-",
            ]
            for row in sorted(
                results_module.as_rows(rows),
                key=lambda row: (row["overall"] is None, row["overall"] or 0),
            )
        ],
    )
    return 0


def cmd_races(args: argparse.Namespace) -> int:
    races = races_module.load(args.path)
    problems = races_module.validate(races, args.schema)
    today = date.fromisoformat(args.today) if args.today else date.today()
    picked = races_module.upcoming(races, today=today, within_days=args.within)
    repeats = races_module.duplicates(races)
    if args.json:
        print(
            json.dumps(
                {
                    "races": len(races),
                    "problems": problems,
                    "duplicates": [[first.get("id"), second.get("id")] for first, second in repeats],
                    "upcoming": picked,
                },
                indent=2,
            )
        )
        return 0 if not problems else 1
    print(f"{len(races)} races in {args.path}, {len(picked)} in the next {args.within} days")
    if picked:
        print()
        _print_table(
            ["date", "days", "race", "city", "distances"],
            [
                [
                    race["date"],
                    races_module.days_until(race, today),
                    race["name"],
                    race.get("city", ""),
                    "/".join(f"{distance:g}" for distance in race.get("distances", [])),
                ]
                for race in picked
            ],
        )
    if repeats:
        print()
        print("possible duplicates:")
        for first, second in repeats:
            print(f"  {first.get('id')} and {second.get('id')} ({first.get('name')}, {first.get('date')})")
    if problems:
        print()
        print("problems:")
        for problem in problems:
            print(f"  {problem}")
        return 1
    print()
    print("no problems: every race matches schema/race.json")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="openrun", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    pace = sub.add_parser("pace", help="pace, speed and splits")
    pace.add_argument("--time", required=True, help='finish time, e.g. "42:30"')
    pace.add_argument("--distance", required=True, help='distance, e.g. "10k" or "21.1"')
    pace.add_argument("--split", default=None, help='split unit, e.g. "1k" (default) or "5k"')
    pace.add_argument("--json", action="store_true")
    pace.set_defaults(func=cmd_pace)

    predict = sub.add_parser("predict", help="predict a finish time")
    predict.add_argument("--time", required=True)
    predict.add_argument("--from", dest="from_distance", required=True, help='known distance, e.g. "10k"')
    predict.add_argument("--to", dest="to_distance", required=True, help='target distance, e.g. "hm"')
    predict.add_argument("--exponent", type=float, default=1.06)
    predict.add_argument("--json", action="store_true")
    predict.set_defaults(func=cmd_predict)

    gpx = sub.add_parser("gpx", help="measure a GPX track")
    gpx.add_argument("path")
    gpx.add_argument("--max-gap", type=float, default=60.0, help="seconds before a gap counts as stopped")
    gpx.add_argument("--json", action="store_true")
    gpx.set_defaults(func=cmd_gpx)

    results = sub.add_parser("results", help="rank a results CSV")
    results.add_argument("path")
    results.add_argument("--json", action="store_true")
    results.set_defaults(func=cmd_results)

    races = sub.add_parser("races", help="check and filter a race calendar")
    races.add_argument("path")
    races.add_argument("--within", type=int, default=90, help="days ahead to list")
    races.add_argument("--today", default=None, help="YYYY-MM-DD, defaults to today")
    races.add_argument("--schema", default=None, help="path to a race schema")
    races.add_argument("--json", action="store_true")
    races.set_defaults(func=cmd_races)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
