The 3D globe
============

web/globe/   the page: HTML, CSS and JavaScript (three.js). Edit freely and
             reload the browser tab. js/main.js is the hub; js/ui.js is the
             hide-the-interface part.
lib/         engine.jar reads the save and serves the page. Compiled Java only:
             its source is not published, so changing what DATA the page gets
             means decompiling or replacing it.

From The Great Analyzer, https://github.com/factrealidad/thegreatanalyzer,
released into the public domain (Unlicense).

Others' work carried with it, each under its own terms:
  three.js            MIT          web/globe/js/vendor/THREE-LICENSE.txt
  sounds              various, some require credit
                                   web/globe/sound/CREDITS.txt
  Gson                Apache 2.0   lib/
  JavaFX base         GPL 2 with Classpath Exception   lib/
  map data and imagery: see the credit line at the foot of the globe
