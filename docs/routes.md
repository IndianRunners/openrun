# Routes

A route is where the run happens, and in an Indian city the route decides
more about a run than the training plan does.

## What makes a good route

- **A safe start.** Somewhere you can stand at 5:30am without being in traffic, with a toilet and water nearby.
- **Few crossings.** Every road crossing is a place to stop, and a place to get hurt.
- **A loop or an out-and-back you know.** Loops are easier to bail from; out-and-backs are easier to extend.
- **Shade, if it is hot.** A tree-lined road is worth 30 seconds per kilometre in May.
- **Water.** A tap, a shop, a club water point. In summer, plan a refill every 5 km.
- **Light.** For early runs, street lights matter more than scenery.

## Measuring a route

- A watch or phone GPS is accurate to a few metres per point, good enough for a route, not good enough to argue about a personal best.
- Official race distances are measured along the racing line by a certified measurer. Your watch will read slightly long on a certified course, because you did not run the exact line.
- If you plan a route on a map, the distance is a plan, not a measurement. Run it once and check.

## GPX: the one format worth knowing

GPX is a plain text file of points (latitude, longitude, elevation, time). It
is what watches, phones and route planners export, and it is readable without
any special software.

`python3 -m openrun gpx your-run.gpx` measures one: distance, climb, moving
time, pace and kilometre splits. It uses the haversine formula on the points
and interpolates each kilometre crossing, so the splits are honest even when
points are sparse.

## Sharing a route without sharing your home

A GPX file starts where you started, which is often your gate. Two habits:

- Trim the first and last few hundred metres before sharing, or start the watch a street away.
- Keep private runs private. Most apps let you hide the start and end of a route; use it.

The run record in [data-model.md](data-model.md) carries a `privacy.hide_start_m`
field for exactly this.

## Running on Indian roads

- **Run facing traffic** where there is no footpath, so you can see what is coming.
- **Assume nothing about footpaths.** They end, they have holes, they have two-wheelers parked on them. Step down deliberately.
- **Be visible before sunrise.** A light or a reflective vest is not optional on a fast road at 5:30am.
- **Stray dogs** are a real hazard. Slow down, do not sprint past, keep to the middle of the road if it is safe, and know which stretches have packs.
- **Monsoon:** wet roads hide potholes, and painted surfaces are slippery. Shorten your stride and pick routes with drainage.
- **Crossings:** use the footbridge or the signal, even if it costs 60 seconds. Runners lose more time to injuries than to crossings.

## Route ideas by type

- **City loop:** 4 to 8 km around a park or a river, repeated. Good for weekday runs.
- **Long run out-and-back:** 10 to 20 km on one road with a water stop at the turn.
- **Hill route:** a climb of 100 to 300 m for strength. Walk the steep parts if you need to.
- **Trail:** for the Western Ghats and the green pockets around cities, best in the weeks after the monsoon ends.
