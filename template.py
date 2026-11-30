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
    <button class="tab" role="tab" id="tab-country" aria-controls="panel-country" aria-selected="false">Countries</button>
    <button class="tab" role="tab" id="tab-compare" aria-controls="panel-compare" aria-selected="false">Compare</button>
    <button class="tab" role="tab" id="tab-pops" aria-controls="panel-pops" aria-selected="false">Population</button>
    <button class="tab" role="tab" id="tab-military" aria-controls="panel-military" aria-selected="false">Military</button>
    <button class="tab" role="tab" id="tab-wars" aria-controls="panel-wars" aria-selected="false">Wars</button>
    <button class="tab" role="tab" id="tab-tech" aria-controls="panel-tech" aria-selected="false">Technology</button>
    <button class="tab" role="tab" id="tab-economy" aria-controls="panel-economy" aria-selected="false">Economy</button>
    <button class="tab" role="tab" id="tab-market" aria-controls="panel-market" aria-selected="false">Market</button>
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
              <button id="popstatenames" aria-pressed="false" title="Write each state's name on the map, as it is called in this save">State names</button>
              <button id="popcname" aria-pressed="false" title="Write the country's own name across its land">Country name</button>
              <button id="popborders" aria-pressed="true" title="Draw the borders between this country's states">State borders</button>
              <button id="popcities" aria-pressed="false" title="Mark the largest cities in view with a dot and a name: the most populous provinces of this country">Cities</button>
              <button id="popgray" aria-pressed="false" title="Paint every other country in plain grey, so only this country stands out">Gray out others</button>
              <button id="popvalues" aria-pressed="true" title="Write each state's figure on the map when colouring by a statistic">Values</button>
              <select id="poplayer" aria-label="Colour the map by" title="Colour the map by a statistic, province by province"><option value="">Nation colours</option></select>
              <button id="poplayerscope" aria-pressed="true" title="Scale the layer's colours to this country's own provinces, so a small country is not all one colour next to the whole world">Country scale</button>
              <button id="popexport" title="Save a styled picture of this view as a PNG: the map on a poster with a title, shallows round the coast and a halo round the country, with the names and shading you have switched on">Export map</button></div>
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
const VIEW_SAVE_SELECTS = {'tab-nations': 'mapsave', 'tab-pops': 'popsave', 'tab-military': 'milsave',
  'tab-tech': 'techsave', 'tab-economy': 'econsave', 'tab-market': 'prodsave', 'tab-country': 'ctsave'};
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
  // What a nation made, from the Economy tab: the dollar estimate, and the game's own output beside it
  {key: 'e:gdp', label: 'GDP (estimated, 1990 $)', scale: 'log', kind: 'usd'},
  {key: 'e:gdppc', label: 'GDP per capita (estimated, 1990 $)', scale: 'lin', kind: 'usdpc'},
  {key: 'e:share', label: 'Share of world GDP (estimated)', scale: 'log', kind: 'share'},
  {key: 'e:output', label: 'Output (game units)', scale: 'log', kind: 'count'},
  {key: 'e:pc', label: 'Output per capita (game units)', scale: 'lin', kind: 'num3'},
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
  {key: 'p:gdp', label: 'Output by state', level: 'province', kind: 'count', scale: 'log', output: true},
  {key: 'p:gdppc', label: 'Output per 1,000 people (by state)', level: 'province', kind: 'count', scale: 'lin', output: true},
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
    out = new Map();
    for (const s of states.values()) {
      const e = {g: s.made + s.fac, made: s.made, fac: s.fac, pop: s.pop, pc: s.pop > 0 ? (s.made + s.fac) / s.pop * 1000 : 0};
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
    return e ? (key === 'p:gdp' ? e.g : e.pc) : 0;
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
    if (!e) return bit('Output', 'no figure');
    const f = v => mapLayerFormat({def: {kind: 'count'}}, v);
    return bit('Output in state', f(e.g) + ' a day') + bit('Per 1,000 people', f(e.pc)) + bit('Factories', f(e.fac));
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
const MAP_ECON_KEY = {'e:gdp': 'gdp', 'e:gdppc': 'gdppc', 'e:share': 'gdpShare', 'e:output': 'output', 'e:pc': 'pc'};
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
      const fmt = v => P.def.kind === 'pct' ? (v * 100).toFixed(0) + '%' : mapLayerFormat({def: {kind: 'count'}}, v);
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
function populationStateFigures(date,index,key){
  const d=mapProvinceData(date),def=MAP_LAYERS.find(l=>l.key===key);
  if(!d||!def)return null;
  const ex=mapProvinceExtra(date),owners=mapOwners[date].own,agg=new Map();
  for(let i=0;i<d.n;i++){
    const pid=d.pid[i];
    if(owners.get(pid)!==index)continue;
    const r=populationRegionOf(pid);
    let a=agg.get(r);
    if(!a){a={sum:0,wsum:0,w:0,max:0,n:0,words:new Map()};agg.set(r,a);}
    a.w+=d.size[i];a.n++;
    if(def.kind==='cat'){
      const arr=mapCatArrays(d,def.field),w=arr.w[i];
      a.words.set(w,(a.words.get(w)||0)+d.size[i]);a.share=arr.s[i];
    }else{
      const v=mapProvValue(key,d,i,ex);
      a.sum+=v;a.wsum+=v*d.size[i];a.max=Math.max(a.max,v);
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
  const fmt=v=>P.def.kind==='pct'?(v*100).toFixed(0)+'%':mapLayerFormat({def:{kind:'count'}},v);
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
    const cv=await populationExportDraw();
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
      else table[p]=shade(populationRegionOf(p)??p);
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
    if(id==='popcname')popShowCountryName=now;else if(id==='popborders')popShowBorders=now;else if(id==='popinsets')popInsets=now;else popShowCities=now;
    refreshPopulation();};
  return v;
};
let popShowCountryName=popSwitch('popcname','popCountryName',false);
let popShowBorders=popSwitch('popborders','popBorders',true);
let popShowCities=popSwitch('popcities','popCities',false);
let popInsets=popSwitch('popinsets','popInsets',true);
let popShowStates=false;
try{popShowStates=localStorage.getItem('popStateNames')==='1';}catch(e){}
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
      if (!tabs[at].hidden) break;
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
    econH('p', {class: 'note', text: 'Ruling party and the reforms passed are not stored in this report yet.'}));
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
  host.append(econH('div', {class: 'ct-grid'}, govBox, popBox, ecoBox, milBox, techBox, dipBox));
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
