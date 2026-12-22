# Timing and data

Running produces numbers. The useful ones are few.

## Chip time and gun time

At a chip-timed race you get two times:

- **Gun time:** from the starting gun to the finish line.
- **Chip time:** from the moment you cross the start mat to the moment you cross the finish mat.

Chip time is your time. In a big race with a crowded start, the gap between
the two can be several minutes, and only one of them is about you.

## How chip timing works

A timing mat at the start and finish reads a passive chip, either built into
the bib or on a tag on your shoe. Bigger races add mats at 5K, 10K and the
half, which gives you official splits. If you do not cross a mat, you do not
get a split, and if you miss the finish mat you can finish with no time at
all. Do not fold the bib, and do not cover the chip with a jacket or a
belt bag.

## Results

Results usually appear on the timing agency's site within hours, marked
provisional, then become final after a protest window. Common formats:

- A searchable web page per race.
- A downloadable spreadsheet (CSV or XLSX).
- A PDF of category-wise placings.

Agencies such as Sportstimings cover many Indian races. Their terms generally
do not allow automated scraping, so if you want to build something on results,
ask them first.

The CSV is the useful format. `python3 -m openrun results file.csv` ranks one:
overall, gender and category placings, and a summary. See [tools.md](tools.md).

## What your watch records

- **GPX:** points and times. The universal format, readable by everything.
- **FIT:** the watch-native format with laps, heart rate, cadence and more. Needs a parser; GPX is the safe export.
- **Splits:** per-kilometre or per-mile times. Auto-laps at 1 km are the most useful default.

`python3 -m openrun gpx run.gpx` gives distance, climb, moving time, pace and
kilometre splits from a GPX file.

## Strava and the rest

Strava, Garmin Connect and the rest are good at storing and showing runs.
Two things to know:

- **Segments are not official.** A Strava segment is a leaderboard among people who happened to run there with a watch. Race results are official; segments are fun.
- **Your data is yours, but it lives on their servers.** Export your history once a year. A GPX per run plus a spreadsheet of results is a complete backup and takes minutes.

## Privacy

Route data shows where you live, when you are out, and when your house is
empty. Default to private, trim the start and end of routes you share, and
turn off public heatmaps if you run from home. The run record in
[data-model.md](data-model.md) has a field for exactly this.

## What is worth measuring

- **Weekly time on feet**, and how it changed from last week.
- **Easy pace at a fixed heart rate or effort**, month to month. It improves slowly and honestly.
- **Race results**, because they are the only measurement with no excuses.

Everything else, including most of what a watch will show you, is noise
until those three are consistent.
