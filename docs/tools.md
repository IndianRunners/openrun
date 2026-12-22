# Tools

Five commands, one small library, no dependencies beyond Python 3.9 or newer.

```bash
git clone https://github.com/IndianRunners/openrun
cd openrun
python3 -m openrun --help
python3 -m unittest discover -s tests
```

Nothing to install. No virtualenv, no packages, no network.

## pace

Pace, speed and splits for a time over a distance.

```bash
python3 -m openrun pace --time 42:30 --distance 10k
```

```
10 km in 42:30
pace  4:15/km
speed 14.12 km/h

split  time  elapsed
-----  ----  -------
1.0    4:15  4:15
...
10.0   4:15  42:30
```

Accepts `10k`, `21.1`, `42195m`, `13.1mi`, `hm`, `fm`. Splits default to 1 km;
use `--split 5k` for 5 km blocks. `--json` for machine-readable output.

## predict

Predict a finish time over another distance, using Riegel's formula.

```bash
python3 -m openrun predict --time 42:30 --from 10k --to hm
```

```
42:30 over 10 km
predicts 1:33:46 over 21.0975 km (4:27/km)
```

It is a prediction, not a promise. It is most useful between distances within
a factor of two, and least useful for a marathon predicted from a 5K.

## gpx

Measure a GPX track.

```bash
python3 -m openrun gpx examples/sample.gpx
```

```
sample.gpx
  distance   4.99 km
  climb      14.7 m
  time       29:57 (moving 29:57)
  pace       6:00/km
  points     181
```

- Distance uses the haversine formula between points.
- Climb counts a rise only once it is 2 m above the lowest point since the last climb, so GPS noise does not inflate it. Change the threshold in code if you have a barometric watch.
- Moving time ignores gaps longer than 60 seconds (`--max-gap` to change it).
- Splits interpolate each kilometre crossing, so sparse points still give honest splits.

`--json` gives the whole summary as one object.

## results

Rank a results CSV.

```bash
python3 -m openrun results examples/results-10k.csv
```

The CSV needs `bib`, `name` and `chip_time`. Optional columns: `gender`,
`age`, `category`, `gun_time`, `status` (FINISHED, DNF, DNS, DSQ).

It adds overall, gender and category placings, sorts the table by finish time,
and refuses a file with a duplicate bib. `--json` returns the ranked rows plus
a summary: entries, starters, finishers, fastest, slowest, median.

## races

Check and filter a race calendar.

```bash
python3 -m openrun races examples/races.json --within 120
```

Validates every entry against [schema/race.json](../schema/race.json), catches
duplicate ids, catches a registration date after the race, and lists what is
coming up. Exits 1 if there are problems, so it can be used as a check in a
pipeline. `--today YYYY-MM-DD` makes the window deterministic.

## The library

Every command is a thin wrapper over a module you can import:

```python
from openrun import pace, gpx, results, races

pace.riegel(pace.parse_time("42:30"), 10, 21.0975)   # 5626.0 seconds
gpx.summarise("examples/sample.gpx")["distance_km"]  # 4.992
rows, summary = results.load_and_rank("examples/results-10k.csv")
races.upcoming(races.load("examples/races.json"), within_days=90)
```

Useful if you are building a club site, a results page or a training log and
do not want to re-derive the same arithmetic.

## What is not here yet

Deliberately, because each one needs a decision rather than more code:

- FIT file parsing. GPX is the safe export from every watch; FIT needs a parser worth maintaining.
- Route planning and maps. Other tools do this well.
- Age grading. It needs a full standard table, and a wrong table is worse than none.
- Anything that needs an account or a server. This repo stays a library.

If you want one of these, open an issue with how you would use it.
