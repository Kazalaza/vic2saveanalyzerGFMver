import {
  CesiumWidget, Color, Cartesian3, Rectangle, GeographicTilingScheme, HeightmapTerrainData,
  SingleTileImageryProvider, ImageryLayer, Math as CMath, SkyAtmosphere, Ellipsoid, TerrainProvider, Cartographic
} from "@cesium/engine";
import { Event as CEvent } from "@cesium/core";
import { Resource, JulianDate } from "@cesium/engine";
import widgetCss from "@cesium/engine/Source/Widget/CesiumWidget.css";
{ const st = document.createElement("style"); st.textContent = widgetCss; document.head.appendChild(st); }
// Cesium reads three small JSON files with XHR, which a file:// page may not do; they are embedded and handed over here
const loadOrig = Resource._Implementations.loadWithXhr;
Resource._Implementations.loadWithXhr = function (url, responseType, method, data, headers, deferred) {
  const m = /Assets\/(approximateTerrainHeights\.json|IAU2006_XYS\/IAU2006_XYS_\d+\.json)/.exec(String(url));
  if (m && window.EMBED_ASSETS) {
    const txt = window.EMBED_ASSETS[m[1]];
    if (txt == null) deferred.reject(new Error('not embedded: ' + m[1])); else deferred.resolve(responseType === 'json' ? JSON.parse(txt) : txt);
    return;
  }
  return loadOrig.apply(this, arguments);
};

// a hand-made terrain provider: rolling hills, 65 x 65 heights per tile, so the heightmap worker has to run
class HillTerrain {
  constructor() {
    this.tilingScheme = new GeographicTilingScheme();
    this.ready = true; this.readyEvent = new CEvent(); this.errorEvent = new CEvent();
    this.hasWaterMask = false; this.hasVertexNormals = false; this.credit = undefined; this.availability = undefined;
  }
  getLevelMaximumGeometricError(level) { return 6378137 * 2 * Math.PI * 0.25 / (65 * (1 << level)); }
  getTileDataAvailable() { return true; }
  loadTileDataAvailability() { return undefined; }
  requestTileGeometry(x, y, level) {
    const W = 65, h = new Float32Array(W * W), r = this.tilingScheme.tileXYToRectangle(x, y, level);
    for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) {
      const lon = CMath.toDegrees(r.west + (r.east - r.west) * i / (W - 1)), lat = CMath.toDegrees(r.north - (r.north - r.south) * j / (W - 1));
      h[j * W + i] = 2500 * Math.max(0, Math.sin(lon * 0.9) * Math.cos(lat * 1.3)) ** 1.5;
    }
    return Promise.resolve(new HeightmapTerrainData({buffer: h, width: W, height: W, childTileMask: 15, structure: {heightScale: 1, heightOffset: 0, elementsPerHeight: 1, stride: 1, elementMultiplier: 256, isBigEndian: false}}));
  }
}

window.spikeHeight = (lon, lat) => window._w.scene.globe.getHeight(Cartographic.fromDegrees(lon, lat));
window.spikeView = (lon, lat, h, pitch, heading) => { window._w.camera.setView({destination: Cartesian3.fromDegrees(lon, lat, h), orientation: {heading: CMath.toRadians(heading || 0), pitch: CMath.toRadians(pitch), roll: 0}}); };
window.spike = async function () {
  const w = new CesiumWidget(document.getElementById('c'), {
    baseLayer: false, terrainProvider: new HillTerrain(), skyBox: false, skyAtmosphere: new SkyAtmosphere(), contextOptions: {webgl: {alpha: false}},
    msaaSamples: 1, useBrowserRecommendedResolution: false,
  });
  const cv = document.createElement('canvas'); cv.width = 1024; cv.height = 512; const x = cv.getContext('2d');
  const g = x.createLinearGradient(0, 0, 1024, 0); g.addColorStop(0, '#3a6'); g.addColorStop(0.5, '#cb8'); g.addColorStop(1, '#37a'); x.fillStyle = g; x.fillRect(0, 0, 1024, 512);
  const prov = await SingleTileImageryProvider.fromUrl(cv.toDataURL(), {rectangle: Rectangle.fromDegrees(-180, -90, 180, 90)});
  w.imageryLayers.addImageryProvider(prov);
  w.scene.globe.enableLighting = true; w.scene.globe.showGroundAtmosphere = true; w.scene.globe.baseColor = Color.fromCssColorString('#10243a');
  w.camera.setView({destination: Cartesian3.fromDegrees(10, 20, 3500000)});
  w.clock.currentTime = JulianDate.fromIso8601('2000-06-21T10:00:00Z'); w.clock.shouldAnimate = false;
  window._w = w;
  return 'started';
};
