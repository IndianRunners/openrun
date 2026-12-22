# The data model

Three records. Everything else in running data is one of these three, or a
detail hanging off them.

| Record | Answers | Schema |
| --- | --- | --- |
| Race | What is happening, when, where, how far, where to enter | [schema/race.json](../schema/race.json) |
| Run | What you actually did, on a given day | [schema/run.json](../schema/run.json) |
| Result | How a race went, for one person | [schema/result.json](../schema/result.json) |

Each is plain JSON. No database, no IDs from a service, no accounts.

## Why these three

A calendar needs a race. A training log needs a run. A results page needs a
result. Almost every running tool in the world is a view over one or more of
these, and most of them invent a slightly different shape for the same thing,
which is why nothing can be joined up.

The shapes here are deliberately small. Small enough that a club can fill one
in by hand, and complete enough that a site can be built on it.

## Race

```json
{
  "id": "pune-riverside-10k",
  "name": "Pune Riverside 10K",
  "date": "2027-01-17",
  "city": "Pune",
  "state": "Maharashtra",
  "distances": [5, 10],
  "url": "https://example.com/pune-riverside-10k",
  "registration_closes": "2027-01-05",
  "source": "organiser page"
}
```

Rules that matter:

- `id` is a slug, unique in a calendar, and never reused for a different race. It is the join key.
- `date` is race day, `YYYY-MM-DD`, in India Standard Time.
- `distances` are kilometres as numbers, so 21.0975 and 42.195 are exact rather than rounded strings.
- `url` points at the organiser's own page, not an aggregator. If the organiser page dies, keep the record and note it.
- `registration_closes` is optional and must not be after `date`. The checker enforces that.

## Run

```json
{
  "date": "2026-12-20",
  "start_time": "06:00",
  "distance_km": 4.992,
  "duration_s": 1797,
  "elevation_gain_m": 14.7,
  "run_type": "easy",
  "route_gpx": "examples/sample.gpx",
  "source": "watch",
  "privacy": {"hide_start_m": 200}
}
```

Rules that matter:

- Distance in kilometres, duration in seconds. One unit each, no strings.
- `run_type` is a closed list, so a club can group runs without guessing at free text.
- A run can point at a GPX file, but the numbers stand on their own if the file is gone.
- `privacy.hide_start_m` exists because a shared route leaks where you live.

## Result

```json
{
  "overall": 1,
  "gender_rank": 1,
  "category_rank": 1,
  "bib": "1120",
  "name": "Arjun Kulkarni",
  "gender": "M",
  "category": "M18-34",
  "chip_time": "36:58",
  "status": "FINISHED"
}
```

Rules that matter:

- `status` is FINISHED, DNF (started, did not finish), DNS (did not start) or DSQ. No blank states.
- Ranks are null for anyone who did not finish, never zero.
- `chip_time` is the official chip time. Gun time is not in this record on purpose: it is a race-level fact, not a runner-level one.
- Category is a string as the organiser published it, because Indian races do not agree on age bands.

## Checking a file

```bash
python3 -m openrun races examples/races.json
```

That validates every race against the schema, checks for duplicate ids and for
a registration date after the race itself, and lists what is coming up.

## Extending without breaking

- Every schema sets `additionalProperties: true`. Add fields freely; do not rename or repurpose an existing one.
- New required fields are a breaking change. Do not add them to a schema that people already write against; add an optional field and a note.
- Units are in the field names (`distance_km`, `duration_s`, `elevation_gain_m`) so nothing has to guess.

## Where these records go

- **RunCal** keeps the calendar and the reminders, and could write races in this shape.
- **MarathonIndia** reads organiser pages and keeps the wider race data.
- **PuneRunners** needs runs, routes and club sessions.
- **DaudIndia** explains the words.

None of them has to adopt this. But if two of them do, the same race can be
matched across both, and a runner can carry a result from a timing agency into
their own log without retyping it.
