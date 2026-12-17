import json, sys, os
A=os.path.dirname(os.path.abspath(__file__))+'/'        # the folder this script is in (node_modules and dist/ live there)
w=open(A+'dist/workers.js').read(); b=open(A+'dist/app.js').read()
assets={'approximateTerrainHeights.json': open(A+'node_modules/cesium/Build/Cesium/Assets/approximateTerrainHeights.json').read(),
        'IAU2006_XYS/IAU2006_XYS_9.json': open(A+'node_modules/cesium/Build/Cesium/Assets/IAU2006_XYS/IAU2006_XYS_9.json').read()}
prelude = '''var CESIUM_BASE_URL = './cesium/';
(function(){ var RW = window.Worker, urls = {};
  window.Worker = function (url, opts) {
    var m = /([A-Za-z0-9_]+)\\.js(?:\\?.*)?$/.exec(String(url)), src = m && window.CESIUM_WORKER_SRC && window.CESIUM_WORKER_SRC[m[1]];
    if (src) { urls[m[1]] = urls[m[1]] || URL.createObjectURL(new Blob([src], {type: 'text/javascript'})); return new RW(urls[m[1]]); }
    return new RW(url, opts);
  };
  window.Worker.prototype = RW.prototype;
})();'''
body='''<div id="stage"></div>
<div id="hud">
<div id="topbar" class="frame"><button id="play" title="Play through the saves">&#9654;</button><div id="speed"><button id="slower" title="Slower">&minus;</button><div id="pips"><i></i><i></i><i></i><i></i><i></i></div><button id="faster" title="Faster">+</button></div><div id="dateLabel"></div></div>
<div id="timeline" class="frame"><input id="dateRange" type="range" min="0" max="0" value="0" step="1"></div>
<div id="legend" class="frame"></div>
<div id="tip" class="frame"></div>
<div id="card" class="frame"><button class="x" id="cardX" title="Close" aria-label="Close">&times;</button><div id="cardBody"></div></div>
<div id="modes" class="frame"><div class="row"><button data-mode="pol" data-label="Political" aria-label="Political" class="on"><svg viewBox="0 0 24 24"><path d="M6 3v18"/><path d="M6 4.5h12l-2.6 4 2.6 4H6"/></svg></button><button data-mode="culture" data-label="Culture" aria-label="Culture"><svg viewBox="0 0 24 24"><circle cx="9" cy="12" r="5.2"/><circle cx="15" cy="12" r="5.2"/></svg></button><button data-mode="religion" data-label="Religion" aria-label="Religion"><svg viewBox="0 0 24 24"><path d="M4 20h16"/><path d="M6 20v-7h12v7"/><path d="M7.5 13a4.5 4.5 0 0 1 9 0"/><path d="M12 5.5V3"/><path d="M10.5 4.2h3"/></svg></button><button data-mode="pop" data-label="Population" aria-label="Population"><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="3.3"/><path d="M5 20c0-4.2 3-6.6 7-6.6s7 2.4 7 6.6"/></svg></button><button data-mode="lit" data-label="Literacy" aria-label="Literacy"><svg viewBox="0 0 24 24"><path d="M3 6.5c3-1.6 6-1.6 9 0 3-1.6 6-1.6 9 0V19c-3-1.6-6-1.6-9 0-3-1.6-6-1.6-9 0z"/><path d="M12 6.5V19"/></svg></button><button data-mode="fac" data-label="Industry" aria-label="Industry"><svg viewBox="0 0 24 24"><path d="M3 20V11l6 3v-3l6 3V7h3v13z"/><path d="M16.5 7V4"/></svg></button><button data-mode="out" data-label="Output" aria-label="Output"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8.5"/><path d="M14.8 8.6c-.8-.7-1.7-1-2.7-1-1.7 0-2.8 1-2.8 2.4 0 3 3.2 2 3.2 5.1M8.4 12h4.6M8.2 16h7"/></svg></button><button data-mode="outpc" data-label="Output per head" aria-label="Output per head"><svg viewBox="0 0 24 24"><circle cx="9.5" cy="12" r="6.5"/><path d="M11.5 9.4c-.6-.5-1.3-.7-2-.7-1.3 0-2.1.8-2.1 1.8 0 2.3 2.4 1.6 2.4 3.9M6.5 12.3h3.4M6.4 15h5.2"/><circle cx="18" cy="8" r="2"/><path d="M14.8 18.5c.2-2.2 1.5-3.4 3.2-3.4s3 1.2 3.2 3.4"/></svg></button><button data-mode="rail" data-label="Railroads" aria-label="Railroads"><svg viewBox="0 0 24 24"><path d="M8 3 5 21M16 3l3 18"/><path d="M6.6 8h10.8M5.8 12.5h12.4M5 17h14"/></svg></button></div><label>Colour opacity<input id="opacity" type="range" min="0.1" max="1" step="0.02" value="0.58"></label></div>
</div>
<button id="gear" title="Display">&#9881;</button>
<div id="panel" class="frame"><h4>On the map</h4><label class="c"><input type="checkbox" id="optNames" checked> Nation names</label><label class="c"><input type="checkbox" id="optProv" checked> Province borders</label><label class="c"><input type="checkbox" id="optRails" checked> Railways</label><label class="c"><input type="checkbox" id="optCities" checked> Cities</label><label class="c"><input type="checkbox" id="optHover" checked> Province information</label>
<h4>The globe</h4><label class="c"><input type="checkbox" id="optShade" checked> Relief shading</label><label class="c"><input type="checkbox" id="optDetail" checked> Fine ground detail (fields, waves)</label><label class="c"><input type="checkbox" id="optClouds" checked> Clouds</label><label class="c"><input type="checkbox" id="optLights" checked> Night lights</label>
<div class="row"><span>Relief height</span><input type="range" id="vex" min="1" max="6" step="0.1" value="1.8"></div>
<label class="c"><input type="checkbox" id="optFollow" checked> Sun follows the view</label><div class="row"><span>Hour (UTC)</span><input type="range" id="hour" min="0" max="24" step="0.25" value="12" disabled></div>
<label class="btn">Open another save<input id="pick2" type="file"></label></div>
<div id="drop"><div class="card frame"><h1>Victoria II Globe</h1><div class="rule"></div><p>Drop a <b>.vic2globe</b> file here, or choose one.</p><p>The analyzer writes it from a finished campaign report.</p><label class="btn">Choose file<input id="pick" type="file"></label><div id="loadmsg"></div></div></div>
<div id="credits"><span id="credit-i">&#9432;</span><div id="credit-t">Imagery: Sentinel-2 cloudless by EOX IT Services (CC BY 4.0; contains modified Copernicus Sentinel data 2020) &middot; Elevation: Terrarium tiles (SRTM, GMTED, ETOPO1) &middot; Coast: Natural Earth &middot; Town places: GeoNames (CC BY 4.0) &middot; Type: Old Standard TT (SIL OFL 1.1) &middot; Engine: CesiumJS</div></div>'''
html='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Victoria II globe</title></head><body>
@BODY@
<script>@P@</script>
<script>@W@</script>
<script>window.EMBED_ASSETS = @A@;</script>
<script>@B@</script>
</body></html>'''
html=html.replace('@BODY@',body).replace('@P@',prelude).replace('@W@',w.replace('</','<\\/')).replace('@A@',json.dumps(assets).replace('</','<\\/')).replace('@B@', b.replace('</script','<\\/script'))
out = sys.argv[1] if len(sys.argv)>1 else A+'dist/globe.html'
open(out,'w',encoding='utf-8').write(html); print(out, len(html))
