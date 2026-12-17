VICTORIA II GLOBE  (step 46)
============================

A separate, from-scratch 3D globe for your campaign saves. The analyzer only produces a data file; this page opens it.

TO USE
  1. Double-click  vic2globe.html  (Chrome / Edge / Firefox; no server, no install).
  2. Drop  campaign.vic2globe  on the page, or press "Choose file".
     campaign.vic2globe is made from your latest report (86 dates, 1830-07-01 to 1873-01-01).
  3. Drag to turn the globe, wheel to zoom, right-drag (or Ctrl-drag) to tilt.
     Click a province for its figures. Top bar: play / speed / date.  Bottom right: the date slider.
     Bottom left: the map modes and the "Colour opacity" slider.
     Gear (top right): nation names, province borders, railways, cities, province information, relief, clouds and
     night lights on and off, "Fine ground detail", relief height, and a fixed time of day instead of letting the sun
     follow the view.

  It needs internet for the base tiles (Sentinel-2 cloudless imagery from EOX, Terrarium elevation from AWS).
  Without it you still get the political map, borders, names and sea colouring on a dark globe.

WHAT CHANGED SINCE STEP 45
  * Broken rectangles when zooming in (your Champa picture). The most likely cause, and what I changed: the page asks for three
    kinds of tile at once (satellite, elevation for the terrain, elevation again for the relief shading and sea floor). When one
    of those requests failed even once (a busy server, a dropped connection, too many requests while you zoom fast) the failure
    was remembered for the rest of the session, so that rectangle stayed flat, unshaded or blurred, with a straight seam where
    its neighbours were fine. Now: a failed elevation tile is asked for again (up to 5 times, with growing pauses), a failure is
    never remembered, a tile that is really not there (HTTP 404/403: the data has holes) is told apart from one that failed,
    the relief and the sea wait for their elevation instead of drawing without it, the terrain mesh and every image layer ask
    again for a tile that did not arrive, and a satellite tile that cannot be had is made from the tile above it (worked up one
    step further) instead of leaving a hole. Tested here two ways with the stand-in tile server: (a) it failed the first two requests for every elevation tile: the
    picture came back identical to the clean run (terrain heights, every satellite level, the sea), only later (20-40 s in my slow
    software renderer, much less on a real machine); (b) it refused a whole satellite zoom level: every tile of it was then made
    from the tile above (the stand-in's tiles have little detail at that level, so it looked smooth there; the real
    imagery will carry more). I cannot see your real tiles, so if rectangles still show up, tell me the place and the zoom.
  * City names after conquest. The name shown for a city or town is looked up in the name-change tables of your data file (the
    ones your analyzer reads out of the saves: GFM renames by who holds the province). The lookup compared dates by position
    in the file's list, so a change dated between two of the file's dates, or one the list did not know, was never applied.
    It now compares real dates (year, month, day). This cannot invent names that the file does not have: a province that is
    renamed only inside the game (not recorded in the report's change tables) still shows its base name. If a conquered city
    still shows the old name after this, send me its name and the date; I can tell then whether the file lacks the change.
  * Macau and the other small provinces. I did not change the fit, and I want to say why. I measured it three ways: (1) town
    anchors: the game's city sprites are off by ~26 km (median) from the real towns with no pattern between neighbours;
    held-out towns are not predicted better by any local correction I tried (leave-one-out, with and without a gate for
    "neighbours agree"); (2) coast matching in 3-degree windows over the whole world: for most windows the best shift slides
    along a straight coast (the game's coast is too generalised to pin it), so there is no trustworthy correction; (3) tiny
    provinces: their centres are within ~10 km of the real town for the median one, but a handful (Macao, Hong Kong, Penang,
    Zanzibar, Shanghai...) are drawn 25-80 km from where the town is: the game's map itself has them in the wrong place, the
    province Macao is 15 pixels (about 25 times the real size) and sits in the Pearl River mouth. A local patch would be a
    hand-placed list of such provinces (about 40); I can do that if you tell me which ones matter. tools/winshift.mjs and
    tools/resid.mjs are the scripts of the measurements.

TO MAKE THE DATA FILE FOR ANOTHER SAVE
    python globe_export.py  "C:\path\to\my_report.html"
  Give the real path of a finished report from the analyzer (the .html it wrote), not the word "report.html".
  The .vic2globe is written next to it with the same name. (Optional: a second argument for another output name.)
  fit.json and towns.json (both included, picked up automatically) belong to the MAP (the mod): the map's placement on
  the Earth, and the real town for each province's city. Every save of this mod uses the same files. Needs numpy only.
  The viewer still opens older .vic2globe files; files without the real town places use the viewer's built-in table, and, for the oldest,
  there are no name changes. The file format is version 2; version 1 files still open, but then
  only the political mode and the lights from population are available.

HONEST LIMITS
  * I cannot reach the real tile servers from my sandbox. Everything was tested against a stand-in tile server that
    draws the same coast, with made-up woods and fields for the detail pass. So alignment, layering, picking, outlines,
    labels, the workers and the file:// build are verified, but I have NOT seen it on real Sentinel-2 / Terrarium tiles,
    nor on a real GPU (only a software renderer, far slower than your machine). How the fields, hedges and sea look on
    the real picture, and whether the colour rules sort real pixels as intended, is not something I have seen. If
    they look wrong, the gear switch turns them off.
  * The fields are made up. A 10 m picture does not hold the real ones, and nothing holds the field pattern of 1850. The
    satellite itself is of 2020: its towns, roads, motorways, solar farms and fields are still in it. I have not painted
    them out (that needs a model of what the land looked like then, and any rule I could write would also erase deserts
    and rock). The period feel here comes from the map colours, the names, the cities and the railways.
  * Field and wave sizes are laid out in Web Mercator metres, so they shrink toward the poles (at 60 N a field is half
    the size it is at the equator).
  * Rivers and lakes are what the satellite shows plus the coast data's lakes; I did not add the Global Surface Water
    map the reference uses. I also did not do its displacement fit on about 380 cities.
  * "The provinces are a bit off": the cities are now right, but the province outlines and borders still follow the same
    map -> Earth fit as before, so near a coast an outline can sit some kilometres off the satellite coastline (a few
    small provinces, 25-80 km: see "Macau" above). I tried
    refitting with the real town positions and with the coast. The game's city sprites are themselves off by up to ~30 km,
    so town anchors made places I held back worse, and the coast-only fit gave small gains but made going back and forth
    between map and Earth less consistent. I left the fit as it was. A real improvement needs hand-placed anchors.
  * Where the pointer lands is worked out from the real ground under it, mapped back to the game's map, so a pointer
    right at the shore picks the nearest land province; the sea is never picked.
  * City names are drawn over the country names where the two meet.
  * The country names lie on the ground at sea level: on mountains seen from a low slant they can sit a little off the relief. A very
    elongated territory (Egypt, Chile) is lettered at a steep slant at most, so it is read sideways rather than flat.
  * The outline snaps to the nearest shore within 60 km; where the game's coast is further from the real one than that (some island
    provinces) that stretch keeps the game's shape. Places where the real coast has narrow lagoons or inlets can show small kinks.
  * The close detail is made in a few background workers; the first view of a new place can take a moment longer than
    plain tiles. If a browser refuses workers, the same work is done in the page (slower, same result).
  * The relief shading is rebuilt when the sun has moved or the relief height changed and the view has rested for
    about half a second, so it can lag a moment behind a fast turn of the globe.
  * Night is dark on purpose; night lights are stylised, not data (the brightness curve and the 1830-1930 electrification
    timeline are my invention). "Output" is added up from quantised numbers in the file (about 2 % steps): a good map,
    not an accounting.
  * The map -> Earth fit was lifted from the old globe once and is shipped as fit.json. Another mod's map would need that
    fit worked out again; porting the fitter is not done.
  * The campaign data covers 1830-07-01 to 1873-01-01 only, because that is what the report holds.
  * Not in this version: search, flags. Not tested in Safari.

CONTENTS
  vic2globe.html          the app (6.4 MB, everything inside one file)
  campaign.vic2globe      your data (2.5 MB), with the real town places
  globe_export.py, fit.json, towns.json
  tools/extractfit.cjs    how fit.json was read out of the old globe (needs the old report + Playwright)
  source/                 app source and build scripts:  npm install;  node build_workers.mjs;  node build_app.mjs;  python3 make_app.py
                          (the result, dist/globe.html, is byte-identical to vic2globe.html)
                          source/src/detail.js is the ground detail, sea.js the sea (in workers), names.js the country names, hover.js the outline and click window

CREDITS (also in the page, bottom right)
  Imagery: Sentinel-2 cloudless by EOX IT Services (CC BY 4.0; contains modified Copernicus Sentinel data 2020)
  Elevation: Terrarium tiles (SRTM, GMTED, ETOPO1)    Coast: Natural Earth    Town places: GeoNames (CC BY 4.0)
  Type: Old Standard TT (SIL OFL 1.1; licence text in source/src/fonts/)    Engine: CesiumJS
