step64 = two things on top of step63 (and so of everything since step55; this one package replaces them all):
  1. The plate's insets (the small windows for far-flung land of the country and its subjects) now carry the same figures as the main map: population, literacy, GDP... whichever layer and Values switch you have on, in both looks.
  2. A new tab, World > Web map: the whole world drawn like Google Maps / OSM (the web look of the plate), which you pan and zoom.
This step changes template.py only (the source modules are kept in step in tools/: atl_map.js, atl_page.js, atl_text.js, and the new tools/wmap.js). The scanner is the same as in step61.

WHAT TO DO: same as before - copy template.py, cargo build --release --manifest-path scanner/Cargo.toml, run the analyzer again (an old report.html keeps its old code, so it has neither the tab nor the inset figures). Scanner sources: only if you have not installed step61 yet (that one needs a rescan with --no-cache).

1. FIGURES ON THE INSETS
 - Each window shows the figure of the layer for the states it holds, the country's own and its subjects' (a puppet's states are counted from the puppet's own figures, so a colony shows the colony's, not the mother country's). Where the state is large enough the figure sits inside it (with its name above it when State names is on); a state too small for it gets the figure beside it, so its colour stays visible; a figure that fits nowhere is left out rather than written over another.
 - It follows the same switches as the main map: nothing is written unless a layer is chosen and Values is on (or State names for the names). No new setting.
 - Both looks (atlas serif, web sans), main plate unchanged (pixel-compared against the step63 render outside the windows).

2. THE WEB MAP TAB (World > Web map)
 - What it is: the whole world at the chosen save, drawn with the plate's web look: flat pale colours (the nations' own), grey lettering with white halos, purple dashed borders, light-blue sea with sea names, capitals and the most populous cities as dots with names, railways as grey lines with white dashes. It is not a map of tiles: the picture is drawn by the same code as the plates, re-drawn (and re-lettered) for each zoom, so names appear as you zoom in, as on an online map.
 - Use: scroll wheel or the + / - buttons to zoom (to 40x), drag to move, double-click to zoom on a point, the circular arrow goes back to the whole world. Hover a province for a tooltip (province, state, country, people, and the layer's figure); click it to pin the facts under the map, with the flag and an "Open this country" button that jumps to that country's page on the Population tab.
 - Own save picker and layer picker (the same statistics as the World tab: country ones colour whole countries, province ones colour provinces; the key sits in the corner). With a layer on and Values on, every country's name carries its figure under it where it fits (province layers: total or average per country, e.g. people added up, literacy averaged by population, output added up).
 - Switches: Names, Values, Cities, Railways, Provinces (faint province lines), Seas. Cities and capitals are more numerous the closer you are; railways appear from about 2x (grey, only between the big cities of each country, 16 biggest networks in view); province lines from about 3x.
 - Export view: saves exactly what is on screen (so zoom first to choose the area, or leave it on the whole world) as a PNG up to about 16,000 px wide with an information card, the key and a credit line, at the same ladder of fallbacks as the plate export. The whole world comes out at about 14,800 x 6,800 px (13 MB, 6 s in my sandbox).
 - Speed: a full redraw takes about 0.6-1.2 s at the whole-world zoom and less when zoomed in (my sandbox, your 1855 report). While it draws, the old picture is stretched in place, and a small "Drawing..." sign shows. A pan that stays inside the margin of the picture does not redraw.
 - Changes in shared code (all small and off by default for the plates): atlGround takes a thinning/smoothing/ribbon option (o.st, o.smooth, o.ribbonK); atlLetter can letter a world (o.world: country names with figures, a quicker search) and takes states of several owners (o.stateOwners, o.pointFigs for the insets); populationStateFigures can group by country; the layer legend in the corner is built by wmLegend.

IF YOU WANT TO TUNE IT (template.py, in the block that starts "The world as an online map")
 - how many cities per zoom:  wantCap / wantCity in wmCities     railways from:  sc >= .45     province lines from:  sc >= .8
 - margin around the picture (pan without redrawing):  WM_OVER = .18    highest zoom:  WM_MAXZ = 40
 - size of the viewport:  in wmSize (height is the window minus 250 px, at most 46% of the width, between 440 and 820 px)
 - country names:  nCap / nMin / nameArea in wmPaint (largest and smallest lettering, smallest country that is named)

TESTS (my sandbox, headless Chromium, your finished 1855 report)
 - Web map: the tab opens, draws, all six switches, save and layer pickers (nation colours, GDP, literacy, ideology, culture), hover tooltip, click readout, wheel zoom (6 steps to 6.8x, redrawn after it settles), small drag (no redraw) and big drag (redraw), reset, Export view (14,784 x 6,798 px, crops sharp). No page errors on any tab. Pictures looked at at 1x, 3x, 8x and 14x on Europe/the British Isles.
 - Insets: UK (atlas, population) and France (web, literacy) plates at 3.2x, all windows looked at; the main plate pixel-compared with step63.
NOT RUN: the full page test suite and cargo build/tests (my working folder was reset and has no Cargo.toml; the scanner is unchanged since step61), touch (pinch) zoom, Windows, a very long session of zooming (memory: the screen keeps one picture of about 2,000 x 900 px at a time).

---- step63 notes below ----

step63 = a much larger exported picture, on top of step62 (cleaner maps, smaller cities and railways) and everything before it (steps 55-62), so this one package replaces them all.
This step changes template.py only (and tools/atl_page.js, kept in step with it). The scanner is the same as in step61.

WHAT TO DO: same as step62 below - copy template.py, cargo build --release --manifest-path scanner/Cargo.toml, run the analyzer again (an old report.html keeps the old export code). Scanner sources: only if you have not installed step61 yet (that one needs a rescan with --no-cache).

THE NEW EXPORT SIZE
 - Before: atlas 8,544 px wide, web 8,000 px wide, for every country. Now the export works out the biggest picture a browser will safely keep in one canvas and draws that: about 12,000 to 15,600 px on the long side depending on the country (Belgium 13,350 x 14,220, Russia 15,593 x 11,544, Chile 12,175 x 15,664 in the atlas look; USA 15,600 x 10,893, Chile 12,600 x 15,070 in the web look), roughly 2.5 to 3 times the pixels of before. Lettering, rails and borders are sharp at that size (checked at 100% crops).
 - How the size is chosen: the plate is first drawn small (about a second) to learn its shape (the page under the map changes the height), then the scale is the largest that keeps it under 200 million pixels and 16,000 px on a side (Chrome refuses a single picture above 268 million pixels). The old fallback stays: if the browser cannot draw or save that size, it tries 75% of it, then 8, 6, 4.5 and 3.2 (tested by making the browser refuse anything wider than 9,000 and 5,000 px: it landed on 8,544 and 4,806 px).
 - Cost: the PNG is 40-50 MB for the atlas look and 10-20 MB for the web look, it takes about 8-35 s to make (Russia is the slowest: it has the most provinces), and the browser needs roughly 2-3 GB of memory while it draws. If the tab ever dies on a small machine, lower ATL_MAXPX (200e6) in atlasExportTop in template.py, for instance to 120e6 (about 11,000 x 11,000 px); ATL_MAXSIDE (16000) and ATL_KMAX (16) are there too.
 - The Export button's tooltip now says "up to about 16,000 pixels wide, as large as the browser can make".
 - Image viewers: a 200-megapixel PNG opens in Windows Photos, browsers and editors, but some older viewers refuse it; that is what the smaller rungs of the ladder are for if you need one (lower ATL_MAXPX).

TESTS (my sandbox, on your finished 1855 report)
 - The real Export button, both looks: atlas Belgium 8 s, Russia 35 s, Chile 15 s; web USA 6 s, Chile 9 s; peak browser memory while drawing about 2.8 GB at 238 megapixels (so about 2.4 GB at the 190-200 the export uses). Full-size crops show the same picture as before, only sharper.
 - Probe sizes for Belgium, Chile, Russia, the USA in both looks all came out under 200 million pixels and 16,000 px.
NOT RUN: the full page test suite and cargo build (my working folder was reset earlier; the scanner is unchanged), Windows.

---- step62 notes below ----

step62 part = cleaner exported country maps, in both looks (atlas and web): the map fills more of the sheet, cities and railways are smaller, less clutter around the country.
It contains steps 55-61 too, so this one package replaces them all. This step changes template.py only (plus the atlas source modules in tools/atl_*.js, kept in step with it). The scanner is the same as in step61.

WHAT TO DO
 1. Copy template.py over yours (and tools/ if you keep it). Scanner sources are unchanged since step61: if you have not installed step61 yet, copy scanner/src/* too and read its notes below (it needs a rescan with --no-cache).
 2. From the project folder:  cargo build --release --manifest-path scanner/Cargo.toml
 3. Run the analyzer again so the report is built with the new template (an old report.html keeps its old look: the export code lives inside the report). The cache is fine for this; only step61's flag fix needs --no-cache once.

WHAT CHANGED (both looks unless it says otherwise)
 - Larger map on the sheet: the frame now hugs the country (1.16x its size instead of 1.3x, and a smaller minimum width for tiny countries, so Belgium or Luxembourg are no longer lost in their neighbours). The sheet is at least square (it was 1.12 : 1), so thin tall countries such as Chile also get more scale. (The export size itself changed in step63, see above.)
 - Smaller cities and railways: about 30% smaller dots, rails, ties and outlines; the city names shrink less (about 12%) so they stay readable. The legend swatches follow.
 - Less clutter: the neighbours' railways are drawn thinner and paler, trunk lines only (no spurs), from the 4 biggest networks (was 8); only 2 named cities per neighbour and 16 in all (was 3 and 30); at most 9 sea names (was 26); the nation's own name is lettered on the map only where it can be read (22 px floor), so it no longer squeezes onto a thin country like Chile; in the atlas look the neighbours' names have a thinner halo.
 - The atlas look is otherwise as before (checkered neatline, compass, paper, sea contours, insets).

IF YOU WANT TO TUNE IT (search these in template.py)
 - symbol size:  SYM: .72 (two places, one per look; 1 = the old size)
 - how close the frame is:  bw * 1.16, bh * 1.16 * ar, MAP.w * .016  (in atlFrame; 1.3 and .022 were the old values)
 - sea names:  seaNamed >= 9      neighbours' railways:  .slice(0, 4)

TESTS (my sandbox, on your finished 1855 report)
 - Belgium, Chile and the USA drawn in both looks at 2x and looked at; the real Export button at full size: atlas Belgium 8544x9101 and Chile 8544x10992, web Belgium 8000x7677 and Chile 8000x9568; full-size crops checked for sharpness. Insets, the vote panel and the key follow the new sizes.
 - template.py imports and builds the report; no page errors.
NOT RUN this time: the full page test suite and cargo build (my working folder was reset between steps; the scanner is unchanged), Windows.

---- step61 notes below ----

step61 = puppet nations no longer get plain blue flags, and a nation's flag follows the ruling party's ideology where the mod's files allow it.
It contains steps 55-60 too (web-map look, large sharp export, Satellite/Terrain removed, electorate with adult voters, GDP layers ...), so this one package replaces them all: copy everything, rebuild the scanner, re-scan once.
This step changes the scanner (5 files in scanner/src/engine) only; template.py is the same as in step60.

WHAT TO DO
 1. Copy scanner/src/* over yours (at least engine/mapflags.rs, report.rs, finish.rs, modread.rs, rules.rs). template.py stays where it was.
    If you never installed step59: delete scanner/src/engine/satellite.rs and normals.rs.
 2. From the project folder:  cargo build --release --manifest-path scanner/Cargo.toml
 3. Scan your campaign again with --no-cache (or delete the cache): the cache from an older scan does not hold the parties' ideologies, so without a rescan the fix only half applies.

A. WHY PUPPETS WERE PLAIN BLUE
 - Greater Flavor Mod gives every subject nation the government "colonial_company" (or _2, _3, _4), and common/governments.txt points that government to the flag type slot1 (slot2, slot3, slot4). The game then looks for TAG_slot1.tga.
 - Many tags in the mod do not have drawn art there: their TAG_slot1.tga is a 181-byte file of one solid blue (0,109,180), while the real flag sits in TAG.tga / TAG_monarchy.tga. The game shows that blue too; the analyzer was reading the file correctly, it just was not the flag you expect.
   (In your 1901 save 170 nations have such a government.)
 - Now: if the government's flag is a "_slotN" file and the picture is one flat colour, the scanner looks for the nation's own flag instead. Drawn slot art is kept (Poland, Finland have real ones in the mod), and a tag that has nothing else keeps the blue.

B. WHICH FLAG IT TAKES INSTEAD (the ruling party's ideology)
 - The scanner now reads each party's  ideology = ...  from the country files and knows which party rules on every saved date (the history of flags is per save, as before).
   communist ruling:  TAG_communist, then TAG (plain), TAG_republic, TAG_monarchy, TAG_fascist
   fascist ruling:    TAG_fascist,  then TAG, TAG_monarchy, TAG_republic, TAG_communist
   anything else (liberal, conservative, socialist, reactionary, anarcho-liberal):  TAG, then TAG_monarchy, TAG_republic, TAG_communist, TAG_fascist
 - The first one that exists and is not a flat colour wins. "Anything else" takes the plain TAG.tga because that is the mod's neutral flag; a save cannot tell if a puppet is a monarchy or a republic, so I do not guess it.
 - Ordinary (non-puppet) nations are untouched: they follow the game's rule government -> flag type (monarchy, republic, communist, fascist ...), which already follows ideology through the government the save records.
 - The key in the report is  TAG|<suffix used>  (e.g. KHZ|_communist), so a nation that changes from communist to something else in a campaign changes flag on the date of the save where it happens.

C. THE SECOND COMPLAINT ("some flags are not updated with ideology")
 - What I could confirm: puppets (above). If some flags still look wrong, tell me the country and the date: I cannot see your game files, so I need one concrete example (and the files TAG*.tga in gfx/flags for it).
 - Known limit I did not change: tabs with no save selector (Wars, Compare) show the flag of the last save, and the names there are the latest names too.

TESTS (my sandbox)
 - A made-up game folder built like GFM (the real governments.txt, the real 181-byte placeholder, 140 country files with set ideologies): communist-ruled puppets got _communist (BSH, KHZ, YEM), fascist got _fascist (MEW), drawn slot art stayed (BUN), a tag with only flat blue stayed blue (CAN), a tag with only a base flag got it (FIN), liberal/conservative/socialist/reactionary puppets got the plain flag (JOR, KAS, MGL, NOR, PHG, ROM), and ordinary monarchies/republics were unchanged.
 - Scanner unit tests: 12 pass (one new, with real TGA files written to a temp folder). cargo build: 0 warnings. A full scan builds the report (1.8 MB).
NOT CHECKED: Windows, your real GFM files.

---- step60 notes below ----

step60 = a second look for the exported plate: "Web map" (flat colours, plain lettering, an information card, like an online map). The atlas look is unchanged.
It contains steps 55-59 too (large sharp export, Satellite/Terrain removed, electorate with adult voters, GDP layers, Cities/Railways/Provinces switches), so this one package replaces them all: copy everything, re-scan once.
This step changes template.py only: the scanner sources are the same as in step59 (copy them if you did not install step59; delete satellite.rs and normals.rs from engine/ as before).

WHAT TO DO (two minutes)
 1. Put template.py where it was (beside the scanner folder: build.rs reads ../template.py).
 2. If you already have step59's scanner/src, nothing to copy there. Otherwise copy scanner/src/* over yours and DELETE scanner/src/engine/satellite.rs and scanner/src/engine/normals.rs.
    Then, from the project folder:  cargo build --release --manifest-path scanner/Cargo.toml
 3. Scan your campaign again (the page is embedded by the scanner).
    (tools/ is only my test kit and the page code; you do not need it.)

0. THE WEB MAP LOOK
 - New switch "Web map" (next to Cities / Railways / Provinces; off by default). With it on, "Export map" draws the same ground, names and symbols the way an online map does, instead of the old atlas sheet:
   flat pale land and flat blue water (no shore bands, no hatch, no paper), the country in its own colour with a soft inner glow along its borders, neighbours in a faint tint;
   province lines as grey hairlines, state boundaries and country borders in purple dashes (dash-dot for countries), the coast in a darker water blue;
   railways as a grey line with white dashes; cities as grey dots with a white rim, the capital a ring; names in a plain sans-serif with white halos (states in spaced capitals, seas in blue italics);
   an information card laid on the map (flag, name, date, inhabitants, the statistic shown), a compass button and zoom buttons (only decoration), a small credit line in the corner.
   The card goes on the side (left or right) that has less of the country under it; the buttons go on the other side. No logos or names of any real map service are used.
 - Under the map there is a white panel with the small windows (insets), the key and the vote band, laid out the same as on the atlas. It is the same size ladder: about 8,000 pixels wide at the largest (the PNG is much smaller than the atlas one, around 3-5 MB, since the colours are flat).
 - The switch only changes the exported plate, not the map on the page.
 - The atlas look is untouched: I compared the plates of Belgium and Chile pixel by pixel, old template against new, and they are identical.
 - To change a colour: tools/atl_style.js, the "web" entry of ATL_LOOKS (land, water, unowned land, the grey for quiet countries) and atlTx() (every kind of name: font, spacing, colour, halo); the line styles are in atlGround in atl_map.js (the block under  if (web) ).

1. A LARGE, SHARP EXPORT
 - "Export map" now saves a plate about 8,500 pixels wide (it was 3,400): 8544 x 5300 to 8544 x 10100 depending on the country and the vote band, a PNG of roughly 20 MB. Everything on it (lettering, lines, railways, cities, paper) scales with it, so the layout is the same as before, only finer.
 - If the browser cannot draw or save that size (a canvas too large for the machine fails either while drawing or while making the PNG), the export tries 6x, then 4.5x, then the old size by itself, and saves the first that works. Nothing to set.
   To change the largest size: in template.py, search for  for (const k of [8, 6, 4.5, 3.2])  (in atlasExportEncoded). 8 means 8 device pixels per CSS pixel of the plate's 1000-pixel layout.
 - What is finer: (a) big countries are no longer thinned: before, a picture covering more than 3.6 million map pixels (Russia, the Americas, a wide frame) was traced from every 2nd or 3rd pixel; now every pixel is used, always.
   (b) ponds, islets and rocks too small to draw are judged in picture pixels, not in screen units, so the larger picture keeps smaller lakes and islands (the Magellan archipelago, salt lakes) that the old size dropped.
   (c) outlines are smoothed in proportion to the picture's scale, as before, and are traced at the larger size, so coasts and borders are as crisp at 100% as at a quarter of that.
 - Fixed on the way: the diagonal hatch on unclaimed land scaled with how far the plate was zoomed in (fine on a big country, coarse on a small one); it is now the same fine hatch on every plate.
 - Time, in my sandbox (headless browser, your real 1873 map): Belgium 4 s, Chile 8 s, Ethiopia 4 s, Russia 15 s.
 - LIMITS: the outlines come from the game's province bitmap, so they cannot be finer than it (at 8,500 pixels a coast shows the bitmap's own corners; they are smoothed, not invented).
   The flag in the header is the game's own small picture (about 93 x 64 pixels), so its edges are soft at 100%. And I could only watch memory in my sandbox: a plate is a canvas of up to ~90 million pixels, twice over (the map, then the page);
   if the browser tab ever dies instead of dropping to a smaller size (that cannot be caught), lower the first number in the list above.

2. SATELLITE AND TERRAIN REMOVED
 - The two switches, the page code that drew relief, rivers and the satellite image, and the scanner code behind them are gone: the readers of colormap.dds / BC7, the normal-map relief, the rivers bitmap and the height bitmaps.
   The report no longer carries any of that, so it is smaller and a scan is a little faster (on my test map the report is 400 KB smaller; on a real map the satellite JPEG and the river list go too).
 - The "vic2scan sat-probe" command is gone with them.

3. VOTERS ARE ADULTS
 - A pop is four people (a man, a woman, two children) and the children never vote, so everything the electorate counts is now half of the pop's people:
   the Electorate card (Countries tab) says "may vote: N% of the adults, M% of all X people", its table column is "Adults", and the plate's vote band says "of the adults".
   Universal voting is therefore 100% of the adults and 50% of all the people.
   (The upper-house shares and the "votes each" weights are unchanged: they are proportions.)


FILES
 scanner/src: country.rs, province.rs, main.rs, engine/{model,cache,report,mapflags,rules,modread,mod}.rs  (satellite.rs and normals.rs are deleted)
 tools: atl_map.js (the land, lines and lettering), atl_style.js (the two looks and the web cards), atl_page.js (the plate and the size ladder), elect.js, patch_s50.py (puts them into template.py), t_*.cjs (tests)

CHECKED (my sandbox: headless Chromium, your finished 1830-1873 report with the real map)
 - the web look: plates of Belgium, Russia, Chile, Ethiopia, Central America (with a window under the map) and a statistic layer with state figures; 45 countries without an error; the real Export button in both looks on a freshly scanned report (8544 and 8000 pixels wide).
 - the atlas look: pixel-identical to step59 (Belgium, Chile).
 - plates of Belgium, Russia, Chile and Ethiopia at the new size, compared with the old size region by region; the size ladder with a browser made to refuse files wider than 6000 and than 4000 pixels (it saves at 4.5x and at 3.2x);
   a full scan of a made-up game folder with no relief, river or colour files (report builds, plate exports); every tab in both page looks (26 of 26); scanner unit tests (11): pass.
NOT CHECKED: Windows, real fonts (my sandbox has none, so the web look used a fallback sans-serif: on your machine it uses Roboto / Segoe UI / Arial, whichever exists), memory on your machine (see the limits above).
