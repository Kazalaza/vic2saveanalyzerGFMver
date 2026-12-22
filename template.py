# Victoria 2 campaign analyzer
# Copyright (C) 2026 vic2tools
#
# This program is free software: you can redistribute it and/or modify it under
# the terms of the GNU Affero General Public License as published by the Free
# Software Foundation, either version 3 of the License, or (at your option) any
# later version. It is distributed WITHOUT ANY WARRANTY; without even the
# implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See
# <https://www.gnu.org/licenses/> for the full text, or the LICENSE file beside
# this one.
"""HTML template for the report. Kept apart so report.py stays readable."""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Campaign returns</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@400;500;600&family=Playfair+Display:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500&family=IBM+Plex+Sans:wght@400;500&display=swap" rel="stylesheet">
<style>
:root{
  /* Burgundy, parchment and gilt, after the Victoria 2 interface. */
  --ground:#4A1C28; --ground-deep:#2A0F17; --panel:#5E2733;
  --rule:#B08D3F; --grid:#6E3341;
  --ink:#F4E7CC; --ink-dim:#C9AC80;
  --brass:#E7C464; --minium:#D4553F;
  --gilt-hi:#F0D68C; --gilt-lo:#7C5E22;
  --parchment:#EADFC2;
  --sheet-pad:clamp(16px,4vw,44px);
  /* Tells the browser this page is dark, so the parts it draws itself -- the
     open list under a <select>, its scrollbar, the focus ring -- come out dark
     too instead of on a white ground this page's pale ink cannot be read on. */
  color-scheme:dark;
}
*{box-sizing:border-box}
html,body{margin:0;padding:0}
body{
  background:var(--ground-deep);color:var(--ink);
  font-family:'IBM Plex Sans',system-ui,-apple-system,'Segoe UI',sans-serif;
  font-size:15px;line-height:1.55;-webkit-font-smoothing:antialiased;
}
/* The column was 1180px, chosen when the widest thing on it was a paragraph.
   Most of what is on it now is a table with twenty columns, a chart, or a
   world map, so it takes the window instead: 96vw fills a 1080p screen and
   still fits a laptop, since a max-width only ever gives room back. The cap
   is for the very wide screen, where 96vw would be a wall of text. */
.sheet{
  max-width:min(1800px,96vw);margin:0 auto;padding:var(--sheet-pad);
  background:
    radial-gradient(120% 60% at 50% 0%,rgba(231,196,100,.10),transparent 60%),
    linear-gradient(180deg,#54212E 0%,var(--ground) 32%,#3E1622 100%);
  min-height:100vh;
  border-left:3px double var(--rule);border-right:3px double var(--rule);
  box-shadow:0 0 0 1px rgba(124,94,34,.55) inset;
}
.titleblock{
  border:1px solid var(--rule);background:rgba(8,25,44,.86);
  display:grid;grid-template-columns:1.6fr 1fr 1fr 1fr;
}
.titleblock>div{padding:12px 16px;border-right:1px solid var(--rule)}
.titleblock>div:last-child{border-right:0}
.tb-label{
  font-family:'Barlow Condensed','Arial Narrow',sans-serif;
  text-transform:uppercase;letter-spacing:.18em;font-size:11px;
  color:var(--ink-dim);margin-bottom:3px;
}
.tb-value{
  font-family:'Barlow Condensed','Arial Narrow',sans-serif;
  font-size:clamp(19px,2.4vw,27px);font-weight:500;letter-spacing:.02em;line-height:1.1;
}
h1.tb-value{margin:0;font-weight:700;letter-spacing:.03em;
  font-family:'Playfair Display',Georgia,serif;color:var(--brass);
  text-shadow:0 1px 0 rgba(0,0,0,.55)}
.tb-value.mono{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:19px}
@media(max-width:760px){.titleblock{grid-template-columns:1fr 1fr}
  .titleblock>div{border-bottom:1px solid var(--rule)}}

.tabs{display:flex;flex-wrap:wrap;margin:0 0 26px;border-bottom:1px solid var(--rule)}
.tab{
  font-family:'Playfair Display',Georgia,serif;
  text-transform:uppercase;letter-spacing:.14em;font-size:13px;font-weight:600;
  background:linear-gradient(180deg,rgba(94,39,51,.85),rgba(42,15,23,.85));
  border:1px solid var(--rule);border-bottom:0;
  color:var(--ink-dim);padding:11px 20px;cursor:pointer;
  margin-right:-1px;margin-bottom:-1px;
}
.tab[aria-selected="true"]{
  background:linear-gradient(180deg,#6B2E3C,var(--ground));color:var(--brass);
  box-shadow:inset 0 3px 0 var(--brass)}
.tab:focus-visible{outline:2px solid var(--brass);outline-offset:-4px}
[role="tabpanel"][hidden]{display:none}

section{margin-bottom:34px}
h2{
  font-family:'Playfair Display',Georgia,serif;
  text-transform:uppercase;letter-spacing:.16em;font-size:15px;font-weight:600;
  color:var(--brass);margin:0 0 12px;padding-bottom:7px;
  border-bottom:1px solid var(--rule);
  text-shadow:0 1px 0 rgba(0,0,0,.5);
}
/* Compact controls belong to the plot frame, leaving the data unobstructed. */
.chart-toolbar{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:10px 12px;
  border-bottom:1px solid var(--grid)}
.chart-toolbar select,.chart-toolbar button,.chart-toolbar input[type=search]{font-size:12px;padding:6px 8px}
.chart-toolbar select{max-width:220px;min-width:0}
.chart-toolbar .metric-browser{display:flex;flex-wrap:wrap;gap:6px;align-items:center}
.metric-browser [hidden]{display:none}
.chart-toolbar .export-controls{margin:0 0 0 auto;gap:8px}
.chart-toolbar .export-controls .note{margin:0;font-size:11px}
.chart-toolbar .export-controls .note:empty{display:none}
.chart-toolbar .picker-toggle{min-width:0}
.table-frame{border:1px solid var(--rule);background:rgba(42,15,23,.62)}
.table-frame .tablewrap{border:0;margin:0;box-shadow:none;background:none}
.table-frame .chart-toolbar:only-child{border-bottom:0}
.table-frame .note{margin:0;padding:9px 12px;border-top:1px solid var(--grid)}
.chart-toolbar .selsearch{max-width:160px}

.chart-toolbar .toolbar-group{display:inline-flex;align-items:center;gap:6px}
.chart-toolbar .toolbar-group>label{font-size:11px;color:var(--ink-dim)}
.chart-toolbar [hidden]{display:none}
.map-toolbar #mapstep{flex:1 1 110px;min-width:90px;max-width:200px}
.map-options #mapspeed{width:60px}
.map-options #mapspeedout{font-size:11px}
.head-toolbar .picker-toggle{max-width:190px}
#millegend{padding:10px 12px;margin:0;border-top:1px solid var(--grid)}
#millegend:empty{display:none}
@media(max-width:700px){
  .chart-toolbar .metric-browser{flex-basis:100%}
  .chart-toolbar select{max-width:180px}
}
.controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:14px}
select,button,input[type=search]{
  font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:13px;
  /* A solid colour under the gradient. The list a <select> opens is drawn by
     the browser, which cannot use a gradient and falls back to a flat colour;
     without one named here that is the platform's, and this page's near-white
     ink lands on a near-white ground. */
  background-color:#431B26;
  background-image:linear-gradient(180deg,var(--panel),#431B26);
  color:var(--ink);
  border:1px solid var(--rule);border-radius:0;padding:7px 11px;
}
/* And the rows in that list, named at both ends for the same reason. */
option{background-color:var(--ground-deep);color:var(--ink)}
option:checked{background-color:var(--brass);color:var(--ground-deep)}
option:disabled{color:var(--ink-dim)}
select,button{cursor:pointer}
select:focus-visible,button:focus-visible,input:focus-visible{
  outline:2px solid var(--brass);outline-offset:2px}
.controls > button[aria-pressed="true"],.chart-toolbar > button[aria-pressed="true"]{
  background:linear-gradient(180deg,var(--gilt-hi),var(--brass));
  color:#3A1420;border-color:var(--gilt-hi);font-weight:500}
/* A control that cannot be used has to look like it, and the pressed styling
   above must not outrank that -- a button left switched on and then disabled
   otherwise sat there in full brass looking like it was still doing something. */
.controls > button:disabled,
.controls > button[aria-pressed="true"]:disabled,.chart-toolbar > button:disabled{
  background:none;color:var(--ink-dim);border-color:var(--rule);
  font-weight:400;cursor:not-allowed;opacity:.55}

/* A slider the same weight as the buttons beside it: a brass thumb on a thin
   rule, rather than whatever the platform draws. */
.timeline{
  -webkit-appearance:none;appearance:none;background:transparent;
  width:180px;height:22px;cursor:pointer;padding:0;margin:0;
}
.timeline.narrow{width:84px}
.timeline:focus-visible{outline:2px solid var(--brass);outline-offset:2px}
.timeline::-webkit-slider-runnable-track{
  height:3px;background:var(--grid);border:1px solid var(--rule);border-width:0 0 0 0}
.timeline::-moz-range-track{height:3px;background:var(--grid)}
.timeline::-webkit-slider-thumb{
  -webkit-appearance:none;appearance:none;width:11px;height:17px;margin-top:-8px;
  background:linear-gradient(180deg,var(--gilt-hi),var(--brass));
  border:1px solid var(--ground-deep)}
.timeline::-moz-range-thumb{
  width:11px;height:17px;border-radius:0;
  background:linear-gradient(180deg,var(--gilt-hi),var(--brass));
  border:1px solid var(--ground-deep)}

/* ---- searchable picker ---- */
.picker{position:relative;display:inline-block}
.picker-toggle{display:flex;align-items:center;gap:9px;min-width:210px;text-align:left}
.picker-toggle .caret{margin-left:auto;color:var(--ink-dim)}
.picker-panel{
  position:absolute;z-index:20;top:calc(100% + 3px);left:0;width:330px;max-width:88vw;
  background:#3A1420;border:1px solid var(--rule);padding:10px;
  box-shadow:0 10px 28px rgba(0,0,0,.5);
}
.picker-panel[hidden]{display:none}
.picker-search{width:100%;margin-bottom:8px}
.picker-presets{display:flex;gap:6px;margin-bottom:8px;flex-wrap:wrap}
.picker-presets button{padding:5px 9px;font-size:12px}
.picker-list{max-height:260px;overflow-y:auto;border-top:1px solid var(--grid)}
.picker-opt{
  display:flex;align-items:center;gap:9px;width:100%;text-align:left;
  background:transparent;border:0;border-bottom:1px solid var(--grid);
  color:var(--ink-dim);padding:7px 6px;cursor:pointer;
  font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:12.5px;
}
.picker-opt:hover{background:rgba(63,110,150,.24)}
.picker-opt[aria-pressed="true"]{color:var(--ink);background:rgba(242,180,65,.10)}
.picker-opt[aria-pressed="true"] .tag{color:var(--brass)}
.picker-opt .swatch{width:10px;height:10px;flex:0 0 10px;opacity:.25}
.picker-opt[aria-pressed="true"] .swatch{opacity:1}
.picker-opt .tag{width:42px;flex:0 0 42px;color:var(--ink)}
.picker-opt .nm{color:var(--ink-dim);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.picker-empty{padding:12px 6px;color:var(--ink-dim);font-size:12.5px}

figure{margin:0;border:1px solid var(--rule);background:rgba(42,15,23,.62);
  box-shadow:0 0 0 1px rgba(124,94,34,.35) inset}
svg{display:block;width:100%;height:auto}
/* The map is a fixed-aspect box with the canvas stretched over it. Without the
   explicit CSS size the canvas falls back to its width/height attributes, which
   are the raster's -- 2808px -- and it bursts straight out of the page. */
/* Controls float over the atlas; the canvas alone owns pan and zoom. */
.world-atlas{position:relative;isolation:isolate}
.world-atlas .mapwrap{min-height:660px;border:0}
.map-overlay{position:absolute;z-index:2;background:rgba(30,15,23,.78);border:1px solid rgba(183,155,110,.65);
  box-shadow:0 3px 14px rgba(0,0,0,.22);backdrop-filter:blur(5px)}
.map-caption{top:14px;left:14px;max-width:calc(100% - 360px);padding:10px 12px;pointer-events:none}
.map-caption h2{font-size:14px;margin:0;padding:0;border:0}
.map-caption #mapworld{display:block;font-size:10px;letter-spacing:.04em;margin-top:4px}
#maplegend{right:14px;bottom:14px;width:190px;padding:9px 12px;font-size:10px;letter-spacing:.03em;pointer-events:none}
#maplegend[hidden]{display:none}
#maplegend.cat{pointer-events:auto;max-height:min(340px,60%);overflow-y:auto}
#maplegend .lg-row[data-w]{cursor:pointer;padding:1px 3px;margin:1px -3px;border-radius:2px}
#maplegend .lg-row[data-w]:hover{background:rgba(255,255,255,.1)}
#maplegend .lg-row.on{background:rgba(224,191,103,.28)}
.map-tip{position:absolute;z-index:4;pointer-events:none;padding:6px 10px;background:rgba(30,15,23,.94);
  border:1px solid rgba(183,155,110,.75);box-shadow:0 3px 12px rgba(0,0,0,.35);font-size:11px;line-height:1.55;max-width:270px}
.map-tip[hidden]{display:none}
.map-tip>span{display:block}
.map-tip .tip-name{color:var(--brass);font-size:12px}
#maplegend .lg-name{color:var(--brass);margin-bottom:5px;font-size:11px}
#maplegend .lg-bar{height:9px;border:1px solid rgba(0,0,0,.5);border-radius:1px}
#maplegend .lg-ends{display:flex;justify-content:space-between;margin-top:3px;opacity:.9}
#maplegend .lg-note{opacity:.65;margin-top:4px}
#maplegend .lg-row{margin:2px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
@media(max-width:900px){#maplegend{right:auto;left:8px;bottom:auto;top:104px}}
#maplayer{max-width:150px}
.map-console{left:14px;bottom:14px;width:min(620px,calc(100% - 360px))}
.map-overlay>summary{padding:9px 12px;color:var(--brass);cursor:pointer;font-size:13px}
.map-console .chart-toolbar{border:0;padding:8px 12px}
.map-console #mapstep{flex:1;min-width:70px;max-width:none}
.map-console .export-controls{margin:0 0 0 auto}
.map-console .map-options{border-top:1px solid var(--grid);border-bottom:0}
.map-console .map-options .note{font-size:11px;margin:6px 0}
.map-inspection{position:absolute;z-index:2;left:14px;top:86px;max-width:min(580px,calc(100% - 360px))}
.map-inspection>summary{width:fit-content;background:rgba(30,15,23,.78);padding:5px 9px;font-size:11px;cursor:pointer;color:var(--ink-dim)}
.map-inspection .readout{background:rgba(30,15,23,.86);max-height:220px;overflow:auto;font-size:11px}
.gpstrip{right:14px;top:14px;width:304px;max-height:calc(100% - 28px - var(--legend-h,0px));overflow:auto}
.gpstrip[hidden]{display:none}
.gpstrip>summary{font-family:'Playfair Display',Georgia,serif;font-size:17px}
.gpstrip[open]>summary{padding-bottom:4px}
.gpbody{padding:0 12px 8px}
.gplabel{font-size:10px;color:var(--ink-dim);margin-bottom:8px}
.gpgrid{display:grid;gap:0}
.gpcard{padding:5px 0;border-top:1px solid var(--grid);min-width:0}
.gpidentity{line-height:20px;display:flex;align-items:center;gap:8px;border-left:3px solid var(--nation-colour);padding-left:7px}
.gprank{color:var(--brass);font-size:18px;font-family:'Playfair Display',Georgia,serif;min-width:15px}
.gpflag{width:27px;height:18px;flex:none;object-fit:fill}
.gpname{font-family:'IBM Plex Sans',system-ui,sans-serif;font-size:13px;font-weight:600;min-width:0;text-align:left;border:0;background:none;padding:0;color:var(--ink)}
.gpname:hover{color:var(--brass);text-decoration:underline}
.gpstats{display:grid;grid-template-columns:1fr 1fr;gap:2px 12px;margin:4px 0 0 10px;font-size:11px;line-height:14px}
.gpstats span{display:flex;justify-content:space-between;gap:5px;color:var(--ink-dim)}
.gpstats b{color:var(--ink);font-weight:500;font-family:'IBM Plex Mono',monospace}
.map-options{border-bottom:1px solid var(--grid);padding:7px 12px;font-size:12px;color:var(--ink-dim)}
.map-options summary{cursor:pointer;width:fit-content}
.map-options .chart-toolbar{border:0;padding:10px 0 3px}
@media(max-width:900px){
  .gpstrip{width:264px}
  .gpstats{font-size:10px;gap:2px 8px;margin-left:0}
  .map-caption{max-width:calc(100% - 310px)}
  .map-console{width:calc(100% - 310px)}
  .map-inspection{max-width:calc(100% - 310px)}
}
@media(max-width:600px){
  .world-atlas .mapwrap{min-height:850px}
  .map-caption{top:8px;left:8px;max-width:calc(100% - 16px)}
  .map-caption #mapworld{display:none}
  .gpstrip{top:55px;right:8px;width:244px;max-height:610px}
  .map-console{left:8px;bottom:8px;width:calc(100% - 16px)}
  .map-inspection{top:55px;left:8px;max-width:calc(100% - 16px)}
  .map-inspection[open]{z-index:3}
}
.techgrid{display:grid;gap:6px;align-items:start;margin-bottom:12px}
.techcol{display:flex;flex-direction:column;gap:5px;min-width:0}
.techhead{font-family:'Playfair Display',Georgia,serif;font-size:12px;
  text-transform:uppercase;letter-spacing:.1em;color:var(--brass);
  text-align:center;padding:5px 4px;border:1px solid var(--rule);
  background:linear-gradient(180deg,#6B2E3C,#4A1C28)}
.techbox{font-family:'IBM Plex Sans',system-ui,sans-serif;font-size:12px;
  text-align:left;padding:7px 8px;border:1px solid var(--grid);
  background:rgba(42,15,23,.55);color:var(--ink-dim);cursor:pointer;
  white-space:normal;line-height:1.25;min-height:34px}
.techbox.done{background:linear-gradient(180deg,#4C6B3A,#38502A);
  color:var(--ink);border-color:var(--rule)}
.techbox.open{outline:2px solid var(--brass);outline-offset:-2px}
.techbox:hover{border-color:var(--brass)}
/* A search only means anything relative to its misses: a highlighted match
   reads as "found" mainly because everything else has visibly stepped back. */
.techbox.techmatch{outline:2px solid var(--brass);outline-offset:-1px;
  background:linear-gradient(180deg,#6B4A24,#4A3018);color:var(--ink)}
.techbox.techmatch.done{background:linear-gradient(180deg,#5C7A3E,#3E5828)}
.techbox.techdim{opacity:.32}
.techcatbadge{display:inline-block;margin-left:5px;padding:0 5px;
  border-radius:8px;background:var(--brass);color:#2A0F17;font-size:10px;
  font-weight:700;line-height:15px;vertical-align:1px}
.techinv{margin:1px 0}
.techinv .rk{font-size:10.5px}
.techtitle{font-family:'Playfair Display',Georgia,serif;font-size:16px;
  color:var(--brass);width:100%;margin-bottom:4px}
.techcols2{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));
  gap:14px;width:100%}
.techsub{font-family:'Playfair Display',Georgia,serif;font-size:11px;
  text-transform:uppercase;letter-spacing:.14em;color:var(--ink-dim);margin-bottom:4px}
.techcols2 ul{margin:0;padding-left:16px}
.techcols2 li{margin:1px 0}
#techdetail{display:block}
@media(max-width:760px){.techgrid{grid-template-columns:1fr !important}}
.warrow{cursor:pointer}
.warrow.on{background:rgba(231,196,100,.14)}
.warname{white-space:normal;min-width:230px}
.tagflag{width:18px;height:12px;object-fit:fill;vertical-align:-1px;
  margin-right:5px;border:1px solid rgba(0,0,0,.55)}
table.mini{width:auto;min-width:100%}
table.mini td{vertical-align:top}
table.mini td .rk{font-size:11px;white-space:normal}
.selsearch{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:13px;
  background:linear-gradient(180deg,var(--panel),#431B26);color:var(--ink);
  border:1px solid var(--rule);border-radius:0;padding:7px 11px;width:150px}
.selsearch::placeholder{color:var(--ink-dim);opacity:.8}
.mapwrap{position:relative;width:100%;overflow:hidden;background:var(--ground-deep);
  border:1px solid var(--rule);box-shadow:0 0 0 1px rgba(124,94,34,.35) inset}
.mapwrap canvas{position:absolute;inset:0;width:100%!important;height:100%!important;
  image-rendering:pixelated;cursor:grab;touch-action:none}
@media(max-width:640px){
  figure{overflow-x:auto}
  figure svg{min-width:640px}
  .readout{position:sticky;left:0}
}
.axis text{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:10px;fill:var(--ink-dim)}
.gridline{stroke:var(--grid);stroke-width:1}
.axisline{stroke:var(--rule);stroke-width:1}
.plotline{fill:none;stroke-width:1.75;stroke-linejoin:round;stroke-linecap:round}
.plotline.thin{stroke-width:1.35}
/* A tag longer than the gutter still reaches back over the plot, so each
   one carries its own dark outline rather than relying on the space it
   landed in being empty. The leader joining a moved tag to its line is
   drawn faint: it is there to be followed when asked, not to be read. */
.endlab{font-family:'IBM Plex Mono',ui-monospace,monospace;
  paint-order:stroke;stroke:var(--ground-deep);stroke-width:3.2px;
  stroke-linejoin:round;stroke-linecap:round}
.leader{fill:none;stroke-width:.9;opacity:.5}
@media(prefers-reduced-motion:no-preference){
  .plotline{stroke-dasharray:var(--len);stroke-dashoffset:var(--len);
    animation:draw .9s cubic-bezier(.3,.7,.3,1) forwards}
  @keyframes draw{to{stroke-dashoffset:0}}
}
.readout{
  font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:12.5px;
  border-top:1px solid var(--rule);padding:11px 14px;
  display:flex;flex-wrap:wrap;gap:5px 22px;min-height:42px;align-items:center;
}
/* Several nations on one tile ran as one long wrapping sentence, which put
   Austria's brigade count under Spain's composition and left the widest column
   of the readout empty. One row a nation, and the numbers line up down the
   page where they can be compared. */
.readout .natgrid{
  display:grid;grid-template-columns:auto auto auto auto minmax(0,1fr);
  gap:3px 16px;width:100%;align-items:baseline;margin-top:2px;
}
.readout .natgrid .num{text-align:right;font-variant-numeric:tabular-nums}
.readout .natgrid .mix{color:var(--ink-dim);overflow:hidden;
  text-overflow:ellipsis;white-space:nowrap}
.readout .sidehead{width:100%;margin-top:5px;
  border-top:1px solid var(--rule);padding-top:5px}
.readout .sidehead:first-of-type{border-top:0;margin-top:0}
.readout .rk{color:var(--ink-dim)}
.readout b{font-weight:500}
table{width:100%;border-collapse:collapse;
  font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:12.5px}
th,td{padding:7px 9px;text-align:right;border-bottom:1px solid var(--grid);white-space:nowrap}
th:first-child,td:first-child{text-align:left}
th{
  font-family:'Barlow Condensed','Arial Narrow',sans-serif;font-size:12px;
  text-transform:uppercase;letter-spacing:.13em;color:var(--ink-dim);
  cursor:pointer;user-select:none;border-bottom:1px solid var(--rule);
}
th:hover{color:var(--ink)}
th[aria-sort]{color:var(--brass)}
tbody tr:hover{background:rgba(231,196,100,.10)}
.tablewrap{overflow:auto;max-height:560px;
  border:1px solid var(--rule);background:rgba(42,15,23,.62);
  box-shadow:0 0 0 1px rgba(124,94,34,.35) inset}
/* Without this the table shrinks to the wrapper instead of overflowing, so
   wide tables clip their right-hand columns with nothing to scroll to. */
.tablewrap table{min-width:max-content}
.tablewrap thead th{position:sticky;top:0;background:#3A1420;z-index:2}
/* Pin the label column so nation columns stay identifiable when scrolled. */
.tablewrap.pinned td:first-child,
.tablewrap.pinned th:first-child{position:sticky;left:0;background:#3A1420}
.tablewrap.pinned td:first-child{z-index:1}
.tablewrap.pinned thead th:first-child{z-index:3}
.tablewrap.pinned tbody tr:hover td:first-child{background:#5A2532}
/* Wars are read, not scrubbed: a war and a battle have to be legible without
   dragging sideways, so these tables give up `min-width:max-content` and let
   their cells wrap instead. Numbers still refuse to break mid-figure. */
.tablewrap.fit{overflow-x:hidden}
.tablewrap.fit table{min-width:0;width:100%}
.tablewrap.fit th,.tablewrap.fit td{white-space:normal;overflow-wrap:anywhere}
.tablewrap.fit td.num,.tablewrap.fit th.num{white-space:nowrap;text-align:right}
/* Each side of a battle is a column of its own: nation, then who led it, then
   what it was made of, one line each. Laid out across, the unit list alone was
   wider than the screen. Used in the expanded battle detail, not the row. */
.side{display:flex;flex-direction:column;gap:2px;align-items:flex-start;
  text-align:left}
.side .unit{color:var(--ink-dim);font-size:11px;line-height:1.35}
.side .who{color:var(--ink-dim);font-size:11px;font-style:italic}
/* Battle rows stay one line so many fit on screen; clicking one opens a detail
   row beneath it with the composition either side brought and lost. */
.battlerow,.lgrow{cursor:pointer}
.lgrow:hover td{background:rgba(255,255,255,.07)}
.wnation{margin-top:6px}
.wn-head{display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:8px}
.wntable{width:100%;table-layout:auto}
.wntable th,.wntable td{white-space:nowrap;overflow-wrap:normal;word-break:normal}
.wnation .tablewrap{overflow-x:auto}
.wntable th[data-wn-sort]{cursor:pointer}
.wntable td.num,.wntable th.num{text-align:right}
.wntable .wn-men{min-width:110px}
.wntable .wn-bar{display:block;height:4px;margin-top:3px;opacity:.85}
.wntable tr.idle td{opacity:.55}
.wntable tfoot td{border-top:1px solid var(--rule);color:var(--ink-dim)}
.wn-side{font-size:11px;letter-spacing:.04em;text-transform:uppercase}
.wn-side.att{color:#e8a27c}.wn-side.def{color:#8fb3e0}
.lgtabs{margin-bottom:10px}
.battle-open{margin-top:8px;font-size:12px}
dialog.battlebox{width:min(1000px,94vw);max-height:92vh;padding:0;border:1px solid var(--rule);
  background:var(--ground);color:var(--ink);box-shadow:0 10px 50px rgba(0,0,0,.6)}
dialog.battlebox::backdrop{background:rgba(10,5,8,.68)}
.bt-top{display:flex;align-items:center;gap:12px;padding:14px 18px;border-bottom:1px solid var(--rule);background:rgba(8,25,44,.5)}
.bt-top h3{margin:0;font-family:'Playfair Display',serif;font-size:21px;font-weight:600;flex:1}
.bt-top .rk{font-size:12px}
.bt-body{padding:14px 18px 18px;overflow:auto;max-height:calc(92vh - 62px)}
.bt-sum{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin-bottom:14px}
.bt-sum>div{border:1px solid var(--grid);padding:6px 10px;background:rgba(42,15,23,.5)}
.bt-sum .l{font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-dim)}
.bt-sum .v{font-size:19px;font-family:'Playfair Display',serif}
.bt-armies{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:14px}
.bt-army{border:1px solid var(--grid);padding:12px 14px;background:rgba(42,15,23,.5)}
.bt-army.won{border-color:var(--brass);box-shadow:0 0 0 1px rgba(231,196,100,.35) inset}
.bt-role{font-size:11px;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-dim)}
.bt-army.won .bt-role{color:var(--brass)}
.bt-nation{font-size:18px;margin:2px 0 8px}
.bt-facts{display:grid;grid-template-columns:auto 1fr;gap:3px 14px;margin:0 0 10px;font-size:13px}
.bt-facts dt{color:var(--ink-dim)}.bt-facts dd{margin:0}
.bt-units{width:100%;border-collapse:collapse;font-size:12.5px}
.bt-units td{padding:2px 4px;border-top:1px solid var(--grid)}
.bt-units td.num{text-align:right;font-family:'IBM Plex Mono',monospace}
.bt-units .bar{width:45%}
.bt-units .bar i{display:block;height:6px;background:var(--brass);opacity:.75}
.bt-nav{display:flex;gap:8px;align-items:center;margin-top:14px;flex-wrap:wrap}
.bt-more{margin-top:12px;font-size:12.5px;color:var(--ink-dim)}
.bt-more button{font-size:12px;margin:2px 4px 2px 0}
.battlerow.on{background:rgba(231,196,100,.14)}
.battledetail td{padding:12px 14px 16px;background:rgba(42,15,23,.4);
  border-bottom:1px solid var(--rule)}
.battlesides{display:flex;flex-wrap:wrap;gap:10px 36px}
.battleside{min-width:190px}
.battleside .side{gap:4px}
.battleside .sidehead{display:flex;align-items:baseline;gap:6px;
  font-size:11px;text-transform:uppercase;letter-spacing:.1em;
  color:var(--ink-dim);margin-bottom:3px}
.sidetotal{margin-top:6px;font-size:11px;color:var(--ink-dim)}
.sidetotal b{color:var(--ink);font-weight:500}
/* table-layout:fixed pins every column to its declared share of the width
   from the colgroup, regardless of content -- a long battle name or a wide
   number wraps inside its own cell instead of stretching the table (and the
   page) wider than the screen. auto layout can't guarantee that; it only
   wraps once a cell has nowhere left to grow, which can still be past the
   viewport edge. */
.battletable{table-layout:fixed}
.battletable td,.battletable th{overflow-wrap:anywhere}
/* A picked war opens the way an encyclopedia sets one out: an infobox with
   the name in a box at the top, the flags of the principal belligerents
   under it where the picture would go, the facts a reader looks for first in
   labelled rows, and then each side in a column of its own -- who fought, who
   led them, what they had and what they lost. The goals and the battles sit
   beside it, where the article would be.

   Defenders on the left and attackers on the right, the same way round as
   the battle tables beside it, so a reader never has to swap sides between
   the two.

   Side by side only where the battle table beside the box still has room for
   its eight columns -- about 800px. On a narrower screen the box stands on its
   own and the tables run the full width beneath it. */
.warlayout{display:grid;grid-template-columns:minmax(0,1fr);gap:24px 30px;
  align-items:start}
.ib{max-width:680px}
@media(min-width:1600px){
  .warlayout{grid-template-columns:minmax(0,620px) minmax(0,1fr)}
  .ib{max-width:none}
}
.warmain{min-width:0}
.ib{border:1px solid var(--rule);background:rgba(42,15,23,.62);
  box-shadow:0 0 0 1px rgba(124,94,34,.35) inset;font-size:13px;line-height:1.4}
.ib .rk{color:var(--ink-dim)}
#popcountrydetail .controls[hidden],.popatlas[hidden]{display:none}
.popatlas{display:block;width:100%;height:auto;cursor:pointer}
.popmapbox{position:relative;overflow:hidden;background:#1e2f3d}
.popmapbox[hidden]{display:none}
.popmapbox .popatlas{transform-origin:0 0;touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none}
.popmapbox .popatlas.dragging{cursor:grabbing}
.wmbox{position:relative;overflow:hidden;background:#aad3df;border:1px solid var(--rule)}
.wmbox canvas{display:block;touch-action:none;cursor:grab;user-select:none;-webkit-user-select:none}
.wmbox canvas.dragging{cursor:grabbing}
#wmlegend{right:14px;bottom:14px;width:190px;padding:9px 12px;font-size:10px;letter-spacing:.03em;pointer-events:none}
#wmlegend[hidden]{display:none}
#wmlegend .lg-name{color:var(--brass);margin-bottom:5px;font-size:11px}
#wmlegend .lg-bar{height:9px;border:1px solid rgba(0,0,0,.5);border-radius:1px}
#wmlegend .lg-ends{display:flex;justify-content:space-between;margin-top:3px;opacity:.9}
#wmlegend .lg-note{opacity:.65;margin-top:4px}
#wmlegend .lg-row i{display:inline-block;width:10px;height:10px;margin-right:6px;vertical-align:-1px;border:1px solid rgba(0,0,0,.45)}
.wmbusy{position:absolute;left:50%;top:12px;transform:translateX(-50%);z-index:5;padding:5px 14px;background:rgba(255,255,255,.95);color:#3c4043;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.3);pointer-events:none}
.wmbusy[hidden]{display:none}
.wmreadout{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:8px}
.wmreadout .wm-flag{width:48px;height:32px;object-fit:cover;border:1px solid var(--rule)}
.wmreadout .wm-facts{display:flex;flex-wrap:wrap;gap:2px 16px;align-items:baseline}
.wmreadout .wm-title{font-size:15px;color:var(--brass);flex-basis:100%}
.wmreadout .wm-facts>span{white-space:nowrap}
html.classic .wmbox{box-shadow:var(--bevel-field);border:0}
.popviewbtns{position:absolute;top:10px;right:10px;display:flex;flex-direction:column;gap:4px;z-index:3}
.popviewbtns button{width:30px;height:30px;padding:0;line-height:1;font-size:16px}
#popmaplegend{right:10px;bottom:10px;width:190px;padding:9px 12px;font-size:10px;letter-spacing:.03em;pointer-events:none}
#popmaplegend{right:14px;bottom:14px;width:190px;padding:9px 12px;font-size:10px;letter-spacing:.03em;pointer-events:none}
#popmaplegend[hidden]{display:none}
#popmaplegend.cat{pointer-events:auto;max-height:min(340px,60%);overflow-y:auto}
#popmaplegend .lg-row[data-w]{cursor:pointer;padding:1px 3px;margin:1px -3px;border-radius:2px}
#popmaplegend .lg-row[data-w]:hover{background:rgba(255,255,255,.1)}
#popmaplegend .lg-row.on{background:rgba(224,191,103,.28)}
#popmaplegend .lg-name{color:var(--brass);margin-bottom:5px;font-size:11px}
#popmaplegend .lg-bar{height:9px;border:1px solid rgba(0,0,0,.5);border-radius:1px}
#popmaplegend .lg-ends{display:flex;justify-content:space-between;margin-top:3px;opacity:.9}
#popmaplegend .lg-note{opacity:.65;margin-top:4px}
#popmaplegend .lg-row{margin:2px 0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.popcountrylayout{align-items:start;display:grid;grid-template-columns:minmax(260px,1fr) minmax(0,2fr);gap:24px;margin-bottom:28px}
.popcountrylayout .ib{max-width:none}
#popcountryfacts section{padding:0 16px 16px;margin:0}
.popscope{text-align:center;padding:10px;color:var(--gold);font-size:18px}
.poppie{display:grid;grid-template-columns:minmax(130px,1fr) minmax(110px,1fr);gap:8px;align-items:center}
.poppie svg{width:100%;max-height:240px}
.poppielegend{max-height:220px;overflow:auto;display:flex;flex-direction:column;gap:3px}
.poppiekey{display:flex;align-items:center;text-align:left;border:0;padding:3px;background:transparent;font-size:11px}
.poppiekey i{width:10px;height:10px;flex-shrink:0;margin-right:7px}
.poppiehint{grid-column:1/-1;min-height:36px;font-size:12px;color:#e8d3ae}
#popfind{max-width:210px}
@media(max-width:760px){.popcountrylayout{grid-template-columns:1fr}}
.wartheatre{margin:0;border:0;border-bottom:1px solid var(--rule)}
.wartheatre canvas{display:block;width:100%;height:auto;touch-action:none;outline-offset:-2px}
.wtwrap{position:relative;background:rgb(30,47,61)}
.wtctl{position:absolute;top:8px;right:8px;display:flex;gap:4px;flex-wrap:wrap;justify-content:flex-end;max-width:70%}
.wtctl button{padding:3px 9px;font-size:12px;min-width:28px;background:rgba(30,15,23,.86)}
.wtctl button[aria-pressed="true"]{background:var(--brass);color:var(--ground-deep)}
.wthint{position:absolute;left:8px;bottom:6px;font-size:10.5px;color:var(--ink-dim);background:rgba(30,15,23,.7);padding:2px 6px;pointer-events:none;opacity:.85}
.wttip{max-width:340px;white-space:normal}
.battlerow.maphl td{background:rgba(231,196,100,.2)}
.wartheatre figcaption{padding:8px 12px;font-size:11px;line-height:1.5;color:var(--ink-dim)}
.war-export{display:inline-flex;vertical-align:middle;margin-left:10px;padding:5px;border:0;background:none;color:var(--brass)}
.war-export svg{width:18px;height:18px}
.war-export-status{display:block;font:11px sans-serif;letter-spacing:0;margin-top:5px}
.war-export-status:empty{display:none}
.ibtitle{background:rgba(8,25,44,.86);border-bottom:1px solid var(--rule);
  padding:13px 16px 12px;text-align:center;
  font-family:'Playfair Display',Georgia,serif;font-size:21px;font-weight:600;
  line-height:1.2;color:var(--brass);text-shadow:0 1px 0 rgba(0,0,0,.5);
  overflow-wrap:anywhere}
/* The picture slot: the principal belligerents' flags, large, facing each
   other across a "v". */
.ibbanner{display:flex;align-items:center;gap:14px;padding:16px 14px 15px;
  border-bottom:1px solid var(--grid);
  background:radial-gradient(80% 130% at 50% 0%,rgba(231,196,100,.09),transparent 70%)}
.ibflags{flex:1;min-width:0;display:flex;gap:8px;align-items:center}
.ibflags.left{justify-content:flex-end}
.ibvs{flex:none;font-family:'Playfair Display',Georgia,serif;font-style:italic;
  font-size:19px;color:var(--ink-dim)}
.ibmore{flex:none;font-family:'IBM Plex Mono',ui-monospace,monospace;
  font-size:12px;color:var(--ink-dim)}
.ibflag{flex:none;display:block;width:21px;height:14px;object-fit:fill;
  border:1px solid rgba(0,0,0,.6);box-shadow:0 1px 2px rgba(0,0,0,.35)}
.ibflag.big{width:36px;height:24px}
/* Four great powers on one side shrink to fit their half rather than wrap and
   leave the war leader alone on a second row. */
.ibflag.hero{flex:0 1 60px;width:60px;min-width:0;height:auto;aspect-ratio:3/2}
/* No flag to fly -- a mod with no game beneath it has almost none -- so the
   nation's own colour stands in for the cloth, with its tag on the larger
   ones so it still says whose. */
.ibflag.blank{display:flex;align-items:center;justify-content:center;
  background-image:linear-gradient(180deg,rgba(255,255,255,.18),rgba(0,0,0,.16));
  font:600 9.5px/1 'IBM Plex Mono',ui-monospace,monospace;letter-spacing:.03em;
  color:#2A0F17}
.ibflag.hero.blank{font-size:13px}
.ibfacts{display:grid;grid-template-columns:max-content minmax(0,1fr);
  gap:8px 16px;margin:0;padding:13px 16px 14px}
.ibfacts dt{font-family:'Barlow Condensed','Arial Narrow',sans-serif;
  font-size:12.5px;text-transform:uppercase;letter-spacing:.12em;
  color:var(--ink-dim);padding-top:1px}
.ibfacts dd{margin:0;min-width:0}
.ibfacts ul{margin:0;padding-left:16px}
.ibfacts li{margin:2px 0}
.ibfacts .tagflag{vertical-align:-2px}
.ibband{background:rgba(8,25,44,.86);border-top:1px solid var(--rule);
  border-bottom:1px solid var(--rule);padding:5px 10px;text-align:center;
  font-family:'Playfair Display',Georgia,serif;font-size:12px;font-weight:600;
  text-transform:uppercase;letter-spacing:.16em;color:var(--brass)}
.ibcaption{padding:8px 14px 0;font-size:11.5px;color:var(--ink-dim);
  text-align:center}
.ibcols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr)}
.ibcol{padding:10px 14px 12px;min-width:0}
.ibcol+.ibcol{border-left:1px solid var(--grid)}
.ibside,.ibgroup{font-family:'Barlow Condensed','Arial Narrow',sans-serif;
  text-transform:uppercase;color:var(--ink-dim)}
.ibside{font-size:12px;letter-spacing:.16em;margin-bottom:6px}
/* Which side a column is, said again under every band once the columns are
   stacked and left and right no longer say it. */
.ibside.stacked{display:none}
.ibgroup{font-size:11px;letter-spacing:.14em;margin:9px 0 4px;padding-top:7px;
  border-top:1px dotted rgba(231,196,100,.25)}
.ibnat{display:flex;align-items:center;gap:8px;padding:3px 0;min-width:0}
.ibnat.major{padding:5px 0 6px}
.ibnat b{font-weight:500}
.ibnat.major b{font-family:'Playfair Display',Georgia,serif;font-size:15.5px;
  font-weight:600;line-height:1.2}
/* A name gives way down to its longest word and no further; below that it is
   the date beside it that wraps. Breaking a name anywhere stood "Algeria" one
   letter to a line on a phone. */
.ibwho{flex:1 1 auto;min-width:min-content;overflow-wrap:break-word}
.ibmeta{display:block;font-size:11.5px;color:var(--ink-dim);line-height:1.3;
  margin-top:1px}
.ibaside{flex:0 1 auto;font-size:11.5px;color:var(--ink-dim);text-align:right}
.ibnum{flex:none;margin-left:auto;padding-left:8px;
  font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:12px;
  white-space:nowrap;font-variant-numeric:tabular-nums}
.ibnum small{font-size:11px;color:var(--ink-dim)}
.ibhead{display:flex;justify-content:flex-end;gap:0;font-size:10.5px;
  font-family:'Barlow Condensed','Arial Narrow',sans-serif;
  text-transform:uppercase;letter-spacing:.12em;color:var(--ink-dim)}
.ibhead span,.ibnum.pair span{display:inline-block;min-width:52px;text-align:right}
.ibtotal{display:flex;gap:8px;margin-top:6px;padding-top:6px;
  border-top:1px solid var(--grid);font-weight:500}
.ibtotal .ibnum{font-weight:500;color:var(--brass)}
.ib details>summary{cursor:pointer;list-style:none;color:var(--ink-dim);
  font-size:12px;padding:4px 0 1px}
.ib details>summary::-webkit-details-marker{display:none}
.ib details>summary:hover{color:var(--ink)}
.ib details[open]>summary{display:none}
.ibnote{border-top:1px solid var(--grid);padding:9px 16px 11px;
  font-size:11.5px;line-height:1.45;color:var(--ink-dim)}
.ibnote p{margin:0}
.ibnote p+p{margin-top:4px}
.warbar{display:flex;flex-wrap:wrap;align-items:center;gap:10px 16px;margin-bottom:14px}
.warbar[hidden]{display:none}
/* The legacy layout: the old War Analyzer window, a panel for each side with
   the war and its battles between them. Three across only where the centre
   still has room for its seven columns; stacked, attacker first, below that. */
.lgwar{display:grid;grid-template-columns:minmax(0,1fr);gap:14px;align-items:stretch}
@media(min-width:1100px){
  .lgwar{grid-template-columns:minmax(0,1fr) minmax(0,2fr) minmax(0,1fr)}
}
.lgcentre{display:grid;gap:14px;align-content:start;min-width:0}
.lgpanel{border:1px solid var(--rule);background:rgba(42,15,23,.62);
  box-shadow:0 0 0 1px rgba(124,94,34,.35) inset;padding:14px 16px;min-width:0;
  font-size:13px;line-height:1.5}
.lgpanel .rk{color:var(--ink-dim)}
.lgside{text-align:center}
.lgside .ibflag.hero{width:84px;height:56px;margin:4px auto 14px;flex:none}
.lgside dl,.lggrid{display:grid;grid-template-columns:max-content max-content;
  gap:3px 8px;justify-content:center;margin:0 0 14px}
.lgside dt,.lggrid dt{color:var(--ink-dim);text-align:right}
.lgside dd,.lggrid dd{margin:0;font-weight:600;text-align:left}
.lgside table{text-align:left}
.lgtitle{font-family:'Playfair Display',Georgia,serif;font-size:26px;font-weight:400;
  text-align:center;color:var(--ink);margin:0 0 12px}
.lgcols{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:6px 20px}
.lgcap{text-align:center;color:var(--ink-dim);font-weight:600;margin-bottom:6px}
.lgcols .lggrid{margin:0}
.lgwar th,.lgwar td{white-space:nowrap}
@media(max-width:560px){
  .ibcols{grid-template-columns:minmax(0,1fr)}
  .ibcol+.ibcol{border-left:0;border-top:1px solid var(--grid)}
  .ibside.stacked{display:block}
  .ibfacts{grid-template-columns:minmax(0,1fr);gap:2px 0}
  .ibfacts dd{margin-bottom:8px}
}
/* The belligerent list keeps its "A v B" reading order and wraps within the
   column rather than stretching it. */
.sides{white-space:normal;line-height:1.7}
/* The war-goal and land tables sit outside a .tablewrap, so they need the
   same release from max-content on their own. */
table.mini.fitmini{width:100%;min-width:0;table-layout:auto}
table.mini.fitmini th,table.mini.fitmini td{white-space:normal;
  overflow-wrap:anywhere}
.groupcell{color:var(--brass);background:#54212E !important;position:static !important}
/* A full-width colspan cell cannot stick, so pin the label inside it. */
.groupcell span{position:sticky;left:9px;display:inline-block}
.up{color:#9BD65E}.down{color:var(--minium)}
/* Centre labels sit over the donut hole; they must never eat hover events. */
#milpies text{pointer-events:none}
/* A note explains the figure above it, so it is set to the same width. It had
   a reading measure of its own for a while, which only made it look like the
   text had been cut short of the chart it belongs to -- a paragraph ending
   half a screen inside the frame above it reads as a mistake, and the long
   line is the smaller cost. */
.note{color:var(--ink-dim);font-size:13px;margin:10px 2px 0}
.stackwrap{display:flex;flex-wrap:wrap;gap:7px;margin-top:11px}
.slegend{font-family:'IBM Plex Mono',ui-monospace,monospace;font-size:11.5px;
  color:var(--ink-dim);display:flex;align-items:center;gap:6px}
#popchart rect[data-pop-type]{cursor:pointer}
#popchart rect[data-pop-type]:hover,#popchart rect[data-pop-type]:focus-visible{fill-opacity:1;stroke:var(--brass);stroke-width:1.5}
.slegend i{width:9px;height:9px;display:block}
/* Economy tab */
.econ-tools{display:inline-flex;flex-wrap:wrap;gap:10px;align-items:center}
.econ-tools[hidden]{display:none}
.econ-wrap{max-height:none}
.tablewrap>table.econ-ledger{table-layout:auto;min-width:720px}
#econtable>thead>tr>th:first-child{width:52px}
.econ-ledger th.num,.econ-ledger td.num{text-align:right;white-space:nowrap}
.econ-ledger th.num button{text-align:right}
#econtable th:nth-child(2),#econtable td:nth-child(2){text-align:left;width:34%}
#econtable th:nth-child(2) button{text-align:left}
.econ-ledger td:not(.num),.econ-ledger th:not(.num){text-align:left}
.econ-ledger th:not(.num) button{text-align:left}
.strength-ledger.econ-ledger>thead>tr>th:first-child{width:auto}
#econtable td:first-child{color:var(--ink-dim)}
#econmetric{max-width:220px}
.econ-how{margin:2px 2px 10px;font-size:13px;color:var(--ink-dim)}
.econ-how>summary{cursor:pointer;color:var(--brass);width:max-content}
.econ-how>div{margin-top:6px;max-width:78ch;line-height:1.5}
.econ-how b{color:var(--ink)}
.econ-ledger th[draggable="true"]{cursor:grab}
.econ-ledger th.drop-target{box-shadow:inset 3px 0 0 var(--brass)}
.econ-ledger tr.econ-world td{background:rgba(231,196,100,.1);color:var(--brass);font-weight:500;border-bottom:1px solid var(--rule)}
.econ-ledger td .nation-toggle{padding:4px 0}
.econ-dot{display:inline-block;width:11px;height:11px;border-radius:2px;flex:none}
.econ-dot.big{width:22px;height:22px}
.econ-pager{display:flex;gap:14px;align-items:center;margin:12px 0;flex-wrap:wrap;color:var(--ink-dim);font-size:13px}
.econ-cols{position:relative}
.econ-cols>summary{cursor:pointer;padding:6px 8px;border:1px solid var(--rule);font-size:12px;list-style:none}
.econ-colmenu{position:absolute;z-index:20;top:100%;left:0;margin-top:4px;min-width:250px;max-height:360px;overflow:auto;
  background:var(--ground-deep);border:1px solid var(--rule);padding:8px}
.econ-colrow{display:flex;align-items:center;gap:6px;padding:2px 0}
.econ-colrow label{flex:1;font-size:13px}
.econ-colrow button{padding:1px 7px;font-size:12px}
.econ-reset{margin-top:8px;font-size:12px}
.econ-strip{grid-template-columns:repeat(5,minmax(0,1fr))}
.econ-strip>div{border-bottom:1px solid var(--grid)}
.econ-strip .military-stat{font-size:26px}
.econ-split{display:flex;height:16px;margin:4px 0 10px;border:1px solid var(--rule);background:rgba(0,0,0,.25)}
.econ-split>span{display:block;height:100%}
.econ-splitrow{display:flex;justify-content:space-between;gap:12px;padding:5px 0;border-bottom:1px solid var(--grid);font-size:13px;flex-wrap:wrap}
.econ-page h2{border:0}
.econ-sub{margin:-6px 0 12px;color:var(--ink-dim);font-size:13px}
.econ-sub b{color:var(--ink);font-weight:500}
.econ-pies{display:grid;grid-template-columns:repeat(auto-fit,minmax(330px,1fr));gap:18px;margin:6px 0 22px}
.econ-pie .econ-piebody{display:flex;gap:16px;align-items:flex-start;flex-wrap:wrap;padding:8px 2px 4px}
.econ-pie svg{width:190px;height:190px;flex:none}
.econ-pieleg{flex:1;min-width:150px;font-size:12px}
.econ-pieleg button{display:flex;gap:6px;align-items:center;width:100%;padding:1px 2px;margin:0;border:0;background:none;
  color:inherit;font:inherit;text-align:left;cursor:pointer;border-radius:2px}
.econ-pieleg button:hover,.econ-pieleg button:focus-visible{background:rgba(255,255,255,.1)}
.econ-pieleg i{width:10px;height:10px;flex:none;border:1px solid rgba(0,0,0,.4)}
.econ-pieleg .v{margin-left:auto;font-family:'IBM Plex Mono',monospace;opacity:.85;white-space:nowrap}
.econ-pienote{font-size:12px;color:var(--ink-dim);margin:2px 0 0}
.econ-history .chart-toolbar{margin-bottom:8px}
/* ===== countries and military rankings ===== */
.ct-dim{fill:var(--ink-dim)}.ct-ink{fill:var(--ink)}
.ct-head{display:flex;gap:18px;align-items:center;flex-wrap:wrap;margin:6px 0 18px}
.ct-head .ct-flag{width:84px;height:56px;object-fit:cover;border:1px solid var(--rule);box-shadow:0 2px 8px rgba(0,0,0,.4)}
.ct-flag.blank{display:inline-block}
.ct-title{min-width:0;flex:1}
.ct-title h2{margin:0;padding:0;border:0;font-size:30px;letter-spacing:.02em;text-transform:none}
.ct-title .econ-sub{margin:2px 0 0}
.ct-badges{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}
.ct-badge{font-size:12px;border:1px solid var(--rule);padding:2px 9px;color:var(--ink);background:rgba(8,25,44,.5)}
.ct-badge.gp{background:var(--brass);color:var(--ground-deep);border-color:var(--gilt-lo);font-weight:600}
.ct-badge.war{border-color:var(--minium);color:var(--minium)}
.ct-jumps{display:flex;flex-wrap:wrap;gap:6px;align-self:flex-start}
.ct-link{font-size:12px;padding:3px 10px}
.ct-tiles{grid-template-columns:repeat(auto-fit,minmax(150px,1fr))}
.ct-tiles>div{border-bottom:1px solid var(--grid)}
.ct-tiles .military-stat{font-size:26px}
.ct-sub{font-size:12px;color:var(--ink-dim);margin-top:2px}
.ct-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));gap:18px;align-items:start;margin:4px 0 22px}
.ct-grid .ib{max-width:none}
.ct-grid .ibtitle{text-align:left;font-size:17px}
.ct-barrow{display:grid;grid-template-columns:minmax(80px,38%) 1fr auto;gap:8px;align-items:center;font-size:12.5px;padding:2px 0}
.ct-bl{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ct-bt{display:block;height:10px;background:rgba(0,0,0,.28);border:1px solid var(--grid)}
.ct-bt i{display:block;height:100%}
.ct-bv{font-family:'IBM Plex Mono',monospace;color:var(--ink-dim);white-space:nowrap;text-align:right}
.ct-list{margin:4px 0 8px;padding-left:18px;font-size:13px}
.ct-list li{margin:2px 0}
.ct-actions{display:flex;gap:8px;flex-wrap:wrap;margin-top:12px}
.ct-h2{border:0;margin:6px 0 0}
.ct-nomargin{margin-top:2px}
.ct-charts{display:grid;grid-template-columns:repeat(auto-fit,minmax(340px,1fr));gap:16px;margin:12px 0}
.ct-chart{max-width:none}
.ct-chart .ibtitle{text-align:left;font-size:15px;padding:9px 14px}
.ct-svg{display:block;width:100%;height:auto}
.ct-axis{stroke:var(--grid);stroke-width:1}
.ct-now{stroke:var(--ink-dim);stroke-width:1;stroke-dasharray:3 3}
.ct-hit{cursor:pointer}.ct-hit:hover{fill:rgba(255,255,255,.08)}
.ct-pad{padding:10px 14px}
.ct-grid .tablewrap{max-height:none;margin:6px 0}
.mini-wars td{white-space:normal;font-size:12px}
.mk-h{margin:14px 0 6px;font-size:13px;color:var(--brass);font-weight:600;letter-spacing:.04em;text-transform:uppercase}
.mk-flag .military-flag{width:24px;height:16px}
.mk-chip{display:inline-flex;align-items:center;gap:6px;font-size:12px;padding:2px 8px;border:1px solid var(--grid)}
.mk-chip i{width:11px;height:11px;border:1px solid rgba(0,0,0,.4)}
.mk-meter{display:inline-block;width:46px;height:8px;margin-right:8px;background:rgba(0,0,0,.3);border:1px solid var(--grid);vertical-align:middle}
.mk-meter i{display:block;height:100%;background:var(--brass)}
.mk-tech th,.mk-tech td{white-space:nowrap}
.mk-tech td.mk-unlock{white-space:normal;font-size:12px;max-width:260px}
.mk-total td{border-top:2px solid var(--rule);font-weight:600}
.mk-best{color:var(--brass);font-weight:600}
.mk-yes{color:var(--brass)}.mk-no{color:var(--ink-dim);opacity:.5}
.mk-group td{background:rgba(8,25,44,.7);color:var(--brass);font-weight:600;letter-spacing:.04em}
.mk-views{margin-bottom:10px}
#mkrank[hidden],#mkcmd[hidden],#mktech[hidden]{display:none}
#cmdetail .military-country-page{margin-top:20px}
#rktable .econ-wrap,#cmtable .econ-wrap{max-height:620px}
.segments[hidden]{display:none}
.mk-strip .military-stat{font-size:22px;line-height:1.25;margin-top:2px}
#rktable th:nth-child(2),#rktable td:nth-child(2){width:24%}
#cmtable th:nth-child(2),#cmtable td:nth-child(2){width:17%;white-space:nowrap}
#cmtable th:nth-child(3),#cmtable td:nth-child(3){width:20%}
#rktable td:first-child,#cmtable td:first-child{color:var(--ink-dim)}
#cmdetail .strength-ledger td,#cmdetail .strength-ledger th{white-space:normal;overflow:visible;text-overflow:clip;vertical-align:top}
#cmdetail .strength-ledger td.num,#cmdetail .strength-ledger th.num{white-space:nowrap}
#cmdetail th:nth-child(2),#cmdetail td:nth-child(2){width:22%}
#cmdetail th:nth-child(4),#cmdetail td:nth-child(4){width:24%}
.ct-tagbtn,html.classic .ct-tagbtn{border:0;background:none;box-shadow:none;padding:0;margin:0;color:var(--brass);text-decoration:underline;font:inherit;cursor:pointer;text-align:left}
.ct-tagbtn:hover{color:var(--gilt-hi)}
html.classic .ct-tagbtn{color:#000080}
.ct-grid .econ-ledger,.ct-grid .tablewrap>table.econ-ledger{min-width:0;width:100%}
.mk-matrix thead th{white-space:normal;vertical-align:bottom}
/* ===== step 50: grouped navigation, industry, stability, geopolitics, chronicle ===== */
.navgroups{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 12px}
.navgroup{font-family:'Playfair Display',Georgia,serif;text-transform:uppercase;letter-spacing:.16em;font-size:12px;font-weight:600;padding:7px 18px;border:1px solid var(--rule);background:rgba(8,25,44,.4);color:var(--ink-dim);cursor:pointer}
.navgroup:hover{color:var(--ink)}
.navgroup[aria-pressed="true"]{background:var(--brass);color:var(--ground-deep);border-color:var(--gilt-lo)}
.tab.off{display:none}
html.classic .navgroups{padding:6px 4px 0;gap:2px;margin:0}
html.classic .navgroup{background:#C0C0C0;color:#000;text-transform:none;letter-spacing:0;font-family:inherit;font-size:12px;font-weight:400;border:0;padding:4px 14px;
  box-shadow:inset 1px 1px #FFFFFF,inset -1px -1px #404040,inset -2px -2px #808080,inset 2px 2px #DFDFDF}
html.classic .navgroup[aria-pressed="true"]{background:#000080;color:#fff;font-weight:700}
.s5-missing{border:1px dashed var(--rule);padding:9px 14px;margin:12px 0;font-size:13px;color:var(--ink-dim);max-width:112ch;line-height:1.5}
.s5-missing b{color:var(--brass)}
.s5-lead{font-size:16px;line-height:1.5;margin:12px 0 14px;max-width:92ch}
.s5-h3{margin:28px 0 8px;font-family:'Playfair Display',Georgia,serif;font-size:18px;color:var(--brass);font-weight:600}
.s5-mix{display:flex;height:28px;border:1px solid var(--rule);margin:8px 0 6px;overflow:hidden}
.s5-mix span{display:block;height:100%;font-size:11px;line-height:28px;color:#1b1010;overflow:hidden;white-space:nowrap;padding-left:5px;box-sizing:border-box}
.s5-lines{margin:6px 0 10px}
.s5-endlabel{font-family:'IBM Plex Sans',sans-serif}
#indbody .econ-wrap,#stbody .econ-wrap,#geobody .econ-wrap,#chbody .econ-wrap{max-height:640px}
#indbody td:first-child,#stbody td:first-child{color:var(--ink-dim)}
#indbody .nation-toggle,#stbody .nation-toggle,#geobody .nation-toggle{display:inline-flex;align-items:center;gap:6px}
#indbody .strength-ledger td,#indbody .strength-ledger th{white-space:nowrap}
html.classic .s5-h3{color:#000080}
html.classic .s5-missing{border-color:#808080}
.geo-grid{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:18px;align-items:start;margin-top:12px}
@media (max-width:1100px){.geo-grid{grid-template-columns:1fr}}
.geo-fig{margin:0;border:1px solid var(--rule);background:rgba(6,16,30,.55)}
.geo-svg{width:100%;height:auto;display:block;touch-action:none}
.geo-node{cursor:pointer}
.geo-node:focus-visible circle{stroke:var(--brass);stroke-width:3}
.geo-label{fill:var(--ink);paint-order:stroke;stroke:rgba(10,12,22,.85);stroke-width:3px;stroke-linejoin:round;pointer-events:none}
.geo-edge{pointer-events:stroke}
.geo-key{display:inline-flex;align-items:center;gap:7px}
.geo-key i{display:inline-block;width:18px;height:4px}
.geo-key[aria-pressed="false"]{opacity:.45}
.geo-side{min-width:0}
.geo-list{list-style:none;margin:6px 0 12px;padding:0;font-size:13px;line-height:1.7}
.geo-list li{display:flex;flex-wrap:wrap;gap:0 6px;align-items:center}
.geo-h4{margin:14px 0 2px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--brass);font-weight:600}
.geo-selhead{display:flex;gap:12px;align-items:center;margin-bottom:6px}
.geo-selhead .ct-flag{width:60px;height:40px;object-fit:cover;border:1px solid var(--rule)}
html.classic .geo-fig{background:#fff;border-color:#808080}
html.classic .geo-label{fill:#000;stroke:#fff}
.geo-list .nation-toggle{border:0;background:transparent;box-shadow:none;padding:0;font-size:13px}
.geo-list .nation-toggle:hover span{text-decoration:underline}
.geo-list .military-flag{width:22px;height:15px;object-fit:cover}
.geo-pairs li{display:block;line-height:1.9}
.geo-pairs li .nation-toggle{margin-right:2px}
.econ-ledger td.is-picked{box-shadow:inset 3px 0 0 var(--brass,#C9A24B);font-weight:600}
.ind-sel .note button{margin-left:.4em}
/* ===== step 55: electorate and upper house ===== */
.el-bar{display:flex;height:16px;border:1px solid var(--grid);margin:6px 0 8px;overflow:hidden;background:rgba(0,0,0,.28)}
.el-bar i{display:block;height:100%;border-right:1px solid rgba(0,0,0,.45)}
.el-bar i:last-child{border-right:0}
.el-big{margin:8px 0 4px;font-size:14px}
.el-big b{color:var(--brass)}
.el-rule{margin:6px 0 2px}
.el-table td:nth-child(n+2),.el-table th:nth-child(n+2){text-align:right}
.ch-list{display:flex;flex-direction:column;margin:10px 0 6px;max-width:112ch;border-left:2px solid var(--rule)}
.ch-ev{display:grid;grid-template-columns:58px minmax(0,1fr);gap:12px;align-items:baseline;text-align:left;width:100%;padding:7px 12px;margin:0;border:0;border-bottom:1px solid rgba(255,255,255,.07);border-radius:0;background:transparent;color:var(--ink);font:inherit;font-size:14px;line-height:1.45;cursor:pointer;box-shadow:none;text-transform:none;letter-spacing:0}
.ch-ev:hover,.ch-ev:focus-visible{background:rgba(231,196,100,.09)}
.ch-year{font-family:'Playfair Display',Georgia,serif;font-size:15px;font-weight:600;color:var(--brass)}
.ch-meta{display:block;margin-top:1px;font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--ink-dim)}
.ch-player{box-shadow:inset 3px 0 var(--brass)}
.ch-frame{cursor:default;color:var(--ink-dim);font-style:italic;background:rgba(6,16,30,.45)}
.ch-frame:hover{background:rgba(6,16,30,.45)}
.ch-then{display:grid;grid-template-columns:repeat(auto-fit,minmax(600px,1fr));gap:18px}
.ch-table{width:100%;border-collapse:collapse;font-size:13px}
.ch-table caption{caption-side:top;text-align:left;padding:4px 8px;font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:600;color:var(--brass)}
.ch-then .ch-table{table-layout:fixed}
.ch-then .ch-table th:first-child,.ch-then .ch-table td:first-child{width:30px}
.ch-then .ch-table td{white-space:normal;overflow-wrap:anywhere}
.ch-table th{text-align:left;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--brass);border-bottom:1px solid var(--rule);padding:4px 8px;font-weight:600}
.ch-table td{padding:4px 8px;border-bottom:1px solid rgba(255,255,255,.06);vertical-align:middle}
.ch-table td .nation-toggle{display:inline-flex;align-items:center;gap:6px;border:0;background:transparent;box-shadow:none;padding:0;font-size:13px}
.ch-table td .nation-toggle:hover span{text-decoration:underline}
.ch-table .military-flag{width:22px;height:15px;object-fit:cover}
.ch-main td,.ch-info td,.ch-table td{text-align:left}
.ch-main .ch-wide td:nth-child(4){text-align:right}
.ch-check{display:inline-flex;gap:6px;align-items:center;font-size:13px}
.ch-article{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:28px;align-items:start;max-width:1180px;margin-top:14px}
.ch-main{grid-column:1;grid-row:1;font-family:Georgia,'Times New Roman',serif;font-size:16px;line-height:1.65;max-width:80ch}
.ch-main p{margin:0 0 12px}
.ch-title{font-family:'Playfair Display',Georgia,serif;font-size:28px;font-weight:600;margin:0 0 2px;padding-bottom:6px;border-bottom:1px solid var(--rule);color:var(--ink)}
.ch-sub{margin:0 0 16px;font-size:13px;font-style:italic;color:var(--ink-dim)}
.ch-h2{font-family:'Playfair Display',Georgia,serif;font-size:22px;font-weight:600;margin:32px 0 8px;padding-bottom:3px;border-bottom:1px solid var(--rule);color:var(--ink)}
.ch-h3{font-family:'Playfair Display',Georgia,serif;font-size:17px;font-weight:600;margin:20px 0 4px;color:var(--brass)}
.ch-main ul{margin:6px 0 14px 22px;padding:0}
.ch-main li{margin:3px 0;font-size:15px;line-height:1.5}
.ch-main .ch-wide td,.ch-main .ch-wide th{white-space:normal}
.ch-main .ch-wide{font-family:'IBM Plex Sans',sans-serif;margin:8px 0 16px}
.ch-info{grid-column:2;grid-row:1;width:100%;table-layout:fixed;border-collapse:collapse;font-size:13px;border:1px solid var(--rule);background:rgba(6,16,30,.55);font-family:'IBM Plex Sans',sans-serif;line-height:1.45}
.ch-info caption{caption-side:top;padding:9px 10px;font-family:'Playfair Display',Georgia,serif;font-size:15px;font-weight:600;color:var(--brass);background:rgba(231,196,100,.12);border:1px solid var(--rule);border-bottom:0;text-align:center}
.ch-info th,.ch-info td{white-space:normal;overflow-wrap:anywhere}
.ch-info th{text-align:left;vertical-align:top;width:40%;padding:5px 9px;font-weight:600;color:var(--ink-dim);border-top:1px solid rgba(255,255,255,.07)}
.ch-info td{padding:5px 9px;border-top:1px solid rgba(255,255,255,.07)}
@media (max-width:900px){.ch-article{grid-template-columns:1fr}.ch-info{grid-column:1;grid-row:1}.ch-main{grid-row:2}}
@media print{.navgroups,.tabs,#chbar,.themebtn,.controls,.ledger-toolbar{display:none!important}.ch-article{display:block}.ch-info{width:300px;float:right;margin:0 0 12px 18px}}
html.classic .ch-ev{color:#000;border-bottom-color:#C0C0C0}
html.classic .ch-ev:hover{background:#000080;color:#fff}
html.classic .ch-ev:hover .ch-year,html.classic .ch-ev:hover .ch-meta{color:#fff}
html.classic .ch-year,html.classic .ch-table th,html.classic .ch-table caption,html.classic .ch-h3,html.classic .ch-info caption{color:#000080}
html.classic .ch-frame,html.classic .ch-frame:hover{background:#fff;color:#000}
html.classic .ch-list{border-left-color:#808080}
html.classic .ch-info{background:#fff;border-color:#808080}
html.classic .ch-title,html.classic .ch-h2,html.classic .ch-main{color:#000}
html.classic .ch-title,html.classic .ch-h2{border-bottom-color:#808080}
html.classic .ch-table td{border-bottom-color:#C0C0C0}
.econ-bar,.econ-slice{cursor:pointer}
.econ-bar:hover text,.econ-bar:focus-visible text{fill:var(--brass)}
.econ-slice:hover,.econ-slice:focus-visible{stroke:var(--brass);stroke-width:2.5}
@media(max-width:900px){.econ-strip{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:550px){.econ-strip{grid-template-columns:repeat(2,minmax(0,1fr))}}
footer{color:var(--ink-dim);font-size:12.5px;border-top:1px solid var(--rule);
  padding-top:14px;margin-top:8px}
/* Strength returns: one compact ledger with details on demand. */
.segments{display:inline-flex;gap:0;flex-wrap:wrap}
.segments button{border-radius:0;margin:0}
.segments button[aria-pressed="true"]{background:var(--brass);color:var(--ground-deep);box-shadow:inset 0 -3px 0 var(--gilt-lo)}
.ledger-heading{display:flex;align-items:center;justify-content:space-between;gap:18px}
.ledger-heading h2{border:0;margin:0;padding:0}
.ledger-heading .tb-label{margin:0 0 5px}
.ledger-toolbar{padding:14px 0;border-top:1px solid var(--rule);border-bottom:1px solid var(--rule)}
.strength-ledger{width:100%;font-variant-numeric:tabular-nums}
.strength-ledger th button{border:0;background:transparent;color:var(--ink-dim);padding:5px 0}
.strength-ledger th[aria-sort="ascending"] button::after{content:" ↑"}
.strength-ledger th[aria-sort="descending"] button::after{content:" ↓"}
.strength-ledger td:first-child,.strength-ledger th:first-child{text-align:left}
.strength-ledger .nation-toggle{text-align:left;background:transparent;border:0;color:var(--ink);padding:6px 0;white-space:normal}
.strength-ledger .nation-toggle[aria-expanded="true"]{color:var(--brass)}
.strength-ledger .return-details>td{text-align:left;white-space:normal;background:rgba(0,0,0,.15);padding:18px}
.return-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:24px}
.return-grid h3{margin:0 0 10px;color:var(--brass);font-size:14px}
.return-grid dl{margin:0}.return-grid dl>div{display:flex;justify-content:space-between;gap:16px;border-bottom:1px solid var(--grid);padding:5px 0}
.return-grid dd{margin:0;font-family:'IBM Plex Mono',monospace}.return-grid dt{color:var(--ink-dim)}
.return-details[hidden],[id^="compare-"][hidden]{display:none}
@media(max-width:650px){.ledger-heading{align-items:flex-start;flex-direction:column}.strength-ledger{min-width:650px}}
.military-ledger-wrap{max-height:none}
.tablewrap>table.strength-ledger{min-width:650px;table-layout:fixed}
.strength-ledger>thead>tr>th:first-child{width:34%}
.strength-ledger>thead>tr>th{white-space:normal}
.strength-ledger>thead>tr>th button{white-space:normal}
/* Country dossiers share the infobox vocabulary of Population and Wars. */
.strength-ledger .strength-row{cursor:pointer}
.strength-ledger .strength-row:hover{background:rgba(231,196,100,.09)}
.strength-ledger .strength-row:has([aria-expanded="true"]){background:rgba(231,196,100,.12)}
.strength-ledger .nation-toggle{display:inline-flex;align-items:center;gap:10px;font-size:14px}
.military-flag{width:30px;height:20px;object-fit:fill;box-shadow:0 0 0 1px rgba(0,0,0,.5);flex:none}
.military-flag.blank{display:inline-block;border:1px solid var(--rule)}
.military-dossier{display:grid;grid-template-columns:minmax(240px,1fr) minmax(0,2fr);gap:20px;align-items:start}
.military-dossier .ib{max-width:none;min-width:0}
.military-identity{padding:22px 16px;text-align:center;border-bottom:1px solid var(--rule);background:rgba(8,25,44,.35)}
.military-identity .military-flag{width:90px;height:60px;margin-bottom:12px}
.military-number{font-family:'Barlow Condensed',sans-serif;font-size:46px;line-height:1.2;color:var(--brass)}
.military-identity .tb-label{margin:5px 0 0}
.military-facts{padding:16px}.military-facts .return-grid{display:block}
.military-main{min-width:0}.military-main .ibtitle{text-align:left;font-size:18px}
.military-rivals{margin-bottom:20px}.military-rivals .controls{padding:12px 14px;margin:0}
.military-rivals .note{padding:0 14px 12px;margin:0}
.strength-ledger .rival-table{width:100%;min-width:0;table-layout:auto;font-size:12px}
.strength-ledger .rival-table td,.strength-ledger .rival-table th{padding:10px;text-align:right;white-space:nowrap}
.strength-ledger .rival-table td:first-child,.strength-ledger .rival-table th:first-child{text-align:left}
.rival-name{white-space:normal;display:flex;align-items:center;gap:8px}.rival-name .military-flag{width:24px;height:16px}
.military-rivals .tablewrap{max-height:none;border:0;margin-bottom:12px}
.military-menu{padding:14px}.military-menu .segments{margin-bottom:16px}
.military-menu .return-grid{grid-template-columns:1fr}
.military-menu .note{margin-bottom:0}
@media(max-width:1000px){.military-dossier{grid-template-columns:1fr}.military-identity{padding:12px}.military-identity .military-flag{width:60px;height:40px}}
#military-browse[hidden],#military-country[hidden]{display:none}
#miloverview.country-open>.ledger-heading,#miloverview.country-open>.note,#miloverview.country-open>.ledger-toolbar .picker{display:none}
.military-country-header{display:flex;align-items:center;gap:14px;margin-bottom:18px;flex-wrap:wrap}
.military-country-header h2{margin:0;padding:0;border:0;font-size:23px;letter-spacing:.03em;text-transform:none}
.military-country-header .military-flag{width:42px;height:28px}
.military-country-header .note{margin-left:auto}
.military-strength-strip{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));border:1px solid var(--rule);background:rgba(8,25,44,.65);margin-bottom:20px}
.military-strength-strip>div{padding:14px 18px;border-right:1px solid var(--grid)}
.military-strength-strip>div:last-child{border:0}
.military-stat{font:32px 'Barlow Condensed',sans-serif;color:var(--brass)}
.military-country-body{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;align-items:start;margin-bottom:20px}
.military-country-page .ib{max-width:none}
.military-country-page .ibtitle{text-align:left;font-size:17px}
.military-capacity-content{padding:14px}
.military-capacity .return-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}
.military-capacity .return-grid dl>div{align-items:baseline;gap:10px}
.military-capacity .return-grid dd{flex:none}
.military-capacity .return-grid>div:only-child{grid-column:1/-1}
.military-capacity .note:empty{display:none}
.military-inventory .tablewrap{border:0;max-height:none;margin:0}
.military-inventory th:first-child,.military-inventory td:first-child{text-align:left}
.military-rivals .rival-table{min-width:0;width:100%}
.military-help{font-size:12px;color:var(--ink-dim);padding:10px 14px}
.military-help summary{cursor:pointer}.military-help p{margin-bottom:0}
.military-delta{display:block;font-size:10px;color:var(--ink-dim);font-weight:normal}
@media(max-width:900px){.military-country-body{grid-template-columns:1fr}.military-strength-strip{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media(max-width:550px){.military-capacity .return-grid{grid-template-columns:1fr}.military-strength-strip{grid-template-columns:repeat(2,minmax(0,1fr))}.military-country-header h2{font-size:19px}}
.military-forces-column{display:flex;flex-direction:column;gap:20px;min-width:0}
.military-forces-column .military-rivals{margin-bottom:0}
.military-forces-column .rival-table{font-size:11px}
.military-forces-column .rival-table td,.military-forces-column .rival-table th{padding:8px 6px}
.military-forces-column .rival-table button{font-size:11px;padding:5px 7px}
.military-forces-column .military-delta{white-space:normal}
.military-composition-history{margin-top:6px}
.nation-identity{display:inline-flex;align-items:center;gap:10px;text-align:left}
#poptable .nation-identity{font-size:14px}
#poptable th:nth-child(2),#poptable td:nth-child(2){text-align:left}
#popcountryfacts .ibtitle .military-flag{width:42px;height:28px}
#popcountryfacts .ibtitle .nation-identity{justify-content:center}

/* =====================================================================
   Classic look: a late-1990s Windows program. Switched on by the button at
   the end of the tab row, which puts `classic` on <html>; everything here
   sits below that class, so without it the page is untouched.
   ===================================================================== */
.themebtn{margin-left:auto;align-self:center;font-size:12px;padding:5px 10px}
html.classic{
  --ground:#C0C0C0; --ground-deep:#008080; --panel:#C0C0C0;
  --rule:#808080; --grid:#A0A0A0;
  --ink:#000000; --ink-dim:#404040;
  --brass:#000080; --minium:#800000;
  --gilt-hi:#FFFFFF; --gilt-lo:#808080;
  --parchment:#FFFFE1;
  --sheet-pad:6px;
  --bevel-out:inset -1px -1px #404040,inset 1px 1px #FFFFFF,inset -2px -2px #808080,inset 2px 2px #DFDFDF;
  --bevel-in:inset -1px -1px #FFFFFF,inset 1px 1px #404040,inset -2px -2px #DFDFDF,inset 2px 2px #808080;
  --bevel-field:inset -1px -1px #FFFFFF,inset 1px 1px #808080,inset -2px -2px #DFDFDF,inset 2px 2px #404040;
  color-scheme:light;
}
html.classic,html.classic body{background:#008080}
html.classic *{
  border-radius:0 !important;text-shadow:none !important;
  font-family:Tahoma,"MS Sans Serif",Verdana,"DejaVu Sans",Arial,sans-serif !important;
  letter-spacing:normal !important;
}
html.classic .mono,html.classic pre,html.classic code,html.classic td.num,
html.classic .tb-value.mono,html.classic .endlab{
  font-family:"Lucida Console","Courier New",monospace !important}
html.classic body{font-size:12px;line-height:1.35;-webkit-font-smoothing:auto;color:#000}

/* the program window */
html.classic .sheet{
  background:#C0C0C0;border:0;max-width:min(1800px,98vw);margin:8px auto;
  padding:3px 3px 8px;min-height:0;
  box-shadow:inset -1px -1px #404040,inset 1px 1px #DFDFDF,inset -2px -2px #808080,inset 2px 2px #FFFFFF,3px 3px 0 rgba(0,0,0,.45) !important;
}
html.classic .titleblock{
  background:linear-gradient(90deg,#000080,#1084D0);border:0;
  display:flex;align-items:center;gap:18px;padding:3px 4px;margin-bottom:6px;color:#fff;
}
html.classic .titleblock>div{padding:0;border:0;display:flex;align-items:baseline;gap:6px}
html.classic .tb-label{color:#404040;margin:0;font-size:11px;text-transform:none}
html.classic .titleblock .tb-label{color:#C0D8F8}
html.classic .titleblock .tb-label::after{content:":"}
html.classic #mapworld{color:#C0D8F8}
html.classic .tb-value,html.classic h1.tb-value{
  color:#fff;font-size:12px;font-weight:700;line-height:1.2}
html.classic .titleblock>div:first-child{margin-right:auto}
html.classic .titleblock>div:first-child .tb-label{display:none}
html.classic h1.tb-value::before{content:"\25A3\00A0"}

/* property-sheet tabs */
html.classic .tabs{border-bottom:2px solid #FFFFFF;margin:0 0 0;padding:4px 4px 0;position:relative;gap:0;align-items:flex-end}
html.classic .tab{
  background:#C0C0C0;color:#000;text-transform:none;font-size:12px;font-weight:400;
  border:0;padding:4px 12px 3px;margin:0 -1px -2px 0;position:relative;top:0;
  box-shadow:inset 1px 1px #FFFFFF,inset -1px 0 #404040,inset -2px 0 #808080,inset 2px 2px #DFDFDF !important;
}
html.classic .tab[aria-selected="true"]{
  background:#C0C0C0;color:#000;font-weight:700;padding:6px 14px 5px;margin-top:-2px;z-index:2;
  box-shadow:inset 1px 1px #FFFFFF,inset -1px 0 #404040,inset -2px 0 #808080,inset 2px 2px #DFDFDF !important;
}
html.classic .tab:focus-visible,html.classic button:focus-visible,html.classic select:focus-visible,
html.classic input:focus-visible{outline:1px dotted #000;outline-offset:-4px}
html.classic [role="tabpanel"]{
  background:#C0C0C0;padding:10px 8px 4px;margin:0 4px 0;
  box-shadow:inset -1px -1px #404040,inset 1px 1px #FFFFFF,inset -2px -2px #808080;
  border-top:0;
}

/* section headings become small title bars */
html.classic section{margin-bottom:14px}
html.classic h2{
  background:linear-gradient(90deg,#000080,#1084D0);color:#fff;text-transform:none;
  font-size:12px;font-weight:700;padding:2px 5px;margin:0 0 6px;border:0;
}
html.classic h3,html.classic h4{color:#000;text-transform:none}

/* buttons, lists, fields */
html.classic select,html.classic button,html.classic input[type=search],html.classic input[type=text],
html.classic input[type=number]{
  font-size:12px;color:#000;background:#C0C0C0;background-image:none;border:0;padding:4px 9px;
  box-shadow:var(--bevel-out);
}
html.classic button:active,html.classic button[aria-pressed="true"],
html.classic .controls > button[aria-pressed="true"],html.classic .chart-toolbar > button[aria-pressed="true"]{
  background:#C0C0C0;color:#000;font-weight:700;border:0;box-shadow:var(--bevel-in);padding:5px 8px 3px 10px}
html.classic .controls > button:disabled,html.classic .chart-toolbar > button:disabled,
html.classic button:disabled{color:#808080;background:#C0C0C0;border:0;opacity:1;
  text-shadow:1px 1px #fff !important;box-shadow:var(--bevel-out)}
html.classic input[type=search],html.classic input[type=text],html.classic input[type=number],
html.classic select{background:#fff;box-shadow:var(--bevel-field)}
html.classic select{padding:3px 4px}
html.classic option{background:#fff;color:#000}
html.classic option:checked{background:#000080;color:#fff}
html.classic .picker-panel{background:#C0C0C0;border:0;box-shadow:var(--bevel-out),2px 2px 0 rgba(0,0,0,.45) !important}
html.classic .picker-opt{color:#000;border-bottom:0;background:#fff}
html.classic .picker-opt:hover,html.classic .picker-opt[aria-selected="true"]{background:#000080;color:#fff}
html.classic .picker-list{background:#fff;border:0;box-shadow:var(--bevel-field)}
html.classic .timeline::-webkit-slider-runnable-track{background:#808080;height:4px;border:1px solid #fff;border-color:#404040 #fff #fff #404040}
html.classic .timeline::-moz-range-track{background:#808080;height:4px}
html.classic .timeline::-webkit-slider-thumb{background:#C0C0C0;border:0;box-shadow:var(--bevel-out);width:11px;height:20px;margin-top:-9px}
html.classic .timeline::-moz-range-thumb{background:#C0C0C0;border:1px solid #404040;width:11px;height:20px}

/* panels */
html.classic .chart-toolbar{border-bottom:1px solid #808080;background:#C0C0C0;padding:5px 6px}
html.classic .table-frame,html.classic .ib,html.classic .lgpanel,html.classic .military-strength-strip,
html.classic .bt-army{
  background:#C0C0C0;border:0;box-shadow:var(--bevel-field)}
html.classic .ibtitle,html.classic .ibband,html.classic .bt-top,html.classic .military-identity{
  background:linear-gradient(90deg,#000080,#1084D0);color:#fff;border:0}
html.classic .ibtitle *,html.classic .ibband *,html.classic .bt-top *{color:#fff}
html.classic .groupcell{background:#DFDFDF !important;color:#000}
html.classic .note,html.classic .rk{color:#404040}
html.classic .mapwrap,html.classic .popmapbox{box-shadow:var(--bevel-field);border:0;padding:2px;background:#808080}
html.classic svg#chart,html.classic svg#popchart,html.classic svg#econchart,html.classic svg#pricechart,
html.classic .plotframe svg{background:#fff;box-shadow:var(--bevel-field);padding:2px}
html.classic .axis text{fill:#000}
html.classic .map-overlay,html.classic .map-tip,html.classic .wthint{
  background:#FFFFE1;color:#000;border:1px solid #000}
html.classic dialog,html.classic #battlebox{background:#C0C0C0;color:#000;border:0;padding:3px;
  box-shadow:var(--bevel-out),4px 4px 0 rgba(0,0,0,.5) !important}
html.classic dialog::backdrop{background:rgba(0,0,0,.35)}

/* tables: white cells, raised grey header, thin grey grid */
html.classic .tablewrap{background:#fff;border:0;box-shadow:var(--bevel-field);padding:2px}
html.classic table{background:#fff;color:#000;border-collapse:collapse}
html.classic th{
  background:#C0C0C0 !important;color:#000 !important;font-weight:400;text-transform:none;
  border:0 !important;box-shadow:inset -1px -1px #404040,inset 1px 1px #fff,inset -2px -2px #808080 !important;
  padding:3px 6px;position:sticky;top:0}
html.classic td{border:0 !important;border-bottom:1px solid #C0C0C0 !important;border-right:1px solid #E0E0E0 !important;color:#000}
html.classic tr:hover td{background:#E8E8FF !important}
html.classic tr[aria-selected="true"] td,html.classic tr.sel td,html.classic tr.selected td{background:#000080 !important;color:#fff !important}
html.classic tfoot td{background:#DFDFDF !important;font-weight:700}
html.classic a{color:#0000EE}
html.classic ::selection{background:#000080;color:#fff}

/* scrollbars, as far as the browser allows */
html.classic ::-webkit-scrollbar{width:16px;height:16px}
html.classic ::-webkit-scrollbar-track{
  background-color:#fff;
  background-image:linear-gradient(45deg,#C0C0C0 25%,transparent 25%,transparent 75%,#C0C0C0 75%),
                   linear-gradient(45deg,#C0C0C0 25%,transparent 25%,transparent 75%,#C0C0C0 75%);
  background-size:2px 2px;background-position:0 0,1px 1px}
html.classic ::-webkit-scrollbar-thumb{background:#C0C0C0;box-shadow:var(--bevel-out)}
html.classic ::-webkit-scrollbar-corner{background:#C0C0C0}
html.classic ::-webkit-scrollbar-button{display:block;width:16px;height:16px;background:#C0C0C0;box-shadow:var(--bevel-out)}
html.classic *{scrollbar-color:#C0C0C0 #fff}

/* leftovers: surfaces the page paints dark by hand */
html.classic{--ground-deep:#C0C0C0}
html.classic figure,html.classic .readout,html.classic .map-inspection .readout,html.classic .map-inspection>summary,
html.classic .tablewrap thead th,html.classic .battledetail td,html.classic .bt-sum>div,
html.classic .econ-split,html.classic .return-details>td{background:#C0C0C0 !important;color:#000}
html.classic figure{border:0;box-shadow:var(--bevel-field)}
html.classic .readout{box-shadow:var(--bevel-field);border:0}
html.classic .endlab{stroke:#fff}
html.classic .map-overlay{background:#C0C0C0;border:0;box-shadow:var(--bevel-out);backdrop-filter:none;color:#000}
html.classic .wtctl button{background:#C0C0C0}
html.classic .map-overlay h2,html.classic .map-overlay .ibtitle{color:#fff}
html.classic .groupcell{background:#DFDFDF !important}
html.classic .tab-count,html.classic .badge{background:#000080;color:#fff}

</style>
<script>try{if(localStorage.getItem('classicLook')==='1')document.documentElement.classList.add('classic');}catch(e){}</script>
</head>
<body>
<main class="sheet">

  <div class="titleblock">
    <div><div class="tb-label">Sheet</div><h1 class="tb-value">Campaign returns</h1></div>
    <div><div class="tb-label">Span</div><div class="tb-value mono">__SPAN__</div></div>
    <div><div class="tb-label">Saves</div><div class="tb-value mono">__SAVECOUNT__</div></div>
    <div><div class="tb-label">Nations</div><div class="tb-value mono">__NATIONCOUNT__</div></div>
  </div>

  <div class="tabs" role="tablist" aria-label="Views">
    <button class="tab" role="tab" id="tab-nations" aria-controls="panel-nations" aria-selected="true">World</button>
    <button class="tab" role="tab" id="tab-webmap" aria-controls="panel-webmap" aria-selected="false">Web map</button>
    <button class="tab" role="tab" id="tab-chronicle" aria-controls="panel-chronicle" aria-selected="false">Chronicle</button>
    <button class="tab" role="tab" id="tab-geo" aria-controls="panel-geo" aria-selected="false">Geopolitics</button>
    <button class="tab" role="tab" id="tab-country" aria-controls="panel-country" aria-selected="false">Countries</button>
    <button class="tab" role="tab" id="tab-compare" aria-controls="panel-compare" aria-selected="false">Compare</button>
    <button class="tab" role="tab" id="tab-pops" aria-controls="panel-pops" aria-selected="false">Population</button>
    <button class="tab" role="tab" id="tab-stability" aria-controls="panel-stability" aria-selected="false">Stability</button>
    <button class="tab" role="tab" id="tab-economy" aria-controls="panel-economy" aria-selected="false">Economy</button>
    <button class="tab" role="tab" id="tab-industry" aria-controls="panel-industry" aria-selected="false">Industry</button>
    <button class="tab" role="tab" id="tab-market" aria-controls="panel-market" aria-selected="false">Market</button>
    <button class="tab" role="tab" id="tab-military" aria-controls="panel-military" aria-selected="false">Military</button>
    <button class="tab" role="tab" id="tab-wars" aria-controls="panel-wars" aria-selected="false">Wars</button>
    <button class="tab" role="tab" id="tab-tech" aria-controls="panel-tech" aria-selected="false">Technology</button>
    <button type="button" class="themebtn" id="themebtn" aria-pressed="false" title="Switch between this look and a late-1990s Windows one">Classic look</button>
  </div>

  <!-- ============ NATIONS ============ -->
  <div role="tabpanel" id="panel-nations" aria-labelledby="tab-nations">
    <section>
      <figure class="world-atlas">
        <div class="mapwrap"><canvas id="mapcanvas" role="img"
             aria-label="Political map with army positions"></canvas></div>
        <div id="maplegend" class="map-overlay" hidden></div>
        <div id="maptip" class="map-tip" hidden></div>
        <div class="map-caption map-overlay">
          <h2>World at <span id="mapdate"></span><span id="mapworld" class="rk"></span></h2>
        </div>
        <details class="map-inspection">
          <summary>Map readout</summary>
          <div class="readout" id="mapreadout"></div>
        </details>
        <details class="gpstrip map-overlay" id="gpstrip" open hidden>
          <summary>Great Powers</summary>
          <div class="gpbody">
            <div class="gplabel">In-game rank · colours match the map</div>
            <div class="gpgrid" id="gpgrid" role="list" aria-label="Great powers in rank order"></div>
          </div>
        </details>
        <details class="map-console map-overlay" open>
          <summary>Playback &amp; map controls</summary>
          <div class="chart-toolbar map-toolbar" role="group" aria-label="World date and playback">
            <select id="mapsave" aria-label="Save" title="Save"></select>
            <button id="mapplay" aria-pressed="false" title="Play through the campaign saves">Play</button>
            <select id="maplayer" aria-label="Colour the map by" title="Colour the map by a statistic"></select>
            <input type="range" id="mapstep" class="timeline" min="0" step="1" value="0"
                   aria-label="Move through the campaign save by save">
          </div>
          <details class="map-options">
            <summary>Map options</summary>
            <div class="chart-toolbar" role="group" aria-label="Map display and playback settings">
              <span class="toolbar-group"><label for="mapspeed">Speed</label>
                <input type="range" id="mapspeed" class="timeline narrow" min="0" max="8" step="1" value="3" title="Playback speed">
                <span class="rk" id="mapspeedout"></span></span>
              <button id="mapocc" aria-pressed="true" title="Hatch occupied land in the occupier's colour">Occupation</button>
              <button id="mapborders" aria-pressed="false">Province borders</button>
              <button id="mapnames" aria-pressed="true" title="Write country names on the map where they fit">Country names</button>
              <button id="mapvalues" aria-pressed="true" title="Write each country's figure under its name when colouring by a statistic">Values</button>
              <select id="mapramp" aria-label="Colour scale" title="Colour scale for the statistic">
                <option value="rg">Red to green</option><option value="by">Blue to yellow</option></select>
              <button id="mapreset" title="Back to the whole world">Reset</button>
              <span class="rk" id="mapzoom">1.0&times;</span>
              <span id="pick-map"></span>
            </div>
            <p class="note">Scroll to zoom; drag to pan. Open Map readout for land and army details; click an army to pin them. Shift-click a country to open it in Population.</p>
          </details>
        </details>
      </figure>
    </section>
  </div>

  <!-- ============ WEB MAP ============ -->
  <div role="tabpanel" id="panel-webmap" aria-labelledby="tab-webmap" hidden>
    <section>
      <h2>World map at <span id="wmdate"></span></h2>
      <div class="chart-toolbar" role="group" aria-label="Web map controls">
        <select id="wmsave" aria-label="Save" title="Save"></select>
        <select id="wmlayer" aria-label="Colour the map by" title="Colour the map by a statistic"><option value="">Nation colours</option></select>
        <button id="wmnames" aria-pressed="true" title="Name the countries on the map, with their figure when a statistic is shown">Names</button>
        <button id="wmvalues" aria-pressed="true" title="Write each country's figure under its name when colouring by a statistic">Values</button>
        <button id="wmcities" aria-pressed="true" title="Mark capitals and the most populous provinces; more of them as you zoom in">Cities</button>
        <button id="wmrails" aria-pressed="true" title="Draw railways between the large cities when zoomed in, from the railroad levels in the save">Railways</button>
        <button id="wmprovs" aria-pressed="true" title="Draw the faint lines between provinces when zoomed in">Provinces</button>
        <button id="wmseas" aria-pressed="true" title="Name the seas, straits and lakes">Seas</button>
        <button id="wmexport" title="Save the view you are looking at as a large picture (PNG, up to about 16,000 pixels wide, as large as the browser can make), with a card and the key on it">Export view</button>
      </div>
      <div id="wmbox" class="wmbox">
        <canvas id="wmcanvas" role="img" aria-label="The world as an online map; scroll to zoom, drag to move, click a province for its facts"></canvas>
        <div class="popviewbtns" role="group" aria-label="Map view">
          <button id="wmzoomin" title="Zoom in" aria-label="Zoom in">+</button>
          <button id="wmzoomout" title="Zoom out" aria-label="Zoom out">&minus;</button>
          <button id="wmzoomreset" title="Back to the whole world" aria-label="Reset view">&#8634;</button>
        </div>
        <div id="wmlegend" class="map-overlay" hidden></div>
        <div id="wmtip" class="map-tip" hidden></div>
        <div id="wmbusy" class="wmbusy" hidden>Drawing&hellip;</div>
      </div>
      <div id="wmreadout" class="readout wmreadout"></div>
      <p class="note">The whole world drawn like an online map: the picture is redrawn, lettering and all, for each zoom. Colours are the nations' own, or a statistic from the same list as the World tab.</p>
    </section>
  </div>

  <!-- ============ COMPARE ============ -->
  <div role="tabpanel" id="panel-compare" aria-labelledby="tab-compare" hidden>
    <div class="controls segments" role="group" aria-label="Comparison view">
      <button id="compare-trends-button" aria-pressed="true" aria-controls="compare-trends">Trends</button>
      <button id="compare-head-button" aria-pressed="false" aria-controls="compare-head">Head-to-head</button>
    </div>
    <div id="compare-trends">
    <section>
      <h2 id="chart-title">Population over time</h2>
      <figure>
        <div class="chart-toolbar" role="group" aria-label="Graph controls">
          <div class="metric-browser">
            <select id="metric-category" aria-label="Category" title="Category"></select>
            <select id="metric-family" aria-label="Measure" aria-describedby="metric-description" title="Measure"></select>
            <span id="metric-variant"><select id="metric" aria-label="View" title="View"></select></span>
            <span id="ship-variant" hidden><select id="shiptype" aria-label="Hull" title="Hull"></select></span>
          </div>
          <span id="pick-nations"></span>
          <button id="scale" aria-pressed="false" title="Switch between linear and logarithmic vertical scale">Linear</button>
          <button id="worldline" aria-pressed="false" title="Add the world population as a separate line">World</button>
          <span id="metric-description" hidden></span>
        </div>
        <svg id="chart" viewBox="0 0 1000 460" role="img" aria-label="Metric plotted over time by nation"></svg>
        <div class="readout" id="readout"></div>
      </figure>
      <p class="note" id="fleetspan" hidden></p>
      <p class="note" id="ratenote" hidden></p>
      <p class="note" id="succnote"></p>
    </section>


    </div>
    <div id="compare-head" hidden>
      <h2>Head to head at <span id="mildate"></span></h2>
      <figure>
      <div class="chart-toolbar head-toolbar" role="group" aria-label="Head-to-head controls">
        <select id="milsave" aria-label="Save" title="Save"></select>
        <div class="segments" role="group" aria-label="Head-to-head branch"><button id="head-army" aria-pressed="true">Army</button><button id="head-navy" aria-pressed="false">Navy</button></div>
        <button id="milmob" aria-pressed="false" title="Show each side's full potential -- everything its soldier pops could raise, plus everything its mobilization ceiling could add on top -- instead of just its brigades right now. Army only.">Current</button>

        <span class="toolbar-group" role="group" aria-label="Left side"><label>Left</label><span id="pick-milA"></span></span>
        <span class="toolbar-group" role="group" aria-label="Right side"><label>Right</label><span id="pick-milB"></span></span>
        <button id="milswap" title="Swap the two sides">Swap</button>
        <button id="milview" aria-pressed="false" title="Totals compares the two sides as one pie; composition breaks each side down by unit type">Totals</button>
      </div>
        <svg id="milpies" viewBox="0 0 1000 400" role="img" aria-label="Force composition compared between two nations"></svg>
        <div class="readout" id="milreadout"></div>
        <div class="stackwrap" id="millegend"></div>
      </figure>
      <p class="note">Pick nations for each side. Switch Army/Navy and Totals/Composition; hover a slice to compare counts. Potential includes unbuilt and mobilizable brigades.</p>
      <p class="note">Fleet power shows full-strength and current-strength estimates.</p>
    </div>

  </div>

  <!-- ============ COUNTRIES ============ -->
  <div role="tabpanel" id="panel-country" aria-labelledby="tab-country" hidden>
    <section id="ct-section">
      <div class="ledger-heading"><div><p class="tb-label">Country dossier</p>
      <h2>Countries &middot; <span id="ctwho"></span></h2></div></div>
      <div class="controls ledger-toolbar">
        <label class="tb-label" for="cttag" style="margin:0">Nation</label>
        <select id="cttag"></select>
        <label class="tb-label" for="ctsave" style="margin:0">Save</label>
        <button id="ctprev" type="button" aria-label="Previous save" title="Previous save">&#9664;</button>
        <select id="ctsave"></select>
        <button id="ctnext" type="button" aria-label="Next save" title="Next save">&#9654;</button>
      </div>
      <div id="ctpage"></div>
    </section>
  </div>

  <!-- ============ CHRONICLE ============ -->
  <div role="tabpanel" id="panel-chronicle" aria-labelledby="tab-chronicle" hidden>
    <section id="ch-section">
      <div class="ledger-heading"><div><p class="tb-label">Campaign overview</p>
      <h2>Chronicle &middot; <span id="chwho"></span></h2></div></div>
      <div class="controls ledger-toolbar" id="chbar"></div>
      <div id="chbody"></div>
    </section>
  </div>

  <!-- ============ GEOPOLITICS ============ -->
  <div role="tabpanel" id="panel-geo" aria-labelledby="tab-geo" hidden>
    <section id="geo-section">
      <div class="ledger-heading"><div><p class="tb-label">Diplomacy and war</p>
      <h2>Geopolitics &middot; <span id="geowho"></span></h2></div></div>
      <div class="controls ledger-toolbar" id="geobar"></div>
      <div id="geobody"></div>
    </section>
  </div>

  <!-- ============ STABILITY ============ -->
  <div role="tabpanel" id="panel-stability" aria-labelledby="tab-stability" hidden>
    <section id="st-section">
      <div class="ledger-heading"><div><p class="tb-label">Political stability</p>
      <h2>Stability &middot; <span id="stwho"></span></h2></div></div>
      <div class="controls ledger-toolbar" id="stbar"></div>
      <div id="stbody"></div>
    </section>
  </div>

  <!-- ============ INDUSTRY ============ -->
  <div role="tabpanel" id="panel-industry" aria-labelledby="tab-industry" hidden>
    <section id="ind-section">
      <div class="ledger-heading"><div><p class="tb-label">Economic analysis</p>
      <h2>Industry &middot; <span id="indwho"></span></h2></div></div>
      <div class="controls ledger-toolbar" id="indbar"></div>
      <div id="indbody"></div>
    </section>
  </div>

  <!-- ============ MILITARY ============ -->
  <div role="tabpanel" id="panel-military" aria-labelledby="tab-military" hidden>
    <div class="controls mk-views" id="mkviews" role="group" aria-label="Military views">
      <div class="segments">
        <button type="button" data-v="ledger" aria-pressed="true">Establishment</button>
        <button type="button" data-v="rank" aria-pressed="false">Rankings</button>
        <button type="button" data-v="cmd" aria-pressed="false">Commanders</button>
        <button type="button" data-v="tech" aria-pressed="false">Technology</button>
      </div>
    </div>
    <section id="miloverview">
      <div class="ledger-heading"><div><p class="tb-label">War Office · strength return</p>
      <h2>Military establishment</h2></div><button id="mil-compare">Head-to-head →</button></div>
      <p class="note">Forces fielded at the selected save. Click a row to open its military dossier, composition, and potential rivals.</p>
      <div class="controls ledger-toolbar">
        <div class="segments" role="group" aria-label="Military branch">
          <button id="overview-army" aria-pressed="true" aria-controls="overview-army-view">Army</button>
          <button id="overview-navy" aria-pressed="false" aria-controls="overview-navy-view">Navy</button>
        </div>
        <label for="fleetsave">Save</label><select id="fleetsave"></select>
        <span id="pick-military"></span>
      </div>
      <div id="military-browse">
      <div id="overview-army-view">
        <div class="tablewrap military-ledger-wrap"><table id="miltable" class="strength-ledger"><thead><tr></tr></thead><tbody></tbody></table></div>
        <p class="note">Counts are brigades, not troop headcounts. Fielded = professional + mobilized. Unbuilt capacity is additional professional recruitment capacity.</p>
      </div>
      <div id="overview-navy-view" hidden>
        <div class="tablewrap military-ledger-wrap"><table id="fleettable" class="strength-ledger"><thead><tr></tr></thead><tbody></tbody></table></div>
        <p class="note">Counts are ships. Heavy hull classification and power estimates require naval unit data. Other hulls include light ships and transports.</p>
      </div>
      </div>
      <div id="military-country" hidden></div>
    </section>
    <section id="mkrank" hidden>
      <div class="ledger-heading"><div><p class="tb-label">War Office · comparative returns</p>
      <h2>Military rankings</h2></div></div>
      <div class="controls ledger-toolbar">
        <label class="tb-label" for="rksave" style="margin:0">Save</label><select id="rksave"></select>
        <div class="segments" id="rkbranch" role="group" aria-label="Branch">
          <button type="button" data-b="army" aria-pressed="true">Army</button><button type="button" data-b="navy" aria-pressed="false">Navy</button></div>
        <div class="segments" id="rkchart" role="group" aria-label="Chart">
          <button type="button" data-c="bars" aria-pressed="true">Ranking</button><button type="button" data-c="comp" aria-pressed="false">By unit type</button></div>
        <select id="rkmetric" aria-label="Figure charted" title="Figure charted"></select>
        <div class="segments" id="rkshare" role="group" aria-label="Composition shown as" hidden>
          <button type="button" data-s="count" aria-pressed="true">Count</button><button type="button" data-s="share" aria-pressed="false">Share</button></div>
        <input type="search" id="rkfind" class="selsearch" style="width:200px" placeholder="filter the table" aria-label="filter the table by nation">
      </div>
      <div class="military-strength-strip econ-strip mk-strip" id="rkstrip"></div>
      <figure><svg id="rkchartsvg" viewBox="0 0 1000 420" role="img" aria-label="Ranking of nations by military strength"></svg>
        <div class="stackwrap mk-legend" id="rklegend"></div></figure>
      <p class="note" id="rknote"></p>
      <div id="rktable"></div>
      <p class="note" id="rkfoot"></p>
    </section>
    <section id="mkcmd" hidden>
      <div class="ledger-heading"><div><p class="tb-label">War Office · officers</p>
      <h2>Commanders</h2></div></div>
      <div class="controls ledger-toolbar">
        <label class="tb-label" for="cmsave" style="margin:0">Save</label><select id="cmsave"></select>
        <div class="segments" id="cmbranch" role="group" aria-label="Branch">
          <button type="button" data-b="land" aria-pressed="true">Generals</button><button type="button" data-b="sea" aria-pressed="false">Admirals</button></div>
        <select id="cmtag" aria-label="Nation" title="Nation"></select>
        <input type="search" id="cmfind" class="selsearch" style="width:200px" placeholder="search by name" aria-label="search commanders by name">
      </div>
      <div class="military-strength-strip econ-strip mk-strip" id="cmstrip"></div>
      <div id="cmtable"></div>
      <div id="cmdetail"></div>
      <p class="note" id="cmfoot"></p>
    </section>
    <section id="mktech" hidden>
      <div class="ledger-heading"><div><p class="tb-label">War Office · doctrine and arms</p>
      <h2>Military technology</h2></div></div>
      <div class="controls ledger-toolbar">
        <label class="tb-label" for="tcsave" style="margin:0">Save</label><select id="tcsave"></select>
        <div class="segments" id="tcbranch" role="group" aria-label="Branch">
          <button type="button" data-b="army" aria-pressed="true">Army</button><button type="button" data-b="navy" aria-pressed="false">Navy</button></div>
        <span id="pick-mktech"></span>
      </div>
      <div id="tcsummary"></div>
      <div id="tcmatrix"></div>
    </section>
  </div>



  <!-- ============ TECHNOLOGY ============ -->
  <div role="tabpanel" id="panel-tech" aria-labelledby="tab-tech" hidden>
    <section>
      <h2>Technology &middot; <span id="techwho"></span></h2>
      <div class="controls">
        <label class="tb-label" for="techtag" style="margin:0">Nation</label>
        <select id="techtag"></select>
        <label class="tb-label" for="techsave" style="margin:0">Save</label>
        <select id="techsave"></select>
        <input type="search" id="techfind" class="selsearch" style="width:230px"
               placeholder="search modifiers or inventions" aria-label="search modifiers or inventions">
      </div>
      <div class="controls" id="techcats"></div>
      <div class="techgrid" id="techgrid"></div>
      <div class="readout" id="techdetail"></div>
      <p class="note">Choose a nation and save. Click a technology for effects and inventions; search to highlight matching technologies across categories.</p>
    </section>
  </div>


  <!-- ============ WARS ============ -->
  <div role="tabpanel" id="panel-wars" aria-labelledby="tab-wars" hidden>
    <section id="warlist">
      <h2>Wars &middot; <span id="warcount"></span></h2>
      <div class="controls">
        <input type="search" id="warfind" class="selsearch" style="width:230px"
               placeholder="search wars or nations" aria-label="search wars or nations">
      </div>
      <div class="tablewrap fit"><table id="wartable"></table></div>
      <p class="note">Click a heading to sort, a row for the detail. Casualties
        are the sum of both sides' losses across every recorded battle.</p>
    </section>
    <section>
      <div class="warbar" id="warbar" hidden>
        <button id="warback" hidden>&larr; Back to wars</button>
        <div class="segments" id="warview" role="group" aria-label="War layout">
          <button id="warview-infobox" aria-pressed="true" title="The war as an infobox, with its goals and battle tables beside it">Infobox</button><button id="warview-legacy" aria-pressed="false" title="The old War Analyzer window: each side in a panel, the war and its battles between them">Legacy</button>
        </div>
      </div>
      <div id="wardetail"></div>
    </section>
  </div>

  <!-- ============ POPULATION ============ -->
  <div role="tabpanel" id="panel-pops" aria-labelledby="tab-pops" hidden>
    <section>
      <h2>Population at <span id="popdate"></span></h2>
      <div class="table-frame">
        <div class="chart-toolbar" role="group" aria-label="Population table controls">
          <select id="popsave" aria-label="Save" title="Save"></select>
          <input id="popfind" type="search" aria-label="Find country" placeholder="Find country or tag" autocomplete="off">
          <select id="popcountry" aria-label="Country" title="Country"><option value="">Choose a country</option></select>
          <button id="popshare" aria-pressed="false" title="Switch between population counts and shares">Counts</button>
          <button id="popback" hidden>&larr; All countries</button>
        </div>
        <div id="popbrowse">
          <div id="poptableview"><div class="tablewrap"><table id="poptable"><thead><tr></tr></thead><tbody></tbody></table></div>
            <p class="note">Click a heading to sort; choose a country for details.</p></div>
        </div>
      </div>
    </section>
    <div id="popcountrydetail" hidden>
      <div class="popcountrylayout">
        <div>
          <div id="popcountryfacts" class="ib"></div>
        </div>
        <div>
          <figure>
            <div class="chart-toolbar" role="group" aria-label="Population map controls"><select id="popregion" aria-label="State" title="State"><option value="">Choose a state</option></select>
              <button id="popallland" aria-pressed="false">All possessions</button>
              <button id="popinsets" aria-pressed="true" title="Show far-off territories and subjects in small windows in the corner, as an atlas does">Insets</button>
              <button id="popsubjects" aria-pressed="true" title="Show puppets, personal unions and substates in a lighter shade of this country's colour">Puppets</button>
              <button id="popnames" aria-pressed="true" title="Name the neighbouring countries on the map">Names</button>
              <button id="popvote" aria-pressed="true" title="Add the upper house result and who may vote to the exported plate">Vote</button>
              <button id="popseas" aria-pressed="true" title="Name the seas, straits and lakes on the exported plate, in blue italics">Seas</button>
              <button id="popstatenames" aria-pressed="false" title="Write each state's name on the map and on the exported plate, as it is called in this save">State names</button>
              <button id="popcname" aria-pressed="false" title="Write the country's own name across its land, on the map and on the exported plate">Country name</button>
              <button id="popborders" aria-pressed="true" title="Draw the borders between this country's states">State borders</button>
              <button id="popcities" aria-pressed="true" title="Mark the cities with a dot and a name, on the map and on the exported plate: the most populous provinces of this country and of its neighbours">Cities</button>
              <button id="poprails" aria-pressed="true" title="Draw the railways on the exported plate: lines between the cities, from the railroad levels the save holds">Railways</button>
              <button id="popprovs" aria-pressed="true" title="Draw the faint lines between provinces on the exported plate">Provinces</button>
              <button id="popweb" aria-pressed="false" title="Draw the exported plate like an online map: flat colours, plain lettering, an information card on the map, instead of the atlas sheet">Web map</button>
              <button id="popgray" aria-pressed="false" title="Paint every other country in plain grey, so only this country stands out">Gray out others</button>
              <button id="popvalues" aria-pressed="true" title="Write each state's figure on the map when colouring by a statistic">Values</button>
              <select id="poplayer" aria-label="Colour the map by" title="Colour the map by a statistic, province by province"><option value="">Nation colours</option></select>
              <button id="poplayerscope" aria-pressed="true" title="Scale the layer's colours to this country's own provinces, so a small country is not all one colour next to the whole world">Country scale</button>
              <button id="popexport" title="Save this view as a large atlas plate (PNG, up to about 16,000 pixels wide, as large as the browser can make): the country in one colour on aged paper, with coasts, boundaries, railways between the large cities, lettering and a key">Export map</button></div>
            <div id="popmapbox" class="popmapbox">
              <canvas id="popcountrymap" class="popatlas" role="img" aria-label="Selected country; scroll to zoom, drag to move, click a state for population and literacy"></canvas>
              <div class="popviewbtns" role="group" aria-label="Map view">
                <button id="popzoomin" title="Zoom in" aria-label="Zoom in">+</button>
                <button id="popzoomout" title="Zoom out" aria-label="Zoom out">&minus;</button>
                <button id="popzoomreset" title="Back to the whole country" aria-label="Reset view">&#8634;</button>
              </div>
              <div id="popmaplegend" class="map-overlay" hidden></div>
            </div>
            <div id="popstatefacts" class="readout">Click a state or choose one above.</div></figure>
          <p class="note">Highlighted land belongs to this country at the selected save. State figures cover its owned portion.<span id="popsubjectnote"></span></p>
        </div>
      </div>
    <div hidden><select id="cultagsel"></select><span id="cultag"></span><table id="cultable"><thead><tr></tr></thead><tbody></tbody></table></div>

    <section>
      <h2>Population evolution · <span id="popscope"></span></h2>
      <div class="controls" hidden>
        <label class="tb-label" for="poptag" style="margin:0">Nation</label>
        <select id="poptag"></select>
      </div>
      <figure>
        <div class="chart-toolbar" role="group" aria-label="Population evolution controls"></div>
        <svg id="popchart" viewBox="0 0 1000 360" role="img" aria-label="Pop sizes by type over time"></svg>
      </figure>
      <div class="stackwrap" id="poplegend"></div>
      <p class="note">Click a colored section of a bar to show only that pop type; click a bar again to restore all types. Hover a bar for its population and share of the selected country or state. State history follows the country’s owned portion at each save. Each bar shows the last save of that year.</p>
    </section>
    </div>
  </div>

  <!-- ============ MARKET ============ -->
  <!-- ============ ECONOMY ============ -->
  <div role="tabpanel" id="panel-economy" aria-labelledby="tab-economy" hidden>
    <section id="econ-section">
      <div class="ledger-heading">
        <h2>Economy at <span id="econdate"></span></h2>
        <div class="segments" id="econmodes" role="group" aria-label="Economy view">
          <button type="button" data-mode="countries" aria-pressed="true">Countries</button>
          <button type="button" data-mode="goods" aria-pressed="false">Goods</button>
        </div>
      </div>
      <p class="note" id="econnote"></p>
      <details class="econ-how" id="econhow"><summary>How the dollars are estimated</summary><div id="econhowbody"></div></details>
      <div id="econ-browse">
        <div class="controls ledger-toolbar">
          <label for="econsave">Save</label><select id="econsave"></select>
          <input type="search" id="econsearch" placeholder="Search" aria-label="Search">
          <span id="econ-countryonly" class="econ-tools">
            <label for="econsize">Rows</label>
            <select id="econsize"><option value="10">10</option><option value="25">25</option><option value="50">50</option><option value="100">100</option><option value="0">All</option></select>
            <details class="econ-cols"><summary>Columns</summary><div id="econcolmenu" class="econ-colmenu"></div></details>
            <span class="segments" id="econviews" role="group" aria-label="Display">
              <button type="button" data-view="table" aria-pressed="true">Table</button>
              <button type="button" data-view="bars" aria-pressed="false">Bars</button>
              <button type="button" data-view="pie" aria-pressed="false">Pie</button>
            </span>
            <select id="econmetric" aria-label="What the chart shows" hidden></select>
            <span class="segments" id="econunits" role="group" aria-label="Units">
              <button type="button" data-unit="usd" aria-pressed="true" title="Estimated GDP in 1990 international dollars">Dollars</button>
              <button type="button" data-unit="game" aria-pressed="false" title="The game's own output figures">Game units</button>
            </span>
            <span class="segments" id="econlabels" role="group" aria-label="Chart labels" hidden>
              <button type="button" data-labels="both" aria-pressed="true" title="Amount and share">Both</button>
              <button type="button" data-labels="amount" aria-pressed="false">Amount</button>
              <button type="button" data-labels="pct" aria-pressed="false">Share</button>
            </span>
          </span>
        </div>
        <div id="econ-countries">
          <div id="econ-table-view">
            <div class="tablewrap econ-wrap"><table id="econtable" class="strength-ledger econ-ledger"><thead><tr></tr></thead><tbody></tbody></table></div>
            <div class="econ-pager" id="econpager"></div>
          </div>
          <figure id="econ-chart-view" hidden>
            <svg id="econchart" viewBox="0 0 1000 440" role="img" aria-label="Economy chart"></svg>
            <p class="note" id="econchartnote"></p>
          </figure>
        </div>
        <div id="econ-goods" hidden><div id="econgoodstable"></div></div>
        <p class="note" id="econfoot"></p>
      </div>
      <div id="econ-detail" hidden></div>
    </section>
  </div>


  <div role="tabpanel" id="panel-market" aria-labelledby="tab-market" hidden>
    <section>
      <h2>World prices &middot; <span>__PRICESPAN__</span></h2>
      <figure>
      <div class="chart-toolbar" role="group" aria-label="Price chart controls">
        <span id="pick-goods"></span>
        <button id="topmovers">Top movers</button>
        <button id="pscale" aria-pressed="false">Linear</button>
        <button id="pindex" aria-pressed="false" title="Rebase every good to 100 at its first reading so goods at different price levels can be compared">Absolute</button>
      </div>
        <svg id="pricechart" viewBox="0 0 1000 460" role="img" aria-label="Goods prices over time"></svg>
        <div class="readout" id="pricereadout"></div>
      </figure>
      <p class="note" id="pricenote"></p>
    </section>

    <section>
      <h2>Market at <span id="snapdate"></span></h2>
      <div class="controls">
        <label class="tb-label" for="snapsel" style="margin:0">Save</label>
        <select id="snapsel"></select>
      </div>
      <div class="tablewrap"><table id="market"><thead><tr></tr></thead><tbody></tbody></table></div>
      <p class="note">Choose a save; click a good to plot its price and see its producers below. Click a heading to sort. Unsold shows the share of supply that found no buyer.</p>
    </section>

    <section>
      <h2>Who produces it at <span id="proddate"></span></h2>
      <figure>
      <div class="chart-toolbar" role="group" aria-label="Producer chart controls">
        <select id="prodsave" aria-label="Save" title="Save"></select>
        <select id="prodgood" aria-label="Good" title="Good"></select>
      </div>
        <svg id="prodchart" viewBox="0 0 1000 430" role="img"
             aria-label="Supply of one good by nation"></svg>
        <div class="readout" id="prodreadout"></div>
      </figure>
      <p class="note" id="prodnote"></p>
    </section>
  </div>

  <footer>
    Generated from Victoria&nbsp;II save files. Population counts are actual people:
    the sum of pop sizes in owned provinces, times four (one Victoria&nbsp;II pop
    stands for four people); literacy, consciousness and militancy are
    weighted by pop size. Prices come from the rolling monthly buffer each save
    carries, stitched together across saves.
  </footer>
</main>

<script>
/* The payload is JSON, gzipped, then base64'd, because the uncompressed shape
   of a long campaign is a hundred megabytes of repeated key names and columns
   of similar numbers -- a file nobody can send anybody. Compressed it is about
   a ninth of that, and the page opens faster for it: inflating a megabyte
   costs less than reading nine off a disk and parsing them.

   `DecompressionStream` is asynchronous and there is no synchronous gzip in a
   browser, which is why everything below runs inside one async function rather
   than at the top level. Nothing else about the page changes. */
const PACKED = "__DATA__";

/* Empty in an ordinary report, which carries its own payload. `--split` puts
   the payload in a file beside this one instead and names it here: the page
   then weighs a few hundred kilobytes, the data is fetched as raw gzip with no
   base64 third on top, and the browser inflates it as it arrives. The cost is
   that two files have to travel together and be served, which is why it is not
   the default -- a report is usually something somebody was sent. */
const PACKED_URL = "__DATAURL__";

/* The map's state snapshots, [date, base64 gzip] each, when the payload is in
   this page. Each is compressed already, so they sit beside the payload
   rather than being gzipped a second time inside it; `--split` keeps them in
   the payload file and leaves this empty. */
const STATE_CHUNKS = __STATES__;

async function unpackFrom(url) {
  let res;
  try {
    res = await fetch(url);
  } catch (err) {
    throw new Error('this report keeps its data in ' + url + ' beside it, and '
      + 'a browser will not read that from a plain file path. Put both files '
      + 'on a web server -- GitHub Pages will do -- and open the page from '
      + 'there');
  }
  if (!res.ok) throw new Error('could not read ' + url + ': ' + res.status);
  if (typeof DecompressionStream !== 'function')
    throw new Error('this browser has no DecompressionStream; Chrome 80, '
      + 'Firefox 113, Safari 16.4 or newer will open this file');
  const stream = res.body.pipeThrough(new DecompressionStream('gzip'));
  return JSON.parse(await new Response(stream).text());
}

async function unpack(text) {
  if (typeof DecompressionStream !== 'function')
    throw new Error('this browser has no DecompressionStream; Chrome 80, '
      + 'Firefox 113, Safari 16.4 or newer will open this file');
  const bin = atob(text);
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  const stream = new Blob([bytes]).stream()
    .pipeThrough(new DecompressionStream('gzip'));
  return JSON.parse(await new Response(stream).text());
}

/* A report is a file somebody was sent, so a failure has to say so on the page
   rather than only in a console the reader will never open. */
function bootNote(text) {
  let box = document.getElementById('bootnote');
  if (!box) {
    box = document.createElement('p');
    box.id = 'bootnote';
    box.className = 'note';
    box.style.cssText = 'margin:1.5rem 2rem;color:var(--ink)';
    document.body.prepend(box);
  }
  box.textContent = text;
  return box;
}

function bootFailed(err) {
  bootNote('This report could not be unpacked: '
    + (err && err.message ? err.message : err) + '.');
  throw err;
}

(async () => {
/* A campaign of a few dozen saves unpacks in well under a tenth of a second and
   should say nothing at all; one autosaved every month for a century takes long
   enough that a page of empty tables needs explaining. Hence the delay: the
   notice only ever appears when there is something to wait for. */
const slow = setTimeout(() => bootNote('Unpacking the campaign\u2026'), 200);
/* One Victoria II pop stands for this many people. */
const POP_SCALE = 4;
/* The measures that are headcounts, and so are scaled. */
const POP_KEYS = ['total_pop', 'pop_noncolonial', 'accepted_pop', 'primary_culture_pop',
  'pop_gain', 'accepted_gain', 'pop_poor', 'pop_middle', 'pop_rich',
  'life_unmet', 'starving', 'mobilization_pool', 'soldiers_noncolonial'];
/* Some of the mod's names reach the report read a byte to a character (latin-1), but the game writes them in
   Windows-1252, where 0x80-0x9F are letters and quotes (the s with a caron is 0x9A) rather than the control codes
   latin-1 makes of them. Those draw as nothing, so every such character is put back as the one it stands for. */
const CP1252_HI = {0x80: '€', 0x82: '‚', 0x83: 'ƒ', 0x84: '„', 0x85: '…', 0x86: '†', 0x87: '‡', 0x88: 'ˆ', 0x89: '‰', 0x8a: 'Š', 0x8b: '‹',
  0x8c: 'Œ', 0x8e: 'Ž', 0x91: '‘', 0x92: '’', 0x93: '“', 0x94: '”', 0x95: '•', 0x96: '–', 0x97: '—', 0x98: '˜', 0x99: '™',
  0x9a: 'š', 0x9b: '›', 0x9c: 'œ', 0x9e: 'ž', 0x9f: 'Ÿ'};
const C1_ONE = /[\u0080-\u009f]/, C1_ALL = /[\u0080-\u009f]/g;
const repairC1 = t => t.replace(C1_ALL, c => CP1252_HI[c.charCodeAt(0)] || c);
function repairText(o) {
  const arr = Array.isArray(o);
  if (arr && o.length && typeof o[0] === 'number' && typeof o[o.length - 1] === 'number') return;      // a column of figures
  for (const k in o) {
    const v = o[k];
    if (typeof v === 'string') { if (C1_ONE.test(v)) o[k] = repairC1(v); }
    else if (v && typeof v === 'object') repairText(v);
  }
}
const DATA = PACKED_URL ? await unpackFrom(PACKED_URL) : await unpack(PACKED);
repairText(DATA);
if (STATE_CHUNKS.length && DATA.map) DATA.map.populationStateChunks = STATE_CHUNKS;
// Workers pack self-contained state snapshots. Restore the same records the
// views have always read, with a bounded number of inflaters alive at once.
if (DATA.map && DATA.map.populationStateChunks) {
  const chunks = DATA.map.populationStateChunks;
  const states = DATA.map.populationStates || (DATA.map.populationStates = {});
  for (let at = 0; at < chunks.length; at += 8) {
    const batch = chunks.slice(at, at + 8);
    const decoded = await Promise.all(batch.map(([, text]) => unpack(text)));
    for (let i = 0; i < batch.length; i++) {
      const [words, layouts, nations] = decoded[i];
      const snapshot = Object.create(null);
      for (const [tag, rows] of Object.entries(nations)) {
        const regions = snapshot[tag] = Object.create(null);
        for (const [region, size, literacy, provinces, layout, counts] of rows) {
          const [types, cultures] = layouts[layout];
          regions[words[region]] = [size * POP_SCALE, literacy,
            Object.fromEntries(types.map((t, j) => [words[t], counts[j] * POP_SCALE])),
            cultures.map((c, j) => [words[Math.floor(c / 2)], counts[types.length + j] * POP_SCALE, !!(c % 2)]),
            provinces];
        }
      }
      states[batch[i][0]] = snapshot;
    }
  }
  delete DATA.map.populationStateChunks;
}
clearTimeout(slow);
const said = document.getElementById('bootnote');
if (said) said.remove();

/* `facts` and `series` are the same numbers in two orientations: series is
   by nation then measure then date, facts is by date then nation then
   measure. Charts want the first, tables want the second, and shipping both
   whole meant saying everything twice -- two megabytes of an eleven megabyte
   payload, a seventh of the finished file. Only what series cannot supply
   travels now, and the rest is put back here, which takes a few milliseconds
   on a century of monthly saves.

   Only the measures `factKeys` names, which are the ones that were taken
   out. `series` holds a dozen more that facts never carried, and putting
   those in too would hand the tables values they have never had -- harmless
   today, because nothing reads them off a fact, and a silent change in what
   the page shows the first time something does.

   `thin_facts` and `rebuild_facts` in report.py are this same operation,
   kept there so a test can hold the two to being inverses. Change one and
   change the other. */
for (const tag in DATA.series) {
  const metrics = DATA.series[tag];
  for (const key of (DATA.factKeys || [])) {
    const column = metrics[key];
    if (!column) continue;
    for (let i = 0; i < column.length; i++) {
      const value = column[i];
      if (value === null) continue;
      const date = DATA.dates[i];
      const at = DATA.facts[date] || (DATA.facts[date] = {});
      (at[tag] || (at[tag] = {}))[key] = value;
    }
  }
}

/* Victoria II counts population in pops, and one pop stands for POP_SCALE
   people. The scanner reports pop sizes as the game stores them, so every
   headcount is multiplied once, here, right after the payload is unpacked and
   facts are rebuilt -- everything below reads people, not pops. Percentages,
   literacy, growth rates and brigade counts are not headcounts and are left
   alone, so ratios such as a soldier share stay exactly as they were.
   Set POP_SCALE to 1 to show the game's own pop sizes again. */
POP_SCALE_APPLY: {
  if (POP_SCALE === 1) break POP_SCALE_APPLY;
  // Series and facts hold separate copies of the numbers, so each is scaled
  // on its own; scaling facts after series would not double anything.
  for (const tag in DATA.series) {
    const metrics = DATA.series[tag];
    for (const key of POP_KEYS) {
      const column = metrics[key];
      if (!column) continue;
      for (let i = 0; i < column.length; i++) {
        if (column[i] !== null && column[i] !== undefined) column[i] *= POP_SCALE;
      }
    }
  }
  for (const date in DATA.facts) {
    for (const tag in DATA.facts[date]) {
      const f = DATA.facts[date][tag];
      for (const key of POP_KEYS) {
        if (typeof f[key] === 'number') f[key] *= POP_SCALE;
      }
    }
  }
  for (const tag in (DATA.pops || {})) {
    for (const date in DATA.pops[tag]) {
      const at = DATA.pops[tag][date];
      for (const type in at) if (typeof at[type] === 'number') at[type] *= POP_SCALE;
    }
  }
  for (const tag in (DATA.cultures || {})) {
    for (const date in DATA.cultures[tag]) {
      for (const row of DATA.cultures[tag][date]) row[1] *= POP_SCALE;
    }
  }
  if (DATA.worldPop) {
    for (const date in DATA.worldPop) {
      if (typeof DATA.worldPop[date] === 'number') DATA.worldPop[date] *= POP_SCALE;
    }
  }
}

const C = DATA.colours;
/**
 * A stable colour for the nth series in a set.
 *
 * `C` is a hand-picked palette sized for a vanilla campaign. Mods run past
 * it -- Ferrum Mare fields a 13th regiment type and a 13th pop type, and the
 * market runs to about 48 goods -- and plain `C[i % C.length]` then hands two
 * different series the *identical* colour: `tank` came out the same gold as
 * `artillery`, one indistinguishable wedge in the composition pie.
 *
 * The first `C.length` series keep their hand-picked colours exactly, so
 * every chart that fitted before is unchanged. Past that, hues are placed at
 * the golden angle -- which spreads any number of them about as evenly as a
 * circle allows -- at the palette's own saturation, so the overflow still
 * reads as part of the same set.
 *
 * Lightness steps every `C.length` on top of that, because the golden angle
 * only guarantees a wide gap between *consecutive* series: the pair that
 * ends up closest in hue is always about 21 or 34 apart, which is far enough
 * to land on a different step. The goods list, the worst case here, comes
 * out with no two colours nearer than a tone apart.
 */
const seriesColour = i => {
  if (i < 0) return C[0];
  if (i < C.length) return C[i];
  const over = i - C.length;
  const hue = ((over * 137.508) + 21) % 360;
  const light = [63, 52, 74][Math.floor(over / C.length) % 3];
  return `hsl(${hue.toFixed(1)} 38% ${light}%)`;
};
const SVGNS = 'http://www.w3.org/2000/svg';
const el = (n, a) => { const e = document.createElementNS(SVGNS, n);
  for (const k in a) e.setAttribute(k, a[k]); return e; };
// The right margin is wide because the end-of-line tags live in it: a tag
// laid over the plot has to fight the gridlines and the lines it names,
// and a stack of them has nowhere to go but on top of each other.
const W = 1000, H = 460, M = {t: 20, r: 58, b: 40, l: 80};

/* The save the page is looking at: the one selected on the tab in view, or none for the tabs that run
   across all of them. A nation's name and flag follow it (Russia, then the Soviet Union), so the date
   a nation is shown at is the one its page is open on rather than the last one in the report. */
const VIEW_SAVE_SELECTS = {'tab-nations': 'mapsave', 'tab-webmap': 'wmsave', 'tab-pops': 'popsave', 'tab-military': 'milsave',
  'tab-tech': 'techsave', 'tab-economy': 'econsave', 'tab-market': 'prodsave', 'tab-country': 'ctsave', 'tab-industry': 'indsave', 'tab-stability': 'stsave', 'tab-geo': 'geosave'};
function viewSave() {
  const tab = document.querySelector('.tab[aria-selected="true"]');
  const sel = tab && VIEW_SAVE_SELECTS[tab.id] && document.getElementById(VIEW_SAVE_SELECTS[tab.id]);
  return sel && sel.value ? sel.value : null;
}
const nameOf = (t, date) => {
  const h = DATA.nameHistory && DATA.nameHistory[t];
  if (h) { const n = h[date || viewSave()]; if (n) return n; }
  return DATA.tagNames[t] || t;
};
const flagSrc = (t, date) => {
  const h = DATA.flagHistory && DATA.flagHistory[t];
  if (h) { const k = h[date || viewSave()]; if (k && (DATA.flags || {})[k]) return DATA.flags[k]; }
  return (DATA.flags || {})[t + '|'];
};
/* A nation is drawn in its own colour out of the mod, so the report reads like
   the game. Half of them are unusable as ink on a burgundy page, though --
   Prussia is nearly black, Russia a deep green -- so each is lifted until it
   clears a contrast ratio against the ground, keeping its hue and saturation
   and moving only its lightness. A nation with no colour, or no mod to read one
   from, falls back to the report's own palette. */
const GROUND_RGB = [0x4A, 0x1C, 0x28];

function _chan(v) {
  const s = v / 255;
  return s <= 0.03928 ? s / 12.92 : Math.pow((s + 0.055) / 1.055, 2.4);
}
function _luminance([r, g, b]) {
  return 0.2126 * _chan(r) + 0.7152 * _chan(g) + 0.0722 * _chan(b);
}
function _contrast(rgb) {
  const a = _luminance(rgb), b = _luminance(GROUND_RGB);
  return (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
}
function _toHsl([r, g, b]) {
  r /= 255; g /= 255; b /= 255;
  const hi = Math.max(r, g, b), lo = Math.min(r, g, b), d = hi - lo;
  let h = 0;
  if (d) {
    if (hi === r) h = ((g - b) / d) % 6;
    else if (hi === g) h = (b - r) / d + 2;
    else h = (r - g) / d + 4;
    h *= 60;
    if (h < 0) h += 360;
  }
  const l = (hi + lo) / 2;
  const s = d ? d / (1 - Math.abs(2 * l - 1)) : 0;
  return [h, s, l];
}
function _fromHsl([h, s, l]) {
  const c = (1 - Math.abs(2 * l - 1)) * s;
  const x = c * (1 - Math.abs(((h / 60) % 2) - 1));
  const m = l - c / 2;
  const [r, g, b] = h < 60 ? [c, x, 0] : h < 120 ? [x, c, 0] : h < 180 ? [0, c, x]
    : h < 240 ? [0, x, c] : h < 300 ? [x, 0, c] : [c, 0, x];
  return [r, g, b].map(v => Math.round((v + m) * 255));
}

const READABLE = 3.4;          // enough for a bold tag and a 2px chart line
function _readable(hex) {
  const m = /^#?([\da-f]{2})([\da-f]{2})([\da-f]{2})$/i.exec(hex || '');
  if (!m) return null;
  let rgb = [parseInt(m[1], 16), parseInt(m[2], 16), parseInt(m[3], 16)];
  if (_contrast(rgb) >= READABLE) return '#' + m[1] + m[2] + m[3];
  const [h, s] = _toHsl(rgb);
  // Saturation gets a floor so near-greys do not lift into flat white, and a
  // ceiling so a fully saturated dark -- Prussia's navy, Russia's bottle green
  // -- comes up as ink rather than as neon. Lightness climbs from low, and the
  // first value that clears the threshold wins, so nothing is lifted further
  // than it has to be.
  const sat = Math.min(Math.max(s, 0.22), 0.58);
  for (let l = 0.38; l <= 0.9; l += 0.03) {
    const lifted = _fromHsl([h, sat, l]);
    if (_contrast(lifted) >= READABLE) {
      return '#' + lifted.map(v => v.toString(16).padStart(2, '0')).join('');
    }
  }
  return null;
}

const NATION_INK = {};
(() => {
  const own = (DATA.map && DATA.map.colours) || {};
  DATA.tags.forEach(t => {
    const ink = _readable(own[t]);
    NATION_INK[t] = ink || seriesColour(DATA.tags.indexOf(t));
  });
})();

/* A nation the report does not chart has no place in DATA.tags, and every one
   of them used to fall back to the palette's first colour: Austria, Baden and
   Sweden came out the same gold in one war's list. Most nations in a
   campaign's wars are like that -- gone before its first save -- so the tag
   picks a slot past the palette instead, the same one on every report. */
function tagSlot(t) {
  let h = 0;
  for (const ch of String(t)) h = (h * 31 + ch.charCodeAt(0)) % 9973;
  return C.length + h % 360;
}
const colourFor = t => NATION_INK[t] || seriesColour(tagSlot(t));
/* A save names a culture by its key. The mod's localisation has the name the
   game shows; without a mod folder there is none, so the key stands in, tidied
   the way every other raw key here is. */
const cultureName = c => (DATA.cultureNames || {})[c] || (c || '').replace(/_/g, ' ');
/* Same again for the other bare keys a save writes down -- goods, unit types,
   pop types, technologies, casus belli. The mod's localisation holds the name
   the game shows, so `cattle` reads Livestock in IGoR and Cattle in vanilla;
   with no mod folder there is nothing to look it up in and the key stands in,
   tidied. */
const gameName = k => (DATA.names || {})[k] || (k || '').replace(/_/g, ' ');
// Any list a reader scans for a name has to be in the order of the names it
// shows, not of the keys behind them: IGoR calls `barrels` Tanks and `cattle`
// Livestock, and sorted by key those land under B and C.
const byGameName = (a, b) => gameName(a).localeCompare(gameName(b));
const goodColour = g => seriesColour(DATA.goods.indexOf(g));

const fmtCount = v => {
  const a = Math.abs(v);
  if (a >= 1e9) return (v/1e9).toFixed(2)+'bn';
  if (a >= 1e6) return (v/1e6).toFixed(2)+'m';
  if (a >= 1e4) return Math.round(v/1e3)+'k';
  if (a >= 1e3) return v.toLocaleString();
  return (Math.round(v*100)/100).toString();
};
const formatters = {
  count: fmtCount,
  percent: v => v.toFixed(1)+'%',
  fraction: v => (v*100).toFixed(1)+'%',
  decimal: v => v.toFixed(2),
};

function niceTicks(lo, hi, count) {
  if (hi <= lo) return [lo];
  const raw = (hi - lo) / count;
  const mag = Math.pow(10, Math.floor(Math.log10(raw)));
  const step = [1, 2, 2.5, 5, 10].find(s => s * mag >= raw) * mag;
  const out = [];
  for (let v = Math.ceil(lo / step) * step; v <= hi + step * 1e-6; v += step) out.push(v);
  return out;
}
function logTicks(lo, hi) {
  const out = [];
  for (let e = Math.floor(lo); e <= Math.ceil(hi); e++)
    for (const m of [1, 3]) {
      const v = e + Math.log10(m);
      if (v >= lo - 1e-9 && v <= hi + 1e-9) out.push(v);
    }
  return out.length >= 3 ? out : niceTicks(lo, hi, 5);
}
/* Stack one column of labels, moving each as little as it can be moved.

   The obvious way -- walk down the list and push anything too close to its
   neighbour further down -- drags a whole run downhill from whichever label
   happened to come first, so labels with room to spare still end up moved and
   the run as a whole finishes low. Here labels that already clear each other
   are left exactly where their line ended, and only a run that genuinely
   collides is evened out, centred on where its own members wanted to be. */
function packColumn(items, gap, top, bottom) {
  items.sort((a, b) => a.want - b.want);
  // A run's `sum / n` is the first position it would like: every member
  // contributes the start it implies, which is its own wanted position less
  // the gaps that would sit above it inside the run.
  const runs = [];
  for (const item of items) {
    let run = {n: 1, sum: item.want, items: [item]};
    while (runs.length) {
      const prev = runs[runs.length - 1];
      if (prev.sum / prev.n + prev.n * gap <= run.sum / run.n) break;
      runs.pop();
      run = {n: prev.n + run.n,
             sum: prev.sum + run.sum - prev.n * run.n * gap,
             items: prev.items.concat(run.items)};
    }
    runs.push(run);
  }
  const out = [];
  for (const run of runs) {
    const start = Math.max(top, Math.min(run.sum / run.n,
                                         bottom - (run.n - 1) * gap));
    run.items.forEach((it, i) => { it.y = start + i * gap; out.push(it); });
  }
  if (!out.length) return out;
  // Holding a run inside the band can push it into the run below, so the stack
  // is settled downhill, slid back up by however far that overran the bottom,
  // then settled uphill and slid back down the same way. Settling one way only
  // walks the last labels out of the chart and onto the axis.
  for (let i = 1; i < out.length; i++)
    if (out[i].y - out[i-1].y < gap) out[i].y = out[i-1].y + gap;
  const over = out[out.length - 1].y - bottom;
  if (over > 0) out.forEach(it => { it.y -= over; });
  for (let i = out.length - 2; i >= 0; i--)
    if (out[i+1].y - out[i].y < gap) out[i].y = out[i+1].y - gap;
  const under = top - out[0].y;
  if (under > 0) out.forEach(it => { it.y += under; });
  // Sliding only works while the stack fits. If it does not -- more labels than
  // even the extra columns could absorb -- spread what is there evenly and take
  // the tighter spacing: crowded inside the frame beats legible outside it.
  if (out.length > 1 && out[out.length - 1].y - out[0].y > bottom - top) {
    const even = (bottom - top) / (out.length - 1);
    out.forEach((it, i) => { it.y = top + i * even; });
  }
  return out;
}

/* Place every end-of-line label: in, its wanted y, which is where its own line
   ended; out, the y to draw it at, plus the anchor and column to draw it from. */
function placeLabels(labels, gap, top, bottom) {
  const fits = Math.max(1, Math.floor((bottom - top) / gap) + 1);
  labels.forEach(l => { l.col = 0; l.lo = l.bx0; l.hi = l.bx1; });
  // A label only contends with the ones it would actually collide with. Nearly
  // all of them sit at the last save, but a nation that stopped existing partway
  // leaves its tag out in the middle of the chart, where it is nowhere near the
  // right-hand stack and has no business being shoved about by it. So they are
  // grouped by whether the space they take overlaps at all, merging as it goes:
  // two tags that each clear a third but not each other still have to end up in
  // one group, which a fixed distance test gets wrong.
  //
  // Grouping and column count feed each other, though -- a group that needs a
  // second column takes more width, which can reach the group beside it, which
  // then belongs in the same group -- so the two are settled together, grouping
  // and sizing in turn until nothing more moves. The space a group claims only
  // ever grows, so groups only ever combine and this always comes to a stop.
  let columns = [];
  for (let pass = 0; pass < 8; pass++) {
    const next = [];
    let open = null;
    labels.slice().sort((a, b) => a.lo - b.lo).forEach(l => {
      if (open && l.lo < open.edge) {
        open.list.push(l);
        open.wide = Math.max(open.wide, l.wide);
        open.edge = Math.max(open.edge, l.hi);
      } else {
        open = {list: [l], wide: l.wide, edge: l.hi};
        next.push(open);
      }
    });
    let settled = next.length === columns.length;
    next.forEach(col => {
      // More labels than the height holds at a legible gap. Squeezing them in
      // regardless only trades one unreadable pile for another, so the stack
      // steps sideways into a second column, a third, as many as it takes. The
      // one limit is width -- labels may eat into the plot, but not swallow
      // it -- and past that the packer falls back to crowding.
      const room = Math.max(1, Math.floor((W - M.l) * 0.5 / col.wide));
      col.k = Math.min(room, Math.max(1, Math.ceil(col.list.length / fits)));
      // Every tag in a group hangs off one shared anchor rather than off its
      // own line's end. Stepping each label sideways from wherever its own line
      // stopped would put one group's second column straight through the next
      // group's first, which is the collision the grouping just went to the
      // trouble of ruling out.
      col.end = col.list.some(l => l.atEnd);
      const left = Math.min(...col.list.map(l => l.bx0));
      col.anchor = col.end ? W - 4 : Math.max(...col.list.map(l => l.bx0));
      const span = col.k * col.wide;
      // The claim runs from the leftmost line end to the far side of the last
      // column: leaders cross that ground too, and it is what the next group
      // has to clear.
      const lo = col.end ? Math.min(left, col.anchor - span) : left;
      const hi = col.end ? col.anchor : col.anchor + span;
      col.list.forEach(l => {
        if (lo !== l.lo || hi !== l.hi) settled = false;
        l.lo = lo;
        l.hi = hi;
        l.anchor = col.anchor;
        l.end = col.end;
      });
    });
    columns = next;
    if (settled) break;
  }
  columns.forEach(col => {
    col.list.forEach(l => { l.step = col.wide; });
    col.list.sort((a, b) => a.want - b.want);
    // Every k-th label goes to the same column, which leaves each column's
    // labels about k times further apart than they started; handing each column
    // a contiguous block would put the whole crowded run back into one column
    // and fix nothing.
    for (let c = 0; c < col.k; c++) {
      const part = col.list.filter((_, i) => i % col.k === c);
      part.forEach(l => { l.col = c; });
      packColumn(part, gap, top, bottom);
    }
  });
  return labels;
}

/* =============== searchable picker =============== */
function makePicker(mount, cfg) {
  // cfg: {items, labelFor, subLabelFor, colourFor, selected, presets, noun, onChange}
  const selected = new Set(cfg.selected || []);
  const wrap = document.createElement('span');
  wrap.className = 'picker';
  const toggle = document.createElement('button');
  toggle.type = 'button';
  toggle.className = 'picker-toggle';
  toggle.setAttribute('aria-expanded', 'false');
  const panel = document.createElement('div');
  panel.className = 'picker-panel';
  panel.hidden = true;

  const search = document.createElement('input');
  search.type = 'search';
  search.className = 'picker-search';
  search.placeholder = 'Search ' + cfg.noun + '…';
  search.setAttribute('aria-label', 'Search ' + cfg.noun);

  const presets = document.createElement('div');
  presets.className = 'picker-presets';
  const list = document.createElement('div');
  list.className = 'picker-list';

  panel.append(search, presets, list);
  wrap.append(toggle, panel);
  mount.replaceWith(wrap);

  // A picker tied to a save only offers what that save has. `available`
  // returns the current list; everything else is built once and hidden, so
  // switching saves costs nothing and a nation that comes back is still there.
  let allowed = null;
  const permitted = item => allowed === null || allowed.has(item);

  const optFor = {};
  cfg.items.forEach(item => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'picker-opt';
    const sub = cfg.subLabelFor ? cfg.subLabelFor(item) : '';
    b.innerHTML = `<span class="swatch" style="background:${cfg.colourFor(item)}"></span>`
      + `<span class="tag">${cfg.labelFor(item)}</span>`
      + (sub ? `<span class="nm">${sub}</span>` : '');
    b.onclick = () => {
      selected.has(item) ? selected.delete(item) : selected.add(item);
      sync(); cfg.onChange(ordered());
    };
    optFor[item] = b;
    list.appendChild(b);
  });
  const empty = document.createElement('div');
  empty.className = 'picker-empty';
  empty.textContent = 'Nothing matches.';
  empty.hidden = true;
  list.appendChild(empty);

  (cfg.presets || []).forEach(([label, fn]) => {
    const b = document.createElement('button');
    b.type = 'button'; b.textContent = label;
    b.onclick = () => {
      selected.clear(); fn().filter(permitted).forEach(i => selected.add(i));
      sync(); cfg.onChange(ordered());
    };
    presets.appendChild(b);
  });

  // Always report in the item list's own order so table columns stay put.
  const ordered = () => cfg.items.filter(i => selected.has(i) && permitted(i));

  // One place decides whether an option shows: the search box and the save
  // filter both feed it, so neither can undo the other.
  function applyFilter() {
    const q = search.value.trim().toLowerCase();
    let visible = 0;
    cfg.items.forEach(i => {
      const hay = (cfg.labelFor(i) + ' ' + (cfg.subLabelFor ? cfg.subLabelFor(i) : '')).toLowerCase();
      const on = permitted(i) && (!q || hay.includes(q));
      optFor[i].style.display = on ? '' : 'none';
      if (on) visible++;
    });
    empty.hidden = visible > 0;
  }

  function sync() {
    cfg.items.forEach(i => optFor[i].setAttribute('aria-pressed', selected.has(i)));
    applyFilter();
    const n = ordered().length;
    const word = n === 1 ? cfg.noun.replace(/s$/, '') : cfg.noun;
    toggle.innerHTML = `<span>${n} ${word} selected</span><span class="caret">▾</span>`;
  }
  search.oninput = applyFilter;
  toggle.onclick = () => {
    const open = panel.hidden;
    panel.hidden = !open;
    toggle.setAttribute('aria-expanded', open);
    if (open) search.focus();
  };
  document.addEventListener('click', ev => {
    if (!wrap.contains(ev.target)) { panel.hidden = true; toggle.setAttribute('aria-expanded', 'false'); }
  });
  panel.addEventListener('keydown', ev => {
    if (ev.key === 'Escape') { panel.hidden = true; toggle.setAttribute('aria-expanded','false'); toggle.focus(); }
  });

  if (cfg.available) allowed = new Set(cfg.available());
  sync();
  return {
    get: ordered,
    set: list => { selected.clear(); list.forEach(i => selected.add(i)); sync(); cfg.onChange(ordered()); },
    // Called when the save changes. Anything selected that the new save does
    // not have drops out of the report without being forgotten, so stepping
    // back to an earlier save brings it straight back.
    refresh: () => {
      if (!cfg.available) return;
      allowed = new Set(cfg.available());
      if (!ordered().length) {
        (cfg.fallback ? cfg.fallback() : []).forEach(i => selected.add(i));
      }
      sync();
      cfg.onChange(ordered());
    },
  };
}

/* =============== generic line plot =============== */
function plot(svg, cfg) {
  svg.textContent = '';
  const readout = cfg.readout;
  const idle = cfg.idle || 'Hover the plot to read values.';
  if (!cfg.series.length || !cfg.series.some(s => s.pts.length)) {
    const t = el('text', {x: W/2, y: H/2, 'text-anchor': 'middle', fill: '#C9AC80',
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 14});
    t.textContent = cfg.emptyMsg || 'Nothing to plot.';
    svg.appendChild(t);
    if (readout) readout.textContent = '';
    return;
  }

  const log = cfg.log;
  let vals = [];
  cfg.series.forEach(s => s.pts.forEach(([, v]) => { if (!log || v > 0) vals.push(v); }));
  if (!vals.length) {
    const t = el('text', {x: W/2, y: H/2, 'text-anchor': 'middle', fill: '#C9AC80',
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 14});
    t.textContent = 'No positive values to show on a log scale.';
    svg.appendChild(t);
    if (readout) readout.textContent = '';
    return;
  }

  let lo = Math.min(...vals), hi = Math.max(...vals);
  if (log) { lo = Math.log10(lo); hi = Math.log10(hi); }
  else { lo = Math.min(lo, cfg.zeroFloor === false ? lo : 0); }
  if (hi === lo) hi = lo + 1;
  hi += (hi - lo) * 0.06;
  const yOf = v => {
    const s = log ? Math.log10(Math.max(v, 1e-9)) : v;
    return M.t + (1 - (s - lo) / (hi - lo)) * (H - M.t - M.b);
  };
  const xOf = cfg.xOf;

  const axis = el('g', {class: 'axis'});
  (log ? logTicks(lo, hi) : niceTicks(lo, hi, 6)).forEach(tick => {
    const y = M.t + (1 - (tick - lo) / (hi - lo)) * (H - M.t - M.b);
    if (y < M.t - 1 || y > H - M.b + 1) return;
    axis.appendChild(el('line', {x1: M.l, x2: W - M.r, y1: y, y2: y, class: 'gridline'}));
    const label = el('text', {x: M.l - 9, y: y + 3.5, 'text-anchor': 'end'});
    label.textContent = cfg.fmt(log ? Math.pow(10, tick) : tick);
    axis.appendChild(label);
  });
  // Every tick the caller gave, gridline and label together. The callers hand
  // over round years spaced far enough apart to read, so there is nothing left
  // here to thin out.
  cfg.xTicks.forEach(({v, label: txt}) => {
    const x = xOf(v);
    axis.appendChild(el('line', {x1: x, x2: x, y1: M.t, y2: H - M.b, class: 'gridline'}));
    const label = el('text', {x, y: H - M.b + 17, 'text-anchor': 'middle'});
    label.textContent = txt;
    axis.appendChild(label);
  });
  if (cfg.baseline != null) {
    const y = yOf(cfg.baseline);
    if (y > M.t && y < H - M.b)
      axis.appendChild(el('line', {x1: M.l, x2: W - M.r, y1: y, y2: y,
        stroke: 'var(--rule)', 'stroke-width': 1, 'stroke-dasharray': '3 3'}));
  }
  axis.appendChild(el('line', {x1: M.l, x2: M.l, y1: M.t, y2: H - M.b, class: 'axisline'}));
  axis.appendChild(el('line', {x1: M.l, x2: W - M.r, y1: H - M.b, y2: H - M.b, class: 'axisline'}));
  svg.appendChild(axis);

  // Sits before the series so a join is drawn under the lines it connects.
  const joins = el('g', {});
  svg.appendChild(joins);

  const endLabels = [];
  const span = {};
  cfg.series.forEach(s => {
    const pts = s.pts.filter(([, v]) => !log || v > 0);
    if (!pts.length) return;
    const xy = pts.map(([x, v]) => [xOf(x), yOf(v)]);
    if (xy.length > 1) {
      const path = el('path', {
        d: xy.map((p, i) => (i ? 'L' : 'M') + p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' '),
        stroke: s.colour, class: 'plotline' + (cfg.thin ? ' thin' : ''),
      });
      let len = 0;
      for (let i = 1; i < xy.length; i++)
        len += Math.hypot(xy[i][0] - xy[i-1][0], xy[i][1] - xy[i-1][1]);
      path.style.setProperty('--len', len.toFixed(0));
      svg.appendChild(path);
    }
    // A marker on every reading is a row of boxes with a line threaded
    // through it once the saves come monthly, and it says nothing the line has
    // not already said. Only the two ends carry one, which is the one thing
    // the line cannot show on its own: where this nation's run of data starts
    // and where it stops.
    // A series with a single reading has no line, so its one marker is the
    // whole of it; drawing the same box twice would only thicken its edge.
    if (cfg.markers)
      (xy.length > 1 ? [xy[0], xy[xy.length - 1]] : [xy[0]]).forEach(p => svg.appendChild(el('rect', {
        x: p[0] - 2.5, y: p[1] - 2.5, width: 5, height: 5,
        fill: 'var(--ground)', stroke: s.colour, 'stroke-width': 1.5})));
    const last = xy[xy.length - 1];
    span[s.name] = {first: xy[0], last, colour: s.colour};
    endLabels.push({name: s.name, colour: s.colour, x: last[0], y: last[1]});
  });

  // One nation became another: join where the old line stops to where the new
  // one starts. Only drawn when both are on the chart, since a join to nothing
  // would be a line to nowhere.
  (cfg.links || []).forEach(([from, to]) => {
    const a = span[from], b = span[to];
    if (!a || !b) return;
    joins.appendChild(el('line', {
      x1: a.last[0], y1: a.last[1], x2: b.first[0], y2: b.first[1],
      stroke: b.colour, 'stroke-width': 1.3, 'stroke-dasharray': '3 4',
      opacity: 0.8}));
  });
  /* The tags on the ends of the lines. Eight nations whose values run close
     together finish the chart within a few pixels of one another, and eight
     tags crammed into those few pixels are worth less than the room they cost.
     The gap is the type size plus real leading rather than the bare clearance
     it used to be, the stack is packed by least displacement so a tag only
     moves as far as it must, and a leader joins each tag back to the point it
     names, so buying the separation never costs the reader the one thing the
     tag was for. A flat leader says the tag sits at its line's own height; a
     sloped one says it had to be nudged to make room. */
  const fs = cfg.thin ? 10.5 : 11;
  const charW = fs * 0.6;              // IBM Plex Mono runs 0.6em to the glyph
  const gutter = W - M.r;
  endLabels.forEach(l => {
    l.want = l.y;
    l.atEnd = l.x > gutter - 24;
    // The box the tag would take if nothing were in its way, padded, which is
    // both what decides who it collides with and how far a second column steps.
    l.wide = l.name.length * charW + 10;
    l.bx0 = l.atEnd ? W - 4 - l.wide : l.x + 6;
    l.bx1 = l.bx0 + l.wide;
  });
  placeLabels(endLabels, fs + 3.5, M.t + 4, H - M.b - 2);
  endLabels.forEach(l => {
    const tx = l.end ? l.anchor - l.col * l.step : l.anchor + l.col * l.step;
    const width = l.name.length * charW;
    // A tag still sitting on its line's last point says so by being there and
    // needs no leader. One that had to move, in either direction, gets a line
    // back to the point it belongs to.
    const near = l.end ? tx - width : tx;
    if (Math.abs(l.y - l.want) > 1.2 || near - l.x > 9) {
      const from = l.x + 3, to = near - 4;
      const stub = (to - from) * 0.3;
      svg.appendChild(el('path', {class: 'leader', stroke: l.colour,
        d: `M${from.toFixed(1)} ${l.want.toFixed(1)}`
         + `L${(from + stub).toFixed(1)} ${l.want.toFixed(1)}`
         + `L${(to - stub).toFixed(1)} ${l.y.toFixed(1)}`
         + `L${to.toFixed(1)} ${l.y.toFixed(1)}`}));
    }
    const label = el('text', {x: tx, y: l.y + fs * 0.34, fill: l.colour,
      class: 'endlab', 'font-size': fs,
      'text-anchor': l.end ? 'end' : 'start'});
    label.textContent = l.name;
    svg.appendChild(label);
  });

  if (!readout || !cfg.hoverXs) return;
  const hover = el('line', {x1: 0, x2: 0, y1: M.t, y2: H - M.b,
    stroke: 'var(--brass)', 'stroke-width': 1, opacity: 0});
  svg.appendChild(hover);
  readout.textContent = idle;
  svg.onpointerleave = () => { hover.setAttribute('opacity', 0); readout.textContent = idle; };
  svg.onpointermove = ev => {
    const box = svg.getBoundingClientRect();
    const px = (ev.clientX - box.left) / box.width * W;
    let best = 0, bestD = Infinity;
    cfg.hoverXs.forEach((h, i) => {
      const d = Math.abs(xOf(h.v) - px);
      if (d < bestD) { bestD = d; best = i; }
    });
    const at = cfg.hoverXs[best];
    hover.setAttribute('x1', xOf(at.v));
    hover.setAttribute('x2', xOf(at.v));
    hover.setAttribute('opacity', .65);
    const parts = cfg.series.map(s => {
      const hit = s.pts.find(p => p[0] === at.v);
      if (hit) return [s, hit[1], false];
      // Series that share their dates -- every chart but the cross-campaign
      // one -- want an exact hit and nothing else, so this stays off by
      // default. Two campaigns saved on different days never share an x, and
      // an exact match would show whichever one happens to own the line and
      // hide the other, which is the opposite of a comparison. With `carry`
      // the last reading at or before the line stands in.
      if (!cfg.carry) return null;
      let prev = null;
      for (const p of s.pts) { if (p[0] > at.v) break; prev = p; }
      return prev ? [s, prev[1], true] : null;
    }).filter(Boolean).sort((a, b) => b[1] - a[1])
      .map(([s, v, carried]) => `<span><span class="rk">${s.name}</span> `
        + `<b style="color:${s.colour}"${carried
            ? ' title="its last reading at or before this date"' : ''}>`
        + `${cfg.fmt(v)}${carried ? ' ·' : ''}</b></span>`);
    readout.innerHTML = `<span class="rk">${at.label}</span>` + parts.join('');
  };
}

/* =============== generic sortable table =============== */
function renderTable(table, cols, rows, state, onRow) {
  const head = table.querySelector('thead tr');
  head.textContent = '';
  cols.forEach(col => {
    const th = document.createElement('th');
    th.textContent = col.label; th.tabIndex = 0;
    if (col.title) th.title = col.title;
    if (col.key === state.key) th.setAttribute('aria-sort', state.dir < 0 ? 'descending' : 'ascending');
    const go = () => {
      if (state.key === col.key) state.dir *= -1; else { state.key = col.key; state.dir = -1; }
      renderTable(table, cols, rows, state, onRow);
    };
    th.onclick = go;
    th.onkeydown = e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } };
    head.appendChild(th);
  });
  const body = table.querySelector('tbody');
  body.textContent = '';
  // A column whose text is a localised name still sorts on the key underneath
  // unless it says otherwise, which would put Livestock under C for cattle.
  const sortCol = cols.find(c => c.key === state.key);
  const readSort = sortCol && sortCol.sortBy ? sortCol.sortBy : r => r[state.key];
  [...rows].sort((a, b) => {
    const x = readSort(a), y = readSort(b);
    if (x === undefined) return 1;
    if (y === undefined) return -1;
    return state.dir * (typeof x === 'string' ? x.localeCompare(y) : x - y);
  }).forEach(row => {
    const tr = document.createElement('tr');
    cols.forEach(col => {
      const td = document.createElement('td');
      const v = row[col.key];
      if (col.render) td.appendChild(col.render(row));
      else td.textContent = col.fmt ? col.fmt(v, row) : (v === undefined ? '—' : v);
      if (col.colour) td.style.color = col.colour(row);
      if (col.cls) td.className = col.cls(row);
      tr.appendChild(td);
    });
    if (onRow) { tr.style.cursor = 'pointer'; tr.onclick = () => onRow(row); }
    body.appendChild(tr);
  });
}

/* =============== shared bits =============== */
const years = DATA.years;
/* ---- Economy figures shared by the Economy tab and the map layers: one row per nation per save, and the dollar estimate ---- */
const ECON_PEOPLE = 4 / POP_SCALE;          // people per series pop unit, as the scanner's per-capita uses
const econSer = (tag, key, i) => {
  const c = (DATA.series[tag] || {})[key];
  const v = c ? c[i] : null;
  return typeof v === 'number' ? v : null;
};
/* Dollars. Victoria II has no money that compares with a real economy, so the report builds an estimate in
   1990 international dollars, the unit economic historians use to set one era beside another:
     world GDP per person for the year (Maddison's long-run series, interpolated between his benchmark years)
       = a floor every person gets (subsistence farming, services, all that the game does not simulate)
       + the rest, shared out by each nation's part of the world's factory and RGO output.
   So a nation with no industry still has people who eat, and one with a great deal has its share of the surplus. */
const ECON_WORLD_PC = [[1000, 450], [1500, 566], [1600, 596], [1700, 616], [1820, 667], [1870, 873], [1913, 1526], [1950, 2113]];
const ECON_FLOOR = 400;
function econWorldPc(year) {
  const a = ECON_WORLD_PC, last = a.length - 1;
  if (!(year > a[0][0])) return a[0][1];
  let i = 1; while (i < last && year > a[i][0]) i++;
  const [y0, v0] = a[i - 1], [y1, v1] = a[i];
  return v0 * Math.pow(v1 / v0, (year - y0) / (y1 - y0));     // steady growth between benchmarks; the last stretch's pace after 1950
}
const econMoney = v => {
  const a = Math.abs(v);
  return (v < 0 ? '−$' : '$') + (a >= 1e12 ? (a / 1e12).toFixed(2) + 'tn' : fmtCount(a));
};
const econMoneyPc = v => '$' + Math.round(v).toLocaleString('en-US');

/* One row per nation that exists at the save, ranked by output, plus a world row. */
const econRowCache = new Map();
function econData(date) {
  if (econRowCache.has(date)) return econRowCache.get(date);
  const i = DATA.dates.indexOf(date);
  const rows = [];
  for (const tag of DATA.tags) {
    const output = econSer(tag, 'output', i);
    if (output == null) continue;
    const pop = econSer(tag, 'total_pop', i) || 0;
    const provinces = econSer(tag, 'provinces', i) || 0;
    if (!(output > 0) && !(provinces > 0) && !(pop > 0)) continue;
    rows.push({
      tag, name: nameOf(tag), output,
      factory: econSer(tag, 'factory_output', i) || 0,
      rgo: econSer(tag, 'rgo_output', i) || 0,
      artisan: econSer(tag, 'artisan_output', i) || 0,
      pc: econSer(tag, 'output_per_capita', i) || 0,
      pop, treasury: econSer(tag, 'treasury', i) || 0,
      income: econSer(tag, 'income', i) || 0, expenses: econSer(tag, 'expenses', i) || 0,
      balance: econSer(tag, 'balance', i) || 0,
      literacy: econSer(tag, 'avg_literacy', i),
      prestige: econSer(tag, 'prestige', i) || 0, techs: econSer(tag, 'techs', i) || 0,
      factories: econSer(tag, 'factory_count', i) || 0,
      brigades: econSer(tag, 'brigades', i) || 0, ships: econSer(tag, 'ships', i) || 0,
    });
  }
  rows.sort((a, b) => b.output - a.output || a.name.localeCompare(b.name));
  const world = {tag: null, name: 'World', rank: null, share: 100, literacy: null, prestige: null, techs: null};
  for (const k of ['output', 'factory', 'rgo', 'artisan', 'pop', 'treasury', 'income', 'expenses',
                   'balance', 'factories', 'brigades', 'ships'])
    world[k] = rows.reduce((s, r) => s + r[k], 0);
  const people = world.pop * ECON_PEOPLE;
  world.pc = people > 0 ? world.output / people : 0;
  // the dollar estimate (see the note above ECON_WORLD_PC)
  const yr = Number(DATA.years[i]) || parseInt(date, 10) || 1836;
  const wpc = econWorldPc(yr), floor = Math.min(ECON_FLOOR, wpc * 0.7);
  const k = world.output > 0 ? (wpc - floor) * people / world.output : 0;       // dollars for each unit of game output
  const usd = r => {
    const p = r.pop * ECON_PEOPLE;
    r.gdpO = floor * p; r.gdpF = k * r.factory; r.gdpR = k * r.rgo; r.gdpA = k * r.artisan;
    r.gdp = r.gdpO + k * r.output; r.gdppc = p > 0 ? r.gdp / p : 0;
  };
  rows.forEach(usd); usd(world);
  rows.forEach(r => { r.gdpShare = world.gdp > 0 ? r.gdp / world.gdp * 100 : 0; });
  world.gdpShare = 100;
  const lp = rows.reduce((s, r) => s + (r.literacy == null ? 0 : r.pop), 0);
  world.literacy = lp > 0 ? rows.reduce((s, r) => s + (r.literacy == null ? 0 : r.literacy * r.pop), 0) / lp : null;
  rows.forEach((r, k) => { r.rank = k + 1; r.share = world.output > 0 ? r.output / world.output * 100 : 0; });
  const out = {rows, world, k, floor, wpc, year: yr, byTag: new Map(rows.map(r => [r.tag, r]))};
  econRowCache.set(date, out);
  return out;
}

const xMin = Math.min(...years), xMax = Math.max(...years);
const xOfSave = y => M.l + (xMax === xMin ? 0 : (y - xMin) / (xMax - xMin)) * (W - M.l - M.r);
/* Vertical rules at round years, evenly spaced.
   They used to mark the saves themselves, one gridline and one label each,
   which reads as a calendar when a campaign is thirty hand-made saves and as
   a picket fence the moment it is monthly autosaves -- a rule every few
   pixels behind the very lines it is there to help read. Years do not care
   how the campaign was saved: the spacing stays even and the count stays
   the same whether the run holds thirty saves or nine hundred.
   The step is the first of the usual round numbers that leaves the labels
   room to breathe, so they never need thinning out afterwards. */
const TICK_STEPS = [1, 2, 5, 10, 20, 25, 50, 100, 200];
function yearTicks(lo, hi) {
  const room = Math.max(2, Math.floor((W - M.l - M.r) / 74));
  const step = TICK_STEPS.find(v => (hi - lo) / v <= room)
            || TICK_STEPS[TICK_STEPS.length - 1];
  const out = [];
  for (let y = Math.ceil(lo / step) * step; y <= hi; y += step)
    out.push({v: y, label: String(y)});
  return out;
}
const saveTicks = yearTicks(xMin, xMax);
const saveHovers = DATA.dates.map((d, i) => ({v: years[i], label: d}));

/* The eight great powers, in the game's own rank order, at whichever save is
   being looked at. This is the same list the Nations tab ranks, read from the
   save's `great_nations`, so a picker and the ranking never disagree. */
function greatPowersAt(date) {
  const list = (DATA.greatPowers || {})[date] || [];
  return list.map(([tag]) => tag);
}
function greatPowersNear(date) {
  const found = greatPowersAt(date);
  if (found.length) return found;
  // Not every save carries the list; fall back to the nearest one that does.
  const order = DATA.dates.slice().reverse();
  for (const d of order) {
    const some = greatPowersAt(d);
    if (some.length) return some.filter(t => tagsAt(date).includes(t));
  }
  return [];
}

const defaultTags = (greatPowersAt(DATA.dates[DATA.dates.length - 1]).length
  ? greatPowersAt(DATA.dates[DATA.dates.length - 1])
  : DATA.tags).slice(0, 8);
// For single-nation dropdowns, opening on the largest example is more useful
// than opening on whatever sorts first.
function largestBy(key) {
  const at = DATA.facts[DATA.dates[DATA.dates.length - 1]] || {};
  return [...DATA.tags].sort((a, b) =>
    ((at[b] || {})[key] || 0) - ((at[a] || {})[key] || 0))[0] || DATA.tags[0];
}

/* Nations that exist in a given save: holding land, and therefore a country
   rather than a tag the mod defines and the campaign never used. Anything read
   at one date -- a tech tree, a force comparison, the map -- offers only these.
   Anything plotted across every date keeps the full list, because a nation that
   ends in 1860 still has a line worth drawing. */
function tagsAt(date) {
  const at = DATA.facts[date] || {};
  return DATA.tags.filter(t => at[t] && at[t].provinces > 0);
}

function biggestAt(date, key, n) {
  const at = DATA.facts[date] || {};
  return tagsAt(date)
    .sort((a, b) => ((at[b] || {})[key] || 0) - ((at[a] || {})[key] || 0))
    .slice(0, n);
}

/* Every country somebody was playing. Each carries `human=yes` in its own
   block of the save, so a multiplayer campaign names all of its players rather
   than only whoever pressed save -- which is what the report used to have to
   assume. A nation counts if it was played at any point in the run: the tags
   worth picking out of a hundred and twenty are the ones a person steered,
   whether or not they were still steering it at the end. */
const PLAYER_TAGS = DATA.tags.filter(t =>
  DATA.dates.some(d => ((DATA.facts[d] || {})[t] || {}).is_player));
const isPlayer = t => PLAYER_TAGS.includes(t);

function tagPickerCfg(selected, onChange, dateOf) {
  return {
    items: DATA.tags,
    labelFor: t => t,
    subLabelFor: t => nameOf(t) === t ? '' : nameOf(t),
    colourFor,
    selected,
    noun: 'nations',
    available: dateOf ? () => tagsAt(dateOf()) : null,
    fallback: dateOf ? () => biggestAt(dateOf(), 'total_pop', 1) : null,
    presets: [
      ...(PLAYER_TAGS.length ? [['Players', () => dateOf
        ? PLAYER_TAGS.filter(t => tagsAt(dateOf()).includes(t)) : PLAYER_TAGS]] : []),
      ['Great powers', () => greatPowersNear(dateOf ? dateOf() : DATA.lastDate)],
      ['Top 8 by pop', () => dateOf ? biggestAt(dateOf(), 'total_pop', 8)
        : [...DATA.tags].sort((a, b) =>
            (DATA.series[b].total_pop[DATA.dates.length - 1] || 0) -
            (DATA.series[a].total_pop[DATA.dates.length - 1] || 0)).slice(0, 8)],
      ['All', () => dateOf ? tagsAt(dateOf()) : DATA.tags],
      ['None', () => []],
    ],
    onChange,
  };
}

/* The same idea for a plain <select>: options the save does not have are hidden
   rather than removed, so the search box beside them keeps working and the list
   does not have to be rebuilt every time the date moves. */
function limitSelect(select, allowed, fallback) {
  if (!select) return;
  const ok = new Set(allowed);
  let first = null;
  for (const o of select.options) {
    const on = ok.has(o.value);
    o.dataset.off = on ? '' : '1';
    o.hidden = !on;
    if (on && first === null) first = o.value;
  }
  if (ok.size && !ok.has(select.value)) select.value = fallback || first;
}
DATA.lastDate = DATA.dates[DATA.dates.length - 1];

/* =============== fleet power ===============
   How much a hull is worth in a fight, after Boltun's reading of the naval
   combat code. Two ships trading fire deal damage in proportion to their own
   gun power and in inverse proportion to the other's hull, and evasion throws
   away a share of the ticks aimed at it -- so asking "who out-damages whom"
   and moving each ship's terms to its own side of the comparison leaves

       power = gun power x hull / (1 - evasion)

   which is a number that can be added up over a fleet and compared. Torpedoes
   count only against a big ship, so they are a second power level rather than
   part of the first. The stats are the mod's own, upgraded by the inventions
   each nation actually rolled; without a mod folder there are no unit files
   and the whole measure is unavailable. */
const NAVAL = DATA.naval || null;
const navalStats = (tag, date) => {
  if (!NAVAL) return null;
  const idx = (NAVAL.of[tag] || {})[date];
  return idx === undefined ? null : NAVAL.profiles[idx];
};
const shipPower = (stats, vsHeavy) => !stats ? 0
  : (stats.gun_power + (vsHeavy ? stats.torpedo_attack : 0))
    * stats.hull / (1 - stats.evasion);
/** What one hull of this type is worth to this nation at this date. */
function shipPowerOf(tag, date, type, vsHeavy) {
  const stats = navalStats(tag, date);
  return stats && stats[type] ? shipPower(stats[type], vsHeavy) : 0;
}
/** Every hull a side has, added up.

    `atStrength` asks for the fleet as it stands rather than as it was drawn:
    the damage formula multiplies by the firing ship's strength and divides by
    one minus the target's experience, and rearranging the duel leaves both on
    their owner's side. Boltun holds them equal because he is ranking ship
    designs -- "all ships have the same experience... strength is maxed at
    100%" -- which is right for that question and not for this one. A fleet at
    half strength fights at half strength, and a veteran one above its paper
    figure; `crews` carries the sum of `strength / (1 - experience)` over the
    hulls of each type, and is absent wherever it comes to the count. */
function fleetPower(tags, date, vsHeavy, atStrength) {
  let total = 0;
  tags.forEach(tag => {
    const at = (DATA.ships[tag] || {})[date] || {};
    const crew = atStrength ? ((DATA.crews || {})[tag] || {})[date] || {} : null;
    for (const type in at) {
      const hulls = crew && crew[type] !== undefined ? crew[type] : at[type];
      total += shipPowerOf(tag, date, type, vsHeavy) * hulls;
    }
  });
  return total;
}
/** Whether any hull on either side carries a torpedo, which is the only thing
    that makes the second power level differ from the first. */
function torpedoesAbout(tags, date) {
  return tags.some(tag => {
    const stats = navalStats(tag, date);
    const at = (DATA.ships[tag] || {})[date] || {};
    return stats && Object.keys(at).some(t => stats[t] && stats[t].torpedo_attack > 0);
  });
}
const fmtPower = v => !v ? '0'
  : v >= 100 ? Math.round(v).toLocaleString()
  : v >= 10 ? v.toFixed(1) : v.toFixed(2);

/* =============== NATIONS =============== */
let natTags = defaultTags.slice();
let logScale = false;

const metricSel = document.getElementById('metric');
// Families keep related readings together without changing the underlying data.
const metricGroups = [
  ['Population', [
    ['Population', ['total_pop','pop_noncolonial','accepted_pop','primary_culture_pop'], 'People living in the nation, with the colonies left out, or by culture.'],
    ['Accepted share', ['accepted_pct'], 'Percentage of the population belonging to an accepted culture.'],
    ['Literacy', ['avg_literacy','avg_literacy_stated'], 'Average literacy, across the nation or its own states.'],
    ['Population growth', ['pop_growth','accepted_growth'], 'Annualized percentage change between saves.'],
    ['Population gain', ['pop_gain','accepted_gain'], 'People added or lost between saves, including border changes.'],
    ['Social strata', ['pop_poor','pop_middle','pop_rich'], 'Population by social stratum.']]],
  ['Living conditions', [
    ['Life needs unmet', ['life_unmet','life_unmet_pct'], 'People whose life needs are not fully met.'],
    ['Starvation', ['starving','starving_pct'], 'Starving population, shown as a count or population share.']]],
  ['Army', [
    ['Brigades', ['brigades','regular_brigades','mobilized_brigades','mobilizing'], 'Fielded brigades or units queued for mobilization.'],
    ['Recruitment capacity', ['brigade_cap'], 'Professional brigade capacity supported by soldier populations.'],
    ['Mobilizable population', ['mobilization_pool'], 'Population eligible to support mobilization.'],
    ['Mobilization ceiling', ['mobilization_brigades'], 'Total population-based mobilization capacity, including already mobilized brigades.']]],
  ['Navy', [
    ['Ships', ['ships'], 'Ship counts over time. Choose a hull to inspect a specific ship type.'],
    ['Naval bases', ['naval_base_levels','ports','max_naval_base'], 'Total base levels, provinces with bases, or the largest individual base.']]],
  ['Economy', [
    ['Treasury', ['treasury'], 'National treasury balance.'],
    ['Tax base', ['tax_base'], 'The nation’s tax base.'],
    ['Factories', ['factory_count','factory_levels'], 'Number of factories or their combined levels.'],
    ['Railroads', ['railroad_levels'], 'Combined railroad levels.']]],
  ['Society', [
    ['Consciousness', ['avg_consciousness'], 'Average political consciousness.'],
    ['Militancy', ['avg_militancy'], 'Average population militancy.']]],
  ['Nation', [
    ['Prestige', ['prestige'], 'National prestige over time.'],
    ['Infamy', ['infamy'], 'National infamy over time.'],
    ['Technologies', ['techs'], 'Number of researched technologies.'],
    ['Territory', ['provinces','states'], 'Territory measured in provinces or states.']]],
];
const availableMetrics = new Map(DATA.metrics.map(m => [m.key, m]));
const groupedKeys = new Set(metricGroups.flatMap(([, families]) => families.flatMap(([, keys]) => keys)));
const extraMetrics = DATA.metrics.filter(m => !groupedKeys.has(m.key));
if (extraMetrics.length) metricGroups.push(['Other', extraMetrics.map(m => [m.label, [m.key], m.label])]);
const categories = metricGroups.map(([name, families]) => [name,
  families.map(([label, keys, description]) => [label, keys.filter(k => availableMetrics.has(k)), description])
    .filter(([, keys]) => keys.length)]).filter(([, families]) => families.length);
const categorySel = document.getElementById('metric-category');
const familySel = document.getElementById('metric-family');
const metricMemory = new Map();
const familyMemory = new Map();
const variantLabels = {
  total_pop:'Total', pop_noncolonial:'Excluding colonies', accepted_pop:'Accepted culture', primary_culture_pop:'Primary culture',
  avg_literacy:'All population', avg_literacy_stated:'Own states',
  brigades:'All fielded', regular_brigades:'Standing', mobilized_brigades:'Mobilized', mobilizing:'Queued',
  life_unmet:'People', life_unmet_pct:'% of population', starving:'People', starving_pct:'% of population',
  pop_growth:'Total population', accepted_growth:'Accepted culture', pop_gain:'Total population', accepted_gain:'Accepted culture',
  pop_poor:'Poor', pop_middle:'Middle', pop_rich:'Rich', factory_count:'Count', factory_levels:'Total levels',
  naval_base_levels:'Total levels', ports:'Provinces with bases', max_naval_base:'Largest base',
};
function selectMetricFamily() {
  const family = categories.find(([name]) => name === categorySel.value)[1].find(([name]) => name === familySel.value);
  const [label, keys, description] = family;
  familyMemory.set(categorySel.value, label);
  metricSel.replaceChildren(...keys.map(key => new Option(variantLabels[key] || availableMetrics.get(key).label, key)));
  metricSel.value = metricMemory.get(label) || keys[0];
  document.getElementById('metric-variant').hidden = keys.length < 2;
  document.getElementById('ship-variant').hidden = metricSel.value !== 'ships';
  document.getElementById('metric-description').textContent = description;
  familySel.title = description;
}
function selectMetricCategory() {
  const families = categories.find(([name]) => name === categorySel.value)[1];
  familySel.replaceChildren(...families.map(([name]) => new Option(name, name)));
  familySel.value = familyMemory.get(categorySel.value) || families[0][0];
  selectMetricFamily();
}
categories.forEach(([name]) => categorySel.add(new Option(name, name)));
selectMetricCategory();
categorySel.onchange = () => { selectMetricCategory(); drawChart(); };
familySel.onchange = () => { selectMetricFamily(); drawChart(); };
const fmtFor = key => {
  const m = DATA.metrics.find(m => m.key === key);
  return formatters[m ? m.fmt : 'count'] || fmtCount;
};
metricSel.onchange = () => { metricMemory.set(familySel.value, metricSel.value); drawChart(); };

const nationsPicker = makePicker(document.getElementById('pick-nations'),
  tagPickerCfg(natTags, sel => { natTags = sel; drawChart(); }));

const scaleBtn = document.getElementById('scale');
scaleBtn.onclick = () => {
  logScale = !logScale;
  scaleBtn.setAttribute('aria-pressed', logScale);
  scaleBtn.textContent = logScale ? 'Logarithmic' : 'Linear';
  drawChart();
};

const worldBtn = document.getElementById('worldline');
worldBtn.onclick = () => {
  worldLine = !worldLine;
  worldBtn.setAttribute('aria-pressed', worldLine);
  drawChart();
};

/* [predecessor, successor] for every nation that turned into another one. */
const SUCCESSIONS = Object.entries(DATA.succession || {}).flatMap(
  ([to, info]) => (info.from || []).map(([from]) => [from, to]));

(() => {
  const note = document.getElementById('succnote');
  if (!note) return;
  const lines = Object.entries(DATA.succession || {}).map(([to, info]) =>
    `${(info.from || []).map(([f, , decided]) =>
        nameOf(f) + (decided ? '' : '*')).join(' and ')} became `
    + `<b>${nameOf(to)}</b> by ${info.date}`);
  const guessed = Object.values(DATA.succession || {})
    .some(i => (i.from || []).some(([, , d]) => !d));
  note.innerHTML = lines.length
    ? 'A dashed line joins a nation to the one it became. A save records none '
      + 'of this: a nation that formed another leaves a block holding only its '
      + 'diplomatic relations, and the decision that does the forming changes '
      + 'the tag without leaving a flag behind. So these come from the '
      + 'decisions the mod itself ships, which declare who may form what, '
      + 'matched against the '
      + 'province ledger, which says who did: the newcomer appears holding land '
      + 'the old nation held one save earlier, and the old nation holds none. A '
      + 'nation that merely releases a puppet keeps its own line. In this '
      + 'campaign: ' + lines.join('; ') + '.'
      + (guessed ? ' Starred nations are not named by any decision -- they are '
                 + 'released or event-formed, and are matched by their people '
                 + 'being people the new nation accepts.' : '')
    : 'No nation in this campaign turned into another one.';
})();

/* Growth is not a quantity a save holds; it is the difference between two of
   them. That makes it read differently from every other measure here, so the
   chart says so, and draws the line that separates growing from shrinking. */
const isRate = key => (DATA.metrics.find(m => m.key === key) || {}).rate === 1;

/* Everyone alive, as a series the chart can draw beside the nations.

   It is not a nation and cannot be one: it counts pops on land nobody owns,
   which belong to no tag at all -- 6.4% of the world in 1836 and none of it by
   1908 -- so it comes from its own total rather than from adding the nations
   up. Offered only against population, since nothing else on the measure list
   has a world figure behind it. */
let worldLine = false;
function worldSeries(key) {
  if (!worldLine || key !== 'total_pop' || !DATA.worldPop) return [];
  const pts = DATA.dates
    .map((d, i) => [years[i], DATA.worldPop[d]])
    .filter(p => p[1] !== undefined);
  return pts.length ? [{name: 'World', colour: 'var(--ink-dim)', pts}] : [];
}

function drawChart() {
  const key = metricSel.value;
  document.getElementById('chart-title').textContent = availableMetrics.get(key).label + ' over time';
  document.getElementById('chart').setAttribute('aria-label', availableMetrics.get(key).label + ' over time by nation');
  document.getElementById('fleetspan').hidden = true;
  const shown = DATA.tags.filter(t => natTags.includes(t));
  const rate = isRate(key);
  const worldBtn = document.getElementById('worldline');
  // Nothing else on the list has a world total behind it, so the button says
  // so by going quiet rather than drawing a line that would be a guess. Being
  // switched on does not survive that: a measure with no world figure cannot
  // be showing one, so the button gives up the state as well as the colour.
  worldBtn.disabled = key !== 'total_pop' || !DATA.worldPop;
  if (worldBtn.disabled && worldLine) {
    worldLine = false;
    worldBtn.setAttribute('aria-pressed', 'false');
  }
  if (key === 'ships') {
    document.getElementById('ratenote').hidden = true;
    drawFleetChart();
    return;
  }
  plot(document.getElementById('chart'), {
    series: shown.map(tag => ({
      name: tag, colour: colourFor(tag),
      // `!= null` rather than `!== undefined`: a measure a nation has no
      // reading for in a save is a null in its column, not a gap.
      pts: DATA.dates.map((d, i) => [years[i], DATA.series[tag][key][i]])
                     .filter(p => p[1] != null),
    })).concat(worldSeries(key)),
    xOf: xOfSave, xTicks: saveTicks, hoverXs: saveHovers,
    fmt: fmtFor(key), log: logScale, markers: true,
    links: SUCCESSIONS,
    baseline: rate ? 0 : null,
    readout: document.getElementById('readout'),
    idle: 'Hover the plot to read values at a date.',
    emptyMsg: shown.length || worldSeries(key).length
      ? 'No data for this measure.' : 'Select a nation.',
  });
  const note = document.getElementById('ratenote');
  note.hidden = !rate;
  if (rate) note.innerHTML = 'Compounded yearly, between one save and the one '
    + 'before it: a nation that grew 3% over six months plots at about 6%. '
    + `Two saves less than ${(DATA.growthSpan * 12).toFixed(0)} months apart are `
    + 'measured across the gap to the next one far enough away instead &mdash; a '
    + 'fortnight of ordinary growth annualises into hundreds of percent and would '
    + 'bury everything else on the chart. Conquest, annexation and independence '
    + 'move population as surely as births do, so the sharp spikes and drops are '
    + 'usually a border moving rather than a demographic event.';
}

/* =============== MILITARY =============== */
let milTags = defaultTags.slice(0, 6);
let milMode = 'army';       // army | navy
let milView = 'totals';     // totals | composition
let milPotential = false;    // true = standing + mobilization ceiling, false = brigades right now
// Horizon blue against field grey: the two uniforms the period ended in, and
// far enough apart on a burgundy ground to read at a glance. Mobilization is
// the same blue and grey held back to a khaki, so an added ceiling reads as
// part of the same army rather than a third force.
const MOB_COLOUR = '#B79B6E';
// Brigades the cap allows that nobody has raised. Kept clearly apart from the
// mobilization brass, since the two are different kinds of "not yet".
const CAP_COLOUR = '#6B7C8C';
const SIDE_COLOUR = ['#5E8CB8', '#9DA08D'];

const milSave = document.getElementById('milsave');
DATA.dates.forEach(d => {
  const o = document.createElement('option'); o.value = d; o.textContent = d;
  milSave.appendChild(o);
});
milSave.value = DATA.lastDate;

const fleetSave = document.getElementById('fleetsave');
DATA.dates.forEach(d => {
  const o = document.createElement('option'); o.value = d; o.textContent = d;
  fleetSave.appendChild(o);
});
fleetSave.value = DATA.lastDate;
fleetSave.onchange = () => {
  milPicker.refresh();
  drawMilTable(); drawFleetTable();
};

let overviewBranch = 'army';
function showMilitaryOverview(branch) {
  for (const kind of ['army', 'navy']) {
    const selected = kind === branch;
    document.getElementById('overview-' + kind).setAttribute('aria-pressed', selected);
    document.getElementById('overview-' + kind + '-view').hidden = !selected;
  }
  overviewBranch = branch;
  if (branch === 'navy') { drawFleetTable(); }
  else { drawMilTable(); }
}
for (const branch of ['army', 'navy']) {
  document.getElementById('overview-' + branch).onclick = () => showMilitaryOverview(branch);
}



const byBrigades = [...DATA.tags].sort((a, b) =>
  (((DATA.facts[DATA.lastDate] || {})[b] || {}).brigades || 0) -
  (((DATA.facts[DATA.lastDate] || {})[a] || {}).brigades || 0));
let sideA = [byBrigades[0]].filter(Boolean);
let sideB = [byBrigades[1]].filter(Boolean);

const pickerA = makePicker(document.getElementById('pick-milA'),
  tagPickerCfg(sideA, sel => { sideA = sel; drawMilPies(); }, () => milSave.value));
const pickerB = makePicker(document.getElementById('pick-milB'),
  tagPickerCfg(sideB, sel => { sideB = sel; drawMilPies(); }, () => milSave.value));

function setHeadBranch(branch) {
  milMode = branch;
  for (const kind of ['army', 'navy']) document.getElementById('head-' + kind).setAttribute('aria-pressed', kind === branch);
  document.getElementById('milmob').hidden = branch === 'navy';
  drawMilPies();
}
for (const branch of ['army', 'navy']) document.getElementById('head-' + branch).onclick = () => setHeadBranch(branch);
function showCompareView(view) {
  for (const kind of ['trends', 'head']) {
    document.getElementById('compare-' + kind).hidden = kind !== view;
    document.getElementById('compare-' + kind + '-button').setAttribute('aria-pressed', kind === view);
  }
}
for (const view of ['trends', 'head']) document.getElementById('compare-' + view + '-button').onclick = () => showCompareView(view);
document.getElementById('mil-compare').onclick = () => {
  milSave.value = fleetSave.value;
  pickerA.refresh(); pickerB.refresh();
  setHeadBranch(overviewBranch);
  selectTab('tab-compare'); showCompareView('head');
  document.getElementById('compare-head-button').focus();
};
const milViewBtn = document.getElementById('milview');
milViewBtn.onclick = () => {
  milView = milView === 'totals' ? 'composition' : 'totals';
  milViewBtn.setAttribute('aria-pressed', milView === 'composition');
  milViewBtn.textContent = milView === 'totals' ? 'Totals' : 'Composition';
  drawMilPies();
};
const milMobBtn = document.getElementById('milmob');
milMobBtn.onclick = () => {
  milPotential = !milPotential;
  milMobBtn.setAttribute('aria-pressed', milPotential);
  milMobBtn.textContent = milPotential ? 'Potential' : 'Current';
  drawMilPies();
};
document.getElementById('milswap').onclick = () => {
  const a = sideA.slice();
  pickerA.set(sideB.slice());
  pickerB.set(a);
};
milSave.onchange = () => {
  pickerA.refresh(); pickerB.refresh();
  drawMilPies();
};

const milPicker = makePicker(document.getElementById('pick-military'),
  tagPickerCfg(milTags, sel => { milTags = sel; drawMilTable(); drawFleetTable(); },
               () => fleetSave.value));

const milTypes = () => milMode === 'army' ? DATA.regimentTypes : DATA.shipTypes;
const milColour = t => seriesColour(milTypes().indexOf(t));
const milSource = tag => (milMode === 'army' ? DATA.brigades : DATA.ships)[tag] || {};

/** Sum a side's unit counts by type across every nation in the group. */
function groupCounts(tags, date) {
  const out = {};
  tags.forEach(tag => {
    const at = milSource(tag)[date] || {};
    for (const key in at) out[key] = (out[key] || 0) + at[key];
  });
  return out;
}
const groupTotal = (tags, date) => {
  const at = groupCounts(tags, date);
  let n = 0;
  for (const key in at) n += at[key];
  return n;
};
/**
 * Standing (non-mobilized) brigades for a side. Kept separate from
 * `groupTotal` -- which is every brigade a side currently has, mobilized or
 * not -- specifically so it can be added to the mobilization ceiling below
 * without double-counting: `mobilization_brigades` is the *total* a side
 * could ever raise through mobilizing, already inclusive of whatever it's
 * mobilized so far, so adding it to `groupTotal` (which also already
 * includes those same mobilized brigades) counted them twice.
 */
function groupStanding(tags, date) {
  if (milMode !== 'army') return groupTotal(tags, date);
  const at = DATA.facts[date] || {};
  return tags.reduce((sum, t) => sum + ((at[t] || {}).regular_brigades || 0), 0);
}
/**
 * The standing brigades a side's soldier pops could support.
 *
 * Potential used to mean the brigades already standing plus the mobilization
 * ceiling, which understated a nation that had not recruited its soldier pops
 * out -- and nations differ enormously there. This is the other half: what
 * could be raised without mobilizing at all.
 */
function groupCap(tags, date) {
  if (milMode !== 'army') return groupTotal(tags, date);
  const at = DATA.facts[date] || {};
  return tags.reduce((sum, t) => sum + ((at[t] || {}).brigade_cap || 0), 0);
}
/** Mobilization ceiling for a side. Naval hulls cannot be mobilized. */
function groupMob(tags, date) {
  if (milMode !== 'army') return 0;
  const at = DATA.facts[date] || {};
  return tags.reduce((sum, t) => sum + ((at[t] || {}).mobilization_brigades || 0), 0);
}
/** How many of a side's current brigades came from mobilizing already,
    rather than standing recruitment -- regular_brigades + this always sums
    to groupTotal, since a brigade is one or the other, never both. */
function groupMobilized(tags, date) {
  if (milMode !== 'army') return 0;
  const at = DATA.facts[date] || {};
  return tags.reduce((sum, t) => sum + ((at[t] || {}).mobilized_brigades || 0), 0);
}
/**
 * A side's headline total: its brigades right now, or -- with "Potential"
 * selected -- its standing brigades plus everything its mobilization
 * ceiling could still add. See `groupStanding` for why that's the ceiling
 * added to *standing*, not to the current brigade count.
 */
function sideTotal(tags, date) {
  return milPotential
    ? groupCap(tags, date) + groupMob(tags, date)
    : groupTotal(tags, date);
}
const sideLabel = tags => !tags.length ? 'nobody'
  : tags.length <= 3 ? tags.join(' + ')
  : `${tags.slice(0, 2).join(' + ')} +${tags.length - 2} more`;

function arcPath(cx, cy, r0, r1, a0, a1) {
  const at = (r, a) => [cx + r * Math.cos(a), cy + r * Math.sin(a)];
  const large = (a1 - a0) > Math.PI ? 1 : 0;
  const [x0, y0] = at(r1, a0), [x1, y1] = at(r1, a1);
  const [x2, y2] = at(r0, a1), [x3, y3] = at(r0, a0);
  return `M${x0} ${y0}A${r1} ${r1} 0 ${large} 1 ${x1} ${y1}`
       + `L${x2} ${y2}A${r0} ${r0} 0 ${large} 0 ${x3} ${y3}Z`;
}

/**
 * Draw a donut. A single slice covering the ring needs two arcs.
 *
 * With opts.split and exactly two slices the ring is drawn as a head-to-head:
 * both slices start at the top, the first sweeping anticlockwise so it fills the
 * left half and the second clockwise so it fills the right. That puts each
 * side's colour on the side of the chart its label is on, which the plain
 * clockwise-from-top order gets backwards.
 */
function donut(svg, cx, cy, r0, r1, slices, onHover, opts) {
  const total = slices.reduce((sum, s) => sum + s.value, 0);
  if (!total) {
    svg.appendChild(el('circle', {cx, cy, r: r1, fill: 'none',
      stroke: 'var(--grid)', 'stroke-width': 1}));
    return;
  }
  const top = -Math.PI / 2;
  const split = !!(opts && opts.split) && slices.length === 2;
  let angle = top;
  slices.forEach((slice, i) => {
    if (!slice.value) return;
    const sweep = slice.value / total * Math.PI * 2;
    const full = sweep >= Math.PI * 2 - 1e-6;
    const a0 = split ? (i === 0 ? top - sweep : top) : angle;
    const a1 = split ? (i === 0 ? top : top + sweep) : angle + sweep;
    const path = el('path', {
      d: full
        ? arcPath(cx, cy, r0, r1, a0, a0 + Math.PI)
          + arcPath(cx, cy, r0, r1, a0 + Math.PI, a0 + Math.PI * 2)
        : arcPath(cx, cy, r0, r1, a0, a1),
      fill: slice.colour, 'fill-opacity': .85,
      stroke: 'var(--ground)', 'stroke-width': 1,
    });
    const title = document.createElementNS(SVGNS, 'title');
    title.textContent = `${slice.label}: ${slice.value.toLocaleString()} `
      + `(${(slice.value / total * 100).toFixed(1)}%)`;
    path.appendChild(title);
    path.style.cursor = 'pointer';
    path.onpointerenter = () => { path.setAttribute('fill-opacity', 1); onHover(slice); };
    path.onpointerleave = () => path.setAttribute('fill-opacity', .85);
    svg.appendChild(path);
    angle += sweep;
  });
}

function centreText(svg, cx, cy, big, small) {
  const a = el('text', {x: cx, y: cy - 2, 'text-anchor': 'middle', fill: 'var(--ink)',
    'font-family': 'Barlow Condensed, sans-serif', 'font-size': 34, 'font-weight': 600});
  a.textContent = big;
  svg.appendChild(a);
  const b = el('text', {x: cx, y: cy + 20, 'text-anchor': 'middle', fill: 'var(--ink-dim)',
    'font-family': 'IBM Plex Mono, monospace', 'font-size': 11});
  b.textContent = small;
  svg.appendChild(b);
}

function drawMilPies() {
  const svg = document.getElementById('milpies');
  svg.textContent = '';
  const legend = document.getElementById('millegend');
  legend.textContent = '';
  const readout = document.getElementById('milreadout');
  const date = milSave.value;
  document.getElementById('mildate').textContent = date;
  const noun = milMode === 'army' ? 'brigades' : 'ships';

  const raised = [groupTotal(sideA, date), groupTotal(sideB, date)];
  const standing = [groupStanding(sideA, date), groupStanding(sideB, date)];
  const mobs = [groupMob(sideA, date), groupMob(sideB, date)];
  const caps = [groupCap(sideA, date), groupCap(sideB, date)];
  // The cap counts brigades that do not exist yet, so they have no unit type to
  // be drawn as; they get a slice of their own, and the slices then still add
  // up to the headline -- standing + mobilized + unbuilt + remaining ceiling is
  // the cap plus the ceiling. Declared here with the other side arrays because
  // the labels under each donut read it well before the slices are built.
  const unbuilt = milPotential
    ? [0, 1].map(i => Math.max(0, caps[i] - standing[i])) : [0, 0];
  const mobilized = [groupMobilized(sideA, date), groupMobilized(sideB, date)];
  const totals = [sideTotal(sideA, date), sideTotal(sideB, date)];
  if (!sideA.length && !sideB.length) {
    const t = el('text', {x: 500, y: 200, 'text-anchor': 'middle', fill: '#C9AC80',
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 14});
    t.textContent = 'Pick at least one nation for a side.';
    svg.appendChild(t);
    readout.textContent = '';
    return;
  }

  const ratioText = totals[1] ? (totals[0] / totals[1]).toFixed(2) + '×' : '—';
  // Hulls are not interchangeable: five frigates are not a cruiser. Fleet power
  // is what a side's ships are worth in a fight, so it sits beside the count
  // rather than replacing it -- the two disagreeing is the interesting part.
  const powers = NAVAL && milMode === 'navy'
    ? [fleetPower(sideA, date, false), fleetPower(sideB, date, false)] : null;
  const heavyPowers = powers && torpedoesAbout(sideA.concat(sideB), date)
    ? [fleetPower(sideA, date, true), fleetPower(sideB, date, true)] : null;
  // The same fleets at the strength and experience the save records. Shown
  // under the design figure rather than instead of it, so a fleet somebody has
  // stopped paying for still appears at what it could be worth again.
  const nowPowers = powers
    ? [fleetPower(sideA, date, false, true), fleetPower(sideB, date, false, true)]
    : null;
  const powersDiffer = nowPowers && [0, 1].some(i =>
    Math.abs(nowPowers[i] - powers[i]) > Math.max(0.5, powers[i] * 0.005));
  const powerRatio = powers && powers[1]
    ? (powers[0] / powers[1]).toFixed(2) + '×' : '—';
  const powerBits = !powers ? ''
    : `<span><span class="rk">fleet power</span> `
      + `<b style="color:${SIDE_COLOUR[0]}">${fmtPower(powers[0])}</b>`
      + ` <span class="rk">v</span> `
      + `<b style="color:${SIDE_COLOUR[1]}">${fmtPower(powers[1])}</b></span>`
      + `<span><span class="rk">power ratio</span> <b>${powerRatio}</b></span>`
      + (powersDiffer ? `<span><span class="rk">at current strength</span> `
        + `<b>${fmtPower(nowPowers[0])}</b> <span class="rk">v</span> `
        + `<b>${fmtPower(nowPowers[1])}</b></span>` : '')
      + (heavyPowers ? `<span><span class="rk">vs heavy</span> `
        + `<b>${fmtPower(heavyPowers[0])}</b> <span class="rk">v</span> `
        + `<b>${fmtPower(heavyPowers[1])}</b></span>` : '');
  const mobOf = tags => tags.reduce((sum, t) =>
    sum + (((DATA.facts[date] || {})[t] || {}).mobilized_brigades || 0), 0);
  const mobBits = milMode === 'army'
    ? [sideA, sideB].map(mobilizedSide).filter(Boolean).join('') : '';
  function mobilizedSide(tags) {
    const n = mobOf(tags);
    if (!n) return '';
    return `<span><span class="rk">${sideLabel(tags)} mobilized</span> <b>${n.toLocaleString()}</b></span>`;
  }
  const split = milMode === 'army' && (milPotential ? (mobs[0] || mobs[1]) : (mobilized[0] || mobilized[1]))
    ? `<span><span class="rk">standing</span> <b>${standing[0].toLocaleString()}</b>`
      + ` <span class="rk">v</span> <b>${standing[1].toLocaleString()}</b></span>`
      + (milPotential && (caps[0] || caps[1])
          ? `<span title="The standing brigades each side's soldier pops can `
            + `support, never read below what it already has."><span `
            + `class="rk">brigade cap</span> `
            + `<b>${caps[0].toLocaleString()}</b> <span class="rk">v</span> `
            + `<b>${caps[1].toLocaleString()}</b></span>` : '')
      + `<span><span class="rk">${milPotential ? 'mob ceiling' : 'mobilized'}</span> `
      + `<b>${(milPotential ? mobs[0] : mobilized[0]).toLocaleString()}</b>`
      + ` <span class="rk">v</span> <b>${(milPotential ? mobs[1] : mobilized[1]).toLocaleString()}</b></span>`
    : '';
  const idle = `<span class="rk">left</span> <b style="color:${SIDE_COLOUR[0]}">`
    + `${totals[0].toLocaleString()}</b>`
    + `<span><span class="rk">right</span> <b style="color:${SIDE_COLOUR[1]}">`
    + `${totals[1].toLocaleString()}</b></span>`
    + `<span><span class="rk">ratio</span> <b>${ratioText}</b></span>` + split
    + powerBits
    + mobBits
    + `<span class="rk">${totals[0] + totals[1] ? '' : 'no ' + noun + ' at this save'}</span>`;
  const setIdle = () => readout.innerHTML = idle;

  if (milView === 'totals') {
    // One pie, one slice per side: the broad "who has more" view.
    const slices = [
      {label: sideLabel(sideA), value: totals[0], colour: SIDE_COLOUR[0], tags: sideA, side: 0},
      {label: sideLabel(sideB), value: totals[1], colour: SIDE_COLOUR[1], tags: sideB, side: 1},
    ];
    donut(svg, 500, 196, 84, 138, slices, slice => {
      const share = (totals[0] + totals[1])
        ? (slice.value / (totals[0] + totals[1]) * 100).toFixed(1) : '0.0';
      const parts = slice.tags.map(tag => {
        const n = sideTotal([tag], date);
        return `<span><span class="rk">${tag}</span> <b style="color:${colourFor(tag)}">`
             + `${n.toLocaleString()}</b></span>`;
      });
      readout.innerHTML = `<span class="rk">${slice.label}</span>`
        + `<span><b style="color:${slice.colour}">${slice.value.toLocaleString()}</b> `
        + `<span class="rk">${noun} (${share}% of both)</span></span>`
        + (slice.tags.length > 1 ? parts.join('') : '');
    }, {split: true});
    // The donut hole is only ~2x its inner radius wide, so the centre label
    // has to stay short -- "both sides" fits; tacking the noun and a
    // mobilization note on (as this used to) ran past the ring itself. That
    // detail moves to sit under each side's own number instead, where there
    // is room for it and it reads as "how this side's total breaks down"
    // rather than a caption on the aggregate.
    centreText(svg, 500, 196, (totals[0] + totals[1]).toLocaleString(), 'both sides');

    [[sideA, 0, 232], [sideB, 1, 768]].forEach(([tags, side, x]) => {
      const head = el('text', {x, y: 34, 'text-anchor': 'middle', fill: SIDE_COLOUR[side],
        'font-family': 'IBM Plex Mono, monospace', 'font-size': 13});
      head.textContent = sideLabel(tags);
      svg.appendChild(head);
      const val = el('text', {x, y: 82, 'text-anchor': 'middle', fill: 'var(--ink)',
        'font-family': 'Barlow Condensed, sans-serif', 'font-size': 40, 'font-weight': 600});
      val.textContent = totals[side].toLocaleString();
      svg.appendChild(val);
      const sub = el('text', {x, y: 104, 'text-anchor': 'middle', fill: 'var(--ink-dim)',
        'font-family': 'IBM Plex Mono, monospace', 'font-size': 11});
      sub.textContent = noun;
      svg.appendChild(sub);
      // A second line under each side's number only when there is something
      // to split it into -- a side with no mobilization ceiling (navy, or a
      // nation that can't mobilize) has nothing worth breaking out.
      if (milMode === 'army'
          && (milPotential ? (mobs[side] || unbuilt[side]) : mobilized[side])) {
        const breakdown = el('text', {x, y: 122, 'text-anchor': 'middle',
          fill: 'var(--ink-dim)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 10});
        breakdown.textContent = milPotential
          ? `${standing[side].toLocaleString()} standing `
            + (unbuilt[side] ? `+ ${unbuilt[side].toLocaleString()} unbuilt ` : '')
            + `+ ${mobs[side].toLocaleString()} mob ceiling`
          : `${standing[side].toLocaleString()} standing `
            + `+ ${mobilized[side].toLocaleString()} mobilized`;
        svg.appendChild(breakdown);
      }
      // The same slot under the navy's count carries what those hulls are
      // worth, which is the number that actually decides a battle.
      if (powers) {
        const worth = el('text', {x, y: 122, 'text-anchor': 'middle',
          fill: 'var(--brass)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 11});
        worth.textContent = `${fmtPower(powers[side])} fleet power`;
        svg.appendChild(worth);
        let line = 138;
        if (powersDiffer) {
          const now = el('text', {x, y: line, 'text-anchor': 'middle',
            fill: 'var(--ink-dim)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 10});
          const pct = powers[side]
            ? Math.round(100 * nowPowers[side] / powers[side]) : 100;
          now.textContent = `${fmtPower(nowPowers[side])} at current strength `
            + `(${pct}%)`;
          svg.appendChild(now);
          line += 15;
        }
        if (heavyPowers && heavyPowers[side] > powers[side] + 0.5) {
          const vs = el('text', {x, y: line, 'text-anchor': 'middle',
            fill: 'var(--ink-dim)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 10});
          vs.textContent = `${fmtPower(heavyPowers[side])} against heavy ships`;
          svg.appendChild(vs);
        }
      }
    });
    const ratio = el('text', {x: 500, y: 362, 'text-anchor': 'middle', fill: 'var(--brass)',
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 16, 'font-weight': 600});
    ratio.textContent = ratioText;
    svg.appendChild(ratio);
    const ratioLabel = el('text', {x: 500, y: 380, 'text-anchor': 'middle',
      fill: 'var(--ink-dim)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 10});
    ratioLabel.textContent = 'ratio';
    svg.appendChild(ratioLabel);

    slices.forEach(slice => {
      const item = document.createElement('span');
      item.className = 'slegend';
      item.innerHTML = `<i style="background:${slice.colour}"></i>${slice.label} `
        + `(${slice.value.toLocaleString()})`;
      legend.appendChild(item);
    });
  } else {
    // Two pies broken down by unit type, shared colour scale. The unit-type
    // counts already include every brigade a side has raised so far,
    // mobilized ones among them -- so the ceiling can only be added on top
    // as *remaining* headroom (ceiling minus what's mobilized already), and
    // only in Potential mode. Adding the full ceiling regardless of mode, as
    // this used to, double-counted a nation's already-mobilized brigades:
    // once inside its unit-type slices, again as part of "the ceiling".
    const counts = [groupCounts(sideA, date), groupCounts(sideB, date)];
    const remainingMob = milPotential
      ? [0, 1].map(i => Math.max(0, mobs[i] - mobilized[i])) : [0, 0];
    const present = milTypes().filter(t => counts.some(c => c[t]));
    const setType = type => {
      const parts = [0, 1].map(i => {
        const n = type === '__mob' ? remainingMob[i]
              : type === '__unbuilt' ? unbuilt[i] : (counts[i][type] || 0);
        const pct = totals[i] ? (n / totals[i] * 100).toFixed(1) : '0.0';
        return `<span><span class="rk">${i ? 'right' : 'left'}</span> `
             + `<b style="color:${SIDE_COLOUR[i]}">${n.toLocaleString()}</b> `
             + `<span class="rk">(${pct}%)</span></span>`;
      });
      const [x, y] = type === '__mob' ? remainingMob
                   : type === '__unbuilt' ? unbuilt
                   : [counts[0][type] || 0, counts[1][type] || 0];
      const r = y ? (x / y).toFixed(2) + '×' : (x ? '—' : '');
      const label = type === '__mob' ? 'still mobilizable'
                  : type === '__unbuilt' ? 'cap not yet raised' : gameName(type);
      // What one of these hulls is worth, side by side. The two sides can
      // differ on the same hull type: inventions upgrade guns and armour, so
      // one nation's cruiser is not another's.
      let worth = '';
      if (powers && type !== '__mob' && type !== '__unbuilt') {
        const each = [0, 1].map(i => {
          const per = sideCount[i] ? shipPowerOf(sideCount[i], date, type, false) : 0;
          return `<span><span class="rk">${i ? 'right' : 'left'} each</span> `
               + `<b style="color:${SIDE_COLOUR[i]}">${fmtPower(per)}</b> `
               + `<span class="rk">x${(counts[i][type] || 0).toLocaleString()} `
               + `= ${fmtPower(per * (counts[i][type] || 0))}</span></span>`;
        });
        worth = `<span class="rk">power</span>` + each.join('');
      }
      readout.innerHTML = `<span class="rk">${label}</span>` + parts.join('')
        + (r ? `<span><span class="rk">ratio</span> <b>${r}</b></span>` : '')
        + worth;
    };
    // A side is one nation or several. Power per hull belongs to a nation, so
    // the readout quotes the side's largest fleet rather than pretending a
    // coalition of nations on different technology shares one cruiser.
    const shipsOf = t => ((DATA.facts[date] || {})[t] || {}).ships || 0;
    const sideCount = [sideA, sideB].map(
      tags => tags.slice().sort((a, b) => shipsOf(b) - shipsOf(a))[0]);

    [[sideA, 0, 268], [sideB, 1, 732]].forEach(([tags, side, cx]) => {
      const head = el('text', {x: cx, y: 34, 'text-anchor': 'middle', fill: SIDE_COLOUR[side],
        'font-family': 'IBM Plex Mono, monospace', 'font-size': 13});
      head.textContent = sideLabel(tags);
      svg.appendChild(head);
      const slices = present.map(type => ({
        label: `${sideLabel(tags)} · ${gameName(type)}`, value: counts[side][type] || 0,
        colour: milColour(type), type,
      }));
      if (unbuilt[side]) slices.push({
        label: `${sideLabel(tags)} · cap not yet raised`, value: unbuilt[side],
        colour: CAP_COLOUR, type: '__unbuilt',
      });
      if (remainingMob[side]) slices.push({
        label: `${sideLabel(tags)} · still mobilizable`, value: remainingMob[side],
        colour: MOB_COLOUR, type: '__mob',
      });
      donut(svg, cx, 196, 74, 122, slices, slice => setType(slice.type));
      centreText(svg, cx, 196, totals[side].toLocaleString(), noun);
      if (powers) {
        const worth = el('text', {x: cx, y: 348, 'text-anchor': 'middle',
          fill: 'var(--brass)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 13});
        worth.textContent = fmtPower(powers[side]);
        svg.appendChild(worth);
        const cap = el('text', {x: cx, y: 364, 'text-anchor': 'middle',
          fill: 'var(--ink-dim)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 10});
        cap.textContent = 'fleet power';
        svg.appendChild(cap);
      }
    });

    const ratio = el('text', {x: 500, y: 190, 'text-anchor': 'middle', fill: 'var(--brass)',
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 15});
    ratio.textContent = ratioText;
    svg.appendChild(ratio);
    const ratioLabel = el('text', {x: 500, y: 208, 'text-anchor': 'middle',
      fill: 'var(--ink-dim)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 10});
    ratioLabel.textContent = 'ratio';
    svg.appendChild(ratioLabel);

    present.forEach(type => {
      const item = document.createElement('span');
      item.className = 'slegend';
      item.innerHTML = `<i style="background:${milColour(type)}"></i>${gameName(type)}`;
      item.style.cursor = 'pointer';
      item.onmouseenter = () => setType(type);
      legend.appendChild(item);
    });
    if (unbuilt[0] || unbuilt[1]) {
      const item = document.createElement('span');
      item.className = 'slegend';
      item.innerHTML = `<i style="background:${CAP_COLOUR}"></i>cap not yet raised`;
      item.style.cursor = 'pointer';
      item.onmouseenter = () => setType('__unbuilt');
      legend.appendChild(item);
    }
    if (remainingMob[0] || remainingMob[1]) {
      const item = document.createElement('span');
      item.className = 'slegend';
      item.innerHTML = `<i style="background:${MOB_COLOUR}"></i>still mobilizable`;
      item.style.cursor = 'pointer';
      item.onmouseenter = () => setType('__mob');
      legend.appendChild(item);
    }
  }

  svg.onpointerleave = setIdle;
  setIdle();
}

let militaryCountry = null;
const militaryLedgers = {};
const strengthValue = value => value == null ? '—'
  : typeof value === 'number' ? value.toLocaleString() : value;

function strengthDetails(sections, note) {
  const grid = document.createElement('div');
  grid.className = 'return-grid';
  sections.forEach(([title, entries]) => {
    const section = document.createElement('div');
    const heading = document.createElement('h3');
    const list = document.createElement('dl');
    heading.textContent = title;
    const shown = entries.length ? entries : [['No units recorded', '—']];
    shown.forEach(([label, value]) => {
      const line = document.createElement('div');
      const term = document.createElement('dt');
      const definition = document.createElement('dd');
      term.textContent = label;
      definition.textContent = strengthValue(value);
      line.append(term, definition);
      list.appendChild(line);
    });
    section.append(heading, list);
    grid.appendChild(section);
  });
  const help = document.createElement('p');
  help.className = 'note';
  help.textContent = note;
  return [grid, help];
}

// Use the report's embedded flags; a nation-colour swatch is the honest fallback.
function nationFlag(tag) {
  const src = flagSrc(tag);
  const flag = document.createElement(src ? 'img' : 'span');
  flag.className = 'military-flag' + (src ? '' : ' blank');
  if (src) { flag.src = src; flag.alt = ''; }
  else { flag.style.backgroundColor = colourFor(tag); flag.setAttribute('aria-hidden', 'true'); }
  return flag;
}

function nationIdentity(tag) {
  const identity = document.createElement('span'); identity.className = 'nation-identity';
  const name = document.createElement('span'); name.textContent = nameOf(tag);
  name.style.color = colourFor(tag);
  identity.append(nationFlag(tag),name);
  return identity;
}

function compareMilitaryNations(tag, rival, branch) {
  milSave.value = fleetSave.value;
  pickerA.set([tag]); pickerB.set([rival]);
  pickerA.refresh(); pickerB.refresh();
  setHeadBranch(branch);
  selectTab('tab-compare'); showCompareView('head');
  document.getElementById('compare-head-button').focus();
}

// Keep this a transparent shortlist, not an invented battle or diplomacy score.
// Candidates come from all nations present in this save, independent of filters.
function militaryRivalRows(tag, branch, metric, date) {
  const facts = DATA.facts[date] || {};
  const value = (t, key) => {
    const f = facts[t] || {};
    if (key === 'size') return branch === 'army' ? f.brigades || 0 : shipCount(t, date, '__all') || 0;
    if (key === 'tech') return f[branch + '_techs'] ?? null;
    if (key === 'power') {
      const stats = navalStats(t,date), counts = (DATA.ships[t] || {})[date] || {};
      return stats && Object.keys(counts).every(type => stats[type]) ? fleetPower([t],date,false,true) : null;
    }
    return f.mobilization_brigades ?? null;
  };
  const own = value(tag, 'size');
  const rows = Object.keys(facts).filter(t => t !== tag && value(t, 'size') > 0)
    .map(t => ({tag:t, size:value(t, 'size'), tech:value(t, 'tech'), mob:value(t, 'mob'), power:metric === 'power' ? value(t,'power') : null}));
  const key = metric === 'closest' ? 'size' : metric;
  return rows.filter(r => r[key] != null).sort((a,b) => {
    const order = metric === 'closest' ? Math.abs(a.size-own) - Math.abs(b.size-own) : b[key]-a[key];
    return order || b.size-a.size || a.tag.localeCompare(b.tag);
  }).slice(0,3);
}

function militaryRivals(tag, branch, date) {
  const box = document.createElement('div'); box.className = 'ib military-rivals';
  const title = document.createElement('div'); title.className = 'ibtitle';
  title.textContent = 'Who challenges ' + nameOf(tag) + '’s might?';
  const controls = document.createElement('div'); controls.className = 'controls';
  const label = document.createElement('label'); label.textContent = 'Scout rivals by ';
  const select = document.createElement('select'); select.setAttribute('aria-label', 'Rank potential rivals');
  [['closest','Closest in force size'], ['size',branch === 'army' ? 'Largest armies' : 'Largest navies'],
   ['tech',branch === 'army' ? 'Highest army technology' : 'Highest naval technology'],
   ...(branch === 'army' ? [['mob','Largest mobilization ceiling']] : [['power','Highest fleet power']])]
    .forEach(([value,text]) => select.add(new Option(text,value)));
  label.appendChild(select); controls.appendChild(label);
  const wrap = document.createElement('div'); wrap.className = 'tablewrap';
  const table = document.createElement('table'); table.className = 'rival-table'; wrap.appendChild(table);
  const note = document.createElement('p'); note.className = 'note';
  note.textContent = 'Three other nations at this save, ranked by the selected measure. Force size means '
    + (branch === 'army' ? 'fielded brigades' : 'ship count, not fighting power')
    + '. These are global strength comparisons, not geographic neighbours or confirmed enemies. Tech is researched technology count.';
  const draw = () => {
    table.replaceChildren();
    const head = table.createTHead().insertRow();
    ['Nation',branch === 'army' ? 'Brigades' : 'Ships','Tech',branch === 'army' ? 'Mob ceiling' : 'Power · est.',''].forEach(text => {
      const th = document.createElement('th'); th.scope = 'col'; th.textContent = text; head.appendChild(th);
    });
    const body = table.createTBody();
    const rows = militaryRivalRows(tag,branch,select.value,date);
    rows.forEach(r => {
      const tr = body.insertRow();
      const name = document.createElement('span'); name.className = 'rival-name'; name.style.color = colourFor(r.tag);
      name.append(nationFlag(r.tag), document.createTextNode(nameOf(r.tag))); tr.insertCell().appendChild(name);
      const own = (DATA.facts[date] || {})[tag] || {};
      const difference = (cell,value,baseline) => {
        cell.textContent = strengthValue(value);
        if (value == null || baseline == null) return;
        const delta = document.createElement('small'); delta.className = 'military-delta';
        const n = value-baseline;
        delta.textContent = n === 0 ? 'Equal to yours' : strengthValue(Math.abs(n))+(n > 0 ? ' more than yours' : ' fewer than yours');
        cell.appendChild(delta);
      };
      difference(tr.insertCell(),r.size,branch === 'army' ? own.brigades : shipCount(tag,date,'__all'));
      difference(tr.insertCell(),r.tech,own[branch+'_techs']);
      const stats = navalStats(r.tag,date), counts = (DATA.ships[r.tag] || {})[date] || {};
      const known = stats && Object.keys(counts).every(type => stats[type]);
      const measure = tr.insertCell();
      if (branch === 'army') difference(measure,r.mob,own.mobilization_brigades);
      else {
        measure.textContent = known ? fmtPower(fleetPower([r.tag],date,false,true)) : '—';
        const ownStats = navalStats(tag,date), ownCounts = (DATA.ships[tag] || {})[date] || {};
        if (known && ownStats && Object.keys(ownCounts).every(type => ownStats[type])) {
          const delta = document.createElement('small'); delta.className = 'military-delta';
          const n = fleetPower([r.tag],date,false,true)-fleetPower([tag],date,false,true);
          delta.textContent = n === 0 ? 'Equal to yours' : fmtPower(Math.abs(n))+(n > 0 ? ' above yours' : ' below yours');
          measure.appendChild(delta);
        }
      }
      const compare = document.createElement('button'); compare.textContent = 'Compare →';
      compare.setAttribute('aria-label', 'Compare ' + nameOf(tag) + ' with ' + nameOf(r.tag));
      compare.onclick = () => compareMilitaryNations(tag,r.tag,branch);
      tr.insertCell().appendChild(compare);
    });
    if (!rows.length) { const td = body.insertRow().insertCell(); td.colSpan = 5; td.textContent = 'No other nations with recorded forces for this measure.'; }
  };
  select.onchange = draw; draw();
  const help = militaryHelp(note.textContent);
  box.append(title,controls,wrap,help);
  return box;
}

function militaryHelp(text) {
  const help = document.createElement('details'); help.className = 'military-help';
  const summary = document.createElement('summary'); summary.textContent = 'How these figures are calculated';
  const body = document.createElement('p'); body.textContent = text;
  help.append(summary,body); return help;
}

function militaryInventory(row, branch, date) {
  const box = document.createElement('div'); box.className = 'ib military-inventory';
  const title = document.createElement('div'); title.className = 'ibtitle';
  title.textContent = branch === 'army' ? 'Fielded composition' : 'Hull inventory';
  const wrap = document.createElement('div'); wrap.className = 'tablewrap fit';
  const table = document.createElement('table');
  const head = table.createTHead().insertRow();
  const labels = ['Unit type','Count','Share', ...(branch === 'navy' ? ['Current power'] : [])];
  labels.forEach(label => { const th = document.createElement('th'); th.scope = 'col'; th.textContent = label; head.appendChild(th); });
  const counts = branch === 'army' ? (DATA.brigades[row.tag] || {})[date] || {} : row.counts;
  const total = Object.values(counts).reduce((sum,n) => sum+n,0);
  const stats = navalStats(row.tag,date), crew = ((DATA.crews || {})[row.tag] || {})[date] || {};
  const body = table.createTBody();
  Object.entries(counts).filter(([,count]) => count > 0).sort((a,b) => b[1]-a[1]).forEach(([type,count]) => {
    const tr = body.insertRow(); tr.insertCell().textContent = gameName(type);
    tr.insertCell().textContent = strengthValue(count);
    tr.insertCell().textContent = total ? (100*count/total).toFixed(1)+'%' : '—';
    if (branch === 'navy') tr.insertCell().textContent = stats?.[type]
      ? fmtPower(shipPower(stats[type],false)*(crew[type] ?? count)) : '—';
  });
  if (!body.rows.length) { const td = body.insertRow().insertCell(); td.colSpan = labels.length; td.textContent = 'No units recorded at this save.'; }
  wrap.appendChild(table); box.append(title,wrap); return box;
}

function militaryDossier(row, branch, sections, note) {
  const date = fleetSave.value, facts = (DATA.facts[date] || {})[row.tag] || {};
  const page = document.createElement('div'); page.className = 'military-country-page';
  const header = document.createElement('div'); header.className = 'military-country-header';
  const back = document.createElement('button'); back.id = 'military-back'; back.textContent = '← All countries';
  back.onclick = () => {
    const tag = militaryCountry; militaryCountry = null; refreshMilitaryCountry();
    const id = overviewBranch === 'army' ? 'miltable' : 'fleettable';
    [...document.querySelectorAll('#'+id+' .strength-row')].find(tr => tr.dataset.tag === tag)?.querySelector('button').focus();
  };
  const name = document.createElement('h2'); name.textContent = row.name; name.style.color = colourFor(row.tag);
  const stamp = document.createElement('span'); stamp.className = 'note'; stamp.textContent = date;
  const pageBtn = document.createElement('button'); pageBtn.type = 'button'; pageBtn.textContent = 'Country page →';
  pageBtn.onclick = () => openCountry(row.tag, date);
  header.append(back,nationFlag(row.tag),name,stamp,pageBtn);
  const strip = document.createElement('div'); strip.className = 'military-strength-strip';
  const metrics = branch === 'army'
    ? [['Fielded brigades',row.brigades],['Professional',row.regular_brigades],['Mobilized',row.mobilized_brigades],['Unbuilt capacity',row.cap_headroom],['Total potential · est.',row.total_military_potential]]
    : [['Ships',row.total],['Heavy hulls',row.heavy],['Other hulls',row.other],['Current power · est.',row.power == null ? null : fmtPower(row.power)],['Full-strength power',row.design == null ? null : fmtPower(row.design)]];
  metrics.forEach(([label,value]) => {
    const tile = document.createElement('div'), caption = document.createElement('div'), number = document.createElement('div');
    caption.className = 'tb-label'; caption.textContent = label;
    number.className = 'military-stat'; number.textContent = strengthValue(value); tile.append(caption,number); strip.appendChild(tile);
  });
  const main = document.createElement('div'); main.className = 'military-country-body';
  const capacity = document.createElement('div'); capacity.className = 'ib military-capacity';
  const title = document.createElement('div'); title.className = 'ibtitle';
  title.textContent = branch === 'army' ? 'Recruitment & mobilization' : 'Fleet capability';
  const content = document.createElement('div'); content.className = 'military-capacity-content';
  const entries = branch === 'army' ? [[sections[0][0],sections[0][1].filter(([label]) => !['Unbuilt capacity','Total potential (estimate)'].includes(label))],sections[1]]
    : [['Naval establishment',[['Naval technologies',facts.navy_techs ?? null],['Current power',row.power == null ? null : fmtPower(row.power)],['Full-strength power',row.design == null ? null : fmtPower(row.design)]]]];
  content.append(...strengthDetails(entries,''));
  if (branch === 'army') {
    const tech = document.createElement('p'); tech.className = 'note'; tech.textContent = 'Army technologies researched: '+strengthValue(facts.army_techs);
    content.appendChild(tech);
  }
  content.appendChild(militaryHelp(note)); capacity.append(title,content);
  const forces = document.createElement('div'); forces.className = 'military-forces-column';
  forces.append(militaryInventory(row,branch,date),militaryRivals(row.tag,branch,date));
  main.append(forces,capacity);
  const history = document.createElement('section'); history.className = 'military-composition-history';
  const heading = document.createElement('h2');
  heading.textContent = branch === 'army' ? 'Army composition over time' : 'Fleet composition over time';
  const figure = document.createElement('figure');
  const svg = document.createElementNS(SVGNS,'svg'); svg.id = 'military-composition';
  svg.setAttribute('viewBox','0 0 1000 360'); svg.setAttribute('role','img');
  svg.setAttribute('aria-label',nameOf(row.tag)+' · '+heading.textContent);
  figure.appendChild(svg);
  const legend = document.createElement('div'); legend.id = 'military-composition-legend'; legend.className = 'stackwrap';
  const hint = document.createElement('p'); hint.className = 'note';
  hint.textContent = 'Full campaign history for this country. Each bar uses the last save of that year. Hover a band for its '+(branch === 'army' ? 'brigade' : 'ship')+' count.';
  history.append(heading,figure,legend,hint);
  page.append(header,strip,main,history);
  return page;
}

function refreshMilitaryCountry() {
  const host = document.getElementById('military-country');
  const ledger = militaryLedgers[overviewBranch];
  const row = ledger?.rows.find(row => row.tag === militaryCountry);
  if (militaryCountry && !row) militaryCountry = null;
  document.getElementById('military-browse').hidden = !!militaryCountry;
  document.getElementById('miloverview').classList.toggle('country-open',!!militaryCountry);
  host.hidden = !militaryCountry;
  host.replaceChildren();
  if (row) {
    host.appendChild(militaryDossier(row,overviewBranch,ledger.sections(row),ledger.note));
    const army = overviewBranch === 'army';
    stackedBars('military-composition','military-composition-legend',
      (army ? DATA.brigades : DATA.ships)[row.tag] || {},
      army ? DATA.regimentTypes : DATA.shipTypes,
      row.name+' has no '+(army ? 'brigades' : 'ships')+' in these saves.');
  }
}

// Preserve the selected country while rebuilding either branch at a new save.
// Native buttons provide keyboard activation without making every cell focusable.
function renderStrengthLedger(id, cols, rows, state, sections, note) {
  const branch = id === 'miltable' ? 'army' : 'navy';
  militaryLedgers[branch] = {rows, sections, note};
  if (branch === overviewBranch) refreshMilitaryCountry();
  const table = document.getElementById(id);
  const head = table.querySelector('thead tr'), body = table.querySelector('tbody');
  head.replaceChildren(); body.replaceChildren();
  cols.forEach((col, index) => {
    const th = document.createElement('th');
    th.scope = 'col';
    th.setAttribute('aria-sort', state.key === col.key
      ? (state.dir < 0 ? 'descending' : 'ascending') : 'none');
    const button = document.createElement('button');
    button.textContent = col.label;
    button.onclick = () => {
      state.dir = state.key === col.key ? -state.dir : -1;
      state.key = col.key;
      renderStrengthLedger(id, cols, rows, state, sections, note);
      head.children[index].querySelector('button').focus();
    };
    th.appendChild(button); head.appendChild(th);
  });
  const ordered = [...rows].sort((a, b) => {
    const x = a[state.key], y = b[state.key];
    if (x == null || y == null) return x == null ? (y == null ? 0 : 1) : -1;
    return state.dir * (typeof x === 'string' ? x.localeCompare(y) : x - y);
  });
  ordered.forEach(row => {
    const tr = document.createElement('tr');
    tr.className = 'strength-row'; tr.dataset.tag = row.tag;
    cols.forEach((col, index) => {
      const td = document.createElement('td');
      if (index === 0) {
        const button = document.createElement('button');
        button.className = 'nation-toggle';
        const arrow = document.createElement('span'); arrow.setAttribute('aria-hidden','true');
        const name = document.createElement('span'); name.textContent = row.name; name.style.color = colourFor(row.tag);
        button.append(arrow,nationFlag(row.tag),name);
        arrow.textContent = '▸';
        button.setAttribute('aria-controls','military-country');
        tr.onclick = () => {
          militaryCountry = row.tag; refreshMilitaryCountry();
          document.getElementById('military-back').focus();
        };
        td.appendChild(button);
      } else {
        const value = row[col.key];
        td.textContent = col.fmt ? col.fmt(value) : strengthValue(value);
      }
      tr.appendChild(td);
    });
    body.appendChild(tr);
  });
  if (!rows.length) {
    const tr = document.createElement('tr'), td = document.createElement('td');
    td.colSpan = cols.length;
    td.textContent = 'Select nations to view their strength returns.';
    tr.appendChild(td); body.appendChild(tr);
  }
}

const milState = {key: 'brigades', dir: -1};
function drawMilTable() {
  const date = fleetSave.value;
  const facts = DATA.facts[date] || {};
  const usedReg = DATA.regimentTypes;
  const cols = [
    {key:'name', label:'Nation'},
    {key:'brigades', label:'Fielded brigades'},
    {key:'regular_brigades', label:'Professional'},
    {key:'mobilized_brigades', label:'Mobilized'},
    {key:'cap_headroom', label:'Unbuilt capacity'},
  ];
  const rows = milTags.map(tag => {
    const f = facts[tag] || {};
    const at = (DATA.brigades[tag] || {})[date] || {};
    const soldiers = ((DATA.pops[tag] || {})[date] || {}).soldiers || 0;
    const row = {
      tag, name: nameOf(tag),
      brigades: f.brigades || 0,
      regular_brigades: f.regular_brigades || 0,
      mobilized_brigades: f.mobilized_brigades || 0,
      mobilizing: f.mobilizing || 0,
      mobilization_brigades: f.mobilization_brigades || 0,
      brigade_cap: f.brigade_cap || 0,
      cap_headroom: Math.max(0, (f.brigade_cap || 0) - (f.regular_brigades || 0)),
      total_military_potential: (f.brigade_cap || 0)
                              + (f.mobilization_brigades || 0),
      mobilisation_size: f.mobilisation_size || 0,
      mobilization_pool: f.mobilization_pool || 0,
      ships: f.ships || 0,
      soldiers,
      soldier_pct: f.total_pop ? soldiers / f.total_pop * 100 : 0,
      noncol_soldier_pct: f.total_pop
        ? (f.soldiers_noncolonial || 0) / f.total_pop * 100 : 0,
    };
    usedReg.forEach(rt => row[rt] = at[rt] || 0);
    return row;
  });
  renderStrengthLedger('miltable', cols, rows, milState, row => [
    ['Recruitment potential', [
      ['Professional brigade cap', row.brigade_cap], ['Unbuilt capacity', row.cap_headroom],
      ['Mobilization ceiling (estimate)', row.mobilization_brigades], ['Mobilization queued', row.mobilizing],
      ['Total potential (estimate)', row.total_military_potential]]],
    ['Recruitment base', [['Soldier population', row.soldiers], ['Soldier share', row.soldier_pct.toFixed(2) + '%'],
      ['Non-colonial soldier share', row.noncol_soldier_pct.toFixed(2) + '%'],
      ['Mobilizable population', row.mobilization_pool], ['Mobilization rate', (row.mobilisation_size * 100).toFixed(2) + '%']]],
    ['Fielded composition', usedReg.filter(type => row[type]).map(type => [gameName(type), row[type]])],
  ], 'Potential combines the professional brigade cap and population-based mobilization ceiling. Mobilized brigades are already included in that ceiling; it is not the remaining in-game mobilization count.');
}

/* =============== FLEETS =============== */

const shipSel = document.getElementById('shiptype');
[['__all', 'All ships'],
 ...[...DATA.shipTypes].sort(byGameName).map(s => [s, gameName(s)])].forEach(([v, label]) => {
  const o = document.createElement('option'); o.value = v; o.textContent = label;
  shipSel.appendChild(o);
});
shipSel.onchange = drawChart;

const shipCount = (tag, date, type) => {
  const at = (DATA.ships[tag] || {})[date];
  if (!at) return undefined;
  if (type === '__all') return Object.values(at).reduce((a, b) => a + b, 0);
  return at[type];
};

function drawFleetChart() {
  const type = shipSel.value;
  document.getElementById('chart-title').textContent = (type === '__all' ? 'Ships' : gameName(type)) + ' over time';
  document.getElementById('chart').setAttribute('aria-label', document.getElementById('chart-title').textContent + ' by nation');
  const shown = DATA.tags.filter(t => natTags.includes(t));
  const series = shown.map(tag => ({
    name: tag, colour: colourFor(tag),
    pts: DATA.dates.map((d, i) => [years[i], shipCount(tag, d, type)])
                   .filter(p => p[1] !== undefined),
  }));
  /* A hull nobody had before 1882 spent two thirds of this chart as empty
     floor, with the years that actually had ships crushed into the last
     third. The axis starts where the first one was launched and stops where
     the last one was still afloat, so the span the hull existed for is the
     span the chart draws. Doing it off the plotted points rather than off a
     date in the tech tree also covers the other end: a hull every navy has
     since scrapped stops the axis there instead of trailing off flat. */
  const seen = [].concat(...series.map(x => x.pts.map(pt => pt[0])));
  const lo = seen.length ? Math.min(...seen) : xMin;
  const hi = seen.length ? Math.max(...seen) : xMax;
  // No padding either side: the first reading sits on the vertical axis and
  // the last on the right edge, the way it does on every other chart here.
  const a = lo, b = hi;
  const xOf = y => M.l + (b === a ? 0.5 : (y - a) / (b - a)) * (W - M.l - M.r);
  plot(document.getElementById('chart'), {
    series,
    xOf, xTicks: yearTicks(a, b),
    hoverXs: saveHovers.filter(h => h.v >= a && h.v <= b),
    fmt: fmtCount, log: logScale, markers: true,
    readout: document.getElementById('readout'),
    idle: 'Hover the plot to read fleet sizes at a date.',
    emptyMsg: shown.length ? 'No ships of this type in these saves.' : 'Select a nation.',
  });
  const note = document.getElementById('fleetspan');
  const whole = !seen.length || (lo <= years[0] && hi >= years[years.length - 1]);
  note.hidden = whole;
  if (!whole) {
    const at = v => DATA.dates[years.indexOf(v)] || '';
    // Mods name hulls, so the article cannot be baked into the sentence.
    const name = type === '__all' ? 'ship' : gameName(type);
    const one = (/^[aeiou]/i.test(name) ? 'an ' : 'a ') + name;
    note.textContent = lo === hi
      ? `The ${at(lo)} save is the only one with ${one} in it.`
      : `Nobody in these saves held ${one} outside `
        + `${at(lo)} – ${at(hi)}, so the chart stops there.`;
  }
}

const fleetState = {key: 'total', dir: -1};
function drawFleetTable() {
  const date = fleetSave.value;
  const cols = [{key:'name', label:'Nation'}, {key:'total', label:'Ships'},
    {key:'heavy', label:'Heavy hulls'}, {key:'other', label:'Other hulls'},
    {key:'power', label:'Current power · est.', fmt: v => v == null ? '—' : fmtPower(v)}];
  const rows = milTags.map(tag => {
    const counts = (DATA.ships[tag] || {})[date] || {};
    const stats = navalStats(tag, date);
    const known = stats && Object.keys(counts).every(type => stats[type]);
    const total = shipCount(tag, date, '__all') || 0;
    const heavy = known ? Object.entries(counts).reduce((n, [type, count]) => n + (stats[type].heavy ? count : 0), 0) : null;
    return {tag, name:nameOf(tag), total, heavy, other:known ? total - heavy : null,
      power:known ? fleetPower([tag], date, false, true) : null,
      design:known ? fleetPower([tag], date, false, false) : null, counts};
  });
  renderStrengthLedger('fleettable', cols, rows, fleetState, row => [
    ['Fleet estimates', [['Current power', row.power == null ? 'Unavailable' : fmtPower(row.power)],
      ['Full-strength power', row.design == null ? 'Unavailable' : fmtPower(row.design)]]],
    ['Hull inventory', Object.entries(row.counts).filter(([,n]) => n).map(([type,n]) => [gameName(type),n])],
  ], 'Power estimates use hull and gun statistics. Current power incorporates recorded strength and experience where available, otherwise full-strength hull counts. These are comparative estimates, not predicted battle outcomes.');
}

/* One bar per save is one bar per year while a campaign is saved by hand, and
   a thicket the moment it is saved every month: nine hundred columns four
   pixels wide with their totals printed over each other. A year is the unit
   anyone reads a population by, so these charts keep the last save in each
   year and drop the rest. The run has the same shape and the bars have room
   to be labelled. */
const YEAR_DATES = (() => {
  const last = new Map();
  DATA.dates.forEach(d => last.set(d.split('.')[0], d));
  return [...last.values()];
})();

/* Which bars can carry a label without colliding with the one before: greedy
   from the left, and the final bar always gets one, since a chart whose last
   column is unlabelled asks the reader to count. Anything the greedy pass put
   too close to that final label gives way to it. */
function labelSlots(xs, gap) {
  const keep = [];
  for (let i = 0; i < xs.length - 1; i++)
    if (!keep.length || xs[i] - xs[keep[keep.length - 1]] >= gap) keep.push(i);
  if (xs.length) {
    while (keep.length && xs[xs.length - 1] - xs[keep[keep.length - 1]] < gap) keep.pop();
    keep.push(xs.length - 1);
  }
  return new Set(keep);
}

function stackedBars(svgId, legendId, byDate, keys, emptyMsg, populationTag = null, scopeTotals = null, filter = null) {
  const svg = document.getElementById(svgId);
  svg.textContent = '';
  const legend = document.getElementById(legendId);
  legend.textContent = '';
  const NW = 1000, NH = 360, NM = {t: 16, r: 20, b: 38, l: 70};
  const dates = YEAR_DATES;
  const available = keys.filter(k => dates.some(d => (byDate[d] || {})[k]));
  const used = filter?.key ? available.filter(k => k === filter.key) : available;
  const fullTotals = dates.map(d => available.reduce((sum, k) => sum + (byDate[d]?.[k] || 0), 0));
  const totals = dates.map(d =>
    used.reduce((s, k) => s + ((byDate[d] || {})[k] || 0), 0));
  const peak = Math.max(1, ...totals);

  if (!used.length) {
    const t = el('text', {x: NW/2, y: NH/2, 'text-anchor': 'middle', fill: '#C9AC80',
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 14});
    t.textContent = emptyMsg;
    svg.appendChild(t);
    return;
  }

  const axis = el('g', {class: 'axis'});
  niceTicks(0, peak, 5).forEach(tick => {
    const y = NM.t + (1 - tick / peak) * (NH - NM.t - NM.b);
    axis.appendChild(el('line', {x1: NM.l, x2: NW - NM.r, y1: y, y2: y, class: 'gridline'}));
    const label = el('text', {x: NM.l - 9, y: y + 3.5, 'text-anchor': 'end'});
    label.textContent = fmtCount(tick);
    axis.appendChild(label);
  });
  axis.appendChild(el('line', {x1: NM.l, x2: NW - NM.r, y1: NH - NM.b, y2: NH - NM.b, class: 'axisline'}));
  svg.appendChild(axis);

  const slot = (NW - NM.l - NM.r) / dates.length;
  const barW = Math.min(56, slot * 0.62);
  const mids = dates.map((d, i) => NM.l + slot * (i + 0.5));
  const yearSlots = labelSlots(mids, 30);
  const totalSlots = labelSlots(mids, 42);
  dates.forEach((d, i) => {
    const x = mids[i] - barW / 2;
    let y = NH - NM.b;
    used.forEach((k, si) => {
      const count = (byDate[d] || {})[k] || 0;
      if (!count) return;
      const h = count / peak * (NH - NM.t - NM.b);
      y -= h;
      const rect = el('rect', {x, y, width: barW, height: h,
        fill: seriesColour(populationTag ? DATA.popTypes.indexOf(k) : si), 'fill-opacity': .82,
        stroke: 'var(--ground)', 'stroke-width': .5});
      const title = document.createElementNS(SVGNS, 'title');
      title.textContent = `${d} · ${gameName(k)}: ${count.toLocaleString()}`;
      if (populationTag) {
        const total = scopeTotals ? scopeTotals[d] : DATA.facts[d]?.[populationTag]?.total_pop ?? fullTotals[i];
        title.textContent += total > 0 ? ` · ${(100 * count / total).toFixed(1)}% of ${scopeTotals ? "state" : "country"} population` : '';
      }
      rect.appendChild(title);
      if (filter) {
        rect.dataset.popType = k; rect.dataset.date = d;
        rect.setAttribute('tabindex', '0'); rect.setAttribute('role', 'button');
        rect.setAttribute('aria-pressed', filter.key === k);
        rect.setAttribute('aria-label', title.textContent + (filter.key === k ? '. Show all pop types.' : '. Show only this pop type.'));
        const select = () => filter.onSelect(filter.key === k ? null : k, k, d);
        rect.onclick = select;
        rect.onkeydown = event => {
          if (event.key === 'Enter' || event.key === ' ') { event.preventDefault(); select(); }
        };
      }
      svg.appendChild(rect);
    });
    const mk = (txt, yy, size, fill) => {
      const t = el('text', {x: mids[i], y: yy, 'text-anchor': 'middle'});
      t.setAttribute('font-family', 'IBM Plex Mono, monospace');
      t.setAttribute('font-size', size); t.setAttribute('fill', fill);
      t.textContent = txt; svg.appendChild(t);
    };
    if (yearSlots.has(i)) mk(d.split('.')[0], NH - NM.b + 17, 10, '#C9AC80');
    if (totals[i] && totalSlots.has(i)) mk(fmtCount(totals[i]), y - 6, 10.5, '#F4E7CC');
  });

  available.forEach((k, si) => {
    const item = document.createElement('span');
    item.className = 'slegend';
    item.innerHTML = `<i style="background:${seriesColour(populationTag ? DATA.popTypes.indexOf(k) : si)}"></i>${gameName(k)}`;
    legend.appendChild(item);
  });
}

let focusedPopType = null;
function populationHistory(byDate, keys, emptyMsg, tag, totals = null) {
  if (focusedPopType && !YEAR_DATES.some(d => byDate[d]?.[focusedPopType])) focusedPopType = null;
  const svg = document.getElementById('popchart');
  svg.setAttribute('aria-label', focusedPopType ? gameName(focusedPopType) + ' population over time' : 'Pop sizes by type over time');
  stackedBars('popchart', 'poplegend', byDate, keys, emptyMsg, tag, totals, {
    key: focusedPopType,
    onSelect: (key, clicked, date) => {
      focusedPopType = key;
      populationHistory(byDate, keys, emptyMsg, tag, totals);
      const bars = [...svg.querySelectorAll('rect[data-pop-type]')];
      bars.find(bar => bar.dataset.popType === clicked && bar.dataset.date === date)?.focus({preventScroll:true});
    },
  });
}

/* =============== POPS =============== */
const popSave = document.getElementById('popsave');
DATA.dates.forEach(d => {
  const o = document.createElement('option'); o.value = d; o.textContent = d;
  popSave.appendChild(o);
});
popSave.value = DATA.lastDate;
popSave.onchange = () => { drawPopTable(); refreshPopulation(); };

let popShare = false;
const popShareBtn = document.getElementById('popshare');
popShareBtn.onclick = () => {
  popShare = !popShare;
  popShareBtn.setAttribute('aria-pressed', popShare);
  popShareBtn.textContent = popShare ? 'Shares' : 'Counts';
  drawPopTable();
};

const popState = {key: 'total', dir: -1};
function drawPopTable() {
  const date = popSave.value;
  document.getElementById('popdate').textContent = date;
  const facts = DATA.facts[date] || {};
  const used = DATA.popTypes.filter(pt =>
    DATA.tags.some(t => ((DATA.pops[t] || {})[date] || {})[pt]));
  const cell = (v, row) => {
    if (!v) return popShare ? '—' : '0';
    return popShare ? (v / row.total * 100).toFixed(1) + '%' : v.toLocaleString();
  };
  const cols = [
    {key: 'tag', label: 'Tag', colour: r => colourFor(r.tag)},
    {key: 'name', label: 'Nation', render: r => nationIdentity(r.tag)},
    {key: 'total', label: 'Total pop', fmt: v => v.toLocaleString()},
    {key: 'home', label: 'Excl. colonies', fmt: v => v.toLocaleString(),
     title: 'People living in the nation\u2019s own states, with its colonies and protectorates left out.'},
    {key: 'accepted_pct', label: 'Accepted', fmt: v => v.toFixed(1) + '%'},
    /* The nation's own states, not its empire. A colony's pops are in the
       national average and drag it down without saying anything about the
       metropole -- Britain reads 52.5% with India in the figure and rather
       higher without. The column keeps the plain name because this is the
       reading somebody means by "how literate is this country"; the whole-
       empire figure is still on the chart above, as Average literacy. */
    {key: 'avg_literacy_stated', label: 'Literacy',
     fmt: v => (v * 100).toFixed(1) + '%',
     title: 'Literacy across the pops in this nation\u2019s own states, with '
          + 'its colonies left out. The same states the soldier counts use, so '
          + 'the two agree about what counts as our own. Average literacy on '
          + 'the chart above is the whole empire.'},
    {key: 'avg_militancy', label: 'Mil', fmt: v => v.toFixed(2)},
    {key: 'avg_consciousness', label: 'Con', fmt: v => v.toFixed(2)},
    ...used.map(pt => ({key: pt, label: gameName(pt), fmt: cell})),
  ];
  const rows = DATA.tags.map(tag => {
    const at = (DATA.pops[tag] || {})[date] || {};
    const f = facts[tag] || {};
    const row = {
      tag, name: nameOf(tag),
      total: f.total_pop || 0,
      home: f.pop_noncolonial == null ? f.total_pop || 0 : f.pop_noncolonial,
      accepted_pct: f.accepted_pct || 0,
      avg_literacy_stated: f.avg_literacy_stated || 0,
      avg_militancy: f.avg_militancy || 0,
      avg_consciousness: f.avg_consciousness || 0,
    };
    used.forEach(pt => row[pt] = at[pt] || 0);
    return row;
  }).filter(r => r.total > 0 && populationMatches(r.tag));
  renderTable(document.getElementById('poptable'), cols, rows, popState,
              row => openPopulationCountry(row.tag));
  filterPopulationTable();
}

const culSel = document.getElementById('cultagsel');
DATA.tags.forEach(t => {
  const o = document.createElement('option'); o.value = t;
  o.textContent = nameOf(t) === t ? t : `${t} · ${nameOf(t)}`;
  culSel.appendChild(o);
});
culSel.value = largestBy('total_pop');
const culLimit = () => limitSelect(culSel, tagsAt(popSave.value),
                                   biggestAt(popSave.value, 'total_pop', 1)[0]);
culLimit();
culSel.onchange = drawCultureTable;

const culState = {key: 'size', dir: -1};
function drawCultureTable() {
  const tag = culSel.value, date = popSave.value;
  document.getElementById('cultag').textContent =
    (nameOf(tag) === tag ? tag : `${tag} · ${nameOf(tag)}`) + ' at ' + date;
  const list = ((DATA.cultures[tag] || {})[date]) || [];
  const total = list.reduce((s, c) => s + c[1], 0);
  const rows = list.map(([culture, size, accepted]) => ({
    culture: cultureName(culture), key: culture, size, accepted,
    share: total ? size / total * 100 : 0,
  }));
  const cols = [
    {key: 'culture', label: 'Culture'},
    {key: 'size', label: 'People', fmt: v => v.toLocaleString()},
    {key: 'share', label: 'Share', fmt: v => v.toFixed(1) + '%'},
    {key: 'accepted', label: 'Accepted', fmt: v => v ? 'yes' : '—',
     cls: r => r.accepted ? 'up' : 'down'},
  ];
  renderTable(document.getElementById('cultable'), cols, rows, culState);
}

const popTag = document.getElementById('poptag');
DATA.tags.forEach(t => {
  const o = document.createElement('option'); o.value = t;
  o.textContent = nameOf(t) === t ? t : `${t} · ${nameOf(t)}`;
  popTag.appendChild(o);
});
popTag.value = largestBy('total_pop');
popTag.onchange = () => drawPopChart();

const drawPopChart = () => populationHistory(
  DATA.pops[popTag.value] || {}, DATA.popTypes,
  nameOf(popTag.value) + ' has no pops in these saves.', popTag.value);

/* =============== MARKET =============== */
const PD = DATA.priceDates, PY = DATA.priceYears;
let goodsOn = [];
let priceLog = false, priceIndex = false;

const pxMin = PY.length ? Math.min(...PY) : 0, pxMax = PY.length ? Math.max(...PY) : 1;
const pxOf = y => M.l + (pxMax === pxMin ? 0 : (y - pxMin) / (pxMax - pxMin)) * (W - M.l - M.r);

const topMovers = n => [...DATA.goods]
  .filter(g => DATA.movement[g] > 0)
  .sort((a, b) => DATA.movement[b] - DATA.movement[a])
  .slice(0, n);

const goodsPicker = makePicker(document.getElementById('pick-goods'), {
  items: [...DATA.goods].sort(byGameName),
  labelFor: g => gameName(g),
  subLabelFor: g => DATA.categoryLabels[DATA.goodCategory[g]] || DATA.goodCategory[g] || '',
  colourFor: goodColour,
  selected: [],
  noun: 'goods',
  presets: [
    ['Military', () => DATA.goods.filter(g => DATA.goodCategory[g] === 'military')],
    ['Industrial', () => DATA.goods.filter(g => DATA.goodCategory[g] === 'industrial')],
    ['Raw', () => DATA.goods.filter(g => DATA.goodCategory[g] === 'raw')],
    ['Consumer', () => DATA.goods.filter(g => DATA.goodCategory[g] === 'consumer')],
    ['None', () => []],
  ],
  onChange: sel => { goodsOn = sel; drawPrices(); },
});
document.getElementById('topmovers').onclick = () => goodsPicker.set(topMovers(6));

const pscale = document.getElementById('pscale');
pscale.onclick = () => {
  priceLog = !priceLog;
  pscale.setAttribute('aria-pressed', priceLog);
  pscale.textContent = priceLog ? 'Logarithmic' : 'Linear';
  drawPrices();
};
const pindex = document.getElementById('pindex');
pindex.onclick = () => {
  priceIndex = !priceIndex;
  pindex.setAttribute('aria-pressed', priceIndex);
  pindex.textContent = priceIndex ? 'Indexed (=100)' : 'Absolute';
  drawPrices();
};

function priceSeries(good) {
  const by = DATA.prices[good] || [];
  const pts = [];
  let base = null;
  for (let i = 0; i < PD.length; i++) {
    let v = by[i];
    if (v == null) continue;
    if (priceIndex) {
      if (base === null) { base = v; if (!base) continue; }
      v = v / base * 100;
    }
    pts.push([PY[i], v]);
  }
  return pts;
}

function drawPrices() {
  const note = document.getElementById('pricenote');
  const shown = DATA.goods.filter(g => goodsOn.includes(g));
  plot(document.getElementById('pricechart'), {
    series: shown.map(g => ({name: gameName(g), colour: goodColour(g),
                             pts: priceSeries(g)})),
    xOf: pxOf, xTicks: yearTicks(pxMin, pxMax),
    hoverXs: PD.map((d, i) => ({v: PY[i], label: d})),
    fmt: v => priceIndex ? Math.round(v).toString() : (v >= 10 ? v.toFixed(0) : v.toFixed(2)),
    log: priceLog, thin: true, baseline: priceIndex ? 100 : null,
    zeroFloor: !priceIndex,
    readout: document.getElementById('pricereadout'),
    idle: 'Hover the plot to read prices at a date.',
    emptyMsg: PD.length ? 'Select a good, or press Top movers.' : 'No price data in these saves.',
  });

  const flat = DATA.goods.filter(g => DATA.movement[g] === 0).length;
  note.textContent = PD.length
    ? `${PD.length} dated readings across ${DATA.goods.length} goods.`
      + (flat ? ` ${flat} never moved in this span, so they are undiscovered or untraded.` : '')
    : '';
}

/* A good that records no sale in any save is not traded on the market at all.
   Precious metal is the standing example: the engine turns it straight into
   money at the mint rather than putting it up for sale, so its supply is real
   and its sales are always nil. Reading that as "100% unsold, for ever" would
   put it at the top of every glut list and say nothing. */
const NEVER_SOLD = new Set(DATA.goods.filter(g =>
  DATA.snapshotDates.every(d => !(((DATA.snapshot[d] || {})[g]) || {}).actual_sold)));
const unsoldShare = (good, snap) =>
  (!snap || !snap.supply || NEVER_SOLD.has(good)) ? null
    : Math.max(0, (snap.supply - snap.actual_sold) / snap.supply * 100);

const snapSel = document.getElementById('snapsel');
DATA.snapshotDates.forEach(d => {
  const o = document.createElement('option'); o.value = d; o.textContent = d;
  snapSel.appendChild(o);
});
if (DATA.snapshotDates.length)
  snapSel.value = DATA.snapshotDates[DATA.snapshotDates.length - 1];
snapSel.onchange = drawMarketTable;

const MARKET_COLS = [
  {key: 'good', label: 'Good', fmt: gameName, sortBy: r => gameName(r.good),
   colour: r => goodColour(r.good)},
  {key: 'category', label: 'Category'},
  {key: 'price', label: 'Price', fmt: v => v.toFixed(2)},
  {key: 'base', label: 'Base', fmt: v => v == null ? '—' : v.toFixed(2),
   title: "The good's base cost from the mod's common/goods.txt"},
  {key: 'vsBase', label: 'vs base',
   fmt: v => v == null ? '—' : (v >= 0 ? '+' : '') + v.toFixed(0) + '%',
   title: 'How far the world price sits above or below that base cost',
   cls: r => r.vsBase == null ? '' : r.vsBase > 1 ? 'up' : r.vsBase < -1 ? 'down' : ''},
  {key: 'change', label: 'Change',
   fmt: v => (v >= 0 ? '+' : '') + v.toFixed(1) + '%',
   cls: r => r.change > 0.05 ? 'up' : r.change < -0.05 ? 'down' : ''},
  {key: 'supply', label: 'Supply', fmt: fmtCount},
  {key: 'demand', label: 'Demand', fmt: fmtCount},
  {key: 'actual_sold', label: 'Sold', fmt: fmtCount},
  {key: 'unsold', label: 'Unsold', fmt: v => v == null ? '—' : v.toFixed(0) + '%',
   title: "The share of the day's supply nobody bought. A good left on the "
        + 'quayside is being overproduced whatever its demand figure says, '
        + 'which matters in a mod where one nation stands ready to buy the '
        + "world's surplus.",
   cls: r => r.unsold == null ? '' : r.unsold > 25 ? 'down' : r.unsold < 2 ? 'up' : ''},
  {key: 'pegged', label: 'Pegged', fmt: v => v ? 'yes' : '—',
   title: 'A buyer with no limit is standing in this good\'s market: demand is '
        + 'recorded as something on the order of a billion, which no economy '
        + 'produces. Every pegged reading in these saves sits at exactly five '
        + "times the good's base cost, the engine's price ceiling -- so the price "
        + 'says nothing about whether the good is scarce or drowning.',
   cls: r => r.pegged ? 'down' : ''},
];
const marketState = {key: 'change', dir: -1};
function drawMarketTable() {
  const date = snapSel.value;
  document.getElementById('snapdate').textContent = date || '—';
  const snap = DATA.snapshot[date] || {};
  const rows = Object.keys(snap).map(good => {
    const by = DATA.prices[good] || [];
    const seen = [];
    for (let i = 0; i < PD.length; i++) if (by[i] != null) seen.push(i);
    const first = seen.length ? by[seen[0]] : 0;
    const last = seen.length ? by[seen[seen.length - 1]] : 0;
    const base = (DATA.basePrices || {})[good];
    return {
      good, category: DATA.goodCategory[good] || 'other',
      price: snap[good].price,
      base: base == null ? null : base,
      vsBase: base ? (snap[good].price - base) / base * 100 : null,
      change: first ? (last - first) / first * 100 : 0,
      supply: snap[good].supply,
      demand: snap[good].demand,
      actual_sold: snap[good].actual_sold,
      unsold: unsoldShare(good, snap[good]),
      pegged: snap[good].pegged,
      discovered: snap[good].discovered,
    };
  }).filter(r => r.discovered);
  renderTable(document.getElementById('market'), MARKET_COLS, rows, marketState,
              row => { goodsPicker.set([row.good]); showProducers(row.good, date); });
}

/* =============== WHO PRODUCES IT ===============
   Each country block carries `saved_country_supply`: what that nation put on
   the world market. Added up over every nation it comes back to the market's
   own supply pool, which is what makes it production as the market sees it
   rather than a stockpile or an income.

   Overproduction is the thing worth finding here, and demand is a poor guide
   to it. A mod with a nation that stands ready to buy any surplus -- IGoR's
   world bank -- keeps demand permanently above supply for goods that are
   plainly drowning, so the honest signals are elsewhere: how much of the day's
   supply went unsold, and how far the price has sunk below the good's own base
   cost. Both are in the table above; this names who is doing it. */
const SUPPLY = DATA.supply || {};

const prodSave = document.getElementById('prodsave');
const prodGood = document.getElementById('prodgood');
const prodDates = DATA.dates.filter(d => Object.values(SUPPLY).some(by => by[d]));
prodDates.forEach(d => {
  const o = document.createElement('option'); o.value = d; o.textContent = d;
  prodSave.appendChild(o);
});
if (prodDates.length) prodSave.value = prodDates[prodDates.length - 1];
prodSave.onchange = drawSupply;

const prodGoods = DATA.goods.filter(g => SUPPLY[g]).sort(byGameName);
prodGoods.forEach(g => {
  const o = document.createElement('option'); o.value = g;
  o.textContent = gameName(g);
  prodGood.appendChild(o);
});
prodGood.onchange = drawSupply;
// Open on whatever the world makes most of, which is a good with enough
// suppliers to be worth a chart rather than whatever sorts first.
if (prodGoods.length) {
  const at = prodDates[prodDates.length - 1];
  prodGood.value = prodGoods.slice().sort((a, b) =>
    ((SUPPLY[b][at] || {}).t || 0) - ((SUPPLY[a][at] || {}).t || 0))[0];
}

/* Jump the panel to one good -- a click in the market table means that good. */
function showProducers(good, date) {
  if (!SUPPLY[good]) return;
  prodGood.value = good;
  if (date && prodDates.includes(date)) prodSave.value = date;
  drawSupply();
}

function drawSupply() {
  const svg = document.getElementById('prodchart');
  svg.textContent = '';
  const note = document.getElementById('prodnote');
  const readout = document.getElementById('prodreadout');
  const date = prodSave.value, good = prodGood.value;
  document.getElementById('proddate').textContent = date || '\u2014';
  const rec = (SUPPLY[good] || {})[date];
  const PW = 1000, PH = 430;
  if (!rec || !rec.t) {
    const t = el('text', {x: PW / 2, y: PH / 2, 'text-anchor': 'middle', fill: '#C9AC80',
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 14});
    t.textContent = prodDates.length
      ? `Nobody supplied ${good ? gameName(good) : 'this good'} at ${date}.`
      : 'These saves carry no per-nation supply.';
    svg.appendChild(t);
    readout.textContent = '';
    note.textContent = '';
    return;
  }

  const named = rec.n.reduce((sum, pair) => sum + pair[1], 0);
  const rest = rec.t - named;
  const bars = rec.n.map(pair => ({tag: pair[0], value: pair[1], colour: colourFor(pair[0])}));
  // Everyone the payload did not name, kept as one bar so the shares still add
  // up to the world's supply instead of quietly to less than it.
  if (rest > rec.t * 0.005)
    bars.push({tag: '', value: rest, colour: 'var(--grid)', rest: true});

  const snap = (DATA.snapshot[date] || {})[good] || {};
  const base = (DATA.basePrices || {})[good];
  const unsold = unsoldShare(good, snap);

  const left = 132, right = 156, top = 58, bottom = 14;
  const rowH = Math.min(26, (PH - top - bottom) / Math.max(1, bars.length));
  const barH = Math.max(6, rowH - 7);
  const peak = Math.max(...bars.map(b => b.value));
  const spanX = PW - left - right;
  const at = v => v / (peak || 1) * spanX;

  const head = el('text', {x: left, y: 28, fill: 'var(--ink)',
    'font-family': 'Barlow Condensed, sans-serif', 'font-size': 22, 'font-weight': 600});
  head.textContent = gameName(good);
  svg.appendChild(head);
  const sub = el('text', {x: left, y: 47, fill: 'var(--ink-dim)',
    'font-family': 'IBM Plex Mono, monospace', 'font-size': 11});
  sub.textContent = `world supply ${fmtCount(rec.t)}`
    + (snap.actual_sold !== undefined ? ` \u00b7 sold ${fmtCount(snap.actual_sold)}` : '')
    + (unsold !== null ? ` \u00b7 ${unsold.toFixed(0)}% unsold` : '')
    + (snap.price !== undefined ? ` \u00b7 price ${snap.price.toFixed(2)}` : '')
    + (base ? ` \u00b7 ${((snap.price - base) / base * 100).toFixed(0)}% vs base` : '')
    + (snap.pegged ? ' \u00b7 price pegged at its ceiling' : '');
  svg.appendChild(sub);

  const tell = bar => {
    const share = bar.value / rec.t * 100;
    readout.innerHTML =
      `<span class="rk">${bar.rest ? 'everyone else' : nameOf(bar.tag)}</span>`
      + `<span><b style="color:${bar.rest ? 'var(--ink)' : colourFor(bar.tag)}">`
      + `${fmtCount(bar.value)}</b> <span class="rk">of ${fmtCount(rec.t)}</span></span>`
      + `<span><span class="rk">share</span> <b>${share.toFixed(1)}%</b></span>`
      + (bar.rest ? '<span class="rk">every supplier outside the top '
                    + `${rec.n.length}</span>` : '');
  };

  bars.forEach((bar, i) => {
    const y = top + i * rowH;
    const w = Math.max(1, at(bar.value));
    const label = el('text', {x: left - 10, y: y + barH * 0.5 + 4, 'text-anchor': 'end',
      fill: bar.rest ? 'var(--ink-dim)' : colourFor(bar.tag),
      'font-family': 'IBM Plex Mono, monospace', 'font-size': 11});
    label.textContent = bar.rest ? 'everyone else' : bar.tag;
    svg.appendChild(label);

    const rect = el('rect', {x: left, y, width: w, height: barH,
      fill: bar.colour, 'fill-opacity': bar.rest ? .35 : .82,
      stroke: 'var(--ground)', 'stroke-width': .5});
    rect.style.cursor = 'pointer';
    rect.onpointerenter = () => { rect.setAttribute('fill-opacity', 1); tell(bar); };
    rect.onpointerleave = () => rect.setAttribute('fill-opacity', bar.rest ? .35 : .82);
    const title = document.createElementNS(SVGNS, 'title');
    title.textContent = `${bar.rest ? 'everyone else' : nameOf(bar.tag)}: `
      + `${fmtCount(bar.value)} (${(bar.value / rec.t * 100).toFixed(1)}%)`;
    rect.appendChild(title);
    svg.appendChild(rect);

    const value = el('text', {x: left + w + 8, y: y + barH * 0.5 + 4,
      fill: 'var(--ink)', 'font-family': 'IBM Plex Mono, monospace', 'font-size': 11});
    value.textContent =
      `${fmtCount(bar.value)}   ${(bar.value / rec.t * 100).toFixed(1)}%`;
    svg.appendChild(value);
  });

  const three = rec.n.slice(0, 3).reduce((sum, pair) => sum + pair[1], 0);
  const idle = `<span class="rk">${bars.length} bars</span>`
    + `<span><span class="rk">largest</span> <b style="color:${colourFor(rec.n[0][0])}">`
    + `${rec.n[0][0]}</b> <span class="rk">`
    + `${(rec.n[0][1] / rec.t * 100).toFixed(1)}%</span></span>`
    + `<span><span class="rk">top three</span> <b>${(three / rec.t * 100).toFixed(1)}%</b></span>`
    + (unsold !== null ? `<span><span class="rk">unsold</span> <b>${unsold.toFixed(0)}%</b></span>` : '');
  svg.onpointerleave = () => readout.innerHTML = idle;
  readout.innerHTML = idle;

  note.textContent = 'Choose a good and save; hover a bar to see a nation’s contribution to world supply.';
}

/* =============== MAP =============== */
const MAP = DATA.map;
let mapTags = null;          // null means every nation
let mapHatchOccupied = true;
let mapShowNames = true;
let mapShowProvinceBorders = false;
/* Contested tiles are always marked. It was a toggle while the rule was a
   guess about recent battles and worth being able to switch off; now that it
   is simply "enemies are standing here", there is nothing to disbelieve. */
const mapShowBattles = true;
let mapProv = null;          // province id for every pixel
let mapOwners = null;        // date -> {own: Map, occ: Map}
let mapDots = [];            // what is currently drawn, for hit testing
let mapCrowded = 0;          // counters held back because one was already there
let mapOccAny = false;
let mapStopPlay = () => {};  // set once the controls exist
let mapZoom = 1;             // 1 fits the whole world to the panel width
let mapOX = 0, mapOY = 0;    // map coordinate sitting at the panel's top left
let mapPinned = null;        // a marker clicked, so the readout stays put

function mapDecoded() {
  if (!mapProv) { mapProv = mapDecode(); mapOwners = mapOwnerTables(); }
}

/* A colour in the byte order `putImageData` actually reads.

   The canvas buffer is bytes R,G,B,A, so on a little-endian machine one 32-bit
   store must carry them reversed. Every machine this runs on is little-endian,
   but the order is derived rather than assumed: a single pixel is written
   through the byte view and read back through the word view, once. */
let mapEndian = 0;
function mapWord(rgb) {
  if (!mapEndian) {
    const probe = new Uint8ClampedArray(4);
    probe[0] = 1;
    mapEndian = new Uint32Array(probe.buffer)[0] === 1 ? 1 : 2;
  }
  return mapEndian === 1
    ? (0xFF000000 | ((rgb & 255) << 16) | (rgb & 0xFF00) | ((rgb >> 16) & 255))
    : (((rgb & 0xFFFFFF) << 8) | 0xFF);
}

/* A palette converted once, with the unclaimed-land colour on the end. */
function mapWords(table, wild) {
  const out = new Uint32Array(table.length + 1);
  for (let i = 0; i < table.length; i++) out[i] = mapWord(table[i]);
  out[table.length] = mapWord(wild);
  return out;
}

function mapDecode() {
  const grid = new Int32Array(MAP.w * MAP.h);
  let at = 0;
  for (const token of MAP.runs.split(' ')) {
    if (!token) continue;
    const dot = token.indexOf('.');
    const pid = parseInt(dot < 0 ? token : token.slice(0, dot), 36);
    const run = dot < 0 ? 1 : parseInt(token.slice(dot + 1), 36);
    grid.fill(pid, at, at + run);
    at += run;
  }
  return grid;
}

/* Ownership ships as a delta per save, so replay them in order. */
function mapOwnerTables() {
  const out = {};
  let cur = new Map();
  for (const step of MAP.owners) {
    if (step.base) cur = new Map();
    if (step.clear) for (const p of step.clear.split(',')) cur.delete(+p);
    if (step.set) for (const pair of step.set.split(',')) {
      const c = pair.indexOf(':');
      cur.set(+pair.slice(0, c), +pair.slice(c + 1));
    }
    const occ = new Map();
    if (step.occ) for (const pair of step.occ.split(',')) {
      const c = pair.indexOf(':');
      occ.set(+pair.slice(0, c), +pair.slice(c + 1));
    }
    out[step.date] = {own: new Map(cur), occ};
  }
  return out;
}

const mapSea = new Set((MAP && MAP.sea) || []);
const MAP_WATER = [30, 47, 61], MAP_WILD = [112, 108, 88], MAP_EDGE = [35, 32, 28];
/* Land is painted in a nation's own colour and so are the army counters
   standing on it, which left a nation's brigades all but invisible inside its
   own borders -- an orange stack on orange ground, separated by half a pixel
   of outline. The counter is what gives way: it keeps the nation's hue but
   drops toward MAP_SHADE, so the political map reads at full strength and a
   stack still reads against the country it is standing in. Going the other
   way -- dimming the land -- worked too, but it dulled the whole map to fix
   a few hundred circles. Dark counters also carry a pale numeral, which a
   full-strength one could not. */
const MAP_SHADE = [16, 14, 20], MAP_SHADE_MIX = 0.48;
/** A #rrggbb string in the same hue, dropped toward MAP_SHADE. */
const mapDim = hex => {
  const rgb = parseInt((hex || '#ffffff').slice(1), 16);
  const keep = 1 - MAP_SHADE_MIX;
  const mix = (v, i) => Math.round(v * keep + MAP_SHADE[i] * MAP_SHADE_MIX);
  return `rgb(${mix((rgb >> 16) & 255, 0)} ${mix((rgb >> 8) & 255, 1)} `
       + `${mix(rgb & 255, 2)})`;
};

/* A country's colour on a given save: the mod gives some governments a colour
   of their own (a Prussia that turns communist stops being Prussian blue), and
   the scanner sends only those that differ, per save. Anything else, and any
   date the scanner did not name, keeps the tag's plain colour. */
function mapColourOf(tag, date) {
  const g = MAP.govColours && MAP.govColours[date];
  return (g && g[tag]) || MAP.colours[tag];
}

// Match the theatre map's softer land colours without changing marker colours.
function mapLandColour(hex) {
  const rgb = parseInt(hex.slice(1), 16);
  const soften = v => Math.round(v * .65 + 45);
  return (soften((rgb >> 16) & 255) << 16)
    | (soften((rgb >> 8) & 255) << 8) | soften(rgb & 255);
}

let mapIdentityOverride = null;  // lets the country map draw its states as separate areas
let mapPaletteOverride = null;   // set while the country map paints with the world map's tiles
function mapPalette(date, plain) {
  if (mapPaletteOverride && !plain) return mapPaletteOverride;
  const book = mapOwners[date] || {own: new Map(), occ: new Map()};
  const owners = new Map(book.own);
  let top = 0;
  mapSea.forEach(p => { if (p > top) top = p; });
  owners.forEach((_i, p) => { if (p > top) top = p; });
  const table = new Int32Array(top + 1);
  const wild = (MAP_WILD[0] << 16) | (MAP_WILD[1] << 8) | MAP_WILD[2];
  const water = (MAP_WATER[0] << 16) | (MAP_WATER[1] << 8) | MAP_WATER[2];
  for (let p = 0; p <= top; p++) table[p] = mapSea.has(p) ? water : wild;
  owners.forEach((idx, pid) => {
    const hex = mapColourOf(MAP.tags[idx], date);
    if (hex) table[pid] = mapLandColour(hex);
  });
  if (!plain && mapLayer && mapLayerIsProvince(mapLayer)) {
    const P = mapProvLayerInfo(date);
    if (P) owners.forEach((_idx, pid) => {
      const c = P.colour.get(pid);
      table[pid] = c === undefined ? MAP_NO_DATA : c;
    });
  } else if (!plain && mapLayer) {
    const L = mapLayerInfo(date);
    if (L) owners.forEach((idx, pid) => {
      const c = L.colour.get(idx);
      table[pid] = c === undefined ? MAP_NO_DATA : c;
    });
  }
  return table;
}

/* Colour by a statistic.

   Every country's value for the chosen measure on the map's date is placed on
   a five-stop ramp (dark blue through teal and green to yellow, which stays
   readable against the sea and survives colour-blindness) and its land is
   painted that colour instead of its own. Counts are placed on a log scale,
   since the biggest empire is a hundred times the smallest and a straight line
   would paint everyone else the same colour; ratios are placed linearly. Only
   countries that hold land on that date are counted. The bottom end of the
   scale skips the smallest two per cent so a speck state cannot stretch it; the
   top end is the real maximum for counts, since the biggest are the ones the
   eye is looking for and trimming them painted every large country the same
   colour. Countries with no figure are drawn dark grey. */
let mapLayer = '';
const MAP_NO_DATA = (62 << 16) | (60 << 8) | 56;
const MAP_RAMPS = {
  rg: [[116, 26, 38], [190, 84, 50], [218, 186, 76], [122, 178, 86], [28, 112, 62]],   // dark red to dark green
  by: [[28, 40, 92], [48, 104, 150], [42, 158, 140], [150, 202, 96], [248, 226, 96]],  // blue to yellow, for colour-blind readers
};
let mapRampName = 'rg', mapShowValues = true;
function mapRampStops() { return MAP_RAMPS[mapRampName] || MAP_RAMPS.rg; }
const MAP_LAYERS = [
  {key: 'total_pop', label: 'Population', scale: 'log', kind: 'count'},
  // What a nation made, from the Economy tab: the dollar estimate
  {key: 'e:gdp', label: 'GDP (estimated, 1990 $)', scale: 'log', kind: 'usd'},
  {key: 'e:gdppc', label: 'GDP per capita (estimated, 1990 $)', scale: 'lin', kind: 'usdpc'},
  {key: 'e:share', label: 'Share of world GDP (estimated)', scale: 'log', kind: 'share'},
  {key: 'avg_literacy', label: 'Literacy', scale: 'lin', kind: 'pct'},
  {key: 'accepted_pct', label: 'Accepted-culture share', scale: 'lin', kind: 'pct'},
  {key: 'avg_consciousness', label: 'Consciousness', scale: 'lin', kind: 'num'},
  {key: 'avg_militancy', label: 'Militancy', scale: 'lin', kind: 'num'},
  {key: 'life_unmet_pct', label: 'Life needs unmet', scale: 'lin', kind: 'pct'},
  {key: 'starving_pct', label: 'Starvation', scale: 'lin', kind: 'pct'},
  {key: 'prestige', label: 'Prestige', scale: 'log', kind: 'count'},
  {key: 'factory_levels', label: 'Factory levels', scale: 'log', kind: 'count'},
  {key: 'railroad_levels', label: 'Railroad levels', scale: 'log', kind: 'count'},
  {key: 'treasury', label: 'Treasury', scale: 'log', kind: 'count'},
  {key: 'tax_base', label: 'Tax base', scale: 'log', kind: 'count'},
  {key: 'techs', label: 'Technologies', scale: 'lin', kind: 'count'},
  {key: 'brigades', label: 'Brigades', scale: 'log', kind: 'count'},
  {key: 'ships', label: 'Ships', scale: 'log', kind: 'count'},
  {key: 'provinces', label: 'Provinces', scale: 'log', kind: 'count'},
  // Province layers: read from what each province's people are, per save.
  {key: 'p:culture', label: 'Culture (largest in province)', level: 'province', kind: 'cat', field: 'culture'},
  {key: 'p:religion', label: 'Religion (largest in province)', level: 'province', kind: 'cat', field: 'religion'},
  {key: 'p:literacy', label: 'Literacy by province', level: 'province', kind: 'pct', scale: 'lin'},
  {key: 'p:pop', label: 'Population by province', level: 'province', kind: 'count', scale: 'log'},
  // From the province and its state: railroads and forts sit on the province, factories on the state.
  {key: 'p:railroad', label: 'Railroad level by province', level: 'province', kind: 'count', scale: 'lin', extra: true},
  {key: 'p:fort', label: 'Fort level by province', level: 'province', kind: 'count', scale: 'lin', extra: true},
  {key: 'p:factories', label: 'Factory levels (by state)', level: 'province', kind: 'count', scale: 'log', extra: true},
  // What a state made in a day: its provinces' RGOs and artisans, and its factories.
  {key: 'p:gdp', label: 'GDP by state (estimated, 1990 $)', level: 'province', kind: 'usd', scale: 'log', output: true},
  {key: 'p:gdppc', label: 'GDP per capita by state (estimated, 1990 $)', level: 'province', kind: 'usdpc', scale: 'lin', output: true},
  // What each state's people believe politically: the ideology with the most of them, as in the game's own map mode.
  {key: 'p:ideology', label: 'Ideology (largest in state)', level: 'province', kind: 'cat', field: 'ideology', ideology: true},
];
const mapLayerIsProvince = key => { const d = MAP_LAYERS.find(l => l.key === key); return !!(d && d.level === 'province'); };

/* Province layers.

   Each save carries, for every owned province with people in it, which culture
   and which religion has the most of them, how many people there are, how
   literate they are, and what share the biggest culture and religion hold
   (see `provinceLayers` in the scanner). The map is coloured province by
   province from that. Cultures and religions are categories: every one gets a colour
   of its own, ranked by the provinces it leads, and the same name keeps the same colour in every
   save, which is what makes playing through the saves readable. A province
   that is only just ahead of the next culture is drawn paler than one that is
   nearly all one people, so a mixed border region looks mixed. */
const MAP_CATEGORY_COLOURS = [[222, 166, 60], [82, 150, 214], [206, 88, 76], [104, 188, 118], [166, 124, 208],
  [226, 212, 92], [56, 178, 172], [216, 132, 168], [150, 160, 62], [196, 122, 64], [128, 146, 170]];
const MAP_CATEGORY_OTHER = [150, 146, 136];
// More than the hand-picked eleven: further hues round the wheel at the golden angle, which keeps neighbours apart,
// with lightness and saturation alternating so two close hues still differ.
function mapHsl(h, s, l) {
  s /= 100; l /= 100;
  const a = s * Math.min(l, 1 - l), f = n => { const k = (n + h / 30) % 12; return l - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)); };
  return [Math.round(f(0) * 255), Math.round(f(8) * 255), Math.round(f(4) * 255)];
}
for (let i = 0; MAP_CATEGORY_COLOURS.length < 36; i++) {
  MAP_CATEGORY_COLOURS.push(mapHsl((i * 137.508 + 20) % 360, [60, 46, 72][i % 3], [58, 68, 46][(i >> 1) % 3]));
}
let mapLayerFocus = 0;                                  // a culture or religion picked in the legend, or 0
const mapLayerSig = () => mapLayer + '|' + mapRampName + '|' + mapLayerFocus;
const MAP_FOCUS_DIM = [38, 44, 52], MAP_FOCUS_LIT = [255, 236, 150];
const mapProvData = new Map();
function mapProvinceData(date) {
  mapDecoded();
  if (mapProvData.has(date)) return mapProvData.get(date);
  const flat = (MAP.provinceLayers || {})[date];
  let out = null;
  if (flat && flat.length) {
    const n = flat.length / 5;
    out = {n, date, pid: new Int32Array(n), cw: new Int32Array(n), rw: new Int32Array(n),
           size: new Float64Array(n), lit: new Float32Array(n), cs: new Float32Array(n), rs: new Float32Array(n),
           at: new Map()};
    for (let i = 0; i < n; i++) {
      const b = i * 5, low = flat[b + 4];
      out.pid[i] = flat[b]; out.cw[i] = flat[b + 1]; out.rw[i] = flat[b + 2];
      out.size[i] = flat[b + 3] * POP_SCALE;
      out.lit[i] = ((low >> 20) & 1023) / 1000; out.cs[i] = ((low >> 10) & 1023) / 1000; out.rs[i] = (low & 1023) / 1000;
      out.at.set(out.pid[i], i);
    }
  }
  mapProvData.set(date, out);
  return out;
}
/* Ideology. Each pop carries its share of every ideology the game has, numbered from 1; the scanner adds
   them up per province (`provinceIdeology`, thousandths, ideology 1 first). The numbers are the game's own
   order, not alphabetical: worked out from the saves by matching each country's upper house to its people,
   which gives 3 reactionary, 4 conservative, 5 socialist, 6 communist, 7 liberal and 8 radical. 1 and 2 are
   not used by any pop in the saves seen (fascism, not yet allowed in them, would be one of the two). */
const MAP_IDEOLOGY = {
  3: ['Reactionary', [92, 134, 150]], 4: ['Conservative', [62, 111, 217]], 5: ['Socialist', [217, 69, 59]],
  6: ['Communist', [140, 29, 47]], 7: ['Liberal', [227, 195, 43]], 8: ['Radical', [232, 132, 42]],
  1: ['Ideology 1', [150, 120, 96]], 2: ['Ideology 2', [120, 96, 150]]};
for (let n = 9; n <= 16; n++) MAP_IDEOLOGY[n] = ['Ideology ' + n, [140, 140, 130]];
/* A state's people by ideology: its provinces' shares added up, weighted by their people, for every province of
   every state of every owner. Returns province -> {lead, share, shares[]}, the same object for a whole state. */
const mapIdeoCache = new Map();
function mapIdeologyStates(date, d) {
  if (mapIdeoCache.has(date)) return mapIdeoCache.get(date);
  mapDecoded();
  const flat = (MAP.provinceIdeology || {})[date], n = MAP.ideologyCount || 0;
  let out = null;
  if (flat && flat.length && n) {
    const own = (mapOwners[date] || {own: new Map()}).own, states = new Map();
    for (let i = 0; i + n < flat.length; i += n + 1) {
      const pid = flat[i], o = own.get(pid);
      if (o === undefined) continue;
      const j = d && d.at.get(pid), w = j === undefined || j === null ? 1 : d.size[j];
      const key = o + '|' + populationRegionOf(pid);
      let s = states.get(key);
      if (!s) { s = {v: new Float64Array(n), w: 0, pids: []}; states.set(key, s); }
      for (let k = 0; k < n; k++) s.v[k] += flat[i + 1 + k] * w;
      s.w += w; s.pids.push(pid);
    }
    out = new Map();
    for (const s of states.values()) {
      let lead = 0, best = 0;
      for (let k = 0; k < n; k++) if (s.v[k] > best) { best = s.v[k]; lead = k + 1; }
      const e = {lead, share: s.w > 0 ? best / s.w / 1000 : 0, shares: Array.from(s.v, x => s.w > 0 ? x / s.w / 1000 : 0)};
      for (const pid of s.pids) out.set(pid, e);
    }
  }
  mapIdeoCache.set(date, out);
  return out;
}
/* The word and share arrays a category layer reads, by province. */
function mapCatArrays(d, field) {
  if (field === 'culture') return {w: d.cw, s: d.cs};
  if (field === 'religion') return {w: d.rw, s: d.rs};
  if (!d.iw) {
    d.iw = new Int32Array(d.n); d.is = new Float32Array(d.n);
    const st = mapIdeologyStates(d.date, d);
    if (st) for (let i = 0; i < d.n; i++) { const e = st.get(d.pid[i]); if (e) { d.iw[i] = e.lead; d.is[i] = e.share; } }
  }
  return {w: d.iw, s: d.is};
}
const mapWordName = (w, field) => {
  if (field === 'ideology') return (MAP_IDEOLOGY[w] || ['Unknown'])[0];
  const raw = (MAP.layerWords || [])[w] || '';
  const known = (field === 'religion' ? (DATA.names || {}) : (DATA.cultureNames || {}))[raw];
  if (known) return known;
  return raw ? raw.replace(/_/g, ' ').replace(/(^|\s)(\S)/g, (_m, a, b) => a + b.toUpperCase()) : 'Unknown';
};
let mapCategoryRank = {culture: null, religion: null};
// Religions get a colour family by what they are -- Christian blues, Muslim greens, and so on -- with the shade
// picked per religion, so a glance at the map says "Christian / Muslim / Hindu" before the legend does.
const MAP_RELIGION_FAMILIES = [
  [/catholic|protestant|orthodox|christian|coptic|anglican|lutheran|reformed|calvin|monophys|nestor|armenian|uniate|copt/, 214, 56],
  [/sunni|shia|shiite|ibad|islam|muslim|druze|alevi|sufi|ahmad|wahhab|zaydi|ismaili/, 138, 52],
  [/hindu|sikh|jain|vaishn|shaiv|brahman/, 28, 78],
  [/buddh|mahayana|theravada|gelug|vajrayana|lamaist|tibet|zen/, 47, 82],
  [/shinto|confuc|tao|folk|ancestor/, 352, 62],
  [/jew|judais|hebrew|samarit/, 278, 46],
  [/animis|pagan|tribal|shaman|fetish|totem|voodoo|polythe|spirit/, 24, 34]];
/* Religions that sit next to each other on the map, in colours chosen to be told apart: each Christian
   branch has a hue of its own rather than a shade of one blue. Anything not named here falls back to the family. */
const MAP_RELIGION_FIXED = {
  catholic:'#F2C230', protestant:'#3F7FE0', reformed:'#1B3F9A', anglican:'#8EC3F2', lutheran:'#62A8D6',
  orthodox:'#8E3FBF', miaphysite:'#C2338F', coptic:'#C2338F', nestorian:'#2BB6A3', moravian:'#7FD0E0',
  sunni:'#2E8B3E', shiite:'#A5D63F', ibadi:'#1F6B5A', yazidi:'#8C7A2F', druze:'#6FBF8E',
  hindu:'#F07F1E', jain:'#FFB066', sikh:'#E0A030',
  mahayana:'#D2691E', theravada:'#B8860B', gelugpa:'#8B4513', vajrayana:'#A0522D',
  confucian:'#D9534F', shinto:'#FF9EB5', tengri:'#6FA8A0', animist:'#A68A64', fetishist:'#5C4A32',
  jewish:'#F5F5F5', zoroastrian:'#FF4500'};
const MAP_RELIGION_SHADES = {catholic: 48, protestant: 66, orthodox: 36, sunni: 40, shiite: 60, ibadi: 52};
function mapCategoryColours(field) {
  if (mapCategoryRank[field]) return mapCategoryRank[field];
  if (field === 'ideology') {
    const colour = new Map(Object.entries(MAP_IDEOLOGY).map(([k, v]) => [+k, v[1]]));
    return (mapCategoryRank[field] = {colour, ranked: [...colour.keys()], led: new Map()});
  }
  // Ranked by how many provinces each one leads (over every save), not by how many people it has, so a culture
  // that is the majority in a handful of small provinces still gets a colour of its own.
  const led = new Map();
  for (const date of Object.keys(MAP.provinceLayers || {})) {
    const d = mapProvinceData(date); if (!d) continue;
    for (let i = 0; i < d.n; i++) {
      const w = mapCatArrays(d, field).w[i];
      if (w) led.set(w, (led.get(w) || 0) + 1);
    }
  }
  const ranked = [...led.entries()].sort((a, b) => b[1] - a[1]).map(e => e[0]);
  const colour = new Map();
  if (field === 'religion') {
    const used = new Array(MAP_RELIGION_FAMILIES.length).fill(0);
    let other = 0;
    ranked.forEach(w => {
      const raw = String((MAP.layerWords || [])[w] || '').toLowerCase();
      const fixed = MAP_RELIGION_FIXED[raw];
      if (fixed) { colour.set(w, [1, 3, 5].map(k => parseInt(fixed.slice(k, k + 2), 16))); return; }
      const fi = MAP_RELIGION_FAMILIES.findIndex(f => f[0].test(raw));
      if (fi < 0) { colour.set(w, mapHsl((other++ * 137.508 + 300) % 360, 40, [58, 70, 46][other % 3])); return; }
      const n = used[fi]++, shade = MAP_RELIGION_SHADES[raw];
      const light = shade || [52, 40, 64, 46, 58, 34, 70][n % 7];
      colour.set(w, mapHsl((MAP_RELIGION_FAMILIES[fi][1] + ((n % 5) - 2) * (shade ? 0 : 26) + 360) % 360, MAP_RELIGION_FAMILIES[fi][2], light));
    });
  } else {
    ranked.forEach((w, i) => {
      // the colour the mod's cultures.txt gives it, so the map matches the game's own
      const given = (MAP.cultureColours || {})[String((MAP.layerWords || [])[w] || '')];
      if (given) { colour.set(w, [1, 3, 5].map(k => parseInt(given.slice(k, k + 2), 16))); return; }
      if (i >= MAP_CATEGORY_COLOURS.length) MAP_CATEGORY_COLOURS.push(mapHsl((i * 137.508 + 20) % 360, [60, 46, 72][i % 3], [58, 68, 46][(i >> 1) % 3]));
      colour.set(w, MAP_CATEGORY_COLOURS[i]);
    });
  }
  mapCategoryRank[field] = {colour, ranked, led};
  return mapCategoryRank[field];
}
const mapExtraCache = new Map();
/* railroad, fort and the state's factory levels, per province: a Map of
   province -> [railroad, fort, factories], or null where the report has none. */
function mapProvinceExtra(date) {
  mapDecoded();
  if (mapExtraCache.has(date)) return mapExtraCache.get(date);
  const flat = (MAP.provinceExtra || {})[date];
  let out = null;
  if (flat && flat.length) {
    out = new Map();
    for (let i = 0; i + 3 < flat.length; i += 4) out.set(flat[i], [flat[i + 1], flat[i + 2], flat[i + 3]]);
  }
  mapExtraCache.set(date, out);
  return out;
}
/* A state's output: what its provinces' RGOs and artisans made in a day, plus
   what its factories made, found by adding up the provinces of each state of
   each owner. `pc` is that per thousand people. */
const mapStateOutCache = new Map();
function mapStateOutput(date) {
  if (mapStateOutCache.has(date)) return mapStateOutCache.get(date);
  mapDecoded();
  const flat = (MAP.provinceOutput || {})[date], d = mapProvinceData(date);
  let out = null;
  if (flat && flat.length && d) {
    const own = (mapOwners[date] || {own: new Map()}).own, states = new Map();
    for (let i = 0; i + 2 < flat.length; i += 3) {
      const pid = flat[i], o = own.get(pid);
      if (o === undefined) continue;
      const key = o + '|' + populationRegionOf(pid);
      let s = states.get(key);
      if (!s) { s = {made: 0, fac: 0, pop: 0, pids: []}; states.set(key, s); }
      s.made += flat[i + 1] / 100; s.fac = Math.max(s.fac, flat[i + 2] / 100); s.pids.push(pid);
      const j = d.at.get(pid);
      if (j !== undefined) s.pop += d.size[j];
    }
    // The dollar estimate of the Economy tab, spread over the nation's states so that they add up to its GDP: the
    // subsistence-and-services floor goes by people, the rest by what each state made.
    const eco = econData(date), made = new Map();
    for (const [key, s] of states) { const o = +key.split('|')[0]; made.set(o, (made.get(o) || 0) + s.made + s.fac); }
    out = new Map();
    for (const [key, s] of states) {
      const o = +key.split('|')[0], g = s.made + s.fac, r = eco.byTag.get(MAP.tags[o]), T = made.get(o) || 0;
      const gdp = eco.floor * s.pop * ECON_PEOPLE + (r && T > 0 ? (r.gdp - r.gdpO) * g / T : eco.k * g);
      const e = {g, made: s.made, fac: s.fac, pop: s.pop, pc: s.pop > 0 ? g / s.pop * 1000 : 0, gdp, gdppc: s.pop > 0 ? gdp / (s.pop * ECON_PEOPLE) : 0};
      for (const pid of s.pids) out.set(pid, e);
    }
  }
  mapStateOutCache.set(date, out);
  return out;
}
function mapProvValue(key, d, i, ex) {
  if (key === 'p:literacy') return d.lit[i];
  if (key === 'p:pop') return d.size[i];
  if (key === 'p:gdp' || key === 'p:gdppc') {
    const so = mapStateOutput(d.date), e = so && so.get(d.pid[i]);
    return e ? (key === 'p:gdp' ? e.gdp : e.gdppc) : 0;
  }
  const e = ex && ex.get(d.pid[i]);
  if (!e) return 0;
  return key === 'p:railroad' ? e[0] : key === 'p:fort' ? e[1] : e[2];
}
const mapProvLayerCache = new Map();
function mapProvLayerInfo(date, key, focus, scope) {
  key = key || mapLayer;
  if (focus === undefined) focus = mapLayerFocus;
  // `scope`: a nation's index, to scale the colours to its own provinces
  // instead of every province in the world.
  const ck = date + '|' + key + '|' + mapRampName + '|' + focus + '|' + (scope === undefined ? '' : scope);
  if (mapProvLayerCache.has(ck)) return mapProvLayerCache.get(ck);
  const def = MAP_LAYERS.find(l => l.key === key), d = mapProvinceData(date);
  let out = null;
  if (def && def.level === 'province' && d) {
    const colour = new Map();
    if (def.kind === 'cat') {
      const cats = mapCategoryColours(def.field), share = new Map(), arr = mapCatArrays(d, def.field);
      for (let i = 0; i < d.n; i++) {
        const w = arr.w[i], s = arr.s[i];
        let base = cats.colour.get(w) || MAP_CATEGORY_OTHER;
        if (focus) base = w === focus ? (cats.colour.get(w) || MAP_FOCUS_LIT) : MAP_FOCUS_DIM;
        // an ideology rarely holds a majority, so its colours stay strong whatever the lead
        const k = focus && w !== focus ? 1 : def.field === 'ideology' ? .8 + .2 * Math.max(0, Math.min(1, (s - .25) / .4))
          : .5 + .5 * Math.max(0, Math.min(1, (s - .34) / .66));
        const rgb = [0, 1, 2].map(j => Math.round(96 + (base[j] - 96) * k));
        colour.set(d.pid[i], (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]);
        share.set(w, (share.get(w) || 0) + 1);
      }
      const world = [...share.values()].reduce((a, b) => a + b, 0) || 1;
      // every culture or religion that leads somewhere, the one ahead in the most provinces first
      const rows = [...share.entries()].sort((a, b) => b[1] - a[1])
        .map(([w, n]) => ({word: w, name: w ? mapWordName(w, def.field) : 'Unknown', rgb: cats.colour.get(w) || MAP_CATEGORY_OTHER, frac: n / world, n}));
      out = {def, colour, rows, other: 0, cat: true};
    } else {
      const vals = [];
      const ex = mapProvinceExtra(date);
      const own = scope === undefined ? null : (mapOwners[date] || {own: new Map()}).own;
      const mine = [];
      for (let i = 0; i < d.n; i++) {
        const v = mapProvValue(def.key, d, i, ex);
        vals.push(v);
        if (own && own.get(d.pid[i]) === scope) mine.push(v);
      }
      const scoped = mine.length >= 2;
      const sorted = (scoped ? mine : vals).slice().sort((a, b) => a - b);
      const at = q => sorted[Math.min(sorted.length - 1, Math.max(0, Math.round(q * (sorted.length - 1))))];
      const min = sorted[0], max = sorted[sorted.length - 1];
      let lo = at(.02), hi = def.scale === 'log' ? max : at(.98);
      if (hi <= lo) { lo = min; hi = max; }
      const log = def.scale === 'log';
      const f = log ? v => Math.log(1 + Math.max(0, v)) : v => v;
      const flo = f(lo), fhi = f(hi);
      for (let i = 0; i < d.n; i++) {
        const rgb = mapRamp(fhi > flo ? (f(vals[i]) - flo) / (fhi - flo) : .5);
        colour.set(d.pid[i], (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]);
      }
      out = {def, colour, lo, hi, min, log, count: scoped ? mine.length : d.n, fraction: true, value: null, scoped};
    }
    out.data = d;
  }
  mapProvLayerCache.set(ck, out);
  return out;
}
function mapProvinceFigure(date, pid, key) {
  const d = mapProvinceData(date), i = d ? d.at.get(pid) : undefined;
  if (i === undefined) return '';
  key = key || mapLayer;
  const pct = x => Math.round(x * 100) + '%';
  const bit = (label, text) => `<span><span class="rk">${label}</span> <b>${text}</b></span>`;
  if (key === 'p:culture') return bit('Culture', `${mapWordName(d.cw[i], 'culture')} <span class="rk">${pct(d.cs[i])}</span>`);
  if (key === 'p:religion') return bit('Religion', `${mapWordName(d.rw[i], 'religion')} <span class="rk">${pct(d.rs[i])}</span>`);
  if (key === 'p:ideology') {
    const e = (mapIdeologyStates(date, d) || new Map()).get(pid);
    if (!e) return bit('Ideology', 'no figure');
    const top = e.shares.map((s, k) => [k + 1, s]).filter(x => x[1] >= .005).sort((a, b) => b[1] - a[1]).slice(0, 4);
    return bit('Ideology in state', top.map(([k, s]) => `${mapWordName(k, 'ideology')} <span class="rk">${pct(s)}</span>`).join(' · '));
  }
  if (key === 'p:literacy') return bit('Literacy', (d.lit[i] * 100).toFixed(1) + '%') + bit('People', Math.round(d.size[i]).toLocaleString());
  if (key === 'p:gdp' || key === 'p:gdppc') {
    const so = mapStateOutput(date), e = so && so.get(pid);
    if (!e) return bit('GDP', 'no figure');
    return bit('GDP of the state', econMoney(e.gdp)) + bit('Per person', econMoneyPc(e.gdppc)) + bit('People', Math.round(e.pop * ECON_PEOPLE).toLocaleString());
  }
  if (key === 'p:railroad' || key === 'p:fort' || key === 'p:factories') {
    const e = (mapProvinceExtra(date) || new Map()).get(pid) || [0, 0, 0];
    const v = key === 'p:railroad' ? e[0] : key === 'p:fort' ? e[1] : e[2];
    return bit(key === 'p:railroad' ? 'Railroad' : key === 'p:fort' ? 'Fort' : 'Factory levels in state', String(v));
  }
  return bit('People', Math.round(d.size[i]).toLocaleString());
}
function mapRamp(t) {
  t = Math.max(0, Math.min(1, t));
  const R = mapRampStops();
  const x = t * (R.length - 1), i = Math.min(R.length - 2, Math.floor(x)), f = x - i;
  const a = R[i], b = R[i + 1];
  return [0, 1, 2].map(k => Math.round(a[k] + (b[k] - a[k]) * f));
}
const MAP_ECON_KEY = {'e:gdp': 'gdp', 'e:gdppc': 'gdppc', 'e:share': 'gdpShare'};
function mapLayerValue(tag, date, key) {
  if (MAP_ECON_KEY[key]) { const r = econData(date).byTag.get(tag); return r && Number.isFinite(r[MAP_ECON_KEY[key]]) ? r[MAP_ECON_KEY[key]] : null; }
  const f = ((DATA.facts || {})[date] || {})[tag];
  if (f && typeof f[key] === 'number') return f[key];
  const col = ((DATA.series || {})[tag] || {})[key];
  const at = DATA.dates.indexOf(date);
  if (col && at >= 0 && typeof col[at] === 'number') return col[at];
  return null;
}
const mapLayerCache = new Map();
function mapLayerInfo(date, key) {
  key = key || mapLayer;
  mapDecoded();
  const ck = date + '|' + key;
  if (mapLayerCache.has(ck)) return mapLayerCache.get(ck);
  const def = MAP_LAYERS.find(l => l.key === key);
  let out = null;
  if (def && def.level !== 'province') {
    const values = [];
    const held = new Set((mapOwners[date] ? [...mapOwners[date].own.values()] : []));
    for (const idx of held) {
      const tag = MAP.tags[idx]; if (!tag) continue;
      const v = mapLayerValue(tag, date, key);
      if (v !== null && Number.isFinite(v)) values.push([tag, v]);
    }
    if (values.length >= 2) {
      const sorted = values.map(x => x[1]).sort((a, b) => a - b);
      const at = q => sorted[Math.min(sorted.length - 1, Math.max(0, Math.round(q * (sorted.length - 1))))];
      const min = sorted[0], max = sorted[sorted.length - 1];
      let lo = at(.02), hi = def.scale === 'log' ? max : at(.98);
      if (hi <= lo) { lo = min; hi = max; }
      const log = def.scale === 'log' && lo >= 0;
      const f = log ? v => Math.log(1 + Math.max(0, v)) : v => v;
      const flo = f(lo), fhi = f(hi);
      const fraction = def.kind === 'pct' && sorted[sorted.length - 1] <= 1.0001;
      const colour = new Map(), value = new Map();
      for (const [tag, v] of values) {
        const rgb = mapRamp(fhi > flo ? (f(v) - flo) / (fhi - flo) : .5);
        colour.set(MAP.tags.indexOf(tag), (rgb[0] << 16) | (rgb[1] << 8) | rgb[2]);
        value.set(tag, v);
      }
      out = {def, lo, hi, min, colour, value, count: values.length, fraction, log};
    }
  }
  mapLayerCache.set(ck, out);
  return out;
}
function mapLayerFormat(L, v) {
  if (L.def.kind === 'pct') return (L.fraction ? v * 100 : v).toFixed(1) + '%';
  if (L.def.kind === 'num') return v.toFixed(2);
  if (L.def.kind === 'num3') return v.toFixed(3);
  if (L.def.kind === 'usd') return econMoney(v);
  if (L.def.kind === 'usdpc') return econMoneyPc(v);
  if (L.def.kind === 'share') return v.toFixed(2) + '%';
  const a = Math.abs(v);
  if (a >= 1e9) return (v / 1e9).toFixed(2) + 'B';
  if (a >= 1e6) return (v / 1e6).toFixed(a >= 1e7 ? 1 : 2) + 'M';
  if (a >= 1e4) return Math.round(v / 1e3) + 'k';
  if (a >= 100) return Math.round(v).toLocaleString();
  return v % 1 ? v.toFixed(1) : String(v);
}
/* The legend sits in the corner the Great Powers panel reaches down to, so the panel is told how much of its height to give up */
function mapLayerLegend(date) {
  mapLayerLegendDraw(date);
  const box = document.getElementById('maplegend'), atlas = box && box.closest('.world-atlas');
  if (atlas) atlas.style.setProperty('--legend-h', box.hidden ? '0px' : (box.offsetHeight + 12) + 'px');
}
function mapLayerLegendDraw(date) {
  const box = document.getElementById('maplegend');
  if (!box) return;
  if (mapLayer && mapLayerIsProvince(mapLayer)) {
    const P = mapProvLayerInfo(date);
    if (!P) { box.hidden = true; box.replaceChildren(); return; }
    box.hidden = false;
    box.classList.toggle('cat', !!P.cat);
    if (P.cat) {
      const swatch = rgb => `<i style="display:inline-block;width:10px;height:10px;margin-right:6px;vertical-align:-1px;background:rgb(${rgb.join(',')});border:1px solid rgba(0,0,0,.45)"></i>`;
      box.innerHTML = `<div class="lg-name">${P.def.label}</div>`
        + P.rows.map(r => `<div class="lg-row${mapLayerFocus === r.word ? ' on' : ''}" data-w="${r.word}" title="Click to show only this on the map">${swatch(r.rgb)}${r.name} <span class="rk">${r.n}</span></div>`).join('')
        + `<div class="lg-note">${P.rows.length} listed · click one to isolate it · ${P.def.field === 'ideology' ? 'provinces, by the state they are in' : 'paler = more mixed · provinces led'}</div>`;
    } else {
      const R = mapRampStops();
      const stops = R.map((c, i) => `rgb(${c.join(',')}) ${Math.round(i / (R.length - 1) * 100)}%`).join(',');
      const fmt = v => P.def.kind === 'pct' ? (v * 100).toFixed(0) + '%' : mapLayerFormat({def: P.def}, v);
      box.innerHTML = `<div class="lg-name">${P.def.label}</div>`
        + `<div class="lg-bar" style="background:linear-gradient(90deg,${stops})"></div>`
        + `<div class="lg-ends"><span>${P.lo > P.min ? '≤ ' : ''}${fmt(P.lo)}</span><span>${fmt(P.hi)}</span></div>`
        + `<div class="lg-note">${P.log ? 'log scale · ' : ''}${P.count} provinces</div>`;
    }
    return;
  }
  const L = mapLayer ? mapLayerInfo(date) : null;
  box.classList.remove('cat');
  if (!mapLayer || !L) { box.hidden = true; box.replaceChildren(); return; }
  const R = mapRampStops();
  const stops = R.map((c, i) => `rgb(${c.join(',')}) ${Math.round(i / (R.length - 1) * 100)}%`).join(',');
  box.hidden = false;
  box.innerHTML = `<div class="lg-name">${L.def.label}</div>`
    + `<div class="lg-bar" style="background:linear-gradient(90deg,${stops})"></div>`
    + `<div class="lg-ends"><span>${L.lo > L.min ? '≤ ' : ''}${mapLayerFormat(L, L.lo)}</span><span>${mapLayerFormat(L, L.hi)}</span></div>`
    + `<div class="lg-note">${L.log ? 'log scale · ' : ''}${L.count} countries</div>`;
}

/* Who is holding land that belongs to somebody else, as a colour per province
   and -1 for everywhere nobody is. Kept apart from the owner table because
   occupation is drawn over the top rather than instead: shading occupied ground
   in the occupier's colour made a siege and an annexation look identical. */
function mapOccPalette(date) {
  const book = mapOwners[date] || {own: new Map(), occ: new Map()};
  let top = 0;
  book.occ.forEach((_i, p) => { if (p > top) top = p; });
  const table = new Int32Array(top + 1).fill(-1);
  book.occ.forEach((idx, pid) => {
    const hex = mapColourOf(MAP.tags[idx], date);
    if (hex) table[pid] = parseInt(hex.slice(1), 16);
  });
  return table;
}

/* Fixed province-index levels never depend on the date or the camera. Each
   level halves both dimensions; a 2x2 majority keeps coastlines and small
   provinces steadier than sampling one pixel. Odd raster edges are retained. */
const mapLevels = [];
let mapMaxProvince = 0;
function mapLevel(level) {
  if (!mapLevels.length) {
    mapDecoded();
    for (const p of mapProv) if (p > mapMaxProvince) mapMaxProvince = p;
    mapLevels.push({w:MAP.w, h:MAP.h, prov:mapProv, step:1});
  }
  while (mapLevels.length <= level) {
    const prev = mapLevels[mapLevels.length - 1];
    const w = Math.ceil(prev.w / 2), h = Math.ceil(prev.h / 2);
    const prov = new Int32Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = y * 2 * prev.w + x * 2;
      const right = x * 2 + 1 < prev.w, down = y * 2 + 1 < prev.h;
      const a = prev.prov[i], b = right ? prev.prov[i+1] : a;
      const c = down ? prev.prov[i+prev.w] : a;
      const d = down ? (right ? prev.prov[i+prev.w+1] : c) : b;
      prov[y*w+x] = b === c || b === d ? b : c === d ? c : a;
    }
    mapLevels.push({w,h,prov,step:prev.step*2});
  }
  return mapLevels[level];
}

/* Only visible tiles are coloured. A bounded LRU holds both layers across
   pans and zoom steps; ownership changes discard coloured tiles, not geometry.
   Borders read neighbouring province owners directly, including across tile
   seams: playback never scans the full world to find political boundaries. */
const MAP_TILE_SIZE = 256;
const mapTileLimit = () => 128;
const mapTiles = new Map();
let mapTileDate = null, mapTilePalette = null;
function mapSameValues(a,b) {
  if (!a || a.length!==b.length) return false;
  for (let i=0;i<a.length;i++) if (a[i]!==b[i]) return false;
  return true;
}
function mapTileState(date) {
  if (mapTileDate === date && mapTilePalette && mapTilePalette.sig === mapLayerSig()) return mapTilePalette;
  mapLevel(0);
  const colours = mapPalette(date), occupation = mapOccPalette(date);
  const owners = (mapOwners[date] || {own:new Map()}).own;
  const identity = new Int32Array(mapMaxProvince + 1).fill(-1);
  for (const p of mapSea) identity[p] = -2;
  for (const [p, owner] of owners) if (!mapSea.has(p)) identity[p] = owner;
  if (mapIdentityOverride) mapIdentityOverride(identity);
  // Most saves move armies without changing the political raster. Retain the
  // tiles when ownership and occupation are identical, using exact comparison
  // rather than a hash that could leave a stale border after a collision.
  if (!mapTilePalette || !mapSameValues(mapTilePalette.identity,identity)
      || !mapSameValues(mapTilePalette.occupation,occupation) || mapTilePalette.sig !== mapLayerSig()
      || !mapSameValues(mapTilePalette.raw,colours)
      || (mapLayerIsProvince(mapLayer) && mapTileDate !== date)) mapTiles.clear();
  mapTilePalette = {
    raw:colours,
    colours:mapWords(colours, (MAP_WILD[0]<<16)|(MAP_WILD[1]<<8)|MAP_WILD[2]),
    colourCount:colours.length, occupation, layer:mapLayer, sig:mapLayerSig(),
    occupied:mapWords(occupation,0), identity,
    edge:mapWord((MAP_EDGE[0]<<16)|(MAP_EDGE[1]<<8)|MAP_EDGE[2]),
  };
  mapOccAny = occupation.some(c => c >= 0);
  mapTileDate = date;
  return mapTilePalette;
}

function mapTile(level, tx, ty, palette, occupied, thick) {
  const key = `${level}|${tx}|${ty}|${mapShowProvinceBorders}|${occupied}|${thick}`;
  let tile = mapTiles.get(key);
  if (tile) { mapTiles.delete(key); mapTiles.set(key,tile); return tile; }
  const idx = mapLevel(level), x0 = tx*MAP_TILE_SIZE, y0 = ty*MAP_TILE_SIZE;
  const w = Math.min(MAP_TILE_SIZE,idx.w-x0), h = Math.min(MAP_TILE_SIZE,idx.h-y0);
  const base = document.createElement('canvas'); base.width=w; base.height=h;
  const ctx = base.getContext('2d'), img = ctx.createImageData(w,h);
  const pixels = new Uint32Array(img.data.buffer);
  const occImg = occupied ? ctx.createImageData(w,h) : null;
  const occPixels = occImg ? new Uint32Array(occImg.data.buffer) : null;
  const {identity,colours,colourCount,occupation} = palette;
  for (let y=0; y<h; y++) for (let x=0; x<w; x++) {
    const i=(y0+y)*idx.w+x0+x, dst=y*w+x, p=idx.prov[i];
    const right=x0+x+1<idx.w ? idx.prov[i+1] : p;
    const down=y0+y+1<idx.h ? idx.prov[i+idx.w] : p;
    let edge;
    if (thick<2) {
      const boundary=p!==right || p!==down;
      edge=boundary && (mapShowProvinceBorders
        || identity[p]!==identity[right] || identity[p]!==identity[down]);
    } else {
      // Both sides of a border are inked, and at 3 the diagonals too, so the
      // line is 2-3 raster pixels wide and survives being averaged down.
      const gx=x0+x, gy=y0+y, left=gx>0 ? idx.prov[i-1] : p, up=gy>0 ? idx.prov[i-idx.w] : p;
      const near=(q)=>q!==p && (mapShowProvinceBorders || identity[p]!==identity[q]);
      edge=near(right)||near(down)||near(left)||near(up);
      if (!edge && thick>=3) {
        const l=gx>0, r=gx+1<idx.w, u=gy>0, d=gy+1<idx.h;
        edge=(u&&l&&near(idx.prov[i-idx.w-1]))||(u&&r&&near(idx.prov[i-idx.w+1]))
          ||(d&&l&&near(idx.prov[i+idx.w-1]))||(d&&r&&near(idx.prov[i+idx.w+1]));
      }
    }
    pixels[dst]=edge ? palette.edge : colours[p<colourCount ? p : colourCount];
    if (occPixels && !edge && p<occupation.length && occupation[p]>=0) occPixels[dst]=palette.occupied[p];
  }
  ctx.putImageData(img,0,0);
  let occ=null;
  if (occImg) {
    occ=document.createElement('canvas'); occ.width=w; occ.height=h;
    occ.getContext('2d').putImageData(occImg,0,0);
  }
  tile={base,occ}; mapTiles.set(key,tile);
  if (mapTiles.size>mapTileLimit()) mapTiles.delete(mapTiles.keys().next().value);
  return tile;
}

/* Smooth edges.

   The province map is a raster, and drawn a pixel at a time it shows its pixels once the view is zoomed in: a
   coastline that runs at a slant comes out as a staircase. Past a pixel and a half to the raster pixel each
   screen pixel instead asks the four raster pixels around it which region it belongs to, each voting by how near
   it is, and takes the winner: a staircase becomes the straight slant it stood for, and where two regions meet
   the line is drawn the same width on the screen at any zoom. The same colours and the same borders as the fast
   painter, so only the edges change. */
const mapSmooth = {sig: '', at: 0, timer: 0, force: false, KA: new Int32Array(4), PA: new Int32Array(4), WA: new Float64Array(4), SA: new Float64Array(4),
  t32: new Uint32Array(1), t8: null};
mapSmooth.t8 = new Uint8Array(mapSmooth.t32.buffer);
function mapSmoothMix(a, b, t) {
  const m = mapSmooth;
  m.t32[0] = a; const r0 = m.t8[0], g0 = m.t8[1], b0 = m.t8[2];
  m.t32[0] = b; const r1 = m.t8[0], g1 = m.t8[1], b1 = m.t8[2];
  m.t8[0] = r0 + (r1 - r0) * t; m.t8[1] = g0 + (g1 - g0) * t; m.t8[2] = b0 + (b1 - b0) * t; m.t8[3] = 255;
  return m.t32[0];
}
/* Paints the part of the map in view. Returns false when it declines (the view is moving, or too far out). */
function mapPaintSmooth(ctx, sc, date, s, cw, ch, dpr, palette) {
  const S = s * dpr;
  if (S < 1.4) return false;
  const m = mapSmooth, isWorld = ctx.canvas && ctx.canvas.id === 'mapcanvas';
  if (isWorld && !m.force) {
    // while the view is being dragged or zoomed the fast painter keeps up; the smooth one comes when it settles
    const now = performance.now(), sig = [mapOX.toFixed(2), mapOY.toFixed(2), s.toFixed(5), cw, ch].join('|');
    const moving = sig !== m.sig && now - m.at < 260;
    m.sig = sig; m.at = now;
    if (moving) {
      clearTimeout(m.timer);
      m.timer = setTimeout(() => { m.at = 0; mapRenderSoon(); }, 190);
      return false;
    }
  }
  const idx = mapLevel(0), pw = idx.w, ph = idx.h, prov = idx.prov;
  const W = Math.round(cw * dpr), H = Math.round(ch * dpr);
  const u0 = Math.max(0, Math.ceil(-mapOX * S)), u1 = Math.min(W, Math.floor((pw - mapOX) * S));
  const v0 = Math.max(0, Math.ceil(-mapOY * S)), v1 = Math.min(H, Math.floor((ph - mapOY) * S));
  const w = u1 - u0, h = v1 - v0;
  if (w <= 0 || h <= 0) return true;
  const {identity, colours, colourCount, occupation, occupied, edge} = palette;
  const showProv = mapShowProvinceBorders;
  const img = new ImageData(w, h), out = new Uint32Array(img.data.buffer);
  const occImg = sc ? new ImageData(w, h) : null, occ = occImg ? new Uint32Array(occImg.data.buffer) : null;
  const hwid = (showProv ? 0.55 : 0.72) * dpr;           // half the line, in screen pixels
  const thr = 2 * hwid / S, ramp = S * 0.5;
  // where each screen column falls among the raster pixels, worked out once
  const XA = new Int32Array(w), XB = new Int32Array(w), TX = new Float32Array(w);
  for (let u = 0; u < w; u++) {
    const f = mapOX + (u0 + u + 0.5) / S - 0.5, i = Math.floor(f);
    TX[u] = f - i; XA[u] = i < 0 ? 0 : i >= pw ? pw - 1 : i; XB[u] = i + 1 < 0 ? 0 : i + 1 >= pw ? pw - 1 : i + 1;
  }
  const KA = m.KA, PA = m.PA, WA = m.WA, SA = m.SA, wild = colours[colourCount];
  const occLen = occupation ? occupation.length : 0;
  for (let v = 0; v < h; v++) {
    const f = mapOY + (v0 + v + 0.5) / S - 0.5, i = Math.floor(f), ty = f - i;
    const ra = (i < 0 ? 0 : i >= ph ? ph - 1 : i) * pw, rb = (i + 1 < 0 ? 0 : i + 1 >= ph ? ph - 1 : i + 1) * pw;
    const row = v * w;
    for (let u = 0; u < w; u++) {
      const xa = XA[u], xb = XB[u];
      const p0 = prov[ra + xa], p1 = prov[ra + xb], p2 = prov[rb + xa], p3 = prov[rb + xb];
      let pick = p0, word, alpha = 0;
      if (p0 === p1 && p0 === p2 && p0 === p3) word = colours[p0 < colourCount ? p0 : colourCount];
      else {
        const tx = TX[u];
        PA[0] = p0; PA[1] = p1; PA[2] = p2; PA[3] = p3;
        WA[0] = (1 - tx) * (1 - ty); WA[1] = tx * (1 - ty); WA[2] = (1 - tx) * ty; WA[3] = tx * ty;
        for (let k = 0; k < 4; k++) { const p = PA[k]; KA[k] = showProv ? p : (p >= 0 && p < identity.length ? identity[p] : -1); }
        let bi = 0, bs = -1;
        for (let k = 0; k < 4; k++) {
          let t = 0; for (let j = 0; j < 4; j++) if (KA[j] === KA[k]) t += WA[j];
          SA[k] = t; if (t > bs + 1e-9) { bs = t; bi = k; }
        }
        const bk = KA[bi];
        let second = 0, secondKey = bk, bw = -1;
        for (let k = 0; k < 4; k++) {
          if (KA[k] === bk) { if (WA[k] > bw) { bw = WA[k]; pick = PA[k]; } }
          else if (SA[k] > second) { second = SA[k]; secondKey = KA[k]; }
        }
        word = colours[pick < colourCount ? pick : colourCount];
        if (second > 0) {
          const margin = bs - second;
          if (margin < thr + 1 / S) {
            alpha = (thr - margin) * ramp + 0.5;
            if (alpha > 1) alpha = 1;
            if (showProv && identity[pick] === identity[PA[KA[0] === secondKey ? 0 : KA[1] === secondKey ? 1 : KA[2] === secondKey ? 2 : 3]]) alpha *= 0.55;
            if (alpha > 0) word = alpha >= 0.999 ? edge : mapSmoothMix(word, edge, alpha);
          }
        }
      }
      out[row + u] = word;
      if (occ && alpha < 0.5 && pick >= 0 && pick < occLen && occupation[pick] >= 0) occ[row + u] = occupied[pick];
    }
  }
  ctx.putImageData(img, u0, v0);
  if (sc) sc.putImageData(occImg, u0, v0);
  return true;
}

function mapPaintTiles(ctx, sc, date, s, cw, ch, dpr) {
  // Choose a stable resolution near physical screen pixels, not an arbitrary
  // zoom=1 special case. Cap density at 2 for bounded work on high-DPI screens.
  let level=Math.max(0,Math.floor(Math.log2(1/(s*Math.min(dpr,2)))));
  const maxLevel=Math.ceil(Math.log2(Math.max(MAP.w,MAP.h)));
  level=Math.min(level,maxLevel);
  const x0=Math.max(0,mapOX), y0=Math.max(0,mapOY);
  const x1=Math.min(MAP.w,mapOX+cw/s), y1=Math.min(MAP.h,mapOY+ch/s);
  if (x1<=x0 || y1<=y0) return;
  // Keep the visible working set below the cache limit even on huge displays.
  while (level<maxLevel) {
    const span=MAP_TILE_SIZE*2**level;
    const count=(Math.ceil(x1/span)-Math.floor(x0/span))*(Math.ceil(y1/span)-Math.floor(y0/span));
    if (count<=mapTileLimit()/2) break;
    level++;
  }
  const idx=mapLevel(level), step=idx.step;
  const palette=mapTileState(date);
  if (mapPaintSmooth(ctx,sc,date,s,cw,ch,dpr,palette)) return;
  const firstX=Math.floor(x0/step/MAP_TILE_SIZE), firstY=Math.floor(y0/step/MAP_TILE_SIZE);
  const endX=Math.ceil(x1/step/MAP_TILE_SIZE), endY=Math.ceil(y1/step/MAP_TILE_SIZE);
  // Align shared edges to device pixels and use nearest sampling. This avoids
  // translucent hairlines between tiles and keeps boundaries crisp at any zoom.
    ctx.imageSmoothingEnabled=false;
  if(sc) sc.imageSmoothingEnabled=false;
  for(let ty=firstY;ty<endY;ty++) for(let tx=firstX;tx<endX;tx++) {
    const tile=mapTile(level,tx,ty,palette,!!sc,1);
    const lx=tx*MAP_TILE_SIZE, ly=ty*MAP_TILE_SIZE;
    const sx=Math.max(0,x0/step-lx), sy=Math.max(0,y0/step-ly);
    const ex=Math.min(tile.base.width,x1/step-lx), ey=Math.min(tile.base.height,y1/step-ly);
    const dx=Math.round(((lx+sx)*step-mapOX)*s*dpr)/dpr;
    const dy=Math.round(((ly+sy)*step-mapOY)*s*dpr)/dpr;
    const dw=Math.round(((lx+ex)*step-mapOX)*s*dpr)/dpr-dx;
    const dh=Math.round(((ly+ey)*step-mapOY)*s*dpr)/dpr-dy;
    ctx.drawImage(tile.base,sx,sy,ex-sx,ey-sy,dx,dy,dw,dh);
    if(sc) sc.drawImage(tile.occ,sx,sy,ex-sx,ey-sy,dx,dy,dw,dh);
  }
}

/* One tile of diagonal stripes, built once and used as a mask on the screen
   rather than painted into the map. On the screen the hatching keeps the same
   width however far the map is zoomed; baked into a 5,616-pixel raster, one
   stripe would be a hair at zoom 1 and half a province at zoom 24. */
let mapHatchTile = null;
let mapHatchFill = null;     // the CanvasPattern, which outlives the frame
function mapHatchPattern(ctx) {
  if (mapHatchFill) return mapHatchFill;
  if (!mapHatchTile) {
    const p = 9, ink = 3;
    mapHatchTile = document.createElement('canvas');
    mapHatchTile.width = mapHatchTile.height = p;
    const t = mapHatchTile.getContext('2d');
    const img = t.createImageData(p, p);
    for (let y = 0; y < p; y++) {
      for (let x = 0; x < p; x++) {
        const o = (y * p + x) * 4;
        img.data[o] = img.data[o + 1] = img.data[o + 2] = 255;
        // x + y wraps cleanly at the tile edge, so the stripes join up.
        // Three pixels on and six off, rather than the five and four it began
        // as: the occupier has to be legible, but it is the owner's province
        // and the owner's colour should still be the one the eye lands on.
        img.data[o + 3] = ((x + y) % p) < ink ? 255 : 0;
      }
    }
    t.putImageData(img, 0, 0);
  }
  // Held rather than remade each frame. A pattern is bound to the canvas that
  // created it, and the scratch canvas is kept, so one lasts as long as it.
  mapHatchFill = ctx.createPattern(mapHatchTile, 'repeat');
  return mapHatchFill;
}

/* A screen-sized canvas to build the hatched layer in, since masking with
   `destination-in` eats whatever else is on the canvas it runs on. */
let mapScratchCanvas = null;
function mapScratch(w, h) {
  if (!mapScratchCanvas) mapScratchCanvas = document.createElement('canvas');
  if (mapScratchCanvas.width !== w || mapScratchCanvas.height !== h) {
    mapScratchCanvas.width = w;
    mapScratchCanvas.height = h;
    // Resizing a canvas resets its context, so the pattern made from the old
    // one is no longer usable and has to be made again.
    mapHatchFill = null;
  }
  return mapScratchCanvas;
}

function mapFit(cw) {        // screen pixels per map pixel at zoom 1
  if (cw === undefined) {
    const canvas = document.getElementById('mapcanvas');
    cw = canvas.clientWidth || MAP.w;
  }
  return cw / MAP.w;
}

function mapClamp(cw, ch) {
  const canvas = document.getElementById('mapcanvas');
  // Reading `clientWidth` makes the browser settle the layout before it can
  // answer. The render already knows the size, so it passes it in rather than
  // asking again twice.
  if (cw === undefined) cw = canvas.clientWidth || MAP.w;
  if (ch === undefined) ch = canvas.clientHeight || MAP.h;
  const s = mapFit(cw) * mapZoom;
  const viewW = cw / s;
  const viewH = ch / s;
  mapOX = viewW >= MAP.w ? (MAP.w - viewW) / 2
                         : Math.min(Math.max(mapOX, 0), MAP.w - viewW);
  mapOY = viewH >= MAP.h ? (MAP.h - viewH) / 2
                         : Math.min(Math.max(mapOY, 0), MAP.h - viewH);
}

/* Provinces the last mapStacks() could not place, so the readout can own up
   to an under-drawn map instead of quietly showing a fraction of the army.
   With the base-game fallback in the mod loader this should stay at zero. */
let mapUnplaced = 0, mapUnplacedBrigades = 0;

/* The dots do not move when the map does. Panning changes where each one is
   drawn, not which ones there are or what is in them, so the grouping is kept
   until the save or the nation picker changes it -- the two things that can. */
let mapStackCache = null;
/* Who was at war with whom on a given date.

   The first version of this marked provinces where a *battle* was recorded in
   the interval before the save, which was wrong in both directions: a battle
   fought last month leaves nobody on the tile today, so peaceful garrisons got
   crossed swords, and a siege that has been grinding for a year without a
   pitched battle in that particular fortnight got nothing.

   What the map can say honestly is who is standing where. Two nations on one
   tile who are on opposite sides of a war that is running are fighting -- that
   is what being on the same tile as an enemy means in this game. It needs no
   guess about timing, and it cannot mark an empty province.

   Built once, since the wars do not depend on the view. */
let mapWarBook = null;
function mapEnemiesAt(date) {
  if (!mapWarBook) {
    const num = d => {
      const p = String(d).split('.');
      return (+p[0]) * 10000 + (+(p[1] || 1)) * 100 + (+(p[2] || 1));
    };
    mapWarBook = [];
    for (const w of (DATA.wars || [])) {
      if (!w.attackers.length || !w.defenders.length) continue;
      mapWarBook.push({
        from: w.start ? num(w.start) : 0,
        to: w.active || !w.end ? Infinity : num(w.end),
        a: new Set(w.attackers), d: new Set(w.defenders),
      });
    }
    mapWarBook.num = num;
  }
  const n = mapWarBook.num(date);
  return mapWarBook.filter(w => w.from <= n && n <= w.to);
}

/* The stacks on a contested tile, split into the two armies facing each other.

   Blending them was the thing that made a contested counter useless: "138k"
   over a province where 82k are besieging 56k says nothing anyone wants to
   know, and the band across the counter put the two sides' colours next to
   each other with no line between what they meant. Each side gets its own
   box and its own total; whoever is not in the war at all -- a neutral with
   troops parked in the middle -- keeps a box of their own on the end. */
function mapSides(stacks, fight) {
  if (!fight) return null;
  const bag = t => fight.a.includes(t) ? 0 : fight.d.includes(t) ? 1 : 2;
  const out = [[], [], []];
  for (const st of stacks) out[bag(st.tag)].push(st);
  return out.filter(g => g.length).map(g => ({
    stacks: g,
    men: g.reduce((n, a) => n + a.men, 0),
    n: g.reduce((n, a) => n + a.n, 0),
  }));
}

/* Are any two of these nations on opposite sides of a war running now? */
function mapContested(tags, wars) {
  if (tags.length < 2) return null;
  for (const w of wars) {
    const left = tags.filter(t => w.a.has(t));
    const right = tags.filter(t => w.d.has(t));
    if (left.length && right.length) return {a: left, d: right, war: w};
  }
  return null;
}

function mapStacks(date) {
  const stamp = date + '|' + (mapTags === null ? '*' : mapTags.join(','));
  if (mapStackCache && mapStackCache.stamp === stamp) {
    mapUnplaced = mapStackCache.unplaced;
    mapUnplacedBrigades = mapStackCache.unplacedBrigades;
    return mapStackCache.dots;
  }
  const armies = (MAP.armies || {})[date] || {};
  const wars = mapEnemiesAt(date);
  // `mapTags` is null until the picker is touched, which is what makes the
  // map open showing every nation. After that an empty list is a real
  // choice -- "None" -- and has to draw nothing rather than fall back to all.
  const wanted = mapTags === null ? null : new Set(mapTags);
  const dots = [];
  mapUnplaced = 0; mapUnplacedBrigades = 0;
  for (const pid in armies) {
    const spot = MAP.spots[pid];
    if (!spot) {
      mapUnplaced++;
      for (const a of armies[pid]) mapUnplacedBrigades += a[1];
      continue;
    }
    const stacks = armies[pid]
      .map(a => ({tag: MAP.tags[a[0]], n: a[1], mix: a[2],
                  // Reports written before strength was carried have three
                  // entries and no men in them; those fall back to regiments
                  // at full strength rather than reading as empty.
                  men: a.length > 3 ? a[3] : a[1] * 1000,
                  menMix: a.length > 4 ? a[4] : ''}))
      .filter(a => !wanted || wanted.has(a.tag));
    if (!stacks.length) continue;
    stacks.sort((a, b) => b.men - a.men);
    const fight = mapContested(stacks.map(a => a.tag), wars);
    dots.push({x: spot[0], y: spot[1], pid: +pid, stacks,
               total: stacks.reduce((s, a) => s + a.n, 0),
               men: stacks.reduce((s, a) => s + a.men, 0),
               fighting: fight,
               sides: mapSides(stacks, fight)});
  }
  dots.sort((a, b) => b.total - a.total);   // small stacks draw last, on top
  mapStackCache = {stamp, dots, unplaced: mapUnplaced,
                   unplacedBrigades: mapUnplacedBrigades};
  return dots;
}

/* A pointer or a wheel reports far more often than the screen redraws -- a
   120Hz trackpad or a high-rate mouse will fire several times between frames,
   and each one used to repaint. Every repaint past the first was thrown away
   unseen, and with occupation on each costs a second scaled blit of the raster
   plus a full-canvas mask, so the queue fell behind and the map dragged.

   Coalescing to one repaint per animation frame draws exactly what gets shown.
   The one-off callers -- picking a save, toggling a layer, clicking a marker --
   still call `mapRender` directly, since there is no storm to smooth there. */
let mapFrame = 0;
function mapRenderSoon() {
  if (mapFrame) return;
  mapFrame = requestAnimationFrame(() => { mapFrame = 0; mapRender(); });
}

/* Everyone alive at this save, land nobody owns included.

   Summing the nations would have been easier and would have been wrong: pops
   on land nobody has colonised yet belong to no nation, and they are 6.4% of
   the world in 1836 and none of it by 1908. A total built that way would climb
   as the map was carved up and read as people being born. */
function mapWorldPop(date) {
  const el = document.getElementById('mapworld');
  if (!el) return;
  const n = (DATA.worldPop || {})[date];
  if (!n) { el.textContent = ''; return; }
  const first = (DATA.worldPop || {})[DATA.dates[0]] || 0;
  const since = first && n !== first
    ? '  ' + (n > first ? '+' : '−')
      + Math.abs((n / first - 1) * 100).toFixed(1) + '% since ' + DATA.dates[0]
    : '';
  el.textContent = '·  world population ' + n.toLocaleString() + since;
}

/* Country names.

   Where names go is worked out once per save (and, for the population map, per
   frame) on a coarse grid of the province map. Every country is split into its
   unbroken pieces. For each of the biggest pieces, and always the piece the
   capital is in, a handful of spots are tried and the biggest text that fits
   inside the piece around each -- on one line or two -- is found. A spot is
   scored on that size and on how close it is to the middle of the piece, where
   the middle is weighted by province rather than by area, so it leans toward
   the settled, closely-divided land rather than the empty north of Canada.
   The winning spot fixes the label's size in map units; drawing it afterwards
   is a multiplication by the zoom, so panning costs nothing.

   A country with several pieces is named on each one that has room, which is
   how Belgium turns up in Brussels and in the Congo. Names too small to read
   at the current zoom are left off and appear as the map is zoomed in; one
   that would run over another already placed is dropped, biggest piece first. */
const MAP_NAME_CELL = 6;
let mapNameCaches = new Map(), mapNameWidth = new Map(), mapProvStats = null, mapNameFontCache = '';
/* Map labels are set in the report's condensed face, the way a printed atlas
   sets them: narrow enough that a long name takes a little less of a small
   country, and with a thin halo instead of the heavy outline that made the
   letters look swollen. */
function mapNameFont() {
  return '"Barlow Condensed", "Arial Narrow", "Helvetica Neue", Arial, sans-serif';
}
function mapNameMeasure(ctx, text) {
  let w = mapNameWidth.get(text);
  if (w === undefined) {
    ctx.font = '600 100px ' + mapNameFont();
    w = ctx.measureText(text).width;
    mapNameWidth.set(text, w);
  }
  return w;
}
function mapProvinceStats() {
  if (!mapProvStats) {
    const top = populationProvinceTop();
    const area = new Float32Array(top + 1), sx = new Float64Array(top + 1), sy = new Float64Array(top + 1);
    for (let y = 0; y < MAP.h; y++) {
      const row = y * MAP.w;
      for (let x = 0; x < MAP.w; x++) {
        const p = mapProv[row + x];
        if (p >= 0 && p <= top) { area[p]++; sx[p] += x; sy[p] += y; }
      }
    }
    mapProvStats = {area, sx, sy, top};
  }
  return mapProvStats;
}
function mapNameLayout(ctx, date, win) {
  const key = date + '|' + (win ? [win.x0 | 0, win.y0 | 0, win.x1 | 0, win.y1 | 0].join(',') : 'all');
  const hit = mapNameCaches.get(key);
  if (hit) return hit;
  mapDecoded();
  const ps = mapProvinceStats();
  const wx0 = win ? Math.max(0, Math.floor(win.x0)) : 0, wy0 = win ? Math.max(0, Math.floor(win.y0)) : 0;
  const wx1 = win ? Math.min(MAP.w, Math.ceil(win.x1)) : MAP.w, wy1 = win ? Math.min(MAP.h, Math.ceil(win.y1)) : MAP.h;
  const C = win ? Math.max(2, Math.min(6, Math.round((wx1 - wx0) / 280))) : MAP_NAME_CELL;
  const gw = Math.max(1, Math.ceil((wx1 - wx0) / C)), gh = Math.max(1, Math.ceil((wy1 - wy0) / C)), N = gw * gh;
  const own = mapOwners[date] ? mapOwners[date].own : new Map();
  const cell = new Int16Array(N), pv = new Int32Array(N);   // owner (-1 unclaimed, -2 sea), province
  for (let y = 0; y < gh; y++) {
    const my = Math.min(wy1 - 1, wy0 + y * C + (C >> 1)) * MAP.w;
    for (let x = 0; x < gw; x++) {
      const p = mapProv[my + Math.min(wx1 - 1, wx0 + x * C + (C >> 1))];
      pv[y * gw + x] = p;
      cell[y * gw + x] = p < 0 || mapSea.has(p) ? -2 : (own.has(p) ? own.get(p) : -1);
    }
  }
  // connected pieces of each country
  const comp = new Int32Array(N).fill(-1), queue = new Int32Array(N), pieces = [];
  for (let i = 0; i < N; i++) {
    if (cell[i] < 0 || comp[i] >= 0) continue;
    const id = pieces.length, o = cell[i];
    let head = 0, tail = 0; queue[tail++] = i; comp[i] = id;
    let area = 0, sw = 0, sx = 0, sy = 0;
    while (head < tail) {
      const j = queue[head++]; area++;
      const x = j % gw, y = (j / gw) | 0, p = pv[j];
      const w = p >= 0 && p <= ps.top && ps.area[p] > 0 ? 1 / ps.area[p] : 1e-4;
      sw += w; sx += w * x; sy += w * y;
      if (x > 0 && comp[j - 1] < 0 && cell[j - 1] === o) { comp[j - 1] = id; queue[tail++] = j - 1; }
      if (x < gw - 1 && comp[j + 1] < 0 && cell[j + 1] === o) { comp[j + 1] = id; queue[tail++] = j + 1; }
      if (y > 0 && comp[j - gw] < 0 && cell[j - gw] === o) { comp[j - gw] = id; queue[tail++] = j - gw; }
      if (y < gh - 1 && comp[j + gw] < 0 && cell[j + gw] === o) { comp[j + gw] = id; queue[tail++] = j + gw; }
    }
    pieces.push({o, area, id, cx: sx / sw, cy: sy / sw, best: i, bd: -1, cap: false, cand: null});
  }
  // distance from the nearest border of the piece, two sweeps
  const dist = new Float32Array(N), BIG = 1e6, D = 1.414;
  for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
    const i = y * gw + x, c = comp[i];
    if (c < 0) { dist[i] = 0; continue; }
    const edge = x === 0 || y === 0 || x === gw - 1 || y === gh - 1
      || comp[i - 1] !== c || comp[i + 1] !== c || comp[i - gw] !== c || comp[i + gw] !== c;
    dist[i] = edge ? 1 : BIG;
  }
  for (let y = 1; y < gh; y++) for (let x = 1; x < gw - 1; x++) {
    const i = y * gw + x; if (dist[i] <= 1) continue;
    dist[i] = Math.min(dist[i], dist[i - 1] + 1, dist[i - gw] + 1, dist[i - gw - 1] + D, dist[i - gw + 1] + D);
  }
  for (let y = gh - 2; y >= 0; y--) for (let x = gw - 2; x >= 1; x--) {
    const i = y * gw + x; if (dist[i] <= 1) continue;
    dist[i] = Math.min(dist[i], dist[i + 1] + 1, dist[i + gw] + 1, dist[i + gw + 1] + D, dist[i + gw - 1] + D);
  }
  for (const pc of pieces) pc.bd = -1;
  for (let i = 0; i < N; i++) {
    const c = comp[i]; if (c < 0) continue;
    if (dist[i] > pieces[c].bd) { pieces[c].bd = dist[i]; pieces[c].best = i; }
  }
  // which pieces to name: each country's biggest, and the one with its capital
  const byOwner = new Map();
  for (const pc of pieces) { if (!byOwner.has(pc.o)) byOwner.set(pc.o, []); byOwner.get(pc.o).push(pc); }
  const chosen = [];
  for (const [o, list] of byOwner) {
    list.sort((a, b) => b.area - a.area);
    const pick = new Set(list.filter(pc => pc.area >= 8).slice(0, 8));
    const capP = Number(MAP.capitals && MAP.capitals[date] && MAP.capitals[date][MAP.tags[o]]);
    if (Number.isFinite(capP) && capP >= 0 && capP <= ps.top && ps.area[capP] > 0) {
      const cx = Math.round((ps.sx[capP] / ps.area[capP] - wx0) / C), cy = Math.round((ps.sy[capP] / ps.area[capP] - wy0) / C);
      let found = null;
      for (let d = 0; d <= 2 && !found; d++) for (let dy = -d; dy <= d && !found; dy++) for (let dx = -d; dx <= d; dx++) {
        const x = cx + dx, y = cy + dy;
        if (x < 0 || y < 0 || x >= gw || y >= gh) continue;
        const c = comp[y * gw + x];
        if (c >= 0 && pieces[c].o === o) { found = pieces[c]; break; }
      }
      if (found) { found.cap = true; pick.add(found); }
    }
    for (const pc of pick) chosen.push(pc);
  }
  for (const pc of chosen) pc.cand = [];
  for (const pc of chosen) {
    // a few spots spread over the piece, always the deepest one and the one nearest its middle
    pc.stride = Math.max(1, Math.round(Math.sqrt(pc.area / 24)));
    pc.cand.push(pc.best);
  }
  for (let y = 0; y < gh; y++) for (let x = 0; x < gw; x++) {
    const i = y * gw + x, c = comp[i];
    if (c < 0) continue;
    const pc = pieces[c];
    if (!pc.cand) continue;
    if (x % pc.stride === 0 && y % pc.stride === 0 && dist[i] >= 1.5) pc.cand.push(i);
  }
  const labels = [];
  for (const pc of chosen) {
    const o = pc.o, tag = MAP.tags[o]; if (!tag) continue;
    const name = nameOf(tag).toUpperCase();
    const w1 = mapNameMeasure(ctx, name);
    const variants = [{lines: [name], w: w1}];
    const sp = [...name].map((ch, k) => ch === ' ' ? k : -1).filter(k => k > 0);
    if (sp.length) {
      const mid = name.length / 2, k = sp.reduce((a, b) => Math.abs(b - mid) < Math.abs(a - mid) ? b : a);
      const a = name.slice(0, k), b = name.slice(k + 1);
      variants.push({lines: [a, b], w: Math.max(mapNameMeasure(ctx, a), mapNameMeasure(ctx, b))});
    }
    // the candidate nearest the middle
    let near = pc.best, nd = Infinity;
    for (const i of pc.cand) {
      const d = Math.hypot(i % gw - pc.cx, ((i / gw) | 0) - pc.cy);
      if (d < nd) { nd = d; near = i; }
    }
    const spots = new Set(pc.cand); spots.add(near);
    const GAP = 4, id = pc.id, Rs = Math.max(3, .3 * Math.sqrt(pc.area));
    const fits = [];
    for (const spot of spots) {
      const ax = spot % gw, ay = (spot / gw) | 0;
      /* The stretch of row `y` belonging to this piece. A lake or a patch of
         someone else's land inside it, up to four cells across, does not end
         the stretch: a name may sit across a small gap. */
      const runAt = (y) => {
        if (y < 0 || y >= gh) return null;
        const row = y * gw;
        let at = -1;
        for (let d = 0; d <= 3 && at < 0; d++) {
          if (ax - d >= 0 && comp[row + ax - d] === id) at = ax - d;
          else if (ax + d < gw && comp[row + ax + d] === id) at = ax + d;
        }
        if (at < 0) return null;
        let l = at, r = at;
        for (;;) {
          if (l > 0 && comp[row + l - 1] === id) { l--; continue; }
          let j = -1;
          for (let g = 2; g <= GAP + 1 && l - g >= 0; g++) if (comp[row + l - g] === id) { j = l - g; break; }
          if (j < 0) break;
          l = j;
        }
        for (;;) {
          if (r < gw - 1 && comp[row + r + 1] === id) { r++; continue; }
          let j = -1;
          for (let g = 2; g <= GAP + 1 && r + g < gw; g++) if (comp[row + r + g] === id) { j = r + g; break; }
          if (j < 0) break;
          r = j;
        }
        return [l, r + 1];
      };
      const mid = runAt(ay); if (!mid) continue;
      const dd = Math.hypot(ax - pc.cx, ay - pc.cy), pull = 1 / (1 + 2 * (dd / Rs) * (dd / Rs));
      const hMax = Math.min(70, Math.ceil(dist[spot] * 1.5) + 4);
      let here = null;
      for (const v of variants) {
        const lineH = .74, gap = .26, ink = v.lines.length * lineH + (v.lines.length - 1) * gap;
        let L = mid[0], R = mid[1];
        for (let h = 0; h <= hMax; h++) {
          if (h > 0) {
            const up = runAt(ay - h), dn = runAt(ay + h);
            if (!up || !dn) break;
            L = Math.max(L, up[0], dn[0]); R = Math.min(R, up[1], dn[1]);
            if (R <= L) break;
          }
          const f = Math.min((R - L) * 100 / v.w, (2 * h + 1) / ink) * .9;
          if (!here || f > here.f) here = {f, pull, lines: v.lines, cx: (L + R) / 2, cy: ay + .5};
        }
      }
      if (here) fits.push(here);
    }
    /* Of the spots, the one nearest the middle of the piece whose text is
       still more than half the size of the best one. Taking the single biggest
       put names in the emptiest corner (Nunavut for Canada); taking only the
       middle gave tiny text, or none, where the middle is full of holes. */
    let fmax = 0, biggest = null;
    for (const f of fits) if (f.f > fmax) { fmax = f.f; biggest = f; }
    let bestFit = null;
    for (const f of fits) {
      if (f.f < .55 * fmax) continue;
      if (!bestFit || f.pull > bestFit.pull + 1e-9 || (Math.abs(f.pull - bestFit.pull) <= 1e-9 && f.f > bestFit.f)) bestFit = f;
    }
    if (!bestFit || bestFit.f * C < 3) continue;
    const at = f => ({lines: f.lines, x: wx0 + f.cx * C, y: wy0 + f.cy * C, f: f.f * C});
    // `big` is the roomiest spot, used when the central one is too small to read at this zoom
    labels.push({o, ...at(bestFit), big: biggest && biggest !== bestFit ? at(biggest) : null, area: pc.area});
  }
  labels.sort((a, b) => b.area - a.area);
  if (mapNameCaches.size > 12) mapNameCaches.delete(mapNameCaches.keys().next().value);
  mapNameCaches.set(key, labels);
  return labels;
}
/* Draws a set of laid-out names. `o.s` is device pixels per map pixel and
   `o.k` device pixels per CSS pixel, so the 8px floor and 30px ceiling are the
   size the eye sees whatever the screen's density. */
function mapDrawNameSet(ctx, labels, o) {
  ctx.save();
  ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  const placed = [], family = mapNameFont(), k = o.k, maxFs = o.maxFs || 30;
  for (let lb of labels) {
    if (o.skip && o.skip.has(lb.o)) continue;
    let fs = lb.f * o.s / k;
    if (fs < 8 && lb.big && lb.big.f * o.s / k >= 8) { lb = {o: lb.o, ...lb.big}; fs = lb.f * o.s / k; }
    if (fs < 8) continue;
    fs = Math.min(fs, maxFs) * k;
    const sx = (lb.x - o.x0) * o.s, sy = (lb.y - o.y0) * o.s;
    // lines of text: the name, then the statistic being mapped in a smaller face beneath
    const items = o.showNames === false ? [] : lb.lines.map(text => ({text, size: fs}));
    const val = o.valueText ? o.valueText(lb.o) : null;
    if (val && fs * .8 / k >= 8) items.push({text: val, size: fs * .8, value: true});
    if (!items.length) continue;
    let wMax = 0, total = 0;
    for (const it of items) { wMax = Math.max(wMax, mapNameMeasure(ctx, it.text) * it.size / 100); total += it.size * .9; }
    const box = {x0: sx - wMax / 2, x1: sx + wMax / 2, y0: sy - total / 2, y1: sy + total / 2};
    if (box.x1 < 0 || box.y1 < 0 || box.x0 > o.W || box.y0 > o.H) continue;
    let clash = false;
    for (const q of placed) {
      if (box.x0 < q.x1 + 4 * k && box.x1 > q.x0 - 4 * k && box.y0 < q.y1 + 2 * k && box.y1 > q.y0 - 2 * k) { clash = true; break; }
    }
    if (clash) continue;
    placed.push(box);
    let cursor = sy - total / 2;
    for (const it of items) {
      const h = it.size * .9, yy = cursor + h / 2;
      cursor += h;
      ctx.font = `600 ${it.size}px ${family}`;
      ctx.lineWidth = Math.max(1.5 * k, it.size * .13);
      ctx.strokeStyle = it.value ? 'rgba(10,16,22,.8)' : 'rgba(10,16,22,.78)';
      ctx.strokeText(it.text, sx, yy);
      ctx.fillStyle = it.value ? 'rgba(255,230,150,.97)' : 'rgba(255,248,232,.94)';
      ctx.fillText(it.text, sx, yy);
    }
  }
  ctx.restore();
}
function mapPaintNames(ctx, date, s, cw, ch) {
  const L = mapLayer && mapShowValues && !mapLayerIsProvince(mapLayer) ? mapLayerInfo(date) : null;
  const valueOf = L ? idx => { const tag = MAP.tags[idx]; return L.value.has(tag) ? mapLayerFormat(L, L.value.get(tag)) : null; } : null;
  mapDrawNameSet(ctx, mapNameLayout(ctx, date), {x0: mapOX, y0: mapOY, s, k: 1, W: cw, H: ch, valueText: valueOf, showNames: mapShowNames});
}

function mapRender() {
  if (!MAP) return;
  const canvas = document.getElementById('mapcanvas');
  const date = document.getElementById('mapsave').value || DATA.lastDate;
  document.getElementById('mapdate').textContent = date;
  mapWorldPop(date);          // beside the date it was counted on
  mapLayerLegend(date);
  mapTileState(date);

  const dpr = window.devicePixelRatio || 1;
  const cw = canvas.clientWidth || MAP.w, ch = canvas.clientHeight || MAP.h;
  if (canvas.width !== Math.round(cw * dpr) || canvas.height !== Math.round(ch * dpr)) {
    canvas.width = Math.round(cw * dpr);
    canvas.height = Math.round(ch * dpr);
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  // Extend the ocean into the space around the fitted map in a tall atlas.
  ctx.fillStyle = `rgb(${MAP_WATER.join(',')})`;
  ctx.fillRect(0, 0, cw, ch);

  mapClamp(cw, ch);
  const s = mapFit(cw) * mapZoom;
  const scratch = mapHatchOccupied && mapOccAny ? mapScratch(canvas.width,canvas.height) : null;
  const sc = scratch ? scratch.getContext('2d') : null;
  if (sc) {
    sc.setTransform(dpr,0,0,dpr,0,0);
    sc.clearRect(0,0,cw,ch);
  }
  mapPaintTiles(ctx,sc,date,s,cw,ch,dpr);
  if (sc) {
    sc.globalCompositeOperation='destination-in';
    sc.fillStyle=mapHatchPattern(sc);
    sc.fillRect(0,0,cw,ch);
    sc.globalCompositeOperation='source-over';
    ctx.drawImage(scratch,0,0,cw,ch);
  }

  if (mapShowNames || (mapLayer && mapShowValues && !mapLayerIsProvince(mapLayer))) mapPaintNames(ctx, date, s, cw, ch);

  mapDots = mapStacks(date);
  // markers grow with zoom, but slower than the map, so a dense theatre thins
  // out as you go in instead of turning into one blob
  const grow = Math.pow(mapZoom, 0.45);
  const labelled = [];
  /* Province anchors in a dense theatre are closer together than a counter is
     wide, so two of them land on top of each other and neither number can be
     read -- which is what made the map look broken rather than busy. The
     stacks are drawn biggest first, and one that would cover a counter already
     placed is held back rather than drawn over it. Nothing is lost: the count
     of what is holding back is put on the readout, and zooming separates the
     anchors until they all fit, since counters grow slower than the map. */
  const placed = [];
  mapCrowded = 0;
  for (const dot of mapDots) {
    dot.sx = (dot.x - mapOX) * s;
    dot.sy = (dot.y - mapOY) * s;
    /* Every counter the same size -- sizing them by strength meant a big army
       drew a block several times the width of its neighbours, which buried
       them and made adjacent provinces collide. The number inside says how
       big the stack is, and says it exactly rather than by area.

       What the size does carry is how much detail there is room for. Zoomed
       out the counter is a small mark that answers "who has troops, and
       where"; zoomed in it grows into a block with the strength written in
       it. So it starts smaller than it used to and grows faster. */
    const half = Math.max(2.2, Math.min(14, 2.9 * Math.pow(mapZoom, 0.72)));
    dot.sr = half;                      // hit testing still works in radii
    const hw = half * 1.7, hh = half * 0.95;
    dot.hw = hw; dot.hh = hh;
    if (dot.sx < -30 || dot.sy < -30 || dot.sx > cw + 30 || dot.sy > ch + 30) continue;
    // Overlapping by more than half in both directions is the point at which
    // the number underneath stops being readable.
    // A contested tile draws a counter a side, so it needs the room of both
    // before anything else is allowed to sit next to it.
    const boxes = dot.sides ? dot.sides.length : 1;
    /* A contested tile draws a box a side, but not two full-width ones: at
       full width the pair was two and a half times a plain counter and buried
       whatever province sat next to it. Each side is drawn at four fifths,
       touching, so the pair comes to about 1.6 counters rather than 2.4. */
    const sideNarrow = boxes > 1 ? 0.8 : 1;
    const reach = half * 1.7 * boxes * sideNarrow;
    /* Two counters overlap when the distance between their centres is less
       than their half-widths added together. The first version halved that
       sum, which let them sit half on top of each other and still pass -- so
       the map still had counters with their numbers half buried. */
    /* A hair of overlap is allowed -- a counter clipping a neighbour's frame
       by a few per cent costs nothing, while demanding perfect separation hid
       four times as many. */
    let hidden = false;
    for (const p of placed) {
      if (Math.abs(p.x - dot.sx) < (reach + p.reach) * 0.72
          && Math.abs(p.y - dot.sy) < hh * 1.5) {
        hidden = true;
        break;
      }
    }
    /* A held-back counter still leaves a pip where it stands.

       Dropping it entirely was worse than the overlap it was avoiding: fifty
       brigades in Udine were simply not on the map, and the only way to find
       them was to hover apparently empty ground. A pip says "troops here, the
       number is a hover away", which is what the zoomed-out view is for. It
       reserves no space of its own, so it cannot push a third counter out in
       turn. */
    if (hidden) {
      mapCrowded++;
      const r = Math.max(1.6, half * 0.42);
      ctx.beginPath();
      ctx.arc(dot.sx, dot.sy, r, 0, Math.PI * 2);
      ctx.fillStyle = mapDim(mapColourOf(dot.stacks[0].tag, mapSaveDate()) || '#ffffff');
      ctx.fill();
      ctx.lineWidth = Math.min(1.2, .5 * grow);
      ctx.strokeStyle = dot.fighting ? '#ff5c33' : 'rgba(255,240,214,.75)';
      ctx.stroke();
      continue;
    }
    placed.push({x: dot.sx, y: dot.sy, reach});
    const ink = t => mapDim(mapColourOf(t, mapSaveDate()) || '#ffffff');
    const x0 = dot.sx - hw, y0 = dot.sy - hh, ww = hw * 2, hgt = hh * 2;

    /* Somewhere fought over since the last save gets a burst behind its
       counter -- spikes radiating past the corners, the way a fight is drawn
       on a map. Behind rather than over, so it never touches the number; a
       shape rather than a colour, because the map is already made of colour
       and an orange edge was lost against whichever nation owned the ground.
       The first go put small sabres above the counter, which collided with
       whatever was drawn north of it and vanished at anything but full zoom. */
    const inFight = mapShowBattles && dot.fighting;
    // Below this the diamond is smaller than the counter it sits behind
    // and only its tips show, so the counter's own edge carries it instead.
    const burstFits = half >= 4.5;

    /* One box, or one box a side where two armies are facing each other.
       Each is banded by the nations in it, in proportion to their men. */
    const groups = dot.sides || [{stacks: dot.stacks, men: dot.men, n: dot.total}];
    const gap = 0;               // the sides touch; a rule marks the join
    const bw = ww * sideNarrow;
    const boxW = bw * groups.length;
    let bx = dot.sx - boxW / 2;
    dot.boxes = [];
    /* The diamond goes behind the pair, which is where it read best -- but
       sized so it stays a diamond. The version that scaled its width with the
       box count and left its height alone came out a flattened lozenge with
       points jutting out either side; giving it height in proportion keeps it
       near 1.4:1, which reads as a shape rather than a smear. */
    if (inFight && burstFits) {
      const rx = boxW / 2 + half * 0.6, ry = hh + half * 1.35;
      ctx.beginPath();
      ctx.moveTo(dot.sx, dot.sy - ry);
      ctx.lineTo(dot.sx + rx, dot.sy);
      ctx.lineTo(dot.sx, dot.sy + ry);
      ctx.lineTo(dot.sx - rx, dot.sy);
      ctx.closePath();
      ctx.fillStyle = '#a82c14';
      ctx.fill();
      ctx.lineWidth = Math.min(1.3, .55 * grow);
      ctx.strokeStyle = 'rgba(255,196,150,.9)';
      ctx.stroke();
    }
    groups.forEach((g, gi) => {
      ctx.fillStyle = ink(g.stacks[0].tag);
      ctx.fillRect(bx, y0, bw, hgt);
      if (g.stacks.length > 1 && bw >= 8) {
        let at = bx;
        for (const part of g.stacks) {
          const seg = bw * (part.men / Math.max(1, g.men));
          ctx.fillStyle = ink(part.tag);
          ctx.fillRect(at, y0, seg, hgt);
          at += seg;
        }
        if (bw >= 16) {
          ctx.lineWidth = Math.min(1.1, .45 * grow);
          ctx.strokeStyle = 'rgba(0,0,0,.6)';
          at = bx;
          for (const part of g.stacks) {
            at += bw * (part.men / Math.max(1, g.men));
            ctx.beginPath();
            ctx.moveTo(at, y0); ctx.lineTo(at, y0 + hgt);
            ctx.stroke();
          }
        }
      }
      dot.boxes.push({x: bx + bw / 2, y: dot.sy, men: g.men, w: bw});
      bx += bw;
      // A bright rule where two sides meet, so the join is not read as one
      // nation's colour running into the next.
      if (gi < groups.length - 1) {
        ctx.lineWidth = Math.max(1, Math.min(2, .9 * grow));
        ctx.strokeStyle = 'rgba(255,232,200,.95)';
        ctx.beginPath();
        ctx.moveTo(bx, y0); ctx.lineTo(bx, y0 + hgt);
        ctx.stroke();
      }
    });
    /* A pale edge, which is what survives on a dark nation's land -- unless
       this province is being fought over and the counter is too small for the
       burst to show around it, in which case the edge itself carries it. At
       twelve pixels across there is no room for a symbol, but there is room
       for a colour. */
    ctx.lineWidth = inFight && !burstFits
      ? Math.max(1.4, Math.min(2.2, 1.1 * grow)) : Math.min(1.6, .7 * grow);
    ctx.strokeStyle = inFight && !burstFits
      ? '#ff5c33' : 'rgba(255,240,214,.7)';
    for (const b of dot.boxes) ctx.strokeRect(b.x - b.w / 2, y0, b.w, hgt);

    if (mapPinned && mapPinned.pid === dot.pid) {
      ctx.lineWidth = 2.4;
      ctx.strokeStyle = '#ffffff';
      for (const b of dot.boxes) ctx.strokeRect(b.x - b.w / 2, y0, b.w, hgt);
    }
    labelled.push(dot);
  }
  // Numerals last, so a small stack drawn over a big one cannot have its
  // count half-covered. Only where the circle can hold the digits: below
  // that the number would be a smudge, and the count is a hover away.
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  for (const dot of labelled) {
    for (const box of dot.boxes) {
      // Men, not regiments: it is what the counter is sized on and what
      // changes when a stack takes casualties. Rounded to thousands past 10k,
      // where the exact figure is neither readable at this size nor what
      // anyone is asking of a glance. On a contested tile each side carries
      // its own, so the counter reads as the matchup it is.
      const text = box.men >= 10000
        ? Math.round(box.men / 1000).toLocaleString() + 'k'
        : box.men.toLocaleString();
      // Fitted to the box rather than a radius: monospace digits run about
      // 0.6em wide, so the width test is against the count of them.
      const size = Math.min(dot.hh * 1.6, box.w * 1.4 / text.length);
      if (size < 7) continue;
      ctx.font = `600 ${size.toFixed(1)}px "IBM Plex Mono", monospace`;
      ctx.lineWidth = Math.max(1.6, size / 5);
      ctx.strokeStyle = 'rgba(0,0,0,.55)';
      ctx.strokeText(text, box.x, box.y);
      ctx.fillStyle = '#F6ECD8';
      ctx.fillText(text, box.x, box.y);
    }
  }
  document.getElementById('mapzoom').textContent = mapZoom.toFixed(1) + '×';
  mapShow(mapPinned);
}

function mapIdle() {
  const shown = mapDots.reduce((s, d) => s + d.total, 0);
  document.getElementById('mapreadout').innerHTML =
    `<span class="rk">stacks</span> <b>${mapDots.length.toLocaleString()}</b>`
    + (mapCrowded
        ? `<span><span class="rk">drawn as pips, too close to label</span> `
          + `<b>${mapCrowded.toLocaleString()}</b> <span class="rk">\u2014 zoom in`
          + `</span></span>` : '')
    + `<span><span class="rk">brigades shown</span> <b>${shown.toLocaleString()}</b></span>`
    + `<span><span class="rk">shading</span> <b>owner</b>`
    + `<span class="rk">${mapHatchOccupied
        ? (mapOccAny ? ', occupied land hatched' : ', nothing occupied') : ''}</span></span>`
    + (mapUnplaced
        ? `<span><span class="rk">no map position</span> `
          + `<b>${mapUnplaced.toLocaleString()}</b>`
          + `<span class="rk"> provinces, ${mapUnplacedBrigades.toLocaleString()} brigades</span></span>`
        : '')
    + `<span class="rk">hover the land for its owner, a marker for its armies</span>`;
}

/* The province under the cursor, which is the painting's own lookup run
   backwards: `mapProv` holds a province id per raster pixel. */
function mapProvinceAt(p) {
  if (!mapProv) return -1;
  const s = mapFit() * mapZoom;
  const x = Math.floor(mapOX + p.x / s), y = Math.floor(mapOY + p.y / s);
  if (x < 0 || y < 0 || x >= MAP.w || y >= MAP.h) return -1;
  return mapProv[y * MAP.w + x];
}

/* Who owns a province and who is standing on it, as readout spans. Hatching
   says a province is held by somebody else, but no pattern can say *which*
   nation owns the ground under it once a stripe is across it -- so the readout
   names both outright, which is the one answer that is never ambiguous. */
function landBits(pid) {
  const date = document.getElementById('mapsave').value || DATA.lastDate;
  const book = (mapOwners || {})[date] || {own: new Map(), occ: new Map()};
  const tagOf = idx => (idx === undefined ? null : MAP.tags[idx]);
  const own = tagOf(book.own.get(pid)), occ = tagOf(book.occ.get(pid));
  const chip = (label, tag) => `<span><span class="rk">${label}</span> `
    + `<b style="color:${mapColourOf(tag, mapSaveDate()) || '#fff'}">${tag}</b>`
    + (nameOf(tag) === tag ? '' : ` <span class="rk">${nameOf(tag)}</span>`)
    + `</span>`;
  if (!own) return [`<span class="rk">unclaimed</span>`];
  const L = mapLayer && !mapLayerIsProvince(mapLayer) ? mapLayerInfo(date) : null;
  const figure = mapLayer && mapLayerIsProvince(mapLayer) ? mapProvinceFigure(date, pid)
    : L ? `<span><span class="rk">${L.def.label}</span> <b>`
    + (L.value.has(own) ? mapLayerFormat(L, L.value.get(own)) : 'no data') + `</b></span>` : '';
  return occ ? [chip('owned by', own), figure, chip('held by', occ)]
             : [chip('owned by', own), figure];
}

/* The little box that follows the pointer: the province, who owns it, and
   whatever the map is being coloured by, so the figure is under the cursor
   instead of in a panel that is shut by default. */
/* Names as the saves have them. The mod's own names are the starting point,
   but GFM renames provinces and states depending on who holds them, and the
   save records the name in force: the scanner sends only the changes, by date. */
function mapNameAt(table, pid, date) {
  const list = table && table[pid];
  if (!list) return null;
  const at = DATA.dates.indexOf(date);
  let found = null;
  for (const [d, n] of list) { if (DATA.dates.indexOf(d) <= at) found = n; else break; }
  return found;
}
const mapSaveDate = () => document.getElementById('mapsave').value || DATA.lastDate;
const mapProvinceName = (pid, date) => mapNameAt(MAP.provinceNameChanges, pid, date || mapSaveDate())
  || (MAP.names && MAP.names[pid]) || ('Province ' + pid);
function mapStateName(pid, date) {
  const custom = mapNameAt(MAP.stateNameChanges, pid, date || mapSaveDate());
  if (custom) return custom;
  const r = (MAP.provinceRegions || {})[pid];
  return r ? ((MAP.stateNames || {})[r] || '') : '';
}
function mapTipHide() { const tip = document.getElementById('maptip'); if (tip) tip.hidden = true; }
function mapTipShow(e, pid) {
  const tip = document.getElementById('maptip');
  if (!tip) return;
  if (pid < 0 || mapSea.has(pid) || !mapOwnerAt(pid)) { tip.hidden = true; return; }
  const name = mapProvinceName(pid), state = mapStateName(pid);
  tip.innerHTML = `<span class="tip-name">${name}</span>`
    + (state && state !== name ? `<span><span class="rk">state</span> ${state}</span>` : '') + landBits(pid).join('');
  tip.hidden = false;
  const host = tip.parentElement.getBoundingClientRect();
  let x = e.clientX - host.left + 16, y = e.clientY - host.top + 16;
  if (x + tip.offsetWidth > host.width - 8) x = e.clientX - host.left - tip.offsetWidth - 14;
  if (y + tip.offsetHeight > host.height - 8) y = e.clientY - host.top - tip.offsetHeight - 14;
  tip.style.left = Math.max(4, x) + 'px'; tip.style.top = Math.max(4, y) + 'px';
}

/* Land with no army on it still has an owner worth naming. */
function mapShowLand(pid) {
  if (pid < 0 || mapSea.has(pid)) return mapIdle();
  const name = mapProvinceName(pid), state = mapStateName(pid);
  document.getElementById('mapreadout').innerHTML =
    `<span class="rk">${name}</span>` + (state && state !== name ? `<span><span class="rk">state</span> ${state}</span>` : '') + landBits(pid).join('')
    + (mapOwnerAt(pid) ? `<span class="rk">Shift-click to open it in Population</span>` : '');
}

/* The country that owns a province on the map's date, or null. */
function mapOwnerAt(pid) {
  if (pid < 0 || mapSea.has(pid) || !mapOwners) return null;
  const date = document.getElementById('mapsave').value || DATA.lastDate;
  const book = mapOwners[date];
  const idx = book ? book.own.get(pid) : undefined;
  return idx === undefined ? null : MAP.tags[idx];
}

/* Shift-click on the world map: the same save, that country, on the
   Population tab, where its states and subjects are drawn. */
function mapOpenPopulation(pid) {
  const tag = mapOwnerAt(pid);
  if (!tag) return false;
  const date = document.getElementById('mapsave').value || DATA.lastDate;
  if ([...popSave.options].some(o => o.value === date)) popSave.value = date;
  selectTab('tab-pops');
  drawPopTable();
  openPopulationCountry(tag);
  const tabEl = document.getElementById('tab-pops');
  if (tabEl.scrollIntoView) tabEl.scrollIntoView({block: 'start'});
  return true;
}

function mapShow(dot) {
  if (!dot) return mapIdle();
  const name = mapProvinceName(dot.pid);
  const row = s => {
    const mix = s.mix.split(';').map(part => {
      const c = part.lastIndexOf(':');
      return `${part.slice(0, c)} ${part.slice(c + 1)}`;
    }).join(', ');
    // A brigade at less than full strength is the whole point of showing men,
    // so the share is quoted where it is not a round hundred per cent.
    const full = s.n * (MAP.regimentSize || 3000);
    const pct = full ? Math.round(s.men / full * 100) : 100;
    return `<b style="color:${mapColourOf(s.tag, mapSaveDate()) || '#fff'}">${s.tag}</b>`
         + `<b class="num">${s.men.toLocaleString()}</b>`
         + `<span class="rk num">${s.n.toLocaleString()} `
         + `${s.n === 1 ? 'bde' : 'bdes'}</span>`
         + `<span class="rk num">${pct}%</span>`
         + `<span class="mix">${mix}</span>`;
  };
  /* Contested tiles are listed side by side rather than as one run of
     nations, with each side's total above its members -- which is the
     comparison the province is actually posing. */
  const bits = [];
  if (dot.sides && dot.sides.length > 1) {
    const label = ['attacking', 'defending', 'neither side'];
    dot.sides.forEach((g, i) => {
      const who = g.stacks.map(a => a.tag).join(' + ');
      bits.push(`<div class="sidehead"><b>${who}</b> `
        + `<span class="rk">${label[dot.fighting.a.includes(g.stacks[0].tag) ? 0
             : dot.fighting.d.includes(g.stacks[0].tag) ? 1 : 2]}</span> `
        + `<b>${g.men.toLocaleString()}</b> <span class="rk">men in `
        + `${g.n.toLocaleString()} ${g.n === 1 ? 'brigade' : 'brigades'}</span>`
        + `</div>`);
      bits.push(`<div class="natgrid">${g.stacks.map(row).join('')}</div>`);
    });
  } else {
    bits.push(`<div class="natgrid">${dot.stacks.map(row).join('')}</div>`);
  }
  const fight = dot.fighting
    ? `<span><b style="color:#ff7043">contested</b> <span class="rk">`
      + `${dot.fighting.a.join(' + ')} against ${dot.fighting.d.join(' + ')}`
      + `</span></span>`
    : '';

  document.getElementById('mapreadout').innerHTML =
    `<span class="rk">${name}</span>`
    + landBits(dot.pid).join('')
    + `<span><b>${dot.men.toLocaleString()}</b> <span class="rk">men, `
    + `${dot.total.toLocaleString()} ${dot.total === 1 ? 'brigade' : 'brigades'}`
    + `</span></span>`
    + fight
    + bits.join('');
}

function mapAt(e) {
  const canvas = document.getElementById('mapcanvas');
  const box = canvas.getBoundingClientRect();
  return {x: e.clientX - box.left, y: e.clientY - box.top};
}

function mapPick(p) {
  let best = null, bestD = 1e9;
  for (const dot of mapDots) {
    if (dot.sx === undefined) continue;
    const dx = dot.sx - p.x, dy = dot.sy - p.y;
    const d = dx * dx + dy * dy;
    const reach = Math.max(dot.sr, 5) + 2;
    if (d < reach * reach && d < bestD) { best = dot; bestD = d; }
  }
  return best;
}

if (MAP) {
  const wrap = document.querySelector('.mapwrap');
  wrap.style.aspectRatio = MAP.w + ' / ' + MAP.h;

  const mapSave = document.getElementById('mapsave');
  DATA.dates.forEach(d => {
    const o = document.createElement('option'); o.value = d; o.textContent = d;
    mapSave.appendChild(o);
  });
  mapSave.value = DATA.lastDate;
  mapSave.onchange = () => {
    mapStep.value = DATA.dates.indexOf(mapSave.value);
    mapPinned = null; mapPicker.refresh(); mapRender(); drawGreatPowers();
  };

  /* A run of saves is a campaign in the order it happened, and until now the
     only way to see it move was to pick each date in turn. The slider is the
     same choice as the dropdown -- both set the save -- and Play walks it. */
  const mapStep = document.getElementById('mapstep');
  const playBtn = document.getElementById('mapplay');
  mapStep.max = Math.max(0, DATA.dates.length - 1);
  mapStep.value = DATA.dates.length - 1;
  mapStep.disabled = DATA.dates.length < 2;
  playBtn.disabled = DATA.dates.length < 2;

  const goToSave = i => {
    mapStep.value = i;
    mapSave.value = DATA.dates[i];
    mapSave.onchange();
  };
  mapStep.oninput = () => { mapStopPlay(); goToSave(+mapStep.value); };

  /* How long a frame is held. A quarter of a second is about as slow as
     anyone wants to watch a campaign that has thirty saves in it, and the
     multipliers are there for the one that has nine hundred. */
  /* How long Play holds each save, in milliseconds.

     One number cannot suit every campaign: a folder of monthly autosaves runs
     to about a thousand saves and a folder of yearly ones to about a hundred,
     and a pace that reads well at one is unwatchable at the other. The button
     this replaced started at 250ms -- four saves a second, faster than anything
     can actually be read -- and could only go up from there. */
  const HOLD = [4000, 3000, 2000, 1500, 1000, 750, 500, 350, 250, 125,
                50, 25];
  const holdText = ms => ms >= 1000
    ? (ms / 1000) + 's a save' : ms + 'ms a save';
  const speedBtn = document.getElementById('mapspeed');
  const speedOut = document.getElementById('mapspeedout');
  speedBtn.disabled = DATA.dates.length < 2;
  speedBtn.max = HOLD.length - 1;
  /* Longer campaigns open faster, so the run is watchable rather than starting
     at the same pace whether there are twenty saves or a thousand. The reader
     can move it either way from there. */
  const wantHold = DATA.dates.length > 400 ? 125
                 : DATA.dates.length > 150 ? 250
                 : DATA.dates.length > 60 ? 500
                 : DATA.dates.length > 25 ? 750 : 1000;
  speedBtn.value = HOLD.indexOf(wantHold);
  const showSpeed = () => { speedOut.textContent = holdText(HOLD[+speedBtn.value]); };
  speedBtn.oninput = showSpeed;
  showSpeed();
  const frameDelay = () => HOLD[+speedBtn.value];

  let mapTimer = null;
  mapStopPlay = () => {
    if (!mapTimer) return;
    clearTimeout(mapTimer);
    mapTimer = null;
    playBtn.setAttribute('aria-pressed', 'false');
    playBtn.textContent = 'Play';
  };
  playBtn.onclick = () => {
    if (mapTimer) return mapStopPlay();
    // Pressing Play while sitting on the last save means "again from the top",
    // which is what anyone who has just watched it to the end wants next.
    if (+mapStep.value >= DATA.dates.length - 1) goToSave(0);
    playBtn.setAttribute('aria-pressed', 'true');
    playBtn.textContent = 'Pause';
    /* Each frame schedules the next one after it has finished drawing, rather
       than every frame being booked in advance on an interval. A repaint is
       about a tenth of a second of work and the picker refresh doubles it, so
       an interval would keep firing while the last frame was still drawing
       and the queue would run away with itself; this way a slow machine plays
       back slower instead of falling behind.
       What is waited is the rest of the frame's slot, not the whole slot on
       top of the work, so 1x really is a quarter of a second a frame rather
       than a quarter of a second plus however long the drawing took. */
    const tick = () => {
      const next = +mapStep.value + 1;
      if (next > DATA.dates.length - 1) return mapStopPlay();
      const started = performance.now();
      goToSave(next);
      const left = frameDelay() - (performance.now() - started);
      mapTimer = setTimeout(tick, Math.max(16, left));
    };
    mapTimer = setTimeout(tick, frameDelay());
  };

  const borderBtn = document.getElementById('mapborders');
  borderBtn.onclick = () => {
    mapShowProvinceBorders = !mapShowProvinceBorders;
    borderBtn.setAttribute('aria-pressed', mapShowProvinceBorders);
    mapRender();
  };

  const layerSel = document.getElementById('maplayer');
  {
    const date = DATA.lastDate;
    layerSel.add(new Option('Nation colours', ''));
    const country = document.createElement('optgroup'); country.label = 'By country';
    const province = document.createElement('optgroup'); province.label = 'By province';
    for (const l of MAP_LAYERS) {
      const there = l.level === 'province'
        ? Object.keys(MAP.provinceLayers || {}).length > 0 && (!l.extra || Object.keys(MAP.provinceExtra || {}).length > 0)
          && (!l.output || Object.keys(MAP.provinceOutput || {}).length > 0)
          && (!l.ideology || (MAP.ideologyCount > 0 && Object.keys(MAP.provinceIdeology || {}).length > 0))
        : (mapLayerInfo(date, l.key) || DATA.dates.some(d => mapLayerInfo(d, l.key)));
      if (there) (l.level === 'province' ? province : country).append(new Option(l.label, l.key));
    }
    for (const g of [country, province]) if (g.children.length) layerSel.append(g);
    layerSel.onchange = () => { mapLayer = layerSel.value; mapLayerFocus = 0; mapTileDate = null; mapRender(); };
    document.getElementById('maplegend').addEventListener('click', e => {
      const row = e.target.closest ? e.target.closest('.lg-row[data-w]') : null;
      if (!row) return;
      const w = Number(row.dataset.w);
      mapLayerFocus = mapLayerFocus === w ? 0 : w;
      mapTileDate = null; mapRender();
    });
  }
  const valuesBtn = document.getElementById('mapvalues');
  valuesBtn.onclick = () => {
    mapShowValues = !mapShowValues;
    valuesBtn.setAttribute('aria-pressed', mapShowValues);
    mapRender();
  };
  const rampSel = document.getElementById('mapramp');
  rampSel.onchange = () => { mapRampName = rampSel.value; mapLayerCache.clear(); mapProvLayerCache.clear(); mapTileDate = null; mapRender(); };
  const namesBtn = document.getElementById('mapnames');
  namesBtn.onclick = () => {
    mapShowNames = !mapShowNames;
    namesBtn.setAttribute('aria-pressed', mapShowNames);
    const pn = document.getElementById('popnames'); if (pn) pn.setAttribute('aria-pressed', mapShowNames);
    mapRender();
  };

  const occBtn = document.getElementById('mapocc');
  occBtn.onclick = () => {
    mapHatchOccupied = !mapHatchOccupied;
    occBtn.setAttribute('aria-pressed', mapHatchOccupied);
    occBtn.textContent = mapHatchOccupied ? 'Occupation' : 'Ownership';
    mapRender();
  };
  document.getElementById('mapreset').onclick = () => {
    mapZoom = 1; mapOX = 0; mapOY = 0; mapPinned = null; mapRender();
  };

  const mapPicker = makePicker(document.getElementById('pick-map'),
    tagPickerCfg(DATA.tags.slice(), sel => { mapTags = sel; mapRender(); },
                 () => mapSave.value));

  const canvas = document.getElementById('mapcanvas');

  function mapZoomTo(factor, at) {
    const before = mapFit() * mapZoom;
    const mx = mapOX + at.x / before, my = mapOY + at.y / before;
    /* 24x used to be the ceiling, which is where a dense theatre still had
       counters shouldering each other: they stop growing at their cap while
       the map keeps magnifying, so every further doubling of zoom pulls the
       province anchors twice as far apart and crowding halves. 48x shows
       about 117 map pixels across a panel -- blocky, since that is the
       resolution the raster has, but it is the view where a front with a
       dozen stacks on it can be read one counter at a time. */
    mapZoom = Math.min(48, Math.max(1, mapZoom * factor));
    const after = mapFit() * mapZoom;
    mapOX = mx - at.x / after;
    mapOY = my - at.y / after;
    mapRenderSoon();
  }

  canvas.addEventListener('wheel', e => {
    e.preventDefault();
    mapZoomTo(Math.exp(-e.deltaY * 0.0016), mapAt(e));
  }, {passive: false});

  canvas.addEventListener('dblclick', e => mapZoomTo(2, mapAt(e)));

  let drag = null;
  canvas.addEventListener('pointerdown', e => {
    drag = {...mapAt(e), ox: mapOX, oy: mapOY, moved: false};
    canvas.setPointerCapture(e.pointerId);
    canvas.style.cursor = 'grabbing';
  });
  canvas.addEventListener('pointermove', e => {
    const p = mapAt(e);
    if (drag) {
      mapTipHide();
      const s = mapFit() * mapZoom;
      if (Math.abs(p.x - drag.x) + Math.abs(p.y - drag.y) > 3) drag.moved = true;
      mapOX = drag.ox - (p.x - drag.x) / s;
      mapOY = drag.oy - (p.y - drag.y) / s;
      mapRenderSoon();
      return;
    }
    if (mapPinned) { mapTipHide(); return; }
    const hit = mapPick(p);
    if (hit) { mapShow(hit); mapTipHide(); } else { const pid = mapProvinceAt(p); mapShowLand(pid); mapTipShow(e, pid); }
  });
  canvas.addEventListener('pointerup', e => {
    const moved = drag && drag.moved;
    drag = null;
    canvas.style.cursor = 'grab';
    if (moved) return;
    if (e.shiftKey || e.ctrlKey || e.metaKey) {
      if (mapOpenPopulation(mapProvinceAt(mapAt(e)))) return;
    }
    const hit = mapPick(mapAt(e));
    mapPinned = (mapPinned && hit && mapPinned.pid === hit.pid) ? null : hit;
    mapRender();
  });
  canvas.addEventListener('pointerleave', () => { mapTipHide(); if (!mapPinned) mapIdle(); });
  window.addEventListener('resize', () => { if (MAP) mapRenderSoon(); });
} else {
  // No --mod-path, so there is no province bitmap and no country order: hide the
  // map and the great power ranking rather than showing empty frames.
  document.getElementById('mapcanvas').closest('section').hidden = true;
}


/* =============== GREAT POWERS =============== */
function drawGreatPowers() {
  const grid = document.getElementById('gpgrid');
  const date = document.getElementById('mapsave').value || DATA.lastDate;
  const list = (DATA.greatPowers || {})[date] || [];
  document.getElementById('gpstrip').hidden = !list.length;
  grid.replaceChildren();
  list.forEach((entry, i) => {
    const [tag, flagKey] = Array.isArray(entry) ? entry : [entry, ''];
    const card = document.createElement('div'); card.className = 'gpcard';
    card.setAttribute('role', 'listitem');
    card.style.setProperty('--nation-colour', (DATA.map?.colours || {})[tag] || colourFor(tag));
    const identity = document.createElement('div'); identity.className = 'gpidentity';
    const rank = document.createElement('span'); rank.className = 'gprank'; rank.textContent = i + 1;
    let flag = nationFlag(tag); flag.className = 'gpflag';
    if ((DATA.flags || {})[flagKey]) {
      flag = document.createElement('img'); flag.src = DATA.flags[flagKey]; flag.alt = ''; flag.className = 'gpflag';
    }
    const name = document.createElement('button'); name.className = 'gpname'; name.textContent = nameOf(tag);
    name.title = 'View trends for ' + nameOf(tag);
    name.onclick = () => {
      nationsPicker.set([tag]); selectTab('tab-compare'); showCompareView('trends');
      document.getElementById('metric-category').focus();
    };
    identity.append(rank, flag, name);
    const stats = document.createElement('div'); stats.className = 'gpstats';
    const f = (DATA.facts[date] || {})[tag] || {};
    for (const [label, value] of [['Prestige', f.prestige == null ? null : Math.round(f.prestige)],
      ['Factory levels', f.factory_levels], ['Brigades', f.brigades], ['Ships', f.ships]]) {
      const stat = document.createElement('span'); stat.textContent = label;
      const amount = document.createElement('b'); amount.textContent = value == null ? '—' : value.toLocaleString();
      stat.append(amount); stats.append(stat);
    }
    card.append(identity, stats); grid.append(card);
  });
}


/* A long <select> of nations is unusable without one. Filters the options in
   place and jumps to the first match, so the select stays the source of truth
   and every existing onchange keeps working. */
function searchSelect(select, placeholder) {
  if (!select) return;
  const box = document.createElement('input');
  box.type = 'search';
  box.className = 'selsearch';
  box.placeholder = placeholder || 'search';
  box.setAttribute('aria-label', placeholder || 'search');
  select.parentNode.insertBefore(box, select);
  box.oninput = () => {
    const q = box.value.trim().toLowerCase();
    let first = null;
    for (const o of select.options) {
      // `off` is set by limitSelect for nations this save does not have; the
      // search must not bring them back.
      const hit = o.dataset.off !== '1'
        && (!q || o.textContent.toLowerCase().includes(q));
      o.hidden = !hit;
      if (hit && !first) first = o;
    }
    if (q && first && select.value !== first.value) {
      select.value = first.value;
      if (select.onchange) select.onchange();
    }
  };
}

/* =============== TECHNOLOGY =============== */
const TECH = DATA.technology && DATA.technology.tree ? DATA.technology : null;
let techCat = null;
let techPick = null;          // {category, area, index} of the opened tech

function techResearched(tag, date) {
  const have = new Set();
  const idx = ((DATA.techsBy[tag] || {})[date]) || [];
  for (const i of idx) have.add(DATA.techOrder[i]);
  return have;
}

// A tech matches a search if the term turns up in its own name or effects,
// or in the name or effects of anything it unlocks -- a mobilization search
// should surface both a tech that directly grants it and one that only does
// so through an invention gated behind it.
function techMatches(t, q) {
  const hit = (label, value) => label.toLowerCase().includes(q)
    || String(value).toLowerCase().includes(q);
  if (t.name.toLowerCase().includes(q)) return true;
  if (t.effects.some(([l, v]) => hit(l, v))) return true;
  return t.inventions.some(([, name, effs]) =>
    name.toLowerCase().includes(q) || effs.some(([l, v]) => hit(l, v)));
}
function techCatMatchCount(cat, q) {
  let n = 0;
  for (const col of TECH.tree[cat])
    for (const t of col.techs)
      if (techMatches(t, q)) n++;
  return n;
}

function drawTechTree() {
  if (!TECH) return;
  const tag = document.getElementById('techtag').value;
  const date = document.getElementById('techsave').value;
  document.getElementById('techwho').textContent =
    (nameOf(tag) === tag ? tag : nameOf(tag) + ' · ' + tag) + ' at ' + date;
  const have = techResearched(tag, date);
  const query = (document.getElementById('techfind').value || '').trim().toLowerCase();

  // category buttons, with a researched count each, plus a match count badge
  // when a search is active -- so a hit sitting in a category the reader
  // isn't currently looking at is visible without jumping them there.
  const bar = document.getElementById('techcats');
  bar.innerHTML = '';
  const cats = Object.keys(TECH.tree);
  if (!techCat || !TECH.tree[techCat]) techCat = cats[0];
  for (const cat of cats) {
    let total = 0, done = 0;
    for (const col of TECH.tree[cat])
      for (const t of col.techs) { total++; if (have.has(t.key)) done++; }
    const b = document.createElement('button');
    b.textContent = (TECH.categories[cat] || cat) + '  ' + done + '/' + total;
    if (query) {
      const n = techCatMatchCount(cat, query);
      if (n) {
        const badge = document.createElement('span');
        badge.className = 'techcatbadge';
        badge.textContent = n;
        badge.title = n + ' match' + (n === 1 ? '' : 'es') + ' in ' + (TECH.categories[cat] || cat);
        b.appendChild(badge);
      }
    }
    b.setAttribute('aria-pressed', cat === techCat);
    b.onclick = () => { techCat = cat; techPick = null; drawTechTree(); };
    bar.appendChild(b);
  }

  const grid = document.getElementById('techgrid');
  grid.innerHTML = '';
  grid.style.gridTemplateColumns =
    'repeat(' + TECH.tree[techCat].length + ',minmax(0,1fr))';
  TECH.tree[techCat].forEach((col, ci) => {
    const wrap = document.createElement('div');
    wrap.className = 'techcol';
    const head = document.createElement('div');
    head.className = 'techhead';
    head.textContent = col.label;
    wrap.appendChild(head);
    col.techs.forEach((t, ti) => {
      const box = document.createElement('button');
      const done = have.has(t.key);
      box.className = 'techbox' + (done ? ' done' : '');
      const open = techPick && techPick.category === techCat
                && techPick.area === ci && techPick.index === ti;
      if (open) box.classList.add('open');
      if (query) box.classList.add(techMatches(t, query) ? 'techmatch' : 'techdim');
      box.textContent = t.name;
      box.title = t.name + ' · ' + t.year + ' · ' + t.cost.toLocaleString() + ' research points';
      box.onclick = () => {
        techPick = open ? null : {category: techCat, area: ci, index: ti};
        drawTechTree();
      };
      wrap.appendChild(box);
    });
    grid.appendChild(wrap);
  });

  const panel = document.getElementById('techdetail');
  if (!techPick) {
    panel.innerHTML = '<span class="rk">Click a technology for its effects and '
                    + 'the inventions it unlocks.</span>';
    return;
  }
  const t = TECH.tree[techPick.category][techPick.area].techs[techPick.index];
  const done = have.has(t.key);
  const effects = t.effects.length
    ? t.effects.map(([label, value]) =>
        `<li><span class="rk">${label}</span> <b>${value}</b></li>`).join('')
    : '<li class="rk">No direct modifiers.</li>';
  const invs = t.inventions.length
    ? t.inventions.map(([, name, effs]) => `<li>${name}`
        + (effs.length
            ? `<div class="techinv"><span class="rk">${effs.map(([l, v]) =>
                `${l} <b>${v}</b>`).join(' &middot; ')}</span></div>`
            : '')
        + `</li>`).join('')
    : '<li class="rk">Nothing gated behind it.</li>';
  panel.innerHTML =
    `<div class="techtitle">${t.name}`
    + `<span class="rk"> ${t.year} · ${t.cost.toLocaleString()} rp · `
    + `${done ? 'researched' : 'not researched'}</span></div>`
    + `<div class="techcols2">`
    +   `<div><div class="techsub">Effects</div><ul>${effects}</ul></div>`
    +   `<div><div class="techsub">Inventions it makes available</div>`
    +     `<ul>${invs}</ul>`
    +     `<p class="note">These are the inventions the technology makes`
    +     ` available, not the ones this nation has rolled.</p></div>`
    + `</div>`;
}

if (TECH) {
  const tagSel = document.getElementById('techtag');
  DATA.tags.forEach(t => {
    const o = document.createElement('option'); o.value = t;
    o.textContent = nameOf(t) === t ? t : `${t} · ${nameOf(t)}`;
    tagSel.appendChild(o);
  });
  tagSel.onchange = () => { techPick = null; drawTechTree(); };
  const saveSel = document.getElementById('techsave');
  DATA.dates.forEach(d => {
    const o = document.createElement('option'); o.value = d; o.textContent = d;
    saveSel.appendChild(o);
  });
  saveSel.value = DATA.lastDate;
  const techLimit = () => limitSelect(tagSel, tagsAt(saveSel.value),
                                      biggestAt(saveSel.value, 'total_pop', 1)[0]);
  tagSel.value = largestBy('total_pop');
  techLimit();
  saveSel.onchange = () => { techPick = null; techLimit(); drawTechTree(); };
  document.getElementById('techfind').oninput = () => drawTechTree();
} else {
  const tab = document.getElementById('tab-tech');
  if (tab) tab.hidden = true;
}

/* =============== WARS =============== */
const WARS = DATA.wars || [];
let warPick = null;
/* What to write in a war's "to" column.

   Victoria 2 wars do not always end. Two AIs that cannot reach each other
   never agree a peace, and the war sits in the save as an active_war until
   the campaign stops -- the German-French War in one campaign had its last
   battle in 1872 and was still open in 1881, nine years without a shot
   fired. The save is not wrong and neither was this column, but "ongoing"
   for a war nobody has fought since the last decade reads as a mistake in
   the report rather than a fact about the game. So a war still open at the
   last save says so, and one that has been open and quiet for over a year
   says that instead, with the date it went quiet. */
function warEnd(w) {
  if (!w.active) return w.end || '—';
  const quiet = warQuietSince(w);
  return quiet ? `<b>unresolved</b> <span class="rk">quiet since ${quiet}</span>`
               : '<b>ongoing</b>';
}
// The date an open war last saw a battle, if that was over a year before the
// last save; '' while it is still being fought.
function warQuietSince(w) {
  /* Years as a number, because these are `1872.9.1` strings and sorting them
     as text puts October before September. */
  const when = d => {
    const p = String(d).split('.');
    return (+p[0]) + ((+(p[1] || 1)) - 1) / 12;
  };
  let last = 0, shown = w.start;
  for (const b of w.battles) {
    if (b.date && when(b.date) > last) { last = when(b.date); shown = b.date; }
  }
  if (!last && w.start) last = when(w.start);
  let finish = 0;
  for (const d of (DATA.dates || [])) finish = Math.max(finish, when(d));
  return last && finish && finish - last > 1 ? shown : '';
}

let warSort = {key: 'losses', dir: -1};

function warLosses(w) { return w.losses[0] + w.losses[1]; }
function warSide(list) {
  return list.map(t => `<b style="color:${colourFor(t)}">${t}</b>`).join(' ');
}

function drawWarTable() {
  if (!WARS.length) return;
  const q = (document.getElementById('warfind').value || '').trim().toLowerCase();
  const rows = WARS.filter(w => !q
    || w.name.toLowerCase().includes(q)
    || w.attackers.concat(w.defenders).some(t =>
         t.toLowerCase() === q || nameOf(t).toLowerCase().includes(q)));
  const get = {
    name: w => w.name.toLowerCase(),
    start: w => dateKey(w.start),
    losses: warLosses,
    battles: w => w.battles.length,
    land: w => w.transfers.length,
    outcome: w => w.outcome || 'zz',
  }[warSort.key] || warLosses;
  rows.sort((a, b) => {
    const x = get(a), y = get(b);
    return (x < y ? -1 : x > y ? 1 : 0) * warSort.dir;
  });

  const head = [['name', 'War'], ['start', 'From'], ['start', 'To'],
                ['losses', 'Casualties'], ['battles', 'Battles'],
                ['land', 'States'], ['outcome', 'Goals taken']];
  const wide = k => k === 'name' ? '' : ' class="num"';
  const body = rows.map((w, i) => {
    const idx = WARS.indexOf(w);
    return `<tr class="warrow${warPick === idx ? ' on' : ''}" data-war="${idx}">`
      + `<td class="warname">${w.name}`
      + `<div class="rk sides">${warSide(w.attackers)} <span class="rk">v</span> `
      + `${warSide(w.defenders)}</div></td>`
      + `<td class="num">${w.start || '—'}</td>`
      + `<td class="num">${warEnd(w)}</td>`
      + `<td class="num">${warLosses(w).toLocaleString()}</td>`
      + `<td class="num">${w.battles.length}${w.battles.length && w.dated < w.battles.length
            ? ` <span class="rk">(${w.dated} dated)</span>` : ''}</td>`
      + `<td class="num">${w.transfers.length || '—'}</td>`
      + `<td class="num">${w.outcome || '<span class="rk">—</span>'}</td></tr>`;
  }).join('');
  document.getElementById('wartable').innerHTML =
    `<thead><tr>${head.map(([k, label]) =>
      `<th data-k="${k}"${wide(k)}${warSort.key === k ? ' aria-sort="' +
        (warSort.dir < 0 ? 'descending' : 'ascending') + '"' : ''}>${label}</th>`)
      .join('')}</tr></thead><tbody>${body}</tbody>`;
  document.querySelectorAll('#wartable th').forEach(th => {
    th.onclick = () => {
      const k = th.dataset.k;
      if (warSort.key === k) warSort.dir *= -1;
      else warSort = {key: k, dir: k === 'name' || k === 'start' ? 1 : -1};
      drawWarTable();
    };
  });
  document.querySelectorAll('#wartable tbody tr').forEach(tr => {
    tr.onclick = () => {
      const idx = +tr.dataset.war;
      warPick = warPick === idx ? null : idx;
      drawWarTable();
      document.getElementById('warback').focus();
    };
  });
  document.getElementById('warcount').textContent =
    `${rows.length} of ${WARS.length} wars`;
  drawWarDetail();
}

let warBattleSort = {key: 'date', dir: 1};
// Which battles currently have their detail row open. Battle objects are
// parsed once and only ever reordered, never recreated, so the object itself
// is a stable key across re-sorts -- no need to invent a string id for it.
let expandedBattles = new Set();
let warNationMode = 'lost';            // 'lost' or 'dealt'
let warNationSort = {key: 'men', dir: -1};
let legacyTab = 'battles';             // 'battles' or 'nations'
let legacyShown = [];

function warFlag(tag) {
  const src = flagSrc(tag);
  return src ? `<img class="tagflag" src="${src}" alt="">` : '';
}
function warTag(tag) {
  if (!tag) return '<span class="rk">&mdash;</span>';
  return `${warFlag(tag)}<b style="color:${colourFor(tag)}">${tag}</b>`;
}

// A war's own attackers/defenders lists are flat tags with no join info; the
// *_parties lists (when present) carry a join date and an original/later
// split per tag. Older data that predates that field falls back to treating
// everyone as original, so the layout still works either way.
function belParties(w, side) {
  const parties = w[side + '_parties'];
  if (parties) return parties;
  return (w[side + 's'] || []).map(tag => ({tag, joined: '', original: true}));
}
/* =============== THE WAR INFOBOX =============== */

const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
                'August', 'September', 'October', 'November', 'December'];
/* `1870.1.7` as a number that sorts the way the calendar does (18700107), and
   a date that is missing or unreadable after every real one. Compared as text,
   1870.1.15 would come before 1870.1.7. */
function dateKey(d) {
  const p = String(d || '').split('.').map(Number);
  return p.length === 3 && p.every(Number.isFinite) ? p[0] * 10000 + p[1] * 100 + p[2] : 99999999;
}
// `1845.12.23` the way a reader writes it: 23 December 1845.
function longDate(d) {
  const p = String(d || '').split('.');
  const month = MONTHS[+p[1] - 1];
  return p.length === 3 && month ? `${+p[2]} ${month} ${p[0]}` : (d || '—');
}
// How long from one date to another: years and months, and the days as well
// for anything under a year. The game's calendar has no leap years.
const MONTH_DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
function warSpan(from, to) {
  const a = String(from || '').split('.').map(Number);
  const b = String(to || '').split('.').map(Number);
  if (a.length !== 3 || b.length !== 3 || a.concat(b).some(isNaN)) return '';
  let y = b[0] - a[0], m = b[1] - a[1], d = b[2] - a[2];
  if (d < 0) { m -= 1; d += MONTH_DAYS[(b[1] + 10) % 12]; }
  if (m < 0) { y -= 1; m += 12; }
  if (y < 0) return '';
  const unit = (n, what) => `${n} ${what}${n === 1 ? '' : 's'}`;
  if (!y && !m) return unit(d, 'day');
  return [y ? unit(y, 'year') : '', m ? unit(m, 'month') : '',
          !y && d ? unit(d, 'day') : ''].filter(Boolean).join(', ');
}
const ordinal = n => n + (n % 100 >= 11 && n % 100 <= 13 ? 'th'
  : ['th', 'st', 'nd', 'rd'][n % 10] || 'th');
// The same year axis as DATA.years, which Python's `year_fraction` fills.
const dateYear = d => {
  const p = String(d).split('.');
  return (+p[0]) + (+p[1] - 1) / 12 + (+p[2] - 1) / 365;
};

/* Which side of the war a nation fought on: 1 attacking, -1 defending, 0 when
   the two lists cannot say -- the same tag on both, as in a civil war. The two
   nations in a battle are on opposite sides, so an unclear one takes the
   opposite of its opponent. That is wars.py's `_side_losses` rule, which is
   what makes the casualties here add up to the coalition totals it ships. */
function warSides(w) {
  const att = new Set(w.attackers), dfd = new Set(w.defenders);
  const which = t => {
    const a = att.has(t), d = dfd.has(t);
    return a && !d ? 1 : d && !a ? -1 : 0;
  };
  const battle = b => {
    let x = which(b.a[0]), y = which(b.d[0]);
    if (!x && y) x = -y;
    if (!y && x) y = -x;
    return [x, y];
  };
  return {which, battle};
}

/* The save that shows a war going in: the last one taken before it began, if
   that was within a year, or else the first one taken while it was fought. A
   war of eight days between two monthly saves has none of its own, and the
   save three weeks before it says who was a great power as well as any would.
   None for a war over before the first save: then nothing here can say who
   was great at the time, or what anybody had. */
function warOpening(w) {
  if (!w.start || !DATA.dates.length) return null;
  const from = dateYear(w.start);
  const to = w.active ? Infinity : dateYear(w.end || w.start);
  let before = -1;
  DATA.years.forEach((y, i) => { if (y <= from) before = i; });
  if (before >= 0 && from - DATA.years[before] <= 1)
    return {date: DATA.dates[before], what: 'the last save before the war'};
  const during = DATA.years.findIndex(y => y > from && y <= to);
  return during < 0 ? null
    : {date: DATA.dates[during], what: 'the first save taken during the war'};
}
// {tag: rank} for the great powers at one save.
function warGreatPowers(opening) {
  const rank = {};
  if (!opening) return rank;
  ((DATA.greatPowers || {})[opening.date] || []).forEach((e, i) => {
    rank[Array.isArray(e) ? e[0] : e] = i + 1;
  });
  return rank;
}

/* A flag at one of three sizes: '' in a list, 'big' for a principal
   belligerent, 'hero' across the top. */
function ibFlag(tag, size) {
  const src = flagSrc(tag);
  const cls = 'ibflag' + (size ? ' ' + size : '');
  if (src) return `<img class="${cls}" src="${src}" alt="">`;
  return `<span class="${cls} blank" style="background-color:${colourFor(tag)}">`
    + `${size ? tag : ''}</span>`;
}
const ibName = t => t
  ? `${warFlag(t)}<b style="color:${colourFor(t)}">${nameOf(t)}</b>`
  : '<span class="rk">unknown</span>';

/* One side's nations, the principal ones first: its war leader, then any
   great power, in rank order. A side the data marks no leader for -- a report
   built before leaders were marked -- lets its first nation stand in, so each
   side has a flag in the picture. */
function ibParties(w, side, gp) {
  const parties = belParties(w, side).map((p, i) => ({...p, i, gp: gp[p.tag] || 0}));
  const weight = p => p.leads ? 0 : p.gp ? 1 : 2;
  parties.sort((a, b) => weight(a) - weight(b)
    || (a.gp || 99) - (b.gp || 99) || a.i - b.i);
  parties.forEach(p => { p.major = !!(p.leads || p.gp); });
  if (parties.length && !parties.some(p => p.major)) parties[0].major = true;
  return parties;
}

function ibNation(p) {
  const ink = colourFor(p.tag);
  const late = !p.original && p.joined;
  if (p.major) {
    /* A nation can be knocked out years before the war ends -- a separate
       peace, or annexation -- and a join date on its own reads as though it
       fought to the finish. */
    const meta = [p.leads ? 'War leader' : '',
                  p.gp ? `Great power, ${ordinal(p.gp)}` : '',
                  late ? `joined ${p.joined}` : '',
                  p.left ? `left ${p.left}` : ''].filter(Boolean).join(' &middot; ');
    return `<div class="ibnat major">${ibFlag(p.tag, 'big')}<div class="ibwho">`
      + `<b style="color:${ink}">${nameOf(p.tag)}</b>`
      + (meta ? `<span class="ibmeta">${meta}</span>` : '') + `</div></div>`;
  }
  const aside = [late ? p.joined : '', p.left ? `left ${p.left}` : '']
    .filter(Boolean).join(' &middot; ');
  return `<div class="ibnat">${ibFlag(p.tag)}<div class="ibwho">`
    + `<b style="color:${ink}">${nameOf(p.tag)}</b></div>`
    + (aside ? `<span class="ibaside">${aside}</span>` : '') + `</div>`;
}
function ibBelligerents(label, parties) {
  const first = parties.filter(p => p.original);
  const later = parties.filter(p => !p.original);
  return `<div class="ibside">${label}</div>` + first.map(ibNation).join('')
    + (later.length ? `<div class="ibgroup">Joined later</div>`
        + later.map(ibNation).join('') : '');
}
// Province centres from the same raster as the deployment map. Army anchors
// cover only garrisoned provinces, so historical battles cannot rely on them.
let warCentres = null;
const warTheatreCache = new Map();
function warBattleSites(w) {
  if (!MAP) return [];
  mapDecoded();
  if (!warCentres) {
    warCentres = new Map();
    for (let y = 0; y < MAP.h; y++) for (let x = 0; x < MAP.w; x++) {
      const p = mapProv[y * MAP.w + x];
      if (!p) continue;
      let c = warCentres.get(p);
      if (!c) { c = [0, 0, 0]; warCentres.set(p, c); }
      c[0] += x; c[1] += y; c[2]++;
    }
    for (const c of warCentres.values()) { c[0] /= c[2]; c[1] /= c[2]; }
  }
  const sites = new Map();
  for (const b of w.battles) {
    const c = warCentres.get(+b.province);
    if (!c) continue;
    let site = sites.get(+b.province);
    if (!site) {
      site = {x:c[0], y:c[1], name:b.name, losses:0, count:0, date:'', battles:[]};
      sites.set(+b.province, site);
    }
    site.losses += Math.max(0, b.a[2]) + Math.max(0, b.d[2]);
    site.count++;
    site.battles.push(b);
    if (b.date && (!site.date || dateYear(b.date) > dateYear(site.date))) site.date = b.date;
  }
  return [...sites.values()];
}

function warTheatre(w) {
  if (warTheatreCache.has(w)) return warTheatreCache.get(w);
  const sites = warBattleSites(w);
  if (!sites.length) { warTheatreCache.set(w, null); return null; }
  // Score neighbouring battles, not an average of distant fronts that could
  // put the camera in an empty ocean. Wrap longitude across the map seam.
  const dx = (a,b) => ((a-b + MAP.w * 1.5) % MAP.w) - MAP.w / 2;
  const radius = Math.min(MAP.w * .055, MAP.h * .18);
  const hasLosses = sites.some(p => p.losses > 0);
  let centre = sites[0], best = -1;
  for (const p of sites) {
    const score = sites.reduce((n,q) => n + (Math.hypot(dx(q.x,p.x),q.y-p.y) <= radius
      ? (hasLosses ? q.losses : q.count) : 0), 0);
    if (score > best || (score === best && p.losses > centre.losses)) { centre = p; best = score; }
  }
  const nearby = sites.filter(p => Math.hypot(dx(p.x,centre.x),p.y-centre.y) <= radius);
  const xs = nearby.map(p => centre.x + dx(p.x,centre.x)), ys = nearby.map(p => p.y);
  const minX = Math.min(...xs), maxX = Math.max(...xs), minY = Math.min(...ys), maxY = Math.max(...ys);
  let width = Math.max(maxX-minX + radius*.65, (maxY-minY + radius*.65)*2, MAP.w*.075);
  width = Math.min(width, MAP.w, MAP.h*2);
  const height = width/2, x0 = (minX+maxX-width)/2;
  const y0 = Math.max(0, Math.min(MAP.h-height, (minY+maxY-height)/2));
  const target = centre.date || (w.active ? DATA.lastDate : w.end) || w.start;
  const dates = Object.keys(mapOwners);
  const date = dates.reduce((best,d) => !best || Math.abs(dateYear(d)-dateYear(target))
    < Math.abs(dateYear(best)-dateYear(target)) ? d : best, '');
  if (!date) { warTheatreCache.set(w,null); return null; }
  const own = mapOwners[date].own, palette = mapPalette(date, true);
  const fighters = new Set(w.attackers.concat(w.defenders));
  // One colour and one "who holds it" key per province, so a frame is a
  // lookup per pixel and zooming stays smooth.
  mapLevel(0);
  const top = mapMaxProvince + 1;
  const key = new Int32Array(top).fill(-1), rgb = new Uint32Array(top);
  const pack = (r, g, b) => ((255 << 24) | (b << 16) | (g << 8) | r) >>> 0;
  const LAND = pack(112,108,88), SEA = pack(30,47,61);
  for (let p = 0; p < top; p++) {
    if (mapSea.has(p)) { key[p] = -2; rgb[p] = SEA; continue; }
    const o = own.has(p) ? own.get(p) : -1;
    key[p] = o;
    if (o >= 0 && fighters.has(MAP.tags[o])) {
      const c = palette[p];
      rgb[p] = pack((c >> 16) & 255, (c >> 8) & 255, c & 255);
    } else rgb[p] = LAND;
  }
  const outside = dateYear(date)<dateYear(w.start) || (!w.active && w.end && dateYear(date)>dateYear(w.end));
  const result = {sites, key, rgb, date, outside, centre,
    view0: {cx: x0 + width / 2, cy: y0 + height / 2, width}};
  // Bound retained memory when browsing a long campaign.
  if (warTheatreCache.size >= 8) warTheatreCache.delete(warTheatreCache.keys().next().value);
  warTheatreCache.set(w, result); return result;
}

const WT_BORDER = ((255 << 24) | (28 << 16) | (32 << 8) | 35) >>> 0;
function warTheatreMount(slot, w, T) {
  const dpr = Math.min(window.devicePixelRatio || 1, 2);
  const wrap = document.createElement('div'); wrap.className = 'wtwrap';
  const canvas = document.createElement('canvas');
  canvas.setAttribute('role', 'img'); canvas.tabIndex = 0;
  const tip = document.createElement('div'); tip.className = 'map-tip wttip'; tip.hidden = true;
  const ctl = document.createElement('div'); ctl.className = 'wtctl';
  const mk = (text, title, fn) => {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = text;
    b.title = title; b.setAttribute('aria-label', title); b.onclick = fn; ctl.appendChild(b); return b;
  };
  const caption = document.createElement('figcaption');
  const hint = document.createElement('div'); hint.className = 'wthint';
  hint.textContent = 'Scroll or pinch to zoom · drag to pan · click a circle for its battles';
  wrap.append(canvas, ctl, tip, hint);
  slot.append(wrap, caption);
  const dropHint = () => { hint.hidden = true; };
  canvas.addEventListener('pointerdown', dropHint, {once: true});
  canvas.addEventListener('wheel', dropHint, {once: true, passive: true});

  const W = MAP.w, H = MAP.h;
  const minW = Math.max(40, W * .01), maxW = Math.min(W, H * 2);
  const st = {view: {...T.view0}, provLines: false, hl: null, hits: [], pinned: null};
  let grid = null, img = null;
  const norm = v => ((v % W) + W) % W;
  const cssW = () => Math.max(240, Math.round(canvas.clientWidth || slot.clientWidth || 720));
  function size() {
    const w = Math.round(cssW() * dpr);
    if (canvas.width !== w) { canvas.width = w; canvas.height = Math.round(w / 2); grid = null; }
  }
  const clampView = () => {
    const v = st.view, h = v.width * canvas.height / canvas.width;
    v.width = Math.max(minW, Math.min(maxW, v.width));
    v.cx = norm(v.cx);
    const hh = v.width * canvas.height / canvas.width;
    v.cy = hh >= H ? H / 2 : Math.max(hh / 2, Math.min(H - hh / 2, v.cy));
    return h;
  };
  function render() {
    size(); clampView();
    const w = canvas.width, h = canvas.height, v = st.view;
    const sxs = v.width / w, hgt = v.width * h / w, sys = hgt / h;
    const x0 = v.cx - v.width / 2, y0 = v.cy - hgt / 2;
    if (!grid || grid.length !== (w + 1) * (h + 1)) grid = new Int32Array((w + 1) * (h + 1));
    const cols = new Int32Array(w + 1);
    for (let i = 0; i <= w; i++) cols[i] = Math.floor(norm(x0 + (i + .5) * sxs));
    for (let j = 0; j <= h; j++) {
      const row = Math.min(H - 1, Math.max(0, Math.floor(y0 + (j + .5) * sys))) * W, o = j * (w + 1);
      for (let i = 0; i <= w; i++) grid[o + i] = mapProv[row + cols[i]];
    }
    const ctx = canvas.getContext('2d');
    if (!img || img.width !== w || img.height !== h) img = ctx.createImageData(w, h);
    const px = new Uint32Array(img.data.buffer), key = T.key, rgb = T.rgb, g1 = w + 1;
    const thick = dpr >= 1.5;
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const at = j * g1 + i, p = grid[at], k = key[p];
      let c = rgb[p];
      if (k !== key[grid[at + 1]] || k !== key[grid[at + g1]]
          || (thick && ((i > 0 && k !== key[grid[at - 1]]) || (j > 0 && k !== key[grid[at - g1]])))) c = WT_BORDER;
      else if (st.provLines && (p !== grid[at + 1] || p !== grid[at + g1])) {
        // A province line: the province's colour, darkened.
        c = (0xFF000000 | ((((c >> 16) & 255) * .78) << 16) | ((((c >> 8) & 255) * .78) << 8) | ((c & 255) * .78)) >>> 0;
      }
      px[j * w + i] = c;
    }
    ctx.putImageData(img, 0, 0);

    // Battle sites, sized by casualties.
    const zoom = T.view0.width / v.width;
    const half = W / 2, hits = [];
    const place = s => {
      let d = s.x - v.cx; d = ((d + W * 1.5) % W) - half;
      return [(d / v.width + .5) * w, ((s.y - y0) / hgt) * h];
    };
    const visible = [];
    for (const s of T.sites) {
      const [x, y] = place(s);
      if (x >= -20 && x <= w + 20 && y >= -20 && y <= h + 20) visible.push({s, x, y});
    }
    visible.sort((a, b) => a.s.losses - b.s.losses);
    const peak = Math.max(1, ...T.sites.map(s => s.losses));
    const grow = 1 + .12 * Math.log2(Math.max(1, zoom));
    for (const e of visible) {
      e.r = (3 + 9 * Math.sqrt(e.s.losses / peak)) * dpr * grow;
      ctx.beginPath(); ctx.arc(e.x, e.y, e.r, 0, Math.PI * 2);
      ctx.fillStyle = 'rgba(239,186,77,.75)'; ctx.fill();
      ctx.strokeStyle = '#2a1714'; ctx.lineWidth = 1.5 * dpr; ctx.stroke();
      hits.push(e);
    }
    for (const mark of [st.hl, st.pinned]) {
      const e = mark && visible.find(q => q.s === mark);
      if (!e) continue;
      ctx.beginPath(); ctx.arc(e.x, e.y, e.r + 3 * dpr, 0, Math.PI * 2);
      ctx.strokeStyle = '#fff0cd'; ctx.lineWidth = 2.2 * dpr; ctx.stroke();
    }
    st.hits = hits;
    // Names: the biggest sites first, a few more the closer you look.
    const maxLabels = Math.min(24, Math.round(3 * Math.max(1, zoom)));
    const labels = []; ctx.font = `600 ${14 * dpr}px ${mapNameFont()}`; ctx.textBaseline = 'alphabetic';
    for (const e of [...visible].reverse()) {
      if (labels.length >= maxLabels) break;
      const text = e.s.name || 'Battle site', tw = ctx.measureText(text).width, pad = 4 * dpr;
      const lx = Math.max(6 * dpr, Math.min(w - tw - 6 * dpr, e.x + e.r + 5 * dpr));
      const ly = Math.max(18 * dpr, Math.min(h - 6 * dpr, e.y - e.r - 4 * dpr));
      if (labels.some(q => Math.abs(ly - q.y) < 20 * dpr && lx < q.x + q.w + 8 * dpr && lx + tw + 8 * dpr > q.x)) continue;
      ctx.fillStyle = 'rgba(21,29,33,.85)'; ctx.fillRect(lx - pad, ly - 14 * dpr, tw + 2 * pad, 20 * dpr);
      ctx.fillStyle = '#fff0cd'; ctx.fillText(text, lx, ly); labels.push({x: lx, y: ly, w: tw});
    }
    // The caption follows the view: what is on screen is what it counts.
    let n = 0, losses = 0;
    for (const e of visible) if (e.x >= 0 && e.x <= w && e.y >= 0 && e.y <= h) { n += e.s.count; losses += e.s.losses; }
    caption.textContent = `${zoom > 1.05 ? 'In view' : 'Fighting around ' + (T.centre.name || 'the main battle sites')} · `
      + `${n} recorded battle${n === 1 ? '' : 's'}, ${losses.toLocaleString()} casualties in view. `
      + `Ownership: ${longDate(T.date)}${T.outside ? ' (outside the war’s dates)' : ''}. `
      + 'Gold circles show battle sites across the war, sized by casualties; borders show ownership, not a reconstructed frontline.';
    canvas.setAttribute('aria-label', caption.textContent);
  }
  let queued = false;
  const soon = () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; render(); }); } };

  // ---- view changes
  const toCanvas = (cx, cy) => { const r = canvas.getBoundingClientRect(); return [(cx - r.left) * canvas.width / r.width, (cy - r.top) * canvas.height / r.height]; };
  function zoomAt(factor, x, y) {
    const v = st.view, w = canvas.width, h = canvas.height;
    const before = v.width, hb = before * h / w;
    const mx = v.cx - before / 2 + (x / w) * before, my = v.cy - hb / 2 + (y / h) * hb;
    v.width = Math.max(minW, Math.min(maxW, before / factor));
    const ha = v.width * h / w;
    v.cx = mx - (x / w - .5) * v.width; v.cy = my - (y / h - .5) * ha;
    soon();
  }
  const atMin = () => st.view.width <= minW * 1.001, atMax = () => st.view.width >= maxW * .999;
  canvas.addEventListener('wheel', e => {
    const zoomOut = e.deltaY > 0;
    // Let the page scroll when there is nothing left to zoom out of.
    if (zoomOut && atMax()) return;
    e.preventDefault();
    const [x, y] = toCanvas(e.clientX, e.clientY);
    zoomAt(Math.exp(-e.deltaY * (e.deltaMode === 1 ? .05 : .0016)), x, y);
  }, {passive: false});
  canvas.addEventListener('dblclick', e => { const [x, y] = toCanvas(e.clientX, e.clientY); zoomAt(2, x, y); });
  const pointers = new Map();
  let pinch = 0, dragMoved = false, last = null;
  canvas.addEventListener('pointerdown', e => {
    canvas.setPointerCapture(e.pointerId);
    pointers.set(e.pointerId, [e.clientX, e.clientY]);
    dragMoved = false; last = [e.clientX, e.clientY];
    if (pointers.size === 2) { const [a, b] = [...pointers.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); }
    canvas.style.cursor = 'grabbing';
  });
  canvas.addEventListener('pointermove', e => {
    if (pointers.has(e.pointerId)) {
      const prev = pointers.get(e.pointerId);
      pointers.set(e.pointerId, [e.clientX, e.clientY]);
      if (pointers.size === 2) {
        const [a, b] = [...pointers.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (pinch > 0 && d > 0) { const [x, y] = toCanvas((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); zoomAt(d / pinch, x, y); }
        pinch = d; dragMoved = true; tip.hidden = true; return;
      }
      if (Math.abs(e.clientX - last[0]) + Math.abs(e.clientY - last[1]) > 3) dragMoved = true;
      if (dragMoved) {
        const r = canvas.getBoundingClientRect(), v = st.view;
        const per = v.width / r.width;               // map pixels per CSS pixel
        v.cx -= (e.clientX - prev[0]) * per; v.cy -= (e.clientY - prev[1]) * per;
        tip.hidden = true; soon();
      }
      return;
    }
    hover(e);
  });
  const release = e => { pointers.delete(e.pointerId); if (pointers.size < 2) pinch = 0; canvas.style.cursor = 'grab'; };
  canvas.addEventListener('pointercancel', release);
  canvas.addEventListener('pointerup', e => {
    const wasClick = !dragMoved && pointers.size === 1;
    release(e);
    if (wasClick) {
      const hit = siteAt(e);
      st.pinned = hit && st.pinned !== hit.s ? hit.s : null;
      focusBattles(st.pinned); soon();
    }
  });
  canvas.addEventListener('pointerleave', () => { tip.hidden = true; if (st.hl) { st.hl = null; soon(); } });
  canvas.style.cursor = 'grab';
  function siteAt(e) {
    const [x, y] = toCanvas(e.clientX, e.clientY);
    let best = null, bd = Infinity;
    for (const h of st.hits) {
      const d = Math.hypot(h.x - x, h.y - y);
      if (d <= h.r + 4 * dpr && d < bd) { best = h; bd = d; }
    }
    return best;
  }
  function describe(s) {
    const lines = [`<span class="tip-name">${s.name || 'Battle site'}</span>`,
      `<span>${s.count} battle${s.count === 1 ? '' : 's'} · ${s.losses.toLocaleString()} casualties</span>`];
    const list = s.battles.slice().sort((a, b) => dateYear(a.date || '9999.1.1') - dateYear(b.date || '9999.1.1'));
    for (const b of list.slice(0, 6)) {
      const win = b.won ? b.a[0] : b.d[0];
      lines.push(`<span>${b.date || 'undated'} · ${b.sea ? 'naval' : 'land'} · won by ${win} · ${(b.a[2] + b.d[2]).toLocaleString()} lost</span>`);
    }
    if (list.length > 6) lines.push(`<span>and ${list.length - 6} more</span>`);
    return lines.join('');
  }
  function hover(e) {
    const hit = siteAt(e);
    if (!hit) { tip.hidden = true; if (st.hl) { st.hl = null; soon(); } canvas.style.cursor = 'grab'; return; }
    canvas.style.cursor = 'pointer';
    if (st.hl !== hit.s) { st.hl = hit.s; soon(); }
    tip.innerHTML = describe(hit.s); tip.hidden = false;
    const host = wrap.getBoundingClientRect();
    let x = e.clientX - host.left + 14, y = e.clientY - host.top + 14;
    if (x + tip.offsetWidth > host.width - 6) x = e.clientX - host.left - tip.offsetWidth - 12;
    if (y + tip.offsetHeight > host.height - 6) y = e.clientY - host.top - tip.offsetHeight - 12;
    tip.style.left = Math.max(4, x) + 'px'; tip.style.top = Math.max(4, y) + 'px';
  }

  // ---- the battle tables beside the map
  const layout = slot.closest('.warlayout');
  const dry = w.battles.filter(b => !b.sea), sea = w.battles.filter(b => b.sea);
  const rowOf = b => layout && layout.querySelector(
    `tr.battlerow[data-bkind="${b.sea ? 'sea' : 'land'}"][data-bi="${(b.sea ? sea : dry).indexOf(b)}"]`);
  const battleOf = tr => (tr.dataset.bkind === 'sea' ? sea : dry)[+tr.dataset.bi];
  const siteOfBattle = b => T.sites.find(s => s.battles.includes(b));
  function focusBattles(site) {
    if (!layout) return;
    layout.querySelectorAll('tr.battlerow.maphl').forEach(r => r.classList.remove('maphl'));
    if (!site) return;
    let first = null;
    for (const b of site.battles) { const r = rowOf(b); if (r) { r.classList.add('maphl'); first = first || r; } }
    if (first) first.scrollIntoView({block: 'nearest', behavior: 'smooth'});
  }
  if (layout) {
    layout.addEventListener('mouseover', e => {
      const tr = e.target.closest && e.target.closest('tr.battlerow');
      const s = tr ? siteOfBattle(battleOf(tr)) : null;
      if (s !== st.rowHl) { st.rowHl = s; st.hl = s || null; soon(); }
    });
  }

  // ---- controls
  const centreOn = (x, y) => { st.view.cx = x; st.view.cy = y; };
  mk('+', 'Zoom in', () => zoomAt(1.6, canvas.width / 2, canvas.height / 2));
  mk('−', 'Zoom out', () => zoomAt(1 / 1.6, canvas.width / 2, canvas.height / 2));
  mk('⌂', 'Back to the theatre', () => { st.view = {...T.view0}; st.pinned = null; focusBattles(null); soon(); });
  mk('World', 'Show the whole map', () => { st.view.width = maxW; centreOn(W / 2, H / 2); soon(); });
  const lines = mk('Provinces', 'Show province boundaries', () => {
    st.provLines = !st.provLines; lines.setAttribute('aria-pressed', st.provLines); soon();
  });
  lines.setAttribute('aria-pressed', 'false');
  canvas.addEventListener('keydown', e => {
    const v = st.view, step = v.width * .12;
    const moves = {ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step]};
    if (moves[e.key]) { e.preventDefault(); v.cx += moves[e.key][0]; v.cy += moves[e.key][1]; soon(); }
    else if (e.key === '+' || e.key === '=') { e.preventDefault(); zoomAt(1.6, canvas.width / 2, canvas.height / 2); }
    else if (e.key === '-') { e.preventDefault(); zoomAt(1 / 1.6, canvas.width / 2, canvas.height / 2); }
  });
  if (window.ResizeObserver) new ResizeObserver(() => { if (canvas.width !== Math.round(cssW() * dpr)) soon(); }).observe(wrap);
  render();
  slot.__wt = {st, render, zoomAt};
}

function drawWarTheatre(w) {
  const slot = document.getElementById('wartheatre');
  if (!slot) return;
  const view = warTheatre(w);
  if (!view) { slot.remove(); return; }
  warTheatreMount(slot, w, view);
}

// Past a handful, the rest of a list folds away behind a count.
function ibList(rows, keep) {
  if (rows.length <= keep + 1) return rows.join('');
  return rows.slice(0, keep).join('')
    + `<details><summary>and ${rows.length - keep} more</summary>`
    + rows.slice(keep).join('') + `</details>`;
}

/* What each side of the war lost, land and sea apart: {land: {1, -1, 0},
   sea: {...}}, 0 for the losses neither side's list could place.

   Only by side, never by nation. A save keeps one loss figure for each side of
   a battle, under the one nation leading it, and the men an ally had in that
   army are counted in it too -- so a nation's "losses" summed from battles are
   really the losses of every army it led. Which side of the war a battle's
   side was on is sound, though: every army in it was on the same side. */
function warSideLosses(w, sides) {
  const lost = {land: {1: 0, '-1': 0, 0: 0}, sea: {1: 0, '-1': 0, 0: 0}};
  for (const b of w.battles) {
    const marks = sides.battle(b), into = lost[b.sea ? 'sea' : 'land'];
    into[marks[0]] += b.a[2];
    into[marks[1]] += b.d[2];
  }
  return lost;
}

// Each side's casualties, as one total: the war table's figure, split in two.
function ibLosses(w, sides) {
  const {land, sea} = warSideLosses(w, sides);
  const column = side => `<div class="ibtotal"><div class="ibwho">Total</div>`
    + `<span class="ibnum">${(land[side] + sea[side]).toLocaleString()}</span></div>`;
  return {cols: [column(-1), column(1)], unplaced: land[0] + sea[0]};
}

/* Brigades and ships at the first save taken during the war. Only the nations
   the report charts have figures; the rest are counted, not guessed at. */
function ibStrength(parties, date) {
  const at = DATA.facts[date] || {};
  const rows = parties.filter(p => at[p.tag])
    .map(p => [p.tag, at[p.tag].brigades || 0, at[p.tag].ships || 0])
    .sort((x, y) => y[1] - x[1] || y[2] - x[2]);
  const pair = (b, s) => `<span class="ibnum pair"><span>${b.toLocaleString()}</span>`
    + `<span>${s.toLocaleString()}</span></span>`;
  const missing = parties.length - rows.length;
  if (!rows.length)
    return `<span class="rk">No figures for ${missing === 1 ? 'this nation' : `these ${missing} nations`}</span>`;
  return `<div class="ibhead"><span>brigades</span><span>ships</span></div>`
    + ibList(rows.map(([t, b, s]) => `<div class="ibnat">${ibFlag(t)}<div class="ibwho">`
        + `<b style="color:${colourFor(t)}">${nameOf(t)}</b></div>${pair(b, s)}</div>`), 8)
    + `<div class="ibtotal"><div class="ibwho">Total</div>`
    + pair(rows.reduce((n, r) => n + r[1], 0), rows.reduce((n, r) => n + r[2], 0))
    + `</div>`
    + (missing ? `<div class="ibmeta" style="margin-top:4px">and ${missing} with no `
        + `figures at that save</div>` : '');
}

/* What the peace did, in as many words as the saves can back. A war goal is
   judged by who held its state either side of the war (see the goals table),
   so a war nothing saw going in, or one still open, is not given a verdict. */
function ibResult(w, sides) {
  if (w.active) {
    const quiet = warQuietSince(w);
    return quiet ? `Unresolved: still open at the last save, with no battle since ${quiet}`
                 : 'Still being fought at the last save';
  }
  if (!w.goals.length) return '<span class="rk">No war goal was recorded</span>';
  const judged = w.goals.filter(g => g.checkable);
  if (!judged.length) {
    const first = DATA.dates.length ? DATA.years[0] : 0;
    return '<span class="rk">Not known: '
      + (w.end && first && dateYear(w.end) <= first
          ? 'the war was over before the first save'
          : 'no war goal could be checked against who held what') + '</span>';
  }
  const lines = [];
  for (const [side, who] of [[-1, 'Defenders'], [1, 'Attackers'], [0, 'Others']]) {
    const mine = judged.filter(g => sides.which(g.actor) === side);
    if (!mine.length) continue;
    const full = mine.filter(g => g.met).length;
    const part = mine.filter(g => g.part).length;
    const cls = full === mine.length ? 'up' : full + part ? '' : 'down';
    const text = mine.length === 1
      ? `${who}' war goal ${full ? 'taken' : part ? 'taken in part' : 'not taken'}`
      : `${who} took ${full + part} of ${mine.length} war goals`
        + (part ? `, ${part} in part` : '');
    lines.push(`<span class="${cls}">${text}</span>`);
  }
  return lines.join('<br>');
}

function warInfobox(w) {
  const sides = warSides(w);
  const opening = warOpening(w);
  const gp = warGreatPowers(opening);
  const dfd = ibParties(w, 'defender', gp);
  const att = ibParties(w, 'attacker', gp);
  const cols = (left, right, named) => {
    const side = label => named ? '' : `<div class="ibside stacked">${label}</div>`;
    return `<div class="ibcols"><div class="ibcol">${side('Defenders')}${left}</div>`
      + `<div class="ibcol">${side('Attackers')}${right}</div></div>`;
  };
  const band = title => `<div class="ibband" data-war-section="${title}">${title}</div>`;

  const facts = [];
  const fact = (label, html) => facts.push(`<dt>${label}</dt><dd>${html}</dd>`);
  const span = warSpan(w.start, w.active ? DATA.lastDate : w.end);
  fact('Date', `${longDate(w.start)} &ndash; ${w.active ? 'ongoing' : longDate(w.end)}`
    + (span ? `<br><span class="rk">${span}${w.active ? ' by the last save' : ''}</span>` : ''));
  fact('Result', ibResult(w, sides));
  if (w.transfers.length) {
    fact('Territorial changes', `<ul>${w.transfers.map(t =>
      `<li>${ibName(t[2])} ceded ${t[1] || t[0] || 'a state'} to ${ibName(t[3])}`
      + (t[4] < t[5] ? ` <span class="rk">(${t[4]} of ${t[5]} provinces)</span>`
         : !(t[1] || t[0]) ? ` <span class="rk">(${t[4]} province${t[4] === 1 ? '' : 's'})</span>`
         : '')
      + `</li>`).join('')}</ul>`);
  }
  if (w.battles.length) {
    const naval = w.battles.filter(b => b.sea).length;
    const land = w.battles.length - naval;
    const won = {1: 0, '-1': 0};
    for (const b of w.battles) {
      const side = sides.battle(b)[b.won ? 0 : 1];
      if (side) won[side]++;
    }
    fact('Battles', [land ? `${land} on land` : '', naval ? `${naval} at sea` : '']
      .filter(Boolean).join(', ')
      + `<br><span class="rk">defenders won ${won[-1]}, attackers ${won[1]}</span>`);
  } else {
    fact('Battles', '<span class="rk">None recorded</span>');
  }

  const notes = [];
  let body = band('Belligerents')
    + cols(ibBelligerents('Defenders', dfd), ibBelligerents('Attackers', att), true);
  if (opening && DATA.facts[opening.date]) {
    body += band('Strength')
      + `<div class="ibcaption">At ${opening.date}, ${opening.what}</div>`
      + cols(ibStrength(dfd, opening.date), ibStrength(att, opening.date));
  }
  if (w.battles.length) {
    const lost = ibLosses(w, sides);
    body += band('Casualties and losses') + cols(lost.cols[0], lost.cols[1])
      + `<div class="ibcaption" style="padding:10px 14px;border-top:1px solid var(--grid)">Total casualties: <b>${w.battles.reduce((n, b) => n + b.a[2] + b.d[2], 0).toLocaleString()}</b></div>`;
    notes.push('Casualties are each side&rsquo;s losses in its battles, men and ships '
      + 'together. By nation they are the losses of the armies each nation led, in the '
      + 'table below: a save records one loss figure for each side of a battle, under '
      + 'the nation leading it, whoever&rsquo;s troops died.');
    if (lost.unplaced)
      notes.push(`${lost.unplaced.toLocaleString()} more were lost by armies `
        + `neither side&rsquo;s list could place.`);
  }
  if (!w.battles.length) body += band('Casualties and losses') + '<div class="ibcaption" style="padding-bottom:10px">No battle casualties recorded.</div>';
  if (Object.keys(DATA.greatPowers || {}).length) {
    notes.push(opening
      ? `Great-power ranks as of ${opening.date}, ${opening.what}.`
      : 'No save shows this war going in, so great powers are not marked: '
        + 'the saves cannot say who was one then.');
  }

  return `<div class="ib"><div class="ibtitle"><span>${w.name}</span><button type="button" class="war-export" title="Export war summary as PNG" aria-label="Export war summary as PNG"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M14 3H4v18h16V11M15 3h6v6M21 3l-9 9M4 17l5-5 5 5 3-3 3 3"/><circle cx="8" cy="7" r="1"/></svg></button><span class="war-export-status" role="status"></span></div>`
    + (MAP && w.battles.length ? '<figure id="wartheatre" class="wartheatre"></figure>' : '')
    + `<dl class="ibfacts">${facts.join('')}</dl>`
    + body
    + (notes.length ? `<div class="ibnote">${notes.map(n => `<p>${n}</p>`).join('')}</div>` : '')
    + `</div>`;
}

// A side's unit string is "kind:n;kind:n", largest first. Parsed once here for
// both the (unused in the row) army total and the expanded composition list.
function sideUnits(s) {
  const units = s[3] ? s[3].split(';').map(p => {
    const [kind, n] = p.split(':');
    return [gameName(kind), +n];
  }) : [];
  return {units, army: units.reduce((sum, [, n]) => sum + n, 0)};
}

/* ---------------- losses by nation ---------------- */

/* One row per nation that fought: its battles, wins, and the men and ships it
   lost and dealt. A save keeps one loss figure per side of a battle under the
   nation leading that army, so these are the losses of the armies each nation
   led -- allies' troops in them included -- and the casualties dealt are what
   the army across the field lost. */
function warNationRows(w) {
  const sides = warSides(w), rows = new Map();
  const row = tag => {
    let r = rows.get(tag);
    if (!r) rows.set(tag, r = {tag, side: 0, battles: 0, won: 0, lostB: 0,
      menLost: 0, shipsLost: 0, menDealt: 0, shipsDealt: 0});
    return r;
  };
  for (const side of ['attacker', 'defender'])
    for (const p of belParties(w, side)) { const r = row(p.tag); if (!r.side) r.side = side === 'attacker' ? 1 : -1; }
  for (const b of w.battles) {
    const marks = sides.battle(b);
    const take = (mine, theirs, mark, win) => {
      const r = row(mine[0]);
      if (!r.side && mark) r.side = mark;
      r.battles++; if (win) r.won++; else r.lostB++;
      if (b.sea) { r.shipsLost += mine[2]; r.shipsDealt += theirs[2]; }
      else { r.menLost += mine[2]; r.menDealt += theirs[2]; }
    };
    take(b.a, b.d, marks[0], b.won);
    take(b.d, b.a, marks[1], !b.won);
  }
  return [...rows.values()];
}
function warNationInner(w) {
  const dealt = warNationMode === 'dealt';
  const rows = warNationRows(w).map(r => ({...r,
    men: dealt ? r.menDealt : r.menLost, ships: dealt ? r.shipsDealt : r.shipsLost,
    ratio: r.menLost > 0 ? r.menDealt / r.menLost : null, name: nameOf(r.tag)}));
  const key = warNationSort.key, dir = warNationSort.dir;
  rows.sort((a, b) => {
    const x = a[key], y = b[key];
    if (x == null || y == null) return x == null ? (y == null ? 0 : 1) : -1;
    return (typeof x === 'string' ? x.localeCompare(y) : x - y) * dir || b.men - a.men;
  });
  const peak = Math.max(1, ...rows.map(r => r.men));
  const head = [['name', 'Nation', ''], ['side', 'Side', ''], ['battles', 'Battles', 'num'], ['won', 'Won–lost', 'num'],
    ['men', dealt ? 'Men killed' : 'Men lost', 'num wn-men'], ['ships', dealt ? 'Ships sunk' : 'Ships lost', 'num'],
    ['ratio', 'Dealt/lost', 'num']];
  const sideLabel = s => s > 0 ? '<span class="wn-side att">Attacker</span>' : s < 0 ? '<span class="wn-side def">Defender</span>' : '<span class="rk">—</span>';
  const sum = (s, k) => rows.filter(r => r.side === s).reduce((n, r) => n + r[k], 0);
  const foot = (label, s) => `<tr><td colspan="4">${label}</td><td class="num">${sum(s, 'men').toLocaleString()}</td>`
    + `<td class="num">${sum(s, 'ships').toLocaleString()}</td><td></td></tr>`;
  return `<div class="wn-head"><div class="segments" role="group" aria-label="Which figure">`
    + `<button type="button" data-wn-mode="lost" aria-pressed="${!dealt}">Losses</button>`
    + `<button type="button" data-wn-mode="dealt" aria-pressed="${dealt}">Casualties dealt</button></div>`
    + `<span class="rk">${dealt ? 'what the enemy army lost in the battles this nation led' : 'what the armies this nation led lost'}</span></div>`
    + `<div class="tablewrap"><table class="mini wntable"><thead><tr>`
    + head.map(([k, label, cls]) => `<th data-wn-sort="${k}"${cls ? ` class="${cls}"` : ''}`
        + (key === k ? ` aria-sort="${dir < 0 ? 'descending' : 'ascending'}"` : '') + `>${label}</th>`).join('')
    + `</tr></thead><tbody>`
    + rows.map(r => `<tr${r.battles ? '' : ' class="idle"'}><td>${warTag(r.tag)} <span class="rk">${r.name}</span></td>`
        + `<td>${sideLabel(r.side)}</td><td class="num">${r.battles || '—'}</td>`
        + `<td class="num">${r.battles ? r.won + '–' + r.lostB : '—'}</td>`
        + `<td class="num wn-men">${r.men ? r.men.toLocaleString() : '—'}`
        +   (r.men ? `<i class="wn-bar" style="width:${Math.max(2, r.men / peak * 100)}%;background:${colourFor(r.tag)}"></i>` : '') + `</td>`
        + `<td class="num">${r.ships ? r.ships.toLocaleString() : '—'}</td>`
        + `<td class="num">${r.ratio == null ? '—' : r.ratio.toFixed(2)}</td></tr>`).join('')
    + `</tbody><tfoot>${foot('Attackers, together', 1)}${foot('Defenders, together', -1)}</tfoot></table></div>`
    + `<p class="note">A save records one loss figure for each side of a battle, under the nation leading it, `
    + `so a nation here carries the losses of every army it led, its allies&rsquo; men included. `
    + `Dealt per lost is men killed over men lost, land battles only.</p>`;
}
const warNation = w => `<div class="wnation">${warNationInner(w)}</div>`;
function bindWarNation(root, w) {
  const host = root.querySelector('.wnation');
  if (!host) return;
  const wire = () => {
    host.querySelectorAll('[data-wn-mode]').forEach(b => b.onclick = () => {
      warNationMode = b.dataset.wnMode; host.innerHTML = warNationInner(w); wire();
    });
    host.querySelectorAll('th[data-wn-sort]').forEach(th => th.onclick = () => {
      const k = th.dataset.wnSort;
      if (warNationSort.key === k) warNationSort.dir *= -1;
      else warNationSort = {key: k, dir: k === 'name' || k === 'side' ? 1 : -1};
      host.innerHTML = warNationInner(w); wire();
    });
  };
  wire();
}

/* ---------------- one battle, in full ---------------- */

const warNearestSave = date => {
  if (!date || !DATA.dates.length) return DATA.dates[0] || '';
  const y = dateYear(date);
  let at = 0;
  DATA.years.forEach((v, i) => { if (v <= y) at = i; });
  return DATA.dates[at];
};
const battleOrderMemo = new WeakMap();
function battleOrder(w) {
  if (battleOrderMemo.has(w)) return battleOrderMemo.get(w);
  const list = w.battles.map((b, i) => ({b, i}))
    .sort((x, y) => (x.b.date ? dateYear(x.b.date) : 1e9) - (y.b.date ? dateYear(y.b.date) : 1e9) || x.i - y.i)
    .map(x => x.b);
  battleOrderMemo.set(w, list);
  return list;
}
function battleArmy(b, key, label, won) {
  const s = b[key], o = b[key === 'a' ? 'd' : 'a'];
  const {units, army} = sideUnits(s);
  const what = b.sea ? 'ships' : 'men';
  const rate = army ? (s[2] / army * 100).toFixed(1) + '% of its ' + what : '';
  return `<div class="bt-army${won ? ' won' : ''}"><div class="bt-role">${label}${won ? ' · victor' : ''}</div>`
    + `<div class="bt-nation">${warTag(s[0])} <span>${nameOf(s[0])}</span></div>`
    + `<dl class="bt-facts"><dt>Commander</dt><dd>${s[1] || '—'}</dd>`
    + `<dt>Engaged</dt><dd>${army.toLocaleString()} ${what}</dd>`
    + `<dt>Lost</dt><dd>${s[2].toLocaleString()}${rate ? ` <span class="rk">&middot; ${rate}</span>` : ''}</dd>`
    + `<dt>Inflicted</dt><dd>${o[2].toLocaleString()}</dd></dl>`
    + (units.length ? `<table class="bt-units">${units.map(([kind, n]) =>
        `<tr><td>${kind}</td><td class="num">${n.toLocaleString()}</td>`
        + `<td class="bar"><i style="width:${army ? Math.max(2, n / army * 100) : 0}%"></i></td></tr>`).join('')}</table>`
      : '<span class="rk">No composition recorded.</span>')
    + `</div>`;
}
function battleBox() {
  let d = document.getElementById('battlebox');
  if (!d) {
    d = document.createElement('dialog'); d.id = 'battlebox'; d.className = 'battlebox';
    d.setAttribute('aria-label', 'Battle record');
    document.body.append(d);
    d.addEventListener('click', e => { if (e.target === d) d.close(); });
  }
  return d;
}
function openBattle(w, b) {
  const d = battleBox();
  const order = battleOrder(w), at = order.indexOf(b);
  const sides = warSides(w), marks = sides.battle(b);
  const aArmy = sideUnits(b.a).army, dArmy = sideUnits(b.d).army;
  const winner = b.won ? b.a : b.d, loser = b.won ? b.d : b.a;
  const ratio = winner[2] > 0 ? loser[2] / winner[2] : null;
  const state = MAP && b.province ? mapStateName(b.province, warNearestSave(b.date || w.start)) : '';
  const sideName = m => m > 0 ? 'attacking side of the war' : m < 0 ? 'defending side of the war' : '';
  const tile = (l, v) => `<div><div class="l">${l}</div><div class="v">${v}</div></div>`;
  const same = order.filter(x => x !== b && x.province && x.province === b.province);
  d.innerHTML = `<div class="bt-top"><h3>Battle of ${b.name}</h3>`
    + `<span class="rk">${b.sea ? 'Naval' : 'Land'} battle · ${w.name}</span>`
    + `<button type="button" class="bt-close" aria-label="Close">Close</button></div>`
    + `<div class="bt-body"><div class="bt-sum">`
    + tile('Result', (b.won ? 'Attacking side' : 'Defending side') + ' won')
    + tile('Date', b.date ? longDate(b.date) : '<span class="rk">not recorded</span>')
    + tile('Place', (state ? state + ' · ' : '') + (b.province ? 'province ' + b.province : '—'))
    + tile('Engaged', (aArmy + dArmy).toLocaleString() + ' ' + (b.sea ? 'ships' : 'men'))
    + tile('Lost', (b.a[2] + b.d[2]).toLocaleString())
    + tile('Loss ratio', ratio == null ? '—' : `1 : ${ratio.toFixed(2)}`)
    + `</div><div class="bt-armies">`
    + battleArmy(b, 'a', 'Attacking army' + (sideName(marks[0]) ? ' · ' + sideName(marks[0]) : ''), b.won)
    + battleArmy(b, 'd', 'Defending army' + (sideName(marks[1]) ? ' · ' + sideName(marks[1]) : ''), !b.won)
    + `</div>`
    + (same.length ? `<div class="bt-more">Also fought here in this war: `
        + same.map(x => `<button type="button" data-bt-other="${order.indexOf(x)}">${x.date || 'undated'} · ${x.won ? 'attacker' : 'defender'} won</button>`).join('') + `</div>` : '')
    + `<div class="bt-nav"><button type="button" class="bt-prev"${at > 0 ? '' : ' disabled'}>&larr; Earlier</button>`
    + `<span class="rk">battle ${at + 1} of ${order.length}, by date${w.dated < w.battles.length ? ' (undated ones last)' : ''}</span>`
    + `<button type="button" class="bt-next"${at < order.length - 1 ? '' : ' disabled'}>Later &rarr;</button></div>`
    + `<p class="note">Losses are the save&rsquo;s own figure for each side, under the nation leading it. `
    + `Composition is what each army fielded.</p></div>`;
  d.querySelector('.bt-close').onclick = () => d.close();
  const go = i => { if (order[i]) openBattle(w, order[i]); };
  d.querySelector('.bt-prev').onclick = () => go(at - 1);
  d.querySelector('.bt-next').onclick = () => go(at + 1);
  d.querySelectorAll('[data-bt-other]').forEach(bt => bt.onclick = () => go(+bt.dataset.btOther));
  if (!d.open) d.showModal();
}

function battleDetail(b, kind, index) {
  const side = (label, s) => {
    const {units, army} = sideUnits(s);
    return `<div class="battleside"><div class="sidehead">${label}</div>`
      + `<div class="side">${warTag(s[0])}`
      + `<span class="who">${s[1] || '—'}</span>`
      + units.map(([kind, n]) =>
          `<span class="unit">${kind} ${n.toLocaleString()}</span>`).join('')
      + `</div>`
      + `<div class="sidetotal">army <b>${army.toLocaleString()}</b>`
      +   ` &nbsp; lost <b>${s[2].toLocaleString()}</b></div>`
      + `</div>`;
  };
  return `<tr class="battledetail"><td colspan="8"><div class="battlesides">`
    + side('Defending side', b.d) + side('Attacking side', b.a)
    + `</div><button type="button" class="battle-open" data-bkind="${kind}" data-bi="${index}">Full record &rarr;</button></td></tr>`;
}

function warBattleTable(list, title, kind) {
  if (!list.length) return '';
  const get = {
    date: b => dateKey(b.date),
    name: b => b.name.toLowerCase(),
    alost: b => b.a[2],
    dlost: b => b.d[2],
    total: b => b.a[2] + b.d[2],
  }[warBattleSort.key] || (b => dateKey(b.date));
  const rows = list.slice().sort((x, y) => {
    const a = get(x), b = get(y);
    return (a < b ? -1 : a > b ? 1 : 0) * warBattleSort.dir;
  });
  // Defender before Attacker, matching how a reader asks "who held, who came
  // for it" -- the Winner column already carries whichever side actually won.
  const head = [['date', 'Date'], ['name', 'Battle'], ['', 'Winner'],
                ['', 'Defending side'], ['dlost', 'Lost'],
                ['', 'Attacking side'], ['alost', 'Lost'], ['total', 'Total losses']];
  // Column widths sum to 100%. Fixed rather than content-driven -- see
  // .battletable -- so this table can never push the page wider than the
  // screen no matter how long a battle or nation name gets.
  const widths = [12, 20, 9, 11, 10, 11, 10, 17];
  const numCol = [true, false, false, false, true, false, true, true];
  return `<div class="techsub" style="margin-top:12px">${title} `
    + `<span class="rk">${list.length}</span></div>`
    + `<div class="tablewrap fit"><table class="mini battletable">`
    + `<colgroup>${widths.map(w => `<col style="width:${w}%">`).join('')}</colgroup>`
    + `<thead><tr>`
    + head.map(([k, label], i) => {
        const cls = numCol[i] ? ' class="num"' : '';
        return k
          ? `<th data-bk="${k}"${cls}${warBattleSort.key === k ? ' aria-sort="' +
              (warBattleSort.dir < 0 ? 'descending' : 'ascending') + '"' : ''}>${label}</th>`
          : `<th${cls}>${label}</th>`;
      }).join('')
    + `</tr></thead><tbody>`
    + rows.map((b, i) => {
        const win = b.won ? b.a[0] : b.d[0];
        const open = expandedBattles.has(b);
        return `<tr class="battlerow${open ? ' on' : ''}" `
            + `data-bkind="${kind}" data-bi="${list.indexOf(b)}">`
          + `<td class="num">${b.date || '<span class="rk">unknown</span>'}</td>`
          + `<td>${b.name}</td><td>${warTag(win)}</td>`
          + `<td>${warTag(b.d[0])}</td>`
          + `<td class="num">${b.d[2].toLocaleString()}</td>`
          + `<td>${warTag(b.a[0])}</td>`
          + `<td class="num">${b.a[2].toLocaleString()}</td>`
          + `<td class="num">${(b.a[2] + b.d[2]).toLocaleString()}</td></tr>`
          + (open ? battleDetail(b, kind, list.indexOf(b)) : '');
      }).join('')
    + `</tbody></table></div>`;
}

// Render a styled copy of the infobox, rather than redraw its flags and text.
async function warSummaryPNG(source) {
  await document.fonts.ready;
  const clone = source.cloneNode(true);
  const originals = [source, ...source.querySelectorAll('*')];
  const copies = [clone, ...clone.querySelectorAll('*')];
  originals.forEach((node, index) => {
    const style = getComputedStyle(node);
    copies[index].style.cssText = Array.from(style).map(key => key + ':' + style.getPropertyValue(key) + ';').join('');
  });
  let section = '';
  for (const child of [...clone.children]) {
    if (child.classList.contains('ibband')) section = child.dataset.warSection;
    if (child.classList.contains('ibtitle') || child.classList.contains('ibnote')) continue;
    if (child.classList.contains('ibfacts')) {
      [...child.children].slice(2).forEach(node => node.remove());
      child.style.height = 'auto';
      continue;
    }
    if (section === 'Belligerents' || section === 'Casualties and losses') continue;
    child.remove();
  }
  clone.querySelectorAll('.war-export, .war-export-status').forEach(node => node.remove());
  clone.querySelectorAll('details').forEach(node => {
    node.open = true; node.style.height = 'auto';
    node.querySelector('summary')?.remove();
  });
  // Computed pixel heights describe the original collapsed layout. Let the
  // selected sections reflow at the same width after removing other content.
  clone.querySelectorAll('div,dl,dd').forEach(node => {
    node.style.height = 'auto';
    if (node.style.display === 'grid') node.style.gridTemplateRows = 'none';
  });
  const width = Math.ceil(source.getBoundingClientRect().width);
  clone.style.width = width + 'px'; clone.style.maxWidth = 'none'; clone.style.height = 'auto';
  clone.style.margin = '0';
  const stage = document.createElement('div');
  stage.style.cssText = 'position:fixed;left:-100000px;top:0;pointer-events:none;';
  stage.appendChild(clone); document.body.appendChild(stage);
  try {
    await Promise.all([...clone.querySelectorAll('img')].map(img => img.decode()));
    const height = Math.ceil(clone.getBoundingClientRect().height);
    // SVG images have their own font context. Embed the report's webfonts so
    // the exported text keeps the same metrics and appearance.
    const fontRules = [];
    const loadedFonts = [...document.fonts].filter(font => font.status === 'loaded');
    for (const sheet of loadedFonts.length ? document.styleSheets : []) {
      let css;
      try { css = [...sheet.cssRules].map(rule => rule.cssText).join('\n'); }
      catch { if (!sheet.href) continue; const response = await fetch(sheet.href); if (!response.ok) throw new Error('Could not load report fonts.'); css = await response.text(); }
      for (const rule of css.match(/@font-face\s*\{[^}]*\}/g) || []) {
        if (!loadedFonts.some(font => rule.includes(font.family.replace(/[\"']/g, '')))) continue;
        let embedded = rule;
        for (const match of rule.matchAll(/url\(["']?([^"')]+)["']?\)/g)) {
          const response = await fetch(new URL(match[1], sheet.href || location.href));
          if (!response.ok) throw new Error('Could not load report fonts.');
          const data = await new Promise((resolve, reject) => {
            const reader = new FileReader(); reader.onload = () => resolve(reader.result); reader.onerror = reject;
            response.blob().then(blob => reader.readAsDataURL(blob), reject);
          });
          embedded = embedded.replace(match[0], 'url("' + data + '")');
        }
        fontRules.push(embedded);
      }
    }
    const root = document.createElementNS('http://www.w3.org/1999/xhtml', 'div');
    const sheet = source.closest('.sheet');
    const sheetStyle = getComputedStyle(sheet);
    const sheetBox = sheet.getBoundingClientRect(), sourceBox = source.getBoundingClientRect();
    root.style.cssText = 'width:' + width + 'px;background-color:' + getComputedStyle(document.body).backgroundColor + ';';
    root.style.backgroundImage = sheetStyle.backgroundImage;
    root.style.backgroundSize = sheetBox.width + 'px ' + sheetBox.height + 'px';
    root.style.backgroundPosition = (sheetBox.left - sourceBox.left) + 'px ' + (sheetBox.top - sourceBox.top) + 'px';
    const style = document.createElement('style'); style.textContent = fontRules.join('\n'); root.append(style, clone);
    const xml = new XMLSerializer().serializeToString(root);
    const svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + width + '" height="' + height + '"><foreignObject width="100%" height="100%">' + xml + '</foreignObject></svg>';
    const img = new Image();
    await new Promise((resolve, reject) => { img.onload = resolve; img.onerror = () => reject(new Error('Could not render the war summary.')); img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg); });
    const canvas = document.createElement('canvas'); canvas.width = width * 2; canvas.height = height * 2;
    const ctx = canvas.getContext('2d'); ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    return await new Promise((resolve, reject) => canvas.toBlob(blob => blob ? resolve(blob) : reject(new Error('Could not encode the war summary.')), 'image/png'));
  } finally { stage.remove(); }
}

function attachWarExport(box, war) {
  const button = box.querySelector('.war-export');
  button.onclick = async () => {
    const status = box.querySelector('.war-export-status');
    button.disabled = true; status.textContent = 'Preparing image…';
    try {
      const blob = await warSummaryPNG(box.querySelector('.ib'));
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a'); link.href = url;
      link.download = (war.name.replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '') || 'war') + '-summary.png';
      document.body.appendChild(link); link.click(); link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      status.textContent = 'PNG ready.';
    } catch (error) { status.textContent = 'Export failed: ' + error.message; }
    finally { button.disabled = false; }
  };
}

/* =============== THE LEGACY LAYOUT =============== */

// Which layout a war opens in, 'infobox' or 'legacy': kept while the report
// is open, like the sorts, so the next war opens in the one last chosen.
let warView = 'infobox';
let legacyBattleSort = {key: 'total', dir: -1};

/* One side's panel: its leader's flag, its totals, its nations. No losses by
   nation, for the reason warSideLosses gives. */
function legacySide(w, side, lost, mark) {
  const parties = belParties(w, side);
  const leader = (parties.find(p => p.leads) || parties[0] || {}).tag || '';
  const ended = p => p.left || (w.active ? '<span class="rk">ongoing</span>' : w.end || '—');
  const label = side === 'attacker' ? 'Original attacker' : 'Original defender';
  return `<div class="lgpanel lgside" data-side="${side}">`
    + (leader ? ibFlag(leader, 'hero') : '')
    + `<dl><dt>${label}:</dt><dd>${leader ? warTag(leader) : '—'}</dd>`
    + `<dt>Total losses:</dt><dd>${lost.land[mark].toLocaleString()}</dd>`
    + `<dt>Total ships lost:</dt><dd>${lost.sea[mark].toLocaleString()}</dd></dl>`
    + `<div class="tablewrap fit"><table class="mini"><thead><tr>`
    + `<th>Flag</th><th>Country</th><th class="num">Joined</th>`
    + `<th class="num">Ended</th></tr></thead><tbody>`
    + parties.map(p => `<tr><td>${warFlag(p.tag)}</td>`
        + `<td><b style="color:${colourFor(p.tag)}">${p.tag}</b></td>`
        + `<td class="num">${p.joined || '—'}</td><td class="num">${ended(p)}</td></tr>`)
      .join('')
    + `</tbody></table></div></div>`;
}

/* The war's first goal, as the save's original_wargoal has it. Whether it was
   fulfilled and when it was added are only in the war_goal records, so they
   are shown when exactly one of those is the same demand, and not otherwise. */
function legacyGoal(w) {
  const g = w.goal || {};
  const same = w.goals.filter(x => x.cb === g.casus_belli && x.actor === g.actor
                                   && x.receiver === g.receiver);
  const one = same.length === 1 ? same[0] : null;
  const fulfilled = !one || one.sieged === null ? '—' : one.sieged ? 'Yes' : 'No';
  return [['Actor', warTag(g.actor)], ['Receiver', warTag(g.receiver)],
          ['Casus belli', g.casus_belli
            ? `<span title="${g.casus_belli}">${gameName(g.casus_belli)}</span>` : '—'],
          ['State ID', g.province || '—'], ['Is fulfilled', fulfilled],
          ['Date', one && one.added || '—']];
}

function legacyBattles(w) {
  const total = b => b.a[2] + b.d[2];
  const get = {
    name: b => b.name.toLowerCase(), date: b => b.date ? dateYear(b.date) : 9999,
    attacker: b => b.a[0], defender: b => b.d[0], type: b => b.sea ? 1 : 0,
    result: b => b.won ? 1 : 0, total,
  }[legacyBattleSort.key] || total;
  const rows = w.battles.slice().sort((x, y) => {
    const a = get(x), b = get(y);
    return (a < b ? -1 : a > b ? 1 : 0) * legacyBattleSort.dir;
  });
  legacyShown = rows;
  const head = [['name', 'Battle'], ['date', 'Date'], ['attacker', 'Attacking side'],
                ['defender', 'Defending side'], ['type', 'Type'], ['result', 'Result'],
                ['total', 'Total losses']];
  const num = k => k === 'date' || k === 'total' ? ' class="num"' : '';
  return `<div class="tablewrap fit"><table class="mini lgbattles"><thead><tr>`
    + head.map(([k, label]) => `<th data-lk="${k}"${num(k)}`
        + (k === 'result' ? ' title="Whether the war\u2019s attacking side won"' : '')
        + (legacyBattleSort.key === k ? ` aria-sort="${legacyBattleSort.dir < 0
            ? 'descending' : 'ascending'}"` : '') + `>${label}</th>`).join('')
    + `</tr></thead><tbody>`
    + rows.map((b, i) => `<tr class="lgrow" data-li="${i}" title="Double-click for the full record"><td>${b.name}</td>`
        + `<td class="num">${b.date || '<span class="rk">unknown</span>'}</td>`
        + `<td>${warTag(b.a[0])}</td><td>${warTag(b.d[0])}</td>`
        + `<td>${b.sea ? 'Naval' : 'Land'}</td><td>${b.won ? 'Yes' : 'No'}</td>`
        + `<td class="num">${total(b).toLocaleString()}${b.sea ? ' <span class="rk">ships</span>' : ''}</td></tr>`)
      .join('')
    + `</tbody></table></div>`;
}

function warLegacy(w) {
  const lost = warSideLosses(w, warSides(w));
  const land = lost.land[1] + lost.land[-1] + lost.land[0];
  const sea = lost.sea[1] + lost.sea[-1] + lost.sea[0];
  const grid = rows => `<dl class="lggrid">${rows.map(([k, v]) =>
    `<dt>${k}:</dt><dd>${v}</dd>`).join('')}</dl>`;
  const general = [['Start date', w.start || '—'],
                   ['End date', w.active ? '<span class="rk">ongoing</span>' : w.end || '—'],
                   ['Total losses', land.toLocaleString()],
                   ['Total ships lost', sea.toLocaleString()],
                   ['Has ended', w.active ? 'No' : 'Yes']];
  const notes = ['Losses are men lost in land battles, ships lost those sunk in naval '
    + 'ones. A side&rsquo;s totals are its battles&rsquo; losses. By nation they are the '
    + 'losses of the armies each nation led: a save records one loss figure for each '
    + 'side of a battle, under the nation leading it.'];
  if (lost.land[0] || lost.sea[0])
    notes.push(`${lost.land[0].toLocaleString()} men and ${lost.sea[0].toLocaleString()} `
      + `ships were lost by armies neither side&rsquo;s list could place.`);
  return `<div class="lgwar">`
    + legacySide(w, 'attacker', lost, 1)
    + `<div class="lgcentre"><div class="lgpanel"><h3 class="lgtitle">${w.name}</h3>`
    + `<div class="lgcols"><div><div class="lgcap">General information</div>${grid(general)}</div>`
    + `<div><div class="lgcap">Original wargoal</div>${grid(legacyGoal(w))}</div></div></div>`
    + `<div class="lgpanel">`
    + (w.battles.length ? `<div class="segments lgtabs" role="group" aria-label="Battles or losses">`
        + `<button type="button" data-lgtab="battles" aria-pressed="${legacyTab === 'battles'}">Battles <span class="rk">${w.battles.length}</span></button>`
        + `<button type="button" data-lgtab="nations" aria-pressed="${legacyTab === 'nations'}">Losses by nation</button></div>` : '')
    + (!w.battles.length ? '<span class="rk">No battles recorded.</span>'
        : legacyTab === 'nations' ? warNation(w)
        : legacyBattles(w) + '<p class="note">Double-click a battle for its full record.</p>')
    + notes.map(n => `<p class="note">${n}</p>`).join('') + `</div></div>`
    + legacySide(w, 'defender', lost, -1)
    + `</div>`;
}

function drawWarDetail() {
  const box = document.getElementById('wardetail');
  const selected = warPick !== null && !!WARS[warPick];
  document.getElementById('warlist').hidden = selected;
  document.getElementById('warback').hidden = !selected;
  document.getElementById('warbar').hidden = !selected;
  if (warPick === null || !WARS[warPick]) {
    box.innerHTML = '';
    return;
  }
  const w = WARS[warPick];
  for (const view of ['infobox', 'legacy'])
    document.getElementById('warview-' + view).setAttribute('aria-pressed', warView === view);
  if (warView === 'legacy') {
    box.innerHTML = warLegacy(w);
    box.querySelectorAll('[data-lgtab]').forEach(bt => {
      bt.onclick = () => { legacyTab = bt.dataset.lgtab; drawWarDetail(); };
    });
    bindWarNation(box, w);
    box.querySelectorAll('tr.lgrow').forEach(tr => {
      tr.ondblclick = () => openBattle(w, legacyShown[+tr.dataset.li]);
    });
    box.querySelectorAll('th[data-lk]').forEach(th => {
      th.onclick = () => {
        const k = th.dataset.lk;
        if (legacyBattleSort.key === k) legacyBattleSort.dir *= -1;
        else legacyBattleSort = {key: k, dir: k === 'total' ? -1 : 1};
        drawWarDetail();
      };
    });
    return;
  }
  const goals = w.goals.length
    ? `<table class="mini fitmini"><thead><tr><th>Demand</th><th>By</th><th>On</th>`
      + `<th>State</th><th>Taken at the peace</th><th>Occupied mid-war</th>`
      + `</tr></thead><tbody>`
      + w.goals.map(g =>
          `<tr><td>${gameName(g.cb)}</td>`
          + `<td>${warTag(g.actor)}</td><td>${warTag(g.receiver)}</td>`
          + `<td>${g.state || '—'}</td>`
          + `<td class="${g.met ? 'up' : g.part ? '' : g.checkable ? 'down' : ''}">`
          +   (!g.checkable ? '<span class="rk">not checkable</span>'
               : g.met ? `all ${g.of}` : g.part ? `${g.took} of ${g.of}` : 'none')
          + `</td>`
          + `<td class="rk">${g.sieged === null ? '—' : g.sieged ? 'yes' : 'no'}</td></tr>`)
        .join('')
      + `</tbody></table>`
      + `<p class="note">Taken at the peace shows territorial gains; occupied mid-war shows recorded occupation.</p>`
    : `<p class="note">No war goal was recorded for this war.</p>`;

  // What changed hands is the infobox's "Territorial changes" row now.
  const sea = w.battles.filter(b => b.sea), dry = w.battles.filter(b => !b.sea);
  const undated = w.battles.length - w.dated;
  box.innerHTML =
    `<div class="warlayout">${warInfobox(w)}<div class="warmain">`
    + `<div class="techsub">War goals</div>${goals}`
    + (w.battles.length ? `<div class="techsub" style="margin-top:12px">Losses by nation</div>${warNation(w)}` : '')
    + (w.battles.length ? '<p class="note">Click a battle for its units; double-click it, or use <b>Full record</b>, for the whole battle. Attacking and defending side are the war&rsquo;s sides, which is how the save lists the two armies of a battle.</p>' : '')
    + warBattleTable(dry, 'Land battles', 'land')
    + warBattleTable(sea, 'Naval battles', 'sea')
    + (undated ? `<p class="note">${undated} battle${undated === 1 ? ' has' : 's have'} no recorded date.</p>` : '')
    + `</div></div>`;

  drawWarTheatre(w);
  attachWarExport(box, w);
  bindWarNation(box, w);
  box.querySelectorAll('button.battle-open').forEach(bt => {
    bt.onclick = e => { e.stopPropagation(); openBattle(w, (bt.dataset.bkind === 'sea' ? sea : dry)[+bt.dataset.bi]); };
  });

  box.querySelectorAll('th[data-bk]').forEach(th => {
    th.onclick = () => {
      const k = th.dataset.bk;
      if (warBattleSort.key === k) warBattleSort.dir *= -1;
      else warBattleSort = {key: k, dir: k === 'date' || k === 'name' ? 1 : -1};
      drawWarDetail();
    };
  });
  // Click a battle row to open/close its composition detail underneath it.
  // The row's own list ('land' or 'sea') is looked up fresh here rather than
  // trusting a captured closure, since dry/sea are rebuilt every draw.
  box.querySelectorAll('tr.battlerow').forEach(tr => {
    tr.ondblclick = () => openBattle(w, (tr.dataset.bkind === 'sea' ? sea : dry)[+tr.dataset.bi]);
    tr.onclick = () => {
      const b = (tr.dataset.bkind === 'sea' ? sea : dry)[+tr.dataset.bi];
      if (expandedBattles.has(b)) expandedBattles.delete(b);
      else expandedBattles.add(b);
      drawWarDetail();
    };
  });
}

for (const view of ['infobox', 'legacy']) {
  document.getElementById('warview-' + view).onclick = () => {
    warView = view;
    drawWarDetail();
  };
}

document.getElementById('warback').onclick = () => {
  const previous = warPick;
  warPick = null;
  drawWarTable();
  const row = document.querySelector(`#wartable tr[data-war="${previous}"]`);
  if (row) { row.tabIndex = -1; row.focus({preventScroll:true}); row.scrollIntoView({block:'nearest'}); }
  else document.getElementById('warfind').focus();
};

if (WARS.length) {
  document.getElementById('warfind').oninput = () => { warPick = null; drawWarTable(); };
} else {
  const tab = document.getElementById('tab-wars');
  if (tab) tab.hidden = true;
}

// Population navigation is independent of deployment and head-to-head.
let populationCountry = '', populationAllLand = false;
let populationRegion = '';
let populationSubjects = true;
let populationBoundsDate = '', populationBounds = new Map();
const populationCountrySelect = document.getElementById('popcountry');
const populationRegionSelect = document.getElementById('popregion');
const populationRegionOf = p => String((MAP.provinceRegions || {})[p] || ('province:' + p));
const populationDefaultName = r => (MAP.stateNames || {})[r] || r.replace('province:', 'Province ').replace(/_/g,' ');
let populationRegionProvinces = null;
const populationProvincesOf = r => {
  if (!populationRegionProvinces) {
    populationRegionProvinces = new Map();
    for (const [p, reg] of Object.entries(MAP.provinceRegions || {})) {
      const list = populationRegionProvinces.get(String(reg));
      if (list) list.push(+p); else populationRegionProvinces.set(String(reg), [+p]);
    }
  }
  return populationRegionProvinces.get(r) || (r.startsWith('province:') ? [+r.slice(9)] : []);
};
/* The name a state has in this save under this country: GFM renames a state
   by who holds it, so the same region is Catalonia in one hand and another
   name in another. The most common custom name among the country's provinces
   in the region wins; with none, the mod's own name. */
const populationNameMemo = new Map();
function populationRegionName(r) {
  if (!MAP.stateNameChanges || !populationCountry) return populationDefaultName(r);
  const date = popSave.value, index = MAP.tags.indexOf(populationCountry), key = date + '|' + index + '|' + r;
  if (populationNameMemo.has(key)) return populationNameMemo.get(key);
  const own = (mapOwners[date] || {own: new Map()}).own, tally = new Map();
  for (const p of populationProvincesOf(r)) {
    if (own.get(p) !== index) continue;
    const n = mapNameAt(MAP.stateNameChanges, p, date);
    if (n) tally.set(n, (tally.get(n) || 0) + 1);
  }
  let best = '', most = 0;
  for (const [n, c] of tally) if (c > most) { best = n; most = c; }
  const out = best || populationDefaultName(r);
  populationNameMemo.set(key, out);
  return out;
}
// Province bounds and land neighbours are fixed across saves.
let populationProvinces = null;
function populationGeometry(date) {
  mapDecoded();
  if (!populationProvinces) {
    populationProvinces = new Map();
    for (let y=0;y<MAP.h;y++) for(let x=0;x<MAP.w;x++) {
      const p=mapProv[y*MAP.w+x];
      if(mapSea.has(p))continue;
      let box=populationProvinces.get(p);
      if(!box){box={x0:x,x1:x,y0:y,y1:y,area:0,neighbours:new Set()};populationProvinces.set(p,box);}
      box.x0=Math.min(box.x0,x);box.x1=Math.max(box.x1,x);box.y1=y;box.area++;
      for(const q of [x?mapProv[y*MAP.w+x-1]:p,y?mapProv[(y-1)*MAP.w+x]:p]) {
        if(q===p || mapSea.has(q))continue;
        box.neighbours.add(q);populationProvinces.get(q)?.neighbours.add(p);
      }
    }
  }
  if (populationBoundsDate === date) return;
  populationBoundsDate = date; populationBounds = new Map();
  const owners = mapOwners[date].own;
  const seen=new Set();
  for(const [p,start] of populationProvinces) {
    const owner=owners.get(p);
    if(owner===undefined || seen.has(p))continue;
    const part={x0:start.x0,x1:start.x1,y0:start.y0,y1:start.y1,area:0,provinces:new Set()};
    const todo=[p];seen.add(p);
    while(todo.length) {
      const q=todo.pop(), box=populationProvinces.get(q);
      part.provinces.add(q);part.area+=box.area;
      part.x0=Math.min(part.x0,box.x0);part.x1=Math.max(part.x1,box.x1);
      part.y0=Math.min(part.y0,box.y0);part.y1=Math.max(part.y1,box.y1);
      for(const n of box.neighbours)if(!seen.has(n) && owners.get(n)===owner){seen.add(n);todo.push(n);}
    }
    let country=populationBounds.get(owner);
    if(!country){country={...part,parts:[]};populationBounds.set(owner,country);}
    country.x0=Math.min(country.x0,part.x0);country.x1=Math.max(country.x1,part.x1);
    country.y0=Math.min(country.y0,part.y0);country.y1=Math.max(country.y1,part.y1);
    country.parts.push(part);
  }
}
/* A country's puppets, personal unions and substates at one save, as
   {subject index: kind} with kind 0 a puppet, 1 a union, 2 a substate. The
   scanner lists each relation as [overlord, subject, kind] by index into
   MAP.tags. A subject of a subject is counted for every country up the chain,
   so an empire's land is not missing the puppets of its puppets; the hop limit
   only guards a save that lists a loop. Reports made before the scanner read
   relations have no `subjects`, and then nobody has any. */
function populationSubjectsOf(date, index) {
  const out = new Map();
  const rows = (MAP.subjects || {})[date];
  if (!rows || index < 0) return out;
  const over = new Map();
  for (const [o, s, k] of rows) if (!over.has(s)) over.set(s, [o, k]);
  for (const [s, [o0, k]] of over) {
    let up = o0, hops = 0;
    for (;;) {
      if (up === index) { if (s !== index) out.set(s, k); break; }
      if (!over.has(up) || hops++ >= 8) break;
      up = over.get(up)[0];
    }
  }
  return out;
}
const POP_SUBJECT_KINDS = ['puppet', 'personal union', 'substate'];
function updatePopulationSubjects(date) {
  const button = document.getElementById('popsubjects');
  const note = document.getElementById('popsubjectnote');
  const subjects = MAP && populationCountry
    ? populationSubjectsOf(date, MAP.tags.indexOf(populationCountry)) : new Map();
  button.disabled = !MAP || !subjects.size;
  button.title = subjects.size
    ? "Show puppets, personal unions and substates in a lighter shade of this country's colour"
    : 'This country has no puppets, unions or substates at this save';
  button.setAttribute('aria-pressed', populationSubjects && subjects.size > 0);
  if (!subjects.size || !populationSubjects) { note.textContent = ''; return; }
  const names = [...subjects.keys()].map(i => nameOf(MAP.tags[i])).sort((a, b) => a.localeCompare(b));
  note.textContent = ' Lighter land belongs to its ' + names.length
    + (names.length === 1 ? ' subject: ' : ' subjects: ')
    + names.slice(0, 12).join(', ') + (names.length > 12 ? ' and ' + (names.length - 12) + ' more' : '') + '.';
}
function populationHome(box, tag, date, extra=[]) {
  const capital=Number(MAP.capitals?.[date]?.[tag]);
  const part=box.parts.find(p=>p.provinces.has(capital)) || box.parts.reduce((a,b)=>a.area>b.area?a:b);
  const capitalBox=part.provinces.has(capital)?populationProvinces.get(capital):null;
  // Include nearby islands across narrow seas, but keep overseas colonies out.
  // `extra` is the land of its puppets: the ones next door belong in the frame
  // too, or the view cuts them off at the edge.
  const near=[...box.parts,...extra].filter(p=>Math.hypot(Math.max(0,part.x0-p.x1,p.x0-part.x1),Math.max(0,part.y0-p.y1,p.y0-part.y1))<MAP.w*.055);
  const home={x0:Math.min(...near.map(p=>p.x0)),x1:Math.max(...near.map(p=>p.x1)),
    y0:Math.min(...near.map(p=>p.y0)),y1:Math.max(...near.map(p=>p.y1))};
  return {part:home, cx:capitalBox?(capitalBox.x0+capitalBox.x1)/2:(part.x0+part.x1)/2,
    cy:capitalBox?(capitalBox.y0+capitalBox.y1)/2:(part.y0+part.y1)/2};
}
let populationMaxProvince = -1;
function populationProvinceTop() {
  if (populationMaxProvince < 0) {
    let m = 0;
    for (let i = 0; i < mapProv.length; i++) if (mapProv[i] > m) m = mapProv[i];
    populationMaxProvince = m;
  }
  return populationMaxProvince;
}
let popInsetHits=[];
let popLayer='', popShowValues=true, popScaleCountry=true, popZoom=1, popPanX=0, popPanY=0, popAuto=null, popPainted=null, popRepaintTimer=0, popDragMoved=false;
function populationViewFrame(z,px,py){
  const a=popAuto, width=a.width/z, height=width*a.aspect;
  return {x0:a.cx+px-width/2,y0:a.cy+py-height/2,width,height};
}
function popResetView(){popZoom=1;popPanX=0;popPanY=0;}
/* Move the view and show it at once by stretching what is already painted;
   the real repaint follows when the hand stops (or at once, `now`). */
function popSetView(z,px,py,now){
  const canvas=document.getElementById('popcountrymap');
  if(!popAuto||!populationCountry||!popPainted)return;
  const a=popAuto, maxZ=a.width/48;
  z=Math.max(.5,Math.min(maxZ,z));
  let cx=Math.max(0,Math.min(MAP.w,a.cx+px)), cy=Math.max(0,Math.min(MAP.h,a.cy+py));
  popZoom=z;popPanX=cx-a.cx;popPanY=cy-a.cy;
  const F=populationViewFrame(popZoom,popPanX,popPanY), P=popPainted;
  const box=document.getElementById('popmapbox'), W=box.clientWidth, H=canvas.clientHeight;
  const k=P.width/F.width;
  canvas.style.transform=`translate(${(P.x0-F.x0)/F.width*W}px,${(P.y0-F.y0)/F.height*H}px) scale(${k})`;
  clearTimeout(popRepaintTimer);
  popRepaintTimer=setTimeout(()=>{if(populationCountry)drawPopulationAtlas(canvas,populationCountry);},now?0:140);
}
function popZoomAt(fx,fy,factor){
  const F=populationViewFrame(popZoom,popPanX,popPanY), a=popAuto;
  if(!a)return;
  const mx=F.x0+fx*F.width, my=F.y0+fy*F.height, z=Math.max(.5,Math.min(a.width/48,popZoom*factor));
  const width=a.width/z, height=width*a.aspect;
  popSetView(z,(mx-fx*width+width/2)-a.cx,(my-fy*height+height/2)-a.cy,false);
}
function populationFillLayers(){
  const sel=document.getElementById('poplayer');
  if(sel.dataset.ready)return;
  const has=Object.keys(MAP.provinceLayers||{}).length>0, hasX=Object.keys(MAP.provinceExtra||{}).length>0, hasO=Object.keys(MAP.provinceOutput||{}).length>0,
    hasI=MAP.ideologyCount>0&&Object.keys(MAP.provinceIdeology||{}).length>0;
  for(const l of MAP_LAYERS){
    if(l.level!=='province'||(l.extra&&!hasX)||(l.output&&!hasO)||(l.ideology&&!hasI))continue;
    if(has)sel.add(new Option(l.label,l.key));
  }
  sel.disabled=!has;sel.dataset.ready='1';
}
/* What the colours mean on the country map: for a category, the shares of this
   country's people; for a number, the scale the whole world is drawn on. */
const POP_HIGHLIGHT=[224,191,103];
/* The country map is the world map's own picture, drawn from the same tiles:
   the frame is shown by pointing the world renderer at it for the length of
   one paint, with the colours this view wants (the layer, the puppets lighter,
   the chosen state lit), and then letting go of it. */
function populationPaintWorld(ctx,table,date,view,cssW,cssH,dpr,identity){
  const keep={ox:mapOX,oy:mapOY,borders:mapShowProvinceBorders};
  ctx.setTransform(dpr,0,0,dpr,0,0);
  ctx.fillStyle=`rgb(${MAP_WATER.join(',')})`;ctx.fillRect(0,0,cssW,cssH);
  mapPaletteOverride=table;mapIdentityOverride=identity||null;mapTileDate=null;
  mapOX=view.x0;mapOY=view.y0;mapShowProvinceBorders=false;
  mapSmooth.force=true;
  try{mapPaintTiles(ctx,null,date,cssW/view.width,cssW,cssH,dpr);}
  finally{
    mapSmooth.force=false;
    mapPaletteOverride=null;mapIdentityOverride=null;mapTileDate=null;
    mapOX=keep.ox;mapOY=keep.oy;mapShowProvinceBorders=keep.borders;
  }
  ctx.setTransform(1,0,0,1,0,0);
}
/* One figure per state of the country for the layer on the map: what its
   provinces add up to, averaged where a sum would mean nothing. */
function populationStateFigures(date,index,key,byOwner){
  const d=mapProvinceData(date),def=MAP_LAYERS.find(l=>l.key===key);
  if(!d||!def)return null;
  const ex=mapProvinceExtra(date),owners=mapOwners[date].own,agg=new Map();
  for(let i=0;i<d.n;i++){
    const pid=d.pid[i];
    if(!byOwner&&owners.get(pid)!==index)continue;
    if(byOwner&&owners.get(pid)===undefined)continue;
    const r=byOwner?owners.get(pid):populationRegionOf(pid);
    let a=agg.get(r);
    if(!a){a={sum:0,wsum:0,w:0,max:0,n:0,words:new Map(),states:new Map()};agg.set(r,a);}
    a.w+=d.size[i];a.n++;
    if(def.kind==='cat'){
      const arr=mapCatArrays(d,def.field),w=arr.w[i];
      a.words.set(w,(a.words.get(w)||0)+d.size[i]);a.share=arr.s[i];
    }else{
      const v=mapProvValue(key,d,i,ex);
      a.sum+=v;a.wsum+=v*d.size[i];a.max=Math.max(a.max,v);
      if(byOwner)a.states.set(populationRegionOf(pid),v);
    }
  }
  const out=new Map(),fmt=v=>mapLayerFormat({def,fraction:true},v);
  for(const [r,a] of agg){
    let text;
    if(def.kind==='cat'){
      const top=[...a.words.entries()].sort((x,y)=>y[1]-x[1])[0];
      text=top?(top[0]?mapWordName(top[0],def.field)+(def.field==='ideology'?' '+Math.round((a.share||0)*100)+'%':''):'Unknown'):null;
    }else if(key==='p:literacy')text=a.w>0?fmt(a.wsum/a.w):null;
    else if(key==='p:railroad')text=fmt(a.n?a.sum/a.n:0);
    else if(key==='p:pop'||key==='p:fort')text=fmt(a.sum);
    else if(byOwner){                          // a country's: its states' own figures added (output, factories) or averaged (per person)
      const st=[...a.states.values()];
      text=key==='p:gdppc'?fmt(a.w>0?a.wsum/a.w:0):fmt(st.reduce((x,y)=>x+y,0));
    }
    else text=fmt(a.max);                     // a state's own figure, the same in each province
    if(text!==null)out.set(r,text);
  }
  return out;
}
function populationLegend(date,index,owners){
  const box=document.getElementById('popmaplegend');
  const off=()=>{box.hidden=true;box.replaceChildren();};
  if(!popLayer||index<0)return off();
  const P=mapProvLayerInfo(date,popLayer,0,popScaleCountry?index:undefined);
  if(!P)return off();
  box.hidden=false;box.classList.toggle('cat',false);
  if(P.cat){
    const d=P.data,cats=mapCategoryColours(P.def.field),by=new Map();let total=0;
    if(P.def.field==='ideology'){
      // the country's people by ideology, not just by which one leads each state
      const flat=(MAP.provinceIdeology||{})[date],n=MAP.ideologyCount||0;
      for(let i=0;flat&&i+n<flat.length;i+=n+1){
        const pid=flat[i];if(owners.get(pid)!==index)continue;
        const j=d.at.get(pid),w=j===undefined?0:d.size[j];
        for(let k=0;k<n;k++){const v=flat[i+1+k]/1000*w;if(v>0)by.set(k+1,(by.get(k+1)||0)+v);}
        total+=w;
      }
    }else for(let i=0;i<d.n;i++){
      if(owners.get(d.pid[i])!==index)continue;
      const w=mapCatArrays(d,P.def.field).w[i];
      by.set(w,(by.get(w)||0)+d.size[i]);total+=d.size[i];
    }
    const rows=[...by.entries()].sort((a,b)=>b[1]-a[1]);
    const swatch=rgb=>`<i style="display:inline-block;width:10px;height:10px;margin-right:6px;vertical-align:-1px;background:rgb(${rgb.join(',')});border:1px solid rgba(0,0,0,.45)"></i>`;
    box.innerHTML=`<div class="lg-name">${P.def.label}</div>`
      +rows.slice(0,8).map(([w,n])=>`<div class="lg-row">${swatch(cats.colour.get(w)||MAP_CATEGORY_OTHER)}${w?mapWordName(w,P.def.field):'Unknown'} <span class="rk">${total?Math.round(100*n/total):0}%</span></div>`).join('')
      +`<div class="lg-note">${P.def.field==='ideology'?'share of this country\u2019s people · states coloured by their largest':'share of people in the provinces shown'}${rows.length>8?' · '+(rows.length-8)+' more':''}</div>`;
    return;
  }
  const R=mapRampStops();
  const stops=R.map((c,i)=>`rgb(${c.join(',')}) ${Math.round(i/(R.length-1)*100)}%`).join(',');
  const fmt=v=>P.def.kind==='pct'?(v*100).toFixed(0)+'%':mapLayerFormat({def:P.def},v);
  box.innerHTML=`<div class="lg-name">${P.def.label}</div>`
    +`<div class="lg-bar" style="background:linear-gradient(90deg,${stops})"></div>`
    +`<div class="lg-ends"><span>${P.lo>P.min?'≤ ':''}${fmt(P.lo)}</span><span>${fmt(P.hi)}</span></div>`
    +`<div class="lg-note">${P.log?'log scale · ':''}${P.scoped?'scaled to this country\u2019s provinces':'same scale as the world map'}</div>`;
}
function drawPopulationAtlas(canvas, tag) {
  if (!MAP) return;
  const date=popSave.value; populationGeometry(date);
  const owners=mapOwners[date].own, index=MAP.tags.indexOf(tag);
  const subj=tag&&populationSubjects?populationSubjectsOf(date,index):new Map();
  let box=populationBounds.get(index);
  // With every possession in view, the frame takes in the subjects' land too.
  if(box&&populationAllLand&&subj.size){
    box={...box};
    for(const s of subj.keys()){const sb=populationBounds.get(s);if(sb){box.x0=Math.min(box.x0,sb.x0);box.x1=Math.max(box.x1,sb.x1);box.y0=Math.min(box.y0,sb.y0);box.y1=Math.max(box.y1,sb.y1);}}
  }
  let x0=0,y0=0,width=MAP.w,height=MAP.h;
  if (box) {
    let a=box.x0,b=box.x1,c=box.y0,d=box.y1;
    let home=null;
    if(!populationAllLand && !populationRegion){
      home=populationHome(box,tag,date,[...subj.keys()].flatMap(s=>populationBounds.get(s)?.parts||[]));
      ({x0:a,x1:b,y0:c,y1:d}=home.part);
    }
    // Selecting a state also brings distant possessions into view.
    if(populationRegion){
      let found=false;a=MAP.w;b=0;c=MAP.h;d=0;
      for(let y=0;y<MAP.h;y++) for(let x=0;x<MAP.w;x++){
        const p=mapProv[y*MAP.w+x];
        if(owners.get(p)===index && populationRegionOf(p)===populationRegion){found=true;a=Math.min(a,x);b=Math.max(b,x);c=Math.min(c,y);d=Math.max(d,y);}
      }
      if(!found){a=box.x0;b=box.x1;c=box.y0;d=box.y1;}
    }
    let cx=(a+b)/2,cy=(c+d)/2;
    width=Math.max((b-a+1)*1.16,(d-c+1)*2.32,MAP.w*.055);
    if(home && width>MAP.w*.35){width=MAP.w*.35;cx=home.cx;cy=home.cy;}
    // Keep the required span even at world edges; ocean margins letterbox it.
    height=width/2;x0=cx-width/2;y0=cy-height/2;
  }
  // The fitted frame is what zoom and pan are measured from.
  popAuto={cx:x0+width/2,cy:y0+height/2,width,aspect:height/width};
  if(tag){({x0,y0,width,height}=populationViewFrame(popZoom,popPanX,popPanY));}
  popPainted={x0,y0,width,height};
  const cssW=canvas.clientWidth||960, dpr=Math.min(window.devicePixelRatio||1,2);
  const cssH=cssW*height/width;
  canvas.width=Math.round(cssW*dpr);canvas.height=Math.round(cssH*dpr);
  const ctx=canvas.getContext('2d');
  const get=(x,y)=>x<0||y<0||x>=MAP.w||y>=MAP.h?-1:mapProv[Math.floor(y)*MAP.w+Math.floor(x)];
  const sea=p=>p===-1||mapSea.has(p);
  const table=Int32Array.from(mapPalette(date,true));
  const mix=(c,rgb,a)=>{const r=(c>>16)&255,g=(c>>8)&255,b=c&255;
    return (Math.round(r+(rgb[0]-r)*a)<<16)|(Math.round(g+(rgb[1]-g)*a)<<8)|Math.round(b+(rgb[2]-b)*a);};
  if(tag){
    const hex=mapColourOf(tag,date), base=hex?mapLandColour(hex):null;
    let P=null;
    if(popLayer&&mapProvinceData(date)) P=mapProvLayerInfo(date,popLayer,0,popScaleCountry?index:undefined);
    for(const [p,o] of owners){
      if(p<0||p>=table.length||mapSea.has(p))continue;
      if(o===index){
        if(P){const c=P.colour.get(p);table[p]=c===undefined?MAP_NO_DATA:c;}
        if(populationRegion&&populationRegionOf(p)===populationRegion)table[p]=mix(table[p],POP_HIGHLIGHT,.42);
      }else if(subj.has(o)&&base!==null&&!P){
        // a subject's land is the overlord's own colour, lightened
        table[p]=mix(base,[255,255,255],.45);
      }else if(popGrayOthers){
        // everything that is not this country (or its puppets) in one plain grey
        table[p]=(116<<16)|(122<<8)|130;
      }else if(P){
        table[p]=mix(table[p],[64,62,58],.6);
      }
    }
    populationLegend(date,index,owners);
  }
  // Borders only between nations, and between the states of the chosen country:
  // its states are given identities of their own so the renderer draws them apart.
  const stateIds=new Map();
  const identity=tag&&popShowBorders?(ids=>{
    for(const [p,o] of owners){
      if(o!==index||p<0||p>=ids.length||mapSea.has(p))continue;
      const r=String(populationRegionOf(p)??p);
      if(!stateIds.has(r))stateIds.set(r,stateIds.size);
      ids[p]=100000+stateIds.get(r);
    }
  }):null;
  populationPaintWorld(ctx,table,date,{x0,y0,width,height},cssW,cssH,dpr,identity);
  popCityHits=[];popInsetHits=[];
  if(tag){
    /* Names for the neighbours and the subjects, laid out over what the frame
       shows, so a country cut off by the edge is named on the part that is
       there. The country itself is already in the heading. */
    const o={x0,y0,s:canvas.width/width,k:canvas.width/cssW,W:canvas.width,H:canvas.height};
    if(mapShowNames||popShowCountryName){
      const win={x0,y0,x1:x0+width,y1:y0+height};
      // Names is for the neighbours; the country's own name is a switch of its own.
      const skip=new Set(MAP.tags.map((_,i)=>i).filter(i=>(i===index)?!popShowCountryName:!mapShowNames));
      mapDrawNameSet(ctx,mapNameLayout(ctx,date,win),{...o,skip,maxFs:popShowCountryName&&!mapShowNames?34:22});
    }
    if(popShowCities)populationDrawCities(ctx,date,index,owners,o,{x0,y0,width,height});
    const figs=popShowValues&&popLayer?populationStateFigures(date,index,popLayer):null;
    if(popShowStates||figs){
      mapDrawNameSet(ctx,populationStateLabels(ctx,owners,index,date),
        {...o,maxFs:20,showNames:popShowStates,valueText:figs?r=>figs.get(r)||null:null});
    }
    // Far-off land goes in small windows, but not when everything is already in the frame by choice,
    // or when one state has been picked to look at.
    if(popInsets&&!populationAllLand&&!populationRegion)
      popInsetHits=populationInsets(ctx,table,date,index,subj,owners,{x0,y0,width,height},o,cssW,cssH,dpr,identity);
  }else populationLegend(date,-1,owners);
  canvas.style.transform='';canvas.classList.remove('dragging');
  const hit=e=>{
    const r=canvas.getBoundingClientRect(),fx=(e.clientX-r.left)/r.width,fy=(e.clientY-r.top)/r.height;
    for(const q of popInsetHits)if(fx>=q.fx0&&fx<=q.fx1&&fy>=q.fy0&&fy<=q.fy1)
      return get(q.v.x0+(fx-q.fx0)/(q.fx1-q.fx0)*q.v.width,q.v.y0+(fy-q.fy0)/(q.fy1-q.fy0)*q.v.height);
    return get(x0+fx*width,y0+fy*height);
  };
  canvas.onclick=e=>{
    if(popDragMoved){popDragMoved=false;return;}
    const p=hit(e),t=MAP.tags[owners.get(p)];if(!t||sea(p))return;
    if(!tag)openPopulationCountry(t);
    else if(t===tag){populationAllLand=false;populationRegion=populationRegionOf(p);populationRegionSelect.value=populationRegion;popResetView();refreshPopulation();}
  };
  canvas.onmousemove=e=>{
    const cr=canvas.getBoundingClientRect(),city=popCityHits.find(c=>Math.hypot((e.clientX-cr.left)-c.fx*cr.width,(e.clientY-cr.top)-c.fy*cr.height)<7);
    if(city){canvas.title=city.text;return;}
    const p=hit(e),o=owners.get(p),t=MAP.tags[o];
    canvas.title=t?(tag?populationRegionName(populationRegionOf(p))+' · ':'')+nameOf(t)
      +(subj.has(o)?' · '+POP_SUBJECT_KINDS[subj.get(o)]+' of '+nameOf(tag):'')
      +(tag&&popLayer&&!sea(p)?' · '+mapProvinceFigure(date,p,popLayer).replace(/<\/span>\s*<b>/g,': ').replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim():''):'Sea / unowned land';
  };
}
/* ---------- the country as a picture to keep ---------- */
/* A styled picture of the country map on screen: the same view, the same shading and names, on a poster with a
   title, a coast of shallows, a halo round the country itself and a compass. Drawn again from the raster at about
   three times the size, so the edges stay clean; nothing here is a screenshot. */
const POP_MONTHS=['January','February','March','April','May','June','July','August','September','October','November','December'];
async function populationExportMap(btn){
  if(!MAP||!populationCountry)return;
  const label=btn.textContent;
  btn.disabled=true;btn.textContent='Drawing…';
  try{
    await new Promise(r=>setTimeout(r,40));
    let cv;try{cv=await atlasExportEncoded();}catch(e){console.warn('atlas export, falling back',e);cv=await populationExportDraw();}
    await new Promise(res=>cv.toBlob(b=>{
      const a=document.createElement('a');
      a.href=URL.createObjectURL(b);
      a.download=(nameOf(populationCountry)+' '+popSave.value).replace(/[^\w.-]+/g,'-').replace(/-+/g,'-')+'-map.png';
      document.body.append(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(a.href),5000);res();
    },'image/png'));
  }catch(e){
    console.error(e);
    btn.title='The map could not be drawn: '+e.message;
  }finally{btn.disabled=false;btn.textContent=label;}
}
async function populationExportDraw(){
  const tag=populationCountry,date=popSave.value;
  populationGeometry(date);
  const owners=mapOwners[date].own,index=MAP.tags.indexOf(tag);
  const subj=populationSubjects?populationSubjectsOf(date,index):new Map();
  const frame={x0:popPainted.x0,y0:popPainted.y0,width:popPainted.width,height:popPainted.height};
  const cssW=1000,cssH=cssW*frame.height/frame.width,dpr=3.2;
  const W=Math.round(cssW*dpr),H=Math.round(cssH*dpr);
  const mix=(c,rgb,a)=>{const r=(c>>16)&255,g=(c>>8)&255,b=c&255;
    return (Math.round(r+(rgb[0]-r)*a)<<16)|(Math.round(g+(rgb[1]-g)*a)<<8)|Math.round(b+(rgb[2]-b)*a);};
  const canvasOf=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c;};
  const paint=(tbl,ident)=>{const c=canvasOf(W,H);populationPaintWorld(c.getContext('2d'),tbl,date,frame,cssW,cssH,dpr,ident);return c;};
  const table=Int32Array.from(mapPalette(date,true));
  const top=Math.max(table.length-1,mapProvinceStats().top);
  const hex=mapColourOf(tag,date),base=hex?mapLandColour(hex):((150<<16)|(140<<8)|120);

  // 1. the land: the country in its colour with each state a shade apart, its puppets lighter, the rest quiet
  const shade=r=>{
    let h=0;for(const ch of String(r))h=(h*31+ch.charCodeAt(0))|0;
    const f=((h>>>0)%1000)/1000;
    return f<.5?mix(base,[0,0,0],.02+(.5-f)*.22):mix(base,[255,255,255],.02+(f-.5)*.28);
  };
  let P=null;
  if(popLayer&&mapProvinceData(date))P=mapProvLayerInfo(date,popLayer,0,popScaleCountry?index:undefined);
  const QUIET=popGrayOthers?[122,118,110]:[150,144,134];
  for(const [p,o] of owners){
    if(p<0||p>=table.length||mapSea.has(p))continue;
    if(o===index){
      if(P){const c=P.colour.get(p);table[p]=c===undefined?MAP_NO_DATA:c;}
      else table[p]=base;
      if(populationRegion&&populationRegionOf(p)===populationRegion)table[p]=mix(table[p],POP_HIGHLIGHT,.42);
    }else if(subj.has(o)&&!P)table[p]=mix(base,[255,255,255],.5);
    else table[p]=popGrayOthers?mix(0,QUIET,1):mix(table[p],QUIET,.62);
  }
  const stateIds=new Map();
  const identity=popShowBorders?(ids=>{
    for(const [p,o] of owners){
      if(o!==index||p<0||p>=ids.length||mapSea.has(p))continue;
      const r=String(populationRegionOf(p)??p);
      if(!stateIds.has(r))stateIds.set(r,stateIds.size);
      ids[p]=100000+stateIds.get(r);
    }
  }):null;
  const land=paint(table,identity);

  // 2. masks of what is land and what is ours: white on black painted by the same renderer, turned into coverage
  const maskPass=(pred,tint)=>{
    const t=new Int32Array(top+1);
    for(let p=0;p<=top;p++)t[p]=pred(p)?0xFFFFFF:0;
    const ids=a=>{for(let p=0;p<a.length;p++)a[p]=pred(p)?1:0;};
    const keep=MAP_EDGE.slice();MAP_EDGE[0]=MAP_EDGE[1]=MAP_EDGE[2]=255;
    let c;try{c=paint(t,ids);}finally{MAP_EDGE[0]=keep[0];MAP_EDGE[1]=keep[1];MAP_EDGE[2]=keep[2];}
    const g=c.getContext('2d'),im=g.getImageData(0,0,W,H),d=im.data;
    for(let i=0;i<d.length;i+=4){const a=Math.min(255,d[i]*2.2);d[i]=tint[0];d[i+1]=tint[1];d[i+2]=tint[2];d[i+3]=a;}
    g.putImageData(im,0,0);
    return c;
  };
  const isLand=p=>p>0&&!mapSea.has(p);
  const isOurs=p=>{const o=owners.get(p);return isLand(p)&&o!==undefined&&(o===index||subj.has(o));};
  const landMask=maskPass(isLand,[76,128,158]);
  const ourMask=maskPass(isOurs,[231,196,100]);

  // 3. compose: water, engraved lines, shallows, the halo, the land, a vignette
  const map=canvasOf(W,H),g=map.getContext('2d');
  const wg=g.createRadialGradient(W*.5,H*.45,H*.08,W*.5,H*.5,Math.hypot(W,H)*.55);
  wg.addColorStop(0,'#1f4565');wg.addColorStop(1,'#0b1a2a');
  g.fillStyle=wg;g.fillRect(0,0,W,H);
  g.fillStyle='rgba(185,220,245,.04)';
  for(let y=0;y<H;y+=11)g.fillRect(0,y,W,2);
  const soft=(src,div,alpha)=>{
    const sm=canvasOf(Math.ceil(W/div),Math.ceil(H/div)),sg=sm.getContext('2d');
    sg.imageSmoothingQuality='high';sg.drawImage(src,0,0,sm.width,sm.height);
    g.imageSmoothingEnabled=true;g.imageSmoothingQuality='high';
    g.globalAlpha=alpha;g.drawImage(sm,0,0,W,H);g.globalAlpha=1;
  };
  soft(landMask,5,.5);soft(landMask,13,.42);soft(landMask,32,.3);
  soft(ourMask,9,.42);soft(ourMask,26,.32);
  const lg=land.getContext('2d');
  lg.globalCompositeOperation='destination-in';lg.drawImage(landMask,0,0);lg.globalCompositeOperation='source-over';
  g.drawImage(land,0,0);
  const vg=g.createRadialGradient(W*.5,H*.5,Math.min(W,H)*.35,W*.5,H*.5,Math.hypot(W,H)*.58);
  vg.addColorStop(0,'rgba(0,0,0,0)');vg.addColorStop(1,'rgba(0,0,0,.42)');
  g.fillStyle=vg;g.fillRect(0,0,W,H);

  // 4. what the on-screen map says: names, cities, state names, figures, insets
  const o={x0:frame.x0,y0:frame.y0,s:W/frame.width,k:W/cssW,W,H};
  if(mapShowNames||popShowCountryName){
    const win={x0:frame.x0,y0:frame.y0,x1:frame.x0+frame.width,y1:frame.y0+frame.height};
    const skip=new Set(MAP.tags.map((_,i)=>i).filter(i=>(i===index)?!popShowCountryName:!mapShowNames));
    mapDrawNameSet(g,mapNameLayout(g,date,win),{...o,skip,maxFs:popShowCountryName&&!mapShowNames?34:22});
  }
  if(popShowCities)populationDrawCities(g,date,index,owners,o,frame);
  const figs=popShowValues&&popLayer?populationStateFigures(date,index,popLayer):null;
  if(popShowStates||figs)mapDrawNameSet(g,populationStateLabels(g,owners,index,date),
    {...o,maxFs:20,showNames:popShowStates,valueText:figs?r=>figs.get(r)||null:null});
  if(popInsets&&!populationAllLand&&!populationRegion){
    try{populationInsets(g,table,date,index,subj,owners,frame,o,cssW,cssH,dpr,identity);}catch(e){console.warn('insets',e);}
  }
  // the key of a statistic, as the page shows it
  const lgBox=document.getElementById('popmaplegend');
  if(popLayer&&lgBox&&!lgBox.hidden&&lgBox.firstElementChild)populationExportKey(g,lgBox,W,H);
  // a compass
  {
    const cx=W-150,cy=150,r=74;
    g.save();g.translate(cx,cy);g.globalAlpha=.9;
    g.strokeStyle='rgba(231,196,100,.9)';g.fillStyle='rgba(231,196,100,.9)';g.lineWidth=3;
    g.beginPath();g.arc(0,0,r,0,Math.PI*2);g.stroke();
    g.beginPath();g.arc(0,0,r*.55,0,Math.PI*2);g.lineWidth=1.5;g.stroke();
    for(let a=0;a<4;a++){
      g.save();g.rotate(a*Math.PI/2);
      g.beginPath();g.moveTo(0,-r*1.18);g.lineTo(r*.2,-r*.2);g.lineTo(0,0);g.lineTo(-r*.2,-r*.2);g.closePath();
      g.globalAlpha=a===0?.95:.5;g.fill();g.restore();
    }
    g.globalAlpha=1;g.font=`700 ${r*.62}px 'Playfair Display',Georgia,serif`;g.textAlign='center';g.textBaseline='middle';
    g.fillStyle='#0b1a2a';g.strokeStyle='#0b1a2a';g.lineWidth=7;g.strokeText('N',0,-r*1.62);
    g.fillStyle='#E7C464';g.fillText('N',0,-r*1.62);
    g.restore();
  }

  // 5. the poster round it
  const pad=100,head=250,foot=120;
  const out=canvasOf(W+pad*2,pad/2+head+H+foot),f=out.getContext('2d');
  f.fillStyle='#2A0F17';f.fillRect(0,0,out.width,out.height);
  const bg=f.createLinearGradient(0,0,0,out.height);bg.addColorStop(0,'rgba(255,255,255,.05)');bg.addColorStop(1,'rgba(0,0,0,.18)');
  f.fillStyle=bg;f.fillRect(0,0,out.width,out.height);
  const my=pad/2+head;
  f.strokeStyle='rgba(231,196,100,.55)';f.lineWidth=3;f.strokeRect(pad/2,pad/4,out.width-pad,out.height-pad/2);
  f.drawImage(map,pad,my);
  f.strokeStyle='#E7C464';f.lineWidth=5;f.strokeRect(pad-2.5,my-2.5,W+5,H+5);
  f.strokeStyle='rgba(231,196,100,.5)';f.lineWidth=2;f.strokeRect(pad-14,my-14,W+28,H+28);
  let tx=pad+8;
  const src=typeof flagSrc==='function'?flagSrc(tag):null;
  if(src){
    const im=await new Promise(res=>{const i=new Image();i.onload=()=>res(i);i.onerror=()=>res(null);i.src=src;setTimeout(()=>res(null),2500);});
    if(im){f.drawImage(im,pad+8,pad/2+55,210,140);f.strokeStyle='rgba(231,196,100,.8)';f.lineWidth=3;f.strokeRect(pad+8,pad/2+55,210,140);tx=pad+260;}
  }
  try{await document.fonts.ready;}catch(e){}
  f.textBaseline='alphabetic';f.textAlign='left';
  const d=date.split('.').map(Number),when=`${d[2]||1} ${POP_MONTHS[(d[1]||1)-1]} ${d[0]}`;
  const er=econData(date).byTag.get(tag);
  const bits=[when];
  if(er&&er.pop)bits.push((er.pop*ECON_PEOPLE).toLocaleString('en-US')+' people');
  if(populationRegion)bits.push(populationRegionName(populationRegion));
  if(P)bits.push('coloured by '+P.def.label.toLowerCase());
  let size=110;const title=nameOf(tag);
  f.font=`700 ${size}px 'Playfair Display',Georgia,serif`;
  while(f.measureText(title).width>out.width-tx-pad&&size>50){size-=4;f.font=`700 ${size}px 'Playfair Display',Georgia,serif`;}
  f.fillStyle='#E7C464';f.fillText(title,tx,pad/2+135);
  f.font=`500 42px 'IBM Plex Sans',system-ui,sans-serif`;f.fillStyle='#C9AC80';
  f.fillText(bits.join('  ·  '),tx,pad/2+205);
  f.font=`500 30px 'IBM Plex Sans',system-ui,sans-serif`;f.fillStyle='rgba(201,172,128,.75)';
  f.fillText('Victoria II campaign returns · drawn from the save files',pad,out.height-pad/2-22);
  f.textAlign='right';f.fillText('Borders and names as they stand in the save',out.width-pad,out.height-pad/2-22);
  return out;
}
/* The page's key (a gradient with its ends, or a list of swatches) drawn small in the corner of the picture. */
function populationExportKey(g,box,W,H){
  const rows=[...box.querySelectorAll('.lg-row')],name=box.querySelector('.lg-name'),bar=box.querySelector('.lg-bar'),ends=box.querySelectorAll('.lg-ends span'),note=box.querySelector('.lg-note');
  const u=W/1000,pw=250*u,rh=22*u;
  const lines=1+(bar?3:0)+rows.length+(note?1:0);
  const ph=(32*u+lines*rh)|0,x=W-pw-24*u,y=H-ph-24*u;
  g.save();
  g.fillStyle='rgba(30,15,23,.93)';g.strokeStyle='rgba(231,196,100,.7)';g.lineWidth=2*u;
  g.fillRect(x,y,pw,ph);g.strokeRect(x,y,pw,ph);
  g.textBaseline='middle';g.textAlign='left';
  let cy=y+16*u+rh/2;
  g.font=`600 ${13*u}px 'IBM Plex Sans',system-ui,sans-serif`;g.fillStyle='#E7C464';
  if(name)g.fillText(name.textContent,x+14*u,cy);cy+=rh;
  if(bar){
    const gr=g.createLinearGradient(x+14*u,0,x+pw-14*u,0),m=/linear-gradient\([^,]+,(.*)\)/.exec(bar.getAttribute('style')||'');
    const stops=m?m[1].match(/rgb\([^)]+\)\s*\d+%/g)||[]:[];
    stops.forEach(s=>{const mm=/(rgb\([^)]+\))\s*(\d+)%/.exec(s);gr.addColorStop(+mm[2]/100,mm[1]);});
    g.fillStyle=gr;g.fillRect(x+14*u,cy-6*u,pw-28*u,12*u);cy+=rh*.9;
    g.font=`${12*u}px 'IBM Plex Mono',monospace`;g.fillStyle='#E9DDC6';
    if(ends[0]){g.textAlign='left';g.fillText(ends[0].textContent,x+14*u,cy);}
    if(ends[1]){g.textAlign='right';g.fillText(ends[1].textContent,x+pw-14*u,cy);}
    g.textAlign='left';cy+=rh*1.1;
  }
  g.font=`${12.5*u}px 'IBM Plex Sans',system-ui,sans-serif`;
  for(const r of rows){
    const sw=r.querySelector('i');
    if(sw){g.fillStyle=sw.style.background||'#888';g.fillRect(x+14*u,cy-6*u,12*u,12*u);}
    g.fillStyle='#E9DDC6';g.fillText(r.textContent.replace(/\s+/g,' ').trim(),x+34*u,cy);cy+=rh;
  }
  if(note){g.font=`${11*u}px 'IBM Plex Sans',system-ui,sans-serif`;g.fillStyle='rgba(201,172,128,.8)';g.fillText(note.textContent,x+14*u,cy);}
  g.restore();
}
/* The largest cities in view: the most populous provinces of the country (or of the chosen state), a dozen
   at most, as an atlas marks them -- a black dot where the province's city is drawn in the game, with its
   name beside it. Where the mod's positions file has no city for a province, the middle of the province is
   used, so a big province is never left out for want of a position. Provinces of the country outside the
   frame do not count, so a zoomed view shows the biggest cities of what it shows. */
let popCityHits=[];
function populationDrawCities(ctx,date,index,owners,o,frame){
  const cities=MAP.cities||{},d=mapProvinceData(date);
  if(!d)return;
  const ps=mapProvinceStats(),list=[];
  for(let i=0;i<d.n;i++){
    const pid=d.pid[i];
    if(owners.get(pid)!==index||d.size[i]<=0)continue;
    if(populationRegion&&populationRegionOf(pid)!==populationRegion)continue;
    const c=cities[pid]||(pid>=0&&pid<=ps.top&&ps.area[pid]?[ps.sx[pid]/ps.area[pid],ps.sy[pid]/ps.area[pid]]:null);
    if(!c)continue;
    const sx=(c[0]-o.x0)*o.s,sy=(c[1]-o.y0)*o.s;
    if(sx<0||sy<0||sx>o.W||sy>o.H)continue;
    list.push({pid,pop:d.size[i],sx,sy});
  }
  list.sort((a,b)=>b.pop-a.pop);
  const want=populationRegion?8:12;
  const k=o.k,family=mapNameFont(),fs=11.5*k,placed=[];
  let drawn=0;
  ctx.save();ctx.textBaseline='middle';ctx.lineJoin='round';ctx.font=`600 ${fs}px ${family}`;
  for(const c of list.slice(0,120)){
    if(drawn>=want)break;
    const {sx,sy}=c,name=mapProvinceName(c.pid,date),r=3.8*k,w=ctx.measureText(name).width;
    // the name goes to the right of its dot, or to the left when it would run off the frame
    const left=sx+r+4*k+w>o.W,tx=left?sx-r-4*k-w:sx+r+4*k;
    const box={x0:Math.min(sx-r,tx),x1:Math.max(sx+r,tx+w),y0:sy-fs*.6,y1:sy+fs*.6};
    if(placed.some(q=>box.x0<q.x1+3*k&&box.x1>q.x0-3*k&&box.y0<q.y1&&box.y1>q.y0))continue;
    placed.push(box);drawn++;
    ctx.beginPath();ctx.arc(sx,sy,r,0,Math.PI*2);
    ctx.fillStyle='#000';ctx.fill();ctx.lineWidth=1*k;ctx.strokeStyle='rgba(255,255,255,.9)';ctx.stroke();
    ctx.textAlign='left';ctx.lineWidth=3*k;ctx.strokeStyle='rgba(255,255,255,.88)';ctx.strokeText(name,tx,sy);
    ctx.fillStyle='#111';ctx.fillText(name,tx,sy);
    popCityHits.push({fx:sx/o.W,fy:sy/o.H,text:name+' · '+mapLayerFormat({def:{kind:'count'}},c.pop)+' people'});
  }
  ctx.restore();
}
/* Atlas insets. Land of the country, and of its subjects, that the frame does not show -- Alaska or the
   Philippines on a map of the United States -- is drawn in small windows along the bottom edge, each with
   its name. Parts of the map close to one another share a window, and the few with the most people win a
   window when there is more than room for. Returns where the windows are, for clicks to find. */
const POP_INSET_ASPECT=1.4;
function populationInsets(ctx,table,date,index,subj,owners,frame,o,cssW,cssH,dpr,identity){
  const hits=[];
  const d=mapProvinceData(date);
  const sources=[];
  const box=populationBounds.get(index);
  if(box)for(const part of box.parts)sources.push({owner:index,part});
  for(const s of subj.keys()){const sb=populationBounds.get(s);if(sb)for(const part of sb.parts)sources.push({owner:s,part});}
  const fx1=frame.x0+frame.width,fy1=frame.y0+frame.height;
  const items=[];
  for(const {owner,part} of sources){
    if(part.x1>=frame.x0&&part.x0<=fx1&&part.y1>=frame.y0&&part.y0<=fy1)continue;      // already in the frame
    let pop=0;
    if(d)for(const p of part.provinces){const j=d.at.get(p);if(j!==undefined)pop+=d.size[j];}
    if(!pop&&part.area<24)continue;                                                        // a speck without people
    items.push({owner,part,pop:pop||part.area*.001,box:{x0:part.x0,x1:part.x1,y0:part.y0,y1:part.y1}});
  }
  if(!items.length)return hits;
  items.sort((a,b)=>b.pop-a.pop);
  const near=MAP.w*.045,span=MAP.w*.2,clusters=[];
  const gap=(a,b)=>Math.hypot(Math.max(0,a.x0-b.x1,b.x0-a.x1),Math.max(0,a.y0-b.y1,b.y0-a.y1));
  for(const it of items){
    let home=null;
    for(const c of clusters){
      if(gap(c.box,it.box)>=near)continue;
      const m={x0:Math.min(c.box.x0,it.box.x0),x1:Math.max(c.box.x1,it.box.x1),y0:Math.min(c.box.y0,it.box.y0),y1:Math.max(c.box.y1,it.box.y1)};
      if(m.x1-m.x0>span||m.y1-m.y0>span*.6)continue;
      home=c;c.box=m;break;
    }
    if(!home){home={box:{...it.box},items:[],pop:0};clusters.push(home);}
    home.items.push(it);home.pop+=it.pop;
  }
  clusters.sort((a,b)=>b.pop-a.pop);
  const iw=Math.min(cssW*.22,230),ih=iw/POP_INSET_ASPECT,pad=10,between=8;
  const fit=Math.max(1,Math.min(4,Math.floor((cssW-2*pad+between)/(iw+between))));
  const k=o.k,family=mapNameFont();
  const shown=clusters.slice(0,fit);
  const nameOfCluster=c=>{
    // the biggest piece by people: a subject is named by its country, the home country's land by its state
    const by=new Map();
    for(const it of c.items){
      let key,label;
      if(it.owner===index){
        let best=null,most=-1;
        for(const p of it.part.provinces){const j=d&&d.at.get(p),w=j===undefined||!d?0:d.size[j];if(w>most){most=w;best=p;}}
        const r=best===null?'':populationRegionOf(best);key='r'+r;label=r?populationRegionName(r):nameOf(MAP.tags[index],date);
      }else{key='o'+it.owner;label=nameOf(MAP.tags[it.owner],date)+' · '+POP_SUBJECT_KINDS[subj.get(it.owner)];}
      const e=by.get(key)||{label,w:0};e.w+=it.pop;by.set(key,e);
    }
    const rows=[...by.values()].sort((a,b)=>b.w-a.w);
    return rows[0].label+(rows.length>1?' & others':'');
  };
  // Where the row of windows goes: the corner of the frame where it covers the least of the country's own
  // land (and its subjects'), as an atlas puts them in empty sea. Bottom left is preferred, and the right-hand
  // corners give way to the zoom buttons and, when a layer is on, to the legend.
  const rowW=shown.length*iw+(shown.length-1)*between;
  const covers=(x,y)=>{
    let n=0;
    for(let yy=y;yy<y+ih;yy+=9)for(let xx=x;xx<x+rowW;xx+=9){
      const mx=Math.floor(frame.x0+xx/cssW*frame.width),my=Math.floor(frame.y0+yy/cssH*frame.height);
      if(mx<0||my<0||mx>=MAP.w||my>=MAP.h)continue;
      const w=owners.get(mapProv[my*MAP.w+mx]);
      if(w===index||subj.has(w))n++;
    }
    return n;
  };
  const spots=[[pad,cssH-pad-ih,0],[pad,pad,3],[cssW-pad-rowW,pad,6],[cssW-pad-rowW,cssH-pad-ih,popLayer?1e9:9]];
  let at=spots[0];
  let bestCost=Infinity;
  for(const sp of spots){const cost=covers(sp[0],sp[1])+sp[2];if(cost<bestCost){bestCost=cost;at=sp;}}
  shown.forEach((c,n)=>{
    const bw=c.box.x1-c.box.x0+1,bh=c.box.y1-c.box.y0+1;
    const width=Math.max(bw*1.3,bh*1.3*POP_INSET_ASPECT,MAP.w*.012),height=width/POP_INSET_ASPECT;
    const view={x0:(c.box.x0+c.box.x1)/2-width/2,y0:(c.box.y0+c.box.y1)/2-height/2,width,height};
    const oc=document.createElement('canvas');oc.width=Math.round(iw*dpr);oc.height=Math.round(ih*dpr);
    populationPaintWorld(oc.getContext('2d'),table,date,view,iw,ih,dpr,identity);
    const X=Math.round((at[0]+n*(iw+between))*k),Y=Math.round(at[1]*k),W=oc.width,H=oc.height;
    ctx.save();
    ctx.shadowColor='rgba(0,0,0,.45)';ctx.shadowBlur=8*k;ctx.fillStyle='#000';ctx.fillRect(X,Y,W,H);ctx.shadowBlur=0;
    ctx.drawImage(oc,X,Y);
    // the name, on a strip along the top of the window, cut to fit
    const sh=15*k;ctx.fillStyle='rgba(20,12,16,.78)';ctx.fillRect(X,Y,W,sh);
    ctx.font=`600 ${10.5*k}px ${family}`;ctx.textBaseline='middle';ctx.textAlign='left';ctx.fillStyle='#f2e6c9';
    let label=nameOfCluster(c);
    while(label.length>3&&ctx.measureText(label).width>W-10*k)label=label.slice(0,-2);
    ctx.fillText(label===nameOfCluster(c)?label:label.trimEnd()+'…',X+5*k,Y+sh/2+.5*k);
    ctx.lineWidth=2*k;ctx.strokeStyle='#1d1319';ctx.strokeRect(X-k,Y-k,W+2*k,H+2*k);
    ctx.lineWidth=1*k;ctx.strokeStyle='rgba(224,191,103,.9)';ctx.strokeRect(X+.5*k,Y+.5*k,W-k,H-k);
    ctx.restore();
    hits.push({fx0:X/o.W,fx1:(X+W)/o.W,fy0:Y/o.H,fy1:(Y+H)/o.H,v:view});
  });
  return hits;
}
/* One label per state of the country: where its biggest province's middle is
   (or the state's own, when that lies inside it), sized to fit the state, and
   broken over two lines where that lets it be read. */
function populationStateLabels(ctx,owners,index,date){
  const ps=mapProvinceStats(), byRegion=new Map();
  for(const [p,o] of owners){
    if(o!==index||p<0||p>ps.top||!ps.area[p])continue;
    const r=populationRegionOf(p);
    let g=byRegion.get(r);
    if(!g){g={r,area:0,sx:0,sy:0,big:p};byRegion.set(r,g);}
    g.area+=ps.area[p];g.sx+=ps.sx[p];g.sy+=ps.sy[p];
    if(ps.area[p]>ps.area[g.big])g.big=p;
  }
  const out=[];
  for(const g of byRegion.values()){
    let x=g.sx/g.area,y=g.sy/g.area;
    const at=mapProv[Math.max(0,Math.min(MAP.h-1,Math.round(y)))*MAP.w+Math.max(0,Math.min(MAP.w-1,Math.round(x)))];
    if(at<=0||populationRegionOf(at)!==g.r||owners.get(at)!==index){x=ps.sx[g.big]/ps.area[g.big];y=ps.sy[g.big]/ps.area[g.big];}
    const name=populationRegionName(g.r), root=Math.sqrt(g.area);
    const words=name.split(' ');
    let lines=[name],w=mapNameMeasure(ctx,name);
    if(words.length>1&&150*root/w<9){
      let best=null;
      for(let i=1;i<words.length;i++){
        const a=words.slice(0,i).join(' '),b=words.slice(i).join(' ');
        const m=Math.max(mapNameMeasure(ctx,a),mapNameMeasure(ctx,b));
        if(!best||m<best.m)best={m,lines:[a,b]};
      }
      lines=best.lines;w=best.m;
    }
    out.push({o:g.r,lines,x,y,f:Math.max(2,150*root/w),big:null,area:g.area});
  }
  out.sort((a,b)=>b.area-a.area);
  return out;
}
function renderPopulationState(){
  const panel=document.getElementById('popstatefacts');
  if(!populationRegion){panel.textContent='Click a state or choose one above.';return;}
  const row=((((MAP||{}).populationStates||{})[popSave.value]||{})[populationCountry]||{})[populationRegion];
  panel.textContent=populationRegionName(populationRegion)+(row?' · '+row[0].toLocaleString()+' population · '+(row[1]===null?'literacy unavailable':(row[1]*100).toFixed(1)+'% literacy'):' · State population data is unavailable in this report.');
}
function openPopulationCountry(tag){
  populationCountry=tag;populationRegion='';populationAllLand=false;popResetView();refreshPopulation();
  document.getElementById('popback').focus();
}
function refreshPopulation(){
  const date=popSave.value,facts=DATA.facts[date]||{};
  document.getElementById('popcountrymap').hidden=!MAP;
  document.getElementById('popmapbox').hidden=!MAP;
  if(MAP)populationFillLayers();
  populationRegionSelect.disabled=!MAP;
  document.getElementById('popallland').disabled=!MAP;
  document.getElementById('popsubjects').disabled=!MAP;
  document.getElementById('popnames').disabled=!MAP;
  document.getElementById('popstatenames').disabled=!MAP;
  document.getElementById('popvalues').disabled=!MAP;
  for(const id of ['popcname','popborders','popinsets'])document.getElementById(id).disabled=!MAP;
  document.getElementById('popcities').disabled=!MAP;document.getElementById('popexport').disabled=!MAP;
  const tags=new Set(Object.keys(facts));
  if(MAP){mapDecoded();for(const owner of mapOwners[date].own.values())tags.add(MAP.tags[owner]);}
  populationCountrySelect.replaceChildren(new Option('Choose a country',''));
  [...tags].filter(t=>t && (t===populationCountry || populationMatches(t))).sort((a,b)=>nameOf(a).localeCompare(nameOf(b))).forEach(t=>populationCountrySelect.add(new Option(nameOf(t),t)));
  if(populationCountry&&!tags.has(populationCountry))populationCountry='';
  populationCountrySelect.value=populationCountry;
  const selected=!!populationCountry;
  document.getElementById('popbrowse').hidden=selected;
  document.getElementById('popshare').hidden=selected;
  document.getElementById('popcountrydetail').hidden=!selected;
  document.getElementById('popback').hidden=!selected;
  filterPopulationTable();
  if(!selected)return;
  populationRegionSelect.replaceChildren(new Option('Choose a state',''));
  if(MAP){
    const index=MAP.tags.indexOf(populationCountry), regions=new Set();
    for(const [p,owner] of mapOwners[date].own)if(owner===index)regions.add(populationRegionOf(p));
    [...regions].sort((a,b)=>populationRegionName(a).localeCompare(populationRegionName(b))).forEach(r=>populationRegionSelect.add(new Option(populationRegionName(r),r)));
    if(!regions.has(populationRegion))populationRegion='';
    populationRegionSelect.value=populationRegion;
    drawPopulationAtlas(document.getElementById('popcountrymap'),populationCountry);renderPopulationState();
  }else document.getElementById('popstatefacts').textContent='Geographic view requires map data. Country totals and breakdowns are available below.';
  renderPopulationDetails();
  updatePopulationSubjects(date);
  document.getElementById('popallland').setAttribute('aria-pressed',populationAllLand);
}
function populationMatches(tag){
  const query=document.getElementById('popfind').value.trim().toLocaleLowerCase();
  return (tag+' '+nameOf(tag)).toLocaleLowerCase().includes(query);
}
function filterPopulationTable(){
  for(const row of document.querySelectorAll('#poptable tbody tr')){
    row.hidden=!row.textContent.toLocaleLowerCase().includes(document.getElementById('popfind').value.trim().toLocaleLowerCase());
  }
}
document.getElementById('popfind').oninput=()=>{drawPopTable();refreshPopulation();};
function populationStateAt(date){return MAP?.populationStates?.[date]?.[populationCountry]?.[populationRegion];}
function populationSliceColour(key,culture){
  if(!culture)return seriesColour(Math.max(0,DATA.popTypes.indexOf(key)));
  const hash=[...key].reduce((n,c)=>(n*31+c.charCodeAt(0))>>>0,0);
  return `hsl(${hash%360} 52% ${hash%2?62:49}%)`;
}
function renderPopulationPie(id, entries, total, culture=false, ideology=false){
  const host=document.getElementById(id);
  const rows=entries.filter(r=>r[1]>0).sort((a,b)=>b[1]-a[1]);
  const remainder=(total||0)-rows.reduce((n,r)=>n+r[1],0);
  if(rows.length && remainder>0)rows.push(['__unreported',remainder,false]);
  if(!rows.length){host.textContent='Breakdown unavailable for this selection.';return;}
  const svg=el('svg',{viewBox:'0 0 240 240',role:'img','aria-label':ideology?'Ideology composition':culture?'Culture composition':'Population composition'});
  const legend=document.createElement('div');legend.className='poppielegend';
  const readout=document.createElement('div');readout.className='poppiehint';readout.textContent='Hover a slice or focus a label for details.';
  const sum=rows.reduce((n,r)=>n+r[1],0);let angle=-Math.PI/2;
  for(const [i,[key,size,accepted]] of rows.entries()){
    const end=angle+size/sum*Math.PI*2,colour=ideology?`rgb(${(MAP_IDEOLOGY[key]||[0,[140,140,130]])[1].join(',')})`:populationSliceColour(key,culture);
    const point=a=>[120+108*Math.cos(a),120+108*Math.sin(a)];
    const start=point(angle),finish=point(end);
    const shape=rows.length===1?el('circle',{cx:120,cy:120,r:108}):el('path',{d:`M120,120 L${start} A108,108 0 ${end-angle>Math.PI?1:0},1 ${finish} Z`});
    shape.setAttribute('fill',colour);shape.setAttribute('stroke','#211b20');shape.setAttribute('stroke-width','1');
    const label=key==='__unreported'?'Unreported':ideology?mapWordName(key,'ideology'):culture?cultureName(key):gameName(key);
    const detail=label+' · '+size.toLocaleString()+' · '+(total?100*size/total:0).toFixed(1)+'%'+(culture&&accepted?' · Accepted':'');
    const title=el('title',{});title.textContent=detail;shape.append(title);svg.append(shape);
    const button=document.createElement('button');button.className='poppiekey';button.textContent=label;button.title=detail;button.setAttribute('aria-label',detail);
    const swatch=document.createElement('i');swatch.style.background=colour;button.prepend(swatch);
    const show=()=>{readout.textContent=detail;shape.setAttribute('stroke','#ffe4a0');shape.setAttribute('stroke-width','3');};
    const hide=()=>{shape.setAttribute('stroke','#211b20');shape.setAttribute('stroke-width','1');};
    shape.onmouseenter=show;shape.onmouseleave=hide;button.onmouseenter=show;button.onfocus=show;button.onclick=show;button.onmouseleave=hide;button.onblur=hide;
    legend.append(button);angle=end;
  }
  host.append(svg,legend,readout);
}
function renderPopulationDetails(){
  const date=popSave.value, f=DATA.facts[date]?.[populationCountry], row=populationRegion?populationStateAt(date):null;
  const types=populationRegion?(row?.[2]||{}):(DATA.pops[populationCountry]?.[date]||{});
  const cultures=populationRegion?(row?.[3]||[]):(DATA.cultures[populationCountry]?.[date]||[]);
  const total=populationRegion?row?.[0]:f?.total_pop;
  const scope=populationRegion?populationRegionName(populationRegion):nameOf(populationCountry);
  const count=v=>v==null?'Unavailable':v.toLocaleString();
  const percent=v=>v==null?'Unavailable':(v*100).toFixed(1)+'%';
  const accepted=populationRegion?(row?.[3]?.length&&total?cultures.reduce((n,c)=>n+(c[2]?c[1]:0),0)/total:null):f?.accepted_pct==null?null:f.accepted_pct/100;
  const home=populationRegion||f?.pop_noncolonial==null?null:f.pop_noncolonial;
  const colonial=home==null||total==null?0:Math.max(0,total-home);
  const entries=[['Population',count(total)],...(home==null?[]:[['Population · excluding colonies',count(home)]]),...(colonial>0?[['Living in colonies',count(colonial)+' · '+(colonial/total*100).toFixed(1)+'%']]:[]),...(populationRegion? [['Literacy',percent(row?.[1])]]:[['Literacy · states excluding colonies',percent(f?.avg_literacy_stated)],['Literacy · whole country',percent(f?.avg_literacy)]]),['Accepted cultures',percent(accepted)],[populationRegion?'Provinces with population':'Provinces',count(populationRegion?row?.[4]:f?.provinces)],['Date',longDate(date)]];
  const host=document.getElementById('popcountryfacts');
  host.innerHTML='<div class="ibtitle"></div><dl class="ibfacts">'+entries.map(([k,v])=>'<dt>'+k+'</dt><dd>'+v+'</dd>').join('')+'</dl>';
  host.querySelector('.ibtitle').appendChild(nationIdentity(populationCountry));
  if(populationRegion){const heading=document.createElement('div');heading.className='popscope';heading.textContent=scope;host.insertBefore(heading,host.children[1]);}
  // The people by ideology, for the state or the whole country, from the same per-province figures the map layer reads.
  const ideo=new Map();let ideoTotal=0;
  if(MAP&&MAP.ideologyCount>0&&(MAP.provinceIdeology||{})[date]){
    mapDecoded();
    const flat=MAP.provinceIdeology[date],n=MAP.ideologyCount,own=mapOwners[date].own,index=MAP.tags.indexOf(populationCountry),pd=mapProvinceData(date);
    for(let i=0;i+n<flat.length;i+=n+1){
      const pid=flat[i];if(own.get(pid)!==index)continue;
      if(populationRegion&&populationRegionOf(pid)!==populationRegion)continue;
      const j=pd&&pd.at.get(pid),w=j===undefined||j===null?0:pd.size[j];
      for(let k=0;k<n;k++){const v=flat[i+1+k]/1000*w;if(v>0){ideo.set(k+1,(ideo.get(k+1)||0)+v);ideoTotal+=v;}}
    }
  }
  const sections=[['poptypesnapshot','Population Composition'],['popculturesnapshot','Cultures']];
  if(ideo.size)sections.push(['popideologysnapshot','Ideology']);
  for(const [id,label] of sections){
    const section=document.createElement('section'),h=document.createElement('h2'),chart=document.createElement('div');h.textContent=label;chart.id=id;chart.className='poppie';section.append(h,chart);host.append(section);
  }
  renderPopulationPie('poptypesnapshot',Object.entries(types),total);
  renderPopulationPie('popculturesnapshot',cultures,total,true);
  if(ideo.size)renderPopulationPie('popideologysnapshot',[...ideo.entries()].map(([k,v])=>[k,Math.round(v)]),Math.round(ideoTotal),false,true);
  document.getElementById('popscope').textContent=scope;
  if(populationRegion){
    const series={},totals={};
    for(const d of DATA.dates){const r=populationStateAt(d);if(r?.[2]){series[d]=r[2];totals[d]=r[0];}}
    const keys=[...new Set([...DATA.popTypes,...Object.values(series).flatMap(v=>Object.keys(v))])];
    populationHistory(series,keys,'State history is unavailable in these saves.',populationCountry,totals);
  }else{popTag.value=populationCountry;drawPopChart();}
}
populationCountrySelect.onchange=()=>openPopulationCountry(populationCountrySelect.value);
populationRegionSelect.onchange=()=>{populationAllLand=false;populationRegion=populationRegionSelect.value;popResetView();refreshPopulation();};
document.getElementById('popback').onclick=()=>{populationCountry='';populationRegion='';popResetView();refreshPopulation();populationCountrySelect.focus();};
document.getElementById('popsubjects').onclick=()=>{populationSubjects=!populationSubjects;refreshPopulation();};
let popGrayOthers=false;
try{popGrayOthers=localStorage.getItem('popGrayOthers')==='1';}catch(e){}
document.getElementById('popgray').setAttribute('aria-pressed',popGrayOthers);
document.getElementById('popgray').onclick=()=>{
  popGrayOthers=!popGrayOthers;
  document.getElementById('popgray').setAttribute('aria-pressed',popGrayOthers);
  try{localStorage.setItem('popGrayOthers',popGrayOthers?'1':'0');}catch(e){}
  refreshPopulation();
};
// Switches kept between visits: what the country map draws besides its colours.
const popSwitch=(id,key,on)=>{
  let v=on;try{const s=localStorage.getItem(key);if(s!==null)v=s==='1';}catch(e){}
  const b=document.getElementById(id);b.setAttribute('aria-pressed',v);
  b.onclick=()=>{const now=b.getAttribute('aria-pressed')!=='true';b.setAttribute('aria-pressed',now);
    try{localStorage.setItem(key,now?'1':'0');}catch(e){}
    if(id==='popcname')popShowCountryName=now;else if(id==='popborders')popShowBorders=now;else if(id==='popinsets')popInsets=now;else if(id==='popseas')popShowSeas=now;else if(id==='popvote')popShowVote=now;else if(id==='poprails')popShowRails=now;else if(id==='popprovs')popShowProvs=now;else if(id==='popweb')popWebMap=now;else popShowCities=now;
    refreshPopulation();};
  return v;
};
let popShowCountryName=popSwitch('popcname','popCountryName',true);
let popShowBorders=popSwitch('popborders','popBorders',true);
let popShowCities=popSwitch('popcities','popCities',true);
let popInsets=popSwitch('popinsets','popInsets',true);
let popShowSeas=popSwitch('popseas','popSeas',true);
let popShowVote=popSwitch('popvote','popVote',true);
let popShowRails=popSwitch('poprails','popRails',true);
let popShowProvs=popSwitch('popprovs','popProvs',true);
let popWebMap=popSwitch('popweb','popWeb',false);
let popShowStates=false;
popShowStates=true;try{const sn=localStorage.getItem('popStateNames');if(sn!==null)popShowStates=sn==='1';}catch(e){}
document.getElementById('popstatenames').setAttribute('aria-pressed',popShowStates);
document.getElementById('popstatenames').onclick=()=>{
  popShowStates=!popShowStates;
  document.getElementById('popstatenames').setAttribute('aria-pressed',popShowStates);
  try{localStorage.setItem('popStateNames',popShowStates?'1':'0');}catch(e){}
  refreshPopulation();
};
document.getElementById('popvalues').onclick=()=>{
  popShowValues=!popShowValues;
  document.getElementById('popvalues').setAttribute('aria-pressed',popShowValues);
  refreshPopulation();
};
document.getElementById('popnames').onclick=()=>{mapShowNames=!mapShowNames;document.getElementById('popnames').setAttribute('aria-pressed',mapShowNames);const wb=document.getElementById('mapnames');if(wb)wb.setAttribute('aria-pressed',mapShowNames);refreshPopulation();};
{
  const canvas=document.getElementById('popcountrymap'), box=document.getElementById('popmapbox');
  const scopeBtn=document.getElementById('poplayerscope');
  scopeBtn.onclick=()=>{
    popScaleCountry=!popScaleCountry;
    scopeBtn.setAttribute('aria-pressed',popScaleCountry);
    scopeBtn.textContent=popScaleCountry?'Country scale':'World scale';
    if(populationCountry&&MAP)drawPopulationAtlas(canvas,populationCountry);
  };
  document.getElementById('poplayer').onchange=e=>{
    popLayer=e.target.value;
    if(populationCountry&&MAP)drawPopulationAtlas(canvas,populationCountry);
  };
  const centre=f=>popZoomAt(.5,.5,f);
  document.getElementById('popzoomin').onclick=()=>centre(1.6);
  document.getElementById('popzoomout').onclick=()=>centre(1/1.6);
  document.getElementById('popexport').onclick=e=>populationExportMap(e.currentTarget);
  document.getElementById('popzoomreset').onclick=()=>{popResetView();if(populationCountry)drawPopulationAtlas(canvas,populationCountry);};
  canvas.addEventListener('wheel',e=>{
    if(!populationCountry||!popAuto)return;
    e.preventDefault();
    const r=box.getBoundingClientRect(), unit=e.deltaMode===1?16:e.deltaMode===2?400:1;
    popZoomAt((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height,Math.exp(-e.deltaY*unit*(e.ctrlKey?.012:.002)));
  },{passive:false});
  canvas.addEventListener('dblclick',e=>{
    if(!populationCountry||!popAuto)return;
    const r=box.getBoundingClientRect();
    popZoomAt((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height,2);
  });
  let drag=null;
  canvas.addEventListener('pointerdown',e=>{
    if(e.button!==0||!populationCountry||!popAuto)return;
    drag={x:e.clientX,y:e.clientY,px:popPanX,py:popPanY,F:populationViewFrame(popZoom,popPanX,popPanY),moved:false};
    try{canvas.setPointerCapture(e.pointerId);}catch(err){}
  });
  canvas.addEventListener('pointermove',e=>{
    if(!drag)return;
    const dx=e.clientX-drag.x, dy=e.clientY-drag.y;
    if(!drag.moved&&Math.hypot(dx,dy)<4)return;
    drag.moved=true;canvas.classList.add('dragging');
    const r=box.getBoundingClientRect();
    popSetView(popZoom,drag.px-dx/r.width*drag.F.width,drag.py-dy/r.height*drag.F.height,false);
  });
  const release=e=>{
    if(!drag)return;
    const moved=drag.moved;drag=null;
    try{canvas.releasePointerCapture(e.pointerId);}catch(err){}
    canvas.classList.remove('dragging');
    if(moved){popDragMoved=true;setTimeout(()=>{popDragMoved=false;},0);popSetView(popZoom,popPanX,popPanY,true);}
  };
  canvas.addEventListener('pointerup',release);
  canvas.addEventListener('pointercancel',release);
}
document.getElementById('popallland').onclick=()=>{populationAllLand=!populationAllLand;populationRegion='';popResetView();refreshPopulation();};

/* =============== ECONOMY =============== */
/* Victoria II has no GDP, and the nearest thing to one is hard to define, so
   this tab uses the convention the older GFM Save Analyzer settled on:
   "output" is what the factories and RGOs of a nation's provinces earned
   (their `last_income`), "share of world output" is that over the sum for
   every nation, and "output per capita" is output over people. Artisans are
   shown beside it but not counted, as before. */
const ECON_PREFS = 'vic2an.econ.v1';
const ECON_DATES = Object.keys(DATA.econ || {})
  .sort((a, b) => DATA.dates.indexOf(a) - DATA.dates.indexOf(b));
const econH = (tag, props, ...kids) => {
  const e = document.createElement(tag);
  if (props) for (const k in props) {
    if (k === 'class') e.className = props[k];
    else if (k === 'text') e.textContent = props[k];
    else if (k.startsWith('on')) e[k] = props[k];
    else e.setAttribute(k, props[k]);
  }
  for (const c of kids.flat()) if (c != null) e.append(c);
  return e;
};
const econNum = v => fmtCount(Math.abs(v) >= 1000 ? Math.round(v) : v);
const econSigned = v => (v > 0 ? '+' : v < 0 ? '−' : '') + econNum(Math.abs(v));
const econPct = (v, d = 1) => v == null ? '—' : v.toFixed(d) + '%';

const ECON_COLS = [
  {key: 'rank', label: '#', fixed: true, num: true, fmt: v => String(v),
   title: 'Place among all nations by the column the table is sorted on, largest first'},
  {key: 'name', label: 'Nation', fixed: true},
  {key: 'share', label: 'Share of world output', num: true, add: true, fmt: v => v.toFixed(2) + '%',
   title: 'Factory and RGO output as a share of every nation’s combined output at this save'},
  {key: 'output', label: 'Output', num: true, add: true, fmt: econNum,
   title: 'Factory income plus RGO income across the nation’s provinces'},
  {key: 'factory', label: 'Industrial', num: true, add: true, fmt: econNum, title: 'Factory output'},
  {key: 'rgo', label: 'Agricultural', num: true, add: true, fmt: econNum,
   title: 'RGO output: farms, mines and plantations'},
  {key: 'artisan', label: 'Artisans', num: true, add: true, off: true, fmt: econNum,
   title: 'Artisan production income. Not counted in output.'},
  {key: 'other', label: 'Subsistence & services', num: true, add: true, off: true, usdOnly: true, fmt: econMoney,
   title: 'The part of the estimate that is not factories or RGOs: a floor for every person'},
  {key: 'pc', label: 'Output per capita', num: true, fmt: v => v.toFixed(3),
   title: 'Output divided by people (pop sizes × 4)'},
  {key: 'pop', label: 'Population', num: true, add: true, fmt: econNum},
  {key: 'treasury', label: 'Treasury', num: true, add: true, fmt: econNum},
  {key: 'income', label: 'Income', num: true, add: true, off: true, fmt: econNum, title: 'Daily budget income'},
  {key: 'expenses', label: 'Expenses', num: true, add: true, off: true, fmt: econNum, title: 'Daily budget expenses'},
  {key: 'balance', label: 'Balance', num: true, fmt: econSigned, signed: true, title: 'Daily income minus expenses'},
  {key: 'literacy', label: 'Literacy', num: true, off: true, fmt: v => v == null ? '—' : (v * 100).toFixed(1) + '%'},
  {key: 'prestige', label: 'Prestige', num: true, off: true, fmt: econNum},
  {key: 'techs', label: 'Technologies', num: true, off: true, fmt: econNum},
  {key: 'factories', label: 'Factories', num: true, add: true, off: true, fmt: econNum},
  {key: 'brigades', label: 'Brigades', num: true, add: true, off: true, fmt: econNum},
  {key: 'ships', label: 'Ships', num: true, add: true, off: true, fmt: econNum},
];
const ECON_USD = {      // what a column shows when the table is in dollars: the figure it reads, its name and format
  share: {dkey: 'gdpShare', label: 'Share of world GDP', fmt: v => v.toFixed(2) + '%',
          title: 'Estimated GDP as a share of every nation’s combined GDP at this save'},
  output: {dkey: 'gdp', label: 'GDP', fmt: econMoney,
           title: 'Estimated GDP: a floor for every person plus the nation’s share of the world’s factory and RGO output'},
  factory: {dkey: 'gdpF', label: 'Industrial', fmt: econMoney, title: 'Dollars from factories'},
  rgo: {dkey: 'gdpR', label: 'Agricultural', fmt: econMoney, title: 'Dollars from RGOs: farms, mines and plantations'},
  artisan: {dkey: 'gdpA', label: 'Artisans', fmt: econMoney, title: 'Artisan production, valued like factory output. Already part of the floor, not added to GDP.'},
  other: {dkey: 'gdpO', label: 'Subsistence & services', fmt: econMoney},
  pc: {dkey: 'gdppc', label: 'GDP per capita', fmt: econMoneyPc, title: 'Estimated GDP divided by people (pop sizes × 4), in 1990 international dollars'},
};
const econColOf = key => ECON_COLS.find(c => c.key === key);
const econEff = c => (econ.unit === 'usd' && ECON_USD[c.key]) ? Object.assign({}, c, ECON_USD[c.key]) : c;
const econDK = c => c.dkey || c.key;
const ECON_MOVABLE = ECON_COLS.filter(c => !c.fixed).map(c => c.key);

const econ = {
  date: DATA.dates[DATA.dates.length - 1],
  mode: 'countries',            // countries | goods
  view: 'table',                // table | bars | pie
  key: 'share', dir: -1, q: '', page: 0, size: 25,
  unit: 'usd',                  // usd | game
  labels: 'both',               // chart labels: both | amount | pct
  order: ECON_MOVABLE.slice(),
  hidden: new Set(ECON_COLS.filter(c => c.off).map(c => c.key)),
  gkey: 'value', gdir: -1,      // the goods list
  stack: [],                    // detail pages, newest last: {kind: 'country'|'good', id}
  cgKey: 'value', cgDir: -1, cgAll: false,   // goods table on a country page
  pKey: 'supply', pDir: -1, pAll: false,     // producers table on a good page
  histKey: 'gdp',
};
try {
  const p = JSON.parse(localStorage.getItem(ECON_PREFS) || 'null');
  if (p && Array.isArray(p.order) && Array.isArray(p.hidden)) {
    const known = p.order.filter(k => ECON_MOVABLE.includes(k));
    econ.order = known.concat(ECON_MOVABLE.filter(k => !known.includes(k)));
    econ.hidden = new Set(p.hidden.filter(k => ECON_MOVABLE.includes(k)));
    if ([10, 25, 50, 100, 0].includes(p.size)) econ.size = p.size;
    if (p.unit === 'usd' || p.unit === 'game') econ.unit = p.unit;
    if (['both', 'amount', 'pct'].includes(p.labels)) econ.labels = p.labels;
    if (!(p.seen || []).includes('other')) econ.hidden.add('other');
  }
} catch (e) { /* storage can be unavailable; defaults are fine */ }
function econSavePrefs() {
  try {
    localStorage.setItem(ECON_PREFS, JSON.stringify({order: econ.order, hidden: [...econ.hidden], size: econ.size, unit: econ.unit, labels: econ.labels, seen: ['other']}));
  } catch (e) { /* ignore */ }
}

/* Goods: prices come from the monthly price buffer, goods detail from `econ`. */
const econPriceIdx = date => {
  if (!PD.length) return -1;
  const at = PD.indexOf(date);
  if (at >= 0) return at;
  const y = DATA.years[DATA.dates.indexOf(date)];
  let found = 0;
  for (let j = 0; j < PY.length; j++) if (PY[j] <= y) found = j;
  return found;
};
const econPrice = (good, date) => {
  const j = econPriceIdx(date), col = (DATA.prices || {})[good];
  return col && j >= 0 && typeof col[j] === 'number' ? col[j] : null;
};
const econGoodsDate = date => {
  const at = DATA.dates.indexOf(date);
  let found = null;
  for (const d of ECON_DATES) if (DATA.dates.indexOf(d) <= at) found = d;
  return found || ECON_DATES[0] || null;
};
/* The save's `domestic_supply_pool` is what a nation offers the world market,
   but for a nation that shares another's market it holds the shared pool
   instead, which can be many times what the nation makes. A figure above its
   own production is that, not an export, so it is left blank. */
const econExports = (supply, pool) => supply > 0 && pool <= supply * 1.1 ? Math.min(pool, supply) : null;
const econWorldSupply = (good, date) => {
  const s = (DATA.supply || {})[good];
  const at = s && s[date];
  return at ? at.t : null;
};

/* ---------- generic sortable table ---------- */
const econCmp = (key, dir) => (a, b) => {
  const x = a[key], y = b[key];
  if (x == null || y == null) return x == null ? (y == null ? 0 : 1) : -1;
  return dir * (typeof x === 'string' ? x.localeCompare(y) : x - y);
};
/* cols: {key, label, num, fmt, cell(row) -> Node, cls(row)}; state: {key, dir} */
function econTable(host, cols, rows, state, rowClick, onSort) {
  host.replaceChildren();
  const table = econH('table', {class: 'strength-ledger econ-ledger'});
  const head = econH('tr');
  cols.forEach(c => {
    const th = econH('th', {scope: 'col', class: c.num ? 'num' : '',
      'aria-sort': state.key === c.key ? (state.dir < 0 ? 'descending' : 'ascending') : 'none'});
    th.append(econH('button', {text: c.label, title: c.title || '', onclick: () => {
      state.dir = state.key === c.key ? -state.dir : (c.num ? -1 : 1);
      state.key = c.key; onSort();
    }}));
    head.append(th);
  });
  table.append(econH('thead', null, head));
  const body = econH('tbody');
  [...rows].sort(econCmp(state.key, state.dir)).forEach(r => {
    const tr = econH('tr', {class: rowClick ? 'strength-row' : ''});
    cols.forEach(c => {
      const td = econH('td', {class: (c.num ? 'num ' : '') + (c.cls ? c.cls(r) : '')});
      if (c.cell) td.append(c.cell(r));
      else td.textContent = r[c.key] == null ? '—' : (c.fmt ? c.fmt(r[c.key]) : r[c.key]);
      tr.append(td);
    });
    if (rowClick) tr.onclick = () => rowClick(r);
    body.append(tr);
  });
  if (!rows.length) body.append(econH('tr', null, econH('td', {colspan: cols.length, text: 'Nothing matches.'})));
  table.append(body);
  host.append(econH('div', {class: 'tablewrap econ-wrap'}, table));
}
const econNationCell = tag => {
  const b = econH('button', {class: 'nation-toggle', type: 'button'}, nationFlag(tag));
  const n = econH('span', {text: nameOf(tag)}); n.style.color = colourFor(tag);
  b.append(n);
  return b;
};
const econGoodCell = good => {
  const dot = econH('i', {class: 'econ-dot'}); dot.style.background = goodColour(good);
  return econH('button', {class: 'nation-toggle', type: 'button'}, dot, econH('span', {text: gameName(good)}));
};

/* ---------- the countries table ---------- */
function econVisible() {
  return ['rank', 'name', ...econ.order.filter(k => !econ.hidden.has(k))].map(econColOf)
    .filter(c => econ.unit === 'usd' || !c.usdOnly).map(econEff);
}
/* the place of every nation at a save by one figure, 1 = largest, equal figures sharing a place */
function econPlaces(rows, dk) {
  const m = new Map(), list = rows.filter(r => typeof r[dk] === 'number').sort((a, b) => b[dk] - a[dk]);
  let place = 0, prev = null;
  list.forEach((r, k) => { if (r[dk] !== prev) { place = k + 1; prev = r[dk]; } m.set(r.tag, place); });
  return m;
}
/* the figure the table is sorted on, for the place column: a text column falls back to output */
function econSortDK() {
  const c = econColOf(econ.key);
  return econDK(econEff(c && c.num && c.key !== 'rank' ? c : econColOf('output')));
}
function econSyncToolbar() {
  document.querySelectorAll('#econunits button').forEach(b => b.setAttribute('aria-pressed', b.dataset.unit === econ.unit));
  document.querySelectorAll('#econlabels button').forEach(b => b.setAttribute('aria-pressed', b.dataset.labels === econ.labels));
  document.querySelectorAll('#econviews button').forEach(b => b.setAttribute('aria-pressed', b.dataset.view === econ.view));
  const chart = econ.view !== 'table';
  document.getElementById('econlabels').hidden = !chart;
  const mt = document.getElementById('econmetric');
  mt.hidden = !chart;
  if (chart) {
    const cols = ECON_COLS.filter(c => c.num && c.key !== 'rank' && c.key !== 'share' && (econ.unit === 'usd' || !c.usdOnly));
    const want = econChartCol().key;
    if (mt.dataset.unit !== econ.unit || !mt.options.length) {
      mt.replaceChildren(...cols.map(c => econH('option', {value: c.key, text: econEff(c).label})));
      mt.dataset.unit = econ.unit;
    }
    mt.value = want;
  }
}
function econNoteHtml(d) {
  if (econ.unit !== 'usd')
    return ['Countries ranked by share of world output &mdash; the factory and RGO income of their provinces over the world total &mdash; with output per capita beside it. These are the game&rsquo;s own figures; switch to Dollars for an estimate in real money. Click a heading to sort, drag a heading to move its column, click a row to open it.', ''];
  return ['Countries ranked by <b>estimated GDP</b> in 1990 international dollars. Victoria II has no GDP, so the report estimates one from the world&rsquo;s real output for the year and each nation&rsquo;s part of it. Click a heading to sort, drag a heading to move its column, click a row to open it.',
    `Real world GDP per person at this save (${d.year < 1820 ? 'Maddison&rsquo;s long-run estimates' : 'Maddison&rsquo;s long-run estimates, steady growth between his benchmark years'}) is about <b>${econMoneyPc(d.wpc)}</b>. Of that, <b>${econMoneyPc(d.floor)}</b> a person is a floor every nation gets for the subsistence farming, services and trade the game does not simulate. The rest, ${econMoneyPc(d.wpc - d.floor)} a person across the world, is shared out by each nation&rsquo;s part of the world&rsquo;s factory and RGO output, so one unit of the game&rsquo;s output is worth about <b>${d.k >= 100 ? Math.round(d.k).toLocaleString('en-US') : d.k.toFixed(d.k >= 1 ? 2 : 4)}</b> dollars at this save. A nation&rsquo;s GDP is its floor plus its share of that rest. Because the world total follows history while the shares follow your campaign, the figures are estimates of the right size, not measurements. Artisans are not counted, as before.`];
}
function econFiltered() {
  const {rows} = econData(econ.date);
  const q = econ.q.trim().toLowerCase();
  const list = q ? rows.filter(r => r.name.toLowerCase().includes(q) || r.tag.toLowerCase().startsWith(q)) : rows.slice();
  const col = econEff(econColOf(econ.key) || econColOf('share'));
  return list.sort(econCmp(econDK(col), econ.dir));
}
function econMoveColumn(key, before) {
  if (key === before) return;
  const order = econ.order.filter(k => k !== key);
  const at = before == null ? order.length : order.indexOf(before);
  order.splice(at < 0 ? order.length : at, 0, key);
  econ.order = order; econSavePrefs(); econDrawCountries(); econDrawColMenu();
}
function econDrawColMenu() {
  const host = document.getElementById('econcolmenu');
  host.replaceChildren();
  econ.order.forEach((key, idx) => {
    const col = econEff(econColOf(key));
    if (col.usdOnly && econ.unit !== 'usd') return;
    const box = econH('input', {type: 'checkbox', id: 'econcol-' + key});
    box.checked = !econ.hidden.has(key);
    box.onchange = () => {
      if (box.checked) econ.hidden.delete(key); else econ.hidden.add(key);
      if (econ.hidden.has(econ.key)) { econ.key = 'share'; econ.dir = -1; }
      econSavePrefs(); econDrawCountries();
    };
    const up = econH('button', {type: 'button', text: '↑', title: 'Move earlier', 'aria-label': 'Move ' + col.label + ' earlier',
      onclick: () => econMoveColumn(key, econ.order[idx - 1])});
    const down = econH('button', {type: 'button', text: '↓', title: 'Move later', 'aria-label': 'Move ' + col.label + ' later',
      onclick: () => econMoveColumn(key, econ.order[idx + 2])});
    up.disabled = idx === 0; down.disabled = idx === econ.order.length - 1;
    host.append(econH('div', {class: 'econ-colrow'},
      econH('label', {for: 'econcol-' + key}, box, ' ' + col.label), up, down));
  });
  host.append(econH('button', {type: 'button', class: 'econ-reset', text: 'Reset columns', onclick: () => {
    econ.order = ECON_MOVABLE.slice();
    econ.hidden = new Set(ECON_COLS.filter(c => c.off).map(c => c.key));
    econSavePrefs(); econDrawCountries(); econDrawColMenu();
  }}));
}

function econDrawCountries() {
  const {world, rows} = econData(econ.date);
  const shown = econFiltered();
  const cols = econVisible();
  document.getElementById('econtable').closest('#econ-table-view').hidden = econ.view !== 'table';
  document.getElementById('econ-chart-view').hidden = econ.view === 'table';
  econSyncToolbar();
  const places = econPlaces(rows, econSortDK()), dData = econData(econ.date);
  const [noteTxt, howTxt] = econNoteHtml(dData);
  document.getElementById('econnote').innerHTML = noteTxt;
  document.getElementById('econhow').hidden = !howTxt;
  document.getElementById('econhowbody').innerHTML = howTxt;
  const size = econ.size || shown.length || 1;
  const pages = Math.max(1, Math.ceil(shown.length / size));
  econ.page = Math.min(econ.page, pages - 1);
  const slice = econ.size ? shown.slice(econ.page * size, econ.page * size + size) : shown;

  const table = document.getElementById('econtable');
  const head = table.querySelector('thead tr'), body = table.querySelector('tbody');
  head.replaceChildren(); body.replaceChildren();
  cols.forEach(c => {
    const th = econH('th', {scope: 'col', class: c.num ? 'num' : '',
      'aria-sort': econ.key === c.key ? (econ.dir < 0 ? 'descending' : 'ascending') : 'none'});
    if (c.title) th.title = c.title;
    th.append(econH('button', {text: c.label, type: 'button', onclick: () => {
      if (c.key === 'rank') econ.dir = -econ.dir;          // the place column turns the list over; the figure it follows stays
      else {
        econ.dir = econ.key === c.key ? -econ.dir : (c.key === 'name' ? 1 : -1);
        econ.key = c.key;
      }
      econ.page = 0; econDrawCountries();
      const again = [...document.querySelectorAll('#econtable thead th')].find(t => t.querySelector('button').textContent === c.label);
      if (again) again.querySelector('button').focus();
    }}));
    if (!c.fixed) {
      th.draggable = true; th.dataset.col = c.key;
      th.ondragstart = e => { econ.drag = c.key; e.dataTransfer.effectAllowed = 'move'; try { e.dataTransfer.setData('text/plain', c.key); } catch (x) { /* ok */ } };
      th.ondragover = e => { if (econ.drag && econ.drag !== c.key) { e.preventDefault(); th.classList.add('drop-target'); } };
      th.ondragleave = () => th.classList.remove('drop-target');
      th.ondrop = e => { e.preventDefault(); th.classList.remove('drop-target'); const k = econ.drag; econ.drag = null; if (k) econMoveColumn(k, c.key); };
      th.ondragend = () => { econ.drag = null; };
    }
    head.append(th);
  });
  const cellFor = (c, r) => {
    const td = econH('td', {class: c.num ? 'num' : ''});
    if (c.key === 'name') {
      if (r.tag) { td.append(econNationCell(r.tag)); }
      else td.append(econH('strong', {text: 'World'}));
    } else if (c.key === 'rank') td.textContent = r.tag && places.has(r.tag) ? String(places.get(r.tag)) : '';
    else {
      const v = r[econDK(c)];
      td.textContent = v == null ? '—' : c.fmt(v);
      if (c.signed && v) td.classList.add(v > 0 ? 'up' : 'down');
    }
    return td;
  };
  if (!econ.q.trim()) {
    const tr = econH('tr', {class: 'econ-world'});
    cols.forEach(c => tr.append(cellFor(c, world)));
    body.append(tr);
  }
  slice.forEach(r => {
    const tr = econH('tr', {class: 'strength-row', 'data-tag': r.tag});
    cols.forEach(c => tr.append(cellFor(c, r)));
    tr.onclick = () => econOpen('country', r.tag);
    body.append(tr);
  });
  if (!slice.length) body.append(econH('tr', null, econH('td', {colspan: cols.length, text: 'No nation matches.'})));

  const pager = document.getElementById('econpager');
  pager.replaceChildren();
  const from = shown.length ? econ.page * size + 1 : 0;
  const to = econ.size ? Math.min(shown.length, from + size - 1) : shown.length;
  const prev = econH('button', {type: 'button', id: 'econprev', text: '‹ Prev', onclick: () => { econ.page--; econDrawCountries(); }});
  const next = econH('button', {type: 'button', id: 'econnext', text: 'Next ›', onclick: () => { econ.page++; econDrawCountries(); }});
  prev.disabled = econ.page <= 0; next.disabled = econ.page >= pages - 1;
  pager.append(prev, econH('span', {id: 'econpageinfo',
    text: `${from}–${to} of ${shown.length} nations · page ${econ.page + 1} of ${pages}`}), next);
  pager.hidden = econ.view !== 'table';

  document.getElementById('econfoot').textContent = econ.unit === 'usd'
    ? `${rows.length} nations · world GDP ${econMoney(world.gdp)} (industrial ${econMoney(world.gdpF)}, agricultural ${econMoney(world.gdpR)}, subsistence & services ${econMoney(world.gdpO)}) · per capita ${econMoneyPc(world.gdppc)} · 1990 international dollars`
    : `${rows.length} nations · world output ${econNum(world.output)} (industrial ${econNum(world.factory)}, agricultural ${econNum(world.rgo)}) · per capita ${world.pc.toFixed(3)}`;
  if (econ.view !== 'table') econDrawChart(shown);
}

/* ---------- bar and pie views ---------- */
/* the column the charts draw: the one the list is sorted on (a share is charted as the output it is a share of) */
function econChartCol() {
  let c = econColOf(econ.key);
  if (!c || !c.num || c.key === 'rank' || (c.usdOnly && econ.unit !== 'usd')) c = econColOf('share');
  return c.key === 'share' ? econColOf('output') : c;
}
/* Fit a label that is already in the page into `maxW`: a little smaller first, then cut with an ellipsis, so a long
   name never runs on under whatever sits beside it. */
function econFit(t, maxW, size) {
  const full = t.textContent;
  const width = () => { try { return t.getComputedTextLength() || full.length * 6.6 * (+t.getAttribute('font-size') / 13); } catch (e) { return full.length * 6.6 * (+t.getAttribute('font-size') / 13); } };
  let fs = size; t.setAttribute('font-size', fs);
  while (width() > maxW && fs > size - 2.5) { fs -= 0.5; t.setAttribute('font-size', fs); }
  if (width() > maxW) {
    let n = full.length;
    while (n > 2 && width() > maxW) { n--; t.textContent = full.slice(0, n).trimEnd() + '…'; }
  }
}
function econDrawChart(shown) {
  const svg = document.getElementById('econchart');
  svg.textContent = '';
  const {world} = econData(econ.date);
  const vc = econEff(econChartCol()), dk = econDK(vc), add = !!vc.add, searching = !!econ.q.trim();
  const perHead = dk === 'gdppc' || dk === 'pc', MIN_PEOPLE = 250000;       // a per-person figure of a few thousand people tells nothing, so those stay out of the charts
  const drawn = shown.filter(r => r[dk] > 0), list = (perHead ? drawn.filter(r => r.pop >= MIN_PEOPLE) : drawn).sort((a, b) => b[dk] - a[dk]);
  const left = drawn.length - list.length;
  const total = list.reduce((s, r) => s + r[dk], 0);
  const wv = typeof world[dk] === 'number' && world[dk] > 0 ? world[dk] : null;
  const pctOf = v => (v / total * 100).toFixed(1) + '%';
  const side = (v, pie) => pie || add ? pctOf(v) : wv ? (v / wv).toFixed(2) + '× world' : null;
  const label = (v, pie) => {
    const sd = side(v, pie);
    if (econ.labels === 'amount' || !sd) return vc.fmt(v);
    return econ.labels === 'pct' ? sd : `${vc.fmt(v)} · ${sd}`;
  };
  const what = add ? (searching ? 'percentages are of the nations listed' : 'percentages are of the world total')
    : wv ? 'each figure is shown against the world average' : 'only nations with a figure above zero are drawn';
  document.getElementById('econchartnote').textContent =
    `${vc.label} · ${what}.` + (!add && econ.view === 'pie' ? ' A pie of a per-person or rate figure compares nations with each other; the slices are not parts of a whole.' : '') +
    (left ? ` ${left} nation${left === 1 ? '' : 's'} with under 250,000 people ${left === 1 ? 'is' : 'are'} left out, since a few villages swing a per-person figure.` : '') +
    ' Pick another figure above, or click a nation to open its page.';
  if (!list.length) {
    const t = el('text', {x: 500, y: 200, 'text-anchor': 'middle', fill: '#C9AC80', 'font-size': 14});
    t.textContent = 'Nothing to chart.'; svg.append(t); return;
  }
  const mono = 'IBM Plex Mono, monospace';
  if (econ.view === 'bars') {
    const top = list.slice(0, Math.min(econ.size || 25, 50)), peak = top[0][dk], rowH = 28, X0 = 318, MAXW = 500;
    svg.setAttribute('viewBox', `0 0 1000 ${top.length * rowH + 20}`);
    top.forEach((r, k) => {
      const y = 10 + k * rowH;
      const g = el('g', {class: 'econ-bar', tabindex: 0, role: 'link', 'aria-label': `${r.name}: ${label(r[dk])}`});
      svg.append(g);
      const tt = el('title'); tt.textContent = `${r.name}: ${vc.fmt(r[dk])}`; g.append(tt);
      const nr = el('text', {x: 24, y: y + 17, fill: '#C9AC80', 'font-size': 12, 'text-anchor': 'end', 'font-family': mono}); nr.textContent = String(k + 1); g.append(nr);
      const src = flagSrc(r.tag);
      if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
      else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
      const nm = el('text', {x: 70, y: y + 17, fill: '#F4E7CC', 'font-size': 13}); nm.textContent = r.name; g.append(nm);
      econFit(nm, X0 - 70 - 12, 13);
      const w = Math.max(1, r[dk] / peak * MAXW);
      g.append(el('rect', {x: X0, y: y + 3, width: w, height: 18, fill: colourFor(r.tag), opacity: .9}));
      const v = el('text', {x: X0 + w + 8, y: y + 17, fill: '#C9AC80', 'font-size': 12, 'font-family': mono});
      v.textContent = label(r[dk]); g.append(v);
      g.onclick = () => econOpen('country', r.tag);
      g.onkeydown = e => { if (e.key === 'Enter') econOpen('country', r.tag); };
    });
  } else {
    svg.setAttribute('viewBox', '0 0 1000 440');
    const top = list.slice(0, 11);
    const rest = total - top.reduce((s, r) => s + r[dk], 0);
    const slices = top.map(r => ({label: r.name, value: r[dk], colour: colourFor(r.tag), tag: r.tag}));
    if (rest > 0) slices.push({label: 'Other (' + (list.length - top.length) + ')', value: rest, colour: '#8A7A5A', tag: null});
    let a0 = -Math.PI / 2;
    const cx = 220, cy = 220, rad = 190;
    slices.forEach((s, k) => {
      const frac = s.value / total, a1 = a0 + frac * Math.PI * 2;
      let d;
      if (frac > .9999) d = `M${cx - rad} ${cy}A${rad} ${rad} 0 1 1 ${cx + rad} ${cy}A${rad} ${rad} 0 1 1 ${cx - rad} ${cy}Z`;
      else {
        const x0 = cx + rad * Math.cos(a0), y0 = cy + rad * Math.sin(a0), x1 = cx + rad * Math.cos(a1), y1 = cy + rad * Math.sin(a1);
        d = `M${cx} ${cy}L${x0} ${y0}A${rad} ${rad} 0 ${frac > .5 ? 1 : 0} 1 ${x1} ${y1}Z`;
      }
      const path = el('path', {d, fill: s.colour, stroke: '#2A0F17', 'stroke-width': 1.5, class: 'econ-slice',
        tabindex: s.tag ? 0 : -1, 'aria-label': `${s.label}: ${(frac * 100).toFixed(1)}%`});
      if (s.tag) { path.onclick = () => econOpen('country', s.tag); path.onkeydown = e => { if (e.key === 'Enter') econOpen('country', s.tag); }; }
      const tip = el('title'); tip.textContent = `${s.label}: ${vc.fmt(s.value)} (${(frac * 100).toFixed(1)}%)`; path.append(tip);
      svg.append(path);
      const ly = 40 + k * 29;
      svg.append(el('rect', {x: 470, y: ly - 11, width: 16, height: 16, fill: s.colour}));
      const t = el('text', {x: 496, y: ly + 2, fill: '#F4E7CC', 'font-size': 14}); t.textContent = s.label; svg.append(t);
      const p = el('text', {x: 985, y: ly + 2, fill: '#C9AC80', 'font-size': 13, 'text-anchor': 'end', 'font-family': mono});
      p.textContent = label(s.value, true); svg.append(p);
      let pw = 0; try { pw = p.getComputedTextLength(); } catch (e) { /* not drawn yet */ }
      econFit(t, 985 - 496 - (pw || 150) - 16, 14);
      a0 = a1;
    });
  }
}

/* ---------- goods list ---------- */
function econGoodRows(date) {
  const j = econPriceIdx(date);
  const q = econ.q.trim().toLowerCase();
  return DATA.goods.map(g => {
    const price = econPrice(g, date);
    const col = (DATA.prices || {})[g] || [];
    const first = col.find(v => typeof v === 'number');
    const supply = econWorldSupply(g, date);
    const s = (DATA.supply || {})[g], top = s && s[date] ? s[date].n[0] : null;
    return {
      good: g, name: gameName(g), category: DATA.categoryLabels[DATA.goodCategory[g]] || DATA.goodCategory[g] || '',
      price, change: price != null && first ? (price - first) / first * 100 : null,
      supply, value: price != null && supply != null ? price * supply : null,
      top: top ? nameOf(top[0]) : null, topShare: top && supply ? top[1] / supply * 100 : null,
    };
  }).filter(r => !q || r.name.toLowerCase().includes(q));
}
function econDrawGoods() {
  const cols = [
    {key: 'name', label: 'Good', cell: r => econGoodCell(r.good)},
    {key: 'category', label: 'Category'},
    {key: 'price', label: 'Price', num: true, fmt: v => v.toFixed(2)},
    {key: 'change', label: 'Change', num: true, fmt: v => (v >= 0 ? '+' : '') + v.toFixed(1) + '%',
     cls: r => r.change > .05 ? 'up' : r.change < -.05 ? 'down' : '', title: 'Price change since the first reading'},
    {key: 'supply', label: 'World supply', num: true, fmt: econNum},
    {key: 'value', label: 'World value', num: true, fmt: econNum, title: 'Supply times price'},
    {key: 'top', label: 'Top producer'},
    {key: 'topShare', label: 'Its share', num: true, fmt: v => v.toFixed(1) + '%'},
  ];
  const state = {key: econ.gkey, dir: econ.gdir};
  econTable(document.getElementById('econgoodstable'), cols, econGoodRows(econ.date), state,
    r => econOpen('good', r.good), () => { econ.gkey = state.key; econ.gdir = state.dir; econDrawGoods(); });
  document.getElementById('econfoot').textContent = `${DATA.goods.length} goods · prices from the monthly buffer nearest this save.`;
}

/* ---------- detail pages ---------- */
function econTile(label, value, cls) {
  const num = econH('div', {class: 'military-stat ' + (cls || ''), text: value == null ? '—' : value});
  return econH('div', null, econH('div', {class: 'tb-label', text: label}), num);
}
function econBack(label) {
  return econH('button', {type: 'button', id: 'econ-back', text: '← ' + label, onclick: () => {
    econ.stack.pop(); econRender();
  }});
}
function econSection(title, ...kids) {
  const box = econH('div', {class: 'ib econ-box'}, econH('div', {class: 'ibtitle', text: title}),
    econH('div', {class: 'military-capacity-content'}, kids));
  return box;
}
function econDl(rows) {
  const dl = econH('dl');
  rows.forEach(([k, v, cls]) => dl.append(econH('div', null, econH('dt', {text: k}), econH('dd', {text: v == null ? '—' : v, class: cls || ''}))));
  return econH('div', {class: 'return-grid'}, dl);
}
function econOpen(kind, id) {
  econ.stack.push({kind, id});
  if (kind === 'country') { econ.cgAll = false; } else { econ.pAll = false; }
  econRender();
  window.scrollTo({top: document.getElementById('econ-section').offsetTop, behavior: 'auto'});
  const back = document.getElementById('econ-back'); if (back) back.focus();
}

function econWorldSeries(key) {
  if (!econWorldSeries.memo) econWorldSeries.memo = {};
  if (econWorldSeries.memo[key]) return econWorldSeries.memo[key];
  const out = DATA.dates.map((d, i) => {
    let s = 0;
    for (const tag of DATA.tags) { const v = econSer(tag, key, i); if (v != null) s += v; }
    return s;
  });
  return econWorldSeries.memo[key] = out;
}
const ECON_HIST = [
  ['gdp', 'GDP (estimated, 1990 $)', econMoney],
  ['gdppc', 'GDP per capita (estimated, 1990 $)', econMoneyPc],
  ['share', 'Share of world output', v => v.toFixed(2) + '%'],
  ['output', 'Output', econNum],
  ['factory_output', 'Industrial output', econNum],
  ['rgo_output', 'Agricultural output', econNum],
  ['output_per_capita', 'Output per capita', v => v.toFixed(3)],
  ['treasury', 'Treasury', econNum],
  ['balance', 'Daily balance', econSigned],
  ['total_pop', 'Population', econNum],
];
function econHistory(tag) {
  const wrap = econH('section', {class: 'econ-history'}, econH('h2', {text: 'History'}));
  const sel = econH('select', {id: 'econhistkey', 'aria-label': 'Measure'});
  ECON_HIST.forEach(([k, label]) => sel.append(econH('option', {value: k, text: label})));
  sel.value = econ.histKey;
  const svg = document.createElementNS(SVGNS, 'svg');
  svg.id = 'econhist'; svg.setAttribute('viewBox', '0 0 1000 460'); svg.setAttribute('role', 'img');
  const readout = econH('div', {class: 'readout', id: 'econhistreadout'});
  const draw = () => {
    econ.histKey = sel.value;
    const def = ECON_HIST.find(h => h[0] === sel.value);
    const worldOut = sel.value === 'share' ? econWorldSeries('output') : null;
    const usdKey = sel.value === 'gdp' || sel.value === 'gdppc';
    const pts = DATA.dates.map((d, i) => {
      if (usdKey) { const row = econData(d).byTag.get(tag); return row ? [years[i], row[sel.value]] : null; }
      const v = econSer(tag, sel.value === 'share' ? 'output' : sel.value, i);
      if (v == null) return null;
      return [years[i], sel.value === 'share' ? (worldOut[i] > 0 ? v / worldOut[i] * 100 : 0) : v];
    }).filter(Boolean);
    svg.setAttribute('aria-label', `${nameOf(tag)} · ${def[1]} over time`);
    plot(svg, {
      series: [{name: nameOf(tag), colour: colourFor(tag), pts}],
      xOf: xOfSave, xTicks: saveTicks, hoverXs: saveHovers, fmt: def[2], markers: true,
      zeroFloor: sel.value !== 'balance', readout,
      idle: 'Hover the plot to read values at a save.', emptyMsg: 'No readings for this measure.',
    });
  };
  sel.onchange = draw;
  wrap.append(econH('figure', null, econH('div', {class: 'chart-toolbar'}, sel), svg, readout));
  setTimeout(draw, 0);
  return wrap;
}

/* A nation's government at a save, as the mod names it. */
const econTitle = s => String(s || '').replace(/_/g, ' ').replace(/(^|\s)(\S)/g, (_m, a, b) => a + b.toUpperCase());
function econGovernment(tag, date) {
  const g = DATA.govs || {};
  let d = g[date] ? date : null;
  if (!d) {
    const at = DATA.dates.indexOf(date);
    for (const k of Object.keys(g)) if (DATA.dates.indexOf(k) <= at) d = k;
    if (!d) d = Object.keys(g)[0];
  }
  const i = d && g[d] ? g[d][tag] : undefined;
  if (i === undefined) return '';
  const key = (DATA.govList || [])[i];
  return (DATA.govNames || {})[key] || (DATA.names || {})[key] || econTitle(key);
}
/* One pie of goods by value, with a list beside it. rows: [{good, value}]. */
function econPie(title, rows, note) {
  const box = econH('div', {class: 'ib econ-box econ-pie'});
  const total = rows.reduce((s, r) => s + r.value, 0);
  box.append(econH('div', {class: 'ibtitle', text: title + (total > 0 ? ' · £' + econNum(total) : '')}));
  const body = econH('div', {class: 'econ-piebody'});
  box.append(body);
  if (!(total > 0)) {
    body.append(econH('p', {class: 'note', text: 'Nothing recorded for this nation.'}));
    return box;
  }
  const sorted = rows.filter(r => r.value > 0).sort((a, b) => b.value - a.value);
  const slices = sorted.slice(0, 11).map(r => ({good: r.good, label: gameName(r.good), value: r.value, colour: goodColour(r.good)}));
  const rest = sorted.slice(11).reduce((s, r) => s + r.value, 0);
  if (rest > 0) slices.push({good: null, label: 'Others (' + (sorted.length - 11) + ')', value: rest, colour: '#8d8372'});
  const svg = el('svg', {viewBox: '0 0 220 220', role: 'img', 'aria-label': title});
  const legend = econH('div', {class: 'econ-pieleg'});
  const cx = 110, cy = 110, rad = 104;
  let a0 = -Math.PI / 2;
  for (const s of slices) {
    const frac = s.value / total, a1 = a0 + frac * Math.PI * 2;
    let d;
    if (frac > .9999) d = `M${cx - rad} ${cy}A${rad} ${rad} 0 1 1 ${cx + rad} ${cy}A${rad} ${rad} 0 1 1 ${cx - rad} ${cy}Z`;
    else {
      const x0 = cx + rad * Math.cos(a0), y0 = cy + rad * Math.sin(a0), x1 = cx + rad * Math.cos(a1), y1 = cy + rad * Math.sin(a1);
      d = `M${cx} ${cy}L${x0} ${y0}A${rad} ${rad} 0 ${frac > .5 ? 1 : 0} 1 ${x1} ${y1}Z`;
    }
    const path = el('path', {d, fill: s.colour, stroke: '#2A0F17', 'stroke-width': 1.2, class: 'econ-slice',
      tabindex: s.good ? 0 : -1, 'aria-label': `${s.label}: ${(frac * 100).toFixed(1)}%`});
    const tip = el('title'); tip.textContent = `${s.label}: £${econNum(s.value)} (${(frac * 100).toFixed(1)}%)`; path.append(tip);
    const open = () => econOpen('good', s.good);
    if (s.good) { path.onclick = open; path.onkeydown = e => { if (e.key === 'Enter') open(); }; }
    svg.append(path);
    const row = econH('button', {type: 'button', title: s.good ? 'Open ' + s.label : s.label},
      econH('i'), econH('span', {text: s.label}),
      econH('span', {class: 'v', text: `${(frac * 100).toFixed(1)}%  £${econNum(s.value)}`}));
    row.firstChild.style.background = s.colour;
    if (s.good) row.onclick = open; else row.style.cursor = 'default';
    row.onmouseenter = () => path.setAttribute('stroke', '#ffe4a0');
    row.onmouseleave = () => path.setAttribute('stroke', '#2A0F17');
    legend.append(row);
    a0 = a1;
  }
  body.append(svg, legend);
  if (note) box.append(econH('p', {class: 'econ-pienote', text: note}));
  return box;
}

function econCountryPage(tag) {
  const {rows, world} = econData(econ.date);
  const r = rows.find(x => x.tag === tag);
  const page = econH('div', {class: 'military-country-page econ-page'});
  const prev = econ.stack.length > 1 ? econ.stack[econ.stack.length - 2] : null;
  const header = econH('div', {class: 'military-country-header'}, econBack(prev ? 'Back' : 'All countries'),
    nationFlag(tag), econH('h2', {text: nameOf(tag), style: 'color:' + colourFor(tag)}),
    econH('span', {class: 'note', text: econ.date}),
    econH('button', {type: 'button', text: 'Country page →', onclick: () => openCountry(tag, econ.date)}));
  page.append(header);
  {
    const gov = econGovernment(tag, econ.date);
    const pc = ((DATA.facts[econ.date] || {})[tag] || {}).primary_culture;
    const bits = [gov ? `Government <b>${gov}</b>` : '', pc ? `primary culture <b>${cultureName(pc)}</b>` : ''].filter(Boolean);
    if (bits.length) { const sub = econH('div', {class: 'econ-sub'}); sub.innerHTML = bits.join(' &middot; '); page.append(sub); }
  }
  if (!r) {
    page.append(econH('p', {class: 'note', text: nameOf(tag) + ' has no economy recorded at this save.'}));
    return page;
  }
  const usdOn = econ.unit === 'usd';
  const pcRank = econPlaces(rows, usdOn ? 'gdppc' : 'pc').get(tag), wRank = econPlaces(rows, usdOn ? 'gdp' : 'output').get(tag);
  const strip = econH('div', {class: 'military-strength-strip econ-strip'},
    econTile('World rank', '#' + wRank + ' of ' + rows.length),
    ...(usdOn ? [
      econTile('Share of world GDP', r.gdpShare.toFixed(2) + '%'),
      econTile('GDP (estimated)', econMoney(r.gdp)),
      econTile('GDP per capita', econMoneyPc(r.gdppc)),
      econTile('Per capita rank', '#' + pcRank),
      econTile('Game output', econNum(r.output)),
    ] : [
      econTile('Share of world output', r.share.toFixed(2) + '%'),
      econTile('Output', econNum(r.output)),
      econTile('Output per capita', r.pc.toFixed(3)),
      econTile('Per capita rank', '#' + pcRank),
    ]),
    econTile('Prestige', econNum(r.prestige)),
    econTile('Treasury', econNum(r.treasury)),
    econTile('Daily income', econNum(r.income)),
    econTile('Daily expenses', econNum(r.expenses)),
    econTile('Daily balance', econSigned(r.balance), r.balance > 0 ? 'up' : r.balance < 0 ? 'down' : ''),
    econTile('Population', econNum(r.pop)),
    econTile('Literacy', r.literacy == null ? null : (r.literacy * 100).toFixed(1) + '%'),
    econTile('Technologies', econNum(r.techs)),
    econTile('Factories', econNum(r.factories)),
    econTile('Brigades · ships', econNum(r.brigades) + ' · ' + econNum(r.ships)));
  page.append(strip);

  const split = (label, v, colour, wv) => econH('div', {class: 'econ-splitrow'},
    econH('span', {text: label}), econH('span', {class: 'mono', text: `${usdOn ? econMoney(v * econData(econ.date).k) : econNum(v)} · ${r.output > 0 ? (v / r.output * 100).toFixed(1) : '0.0'}% · ${wv > 0 ? (v / wv * 100).toFixed(1) : '0.0'}% of world`}));
  const bar = econH('div', {class: 'econ-split', role: 'img', 'aria-label': 'Industrial versus agricultural share of output'});
  const bi = econH('span'), br = econH('span');
  const fi = r.output > 0 ? r.factory / r.output * 100 : 0;
  bi.style.width = fi + '%'; bi.style.background = '#E7C464'; br.style.width = (r.output > 0 ? 100 - fi : 0) + '%'; br.style.background = '#7FB069';
  bi.title = 'Industrial'; br.title = 'Agricultural';
  bar.append(bi, br);
  const comp = econSection('Output composition', bar,
    split('Industrial (factories)', r.factory, '#E7C464', world.factory),
    split('Agricultural (RGOs)', r.rgo, '#7FB069', world.rgo),
    econH('p', {class: 'note', text: usdOn
      ? `The estimate adds ${econMoney(r.gdpO)} for subsistence and services (${econMoneyPc(econData(econ.date).floor)} for each of its people), which makes its GDP per capita ${world.gdppc > 0 ? (r.gdppc / world.gdppc).toFixed(2) + '× the world average' : 'not comparable'}. Artisans made a further ${econMoney(r.gdpA)}, not counted.`
      : `Artisans made a further ${econNum(r.artisan)}; they are not counted in output. Output per capita is ${world.pc > 0 ? (r.pc / world.pc).toFixed(2) + '× the world average' : 'not comparable'}.`}));
  const budget = econSection('Budget', econDl([
    ['Daily income', econNum(r.income)], ['Daily expenses', econNum(r.expenses)],
    ['Daily balance', econSigned(r.balance), r.balance > 0 ? 'up' : r.balance < 0 ? 'down' : ''],
    ['Treasury', econNum(r.treasury)], ['Tax base', econNum(econSer(tag, 'tax_base', DATA.dates.indexOf(econ.date)))],
    ['Provinces', econNum(econSer(tag, 'provinces', DATA.dates.indexOf(econ.date)) || 0)]]));
  page.append(econH('div', {class: 'military-country-body'}, comp, budget));

  // goods
  const gdate = econGoodsDate(econ.date);
  const at = gdate ? (DATA.econ[gdate] || {})[tag] : null;
  if (at) {
    // Quantities at the world price of the save, good by good.
    const priced = (pick) => Object.keys(at).map(g => {
      const price = econPrice(g, gdate), q = pick(at[g]);
      return price != null && q > 0 ? {good: g, value: q * price} : null;
    }).filter(Boolean);
    const sold = priced(v => v[3] || 0), exported = priced(v => { const e = econExports(v[0], v[1]); return e == null ? 0 : e; });
    const pies = econH('div', {class: 'econ-pies'},
      econPie('Output by good', priced(v => v[0]), 'What the nation made, at the world price.'),
      sold.length ? econPie('Sold at home', sold, 'What its own people and factories bought from its production.') : null,
      econPie('Offered for export', exported, 'What it put up for the world market; blank where it shares another nation’s market.'));
    page.append(pies);
    page.append(econH('p', {class: 'note', text: 'Imports are not recorded per nation in a save, so there is no import chart. '
      + 'Values are quantity × the world price at ' + gdate + '.'}));
  }
  const goodsSec = econH('section', {class: 'econ-goods'}, econH('h2', {text: 'Goods'}));
  if (!at) {
    goodsSec.append(econH('p', {class: 'note', text: 'No per-good data was stored for this nation.'}));
  } else {
    const grows = Object.keys(at).filter(g => at[g][0] > 0 || at[g][2] > 0).map(g => {
      const [s, p, rg] = at[g];
      const ex = econExports(s, p);
      const price = econPrice(g, gdate), ws = econWorldSupply(g, gdate);
      return {good: g, name: gameName(g), supply: s, value: price != null ? s * price : null,
        exports: ex, exportShare: ex == null ? null : ex / s * 100,
        rgo: rg, worldShare: ws ? s / ws * 100 : null};
    });
    const state = {key: econ.cgKey, dir: econ.cgDir};
    const host = econH('div', {id: 'econcountrygoods'});
    const cols = [
      {key: 'name', label: 'Good', cell: x => econGoodCell(x.good)},
      {key: 'supply', label: 'Produced', num: true, fmt: econNum},
      {key: 'value', label: 'Value', num: true, fmt: econNum, title: 'Produced quantity times the world price'},
      {key: 'worldShare', label: 'Of world supply', num: true, fmt: v => v.toFixed(1) + '%'},
      {key: 'exports', label: 'Exports', num: true, fmt: econNum, title: 'Quantity the nation put up for the world market (its domestic supply pool)'},
      {key: 'exportShare', label: 'Exported share', num: true, fmt: v => v.toFixed(0) + '%'},
      {key: 'rgo', label: 'RGO output', num: true, fmt: v => v ? econNum(v) : '—'},
    ];
    const redraw = () => {
      econ.cgKey = state.key; econ.cgDir = state.dir;
      const sorted = [...grows].sort(econCmp(state.key, state.dir));
      const list = econ.cgAll ? sorted : sorted.slice(0, 15);
      econTable(host, cols, list, state, x => econOpen('good', x.good), redraw);
      if (grows.length > 15) host.append(econH('button', {type: 'button', id: 'econcgmore',
        text: econ.cgAll ? 'Show the top 15' : `Show all ${grows.length} goods`, onclick: () => { econ.cgAll = !econ.cgAll; redraw(); }}));
    };
    redraw();
    goodsSec.append(host, econH('p', {class: 'note', text:
      `Production and exports are read from the save at ${gdate}` + (gdate !== econ.date ? ' (the nearest save with goods detail)' : '') +
      '. Exports are the quantity offered to the world market, not what foreign buyers actually took; they are blank where the save only gives a shared market figure.'}));
  }
  page.append(goodsSec, econHistory(tag));
  return page;
}

function econGoodPage(good) {
  const date = econ.date, gdate = econGoodsDate(date);
  const page = econH('div', {class: 'military-country-page econ-page'});
  const dot = econH('i', {class: 'econ-dot big'}); dot.style.background = goodColour(good);
  const prev = econ.stack.length > 1 ? econ.stack[econ.stack.length - 2] : null;
  page.append(econH('div', {class: 'military-country-header'},
    econBack(prev ? 'Back' : 'All goods'), dot, econH('h2', {text: gameName(good)}),
    econH('span', {class: 'note', text: (DATA.categoryLabels[DATA.goodCategory[good]] || '') + ' · ' + date})));
  const price = econPrice(good, date), col = (DATA.prices || {})[good] || [];
  const first = col.find(v => typeof v === 'number');
  const base = (DATA.basePrices || {})[good];
  const supply = econWorldSupply(good, date);
  const by = gdate ? DATA.econ[gdate] : null;
  const prod = [];
  if (by) for (const tag in by) { const e = by[tag][good]; if (e && (e[0] > 0 || e[2] > 0)) prod.push({tag, name: nameOf(tag), supply: e[0], exports: econExports(e[0], e[1]), rgo: e[2]}); }
  const tot = prod.reduce((s, p) => s + p.supply, 0), totx = prod.reduce((s, p) => s + (p.exports || 0), 0);
  const pPrice = gdate ? econPrice(good, gdate) : price;
  prod.forEach(p => { p.share = tot > 0 ? p.supply / tot * 100 : null; p.value = pPrice != null ? p.supply * pPrice : null;
    p.exportShare = p.exports == null ? null : p.exports / p.supply * 100; });
  page.append(econH('div', {class: 'military-strength-strip econ-strip'},
    econTile('Price', price == null ? null : price.toFixed(2)),
    econTile('Base price', base == null ? null : Number(base).toFixed(2)),
    econTile('Since first reading', price != null && first ? ((price - first) / first * 100 >= 0 ? '+' : '') + ((price - first) / first * 100).toFixed(1) + '%' : null),
    econTile('World supply', supply == null ? null : econNum(supply)),
    econTile('World value', price != null && supply != null ? econNum(price * supply) : null),
    econTile('Producers', by ? String(prod.length) : null),
    econTile('Offered to market', by ? econNum(totx) : null),
    econTile('Top producer', prod.length ? [...prod].sort((a, b) => b.supply - a.supply)[0].name : null),
    econTile('Top producer share', prod.length ? Math.max(...prod.map(p => p.share || 0)).toFixed(1) + '%' : null)));

  // price history
  const svg = document.createElementNS(SVGNS, 'svg');
  svg.id = 'econpricechart'; svg.setAttribute('viewBox', '0 0 1000 460'); svg.setAttribute('role', 'img');
  svg.setAttribute('aria-label', gameName(good) + ' price over time');
  const readout = econH('div', {class: 'readout', id: 'econpricereadout'});
  page.append(econH('section', null, econH('h2', {text: 'Price history'}), econH('figure', null, svg, readout)));
  setTimeout(() => plot(svg, {
    series: [{name: gameName(good), colour: goodColour(good), pts: PD.map((d, i) => [PY[i], col[i]]).filter(p => typeof p[1] === 'number')}],
    xOf: pxOf, xTicks: yearTicks(pxMin, pxMax), hoverXs: PD.map((d, i) => ({v: PY[i], label: d})),
    fmt: v => v >= 10 ? v.toFixed(0) : v.toFixed(2), thin: true, zeroFloor: false, readout,
    idle: 'Hover the plot to read the price at a date.', emptyMsg: 'No price readings for this good.',
  }), 0);

  // producers
  const sec = econH('section', null, econH('h2', {text: 'Producers'}));
  if (!prod.length) {
    const s = (DATA.supply || {})[good], at = s && s[date];
    if (at) {
      const list = at.n.map(([tag, amt], k) => ({rank: k + 1, tag, name: nameOf(tag), supply: amt, share: at.t ? amt / at.t * 100 : null}));
      const cols = [
        {key: 'rank', label: '#', num: true}, {key: 'name', label: 'Nation', cell: x => econNationCell(x.tag)},
        {key: 'supply', label: 'Produced', num: true, fmt: econNum}, {key: 'share', label: 'Of world supply', num: true, fmt: v => v.toFixed(1) + '%'}];
      const host = econH('div'); const st = {key: 'supply', dir: -1};
      const draw = () => econTable(host, cols, list, st, x => econOpen('country', x.tag), draw);
      draw(); sec.append(host, econH('p', {class: 'note', text: 'Only the largest producers are stored for this save.'}));
    } else sec.append(econH('p', {class: 'note', text: 'Nobody is recorded producing this good at this save.'}));
  } else {
    prod.sort((a, b) => b.supply - a.supply).forEach((p, k) => { p.rank = k + 1; });
    const cols = [
      {key: 'rank', label: '#', num: true},
      {key: 'name', label: 'Nation', cell: x => econNationCell(x.tag)},
      {key: 'supply', label: 'Produced', num: true, fmt: econNum},
      {key: 'share', label: 'Share', num: true, fmt: v => v.toFixed(1) + '%'},
      {key: 'value', label: 'Value', num: true, fmt: econNum},
      {key: 'exports', label: 'Exports', num: true, fmt: econNum},
      {key: 'exportShare', label: 'Exported share', num: true, fmt: v => v.toFixed(0) + '%'},
      {key: 'rgo', label: 'RGO output', num: true, fmt: v => v ? econNum(v) : '—'},
    ];
    const host = econH('div', {id: 'econproducers'}); const st = {key: econ.pKey, dir: econ.pDir};
    const draw = () => {
      econ.pKey = st.key; econ.pDir = st.dir;
      const sorted = [...prod].sort(econCmp(st.key, st.dir));
      econTable(host, cols, econ.pAll ? sorted : sorted.slice(0, 25), st, x => econOpen('country', x.tag), draw);
      if (prod.length > 25) host.append(econH('button', {type: 'button', id: 'econpmore',
        text: econ.pAll ? 'Show the top 25' : `Show all ${prod.length} producers`, onclick: () => { econ.pAll = !econ.pAll; draw(); }}));
    };
    draw();
    sec.append(host, econH('p', {class: 'note', text: `Read from the save at ${gdate}` + (gdate !== date ? ' (the nearest save with goods detail)' : '') + '.'}));
  }
  page.append(sec);
  return page;
}

/* ---------- wiring ---------- */
function econRender() {
  const top = econ.stack[econ.stack.length - 1] || null;
  document.getElementById('econ-browse').hidden = !!top;
  const detail = document.getElementById('econ-detail');
  detail.hidden = !top;
  document.getElementById('econdate').textContent = econ.date;
  document.querySelectorAll('#econmodes button').forEach(b => b.setAttribute('aria-pressed', b.dataset.mode === econ.mode));
  econSyncToolbar();
  document.getElementById('econ-countries').hidden = econ.mode !== 'countries';
  document.getElementById('econ-goods').hidden = econ.mode !== 'goods';
  document.getElementById('econ-countryonly').hidden = econ.mode !== 'countries';
  if (top) {
    detail.replaceChildren(top.kind === 'country' ? econCountryPage(top.id) : econGoodPage(top.id));
  } else if (econ.mode === 'countries') econDrawCountries(); else econDrawGoods();
}
function econInit() {
  const sel = document.getElementById('econsave');
  DATA.dates.forEach(d => sel.append(econH('option', {value: d, text: d})));
  sel.value = econ.date;
  sel.onchange = () => { econ.date = sel.value; econ.page = 0; econRender(); };
  const search = document.getElementById('econsearch');
  search.oninput = () => { econ.q = search.value; econ.page = 0; econRender(); };
  document.querySelectorAll('#econmodes button').forEach(b => b.onclick = () => {
    econ.mode = b.dataset.mode; econ.q = ''; search.value = ''; econ.stack = []; econRender();
  });
  document.querySelectorAll('#econviews button').forEach(b => b.onclick = () => { econ.view = b.dataset.view; econDrawCountries(); });
  document.querySelectorAll('#econunits button').forEach(b => b.onclick = () => {
    econ.unit = b.dataset.unit; econSavePrefs(); econDrawColMenu(); econRender();
  });
  document.querySelectorAll('#econlabels button').forEach(b => b.onclick = () => { econ.labels = b.dataset.labels; econSavePrefs(); econDrawCountries(); });
  document.getElementById('econmetric').onchange = e => { econ.key = e.target.value; econ.dir = -1; econ.page = 0; econDrawCountries(); };
  const size = document.getElementById('econsize');
  size.value = String(econ.size);
  size.onchange = () => { econ.size = Number(size.value); econ.page = 0; econSavePrefs(); econDrawCountries(); };
  econDrawColMenu();
  econRender();
}

/* =============== TABS =============== */
{
  const root = document.documentElement, btn = document.getElementById('themebtn');
  const sync = () => { const on = root.classList.contains('classic'); btn.setAttribute('aria-pressed', on); btn.textContent = on ? 'Modern look' : 'Classic look'; };
  btn.onclick = () => {
    root.classList.toggle('classic');
    try { localStorage.setItem('classicLook', root.classList.contains('classic') ? '1' : '0'); } catch (e) {}
    sync();
  };
  sync();
}
const tabs = [...document.querySelectorAll('.tab')];
function selectTab(id) {
  if (id !== 'tab-nations') mapStopPlay();
  tabs.forEach(t => {
    const on = t.id === id;
    t.setAttribute('aria-selected', on);
    document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
  });
  if (typeof navSync === 'function') navSync(id);
  if (id === 'tab-chronicle' && typeof chShow === 'function') chShow();
  if (id === 'tab-webmap' && typeof wmShow === 'function') wmShow();
}
tabs.forEach((t, i) => {
  t.onclick = () => selectTab(t.id);
  t.onkeydown = e => {
    const d = e.key === 'ArrowRight' ? 1 : e.key === 'ArrowLeft' ? -1 : 0;
    if (!d) return;
    e.preventDefault();
    // Past the ones that have taken themselves off the row. Arrowing onto a
    // tab that is not there selects a panel nobody can see their way back
    // from.
    let at = i;
    for (let n = 0; n < tabs.length; n++) {
      at = (at + d + tabs.length) % tabs.length;
      if (!tabs[at].hidden && !tabs[at].classList.contains('off')) break;
    }
    const next = tabs[at];
    next.focus(); selectTab(next.id);
  };
});

/* =============== MILITARY: rankings, commanders, technology =============== */
/* Everything here is read from what the report already holds: the stacks drawn on the map (real strength, not
   brigades x 3000), the per-save facts, the fleets, the tech tree and the battle records of the wars. */
const MK_MEN = (MAP && MAP.regimentSize) || 3000;          // men in a brigade at full strength
const mkInt = v => v == null ? '—' : Math.round(v).toLocaleString('en-US');
const mkPct = (v, d = 1) => v == null ? '—' : v.toFixed(d) + '%';
const mkOne = v => v == null ? '—' : v.toFixed(1);
const mkId = id => document.getElementById(id);
const mkFlagBox = tag => { const b = econH('span', {class: 'mk-flag'}); b.append(nationFlag(tag)); return b; };

/* Men under arms by nation at one save: {tag: {men, brigades, types: {type: men}}}. A headcount is multiplied
   like the population is (one game pop = POP_SCALE people), so a soldier share compares like with like. */
const mkArmyCache = new Map();
function mkArmy(date) {
  if (mkArmyCache.has(date)) return mkArmyCache.get(date);
  const out = new Map(), at = MAP && MAP.armies && MAP.armies[date];
  if (at) for (const prov in at) for (const a of at[prov]) {
    const tag = MAP.tags[a[0]]; if (!tag) continue;
    let o = out.get(tag); if (!o) out.set(tag, o = {men: 0, brigades: 0, types: {}});
    o.men += a[3] * POP_SCALE; o.brigades += a[1];
    if (a[4]) for (const part of String(a[4]).split(';')) {
      const [t, n] = part.split(':'); if (t) o.types[t] = (o.types[t] || 0) + (+n || 0) * POP_SCALE;
    }
  }
  mkArmyCache.set(date, out); return out;
}

/* One row per nation that exists at the save. */
const mkRowCache = new Map();
function mkRows(date) {
  if (mkRowCache.has(date)) return mkRowCache.get(date);
  const facts = DATA.facts[date] || {}, army = mkArmy(date), haveMap = army.size > 0;
  const rows = tagsAt(date).map(tag => {
    const f = facts[tag] || {}, a = army.get(tag);
    const brigades = f.brigades || 0, pop = f.total_pop || 0;
    const full = MK_MEN * POP_SCALE;
    let men, types;
    if (haveMap) { men = a ? a.men : 0; types = a ? a.types : {}; }
    else {                                                 // no map in this report: brigades at full strength
      men = brigades * full; types = {};
      const b = (DATA.brigades[tag] || {})[date] || {};
      for (const t in b) types[t] = b[t] * full;
    }
    const counts = (DATA.ships[tag] || {})[date] || {};
    const ships = Object.values(counts).reduce((s, n) => s + n, 0);
    const stats = navalStats(tag, date);
    const known = !!stats && Object.keys(counts).every(t => stats[t]);
    const potential = ((f.brigade_cap || 0) + (f.mobilization_brigades || 0)) * full;
    return {
      tag, name: nameOf(tag, date), pop, men, types, brigades,
      strength: haveMap && brigades > 0 ? Math.min(100, men / (brigades * full) * 100) : null,
      pool: f.mobilization_pool == null ? null : f.mobilization_pool,
      potential: potential || null,
      per1000: pop > 0 ? men / pop * 1000 : null,
      poolShare: pop > 0 && f.mobilization_pool != null ? f.mobilization_pool / pop * 100 : null,
      armyTechs: f.army_techs == null ? null : f.army_techs,
      navyTechs: f.navy_techs == null ? null : f.navy_techs,
      counts, ships,
      heavy: stats ? Object.keys(counts).reduce((s, t) => s + (stats[t] && stats[t].heavy ? counts[t] : 0), 0) : null,
      power: known && ships ? fleetPower([tag], date, false, true) : (ships ? null : 0),
      design: known && ships ? fleetPower([tag], date, false, false) : (ships ? null : 0),
      shipsPerM: pop > 0 ? ships / (pop / 1e6) : null,
      bases: econSer(tag, 'naval_base_levels', ctIdx(date)),
      mobilised: !!f.is_mobilized,
    };
  });
  mkRowCache.set(date, {rows, haveMap});
  return mkRowCache.get(date);
}
/* the place of each nation by one figure, 1 = most, equal figures sharing a place */
function mkPlaces(rows, key) { return econPlaces(rows, key); }

const mk = {view: 'ledger', branch: 'army', chart: 'bars', metric: 'men', share: false, q: '', st: {key: 'men', dir: -1}, last: {key: 'men', dir: -1}};
const MK_METRICS = {
  army: [['men', 'Active soldiers', mkInt], ['brigades', 'Fielded brigades', mkInt], ['per1000', 'Soldiers per 1,000 people', mkOne],
    ['pool', 'Mobilizable population', mkInt], ['poolShare', 'Mobilizable share of population', v => mkPct(v)],
    ['potential', 'Potential soldiers (estimate)', mkInt], ['strength', 'Average brigade strength', v => mkPct(v, 0)], ['armyTechs', 'Army technologies', mkInt]],
  navy: [['ships', 'Ships', mkInt], ['power', 'Fleet power (current)', fmtPower], ['design', 'Fleet power (full strength)', fmtPower],
    ['heavy', 'Heavy hulls', mkInt], ['shipsPerM', 'Ships per million people', mkOne], ['bases', 'Naval base levels', mkInt], ['navyTechs', 'Naval technologies', mkInt]],
};
const MK_PERHEAD = new Set(['per1000', 'poolShare', 'shipsPerM']);
const mkMetric = () => (MK_METRICS[mk.branch].find(m => m[0] === mk.metric) || MK_METRICS[mk.branch][0]);
const mkTypes = () => mk.branch === 'army' ? DATA.regimentTypes : DATA.shipTypes;
const mkTypeColour = t => seriesColour(mkTypes().indexOf(t));

function mkSetView(v) {
  mk.view = v;
  document.querySelectorAll('#mkviews button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === v));
  mkId('miloverview').hidden = v !== 'ledger';
  mkId('mkrank').hidden = v !== 'rank';
  mkId('mkcmd').hidden = v !== 'cmd';
  mkId('mktech').hidden = v !== 'tech';
  if (v === 'rank') mkRankDraw(); else if (v === 'cmd') mkCmdDraw(); else if (v === 'tech') mkTechDraw();
}

/* ---------- rankings ---------- */
function mkCols() {
  const num = (key, label, fmt, title) => ({key, label, num: true, fmt, title});
  const head = [{key: 'rank', label: '#', num: true, fmt: v => String(v), title: 'Place among all nations by the column the table is sorted on, largest first. Click to reverse the order.'},
    {key: 'name', label: 'Nation', cell: r => econNationCell(r.tag)}];
  return mk.branch === 'army' ? [...head,
    num('men', 'Active soldiers', mkInt, 'Men in the army stacks at their real strength'),
    num('brigades', 'Brigades', mkInt),
    num('strength', 'Avg strength', v => mkPct(v, 0), 'Men in the field against full-strength brigades'),
    num('pool', 'Mobilizable pop.', mkInt, 'People who could be called up'),
    num('potential', 'Potential soldiers', mkInt, 'Professional brigade cap plus mobilization ceiling, at full strength'),
    num('per1000', 'Soldiers per 1,000', mkOne, 'Active soldiers per thousand people (army-to-population ratio)'),
    num('poolShare', 'Mobilizable share', v => mkPct(v), 'Mobilizable population as a share of all people'),
    num('armyTechs', 'Army techs', mkInt)]
  : [...head,
    num('ships', 'Ships', mkInt), num('heavy', 'Heavy hulls', mkInt),
    num('power', 'Fleet power', fmtPower, 'Current estimate: gun power x hull, at the fleet’s strength'),
    num('design', 'Full-strength power', fmtPower),
    num('shipsPerM', 'Ships per million', mkOne), num('bases', 'Naval base levels', mkInt), num('navyTechs', 'Naval techs', mkInt)];
}

function mkBars(svg, items, fmt, open) {
  svg.textContent = '';
  const rowH = 28, X0 = 318, MAXW = 500, peak = items[0].value;
  svg.setAttribute('viewBox', `0 0 1000 ${items.length * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: 0, role: 'link', 'aria-label': `${r.name}: ${fmt(r.value)}`});
    svg.append(g);
    const tt = el('title'); tt.textContent = `${r.name}: ${fmt(r.value)}`; g.append(tt);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    const src = flagSrc(r.tag, r.date);
    if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
    else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
    const nm = el('text', {x: 70, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.name; g.append(nm);
    econFit(nm, X0 - 70 - 12, 13);
    const w = Math.max(1, r.value / peak * MAXW);
    g.append(el('rect', {x: X0, y: y + 3, width: w, height: 18, fill: colourFor(r.tag), opacity: .9}));
    const v = el('text', {x: X0 + w + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'});
    v.textContent = fmt(r.value) + (r.side ? ' · ' + r.side : ''); g.append(v);
    g.onclick = () => open(r.tag); g.onkeydown = e => { if (e.key === 'Enter') open(r.tag); };
  });
}
function mkStack(svg, items, keys, share, open) {
  svg.textContent = '';
  const rowH = 28, X0 = 318, MAXW = 500, peak = Math.max(...items.map(r => r.total));
  svg.setAttribute('viewBox', `0 0 1000 ${items.length * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: 0, role: 'link', 'aria-label': r.name}); svg.append(g);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    const src = flagSrc(r.tag, r.date);
    if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
    else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
    const nm = el('text', {x: 70, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.name; g.append(nm);
    econFit(nm, X0 - 70 - 12, 13);
    const scale = share ? MAXW / r.total : MAXW / peak;
    let x = X0;
    keys.forEach(t => {
      const v = r.parts[t]; if (!(v > 0)) return;
      const w = v * scale;
      const seg = el('rect', {x, y: y + 3, width: Math.max(.5, w), height: 18, fill: mkTypeColour(t)});
      const tt = el('title'); tt.textContent = `${r.name} · ${gameName(t)}: ${mkInt(v)} (${(v / r.total * 100).toFixed(1)}%)`; seg.append(tt);
      g.append(seg); x += w;
    });
    const lead = keys.reduce((m, t) => (r.parts[t] || 0) > (r.parts[m] || 0) ? t : m, keys[0]);
    const lab = el('text', {x: x + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'});
    lab.textContent = mkInt(r.total) + (share ? ' · ' + gameName(lead) + ' ' + Math.round(r.parts[lead] / r.total * 100) + '%' : '');
    g.append(lab);
    g.onclick = () => open(r.tag); g.onkeydown = e => { if (e.key === 'Enter') open(r.tag); };
  });
}

function mkRankDraw() {
  const date = mkId('rksave').value, army = mk.branch === 'army';
  const {rows, haveMap} = mkRows(date);
  const open = tag => openCountry(tag, date);
  // toolbar
  document.querySelectorAll('#rkbranch button').forEach(b => b.setAttribute('aria-pressed', b.dataset.b === mk.branch));
  document.querySelectorAll('#rkchart button').forEach(b => b.setAttribute('aria-pressed', b.dataset.c === mk.chart));
  document.querySelectorAll('#rkshare button').forEach(b => b.setAttribute('aria-pressed', (b.dataset.s === 'share') === mk.share));
  const sel = mkId('rkmetric');
  if (sel.dataset.branch !== mk.branch) {
    sel.replaceChildren(...MK_METRICS[mk.branch].map(m => new Option(m[1], m[0])));
    sel.dataset.branch = mk.branch;
    if (!MK_METRICS[mk.branch].some(m => m[0] === mk.metric)) mk.metric = MK_METRICS[mk.branch][0][0];
  }
  sel.value = mk.metric;
  sel.hidden = mk.chart !== 'bars'; mkId('rkshare').hidden = mk.chart !== 'comp';
  // the world in one line
  const world = rows.reduce((w, r) => { w.men += r.men; w.brigades += r.brigades; w.ships += r.ships; w.heavy += r.heavy || 0;
    w.pop += r.pop; w.pool += r.pool || 0; if (r.men > 0) w.armies++; if (r.ships > 0) w.fleets++; return w; },
    {men: 0, brigades: 0, ships: 0, heavy: 0, pop: 0, pool: 0, armies: 0, fleets: 0});
  const top = [...rows].sort((a, b) => army ? b.men - a.men : (b.power || 0) - (a.power || 0))[0];
  const strip = mkId('rkstrip'); strip.replaceChildren(...(army ? [
    econTile('Soldiers under arms', mkInt(world.men)), econTile('Brigades', mkInt(world.brigades)),
    econTile('Soldiers per 1,000 people', mkOne(world.pop > 0 ? world.men / world.pop * 1000 : null)),
    econTile('Mobilizable population', mkInt(world.pool)), econTile('Largest army', top && top.men > 0 ? top.name : null)]
    : [econTile('Ships afloat', mkInt(world.ships)), econTile('Heavy hulls', mkInt(world.heavy)),
    econTile('Nations with a fleet', mkInt(world.fleets)), econTile('Fleet power, all nations', fmtPower(rows.reduce((s, r) => s + (r.power || 0), 0))),
    econTile('Strongest fleet', top && top.power > 0 ? top.name : null)]));
  // the chart
  const svg = mkId('rkchartsvg'), legend = mkId('rklegend'), note = mkId('rknote');
  legend.replaceChildren();
  if (mk.chart === 'bars') {
    const m = mkMetric(), key = m[0], fmt = m[2];
    let list = rows.filter(r => r[key] > 0);
    const left = MK_PERHEAD.has(key) ? list.filter(r => r.pop < 250000).length : 0;
    if (MK_PERHEAD.has(key)) list = list.filter(r => r.pop >= 250000);
    list = list.sort((a, b) => b[key] - a[key]).slice(0, 25).map(r => ({tag: r.tag, name: r.name, value: r[key], date}));
    if (!list.length) { svg.textContent = ''; svg.setAttribute('viewBox', '0 0 1000 80'); const t = el('text', {x: 500, y: 44, 'text-anchor': 'middle', class: 'ct-dim', 'font-size': 14}); t.textContent = 'Nothing to chart at this save.'; svg.append(t); }
    else mkBars(svg, list, fmt, open);
    note.textContent = `${m[1]}, the largest 25. Click a bar to open the nation.` + (left ? ` ${left} nation${left === 1 ? '' : 's'} under 250,000 people left out of a per-person figure.` : '')
      + (army && !haveMap ? ' This report has no map, so soldiers are brigades at full strength.' : '');
  } else {
    const keys = mkTypes().filter(t => rows.some(r => (army ? r.types[t] : r.counts[t]) > 0));
    const items = rows.map(r => {
      const parts = {}; let total = 0;
      for (const t of keys) { const v = (army ? r.types[t] : r.counts[t]) || 0; if (v > 0) { parts[t] = v; total += v; } }
      return {tag: r.tag, name: r.name, parts, total, date};
    }).filter(r => r.total > 0).sort((a, b) => b.total - a.total).slice(0, 18);
    keys.sort((a, b) => rows.reduce((s, r) => s + ((army ? r.types[b] : r.counts[b]) || 0) - ((army ? r.types[a] : r.counts[a]) || 0), 0));
    if (items.length) mkStack(svg, items, keys, mk.share, open); else svg.textContent = '';
    keys.forEach(t => {
      const tot = rows.reduce((s, r) => s + ((army ? r.types[t] : r.counts[t]) || 0), 0);
      const chip = econH('span', {class: 'mk-chip'}, econH('i'), econH('span', {text: `${gameName(t)} · ${mkInt(tot)}`}));
      chip.firstChild.style.background = mkTypeColour(t); legend.append(chip);
    });
    note.textContent = (army ? 'Soldiers' : 'Ships') + ' by ' + (army ? 'unit' : 'hull') + ' type, the 18 largest ' + (army ? 'armies' : 'fleets')
      + (mk.share ? ', each drawn full width to show its mix. ' : ', drawn to a common scale. ') + 'The legend shows world totals.';
  }
  // the table
  const rank = new Map(), basisKey = (() => { const c = mkCols().find(c => c.key === mk.st.key); return c && c.num && c.key !== 'rank' ? c.key : (army ? 'men' : 'ships'); })();
  const q = mk.q.trim().toLowerCase();
  const shown = rows.filter(r => !q || r.name.toLowerCase().includes(q) || r.tag.toLowerCase().includes(q));
  const places = mkPlaces(rows, basisKey);
  shown.forEach(r => { r.rank = places.get(r.tag) || null; });
  rows.forEach(r => { if (!shown.includes(r)) r.rank = places.get(r.tag) || null; });
  econTable(mkId('rktable'), mkCols(), shown, mk.st, r => open(r.tag), () => {
    if (mk.st.key === 'rank') { mk.st.key = mk.last.key; mk.st.dir = -mk.last.dir; }
    mk.last = {key: mk.st.key, dir: mk.st.dir}; mkRankDraw();
  });
  mkId('rkfoot').textContent = army
    ? 'Soldiers are counted in people, the way the population is (one game pop is ' + POP_SCALE + ' people), at the strength the stacks really have, so a half-strength brigade counts as half. '
      + 'Mobilizable population is everyone who could be called up; potential soldiers are the professional cap plus the mobilization ceiling, in brigades of ' + mkInt(MK_MEN * POP_SCALE) + '. '
      + 'Ratios divide by total population; the chart leaves out nations under 250,000 people for a per-person figure, the table keeps them. Equal figures share a place.'
    : 'Fleet power is gun power times hull over (1 − evasion), summed over every hull and weighted by the fleet’s strength and experience; it needs the mod’s unit files, and is blank without them. Heavy hulls are ironclads and bigger.';
}

/* ---------- commanders ---------- */
const mkDK = s => { const p = String(s || '').split('.').map(Number); return (p[0] || 0) * 10000 + (p[1] || 0) * 100 + (p[2] || 0); };
const mkUnits = s => String(s || '').split(';').reduce((n, p) => n + (+p.split(':')[1] || 0), 0);
const mkCmd = {branch: 'land', q: '', open: null, st: {key: 'battles', dir: -1}, last: {key: 'battles', dir: -1}};
/* Every named commander in the battle records up to a save. The saves list only the battles of each war, so this is
   who has led an army into one, not the whole officer corps. */
function mkCommanders(cut) {
  const cutK = mkDK(cut), map = new Map();
  for (const w of (DATA.wars || [])) for (const b of (w.battles || [])) {
    if (!b.date || mkDK(b.date) > cutK) continue;
    for (const att of [true, false]) {
      const mine = att ? b.a : b.d, foe = att ? b.d : b.a;
      if (!mine || !mine[1]) continue;
      const key = mine[0] + '|' + mine[1] + '|' + (b.sea ? 1 : 0);
      let c = map.get(key);
      if (!c) map.set(key, c = {key, tag: mine[0], name: mine[1], sea: !!b.sea, battles: 0, wins: 0, lost: 0, inflicted: 0, men: 0, first: b.date, last: b.date, list: []});
      const won = att ? !!b.won : !b.won, force = mkUnits(mine[3]);
      c.battles++; if (won) c.wins++;
      c.lost += mine[2] || 0; c.inflicted += foe ? (foe[2] || 0) : 0; c.men += force;
      if (mkDK(b.date) < mkDK(c.first)) c.first = b.date;
      if (mkDK(b.date) > mkDK(c.last)) c.last = b.date;
      c.list.push({date: b.date, war: w.name, place: b.name, foe: foe ? foe[0] : '', foeLeader: foe ? foe[1] : '', won, force, lost: mine[2] || 0, inflicted: foe ? (foe[2] || 0) : 0});
    }
  }
  const out = [...map.values()];
  out.forEach(c => { c.rate = c.wins / c.battles * 100; c.avg = c.men / c.battles; c.ratio = c.lost > 0 ? c.inflicted / c.lost : null; c.list.sort((a, b) => mkDK(b.date) - mkDK(a.date)); });
  return out;
}
function mkCmdDraw() {
  const date = mkId('cmsave').value, sea = mkCmd.branch === 'sea';
  document.querySelectorAll('#cmbranch button').forEach(b => b.setAttribute('aria-pressed', b.dataset.b === mkCmd.branch));
  const all = mkCommanders(date).filter(c => c.sea === sea);
  const tsel = mkId('cmtag');
  const tags = [...new Set(all.map(c => c.tag))].sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  const keep = tsel.value;
  tsel.replaceChildren(new Option('All nations', ''), ...tags.map(t => new Option(nameOf(t, date) + ' (' + t + ')', t)));
  tsel.value = tags.includes(keep) ? keep : '';
  const q = mkCmd.q.trim().toLowerCase();
  const rows = all.filter(c => (!tsel.value || c.tag === tsel.value) && (!q || c.name.toLowerCase().includes(q)));
  const best = [...rows].filter(c => c.battles >= 3).sort((a, b) => b.rate - a.rate || b.battles - a.battles)[0];
  const busiest = [...rows].sort((a, b) => b.battles - a.battles)[0], deadliest = [...rows].sort((a, b) => b.inflicted - a.inflicted)[0];
  mkId('cmstrip').replaceChildren(
    econTile(sea ? 'Admirals on record' : 'Generals on record', mkInt(rows.length)),
    econTile('Battles led', mkInt(rows.reduce((s, c) => s + c.battles, 0))),
    econTile('Most battles', busiest ? busiest.name + ' · ' + busiest.battles : null),
    econTile('Best record (3+ battles)', best ? best.name + ' · ' + best.rate.toFixed(0) + '%' : null),
    econTile(sea ? 'Most ships sunk' : 'Most enemy casualties', deadliest ? deadliest.name + ' · ' + mkInt(deadliest.inflicted) : null));
  const unit = sea ? 'ships' : 'men';
  const cols = [
    {key: 'rank', label: '#', num: true, fmt: String, title: 'Place by the column the table is sorted on. Click to reverse.'},
    {key: 'name', label: sea ? 'Admiral' : 'General'},
    {key: 'tag', label: 'Nation', cell: c => econNationCell(c.tag)},
    {key: 'battles', label: 'Battles', num: true, fmt: mkInt}, {key: 'wins', label: 'Won', num: true, fmt: mkInt},
    {key: 'rate', label: 'Win rate', num: true, fmt: v => mkPct(v, 0)},
    {key: 'avg', label: 'Avg ' + unit + ' led', num: true, fmt: mkInt, title: 'Average size of the force he commanded, as the game counts it'},
    {key: 'lost', label: sea ? 'Ships lost' : 'Own casualties', num: true, fmt: mkInt},
    {key: 'inflicted', label: sea ? 'Enemy ships lost' : 'Enemy casualties', num: true, fmt: mkInt},
    {key: 'ratio', label: 'Inflicted : suffered', num: true, fmt: v => v.toFixed(2)},
    {key: 'last', label: 'Last battle', fmt: s => s, cell: c => document.createTextNode(c.last)}];
  const basis = (() => { const c = cols.find(c => c.key === mkCmd.st.key); return c && c.num && c.key !== 'rank' ? c.key : 'battles'; })();
  // econPlaces keys by nation, and a nation has many commanders, so work the places out here
  const sorted = [...rows].sort((a, b) => b[basis] - a[basis]); let place = 0, prev = null;
  sorted.forEach((c, k) => { if (c[basis] !== prev) { place = k + 1; prev = c[basis]; } c.rank = place; });
  econTable(mkId('cmtable'), cols, rows, mkCmd.st, c => { mkCmd.open = mkCmd.open === c.key ? null : c.key; mkCmdDraw(); }, () => {
    if (mkCmd.st.key === 'rank') { mkCmd.st.key = mkCmd.last.key; mkCmd.st.dir = -mkCmd.last.dir; }
    mkCmd.last = {key: mkCmd.st.key, dir: mkCmd.st.dir}; mkCmdDraw();
  });
  const det = mkId('cmdetail'); det.replaceChildren();
  const c = rows.find(x => x.key === mkCmd.open);
  if (c) {
    const head = econH('div', {class: 'military-country-header'}, nationFlag(c.tag), econH('h2', {text: c.name}),
      econH('span', {class: 'note', text: nameOf(c.tag, date) + ' · ' + c.first + ' – ' + c.last}),
      econH('button', {type: 'button', text: nameOf(c.tag, date) + ' →', onclick: () => openCountry(c.tag, date)}));
    head.querySelector('h2').style.color = colourFor(c.tag);
    const tbl = econH('table', {class: 'strength-ledger econ-ledger'});
    tbl.append(econH('thead', null, econH('tr', null, ...['Date', 'War', 'Battle', 'Against', 'Result', sea ? 'Ships led' : 'Men led', sea ? 'Lost' : 'Casualties', 'Enemy lost']
      .map((h, i) => econH('th', {text: h, class: i > 4 ? 'num' : ''})))));
    const body = econH('tbody');
    c.list.forEach(b => body.append(econH('tr', null,
      econH('td', {text: b.date}), econH('td', {text: b.war}), econH('td', {text: b.place || '—'}),
      econH('td', {text: (b.foe ? nameOf(b.foe, b.date) : '—') + (b.foeLeader ? ' · ' + b.foeLeader : '')}),
      econH('td', {text: b.won ? 'Victory' : 'Defeat', class: b.won ? 'up' : 'down'}),
      econH('td', {class: 'num', text: mkInt(b.force)}), econH('td', {class: 'num', text: mkInt(b.lost)}), econH('td', {class: 'num', text: mkInt(b.inflicted)}))));
    tbl.append(body);
    det.append(econH('div', {class: 'military-country-page'}, head, econH('div', {class: 'tablewrap econ-wrap'}, tbl)));
  }
  mkId('cmfoot').textContent = 'Click a commander for the battles behind the row. These are the commanders who appear in the war records of the saves, '
    + 'so a general who never fought a recorded battle is not listed, and battles are counted once per side. Figures are the game’s own men and ships, as on the Wars tab, '
    + 'and are not multiplied for population scale. A battle with no named commander is left out.';
}

/* ---------- military technology ---------- */
const mkTech = {area: 'army', tags: []};
const mkFirstCache = new Map();
/* the first save in which each tech shows up for a nation: when it was learned, to within a save */
function mkTechFirst(tag) {
  if (mkFirstCache.has(tag)) return mkFirstCache.get(tag);
  const seen = new Map(), by = DATA.techsBy[tag] || {};
  for (const d of DATA.dates) for (const i of (by[d] || [])) if (!seen.has(i)) seen.set(i, d);
  mkFirstCache.set(tag, seen); return seen;
}
const mkTechKeyIdx = new Map((DATA.techOrder || []).map((k, i) => [k, i]));
function mkTechGroups(area) {
  const tree = TECH && TECH.tree && TECH.tree[area] || [];
  // only techs some save has seen: the tree also lists the 1900s ones nobody in a campaign of this span reaches
  return tree.map(g => {
    const techs = g.techs.filter(t => mkTechKeyIdx.has(t.key));
    const label = techs.length ? (DATA.techMeta[mkTechKeyIdx.get(techs[0].key)] || [])[1] : null;
    return {label: label || gameName(g.area), techs};
  }).filter(g => g.techs.length);
}
const mkNumFx = v => { const n = parseFloat(v); return Number.isFinite(n) && /^[-+]?[0-9.]+%?$/.test(String(v).trim()) ? n : null; };
function mkTechDraw() {
  const date = mkId('tcsave').value, area = mkTech.area, tags = mkTech.tags.filter(t => tagsAt(date).includes(t));
  document.querySelectorAll('#tcbranch button').forEach(b => b.setAttribute('aria-pressed', b.dataset.b === area));
  const sum = mkId('tcsummary'), mat = mkId('tcmatrix'); sum.replaceChildren(); mat.replaceChildren();
  if (!TECH) { sum.append(econH('p', {class: 'note', text: 'This report has no technology tree.'})); return; }
  if (!tags.length) { sum.append(econH('p', {class: 'note', text: 'Pick two or more nations to compare.'})); return; }
  const groups = mkTechGroups(area), have = new Map(tags.map(t => [t, techResearched(t, date)]));
  const headRow = () => econH('tr', null, econH('th', {text: ''}), ...tags.map(t => { const th = econH('th', {class: 'num'}, econNationCell(t)); th.firstChild.onclick = () => openCountry(t, date); return th; }));
  // group totals
  const total = groups.reduce((s, g) => s + g.techs.length, 0);
  const t1 = econH('table', {class: 'strength-ledger econ-ledger mk-tech'});
  t1.append(econH('thead', null, headRow()));
  const b1 = econH('tbody');
  groups.forEach(g => b1.append(econH('tr', null, econH('td', {text: g.label}), ...tags.map(t => {
    const n = g.techs.filter(x => have.get(t).has(x.key)).length;
    const td = econH('td', {class: 'num'}, econH('span', {class: 'mk-meter'}, econH('i')), econH('b', {text: n + '/' + g.techs.length}));
    td.querySelector('i').style.width = (n / g.techs.length * 100) + '%'; return td; }))));
  const all = econH('tr', {class: 'mk-total'}, econH('td', {text: area === 'army' ? 'Army technologies' : 'Naval technologies'}),
    ...tags.map(t => { const n = groups.reduce((s, g) => s + g.techs.filter(x => have.get(t).has(x.key)).length, 0); return econH('td', {class: 'num', text: n + '/' + total}); }));
  b1.append(all); t1.append(b1);
  // what the researched techs add up to
  const fx = new Map(), unlocks = new Map(tags.map(t => [t, []]));
  const sums = new Map(tags.map(t => [t, new Map()]));
  groups.forEach(g => g.techs.forEach(x => (x.effects || []).forEach(([label, value]) => {
    const n = mkNumFx(value);
    if (n == null) { if (/^(Activate|Unit)/.test(label)) tags.forEach(t => { if (have.get(t).has(x.key)) unlocks.get(t).push(gameName(value)); }); return; }
    if (!fx.has(label)) fx.set(label, /%$/.test(String(value)) ? '%' : '');
    tags.forEach(t => { if (have.get(t).has(x.key)) sums.get(t).set(label, (sums.get(t).get(label) || 0) + n); });
  })));
  const t2 = econH('table', {class: 'strength-ledger econ-ledger mk-tech'});
  t2.append(econH('thead', null, headRow()));
  const b2 = econH('tbody');
  [...fx.keys()].sort().forEach(label => {
    const vals = tags.map(t => sums.get(t).get(label) || 0), max = Math.max(...vals), min = Math.min(...vals);
    b2.append(econH('tr', null, econH('td', {text: label}), ...tags.map((t, k) => {
      const v = vals[k], td = econH('td', {class: 'num' + (tags.length > 1 && max !== min && v === max ? ' mk-best' : ''), text: (v > 0 ? '+' : '') + (Math.round(v * 100) / 100) + fx.get(label)});
      return td; })));
  });
  b2.append(econH('tr', null, econH('td', {text: 'Unlocks'}), ...tags.map(t => econH('td', {class: 'mk-unlock', text: [...new Set(unlocks.get(t))].join(', ') || '—'}))));
  t2.append(b2);
  sum.append(econH('h3', {class: 'mk-h', text: 'Researched, by field'}), econH('div', {class: 'tablewrap econ-wrap'}, t1),
    econH('h3', {class: 'mk-h', text: 'What those technologies add up to'}), econH('div', {class: 'tablewrap econ-wrap'}, t2),
    econH('p', {class: 'note', text: 'Effects are the researched techs’ own modifiers added together as the game lists them (a supply or organisation figure is the sum of the steps, not a percentage of anything). Inventions are rolled separately and are not counted. The best figure in a row is marked.'}));
  // every tech
  const t3 = econH('table', {class: 'strength-ledger econ-ledger mk-tech mk-matrix'});
  t3.append(econH('thead', null, econH('tr', null, econH('th', {text: 'Technology'}), econH('th', {class: 'num', text: 'Year'}), ...tags.map(t => econH('th', {class: 'num', text: nameOf(t, date)})))));
  const b3 = econH('tbody');
  groups.forEach(g => {
    b3.append(econH('tr', {class: 'mk-group'}, econH('td', {colspan: 2 + tags.length, text: g.label})));
    g.techs.forEach(x => b3.append(econH('tr', null, econH('td', {text: x.name || gameName(x.key)}), econH('td', {class: 'num', text: x.year || '—'}),
      ...tags.map(t => {
        const on = have.get(t).has(x.key), d = on ? mkTechFirst(t).get(mkTechKeyIdx.get(x.key)) : null;
        const yr = d ? parseInt(d, 10) : null;
        return econH('td', {class: 'num ' + (on ? 'mk-yes' : 'mk-no'), text: on ? (yr && d !== (ctSpan(t) || [])[0] ? '✓ ' + yr : '✓') : '·', title: on && d ? 'First seen in the ' + d + ' save' : ''});
      }))));
  });
  t3.append(b3);
  mat.append(econH('h3', {class: 'mk-h', text: 'Technology by technology'}), econH('div', {class: 'tablewrap econ-wrap'}, t3),
    econH('p', {class: 'note', text: 'A tick is a technology the nation has at the chosen save; the year beside it is the first save that showed it, accurate to about half a year. There is no year where the nation already had it when it first appeared.'}));
}

function mkInit() {
  const fill = id => { const s = mkId(id); DATA.dates.forEach(d => s.append(new Option(d, d))); s.value = DATA.lastDate; return s; };
  const rk = fill('rksave'), cm = fill('cmsave'), tc = fill('tcsave');
  document.querySelectorAll('#mkviews button').forEach(b => b.onclick = () => mkSetView(b.dataset.v));
  // a report with no battles or no tech tree has nothing behind those two views
  if (!(DATA.wars || []).some(w => (w.battles || []).length)) document.querySelector('#mkviews [data-v=cmd]').hidden = true;
  if (!TECH) document.querySelector('#mkviews [data-v=tech]').hidden = true;
  rk.onchange = () => mkRankDraw();
  document.querySelectorAll('#rkbranch button').forEach(b => b.onclick = () => {
    mk.branch = b.dataset.b; mk.st = {key: mk.branch === 'army' ? 'men' : 'ships', dir: -1}; mk.last = {...mk.st};
    mk.metric = MK_METRICS[mk.branch][0][0]; mkRankDraw(); });
  document.querySelectorAll('#rkchart button').forEach(b => b.onclick = () => { mk.chart = b.dataset.c; mkRankDraw(); });
  document.querySelectorAll('#rkshare button').forEach(b => b.onclick = () => { mk.share = b.dataset.s === 'share'; mkRankDraw(); });
  mkId('rkmetric').onchange = e => { mk.metric = e.target.value; mkRankDraw(); };
  mkId('rkfind').oninput = e => { mk.q = e.target.value; mkRankDraw(); };
  cm.onchange = () => mkCmdDraw();
  document.querySelectorAll('#cmbranch button').forEach(b => b.onclick = () => { mkCmd.branch = b.dataset.b; mkCmd.open = null; mkCmdDraw(); });
  mkId('cmtag').onchange = () => mkCmdDraw();
  mkId('cmfind').oninput = e => { mkCmd.q = e.target.value; mkCmdDraw(); };
  tc.onchange = () => { mkTechPicker.refresh(); mkTechDraw(); };
  document.querySelectorAll('#tcbranch button').forEach(b => b.onclick = () => { mkTech.area = b.dataset.b; mkTechDraw(); });
  mkTech.tags = biggestAt(DATA.lastDate, 'army_techs', 5);
  mkTechPicker = makePicker(mkId('pick-mktech'), tagPickerCfg(mkTech.tags, sel => { mkTech.tags = sel; if (mk.view === 'tech') mkTechDraw(); }, () => tc.value));
}
let mkTechPicker = null;

/* =============== COUNTRIES: one page for each nation =============== */
const ct = {tag: null, date: null};
const ctIdx = date => DATA.dates.indexOf(date);
const ctFact = (tag, date) => (DATA.facts[date] || {})[tag] || {};
const ctGP = date => ((DATA.greatPowers || {})[date] || []).map(e => Array.isArray(e) ? e[0] : e);
const ctRank = (rows, key, tag) => econPlaces(rows, key).get(tag);

/* the saves a nation holds land in, first to last */
function ctSpan(tag) {
  let a = null, b = null;
  for (const d of DATA.dates) if ((ctFact(tag, d).provinces || 0) > 0) { if (!a) a = d; b = d; }
  return a ? [a, b] : null;
}
function ctNearest(tag, date) {
  const here = (ctFact(tag, date).provinces || 0) > 0;
  if (here) return date;
  const at = ctIdx(date); let best = null;
  DATA.dates.forEach((d, i) => { if ((ctFact(tag, d).provinces || 0) > 0 && (best === null || Math.abs(i - at) < Math.abs(best - at))) best = i; });
  return best === null ? date : DATA.dates[best];
}

/* a small line chart of one figure across every save, with the chosen save marked; click to move there */
function ctChart(title, getter, fmt, colour) {
  const pts = [];
  DATA.dates.forEach((d, i) => { const v = getter(d, i); if (typeof v === 'number' && isFinite(v)) pts.push({d, i, y: +DATA.years[i], v}); });
  const box = econH('div', {class: 'ib econ-box ct-chart'});
  const now = pts.find(p => p.d === ct.date);
  box.append(econH('div', {class: 'ibtitle', text: title + (now ? ' · ' + fmt(now.v) : '')}));
  if (pts.length < 2) { box.append(econH('p', {class: 'note ct-pad', text: 'Not enough saves to draw a line.'})); return box; }
  const W2 = 420, H2 = 130, L = 10, R = 10, T = 16, B = 22;
  const y0 = pts[0].y, y1 = pts[pts.length - 1].y;
  let lo = Math.min(...pts.map(p => p.v)), hi = Math.max(...pts.map(p => p.v));
  if (lo > 0 && lo < hi * 0.6) lo = 0;
  if (hi === lo) hi = lo + 1;
  const X = y => L + (y1 === y0 ? .5 : (y - y0) / (y1 - y0)) * (W2 - L - R), Y = v => T + (1 - (v - lo) / (hi - lo)) * (H2 - T - B);
  const svg = el('svg', {viewBox: `0 0 ${W2} ${H2}`, class: 'ct-svg', role: 'img', 'aria-label': title});
  const line = pts.map((p, k) => (k ? 'L' : 'M') + X(p.y).toFixed(1) + ' ' + Y(p.v).toFixed(1)).join('');
  svg.append(el('path', {d: line + `L${X(y1).toFixed(1)} ${H2 - B}L${X(y0).toFixed(1)} ${H2 - B}Z`, fill: colour, opacity: .16}));
  svg.append(el('path', {d: line, fill: 'none', stroke: colour, 'stroke-width': 1.8}));
  svg.append(el('line', {x1: L, x2: W2 - R, y1: H2 - B, y2: H2 - B, class: 'ct-axis'}));
  const t1 = el('text', {x: L, y: H2 - 6, class: 'ct-dim', 'font-size': 11}); t1.textContent = String(Math.floor(y0)); svg.append(t1);
  const t2 = el('text', {x: W2 - R, y: H2 - 6, class: 'ct-dim', 'font-size': 11, 'text-anchor': 'end'}); t2.textContent = String(Math.floor(y1)); svg.append(t2);
  const t3 = el('text', {x: L, y: 11, class: 'ct-dim', 'font-size': 11}); t3.textContent = 'peak ' + fmt(Math.max(...pts.map(p => p.v))); svg.append(t3);
  if (now) {
    svg.append(el('line', {x1: X(now.y), x2: X(now.y), y1: T - 4, y2: H2 - B, class: 'ct-now'}));
    svg.append(el('circle', {cx: X(now.y), cy: Y(now.v), r: 3.5, fill: colour, stroke: '#fff', 'stroke-width': 1}));
  }
  const step = (W2 - L - R) / Math.max(1, pts.length - 1);
  pts.forEach(p => {
    const hit = el('rect', {x: X(p.y) - step / 2, y: T - 4, width: step, height: H2 - T - B + 4, fill: 'transparent', class: 'ct-hit'});
    const tt = el('title'); tt.textContent = `${p.d} · ${fmt(p.v)}`; hit.append(tt);
    hit.onclick = () => { ct.date = p.d; ctSync(); ctRender(); };
    svg.append(hit);
  });
  box.append(svg);
  return box;
}

function ctTile(label, value, sub, cls) {
  return econH('div', null, econH('div', {class: 'tb-label', text: label}),
    econH('div', {class: 'military-stat ' + (cls || ''), text: value == null ? '—' : value}),
    sub ? econH('div', {class: 'ct-sub', text: sub}) : null);
}
const ctPlace = (n, of) => n ? '#' + n + ' of ' + of : null;
const ctBarRow = (label, v, total, colour, extra) => {
  const row = econH('div', {class: 'ct-barrow'}, econH('span', {class: 'ct-bl', text: label}),
    econH('span', {class: 'ct-bt'}, econH('i')), econH('span', {class: 'ct-bv', text: extra}));
  row.querySelector('i').style.cssText = `width:${total > 0 ? Math.max(.5, v / total * 100) : 0}%;background:${colour}`;
  return row;
};
const ctBox = (title, ...kids) => econSection(title, ...kids);
const ctDl = rows => econDl(rows.filter(r => r[1] != null && r[1] !== ''));
const ctLink = (text, fn) => econH('button', {type: 'button', class: 'ct-link', text, onclick: fn});

/* ---- the jumps to the other tabs ---- */
function ctGoEconomy(tag, date) {
  const s = mkId('econsave'); s.value = date; econ.date = date; econ.page = 0; econ.stack = [];
  selectTab('tab-economy'); econRender(); econOpen('country', tag);
}
function ctGoMilitary(tag, date) {
  mkSetView('ledger');
  fleetSave.value = date; milPicker.refresh();
  militaryCountry = tag; overviewBranch = 'army';
  milPicker.set([...new Set([...milTags, tag])]);
  document.getElementById('overview-army').click();
  selectTab('tab-military'); refreshMilitaryCountry();
}
function ctGoTech(tag, date) {
  const ts = mkId('techsave'), tt = mkId('techtag'); if (!ts || !tt) return;
  ts.value = date; if (ts.onchange) ts.onchange();
  tt.value = tag; if (tt.onchange) tt.onchange();
  selectTab('tab-tech');
}
function ctGoPopulation(tag, date) {
  if ([...popSave.options].some(o => o.value === date)) popSave.value = date;
  selectTab('tab-pops'); drawPopTable(); openPopulationCountry(tag);
}
function ctGoRank(tag, date, branch) {
  mkId('rksave').value = date; mk.branch = branch; mk.st = {key: branch === 'army' ? 'men' : 'ships', dir: -1}; mk.last = {...mk.st};
  mk.metric = MK_METRICS[branch][0][0]; mk.q = ''; mkId('rkfind').value = '';
  selectTab('tab-military'); mkSetView('rank');
}

/* ---- the page ---- */
function ctRender() {
  const host = mkId('ctpage'); host.replaceChildren();
  const tag = ct.tag, date = ct.date, i = ctIdx(date), f = ctFact(tag, date);
  const eco = econData(date), r = eco.byTag.get(tag), world = eco.world;
  const S = key => ctSerOf(tag, key, i);
  const prev = i > 0 ? ctSerOf(tag, 'total_pop', i - 1) : null;
  const present = (f.provinces || 0) > 0 && r;
  const span = ctSpan(tag);
  mkId('ctwho').textContent = nameOf(tag, date);
  const head = econH('div', {class: 'ct-head'});
  const flag = nationFlag(tag); flag.classList.add('ct-flag');
  const title = econH('div', {class: 'ct-title'});
  const h = econH('h2', {text: nameOf(tag, date)}); h.style.color = colourFor(tag);
  const gov = econGovernment(tag, date), pc = f.primary_culture;
  const sub = econH('div', {class: 'econ-sub'});
  sub.innerHTML = [gov ? `<b>${gov}</b>` : '', pc ? `${cultureName(pc)} nation` : '', tag, date].filter(Boolean).join(' &middot; ');
  title.append(h, sub);
  head.append(flag, title);
  // badges
  const badges = econH('div', {class: 'ct-badges'});
  const gps = ctGP(date), gpAt = gps.indexOf(tag);
  if (gpAt >= 0) badges.append(econH('span', {class: 'ct-badge gp', text: 'Great Power · #' + (gpAt + 1)}));
  else if (present) badges.append(econH('span', {class: 'ct-badge', text: 'Not a Great Power'}));
  if (isPlayer(tag) && f.is_player) badges.append(econH('span', {class: 'ct-badge', text: 'Player nation'}));
  const rel = present && MAP && MAP.subjects ? ctRelations(tag, date) : {over: null, subjects: []};
  if (rel.over) badges.append(econH('span', {class: 'ct-badge', text: POP_SUBJECT_KINDS[rel.over.kind] + ' of ' + nameOf(rel.over.tag, date)}));
  else if (present) badges.append(econH('span', {class: 'ct-badge', text: 'Independent'}));
  if (rel.subjects.length) badges.append(econH('span', {class: 'ct-badge', text: rel.subjects.length + (rel.subjects.length === 1 ? ' subject' : ' subjects')}));
  if (f.is_mobilized) badges.append(econH('span', {class: 'ct-badge war', text: 'Mobilized'}));
  title.append(badges);
  head.append(econH('div', {class: 'ct-jumps'},
    ctLink('Economy', () => ctGoEconomy(tag, date)), ctLink('Military', () => ctGoMilitary(tag, date)),
    ctLink('Technology', () => ctGoTech(tag, date)), ctLink('Population map', () => ctGoPopulation(tag, date)),
    ctLink('Trends', () => { nationsPicker.set([tag]); selectTab('tab-compare'); showCompareView('trends'); })));
  host.append(head);
  if (!present) {
    const near = ctNearest(tag, date);
    host.append(econH('p', {class: 'note', text: nameOf(tag, date) + ' holds no land in the ' + date + ' save.' + (span ? ` It does between ${span[0]} and ${span[1]}.` : ' It holds none in any save.')}));
    if (span && near !== date) host.append(ctLink('Go to the ' + near + ' save', () => { ct.date = near; ctSync(); ctRender(); }));
    return;
  }
  const army = mkRows(date), mr = army.rows.find(x => x.tag === tag) || {};
  const n = eco.rows.length, N = army.rows.length;
  // tiles
  const lit = r.literacy == null ? null : r.literacy * 100;
  const litRank = ctRank(eco.rows.filter(x => x.literacy != null), 'literacy', tag);
  host.append(econH('div', {class: 'military-strength-strip econ-strip ct-tiles'},
    ctTile('Population', econNum(r.pop), ctPlace(ctRank(eco.rows, 'pop', tag), n)),
    ctTile('Literacy', lit == null ? null : lit.toFixed(1) + '%', ctPlace(litRank, n)),
    ctTile('Prestige', econNum(r.prestige), ctPlace(ctRank(eco.rows, 'prestige', tag), n)),
    ctTile('GDP · estimated', econMoney(r.gdp), ctPlace(ctRank(eco.rows, 'gdp', tag), n)),
    ctTile('GDP per capita', econMoneyPc(r.gdppc), ctPlace(ctRank(eco.rows.filter(x => x.pop >= 250000), 'gdppc', tag), n) ),
    ctTile('Industry', econNum(f.factory_levels || 0) + ' levels', ctPlace(ctRank(eco.rows.map(x => ({tag: x.tag, v: (ctFact(x.tag, date).factory_levels || 0)})), 'v', tag), n)),
    ctTile('Soldiers', mkInt(mr.men), ctPlace(mr.men > 0 ? ctRank(army.rows, 'men', tag) : null, N)),
    ctTile('Fleet', mkInt(mr.ships) + ' ships', ctPlace(mr.ships > 0 ? ctRank(army.rows, 'ships', tag) : null, N)),
    ctTile('Technologies', econNum(r.techs), ctPlace(ctRank(eco.rows, 'techs', tag), n))));
  /* government and standing */
  const govRows = [['Government', gov || null], ['Great Power status', gpAt >= 0 ? 'Great Power, rank ' + (gpAt + 1) : 'Not among the eight Great Powers'],
    ['Primary culture', pc ? cultureName(pc) : null], ['Accepted cultures', f.accepted_pct == null ? null : f.accepted_pct.toFixed(1) + '% of people'],
    ['Prestige', econNum(r.prestige)], ['Infamy', S('infamy') == null ? null : S('infamy').toFixed(1)],
    ['Average militancy', f.avg_militancy == null ? null : f.avg_militancy.toFixed(2)], ['Average consciousness', f.avg_consciousness == null ? null : f.avg_consciousness.toFixed(2)],
    ['Provinces', econNum(f.provinces || 0)], ['In saves', span ? span[0] + ' – ' + span[1] : null]];
  const changes = ctGovHistory(tag), gpRuns = ctGPHistory(tag);
  const govBox = ctBox('Government and standing', ctDl(govRows),
    changes.length > 1 ? econH('div', null, econH('h3', {class: 'mk-h', text: 'Governments through the campaign'}),
      econH('ul', {class: 'ct-list'}, ...changes.slice(-10).map(c => econH('li', null, econH('b', {text: c.date.split('.')[0]}), ' ' + c.name)))) : null,
    gpRuns ? econH('p', {class: 'note', text: gpRuns}) : null,
    ctNames(tag),
    econH('p', {class: 'note', text: 'The ruling party and the reforms other than the voting laws are not stored in this report yet.'}));
  /* population */
  const cultures = ((DATA.cultures[tag] || {})[date] || []).slice(0, 8), poptot = r.pop;
  const types = Object.entries((DATA.pops[tag] || {})[date] || {}).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]).slice(0, 8);
  const strata = [['Poor', S('pop_poor'), '#B5473A'], ['Middle', S('pop_middle'), '#E7C464'], ['Rich', S('pop_rich'), '#7FB069']].filter(s => s[1] > 0);
  const stTot = strata.reduce((s, x) => s + x[1], 0);
  const popBox = ctBox('Population', ctDl([['People', econNum(r.pop)], ['Without colonies', f.pop_noncolonial == null ? null : econNum(f.pop_noncolonial)],
    ['Literacy', lit == null ? null : lit.toFixed(1) + '%'], ['Starving', f.starving_pct == null ? null : f.starving_pct.toFixed(2) + '%'],
    ['Life needs unmet', f.life_unmet_pct == null ? null : f.life_unmet_pct.toFixed(1) + '%'], ['Since the previous save', prev ? ((r.pop - prev) >= 0 ? '+' : '−') + econNum(Math.abs(r.pop - prev)) + ' (' + ((r.pop / prev - 1) * 100).toFixed(2) + '%)' : null]]),
    cultures.length ? econH('h3', {class: 'mk-h', text: 'Cultures'}) : null,
    ...cultures.map(c => ctBarRow(cultureName(c[0]) + (c[2] ? ' ✓' : ''), c[1], poptot, c[2] ? '#7FB069' : '#B08D3F', `${econNum(c[1])} · ${(c[1] / poptot * 100).toFixed(1)}%`)),
    cultures.length ? econH('p', {class: 'note', text: '✓ marks an accepted culture.'}) : null,
    types.length ? econH('h3', {class: 'mk-h', text: 'Occupations'}) : null,
    ...types.map(([t, v]) => ctBarRow(gameName(t), v, poptot, seriesColour(DATA.popTypes.indexOf(t)), `${econNum(v)} · ${(v / poptot * 100).toFixed(1)}%`)),
    stTot > 0 ? econH('h3', {class: 'mk-h', text: 'Wealth'}) : null,
    ...strata.map(s => ctBarRow(s[0], s[1], stTot, s[2], `${(s[1] / stTot * 100).toFixed(1)}%`)));
  /* economy */
  const fi = r.output > 0 ? r.factory / r.output * 100 : 0;
  const split = econH('div', {class: 'econ-split'}, econH('span'), econH('span'));
  split.children[0].style.cssText = `width:${fi}%;background:#E7C464`; split.children[1].style.cssText = `width:${r.output > 0 ? 100 - fi : 0}%;background:#7FB069`;
  const ecoBox = ctBox('Economy', ctDl([['GDP (estimated, 1990 $)', econMoney(r.gdp)], ['GDP per capita', econMoneyPc(r.gdppc)],
    ['Share of world GDP', r.gdpShare.toFixed(2) + '%'], ['Game output', econNum(r.output)], ['Output per capita', r.pc.toFixed(3)],
    ['Treasury', econNum(r.treasury)], ['Daily income', econNum(r.income)], ['Daily expenses', econNum(r.expenses)],
    ['Daily balance', econSigned(r.balance), r.balance > 0 ? 'up' : r.balance < 0 ? 'down' : ''],
    ['Factories', econNum(r.factories) + ' (' + econNum(f.factory_levels || 0) + ' levels)'], ['Railways', S('railroad_levels') == null ? null : econNum(S('railroad_levels')) + ' levels']]),
    econH('h3', {class: 'mk-h', text: 'Where the output comes from'}), split,
    econH('div', {class: 'econ-splitrow'}, econH('span', {text: 'Industrial (factories)'}), econH('span', {class: 'mono', text: `${econNum(r.factory)} · ${fi.toFixed(1)}%`})),
    econH('div', {class: 'econ-splitrow'}, econH('span', {text: 'Agricultural (RGOs)'}), econH('span', {class: 'mono', text: `${econNum(r.rgo)} · ${(r.output > 0 ? 100 - fi : 0).toFixed(1)}%`})),
    econH('p', {class: 'note', text: 'Dollar figures are an estimate in 1990 international dollars (see the Economy tab).'}));
  /* military */
  const types2 = Object.entries(mr.types || {}).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  const ships = Object.entries(mr.counts || {}).filter(([, v]) => v > 0).sort((a, b) => b[1] - a[1]);
  const cmds = mkCommanders(date).filter(c => c.tag === tag).sort((a, b) => b.battles - a.battles).slice(0, 5);
  const milBox = ctBox('Military', ctDl([['Soldiers under arms', mkInt(mr.men)], ['Brigades', mkInt(mr.brigades)], ['Average strength', mr.strength == null ? null : mkPct(mr.strength, 0)],
    ['Soldiers per 1,000 people', mkOne(mr.per1000)], ['Mobilizable population', mkInt(mr.pool)], ['Potential soldiers', mkInt(mr.potential)],
    ['Ships', mkInt(mr.ships)], ['Naval bases', mr.bases == null ? null : econNum(mr.bases) + ' levels, ' + econNum(S('ports') || 0) + ' ports'], ['Fleet power', mr.power == null ? null : fmtPower(mr.power)],
    ['Army / naval techs', (mr.armyTechs == null ? '—' : mr.armyTechs) + ' / ' + (mr.navyTechs == null ? '—' : mr.navyTechs)]]),
    types2.length ? econH('h3', {class: 'mk-h', text: 'Army by unit type'}) : null,
    ...types2.map(([t, v]) => ctBarRow(gameName(t), v, mr.men, mkTypeColourFor('army', t), `${mkInt(v)} · ${(v / mr.men * 100).toFixed(1)}%`)),
    ships.length ? econH('h3', {class: 'mk-h', text: 'Fleet'}) : null,
    ...ships.map(([t, v]) => ctBarRow(gameName(t), v, mr.ships, mkTypeColourFor('navy', t), mkInt(v))),
    cmds.length ? econH('h3', {class: 'mk-h', text: 'Commanders on record'}) : null,
    cmds.length ? econH('ul', {class: 'ct-list'}, ...cmds.map(c => econH('li', null, econH('b', {text: c.name}), ` ${c.sea ? 'admiral' : 'general'} · ${c.battles} battle${c.battles === 1 ? '' : 's'}, ${c.wins} won`))) : null,
    econH('div', {class: 'ct-actions'}, ctLink('Military dossier', () => ctGoMilitary(tag, date)), ctLink('Rank against the world', () => ctGoRank(tag, date, 'army'))));
  /* technology */
  const have = techResearched(tag, date);
  const cats = TECH ? Object.keys(TECH.tree) : [];
  const techRows = cats.map(cat => {
    const list = TECH.tree[cat].flatMap(g => g.techs).filter(t => mkTechKeyIdx.has(t.key));
    return [(TECH.categories || {})[cat] || econTitle(cat), list.filter(t => have.has(t.key)).length, list.length, cat];
  });
  const recent = [];
  if (TECH) {
    const first = mkTechFirst(tag), since = i - 4;                  // about two years of saves
    for (const [idx, d] of first) { const k = ctIdx(d); if (k > since && k <= i && k > 0) recent.push([DATA.techOrder[idx], d]); }
  }
  const nameOfTech = key => { for (const cat of cats) for (const g of TECH.tree[cat]) { const t = g.techs.find(x => x.key === key); if (t) return t.name || gameName(key); } return gameName(key); };
  const techBox = ctBox('Technology', ctDl([['Technologies', econNum(r.techs)], ['Army', mr.armyTechs == null ? null : String(mr.armyTechs)], ['Navy', mr.navyTechs == null ? null : String(mr.navyTechs)]]),
    ...techRows.map(([label, n2, tot, cat]) => ctBarRow(label, n2, tot, seriesColour(cats.indexOf(cat)), `${n2}/${tot}`)),
    recent.length ? econH('h3', {class: 'mk-h', text: 'Learned in the last two years'}) : null,
    recent.length ? econH('ul', {class: 'ct-list'}, ...recent.slice(0, 10).map(([k, d]) => econH('li', null, econH('b', {text: d.split('.').slice(0, 2).join('.')}), ' ' + nameOfTech(k)))) : null,
    econH('div', {class: 'ct-actions'}, ctLink('Open the technology tree', () => ctGoTech(tag, date))));
  /* diplomacy and wars */
  const wars = ctWars(tag, date);
  const succ = (DATA.succession || {})[tag];
  const dipBox = ctBox('Diplomacy and wars',
    ctDl([['Standing', rel.over ? POP_SUBJECT_KINDS[rel.over.kind] + ' of ' + nameOf(rel.over.tag, date) : 'Independent'],
      ['Subjects', rel.subjects.length ? String(rel.subjects.length) : 'None'], ['At war now', wars.now.length ? String(wars.now.length) : 'No'],
      ['Wars so far', String(wars.all.length)]]),
    rel.over ? econH('p', {class: 'note'}, ctTagButton(rel.over.tag, date), ' holds this nation as a ' + POP_SUBJECT_KINDS[rel.over.kind] + '.') : null,
    rel.subjects.length ? econH('h3', {class: 'mk-h', text: 'Subjects'}) : null,
    rel.subjects.length ? econH('ul', {class: 'ct-list'}, ...rel.subjects.map(s => econH('li', null, ctTagButton(s.tag, date), ' · ' + POP_SUBJECT_KINDS[s.kind]))) : null,
    succ ? econH('p', {class: 'note', text: `Formed ${succ.date} from ${succ.from.map(([t, sh]) => nameOf(t, succ.date) + ' (' + Math.round(sh * 100) + '%)').join(', ')}.`}) : null,
    wars.all.length ? econH('h3', {class: 'mk-h', text: wars.now.length ? 'At war' : 'Recent wars'}) : null,
    wars.all.length ? ctWarTable(tag, date, wars.now.length ? wars.now : wars.all.slice(-6).reverse()) : null,
    econH('p', {class: 'note', text: 'Alliances, guarantees and spheres of influence are not stored in this report yet.'}));
  host.append(econH('div', {class: 'ct-grid'}, govBox, ctElectorate(tag, date), popBox, ecoBox, milBox, techBox, dipBox));
  /* over time */
  const gdpAt = (d) => { const row = econData(d).byTag.get(tag); return row ? row.gdp : null; };
  host.append(econH('h2', {class: 'ct-h2', text: 'Over the campaign'}),
    econH('p', {class: 'note ct-nomargin', text: 'Click a line to move the page to that save.'}),
    econH('div', {class: 'ct-charts'},
      ctChart('Population', (d, k) => ctSerOf(tag, 'total_pop', k), econNum, '#E7C464'),
      ctChart('GDP · estimated', gdpAt, econMoney, '#7FB069'),
      ctChart('Literacy', (d, k) => { const v = ctSerOf(tag, 'avg_literacy', k); return v == null ? null : v * 100; }, v => v.toFixed(1) + '%', '#6FA8DC'),
      ctChart('Prestige', (d, k) => ctSerOf(tag, 'prestige', k), econNum, '#D98F4E'),
      ctChart('Brigades', (d, k) => ctSerOf(tag, 'brigades', k), econNum, '#B5473A'),
      ctChart('Ships', (d, k) => ctSerOf(tag, 'ships', k), econNum, '#6C8EBF')));
}
const ctSerOf = (tag, key, i) => econSer(tag, key, i);
const mkTypeColourFor = (branch, t) => seriesColour((branch === 'army' ? DATA.regimentTypes : DATA.shipTypes).indexOf(t));
const ctTagButton = (tag, date) => econH('button', {type: 'button', class: 'ct-tagbtn', text: nameOf(tag, date), onclick: () => openCountry(tag, date)});

/* puppets, unions and substates of a nation, and who holds it */
function ctRelations(tag, date) {
  const idx = MAP.tags.indexOf(tag), rows = (MAP.subjects || {})[date] || [];
  const out = {over: null, subjects: []};
  for (const [o, s, k] of rows) {
    if (s === idx && !out.over) out.over = {tag: MAP.tags[o], kind: k};
    if (o === idx) out.subjects.push({tag: MAP.tags[s], kind: k});
  }
  out.subjects.sort((a, b) => nameOf(a.tag, date).localeCompare(nameOf(b.tag, date)));
  return out;
}
function ctGovHistory(tag) {
  const out = []; let last = null;
  for (const d of DATA.dates) {
    if (!(ctFact(tag, d).provinces > 0)) continue;
    const g = econGovernment(tag, d); if (g && g !== last) { out.push({date: d, name: g}); last = g; }
  }
  return out;
}
function ctGPHistory(tag) {
  const years = DATA.dates.filter(d => ctGP(d).includes(tag));
  if (!years.length) return '';
  const best = DATA.dates.reduce((m, d) => { const k = ctGP(d).indexOf(tag); return k >= 0 && (m === null || k < m.k) ? {k, d} : m; }, null);
  return `A Great Power in ${years.length} of ${DATA.dates.length} saves (${years[0].split('.')[0]}–${years[years.length - 1].split('.')[0]}); highest rank ${best.k + 1} in ${best.d.split('.')[0]}.`;
}
function ctNames(tag) {
  const h = (DATA.nameHistory || {})[tag]; if (!h) return null;
  const seq = []; let last = null;
  for (const d of DATA.dates) { const nm = h[d]; if (nm && nm !== last) { seq.push([d.split('.')[0], nm]); last = nm; } }
  if (seq.length < 2) return null;
  return econH('p', {class: 'note', text: 'Names: ' + seq.map(([y, nm]) => `${nm} (${y})`).join(' → ')});
}
/* the wars a nation was in, up to a save */
function ctWars(tag, date) {
  const cutK = mkDK(date), all = [], now = [];
  for (const w of (DATA.wars || [])) {
    const att = (w.attackers || []).includes(tag), def = (w.defenders || []).includes(tag);
    if (!att && !def) continue;
    if (mkDK(w.start) > cutK) continue;
    const row = {w, att};
    all.push(row);
    if (!w.end || mkDK(w.end) >= cutK) now.push(row);
  }
  all.sort((a, b) => mkDK(a.w.start) - mkDK(b.w.start));
  return {all, now};
}
function ctWarTable(tag, date, rows) {
  const tbl = econH('table', {class: 'strength-ledger econ-ledger mini-wars'});
  tbl.append(econH('thead', null, econH('tr', null, ...['War', 'Against', 'Years'].map(h => econH('th', {text: h})))));
  const body = econH('tbody');
  rows.forEach(({w, att}) => {
    const foes = (att ? w.defenders : w.attackers) || [];
    const end = w.end ? w.end.split('.')[0] : 'now';
    body.append(econH('tr', null,
      econH('td', null, econH('span', {text: (w.name || '').trim()}), econH('span', {class: 'military-delta', text: att ? 'attacker' : 'defender'})),
      econH('td', {text: foes.slice(0, 3).map(t => nameOf(t, date)).join(', ') + (foes.length > 3 ? ' +' + (foes.length - 3) : '')}),
      econH('td', {text: w.start.split('.')[0] === end ? end : w.start.split('.')[0] + '–' + end})));
  });
  tbl.append(body);
  return econH('div', {class: 'tablewrap econ-wrap'}, tbl);
}

/* ---- the toolbar ---- */
function ctSync() {
  const sel = mkId('cttag'), dt = mkId('ctsave');
  dt.value = ct.date;
  sel.replaceChildren(...[...DATA.tags].sort((a, b) => nameOf(a, ct.date).localeCompare(nameOf(b, ct.date)))
    .map(t => { const o = new Option((nameOf(t, ct.date) === t ? t : `${nameOf(t, ct.date)} · ${t}`) + ((ctFact(t, ct.date).provinces || 0) > 0 ? '' : '  (not in this save)'), t); return o; }));
  sel.value = ct.tag;
  const k = ctIdx(ct.date);
  mkId('ctprev').disabled = k <= 0; mkId('ctnext').disabled = k >= DATA.dates.length - 1;
}
function openCountry(tag, date) {
  ct.tag = tag; if (date) ct.date = date;
  const near = ctNearest(tag, ct.date); if (near !== ct.date && date == null) ct.date = near;
  selectTab('tab-country'); ctSync(); ctRender();
  const tabEl = mkId('tab-country'); if (tabEl && tabEl.scrollIntoView) tabEl.scrollIntoView({block: 'start'});
}
function ctInit() {
  const dt = mkId('ctsave'); DATA.dates.forEach(d => dt.append(new Option(d, d)));
  ct.date = DATA.lastDate;
  const gp = ctGP(ct.date);
  ct.tag = PLAYER_TAGS.find(t => (ctFact(t, ct.date).provinces || 0) > 0) || gp[0] || largestBy('total_pop');
  dt.onchange = () => { ct.date = dt.value; ctSync(); ctRender(); };
  mkId('cttag').onchange = () => { ct.tag = mkId('cttag').value; ctRender(); };
  mkId('ctprev').onclick = () => { const k = ctIdx(ct.date); if (k > 0) { ct.date = DATA.dates[k - 1]; ctSync(); ctRender(); } };
  mkId('ctnext').onclick = () => { const k = ctIdx(ct.date); if (k < DATA.dates.length - 1) { ct.date = DATA.dates[k + 1]; ctSync(); ctRender(); } };
  searchSelect(mkId('cttag'), 'search nations');
  ctSync();
  ctRender();
}

/* =============== STEP 50 · shared pieces for Industry, Stability, Geopolitics and Chronicle =============== */
const S5_MIN_POP = 250000;                       // per-head and index rankings leave out nations smaller than this
const s5I = d => DATA.dates.indexOf(d);
const s5Ser = (tag, key, d) => { const v = econSer(tag, key, s5I(d)); return typeof v === 'number' && isFinite(v) ? v : null; };
const s5Yr = d => { const i = s5I(d); return i >= 0 ? +DATA.years[i] : parseFloat(d); };
const s5Ok = v => typeof v === 'number' && isFinite(v);
const s5Pct = (v, d = 1) => s5Ok(v) ? v.toFixed(d) + '%' : '—';
const s5Int = v => s5Ok(v) ? Math.round(v).toLocaleString('en-US') : '—';
const s5Dec = (v, d = 1) => s5Ok(v) ? v.toFixed(d) : '—';
const s5Signed = (v, d = 1) => s5Ok(v) ? (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(d) : '—';
const s5Clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));
const s5Year = d => String(d || '').split('.')[0];
const s5Join = (list, and = 'and') => list.length < 2 ? (list[0] || '') : list.length === 2 ? list[0] + ' ' + and + ' ' + list[1] : list.slice(0, -1).join(', ') + ', ' + and + ' ' + list[list.length - 1];
const s5Ord = n => { const s = ['th', 'st', 'nd', 'rd'], v = n % 100; return n + (s[(v - 20) % 10] || s[v] || s[0]); };
const s5Pl = (n, one, many) => s5Int(n) + ' ' + (Math.round(n) === 1 ? one : (many || one + 's'));
const s5Dim = (n) => ['no', 'one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten', 'eleven', 'twelve'][n] || String(n);
const s5Big = v => !s5Ok(v) ? '—' : v >= 1e9 ? (v / 1e9).toFixed(2) + ' billion' : v >= 1e6 ? (v / 1e6).toFixed(v >= 1e7 ? 1 : 2) + ' million' : v >= 1e3 ? Math.round(v / 1e3) + ' thousand' : String(Math.round(v));

/* One nation's name as a button that opens its country page */
function s5Nation(tag, date) {
  const b = econH('button', {class: 'nation-toggle', type: 'button', title: 'Open the country page'}, nationFlag(tag));
  const n = econH('span', {text: nameOf(tag, date)}); n.style.color = colourFor(tag);
  b.append(n);
  b.onclick = e => { e.stopPropagation(); openCountry(tag, date); };
  return b;
}
/* A save selector with arrows. `st.date` is the state; `st.sync()` re-reads it. */
function s5DateBar(host, st, id, onChange) {
  const sel = econH('select', {id, 'aria-label': 'Save'});
  DATA.dates.forEach(d => sel.append(new Option(d, d)));
  const prev = econH('button', {type: 'button', title: 'Previous save', 'aria-label': 'Previous save', text: '◀'});
  const next = econH('button', {type: 'button', title: 'Next save', 'aria-label': 'Next save', text: '▶'});
  const upd = () => { sel.value = st.date; const k = s5I(st.date); prev.disabled = k <= 0; next.disabled = k >= DATA.dates.length - 1; };
  const go = d => { st.date = d; upd(); onChange(); };
  sel.onchange = () => go(sel.value);
  prev.onclick = () => { const k = s5I(st.date); if (k > 0) go(DATA.dates[k - 1]); };
  next.onclick = () => { const k = s5I(st.date); if (k < DATA.dates.length - 1) go(DATA.dates[k + 1]); };
  host.append(econH('label', {class: 'tb-label', for: id, style: 'margin:0', text: 'Save'}), prev, sel, next);
  st.sync = upd; upd();
}
/* A segmented switch: items [[key, label], ...] */
function s5Segs(items, cur, onPick, label) {
  const box = econH('div', {class: 'segments', role: 'group', 'aria-label': label || 'View'});
  items.forEach(([k, l, tip]) => {
    const b = econH('button', {type: 'button', 'data-k': k, text: l, title: tip || '', 'aria-pressed': k === cur});
    b.onclick = () => { box.querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); onPick(k); };
    box.append(b);
  });
  return box;
}
function s5Select(items, cur, onPick, label) {
  const s = econH('select', {'aria-label': label || '', title: label || ''});
  items.forEach(([k, l]) => s.append(new Option(l, k)));
  s.value = cur; s.onchange = () => onPick(s.value);
  return s;
}
function s5NationSelect(date, cur, onPick, label) {
  const s = econH('select', {'aria-label': label || 'Nation', title: label || 'Nation'});
  const tags = tagsAt(date).sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  tags.forEach(t => s.append(new Option(nameOf(t, date) === t ? t : nameOf(t, date) + ' · ' + t, t)));
  if (tags.includes(cur)) s.value = cur;
  s.onchange = () => onPick(s.value);
  setTimeout(() => { try { searchSelect(s, 'search nations'); } catch (e) {} }, 0);
  return s;
}
function s5Find(onInput, ph, val) {
  const i = econH('input', {type: 'search', class: 'selsearch', style: 'width:200px', placeholder: ph || 'filter', 'aria-label': ph || 'filter'});
  i.value = val || ''; i.oninput = () => onInput(i.value.trim().toLowerCase());
  return i;
}
function s5Tiles(items) {
  return econH('div', {class: 'military-strength-strip econ-strip ct-tiles'}, ...items.map(([l, v, sub]) =>
    econH('div', null, econH('div', {class: 'tb-label', text: l}), econH('div', {class: 'military-stat', text: v == null ? '—' : v}),
      sub ? econH('div', {class: 'ct-sub', text: sub}) : null)));
}
function s5Note(text, cls) { return econH('p', {class: 'note ' + (cls || ''), text}); }
function s5Missing(title, text) {
  return econH('div', {class: 's5-missing'}, econH('b', {text: title}), ' ', text);
}
function s5Head(kicker, title, sub) {
  return econH('div', {class: 'ledger-heading'}, econH('div', null, econH('p', {class: 'tb-label', text: kicker}), econH('h2', {text: title})),
    sub ? econH('p', {class: 'note', text: sub}) : null);
}

/* A table with a "#" column that follows the sort; clicking "#" reverses. cols as in econTable. */
function s5Table(host, cols, rows, st, onClick, redraw, max) {
  const col = k => cols.find(c => c.key === k);
  if (!st.key) { st.key = (cols.find(c => c.num) || cols[0]).key; st.dir = col(st.key).num ? -1 : 1; }
  if (st.key !== '_n') st.base = st.key;
  const bc = col(st.base) || cols[0];
  const placed = [...rows].sort(econCmp(st.base, bc.num ? -1 : 1));
  placed.forEach((r, i) => { r._n = i + 1; });
  const sorted = [...rows].sort(econCmp(st.key, st.dir));
  const shown = max ? sorted.slice(0, max) : sorted;
  econTable(host, [{key: '_n', label: '#', num: true, fmt: String, title: 'Place by the column the table is sorted on; click to reverse'}, ...cols], shown, st, onClick, redraw);
  if (max && sorted.length > max) host.append(s5Note(`Showing the first ${max} of ${sorted.length}; use the filter to find the rest.`));
}

/* ---- charts ---- */
/* Horizontal bars. items: [{label, value, colour, tag?, sub?, key?}] already in the order wanted. */
function s5Bars(svg, items, fmt, open, opts = {}) {
  svg.textContent = '';
  const rowH = 28, X0 = opts.x0 || 318, MAXW = 1000 - X0 - (items.some(r => r.sub) ? 380 : 170), peak = Math.max(1e-9, ...items.map(r => r.value));
  svg.setAttribute('viewBox', `0 0 1000 ${Math.max(1, items.length) * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: open ? 0 : -1, role: open ? 'link' : 'img', 'aria-label': `${r.label}: ${fmt(r.value)}`});
    svg.append(g);
    const tt = el('title'); tt.textContent = `${r.label}: ${fmt(r.value)}${r.sub ? ' · ' + r.sub : ''}`; g.append(tt);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    let lx = 32;
    if (r.tag) {
      const src = flagSrc(r.tag, r.date);
      if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
      else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
      lx = 70;
    }
    const nm = el('text', {x: lx, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.label; g.append(nm);
    econFit(nm, X0 - lx - 12, 13);
    const w = Math.max(1, Math.max(0, r.value) / peak * MAXW);
    g.append(el('rect', {x: X0, y: y + 3, width: w, height: 18, fill: r.colour || (r.tag ? colourFor(r.tag) : 'var(--brass)'), opacity: .9}));
    const v = el('text', {x: X0 + w + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'});
    v.textContent = fmt(r.value) + (r.sub ? ' · ' + r.sub : ''); g.append(v);
    if (open) { g.onclick = () => open(r); g.onkeydown = e => { if (e.key === 'Enter') open(r); }; }
  });
}
/* Stacked bars: items [{label, tag?, parts: [v,...], total}], parts described by `defs` [{label, colour}] */
function s5Stack(svg, items, defs, fmt, open) {
  svg.textContent = '';
  const rowH = 28, X0 = 318, MAXW = 500, peak = Math.max(1e-9, ...items.map(r => r.total));
  svg.setAttribute('viewBox', `0 0 1000 ${Math.max(1, items.length) * rowH + 20}`);
  items.forEach((r, k) => {
    const y = 10 + k * rowH;
    const g = el('g', {class: 'econ-bar', tabindex: open ? 0 : -1, role: open ? 'link' : 'img', 'aria-label': r.label}); svg.append(g);
    const nr = el('text', {x: 24, y: y + 17, class: 'ct-dim', 'font-size': 12, 'text-anchor': 'end', 'font-family': 'IBM Plex Mono, monospace'}); nr.textContent = String(k + 1); g.append(nr);
    let lx = 32;
    if (r.tag) {
      const src = flagSrc(r.tag, r.date);
      if (src) g.append(el('image', {href: src, x: 32, y: y + 2, width: 30, height: 20, preserveAspectRatio: 'none'}));
      else g.append(el('rect', {x: 32, y: y + 2, width: 30, height: 20, fill: colourFor(r.tag)}));
      lx = 70;
    }
    const nm = el('text', {x: lx, y: y + 17, class: 'ct-ink', 'font-size': 13}); nm.textContent = r.label; g.append(nm);
    econFit(nm, X0 - lx - 12, 13);
    let x = X0;
    defs.forEach((df, j) => {
      const v = r.parts[j]; if (!(v > 0)) return;
      const w = v / peak * MAXW;
      const seg = el('rect', {x, y: y + 3, width: Math.max(.5, w), height: 18, fill: df.colour});
      const tt = el('title'); tt.textContent = `${r.label} · ${df.label}: ${fmt(v)}`; seg.append(tt);
      g.append(seg); x += w;
    });
    const lab = el('text', {x: x + 8, y: y + 17, class: 'ct-dim', 'font-size': 12, 'font-family': 'IBM Plex Mono, monospace'}); lab.textContent = fmt(r.total); g.append(lab);
    if (open) { g.onclick = () => open(r); g.onkeydown = e => { if (e.key === 'Enter') open(r); }; }
  });
}
function s5Legend(defs) {
  return econH('div', {class: 'stackwrap'}, ...defs.map(d => {
    const dot = econH('i'); dot.style.background = d.colour;
    return econH('span', {class: 'slegend'}, dot, d.label);
  }));
}
/* A line chart with the lines named at their right-hand ends. series: [{name, colour, pts: [{x, y, d}]}] */
function s5Lines(series, opts = {}) {
  const W2 = 1000, H2 = opts.h || 380, L = 54, R = 170, T = 14, B = 30;
  const all = series.flatMap(s => s.pts);
  const box = econH('div', {class: 's5-lines'});
  if (all.length < 2) { box.append(s5Note('Not enough saves to draw lines.')); return box; }
  let x0 = Math.min(...all.map(p => p.x)), x1 = Math.max(...all.map(p => p.x));
  let lo = opts.min != null ? opts.min : Math.min(...all.map(p => p.y)), hi = opts.max != null ? opts.max : Math.max(...all.map(p => p.y));
  if (hi <= lo) hi = lo + 1;
  const X = v => L + (x1 === x0 ? .5 : (v - x0) / (x1 - x0)) * (W2 - L - R), Y = v => T + (1 - (v - lo) / (hi - lo)) * (H2 - T - B);
  const svg = el('svg', {viewBox: `0 0 ${W2} ${H2}`, class: 'ct-svg', role: 'img', 'aria-label': opts.label || 'Lines'});
  const fmt = opts.fmt || (v => String(Math.round(v)));
  for (let k = 0; k <= 4; k++) {
    const v = lo + (hi - lo) * k / 4, y = Y(v);
    svg.append(el('line', {x1: L, x2: W2 - R, y1: y, y2: y, class: 'ct-axis', opacity: .6}));
    const t = el('text', {x: L - 6, y: y + 4, class: 'ct-dim', 'font-size': 11, 'text-anchor': 'end'}); t.textContent = fmt(v); svg.append(t);
  }
  const span = x1 - x0, step = span > 60 ? 20 : span > 28 ? 10 : span > 12 ? 5 : 2;
  for (let yr = Math.ceil(x0 / step) * step; yr <= x1; yr += step) {
    const t = el('text', {x: X(yr), y: H2 - 10, class: 'ct-dim', 'font-size': 11, 'text-anchor': 'middle'}); t.textContent = String(yr); svg.append(t);
    svg.append(el('line', {x1: X(yr), x2: X(yr), y1: H2 - B, y2: H2 - B + 4, class: 'ct-axis'}));
  }
  if (opts.mark != null && opts.mark >= x0 && opts.mark <= x1) svg.append(el('line', {x1: X(opts.mark), x2: X(opts.mark), y1: T, y2: H2 - B, class: 'ct-now'}));
  const ends = [];
  series.forEach(s => {
    if (s.pts.length < 1) return;
    const d = s.pts.map((p, k) => (k ? 'L' : 'M') + X(p.x).toFixed(1) + ' ' + Y(p.y).toFixed(1)).join('');
    const pth = el('path', {d, fill: 'none', stroke: s.colour, 'stroke-width': s.w || 2, 'stroke-linejoin': 'round'});
    const tt = el('title'); tt.textContent = s.name; pth.append(tt); svg.append(pth);
    const last = s.pts[s.pts.length - 1];
    ends.push({s, y: Y(last.y), x: X(last.x)});
    s.pts.forEach(p => {
      const hit = el('circle', {cx: X(p.x), cy: Y(p.y), r: 6, fill: 'transparent', class: 'ct-hit-dot'});
      const t2 = el('title'); t2.textContent = `${s.name} · ${p.d || p.x} · ${fmt(p.y)}`; hit.append(t2);
      if (opts.onPoint) { hit.style.cursor = 'pointer'; hit.onclick = () => opts.onPoint(s, p); }
      svg.append(hit);
    });
  });
  ends.sort((a, b) => a.y - b.y);
  let prev = -99;
  ends.forEach(e => { e.ly = Math.max(e.y, prev + 14); prev = e.ly; });
  ends.forEach(e => {
    const t = el('text', {x: e.x + 8, y: e.ly + 4, 'font-size': 12, fill: e.s.colour, class: 's5-endlabel'}); t.textContent = e.s.name;
    econFit(t, R - 14, 12); svg.append(t);
  });
  box.append(svg);
  return box;
}

/* ---- the numbers by save ---- */
const S5_POPKEYS = ['farmers', 'labourers', 'serfs', 'slaves', 'craftsmen', 'clerks', 'artisans', 'soldiers', 'officers', 'clergymen', 'bureaucrats', 'aristocrats', 'capitalists'];
const s5RowCache = new Map();
/* every nation holding land at a save, with what the report knows of it, and its share of the world's industry */
function s5Rows(date) {
  if (s5RowCache.has(date)) return s5RowCache.get(date);
  const rows = [], eco = econData(date);
  for (const tag of DATA.tags) {
    const prov = s5Ser(tag, 'provinces', date);
    if (!(prov > 0)) continue;
    const po = (DATA.pops[tag] || {})[date] || {};
    const pop = s5Ser(tag, 'total_pop', date) || 0;
    const e = eco.byTag.get(tag) || {};
    const r = {tag, date, name: nameOf(tag, date), pop, provinces: prov, states: s5Ser(tag, 'states', date) || 0,
      fl: s5Ser(tag, 'factory_levels', date) || 0, fc: s5Ser(tag, 'factory_count', date) || 0,
      fout: s5Ser(tag, 'factory_output', date) || 0, rgo: s5Ser(tag, 'rgo_output', date) || 0, art: s5Ser(tag, 'artisan_output', date) || 0,
      output: s5Ser(tag, 'output', date) || 0, rail: s5Ser(tag, 'railroad_levels', date) || 0,
      lit: s5Ser(tag, 'avg_literacy', date), techs: s5Ser(tag, 'techs', date) || 0, prestige: s5Ser(tag, 'prestige', date) || 0,
      mil: s5Ser(tag, 'avg_militancy', date), con: s5Ser(tag, 'avg_consciousness', date),
      life: s5Ser(tag, 'life_unmet_pct', date), starv: s5Ser(tag, 'starving_pct', date), acc: s5Ser(tag, 'accepted_pct', date),
      brig: s5Ser(tag, 'brigades', date) || 0, ships: s5Ser(tag, 'ships', date) || 0,
      gdp: e.gdp || 0, gdppc: e.gdppc || 0, po};
    r.workers = (po.craftsmen || 0) + (po.clerks || 0);
    r.workShare = pop > 0 ? r.workers / pop * 100 : null;
    r.avgLevel = r.fc > 0 ? r.fl / r.fc : null;
    r.indShare = r.output > 0 ? r.fout / r.output * 100 : null;
    r.railPer = prov > 0 ? r.rail / prov : null;
    r.flPerM = pop > 0 ? r.fl / (pop / 1e6) : null;
    rows.push(r);
  }
  const sum = k => rows.reduce((s, r) => s + (r[k] || 0), 0);
  const world = {fl: sum('fl'), fc: sum('fc'), fout: sum('fout'), rgo: sum('rgo'), art: sum('art'), output: sum('output'), rail: sum('rail'),
    workers: sum('workers'), pop: sum('pop'), gdp: sum('gdp'), provinces: sum('provinces')};
  const sh = (v, w) => w > 0 ? v / w : 0;
  rows.forEach(r => {
    r.sFl = sh(r.fl, world.fl); r.sFout = sh(r.fout, world.fout); r.sWork = sh(r.workers, world.workers); r.sRail = sh(r.rail, world.rail);
    r.ipower = (r.sFl + r.sFout + r.sWork + r.sRail) / 4 * 100;
  });
  rows.sort((a, b) => b.ipower - a.ipower);
  rows.forEach((r, k) => { r.iRank = k + 1; });
  const out = {rows, world, byTag: new Map(rows.map(r => [r.tag, r]))};
  s5RowCache.set(date, out);
  return out;
}
/* a nation's first and last save holding land */
function s5Span(tag) { return typeof ctSpan === 'function' ? ctSpan(tag) : null; }
/* the save a given number of years before `date` (or the first save when there is none that far back) */
function s5Before(date, years) {
  const y = s5Yr(date); let base = null;
  if (years <= 0) return DATA.dates[0];
  for (const d of DATA.dates) if (s5Yr(d) <= y - years + 0.01) base = d;
  return base || DATA.dates[0];
}

/* ---- states: provinces grouped the way the game groups them, for each owner ---- */
const s5StCache = new Map();
function s5States(date) {
  if (s5StCache.has(date)) return s5StCache.get(date);
  mapDecoded();
  const d = mapProvinceData(date), ex = mapProvinceExtra(date), flatO = (MAP.provinceOutput || {})[date];
  const res = {date, states: [], provs: [], byProv: new Map(), haveLayers: !!d, haveExtra: !!ex, haveOut: !!(flatO && flatO.length), haveIdeo: false};
  if (!d) { s5StCache.set(date, res); return res; }
  const own = (mapOwners[date] || {own: new Map()}).own;
  const outAt = new Map();
  if (flatO) for (let i = 0; i + 2 < flatO.length; i += 3) outAt.set(flatO[i], [flatO[i + 1] / 100, flatO[i + 2] / 100]);
  const ideo = typeof mapIdeologyStates === 'function' ? mapIdeologyStates(date, d) : null;
  res.haveIdeo = !!ideo;
  const groups = new Map();
  for (let i = 0; i < d.n; i++) {
    const pid = d.pid[i], o = own.get(pid);
    if (o === undefined) continue;
    const reg = populationRegionOf(pid), key = o + '|' + reg;
    let g = groups.get(key);
    if (!g) { g = {key, owner: MAP.tags[o], region: reg, pids: [], pop: 0, litW: 0, made: 0, fl: 0, fout: 0, rail: 0, fort: 0, cult: new Map(), radW: 0, ideoW: 0}; groups.set(key, g); }
    const p = {pid, owner: g.owner, region: reg, i, pop: d.size[i], lit: d.lit[i], made: 0, rail: 0, fort: 0, fl: 0, key};
    const oa = outAt.get(pid); if (oa) { p.made = oa[0]; g.fout = Math.max(g.fout, oa[1]); }
    const e = ex && ex.get(pid); if (e) { p.rail = e[0]; p.fort = e[1]; p.fl = e[2]; g.fl = Math.max(g.fl, e[2]); }
    g.pids.push(pid); g.pop += p.pop; g.litW += p.lit * p.pop; g.made += p.made; g.rail += p.rail; g.fort += p.fort;
    g.cult.set(d.cw[i], (g.cult.get(d.cw[i]) || 0) + p.pop);
    res.provs.push(p); res.byProv.set(pid, p); p.g = g;
  }
  for (const g of groups.values()) {
    g.n = g.pids.length;
    g.name = mapStateName(g.pids[0], date) || populationDefaultName(g.region);
    g.lit = g.pop > 0 ? g.litW / g.pop : null;
    g.railPer = g.n ? g.rail / g.n : 0;
    let best = null, bw = -1; for (const [w, v] of g.cult) if (v > bw) { bw = v; best = w; }
    g.culture = best != null && MAP.layerWords ? (MAP.layerWords[best] || '') : '';
    g.cultureShare = g.pop > 0 ? bw / g.pop : 0;
    if (ideo) {
      const sh = ideo.get(g.pids[0]);
      if (sh) { g.shares = sh.shares; g.lead = sh.lead; g.rad = (sh.shares[0] || 0) + (sh.shares[1] || 0) + (sh.shares[4] || 0) + (sh.shares[5] || 0) + (sh.shares[7] || 0); }
    }
    g.total = g.made + g.fout;
    g.perK = g.pop > 0 ? g.total / g.pop * 1000 : 0;
    res.states.push(g);
  }
  s5StCache.set(date, res);
  return res;
}
const s5StatesOf = (date, tag) => s5States(date).states.filter(g => g.owner === tag);

/* ---- jump to the world map with a layer on ---- */
function s5ShowOnMap(layer, date) {
  selectTab('tab-nations');
  const ms = mkId('mapsave');
  if (date && ms && ms.value !== date) { ms.value = date; ms.dispatchEvent(new Event('change')); }
  const ls = mkId('maplayer');
  if (ls && [...ls.options].some(o => o.value === layer)) { ls.value = layer; ls.dispatchEvent(new Event('change')); }
  const t = mkId('tab-nations'); if (t && t.scrollIntoView) t.scrollIntoView({block: 'start'});
}

/* =============== grouped navigation: twelve-odd tabs would not fit one row =============== */
const NAV_GROUPS = [
  ['World', ['tab-nations', 'tab-webmap', 'tab-chronicle', 'tab-geo']],
  ['Nations', ['tab-country', 'tab-compare', 'tab-pops', 'tab-stability']],
  ['Economy', ['tab-economy', 'tab-industry', 'tab-market']],
  ['Military', ['tab-military', 'tab-wars', 'tab-tech']]];
const navGroupOf = id => NAV_GROUPS.findIndex(g => g[1].includes(id));
function navSync(id) {
  const k = navGroupOf(id);
  document.querySelectorAll('.navgroup').forEach(b => b.setAttribute('aria-pressed', +b.dataset.g === k));
  tabs.forEach(t => t.classList.toggle('off', k >= 0 && navGroupOf(t.id) !== k));
}
function navInit() {
  const bar = econH('div', {class: 'navgroups', id: 'navgroups', role: 'group', 'aria-label': 'Sections'});
  NAV_GROUPS.forEach(([label, ids], k) => {
    const here = ids.filter(i => tabs.some(t => t.id === i));
    if (!here.length) return;
    const b = econH('button', {type: 'button', class: 'navgroup', 'data-g': k, text: label, title: here.map(i => mkId(i).textContent).join(' · ')});
    b.onclick = () => { const cur = tabs.find(t => t.getAttribute('aria-selected') === 'true'); if (!cur || !here.includes(cur.id)) selectTab(here[0]); };
    bar.append(b);
  });
  document.querySelector('.tabs').before(bar);
  const cur = tabs.find(t => t.getAttribute('aria-selected') === 'true');
  navSync(cur ? cur.id : 'tab-nations');
}

/* =============== INDUSTRY: economic analysis beyond the Economy tab =============== */
const ind = {date: null, view: 'power', metric: 'ipower', win: 10, tag: null, nat: '', find: '', sorts: {}, type: '', good: '', state: null};
const IND_VIEWS = [
  ['power', 'Power', 'Industrial power broken into its parts, nation by nation'],
  ['revolution', 'Industrialisation', 'Who is really industrialising: growth, not size'],
  ['states', 'Factories by state', 'Every state with factories, with its levels and output'],
  ['concentration', 'Concentration', 'How much of a nation’s industry sits in its biggest states'],
  ['rgo', 'Resources', 'Output by province, and what the world digs and grows'],
  ['diversity', 'Diversification', 'How dependent a nation is on a few goods'],
  ['infra', 'Infrastructure', 'Railroads and the most developed regions'],
  ['work', 'Workforce', 'What a nation’s people do for a living']];
const IND_PARTS = [
  {label: 'Factory levels', colour: '#E7C464'}, {label: 'Factory output', colour: '#D98C5F'},
  {label: 'Craftsmen and clerks', colour: '#6FB7A8'}, {label: 'Railroad levels', colour: '#7A9CD6'}];
const indBody = () => mkId('indbody');
const indSort = (k, dflt) => ind.sorts[k] || (ind.sorts[k] = dflt ? {...dflt} : {});
const indLit = v => v == null ? null : (v <= 1.0001 ? v * 100 : v);

function indInit() {
  ind.date = DATA.lastDate;
  const bar = mkId('indbar');
  s5DateBar(bar, ind, 'indsave', () => indDraw());
  bar.append(s5Segs(IND_VIEWS, ind.view, v => { ind.view = v; ind.find = ''; ind.state = null; indDraw(); }, 'Industry views'));
  const top = [...s5Rows(ind.date).rows].sort((a, b) => b.fl - a.fl)[0];
  ind.tag = (typeof PLAYER_TAGS !== 'undefined' && PLAYER_TAGS.find(t => (s5Ser(t, 'provinces', ind.date) || 0) > 0)) || (top && top.tag);
  indDraw();
}
function indDraw() {
  const body = indBody(); body.replaceChildren();
  mkId('indwho').textContent = (IND_VIEWS.find(v => v[0] === ind.view) || [])[1] + ' · ' + ind.date;
  if (ind.sync) ind.sync();
  if (!(DATA.facts[ind.date])) { body.append(s5Note('No data for this save.')); return; }
  ({power: indPower, revolution: indRevolution, states: indStates, concentration: indConcentration, rgo: indRgo,
    diversity: indDiversity, infra: indInfra, work: indWork})[ind.view](body);
}
const indOpen = r => openCountry(r.tag, ind.date);
const indPlaceList = (rows, key) => econPlaces(rows, key);

/* ---------------- Power ---------------- */
const IND_METRICS = [
  ['ipower', 'Industrial power (share of world industry)', v => v.toFixed(2) + '%'],
  ['fl', 'Factory levels', s5Int], ['fc', 'Factories', s5Int], ['fout', 'Factory output', econNum],
  ['indShare', 'Industry as a share of the nation’s output', v => v.toFixed(1) + '%'],
  ['avgLevel', 'Average factory level', v => v.toFixed(2)], ['flPerM', 'Factory levels per million people', v => v.toFixed(2)],
  ['workers', 'Craftsmen and clerks', s5Int], ['workShare', 'Craftsmen and clerks as a share of the people', v => v.toFixed(2) + '%'],
  ['rail', 'Railroad levels', s5Int], ['railPer', 'Railroad levels per province', v => v.toFixed(2)],
  ['output', 'Output (game units)', econNum], ['gdp', 'GDP (estimated, 1990 $)', econMoney], ['gdppc', 'GDP per capita (estimated, 1990 $)', econMoneyPc]];
const IND_PERHEAD = new Set(['flPerM', 'workShare', 'railPer', 'gdppc', 'indShare', 'avgLevel']);
function indPower(body) {
  const date = ind.date, {rows, world} = s5Rows(date);
  const m = IND_METRICS.find(x => x[0] === ind.metric) || IND_METRICS[0];
  const top = rows[0], top3 = rows.slice(0, 3).reduce((s, r) => s + r.ipower, 0);
  body.append(s5Tiles([
    ['Factory levels in the world', s5Int(world.fl), s5Int(world.fc) + ' factories'],
    ['Industry in the world’s output', world.output > 0 ? s5Pct(world.fout / world.output * 100) : '—', 'factories against farms, mines and artisans'],
    ['Leading industrial power', top ? nameOf(top.tag, date) : '—', top ? top.ipower.toFixed(1) + '% of world industry' : ''],
    ['The top three hold', s5Pct(top3), rows.slice(0, 3).map(r => nameOf(r.tag, date)).join(', ')],
    ['Nations with factories', s5Int(rows.filter(r => r.fl > 0).length), 'of ' + rows.length + ' holding land']]));
  const tools = econH('div', {class: 'controls ledger-toolbar'},
    econH('label', {class: 'tb-label', style: 'margin:0', text: 'Chart'}),
    s5Select(IND_METRICS.map(x => [x[0], x[1]]), ind.metric, v => { ind.metric = v; indDraw(); }, 'Figure charted'),
    s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find));
  body.append(tools);
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': m[1]});
  const fig = econH('figure', null, svg);
  body.append(fig);
  let list = rows.filter(r => r[m[0]] != null && (!IND_PERHEAD.has(m[0]) || r.pop >= S5_MIN_POP) && (m[0] === 'ipower' || r[m[0]] > 0));
  list = [...list].sort((a, b) => b[m[0]] - a[m[0]]).slice(0, 25);
  if (m[0] === 'ipower') {
    s5Stack(svg, list.map(r => ({label: r.name, tag: r.tag, date, key: r.tag, total: r.ipower,
      parts: [r.sFl, r.sFout, r.sWork, r.sRail].map(v => v * 25)})), IND_PARTS, v => v.toFixed(2) + '%', r => indOpen({tag: r.key}));
    fig.append(s5Legend(IND_PARTS));
    body.append(s5Note('Industrial power is this report’s own measure, not a number from the game: the average of a nation’s share of the world’s factory levels, factory output, craftsmen and clerks, and railroad levels. Each coloured block is one quarter of the score, so you can see why a nation ranks where it does.'));
  } else {
    s5Bars(svg, list.map(r => ({label: r.name, tag: r.tag, date, value: r[m[0]]})), m[2], r => indOpen(r));
    if (IND_PERHEAD.has(m[0])) body.append(s5Note('Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out of per-head and average charts; the table keeps them.'));
  }
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('power', {key: 'ipower', dir: -1});
  const cols = [
    {key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)},
    {key: 'ipower', label: 'Industrial power', num: true, fmt: v => v.toFixed(2) + '%', title: 'Average of the four world shares to its right'},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'fc', label: 'Factories', num: true, fmt: s5Int},
    {key: 'avgLevel', label: 'Avg level', num: true, fmt: v => v.toFixed(2), title: 'Factory levels per factory'},
    {key: 'fout', label: 'Factory output', num: true, fmt: econNum},
    {key: 'indShare', label: 'Industry share of output', num: true, fmt: v => v.toFixed(1) + '%'},
    {key: 'workers', label: 'Craftsmen + clerks', num: true, fmt: s5Int},
    {key: 'rail', label: 'Railroad levels', num: true, fmt: s5Int},
    {key: 'railPer', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(indLit(v), 0)},
    {key: 'gdppc', label: 'GDP per head', num: true, fmt: econMoneyPc}];
  function drawTable() {
    const f = ind.find, list2 = f ? rows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, list2, st, indOpen, drawTable, 400);
  }
  drawTable();
}

/* ---------------- Industrialisation tracker ---------------- */
const IND_REV_PARTS = [
  {label: 'Factory growth', colour: '#E7C464'}, {label: 'Industrial workforce', colour: '#6FB7A8'},
  {label: 'Literacy', colour: '#9C7FD0'}, {label: 'Railroad growth', colour: '#7A9CD6'}];
const s5RevCache = new Map();
/* Each nation's gain over `win` years (0 = since the first save) in four things, each turned into a place among
   its peers (0 to 100); the index is their average. */
function s5Revolution(date, win) {
  const ck = date + '|' + win;
  if (s5RevCache.has(ck)) return s5RevCache.get(ck);
  const base = s5Before(date, win);
  let out = null;
  if (base !== date) {
    const now = s5Rows(date), then = s5Rows(base), list = [], moved = [];
    for (const r of now.rows) {
      const b = then.byTag.get(r.tag);
      if (!b || r.pop < S5_MIN_POP || b.pop < S5_MIN_POP * 0.4 || r.lit == null || b.lit == null) continue;
      const grew = r.provinces / Math.max(1, b.provinces);
      if (grew > 1.6 || grew < 0.6) { moved.push({tag: r.tag, name: r.name, was: b.provinces, now: r.provinces}); continue; }
      list.push({tag: r.tag, name: r.name, r, b,
        dFl: r.fl - b.fl, dFlM: (r.fl - b.fl) / (r.pop / 1e6),
        dWork: (r.workShare || 0) - (b.workShare || 0), dLit: indLit(r.lit) - indLit(b.lit),
        dRail: (r.rail - b.rail) / Math.max(1, r.provinces)});
    }
    const place = key => {
      const v = list.map(x => x[key]).sort((a, b) => a - b);
      list.forEach(x => {
        let lo = 0, hi = 0; for (const y of v) { if (y < x[key]) lo++; else if (y === x[key]) hi++; }
        x['p_' + key] = (lo + Math.max(0, hi - 1) / 2) / Math.max(1, v.length - 1) * 100;
      });
    };
    ['dFlM', 'dWork', 'dLit', 'dRail'].forEach(place);
    list.forEach(x => { x.idx = (x.p_dFlM + x.p_dWork + x.p_dLit + x.p_dRail) / 4; });
    list.sort((a, b) => b.idx - a.idx);
    out = {base, list, moved, byTag: new Map(list.map(x => [x.tag, x]))};
  }
  s5RevCache.set(ck, out);
  return out;
}
function indRevolution(body) {
  const date = ind.date, rev = s5Revolution(date, ind.win);
  const winOpts = [[5, 'the last 5 years'], [10, 'the last 10 years'], [20, 'the last 20 years'], [0, 'the whole campaign']];
  body.append(econH('div', {class: 'controls ledger-toolbar'},
    econH('label', {class: 'tb-label', style: 'margin:0', text: 'Measured over'}),
    s5Select(winOpts, ind.win, v => { ind.win = +v; indDraw(); }, 'Window'),
    s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find)));
  if (!rev) { body.append(s5Note('This is the first save: there is nothing earlier to measure growth against. Pick a later save.')); return; }
  const list = rev.list;
  const top = list[0];
  body.append(s5Tiles([
    ['Leading industrialiser', top ? nameOf(top.tag, date) : '—', top ? 'index ' + top.idx.toFixed(0) + ' of 100' : ''],
    ['Compared with', rev.base, s5Dec(s5Yr(date) - s5Yr(rev.base), 1) + ' years earlier'],
    ['Most factory levels added', (() => { const x = [...list].sort((a, b) => b.dFl - a.dFl)[0]; return x ? nameOf(x.tag, date) : '—'; })(),
      (() => { const x = [...list].sort((a, b) => b.dFl - a.dFl)[0]; return x ? '+' + s5Int(x.dFl) + ' levels' : ''; })()],
    ['Biggest literacy gain', (() => { const x = [...list].sort((a, b) => b.dLit - a.dLit)[0]; return x ? nameOf(x.tag, date) : '—'; })(),
      (() => { const x = [...list].sort((a, b) => b.dLit - a.dLit)[0]; return x ? s5Signed(x.dLit, 1) + ' points' : ''; })()],
    ['Nations ranked', String(list.length), 'with at least ' + (S5_MIN_POP / 1000) + ',000 people']]));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Industrialisation index'});
  const fig = econH('figure', null, svg, s5Legend(IND_REV_PARTS));
  body.append(fig);
  s5Stack(svg, list.slice(0, 20).map(x => ({label: x.name, tag: x.tag, date, key: x.tag, total: x.idx,
    parts: [x.p_dFlM, x.p_dWork, x.p_dLit, x.p_dRail].map(v => v / 4)})), IND_REV_PARTS, v => v.toFixed(0), r => indOpen({tag: r.key}));
  if (rev.moved.length) body.append(s5Note('Not ranked, because their borders changed too much to compare: ' + rev.moved.sort((a, b) => b.now - a.now).slice(0, 12).map(m => m.name + ' (' + m.was + ' → ' + m.now + ' provinces)').join(', ') + (rev.moved.length > 12 ? ' and ' + (rev.moved.length - 12) + ' more' : '') + '.'));
  body.append(s5Note('The index is this report’s own measure. For each nation it takes four gains since the earlier save: factory levels added per million people, the rise in the craftsmen-and-clerks share of the people, literacy points gained, and railroad levels added per province. Each gain is turned into the nation’s place among its peers (0 to 100) and the four are averaged, so a small state that doubles its factories can outrank a giant that adds a few. Nations whose number of provinces changed by more than half are left out, since a union or a conquest would otherwise read as growth.'));
  // the leaders' index through the campaign
  const lead = list.slice(0, 8).map(x => x.tag);
  const series = lead.map(tag => ({name: nameOf(tag, date), colour: colourFor(tag), pts: []}));
  DATA.dates.forEach(d => {
    const rv = s5Revolution(d, ind.win); if (!rv) return;
    lead.forEach((tag, k) => { const x = rv.byTag.get(tag); if (x) series[k].pts.push({x: s5Yr(d), y: x.idx, d}); });
  });
  body.append(econH('h3', {class: 's5-h3', text: 'How the leaders’ index moved'}));
  body.append(s5Lines(series.filter(s => s.pts.length > 1), {min: 0, max: 100, fmt: v => String(Math.round(v)), mark: s5Yr(date),
    label: 'Industrialisation index of the leaders', onPoint: (s, p) => { ind.date = p.d; indDraw(); }}));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('rev', {key: 'idx', dir: -1});
  const cols = [
    {key: 'name', label: 'Nation', cell: x => s5Nation(x.tag, date)},
    {key: 'idx', label: 'Index', num: true, fmt: v => v.toFixed(0)},
    {key: 'dFl', label: 'Factory levels', num: true, cell: x => econH('span', {text: s5Int(x.r.fl) + ' (' + s5Signed(x.dFl, 0) + ')'}), title: 'Now, with the change'},
    {key: 'dFlM', label: 'Added per million', num: true, fmt: v => s5Signed(v, 2)},
    {key: 'dWork', label: 'Workforce share', num: true, cell: x => econH('span', {text: s5Pct(x.r.workShare, 2) + ' (' + s5Signed(x.dWork, 2) + ')'}), title: 'Craftsmen and clerks as a share of the people, with the change in points'},
    {key: 'dLit', label: 'Literacy', num: true, cell: x => econH('span', {text: s5Pct(indLit(x.r.lit), 0) + ' (' + s5Signed(x.dLit, 1) + ')'})},
    {key: 'dRail', label: 'Rail per province', num: true, cell: x => econH('span', {text: s5Dec(x.r.railPer, 2) + ' (' + s5Signed(x.dRail, 2) + ')'}), title: 'Railroad levels per province, with the change'}];
  function drawTable() {
    const f = ind.find, l2 = f ? list.filter(x => x.name.toLowerCase().includes(f) || x.tag.toLowerCase() === f) : list;
    s5Table(th, cols, l2, st, x => indOpen(x), drawTable, 300);
  }
  drawTable();
}

/* ---------------- Factories by state ---------------- */
function indNatFilter(rowsOfStates, label) {
  const date = ind.date, owners = [...new Set(rowsOfStates.map(g => g.owner))].sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  return s5Select([['', 'All nations'], ...owners.map(t => [t, nameOf(t, date)])], ind.nat, v => { ind.nat = v; indDraw(); }, label || 'Nation');
}
function indNeedMap(body) {
  const sx = s5States(ind.date);
  if (!sx.haveLayers) { body.append(s5Missing('No province data in this report.', 'This view reads the map data the scanner stores with each save. Build the report with the mod folder (so the map is included) and it appears.')); return null; }
  return sx;
}
function indStates(body) {
  const date = ind.date, sx = indNeedMap(body); if (!sx) return;
  const plants = indPlantsAt(date);
  if (plants && plants.length) return indStatesFull(body, sx, plants);
  const all = sx.states.filter(g => g.fl > 0), natTotal = new Map();
  all.forEach(g => natTotal.set(g.owner, (natTotal.get(g.owner) || 0) + g.fl));
  const rowsAll = all.map(g => ({g, key: g.key, name: g.name, owner: g.owner, nation: nameOf(g.owner, date), fl: g.fl, share: natTotal.get(g.owner) ? g.fl / natTotal.get(g.owner) * 100 : 0,
    fout: g.fout, pop: g.pop, lit: indLit(g.lit), rail: g.railPer, made: g.made, perK: g.perK, n: g.n, tag: g.owner}));
  const total = all.reduce((s, g) => s + g.fl, 0), big = [...rowsAll].sort((a, b) => b.fl - a.fl)[0];
  body.append(s5Tiles([
    ['States with factories', s5Int(all.length), 'of ' + sx.states.length + ' states'],
    ['Factory levels in them', s5Int(total), 'world total in the facts: ' + s5Int(s5Rows(date).world.fl)],
    ['Biggest industrial state', big ? big.name : '—', big ? big.nation + ' · ' + s5Int(big.fl) + ' levels' : ''],
    ['Average per state', all.length ? (total / all.length).toFixed(1) : '—', 'levels in a state that has any']]));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}), indNatFilter(all),
    s5Find(v => { ind.find = v; drawTable(); }, 'filter by state or nation', ind.find)));
  body.append(s5Missing('Single factories are not in this report.', 'This report was built by a scanner version that did not store the factories inside each state (which type, which level, how many workers), so the state is the finest grain here. Rebuild the report with the current scanner and every factory appears, with a filter by type.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('states', {key: 'fl', dir: -1});
  const cols = [
    {key: 'name', label: 'State', cell: r => econH('span', {text: r.name || '—'})},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int},
    {key: 'share', label: 'Of the nation’s', num: true, fmt: v => v.toFixed(1) + '%', title: 'Share of the nation’s factory levels'},
    {key: 'fout', label: 'Factory output', num: true, fmt: econNum},
    {key: 'pop', label: 'People', num: true, fmt: s5Int},
    {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'rail', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'made', label: 'Farm, mine and artisan output', num: true, fmt: econNum}];
  function drawTable() {
    const f = ind.find;
    let l = rowsAll.filter(r => !ind.nat || r.owner === ind.nat);
    if (f) l = l.filter(r => r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f));
    s5Table(th, cols, l, st, r => openCountry(r.owner, date), drawTable, 300);
  }
  drawTable();
}

/* ---------------- Concentration ---------------- */
function indConc(states) {
  const list = states.filter(g => g.fl > 0).sort((a, b) => b.fl - a.fl), tot = list.reduce((s, g) => s + g.fl, 0);
  const totOut = list.reduce((s, g) => s + g.fout, 0);
  let cum = 0, half = 0;
  list.forEach((g, i) => { cum += g.fl; g.cum = tot ? cum / tot * 100 : 0; if (!half && tot && cum >= tot / 2) half = i + 1; });
  const top = k => list.slice(0, k).reduce((s, g) => s + g.fl, 0) / (tot || 1) * 100;
  const hhi = list.reduce((s, g) => s + Math.pow(g.fl / (tot || 1), 2), 0);
  const outTop = k => [...list].sort((a, b) => b.fout - a.fout).slice(0, k).reduce((s, g) => s + g.fout, 0) / (totOut || 1) * 100;
  return {list, tot, half, top1: top(1), top2: top(2), top3: top(3), hhi, eff: hhi > 0 ? 1 / hhi : 0, outTop3: outTop(3), n: list.length};
}
function indConcSentence(tag, c, date, nStates) {
  if (!c.tot) return nameOf(tag, date) + ' has no factories in this save.';
  const k = c.top2 >= 50 ? 2 : 3;
  const names = c.list.slice(0, k).map(g => g.name || 'a state');
  const share = k === 2 ? c.top2 : c.top3;
  return `${share.toFixed(0)}% of ${nameOf(tag, date)}’s factory levels are in ${k === 2 ? 'just two' : 'three'} of its ${nStates} states: ${s5Join(names)}.`
    + (c.half === 1 ? ` One state alone holds more than half.` : ` Half of the industry sits in ${c.half === 2 ? 'two' : String(c.half)} states.`);
}
function indConcentration(body) {
  const date = ind.date, sx = indNeedMap(body); if (!sx) return;
  if (!sx.haveExtra) { body.append(s5Missing('No factory data per state in this save.', 'The report has no railroad / factory layer for this save.')); return; }
  const byNat = new Map();
  sx.states.forEach(g => { let a = byNat.get(g.owner); if (!a) byNat.set(g.owner, a = []); a.push(g); });
  const ranks = [];
  for (const [tag, sts] of byNat) { const c = indConc(sts); if (c.tot >= 5 && c.n >= 2) ranks.push({tag, nation: nameOf(tag, date), c, states: sts.length, tot: c.tot, top1: c.top1, top3: c.top3, eff: c.eff, outTop3: c.outTop3, lead: c.list.slice(0, 3).map(g => g.name).join(', ')}); }
  if (!ind.tag || !byNat.has(ind.tag)) ind.tag = (ranks.sort((a, b) => b.tot - a.tot)[0] || {}).tag;
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, ind.tag, v => { ind.tag = v; indDraw(); })));
  const sts = byNat.get(ind.tag) || [], c = indConc(sts);
  body.append(econH('p', {class: 's5-lead', text: indConcSentence(ind.tag, c, date, sts.length)}));
  body.append(s5Tiles([
    ['Biggest state', c.list[0] ? c.list[0].name : '—', c.list[0] ? c.top1.toFixed(0) + '% of the levels' : ''],
    ['Top three states', c.tot ? c.top3.toFixed(0) + '%' : '—', 'of factory levels'],
    ['Equivalent number of states', c.tot ? c.eff.toFixed(1) : '—', 'if industry were spread evenly'],
    ['Industrial states', String(c.n), 'of ' + sts.length + ' states'],
    ['Top three by output', c.tot ? c.outTop3.toFixed(0) + '%' : '—', 'of factory output']]));
  if (c.tot) {
    const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Factory levels by state'});
    body.append(econH('figure', null, svg));
    s5Bars(svg, c.list.slice(0, 15).map(g => ({label: g.name || 'state', value: g.fl, colour: colourFor(ind.tag), sub: (g.fl / c.tot * 100).toFixed(1) + '% · ' + g.cum.toFixed(0) + '% cumulative'})), v => s5Pl(v, 'level'));
    const th = econH('div', {id: 'indtable'}); body.append(th);
    const rows = c.list.map(g => ({name: g.name || '—', fl: g.fl, share: g.fl / c.tot * 100, cum: g.cum, fout: g.fout, pop: g.pop, popShare: 0, lit: indLit(g.lit), n: g.n}));
    const popTot = sts.reduce((s, g) => s + g.pop, 0); rows.forEach(r => { r.popShare = popTot ? r.pop / popTot * 100 : 0; });
    const st = indSort('conc', {key: 'fl', dir: -1});
    const cols = [{key: 'name', label: 'State'}, {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int},
      {key: 'share', label: 'Share', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'cum', label: 'Cumulative', num: true, fmt: v => v.toFixed(0) + '%', title: 'Running share from the biggest state down'},
      {key: 'fout', label: 'Factory output', num: true, fmt: econNum}, {key: 'popShare', label: 'Share of people', num: true, fmt: v => v.toFixed(1) + '%'},
      {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)}, {key: 'n', label: 'Provinces', num: true, fmt: String}];
    const draw = () => s5Table(th, cols, rows, st, null, draw);
    draw();
  }
  body.append(econH('h3', {class: 's5-h3', text: 'Which nations keep their industry in a few places'}));
  body.append(s5Note('Nations with at least five factory levels in two or more states, most concentrated first. Click a nation to look at it above.'));
  const th2 = econH('div', {id: 'indtable2'}); body.append(th2);
  const st2 = indSort('concw', {key: 'top3', dir: -1});
  const cols2 = [{key: 'nation', label: 'Nation', cell: r => { const b = s5Nation(r.tag, date); b.onclick = e => { e.stopPropagation(); ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }; return b; }},
    {key: 'tot', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'states', label: 'States', num: true, fmt: String},
    {key: 'top1', label: 'Biggest state', num: true, fmt: v => v.toFixed(0) + '%'}, {key: 'top3', label: 'Top three', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'eff', label: 'Equivalent states', num: true, fmt: v => v.toFixed(1), title: '1 divided by the sum of squared shares'},
    {key: 'outTop3', label: 'Top three by output', num: true, fmt: v => v.toFixed(0) + '%'}, {key: 'lead', label: 'Leading states'}];
  const draw2 = () => s5Table(th2, cols2, ranks, st2, r => { ind.tag = r.tag; indDraw(); }, draw2, 100);
  draw2();
}

/* ---------------- Resources: provinces and goods ---------------- */
function indRgo(body) {
  const date = ind.date, sx = indNeedMap(body); if (!sx) return;
  if (!sx.haveOut) { body.append(s5Missing('No output per province in this save.', 'The report has no province output layer for this save.')); return; }
  const rg = indRgoAt(date);
  const provs = sx.provs.filter(p => p.made > 0 || (rg && rg.has(p.pid)));
  const rowsAll = provs.map(p => { const j = rg && rg.get(p.pid);
    return {pid: p.pid, name: mapProvinceName(p.pid, date), state: p.g.name, owner: p.owner, nation: nameOf(p.owner, date), tag: p.owner,
      pop: p.pop, lit: indLit(p.lit), made: p.made, perK: p.pop > 0 ? p.made / p.pop * 1000 : 0, culture: p.g.culture, rail: p.rail,
      good: j ? j.good : '', goodName: j ? gameName(j.good) : '', workers: j ? j.workers : null,
      workShare: j && p.pop > 0 ? j.workers / p.pop * 100 : null}; });
  if (ind.good && !(rg && rowsAll.some(r => r.good === ind.good))) ind.good = '';
  const totMade = rowsAll.reduce((s, r) => s + r.made, 0), best = [...rowsAll].sort((a, b) => b.made - a.made)[0];
  const tiles = [
    ['Provinces producing', s5Int(rowsAll.length)], ['Their daily output', econNum(totMade), 'farms, mines, plantations and artisans'],
    ['Richest province', best ? best.name : '—', best ? best.nation + ' · ' + econNum(best.made) : '']];
  if (!rg) tiles.push(['Output per 1,000 people', rowsAll.length ? (totMade / rowsAll.reduce((s, r) => s + r.pop, 0) * 1000).toFixed(2) : '—', 'world average']);
  if (rg) {
    const byGood = indGoodWorkers(rowsAll, true), lead = byGood[0], wk = byGood.reduce((s, x) => s + x.workers, 0);
    tiles.push(['People working RGOs', s5Big(wk), byGood.length + ' different resources']);
    if (lead) tiles.push(['Most-worked resource', gameName(lead.good), s5Pct(wk ? lead.workers / wk * 100 : 0, 0) + ' of RGO workers · ' + s5Int(lead.n) + ' provinces']);
  }
  body.append(s5Tiles(tiles));
  const bar = econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    indNatFilter(provs.map(p => ({owner: p.owner}))));
  if (rg) {
    const gl = indGoodWorkers(rowsAll, true);
    bar.append(econH('label', {class: 'tb-label', style: 'margin:0', text: 'Resource'}),
      s5Select([['', 'All resources'], ...gl.map(x => [x.good, gameName(x.good)])], ind.good, v => { ind.good = v; indDraw(); }, 'Resource'));
  }
  bar.append(s5Find(v => { ind.find = v; drawTable(); }, 'filter by province, state or nation', ind.find));
  body.append(bar);
  if (rg) { indCheckNote(body, date); indRgoWorkersChart(body, rowsAll); }
  else body.append(s5Missing('Which resource a province produces, and how many work it, is not in this report.', 'Each province in the save names its resource (grain, coal, cotton …) and lists the pops employed in it. This report was built by a scanner version that did not store that, so the table below ranks provinces by total output only. Rebuild the report with the current scanner and the resource and its workers appear here.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort(rg ? 'rgo2' : 'rgo', {key: 'made', dir: -1});
  const cols = [
    {key: 'name', label: 'Province'}, {key: 'state', label: 'State'},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)}];
  if (rg) cols.push({key: 'goodName', label: 'Resource', cell: r => r.good ? econGoodCell(r.good) : econH('span', {text: '—'}), title: 'The good the province’s RGO makes'},
    {key: 'workers', label: 'Workers', num: true, fmt: s5Int, title: 'People employed in the province’s RGO'},
    {key: 'workShare', label: 'Of its people', num: true, fmt: v => v.toFixed(0) + '%', title: 'RGO workers as a share of the province’s people'});
  cols.push({key: 'made', label: 'Output', num: true, fmt: econNum, title: 'What the province’s RGO and artisans made in a day, in game units'},
    {key: 'perK', label: 'Per 1,000 people', num: true, fmt: v => v.toFixed(2)},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'culture', label: 'Main culture', fmt: v => v ? cultureName(v) : '—'});
  function drawTable() {
    const f = ind.find;
    let l = rowsAll.filter(r => (!ind.nat || r.owner === ind.nat) && (!ind.good || r.good === ind.good));
    if (f) l = l.filter(r => r.name.toLowerCase().includes(f) || r.state.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f) || r.goodName.toLowerCase().includes(f));
    s5Table(th, cols, l, st, r => openCountry(r.owner, date), drawTable, 250);
  }
  drawTable();
  indGoodsRgo(body);
}
function indGoodsRgo(body) {
  const date = ind.date, gdate = econGoodsDate(date), by = gdate ? DATA.econ[gdate] : null;
  body.append(econH('h3', {class: 's5-h3', text: 'What the world’s RGOs produce' + (gdate ? ' · ' + gdate : '')}));
  if (!by) { body.append(s5Note('No per-good figures in this report.')); return; }
  const goods = new Map();
  for (const tag in by) for (const g in by[tag]) {
    const v = by[tag][g][2]; if (!(v > 0)) continue;
    let o = goods.get(g); if (!o) goods.set(g, o = {good: g, name: gameName(g), cat: DATA.categoryLabels[DATA.goodCategory[g]] || '', total: 0, list: []});
    o.total += v; o.list.push({tag, v});
  }
  const world = [...goods.values()].reduce((s, o) => s + o.total, 0);
  const rows = [...goods.values()].map(o => {
    o.list.sort((a, b) => b.v - a.v);
    return {...o, producers: o.list.length, share: world ? o.total / world * 100 : 0,
      top: o.list.slice(0, 3).map(x => nameOf(x.tag, date) + ' ' + (x.v / o.total * 100).toFixed(0) + '%').join(' · '), lead: o.list[0].tag,
      leadShare: o.list[0].v / o.total * 100};
  });
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5Select([['', 'The world'], ...tagsAt(date).filter(t => by[t]).sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date))).map(t => [t, nameOf(t, date)])], ind.rgoNat || '', v => { ind.rgoNat = v; indDraw(); window.scrollTo(0, document.body.scrollHeight); }, 'Nation')));
  const t = ind.rgoNat;
  if (t && by[t]) {
    const mine = Object.keys(by[t]).map(g => ({label: gameName(g), value: by[t][g][2], colour: goodColour(g), sub: world ? (by[t][g][2] / (goods.get(g) || {total: 1}).total * 100).toFixed(0) + '% of the world’s' : ''})).filter(x => x.value > 0).sort((a, b) => b.value - a.value).slice(0, 14);
    const tot = mine.reduce((s, x) => s + x.value, 0);
    body.append(s5Note(nameOf(t, date) + '’s RGOs: ' + econNum(tot) + ' output in all. The note beside each bar is its share of the world’s output of that good.'));
    const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'RGO output by good'});
    body.append(econH('figure', null, svg)); s5Bars(svg, mine, econNum, null);
    return;
  }
  const th = econH('div', {id: 'indtable3'}); body.append(th);
  const st = indSort('goods', {key: 'total', dir: -1});
  const cols = [{key: 'name', label: 'Good', cell: r => econGoodCell(r.good)}, {key: 'cat', label: 'Kind'},
    {key: 'total', label: 'RGO output', num: true, fmt: econNum}, {key: 'share', label: 'Of all RGO output', num: true, fmt: v => v.toFixed(1) + '%'},
    {key: 'producers', label: 'Producers', num: true, fmt: String}, {key: 'leadShare', label: 'Top producer’s share', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'top', label: 'Leading producers'}];
  const draw = () => s5Table(th, cols, rows, st, r => { selectTab('tab-economy'); econOpen('good', r.good); }, draw);
  draw();
}

/* ---------------- Diversification ---------------- */
const s5DivCache = new Map();
/* a nation's output by good at the world price, as shares; the equivalent number of goods is 1 / sum of squared shares */
function s5Diversity(date) {
  const gdate = econGoodsDate(date), ck = gdate + '|' + date;
  if (s5DivCache.has(ck)) return s5DivCache.get(ck);
  const by = gdate ? DATA.econ[gdate] : null, out = [];
  if (by) for (const tag in by) {
    const rowNow = s5Rows(date).byTag.get(tag); if (!rowNow) continue;
    const parts = []; let tot = 0; const cats = {};
    for (const g in by[tag]) {
      const price = econPrice(g, gdate), q = by[tag][g][0];
      if (price == null || !(q > 0)) continue;
      const v = q * price; parts.push({good: g, v}); tot += v;
      const c = DATA.goodCategory[g] || 'other'; cats[c] = (cats[c] || 0) + v;
    }
    if (!(tot > 0) || parts.length < 1) continue;
    parts.sort((a, b) => b.v - a.v);
    const hhi = parts.reduce((s, p) => s + Math.pow(p.v / tot, 2), 0);
    const r = {tag, name: rowNow.name, pop: rowNow.pop, tot, parts, cats, n: parts.length, hhi, eff: 1 / hhi, top1: parts[0].v / tot * 100,
      top3: parts.slice(0, 3).reduce((s, p) => s + p.v, 0) / tot * 100, lead: parts[0].good, raw: (cats.raw || 0) / tot * 100,
      rgoShare: rowNow.output > 0 ? rowNow.rgo / rowNow.output * 100 : null};
    r.band = r.eff < 4 ? 'Concentrated' : r.eff < 8 ? 'Narrow' : r.eff < 14 ? 'Balanced' : 'Diversified';
    out.push(r);
  }
  const res = {gdate, rows: out, byTag: new Map(out.map(r => [r.tag, r]))};
  s5DivCache.set(ck, res);
  return res;
}
const IND_CATCOL = {raw: '#8FB569', industrial: '#7A9CD6', consumer: '#D98C5F', military: '#C86B6B', other: '#B9A36A'};
function indDiversity(body) {
  const date = ind.date, dv = s5Diversity(date);
  if (!dv.rows.length) { body.append(s5Note('This report has no per-good output to measure diversification with.')); return; }
  const rows = dv.rows.filter(r => r.pop >= S5_MIN_POP);
  if (!ind.tag || !dv.byTag.has(ind.tag)) ind.tag = [...rows].sort((a, b) => b.tot - a.tot)[0].tag;
  const narrow = [...rows].filter(r => r.tot > 0).sort((a, b) => a.eff - b.eff)[0], wide = [...rows].sort((a, b) => b.eff - a.eff)[0];
  body.append(s5Tiles([
    ['Most dependent on a few goods', narrow ? nameOf(narrow.tag, date) : '—', narrow ? gameName(narrow.lead) + ' is ' + narrow.top1.toFixed(0) + '% of its output' : ''],
    ['Most diversified', wide ? nameOf(wide.tag, date) : '—', wide ? wide.eff.toFixed(1) + ' equivalent goods' : ''],
    ['Median equivalent goods', rows.length ? [...rows].sort((a, b) => a.eff - b.eff)[Math.floor(rows.length / 2)].eff.toFixed(1) : '—', rows.length + ' nations'],
    ['Goods measured at', dv.gdate, 'the nearest save that has per-good figures']]));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, ind.tag, v => { ind.tag = v; indDraw(); }), s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find)));
  const r = dv.byTag.get(ind.tag);
  if (r) {
    body.append(econH('p', {class: 's5-lead', text: `${nameOf(ind.tag, date)} makes ${r.n} goods; ${gameName(r.lead)} is ${r.top1.toFixed(0)}% of the value and the top three are ${r.top3.toFixed(0)}%. It behaves like a nation with ${r.eff.toFixed(1)} equally big industries (${r.band.toLowerCase()}); ${r.raw.toFixed(0)}% of its output is raw materials.`}));
    const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Output by good'});
    body.append(econH('figure', null, svg));
    s5Bars(svg, r.parts.slice(0, 14).map(p => ({label: gameName(p.good), value: p.v, colour: goodColour(p.good), sub: (p.v / r.tot * 100).toFixed(1) + '%'})), econNum);
    const cdefs = Object.keys(IND_CATCOL).map(k => ({label: DATA.categoryLabels[k] || k, colour: IND_CATCOL[k], k}));
    const mix = econH('div', {class: 's5-mix'});
    cdefs.forEach(d => { const w = (r.cats[d.k] || 0) / r.tot * 100; if (w > 0) { const s = econH('span', {title: d.label + ' ' + w.toFixed(1) + '%', text: w >= 7 ? d.label + ' ' + w.toFixed(0) + '%' : ''}); s.style.width = w + '%'; s.style.background = d.colour; mix.append(s); } });
    body.append(econH('h3', {class: 's5-h3', text: 'What kind of goods it makes'}), mix, s5Legend(cdefs));
  }
  body.append(s5Note('Output by good is the quantity made times the world price at that save. The “equivalent number of goods” is 1 divided by the sum of squared shares: a nation whose output is split evenly between ten goods scores 10, one that lives off a single good scores 1. Under 4 is concentrated, 4–8 narrow, 8–14 balanced, above that diversified. Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('div', {key: 'eff', dir: 1});
  const cols = [{key: 'name', label: 'Nation', cell: x => s5Nation(x.tag, date)}, {key: 'eff', label: 'Equivalent goods', num: true, fmt: v => v.toFixed(1)},
    {key: 'band', label: 'Dependence'}, {key: 'n', label: 'Goods made', num: true, fmt: String},
    {key: 'lead', label: 'Main good', fmt: v => gameName(v)}, {key: 'top1', label: 'Main good’s share', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'top3', label: 'Top three', num: true, fmt: v => v.toFixed(0) + '%'}, {key: 'raw', label: 'Raw materials', num: true, fmt: v => v.toFixed(0) + '%'},
    {key: 'rgoShare', label: 'Farms and mines in output', num: true, fmt: v => v.toFixed(0) + '%', title: 'RGO output as a share of the nation’s farm, mine and factory output'}];
  function drawTable() {
    const f = ind.find, l = f ? rows.filter(x => x.name.toLowerCase().includes(f) || x.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, l, st, x => { ind.tag = x.tag; indDraw(); window.scrollTo(0, 0); }, drawTable, 300);
  }
  drawTable();
}

/* ---------------- Infrastructure ---------------- */
function indInfra(body) {
  const date = ind.date, {rows, world} = s5Rows(date), sx = s5States(date);
  const withRail = rows.filter(r => r.provinces >= 4);
  const best = [...withRail].sort((a, b) => b.railPer - a.railPer)[0];
  const bestSt = sx.haveExtra ? [...sx.states].filter(g => g.n >= 2).sort((a, b) => b.railPer - a.railPer)[0] : null;
  body.append(s5Tiles([
    ['Railroad levels in the world', s5Int(world.rail), (world.provinces ? (world.rail / world.provinces).toFixed(2) : '—') + ' per province'],
    ['Best-connected nation', best ? nameOf(best.tag, date) : '—', best ? best.railPer.toFixed(2) + ' levels per province' : ''],
    ['Best-connected state', bestSt ? bestSt.name : '—', bestSt ? nameOf(bestSt.owner, date) + ' · ' + bestSt.railPer.toFixed(2) + ' per province' : 'needs the map data'],
    ['Nations with railroads', s5Int(rows.filter(r => r.rail > 0).length), 'of ' + rows.length]]));
  body.append(econH('div', {class: 'controls ledger-toolbar'},
    econH('button', {type: 'button', text: 'Railroads on the world map', onclick: () => s5ShowOnMap('p:railroad', date)}),
    econH('button', {type: 'button', text: 'Factory levels on the world map', onclick: () => s5ShowOnMap('p:factories', date)}),
    econH('button', {type: 'button', text: 'Forts on the world map', onclick: () => s5ShowOnMap('p:fort', date)}),
    s5Find(v => { ind.find = v; drawNations(); drawRegions && drawRegions(); }, 'filter by nation or state', ind.find)));
  body.append(econH('h3', {class: 's5-h3', text: 'Nations by railroads'}));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Railroad levels per province'});
  body.append(econH('figure', null, svg));
  s5Bars(svg, [...withRail].filter(r => r.railPer > 0).sort((a, b) => b.railPer - a.railPer).slice(0, 25).map(r => ({label: r.name, tag: r.tag, date, key: r.tag, value: r.railPer, sub: s5Int(r.rail) + ' levels'})), v => v.toFixed(2) + ' per province', r => openCountry(r.key, date));
  body.append(s5Note('Railroad levels per province, for nations with at least four provinces.'));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('infra', {key: 'railPer', dir: -1});
  const cols = [{key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)}, {key: 'rail', label: 'Railroad levels', num: true, fmt: s5Int},
    {key: 'railPer', label: 'Per province', num: true, fmt: v => v.toFixed(2)}, {key: 'sRail', label: 'Share of world', num: true, fmt: v => (v * 100).toFixed(1) + '%'},
    {key: 'railM', label: 'Per million people', num: true, fmt: v => v.toFixed(2)}, {key: 'provinces', label: 'Provinces', num: true, fmt: String},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(indLit(v), 0)}];
  rows.forEach(r => { r.railM = r.pop >= S5_MIN_POP ? r.rail / (r.pop / 1e6) : null; });
  function drawNations() {
    const f = ind.find, l = f ? rows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, l, st, r => openCountry(r.tag, date), drawNations, 120);
  }
  drawNations();
  let drawRegions = null;
  body.append(econH('h3', {class: 's5-h3', text: 'The most developed regions'}));
  if (!sx.haveExtra) { body.append(s5Missing('Region figures need the map data.', 'This report has no province layer for this save.')); return; }
  const pool = sx.states.filter(g => g.pop >= 100000 && g.n >= 1);
  const place = key => { const v = pool.map(g => g[key] || 0).sort((a, b) => a - b); pool.forEach(g => { const x = g[key] || 0; let lo = 0, eq = 0; for (const y of v) { if (y < x) lo++; else if (y === x) eq++; } g['p_' + key] = (lo + Math.max(0, eq - 1) / 2) / Math.max(1, v.length - 1) * 100; }); };
  pool.forEach(g => { g.flPer = g.n ? g.fl / g.n : 0; g.litP = indLit(g.lit) || 0; });
  ['railPer', 'flPer', 'litP', 'perK'].forEach(place);
  pool.forEach(g => { g.dev = (g.p_railPer + g.p_flPer + g.p_litP + g.p_perK) / 4; });
  body.append(s5Note('Development score (0–100) is this report’s own measure: the average of the state’s place among all states in railroad levels per province, factory levels per province, literacy and output per 1,000 people. States under 100,000 people are left out.'));
  const th2 = econH('div', {id: 'indtable2'}); body.append(th2);
  const st2 = indSort('region', {key: 'dev', dir: -1});
  const rrows = pool.map(g => ({key: g.key, name: g.name, owner: g.owner, tag: g.owner, nation: nameOf(g.owner, date), dev: g.dev, railPer: g.railPer, flPer: g.flPer, fl: g.fl, lit: g.litP, perK: g.perK, pop: g.pop}));
  const cols2 = [{key: 'name', label: 'State'}, {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'dev', label: 'Score', num: true, fmt: v => v.toFixed(0)}, {key: 'railPer', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'fl', label: 'Factory levels', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'perK', label: 'Output per 1,000', num: true, fmt: v => v.toFixed(2)}, {key: 'pop', label: 'People', num: true, fmt: s5Int}];
  drawRegions = () => {
    const f = ind.find, l = f ? rrows.filter(r => r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f)) : rrows;
    s5Table(th2, cols2, l, st2, r => openCountry(r.owner, date), drawRegions, 60);
  };
  drawRegions();
}

/* ---------------- Workforce ---------------- */
const IND_OCC = [['farmers', 'Farmers', '#8FB569'], ['labourers', 'Labourers', '#B9A36A'], ['serfs', 'Serfs', '#9A8466'], ['slaves', 'Slaves', '#8A5A5A'],
  ['craftsmen', 'Craftsmen', '#E7C464'], ['clerks', 'Clerks', '#6FB7A8'], ['artisans', 'Artisans', '#D98C5F'], ['soldiers', 'Soldiers', '#C86B6B'],
  ['upper', 'Aristocrats, capitalists, bureaucrats, clergy, officers', '#9C7FD0']];
function indOccOf(r) {
  const p = r.po || {}, o = {};
  ['farmers', 'labourers', 'serfs', 'slaves', 'craftsmen', 'clerks', 'artisans', 'soldiers'].forEach(k => { o[k] = p[k] || 0; });
  o.upper = (p.aristocrats || 0) + (p.capitalists || 0) + (p.bureaucrats || 0) + (p.clergymen || 0) + (p.officers || 0);
  return o;
}
function indWork(body) {
  const date = ind.date, {rows} = s5Rows(date), have = rows.filter(r => r.pop > 0 && Object.keys(r.po || {}).length);
  if (!have.length) { body.append(s5Note('No pop-type figures in this save.')); return; }
  if (!ind.tag || !have.some(r => r.tag === ind.tag)) ind.tag = [...have].sort((a, b) => b.pop - a.pop)[0].tag;
  const world = {}; IND_OCC.forEach(o => { world[o[0]] = 0; });
  have.forEach(r => { const o = indOccOf(r); for (const k in o) world[k] += o[k]; });
  const wp = have.reduce((s, r) => s + r.pop, 0);
  const jobs = indJobsAt(date);
  const tiles = [
    ['People in the world', s5Big(wp), have.length + ' nations'],
    ['On the land', s5Pct((world.farmers + world.labourers + world.serfs + world.slaves) / wp * 100), 'farmers, labourers, serfs and slaves'],
    ['In industry', s5Pct((world.craftsmen + world.clerks) / wp * 100, 2), 'craftsmen and clerks'],
    ['Artisans', s5Pct(world.artisans / wp * 100), 'working at home'],
    ['Soldiers', s5Pct(world.soldiers / wp * 100, 2)]];
  if (jobs) {
    let pop = 0, un = 0; have.forEach(r => { const u = indUnemp(r, jobs); pop += u.pop; un += u.un; });
    tiles.pop(); tiles[3][2] = 'working at home · soldiers ' + s5Pct(world.soldiers / wp * 100, 1);
    tiles.push(['Without work', s5Big(un), s5Pct(pop ? un / pop * 100 : 0, 1) + ' of ' + s5Join(jobs.types.map(t => indOccLabel(t).toLowerCase()))]);
  }
  body.append(s5Tiles(tiles));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, ind.tag, v => { ind.tag = v; indDraw(); }), s5Find(v => { ind.find = v; drawTable(); }, 'filter the table', ind.find)));
  const me = have.find(r => r.tag === ind.tag);
  if (me) {
    const o = indOccOf(me), parts = IND_OCC.map(x => ({k: x[0], label: x[1], colour: x[2], v: o[x[0]]})).filter(x => x.v > 0).sort((a, b) => b.v - a.v);
    body.append(econH('h3', {class: 's5-h3', text: nameOf(me.tag, date) + ': ' + s5Big(me.pop) + ' people'}));
    const mix = econH('div', {class: 's5-mix'});
    parts.forEach(p => { const w = p.v / me.pop * 100; const s = econH('span', {title: p.label + ' ' + w.toFixed(1) + '% · ' + s5Int(p.v), text: w >= 6 ? p.label.split(',')[0] + ' ' + w.toFixed(0) + '%' : ''}); s.style.width = w + '%'; s.style.background = p.colour; mix.append(s); });
    body.append(mix, s5Legend(parts.map(p => ({label: p.label + ' · ' + s5Int(p.v), colour: p.colour}))));
    body.append(econH('p', {class: 's5-lead', text: `${nameOf(me.tag, date)} has ${s5Int(me.workers)} craftsmen and clerks for ${s5Int(me.fl)} factory levels` + (me.fl > 0 ? ` (${(me.workers / me.fl).toFixed(0)} for each level)` : '') + `, against ${s5Int(o.farmers + o.labourers + o.serfs + o.slaves)} people on the land.`}));
  }
  if (jobs) indUnemployment(body, have, jobs, me);
  else body.append(s5Missing('Unemployment is not in this report.', 'The game works out who has a job (farm and mine workers in each province, factory staff in each state). This report was built by a scanner version that did not store it, so the figures here are the occupations themselves. Rebuild the report with the current scanner and the unemployed craftsmen, clerks, labourers and farmers of every nation appear here.'));
  body.append(econH('h3', {class: 's5-h3', text: 'What people do, nation by nation'}));
  const th = econH('div', {id: 'indtable'}); body.append(th);
  const st = indSort('work', {key: 'pop', dir: -1});
  const trows = have.map(r => { const o = indOccOf(r); const p = k => r.pop > 0 ? o[k] / r.pop * 100 : 0;
    return {tag: r.tag, name: r.name, pop: r.pop, farm: p('farmers'), lab: p('labourers'), dep: p('serfs') + p('slaves'), craft: p('craftsmen'), clerk: p('clerks'), art: p('artisans'), sold: p('soldiers'), upper: p('upper'),
      perLevel: r.fl > 0 ? r.workers / r.fl : null}; });
  const pc = v => v.toFixed(1) + '%';
  const cols = [{key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)}, {key: 'pop', label: 'People', num: true, fmt: s5Int},
    {key: 'farm', label: 'Farmers', num: true, fmt: pc}, {key: 'lab', label: 'Labourers', num: true, fmt: pc}, {key: 'dep', label: 'Serfs and slaves', num: true, fmt: pc},
    {key: 'craft', label: 'Craftsmen', num: true, fmt: pc}, {key: 'clerk', label: 'Clerks', num: true, fmt: pc}, {key: 'art', label: 'Artisans', num: true, fmt: pc},
    {key: 'sold', label: 'Soldiers', num: true, fmt: pc}, {key: 'upper', label: 'Upper classes', num: true, fmt: pc, title: 'Aristocrats, capitalists, bureaucrats, clergy and officers'},
    {key: 'perLevel', label: 'Craftsmen + clerks per factory level', num: true, fmt: v => v.toFixed(0)}];
  function drawTable() {
    const f = ind.find, l = f ? trows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : trows;
    s5Table(th, cols, l, st, r => { ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }, drawTable, 300);
  }
  drawTable();
}

/* =============== Single factories, resources and jobs: DATA.industry (scanner step 52) =============== */
const indX = () => (typeof DATA !== 'undefined' && DATA.industry) || null;
const indCap = k => k ? k.charAt(0).toUpperCase() + k.slice(1) : k;
const indBld = k => (DATA.names || {})[k] || indCap((k || '').replace(/_/g, ' '));
const indXCache = new Map();
/* The scanner counts workers in the game's pop sizes, like every other count in the report; the page shows people (POP_SCALE per pop-size unit),
   so workers are scaled here, where they come in, and everything below compares like with like. */
/* every factory of a save: where, whose, what, how big, how many work in it, what it made in a day */
function indPlantsAt(date) {
  const X = indX(), a = X && X.plants && X.plants[date];
  if (!a || !a.length) return null;
  const ck = 'p|' + date; if (indXCache.has(ck)) return indXCache.get(ck);
  const sx = s5States(date), out = [];
  for (let i = 0; i + 6 < a.length; i += 7) {
    const pid = a[i], owner = X.owners[a[i + 1]], pr = sx.byProv ? sx.byProv.get(pid) : null, g = pr ? pr.g : null;
    const state = (g && g.name) || (typeof mapStateName === 'function' && mapStateName(pid, date)) || ('Province ' + pid);
    out.push({pid, owner, tag: owner, nation: nameOf(owner, date), type: X.buildings[a[i + 2]], typeName: indBld(X.buildings[a[i + 2]]),
      level: a[i + 3], workers: a[i + 4] * POP_SCALE, income: a[i + 5] / 100, sub: a[i + 6] === 1, g, state, skey: g ? g.key : 'p' + pid,
      perLevel: a[i + 3] > 0 ? a[i + 4] * POP_SCALE / a[i + 3] : null});
  }
  indXCache.set(ck, out);
  return out;
}
/* province -> {good, workers} for every RGO that names a good */
function indRgoAt(date) {
  const X = indX(), a = X && X.rgo && X.rgo[date];
  if (!a || !a.length) return null;
  const ck = 'r|' + date; if (indXCache.has(ck)) return indXCache.get(ck);
  const m = new Map();
  for (let i = 0; i + 2 < a.length; i += 3) m.set(a[i], {good: X.goods[a[i + 1]], workers: a[i + 2] * POP_SCALE});
  indXCache.set(ck, m);
  return m;
}
/* {types, byTag: tag -> type -> {rgo, fac}}: who works where, by pop type; types = the kinds that have jobs at all */
function indJobsAt(date) {
  const X = indX(), a = X && X.jobs && X.jobs[date];
  if (!a || !a.length) return null;
  const ck = 'j|' + date; if (indXCache.has(ck)) return indXCache.get(ck);
  const byTag = new Map(), seen = new Set();
  for (let i = 0; i + 3 < a.length; i += 4) {
    const tag = X.owners[a[i]], t = X.popTypes[a[i + 1]];
    let m = byTag.get(tag); if (!m) byTag.set(tag, m = new Map());
    const j = m.get(t) || {rgo: 0, fac: 0}; j.rgo += a[i + 2] * POP_SCALE; j.fac += a[i + 3] * POP_SCALE; m.set(t, j);
    if (a[i + 2] + a[i + 3] > 0) seen.add(t);
  }
  const order = IND_OCC.map(o => o[0]);
  const types = [...seen].sort((x, y) => (order.indexOf(x) < 0 ? 99 : order.indexOf(x)) - (order.indexOf(y) < 0 ? 99 : order.indexOf(y)));
  const res = {types, byTag};
  indXCache.set(ck, res);
  return res;
}
const indOccLabel = t => { const o = IND_OCC.find(x => x[0] === t); return o ? o[1] : indCap(t); };
/* a worker record that names a pop the province lacks says the pop types were numbered wrongly (the mod's pop types were not read) */
function indCheckNote(body, date) {
  const X = indX(), c = X && X.check && X.check[date];
  if (c && c[1] > 0.01 * (c[0] + c[1]))
    body.append(s5Missing('Worker figures may be off.', s5Int(c[1]) + ' of ' + s5Int(c[0] + c[1]) + ' employment records in this save did not fit the province’s people. That happens when the scanner was run without the mod that adds pop types (serfs, say), so the game’s pop-type numbers were read in the wrong order. Run it with the mod folder and the figures are right.'));
}

/* ---------------- Factories by state, with single factories ---------------- */
function indStatesFull(body, sx, plants) {
  const date = ind.date;
  const groups = new Map();
  for (const p of plants) {
    let g = groups.get(p.skey);
    if (!g) groups.set(p.skey, g = {key: p.skey, name: p.state, owner: p.owner, tag: p.owner, nation: p.nation, plants: [],
      pop: p.g ? p.g.pop : null, lit: p.g ? indLit(p.g.lit) : null, rail: p.g ? p.g.railPer : null, made: p.g ? p.g.made : null});
    g.plants.push(p);
  }
  const glist = [...groups.values()];
  if (ind.state && !groups.has(ind.state)) ind.state = null;
  const inNat = p => !ind.nat || p.owner === ind.nat;
  const scope = plants.filter(inNat);
  const types = new Map();
  for (const p of scope) {
    let t = types.get(p.type); if (!t) types.set(p.type, t = {type: p.type, n: 0, levels: 0, workers: 0, income: 0});
    t.n++; t.levels += p.level; t.workers += p.workers; t.income += p.income;
  }
  const allTypes = new Map(); plants.forEach(p => allTypes.set(p.type, (allTypes.get(p.type) || 0) + p.level));
  if (ind.type && !allTypes.has(ind.type)) ind.type = '';
  const tlist = [...types.values()].sort((a, b) => b.levels - a.levels);
  const levels = scope.reduce((s, p) => s + p.level, 0), workers = scope.reduce((s, p) => s + p.workers, 0);
  const subs = scope.filter(p => p.sub).length;
  const stateN = new Set(scope.map(p => p.skey)).size;
  body.append(s5Tiles([
    ['Factories', s5Int(scope.length), s5Int(levels) + ' levels' + (ind.nat ? ' · ' + nameOf(ind.nat, date) : ' in the world')],
    ['People working in them', s5Big(workers), levels > 0 ? s5Int(workers / levels) + ' for each level' : ''],
    ['Most built', tlist[0] ? indBld(tlist[0].type) : '—', tlist[0] ? s5Int(tlist[0].n) + ' factories · ' + s5Int(tlist[0].levels) + ' levels' : ''],
    ['States with factories', s5Int(stateN), 'of ' + sx.states.length + ' states'],
    ['Subsidised', scope.length ? s5Pct(subs / scope.length * 100, 0) : '—', s5Int(subs) + ' factories kept going by the state']]));
  const bar = econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}), indNatFilter(glist),
    econH('label', {class: 'tb-label', style: 'margin:0', text: 'Factory type'}),
    s5Select([['', 'All types'], ...[...allTypes.entries()].sort((a, b) => b[1] - a[1]).map(([k]) => [k, indBld(k)])], ind.type, v => { ind.type = v; indDraw(); }, 'Factory type'),
    s5Find(v => { ind.find = v; drawStates(); drawPlants(); }, 'filter by state, nation or type', ind.find));
  body.append(bar);
  body.append(econH('h3', {class: 's5-h3', text: 'What is built' + (ind.nat ? ' in ' + nameOf(ind.nat, date) : ' in the world')}));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Factory levels by type'});
  body.append(econH('figure', null, svg));
  s5Bars(svg, tlist.slice(0, 20).map(t => ({label: indBld(t.type), key: t.type, value: t.levels, colour: t.type === ind.type ? 'var(--ember, #D98C5F)' : undefined,
    sub: s5Int(t.n) + ' factories · ' + s5Big(t.workers) + ' workers'})), v => s5Pl(v, 'level'),
    r => { ind.type = ind.type === r.key ? '' : r.key; indDraw(); });
  body.append(s5Note('Bars are factory levels by type; click one to look at that type only (click again to clear). A factory’s output is what it made in its last day, in game units.'));
  body.append(econH('h3', {class: 's5-h3', text: 'States' + (ind.type ? ' · ' + indBld(ind.type) : '')}));
  const th = econH('div', {class: 'ind-states'}); body.append(th);
  const info = econH('div', {class: 'ind-sel'});
  body.append(econH('h3', {class: 's5-h3', text: 'Factories'}), info);
  const tp = econH('div', {class: 'ind-plants'}); body.append(tp);
  const st = indSort('states2', {key: 'levels', dir: -1}), sp = indSort('plants', {key: 'workers', dir: -1});
  const rowsAll = glist.map(g => ({g, key: g.key, name: g.name, owner: g.owner, tag: g.owner, nation: g.nation, pop: g.pop, lit: g.lit, rail: g.rail, made: g.made}));
  const natLevels = new Map();
  function stateRows() {
    const f = ind.find; natLevels.clear();
    const out = [];
    for (const r of rowsAll) {
      if (ind.nat && r.owner !== ind.nat) continue;
      const ps = r.g.plants.filter(p => !ind.type || p.type === ind.type);
      if (!ps.length) continue;
      if (f && !(r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f) || ps.some(p => p.typeName.toLowerCase().includes(f)))) continue;
      const lv = ps.reduce((s, p) => s + p.level, 0), bt = new Map(); ps.forEach(p => bt.set(p.type, (bt.get(p.type) || 0) + p.level));
      const main = [...bt.entries()].sort((a, b) => b[1] - a[1])[0];
      natLevels.set(r.owner, (natLevels.get(r.owner) || 0) + lv);
      out.push({...r, n: ps.length, levels: lv, workers: ps.reduce((s, p) => s + p.workers, 0), income: ps.reduce((s, p) => s + p.income, 0),
        nTypes: bt.size, main: indBld(main[0]), perLevel: lv > 0 ? ps.reduce((s, p) => s + p.workers, 0) / lv : null});
    }
    out.forEach(r => { r.share = natLevels.get(r.owner) ? r.levels / natLevels.get(r.owner) * 100 : 0; });
    return out;
  }
  const colsS = [
    {key: 'name', label: 'State', cell: r => econH('span', {text: r.name || '—'}), cls: r => r.key === ind.state ? 'is-picked' : ''},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'n', label: 'Factories', num: true, fmt: s5Int},
    {key: 'levels', label: 'Levels', num: true, fmt: s5Int, title: 'Factory levels' + (ind.type ? ' of the chosen type' : '')},
    {key: 'share', label: 'Of the nation’s', num: true, fmt: v => v.toFixed(1) + '%', title: 'Share of the nation’s factory levels'},
    {key: 'workers', label: 'Workers', num: true, fmt: s5Int},
    {key: 'perLevel', label: 'Per level', num: true, fmt: v => v.toFixed(0), title: 'Workers for each factory level'},
    {key: 'income', label: 'Output a day', num: true, fmt: econNum, title: 'What these factories made in their last day, in game units'},
    {key: 'main', label: 'Main type', title: 'The type with the most levels in the state'},
    {key: 'nTypes', label: 'Types', num: true, fmt: String},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)},
    {key: 'rail', label: 'Rail per province', num: true, fmt: v => v.toFixed(2)},
    {key: 'made', label: 'Farm, mine and artisan output', num: true, fmt: econNum}];
  function drawStates() {
    s5Table(th, colsS, stateRows(), st, r => { ind.state = ind.state === r.key ? null : r.key; drawStates(); drawPlants(); }, drawStates, 200);
  }
  const colsP = [
    {key: 'typeName', label: 'Factory'}, {key: 'state', label: 'State'},
    {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'level', label: 'Level', num: true, fmt: s5Int}, {key: 'workers', label: 'Workers', num: true, fmt: s5Int},
    {key: 'perLevel', label: 'Per level', num: true, fmt: v => v.toFixed(0)},
    {key: 'income', label: 'Output a day', num: true, fmt: econNum, title: 'What it made in its last day, in game units'},
    {key: 'subText', label: 'Subsidised', title: 'Kept going by money from the state'}];
  function drawPlants() {
    const f = ind.find, ch = ind.state ? groups.get(ind.state) : null;
    let l = plants.filter(p => inNat(p) && (!ind.type || p.type === ind.type) && (!ch || p.skey === ch.key));
    if (f && !ch) l = l.filter(p => p.state.toLowerCase().includes(f) || p.nation.toLowerCase().includes(f) || p.typeName.toLowerCase().includes(f));
    l.forEach(p => { p.subText = p.sub ? 'Yes' : ''; });
    info.replaceChildren();
    if (ch) info.append(econH('p', {class: 'note'}, 'Only ' + ch.name + ' (' + ch.nation + '). ', econH('button', {type: 'button', text: 'Show all states', onclick: () => { ind.state = null; drawStates(); drawPlants(); }})));
    else info.append(s5Note('Click a state above to list only its factories.'));
    s5Table(tp, colsP, l, sp, r => openCountry(r.owner, date), drawPlants, 250);
  }
  drawStates(); drawPlants();
}

/* ---------------- Resources: who works what ---------------- */
function indGoodWorkers(rows, world) {
  const m = new Map();
  for (const r of rows) {
    if (!r.good || (!world && ind.nat && r.owner !== ind.nat)) continue;
    let o = m.get(r.good); if (!o) m.set(r.good, o = {good: r.good, n: 0, workers: 0, made: 0});
    o.n++; o.workers += r.workers || 0; o.made += r.made || 0;
  }
  const list = [...m.values()];
  return list.sort((a, b) => b.workers - a.workers);
}
function indRgoWorkersChart(body, rows) {
  const list = indGoodWorkers(rows), tot = list.reduce((s, x) => s + x.workers, 0);
  body.append(econH('h3', {class: 's5-h3', text: 'Who works the land and the mines' + (ind.nat ? ' · ' + nameOf(ind.nat, ind.date) : '')}));
  if (!list.length) { body.append(s5Note('No RGO workers recorded for this selection.')); return; }
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'RGO workers by good'});
  body.append(econH('figure', null, svg));
  s5Bars(svg, list.slice(0, 20).map(x => ({label: gameName(x.good), key: x.good, value: x.workers, colour: goodColour(x.good),
    sub: s5Pct(tot ? x.workers / tot * 100 : 0, 1) + ' · ' + s5Int(x.n) + ' provinces'})), s5Big,
    r => { ind.good = ind.good === r.key ? '' : r.key; indDraw(); });
  body.append(s5Note('People employed in RGOs, by the good the province makes. Click a bar to list only those provinces below.'));
}

/* ---------------- Workforce: who has a job ---------------- */
/* a nation's people of the kinds that have jobs, split into those at work in RGOs, in factories, and the rest */
function indUnemp(r, jobs) {
  const m = jobs.byTag.get(r.tag), po = r.po || {}, rows = [];
  let pop = 0, un = 0;
  for (const t of jobs.types) {
    const n = po[t] || 0, j = (m && m.get(t)) || {rgo: 0, fac: 0}, u = Math.max(0, n - j.rgo - j.fac);
    rows.push({type: t, label: indOccLabel(t), pop: n, rgo: j.rgo, fac: j.fac, un: u, rate: n > 0 ? u / n * 100 : null});
    pop += n; un += u;
  }
  return {pop, un, emp: pop - un, rate: pop > 0 ? un / pop * 100 : null, rows};
}
function indUnemployment(body, have, jobs, me) {
  const date = ind.date;
  indCheckNote(body, date);
  const names = s5Join(jobs.types.map(t => indOccLabel(t).toLowerCase()));
  body.append(econH('h3', {class: 's5-h3', text: 'Who has work' + (me ? ' · ' + nameOf(me.tag, date) : '')}));
  if (me) {
    const u = indUnemp(me, jobs), live = u.rows.filter(x => x.pop > 0);
    if (u.pop > 0) {
      const worst = [...live].filter(x => x.pop >= 1000).sort((a, b) => b.rate - a.rate)[0];
      body.append(econH('p', {class: 's5-lead', text: `${nameOf(me.tag, date)} has ${s5Int(u.un)} people without work, ${s5Pct(u.rate, 1)} of its ${names}.`
        + (worst && worst.rate > 0 ? ` ${worst.label} are worst off: ${s5Pct(worst.rate, 1)} of them (${s5Int(worst.un)}) have no job.` : ' Everyone who can work has a job.')}));
      const defs = [{label: 'Working farms and mines', colour: '#8FB569'}, {label: 'Working in factories', colour: '#E7C464'}, {label: 'Without work', colour: '#C86B6B'}];
      const svg = el('svg', {viewBox: '0 0 1000 200', class: 'ct-svg', role: 'img', 'aria-label': 'Jobs by kind of pop'});
      body.append(econH('figure', null, svg));
      s5Stack(svg, live.map(x => ({label: x.label, total: x.rgo + x.fac + x.un, parts: [x.rgo, x.fac, x.un]})), defs, s5Int);
      body.append(s5Legend(defs));
      const th = econH('div', {class: 'ind-jobs'}); body.append(th);
      const st = indSort('jobtype', {key: 'pop', dir: -1});
      const cols = [{key: 'label', label: 'Kind of pop'}, {key: 'pop', label: 'People', num: true, fmt: s5Int},
        {key: 'rgo', label: 'In farms and mines', num: true, fmt: s5Int}, {key: 'fac', label: 'In factories', num: true, fmt: s5Int},
        {key: 'un', label: 'Without work', num: true, fmt: s5Int}, {key: 'rate', label: 'Share without work', num: true, fmt: v => v.toFixed(1) + '%'}];
      const draw = () => s5Table(th, cols, live, st, null, draw);
      draw();
    } else body.append(s5Note(nameOf(me.tag, date) + ' has none of the kinds of pop that take jobs (' + names + ').'));
  }
  body.append(econH('h3', {class: 's5-h3', text: 'Unemployment, nation by nation'}));
  body.append(s5Note('Without work = the people of a kind that have jobs (' + names + ') minus those the save lists as employed in an RGO or a factory. Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out. Click a nation to look at it above.'));
  const trs = have.filter(r => r.pop >= S5_MIN_POP).map(r => { const u = indUnemp(r, jobs), o = {tag: r.tag, name: r.name, pop: u.pop, emp: u.emp, un: u.un, rate: u.rate};
    u.rows.forEach(x => { o['r_' + x.type] = x.rate; }); return o; }).filter(o => o.pop > 0);
  const th2 = econH('div', {class: 'ind-unemp'}); body.append(th2);
  const st2 = indSort('unemp', {key: 'rate', dir: -1});
  const cols2 = [{key: 'name', label: 'Nation', cell: r => { const b = s5Nation(r.tag, date); b.onclick = e => { e.stopPropagation(); ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }; return b; }},
    {key: 'pop', label: 'Working kinds', num: true, fmt: s5Int, title: 'People of the kinds that take jobs'}, {key: 'emp', label: 'At work', num: true, fmt: s5Int},
    {key: 'un', label: 'Without work', num: true, fmt: s5Int}, {key: 'rate', label: 'Share', num: true, fmt: v => v.toFixed(1) + '%'},
    ...jobs.types.map(t => ({key: 'r_' + t, label: indOccLabel(t), num: true, fmt: v => v.toFixed(1) + '%', title: 'Share of its ' + t + ' without work'}))];
  const draw2 = () => s5Table(th2, cols2, trs, st2, r => { ind.tag = r.tag; indDraw(); window.scrollTo(0, 0); }, draw2, 100);
  draw2();
}

/* =============== STABILITY: an estimated index of how settled each nation is =============== */
const stb = {date: null, view: 'rank', order: 'volatile', tag: null, find: '', nat: '', sorts: {}};
const ST_VIEWS = [['rank', 'Nations', 'Every nation, least stable first'], ['nation', 'One nation', 'One nation’s stability through the campaign'],
  ['states', 'Volatile states', 'Which states are most politically volatile']];
/* weight = points of stability a nation loses when that factor is at its worst; scale(x) turns the raw figure into 0..1 */
const ST_PARTS = [
  {k: 'mil', label: 'Militancy', w: 30, w2: 26, colour: '#D9694A', scale: r => s5Clamp((r.mil || 0) / 4, 0, 1), raw: r => s5Dec(r.mil, 2), what: 'average militancy of the people (0–10); 4 or more counts as the worst'},
  {k: 'con', label: 'Consciousness', w: 10, w2: 8, colour: '#B88AD6', scale: r => s5Clamp((r.con || 0) / 5, 0, 1), raw: r => s5Dec(r.con, 2), what: 'average consciousness (0–10); 5 or more counts as the worst'},
  {k: 'life', label: 'Life needs unmet', w: 10, w2: 8, colour: '#D9A24A', scale: r => s5Clamp(((r.life || 0) - 30) / 70, 0, 1), raw: r => s5Pct(r.life, 0), what: 'share of people short of life needs; below 30% costs nothing, 100% is the worst'},
  {k: 'starv', label: 'Starvation', w: 15, w2: 13, colour: '#A07040', scale: r => s5Clamp((r.starv || 0) / 10, 0, 1), raw: r => s5Pct(r.starv, 1), what: 'share of people starving; 10% or more is the worst'},
  {k: 'minor', label: 'Minorities', w: 10, w2: 8, colour: '#5FA8B8', scale: r => s5Clamp((100 - (r.acc == null ? 100 : r.acc)) / 60, 0, 1), raw: r => s5Pct(r.acc == null ? null : 100 - r.acc, 0), what: 'share of people whose culture the state does not accept; 60% or more is the worst'},
  {k: 'rad', label: 'Radical ideologies', w: 20, w2: 18, colour: '#C8506E', scale: r => s5Clamp((r.rad || 0) / 30, 0, 1), raw: r => s5Pct(r.rad, 1), what: 'share of people who are socialists, communists or radicals; 30% or more is the worst', needsMap: true},
  {k: 'war', label: 'At war', w: 5, w2: 3, colour: '#7A7A9A', scale: r => r.atWar ? 1 : 0, raw: r => r.atWar ? 'yes' : 'no', what: 'a party to a war at this save'},
  {k: 'plur', label: 'Low plurality', w: 0, w2: 8, colour: '#4E7FD1', needs: true, scale: r => s5Clamp((50 - (r.plur || 0)) / 50, 0, 1), raw: r => s5Dec(r.plur, 0), what: 'the nation’s plurality (0–100); 50 or more costs nothing, 0 is the worst'},
  {k: 'wexh', label: 'War exhaustion', w: 0, w2: 8, colour: '#9A8C6A', needs: true, scale: r => s5Clamp((r.wexh || 0) / 20, 0, 1), raw: r => s5Dec(r.wexh, 1), what: 'war exhaustion (0–100); 20 or more counts as the worst'}];
/* plurality and war exhaustion are in reports built by a scanner that exports them; older reports go on with the weights they had */
let ST_NEW = false;
const stNew = () => (DATA.metrics || []).some(m => m.key === 'plurality') && (DATA.metrics || []).some(m => m.key === 'war_exhaustion');
const stParts = () => ST_PARTS.filter(p => !p.needs || ST_NEW);
const stW = p => ST_NEW && p.w2 != null ? p.w2 : p.w;
const ST_BANDS = [[75, 'Stable', '#6FB787'], [60, 'Uneasy', '#D9C25A'], [45, 'Restless', '#E0914A'], [0, 'Volatile', '#D9534F']];
const stBand = v => ST_BANDS.find(b => v >= b[0]) || ST_BANDS[ST_BANDS.length - 1];

const s5RadCache = new Map();
/* Share of each nation's people who hold a radical ideology (socialist, communist, radical), from the province ideology layer. */
function s5Radical(date) {
  if (s5RadCache.has(date)) return s5RadCache.get(date);
  if (MAP) mapDecoded();
  const flat = (MAP && MAP.provinceIdeology || {})[date], n = (MAP && MAP.ideologyCount) || 0, d = MAP ? mapProvinceData(date) : null;
  let out = null;
  if (flat && flat.length && n >= 8 && d) {
    const own = (mapOwners[date] || {own: new Map()}).own, acc = new Map();
    for (let i = 0; i + n < flat.length; i += n + 1) {
      const pid = flat[i], o = own.get(pid); if (o === undefined) continue;
      const j = d.at.get(pid), w = j === undefined ? 1 : d.size[j];
      const sh = (flat[i + 1] + flat[i + 2] + flat[i + 5] + flat[i + 6] + flat[i + 8]) / 1000;
      const tag = MAP.tags[o], a = acc.get(tag) || [0, 0]; a[0] += sh * w; a[1] += w; acc.set(tag, a);
    }
    out = new Map([...acc].map(([t, a]) => [t, a[1] > 0 ? a[0] / a[1] * 100 : null]));
  }
  s5RadCache.set(date, out);
  return out;
}
const s5WarCache = new Map();
/* the tags that are party to a war at a save (a war counts from its start to its end) */
function s5AtWar(date) {
  if (s5WarCache.has(date)) return s5WarCache.get(date);
  const k = mkDK(date), set = new Set();
  for (const w of (DATA.wars || [])) {
    if (mkDK(w.start) > k || (w.end && mkDK(w.end) < k)) continue;
    (w.attackers || []).concat(w.defenders || []).forEach(t => set.add(t));
  }
  s5WarCache.set(date, set);
  return set;
}
const s5StabCache = new Map();
function s5Stability(date) {
  if (s5StabCache.has(date)) return s5StabCache.get(date);
  ST_NEW = stNew();
  const rad = s5Radical(date), war = s5AtWar(date), rows = [];
  for (const r0 of s5Rows(date).rows) {
    if (r0.pop < S5_MIN_POP) continue;
    const r = {tag: r0.tag, name: r0.name, pop: r0.pop, date, mil: r0.mil, con: r0.con, life: r0.life, starv: r0.starv, acc: r0.acc,
      rad: rad ? (rad.get(r0.tag) == null ? null : rad.get(r0.tag)) : null, atWar: war.has(r0.tag), gp: false,
      plur: ST_NEW ? s5Ser(r0.tag, 'plurality', date) : null, wexh: ST_NEW ? s5Ser(r0.tag, 'war_exhaustion', date) : null};
    let wsum = 0, lost = 0; r.lost = {}; r.stress = {};
    for (const p of stParts()) {
      if (p.k === 'rad' && r.rad == null) continue;
      if (p.k !== 'war' && p.k !== 'rad' && r[p.k === 'minor' ? 'acc' : p.k] == null) continue;
      const s = p.scale(r), w = stW(p); r.stress[p.k] = s; wsum += w; r.lost[p.k] = s * w; lost += s * w;
    }
    // a missing factor does not count for or against: the others are scaled up to a full 100
    const k = wsum > 0 ? 100 / wsum : 1;
    for (const key in r.lost) r.lost[key] *= k;
    r.idx = s5Clamp(100 - lost * k, 0, 100);
    r.band = stBand(r.idx);
    r.partial = wsum < 100;
    rows.push(r);
  }
  const gp = new Set(ctGP(date));
  rows.forEach(r => { r.gp = gp.has(r.tag); });
  rows.sort((a, b) => a.idx - b.idx);
  const out = {rows, byTag: new Map(rows.map(r => [r.tag, r])), haveRad: !!rad};
  s5StabCache.set(date, out);
  return out;
}

function stInit() {
  stb.date = DATA.lastDate;
  const bar = mkId('stbar');
  s5DateBar(bar, stb, 'stsave', () => stDraw());
  bar.append(s5Segs(ST_VIEWS, stb.view, v => { stb.view = v; stb.find = ''; stDraw(); }, 'Stability views'));
  stb.tag = (typeof PLAYER_TAGS !== 'undefined' && PLAYER_TAGS.find(t => (s5Ser(t, 'provinces', stb.date) || 0) > 0)) || ctGP(stb.date)[0] || DATA.tags[0];
  stDraw();
}
function stDraw() {
  const body = mkId('stbody'); body.replaceChildren();
  mkId('stwho').textContent = (ST_VIEWS.find(v => v[0] === stb.view) || [])[1] + ' · ' + stb.date;
  if (stb.sync) stb.sync();
  if (!DATA.facts[stb.date]) { body.append(s5Note('No data for this save.')); return; }
  ({rank: stRank, nation: stNation, states: stStates})[stb.view](body);
}
function stMissing() {
  ST_NEW = stNew();
  if (ST_NEW) return s5Missing('Not in the index yet: ruling party, political and social reforms and rebel activity.',
    'The report does not carry them. The save does (each country block has ruling_party and its reform values, and the rebels sit in the province data), so once the scanner reads them they can be added as further factors. The index counts militancy, consciousness, unmet needs, starvation, minorities, radical ideologies, war, plurality and war exhaustion.');
  return s5Missing('Not in the index yet: plurality, war exhaustion, ruling party, reforms and rebel activity.',
    'This report was built by a scanner that does not export them. The save has them all, and the newer scanner carries plurality and war exhaustion into the report, so building it again adds those two as factors. Until then the index counts militancy, consciousness, unmet needs, starvation, minorities, radical ideologies and war.');
}
const stHow = () => s5Note('How the index is worked out (this report’s own estimate, not a game figure): start from 100 and take off, for each factor, its weight times how bad it is on a 0–1 scale: ' +
  stParts().map(p => `${p.label} (up to ${stW(p)} points: ${p.what})`).join('; ') + '. 75 and over is Stable, 60–75 Uneasy, 45–60 Restless, under 45 Volatile. Nations under ' + (S5_MIN_POP / 1000) + ',000 people are left out. Where a factor is missing (no map for radical ideologies, no figure for a nation) it is dropped and the rest scaled up to a full 100.');
function stOpen(r) { stb.tag = r.tag; stb.view = 'nation'; stbBarSync(); stDraw(); window.scrollTo(0, 0); }
function stbBarSync() { document.querySelectorAll('#stbar .segments [data-k]').forEach(b => b.setAttribute('aria-pressed', b.dataset.k === stb.view)); }

function stRank(body) {
  const date = stb.date, sx = s5Stability(date), rows = sx.rows;
  if (!rows.length) { body.append(s5Note('Nothing to rank in this save.')); return; }
  const cnt = ST_BANDS.map(b => [b[1], rows.filter(r => r.band[1] === b[1]).length]);
  const avg = rows.reduce((s, r) => s + r.idx * r.pop, 0) / rows.reduce((s, r) => s + r.pop, 0);
  const big = rows.filter(r => r.pop >= 5e6);
  const worstBig = [...big].sort((a, b) => a.idx - b.idx)[0], gpRows = rows.filter(r => r.gp);
  body.append(s5Tiles([
    ['World, weighted by people', avg.toFixed(0), stBand(avg)[1]],
    ['Least stable nation', rows[0].name, rows[0].idx.toFixed(0) + ' · ' + rows[0].band[1]],
    ['Least stable of 5 million or more', worstBig ? worstBig.name : '—', worstBig ? worstBig.idx.toFixed(0) + ' · ' + worstBig.band[1] : ''],
    ['Great Powers', gpRows.length ? (gpRows.reduce((s, r) => s + r.idx, 0) / gpRows.length).toFixed(0) : '—', gpRows.length ? 'average · least stable: ' + [...gpRows].sort((a, b) => a.idx - b.idx)[0].name : ''],
    ['By band', cnt.map(c => c[1]).join(' / '), cnt.map(c => c[0]).join(' / ')]]));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Chart'}),
    s5Select([['volatile', 'Least stable first'], ['stable', 'Most stable first'], ['big', 'Least stable of the big (5 million or more)'], ['gp', 'Great Powers']], stb.order, v => { stb.order = v; stDraw(); }, 'Order'),
    s5Find(v => { stb.find = v; drawTable(); }, 'filter the table', stb.find)));
  let list = [...rows];
  if (stb.order === 'stable') list.reverse(); else if (stb.order === 'big') list = list.filter(r => r.pop >= 5e6); else if (stb.order === 'gp') list = list.filter(r => r.gp);
  list = list.slice(0, 22);
  const defs = stParts().map(p => ({label: p.label, colour: p.colour}));
  const svg = el('svg', {viewBox: '0 0 1000 420', class: 'ct-svg', role: 'img', 'aria-label': 'Stability index and what costs it points'});
  body.append(econH('figure', null, svg));
  // bars show the points LOST, so a longer bar is a less stable nation; the label gives the index
  s5Stack(svg, list.map(r => ({label: r.name, tag: r.tag, date, key: r.tag, total: 100 - r.idx, idx: r.idx, parts: stParts().map(p => r.lost[p.k] || 0)})), defs, v => (100 - v).toFixed(0), r => stOpen({tag: r.key}));
  body.append(s5Legend(defs));
  body.append(s5Note('Each bar is the points a nation has lost from a perfect 100, cut into the factors that took them; the number at its end is its stability index. Click a nation to follow it through the campaign.'));
  body.append(stMissing(), stHow());
  const th = econH('div', {id: 'sttable'}); body.append(th);
  const st = indSort('st', {key: 'idx', dir: 1});
  const cols = [{key: 'name', label: 'Nation', cell: r => s5Nation(r.tag, date)},
    {key: 'idx', label: 'Stability', num: true, cell: r => { const s = econH('span', {text: r.idx.toFixed(0) + ' · ' + r.band[1]}); s.style.color = r.band[2]; return s; }},
    ...stParts().map(p => ({key: p.k === 'minor' ? 'acc' : p.k, label: p.label, num: true, title: p.what,
      cell: r => econH('span', {text: p.k === 'rad' && r.rad == null ? '—' : p.raw(r)})})),
    {key: 'pop', label: 'People', num: true, fmt: s5Int}];
  function drawTable() {
    const f = stb.find, l = f ? rows.filter(r => r.name.toLowerCase().includes(f) || r.tag.toLowerCase() === f) : rows;
    s5Table(th, cols, l, st, stOpen, drawTable, 300);
  }
  drawTable();
}

function stNation(body) {
  const date = stb.date, sx = s5Stability(date);
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5NationSelect(date, stb.tag, v => { stb.tag = v; stDraw(); })));
  const r = sx.byTag.get(stb.tag);
  const trend = [], world = [];
  DATA.dates.forEach(d => {
    const s = s5Stability(d), me = s.byTag.get(stb.tag);
    if (me) trend.push({x: s5Yr(d), y: me.idx, d, r: me});
    if (s.rows.length) world.push({x: s5Yr(d), y: s.rows.reduce((a, q) => a + q.idx * q.pop, 0) / s.rows.reduce((a, q) => a + q.pop, 0), d});
  });
  if (!r) {
    body.append(s5Note(nameOf(stb.tag, date) + ' is not in this save, or has under ' + (S5_MIN_POP / 1000) + ',000 people.' + (trend.length ? ' It is in the index between ' + trend[0].d + ' and ' + trend[trend.length - 1].d + '.' : '')));
    if (trend.length) body.append(econH('button', {type: 'button', text: 'Go to ' + trend[trend.length - 1].d, onclick: () => { stb.date = trend[trend.length - 1].d; stDraw(); }}));
    return;
  }
  const place = sx.rows.findIndex(q => q.tag === stb.tag) + 1;
  const flag = nationFlag(stb.tag); flag.classList.add('ct-flag');
  body.append(econH('div', {class: 'ct-head'}, flag, econH('div', {class: 'ct-title'}, econH('h2', {text: nameOf(stb.tag, date)}),
    econH('p', {class: 'econ-sub', text: `Stability ${r.idx.toFixed(0)} · ${r.band[1]} · ${s5Ord(place)} least stable of ${sx.rows.length}`}))));
  body.append(s5Tiles(stParts().map(p => [p.label, p.k === 'rad' && r.rad == null ? '—' : p.raw(r), p.k === 'rad' && r.rad == null ? 'needs the map' : '-' + (r.lost[p.k] || 0).toFixed(0) + ' points'])));
  const defs = stParts().map(p => ({label: p.label, colour: p.colour}));
  const svg = el('svg', {viewBox: '0 0 1000 120', class: 'ct-svg', role: 'img', 'aria-label': 'Where the points went'});
  const mix = econH('div', {class: 's5-mix'});
  stParts().forEach(p => { const v = r.lost[p.k] || 0; if (v <= 0) return; const s = econH('span', {title: p.label + ' −' + v.toFixed(1), text: v >= 6 ? p.label : ''}); s.style.width = v + '%'; s.style.background = p.colour; mix.append(s); });
  const kept = econH('span', {title: 'Kept: ' + r.idx.toFixed(0), text: 'Stability ' + r.idx.toFixed(0)}); kept.style.width = r.idx + '%'; kept.style.background = r.band[2]; mix.append(kept);
  body.append(econH('h3', {class: 's5-h3', text: 'Where the points went'}), mix, s5Legend(defs));
  if (trend.length > 1) {
    body.append(econH('h3', {class: 's5-h3', text: 'Through the campaign'}));
    body.append(s5Lines([{name: nameOf(stb.tag, date), colour: colourFor(stb.tag), pts: trend, w: 2.6}, {name: 'World', colour: '#9AA7B5', pts: world, w: 1.6}],
      {min: 0, max: 100, fmt: v => String(Math.round(v)), mark: s5Yr(date), label: 'Stability index', onPoint: (s, p) => { stb.date = p.d; stDraw(); }}));
    // what moved it
    const sl = stParts().map(p => ({name: p.label, colour: p.colour, pts: trend.map(t => ({x: t.x, y: t.r.lost[p.k] || 0, d: t.d}))}));
    body.append(econH('h3', {class: 's5-h3', text: 'Points lost, by factor'}));
    body.append(s5Lines(sl.filter(s => s.pts.some(p => p.y > 0.5)), {min: 0, fmt: v => v.toFixed(0), mark: s5Yr(date), label: 'Points lost by factor', onPoint: (s, p) => { stb.date = p.d; stDraw(); }}));
  }
  const sts = s5StatesOf(date, stb.tag).filter(g => g.rad != null).sort((a, b) => b.rad - a.rad).slice(0, 8);
  if (sts.length) {
    body.append(econH('h3', {class: 's5-h3', text: 'Its most volatile states'}));
    const th = econH('div'); body.append(th);
    const st = indSort('stn', {key: 'rad', dir: -1});
    const rows = sts.map(g => ({name: g.name, rad: g.rad * 100, pop: g.pop, lit: indLit(g.lit), lead: g.lead ? (MAP_IDEOLOGY[g.lead] || ['?'])[0] : '—'}));
    const draw = () => s5Table(th, [{key: 'name', label: 'State'}, {key: 'rad', label: 'Radical share', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'lead', label: 'Largest ideology'},
      {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)}], rows, st, null, draw);
    draw();
  }
  body.append(econH('div', {class: 'ct-actions'}, econH('button', {type: 'button', text: 'Country page →', onclick: () => openCountry(stb.tag, date)})));
  body.append(stMissing(), stHow());
}

function stStates(body) {
  const date = stb.date, sx = s5States(date);
  if (!sx.haveLayers || !sx.haveIdeo) { body.append(s5Missing('No ideology map in this report.', 'The most volatile states are found from what each state’s people believe, which the scanner stores with the map. Build the report with the mod folder and this view fills in.')); return; }
  const all = sx.states.filter(g => g.rad != null && g.pop >= 20000);
  const rows = all.map(g => ({g, name: g.name, owner: g.owner, tag: g.owner, nation: nameOf(g.owner, date), rad: g.rad * 100, soc: ((g.shares[4] || 0)) * 100, com: (g.shares[5] || 0) * 100, radi: (g.shares[7] || 0) * 100,
    lead: g.lead ? (MAP_IDEOLOGY[g.lead] || ['?'])[0] : '—', pop: g.pop, lit: indLit(g.lit), minority: (1 - g.cultureShare) * 100, perK: g.perK}));
  const worst = [...rows].sort((a, b) => b.rad - a.rad)[0];
  const radPeople = rows.reduce((s, r) => s + r.rad / 100 * r.pop, 0), people = rows.reduce((s, r) => s + r.pop, 0);
  body.append(s5Tiles([
    ['Most radical state', worst ? worst.name : '—', worst ? worst.nation + ' · ' + worst.rad.toFixed(0) + '% radical' : ''],
    ['Radical people in the world', s5Big(radPeople), s5Pct(people ? radPeople / people * 100 : null) + ' of those counted'],
    ['States over a quarter radical', String(rows.filter(r => r.rad >= 25).length), 'of ' + rows.length + ' states with 20,000 people or more']]));
  const owners = [...new Set(rows.map(r => r.owner))].sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Nation'}),
    s5Select([['', 'All nations'], ...owners.map(t => [t, nameOf(t, date)])], stb.nat, v => { stb.nat = v; stDraw(); }, 'Nation'),
    s5Find(v => { stb.find = v; drawTable(); }, 'filter by state or nation', stb.find),
    econH('button', {type: 'button', text: 'Ideology on the world map', onclick: () => s5ShowOnMap('p:ideology', date)})));
  body.append(s5Note('The report has militancy for whole nations, not for provinces, so volatility here is read from what a state’s people believe: the share who are socialists, communists or radicals, the pops that rebel and push for reforms. Rebel strength per province is not in the report.'));
  const th = econH('div', {id: 'sttable'}); body.append(th);
  const st = indSort('sts', {key: 'rad', dir: -1});
  const cols = [{key: 'name', label: 'State'}, {key: 'nation', label: 'Nation', cell: r => s5Nation(r.owner, date)},
    {key: 'rad', label: 'Radical share', num: true, fmt: v => v.toFixed(1) + '%', title: 'Socialists, communists and radicals together'},
    {key: 'soc', label: 'Socialist', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'com', label: 'Communist', num: true, fmt: v => v.toFixed(1) + '%'}, {key: 'radi', label: 'Radical', num: true, fmt: v => v.toFixed(1) + '%'},
    {key: 'lead', label: 'Largest ideology'}, {key: 'minority', label: 'Outside main culture', num: true, fmt: v => v.toFixed(0) + '%', title: 'Share of the state’s people not of its largest culture'},
    {key: 'pop', label: 'People', num: true, fmt: s5Int}, {key: 'lit', label: 'Literacy', num: true, fmt: v => s5Pct(v, 0)}];
  function drawTable() {
    const f = stb.find;
    let l = rows.filter(r => !stb.nat || r.owner === stb.nat);
    if (f) l = l.filter(r => r.name.toLowerCase().includes(f) || r.nation.toLowerCase().includes(f));
    s5Table(th, cols, l, st, r => openCountry(r.owner, date), drawTable, 250);
  }
  drawTable();
}

/* =============== GEOPOLITICS: who is tied to whom, by overlordship and by war =============== */
const geo = {date: null, span: 5, show: 'all', tag: null, kinds: {sub: true, pact: true, cb: true, ally: true, enemy: true}, pos: new Map(), sync: null, pacts: false};
const GEO_COL = {sub: '#5B9BE6', pact: '#5CBF7A', cb: '#E0A34F', ally: '#8FB98C', enemy: '#E0574F'};
const GEO_KEYS = [['sub', 'Overlord and subject'], ['pact', 'Alliance'], ['cb', 'Casus belli held'], ['ally', 'Fought on the same side'], ['enemy', 'Fought against each other']];
/* the report's own diplomacy block, when the scanner wrote one: {date: {alliance: [[a, b]], cb: [[holder, target, type]], rep: [[payee, payer]]}} */
const geoPactsAt = date => (DATA.diplomacy || {})[date] || null;
const geoCbName = t => String(t || '').replace(/_/g, ' ');
const GEO_SPANS = [[0, 'at this save'], [5, 'in the last 5 years'], [15, 'in the last 15 years'], [-1, 'in the whole campaign so far']];
const GEO_SUBKIND = ['puppet', 'personal union', 'substate'];

function geoInit() {
  geo.date = DATA.lastDate;
  geo.pacts = !!DATA.diplomacy && Object.keys(DATA.diplomacy).length > 0;
  if (geo.pacts) geo.kinds.ally = false;              // the treaties are the real alliances; fighting on one side is shown only if asked for
  const bar = mkId('geobar');
  s5DateBar(bar, geo, 'geosave', () => geoDraw());
  bar.append(econH('label', {class: 'tb-label', style: 'margin:0 0 0 8px', text: 'Wars'}),
    s5Select(GEO_SPANS, geo.span, v => { geo.span = +v; geoDraw(); }, 'How far back wars count'),
    s5Select([['all', 'Every nation with a tie'], ['gp', 'Great Powers and their ties']], geo.show, v => { geo.show = v; geoDraw(); }, 'Which nations to show'));
  geo.tag = (typeof PLAYER_TAGS !== 'undefined' && PLAYER_TAGS.find(t => (s5Ser(t, 'provinces', geo.date) || 0) > 0)) || null;
  geoDraw();
}
/* who was in a war on each side at a save */
function geoSides(w, date, ever) {
  const k = mkDK(date), side = ps => (ps || []).filter(p => !p.joined || mkDK(p.joined) <= k).filter(p => ever || !p.left || mkDK(p.left) > k).map(p => p.tag);
  let a = side(w.attacker_parties), d = side(w.defender_parties);
  if (!(w.attacker_parties || []).length) a = w.attackers || [];
  if (!(w.defender_parties || []).length) d = w.defenders || [];
  return {a, d};
}
const s5GeoCache = new Map();
function geoEdges(date, span) {
  const ck = date + '|' + span;
  if (s5GeoCache.has(ck)) return s5GeoCache.get(ck);
  const k = mkDK(date), y = s5Yr(date), edges = new Map(), alive = new Set(tagsAt(date));
  const edge = (a, b) => { const key = a < b ? a + '|' + b : b + '|' + a; let e = edges.get(key); if (!e) edges.set(key, e = {a: a < b ? a : b, b: a < b ? b : a, sub: null, ally: 0, enemy: 0, wars: new Set(), subOf: null, lead: false, pact: false, cbs: [], rep: null}); return e; };
  // overlord and subject
  mapDecoded();
  const subs = (typeof MAP !== 'undefined' && MAP && MAP.subjects && MAP.subjects[date]) || [];
  subs.forEach(([o, s, kind]) => { const a = MAP.tags[o], b = MAP.tags[s]; if (!a || !b) return; const e = edge(a, b); e.sub = kind; e.subOf = a; });
  // the treaties, casus belli and reparations the save lists
  const dip = geoPactsAt(date);
  if (dip) {
    (dip.alliance || []).forEach(([a, b]) => { if (alive.has(a) && alive.has(b)) edge(a, b).pact = true; });
    (dip.cb || []).forEach(([h, t, type]) => { if (alive.has(h) && alive.has(t)) edge(h, t).cbs.push({from: h, to: t, type}); });
    (dip.rep || []).forEach(([p, q]) => { if (alive.has(p) && alive.has(q)) edge(p, q).rep = {payee: p, payer: q}; });
  }
  // wars that were on in the window
  const lo = span === 0 ? k : span < 0 ? 0 : mkDK(DATA.dates.reduce((best, d) => (s5Yr(d) <= y - span ? d : best), DATA.dates[0]));
  (DATA.wars || []).forEach((w, wi) => {
    const start = mkDK(w.start), end = w.end ? mkDK(w.end) : 99999999;
    if (start > k || end < lo) return;
    const sd = geoSides(w, date, span !== 0);
    const A = sd.a, D = sd.d;
    const A2 = A.filter(t => t), D2 = D.filter(t => t);
    const lead = (parties, list) => { const L = new Set((parties || []).filter(p => p.leads).map(p => p.tag)); if (!L.size && list.length) L.add(list[0]); return L; };
    const LA = lead(w.attacker_parties, A2), LD = lead(w.defender_parties, D2);
    for (let i = 0; i < A2.length; i++) {
      for (let j = i + 1; j < A2.length; j++) { const e = edge(A2[i], A2[j]); e.ally++; e.wars.add(wi); if (LA.has(A2[i]) || LA.has(A2[j])) e.lead = true; }
      for (const t of D2) if (t !== A2[i]) { const e = edge(A2[i], t); e.enemy++; e.wars.add(wi); if (LA.has(A2[i]) || LD.has(t)) e.lead = true; }
    }
    for (let i = 0; i < D2.length; i++) for (let j = i + 1; j < D2.length; j++) { const e = edge(D2[i], D2[j]); e.ally++; e.wars.add(wi); if (LD.has(D2[i]) || LD.has(D2[j])) e.lead = true; }
  });
  const list = [...edges.values()].filter(e => alive.has(e.a) && alive.has(e.b));
  const res = {list, lo, k};
  s5GeoCache.set(ck, res);
  return res;
}
/* a simple force layout (Fruchterman and Reingold), warm-started from where the nodes already were */
function geoLayout(nodes, links, warm) {
  const W = 1000, H = 640, N = nodes.length, idx = new Map(nodes.map((n, i) => [n.tag, i]));
  const x = new Float64Array(N), y = new Float64Array(N);
  const hash = s => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) % 100003; return h / 100003; };
  nodes.forEach((n, i) => {
    const p = geo.pos.get(n.tag);
    if (p) { x[i] = p[0]; y[i] = p[1]; } else { const a = hash(n.tag) * 6.2832, r = 80 + hash(n.tag + 'r') * 200; x[i] = W / 2 + Math.cos(a) * r; y[i] = H / 2 + Math.sin(a) * r * .7; }
  });
  const kk = Math.sqrt(W * H / Math.max(1, N)) * 0.8, iters = warm ? 140 : 320;
  const ed = links.map(l => ({a: idx.get(l.a), b: idx.get(l.b), s: l.sub != null ? 2.4 : l.pact ? 1.6 : l.ally ? 1.1 : l.cbs.length ? 0.6 : 0.35})).filter(e => e.a !== undefined && e.b !== undefined);
  const dx = new Float64Array(N), dy = new Float64Array(N);
  for (let it = 0; it < iters; it++) {
    const t = (warm ? 14 : 60) * (1 - it / iters) + 0.6;
    dx.fill(0); dy.fill(0);
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      let ex = x[i] - x[j], ey = y[i] - y[j], d2 = ex * ex + ey * ey; if (d2 < 0.01) { ex = Math.random() - .5; ey = Math.random() - .5; d2 = 0.5; }
      const d = Math.sqrt(d2), f = kk * kk / d2 * (1 + (nodes[i].r + nodes[j].r) / 20);
      dx[i] += ex * f; dy[i] += ey * f; dx[j] -= ex * f; dy[j] -= ey * f;
    }
    for (const e of ed) {
      const ex = x[e.a] - x[e.b], ey = y[e.a] - y[e.b], d = Math.sqrt(ex * ex + ey * ey) + 0.01, f = d / kk * e.s;
      dx[e.a] -= ex * f; dy[e.a] -= ey * f; dx[e.b] += ex * f; dy[e.b] += ey * f;
    }
    for (let i = 0; i < N; i++) {
      dx[i] -= (x[i] - W / 2) * 0.03; dy[i] -= (y[i] - H / 2) * 0.05;
      const d = Math.sqrt(dx[i] * dx[i] + dy[i] * dy[i]) + 0.0001, m = Math.min(d, t);
      x[i] = s5Clamp(x[i] + dx[i] / d * m, 30, W - 30); y[i] = s5Clamp(y[i] + dy[i] / d * m, 30, H - 30);
    }
  }
  for (let pass = 0; pass < 40; pass++) {            // nudge overlapping circles apart
    let moved = false;
    for (let i = 0; i < N; i++) for (let j = i + 1; j < N; j++) {
      const ex = x[i] - x[j], ey = y[i] - y[j], d = Math.hypot(ex, ey) || 0.01, need = nodes[i].r + nodes[j].r + 7;
      if (d < need) { const m = (need - d) / 2 / d; x[i] += ex * m; y[i] += ey * m; x[j] -= ex * m; y[j] -= ey * m; moved = true; }
    }
    for (let i = 0; i < N; i++) { x[i] = s5Clamp(x[i], 34, W - 34); y[i] = s5Clamp(y[i], 34, H - 34); }
    if (!moved) break;
  }
  nodes.forEach((n, i) => { geo.pos.set(n.tag, [x[i], y[i]]); });
}
/* one nation in the middle, its overlord, subjects, enemies and companions in arcs around it */
const geoStr = e => e.ally + e.enemy + (e.sub != null ? 6 : 0) + (e.pact ? 3 : 0) + (e.cbs.length ? 2 : 0);
function geoEgo(sel, nodes, links) {
  const W = 1000, H = 640, cx = W / 2, cy = H / 2, role = new Map();
  links.forEach(e => {
    if (e.a !== sel && e.b !== sel) return;
    const o = e.a === sel ? e.b : e.a, str = geoStr(e);
    const r = e.sub != null ? (e.subOf === sel ? 'sub' : 'over') : e.enemy ? 'enemy' : (e.pact || e.ally) ? 'ally' : e.cbs.length ? 'enemy' : 'ally';
    const cur = role.get(o); if (!cur || (r === 'over' ? 9 : r === 'sub' ? 8 : r === 'enemy' ? 5 : 1) > cur.p) role.set(o, {r, p: r === 'over' ? 9 : r === 'sub' ? 8 : r === 'enemy' ? 5 : 1, str});
  });
  const groups = {over: [], sub: [], enemy: [], ally: []};
  nodes.forEach(n => { if (n.tag === sel) return; const r = role.get(n.tag); (groups[r ? r.r : 'ally']).push(n); });
  Object.values(groups).forEach(g => g.sort((a, b) => ((role.get(b.tag) || {}).str || 0) - ((role.get(a.tag) || {}).str || 0) || b.r - a.r));
  geo.pos.set(sel, [cx, cy]);
  const sector = {over: [-100, -80], sub: [80, 100], enemy: [-72, 72], ally: [108, 252]};
  // a sector wide enough for the group: subjects fall back to the whole lower half when there are many
  const place = (list, a0, a1, r0) => {
    let i = 0, ring = 0;
    while (i < list.length) {
      const R = r0 + ring * 66, span = (a1 - a0) * Math.PI / 180, cap = Math.max(1, Math.min(list.length - i, Math.floor(span * R / 52) + 1));
      for (let k = 0; k < cap; k++, i++) {
        const a = (cap === 1 ? (a0 + a1) / 2 * Math.PI / 180 : a0 * Math.PI / 180 + span * k / (cap - 1));
        geo.pos.set(list[i].tag, [cx + Math.cos(a) * R * 1.35, cy + Math.sin(a) * R * 0.92]);
      }
      ring++;
    }
  };
  if (groups.sub.length > 12) { sector.sub = [20, 160]; sector.enemy = [-70, 18]; sector.ally = [162, 250]; }
  place(groups.over, ...sector.over, 175); place(groups.sub, ...sector.sub, 150); place(groups.enemy, ...sector.enemy, 175); place(groups.ally, ...sector.ally, 175);
  return role;
}

function geoDraw() {
  const body = mkId('geobody'); body.replaceChildren();
  mkId('geowho').textContent = geo.date;
  if (geo.sync) geo.sync();
  const date = geo.date;
  if (!DATA.facts[date]) { body.append(s5Note('No data for this save.')); return; }
  const ge = geoEdges(date, geo.span), rows = s5Rows(date), gp = new Set(ctGP(date));
  const kinds = geo.kinds;
  const wanted = e => (e.sub != null && kinds.sub) || (e.pact && kinds.pact) || (e.cbs.length && kinds.cb) || (e.ally && kinds.ally) || (e.enemy && kinds.enemy);
  const usable = ge.list.filter(wanted);
  const popOf = t => (rows.byTag.get(t) || {pop: 0}).pop;
  const sel0 = geo.tag, ego = !!sel0 && usable.some(e => e.a === sel0 || e.b === sel0);
  // whole map: overlord ties and the ties that run through a war's leaders; one nation: all of its own ties
  const draw = ego ? usable : usable.filter(e => e.sub != null || e.lead || (kinds.pact && e.pact && (gp.has(e.a) || gp.has(e.b))) || (kinds.cb && e.cbs.some(c => gp.has(c.from))));
  const degree = new Map();
  draw.forEach(e => { degree.set(e.a, (degree.get(e.a) || 0) + 1); degree.set(e.b, (degree.get(e.b) || 0) + 1); });
  let tags = [...degree.keys()], total;
  if (ego) {
    const mine = usable.filter(e => e.a === sel0 || e.b === sel0), str = geoStr;
    const nb = mine.map(e => ({t: e.a === sel0 ? e.b : e.a, s: str(e)})).sort((a, b) => b.s - a.s || popOf(b.t) - popOf(a.t));
    total = nb.length + 1;
    tags = [sel0, ...nb.slice(0, 60).map(x => x.t)];
  } else {
    if (geo.show === 'gp') {
      const near = new Set(gp); draw.forEach(e => { if (gp.has(e.a)) near.add(e.b); if (gp.has(e.b)) near.add(e.a); });
      tags = tags.filter(t => near.has(t));
    }
    total = tags.length;
    if (tags.length > 70) tags = [...tags].sort((a, b) => (gp.has(b) - gp.has(a)) || (degree.get(b) * Math.sqrt(popOf(b) + 1) - degree.get(a) * Math.sqrt(popOf(a) + 1))).slice(0, 70);
  }
  const tagSet = new Set(tags), links = draw.filter(e => tagSet.has(e.a) && tagSet.has(e.b) && (!ego || e.a === sel0 || e.b === sel0 || e.sub != null));
  const nodes = tags.map(t => ({tag: t, r: s5Clamp(5 + Math.sqrt(popOf(t) / 1e6) * 1.7, 5, 24), deg: degree.get(t) || 0, gp: gp.has(t)}));
  // the bar's nation picker and legend toggles
  const spanTxt = (GEO_SPANS.find(s => s[0] === geo.span) || [0, ''])[1];
  const alive = rows.rows.filter(r => r.pop > 0).map(r => r.tag).sort((a, b) => nameOf(a, date).localeCompare(nameOf(b, date)));
  const tools = econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Look at'}),
    s5Select([['', 'Nobody selected'], ...alive.map(t => [t, nameOf(t, date)])], geo.tag || '', v => { geo.tag = v || null; geoDraw(); }, 'Nation'));
  GEO_KEYS.filter(([k]) => geo.pacts || (k !== 'pact' && k !== 'cb')).forEach(([k, l]) => {
    const b = econH('button', {type: 'button', class: 'geo-key', 'aria-pressed': !!kinds[k]}, econH('i'), l);
    b.firstChild.style.background = GEO_COL[k]; b.onclick = () => { kinds[k] = !kinds[k]; geoDraw(); }; tools.append(b);
  });
  body.append(tools);
  body.append(s5Tiles([
    ['Nations tied together', String(total), total > nodes.length ? 'showing the ' + nodes.length + (ego ? ' it is tied to most' : ' that matter most') : 'wars ' + spanTxt],
    ['Overlord and subject', String(ge.list.filter(e => e.sub != null).length), 'at this save'],
    ...(geo.pacts ? [['Alliances', String(ge.list.filter(e => e.pact).length), 'treaties at this save']] : []),
    ['Wars counted', String(new Set(ge.list.flatMap(e => [...e.wars])).size), spanTxt],
    ['Most tied nation', (() => { const t = [...degree.entries()].sort((a, b) => b[1] - a[1])[0]; return t ? nameOf(t[0], date) : '—'; })(), (() => { const t = [...degree.entries()].sort((a, b) => b[1] - a[1])[0]; return t ? t[1] + ' ties' : ''; })()]]));
  if (!nodes.length) { body.append(s5Note('No ties to draw with these settings. Try a longer span of wars, or turn the lines back on.')); geoMissing(body); return; }
  if (geo.pacts && !geoPactsAt(date)) body.append(s5Note('This save lists no alliances or casus belli, so only overlords, subjects and wars are drawn for it.'));
  const wrap = econH('div', {class: 'geo-grid'}), side = econH('div', {class: 'geo-side'});
  const svg = el('svg', {viewBox: '0 0 1000 640', class: 'geo-svg ct-svg', role: 'img', 'aria-label': 'Network of nations'});
  wrap.append(econH('figure', {class: 'geo-fig'}, svg), side);
  body.append(wrap);
  if (ego) geoEgo(sel0, nodes, links);
  else geoLayout(nodes, links, nodes.filter(n => geo.pos.has(n.tag)).length >= nodes.length * 0.8);
  const P = t => geo.pos.get(t), sel = ego ? sel0 : null, nbr = new Set();
  if (sel) links.forEach(e => { if (e.a === sel) nbr.add(e.b); if (e.b === sel) nbr.add(e.a); });
  const lineEls = [];
  const draw1 = (e, kind, off) => {
    const a = P(e.a), b = P(e.b); if (!a || !b) return;
    const w = kind === 'sub' ? 2.6 : kind === 'pact' ? 2.4 : kind === 'cb' ? 1.8 : 1 + Math.min(3, Math.log2((kind === 'ally' ? e.ally : e.enemy) + 1) * 1.1);
    const hot = sel && (e.a === sel || e.b === sel);
    const path = el('path', {fill: 'none', stroke: GEO_COL[kind], 'stroke-width': hot ? w + 1.2 : w, opacity: sel ? (hot ? .9 : .14) : .5, class: 'geo-edge'});
    if (kind === 'cb') path.setAttribute('stroke-dasharray', '7 5');
    if (kind === 'ally') path.setAttribute('stroke-dasharray', '2 4');
    const tt = el('title'); tt.textContent = nameOf(e.a, date) + ' – ' + nameOf(e.b, date) + ': ' + (kind === 'sub' ? (e.subOf === e.a ? nameOf(e.a, date) + ' is overlord (' + GEO_SUBKIND[e.sub] + ')' : nameOf(e.b, date) + ' is overlord (' + GEO_SUBKIND[e.sub] + ')') : kind === 'pact' ? 'allied by treaty' : kind === 'cb' ? e.cbs.map(c => nameOf(c.from, date) + ' holds ' + geoCbName(c.type)).join('; ') : kind === 'ally' ? e.ally + (e.ally === 1 ? ' war' : ' wars') + ' on the same side' : e.enemy + (e.enemy === 1 ? ' war' : ' wars') + ' against each other');
    path.append(tt); svg.append(path);
    lineEls.push({e, path, off});
  };
  links.forEach(e => {
    let off = 0;
    [['sub', e.sub != null], ['pact', e.pact], ['cb', e.cbs.length > 0], ['ally', e.ally > 0], ['enemy', e.enemy > 0]].forEach(([k, has]) => {
      if (has && kinds[k] && (geo.pacts || (k !== 'pact' && k !== 'cb'))) { draw1(e, k, off); off += 14; }
    });
  });
  const setPaths = () => lineEls.forEach(({e, path, off}) => {
    const a = P(e.a), b = P(e.b), mx = (a[0] + b[0]) / 2, my = (a[1] + b[1]) / 2, dx = b[0] - a[0], dy = b[1] - a[1], d = Math.hypot(dx, dy) || 1;
    path.setAttribute('d', off ? `M${a[0]} ${a[1]} Q${mx - dy / d * off} ${my + dx / d * off} ${b[0]} ${b[1]}` : `M${a[0]} ${a[1]} L${b[0]} ${b[1]}`);
  });
  setPaths();
  const nodeEls = [], labelled = new Set([...nodes].sort((a, b) => ((b.gp ? 1e4 : 0) + b.deg * b.r) - ((a.gp ? 1e4 : 0) + a.deg * a.r)).slice(0, 24).map(n => n.tag));
  nodes.sort((a, b) => b.r - a.r).forEach(n => {
    const g = el('g', {class: 'geo-node', tabindex: 0, role: 'button', 'aria-label': nameOf(n.tag, date)});
    g.setAttribute('opacity', 1);
    const c = el('circle', {r: n.r, fill: colourFor(n.tag), stroke: n.tag === sel ? '#fff' : n.gp ? '#E7C464' : 'rgba(255,255,255,.55)', 'stroke-width': n.tag === sel ? 3 : n.gp ? 2.4 : 1.2});
    const tt = el('title'); tt.textContent = nameOf(n.tag, date) + ' · ' + n.deg + ' ties' + (n.gp ? ' · Great Power' : ''); c.append(tt); g.append(c);
    const showName = n.tag === sel || (sel ? (nbr.has(n.tag) && (n.r > 8 || nodes.length < 25)) : labelled.has(n.tag));
    if (showName) {
      const t = el('text', {x: 0, y: n.r + 12, 'text-anchor': 'middle', 'font-size': 11.5, class: 'geo-label'}); t.textContent = nameOf(n.tag, date); g.append(t);
    }
    svg.append(g); nodeEls.push({n, g});
    const place = () => g.setAttribute('transform', `translate(${P(n.tag)[0]} ${P(n.tag)[1]})`); place();
    let drag = null;
    g.addEventListener('pointerdown', ev => { drag = {x: ev.clientX, y: ev.clientY, moved: false}; g.setPointerCapture(ev.pointerId); });
    g.addEventListener('pointermove', ev => {
      if (!drag) return;
      const r = svg.getBoundingClientRect(), sx = 1000 / r.width, sy = 640 / r.height;
      if (Math.abs(ev.clientX - drag.x) + Math.abs(ev.clientY - drag.y) > 4) drag.moved = true;
      if (drag.moved) { geo.pos.set(n.tag, [s5Clamp((ev.clientX - r.left) * sx, 20, 980), s5Clamp((ev.clientY - r.top) * sy, 20, 620)]); place(); setPaths(); }
    });
    g.addEventListener('pointerup', () => { if (drag && !drag.moved) { geo.tag = geo.tag === n.tag ? null : n.tag; geoDraw(); } drag = null; });
    g.addEventListener('keydown', ev => { if (ev.key === 'Enter') { geo.tag = geo.tag === n.tag ? null : n.tag; geoDraw(); } });
  });
  geoSide(side, ge, date, rows);
  geoMissing(body);
}
function geoMissing(body) {
  if (geo.pacts) {
    body.append(s5Missing('Spheres of influence and guarantees are not in the report.', 'Alliances, casus belli and reparations are read from the save’s diplomacy block, and overlords and subjects from its vassal, union and substate entries. Spheres and influence levels are kept elsewhere, in each Great Power’s own record, in a form the scanner does not decode yet, and guarantees are not written there at all. A casus belli line is a grievance one side holds, not a war: it says what a Great Power could declare, and the line’s tooltip names it.'));
    return;
  }
  body.append(s5Missing('Alliances and casus belli are not in this report.', 'This report was built by a scanner that does not read the save’s diplomacy block, so the graph uses what the report holds: who is overlord of whom, and who fought on which side. “Fought on the same side” is the nearest thing to an alliance and “fought against each other” the nearest to a rivalry. Build the report again with the newer scanner and the real alliances and casus belli appear.'));
}
/* with no nation selected: what the Great Powers are tied to by treaty and what they hold against others */
function geoSideGlobal(side, ge, date, ul) {
  const gp = ctGP(date), nm = t => nameOf(t, date);
  const net = gp.map(g => ({g, allies: ge.list.filter(e => e.pact && (e.a === g || e.b === g)).map(e => e.a === g ? e.b : e.a), cb: ge.list.flatMap(e => e.cbs.filter(c => c.from === g))})).filter(x => x.allies.length || x.cb.length);
  if (!net.length) return;
  side.append(econH('h3', {class: 's5-h3', text: 'Great Powers: treaties and casus belli'}),
    econH('ul', {class: 'geo-list geo-pairs'}, ...net.map(x => {
      const b = s5Nation(x.g, date); b.onclick = ev => { ev.stopPropagation(); geo.tag = x.g; geoDraw(); window.scrollTo(0, 0); };
      return econH('li', null, b, econH('span', {class: 'ct-dim', text: ' ' + x.allies.length + (x.allies.length === 1 ? ' ally' : ' allies') + (x.cb.length ? ' · ' + x.cb.length + ' casus belli' : '')}));
    })));
}
function geoSide(side, ge, date, rows) {
  side.replaceChildren();
  const nm = t => nameOf(t, date), btn = t => { const b = s5Nation(t, date); b.onclick = e => { e.stopPropagation(); geo.tag = t; geoDraw(); window.scrollTo(0, 0); }; return b; };
  const sel = geo.tag;
  if (!sel) {
    side.append(econH('h3', {class: 's5-h3', style: 'margin-top:0', text: 'Click a nation'}), s5Note('Selecting a nation shows its whole network: overlord, subjects, who it has fought beside and against. Drag a nation to move it.'));
    const top = (key, n) => ge.list.filter(e => e[key] > 0).sort((a, b) => b[key] - a[key] || (b.wars.size - a.wars.size)).slice(0, n);
    const ul = (items, fmt, sep) => econH('ul', {class: 'geo-list geo-pairs'}, ...items.map(e => econH('li', null, btn(e.a), econH('span', {class: 'ct-dim', text: ' ' + sep + ' '}), btn(e.b), econH('span', {class: 'ct-dim', text: ' · ' + fmt(e)}))));
    side.append(econH('h3', {class: 's5-h3', text: 'Most often against each other'}), ul(top('enemy', 8), e => e.enemy + (e.enemy === 1 ? ' war' : ' wars'), 'vs'));
    side.append(econH('h3', {class: 's5-h3', text: 'Most often on the same side'}), ul(top('ally', 8), e => e.ally + (e.ally === 1 ? ' war' : ' wars'), '+'));
    if (geo.pacts) geoSideGlobal(side, ge, date, ul);
    return;
  }
  const mine = ge.list.filter(e => e.a === sel || e.b === sel), other = e => e.a === sel ? e.b : e.a;
  const over = mine.find(e => e.sub != null && e.subOf !== sel), subs = mine.filter(e => e.sub != null && e.subOf === sel);
  const foes = mine.filter(e => e.enemy).sort((a, b) => b.enemy - a.enemy), friends = mine.filter(e => e.ally).sort((a, b) => b.ally - a.ally);
  const treaty = mine.filter(e => e.pact), holds = mine.flatMap(e => e.cbs.filter(c => c.from === sel)), faces = mine.flatMap(e => e.cbs.filter(c => c.to === sel));
  const owed = mine.filter(e => e.rep && e.rep.payee === sel), owes = mine.filter(e => e.rep && e.rep.payer === sel);
  const row = rows.byTag.get(sel);
  const flag = nationFlag(sel); flag.classList.add('ct-flag');
  side.append(econH('div', {class: 'geo-selhead'}, flag, econH('div', null, econH('h3', {class: 's5-h3', style: 'margin:0', text: nm(sel)}),
    econH('p', {class: 'note', style: 'margin:2px 0 0', text: row ? s5Big(row.pop) + ' people · ' + mine.length + ' ties' : mine.length + ' ties'}))));
  const sect = (title, items) => { if (!items.length) return; side.append(econH('h4', {class: 'geo-h4', text: title}), econH('ul', {class: 'geo-list'}, ...items)); };
  if (over) sect('Overlord', [econH('li', null, btn(other(over)), econH('span', {class: 'ct-dim', text: ' ' + GEO_SUBKIND[over.sub]}))]);
  sect('Subjects (' + subs.length + ')', subs.map(e => econH('li', null, btn(other(e)), econH('span', {class: 'ct-dim', text: ' ' + GEO_SUBKIND[e.sub]}))));
  if (geo.pacts) {
    sect('Allied by treaty (' + treaty.length + ')', treaty.slice(0, 24).map(e => econH('li', null, btn(other(e)))));
    const grouped = (list, key) => { const m = new Map(); list.forEach(c => { const t = c[key]; (m.get(t) || m.set(t, []).get(t)).push(geoCbName(c.type)); }); return [...m.entries()]; };
    sect('Holds a casus belli against (' + new Set(holds.map(c => c.to)).size + ')', grouped(holds, 'to').slice(0, 14).map(([t, ty]) => econH('li', null, btn(t), econH('span', {class: 'ct-dim', text: ' ' + ty.join(', ')}))));
    sect('Faces a casus belli from (' + new Set(faces.map(c => c.from)).size + ')', grouped(faces, 'from').slice(0, 14).map(([t, ty]) => econH('li', null, btn(t), econH('span', {class: 'ct-dim', text: ' ' + ty.join(', ')}))));
    sect('Owed war reparations by', owed.map(e => econH('li', null, btn(other(e)))));
    sect('Pays war reparations to', owes.map(e => econH('li', null, btn(other(e)))));
  }
  const wnames = e => [...e.wars].slice(0, 2).map(i => DATA.wars[i].name).join('; ');
  sect('Fought against (' + foes.length + ')', foes.slice(0, 14).map(e => econH('li', null, btn(other(e)), econH('span', {class: 'ct-dim', text: ' ' + e.enemy + (e.enemy === 1 ? ' war' : ' wars') + (e.wars.size ? ' · ' + wnames(e) : '')}))));
  sect('Fought beside (' + friends.length + ')', friends.slice(0, 14).map(e => econH('li', null, btn(other(e)), econH('span', {class: 'ct-dim', text: ' ' + e.ally + (e.ally === 1 ? ' war' : ' wars')}))));
  if (!mine.length) side.append(s5Note('No ties for this nation with the current settings.'));
  side.append(econH('div', {class: 'ct-actions'}, econH('button', {type: 'button', text: 'Country page →', onclick: () => openCountry(sel, date)})));
}

/* =============== CHRONICLE: the campaign read back from its saves =============== */
const ch = {view: 'overview', cats: new Set(['gp', 'rank', 'war', 'nation', 'society']), major: true, find: '', metric: 'gdp', built: null};
const CH_VIEWS = [['overview', 'Overview', 'The turning points of the campaign'], ['timeline', 'Timeline', 'Every event the analyser found'], ['history', 'History', 'A written history of this world']];
const CH_CATS = [['gp', 'Great Powers'], ['rank', 'Rankings'], ['war', 'Wars'], ['nation', 'Nations and politics'], ['society', 'Society and economy']];
const CH_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
const chMonth = d => CH_MONTHS[(+String(d).split('.')[1] || 1) - 1];
const chWhen = d => chMonth(d) + ' ' + s5Year(d);
/* a nation's name inside a sentence ("the French Republic") or at its start ("The French Republic") */
const chSave = d => { let b = DATA.dates[0]; for (const x of DATA.dates) { if (mkDK(x) <= mkDK(d)) b = x; else break; } return b; };
const chN = (t, d, cap) => { const n = nameOf(t, chSave(d)); return /^The /.test(n) ? (cap ? n : 'the ' + n.slice(4)) : n; };
const chNames = (tags, d, and) => s5Join(tags.map(t => chN(t, d)), and || 'and');

/* the figures a ranking can be made of; each says how to word a lead change, a place in the top three, and an overtake */
const CH_METRICS = [
  {k: 'gdp', pick: r => r.gdp, lead: 'the world’s largest economy', rank: ['', 'the second-largest economy', 'the third-largest economy'], over: 'in economic size', w: 1, cat: 'rank'},
  {k: 'pop', pick: r => r.pop, min: 1e6, lead: 'the world’s most populous nation', rank: ['', 'the second most populous nation', 'the third most populous nation'], over: 'in population', w: 1, cat: 'rank'},
  {k: 'ipower', pick: r => r.ipower, lead: 'the world’s leading industrial power', rank: ['', 'the second industrial power', 'the third industrial power'], over: 'in industrial power', w: 1, cat: 'rank'},
  {k: 'army', pick: r => r.brig, lead: 'the world’s largest army', rank: ['', 'the second-largest army', 'the third-largest army'], over: 'in army size', w: .75, cat: 'rank'},
  {k: 'navy', pick: r => r.ships, lead: 'the world’s largest navy', rank: ['', 'the second-largest navy', 'the third-largest navy'], over: 'in ships', w: .7, cat: 'rank'},
  {k: 'techs', pick: r => r.techs, lead: 'the world’s technological leader', rank: ['', 'the second most advanced nation in technology', 'the third most advanced nation in technology'], over: 'in technology', w: .6, cat: 'rank', min: 1e6},
  {k: 'land', pick: r => r.provinces, lead: 'the world’s largest state by territory', rank: ['', 'the second-largest state by territory', 'the third-largest state by territory'], over: 'in territory', w: .6, cat: 'rank'},
  {k: 'lit', pick: r => r.lit, min: 2e6, lead: 'the most literate of the large nations', rank: ['', 'the second most literate large nation', 'the third most literate large nation'], over: 'in literacy', w: .5, cat: 'rank'}];

function chResult(w) {
  const A = new Set(w.attackers || []), D = new Set(w.defenders || []);
  let ta = 0, td = 0;
  (w.goals || []).forEach(g => { if (g.took > 0 || g.met) { if (A.has(g.actor)) ta += Math.max(1, g.took); else if (D.has(g.actor)) td += Math.max(1, g.took); } });
  let ma = 0, md = 0;
  (w.transfers || []).forEach(t => { if (A.has(t[3])) ma++; else if (D.has(t[3])) md++; });
  const a = ta + ma * .01, d = td + md * .01;
  return {side: a > d ? 'attackers' : d > a ? 'defenders' : '', moved: (w.transfers || []).length, ta, td};
}
const chLoss = w => ((w.losses || w.side_losses || []).slice(0, 2)).reduce((s, v) => s + (v || 0), 0);
const chLeaders = (parties, fallback, d) => { const L = (parties || []).filter(p => p.leads).map(p => p.tag); return (L.length ? L : (fallback || []).slice(0, 1)); };

/* everything the chronicle needs, worked out once from the report */
function chBuild() {
  if (ch.built) return ch.built;
  const dates = DATA.dates, N = dates.length, last = N - 1, R = dates.map(d => s5Rows(d));
  const ev = [], players = new Set(PLAYER_TAGS);
  const add = (i, cat, kind, tags, text, past, score) => ev.push({i, d: dates[i], y: s5Yr(dates[i]), cat, kind, tags, text, past: past || text, score, player: tags.some(t => players.has(t))});
  /* --- rankings --- */
  const top = {}, place = {};
  CH_METRICS.forEach(m => {
    top[m.k] = []; place[m.k] = [];
    for (let i = 0; i < N; i++) {
      const rows = R[i].rows.filter(r => r.pop >= (m.min || S5_MIN_POP)).map(r => [r.tag, m.pick(r)]).filter(x => x[1] != null && x[1] > 0).sort((a, b) => b[1] - a[1]);
      top[m.k].push(rows.slice(0, 12).map(x => x[0]));
      const pl = new Map(); rows.slice(0, 12).forEach((x, k) => pl.set(x[0], k + 1)); place[m.k].push(pl);
    }
    const seen = new Map();
    const fresh = (key, i) => { const v = seen.get(key); if (v !== undefined && s5Yr(dates[i]) - v < 3) return false; seen.set(key, s5Yr(dates[i])); return true; };
    const lbl = (t, i) => nameOf(t, dates[i]);
    /* the leader, with spells shorter than two years folded into the leader they interrupt */
    const runs = [];
    top[m.k].forEach((a, i) => {
      const t = a[0]; if (!t) return; const L = runs[runs.length - 1];
      if (L && lbl(L.t, L.to) === lbl(t, i)) { L.to = i; L.t = t; } else runs.push({t, from: i, to: i});
    });
    for (let again = true; again;) {
      again = false;
      for (let r = 1; r < runs.length - 1; r++) {
        const dur = s5Yr(dates[Math.min(last, runs[r].to + 1)]) - s5Yr(dates[runs[r].from]);
        if (dur < 2) {
          runs[r - 1].to = runs[r].to; runs.splice(r, 1);
          if (runs[r] && lbl(runs[r].t, runs[r].from) === lbl(runs[r - 1].t, runs[r - 1].to)) { runs[r - 1].to = runs[r].to; runs.splice(r, 1); }
          again = true; break;
        }
      }
    }
    const leadAt = new Map(); runs.forEach((run, r) => { if (r) leadAt.set(run.from, {now: run.t, was: runs[r - 1].t}); });
    for (let i = 1; i < N; i++) {
      const hold = (t, rk) => { if (i === last) return true; for (let j = i + 1; j < N && s5Yr(dates[j]) - s5Yr(dates[i]) <= 1.5; j++) if ((place[m.k][j].get(t) || 99) > rk) return false; return true; };
      const now = top[m.k][i][0], L = leadAt.get(i);
      if (L) {
        const live = R[i].byTag.has(L.was);
        add(i, 'rank', 'lead', [L.now, L.was], live ? `${chN(L.now, dates[i], 1)} overtakes ${chN(L.was, dates[i])} as ${m.lead}` : `${chN(L.now, dates[i], 1)} becomes ${m.lead}`,
          live ? `${chN(L.now, dates[i], 1)} overtook ${chN(L.was, dates[i])} as ${m.lead}` : `${chN(L.now, dates[i], 1)} became ${m.lead}`, 78 * m.w + (m.k === 'gdp' || m.k === 'pop' ? 12 : 0));
        continue;
      }
      for (const rk of [2, 3]) {
        const t = top[m.k][i][rk - 1], prevRank = t ? (place[m.k][i - 1].get(t) || 99) : 99;
        if (t && prevRank > rk && prevRank > 3 && hold(t, 3) && fresh(m.k + '|top|' + t, i)) {
          add(i, 'rank', 'top', [t], `${chN(t, dates[i], 1)} becomes ${m.rank[rk - 1]}`, `${chN(t, dates[i], 1)} became ${m.rank[rk - 1]}`, 50 * m.w + (rk === 2 ? 8 : 0));
        }
      }
      // overtaking a nation just above it among the top six
      for (let a = 1; a < 6; a++) {
        const A = top[m.k][i][a]; if (!A) continue;
        const pa = place[m.k][i - 1].get(A); if (!pa || pa > 6) continue;
        const B = top[m.k][i][a + 1]; if (!B) continue;
        const pb = place[m.k][i - 1].get(B);
        if (pb && pb < pa && pb <= 6 && A !== now && hold(A, a + 1) && pa > 3 && lbl(A, i) !== lbl(B, i) && fresh(m.k + '|over|' + A + B, i)) {
          add(i, 'rank', 'over', [A, B], `${chN(A, dates[i], 1)} surpasses ${chN(B, dates[i])} ${m.over}`, `${chN(A, dates[i], 1)} surpassed ${chN(B, dates[i])} ${m.over}`, 36 * m.w);
        }
      }
    }
  });
  /* --- Great Powers --- */
  const gp = dates.map(d => ctGP(d));
  const gnm = (t, i) => nameOf(t, dates[i]);
  for (let i = 1; i < N; i++) {
    const was = new Set(gp[i - 1]), now = new Set(gp[i]);
    const joined = gp[i].filter(t => !was.has(t)), left = gp[i - 1].filter(t => !now.has(t));
    const jn = new Set(joined.map(t => gnm(t, i))), ln = new Set(left.map(t => gnm(t, i - 1)));
    joined.forEach(t => { if (ln.has(gnm(t, i))) return; if (i === last || (gp[i + 1] || []).includes(t)) add(i, 'gp', 'gpin', [t], `${chN(t, dates[i], 1)} becomes a Great Power`, `${chN(t, dates[i], 1)} was recognised as a Great Power`, 88); });
    left.forEach(t => { if (jn.has(gnm(t, i - 1))) return; if (i === last || !(gp[i + 1] || []).includes(t)) add(i, 'gp', 'gpout', [t], `${chN(t, dates[i - 1], 1)} loses its Great Power status`, `${chN(t, dates[i - 1], 1)} lost its Great Power status`, R[i].byTag.has(t) ? 86 : 70); });
    if (gp[i][0] && gp[i - 1][0] && gp[i][0] !== gp[i - 1][0] && gnm(gp[i][0], i) !== gnm(gp[i - 1][0], i - 1) && (i === last || gp[i + 1][0] === gp[i][0]))
      add(i, 'gp', 'gplead', [gp[i][0], gp[i - 1][0]], `${chN(gp[i][0], dates[i], 1)} replaces ${chN(gp[i - 1][0], dates[i])} as the leading Great Power`, `${chN(gp[i][0], dates[i], 1)} replaced ${chN(gp[i - 1][0], dates[i])} as the leading Great Power`, 84);
  }
  /* --- nations that appear and disappear: who took the land --- */
  mapDecoded();
  const ownAt = d => (mapOwners[d] || {own: new Map()}).own;
  const first = new Map(), lastSeen = new Map();
  R.forEach((rw, i) => rw.rows.forEach(r => { if (!first.has(r.tag)) first.set(r.tag, i); lastSeen.set(r.tag, i); }));
  const moves = (i) => { // provinces that changed owner between save i-1 and i: 'from>to' -> count
    const a = ownAt(dates[i - 1]), b = ownAt(dates[i]), m = new Map();
    for (const [pid, o] of b) { const p = a.get(pid); if (p !== undefined && p !== o) { const k = MAP.tags[p] + '>' + MAP.tags[o]; m.set(k, (m.get(k) || 0) + 1); } }
    return m;
  };
  const moved = [null]; for (let i = 1; i < N; i++) moved.push(moves(i));
  const sizeOf = (t, i) => { const r = R[i].byTag.get(t); return r ? r.pop : 0; };
  const provOf = (t, i) => { const r = R[i].byTag.get(t); return r ? r.provinces : 0; };
  const succ = DATA.succession || {};
  const cont = new Map(), bornAt = new Set();   // cont: a tag that is the same state as one that vanished at the same save
  const listN = (tags, d) => { const sh = tags.slice(0, 4).map(t => chN(t, d)); if (tags.length > 4) sh.push((tags.length - 4) + ' other states'); return s5Join(sh); };
  for (const [t, i] of first) {
    if (i === 0) continue;
    const seenBig = Math.max(...R.slice(i).map(rw => (rw.byTag.get(t) || {pop: 0}).pop));
    if (seenBig < 1e6 && !gp.some(g => g.includes(t))) continue;
    const src = new Map(); (moved[i] || new Map()).forEach((n, k) => { const [f, to] = k.split('>'); if (to === t && f !== t) src.set(f, (src.get(f) || 0) + n); });
    const s = [...src.entries()].sort((a, b) => b[1] - a[1]), tot = s.reduce((x, y) => x + y[1], 0), sc = succ[t];
    let text, past;
    const from = sc && sc.from.length ? sc.from.map(x => x[0]) : s.filter(x => x[1] >= Math.max(1, tot * .25)).map(x => x[0]);
    let score = 55 + Math.min(30, Math.log10(Math.max(1, seenBig / 1e5)) * 14) + (gp.some(g => g.includes(t)) ? 12 : 0);
    const shareOf = sc && sc.from.length ? sc.from[0][1] : (tot ? (s[0] ? s[0][1] / tot : 0) : 0);
    if (from.length === 1 && shareOf >= .9 && provOf(from[0], i - 1) > 0 && provOf(t, i) / provOf(from[0], i - 1) >= .75 && provOf(t, i) / provOf(from[0], i - 1) <= 1.34) {
      cont.set(t, from[0]);
      if (nameOf(t, dates[i]) === nameOf(from[0], dates[i - 1])) continue;
      text = `${chN(from[0], dates[i - 1], 1)} is reorganised as ${chN(t, dates[i])}`; past = `${chN(from[0], dates[i - 1], 1)} was reorganised as ${chN(t, dates[i])}`; score -= 12;
    }
    else if (from.length >= 2) { text = `${chN(t, dates[i], 1)} is formed from ${listN(from, dates[i - 1])}`; past = `${chN(t, dates[i], 1)} was formed from ${listN(from, dates[i - 1])}`; }
    else if (from.length === 1) { text = `${chN(t, dates[i], 1)} emerges from ${chN(from[0], dates[i - 1])}`; past = `${chN(t, dates[i], 1)} emerged from ${chN(from[0], dates[i - 1])}`; }
    else { text = `${chN(t, dates[i], 1)} appears on the map`; past = `${chN(t, dates[i], 1)} appeared on the map`; }
    bornAt.add(t + '|' + i);
    add(i, 'nation', 'born', [t, ...from], text, past, score);
  }
  const gone = new Map();
  for (const [t, i] of lastSeen) {
    if (i === last) continue;
    const at = i + 1, prevPop = sizeOf(t, i), prevProv = provOf(t, i);
    if (prevPop < 600000 && prevProv < 6 && !gp.some(g => g.includes(t))) continue;
    const dest = new Map(); (moved[at] || new Map()).forEach((n, k) => { const [f, to] = k.split('>'); if (f === t && to !== t) dest.set(to, (dest.get(to) || 0) + n); });
    const s = [...dest.entries()].sort((a, b) => b[1] - a[1]), tot = s.reduce((x, y) => x + y[1], 0);
    if (s[0] && (cont.get(s[0][0]) === t || nameOf(s[0][0], dates[at]) === nameOf(t, dates[i]))) continue;
    const key = at + '|' + (s[0] ? s[0][0] : '');
    let g = gone.get(key); if (!g) gone.set(key, g = {at, to: s[0] ? s[0][0] : null, share: s[0] && tot ? s[0][1] / tot : 0, list: [], pop: 0, parts: s.slice(0, 3).map(x => x[0])});
    g.list.push(t); g.pop += prevPop; if (!(s[0] && tot && s[0][1] / tot >= .55)) g.part = true;
  }
  for (const g of gone.values()) {
    if (g.to && bornAt.has(g.to + '|' + g.at)) continue;   // the state formed from them already says so
    const d0 = dates[g.at - 1], d1 = dates[g.at], big = g.list.some(t => gp.some(x => x.includes(t)));
    const sc = 52 + Math.min(34, Math.log10(Math.max(1, g.pop / 1e5)) * 15) + (big ? 14 : 0);
    if (g.to && !g.part && g.list.length >= 3) {
      add(g.at, 'nation', 'merge', [g.to, ...g.list], `${chN(g.to, d1, 1)} absorbs ${listN(g.list, d0)}`, `${chN(g.to, d1, 1)} absorbed ${listN(g.list, d0)}`, sc + 8);
    } else g.list.forEach(t => {
      if (g.to && !g.part) add(g.at, 'nation', 'gone', [g.to, t], `${chN(t, d0, 1)} is absorbed by ${chN(g.to, d1)}`, `${chN(t, d0, 1)} was absorbed by ${chN(g.to, d1)}`, sc);
      else if (g.parts.length > 1) add(g.at, 'nation', 'gone', [...g.parts, t], `${chN(t, d0, 1)} is broken up between ${chNames(g.parts, d1)}`, `${chN(t, d0, 1)} was broken up between ${chNames(g.parts, d1)}`, sc);
      else add(g.at, 'nation', 'gone', [t], `${chN(t, d0, 1)} disappears from the map`, `${chN(t, d0, 1)} disappeared from the map`, sc - 10);
    });
  }
  /* --- government changes in the larger nations --- */
  const govAt = (t, i) => econGovernment(t, dates[i]);
  for (const t of DATA.tags) {
    let prev = null, prevI = -1;
    for (let i = 0; i < N; i++) {
      const r = R[i].byTag.get(t); if (!r) { prev = null; continue; }
      const g = govAt(t, i);
      if (prev && g && g !== prev && prevI === i - 1 && (r.pop >= 5e6 || gp[i].includes(t)) && (i === last || govAt(t, i + 1) === g)) {
        add(i, 'nation', 'gov', [t], `${chN(t, dates[i], 1)} changes its government from ${prev} to ${g}`, `${chN(t, dates[i], 1)} changed its government from ${prev} to ${g}`, 46 + (gp[i].includes(t) ? 22 : 0) + Math.min(10, r.pop / 3e7));
      }
      prev = g || prev; prevI = i;
    }
  }
  /* --- wars --- */
  const wars = (DATA.wars || []).map((w, k) => {
    const loss = chLoss(w), A = w.attackers || [], D = w.defenders || [], res = chResult(w);
    const involved = A.concat(D), gpIn = involved.filter(t => gp.some(g => g.includes(t))).length;
    const i0 = dates.findIndex(d => mkDK(d) >= mkDK(w.start)), pre = mkDK(w.start) < mkDK(dates[0]);
    return {k, w, loss, A, D, res, gpIn, pre, over: pre && !!w.end && mkDK(w.end) < mkDK(dates[0]), i: i0 < 0 ? last : i0};
  });
  const warsIn = wars.filter(x => !x.over);
  const lossSorted = warsIn.map(x => x.loss).sort((a, b) => a - b), p90 = lossSorted[Math.floor(lossSorted.length * .88)] || 0;
  warsIn.forEach(x => {
    const w = x.w, i = x.i;
    const la = chLeaders(w.attacker_parties, x.A), ld = chLeaders(w.defender_parties, x.D);
    if (!la.length || !ld.length) return;
    x.la = la; x.ld = ld;
    const magnitude = (x.loss >= p90 && x.loss > 0) || x.gpIn >= 2, mine = players.has(la[0]) || players.has(ld[0]);
    if (!magnitude && !mine) return;
    const sc = 40 + Math.min(30, Math.log10(Math.max(10, x.loss)) * 5) + Math.min(14, x.gpIn * 5) + Math.min(6, (x.A.length + x.D.length) / 4) + (mine ? 14 : 0);
    const sideTxt = `${chNames(la, w.start)}${x.A.length > la.length ? ' and ' + (x.A.length - la.length) + ' ' + (x.A.length - la.length === 1 ? 'ally' : 'allies') : ''} against ${chNames(ld, w.start)}${x.D.length > ld.length ? ' and ' + (x.D.length - ld.length) + ' ' + (x.D.length - ld.length === 1 ? 'ally' : 'allies') : ''}`;
    x.sideTxt = sideTxt;
    if (!x.pre) add(i, 'war', 'war', [la[0], ld[0]], `${w.name} begins: ${sideTxt}`, `${w.name} broke out, setting ${sideTxt}`, sc);
    if (w.end && x.loss >= p90 && x.loss > 0) {
      const j = Math.min(last, dates.findIndex(d => mkDK(d) >= mkDK(w.end)) < 0 ? last : dates.findIndex(d => mkDK(d) >= mkDK(w.end)));
      const winner = x.res.side === 'attackers' ? la : x.res.side === 'defenders' ? ld : null;
      add(j, 'war', 'warend', winner ? [winner[0]] : [la[0], ld[0]],
        winner ? `${w.name} ends in victory for ${chNames(winner, w.end)}` : `${w.name} ends without a clear winner`,
        winner ? `${w.name} ended in victory for ${chNames(winner, w.end)}` : `${w.name} ended without a clear winner`, sc - 10);
    }
  });
  /* --- people, hunger and milestones --- */
  const famine = new Map();
  for (let i = 0; i < N; i++) R[i].rows.forEach(r => {
    if (r.pop >= 2e6 && r.starv != null && r.starv >= 12 && (first.get(r.tag) === 0 || i - first.get(r.tag) >= 2)) {
      const prev = famine.get(r.tag);
      if (prev === undefined || s5Yr(dates[i]) - prev >= 6) { famine.set(r.tag, s5Yr(dates[i])); add(i, 'society', 'famine', [r.tag], `Famine grips ${chN(r.tag, dates[i])}: ${r.starv.toFixed(0)}% of its people are starving`, `Famine gripped ${chN(r.tag, dates[i])}, with ${r.starv.toFixed(0)}% of its people starving`, 40 + Math.min(18, r.starv * .35) + Math.min(8, r.pop / 1e7)); }
    }
    const b = i > 0 ? R[i - 1].byTag.get(r.tag) : null;
    if (b && r.pop >= 2e6 && b.pop > 0 && r.pop / b.pop < .88 && Math.abs(r.provinces - b.provinces) <= Math.max(1, b.provinces * .05)) {
      add(i, 'society', 'loss', [r.tag], `${chN(r.tag, dates[i], 1)} loses ${Math.round((1 - r.pop / b.pop) * 100)}% of its people (${s5Big(b.pop - r.pop)}) in one save interval`,
        `${chN(r.tag, dates[i], 1)} lost ${Math.round((1 - r.pop / b.pop) * 100)}% of its people (${s5Big(b.pop - r.pop)}) between ${dates[i - 1]} and ${dates[i]}`, 54 + Math.min(16, (b.pop - r.pop) / 2e6));
    }
  });
  const crossed = (key, fmt, thresholds, cat, score, wording) => {
    const done = new Set();
    for (let i = 1; i < N; i++) R[i].rows.forEach(r => {
      const b = R[i - 1].byTag.get(r.tag), v = r[key], vb = b ? b[key] : null;
      if (vb == null || v == null) return;
      thresholds.forEach(th => {
        const id = r.tag + '|' + key + '|' + th;
        if (vb < th && v >= th && !done.has(id) && Math.abs(r.provinces - b.provinces) <= Math.max(1, b.provinces * .08) && (gp[i].includes(r.tag) || (place.pop[i].get(r.tag) || 99) <= 8 || (place.gdp[i].get(r.tag) || 99) <= 8)) {
          done.add(id); add(i, 'society', 'mile', [r.tag], wording(r.tag, dates[i], th, true), wording(r.tag, dates[i], th, false), score);
        }
      });
    });
  };
  crossed('pop', null, [10e6, 25e6, 50e6, 100e6, 200e6], 'society', 38, (t, d, th, pres) => `${chN(t, d, 1)}’s population ${pres ? 'passes' : 'passed'} ${s5Big(th)}`);
  crossed('fl', null, [50, 100, 200, 400], 'society', 40, (t, d, th, pres) => `${chN(t, d, 1)}’s factories ${pres ? 'reach' : 'reached'} ${th} levels`);
  crossed('gdp', null, [100e9, 250e9, 500e9, 1e12], 'society', 40, (t, d, th, pres) => `${chN(t, d, 1)}’s economy ${pres ? 'passes' : 'passed'} $${th >= 1e12 ? (th / 1e12) + ' trillion' : (th / 1e9) + ' billion'} (estimated)`);
  for (const th of [1e9, 1.5e9, 2e9]) {
    for (let i = 1; i < N; i++) if (R[i - 1].world.pop < th && R[i].world.pop >= th) { add(i, 'society', 'mile', [], `The world’s population passes ${s5Big(th)}`, `The world’s population passed ${s5Big(th)}`, 58); break; }
  }
  ev.sort((a, b) => a.i - b.i || b.score - a.score);
  const scs = ev.map(e => e.score).sort((a, b) => a - b), majorCut = Math.max(58, scs[Math.floor(scs.length * .66)] || 0);
  ch.built = {dates, N, last, R, ev, top, place, gp, wars, warsIn, players, moved, majorCut};
  return ch.built;
}

/* the headline picks: the best-scoring events, spread over the years and over the kinds of event */
function chHeadlines(B, max = 16) {
  const picked = [], pool = B.ev.filter(e => e.score >= 45 && e.kind !== 'warend');
  const per = (arr, f) => arr.filter(f).length;
  while (picked.length < max) {
    let best = null, bs = -1;
    for (const e of pool) {
      if (picked.includes(e)) continue;
      const near = per(picked, p => Math.abs(p.y - e.y) < 2.5), sameCat = per(picked, p => p.cat === e.cat), sameTag = per(picked, p => p.tags[0] && p.tags[0] === e.tags[0]);
      const sameDay = per(picked, p => p.d === e.d);
      const adj = e.score - 18 * near - 4 * sameCat - 14 * sameTag - 30 * sameDay + (e.player ? 12 : 0);
      if (adj > bs) { bs = adj; best = e; }
    }
    if (!best || bs < 28) break;
    picked.push(best);
  }
  return picked.sort((a, b) => a.i - b.i || b.score - a.score);
}
/* how the world looked at a save, in a sentence */
function chOpening(B, i) {
  const d = B.dates[i], lead = B.gp[i][0], t = k => B.top[k][i][0];
  const by = new Map();
  [['the largest economy', t('gdp')], ['the most populous nation', t('pop')], ['the leading industrial power', t('ipower')], ['the largest army', t('army')]].forEach(([w, x]) => { if (x) by.set(x, (by.get(x) || []).concat(w)); });
  const parts = [];
  if (lead) parts.push(`${chN(lead, d)} is ${s5Join(['the leading Great Power'].concat(by.get(lead) || []))}`);
  by.forEach((ws, x) => { if (x !== lead) parts.push(`${chN(x, d)} is ${s5Join(ws)}`); });
  const txt = parts.join('; ');
  return s5Year(d) + ': ' + (txt ? txt[0].toUpperCase() + txt.slice(1) : 'the record begins') + '.';
}

/* ---- Chronicle: the three views, and the written history ---- */
function chInit() {
  const bar = mkId('chbar');
  bar.append(s5Segs(CH_VIEWS, ch.view, v => { ch.view = v; chDraw(); }, 'Chronicle views'));
  mkId('chbody').append(s5Note('Reading the campaign…'));
}
let chShown = false;
function chShow() { if (chShown) return; chShown = true; setTimeout(chDraw, 20); }
function chDraw() {
  const body = mkId('chbody'); body.replaceChildren();
  mkId('chwho').textContent = (CH_VIEWS.find(v => v[0] === ch.view) || [])[1] + ' · ' + DATA.dates[0] + ' – ' + DATA.lastDate;
  let B;
  try { B = chBuild(); } catch (e) { body.append(s5Note('The chronicle could not be built from this report: ' + e.message)); throw e; }
  if (B.N < 2) { body.append(s5Note('A chronicle needs at least two saves.')); return; }
  ({overview: chOverview, timeline: chTimeline, history: chHistory})[ch.view](body, B);
}
const chCap = s => s ? s[0].toUpperCase() + s.slice(1) : s;
const chLow = s => s.replace(/^The /, 'the ');
const CH_HOLD = [['gdp', 'the largest economy'], ['pop', 'the most people'], ['ipower', 'the strongest industry'], ['army', 'the largest army']];
/* "the Qing Empire had the largest economy and the most people; the United Kingdom had the strongest industry" */
function chHolders(B, i, specs) {
  const d = B.dates[i], by = new Map();
  specs.forEach(([k, w]) => { const t = B.top[k][i][0]; if (t) by.set(t, (by.get(t) || []).concat(w)); });
  return [...by.entries()].map(([t, ws]) => `${chN(t, d)} had ${s5Join(ws)}`).join('; ');
}
/* who held something at the start, at the end, or all along */
function chHeld(B, k, phrase) {
  const a = B.top[k][0][0], z = B.top[k][B.last][0], d0 = B.dates[0], d1 = B.dates[B.last];
  if (!a || !z) return '';
  if (B.top[k].every(x => x[0] && chN(x[0], d1) === chN(z, d1))) return `${chCap(chN(z, d1))} held ${phrase} throughout.`;
  if (chN(a, d0) === chN(z, d1)) return `${chCap(chN(z, d1))} held ${phrase} at the start and at the end of the record.`;
  return `${chCap(chN(a, d0))} had ${phrase} in ${s5Year(d0)}; by ${s5Year(d1)} it was ${chN(z, d1)}.`;
}
const chEvBtn = (e, B, hideYear) => {
  const t = e.tags[0], b = econH('button', {type: 'button', class: 'ch-ev', title: 'Open ' + (t ? nameOf(t, e.d) : 'the world map') + ' at ' + e.d});
  b.append(econH('span', {class: 'ch-year', text: hideYear ? '' : s5Year(e.d)}), econH('span', {class: 'ch-text'}, econH('span', {text: e.text + '.'}), econH('span', {class: 'ch-meta', text: ' ' + chMonth(e.d) + ' · ' + (CH_CATS.find(c => c[0] === e.cat) || [0, ''])[1] + (e.player ? ' · your nation' : '')})));
  if (e.player) b.classList.add('ch-player');
  b.onclick = () => { if (t) openCountry(t, e.d); };
  return b;
};
function chOverview(body, B) {
  const {dates, last, R, ev, gp} = B;
  const heads = chHeadlines(B, 16), nWars = B.warsIn.length, born = ev.filter(e => e.kind === 'born').length, gone = ev.filter(e => e.kind === 'gone' || e.kind === 'merge').length;
  body.append(s5Tiles([
    ['Span', s5Year(dates[0]) + ' – ' + s5Year(dates[last]), B.N + ' saves'],
    ['Events found', s5Int(ev.length), heads.length + ' headlines below'],
    ['Wars', s5Int(nWars), s5Big(B.warsIn.reduce((s, x) => s + x.loss, 0)) + ' recorded losses'],
    ['Great Powers', gp[0].length + ' → ' + gp[last].length, s5Int(ev.filter(e => e.kind === 'gpin').length) + ' joined · ' + s5Int(ev.filter(e => e.kind === 'gpout').length) + ' fell out'],
    ['Nations', R[0].rows.length + ' → ' + R[last].rows.length, born + ' new · ' + gone + ' gone']]));
  body.append(econH('h3', {class: 's5-h3', text: 'Campaign overview'}));
  body.append(s5Note('Generated from the saves: the moments where a ranking changed hands, a Great Power rose or fell, a state appeared or vanished, or a war left its mark. Click one to open the nation it is about.'));
  const list = econH('div', {class: 'ch-list'});
  list.append(econH('div', {class: 'ch-ev ch-frame'}, econH('span', {class: 'ch-year', text: s5Year(dates[0])}), econH('span', {class: 'ch-text', text: chOpening(B, 0).replace(/^\d+: /, '')})));
  heads.forEach(e => list.append(chEvBtn(e, B)));
  list.append(econH('div', {class: 'ch-ev ch-frame'}, econH('span', {class: 'ch-year', text: s5Year(dates[last])}), econH('span', {class: 'ch-text', text: chOpening(B, last).replace(/^\d+: /, '')})));
  body.append(list);
  // then and now
  body.append(econH('h3', {class: 's5-h3', text: 'Then and now'}));
  const grid = econH('div', {class: 'ch-then'});
  [['gdp', 'Largest economies', v => econMoney(v)], ['pop', 'Most people', v => s5Big(v)], ['ipower', 'Industrial power', v => v.toFixed(1) + '%'], ['army', 'Largest armies', v => s5Int(v) + ' brigades']].forEach(([k, title, fmt]) => {
    const m = CH_METRICS.find(x => x.k === k), tb = econH('table', {class: 'ch-table'});
    tb.append(econH('caption', {text: title}), econH('thead', null, econH('tr', null, econH('th', {text: '#'}), econH('th', {text: s5Year(dates[0])}), econH('th', {text: s5Year(dates[last])}))));
    const tbody = econH('tbody');
    for (let r = 0; r < 6; r++) {
      const cell = i => { const t = B.top[k][i][r]; if (!t) return econH('td', {text: '—'}); const row = R[i].byTag.get(t), td = econH('td'); const b = s5Nation(t, dates[i]); td.append(b, econH('span', {class: 'ct-dim', text: ' ' + fmt(m.pick(row))})); return td; };
      tbody.append(econH('tr', null, econH('td', {class: 'ct-dim', text: String(r + 1)}), cell(0), cell(last)));
    }
    tb.append(tbody); grid.append(tb);
  });
  body.append(grid);
  // shares over time
  body.append(econH('h3', {class: 's5-h3', text: 'Who rose and who fell'}));
  body.append(econH('div', {class: 'controls ledger-toolbar'}, econH('label', {class: 'tb-label', style: 'margin:0', text: 'Share of the world’s'}),
    s5Select([['gdp', 'estimated GDP'], ['pop', 'people'], ['ipower', 'industrial power'], ['fl', 'factory levels'], ['brig', 'brigades']], ch.metric, v => { ch.metric = v; chDraw(); }, 'Figure')));
  const key = ch.metric, val = r => key === 'ipower' ? r.ipower : r[key] || 0;
  const tot = i => key === 'ipower' ? 100 : R[i].rows.reduce((s, r) => s + (r[key] || 0), 0);
  const cand = new Set(); [0, Math.floor(last / 2), last].forEach(i => [...R[i].rows].sort((a, b) => val(b) - val(a)).slice(0, key === 'ipower' ? 4 : 3).forEach(r => cand.add(r.tag)));
  const tags = [...cand].slice(0, 8);
  const series = tags.map(t => ({name: nameOf(t, dates[last]) === t ? nameOf(t, dates[0]) : nameOf(t, dates[last]), colour: colourFor(t),
    pts: dates.map((d, i) => { const r = R[i].byTag.get(t); return r ? {x: s5Yr(d), y: tot(i) > 0 ? val(r) / tot(i) * 100 : 0, d} : null; }).filter(Boolean)}));
  body.append(s5Lines(series.filter(s => s.pts.length > 1), {min: 0, fmt: v => v.toFixed(0) + '%', label: 'Share of the world over the campaign'}));
}
function chTimeline(body, B) {
  const chips = econH('div', {class: 'controls ledger-toolbar'});
  CH_CATS.forEach(([k, l]) => { const b = econH('button', {type: 'button', class: 'geo-key', 'aria-pressed': ch.cats.has(k), text: l}); b.onclick = () => { if (ch.cats.has(k)) ch.cats.delete(k); else ch.cats.add(k); chDraw(); }; chips.append(b); });
  const cb = econH('label', {class: 'ch-check'}, econH('input', {type: 'checkbox'}), ' major events only');
  cb.firstChild.checked = ch.major; cb.firstChild.onchange = () => { ch.major = cb.firstChild.checked; chDraw(); };
  chips.append(cb, s5Find(v => { ch.find = v; drawList(); }, 'search the events', ch.find));
  body.append(chips);
  const host = econH('div', {class: 'ch-list'}); body.append(host);
  function drawList() {
    host.replaceChildren();
    const f = ch.find, list = B.ev.filter(e => ch.cats.has(e.cat) && (!ch.major || e.score >= B.majorCut || e.player) && (!f || e.text.toLowerCase().includes(f)));
    let yr = null;
    list.forEach(e => { const y = s5Year(e.d); host.append(chEvBtn(e, B, y === yr)); yr = y; });
    if (!list.length) host.append(s5Note('No events match.'));
    host.prepend(s5Note(list.length + ' of ' + B.ev.length + ' events.'));
  }
  drawList();
}

/* ---------------- the written history ---------------- */
const chPct = (a, b) => a > 0 ? (b / a - 1) * 100 : null;
function chEras(B) {
  const y0 = Math.floor(s5Yr(B.dates[0])), y1 = Math.floor(s5Yr(B.dates[B.last])), span = y1 - y0;
  const step = span >= 24 ? 10 : span >= 10 ? 5 : span + 1, out = [];
  let start = step === 10 ? y0 : y0;
  for (let s = step === 10 ? Math.floor(y0 / 10) * 10 : y0; s <= y1; s += step) {
    const a = Math.max(s, y0), b = Math.min(s + step - 1, y1);
    const ia = B.dates.findIndex(d => s5Yr(d) >= a), ibAll = B.dates.map((d, i) => s5Yr(d) < b + 1 ? i : -1).filter(i => i >= 0), ib = ibAll.length ? ibAll[ibAll.length - 1] : -1;
    if (ia >= 0 && ib >= ia) out.push({a, b, ia, ib, label: a === b ? String(a) : (step === 10 && a % 10 === 0 && b - a >= 9 ? 'The ' + a + 's' : a + '–' + b)});
  }
  return out;
}
function chArticle(B) {
  const {dates, N, last, R, ev, gp, warsIn: wars} = B, d0 = dates[0], d1 = dates[last], y0 = s5Year(d0), y1 = s5Year(d1);
  const top = (k, i, n) => B.top[k][i].slice(0, n), nm = (t, i, cap) => t ? chN(t, dates[i], cap) : 'no one';
  const lst = (tags, i) => chNames(tags, dates[i]);
  const blocks = [], P = t => blocks.push({t: 'p', text: t}), H2 = t => blocks.push({t: 'h2', text: t}), H3 = t => blocks.push({t: 'h3', text: t});
  const UL = items => items.length && blocks.push({t: 'ul', items}), TB = (cols, rows) => rows.length && blocks.push({t: 'table', cols, rows});
  const pl = B.players.size ? [...B.players][0] : null;
  const w0 = R[0].world, w1 = R[last].world;
  const nWars = wars.length, lossAll = wars.reduce((s, x) => s + x.loss, 0);
  const born = ev.filter(e => e.kind === 'born'), gone = ev.filter(e => e.kind === 'gone' || e.kind === 'merge');
  /* infobox */
  const info = [
    ['Period', chWhen(d0) + ' – ' + chWhen(d1)], ['Snapshots', String(N)],
    ['Nations holding land', R[0].rows.length + ' → ' + R[last].rows.length],
    ['Great Powers at the end', lst(gp[last], last)],
    ['Largest economy', nm(top('gdp', 0, 1)[0], 0, 1) + ' → ' + nm(top('gdp', last, 1)[0], last, 1)],
    ['Most populous', nm(top('pop', 0, 1)[0], 0, 1) + ' → ' + nm(top('pop', last, 1)[0], last, 1)],
    ['Leading industrial power', nm(top('ipower', 0, 1)[0], 0, 1) + ' → ' + nm(top('ipower', last, 1)[0], last, 1)],
    ['World population', s5Big(w0.pop) + ' → ' + s5Big(w1.pop)], ['Wars', nWars + ' (' + s5Big(lossAll) + ' recorded losses)']];
  if (pl) info.push(['Player nation', nameOf(pl, R[last].byTag.has(pl) ? d1 : d0)]);
  /* lead */
  P(`This is a history of an alternate world, written by the save analyser from ${N} saved games between ${chWhen(d0)} and ${chWhen(d1)}. Every date, ranking and figure comes from the saves; nothing in it is typed by hand, so it records what the campaign shows and only what it shows.`);
  const g0 = gp[0], g1 = gp[last];
  P(`In ${y0} the Great Powers were ${lst(g0, 0)}, led by ${nm(g0[0], 0)}. ${chCap(chHolders(B, 0, CH_HOLD))}.`);
  P(`By ${y1} they were ${lst(g1, last)}, led by ${nm(g1[0], last)}. ${chCap(chHolders(B, last, CH_HOLD))}.`);
  P(`In between the world changed shape: ${nWars} wars were fought, ${born.length} states of note came into being, ${gone.length} disappeared or were absorbed, and the world’s population went from ${s5Big(w0.pop)} to ${s5Big(w1.pop)}.`);
  /* eras */
  const eras = chEras(B);
  H2('Chronology');
  eras.forEach(E => {
    H3(E.label);
    const inEra = ev.filter(e => e.i >= E.ia && e.i <= E.ib), gpA = gp[E.ia], gpB = gp[E.ib];
    const namesA = new Set(gpA.map(t => nameOf(t, dates[E.ia]))), namesB = new Set(gpB.map(t => nameOf(t, dates[E.ib])));
    const same = gpA.length === gpB.length && gpB.every(t => namesA.has(nameOf(t, dates[E.ib])));
    const lines = [];
    if (E.ia === 0) lines.push(`The record opens with ${lst(gpA, E.ia)} as the Great Powers.`);
    else if (same) lines.push(`The Great Powers were unchanged.`);
    const e0 = top('gdp', E.ib, 1)[0], p0 = top('gdp', E.ia, 1)[0];
    if (e0 && p0 && chN(e0, dates[E.ib]) !== chN(p0, dates[E.ia])) lines.push(`The largest economy passed from ${nm(p0, E.ia)} to ${nm(e0, E.ib)}.`);
    if (lines.length) P(lines.join(' '));
    const pickEv = inEra.filter(e => e.kind !== 'warend' && e.score >= 50).sort((a, b) => b.score - a.score).slice(0, 9).sort((a, b) => a.i - b.i || b.score - a.score);
    if (pickEv.length) {
      let lastYear = null, para = [];
      const flush = () => { if (para.length) { P(para.join(' ')); para = []; } };
      pickEv.forEach((e, k) => {
        const y = s5Year(e.d), pre = y !== lastYear ? `In ${chWhen(e.d)},` : (k % 2 ? `In ${chMonth(e.d)},` : `That ${['winter', 'winter', 'spring', 'spring', 'spring', 'summer', 'summer', 'summer', 'autumn', 'autumn', 'autumn', 'winter'][(+e.d.split('.')[1] || 1) - 1]},`);
        para.push(`${pre} ${chLow(e.past)}.`); lastYear = y;
        if (para.length === 3) { flush(); lastYear = null; }
      });
      flush();
    }
    const wIn = wars.filter(x => x.i >= E.ia && x.i <= E.ib && x.loss > 0).sort((a, b) => b.loss - a.loss);
    const nW = wars.filter(x => !x.pre && x.i >= E.ia && x.i <= E.ib).length;
    if (nW) P(`${nW === 1 ? 'One war' : s5Int(nW) + ' wars'} broke out in these years` + (wIn.length ? `; the bloodiest was ${chLow(wIn[0].w.name)}, which cost ${s5Int(wIn[0].loss)} recorded casualties.` : '.'));
  });
  /* great powers */
  H2('The Great Powers');
  const gpEv = ev.filter(e => e.cat === 'gp');
  P(`The ranking of Great Powers began as ${lst(gp[0], 0)} and ended as ${lst(gp[last], last)}.` + (gpEv.length ? ` It changed ${gpEv.length} times in between:` : ' It did not change.'));
  UL(gpEv.map(e => `${chWhen(e.d)}: ${e.past}`));
  const tenure = new Map(); gp.forEach(g => g.forEach(t => tenure.set(t, (tenure.get(t) || 0) + 1)));
  const always = [...tenure.entries()].filter(x => x[1] === N).map(x => x[0]);
  if (always.length) P(`${chCap(chNames(always, d1))} ${always.length > 1 ? 'were' : 'was'} among the Great Powers in every save.`);
  /* wars */
  H2('Wars');
  const allWars = wars.map(x => x.w), battles = allWars.reduce((s, w) => s + (typeof w.battles === 'number' ? w.battles : (w.battles || []).length), 0);
  P(`The saves record ${allWars.length} wars and ${s5Int(battles)} battles, with ${s5Big(lossAll)} casualties on the recorded battlefields (the game’s own figures, not scaled).`);
  const big = wars.filter(x => x.loss > 0).sort((a, b) => b.loss - a.loss).slice(0, 10);
  TB(['War', 'Years', 'Sides', 'Recorded casualties', 'Result'], big.map(x => {
    const w = x.w, la = x.la || chLeaders(w.attacker_parties, x.A), ld = x.ld || chLeaders(w.defender_parties, x.D);
    const winner = x.res.side === 'attackers' ? la : x.res.side === 'defenders' ? ld : null;
    return [w.name, s5Year(w.start) + (w.end ? (s5Year(w.end) !== s5Year(w.start) ? '–' + s5Year(w.end) : '') : '–'), chCap(`${chNames(la, w.start)}${x.A.length > la.length ? ' +' + (x.A.length - la.length) : ''} v ${chNames(ld, w.start)}${x.D.length > ld.length ? ' +' + (x.D.length - ld.length) : ''}`),
      s5Int(x.loss), winner ? chCap(chNames(winner, w.end || d1)) + ' took its war goals' : w.end ? 'Outcome not recorded' : 'Still under way'];
  }));
  const most = new Map(); allWars.forEach(w => (w.attackers || []).concat(w.defenders || []).forEach(t => most.set(t, (most.get(t) || 0) + 1)));
  const busiest = [...most.entries()].sort((a, b) => b[1] - a[1]).slice(0, 3);
  if (busiest.length) P(`${chCap(chNames(busiest.map(x => x[0]), last))} fought in the most wars (${busiest.map(x => x[1]).join(', ')} respectively).`);
  /* economy */
  H2('Economy and industry');
  const gpp0 = w0.gdp / w0.pop, gpp1 = w1.gdp / w1.pop;
  P(`On the report’s dollar estimate, world output grew from ${econMoney(w0.gdp)} to ${econMoney(w1.gdp)} (${s5Signed(chPct(w0.gdp, w1.gdp), 0)}%), from ${econMoneyPc(gpp0)} to ${econMoneyPc(gpp1)} a head. Factory levels in the world went from ${s5Int(w0.fl)} to ${s5Int(w1.fl)}.`);
  const ip = top('ipower', last, 3);
  if (ip.length) P(`At the end, ${lst(ip, last)} held ${s5Join(ip.map(t => R[last].byTag.get(t).ipower.toFixed(0) + '%'))} of the world’s industrial power, measured as the average of their shares of its factory levels, factory output, industrial workers and railroads. ` + chHeld(B, 'ipower', 'the largest share'));
  const rev = s5Revolution(d1, 0);
  if (rev && rev.list.length) {
    const fl = [...rev.list].sort((a, b) => b.dFl - a.dFl).slice(0, 4), ix = rev.list.slice(0, 4);
    P(`Across the whole campaign the nations that added the most factory levels were ${lst(fl.map(x => x.tag), last)} (${fl.map(x => '+' + s5Int(x.dFl)).join(', ')}). By the industrialisation index, which also weighs the industrial workforce, literacy and railroads, ${lst(ix.map(x => x.tag), last)} industrialised hardest.`);
  }
  TB(['', 'Largest economies in ' + y0, 'Largest economies in ' + y1], [0, 1, 2, 3, 4].map(r => [String(r + 1),
    B.top.gdp[0][r] ? nm(B.top.gdp[0][r], 0, 1) + ' (' + econMoney(R[0].byTag.get(B.top.gdp[0][r]).gdp) + ')' : '—', B.top.gdp[last][r] ? nm(B.top.gdp[last][r], last, 1) + ' (' + econMoney(R[last].byTag.get(B.top.gdp[last][r]).gdp) + ')' : '—']));
  /* people */
  H2('People');
  const grow = R[last].rows.filter(r => { const b = R[0].byTag.get(r.tag); return b && b.pop >= 2e6 && Math.abs(r.provinces - b.provinces) <= b.provinces * .25; })
    .map(r => ({t: r.tag, g: chPct(R[0].byTag.get(r.tag).pop, r.pop)})).sort((a, b) => b.g - a.g);
  P(`The world’s population rose from ${s5Big(w0.pop)} to ${s5Big(w1.pop)} (${s5Signed(chPct(w0.pop, w1.pop), 0)}%). ${chHeld(B, 'pop', 'the largest population')}`
    + (grow.length > 2 ? ` Among nations of two million or more whose borders hardly moved, ${lst(grow.slice(0, 3).map(x => x.t), last)} grew fastest (${grow.slice(0, 3).map(x => s5Signed(x.g, 0) + '%').join(', ')}) and ${lst(grow.slice(-2).map(x => x.t), last)} slowest (${grow.slice(-2).map(x => s5Signed(x.g, 0) + '%').join(', ')}).` : ''));
  const hard = ev.filter(e => e.kind === 'famine' || e.kind === 'loss');
  if (hard.length) { P('Hunger and sudden losses of population stand out:'); UL(hard.sort((a, b) => b.score - a.score).slice(0, 10).sort((a, b) => a.i - b.i).map(e => `${chWhen(e.d)}: ${e.past}`)); }
  /* nations and politics */
  H2('Nations and politics');
  if (born.length) { P('New states of note:'); UL([...born].sort((a, b) => b.score - a.score).slice(0, 12).sort((a, b) => a.i - b.i).map(e => `${chWhen(e.d)}: ${e.past}`)); }
  if (gone.length) { P('States that were absorbed or broken up:'); UL(gone.sort((a, b) => b.score - a.score).slice(0, 12).sort((a, b) => a.i - b.i).map(e => `${chWhen(e.d)}: ${e.past}`)); }
  const gov = ev.filter(e => e.kind === 'gov').sort((a, b) => b.score - a.score).slice(0, 10).sort((a, b) => a.i - b.i);
  if (gov.length) { P('Changes of government in the larger states:'); UL(gov.map(e => `${chWhen(e.d)}: ${e.past}`)); }
  /* military and technology */
  H2('Armed forces and technology');
  P(`${chHeld(B, 'army', 'the largest army')} ${chHeld(B, 'navy', 'the largest navy')}`);
  const tl = chHeld(B, 'techs', 'the lead in technology');
  if (tl) P(`${tl} At the end the leader had ${R[last].byTag.get(top('techs', last, 1)[0]).techs} techs.`);
  /* the player */
  if (pl) {
    H2('The player’s nation');
    const a = R[0].byTag.get(pl), b = R[last].byTag.get(pl);
    if (a && b) {
      const rk = (key, i) => { const row = R[i].byTag.get(pl); if (!row) return null; const all = R[i].rows.filter(r => r.pop >= S5_MIN_POP); return [all.filter(r => (r[key] || 0) > (row[key] || 0)).length + 1, all.length]; };
      const mv = (key, what) => { const x = rk(key, 0), y = rk(key, last); return x && y ? `${what} went from ${s5Ord(x[0])} of ${x[1]} nations to ${s5Ord(y[0])} of ${y[1]}` : ''; };
      P(`${nm(pl, last, 1)} began the record with ${s5Big(a.pop)} people and ended with ${s5Big(b.pop)}. ${chCap(mv('gdp', 'its rank by estimated GDP') || 'its GDP rank is not available')}; ${mv('ipower', 'its rank by industrial power') || 'its industrial rank is not available'}. It ${gp[last].includes(pl) ? 'finished as a Great Power' : 'did not finish as a Great Power'}.`);
    } else if (a && !b) P(`${nm(pl, 0, 1)} was on the map in ${y0} but had gone by ${y1}.`);
    else if (!a && b) P(`${nm(pl, last, 1)} came into being during the campaign and had ${s5Big(b.pop)} people by ${y1}.`);
    const mine = ev.filter(e => e.player && e.kind !== 'warend').sort((a, b) => b.score - a.score).slice(0, 10).sort((a, b) => a.i - b.i);
    if (mine.length) { P('Events that involved it:'); UL(mine.map(e => `${chWhen(e.d)}: ${e.past}`)); }
  }
  H2(`The world in ${y1}`);
  UL(gp[last].map((t, k) => `${s5Ord(k + 1)} Great Power: ${nm(t, last, 1)} (${s5Big(R[last].byTag.get(t).pop)} people, ${econMoney(R[last].byTag.get(t).gdp)} estimated GDP)`));
  return {title: 'History of the world, ' + y0 + '–' + y1, info, blocks};
}
function chRenderArticle(art) {
  const wrap = econH('article', {class: 'ch-article'}), side = econH('table', {class: 'ch-info'}), main = econH('div', {class: 'ch-main'});
  side.append(econH('caption', {text: art.title}), ...art.info.map(([k, v]) => econH('tr', null, econH('th', {text: k}), econH('td', {text: v}))));
  main.append(econH('h2', {class: 'ch-title', text: art.title}), econH('p', {class: 'ch-sub', text: 'From the saved games of this campaign'}));
  art.blocks.forEach(b => {
    if (b.t === 'p') main.append(econH('p', {text: b.text}));
    else if (b.t === 'h2') main.append(econH('h3', {class: 'ch-h2', text: b.text}));
    else if (b.t === 'h3') main.append(econH('h4', {class: 'ch-h3', text: b.text}));
    else if (b.t === 'ul') main.append(econH('ul', null, ...b.items.map(x => econH('li', {text: x}))));
    else if (b.t === 'table') { const t = econH('table', {class: 'ch-table ch-wide'}); t.append(econH('thead', null, econH('tr', null, ...b.cols.map(c => econH('th', {text: c})))), econH('tbody', null, ...b.rows.map(r => econH('tr', null, ...r.map(c => econH('td', {text: c})))))); main.append(t); }
  });
  wrap.append(side, main);
  return wrap;
}
function chMarkdown(art) {
  const out = ['# ' + art.title, ''];
  out.push('| | |', '|---|---|', ...art.info.map(([k, v]) => `| **${k}** | ${v} |`), '');
  art.blocks.forEach(b => {
    if (b.t === 'p') out.push(b.text, '');
    else if (b.t === 'h2') out.push('## ' + b.text, '');
    else if (b.t === 'h3') out.push('### ' + b.text, '');
    else if (b.t === 'ul') out.push(...b.items.map(x => '- ' + x), '');
    else if (b.t === 'table') out.push('| ' + b.cols.join(' | ') + ' |', '|' + b.cols.map(() => '---').join('|') + '|', ...b.rows.map(r => '| ' + r.join(' | ') + ' |'), '');
  });
  return out.join('\n');
}
function chHistory(body, B) {
  const art = chArticle(B), md = chMarkdown(art);
  const copy = econH('button', {type: 'button', text: 'Copy as text'}), dl = econH('button', {type: 'button', text: 'Download (.md)'}), pr = econH('button', {type: 'button', text: 'Print'});
  copy.onclick = async () => { try { await navigator.clipboard.writeText(md); copy.textContent = 'Copied'; } catch (e) { const t = econH('textarea'); t.value = md; document.body.append(t); t.select(); try { document.execCommand('copy'); copy.textContent = 'Copied'; } catch (e2) { copy.textContent = 'Could not copy'; } t.remove(); } setTimeout(() => { copy.textContent = 'Copy as text'; }, 1800); };
  dl.onclick = () => { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([md], {type: 'text/markdown'})); a.download = 'history-of-the-world.md'; document.body.append(a); a.click(); setTimeout(() => { URL.revokeObjectURL(a.href); a.remove(); }, 500); };
  pr.onclick = () => window.print();
  body.append(econH('div', {class: 'controls ledger-toolbar'}, copy, dl, pr));
  body.append(chRenderArticle(art));
}

/* =====================================================================================================================
   Electorate (scanner step 55): DATA.politics holds, per save and nation, the voting laws, the upper house the
   last election gave, and the nation's people counted by pop type and culture class (0 the primary culture, 1 an
   accepted culture, 2 any other). Who may vote follows from the laws and is an ESTIMATE: a save does not list its
   voters, so they are counted from the franchise (which strata vote, and with what weight) and the citizens' rights
   (which cultures count). Used by the Countries tab (ctElectorate) and the exported plate (elPanel).
   ===================================================================================================================== */
const EL_IDEO = {
  reactionary: ['Reactionary', [92, 134, 150]], conservative: ['Conservative', [62, 111, 217]], liberal: ['Liberal', [227, 195, 43]],
  radical: ['Radical', [232, 132, 42]], socialist: ['Socialist', [217, 69, 59]], communist: ['Communist', [140, 29, 47]],
  fascist: ['Fascist', [104, 72, 52]]};
const EL_IDEO_ORDER = ['reactionary', 'conservative', 'liberal', 'radical', 'socialist', 'communist', 'fascist'];
// law word -> [name, what it means]
const EL_FRANCHISE = {
  none_voting: ['No voting', 'Nobody votes.'],
  landed_voting: ['Landed voting', 'Only the rich vote.'],
  wealth_voting: ['Wealth voting', 'The rich and the middle class vote, equally.'],
  wealth_weighted_voting: ['Weighted wealth voting', 'The rich and the middle class vote; a rich vote counts twice.'],
  universal_weighted_voting: ['Weighted universal voting', 'Everyone votes; a rich vote counts 3, a middle-class vote 2, a poor vote 1.'],
  universal_voting: ['Universal voting', 'Everyone votes, equally.']};
const EL_WEIGHT = {
  none_voting: {}, landed_voting: {rich: 1}, wealth_voting: {rich: 1, middle: 1}, wealth_weighted_voting: {rich: 2, middle: 1},
  universal_weighted_voting: {rich: 3, middle: 2, poor: 1}, universal_voting: {rich: 1, middle: 1, poor: 1}};
const EL_RIGHTS = {
  primary_culture_only: ['Primary culture only', [0]],
  culture_voting_only: ['Primary and accepted cultures', [0, 1]],
  all_voting_pops: ['All cultures', [0, 1, 2]]};
const EL_COMPOSITION = {appointed: 'Appointed', population_equal_weight: 'Seats by population', state_equal_weight: 'Seats equal for every state', party_appointed: 'Appointed by the ruling party'};
const EL_SYSTEM = {first_past_the_post: 'First past the post', proportional_representation: 'Proportional representation', jefferson_method: 'Jefferson method'};
const EL_BALLOTS = {secret_ballots: 'Secret ballots', non_secret_ballots: 'Open ballots', harassment: 'Opposition harassed', underground_parties: 'Parties banned', gerrymandering: 'Gerrymandered districts'};
const EL_STRATA = [['rich', 'Rich'], ['middle', 'Middle class'], ['poor', 'Poor']];
const elWord = (table, w) => w == null ? null : (table[w] ? (Array.isArray(table[w]) ? table[w][0] : table[w]) : String(w).replace(/_/g, ' '));
const elCss = c => 'rgb(' + c.join(',') + ')';
const elIdeoName = k => (EL_IDEO[k] || [k.charAt(0).toUpperCase() + k.slice(1)])[0];
const elIdeoColour = k => (EL_IDEO[k] || [0, [140, 140, 130]])[1];
function elDate(s) {
  const d = String(s || '').split('.').map(Number);
  if (!d[0] || d[0] < 1) return null;
  return `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
}
const elX = () => (typeof DATA !== 'undefined' && DATA.politics && DATA.politics.rows) || null;

/* the rows of one save, decoded once: Map tag -> {tag, election, franchise, citizens, composition, system, ballots, upper, pops} */
const elMemo = {};
function elRows(date) {
  if (elMemo[date]) return elMemo[date];
  const P = DATA.politics, raw = P && P.rows && P.rows[date];
  if (!raw) return null;
  const W = P.words, strata = P.strata || [], out = new Map();
  for (const r of raw) {
    const upper = [];
    for (let i = 0; i + 1 < r[9].length; i += 2) upper.push([P.ideologies[r[9][i]], r[9][i + 1] / 10000]);
    const pops = [];
    for (let i = 0; i + 2 < r[10].length; i += 3) pops.push({kind: P.kinds[r[10][i]], stratum: strata[r[10][i]] || 'poor', cls: r[10][i + 1], size: r[10][i + 2] * POP_SCALE});
    out.set(r[0], {tag: r[0], ruling: r[1], election: W[r[2]], franchise: W[r[3]], citizens: W[r[4]], composition: W[r[5]], system: W[r[6]], ballots: W[r[7]], active: r[8], upper, pops});
  }
  return (elMemo[date] = out);
}
function elFor(tag, date) { const m = elX() && elRows(date); return m ? m.get(tag) || null : null; }

/* A pop is four people (POP_SCALE): a man, a woman and two children, and the children never vote, so half of every pop is
   of voting age. Everything the electorate counts (who may vote, the classes, the cultures) is counted in adults. */
const EL_ADULTS = .5;

/* Who may vote under the laws this save has, from the nation's people. `size` is in people, as the page's own population
   figures are (the scanner's pop sizes times POP_SCALE); the counts that come back are adults, except `total`, which is
   everyone. Returns null when the laws are not known. */
function elVoters(e) {
  const weight = EL_WEIGHT[e.franchise], rights = (EL_RIGHTS[e.citizens] || [null, [0, 1, 2]])[1];
  if (!weight) return null;
  const mk = () => ({pop: 0, may: 0, w: 0});
  const strata = {rich: mk(), middle: mk(), poor: mk()}, cls = [mk(), mk(), mk()];
  let slaves = 0, total = 0, adults = 0, may = 0, votes = 0;
  for (const p of e.pops) {
    const n = p.size * EL_ADULTS;
    total += p.size; adults += n;
    if (p.kind === 'slaves') { slaves += n; continue; }
    const s = strata[p.stratum] || strata.poor, c = cls[p.cls] || cls[2];
    s.pop += n; c.pop += n;
    const w = weight[strata[p.stratum] ? p.stratum : 'poor'];
    if (w && rights.includes(p.cls)) { s.may += n; c.may += n; s.w += n * w; c.w += n * w; may += n; votes += n * w; }
  }
  return {strata, cls, slaves, total, adults, may, votes, weight, rights};
}

/* The words both views use. */
function elWords(e, v) {
  const f = EL_FRANCHISE[e.franchise];
  return {
    franchise: elWord(EL_FRANCHISE, e.franchise), rule: f ? f[1] : '', citizens: elWord(EL_RIGHTS, e.citizens),
    system: elWord(EL_SYSTEM, e.system), composition: elWord(EL_COMPOSITION, e.composition), ballots: elWord(EL_BALLOTS, e.ballots),
    election: e.franchise === 'none_voting' ? null : /^(1830|1836)\.1\.1$/.test(e.election || '') ? 'none since the game began' : elDate(e.election), voters: v ? v.may : null,
    share: v && v.adults > 0 ? v.may / v.adults * 100 : null, shareAll: v && v.total > 0 ? v.may / v.total * 100 : null};
}
const elBig = n => n >= 1e6 ? (n / 1e6).toFixed(n >= 1e7 ? 1 : 2) + ' million' : n >= 1e3 ? Math.round(n / 1e3).toLocaleString('en-US') + ' thousand' : String(Math.round(n));
const elSorted = e => e.upper.filter(([, s]) => s > 0).sort((a, b) => EL_IDEO_ORDER.indexOf(a[0]) - EL_IDEO_ORDER.indexOf(b[0]) || b[1] - a[1]);

/* The people's own ideology, for the comparison: the shares of every ideology among all the nation's people (voters or not),
   from the map's per-province figures, or null. */
function elPeople(tag, date) {
  try {
    if (!(MAP && MAP.ideologyCount > 0 && (MAP.provinceIdeology || {})[date])) return null;
    mapDecoded();
    const flat = MAP.provinceIdeology[date], n = MAP.ideologyCount, own = mapOwners[date].own, index = MAP.tags.indexOf(tag), pd = mapProvinceData(date);
    if (index < 0) return null;
    const sum = new Map(); let tot = 0;
    for (let i = 0; i + n < flat.length; i += n + 1) {
      if (own.get(flat[i]) !== index) continue;
      const j = pd && pd.at.get(flat[i]), w = j === undefined || j === null ? 0 : pd.size[j];
      for (let k = 0; k < n; k++) { const v = flat[i + 1 + k] / 1000 * w; if (v > 0) { const nm = (MAP_IDEOLOGY[k + 1] || ['Unknown'])[0].toLowerCase(); sum.set(nm, (sum.get(nm) || 0) + v); tot += v; } }
    }
    if (!(tot > 0)) return null;
    return [...sum.entries()].map(([k, v]) => [k, v / tot]);
  } catch (err) { return null; }
}

/* ---------------------------------------- the Countries tab ---------------------------------------- */
function elBar(parts, label) {
  const bar = econH('div', {class: 'el-bar', role: 'img', 'aria-label': label});
  for (const [k, s] of parts) {
    const seg = econH('i', {title: elIdeoName(k) + ' ' + (s * 100).toFixed(1) + '%'});
    seg.style.cssText = `width:${(s * 100).toFixed(3)}%;background:${elCss(elIdeoColour(k))}`;
    bar.append(seg);
  }
  return bar;
}
function ctElectorate(tag, date) {
  const e = elFor(tag, date);
  if (!e) {
    return ctBox('Electorate and upper house', econH('p', {class: 'note', text: elX()
      ? 'This save holds no voting data for this nation.'
      : 'Voting laws and the upper house are not in this report: scan the saves again with the newest scanner to add them.'}));
  }
  const v = elVoters(e), w = elWords(e, v), up = elSorted(e), people = elPeople(tag, date);
  const kids = [];
  kids.push(ctDl([['Voting franchise', w.franchise], ['Who counts as a citizen', w.citizens], ['Voting system', w.system], ['Upper house seats', w.composition],
    ['Ballots', w.ballots], ['Last election', w.election || 'None held']]));
  kids.push(econH('h3', {class: 'mk-h', text: 'Upper house'}));
  if (up.length) {
    kids.push(elBar(up, 'Upper house by ideology'));
    for (const [k, s] of up) kids.push(ctBarRow(elIdeoName(k), s, 1, elCss(elIdeoColour(k)), (s * 100).toFixed(1) + '%'));
    if (people && people.length) {
      const pp = people.filter(([, s]) => s > 0).sort((a, b) => EL_IDEO_ORDER.indexOf(a[0]) - EL_IDEO_ORDER.indexOf(b[0]));
      kids.push(econH('h3', {class: 'mk-h', text: 'All the people, voters or not'}), elBar(pp, 'All the people by ideology'));
      kids.push(econH('p', {class: 'note', text: 'The same colours: the upper house is what voters chose, the bar above is what everyone believes.'}));
    }
  } else kids.push(econH('p', {class: 'note', text: 'No upper house is recorded for this nation.'}));
  kids.push(econH('h3', {class: 'mk-h', text: 'Who can vote · estimate'}));
  if (!v) kids.push(econH('p', {class: 'note', text: 'The voting law of this save is not one this report knows.'}));
  else {
    kids.push(econH('p', {class: 'note el-rule', text: w.rule}));
    if (v.may > 0) kids.push(econH('p', {class: 'el-big'}, econH('b', {text: '≈ ' + elBig(v.may)}), ` may vote: ${w.share.toFixed(1)}% of the adults, ${w.shareAll.toFixed(1)}% of all ${elBig(v.total)} people.`));
    const rows = EL_STRATA.map(([k, name]) => {
      const s = v.strata[k], wt = v.weight[k];
      return [name, s.pop, wt ? (s.may >= s.pop - .5 ? 'all' : s.may > 0 ? elBig(s.may) : 'none (cultures)') : 'no', wt ? '×' + wt : '—'];
    });
    const tbl = econH('table', {class: 'strength-ledger econ-ledger el-table'});
    tbl.append(econH('thead', null, econH('tr', null, ...['Class', 'Adults', 'May vote', 'Votes each'].map(h => econH('th', {text: h})))));
    const body = econH('tbody');
    rows.forEach(r => body.append(econH('tr', null, econH('td', {text: r[0]}), econH('td', {text: elBig(r[1])}), econH('td', {text: r[2]}), econH('td', {text: r[3]}))));
    if (v.slaves > 0) body.append(econH('tr', null, econH('td', {text: 'Slaves'}), econH('td', {text: elBig(v.slaves)}), econH('td', {text: 'never'}), econH('td', {text: '—'})));
    tbl.append(body);
    kids.push(econH('div', {class: 'tablewrap econ-wrap'}, tbl));
    if (v.votes > 0 && Object.keys(v.weight).length > 1) {
      const sh = EL_STRATA.filter(([k]) => v.strata[k].w > 0).map(([k, name]) => `${name.replace(' class', '').toLowerCase()} ${(v.strata[k].w / v.votes * 100).toFixed(0)}%`);
      kids.push(econH('p', {class: 'note', text: 'Share of all the votes cast: ' + sh.join(' · ') + '.'}));
    }
    if (v.rights.length < 3) {
      const gone = [['primary culture', 0], ['accepted cultures', 1], ['other cultures', 2]].filter(([, i]) => !v.rights.includes(i) && v.cls[i].pop > 0);
      if (gone.length) kids.push(econH('p', {class: 'note', text: `Citizens’ rights admit ${w.citizens.toLowerCase()} only: ${elBig(gone.reduce((a, [, i]) => a + v.cls[i].pop, 0))} adults of ${gone.map(g => g[0]).join(' and ')} cannot vote whatever their class.`}));
    }
    kids.push(econH('p', {class: 'note', text: 'Adults only: a pop is four people, a man, a woman and two children, and the children never vote, so every count here is half of the pop’s people. An estimate: a save does not list its voters, so they are counted from the law and the people’s class and culture.'}));
  }
  return ctBox('Electorate and upper house', ...kids);
}

/* ---------------------------------------- the exported plate ---------------------------------------- */
/* What the plate's band says, or null when this save has nothing for the nation. */
function elPlateData(tag, date) {
  const e = elFor(tag, date);
  if (!e) return null;
  const v = elVoters(e), up = elSorted(e);
  if (!up.length && !v) return null;
  return {e, v, w: elWords(e, v), up};
}
const EL_PANEL_H = 112;
function elPanel(g, o) {
  const {x, y, w, k, data} = o;
  if (!g) return EL_PANEL_H;
  const {e, v, w: t, up} = data;
  g.save(); g.textBaseline = 'middle'; g.textAlign = 'left';
  const split = x + w * .575;
  const head = (txt, px, py) => { g.font = atlFace('700 {}px ' + ATL_SERIF, 11.5 * k); g.fillStyle = ATL_INK; let cx = px; for (const ch of txt) { g.fillText(ch, cx, py); cx += g.measureText(ch).width + 1.6 * k; } };
  const small = (txt, px, py, size, style, maxW) => {
    g.font = atlFace((style || '500') + ' {}px ' + ATL_SERIF, size * k); g.fillStyle = ATL_INK;
    if (maxW) { let s = txt; while (s.length > 4 && g.measureText(s).width > maxW) s = s.slice(0, -2); if (s !== txt) s = s.replace(/\s*$/, '') + '…'; txt = s; }
    g.fillText(txt, px, py);
  };
  // left: the upper house
  const lw = split - x - 26 * k;
  head('THE UPPER HOUSE', x + 6 * k, y + 12 * k);
  const sub = [t.system, t.election ? 'last election ' + t.election : null, t.composition && t.composition !== 'Seats by population' ? t.composition.toLowerCase() : null].filter(Boolean).join('  ·  ');
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 11 * k); g.fillStyle = atlTone('rgba(52,38,26,.92)', .92); g.fillText(sub, x + 6 * k, y + 29 * k, lw);
  if (up.length) {
    const bx = x + 6 * k, by = y + 40 * k, bh = 17 * k;
    let px = bx;
    for (const [id, s] of up) { const sw = lw * s; g.fillStyle = elCss(elIdeoColour(id)); g.fillRect(px, by, sw, bh); px += sw; }
    px = bx;
    g.strokeStyle = ATL_INK; g.lineWidth = .6 * k;
    for (const [, s] of up) { px += lw * s; if (px < bx + lw - 1) { g.beginPath(); g.moveTo(px, by); g.lineTo(px, by + bh); g.stroke(); } }
    g.lineWidth = .9 * k; g.strokeRect(bx, by, lw, bh);
    // the legend, in rows
    let lx = bx, ly = by + bh + 14 * k;
    g.font = atlFace('500 {}px ' + ATL_SERIF, 10.5 * k);
    for (const [id, s] of up) {
      const txt = `${elIdeoName(id)} ${(s * 100).toFixed(s < .1 ? 1 : 0)}%`, need = 15 * k + g.measureText(txt).width + 14 * k;
      if (lx + need > bx + lw && lx > bx) { lx = bx; ly += 15 * k; }
      g.fillStyle = elCss(elIdeoColour(id)); g.fillRect(lx, ly - 5 * k, 10 * k, 10 * k);
      g.strokeStyle = ATL_INK; g.lineWidth = .6 * k; g.strokeRect(lx, ly - 5 * k, 10 * k, 10 * k);
      g.fillStyle = ATL_INK; g.fillText(txt, lx + 14 * k, ly + .5 * k);
      lx += need;
    }
  } else small('No upper house in this save.', x + 6 * k, y + 48 * k, 11, 'italic 500');
  // the rule between the two halves
  g.strokeStyle = atlTone('rgba(52,38,26,.55)', .55); g.lineWidth = .7 * k; g.beginPath(); g.moveTo(split - 13 * k, y + 4 * k); g.lineTo(split - 13 * k, y + (EL_PANEL_H - 12) * k); g.stroke();
  // right: who may vote
  const rx = split, rw = x + w - split - 6 * k;
  head('WHO MAY VOTE', rx, y + 12 * k);
  small(t.franchise || '—', rx, y + 30 * k, 14, '700', rw);
  let ry = y + 48 * k;
  const wrap = (txt, size, style, lines) => {
    g.font = atlFace((style || '500') + ' {}px ' + ATL_SERIF, size * k); g.fillStyle = ATL_INK;
    const words = String(txt).split(' '); let line = '', n = 0;
    for (const wd of words) {
      const tryLine = line ? line + ' ' + wd : wd;
      if (g.measureText(tryLine).width > rw && line) { g.fillText(line, rx, ry); ry += (size + 3.5) * k; line = wd; if (++n >= lines) return; } else line = tryLine;
    }
    if (line) { g.fillText(line, rx, ry); ry += (size + 3.5) * k; }
  };
  if (t.rule) wrap(t.rule, 11, '500', 2);
  if (v && v.may > 0) {
    ry += 2 * k;
    wrap(`About ${elBig(v.may)} may vote, ${t.share.toFixed(1)}% of the adults.`, 11.5, '700', 2);
    if (t.citizens && v.rights.length < 3) wrap('Citizens: ' + t.citizens.toLowerCase() + '.', 10.5, 'italic 500', 1);
  } else if (v) wrap('No elections are held.', 11.5, '700', 1);
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 9.5 * k); g.fillStyle = atlTone('rgba(70,52,36,.8)', .8);
  g.fillText('adults only, estimated from the law; the save lists none', rx, y + (EL_PANEL_H - 8) * k, rw);
  g.restore();
  return EL_PANEL_H;
}

/* ======================================================================================================
   Atlas plate, part 1: geometry.
   The province map is a raster. An atlas wants lines. Everything here turns the part of the raster a picture shows
   into shared boundary arcs (every boundary between two provinces is one arc, traced once, smoothed once), which the
   drawing then fills, strokes and merges into countries, states and coasts without a gap or an overlap anywhere.
   Pure functions: nothing here touches the page except through the arguments.
   ====================================================================================================== */

/* The labels of a part of the map: the province in each pixel, 0 for water (every sea and lake province is one label),
   and the raw province numbers kept beside them for the names of seas. */
let atlSeaFlag = null;
function atlSeaFlags() {
  if (!atlSeaFlag) {
    const top = Math.max(populationProvinceTop(), 0);
    atlSeaFlag = new Uint8Array(top + 2);
    mapSea.forEach(p => { if (p >= 0 && p <= top) atlSeaFlag[p] = 1; });
  }
  return atlSeaFlag;
}
function atlCrop(frame, margin, st) {
  mapDecoded();
  st = st || 1;
  const x0 = Math.max(0, Math.floor(frame.x0) - margin), y0 = Math.max(0, Math.floor(frame.y0) - margin);
  const x1 = Math.min(MAP.w, Math.ceil(frame.x0 + frame.width) + margin), y1 = Math.min(MAP.h, Math.ceil(frame.y0 + frame.height) + margin);
  const w = Math.max(1, Math.ceil((x1 - x0) / st)), h = Math.max(1, Math.ceil((y1 - y0) / st)), L = new Int32Array(w * h), raw = new Int32Array(w * h), sea = atlSeaFlags();
  for (let y = 0; y < h; y++) {
    const sy = Math.min(MAP.h - 1, y0 + y * st + (st >> 1)) * MAP.w;
    let b = y * w;
    for (let x = 0; x < w; x++, b++) {
      const p = mapProv[sy + Math.min(MAP.w - 1, x0 + x * st + (st >> 1))];
      raw[b] = p;
      L[b] = (p <= 0 || p >= sea.length || sea[p]) ? 0 : p;
    }
  }
  return {x0, y0, w, h, L, raw, st};
}

/* Connected pieces of the pixels `pred` picks, each handed to `cb(queue, length, touchesEdge)`. */
function atlPieces(L, w, h, pred, cb) {
  const n = w * h, seen = new Uint8Array(n), q = new Int32Array(n);
  for (let s = 0; s < n; s++) {
    if (seen[s] || !pred(L[s])) continue;
    let head = 0, tail = 0, edge = false;
    q[tail++] = s; seen[s] = 1;
    while (head < tail) {
      const i = q[head++], x = i % w, y = (i - x) / w;
      if (x === 0 || y === 0 || x === w - 1 || y === h - 1) edge = true;
      if (x > 0 && !seen[i - 1] && pred(L[i - 1])) { seen[i - 1] = 1; q[tail++] = i - 1; }
      if (x < w - 1 && !seen[i + 1] && pred(L[i + 1])) { seen[i + 1] = 1; q[tail++] = i + 1; }
      if (y > 0 && !seen[i - w] && pred(L[i - w])) { seen[i - w] = 1; q[tail++] = i - w; }
      if (y < h - 1 && !seen[i + w] && pred(L[i + w])) { seen[i + w] = 1; q[tail++] = i + w; }
    }
    cb(q, tail, edge);
  }
}
/* The game marks every pond and every one-pixel rock as a province of its own. A pond wholly inside the land and smaller than
   `lake` pixels becomes the land around it (the province most of its shore belongs to); a rock smaller than `rock` pixels
   becomes water. Anything bigger stays: a lake an atlas would draw, an island it would name. */
function atlTidy(c, lake, rock) {
  const {w, h, L} = c;
  atlPieces(L, w, h, v => v === 0, (q, n, edge) => {
    if (edge || n >= lake) return;
    const votes = new Map();
    for (let k = 0; k < n; k++) {
      const i = q[k], x = i % w, y = (i - x) / w;
      for (const j of [x > 0 ? i - 1 : -1, x < w - 1 ? i + 1 : -1, y > 0 ? i - w : -1, y < h - 1 ? i + w : -1]) {
        if (j >= 0 && L[j] > 0) votes.set(L[j], (votes.get(L[j]) || 0) + 1);
      }
    }
    let best = 0, most = 0;
    votes.forEach((v, l) => { if (v > most) { most = v; best = l; } });
    if (best) for (let k = 0; k < n; k++) L[q[k]] = best;
  });
  atlPieces(L, w, h, v => v > 0, (q, n) => { if (n < rock) for (let k = 0; k < n; k++) L[q[k]] = 0; });
}

/* The arcs. A boundary edge lies between two pixels of different label, on the lattice of pixel corners. Walking from every
   corner where other than two edges meet (a junction, or a line meeting the edge of the picture) along its edges until the
   next such corner gives one arc, with the two labels it keeps apart; what is left after that is rings with no junction.
   The picture is padded with label -1, so what the picture cuts off still has an arc along its edge to close a shape with.
   Coordinates come back in map pixels (a pixel (i, j) covers [i, i + 1] x [j, j + 1]). */
function atlArcs(c) {
  const {L, w, h} = c, Wp = w + 2, Hp = h + 2, S = Wp + 1, N = S * (Hp + 1);
  const H = new Uint8Array(N), V = new Uint8Array(N), D = new Uint8Array(N);
  const px = (x, y) => (x < 1 || y < 1 || x > w || y > h) ? -1 : L[(y - 1) * w + (x - 1)];
  for (let y = 0; y <= Hp; y++) {
    for (let x = 0; x <= Wp; x++) {
      const v = y * S + x;
      if (x < Wp && px(x, y - 1) !== px(x, y)) H[v] = 1;
      if (y < Hp && px(x - 1, y) !== px(x, y)) V[v] = 1;
    }
  }
  for (let y = 0; y <= Hp; y++) {
    for (let x = 0; x <= Wp; x++) {
      const v = y * S + x;
      D[v] = H[v] + (x > 0 ? H[v - 1] : 0) + V[v] + (y > 0 ? V[v - S] : 0);
    }
  }
  const edge = (v, d) => d === 0 ? H[v] : d === 1 ? V[v] : d === 2 ? (v % S > 0 ? H[v - 1] : 0) : (v >= S ? V[v - S] : 0);
  const mark = (v, d) => { if (d === 0) H[v] = 2; else if (d === 1) V[v] = 2; else if (d === 2) H[v - 1] = 2; else V[v - S] = 2; };
  const step = (v, d) => d === 0 ? v + 1 : d === 1 ? v + S : d === 2 ? v - 1 : v - S;
  const labelsOf = (v, d) => {
    const x = v % S, y = (v - x) / S;
    if (d === 0) return [px(x, y - 1), px(x, y)];
    if (d === 2) return [px(x - 1, y - 1), px(x - 1, y)];
    if (d === 1) return [px(x - 1, y), px(x, y)];
    return [px(x - 1, y - 1), px(x, y - 1)];
  };
  const arcs = [];
  const trace = (v0, d0) => {
    const ab = labelsOf(v0, d0), ids = [v0];
    let v = v0, d = d0;
    for (;;) {
      mark(v, d); v = step(v, d); ids.push(v);
      if (D[v] !== 2 || v === v0) break;
      const back = (d + 2) & 3;
      let nd = -1;
      for (let k = 0; k < 4; k++) if (k !== back && edge(v, k) === 1) { nd = k; break; }
      if (nd < 0) break;
      d = nd;
    }
    const n = ids.length, pts = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) { const x = ids[i] % S; pts[2 * i] = c.x0 + (x - 1) * c.st; pts[2 * i + 1] = c.y0 + ((ids[i] - x) / S - 1) * c.st; }
    arcs.push({a: ab[0], b: ab[1], v0: ids[0], v1: ids[n - 1], pts, closed: ids[0] === ids[n - 1]});
  };
  for (let v = 0; v < N; v++) {
    if (D[v] === 0 || D[v] === 2) continue;
    for (let d = 0; d < 4; d++) if (edge(v, d) === 1) trace(v, d);
  }
  for (let v = 0; v < N; v++) {
    if (D[v] !== 2) continue;
    for (let d = 0; d < 4; d++) if (edge(v, d) === 1) trace(v, d);
  }
  return arcs;
}

/* Rounds off the staircase of a pixel boundary without shrinking it: alternate a step towards the middle of each point's two
   neighbours with a slightly longer step back (Taubin's smoothing). The ends of an open arc stay where they are, so arcs still
   meet at their junctions; a ring turns freely. */
function atlSmooth(P, closed, pairs) {
  let n = P.length / 2;
  if (closed) n -= 1;
  if (n < (closed ? 3 : 4)) return P;
  let A = new Float32Array(n * 2), B = new Float32Array(n * 2);
  for (let i = 0; i < n * 2; i++) A[i] = P[i];
  const pass = (src, dst, f) => {
    for (let i = 0; i < n; i++) {
      if (!closed && (i === 0 || i === n - 1)) { dst[2 * i] = src[2 * i]; dst[2 * i + 1] = src[2 * i + 1]; continue; }
      const a = closed ? (i + n - 1) % n : i - 1, b = closed ? (i + 1) % n : i + 1;
      dst[2 * i] = src[2 * i] + f * ((src[2 * a] + src[2 * b]) / 2 - src[2 * i]);
      dst[2 * i + 1] = src[2 * i + 1] + f * ((src[2 * a + 1] + src[2 * b + 1]) / 2 - src[2 * i + 1]);
    }
  };
  for (let k = 0; k < pairs; k++) { pass(A, B, .5); pass(B, A, -.53); }
  if (!closed) return A;
  const out = new Float32Array(n * 2 + 2);
  out.set(A); out[n * 2] = A[0]; out[n * 2 + 1] = A[1];
  return out;
}

/* Shapes from arcs. `pick(arc)` says whether an arc belongs to the outline; the arcs picked are joined end to end into rings
   (where more than two meet at a corner the pairing is arbitrary, which the even-odd rule does not mind) and returned as one
   Path2D in map pixels, to be filled with 'evenodd'. */
function atlRings(list) {
  const path = new Path2D(), at = new Map();
  const put = (v, i) => { const a = at.get(v); if (a) a.push(i); else at.set(v, [i]); };
  list.forEach((a, i) => { put(a.v0, i); if (a.v1 !== a.v0) put(a.v1, i); });
  const used = new Uint8Array(list.length);
  for (let i = 0; i < list.length; i++) {
    if (used[i]) continue;
    used[i] = 1;
    const a = list[i], p = a.pts;
    path.moveTo(p[0], p[1]);
    for (let k = 2; k < p.length; k += 2) path.lineTo(p[k], p[k + 1]);
    let end = a.v1;
    const start = a.v0;
    while (end !== start) {
      const cand = at.get(end);
      let j = -1;
      if (cand) for (const k of cand) if (!used[k]) { j = k; break; }
      if (j < 0) break;
      used[j] = 1;
      const b = list[j], q = b.pts, forward = b.v0 === end;
      if (forward) for (let k = 2; k < q.length; k += 2) path.lineTo(q[k], q[k + 1]);
      else for (let k = q.length - 4; k >= 0; k -= 2) path.lineTo(q[k], q[k + 1]);
      end = forward ? b.v1 : b.v0;
    }
    path.closePath();
  }
  return path;
}
/* The same arcs as open lines, for stroking. */
function atlLines(list) {
  const path = new Path2D();
  for (const a of list) {
    const p = a.pts;
    path.moveTo(p[0], p[1]);
    for (let k = 2; k < p.length; k += 2) path.lineTo(p[k], p[k + 1]);
  }
  return path;
}

/* ======================================================================================================
   Atlas plate, part 2: lettering.
   Names on an atlas follow the shape of what they name: spaced capitals bent along the long axis of a state, italics along a
   sea. A shape is a cloud of pixels; its long axis comes from the pixels' covariance, its spine from the middle of the cloud
   cut in slices along that axis, and a name goes where the spine is long and thick enough for it, where nothing else is.
   ====================================================================================================== */
let ATL_SERIF = "'Playfair Display','Cormorant Garamond',Georgia,'Times New Roman',serif";
let ATL_ITALIC = "Georgia,'Palatino Linotype','Times New Roman','Playfair Display',serif";
let ATL_INK = '#2c2219';
const atlWidths = new Map();
/* the width of `text` in a font, in em: measured once at 100px. `tpl` is a font with {} where the size goes */
function atlEm(ctx, text, tpl) {
  const key = tpl + '|' + text;
  let w = atlWidths.get(key);
  if (w === undefined) {
    ctx.save(); ctx.font = tpl.replace('{}', '100'); w = ctx.measureText(text).width / 100; ctx.restore();
    atlWidths.set(key, w);
  }
  return w;
}
const atlFace = (tpl, px) => tpl.replace('{}', px.toFixed(2));
const atlTextEm = (ctx, text, tpl, tr) => {
  let w = 0;
  for (const ch of text) w += atlEm(ctx, ch, tpl);
  return w + tr * Math.max(0, [...text].length - 1);
};

/* A grid that remembers where ink has gone, so two names (or a name and a symbol) never sit on one another. */
function atlOccupancy(W, H, cell) {
  const gw = Math.ceil(W / cell) + 1, gh = Math.ceil(H / cell) + 1, g = new Uint8Array(gw * gh);
  const span = (x0, y0, x1, y1) => [Math.max(0, Math.floor(x0 / cell)), Math.max(0, Math.floor(y0 / cell)),
    Math.min(gw - 1, Math.floor(x1 / cell)), Math.min(gh - 1, Math.floor(y1 / cell))];
  return {
    hit(x0, y0, x1, y1) {
      const [a, b, c, d] = span(x0, y0, x1, y1);
      for (let y = b; y <= d; y++) for (let x = a; x <= c; x++) if (g[y * gw + x]) return true;
      return false;
    },
    mark(x0, y0, x1, y1) {
      const [a, b, c, d] = span(x0, y0, x1, y1);
      for (let y = b; y <= d; y++) for (let x = a; x <= c; x++) g[y * gw + x] = 1;
    }
  };
}

/* The shape of a cloud of points (x[], y[] in picture pixels). Returns its long axis `u` (always reading left to right, or
   upwards for a vertical one), the extent along it, a quadratic spine s(t) through the middle of the slices, and the
   thickness across it at any t. null for a cloud too small to name. */
function atlShape(xs, ys) {
  const n = xs.length;
  if (n < 12) return null;
  let mx = 0, my = 0;
  for (let i = 0; i < n; i++) { mx += xs[i]; my += ys[i]; }
  mx /= n; my /= n;
  let sxx = 0, sxy = 0, syy = 0;
  for (let i = 0; i < n; i++) { const dx = xs[i] - mx, dy = ys[i] - my; sxx += dx * dx; sxy += dx * dy; syy += dy * dy; }
  const root = Math.sqrt((sxx - syy) * (sxx - syy) + 4 * sxy * sxy);
  const l1 = (sxx + syy + root) / 2, l2 = (sxx + syy - root) / 2;
  let th = .5 * Math.atan2(2 * sxy, sxx - syy);
  if (l1 < l2 * 1.35) th = 0;                       // nearly round: write it straight
  let ux = Math.cos(th), uy = Math.sin(th);
  if (ux < -1e-6 || (Math.abs(ux) <= 1e-6 && uy > 0)) { ux = -ux; uy = -uy; }
  let tmin = Infinity, tmax = -Infinity;
  const T = new Float32Array(n), Sx = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const dx = xs[i] - mx, dy = ys[i] - my, t = dx * ux + dy * uy;
    T[i] = t; Sx[i] = -dx * uy + dy * ux;
    if (t < tmin) tmin = t; if (t > tmax) tmax = t;
  }
  const B = 24, bw = (tmax - tmin) / B || 1;
  const cnt = new Float32Array(B), lo = new Float32Array(B).fill(Infinity), hi = new Float32Array(B).fill(-Infinity);
  for (let i = 0; i < n; i++) {
    const b = Math.min(B - 1, ((T[i] - tmin) / bw) | 0);
    cnt[b]++; if (Sx[i] < lo[b]) lo[b] = Sx[i]; if (Sx[i] > hi[b]) hi[b] = Sx[i];
  }
  // spine: weighted least squares of the slice middles
  let s0 = 0, s1 = 0, s2 = 0, s3 = 0, s4 = 0, r0 = 0, r1 = 0, r2 = 0;
  const mid = new Float32Array(B), thick = new Float32Array(B), tc = new Float32Array(B);
  for (let b = 0; b < B; b++) {
    tc[b] = tmin + (b + .5) * bw;
    if (cnt[b] < 2) { thick[b] = 0; mid[b] = NaN; continue; }
    const m = (lo[b] + hi[b]) / 2, w = Math.sqrt(cnt[b]);
    mid[b] = m; thick[b] = hi[b] - lo[b];
    const t = tc[b];
    s0 += w; s1 += w * t; s2 += w * t * t; s3 += w * t * t * t; s4 += w * t * t * t * t;
    r0 += w * m; r1 += w * m * t; r2 += w * m * t * t;
  }
  // normal equations for s = a t^2 + b t + c
  const M3 = [[s4, s3, s2], [s3, s2, s1], [s2, s1, s0]], v3 = [r2, r1, r0];
  const det3 = m => m[0][0] * (m[1][1] * m[2][2] - m[1][2] * m[2][1]) - m[0][1] * (m[1][0] * m[2][2] - m[1][2] * m[2][0]) + m[0][2] * (m[1][0] * m[2][1] - m[1][1] * m[2][0]);
  const D = det3(M3);
  let a = 0, b = 0, c = r0 / (s0 || 1);
  if (Math.abs(D) > 1e-6 * (s4 * s2 * s0 + 1)) {
    const rep = k => M3.map((row, i) => row.map((x, j) => j === k ? v3[i] : x));
    a = det3(rep(0)) / D; b = det3(rep(1)) / D; c = det3(rep(2)) / D;
    // never bend more than the shape is thick: a gentle arc, not a hook
    const sag = Math.abs(a) * (tmax - tmin) * (tmax - tmin) / 4;
    if (sag > .22 * (tmax - tmin)) { const f = .22 * (tmax - tmin) / sag; a *= f; b *= f; }
  }
  return {mx, my, ux, uy, tmin, tmax, a, b, c, B, bw, tc, thick, cnt, n,
    thickAt(t) {
      if (t <= tmin || t >= tmax) return 0;
      const f = (t - tmin) / bw - .5, i = Math.max(0, Math.min(B - 1, Math.floor(f))), j = Math.min(B - 1, i + 1), q = Math.max(0, Math.min(1, f - i));
      return thick[i] * (1 - q) + thick[j] * q;
    },
    at(t, off) {
      const s = a * t * t + b * t + c + (off || 0);
      return [mx + t * ux - s * uy, my + t * uy + s * ux];
    },
    along() { return Math.hypot(ux, uy); }
  };
}

/* Where on a shape a name of `lenEm` ems (spaced capitals included) fits, as large as it can be up to `Fcap` pixels:
   {F, t0, t1} along the spine, or null. `need` is how many times the type size the shape must be thick; `free(x, y, r)`
   tells whether a spot is clear of other ink. */
function atlFitLabel(sh, lenEm, o) {
  if (!sh) return null;
  const span = sh.tmax - sh.tmin;
  let best = null;
  for (const frac of [0, .1, -.1, .2, -.2, .3, -.3, .4, -.4]) {
    const tc = (sh.tmin + sh.tmax) / 2 + frac * span, half = Math.min(tc - sh.tmin, sh.tmax - tc);
    let F = Math.min(o.Fcap, (2 * half * (o.fill || .92)) / lenEm);
    for (; F >= o.Fmin; F *= .94) {
      const L = F * lenEm, t0 = tc - L / 2, t1 = tc + L / 2;
      if (t0 < sh.tmin || t1 > sh.tmax) continue;
      let th = Infinity;
      for (let q = 0; q <= 8; q++) th = Math.min(th, sh.thickAt(t0 + (t1 - t0) * q / 8));
      if (th < F * (o.need || 1.5)) continue;
      if (o.free) {
        let ok = true;
        const steps = Math.max(4, Math.ceil(L / (F * .8)));
        for (let q = 0; q <= steps && ok; q++) {
          const [x, y] = sh.at(t0 + (t1 - t0) * q / steps, 0);
          if (!o.free(x, y, F * .6, o.lines || 1)) ok = false;
        }
        if (!ok) continue;
      }
      if (!best || F > best.F * 1.05) best = {F, t0, t1, tc};
      break;
    }
  }
  return best;
}

/* Letters one by one along a spine, from t0 to t1, at `off` pixels to the side of it (positive is below). `style`:
   {tpl, tr (em), fill, halo, haloW (px), alpha}. */
function atlDrawSpine(ctx, sh, fit, text, style, off) {
  const chars = [...text], tpl = style.tpl, F = fit.F, tr = style.tr;
  const adv = chars.map(ch => atlEm(ctx, ch, tpl) * F);
  const total = adv.reduce((s, v) => s + v, 0) + tr * F * Math.max(0, chars.length - 1);
  // sample the spine and measure its length
  const N = 48, P = [];
  let len = 0;
  for (let i = 0; i <= N; i++) {
    const p = sh.at(fit.t0 + (fit.t1 - fit.t0) * i / N, off);
    if (i) len += Math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1]);
    P.push([p[0], p[1], len]);
  }
  const place = d => {
    let i = 1;
    while (i < N && P[i][2] < d) i++;
    const a = P[i - 1], b = P[i], f = b[2] > a[2] ? (d - a[2]) / (b[2] - a[2]) : 0;
    return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, Math.atan2(b[1] - a[1], b[0] - a[0])];
  };
  ctx.save();
  ctx.font = atlFace(tpl, F); ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.lineJoin = 'round';
  ctx.globalAlpha = style.alpha === undefined ? 1 : style.alpha;
  let pos = (len - total) / 2;
  for (let i = 0; i < chars.length; i++) {
    const c = pos + adv[i] / 2;
    pos += adv[i] + tr * F;
    if (chars[i] === ' ') continue;
    const [x, y, ang] = place(Math.max(0, Math.min(len, c)));
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang);
    if (style.halo) { ctx.lineWidth = style.haloW || F * (style.haloK || .22); ctx.strokeStyle = style.halo; ctx.strokeText(chars[i], 0, 0); }
    ctx.fillStyle = style.fill; ctx.fillText(chars[i], 0, 0);
    ctx.restore();
  }
  ctx.restore();
}
/* The same box test for the pieces of a label: marks every sample along a placed name as taken. */
function atlMarkSpine(sh, fit, occ, lines, F) {
  const L = fit.t1 - fit.t0, steps = Math.max(4, Math.ceil(L / (F * .6)));
  for (let q = 0; q <= steps; q++) {
    const [x, y] = sh.at(fit.t0 + L * q / steps, 0), r = F * .62 * (lines || 1);
    occ.mark(x - r, y - r, x + r, y + r);
  }
}

/* ======================================================================================================
   Placing a name by the room there is for it.
   A name goes where a band of its own height fits inside the thing it names, all along its length. The room is measured, not
   guessed from the outline: every cell of the region knows how far it is from the nearest cell that is not the region (land
   of another state, water, the edge of the plate), and a name may stand only where that distance stays at least half the
   band's height from one end to the other. Among the places that qualify the best is the biggest, then the flattest, then the
   one in the middle of the most room.
   ====================================================================================================== */

/* The region as cells of `wc` picture pixels over [bx0,bx1] x [by0,by1]. `inside(x, y)` says whether a picture point belongs
   to it; `clip` = [x0,y0,x1,y1] is where the picture lets a name stand. Returns {x0,y0,wc,gw,gh,d,maxD,pole} with `d` the
   distance in pixels from each cell to the nearest cell outside (0 outside), or null when nothing of the region is left. */
function atlRoom(inside, bx0, by0, bx1, by1, wc, clip) {
  const gw = Math.ceil((bx1 - bx0) / wc) + 2, gh = Math.ceil((by1 - by0) / wc) + 2;
  if (gw < 4 || gh < 4 || gw * gh > 6e6) return null;
  const d = new Float32Array(gw * gh);
  let any = false;
  for (let j = 1; j < gh - 1; j++) {
    const y = by0 + (j - .5) * wc;
    if (y < clip[1] || y > clip[3]) continue;
    for (let i = 1; i < gw - 1; i++) {
      const x = bx0 + (i - .5) * wc;
      if (x >= clip[0] && x <= clip[2] && inside(x, y)) { d[j * gw + i] = 1e9; any = true; }
    }
  }
  if (!any) return null;
  const A = 1, B = 1.4142;
  for (let j = 1; j < gh - 1; j++) {
    for (let i = 1; i < gw - 1; i++) {
      const q = j * gw + i;
      if (d[q] === 0) continue;
      d[q] = Math.min(d[q], d[q - 1] + A, d[q - gw] + A, d[q - gw - 1] + B, d[q - gw + 1] + B);
    }
  }
  for (let j = gh - 2; j >= 1; j--) {
    for (let i = gw - 2; i >= 1; i--) {
      const q = j * gw + i;
      if (d[q] === 0) continue;
      d[q] = Math.min(d[q], d[q + 1] + A, d[q + gw] + A, d[q + gw + 1] + B, d[q + gw - 1] + B);
    }
  }
  // cells to pixels: the distance from a cell's middle to the edge of the region
  let maxD = 0, pole = 0;
  for (let q = 0; q < d.length; q++) {
    if (d[q] === 0) continue;
    const v = Math.max(0, (d[q] - .5) * wc);
    d[q] = v;
    if (v > maxD) { maxD = v; pole = q; }
  }
  const pi = pole % gw, pj = (pole - pi) / gw;
  return {x0: bx0, y0: by0, wc, gw, gh, d, maxD, pole: [bx0 + (pi - .5) * wc, by0 + (pj - .5) * wc], span: Math.max(bx1 - bx0, by1 - by0)};
}

/* The line a name is written along: through (cx, cy), reading in direction (ux, uy), bowed so that its two ends lie
   `bow * length` to the side of its middle. Same interface as atlShape's spine, so atlDrawSpine can use it. */
function atlLine(cx, cy, ux, uy, bow, L) {
  const a = L > 0 ? 4 * bow / L : 0;
  return {
    at(t, off) {
      const s = a * t * t + (off || 0);
      return [cx + t * ux - s * uy, cy + t * uy + s * ux];
    }
  };
}

/* The best place for one name in a room, or null.
   o = { text: tr => width of the name in ems at that tracking, trs: trackings to try (widest first), Fcap, Fmin (pixels),
         half: half the band's height in type sizes, lines: how many lines of type the occupancy box covers,
         angles (degrees; reading up the page is negative), bows, tiltW, bowW, trW, occ (or null) }
   Returns {F, tr, L, line, cx, cy, deg, bow, score}. */
function atlPlaceName(room, o) {
  if (!room) return null;
  const {d, gw, gh, wc, x0, y0} = room, half = o.half, lines = o.lines || 1;
  const dtAt = (x, y) => {
    const i = Math.floor((x - x0) / wc) + 1, j = Math.floor((y - y0) / wc) + 1;
    return (i < 1 || j < 1 || i >= gw - 1 || j >= gh - 1) ? 0 : d[j * gw + i];
  };
  const FtopRoom = room.maxD / half;
  if (FtopRoom < o.Fmin) return null;
  // candidate middles: a sparse grid over the room, where the room is at least big enough for the smallest type
  const need0 = half * o.Fmin, cand = [];
  const sg = Math.max(1, Math.ceil(Math.sqrt(gw * gh / (o.cands || 1100))));
  for (let j = 1; j < gh - 1; j += sg) for (let i = 1; i < gw - 1; i += sg) {
    const v = d[j * gw + i];
    if (v >= need0) cand.push([x0 + (i - .5) * wc, y0 + (j - .5) * wc, v]);
  }
  cand.push([room.pole[0], room.pole[1], room.maxD]);
  if (!cand.length) return null;
  const angles = o.angles, bows = o.bows, trs = o.trs, occ = o.occ, soft = o.soft;
  const trMax = Math.max(...trs, 1e-6);
  let best = null;
  const rad = d2r => d2r * Math.PI / 180;
  const dirs = angles.map(a => { const r = rad(a); return [Math.cos(r), Math.sin(r), a]; });
  for (let F = Math.min(o.Fcap, FtopRoom); F >= o.Fmin; F *= .94) {
    if (best && F / o.Fcap + .2 < best.score) break;
    const hf = half * F, rr = F * .55 * lines;
    const here = cand.filter(c => c[2] >= hf);
    if (!here.length) continue;
    for (const tr of trs) {
      const L = F * o.text(tr), ext = L / 2 + .2 * F, dl = Math.max(.5 * F, wc * 1.5), n = Math.max(2, Math.ceil(2 * ext / dl));
      for (const c of here) {
        for (const [ux, uy, deg] of dirs) {
          for (const bow of bows) {
            const a = 4 * bow / L;
            let ok = true, clear = 0, crossed = 0;
            // the two ends and the middle first: most places fail there
            for (const t of [-ext, ext, 0]) {
              const s = a * t * t, x = c[0] + t * ux - s * uy, y = c[1] + t * uy + s * ux;
              if (dtAt(x, y) < hf) { ok = false; break; }
            }
            if (!ok) continue;
            for (let q = 0; q <= n && ok; q++) {
              const t = -ext + 2 * ext * q / n, s = a * t * t, x = c[0] + t * ux - s * uy, y = c[1] + t * uy + s * ux, v = dtAt(x, y);
              if (v < hf) { ok = false; break; }
              if (occ && occ.hit(x - rr, y - rr, x + rr, y + rr)) { ok = false; break; }
              if (soft && soft.hit(x - rr * .5, y - rr * .5, x + rr * .5, y + rr * .5)) crossed++;
              clear += Math.min(v / hf, 2.5);
            }
            if (!ok) continue;
            clear /= (n + 1);
            const dist = Math.hypot(c[0] - room.pole[0], c[1] - room.pole[1]) / (room.span || 1);
            const score = F / o.Fcap - o.tiltW * Math.pow(Math.abs(deg) / 90, .8) - o.bowW * Math.abs(bow)
              + .12 * (clear - 1) / 1.5 + o.trW * (tr / trMax) - .1 * dist - .3 * crossed / (n + 1);
            if (!best || score > best.score) best = {F, tr, L, cx: c[0], cy: c[1], ux, uy, deg, bow, score};
          }
        }
      }
    }
  }
  if (best) best.line = atlLine(best.cx, best.cy, best.ux, best.uy, best.bow, best.L);
  return best;
}

/* ======================================================================================================
   Atlas plate, part 3: the ground, the railways, the cities, the names.
   ====================================================================================================== */
let ATL_PAPER = [238, 228, 201];
let ATL_SEA = [171, 203, 214];
const ATL_BANDS = [[183, 211, 220], [197, 220, 227], [212, 230, 234], [226, 238, 240]];
const ATL_LINE = [112, 158, 176];
let ATL_UNOWNED = [226, 217, 188];
let ATL_QUIET = [214, 207, 190];
let ATL_NODATA = [219, 211, 192];
let ATL_HILITE = [232, 190, 84];
const atlMix = (a, b, t) => [Math.round(a[0] + (b[0] - a[0]) * t), Math.round(a[1] + (b[1] - a[1]) * t), Math.round(a[2] + (b[2] - a[2]) * t)];
const atlCss = (c, a) => a === undefined ? `rgb(${c[0]},${c[1]},${c[2]})` : `rgba(${c[0]},${c[1]},${c[2]},${a})`;
const atlHex = h => (h && /^#[0-9a-f]{6}$/i.test(h)) ? [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)] : null;
const atlInt = n => [(n >> 16) & 255, (n >> 8) & 255, n & 255];

/* Everything the picture needs to know about the page's state, read once. */
function atlScene() {
  const tag = populationCountry, date = popSave.value;
  populationGeometry(date);
  const owners = mapOwners[date].own, index = MAP.tags.indexOf(tag);
  const subj = populationSubjects ? populationSubjectsOf(date, index) : new Map();
  const base = atlHex(mapColourOf(tag, date)) || [150, 140, 120];
  const P = popLayer && mapProvinceData(date) ? mapProvLayerInfo(date, popLayer, 0, popScaleCountry ? index : undefined) : null;
  const colours = new Map();
  const colourOf = o => {
    let c = colours.get(o);
    if (!c) { c = atlHex(mapColourOf(MAP.tags[o], date)) || [150, 146, 136]; colours.set(o, c); }
    return c;
  };
  const S = {tag, date, owners, index, subj, base, P, colourOf, region: populationRegion};
  S.nationFill = atlMix(base, ATL_PAPER, ATL_WEB ? .46 : .34);
  S.subjectFill = atlMix(base, ATL_PAPER, ATL_WEB ? .72 : .64);
  /* the fill of a province: {key, rgb}; provinces with one key are painted as one shape */
  S.fillOf = p => {
    const o = owners.get(p);
    if (o === undefined) return {key: 'U', rgb: ATL_UNOWNED};
    if (o === index) {
      let key, rgb;
      if (P) {
        const c = P.colour.get(p);
        key = 'C' + (c === undefined ? 'x' : c);
        rgb = c === undefined ? ATL_NODATA : atlMix(atlInt(c), ATL_PAPER, .12);
      } else { key = 'N'; rgb = S.nationFill; }
      if (S.region && populationRegionOf(p) === S.region) { key += 'H'; rgb = atlMix(rgb, ATL_HILITE, .4); }
      return {key, rgb};
    }
    if (subj.has(o) && !P) return {key: 'S', rgb: S.subjectFill};
    if (popGrayOthers) return {key: 'Q', rgb: ATL_QUIET};
    if (ATL_WEB) return P ? {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_QUIET, .85)} : {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_PAPER, .84)};
    return P ? {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_QUIET, .8)} : {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_PAPER, .6)};
  };
  /* the colour of the ribbon along an owner's borders, or null for none */
  S.ribbonOf = o => {
    if (o === index) return base;
    if (subj.has(o)) return atlMix(base, ATL_PAPER, .3);
    if (popGrayOthers || ATL_WEB) return null;
    return atlMix(colourOf(o), ATL_PAPER, .18);
  };
  return S;
}

/* A smooth line through points (Catmull-Rom as Bezier segments). */
function atlSpline(path, pts) {
  if (pts.length < 2) return;
  path.moveTo(pts[0][0], pts[0][1]);
  if (pts.length === 2) { path.lineTo(pts[1][0], pts[1][1]); return; }
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)], p1 = pts[i], p2 = pts[i + 1], p3 = pts[Math.min(pts.length - 1, i + 2)];
    path.bezierCurveTo(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1]);
  }
}

/* The ground of a plate: sea with its shore lines, the land by owner, ribbons, boundaries and coasts. `area` is the
   rectangle of the canvas it goes in (device pixels), `frame` the part of the map it shows, o = {k: device pixels per
   CSS pixel, u: scale of lines and ribbons (1 for the plate, smaller for an inset)}. The canvas has the identity transform.
   Returns what the rest of the plate needs: the traced geometry, for rails, cities and names. */
function atlGround(ctx, area, frame, S, o) {
  const s = area.w / frame.width, k = o.k, u = o.u || 1, ku = k * u;
  let st = 1;
  const count = frame.width * frame.height;
  if (count > 5e7) st = Math.ceil(Math.sqrt(count / 5e7));       // the whole map is 12e6: only a far larger one is ever thinned
  if (o.st) st = Math.max(st, o.st);                             // a picture much smaller than the map needs no more than a cell to a pixel
  const margin = Math.ceil(36 * ku / s) + 3 * st;
  const c = atlCrop(frame, margin, st);
  // what is too small to draw is a size in picture pixels, so a larger picture keeps smaller ponds and islands
  atlTidy(c, Math.max(5, Math.pow(14.4 / s, 2) / (st * st)), o.keepRocks ? 0 : Math.max(2, Math.pow(7.4 / s, 2) / (st * st)));
  const arcs = atlArcs(c);
  const passes = Math.max(2, Math.min(40, Math.round((1.2 * s * st + 1) * (o.smooth || 1))));
  for (const a of arcs) a.pts = atlSmooth(a.pts, a.closed, passes);

  // who owns what, by label
  const top = atlSeaFlags().length + 1;
  const own = new Int32Array(top).fill(-1);
  const grp = new Int32Array(top).fill(-1), groups = [], gkey = new Map();
  const seen = new Set();
  for (let i = 0; i < c.L.length; i++) seen.add(c.L[i]);
  for (const p of seen) {
    if (p <= 0 || p >= top) continue;
    const ow = S.owners.get(p);
    own[p] = ow === undefined ? -1 : ow;
    const f = S.fillOf(p);
    let g = gkey.get(f.key);
    if (g === undefined) { g = groups.length; gkey.set(f.key, g); groups.push({rgb: f.rgb, arcs: [], key: f.key}); }
    grp[p] = g;
  }
  const regionOf = p => populationRegionOf(p);
  const ow = l => l > 0 ? own[l] : l === 0 ? -2 : -3;
  const rings = new Map(), lines = new Map();          // by owner
  const coast = [], border = [], state = [], prov = [], fine = [], fineFar = [], adj = new Map();
  const bucket = (m, key) => { let b = m.get(key); if (!b) { b = []; m.set(key, b); } return b; };
  for (const a of arcs) {
    const la = a.a, lb = a.b;
    const ga = la > 0 ? grp[la] : -1, gb = lb > 0 ? grp[lb] : -1;
    if (ga !== gb) { if (ga >= 0) groups[ga].arcs.push(a); if (gb >= 0) groups[gb].arcs.push(a); }
    const oa = ow(la), ob = ow(lb);
    if (oa !== ob) {
      if (oa >= 0 || oa === -1) bucket(rings, oa).push(a);
      if (ob >= 0 || ob === -1) bucket(rings, ob).push(a);
    }
    const landA = la > 0, landB = lb > 0;
    if (landA && landB) {
      if (oa !== ob) {
        border.push(a);
        if (oa >= 0) bucket(lines, oa).push(a);
        if (ob >= 0) bucket(lines, ob).push(a);
      } else if (oa === S.index) {
        if (regionOf(la) !== regionOf(lb)) state.push(a);
        else { if (S.P && ga !== gb) prov.push(a); if (o.provLines) fine.push(a); }
      } else if (o.provLines && oa >= 0) fineFar.push(a);
      const key = la < lb ? la * 65536 + lb : lb * 65536 + la, len = a.pts.length, mid = (len >> 2) << 1;
      const e = adj.get(key);
      if (!e || len > e.len) adj.set(key, {len, mx: a.pts[mid], my: a.pts[mid + 1], a: Math.min(la, lb), b: Math.max(la, lb)});
    } else if ((la === 0 && landB) || (lb === 0 && landA)) coast.push(a);
  }

  ctx.save();
  ctx.beginPath(); ctx.rect(area.x, area.y, area.w, area.h); ctx.clip();
  ctx.setTransform(s, 0, 0, s, area.x - frame.x0 * s, area.y - frame.y0 * s);
  const lw = px => px / s, web = ATL_WEB;
  ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  ctx.fillStyle = atlCss(ATL_SEA); ctx.fillRect(frame.x0 - 2, frame.y0 - 2, frame.width + 4, frame.height + 4);

  // shore lines: offset curves from the coast, with the sea between them paler towards the land
  const coastPath = atlLines(coast);
  const dists = [34, 21, 12.5, 6];
  if (!web) dists.forEach((d, i) => {
    ctx.strokeStyle = atlCss(ATL_LINE, .75); ctx.lineWidth = lw(2 * d * ku);
    ctx.stroke(coastPath);
    ctx.strokeStyle = atlCss(ATL_BANDS[i]); ctx.lineWidth = lw(2 * d * ku - 1.7 * ku);
    ctx.stroke(coastPath);
  });

  // the land, one shape per fill, each stroked in its own colour so neighbours leave no seam
  const hatch = atlHatch(ctx, k);
  if (hatch && hatch.setTransform) { try { hatch.setTransform(new DOMMatrix().scale(1 / s)); } catch (e) { /* the pattern keeps the picture's scale */ } }   // a pattern follows the transform: keep its cell in picture pixels
  for (const g of groups) {
    if (!g.arcs.length) continue;
    const path = atlRings(g.arcs);
    ctx.fillStyle = atlCss(g.rgb); ctx.fill(path, 'evenodd');
    ctx.strokeStyle = atlCss(g.rgb); ctx.lineWidth = lw(1.1 * k); ctx.stroke(path);
    if (g.key === 'U' && hatch && !web) { ctx.fillStyle = hatch; ctx.fill(path, 'evenodd'); }
  }

  // ribbons: along every border, a band of the owner's own colour inside its land, fading inward
  const wide = web ? [[15, .1], [9, .16], [4.4, .26]] : [[12, .2], [7.5, .26], [4, .36]];
  for (const [owner, ls] of lines) {
    const rgb = S.ribbonOf(owner), rg = rings.get(owner);
    if (!rgb || !rg) continue;
    const lead = owner === S.index;
    ctx.save();
    ctx.clip(atlRings(rg), 'evenodd');
    ctx.strokeStyle = atlCss(rgb);
    const path = atlLines(ls);
    for (const [wd, al] of wide) { ctx.globalAlpha = Math.min(1, al * (lead ? 1.5 : 1)); ctx.lineWidth = lw(wd * ku * (lead ? 1.2 : 1) * (o.ribbonK || 1)); ctx.stroke(path); }
    ctx.restore();
  }
  ctx.globalAlpha = 1;
  const inkOf = rgb => atlMix(rgb, [30, 18, 10], .6);
  if (web) {
    // the lines of an online map: provinces in hairlines, states and countries in purple dashes, the coast in a darker water blue
    if (fineFar.length) { ctx.strokeStyle = 'rgba(112,118,124,.2)'; ctx.lineWidth = lw(.5 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(fineFar)); }
    if (fine.length) { ctx.strokeStyle = 'rgba(112,118,124,.42)'; ctx.lineWidth = lw(.55 * ku); ctx.setLineDash([1.1 * ku / s, 2 * ku / s]); ctx.stroke(atlLines(fine)); ctx.setLineDash([]); }
    if (prov.length) { ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = lw(.8 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(prov)); }
    if (state.length && popShowBorders) {
      ctx.lineCap = 'butt';
      ctx.strokeStyle = 'rgba(158,106,163,.16)'; ctx.lineWidth = lw(3.6 * ku); ctx.stroke(atlLines(state));
      ctx.strokeStyle = 'rgba(158,106,163,.85)'; ctx.lineWidth = lw(.9 * ku);
      ctx.setLineDash([4 * ku / s, 2.6 * ku / s]); ctx.stroke(atlLines(state)); ctx.setLineDash([]);
    }
    if (border.length) {
      ctx.lineCap = 'butt';
      ctx.strokeStyle = 'rgba(158,106,163,.2)'; ctx.lineWidth = lw(5 * ku); ctx.stroke(atlLines(border));
      ctx.strokeStyle = 'rgba(141,97,147,.98)'; ctx.lineWidth = lw(1.5 * ku);
      ctx.setLineDash([7 * ku / s, 2.4 * ku / s, 1.6 * ku / s, 2.4 * ku / s]); ctx.stroke(atlLines(border)); ctx.setLineDash([]);
    }
    ctx.lineCap = 'round';
    ctx.strokeStyle = 'rgba(104,156,182,.95)'; ctx.lineWidth = lw(1 * ku); ctx.stroke(coastPath);
    ctx.restore();
    return {c, s, frame, area, st, adj, own, grp, groups, arcs, fine: fine.length + fineFar.length};
  }
  if (fineFar.length) { ctx.strokeStyle = 'rgba(60,40,25,.13)'; ctx.lineWidth = lw(.5 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(fineFar)); }
  if (fine.length) { ctx.strokeStyle = 'rgba(60,40,25,.24)'; ctx.lineWidth = lw(.55 * ku); ctx.setLineDash([1.2 * ku / s, 2.2 * ku / s]); ctx.stroke(atlLines(fine)); ctx.setLineDash([]); }
  if (prov.length) { ctx.strokeStyle = 'rgba(60,40,25,.28)'; ctx.lineWidth = lw(.6 * ku); ctx.setLineDash([]); ctx.stroke(atlLines(prov)); }
  if (state.length && popShowBorders) {
    ctx.strokeStyle = atlCss(inkOf(S.base), .85); ctx.lineWidth = lw(.95 * ku); ctx.lineCap = 'butt';
    ctx.setLineDash([5 * ku / s, 2.6 * ku / s]); ctx.stroke(atlLines(state)); ctx.setLineDash([]);
  }
  if (border.length) {
    ctx.strokeStyle = 'rgba(52,36,24,.9)'; ctx.lineWidth = lw(1.25 * ku); ctx.lineCap = 'butt';
    ctx.setLineDash([8 * ku / s, 2.4 * ku / s, 1.4 * ku / s, 2.4 * ku / s]); ctx.stroke(atlLines(border)); ctx.setLineDash([]);
  }
  ctx.lineCap = 'round';
  ctx.strokeStyle = 'rgba(38,66,80,.95)'; ctx.lineWidth = lw(1.15 * ku); ctx.stroke(coastPath);
  ctx.restore();
  return {c, s, frame, area, st, adj, own, grp, groups, arcs, fine: fine.length + fineFar.length};
}
/* a fine diagonal hatch for land nobody has claimed */
let atlHatchPat = null;
function atlHatch(ctx, k) {
  const n = Math.round(7 * k);
  if (atlHatchPat && atlHatchPat.n === n) return atlHatchPat.p;
  const cv = document.createElement('canvas'); cv.width = cv.height = n;
  const g = cv.getContext('2d');
  g.strokeStyle = 'rgba(120,98,62,.32)'; g.lineWidth = Math.max(1, .6 * k);
  g.beginPath(); g.moveTo(-2, n + 2); g.lineTo(n + 2, -2); g.moveTo(-2, 2); g.lineTo(2, -2); g.moveTo(n - 2, n + 2); g.lineTo(n + 2, n - 2); g.stroke();
  atlHatchPat = {n, p: ctx.createPattern(cv, 'repeat')};
  return atlHatchPat.p;
}

/* ---------------- cities ---------------- */
function atlProvincePos(pid) {
  const c = (MAP.cities || {})[pid];
  if (c) return [c[0], c[1]];
  const ps = mapProvinceStats();
  return pid >= 0 && pid <= ps.top && ps.area[pid] ? [ps.sx[pid] / ps.area[pid], ps.sy[pid] / ps.area[pid]] : null;
}
/* The cities an atlas would letter: the capital and the most populous provinces of the country in view, and the biggest
   one or two next door. Each {pid, pop, x, y (map pixels), mine, capital, rank}. */
function atlCities(S, frame) {
  const d = mapProvinceData(S.date);
  const x1 = frame.x0 + frame.width, y1 = frame.y0 + frame.height;
  const capital = Number((((MAP.capitals || {})[S.date] || {})[S.tag]));
  const inView = (pos, m) => pos && pos[0] >= frame.x0 + m && pos[0] <= x1 - m && pos[1] >= frame.y0 + m && pos[1] <= y1 - m;
  const mine = [], others = [], byOwner = new Map();
  if (d) {
    for (let i = 0; i < d.n; i++) {
      const pid = d.pid[i], ow = S.owners.get(pid);
      if (ow === undefined || d.size[i] <= 0) continue;
      const pos = atlProvincePos(pid);
      if (!inView(pos, frame.width * .01)) continue;
      const row = {pid, pop: d.size[i], x: pos[0], y: pos[1], mine: ow === S.index, owner: ow, capital: pid === capital, rank: 0};
      if (ow === S.index) { if (!S.region || populationRegionOf(pid) === S.region) mine.push(row); }
      else { others.push(row); let l = byOwner.get(ow); if (!l) { l = []; byOwner.set(ow, l); } l.push(row); }
    }
  }
  mine.sort((a, b) => b.pop - a.pop);
  const nProv = mine.length;
  const want = S.region ? 10 : Math.max(14, Math.min(64, Math.round(12 + nProv / 4)));
  const out = mine.slice(0, want);
  if (!out.some(r => r.capital)) {
    const cap = mine.find(r => r.capital);
    if (cap) out.push(cap);
  }
  out.forEach((r, i) => { r.rank = i; });
  others.sort((a, b) => b.pop - a.pop);
  const per = new Map();
  let extra = 0;
  for (const r of others) {
    if (extra >= 16) break;
    const n = per.get(r.owner) || 0;
    if (n >= 2) continue;
    per.set(r.owner, n + 1); extra++;
    r.rank = 40 + n;
    out.push(r);
  }
  for (const l of byOwner.values()) l.sort((a, b) => b.pop - a.pop);
  return {list: out, mineCount: Math.min(want, nProv), all: mine, byOwner};
}

/* ---------------- railways ---------------- */
/* Railways between the large cities, from what the save says: which provinces of the country have a railway and how far
   it is developed. A line goes from city to city through the provinces between them, preferring the ones that have rails;
   the network is the shortest connections between neighbouring cities (a relative-neighbourhood graph, so it never doubles
   back on itself), plus the spurs from it to the other well-developed provinces. Returns chains of points in map
   pixels, {pts, heavy}, or [] where the country has no railway to draw. */
function atlRails(geo, S, cityInfo, owner) {
  if (owner === undefined) owner = S.index;
  const foreign = owner !== S.index;
  const ex = mapProvinceExtra(S.date);
  if (!ex) return [];
  const level = p => { const e = ex.get(p); return e ? e[0] : 0; };
  const mineAll = new Set();
  for (const a of geo.adj.values()) {
    for (const p of [a.a, a.b]) {
      if (S.owners.get(p) === owner && (foreign || !S.region || populationRegionOf(p) === S.region)) mineAll.add(p);
    }
  }
  let railed = 0;
  for (const p of mineAll) if (level(p) > 0) railed++;
  if (railed < 2) return [];
  // the graph: provinces of the country, joined where they touch
  const nb = new Map();
  for (const p of mineAll) nb.set(p, []);
  const pos = new Map();
  const at = p => { let q = pos.get(p); if (!q) { q = atlProvincePos(p) || [0, 0]; pos.set(p, q); } return q; };
  for (const e of geo.adj.values()) {
    if (!mineAll.has(e.a) || !mineAll.has(e.b)) continue;
    const A = at(e.a), B = at(e.b);
    const w = Math.hypot(A[0] - e.mx, A[1] - e.my) + Math.hypot(B[0] - e.mx, B[1] - e.my);
    const ok = level(e.a) > 0 && level(e.b) > 0;
    const cost = w * (ok ? 1 : 6);
    nb.get(e.a).push({to: e.b, cost, ok, e});
    nb.get(e.b).push({to: e.a, cost, ok, e});
  }
  const nodes = [...nb.keys()], idx = new Map(nodes.map((p, i) => [p, i])), V = nodes.length;
  const dijkstra = sources => {
    const dist = new Float64Array(V).fill(Infinity), prev = new Int32Array(V).fill(-1), done = new Uint8Array(V);
    for (const p of sources) dist[idx.get(p)] = 0;
    for (;;) {
      let u = -1, best = Infinity;
      for (let i = 0; i < V; i++) if (!done[i] && dist[i] < best) { best = dist[i]; u = i; }
      if (u < 0) break;
      done[u] = 1;
      for (const q of nb.get(nodes[u])) {
        const j = idx.get(q.to), nd = dist[u] + q.cost;
        if (nd < dist[j]) { dist[j] = nd; prev[j] = u; }
      }
    }
    return {dist, prev};
  };
  const share = (prev, j) => {       // how much of the way to j runs over rails on both ends
    let good = 0, total = 0;
    for (let u = j; prev[u] >= 0; u = prev[u]) {
      total++;
      const a = nodes[u], b = nodes[prev[u]];
      if (level(a) > 0 && level(b) > 0) good++;
    }
    return total ? good / total : 0;
  };
  // the cities to join
  const cities = cityInfo.all.slice(0, Math.min(foreign ? 6 : cityInfo.mineCount, 26)).filter(r => idx.has(r.pid));
  const n = cities.length, runs = cities.map(r => dijkstra([r.pid]));
  const used = new Map();              // "a|b" -> {a, b, n, e}
  const addPath = (prev, j, heavy) => {
    for (let u = j; prev[u] >= 0; u = prev[u]) {
      const a = nodes[u], b = nodes[prev[u]], key = a < b ? a + '|' + b : b + '|' + a;
      let r = used.get(key);
      if (!r) { r = {a: Math.min(a, b), b: Math.max(a, b), n: 0, heavy: false}; used.set(key, r); }
      r.n++; if (heavy) r.heavy = true;
    }
  };
  const cost = (i, j) => {
    const d = runs[i].dist[idx.get(cities[j].pid)];
    return isFinite(d) && share(runs[i].prev, idx.get(cities[j].pid)) >= .55 ? d : Infinity;
  };
  const C = [];
  for (let i = 0; i < n; i++) { C.push(new Float64Array(n)); for (let j = 0; j < n; j++) C[i][j] = i === j ? 0 : cost(i, j); }
  const pairs = [];
  for (let i = 0; i < n; i++) for (let j = i + 1; j < n; j++) {
    const d = Math.min(C[i][j], C[j][i]);
    if (!isFinite(d)) continue;
    let keep = true;
    for (let m = 0; m < n && keep; m++) {
      if (m === i || m === j) continue;
      if (Math.max(Math.min(C[i][m], C[m][i]), Math.min(C[m][j], C[j][m])) < d * .98) keep = false;
    }
    pairs.push({i, j, d, rng: keep});
  }
  pairs.sort((a, b) => a.d - b.d);
  const uf = Array.from({length: n}, (_, i) => i), find = x => { while (uf[x] !== x) { uf[x] = uf[uf[x]]; x = uf[x]; } return x; };
  for (const pr of pairs) {
    const a = find(pr.i), b = find(pr.j);
    const mst = a !== b;
    if (mst) uf[a] = b;
    if (!mst && !pr.rng) continue;
    const from = C[pr.i][pr.j] <= C[pr.j][pr.i] ? pr.i : pr.j, to = from === pr.i ? pr.j : pr.i;
    addPath(runs[from].prev, idx.get(cities[to].pid), true);
  }
  // spurs: well-developed provinces not yet on a line, joined to the nearest point on one
  if (used.size && !foreign) {       // the neighbours get their trunk lines only, no spurs
    const onNet = new Set();
    for (const r of used.values()) { onNet.add(r.a); onNet.add(r.b); }
    const net = dijkstra([...onNet]);
    const ranked = [...mineAll].map(p => ({p, lv: level(p)})).filter(r => r.lv >= (foreign ? 2 : 1) && !onNet.has(r.p));
    for (const r of ranked) {
      const j = idx.get(r.p);
      if (!isFinite(net.dist[j]) || share(net.prev, j) < .75) continue;
      let steps = 0;
      for (let u = j; net.prev[u] >= 0; u = net.prev[u]) steps++;
      if (steps > (foreign ? 6 : 12)) continue;
      addPath(net.prev, j, false);
    }
  }
  // chains: follow the edges from junction to junction
  const adjE = new Map();
  for (const r of used.values()) {
    for (const [p, q] of [[r.a, r.b], [r.b, r.a]]) { let l = adjE.get(p); if (!l) { l = []; adjE.set(p, l); } l.push({to: q, r}); }
  }
  const classOf = r => r.heavy ? 1 : 0;
  const done = new Set(), chains = [];
  const key = r => r.a + '|' + r.b;
  const edgePts = (from, e) => {
    const m = geo.adj.get(Math.min(e.r.a, e.r.b) * 65536 + Math.max(e.r.a, e.r.b));
    const A = at(from), B = at(e.to);
    return m ? [[m.mx, m.my], B] : [[(A[0] + B[0]) / 2, (A[1] + B[1]) / 2], B];
  };
  const isJoint = (p, cls) => { const l = adjE.get(p); return l.length !== 2 || classOf(l[0].r) !== classOf(l[1].r) || classOf(l[0].r) !== cls; };
  const walk = (start, first) => {
    const cls = classOf(first.r), pts = [at(start)];
    let from = start, e = first;
    for (;;) {
      done.add(key(e.r));
      pts.push(...edgePts(from, e));
      from = e.to;
      if (isJoint(from, cls)) break;
      const l = adjE.get(from), nx = l.find(x => !done.has(key(x.r)));
      if (!nx || classOf(nx.r) !== cls) break;
      e = nx;
    }
    chains.push({pts, heavy: cls === 1, far: foreign});
  };
  for (const [p, l] of adjE) {
    for (const e of l) { if (!done.has(key(e.r)) && isJoint(p, classOf(e.r))) walk(p, e); }
  }
  for (const [p, l] of adjE) for (const e of l) if (!done.has(key(e.r))) walk(p, e);        // loops with no junction
  return chains;
}
function atlDrawRails(ctx, geo, chains, o) {
  if (!chains.length) return;
  const {s, area, frame} = geo, k = o.k, u = o.u || 1, ku = k * u * ATL_SYM;
  ctx.save();
  ctx.beginPath(); ctx.rect(area.x, area.y, area.w, area.h); ctx.clip();
  ctx.setTransform(s, 0, 0, s, area.x - frame.x0 * s, area.y - frame.y0 * s);
  ctx.lineJoin = 'round'; ctx.lineCap = 'butt';
  const heavy = new Path2D(), light = new Path2D(), far = new Path2D();
  for (const ch of chains) atlSpline(ch.far ? far : ch.heavy ? heavy : light, ch.pts);
  const lw = px => px / s;
  const pass = (path, line, tick, ticks, ink) => {
    ctx.setLineDash([]); ctx.strokeStyle = 'rgba(244,236,214,.5)'; ctx.lineWidth = lw((line + 3.2) * ku); ctx.stroke(path);
    ctx.strokeStyle = ink; ctx.lineWidth = lw(line * ku); ctx.stroke(path);
    ctx.setLineDash([lw(ticks[0] * ku), lw(ticks[1] * ku)]); ctx.lineWidth = lw(tick * ku); ctx.stroke(path);
    ctx.setLineDash([]);
  };
  if (ATL_WEB) {
    // a grey line with white dashes laid along it, as an online map draws a railway
    const web = (path, w, ink) => {
      ctx.setLineDash([]); ctx.strokeStyle = 'rgba(255,255,255,.85)'; ctx.lineWidth = lw((w + 1.6) * ku); ctx.stroke(path);
      ctx.strokeStyle = ink; ctx.lineWidth = lw(w * ku); ctx.stroke(path);
      ctx.setLineDash([lw(w * 2.4 * ku), lw(w * 2.4 * ku)]); ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.lineWidth = lw(w * .5 * ku); ctx.stroke(path);
      ctx.setLineDash([]);
    };
    web(far, 1.3, '#b4b8bc'); web(light, 2, '#8b8f94'); web(heavy, 3, '#757a80');
    ctx.restore();
    return;
  }
  pass(far, .7, 3.1, [.9, 6.2], 'rgba(60,46,34,.42)');
  pass(light, 1.05, 3.8, [1, 6.2], 'rgba(30,22,16,.9)');
  pass(heavy, 1.6, 5.4, [1.35, 7], 'rgba(22,16,11,.96)');
  ctx.restore();
}

/* ---------------- city symbols and names ---------------- */
function atlDrawCities(ctx, geo, S, cityInfo, o, occ) {
  const {s, area, frame} = geo, k = o.k, date = S.date;
  const names = true;
  const sym = r => {
    const x = area.x + (r.x - frame.x0) * s, y = area.y + (r.y - frame.y0) * s;
    return [x, y];
  };
  const list = cityInfo.list.slice().sort((a, b) => (a.mine === b.mine ? (a.capital ? -1 : b.capital ? 1 : a.rank - b.rank) : a.mine ? -1 : 1));
  const f = (css) => css * k;
  const ft = 1 - (1 - ATL_SYM) * .42;       // the names shrink less than the dots: they have to stay readable
  ctx.save();
  ctx.lineJoin = 'round'; ctx.textBaseline = 'middle';
  const placedNames = [];
  for (const r of list) {
    const [x, y] = sym(r);
    if (x < area.x + 4 || y < area.y + 4 || x > area.x + area.w - 4 || y > area.y + area.h - 4) continue;
    let name = mapProvinceName(r.pid, date);
    if (!name) continue;
    let tpl, F, tr = 0, caps = false, rad;
    if (ATL_WEB) {
      if (r.capital) { tpl = '700 {}px ' + ATL_SERIF; F = f(13.5); rad = f(5.4); }
      else if (r.mine && r.rank < 6) { tpl = '500 {}px ' + ATL_SERIF; F = f(11.6); rad = f(3.8); }
      else if (r.mine) { tpl = '400 {}px ' + ATL_SERIF; F = f(10.2); rad = r.rank < 14 ? f(3) : f(2.4); }
      else { tpl = '400 {}px ' + ATL_SERIF; F = f(9.6); rad = f(2.4); }
    }
    else if (r.capital) { tpl = '700 {}px ' + ATL_SERIF; F = f(13); tr = .12; caps = true; rad = f(5.6); }
    else if (r.mine && r.rank < 6) { tpl = '600 {}px ' + ATL_SERIF; F = f(11); tr = .07; caps = true; rad = f(3.7); }
    else if (r.mine) { tpl = '500 {}px ' + ATL_SERIF; F = f(9.8); rad = r.rank < 14 ? f(2.9) : f(2.3); }
    else { tpl = 'italic 500 {}px ' + ATL_ITALIC; F = f(9); rad = f(2.2); }
    F *= ft; rad *= ATL_SYM;
    if (caps) name = name.toUpperCase();
    if (!names && !r.capital) { rad = 0; }
    const w = atlTextEm(ctx, name, tpl, tr) * F, h = F * 1.05, gap = rad + f(2.2);
    const spots = [[gap, 0, 'left'], [-gap, 0, 'right'], [gap * .55, -h * .78, 'left'], [gap * .55, h * .78, 'left'], [-gap * .55, -h * .78, 'right'], [-gap * .55, h * .78, 'right'], [0, -h * 1.05, 'center'], [0, h * 1.05, 'center']];
    const box = (dx, dy, al) => {
      const x0 = al === 'left' ? x + dx : al === 'right' ? x + dx - w : x + dx - w / 2;
      return [x0, y + dy - h / 2, x0 + w, y + dy + h / 2];
    };
    // the symbol first, so nothing is lettered across it
    const symBox = [x - rad - 1, y - rad - 1, x + rad + 1, y + rad + 1];
    if (rad && occ.hit(...symBox) && !r.capital) continue;
    let place = null;
    if (names || r.capital) {
      for (const sp of spots) {
        const b = box(...sp);
        if (b[0] < area.x + 3 || b[2] > area.x + area.w - 3 || b[1] < area.y + 3 || b[3] > area.y + area.h - 3) continue;
        if (!occ.hit(b[0] - 1, b[1], b[2] + 1, b[3])) { place = {sp, b}; break; }
      }
      if (!place && !r.capital && !r.mine) continue;
      if (!place && r.rank > 8 && !r.capital) { if (!names) continue; }
    }
    if (rad && ATL_WEB) {
      occ.mark(...symBox);
      ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2);
      if (r.capital) {
        ctx.fillStyle = '#fff'; ctx.fill(); ctx.lineWidth = f(2 * ATL_SYM); ctx.strokeStyle = '#3c4043'; ctx.stroke();
        ctx.beginPath(); ctx.arc(x, y, rad * .42, 0, Math.PI * 2); ctx.fillStyle = '#3c4043'; ctx.fill();
      } else {
        ctx.fillStyle = r.mine ? '#5f6368' : '#9aa0a6'; ctx.fill(); ctx.lineWidth = f(1.4 * ATL_SYM); ctx.strokeStyle = '#fff'; ctx.stroke();
      }
    } else if (rad) {
      occ.mark(...symBox);
      ctx.fillStyle = r.mine ? ATL_INK : 'rgba(44,34,25,.78)';
      if (r.capital) {
        ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fillStyle = 'rgba(250,244,226,.95)'; ctx.fill();
        ctx.lineWidth = f(1.5 * ATL_SYM); ctx.strokeStyle = ATL_INK; ctx.stroke();
        ctx.beginPath(); ctx.arc(x, y, rad * .46, 0, Math.PI * 2); ctx.fillStyle = ATL_INK; ctx.fill();
      } else if (r.mine && r.rank < 14) { ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fill(); }
      else {
        ctx.beginPath(); ctx.arc(x, y, rad, 0, Math.PI * 2); ctx.fillStyle = 'rgba(250,244,226,.9)'; ctx.fill();
        ctx.lineWidth = f(1.1 * ATL_SYM); ctx.strokeStyle = ctx.fillStyle = r.mine ? ATL_INK : 'rgba(44,34,25,.78)'; ctx.stroke();
        ctx.beginPath(); ctx.arc(x, y, rad * .36, 0, Math.PI * 2); ctx.fill();
      }
    }
    if (place) {
      const [dx, dy, al] = place.sp;
      occ.mark(...place.b);
      ctx.font = atlFace(tpl, F); ctx.textAlign = al;
      const chars = [...name];
      const draw = (stroke) => {
        if (!tr) { stroke ? ctx.strokeText(name, x + dx, y + dy) : ctx.fillText(name, x + dx, y + dy); return; }
        // spaced capitals, letter by letter from the left edge of the box
        ctx.textAlign = 'left';
        let px = place.b[0];
        for (const ch of chars) { stroke ? ctx.strokeText(ch, px, y + dy) : ctx.fillText(ch, px, y + dy); px += (atlEm(ctx, ch, tpl) + tr) * F; }
      };
      if (ATL_WEB) {
        ctx.lineWidth = F * .3; ctx.strokeStyle = 'rgba(255,255,255,.92)'; draw(true);
        ctx.fillStyle = r.capital ? '#202124' : r.mine ? '#3c4043' : '#70757a'; draw(false);
      } else {
        ctx.lineWidth = F * .3; ctx.strokeStyle = 'rgba(244,236,214,.82)'; draw(true);
        ctx.fillStyle = r.mine ? ATL_INK : 'rgba(60,46,34,.82)'; draw(false);
      }
      placedNames.push({r, box: place.b});
    }
  }
  ctx.restore();
  return placedNames;
}

/* ---------------- lettering on the land and the sea ---------------- */
/* Pieces of the picture that share a key (a state, a country, a sea), each as the cloud of its pixels in picture
   coordinates. `keyOf(label)` gives the key or -1 for none; a piece stops at the edge of its key. */
function atlPieces2(geo, grid, keyOf, step) {
  const {c, s, frame, area} = geo, w = c.w, h = c.h, n = w * h;
  const seen = new Uint8Array(n), q = new Int32Array(n), out = [];
  const px = i => area.x + (c.x0 + ((i % w) + .5) * c.st - frame.x0) * s, py = i => area.y + (c.y0 + (((i / w) | 0) + .5) * c.st - frame.y0) * s;
  const x0 = area.x + 2, y0 = area.y + 2, x1 = area.x + area.w - 2, y1 = area.y + area.h - 2;
  for (let st0 = 0; st0 < n; st0++) {
    if (seen[st0]) continue;
    const key = keyOf(grid[st0]);
    if (key < 0) { seen[st0] = 1; continue; }
    let head = 0, tail = 0;
    q[tail++] = st0; seen[st0] = 1;
    const xs = [], ys = [];
    let k = 0, count = 0;
    while (head < tail) {
      const i = q[head++];
      count++;
      if (k++ % step === 0) {
        const X = px(i), Y = py(i);
        if (X >= x0 && X <= x1 && Y >= y0 && Y <= y1) { xs.push(X); ys.push(Y); }
      }
      const x = i % w;
      if (x > 0 && !seen[i - 1] && keyOf(grid[i - 1]) === key) { seen[i - 1] = 1; q[tail++] = i - 1; }
      if (x < w - 1 && !seen[i + 1] && keyOf(grid[i + 1]) === key) { seen[i + 1] = 1; q[tail++] = i + 1; }
      if (i >= w && !seen[i - w] && keyOf(grid[i - w]) === key) { seen[i - w] = 1; q[tail++] = i - w; }
      if (i < n - w && !seen[i + w] && keyOf(grid[i + w]) === key) { seen[i + w] = 1; q[tail++] = i + w; }
    }
    out.push({key, count, xs, ys});
  }
  return out;
}

/* All the names that go on the land and the sea. `occ` already holds the cities and anything else in the way.
   Each name is placed by atlPlaceName: where the room measured inside its own state, country or sea is enough for it.
   Returns the list of what was placed, for tests. */
function atlLetter(ctx, geo, S, o, occ, figs) {
  const {s, area, frame, own, c} = geo, k = o.k, date = S.date;
  const placed = [];
  const step = c.w * c.h > 700000 ? 3 : c.w * c.h > 250000 ? 2 : 1;
  const clip = [area.x + 6, area.y + 6, area.x + area.w - 6, area.y + area.h - 6];
  const wc = Math.max(c.st * s, 1.15 * k);
  const cellOf = (G, x, y) => {
    const gx = Math.floor(((x - area.x) / s + frame.x0 - c.x0) / c.st), gy = Math.floor(((y - area.y) / s + frame.y0 - c.y0) / c.st);
    return (gx < 0 || gy < 0 || gx >= c.w || gy >= c.h) ? -1 : G[gy * c.w + gx];
  };
  /* the room inside a piece (the pixels `inside` accepts, around the piece's own points) */
  const roomOf = (p, G, inside, wcx) => {
    let bx0 = Infinity, by0 = Infinity, bx1 = -Infinity, by1 = -Infinity;
    for (let i = 0; i < p.xs.length; i++) {
      if (p.xs[i] < bx0) bx0 = p.xs[i]; if (p.xs[i] > bx1) bx1 = p.xs[i];
      if (p.ys[i] < by0) by0 = p.ys[i]; if (p.ys[i] > by1) by1 = p.ys[i];
    }
    if (!(bx1 >= bx0)) return null;
    const pad = (step + 2) * c.st * s + 3 * wc;
    return atlRoom((x, y) => inside(cellOf(G, x, y)), bx0 - pad, by0 - pad, bx1 + pad, by1 + pad, wcx || wc, clip);
  };
  const trs = a => ATL_WEB ? a.map(v => Math.round(v * 750) / 1000) : a;
  const flat = [0, 6, -6, 13, -13, 21, -21, 30, -30, 42, -42, 56, -56, 72, -72, -90];
  const nationKey = l => l > 0 && own[l] === S.index ? 1 : -1;
  const common = {angles: o.world ? flat.slice(0, 9) : flat, bows: [0], tiltW: .55, bowW: 1, trW: .06, occ, soft: o.soft, cands: o.world ? 450 : 0};

  // 1. states: the name along the state, the figure of a layer under it. A name is written only when the State names switch is on;
  //    the figure of the layer shown stays whenever there is one. The windows of the plate ask for the states of the subjects too
  //    (o.stateOwners), and for the figure alone where the name does not fit (o.figFallback).
  for (const {owner: sOwner, figs: sFigs} of (o.stateOwners || [{owner: S.index, figs}])) {
    const ids = new Map();
    const regions = new Int32Array(own.length).fill(-1);
    for (let l = 1; l < own.length; l++) {
      if (own[l] !== sOwner) continue;
      const r = populationRegionOf(l);
      if (!ids.has(r)) ids.set(r, ids.size);
      regions[l] = ids.get(r);
    }
    if (!ids.size) continue;
    const names = [...ids.keys()];
    const pieces = atlPieces2(geo, c.L, l => l > 0 ? regions[l] : -1, step).filter(p => p.xs.length >= (o.small ? 6 : 12));
    const bestOf = new Map();
    for (const p of pieces) { const b = bestOf.get(p.key); if (!b || p.count > b.count) bestOf.set(p.key, p); }
    const order = [...bestOf.values()].sort((a, b) => b.count - a.count);
    for (const p of order) {
      const reg = names[p.key];
      const nm0 = popShowStates ? (populationRegionName(reg) || '').toUpperCase() : '';
      const fig = sFigs ? sFigs.get(reg) : null;
      if (!nm0 && !fig) continue;
      const room = roomOf(p, c.L, l => l > 0 && regions[l] === p.key);
      let done = false;
      for (const nm of nm0 && fig && o.figFallback ? [nm0, ''] : [nm0]) {
        const lines = (nm ? 1 : 0) + (fig ? 1 : 0);
        if (!lines) continue;
        const st = atlTx('state'), figSt = atlTx('figure');
        const emOf = tr => Math.max(nm ? atlTextEm(ctx, nm, st.tpl, tr) : 0, fig ? atlTextEm(ctx, fig, nm ? figSt.tpl : st.tpl, .04) * (nm ? .86 : 1) : 0);
        const res = atlPlaceName(room, {...common, text: emOf, trs: trs([.16, .06, 0]), Fcap: o.Fcap || 24 * k, Fmin: o.Fmin || 7.4 * k, half: lines === 2 ? 1.08 : .62, lines, tiltW: .7});
        if (!res) continue;
        const F = res.F, sh = res.line;
        st.tr = res.tr;
        if (nm && fig) {
          const lenN = atlTextEm(ctx, nm, st.tpl, st.tr) * F, lenF = atlTextEm(ctx, fig, figSt.tpl, figSt.tr) * F * .86, half = Math.max(lenN, lenF) / 2;
          atlDrawSpine(ctx, sh, {F, t0: -lenN / 2, t1: lenN / 2}, nm, st, -F * .42);
          atlDrawSpine(ctx, sh, {F: F * .86, t0: -lenF / 2, t1: lenF / 2}, fig, figSt, F * .6);
          atlMarkSpine(sh, {t0: -half, t1: half}, occ, 2, F);
        } else {
          const text = nm || fig;
          atlDrawSpine(ctx, sh, {F, t0: -res.L / 2, t1: res.L / 2}, text, st, 0);
          atlMarkSpine(sh, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, F);
        }
        placed.push({kind: 'state', text: nm || fig, fig: !!fig, owner: sOwner, F: F / k, deg: res.deg});
        done = true;
        break;
      }
      // a state too small for its figure (in a window, where the land is far from the scale of the main map): the figure is set
      // beside the state's middle instead, over the neighbouring land if need be, wherever nothing else has been written
      if (!done && fig && o.pointFigs) {
        let mx = 0, my = 0;
        for (let i = 0; i < p.xs.length; i++) { mx += p.xs[i]; my += p.ys[i]; }
        mx /= p.xs.length; my /= p.xs.length;
        let cx = mx, cy = my, bd = Infinity;
        for (let i = 0; i < p.xs.length; i++) { const d = (p.xs[i] - mx) ** 2 + (p.ys[i] - my) ** 2; if (d < bd) { bd = d; cx = p.xs[i]; cy = p.ys[i]; } }
        const st = atlTx('figure'), F = o.pointF || 6.6 * k, len = atlTextEm(ctx, fig, st.tpl, st.tr) * F;
        const dx = len / 2 + F * .3, dy = F * 1.05;
        let bx0 = Infinity, by0 = Infinity, bx1 = -Infinity, by1 = -Infinity;
        for (let i = 0; i < p.xs.length; i++) { bx0 = Math.min(bx0, p.xs[i]); bx1 = Math.max(bx1, p.xs[i]); by0 = Math.min(by0, p.ys[i]); by1 = Math.max(by1, p.ys[i]); }
        // a state smaller than its figure keeps its own colour visible: the figure goes at its side, not on top of it
        const tiny = bx1 - bx0 < len * .7 || by1 - by0 < F * 1.1;
        const mxc = (bx0 + bx1) / 2, myc = (by0 + by1) / 2, sx = (bx1 - bx0) / 2 + len / 2 + F * .3, sy = (by1 - by0) / 2 + F * .75;
        const tries = tiny
          ? [[mxc + sx - cx, myc - F * .2 - cy], [mxc - sx - cx, myc - F * .2 - cy], [mxc - cx, myc - sy - cy], [mxc - cx, myc + sy - cy], [mxc + sx - cx, myc + F * .9 - cy], [mxc - sx - cx, myc + F * .9 - cy]]
          : [[0, 0], [0, -dy], [0, dy], [dx, 0], [-dx, 0], [dx, -dy], [-dx, dy], [dx, dy], [-dx, -dy]];
        for (const [ox, oy] of tries) {
          const x = cx + ox, y = cy + oy;
          if (x - len / 2 < clip[0] || x + len / 2 > clip[2] || y - F * .6 < clip[1] || y + F * .6 > clip[3]) continue;
          if (occ.hit(x - len / 2 - F * .15, y - F * .62, x + len / 2 + F * .15, y + F * .62)) continue;
          const sh = {at: (t, off) => [x + t, y + (off || 0)]};
          atlDrawSpine(ctx, sh, {F, t0: -len / 2, t1: len / 2}, fig, st, 0);
          atlMarkSpine(sh, {t0: -len / 2, t1: len / 2}, occ, 1, F);
          placed.push({kind: 'state', text: fig, fig: true, owner: sOwner, F: F / k, deg: 0, point: true});
          break;
        }
      }
    }
  }
  if (o.onlyStates) return placed;

  // 2. the country itself, spaced across its biggest piece (only with the Country name switch on)
  if (popShowCountryName && !o.world) {
    const pieces = atlPieces2(geo, c.L, l => nationKey(l), step).filter(p => p.xs.length >= 20);
    pieces.sort((a, b) => b.count - a.count);
    const p = pieces[0];
    if (p) {
      const room = roomOf(p, c.L, l => nationKey(l) === 1), text = atlCase(nameOf(S.tag, date));
      const st = atlTx('nation');
      // the header already names the country: on the map it is lettered only where there is open land for it at a size worth reading
      const res = atlPlaceName(room, {...common, text: tr => atlTextEm(ctx, text, st.tpl, tr), trs: trs([.34, .2, .08]), Fcap: 52 * k, Fmin: 22 * k, half: .6, bows: [0, .05, -.05, .1, -.1], bowW: .5, trW: .12});
      if (res) {
        st.tr = res.tr;
        atlDrawSpine(ctx, res.line, {F: res.F, t0: -res.L / 2, t1: res.L / 2}, text, st, 0);
        atlMarkSpine(res.line, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, res.F);
        placed.push({kind: 'nation', text, F: res.F / k, deg: res.deg});
      }
    }
  }

  // 3. the neighbours and the nation's subjects, in plainer capitals
  if (mapShowNames) {
    const areaPx = c.w * c.h;
    const pieces = atlPieces2(geo, c.L, l => l > 0 && own[l] >= 0 && own[l] !== S.index ? own[l] : -1, step)
      .filter(p => p.xs.length >= 30 && p.count > areaPx * (o.nameArea || .0035));
    const bestOf = new Map();
    for (const p of pieces) { const b = bestOf.get(p.key); if (!b || p.count > b.count) bestOf.set(p.key, p); }
    for (const p of [...bestOf.values()].sort((a, b) => b.count - a.count)) {
      const tag = MAP.tags[p.key];
      if (!tag) continue;
      const text = atlCase(nameOf(tag, date));
      const sub = S.subj.has(p.key);
      const st = atlTx('neighbour', sub);
      const room = roomOf(p, c.L, l => l > 0 && own[l] === p.key);
      // on a map of the whole world a country's name carries its figure for the layer shown, when there is room for both
      const cfig = o.countryFigs ? o.countryFigs.get(p.key) : null;
      for (const fg of cfig ? [cfig, null] : [null]) {
        const figSt = atlTx('figure');
        const emOf = tr => Math.max(atlTextEm(ctx, text, st.tpl, tr), fg ? atlTextEm(ctx, fg, figSt.tpl, .04) * .86 : 0);
        const res = atlPlaceName(room, {...common, text: emOf, trs: trs([.26, .12, 0]), Fcap: o.nCap || 30 * k, Fmin: o.nMin || 7 * k, half: fg ? 1.08 : .6, lines: fg ? 2 : 1, bows: [0, .04, -.04], bowW: 1});
        if (!res) continue;
        st.tr = res.tr;
        if (fg) {
          const F = res.F, lenN = atlTextEm(ctx, text, st.tpl, st.tr) * F, lenF = atlTextEm(ctx, fg, figSt.tpl, figSt.tr) * F * .86, half = Math.max(lenN, lenF) / 2;
          atlDrawSpine(ctx, res.line, {F, t0: -lenN / 2, t1: lenN / 2}, text, st, -F * .42);
          atlDrawSpine(ctx, res.line, {F: F * .86, t0: -lenF / 2, t1: lenF / 2}, fg, figSt, F * .6);
          atlMarkSpine(res.line, {t0: -half, t1: half}, occ, 2, F);
        } else {
          atlDrawSpine(ctx, res.line, {F: res.F, t0: -res.L / 2, t1: res.L / 2}, text, st, 0);
          atlMarkSpine(res.line, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, res.F);
        }
        placed.push({kind: 'neighbour', text, fig: !!fg, F: res.F / k, deg: res.deg, owner: p.key});
        break;
      }
    }

  }

  // 4. seas, lakes and straits, in blue italics inside their own water (the Seas switch)
  if (popShowSeas) {
    const seaTop = atlSeaFlags();
    const seaKey = l => (l > 0 && l < seaTop.length && seaTop[l]) ? l : -1;
    const sea = atlPieces2(geo, c.raw, seaKey, step).filter(p => p.xs.length >= 16);
    const bestSea = new Map();
    for (const p of sea) { const b = bestSea.get(p.key); if (!b || p.count > b.count) bestSea.set(p.key, p); }
    let seaNamed = 0;
    for (const p of [...bestSea.values()].sort((a, b) => b.count - a.count)) {
      if (seaNamed >= (o.seaMax || 9)) break;
      const name = mapProvinceName(p.key, date);
      if (!name || /^Province\b/.test(name)) continue;
      const st = atlTx('sea');
      const room = roomOf(p, c.raw, l => l === p.key, o.seaWc ? wc * o.seaWc : 0);
      const res = atlPlaceName(room, {...common, text: tr => atlTextEm(ctx, name, st.tpl, tr), trs: trs([.2, .1, 0]), Fcap: o.seaCap || 17 * k, Fmin: 8 * k, half: .62, bows: [0, .06, -.06, .12, -.12], bowW: .6, tiltW: .3});
      if (!res) continue;
      st.tr = res.tr;
      atlDrawSpine(ctx, res.line, {F: res.F, t0: -res.L / 2, t1: res.L / 2}, name, st, 0);
      atlMarkSpine(res.line, {t0: -res.L / 2, t1: res.L / 2}, occ, 1, res.F);
      seaNamed++;
      placed.push({kind: 'sea', text: name, F: res.F / k, deg: res.deg});
    }
  }
  return placed;
}

/* ======================================================================================================
   Atlas plate, part 5: two looks.
   The atlas (aged paper, serif lettering, shore lines, a frame) is the plate. The web look draws the same ground, names and symbols
   the way an online map does: flat water and land, sans-serif names with white halos, thin grey railways, purple dashed
   boundaries, an information card laid on the map. Which one is drawn is read once, at the start of an export.
   ====================================================================================================== */
let ATL_WEB = false;
/* how big the cities and the railways are drawn, against the size they had at first (1): both looks draw them lighter now */
let ATL_SYM = .72;
const ATL_WEBFONT = "Roboto,'Segoe UI','Helvetica Neue',Arial,'Liberation Sans',sans-serif";
const ATL_LOOKS = {
  atlas: {PAPER: ATL_PAPER, SEA: ATL_SEA, UNOWNED: ATL_UNOWNED, QUIET: ATL_QUIET, NODATA: ATL_NODATA, HILITE: ATL_HILITE, SERIF: ATL_SERIF, ITALIC: ATL_ITALIC, INK: ATL_INK, SYM: .72},
  web: {PAPER: [242, 239, 233], SEA: [170, 211, 223], UNOWNED: [231, 228, 220], QUIET: [238, 235, 229], NODATA: [228, 225, 217], HILITE: [255, 214, 102], SERIF: ATL_WEBFONT, ITALIC: ATL_WEBFONT, INK: '#3c4043', SYM: .72}
};
function atlUseLook(web) {
  const L = ATL_LOOKS[web ? 'web' : 'atlas'];
  ATL_WEB = !!web;
  ATL_PAPER = L.PAPER; ATL_SEA = L.SEA; ATL_UNOWNED = L.UNOWNED; ATL_QUIET = L.QUIET; ATL_NODATA = L.NODATA; ATL_HILITE = L.HILITE;
  ATL_SERIF = L.SERIF; ATL_ITALIC = L.ITALIC; ATL_INK = L.INK; ATL_SYM = L.SYM;
}
/* the pale of a symbol's centre and of the lettering's halo */
/* a muted line or small print: brown ink on the atlas, grey on the web look */
const atlTone = (c, a) => ATL_WEB ? 'rgba(95,99,104,' + a + ')' : c;
const atlCase = t => ATL_WEB ? t : t.toUpperCase();
const atlPale = () => ATL_WEB ? '#ffffff' : 'rgba(250,244,226,.95)';

/* How each kind of name is lettered: {font with {} for the size, letter spacing in em, fill, halo}. */
function atlTx(kind, sub) {
  if (!ATL_WEB) {
    switch (kind) {
      case 'state': return {tpl: '600 {}px ' + ATL_SERIF, tr: .16, fill: 'rgba(52,34,22,.82)', halo: 'rgba(244,236,214,.55)'};
      case 'figure': return {tpl: '500 {}px ' + ATL_SERIF, tr: .04, fill: 'rgba(34,22,12,.95)', halo: 'rgba(244,236,214,.7)'};
      case 'nation': return {tpl: '700 {}px ' + ATL_SERIF, tr: .34, fill: 'rgba(40,24,14,.82)', halo: 'rgba(244,236,214,.45)'};
      case 'neighbour': return {tpl: '600 {}px ' + ATL_SERIF, tr: .26, fill: sub ? 'rgba(58,38,24,.74)' : 'rgba(70,56,44,.6)', halo: 'rgba(244,236,214,.4)', haloK: .14};
      case 'sea': return {tpl: 'italic 500 {}px ' + ATL_ITALIC, tr: .2, fill: 'rgba(52,98,124,.82)', halo: 'rgba(206,226,232,.45)'};
    }
  }
  switch (kind) {
    case 'state': return {tpl: '500 {}px ' + ATL_SERIF, tr: .12, fill: 'rgba(95,99,104,.95)', halo: 'rgba(255,255,255,.9)'};
    case 'figure': return {tpl: '500 {}px ' + ATL_SERIF, tr: .02, fill: 'rgba(32,33,36,.95)', halo: 'rgba(255,255,255,.9)'};
    case 'nation': return {tpl: '700 {}px ' + ATL_SERIF, tr: .3, fill: 'rgba(60,64,67,.78)', halo: 'rgba(255,255,255,.7)'};
    case 'neighbour': return {tpl: '500 {}px ' + ATL_SERIF, tr: .22, fill: sub ? 'rgba(80,84,88,.9)' : 'rgba(112,117,122,.9)', halo: 'rgba(255,255,255,.85)'};
    case 'sea': return {tpl: 'italic 400 {}px ' + ATL_ITALIC, tr: .16, fill: 'rgba(66,122,156,.95)', halo: 'rgba(170,211,223,.9)'};
  }
}

/* A rounded rectangle path (arcTo, so that older browsers draw it too). */
function atlRR(g, x, y, w, h, r) {
  r = Math.min(r, w / 2, h / 2);
  g.beginPath(); g.moveTo(x + r, y);
  g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r);
  g.closePath();
}
/* A white card with a soft shadow. */
function atlCard(g, x, y, w, h, k, r) {
  g.save();
  g.shadowColor = 'rgba(60,64,67,.32)'; g.shadowBlur = 7 * k; g.shadowOffsetY = 1.6 * k;
  g.fillStyle = '#fff'; atlRR(g, x, y, w, h, (r === undefined ? 8 : r) * k); g.fill();
  g.restore();
}

/* The title and the facts under it, as the header and the information card both say them. */
function atlHeadBits(S) {
  const d = S.date.split('.').map(Number), when = `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
  const er = econData(S.date).byTag.get(S.tag);
  const bits = [`As of ${when}`];
  if (er && er.pop) bits.push((er.pop * ECON_PEOPLE).toLocaleString('en-US') + ' inhabitants');
  if (populationRegion) bits.push(populationRegionName(populationRegion));
  if (S.P) bits.push('shaded by ' + S.P.def.label.toLowerCase().replace(/\bgdp\b/g, 'GDP'));
  return {title: nameOf(S.tag, S.date), bits};
}

/* What the web look lays on the map: an information card (top left), a compass button and zoom buttons (bottom right) and the
   attribution (the bottom edge). Sizes in CSS pixels; `g` only measures. The rectangles are what lettering keeps off. */
function atlWebCards(g, S, k, cssW, cssH, hasFlag, flip) {
  const hb = atlHeadBits(S), pad = 12, fw = hasFlag ? 54 : 0, ph = 14;
  const sub = hb.bits.join('   ·   ');
  const room = cssW * .62 - 2 * ph - (fw ? fw + 12 : 0);
  let ts = 22;
  g.save();
  g.font = atlFace('700 {}px ' + ATL_SERIF, 100); const t100 = g.measureText(hb.title).width / 100;
  while (t100 * ts > room && ts > 13) ts -= 1;
  g.font = atlFace('400 {}px ' + ATL_SERIF, 100); const s100 = g.measureText(sub).width / 100;
  let ss = 12.5;
  while (s100 * ss > room && ss > 9) ss -= .5;
  const att = 'Victoria II campaign returns  ·  boundaries and names as they stand in the save';
  g.font = atlFace('400 {}px ' + ATL_SERIF, 100); const a100 = g.measureText(att).width / 100;
  g.restore();
  const textW = Math.max(t100 * ts, s100 * ss);
  const iw = 2 * ph + (fw ? fw + 12 : 0) + textW;
  const info = {x: flip ? cssW - pad - iw : pad, y: pad, w: iw, h: 64};
  const attrW = a100 * 10 + 14, attr = {x: flip ? 0 : cssW - attrW, y: cssH - 17, w: attrW, h: 17};
  const bw = 40, bx = flip ? pad : cssW - pad - bw;
  const zoom = {x: bx, y: attr.y - 12 - 2 * bw, w: bw, h: 2 * bw};
  const compass = {x: bx, y: zoom.y - 12 - bw, w: bw, h: bw};
  return {info, attr, zoom, compass, title: hb.title, sub, ts, ss, fw, ph, att, rects: [info, attr, zoom, compass]};
}
/* ... and draws them. `flag` is the flag image or null. */
function atlWebDraw(g, c, k, flag) {
  const css = v => v * k;
  atlCard(g, css(c.info.x), css(c.info.y), css(c.info.w), css(c.info.h), k);
  let tx = c.info.x + c.ph;
  if (c.fw && flag) {
    const fh = c.fw * 2 / 3, fy = c.info.y + (c.info.h - fh) / 2;
    g.drawImage(flag, css(tx), css(fy), css(c.fw), css(fh));
    g.strokeStyle = 'rgba(0,0,0,.28)'; g.lineWidth = .8 * k; g.strokeRect(css(tx), css(fy), css(c.fw), css(fh));
    tx += c.fw + 12;
  }
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  g.font = atlFace('700 {}px ' + ATL_SERIF, c.ts * k); g.fillStyle = '#202124'; g.fillText(c.title, css(tx), css(c.info.y + 29));
  g.font = atlFace('400 {}px ' + ATL_SERIF, c.ss * k); g.fillStyle = '#5f6368'; g.fillText(c.sub, css(tx), css(c.info.y + 49));
  // compass button: a needle, red towards the north
  const cb = c.compass, ccx = css(cb.x + cb.w / 2), ccy = css(cb.y + cb.h / 2);
  g.save(); g.shadowColor = 'rgba(60,64,67,.32)'; g.shadowBlur = 7 * k; g.shadowOffsetY = 1.6 * k;
  g.fillStyle = '#fff'; g.beginPath(); g.arc(ccx, ccy, css(cb.w / 2), 0, Math.PI * 2); g.fill(); g.restore();
  g.fillStyle = '#d93025'; g.beginPath(); g.moveTo(ccx, ccy - 12 * k); g.lineTo(ccx + 5 * k, ccy); g.lineTo(ccx - 5 * k, ccy); g.closePath(); g.fill();
  g.fillStyle = '#9aa0a6'; g.beginPath(); g.moveTo(ccx, ccy + 12 * k); g.lineTo(ccx + 5 * k, ccy); g.lineTo(ccx - 5 * k, ccy); g.closePath(); g.fill();
  // zoom buttons
  const z = c.zoom;
  atlCard(g, css(z.x), css(z.y), css(z.w), css(z.h), k, 8);
  g.strokeStyle = '#e8eaed'; g.lineWidth = 1 * k; g.beginPath(); g.moveTo(css(z.x + 6), css(z.y + z.h / 2)); g.lineTo(css(z.x + z.w - 6), css(z.y + z.h / 2)); g.stroke();
  g.strokeStyle = '#5f6368'; g.lineWidth = 1.8 * k; g.lineCap = 'butt';
  const px = css(z.x + z.w / 2), py1 = css(z.y + z.h / 4), py2 = css(z.y + 3 * z.h / 4), a = 7 * k;
  g.beginPath(); g.moveTo(px - a, py1); g.lineTo(px + a, py1); g.moveTo(px, py1 - a); g.lineTo(px, py1 + a); g.moveTo(px - a, py2); g.lineTo(px + a, py2); g.stroke();
  // attribution, as the corner of a web map has it
  const at = c.attr;
  g.fillStyle = 'rgba(255,255,255,.78)'; g.fillRect(css(at.x), css(at.y), css(at.w), css(at.h));
  g.font = atlFace('400 {}px ' + ATL_SERIF, 10 * k); g.fillStyle = '#5f6368'; g.textBaseline = 'middle'; g.textAlign = 'right';
  g.fillText(c.att, css(at.x + at.w - 7), css(at.y + at.h / 2 + .5));
}

/* The page of the web look: the map as it is, and under it a white panel with the windows, the key and the vote. */
function atlWebPage(o) {
  const {mapCv, W, H, k, cssW, S, plan, stripRects, layerKey, sub, cityNames, rails, geo, lettered, cornerRects} = o;
  const pad = 16, keyH = atlKey(null, {layer: layerKey, k, items: []});
  const voteData = popShowVote && typeof elPlateData === 'function' ? elPlateData(S.tag, S.date) : null;
  const voteH = voteData ? elPanel(null, {k}) + 14 : 0;
  const stripH = stripRects.length ? plan.ih + 16 : 0;
  const footH = 12 + stripH + keyH + 8 + voteH + 10;
  const out = document.createElement('canvas');
  out.width = W; out.height = H + Math.round(footH * k);
  const g = out.getContext('2d');
  g.fillStyle = '#fff'; g.fillRect(0, 0, out.width, out.height);
  g.drawImage(mapCv, 0, 0);
  g.fillStyle = 'rgba(60,64,67,.22)'; g.fillRect(0, H, W, Math.max(1, Math.round(k)));
  if (stripRects.length) {
    const n = stripRects.length, rowW = (n * plan.iw + (n - 1) * plan.between) * k;
    stripRects.forEach(r => { r.x = (W - rowW) / 2 + r.i * (plan.iw + plan.between) * k; r.y = H + 12 * k; atlDrawInset(g, r, S, k); });
  }
  const ky = H + (12 + stripH) * k, items = atlKeyItems(S, sub, cityNames, rails, geo);
  atlKey(g, {x: pad * k, y: ky, w: (cssW - 2 * pad) * k, k, items, layer: layerKey});
  if (voteData) {
    const vy = ky + (keyH + 8) * k;
    g.fillStyle = '#e8eaed'; g.fillRect(pad * k, vy, (cssW - 2 * pad) * k, Math.max(1, Math.round(k)));
    elPanel(g, {x: pad * k, y: vy + 6 * k, w: (cssW - 2 * pad) * k, k, data: voteData});
  }
  out.__atlas = {vote: !!voteData, rails: rails.length, cities: cityNames.length, labels: lettered.length, lettered, st: geo.st, strip: stripRects.length, corner: cornerRects.length, web: true};
  return out;
}

/* ======================================================================================================
   Atlas plate, part 4: the page. A plate with a header, a graduated neatline, insets, a compass, a key and aged paper,
   and the one function the Export button calls.
   ====================================================================================================== */
function atlRand(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

/* Anything smooth (a gradient, a stain) is computed on a coarse grid and stretched. A gradient drawn at full size is dithered
   by the browser pixel by pixel, which makes a picture that will not compress; stretched from a grid it stays smooth.
   `fn(x, y)` gives [r, g, b] multipliers (0..1) at a point of the picture; the layer is multiplied over what is drawn. */
function atlSmoothLayer(g, W, H, div, fn) {
  const c = document.createElement('canvas');
  c.width = Math.ceil(W / div) + 1; c.height = Math.ceil(H / div) + 1;
  const cg = c.getContext('2d'), im = cg.createImageData(c.width, c.height), d = im.data;
  for (let y = 0; y < c.height; y++) for (let x = 0; x < c.width; x++) {
    const m = fn((x + .5) * div, (y + .5) * div), o = (y * c.width + x) * 4;
    d[o] = Math.round(255 * m[0]); d[o + 1] = Math.round(255 * m[1]); d[o + 2] = Math.round(255 * m[2]); d[o + 3] = 255;
  }
  cg.putImageData(im, 0, 0);
  g.save();
  g.globalCompositeOperation = 'multiply';
  g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
  g.drawImage(c, 0, 0, c.width * div, c.height * div);
  g.restore();
}
/* Paper: mottled, with fibres, a little darker and browner towards the edges. Multiplied over everything. */
function atlPaper(g, W, H, k) {
  const rnd = atlRand(20240611);
  const off = (typeof window !== 'undefined' && window.__atlOff) || '';
  if (!off.includes('mottle')) {
    const blobs = [];
    for (let i = 0; i < 46; i++) blobs.push({x: rnd() * W, y: rnd() * H, r: (60 + rnd() * 240) * k, a: .03 + rnd() * .07 * (rnd() < .3 ? -.6 : 1)});
    const cx = W / 2, cy = H / 2, r0 = Math.min(W, H) * .38, r1 = Math.hypot(W, H) * .56;
    atlSmoothLayer(g, W, H, Math.max(4, Math.round(8 * k / 3.2)), (x, y) => {
      let dk = 0;
      for (const b of blobs) { const q = ((x - b.x) * (x - b.x) + (y - b.y) * (y - b.y)) / (2 * b.r * b.r); if (q < 6) dk += b.a * Math.exp(-q); }
      const v = Math.max(0, Math.min(1, (Math.hypot(x - cx, y - cy) - r0) / (r1 - r0)));
      dk += v * v * (3 - 2 * v) * .42;
      dk = Math.max(-.05, dk);
      return [1 - dk * .16, 1 - dk * .24, 1 - dk * .36];
    });
  }
  g.save();
  g.globalCompositeOperation = 'multiply';
  // grain: coarse specks of a few shades
  const mode = (typeof window !== 'undefined' && window.__atlGrain) || 'blocks';
  if (mode !== 'none') {
    const n = 120, tile = document.createElement('canvas'); tile.width = tile.height = n;
    const tg = tile.getContext('2d'), im = tg.createImageData(n, n), d = im.data;
    for (let i = 0; i < n * n; i++) {
      const v = [249, 253, 255, 255][(rnd() * 4) | 0];
      d[i * 4] = v; d[i * 4 + 1] = v - 2; d[i * 4 + 2] = v - 6; d[i * 4 + 3] = 255;
    }
    tg.putImageData(im, 0, 0);
    const cell = Math.max(2, Math.min(4, Math.round(k * .95)));
    const big = document.createElement('canvas'); big.width = big.height = n * cell;
    const bg = big.getContext('2d'); bg.imageSmoothingEnabled = false; bg.drawImage(tile, 0, 0, big.width, big.height);
    g.globalAlpha = .5; g.fillStyle = g.createPattern(big, 'repeat'); g.fillRect(0, 0, W, H);
    g.globalAlpha = 1;
  }
  // fibres
  g.strokeStyle = 'rgba(150,120,80,.07)'; g.lineWidth = .7 * k;
  for (let i = 0; i < (off.includes('fibre') ? 0 : 520); i++) {
    const x = rnd() * W, y = rnd() * H, a = rnd() * Math.PI * 2, l = (6 + rnd() * 22) * k;
    g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.cos(a + .6) * l * .5, y + Math.sin(a + .6) * l * .5, x + Math.cos(a) * l, y + Math.sin(a) * l); g.stroke();
  }
  g.restore();
}

/* The neatline: a band all round the map, alternately black and paper in equal blocks, ruled inside and out, and a plain
   rule a little further out. */
function atlNeatline(g, a, k) {
  const bw = 10 * k, x0 = a.x - bw, y0 = a.y - bw, x1 = a.x + a.w + bw, y1 = a.y + a.h + bw;
  g.save();
  g.fillStyle = 'rgba(244,236,214,.96)';
  g.fillRect(x0, y0, x1 - x0, bw); g.fillRect(x0, a.y + a.h, x1 - x0, bw); g.fillRect(x0, a.y, bw, a.h); g.fillRect(a.x + a.w, a.y, bw, a.h);
  const nx = Math.max(6, Math.round(a.w / (46 * k))), ny = Math.max(4, Math.round(a.h / (46 * k)));
  g.fillStyle = ATL_INK;
  for (let i = 0; i < nx; i += 2) {
    const bx = a.x + a.w * i / nx, bwid = a.w / nx;
    g.fillRect(bx, y0, bwid, bw); g.fillRect(bx, a.y + a.h, bwid, bw);
  }
  for (let j = 0; j < ny; j += 2) {
    const by = a.y + a.h * j / ny, bh = a.h / ny;
    g.fillRect(x0, by, bw, bh); g.fillRect(a.x + a.w, by, bw, bh);
  }
  g.strokeStyle = ATL_INK; g.lineWidth = 1.4 * k;
  g.strokeRect(a.x, a.y, a.w, a.h);
  g.strokeRect(x0, y0, x1 - x0, y1 - y0);
  g.lineWidth = .7 * k; g.strokeRect(x0 - 5 * k, y0 - 5 * k, x1 - x0 + 10 * k, y1 - y0 + 10 * k);
  g.lineWidth = 2.6 * k; g.strokeRect(x0 - 11 * k, y0 - 11 * k, x1 - x0 + 22 * k, y1 - y0 + 22 * k);
  g.restore();
}

function atlCompass(g, cx, cy, r, k) {
  g.save(); g.translate(cx, cy);
  g.beginPath(); g.arc(0, 0, r * 1.36, 0, Math.PI * 2); g.fillStyle = 'rgba(244,236,214,.62)'; g.fill();
  g.strokeStyle = ATL_INK; g.lineWidth = 1.5 * k; g.beginPath(); g.arc(0, 0, r * 1.14, 0, Math.PI * 2); g.stroke();
  g.lineWidth = .8 * k; g.beginPath(); g.arc(0, 0, r * 1.02, 0, Math.PI * 2); g.stroke();
  g.lineWidth = .8 * k;
  for (let i = 0; i < 32; i++) {
    const a = i * Math.PI / 16, l = i % 4 === 0 ? 1.02 : i % 2 === 0 ? 1.07 : 1.1;
    g.beginPath(); g.moveTo(Math.sin(a) * r * l, -Math.cos(a) * r * l); g.lineTo(Math.sin(a) * r * 1.14, -Math.cos(a) * r * 1.14); g.stroke();
  }
  for (let i = 0; i < 8; i++) {
    const card = i % 2 === 0, L = card ? r : r * .62, w = L * (card ? .2 : .16), a = i * Math.PI / 4;
    g.save(); g.rotate(a);
    g.beginPath(); g.moveTo(0, 0); g.lineTo(w, -L * .24); g.lineTo(0, -L); g.closePath(); g.fillStyle = ATL_INK; g.fill();
    g.beginPath(); g.moveTo(0, 0); g.lineTo(-w, -L * .24); g.lineTo(0, -L); g.closePath(); g.fillStyle = 'rgba(250,244,226,.96)'; g.fill();
    g.lineWidth = .9 * k; g.strokeStyle = ATL_INK; g.stroke();
    g.restore();
  }
  g.beginPath(); g.arc(0, 0, r * .09, 0, Math.PI * 2); g.fillStyle = ATL_INK; g.fill();
  g.font = atlFace('700 {}px ' + ATL_SERIF, r * .52); g.textAlign = 'center'; g.textBaseline = 'middle';
  g.lineJoin = 'round'; g.lineWidth = r * .14; g.strokeStyle = 'rgba(244,236,214,.9)'; g.strokeText('N', 0, -r * 1.6);
  g.fillStyle = ATL_INK; g.fillText('N', 0, -r * 1.6);
  g.restore();
}

/* How much of the country's own land (and its subjects') lies in a rectangle of the picture: the compass and the insets
   go where it is least. */
function atlCover(geo, S, rect) {
  const {c, s, frame, area} = geo;
  let n = 0;
  const step = Math.max(1, Math.round(6 / s));
  const mx0 = frame.x0 + (rect.x - area.x) / s, my0 = frame.y0 + (rect.y - area.y) / s, mx1 = mx0 + rect.w / s, my1 = my0 + rect.h / s;
  for (let y = Math.floor(my0); y < my1; y += step) {
    for (let x = Math.floor(mx0); x < mx1; x += step) {
      const i = Math.floor((y - c.y0) / c.st) * c.w + Math.floor((x - c.x0) / c.st);
      if (x < c.x0 || y < c.y0 || i < 0 || i >= c.L.length) continue;
      const l = c.L[i];
      if (l > 0) { const o = S.owners.get(l); if (o === S.index || S.subj.has(o)) n++; }
    }
  }
  return n;
}

/* The same for any land at all. */
function atlLand(geo, rect) {
  const {c, s, frame, area} = geo;
  let n = 0;
  const step = Math.max(1, Math.round(6 / s));
  const mx0 = frame.x0 + (rect.x - area.x) / s, my0 = frame.y0 + (rect.y - area.y) / s, mx1 = mx0 + rect.w / s, my1 = my0 + rect.h / s;
  for (let y = Math.floor(my0); y < my1; y += step) {
    for (let x = Math.floor(mx0); x < mx1; x += step) {
      const i = Math.floor((y - c.y0) / c.st) * c.w + Math.floor((x - c.x0) / c.st);
      if (x < c.x0 || y < c.y0 || i < 0 || i >= c.L.length) continue;
      if (c.L[i] > 0) n++;
    }
  }
  return n;
}
/* The windows of the plate for the country's far land: which parts, in which order, and where. Mirrors the choices of the
   screen map (parts near each other share a window, the most populous win when there is not room for all). */
function atlInsetPlan(S, frame, cssW, cssH) {
  const d = mapProvinceData(S.date), sources = [];
  const box = populationBounds.get(S.index);
  if (box) for (const part of box.parts) sources.push({owner: S.index, part});
  for (const sIdx of S.subj.keys()) { const sb = populationBounds.get(sIdx); if (sb) for (const part of sb.parts) sources.push({owner: sIdx, part}); }
  const fx1 = frame.x0 + frame.width, fy1 = frame.y0 + frame.height, items = [];
  for (const {owner, part} of sources) {
    if (part.x1 >= frame.x0 && part.x0 <= fx1 && part.y1 >= frame.y0 && part.y0 <= fy1) continue;
    let pop = 0;
    if (d) for (const p of part.provinces) { const j = d.at.get(p); if (j !== undefined) pop += d.size[j]; }
    if (!pop && part.area < 24) continue;
    items.push({owner, part, pop: pop || part.area * .001, box: {x0: part.x0, x1: part.x1, y0: part.y0, y1: part.y1}});
  }
  if (!items.length) return null;
  items.sort((a, b) => b.pop - a.pop);
  const near = MAP.w * .045, span = MAP.w * .2, clusters = [];
  const gap = (a, b) => Math.hypot(Math.max(0, a.x0 - b.x1, b.x0 - a.x1), Math.max(0, a.y0 - b.y1, b.y0 - a.y1));
  for (const it of items) {
    let home = null;
    for (const c of clusters) {
      if (gap(c.box, it.box) >= near) continue;
      const m = {x0: Math.min(c.box.x0, it.box.x0), x1: Math.max(c.box.x1, it.box.x1), y0: Math.min(c.box.y0, it.box.y0), y1: Math.max(c.box.y1, it.box.y1)};
      if (m.x1 - m.x0 > span || m.y1 - m.y0 > span * .6) continue;
      home = c; c.box = m; break;
    }
    if (!home) { home = {box: {...it.box}, items: [], pop: 0}; clusters.push(home); }
    home.items.push(it); home.pop += it.pop;
  }
  clusters.sort((a, b) => b.pop - a.pop);
  const iw = Math.min(cssW * .18, 190), ih = iw / POP_INSET_ASPECT, pad = 12, between = 10;
  const fit = Math.max(1, Math.min(4, Math.floor((cssW - 2 * pad + between) / (iw + between))));
  const shown = clusters.slice(0, fit);
  const labelOf = c => {
    const by = new Map();
    for (const it of c.items) {
      let key, label;
      if (it.owner === S.index) {
        let best = null, most = -1;
        for (const p of it.part.provinces) { const j = d && d.at.get(p), w = j === undefined || !d ? 0 : d.size[j]; if (w > most) { most = w; best = p; } }
        const r = best === null ? '' : populationRegionOf(best);
        key = 'r' + r; label = r ? populationRegionName(r) : nameOf(S.tag, S.date);
      } else { key = 'o' + it.owner; label = nameOf(MAP.tags[it.owner], S.date); }
      const e = by.get(key) || {label, w: 0}; e.w += it.pop; by.set(key, e);
    }
    const rows = [...by.values()].sort((a, b) => b.w - a.w);
    return rows[0].label + (rows.length > 1 ? ' & others' : '');
  };
  // two windows never carry one caption: the second one is named for its own largest place
  const used = new Set();
  const placeOf = c => {
    let best = null, most = -1;
    for (const it of c.items) for (const p of it.part.provinces) { const j = d && d.at.get(p), w = j === undefined || !d ? 0 : d.size[j]; if (w > most) { most = w; best = p; } }
    return best === null ? null : mapProvinceName(best, S.date);
  };
  return {iw, ih, pad, between, shown: shown.map(c => {
    let label = labelOf(c);
    if (used.has(label)) { const own = placeOf(c); if (own && !used.has(own)) label = own; }
    used.add(label);
    return {box: c.box, label, owners: [...new Set(c.items.map(it => it.owner))]};
  })};
}

/* The key under the map: the symbols in use, and the page's own key for a statistic when one is on. Returns its height
   in CSS pixels; with `g` null it only measures. */
function atlKey(g, o) {
  const {x, y, w, k, items, layer} = o;
  const rowH = 16;
  let h = 40;
  const rows = layer && layer.rows ? layer.rows.length : 0;
  const cols = rows > 9 ? 3 : rows > 4 ? 2 : 1;
  const layerH = layer ? (layer.bar ? 62 : 26 + Math.ceil(rows / cols) * rowH) : 0;
  h = Math.max(h, layerH + 8);
  if (!g) return h;
  g.save();
  g.textBaseline = 'middle'; g.textAlign = 'left';
  const symW = layer ? w * .62 : w;
  let cx = x + 6 * k, cy = y + 20 * k;
  const label = (t, px) => { g.font = atlFace('500 {}px ' + ATL_SERIF, 11.5 * k); g.fillStyle = ATL_INK; g.fillText(t, px, cy + .5 * k); return px + g.measureText(t).width; };
  let first = true;
  for (const it of items) {
    const need = 40 * k + atlEm(g, it.text, '500 {}px ' + ATL_SERIF) * 11.5 * k + 16 * k;
    if (cx + need > x + symW) { cx = x + 6 * k; cy += 18 * k; }
    it.draw(g, cx, cy, k);
    cx = label(it.text, cx + 36 * k) + 18 * k;
    first = false;
  }
  if (layer) {
    const lx = x + w * .64, lw = w * .36 - 6 * k;
    g.font = atlFace('600 {}px ' + ATL_SERIF, 12 * k); g.fillStyle = ATL_INK; g.textAlign = 'left';
    g.fillText(layer.name, lx, y + 14 * k);
    if (layer.bar) {
      const gr = g.createLinearGradient(lx, 0, lx + lw, 0);
      for (const [p, c] of layer.bar) gr.addColorStop(p, c);
      g.fillStyle = gr; g.fillRect(lx, y + 26 * k, lw, 12 * k);
      g.strokeStyle = ATL_INK; g.lineWidth = .8 * k; g.strokeRect(lx, y + 26 * k, lw, 12 * k);
      g.font = atlFace('500 {}px ' + ATL_SERIF, 10.5 * k);
      if (layer.ends[0]) { g.textAlign = 'left'; g.fillText(layer.ends[0], lx, y + 48 * k); }
      if (layer.ends[1]) { g.textAlign = 'right'; g.fillText(layer.ends[1], lx + lw, y + 48 * k); }
    } else {
      const per = Math.ceil(rows / cols), cw = lw / cols;
      g.font = atlFace('500 {}px ' + ATL_SERIF, 10.5 * k);
      layer.rows.forEach((r, i) => {
        const cx2 = lx + Math.floor(i / per) * cw, cy2 = y + 30 * k + (i % per) * rowH * k;
        g.fillStyle = r.colour; g.fillRect(cx2, cy2 - 5 * k, 11 * k, 10 * k);
        g.strokeStyle = ATL_INK; g.lineWidth = .6 * k; g.strokeRect(cx2, cy2 - 5 * k, 11 * k, 10 * k);
        g.fillStyle = ATL_INK; g.textAlign = 'left'; g.fillText(r.text, cx2 + 16 * k, cy2 + .5 * k);
      });
    }
  }
  g.restore();
  return h;
}
/* The page's own key (#popmaplegend) as data: a gradient with its ends, or a list of swatches. */
function atlLayerKey() {
  const box = document.getElementById('popmaplegend');
  if (!popLayer || !box || box.hidden || !box.firstElementChild) return null;
  const name = box.querySelector('.lg-name'), bar = box.querySelector('.lg-bar'), ends = [...box.querySelectorAll('.lg-ends span')].map(e => e.textContent);
  const out = {name: name ? name.textContent : '', ends, bar: null, rows: []};
  if (bar) {
    const m = /linear-gradient\([^,]+,(.*)\)/.exec(bar.getAttribute('style') || '');
    const stops = m ? m[1].match(/rgb\([^)]+\)\s*\d+%/g) || [] : [];
    out.bar = stops.map(s => { const mm = /(rgb\([^)]+\))\s*(\d+)%/.exec(s); return [+mm[2] / 100, mm[1]]; });
    if (!out.bar.length) out.bar = null;
  }
  for (const r of box.querySelectorAll('.lg-row')) {
    const sw = r.querySelector('i');
    out.rows.push({colour: sw && sw.style.background || '#999', text: r.textContent.replace(/\s+/g, ' ').trim()});
  }
  return out;
}

/* What the plate shows. A view the person has zoomed or moved is kept as it is. The standard view is not: it is a fixed
   fraction of the world for a country with far-flung land, which leaves a small country lost in sea, so the plate is cut
   to the country's own home land (and the next-door land of its subjects) with a margin, in a shape that suits it. */
function atlFrame(S) {
  const screen = {x0: popPainted.x0, y0: popPainted.y0, width: popPainted.width, height: popPainted.height};
  if (populationAllLand && popZoom === 1 && !popPanX && !popPanY) return {x0: 0, y0: 0, width: MAP.w, height: MAP.h};
  if (populationAllLand || populationRegion || popZoom !== 1 || popPanX || popPanY || S.index < 0) return screen;
  const box = populationBounds.get(S.index);
  if (!box) return screen;
  const extra = [];
  for (const si of S.subj.keys()) { const sb = populationBounds.get(si); if (sb) extra.push(...sb.parts); }
  // the home land, as populationHome finds it, but without the specks (a rock in the Channel, a fort on the Strait) that
  // would stretch the plate to take them in
  const capital = Number((((MAP.capitals || {})[S.date] || {})[S.tag]));
  const main = box.parts.find(p => p.provinces.has(capital)) || box.parts.reduce((a, c) => a.area > c.area ? a : c);
  const big = Math.max(...box.parts.map(p => p.area));
  const near = [...box.parts, ...extra].filter(p => p === main || (p.area >= big * .012 && Math.hypot(Math.max(0, main.x0 - p.x1, p.x0 - main.x1), Math.max(0, main.y0 - p.y1, p.y0 - main.y1)) < MAP.w * .055));
  const b = {x0: Math.min(...near.map(p => p.x0)), x1: Math.max(...near.map(p => p.x1)), y0: Math.min(...near.map(p => p.y0)), y1: Math.max(...near.map(p => p.y1))};
  const bw = b.x1 - b.x0 + 1, bh = b.y1 - b.y0 + 1;
  const ar = Math.max(1, Math.min(2.4, bw / bh));
  let width = Math.max(bw * 1.16, bh * 1.16 * ar, MAP.w * .016);
  width = Math.min(width, MAP.w * .7);
  let height = width / ar;
  if (height > MAP.h) { height = MAP.h; width = height * ar; }
  const x0 = Math.max(0, Math.min(MAP.w - width, (b.x0 + b.x1) / 2 - width / 2));
  const y0 = Math.max(0, Math.min(MAP.h - height, (b.y0 + b.y1) / 2 - height / 2));
  return {x0, y0, width, height};
}

/* One window of the plate, at `r` on `g`: a small plate of its own with a caption strip and a double rule. */
/* The state names and the figure of the layer shown, inside a window: the states of the country and of its subjects that the window
   holds. A name goes in only where it fits (otherwise the figure alone does); both follow the State names and Values switches. */
function atlInsetLetters(g, r, S, k, geo, sh) {
  const wantFigs = !!(popShowValues && popLayer);
  if ((!wantFigs && !popShowStates) || !geo || !geo.c || !geo.own) return;
  const cache = S.figsBy || (S.figsBy = new Map());
  const stateOwners = (r.c.owners || [S.index]).filter(o => o >= 0).map(owner => {
    if (wantFigs && !cache.has(owner)) cache.set(owner, populationStateFigures(S.date, owner, popLayer));
    return {owner, figs: wantFigs ? cache.get(owner) : null};
  });
  if (!stateOwners.length) return;
  const occ = atlOccupancy(Math.ceil(r.x + r.w) + 2, Math.ceil(r.y + r.h) + 2, Math.max(2, Math.round(3 * k / 3.2)));
  occ.mark(r.x, r.y, r.x + r.w, r.y + sh);
  g.save();
  g.beginPath(); g.rect(r.x, r.y, r.w, r.h); g.clip();
  try { atlLetter(g, geo, S, {k, small: true, onlyStates: true, stateOwners, figFallback: true, pointFigs: true, Fmin: 5.6 * k, Fcap: 12 * k, pointF: 6.6 * k}, occ, null); }
  finally { g.restore(); }
}
function atlDrawInset(g, r, S, k) {
  const bx = r.c.box, bw = bx.x1 - bx.x0 + 1, bh = bx.y1 - bx.y0 + 1;
  const width = Math.max(bw * 1.5, bh * 1.5 * POP_INSET_ASPECT, MAP.w * .007), height = width / POP_INSET_ASPECT;
  const view = {x0: (bx.x0 + bx.x1) / 2 - width / 2, y0: (bx.y0 + bx.y1) / 2 - height / 2, width, height};
  g.save();
  g.shadowColor = ATL_WEB ? 'rgba(60,64,67,.4)' : 'rgba(40,28,16,.4)'; g.shadowBlur = 8 * k; g.fillStyle = atlCss(ATL_SEA); g.fillRect(r.x, r.y, r.w, r.h); g.restore();
  const geoIn = atlGround(g, {x: Math.round(r.x), y: Math.round(r.y), w: Math.round(r.w), h: Math.round(r.h)}, view, S, {k, u: .62, keepRocks: true});
  const sh = 15 * k;
  atlInsetLetters(g, r, S, k, geoIn, sh);
  if (ATL_WEB) {
    g.fillStyle = 'rgba(255,255,255,.94)'; g.fillRect(r.x, r.y, r.w, sh);
    g.font = atlFace('500 {}px ' + ATL_SERIF, 10 * k); g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = '#3c4043';
    let lab = r.c.label;
    while (lab.length > 3 && g.measureText(lab).width > r.w - 10 * k) lab = lab.slice(0, -2);
    g.fillText(lab === r.c.label ? lab : lab.trimEnd() + '…', r.x + 5 * k, r.y + sh / 2 + .5 * k);
    g.strokeStyle = 'rgba(60,64,67,.35)'; g.lineWidth = 1 * k; g.strokeRect(r.x, r.y, r.w, r.h);
    return;
  }
  g.fillStyle = 'rgba(244,236,214,.92)'; g.fillRect(r.x, r.y, r.w, sh);
  g.font = atlFace('italic 600 {}px ' + ATL_ITALIC, 10.5 * k); g.textBaseline = 'middle'; g.textAlign = 'left'; g.fillStyle = ATL_INK;
  let label = r.c.label;
  while (label.length > 3 && g.measureText(label).width > r.w - 10 * k) label = label.slice(0, -2);
  g.fillText(label === r.c.label ? label : label.trimEnd() + '…', r.x + 5 * k, r.y + sh / 2 + .5 * k);
  g.strokeStyle = ATL_INK; g.lineWidth = 1.6 * k; g.strokeRect(r.x, r.y, r.w, r.h);
  g.lineWidth = .6 * k; g.strokeRect(r.x - 3 * k, r.y - 3 * k, r.w + 6 * k, r.h + 6 * k);
}

/* What the key under the map lists for what is on this plate. */
function atlKeyItems(S, sub, cityNames, rails, geo) {
  const items = [];
  const sw = rgb => (g2, x, y, kk) => { g2.fillStyle = atlCss(rgb); g2.fillRect(x, y - 6 * kk, 28 * kk, 12 * kk); g2.strokeStyle = ATL_INK; g2.lineWidth = .8 * kk; g2.strokeRect(x, y - 6 * kk, 28 * kk, 12 * kk); };
  const line = (w, dash, col) => (g2, x, y, kk) => { g2.save(); g2.strokeStyle = col; g2.lineWidth = w * kk; g2.setLineDash(dash.map(v => v * kk)); g2.beginPath(); g2.moveTo(x, y); g2.lineTo(x + 28 * kk, y); g2.stroke(); g2.restore(); };
  if (!S.P) items.push({text: nameOf(S.tag, S.date), draw: sw(S.nationFill)});
  if (sub) items.push({text: 'Its subjects', draw: sw(S.subjectFill)});
  if (cityNames.some(r => r.r.capital)) items.push({text: 'Capital', draw: (g2, x, y, kk) => { g2.beginPath(); g2.arc(x + 14 * kk, y, 5.4 * ATL_SYM * kk + .6 * kk, 0, 7); g2.fillStyle = atlPale(); g2.fill(); g2.lineWidth = 1.5 * ATL_SYM * kk; g2.strokeStyle = ATL_INK; g2.stroke(); g2.beginPath(); g2.arc(x + 14 * kk, y, 2.5 * ATL_SYM * kk + .3 * kk, 0, 7); g2.fillStyle = ATL_INK; g2.fill(); }});
  if (cityNames.some(r => r.r.mine && !r.r.capital)) items.push({text: 'City', draw: (g2, x, y, kk) => { g2.beginPath(); g2.arc(x + 14 * kk, y, 3.5 * ATL_SYM * kk + .4 * kk, 0, 7); g2.fillStyle = ATL_INK; g2.fill(); }});
  if (popShowProvs && geo.fine) items.push({text: 'Province boundary', draw: line(.55, [1.2, 2.2], ATL_WEB ? 'rgba(112,118,124,.8)' : 'rgba(60,40,25,.55)')});
  if (rails.length && ATL_WEB) items.push({text: 'Railway', draw: (g2, x, y, kk) => { g2.save(); g2.lineWidth = 3 * ATL_SYM * kk; g2.strokeStyle = '#757a80'; g2.beginPath(); g2.moveTo(x, y); g2.lineTo(x + 28 * kk, y); g2.stroke(); g2.lineWidth = 1.5 * ATL_SYM * kk; g2.strokeStyle = '#fff'; g2.setLineDash([5 * kk, 5 * kk]); g2.stroke(); g2.restore(); }});
  else if (rails.length) items.push({text: 'Railway', draw: (g2, x, y, kk) => { g2.save(); g2.lineWidth = 1.6 * ATL_SYM * kk; g2.strokeStyle = ATL_INK; g2.beginPath(); g2.moveTo(x, y); g2.lineTo(x + 28 * kk, y); g2.stroke(); g2.lineWidth = 5.4 * ATL_SYM * kk; g2.setLineDash([1.35 * ATL_SYM * kk, 5 * kk]); g2.stroke(); g2.restore(); }});
  if (popShowBorders) items.push({text: 'State boundary', draw: line(ATL_WEB ? .9 : .95, ATL_WEB ? [4, 2.6] : [5, 2.6], ATL_WEB ? 'rgba(158,106,163,.95)' : 'rgba(60,34,20,.9)')});
  items.push({text: 'Boundary', draw: line(ATL_WEB ? 1.5 : 1.25, ATL_WEB ? [7, 2.4, 1.6, 2.4] : [8, 2.4, 1.4, 2.4], ATL_WEB ? 'rgba(141,97,147,.98)' : 'rgba(52,36,24,.95)')});
  return items;
}


/* The plate as a canvas, `k` device pixels to a CSS pixel of its 1000-pixel-wide layout: 3.2 is a 3400-pixel picture, 8 an 8500-pixel one,
   13 a 14000-pixel one (atlasExportEncoded picks the size). */
async function atlasExportDraw(k = 3.2) {
  const web = typeof popWebMap !== 'undefined' && !!popWebMap;
  atlUseLook(web);
  try { return await atlasPlateDraw(k, web); } finally { atlUseLook(false); }
}
async function atlasPlateDraw(k, web) {
  const S = atlScene();
  const frame = atlFrame(S);
  const cssW = 1000, cssH = cssW * frame.height / frame.width;
  const W = Math.round(cssW * k), H = Math.round(cssH * k);
  try {
    const wait = (p, ms) => Promise.race([p, new Promise(r => setTimeout(r, ms))]);
    await wait(Promise.all(['700 20px "Playfair Display"', '600 20px "Playfair Display"', '500 20px "Playfair Display"'].map(f => document.fonts.load(f).catch(() => null))), 2500);
    await wait(document.fonts.ready, 1500);
  } catch (e) { /* the fallback faces do */ }
  const sub = S.subj.size > 0 && !S.P;
  const layerKey = atlLayerKey();

  // the map first, on a sheet of its own: where the page puts the windows depends on what the map leaves free
  const mapCv = document.createElement('canvas');
  mapCv.width = W; mapCv.height = H;
  const mg = mapCv.getContext('2d');
  const area0 = {x: 0, y: 0, w: W, h: H};
  const geo = atlGround(mg, area0, frame, S, {k, provLines: popShowProvs});
  const cityInfo = S.index >= 0 && mapProvinceData(S.date) ? atlCities(S, frame) : {list: [], mineCount: 0, all: []};
  let rails = [];
  if (popShowRails && S.index >= 0 && geo.s >= .8) {
    // the neighbours' lines first (they are drawn lighter), then the country's own
    if (cityInfo.byOwner) {
      const near = [...cityInfo.byOwner].filter(([, l]) => l.length >= 3).sort((a, b) => b[1].length - a[1].length).slice(0, 4);
      for (const [o, l] of near) rails.push(...atlRails(geo, S, {all: l, mineCount: l.length}, o));
    }
    rails.push(...atlRails(geo, S, cityInfo));
  }
  atlDrawRails(mg, geo, rails, {k});
  // where the railways run, so that lettering keeps off them where it can
  const railOcc = atlOccupancy(W, H, Math.round(5 * k / 3.2));
  for (const ch of rails) {
    for (let i = 1; i < ch.pts.length; i++) {
      const ax = geo.area.x + (ch.pts[i - 1][0] - frame.x0) * geo.s, ay = geo.area.y + (ch.pts[i - 1][1] - frame.y0) * geo.s;
      const bx = geo.area.x + (ch.pts[i][0] - frame.x0) * geo.s, by = geo.area.y + (ch.pts[i][1] - frame.y0) * geo.s;
      const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / (3 * k)));
      for (let q = 0; q <= n; q++) { const x = ax + (bx - ax) * q / n, y = ay + (by - ay) * q / n; railOcc.mark(x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k); }
    }
  }

  // the windows: in the corner of the map that has the least of the country in it, or, where every corner has some, in a
  // row under the map
  const occ = atlOccupancy(W, H, Math.round(5 * k / 3.2));
  const plan = popInsets && !populationAllLand && !populationRegion ? atlInsetPlan(S, frame, cssW, cssH) : null;
  let cornerRects = [], stripRects = [];
  if (plan) {
    const n = plan.shown.length, rowW = n * plan.iw + (n - 1) * plan.between;
    const spots = [[plan.pad, cssH - plan.pad - plan.ih, 0], [plan.pad, plan.pad, 3], [cssW - plan.pad - rowW, plan.pad, 6], [cssW - plan.pad - rowW, cssH - plan.pad - plan.ih, 9]];
    let best = spots[0], cost = Infinity, landCost = 0;
    for (const sp of spots) {
      const c = atlCover(geo, S, {x: sp[0] * k, y: sp[1] * k, w: rowW * k, h: plan.ih * k});
      if (c + sp[2] < cost) { cost = c + sp[2]; best = sp; landCost = c; }
    }
    if (landCost > 0 || web) stripRects = plan.shown.map((c, i) => ({w: plan.iw * k, h: plan.ih * k, c, i, n}));
    else cornerRects = plan.shown.map((c, i) => ({x: (best[0] + i * (plan.iw + plan.between)) * k, y: best[1] * k, w: plan.iw * k, h: plan.ih * k, c}));
    for (const r of cornerRects) occ.mark(r.x - 4 * k, r.y - 4 * k, r.x + r.w + 4 * k, r.y + r.h + 4 * k);
  }
  // the compass: in the corner with the least land
  const cr = 36, cw = cr * 2.8, ch = cr * 3.35;
  const cornerSpots = [[cssW - cw - 14, 14], [14, 14], [cssW - cw - 14, cssH - ch - 14], [14, cssH - ch - 14]];
  let compass = null, cost = Infinity;
  for (const sp of web ? [] : cornerSpots) {
    const rect = {x: sp[0] * k, y: sp[1] * k, w: cw * k, h: ch * k};
    const hitsInset = cornerRects.some(r => rect.x < r.x + r.w && rect.x + rect.w > r.x && rect.y < r.y + r.h && rect.y + rect.h > r.y);
    const c = atlCover(geo, S, rect) * 4 + atlLand(geo, rect) + (hitsInset ? 1e7 : 0);
    if (c < cost) { cost = c; compass = rect; }
  }
  if (compass) occ.mark(compass.x - 4 * k, compass.y - 4 * k, compass.x + compass.w + 4 * k, compass.y + compass.h + 4 * k);
  // the web look: an information card on one side and the map controls on the other, on whichever side has less of the country under them
  let webc = null, webFlag = null;
  if (web) {
    const src0 = typeof flagSrc === 'function' ? flagSrc(S.tag) : null;
    if (src0) webFlag = await new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src0; setTimeout(() => res(null), 2500); });
    let bestCost = Infinity;
    for (const flip of [false, true]) {
      const cand = atlWebCards(mg, S, k, cssW, cssH, !!webFlag, flip);
      let c = 0;
      for (const r of [cand.info, cand.zoom, cand.compass]) c += atlCover(geo, S, {x: r.x * k, y: r.y * k, w: r.w * k, h: r.h * k});
      if (c < bestCost) { bestCost = c; webc = cand; }
    }
    for (const r of webc.rects) occ.mark((r.x - 6) * k, (r.y - 6) * k, (r.x + r.w + 6) * k, (r.y + r.h + 6) * k);
  }

  // the cities, then the names
  const cityNames = popShowCities ? atlDrawCities(mg, geo, S, cityInfo, {k}, occ) : [];
  const figs = popShowValues && popLayer && S.index >= 0 ? populationStateFigures(S.date, S.index, popLayer) : null;
  const lettered = atlLetter(mg, geo, S, {k, soft: railOcc}, occ, figs);
  for (const r of cornerRects) atlDrawInset(mg, r, S, k);
  if (compass) atlCompass(mg, compass.x + compass.w / 2, compass.y + 1.95 * cr * k, cr * k, k);
  if (web) {
    atlWebDraw(mg, webc, k, webFlag);
    return atlWebPage({mapCv, W, H, k, cssW, S, plan, stripRects, layerKey, sub, cityNames, rails, geo, lettered, cornerRects});
  }

  // the page
  const padX = 34, top = 20, headH = 104, gapT = 24;
  const keyH = atlKey(null, {layer: layerKey, k, items: []});
  const stripH = stripRects.length ? plan.ih + 34 : 0;
  const out = document.createElement('canvas');
  const voteData = popShowVote && typeof elPlateData === 'function' ? elPlateData(S.tag, S.date) : null;
  const voteH = voteData ? elPanel(null, {k}) + 14 : 0;
  const footH = 34 + stripH + keyH + voteH + 26;
  out.width = Math.round((cssW + 2 * padX) * k);
  out.height = Math.round((top + headH + gapT + cssH + footH) * k);
  const g = out.getContext('2d');
  g.fillStyle = atlCss(ATL_PAPER); g.fillRect(0, 0, out.width, out.height);
  atlSmoothLayer(g, out.width, out.height, Math.round(16 * k / 3.2), (x, y) => { const t = y / out.height * .36; return [1 - t * .1, 1 - t * .2, 1 - t * .3]; });
  const area = {x: Math.round(padX * k), y: Math.round((top + headH + gapT) * k), w: W, h: H};
  g.drawImage(mapCv, area.x, area.y);
  atlNeatline(g, area, k);
  if (stripRects.length) {
    const n = stripRects.length, rowW = (n * plan.iw + (n - 1) * plan.between) * k;
    stripRects.forEach(r => {
      r.x = area.x + (W - rowW) / 2 + r.i * (plan.iw + plan.between) * k;
      r.y = area.y + H + 34 * k;
      atlDrawInset(g, r, S, k);
    });
  }

  // header
  g.textBaseline = 'alphabetic'; g.textAlign = 'left';
  const cx0 = padX * k, cx1 = (padX + cssW) * k;
  let tx = cx0;
  const src = typeof flagSrc === 'function' ? flagSrc(S.tag) : null;
  const hy = top * k;
  if (src) {
    const im = await new Promise(res => { const i = new Image(); i.onload = () => res(i); i.onerror = () => res(null); i.src = src; setTimeout(() => res(null), 2500); });
    if (im) {
      const fw = 118 * k, fh = fw * 2 / 3, fy = hy + 6 * k;
      g.save(); g.shadowColor = 'rgba(40,28,16,.35)'; g.shadowBlur = 5 * k; g.shadowOffsetY = 1.5 * k;
      g.drawImage(im, cx0 + 4 * k, fy, fw, fh); g.restore();
      g.strokeStyle = ATL_INK; g.lineWidth = 1.4 * k; g.strokeRect(cx0 + 4 * k, fy, fw, fh);
      tx = cx0 + fw + 28 * k;
    }
  }
  const d = S.date.split('.').map(Number), when = `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
  const er = econData(S.date).byTag.get(S.tag);
  const bits = [`As of ${when}`];
  if (er && er.pop) bits.push((er.pop * ECON_PEOPLE).toLocaleString('en-US') + ' inhabitants');
  if (populationRegion) bits.push(populationRegionName(populationRegion));
  if (S.P) bits.push('shaded by ' + S.P.def.label.toLowerCase().replace(/\bgdp\b/g, 'GDP'));
  const title = nameOf(S.tag, S.date).toUpperCase();
  const room = cx1 - tx;
  let size = 54;
  const tr = .16;
  const fitTitle = () => atlTextEm(g, title, '700 {}px ' + ATL_SERIF, tr) * size * k;
  while (fitTitle() > room && size > 26) size -= 2;
  const ty = hy + (size + 8) * k;
  g.fillStyle = ATL_INK;
  { let px = tx; g.font = atlFace('700 {}px ' + ATL_SERIF, size * k); for (const chr of title) { g.fillText(chr, px, ty); px += (atlEm(g, chr, '700 {}px ' + ATL_SERIF) + tr) * size * k; } }
  const ry = ty + 11 * k;
  g.strokeStyle = ATL_INK; g.lineWidth = 1.5 * k; g.beginPath(); g.moveTo(tx, ry); g.lineTo(cx1, ry); g.stroke();
  g.lineWidth = .7 * k; g.beginPath(); g.moveTo(tx, ry + 4 * k); g.lineTo(cx1, ry + 4 * k); g.stroke();
  const dm = (cx1 + tx) / 2; g.fillStyle = atlCss(ATL_PAPER); g.fillRect(dm - 14 * k, ry - 3 * k, 28 * k, 10 * k);
  g.fillStyle = ATL_INK; g.beginPath(); g.moveTo(dm, ry - 3 * k); g.lineTo(dm + 6 * k, ry + 2 * k); g.lineTo(dm, ry + 7 * k); g.lineTo(dm - 6 * k, ry + 2 * k); g.closePath(); g.fill();
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 17 * k); g.fillStyle = 'rgba(52,38,26,.92)';
  g.fillText(bits.join('   ·   '), tx, ry + 21 * k);

  // key
  const ky = area.y + H + (34 + stripH) * k, items = atlKeyItems(S, sub, cityNames, rails, geo);
  g.strokeStyle = ATL_INK; g.lineWidth = .8 * k;
  g.beginPath(); g.moveTo(cx0, ky - 5 * k); g.lineTo(cx1, ky - 5 * k); g.stroke();
  atlKey(g, {x: cx0, y: ky, w: cssW * k, k, items, layer: layerKey});
  if (voteData) {
    const vy = ky + (keyH + 8) * k;
    g.strokeStyle = ATL_INK; g.lineWidth = .8 * k; g.beginPath(); g.moveTo(cx0, vy); g.lineTo(cx1, vy); g.stroke();
    elPanel(g, {x: cx0, y: vy + 6 * k, w: cssW * k, k, data: voteData});
  }
  g.font = atlFace('italic 500 {}px ' + ATL_ITALIC, 11 * k); g.fillStyle = 'rgba(70,52,36,.75)'; g.textAlign = 'center';
  g.fillText('Victoria II campaign returns  ·  drawn from the save files  ·  boundaries and names as they stand in the save', out.width / 2, out.height - 12 * k);

  atlPaper(g, out.width, out.height, k);
  out.__atlas = {vote: !!voteData, rails: rails.length, cities: cityNames.length, labels: lettered.length, lettered, st: geo.st, strip: stripRects.length, corner: cornerRects.length};
  return out;
}

/* How large the plate may be drawn: the biggest picture that stays well inside what a browser keeps in one canvas (Chrome stops at
   268 million pixels and 32,767 on a side; this keeps under 200 million and 16,000). How tall the page is depends on the map and on
   what goes under it (key, vote panel, windows), so the plate is drawn once, small, to learn its shape. */
const ATL_MAXPX = 200e6, ATL_MAXSIDE = 16000, ATL_KMAX = 16;
async function atlasExportTop() {
  let top = 8;
  try {
    const small = await atlasExportDraw(1);
    const w = small.width, h = small.height;
    small.width = small.height = 1;
    top = Math.min(ATL_KMAX, Math.sqrt(ATL_MAXPX / (w * h)), ATL_MAXSIDE / Math.max(w, h)) * .98;
  } catch (e) { console.warn('plate size probe failed, using the old size', e); }
  return Math.max(3.2, Math.floor(top * 10) / 10);
}

/* The plate at the largest size this browser will draw and save. A canvas too large for the machine fails in one of two places,
   in the drawing or in the PNG made from it, so each size is tried through to the file, from the largest down. */
async function atlasExportEncoded() {
  let last = null;
  const top = await atlasExportTop();
  const ladder = [top, top * .75, 8, 6, 4.5, 3.2].filter((k, i, a) => k <= top + 1e-9 && k >= 3.2 - 1e-9 && a.findIndex(j => Math.abs(j - k) < k * .08) === i);
  for (const k of ladder) {
    let cv = null;
    try {
      cv = await atlasExportDraw(k);
      if (cv.width * cv.height > 240e6 && k > 3.2) { last = new Error('the plate came out too large (' + cv.width + ' x ' + cv.height + ')'); cv = null; continue; }
      const blob = await new Promise(res => cv.toBlob(res, 'image/png'));
      if (blob && blob.size > 0) return {toBlob: cb => cb(blob), k, width: cv.width, height: cv.height, __atlas: cv.__atlas};
      last = new Error('the browser could not save a ' + cv.width + ' x ' + cv.height + ' picture');
    } catch (e) { last = e; console.warn('plate at ' + k + ' failed', e); }
    cv = null;
    await new Promise(r => setTimeout(r, 80));
  }
  throw last || new Error('the plate could not be drawn');
}

/* ======================================================================================================
   The world as an online map: a tab of its own. The whole world drawn the way the plate's web look draws a country (flat
   colours, grey lettering, purple dashed borders, a railway as a grey line with white dashes), panned and zoomed like one.
   What is on screen is a picture of the view with a margin around it; a pan inside the margin only slides the picture, and
   a zoom stretches it until the real one (re-lettered for the new scale, as an online map does) replaces it.
   ====================================================================================================== */
const WM = {
  date: null, layer: '', zoom: 1, ox: 0, oy: 0, cssW: 0, cssH: 0, k: 1, canvas: null,
  img: null, timer: 0, drag: null, pinned: null, ms: 0,
  show: {names: true, cities: true, rails: true, provs: true, seas: true, values: true}, ready: false
};
const WM_OVER = .18, WM_MAXZ = 40;
const wmFit = () => WM.cssW / MAP.w;                   // CSS pixels to a map pixel with the whole world across the panel
const wmScale = () => wmFit() * WM.zoom;
function wmFrame() { const sc = wmScale(); return {x0: WM.ox, y0: WM.oy, width: WM.cssW / sc, height: WM.cssH / sc}; }
function wmClamp() {
  const sc = wmScale(), vw = WM.cssW / sc, vh = WM.cssH / sc;
  WM.ox = vw >= MAP.w ? (MAP.w - vw) / 2 : Math.min(Math.max(WM.ox, 0), MAP.w - vw);
  WM.oy = vh >= MAP.h ? (MAP.h - vh) / 2 : Math.min(Math.max(WM.oy, 0), MAP.h - vh);
}

/* The plate's switches are the plate's own variables: hold them to this tab's for the length of one drawing (it is all
   synchronous), then put the page's back. */
function wmWith(fn) {
  const keep = [popLayer, popShowValues, popScaleCountry, popGrayOthers, popShowStates, popShowCountryName, popShowSeas, popShowRails,
    popShowProvs, popShowCities, popShowBorders, mapShowNames, popInsets, mapLayer, mapLayerFocus];
  popLayer = WM.layer; popShowValues = WM.show.values; popScaleCountry = false; popGrayOthers = false; popShowStates = false;
  popShowCountryName = false; popShowSeas = WM.show.seas; popShowRails = WM.show.rails; popShowProvs = WM.show.provs;
  popShowCities = WM.show.cities; popShowBorders = false; mapShowNames = WM.show.names; popInsets = false; mapLayer = WM.layer; mapLayerFocus = 0;
  atlUseLook(true);
  try { return fn(); }
  finally {
    atlUseLook(false);
    [popLayer, popShowValues, popScaleCountry, popGrayOthers, popShowStates, popShowCountryName, popShowSeas, popShowRails,
      popShowProvs, popShowCities, popShowBorders, mapShowNames, popInsets, mapLayer, mapLayerFocus] = keep;
  }
}

/* What the picture needs to know about the world at one save: who owns what, and the fill of each province. */
function wmScene(date, layer) {
  mapDecoded(); populationGeometry(date);
  const owners = mapOwners[date].own;
  const P = layer && mapLayerIsProvince(layer) && mapProvinceData(date) ? mapProvLayerInfo(date, layer, 0, undefined) : null;
  const L = layer && !mapLayerIsProvince(layer) ? mapLayerInfo(date, layer) : null;
  const colours = new Map();
  const colourOf = o => {
    let c = colours.get(o);
    if (!c) { c = atlHex(mapColourOf(MAP.tags[o], date)) || [150, 146, 136]; colours.set(o, c); }
    return c;
  };
  const S = {tag: '', date, owners, index: -2, subj: new Map(), base: [150, 140, 120], P, L, colourOf, region: 0, world: true};
  S.nationFill = ATL_PAPER; S.subjectFill = ATL_PAPER;
  S.fillOf = p => {
    const o = owners.get(p);
    if (o === undefined) return {key: 'U', rgb: ATL_UNOWNED};
    if (P) { const c = P.colour.get(p); return c === undefined ? {key: 'Cx', rgb: ATL_NODATA} : {key: 'C' + c, rgb: atlMix(atlInt(c), ATL_PAPER, .12)}; }
    if (L) { const c = L.colour.get(o); return c === undefined ? {key: 'Cx', rgb: ATL_NODATA} : {key: 'L' + o, rgb: atlMix(atlInt(c), ATL_PAPER, .12)}; }
    return {key: 'O' + o, rgb: atlMix(colourOf(o), ATL_PAPER, .5)};
  };
  /* along a country's border, a band of its own colour inside its land, as the plate draws its subject's */
  S.ribbonOf = o => (P || L) ? null : atlMix(colourOf(o), ATL_PAPER, .26);
  return S;
}

/* The cities of a view, fewer when it is far out and more as it closes in: capitals first, then the most populous provinces.
   `sc` is CSS pixels to a map pixel. Returns what atlDrawCities and atlRails read. */
function wmCities(S, frame, sc) {
  const d = mapProvinceData(S.date), out = {list: [], all: [], byOwner: new Map(), mineCount: 0};
  if (!d) return out;
  const zz = sc / .25;                                 // 1 at the whole world on a panel of about 1400 pixels
  const wantCap = Math.round(16 * Math.pow(zz, 1.3)), wantCity = Math.round(14 * Math.pow(zz, 1.7));
  const x1 = frame.x0 + frame.width, y1 = frame.y0 + frame.height, m = frame.width * .004;
  const capOf = new Map();
  const caps = (MAP.capitals || {})[S.date] || {};
  for (const t in caps) capOf.set(Number(caps[t]), t);
  const caprows = [], rows = [];
  for (let i = 0; i < d.n; i++) {
    const pid = d.pid[i], ow = S.owners.get(pid);
    if (ow === undefined || d.size[i] <= 0) continue;
    const pos = atlProvincePos(pid);
    if (!pos || pos[0] < frame.x0 + m || pos[0] > x1 - m || pos[1] < frame.y0 + m || pos[1] > y1 - m) continue;
    const row = {pid, pop: d.size[i], x: pos[0], y: pos[1], mine: true, owner: ow, capital: capOf.get(pid) === MAP.tags[ow], rank: 0};
    (row.capital ? caprows : rows).push(row);
    let l = out.byOwner.get(ow); if (!l) { l = []; out.byOwner.set(ow, l); } l.push(row);
  }
  caprows.sort((a, b) => b.pop - a.pop); rows.sort((a, b) => b.pop - a.pop);
  for (const l of out.byOwner.values()) l.sort((a, b) => b.pop - a.pop);
  const list = caprows.slice(0, wantCap);
  rows.slice(0, wantCity).forEach((r, i) => { r.mine = i < wantCity * .4; list.push(r); });
  list.forEach((r, i) => { r.rank = i; });
  out.list = list; out.all = rows; out.mineCount = list.length;
  return out;
}

/* The figure of the layer shown for each country (by owner index), or null for the plain map. */
function wmCountryFigures(date, layer) {
  if (!layer) return null;
  if (mapLayerIsProvince(layer)) return populationStateFigures(date, null, layer, true);
  const L = mapLayerInfo(date, layer);
  if (!L || !L.value) return null;
  const out = new Map();
  for (const [tag, v] of L.value) { const i = MAP.tags.indexOf(tag); if (i >= 0) out.set(i, mapLayerFormat(L, v)); }
  return out;
}

/* The picture of `frame` (map pixels) as a canvas `cssW` x `cssH` CSS pixels at `k` device pixels to each. */
function wmPaint(frame, cssW, cssH, k, o = {}) {
  return wmWith(() => {
    const W = Math.round(cssW * k), H = Math.round(cssH * k);
    const cv = document.createElement('canvas'); cv.width = W; cv.height = H;
    const g = cv.getContext('2d');
    const S = wmScene(WM.date, WM.layer);
    const s = W / frame.width, sc = cssW / frame.width;
    const geo = atlGround(g, {x: 0, y: 0, w: W, h: H}, frame, S, {k, provLines: WM.show.provs && sc >= .8, st: Math.max(1, Math.floor(.9 / s)), ribbonK: Math.max(.3, Math.min(1, .2 + .2 * Math.pow(sc / .25, .8))), smooth: 2});
    const cityInfo = wmCities(S, frame, sc);
    // the railways: only where the picture is close enough for a line to be a line
    let rails = [];
    if (WM.show.rails && sc >= .45) {
      const near = [...cityInfo.byOwner].filter(([, l]) => l.length >= 3).sort((a, b) => b[1].length - a[1].length).slice(0, 16);
      for (const [ow, l] of near) rails.push(...atlRails(geo, S, {all: l, mineCount: l.length}, ow));
    }
    atlDrawRails(g, geo, rails, {k});
    const railOcc = atlOccupancy(W, H, Math.round(5 * k / 3.2));
    for (const ch of rails) {
      for (let i = 1; i < ch.pts.length; i++) {
        const ax = (ch.pts[i - 1][0] - frame.x0) * geo.s, ay = (ch.pts[i - 1][1] - frame.y0) * geo.s;
        const bx = (ch.pts[i][0] - frame.x0) * geo.s, by = (ch.pts[i][1] - frame.y0) * geo.s;
        const n = Math.max(1, Math.ceil(Math.hypot(bx - ax, by - ay) / (3 * k)));
        for (let q = 0; q <= n; q++) { const x = ax + (bx - ax) * q / n, y = ay + (by - ay) * q / n; railOcc.mark(x - 1.5 * k, y - 1.5 * k, x + 1.5 * k, y + 1.5 * k); }
      }
    }
    const occ = atlOccupancy(W, H, Math.round(5 * k / 3.2));
    const cityNames = WM.show.cities ? atlDrawCities(g, geo, S, cityInfo, {k}, occ) : [];
    const figs = WM.show.values ? wmCountryFigures(WM.date, WM.layer) : null;
    const lettered = atlLetter(g, geo, S, {k, world: true, stateOwners: [], soft: railOcc, countryFigs: figs, nCap: 26 * k, nMin: 8 * k,
      nameArea: .0009, seaMax: 24, seaCap: 20 * k, seaWc: 2.4}, occ, null);
    cv.__wm = {rails: rails.length, cities: cityNames.length, labels: lettered.length, lettered, st: geo.st};
    return cv;
  });
}

/* ---------------- the screen ---------------- */
const wmKey = () => [WM.date, WM.layer, mapRampName, ...Object.values(WM.show)].join('|');
function wmNeeds() {
  const im = WM.img;
  if (!im || im.key !== wmKey() || Math.abs(im.zoom - WM.zoom) > 1e-6) return true;
  const f = wmFrame(), t = Math.max(f.width, f.height) * .002;
  return f.x0 < im.frame.x0 - t || f.y0 < im.frame.y0 - t || f.x0 + f.width > im.frame.x0 + im.frame.width + t || f.y0 + f.height > im.frame.y0 + im.frame.height + t;
}
function wmBlit() {
  const cv = WM.canvas; if (!cv) return;
  const g = cv.getContext('2d'), k = WM.k;
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.fillStyle = atlCss(ATL_LOOKS.web.SEA); g.fillRect(0, 0, cv.width, cv.height);
  const im = WM.img; if (!im) return;
  const sc = wmScale(), r = sc * k / im.px;          // the picture has im.px device pixels to a map pixel, the screen sc * k
  g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high';
  g.drawImage(im.cv, (im.frame.x0 - WM.ox) * sc * k, (im.frame.y0 - WM.oy) * sc * k, im.cv.width * r, im.cv.height * r);
}
function wmRenderNow() {
  clearTimeout(WM.timer); WM.timer = 0;
  const panel = document.getElementById('panel-webmap');
  if (!WM.ready || !panel || panel.hidden) return;
  const busy = document.getElementById('wmbusy');
  const sc = wmScale(), vf = wmFrame();
  const mx = vf.width * WM_OVER, my = vf.height * WM_OVER;
  const frame = {x0: vf.x0 - mx, y0: vf.y0 - my, width: vf.width + 2 * mx, height: vf.height + 2 * my};
  const cssW = frame.width * sc, cssH = frame.height * sc;
  let k = WM.k;
  while (cssW * cssH * k * k > 40e6 && k > 1) k = Math.max(1, k - .25);
  const t0 = performance.now();
  try {
    const cv = wmPaint(frame, cssW, cssH, k);
    WM.img = {cv, frame, px: cv.width / frame.width, zoom: WM.zoom, key: wmKey()};
  } catch (e) { console.error('world map', e); }
  WM.ms = performance.now() - t0;
  if (busy) busy.hidden = true;
  wmBlit();
  wmLegend();
}
function wmSchedule(delay) {
  clearTimeout(WM.timer);
  WM.timer = setTimeout(() => {
    const busy = document.getElementById('wmbusy'); if (busy) busy.hidden = false;
    requestAnimationFrame(() => setTimeout(wmRenderNow, 0));
  }, delay);
}
function wmSetView(zoom, ox, oy, now) {
  WM.zoom = Math.min(WM_MAXZ, Math.max(1, zoom)); WM.ox = ox; WM.oy = oy;
  wmClamp(); wmBlit();
  if (now) { if (wmNeeds()) wmRenderNow(); } else if (wmNeeds()) wmSchedule(190);
}
function wmZoomAt(factor, x, y, now) {
  const before = wmScale(), mx = WM.ox + x / before, my = WM.oy + y / before;
  const z = Math.min(WM_MAXZ, Math.max(1, WM.zoom * factor)), after = wmFit() * z;
  wmSetView(z, mx - x / after, my - y / after, now);
}

/* ---------------- the key ---------------- */
function wmLegendData() {
  const layer = WM.layer, date = WM.date;
  if (!layer) return null;
  const R = mapRampStops(), bar = R.map((c, i) => [i / (R.length - 1), `rgb(${c.join(',')})`]);
  if (mapLayerIsProvince(layer)) {
    const P = mapProvLayerInfo(date, layer, 0, undefined);
    if (!P) return null;
    if (P.cat) return {name: P.def.label, rows: P.rows.slice(0, 10).map(r => ({colour: `rgb(${r.rgb.join(',')})`, text: r.name})), note: P.rows.length > 10 ? (P.rows.length - 10) + ' more' : ''};
    const fmt = v => P.def.kind === 'pct' ? (v * 100).toFixed(0) + '%' : mapLayerFormat({def: P.def}, v);
    return {name: P.def.label, bar, ends: [(P.lo > P.min ? '≤ ' : '') + fmt(P.lo), fmt(P.hi)], note: (P.log ? 'log scale · ' : '') + P.count + ' provinces'};
  }
  const L = mapLayerInfo(date, layer);
  if (!L) return null;
  return {name: L.def.label, bar, ends: [(L.lo > L.min ? '≤ ' : '') + mapLayerFormat(L, L.lo), mapLayerFormat(L, L.hi)], note: (L.log ? 'log scale · ' : '') + L.count + ' countries'};
}
function wmLegend() {
  const box = document.getElementById('wmlegend'); if (!box) return;
  const L = wmLegendData();
  if (!L) { box.hidden = true; box.replaceChildren(); return; }
  box.hidden = false;
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  let h = `<div class="lg-name">${esc(L.name)}</div>`;
  if (L.bar) h += `<div class="lg-bar" style="background:linear-gradient(90deg,${L.bar.map(([p, c]) => c + ' ' + Math.round(p * 100) + '%').join(',')})"></div><div class="lg-ends"><span>${esc(L.ends[0])}</span><span>${esc(L.ends[1])}</span></div>`;
  else h += L.rows.map(r => `<div class="lg-row"><i style="background:${r.colour}"></i>${esc(r.text)}</div>`).join('');
  if (L.note) h += `<div class="lg-note">${esc(L.note)}</div>`;
  box.innerHTML = h;
}

/* ---------------- what is under the pointer ---------------- */
function wmProvinceAt(x, y) {
  const sc = wmScale(), mx = Math.floor(WM.ox + x / sc), my = Math.floor(WM.oy + y / sc);
  if (mx < 0 || my < 0 || mx >= MAP.w || my >= MAP.h) return null;
  mapDecoded();
  return {pid: mapProv[my * MAP.w + mx], mx, my};
}
function wmFacts(pid) {
  const date = WM.date, owner = mapOwners[date].own.get(pid);
  const esc = t => String(t).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
  const name = mapProvinceName(pid, date) || ('Province ' + pid);
  if (mapSea.has(pid)) return {title: name, tag: '', html: '<span class="rk">Sea</span>'};
  if (owner === undefined) return {title: name, tag: '', html: '<span class="rk">Unclaimed land</span>'};
  const tag = MAP.tags[owner], region = populationRegionOf(pid);
  let html = `<span><span class="rk">Country</span> <b>${esc(nameOf(tag, date))}</b></span>`;
  if (region) html += `<span><span class="rk">State</span> <b>${esc(populationRegionName(region))}</b></span>`;
  if (WM.layer && !mapLayerIsProvince(WM.layer)) {
    const L = mapLayerInfo(date, WM.layer), v = L && L.value ? L.value.get(tag) : null;
    if (v !== null && v !== undefined) html += `<span><span class="rk">${esc(L.def.label)}</span> <b>${esc(mapLayerFormat(L, v))}</b></span>`;
    html += mapProvinceFigure(date, pid, 'p:pop');
  } else html += mapProvinceFigure(date, pid, WM.layer || 'p:pop');
  return {title: name, tag, html};
}
function wmTip(x, y) {
  const tip = document.getElementById('wmtip'), box = document.getElementById('wmbox');
  if (!tip || !box) return;
  const at = wmProvinceAt(x, y);
  if (!at) { tip.hidden = true; return; }
  const f = wmFacts(at.pid);
  tip.innerHTML = `<span class="tip-name">${f.title.replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'}[c]))}</span>${f.html}`;
  tip.hidden = false;
  const w = tip.offsetWidth, h = tip.offsetHeight;
  tip.style.left = Math.max(4, Math.min(box.clientWidth - w - 4, x + 16)) + 'px';
  tip.style.top = Math.max(4, Math.min(box.clientHeight - h - 4, y + 16)) + 'px';
}
function wmReadout() {
  const out = document.getElementById('wmreadout'); if (!out) return;
  const sel = WM.pinned;
  if (!sel) { out.textContent = 'Click the map for the province, its state and country. Scroll to zoom, drag to move.'; return; }
  const f = wmFacts(sel.pid);
  out.replaceChildren();
  if (f.tag) {
    const src = flagSrc(f.tag, WM.date);
    if (src) { const im = document.createElement('img'); im.src = src; im.alt = ''; im.className = 'wm-flag'; out.append(im); }
  }
  const box = document.createElement('div'); box.className = 'wm-facts';
  box.innerHTML = `<div class="wm-title">${f.title.replace(/[&<>]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;'}[c]))}</div>${f.html}`;
  out.append(box);
  if (f.tag) {
    const b = document.createElement('button'); b.type = 'button'; b.textContent = 'Open this country';
    b.title = 'Its page on the Population tab, at this save';
    b.onclick = () => { selectTab('tab-pops'); const ps = document.getElementById('popsave'); if (ps && ps.value !== WM.date) { ps.value = WM.date; ps.dispatchEvent(new Event('change')); } openPopulationCountry(f.tag); };
    out.append(b);
  }
}

/* ---------------- export ---------------- */
/* The view on screen at the largest size the browser will draw: lettering and lines as on screen, only sharper. */
async function wmExportDraw(k) {
  const frame = wmFrame();
  const cv = wmPaint(frame, WM.cssW, WM.cssH, k);
  const g = cv.getContext('2d');
  wmWith(() => {
    // an information card on the map and the key under it, as the plate has them
    const L = wmLegendData(), pad = 12 * k;
    const d = WM.date.split('.').map(Number), when = `${d[2] || 1} ${POP_MONTHS[(d[1] || 1) - 1]} ${d[0]}`;
    const title = 'The world', sub = 'As of ' + when + (L ? '  ·  ' + L.name : '');
    g.save();
    g.font = atlFace('500 {}px ' + ATL_SERIF, 20 * k);
    const f2 = atlFace('400 {}px ' + ATL_SERIF, 12 * k);
    g.font = f2; const sw = g.measureText(sub).width;
    g.font = atlFace('500 {}px ' + ATL_SERIF, 20 * k); const tw = g.measureText(title).width;
    const cw = Math.max(tw, sw) + 2 * pad, ch = 58 * k;
    g.shadowColor = 'rgba(60,64,67,.35)'; g.shadowBlur = 8 * k; g.fillStyle = 'rgba(255,255,255,.96)';
    g.fillRect(14 * k, 14 * k, cw, ch); g.shadowColor = 'transparent';
    g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.fillStyle = '#202124';
    g.font = atlFace('500 {}px ' + ATL_SERIF, 20 * k); g.fillText(title, 14 * k + pad, 14 * k + 26 * k);
    g.fillStyle = '#5f6368'; g.font = f2; g.fillText(sub, 14 * k + pad, 14 * k + 46 * k);
    if (L) {
      const lw = 230 * k, rows = L.rows ? L.rows.length : 0, lh = (L.bar ? 64 : 26 + rows * 16) * k + (L.note ? 14 * k : 0);
      const lx = cv.width - 14 * k - lw, ly = cv.height - 14 * k - lh - 22 * k;
      g.shadowColor = 'rgba(60,64,67,.35)'; g.shadowBlur = 8 * k; g.fillStyle = 'rgba(255,255,255,.96)'; g.fillRect(lx, ly, lw, lh); g.shadowColor = 'transparent';
      g.fillStyle = '#202124'; g.font = atlFace('500 {}px ' + ATL_SERIF, 12 * k); g.fillText(L.name, lx + 10 * k, ly + 18 * k);
      g.font = atlFace('400 {}px ' + ATL_SERIF, 11 * k);
      if (L.bar) {
        const gr = g.createLinearGradient(lx + 10 * k, 0, lx + lw - 10 * k, 0);
        for (const [p, c] of L.bar) gr.addColorStop(p, c);
        g.fillStyle = gr; g.fillRect(lx + 10 * k, ly + 28 * k, lw - 20 * k, 11 * k);
        g.fillStyle = '#5f6368'; g.textAlign = 'left'; g.fillText(L.ends[0], lx + 10 * k, ly + 54 * k);
        g.textAlign = 'right'; g.fillText(L.ends[1], lx + lw - 10 * k, ly + 54 * k); g.textAlign = 'left';
      } else L.rows.forEach((r, i) => {
        g.fillStyle = r.colour; g.fillRect(lx + 10 * k, ly + 28 * k + i * 16 * k - 7 * k, 11 * k, 10 * k);
        g.fillStyle = '#3c4043'; g.fillText(r.text, lx + 26 * k, ly + 28 * k + i * 16 * k + 2 * k);
      });
      if (L.note) { g.fillStyle = '#80868b'; g.font = atlFace('400 {}px ' + ATL_SERIF, 10 * k); g.fillText(L.note, lx + 10 * k, ly + lh - 7 * k); }
    }
    g.fillStyle = 'rgba(255,255,255,.85)'; const at = 'Victoria II campaign returns  ·  boundaries and names as they stand in the save';
    g.font = atlFace('400 {}px ' + ATL_SERIF, 10 * k); const aw = g.measureText(at).width;
    g.fillRect(cv.width - aw - 18 * k, cv.height - 18 * k, aw + 18 * k, 18 * k);
    g.fillStyle = '#5f6368'; g.textAlign = 'right'; g.fillText(at, cv.width - 8 * k, cv.height - 5 * k);
    g.restore();
  });
  return cv;
}
async function wmExport(btn) {
  const label = btn.textContent;
  btn.disabled = true; btn.textContent = 'Drawing…';
  try {
    await new Promise(r => setTimeout(r, 40));
    const top = Math.max(2, Math.floor(Math.min(ATL_KMAX, Math.sqrt(ATL_MAXPX / (WM.cssW * WM.cssH)), ATL_MAXSIDE / Math.max(WM.cssW, WM.cssH)) * .98 * 10) / 10);
    const ladder = [top, top * .75, 6, 4, 3, 2].filter((k, i, a) => k <= top + 1e-9 && a.findIndex(j => Math.abs(j - k) < k * .08) === i);
    let blob = null, last = null;
    for (const k of ladder) {
      try {
        const cv = await wmExportDraw(k);
        blob = await new Promise(res => cv.toBlob(res, 'image/png'));
        if (blob && blob.size) break;
        blob = null; last = new Error('the browser could not save a ' + cv.width + ' x ' + cv.height + ' picture');
      } catch (e) { last = e; console.warn('world map at ' + k + ' failed', e); }
      await new Promise(r => setTimeout(r, 80));
    }
    if (!blob) throw last || new Error('the map could not be drawn');
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = ('World ' + WM.date + (WM.layer ? ' ' + WM.layer.replace(/^\w:/, '') : '')).replace(/[^\w.-]+/g, '-').replace(/-+/g, '-') + '-map.png';
    document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 5000);
  } catch (e) { console.error(e); btn.title = 'The map could not be drawn: ' + e.message; }
  finally { btn.disabled = false; btn.textContent = label; }
}

/* ---------------- the tab ---------------- */
function wmSize() {
  const box = document.getElementById('wmbox'), cv = document.getElementById('wmcanvas');
  if (!box || !cv) return false;
  const w = Math.round(box.clientWidth) || 1000, h = Math.round(Math.max(440, Math.min(820, window.innerHeight - 250, w * .46)));
  const k = Math.min(2, window.devicePixelRatio || 1);
  if (w === WM.cssW && h === WM.cssH && k === WM.k) return false;
  const old = WM.cssW ? wmFrame() : null;
  WM.cssW = w; WM.cssH = h; WM.k = k;
  box.style.height = h + 'px';
  cv.width = Math.round(w * k); cv.height = Math.round(h * k);
  cv.style.width = w + 'px'; cv.style.height = h + 'px';
  if (old) { WM.ox = old.x0 + old.width / 2 - WM.cssW / wmScale() / 2; WM.oy = old.y0 + old.height / 2 - WM.cssH / wmScale() / 2; }
  wmClamp();
  return true;
}
function wmShow() {
  if (!WM.ready) return;
  wmSize();
  document.getElementById('wmdate').textContent = WM.date;
  if (wmNeeds()) { wmBlit(); wmSchedule(20); } else wmBlit();
  wmLegend(); wmReadout();
}
function wmInit() {
  const tab = document.getElementById('tab-webmap'), panel = document.getElementById('panel-webmap');
  if (!tab || !panel) return;
  if (!MAP) { tab.hidden = true; panel.querySelectorAll(':scope > section').forEach(s => { s.hidden = true; }); return; }
  mapDecoded();
  const save = document.getElementById('wmsave'), layer = document.getElementById('wmlayer');
  DATA.dates.forEach(d => save.add(new Option(d, d)));
  WM.date = DATA.lastDate; save.value = WM.date;
  // the same statistics the world map offers
  const src = document.getElementById('maplayer');
  if (src) for (const n of [...src.children]) layer.append(n.cloneNode(true));
  layer.value = '';
  WM.canvas = document.getElementById('wmcanvas');
  WM.ready = true;
  save.onchange = () => { WM.date = save.value; WM.pinned = null; wmReadout(); document.getElementById('wmdate').textContent = WM.date; wmSchedule(10); };
  layer.onchange = () => { WM.layer = layer.value; wmSchedule(10); };
  for (const [id, key] of [['wmnames', 'names'], ['wmcities', 'cities'], ['wmrails', 'rails'], ['wmprovs', 'provs'], ['wmseas', 'seas'], ['wmvalues', 'values']]) {
    const b = document.getElementById(id);
    b.onclick = () => { WM.show[key] = !WM.show[key]; b.setAttribute('aria-pressed', WM.show[key]); wmSchedule(10); };
  }
  document.getElementById('wmexport').onclick = e => wmExport(e.currentTarget);
  const cv = WM.canvas, box = document.getElementById('wmbox');
  const at = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('wheel', e => {
    e.preventDefault();
    const [x, y] = at(e);
    wmZoomAt(Math.exp(-Math.max(-200, Math.min(200, e.deltaY)) * .0016), x, y);
  }, {passive: false});
  cv.addEventListener('pointerdown', e => {
    if (e.button !== 0) return;
    cv.setPointerCapture(e.pointerId);
    WM.drag = {x: e.clientX, y: e.clientY, ox: WM.ox, oy: WM.oy, moved: false};
    document.getElementById('wmtip').hidden = true;
  });
  cv.addEventListener('pointermove', e => {
    const d = WM.drag;
    if (d) {
      const dx = e.clientX - d.x, dy = e.clientY - d.y;
      if (!d.moved && Math.hypot(dx, dy) < 4) return;
      d.moved = true; cv.classList.add('dragging');
      const sc = wmScale();
      wmSetView(WM.zoom, d.ox - dx / sc, d.oy - dy / sc);
      return;
    }
    const [x, y] = at(e); wmTip(x, y);
  });
  const up = e => {
    const d = WM.drag; WM.drag = null; cv.classList.remove('dragging');
    if (!d) return;
    if (!d.moved) { const [x, y] = at(e), p = wmProvinceAt(x, y); WM.pinned = p; wmReadout(); }
    else if (wmNeeds()) wmSchedule(30);
  };
  cv.addEventListener('pointerup', up);
  cv.addEventListener('pointercancel', up);
  cv.addEventListener('pointerleave', () => { document.getElementById('wmtip').hidden = true; });
  cv.addEventListener('dblclick', e => { const [x, y] = at(e); wmZoomAt(2, x, y); });
  document.getElementById('wmzoomin').onclick = () => wmZoomAt(1.8, WM.cssW / 2, WM.cssH / 2);
  document.getElementById('wmzoomout').onclick = () => wmZoomAt(1 / 1.8, WM.cssW / 2, WM.cssH / 2);
  document.getElementById('wmzoomreset').onclick = () => wmSetView(1, 0, 0);
  window.addEventListener('resize', () => { if (!panel.hidden && wmSize()) { wmBlit(); wmSchedule(200); } });
  wmReadout();
}

goodsPicker.set(topMovers(6));
drawChart();
drawMilPies(); drawMilTable();
drawFleetTable();
drawPopTable(); drawCultureTable(); drawPopChart();
refreshPopulation();
searchSelect(document.getElementById('cultagsel'), 'search nations');
searchSelect(document.getElementById('poptag'), 'search nations');
drawMarketTable();
drawSupply();
econInit();
mkInit(); ctInit();
navInit(); stInit(); geoInit(); indInit(); chInit(); wmInit();
searchSelect(document.getElementById('prodgood'), 'search goods');
if (TECH) drawTechTree();
if (WARS.length) drawWarTable();
searchSelect(document.getElementById('techtag'), 'search nations');
if (MAP) mapRender();
/* The label face is a web font, and a canvas measures with whatever is
   loaded when it asks: measure once the real face is in, not the fallback. */
try {
  document.fonts.load('600 20px "Barlow Condensed"').then(() => {
    mapNameWidth.clear(); mapNameCaches.clear();
    if (MAP) mapRender();
  }).catch(() => {});
} catch (e) { /* no font loading API: the fallback stays */ }
drawGreatPowers();

/* A tab with nothing behind it is worse than no tab. Technology and Wars
   already take themselves off the row when the campaign has none; the map
   and the great power ranking hide their own sections without a mod and
   left Nations on the row, selected, with an empty panel under it -- so a
   report built without a mod opened on a blank page and looked broken.
   Done here rather than beside the map because it has to run after
   everything that hides a section, and it is the same rule for all of
   them: a panel whose sections are all hidden is a tab not worth showing. */
tabs.forEach(t => {
  if (t.hidden) return;
  const panel = document.getElementById(t.getAttribute('aria-controls'));
  const sections = panel ? [...panel.querySelectorAll(':scope > section')] : [];
  if (sections.length && sections.every(s => s.hidden)) t.hidden = true;
});
const firstShown = tabs.find(t => !t.hidden);
if (firstShown) selectTab(firstShown.id);

/* Export the visible view; inline SVG styles so downloaded plots retain their
   colours without the report stylesheet. Canvas maps already contain pixels. */
async function graphPNG(source, title, subtitle, legend) {
  const isMap = source instanceof HTMLCanvasElement;
  const width = 1200;
  const box = isMap ? {width: source.width, height: source.height} : source.viewBox.baseVal;
  if (!box.width || !box.height) throw new Error('This view has not been drawn yet.');
  const height = Math.round(width * box.height / box.width);
  const canvas = document.createElement('canvas');
  const ctx = canvas.getContext('2d');
  // Wrap headings and legend entries before sizing; long coalition names and
  // modded unit lists must not be clipped from the exported image.
  function lines(text, font, limit) {
    ctx.font = font;
    const result = []; let line = '';
    for (const word of text.split(/\s+/)) {
      const next = line ? line + ' ' + word : word;
      if (line && ctx.measureText(next).width > limit) { result.push(line); line = word; }
      else line = next;
    }
    if (line) result.push(line);
    return result;
  }
  const titles = lines(title, 'bold 24px sans-serif', width - 48);
  const subtitles = lines(subtitle, '16px sans-serif', width - 48);
  const entries = legend.map(item => ({...item, lines: lines(item.text, '15px sans-serif', width - 76)}));
  const top = 24 + titles.length * 30 + subtitles.length * 23 + 18;
  const bottom = entries.reduce((n, item) => n + item.lines.length * 21 + 7, 0);
  canvas.width = width * 2;
  canvas.height = (top + height + bottom + 24) * 2;
  ctx.scale(2, 2);
  ctx.fillStyle = '#2A0F17'; ctx.fillRect(0, 0, canvas.width / 2, canvas.height / 2);
  let y = 30;
  ctx.fillStyle = '#E7C464'; ctx.font = 'bold 24px sans-serif';
  titles.forEach(line => { ctx.fillText(line, 24, y); y += 30; });
  ctx.fillStyle = '#C9AC80'; ctx.font = '16px sans-serif';
  subtitles.forEach(line => { ctx.fillText(line, 24, y); y += 23; });
  if (isMap) ctx.drawImage(source, 0, top, width, height);
  else {
    const clone = source.cloneNode(true);
    const originalNodes = [source, ...source.querySelectorAll('*')];
    const clonedNodes = [clone, ...clone.querySelectorAll('*')];
    const properties = ['fill','fill-opacity','stroke','stroke-width','stroke-opacity','stroke-dasharray',
      'stroke-linecap','stroke-linejoin','opacity','font-family','font-size','font-weight','font-style',
      'text-anchor','dominant-baseline','letter-spacing','visibility','display','paint-order'];
    originalNodes.forEach((node, i) => {
      const style = getComputedStyle(node);
      properties.forEach(property => clonedNodes[i].style.setProperty(property, style.getPropertyValue(property)));
    });
    clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg');
    clone.setAttribute('width', width); clone.setAttribute('height', height);
    clone.style.width = width + 'px'; clone.style.height = height + 'px';
    const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(clone)], {type:'image/svg+xml'}));
    try {
      const img = new Image();
      await new Promise((resolve, reject) => { img.onload = resolve; img.onerror = () => reject(new Error('Could not render this graph.')); img.src = url; });
      ctx.drawImage(img, 0, top, width, height);
    } finally { URL.revokeObjectURL(url); }
  }
  y = top + height + 18;
  ctx.font = '15px sans-serif';
  entries.forEach(item => {
    ctx.fillStyle = item.colour; ctx.fillRect(24, y - 11, 12, 12);
    ctx.fillStyle = '#F4E7CC';
    item.lines.forEach(line => { ctx.fillText(line, 46, y); y += 21; });
    y += 7;
  });
  return new Promise((resolve, reject) => canvas.toBlob(blob => blob ? resolve(blob) : reject(new Error('Could not create the PNG.')), 'image/png'));
}

// Figures share one export path, including the fleet view in the visualizer.
for (const source of document.querySelectorAll('figure > svg, #mapcanvas')) {
  const figure = source.closest('figure');
  const controls = document.createElement('div'); controls.className = 'controls export-controls';
  const button = document.createElement('button'); button.textContent = 'Export PNG';
  button.type = 'button'; button.setAttribute('aria-label', 'Export ' + (source.getAttribute('aria-label') || 'graph') + ' as PNG');
  const status = document.createElement('span'); status.className = 'note'; status.setAttribute('role', 'status');
  button.dataset.exportTarget = source.id;
  controls.append(button, status);
  const toolbar = figure.querySelector('.chart-toolbar');
  if (toolbar) toolbar.appendChild(controls);
  else figure.before(controls);
  button.onclick = async () => {
    button.disabled = true; status.textContent = 'Preparing PNG…';
    try {
      if (source.id === 'mapcanvas') mapStopPlay();
      const container = source.closest('section') || source.closest('[id^="compare-"]');
      const title = container?.querySelector('h2')?.textContent.trim() || source.getAttribute('aria-label') || 'Campaign graph';
      let subtitle = DATA.dates[0] + ' – ' + DATA.dates[DATA.dates.length - 1];
      let legend = [];
      if (source.id === 'popchart') subtitle += ' · ' + (focusedPopType ? gameName(focusedPopType) : 'All pop types');
      if (source.id === 'chart') subtitle += ' · ' + scaleBtn.textContent + (worldLine ? ' · World total included' : '');
      if (source.id === 'milpies') {
        subtitle = (milMode === 'army' ? 'Army' : 'Navy') + ' · ' + milView
          + (milMode === 'army' ? (milPotential ? ' · Potential' : ' · Current') : '')
          + ' · ' + sideLabel(sideA) + ' versus ' + sideLabel(sideB);
        legend = [...document.querySelectorAll('#millegend .slegend')].map(item => ({
          text: item.textContent.trim(), colour: getComputedStyle(item.querySelector('i')).backgroundColor}));
      }
      if (source.id === 'mapcanvas') subtitle = 'Current map view · ' + document.getElementById('mapzoom').textContent
        + ' · Occupation ' + (document.getElementById('mapocc').getAttribute('aria-pressed') === 'true' ? 'on' : 'off')
        + ' · Province borders ' + (document.getElementById('mapborders').getAttribute('aria-pressed') === 'true' ? 'on' : 'off');
      const blob = await graphPNG(source, title, subtitle, legend);
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a'); link.href = url;
      link.download = (title + (source.id === 'milpies' ? '-' + milMode + '-' + milView : '')).replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').slice(0, 120) + '.png';
      document.body.appendChild(link); link.click(); link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 60000);
      status.textContent = 'PNG ready.';
    } catch (error) { status.textContent = 'Export failed: ' + error.message; }
    finally { button.disabled = false; }
  };
}



window.campaign = DATA;
})().catch(bootFailed);
</script>
</body>
</html>
"""
