# Nine stadiums. One pitch.

Zeel Patel, a researcher · 28 December 2026 · Independent data check

[Open the map](index.html) · [Shareable chart](cover.png) · [Page evidence](coordinates.csv) · [Revision records](revisions.csv)

On nine stadium pages in Japanese Wikipedia the stadium map and the coordinate link send readers to different cities. The map markers range from Jerez to St Petersburg. All nine coordinate links resolve to a point inside the playing field of Estadio Ramón Sánchez-Pizjuán in Seville. A second cluster on Chinese Wikipedia connects three stadiums with one point in Sydney. Stadium Australia is the correctly located comparison.

These are dated observations. A page may already have been repaired. Please check the current version before suggesting any changes.

## A one-minute check

1. Open [Wembley Stadium in Japanese, revision 110350755](https://ja.wikipedia.org/w/index.php?oldid=110350755). Compare the map of London with the coordinate link in the field labelled 位置.
2. The link gives 37°23′2.63″ N, 5°58′13.80″ W. Its region code is GB. The position is [on the pitch in Seville](https://www.openstreetmap.org/?mlat=37.38406389&mlon=-5.97050000#map=18/37.38406389/-5.97050000). The map marker at [Wembley](https://www.openstreetmap.org/?mlat=51.55555556&mlon=-0.27944444#map=16/51.55555556/-0.27944444) is about 1,638 km away.
3. Check the [change on 2 May 2023](https://ja.wikipedia.org/w/index.php?diff=95029172&oldid=94795380). Compare a second stadium, for example [Munich’s Allianz Arena](https://ja.wikipedia.org/w/index.php?oldid=109745086). Its marker is different. Its coordinate numbers are identical.
4. In [the Amsterdam Olympic Stadium article](https://zh.wikipedia.org/w/index.php?oldid=90601076), the Chinese coordinate link sits near the title. The link points to [Sydney](https://www.openstreetmap.org/way/119388916), approximately 16,636 km from the map marker.

A revision link preserves the text at that moment. Templates, map overlays and linked data can change independently. The [saved table](coordinates.csv) preserves the observed pages, map coordinates, link parameters, timestamps, source line numbers, Wikidata revision links and per-page verdicts. Source line numbers count from one. Some layouts place the coordinate link near the title, in the infobox, or in both places.

## What an editor can do

Use the live article link and check for any recent repair. The values in `map_lat` and `map_lon` are comparison points from the map markers. They match the corresponding Wikidata coordinates at capture. They are candidates for review, with no claim of metre-level survey accuracy. Check the stated venue and its footprint against an independent map or local venue authority before editing. If the old coordinate template survives, replace the misplaced numbers or use the local project’s preferred method for reading a verified coordinate. Review the region tag too. Preview the result. Compare the map, the coordinate link and the primary Earth coordinate.

Take special care with a site that has changed over time. The page about [La Romareda](https://www.realzaragoza.com/la-romareda) describes the stadium in Zaragoza. A temporary match venue elsewhere should not silently replace it. The Sydney comparison row needs no repair on this evidence.

## How the sample was found

A preliminary comparison matched selected landmark pages by Wikidata item across language editions and ranked distances from typical coordinates. Two stadium outliers prompted a search for other pages with the same primary Earth points. These are selected cases. They cannot establish the prevalence of this problem, how many users followed any link, how a coordinate was introduced or whether anyone found it earlier.

The 1 December 2026 [Japanese](https://dumps.wikimedia.org/jawiki/20261201/jawiki-20261201-geo_tags.sql.gz) and [Chinese](https://dumps.wikimedia.org/zhwiki/20261201/zhwiki-20261201-geo_tags.sql.gz) geographic tables give nine and three rows respectively at the two selected pairs, to eight decimal places. The [GeoData extension](https://www.mediawiki.org/wiki/Extension:GeoData) exposes these primary coordinates through the MediaWiki API. The later live check used article source, rendered GeoHack links, map overlay points and the corresponding Wikidata records. The 12 rows agree with the article-coordinate service at the displayed precision. All nine Japanese locations occur in the infobox. The Chinese point appears in page-level coordinate links.

I used the haversine formula with radius 6,371.0088 km. The chart connects each pair with a straight line on a regional map. Distances are spherical estimates between two points on each page. In the Sydney check the roughly 14 m difference falls within one stadium. The other eleven pairs are separated by at least 78 km.

## What the dates mean

The [revision list](revisions.csv) contains 972 public source texts checked by ID, represented by their revision numbers, times and a one-bit result. It contains no article bodies. The test strips whitespace, ignores case and looks for the specific degrees, minutes, seconds and hemisphere sequence of the shared coordinate. It accepts a trailing zero on the final seconds. A site can describe a point in more than one notation. The date is the first observed match to this pattern in the retrievable revisions. An old text match cannot establish how its map rendered years ago.

The identical Sydney numbers appear on the [Sydney page on 28 July 2008](https://zh.wikipedia.org/w/index.php?oldid=7598180), in [Amsterdam’s first revision on 26 August](https://zh.wikipedia.org/w/index.php?oldid=7907257) at 09:20 UTC and on [Melbourne’s page](https://zh.wikipedia.org/w/index.php?diff=7908723&oldid=7908127) at 12:10 UTC the same day. The Japanese matching sequences first appear between 22 March and 16 September 2023. Each date in the table links to a public change or first revision.

## Recalculate

Use Python 3.10 or later. The first two commands use the frozen files and the standard library. The others are optional.

```sh
python3 replay.py
python3 fields.py
python3 replay.py --dumps /path/to/december-dumps
python3 replay.py --live
python3 replay.py --history
```

The dump check accepts the two compressed archives named above and checks their SHA-256 digests. Public dumps rotate. The live option reports the current primary coordinate and article revision. The history option retrieves the listed revisions from Wikipedia in batches, checks the source text again and discards it. A revision can become unavailable or a service can apply a rate limit. These network checks do not replace visual review of a current page. The offline check verifies arithmetic and internal consistency.

## Sources and credit

- Article histories, local titles and coordinate labels are from [Japanese Wikipedia](https://ja.wikipedia.org/) and [Chinese Wikipedia](https://zh.wikipedia.org/) contributors. Use the revision links in the CSV for each page and its history. [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) applies to Wikipedia text. Factual coordinate comparisons and time offsets have been computed from the cited data.
- Item identities and reference positions come from [Wikidata](https://www.wikidata.org/wiki/Wikidata:Licensing) under CC0. The page map and the Wikidata position may share a source. They do not provide two independent confirmations.
- The separate [field geometry file](fields.json) contains four simplified records from [OpenStreetMap](https://www.openstreetmap.org/copyright), © OpenStreetMap contributors, under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). Geometry is retained and unrelated tags removed. The OpenStreetMap snapshot used here is dated 28 December 2026 at 09:41 UTC. The [footprint check](fields.py) uses point-in-polygon tests on the [Seville stadium](https://www.openstreetmap.org/way/22742138), its [pitch](https://www.openstreetmap.org/way/22742144), [Stadium Australia](https://www.openstreetmap.org/way/4385777) and its [field](https://www.openstreetmap.org/way/119388916). The clearance estimates are planar approximations to the edges in that snapshot.
- The interactive chart uses clipped, simplified 1:50m land outlines from [Natural Earth](https://www.naturalearthdata.com/about/terms-of-use/), public domain. The analysis and presentation used AI assistance for code, source checks and drafting. The work is independent of Wikimedia, the stadiums and sporting bodies.
