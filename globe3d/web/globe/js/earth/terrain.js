// The streamed terrain: a quadtree of Web Mercator tiles over the globe. Each tile is a mesh lifted by
// its elevation tile and drawn with its imagery, normal map and land mask; tiles split as the camera
// comes closer (by the size of their texels on screen), load in the background, and give way to
// their children only once all four are ready, so the ground never tears. Polar caps close the
// globe beyond the Mercator limit.
import * as THREE from 'three';
import { R_M, EXAG, M2R, MERC_MAX, dirOf, tileLat, tileLon, tileSizeM, radiusAt, latLonOf as latLonOfDir } from './geo.js';
import { terrainMaterial, evenLit, RAIL_BINS, emptyRailTexture, emptyUrbanTexture, LEVEL_SLOTS } from './terrainMaterial.js';

const DEG2RAD = Math.PI / 180;

export const IMG_MAX = 14, DEM_MAX = 13, WATER_MAX = 13, MAX_Z = 16;
const LAYER_VERSION = { img: 13, dem: 5, water: 9 };
const N = 32;                                 // mesh cells per tile side

// ---------------------------------------------------------------- fetching and decoding, off the main thread

/** a few workers fetch and decode the tiles (elevation into heights and normals, land masks into pixels) */
class TilePipe {
  constructor(n) {
    this.workers = [];
    this.waiting = new Map();
    this.next = 1;
    for (let i = 0; i < n; i++) {
      const w = new Worker(new URL('./tileWorker.js', import.meta.url), { type: 'module' });
      w.onmessage = e => {
        const cb = this.waiting.get(e.data.id);
        if (cb) { this.waiting.delete(e.data.id); cb(e.data); }
      };
      this.workers.push(w);
    }
    this.rr = 0;
  }
  get(kind, url, t) {
    return new Promise(res => {
      const id = this.next++;
      const w = this.workers[this.rr++ % this.workers.length];
      this.waiting.set(id, res);
      (t.reqs || (t.reqs = new Map())).set(id, w);
      w.postMessage({ id, kind, url, z: t.z, x: t.x, y: t.y });
    });
  }
  /** drops a tile's requests still in flight (the view has moved on from it) */
  abort(t) {
    if (!t.reqs) return;
    for (const [id, w] of t.reqs) w.postMessage({ abort: id });
  }
}

/** a tile's key in the map of tiles */
export const tileKey = (z, x, y) => (z * 131072 + x) * 131072 + y;

class Tile {
  constructor(z, x, y, parent) {
    this.z = z; this.x = x; this.y = y; this.parent = parent;
    this.key = z + '/' + x + '/' + y;
    this.children = null;
    this.state = 'new';
    this.lastUsed = 0;
    const n = 1 << z;
    this.lat0 = tileLat(y, z); this.lat1 = tileLat(y + 1, z);       // north, south
    this.lon0 = tileLon(x, z); this.lon1 = tileLon(x + 1, z);
    const cLat = tileLat(y + 0.5, z), cLon = (this.lon0 + this.lon1) / 2;
    this.centre = dirOf(cLat, cLon);
    let r = 0;
    for (const [la, lo] of [[this.lat0, this.lon0], [this.lat0, this.lon1], [this.lat1, this.lon0], [this.lat1, this.lon1], [this.lat0, cLon], [this.lat1, cLon], [cLat, this.lon0], [cLat, this.lon1]])
      r = Math.max(r, dirOf(la, lo).distanceTo(this.centre));
    this.geoRadius = r;
    this.radius = r + 9000 * EXAG * M2R;
    this.sizeM = tileSizeM(z, y);
    this.sphere = new THREE.Sphere(this.centre.clone(), this.radius);
  }
  /** the ancestor (or self) that has a layer of maximum zoom zmax, and the rect of this tile inside it */
  source(zmax) {
    let t = this, k = 0;
    while (t.z > zmax) { t = t.parent; k++; }
    const s = 1 / (1 << k);
    return { tile: t, rect: new THREE.Vector4((this.x - (t.x << k)) * s, (this.y - (t.y << k)) * s, s, s) };
  }
}

export class Terrain {
  constructor(globe) {
    this.globe = globe;
    this.levels = [];
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.tiles = new Map();
    this.loading = 0;
    this.queue = [];
    this.frameNo = 0;
    this.roots = [];
    for (let x = 0; x < 2; x++) for (let y = 0; y < 2; y++) this.roots.push(this.tile(1, x, y, null));
    this.frustum = new THREE.Frustum();
    this.projView = new THREE.Matrix4();
    this.visible = [];
    this.quality = globe.low ? 1.6 : 1.0;      // larger = coarser
    this.onTileShown = [];                      // callbacks (tile) when a tile's mesh is created
    // as many tiles in flight as the analyzer's ports allow (a browser opens six connections to one port)
    this.maxLoads = globe.low ? 10 : 64;
    this.cap = globe.low ? 260 : 1200;          // tiles kept, ready to be shown again
    this.bases = ['/tiles/'];
    this.pipe = new TilePipe(globe.low ? 2 : Math.max(3, Math.min(8, (navigator.hardwareConcurrency || 8) >> 1)));
    this.stillSince = 0;
    this.lastWarm = null;
    this.addCaps();
  }

  /** the analyzer serves tiles on several ports: spread over them, each tile always from the same */
  setPorts(ports) {
    if (!ports || ports.length < 2 || this.globe.low) return;
    this.bases = ports.map(p => 'http://127.0.0.1:' + p + '/tiles/');
  }

  baseFor(t) { return this.bases[((t.x * 7 + t.y * 13 + t.z) >>> 0) % this.bases.length]; }

  /** the detail asked of the ground: 0.75 (ultra) to 1.8 (low) texels a pixel */
  setQuality(q) {
    this.quality = q;
    for (const t of this.tiles.values()) t.lifted = null;
  }

  tile(z, x, y, parent) {
    const key = tileKey(z, x, y);
    let t = this.tiles.get(key);
    if (!t) { t = new Tile(z, x, y, parent); this.tiles.set(key, t); }
    return t;
  }

  /** the tile z/x/y if it is held (a number key: no string is made for each look-up) */
  held(z, x, y) { return this.tiles.get(tileKey(z, x, y)); }

  childrenOf(t) {
    if (!t.children) {
      t.children = [];
      for (let j = 0; j < 2; j++) for (let i = 0; i < 2; i++) t.children.push(this.tile(t.z + 1, t.x * 2 + i, t.y * 2 + j, t));
    }
    return t.children;
  }

  // ------------------------------------------------------------------ selection

  update() {
    this.frameNo++;
    const cam = this.globe.camera;
    {
      const target = this.globe.focus ? this.globe.focus.clone().normalize() : cam.position.clone().normalize();
      if (this.levelsChanged || this.levels.length && (!this.levelsAt0 || this.levelsAt0.angleTo(target) > 0.002)) this.shareLevels(target);
    }
    this.projView.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
    this.frustum.setFromProjectionMatrix(this.projView);
    const camPos = cam.position, D = camPos.length();
    this.horizon = Math.acos(Math.min(1, 1 / Math.max(D, 1.0000001))) + Math.acos(1 / (1 + 9000 * EXAG * M2R));
    this.camDir = camPos.clone().normalize();
    this.pxPerRad = this.globe.renderer.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360));
    this.camAlt = Math.max(1e-7, D - 1);
    const show = [];
    this.wanting = 0;
    for (const r of this.roots) this.visit(r, show);
    // hide all, then show the chosen
    for (const t of this.visible) if (t.mesh) t.mesh.visible = false;
    for (const t of show) { t.mesh.visible = true; t.lastUsed = this.frameNo; }
    this.visible = show;
    this.pump();
    if (this.frameNo % 30 === 0) this.evict();
    if (this.frameNo % 10 === 0) this.maintain();
    return show;
  }

  culled(t) {
    if (!this.frustum.intersectsSphere(t.sphere)) return true;
    const ang = Math.acos(Math.max(-1, Math.min(1, t.centre.dot(this.camDir))));
    return ang - Math.asin(Math.min(1, t.radius)) > this.horizon;
  }

  wantsSplit(t) {
    if (t.z >= MAX_Z) return false;
    if (t.z < 3) return true;
    // the distance to the tile as it lies (at its own height), not to its bounding sphere
    if (!t.lifted) t.lifted = t.centre.clone().multiplyScalar(radiusAt(t.hMean || 0));
    const d = Math.max(1e-7, this.globe.camera.position.distanceTo(t.lifted) - t.geoRadius * 0.85);
    const texel = t.sizeM / 256 * M2R;
    // toward the horizon, far beyond the camera's height, the haze softens the ground: it is asked for
    // a little less sharp there, which spares hundreds of tiles in a low, level view
    const far = Math.max(1, Math.sqrt(d / Math.max(1e-6, this.camAlt * 14)));
    return texel / d * this.pxPerRad > 1.15 * this.quality * far;
  }

  visit(t, show) {
    if (this.culled(t)) { t.lastUsed = this.frameNo; return; }
    t.lastUsed = this.frameNo;
    if (t.state !== 'ready') { if (t.state !== 'failed') this.wanting++; this.request(t, 0); return; }
    if (this.wantsSplit(t)) {
      const kids = this.childrenOf(t);
      let ready = true;
      for (const c of kids) {
        c.lastUsed = this.frameNo;
        if (c.state !== 'ready' && !this.culled(c)) { ready = false; if (c.state !== 'failed') this.wanting++; this.request(c, t.z + 1); }
      }
      if (ready) { for (const c of kids) this.visit(c, show); return; }
    }
    show.push(t);
  }

  request(t, priority) {
    // a tile that failed is asked for again soon, then less and less often (1.5 s, 3 s, 6 s ... 30 s)
    if (t.state === 'new' || t.state === 'failed' && performance.now() > t.retryAt) {
      t.state = 'queued';
      t.priority = priority;
      this.queue.push(t);
    }
  }

  pump() {
    if (!this.queue.length || this.loading >= this.maxLoads) return;
    // nearest and coarsest first; a tile no longer wanted leaves the queue, to be asked for afresh
    // whenever it is wanted again (a tile left 'queued' out of the queue would never load)
    const cam = this.globe.camera.position;
    this.queue = this.queue.filter(t => {
      if (t.state !== 'queued') return false;
      if (this.frameNo - t.lastUsed < 30) return true;
      t.state = 'new';
      return false;
    });
    for (const t of this.queue) t.order = (t.z * 0.15) + t.centre.distanceTo(cam) / Math.max(1e-4, t.radius);
    this.queue.sort((a, b) => a.order - b.order);
    while (this.loading < this.maxLoads && this.queue.length) {
      const t = this.queue.shift();
      if (t.state !== 'queued') continue;
      t.state = 'loading';
      this.loading++;
      t.loadStarted = this.frameNo;
      this.load(t).then(() => { t.state = 'ready'; t.fails = 0; }).catch(e => {
        // dropped because the view moved on: simply asked for again when wanted
        if (e.cancelled || t.state === 'new') { t.state = 'new'; return; }
        if (t.fails > 2) console.warn('tile', t.key, e.message);
        t.fails = (t.fails || 0) + 1;
        t.state = 'failed';
        t.retryAt = performance.now() + Math.min(30000, 1500 * 2 ** Math.min(5, t.fails - 1));
      }).finally(() => { t.reqs = null; this.loading--; this.pump(); });
    }
  }

  /** whether the whole view is loaded (for the render tests) */
  idle() { return this.loading === 0 && this.queue.length === 0 && this.wanting === 0; }

  /**
   * Tiles made from the bundled maps while a service was out of reach are asked for again, quietly,
   * until the real ones come; and once the view has been still a moment, the analyzer is asked to fetch
   * all of it down to the deepest zoom ahead of the browser.
   */
  maintain() {
    const now = performance.now();
    // the loads of tiles the view has left (a second unseen) are dropped, so that the connections go
    // to the ground now in view rather than to where the camera was
    if (this.loading > 0) {
      for (const t of this.tiles.values()) if (t.state === 'loading' && t.reqs && this.frameNo - t.lastUsed > 60) { this.pipe.abort(t); t.reqs = null; }
    }
    let refreshing = 0;
    for (const t of this.visible) {
      if (!t.fallback || t.refreshing || now < (t.refreshAt || 0)) continue;
      if (refreshing++ > 6) break;
      t.refreshing = true;
      this.reload(t).catch(() => {}).finally(() => { t.refreshing = false; t.refreshAt = performance.now() + 8000; });
    }
    const cam = this.globe.camera.position;
    if (!this.lastCam || this.lastCam.distanceTo(cam) > 1e-7) { this.lastCam = cam.clone(); this.stillSince = now; return; }
    if (now - this.stillSince < 700 || !this.visible.length || this.globe.low) return;
    let s = 90, n = -90, w = 540, e = -540, zMax = 0, zMin = 99;
    const cd = cam.clone().normalize();
    for (const t of this.visible) {
      if (t.centre.dot(cd) < 0.2) continue;
      s = Math.min(s, t.lat1); n = Math.max(n, t.lat0); w = Math.min(w, t.lon0); e = Math.max(e, t.lon1);
      zMax = Math.max(zMax, t.z); zMin = Math.min(zMin, t.z);
    }
    if (zMax === 0) return;
    const key = [s, w, n, e, zMax].map(v => v.toFixed(3)).join(',');
    if (key === this.lastWarm) return;
    this.lastWarm = key;
    const [cl, cn] = latLonOfDir(cd);
    fetch('api/tiles/warm?b=' + [s, w, n, e].map(v => v.toFixed(5)).join(',') + '&z=' + (zMin + 1) + ',' + IMG_MAX + '&c=' + cl.toFixed(5) + ',' + cn.toFixed(5)).catch(() => {});
  }

  // ------------------------------------------------------------------ loading

  /** fetches one layer of a tile; null where the service has nothing; throws when it failed */
  async fetchLayer(t, kind) {
    const ext = kind === 'img' ? '.jpg' : '.png';
    // (each layer's version in the address, so that a browser never shows a tile made the older way)
    const r = await this.pipe.get(kind, this.baseFor(t) + kind + '/' + t.key + ext + '?v=' + (LAYER_VERSION[kind] || 1), t);
    if (r.status === -2) { const e = new Error('cancelled'); e.cancelled = true; throw e; }
    if (r.status === 204 || r.status === 404) return null;
    if (r.status !== 200) throw new Error(kind + ' ' + r.status + (r.error ? ' ' + r.error : ''));
    return r;
  }

  imageTexture(bmp, srgb) {
    const x = new THREE.Texture(bmp);
    x.flipY = false;
    x.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
    x.anisotropy = this.globe.maxAniso;
    x.wrapS = x.wrapT = THREE.ClampToEdgeWrapping;
    x.needsUpdate = true;
    return x;
  }

  dataTexture(rgba, mips) {
    const tex = new THREE.DataTexture(rgba, 256, 256, THREE.RGBAFormat);
    tex.magFilter = THREE.LinearFilter;
    tex.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter;
    tex.generateMipmaps = !!mips;
    tex.anisotropy = this.globe.maxAniso;
    tex.flipY = false;
    tex.needsUpdate = true;
    return tex;
  }

  async load(t) {
    const z = t.z;
    const [img, dem, water] = await Promise.all([
      z <= IMG_MAX ? this.fetchLayer(t, 'img') : null,
      z <= DEM_MAX ? this.fetchLayer(t, 'dem') : null,
      z <= WATER_MAX ? this.fetchLayer(t, 'water') : null,
    ]);
    this.apply(t, img, dem, water, z);
    t.lifted = null;
    this.buildMesh(t);
    for (const f of this.onTileShown) f(t);
  }

  /** takes a tile's layers into textures (img: bitmap, dem: heights and normals, water: pixels and mask) */
  apply(t, img, dem, water, z) {
    t.fallback = !!(img && img.fallback || dem && dem.fallback || water && water.fallback);
    if (t.fallback && !t.refreshAt) t.refreshAt = performance.now() + 5000;
    if (img) {
      if (t.imgTex) t.imgTex.dispose();
      if (t.img && t.img.close) t.img.close();
      t.img = img.bmp;
      t.imgTex = this.imageTexture(img.bmp, true);
    }
    if (water) {
      if (t.waterTex) t.waterTex.dispose();
      t.waterTex = this.dataTexture(water.rgba, false);
      t.landA = water.landA;
      t.seaLand = water.seaLand || null;
    }
    if (z <= DEM_MAX) {
      if (dem) {
        if (t.nrmTex) t.nrmTex.dispose();
        t.heights = dem.heights;
        t.hMean = dem.hMean;
        t.nrmTex = this.dataTexture(dem.normals, true);
      } else if (!t.heights) {
        t.heights = new Float32Array(256 * 256);
        t.hMean = 0;
      }
    }
    if (t.hMean == null) t.hMean = t.parent ? t.parent.hMean || 0 : 0;
  }

  /** asks again for a tile made from the bundled maps; swaps in the real one when it comes */
  async reload(t) {
    if (t.state !== 'ready') return;
    const z = t.z;
    const [img, dem, water] = await Promise.all([
      z <= IMG_MAX ? this.fetchLayer(t, 'img') : null,
      z <= DEM_MAX ? this.fetchLayer(t, 'dem') : null,
      z <= WATER_MAX ? this.fetchLayer(t, 'water') : null,
    ]);
    if (t.state !== 'ready' || !t.mesh) return;
    const was = t.fallback;
    this.apply(t, img, dem, water, z);
    if (!was || t.fallback) return;
    // the real tile is here: rebuild its mesh (and those of the finer tiles that borrow from it)
    const rebuild = s => { if (s.mesh) { this.group.remove(s.mesh); s.mesh.geometry.dispose(); s.material.dispose(); s.mesh = null; this.buildMesh(s); for (const f of this.onTileShown) f(s); } for (const c of s.children || []) if (c.state === 'ready') rebuild(c); };
    rebuild(t);
  }

  /** height in metres at a tile-local position (u, v in [0, 1]), from this tile's or an ancestor's elevation */
  heightIn(t, u, v) {
    const { tile: s, rect } = t.source(DEM_MAX);
    if (!s.heights) return 0;
    const x = (rect.x + u * rect.z) * 256 - 0.5, y = (rect.y + v * rect.w) * 256 - 0.5;
    const x0 = Math.max(0, Math.min(254, Math.floor(x))), y0 = Math.max(0, Math.min(254, Math.floor(y)));
    const fx = Math.max(0, Math.min(1, x - x0)), fy = Math.max(0, Math.min(1, y - y0));
    const h = s.heights;
    return (h[y0 * 256 + x0] * (1 - fx) + h[y0 * 256 + x0 + 1] * fx) * (1 - fy) + (h[(y0 + 1) * 256 + x0] * (1 - fx) + h[(y0 + 1) * 256 + x0 + 1] * fx) * fy;
  }

  buildMesh(t) {
    const g = this.geometryOf(t);
    this.finishMesh(t, g);
  }

  /** a tile's mesh: its vertices on the ground (levelled where the ground is levelled), with skirts */
  geometryOf(t) {
    const V = N + 1, count = V * V + 4 * V;
    const pos = new Float32Array(count * 3), nor = new Float32Array(count * 3), uv = new Float32Array(count * 2);
    const c = t.centre, v = new THREE.Vector3();
    const n = 1 << t.z;
    const skirt = Math.max(30, t.sizeM * 0.02) * EXAG * M2R;
    const lv = this.levelsNear(c, t.geoRadius);
    let k = 0;
    const put = (i, j, drop) => {
      const u = i / N, w = j / N;
      const lat = tileLat(t.y + w, t.z), lon = tileLon(t.x + u, t.z);
      dirOf(lat, lon, v);
      let h = this.heightIn(t, u, w);
      if (lv.length) h = this.levelled(h, v, lv);
      nor[k * 3] = v.x; nor[k * 3 + 1] = v.y; nor[k * 3 + 2] = v.z;
      v.multiplyScalar(radiusAt(h) - drop).sub(c);
      pos[k * 3] = v.x; pos[k * 3 + 1] = v.y; pos[k * 3 + 2] = v.z;
      uv[k * 2] = u; uv[k * 2 + 1] = w;
      k++;
    };
    for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) put(i, j, 0);
    // skirts: the edge again, lowered, hides cracks between levels
    const edges = [[i => [i, 0]], [i => [i, N]], [i => [0, i]], [i => [N, i]]];
    const skirtStart = k;
    for (const [f] of edges) for (let i = 0; i <= N; i++) { const [a, b] = f(i); put(a, b, skirt); }
    const idx = [];
    for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
      const a = j * V + i, b = a + 1, d = a + V, e = d + 1;
      idx.push(a, d, b, b, d, e);
    }
    const edgeIdx = [i => i, i => N * V + i, i => i * V, i => i * V + N];
    edgeIdx.forEach((f, s) => {
      for (let i = 0; i < N; i++) {
        const a = f(i), b = f(i + 1), a2 = skirtStart + s * V + i, b2 = a2 + 1;
        idx.push(a, b, a2, b, b2, a2, a, a2, b, b, a2, b2);      // both windings: the skirt shows from either side
      }
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
    g.setIndex(idx);
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), t.radius * 1.2);
    return g;
  }

  finishMesh(t, g) {
    const n = 1 << t.z;
    const c = t.centre;
    const m = terrainMaterial(this.globe.shared);
    const own = m.userData.own;
    const img = t.source(IMG_MAX), nrm = t.source(DEM_MAX), wat = t.source(WATER_MAX);
    own.tImg.value = img.tile.imgTex || this.globe.blankImg; own.uImgRect.value.copy(img.rect);
    own.tNrm.value = nrm.tile.nrmTex || this.globe.flatNrm; own.uNrmRect.value.copy(nrm.rect);
    own.tWater.value = wat.tile.waterTex || this.globe.blankWater; own.uWaterRect.value.copy(wat.rect);
    own.uWaterZ.value = wat.tile.z;
    own.uTileZ.value = t.z;
    own.uTileSizeM.value = 2 * Math.PI * R_M / n;
    // wave phase origin, in Mercator metres modulo the waves' 1 km period
    own.uWaveOrigin.value.set(((t.x * 2 * Math.PI * R_M / n) % 1000), ((t.y * 2 * Math.PI * R_M / n) % 1000));
    own.uFieldOrigin.value.set(((t.x * 2 * Math.PI * R_M / n) % 10000), ((t.y * 2 * Math.PI * R_M / n) % 10000));
    const mesh = new THREE.Mesh(g, m);
    mesh.position.copy(c);
    mesh.receiveShadow = true;
    mesh.frustumCulled = false;
    mesh.visible = false;
    mesh.userData.tile = t;
    t.mesh = mesh;
    t.material = m;
    this.group.add(mesh);
  }

  /** sets a tile's road data texture (from the road layer) */
  setRoads(t, tex, count) {
    if (!t.material) return;
    t.material.userData.own.tRoad.value = tex || emptyRailTexture();
    t.material.userData.own.uRoadCount.value = count;
  }

  /** sets a tile's texture of the towns' streets and yards (from the towns) */
  setUrban(t, tex) {
    if (!t.material) return;
    if (t.urbanTex && t.urbanTex !== tex) t.urbanTex.dispose();
    t.urbanTex = tex || null;
    t.material.userData.own.tUrban.value = tex || emptyUrbanTexture();
    t.material.userData.own.uUrban.value = tex ? 1 : 0;
  }

  // ------------------------------------------------------------------ levelled ground

  /**
   * Levels the ground for what stands on it (a fort, a works): flat at h metres within r0 of a place,
   * blended back to the land between r0 and r1 (radians), as the earthworks of the period cut and banked
   * it. The tiles under it are drawn again, and every height asked for there (houses, trees, railways)
   * is the levelled one.
   */
  addLevel(dir, r0, r1, h) { return this.addLevels([[dir, r0, r1, h]])[0]; }

  removeLevel(L) { this.removeLevels([L]); }

  /** the tiles under some levels, their ground laid again (their textures and painting kept) */
  relevel(...list) {
    for (const s of this.tiles.values()) {
      if (s.state !== 'ready' || !s.mesh) continue;
      if (!list.some(L => s.centre.angleTo(L.dir) <= L.r1 + s.geoRadius)) continue;
      const old = s.mesh.geometry;
      s.mesh.geometry = this.geometryOf(s);
      old.dispose();
    }
    this.levelsChanged = true;
  }

  /** a level that holds at once for every height asked, its ground laid again later (relevel) */
  addLevelQuiet(dir, r0, r1, h) {
    const [lat, lon] = latLonOfDir(dir);
    const dLat = r1 / DEG2RAD, dLon = dLat / Math.max(0.05, Math.cos(lat * DEG2RAD));
    const L = { dir: dir.clone().normalize(), r0, r1, h, lat, lon, dLat, dLon };
    this.levels.push(L);
    this.gridLevel(L, true);
    return L;
  }

  /** the levels by one-degree cell (a level in each cell its box touches) */
  gridLevel(L, add) {
    const g = this.levelGrid || (this.levelGrid = new Map());
    for (let la = Math.floor(L.lat - L.dLat); la <= Math.floor(L.lat + L.dLat); la++)
      for (let lo = Math.floor(L.lon - L.dLon); lo <= Math.floor(L.lon + L.dLon); lo++) {
        const k = la * 1000 + ((lo % 360) + 360) % 360;
        let list = g.get(k);
        if (add) { if (!list) g.set(k, list = []); list.push(L); }
        else if (list) { const i = list.indexOf(L); if (i >= 0) list.splice(i, 1); if (!list.length) g.delete(k); }
      }
  }

  /** several levels at once (one laying of the ground under them) */
  addLevels(specs) {
    const out = specs.map(([dir, r0, r1, h]) => this.addLevelQuiet(dir, r0, r1, h));
    if (out.length) this.relevel(...out);
    return out;
  }

  removeLevels(list) {
    const set = new Set(list);
    const gone = this.levels.filter(L => set.has(L));
    if (!gone.length) return;
    this.levels = this.levels.filter(L => !set.has(L));
    for (const L of gone) this.gridLevel(L, false);
    this.relevel(...gone);
  }

  /** the levels nearest the view, for the ground's shading (their platforms lit as flat as they are) */
  shareLevels(target) {
    const u = this.globe.shared;
    const list = this.levelsNear(target, 0.012).map(L => [L, L.dir.angleTo(target)]).sort((a, b) => a[1] - b[1]).slice(0, LEVEL_SLOTS).map(x => x[0]);
    list.forEach((L, i) => u.uLevels.value[i].set(L.dir.x * (1 + L.r0), L.dir.y * (1 + L.r0), L.dir.z * (1 + L.r0), L.r1));
    u.uLevelN.value = list.length;
    this.levelsChanged = false;
    this.levelsAt0 = target.clone();
  }

  /** a height (metres) at a place (a unit vector), as the levels near it leave it */
  levelled(h, v, list = this.levels) {
    for (const L of list) {
      const d = v.angleTo(L.dir);
      if (d >= L.r1) continue;
      const w = d <= L.r0 ? 1 : 1 - THREE.MathUtils.smoothstep(d, L.r0, L.r1);
      h += (L.h - h) * w;
    }
    return h;
  }

  /** the levels within r (radians) of a place */
  levelsNear(c, r) {
    if (!this.levels.length) return [];
    if (this.levels.length < 64 || r > 0.05) return this.levels.filter(L => L.dir.angleTo(c) < L.r1 + r);
    const [lat, lon] = latLonOfDir(c);
    const dLat = r / DEG2RAD + 0.2, dLon = dLat / Math.max(0.05, Math.cos(lat * DEG2RAD));
    const seen = new Set(), out = [];
    for (let la = Math.floor(lat - dLat); la <= Math.floor(lat + dLat); la++)
      for (let lo = Math.floor(lon - dLon); lo <= Math.floor(lon + dLon); lo++)
        for (const L of (this.levelGrid && this.levelGrid.get(la * 1000 + ((lo % 360) + 360) % 360)) || [])
          if (!seen.has(L)) { seen.add(L); if (L.dir.angleTo(c) < L.r1 + r) out.push(L); }
    return out;
  }

  /** the levels whose ground may hold a place */
  levelsAt(lat, lon) {
    let out = null;
    const list = this.levelGrid && this.levelGrid.get(Math.floor(lat) * 1000 + ((Math.floor(lon) % 360) + 360) % 360);
    if (!list) return null;
    for (const L of list) {
      if (Math.abs(lat - L.lat) > L.dLat || Math.abs(((lon - L.lon + 540) % 360) - 180) > L.dLon) continue;
      (out || (out = [])).push(L);
    }
    return out;
  }

  /** sets a tile's railway data texture (from the railway layer) */
  setRails(t, tex, count) {
    if (!t.material) return;
    t.material.userData.own.tRail.value = tex || emptyRailTexture();
    t.material.userData.own.uRailCount.value = count;
  }

  evict() {
    const held = [...this.tiles.values()].filter(t => t.state === 'ready');
    const cap = this.cap;
    if (held.length < cap) return;
    const old = held.filter(t => t.z > 2 && this.frameNo - t.lastUsed > 20 && !(t.children && t.children.some(c => c.state === 'ready' || c.state === 'loading')));
    old.sort((a, b) => a.lastUsed - b.lastUsed);
    for (const t of old.slice(0, Math.max(0, held.length - cap * 0.7))) this.dispose(t);
  }

  /** frees a tile's meshes and textures; it can be loaded again later */
  dispose(t) {
    if (t.mesh) { this.group.remove(t.mesh); t.mesh.geometry.dispose(); t.material.dispose(); }
    for (const k of ['imgTex', 'nrmTex', 'waterTex', 'railTex', 'roadTex', 'urbanTex']) if (t[k]) { t[k].dispose(); t[k] = null; }
    if (t.img && t.img.close) t.img.close();
    t.img = t.landA = t.seaLand = t.heights = t.mesh = t.material = null;
    t.fallback = false; t.refreshAt = 0;
    t.state = 'new';
    for (const f of this.onTileDisposed || []) f(t);
  }

  // ------------------------------------------------------------------ the poles

  addCaps() {
    // beyond 85 degrees: the Arctic's pack ice and Antarctica's ice sheet
    const mk = (north) => {
      const g = new THREE.BufferGeometry();
      const pos = [], nor = [], idx = [];
      const rings = 8, seg = 96;
      for (let r = 0; r <= rings; r++) {
        const lat = (north ? 1 : -1) * (MERC_MAX - 0.02 + (90 - MERC_MAX) * r / rings);
        for (let s = 0; s <= seg; s++) {
          const v = dirOf(lat, -180 + 360 * s / seg);
          const rr = north ? 1 + 2 * M2R : 1 + 2800 * EXAG * M2R * (r / rings) ** 0.5;
          pos.push(v.x * rr, v.y * rr, v.z * rr); nor.push(v.x, v.y, v.z);
        }
      }
      for (let r = 0; r < rings; r++) for (let s = 0; s < seg; s++) {
        const a = r * (seg + 1) + s, b = a + 1, c = a + seg + 1, d = c + 1;
        if (north) idx.push(a, c, b, b, c, d); else idx.push(a, b, c, b, d, c);
      }
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      g.setIndex(idx);
      const m = evenLit(new THREE.MeshStandardMaterial({ color: north ? 0xdfe8ef : 0xf2f5f8, roughness: 0.75 }), this.globe.shared);
      const mesh = new THREE.Mesh(g, m);
      this.globe.scene.add(mesh);
      return mesh;
    };
    this.caps = [mk(true), mk(false)];
  }
}
