# Data for You've Been Flocked!

Map data for the app You've Been Flocked!, which alerts drivers in the United States to mapped
plate-reading cameras and shows ways around them. The app loads a state from here when its user
asks for it. There is no server behind it and nobody is counted.

The data here is made from [OpenStreetMap](https://www.openstreetmap.org/copyright).
**© OpenStreetMap contributors, Open Database License 1.0** (see `LICENSE-DATA`). If you use it, say so,
and keep what you make from it under the same licence.

## What is here
- **Releases named `data-<date>`**: for each state its roads, map, places and cameras, on the date of the map. The source is Geofabrik's extract of the United States; Puerto Rico and the Virgin Islands are not in it.
- **Releases named `cameras-<date>`**: every mapped plate reader in the United States and on Bonaire, made anew every Sunday. When the map service
  does not answer it is asked again after 10 minutes, three times in all.
- **Releases named `search-<date>`**: for each state its house numbers, `<state>.addresses.sqlite.gz`, so that an address can be
  found without the internet. This is not made from OpenStreetMap: it is made from what the U.S. Census Bureau (TIGER/Line 2026,
  Address Range Features, and the 2026 Gazetteer) and the U.S. Department of Transportation (National Address Database,
  release 24, compiled 2026-09-30) give to everyone, and from the address points of Sacramento and Napa Counties, Los Angeles,
  San Francisco, Miami-Dade County, Ada County and New Orleans, which these give away as public domain. **It is in the public
  domain**, and the ODbL below is not about it. A range holds the numbers a stretch of road can have; it is no proof that a
  house stands there. The release `search-index` holds `search.json`: which files there are, their sizes and SHA-256.
- **`index.json`**: which states there are, how large, and the SHA-256 of every file. The release named
  `index` holds the same file for the app.

| File of a state | What it is |
|---|---|
| `tiles.tar` | road tiles for the [Valhalla](https://github.com/valhalla/valhalla) routing engine, one build for the whole country, so states fit together |
| `map.pmtiles` | the map picture to zoom 14, Shortbread layout, made with [Planetiler](https://github.com/onthegomap/planetiler) |
| `places.sqlite` | towns, streets, mapped house numbers and named places, for searching without the internet |
| `cameras.json` | the state's mapped plate readers |
| `pack.json` | date, sizes, checksums, counts and the state's border |

Files over 1.9 GB come in parts; put them together in order. Files ending in `.gz` are compressed.

## A camera is missing or wrong
Mend it on OpenStreetMap: a point tagged `man_made=surveillance` and `surveillance:type=ALPR`. It is
in the next Sunday's list. The map is never complete, so no camera in the list does not mean no camera.

The data is under the ODbL, but for the house numbers, which are in the public domain. The script is © You've Been Flocked!, all rights reserved.
