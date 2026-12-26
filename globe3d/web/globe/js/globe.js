// The globe: renderer, camera and sun, the streamed terrain of the real Earth, the sky, and the game's
// map carried on them (province, fill and warp textures, and the per-province data the map modes paint).
import * as THREE from 'three';
import { Terrain } from './earth/terrain.js';
import { Atmosphere } from './earth/atmosphere.js';
import { sharedUniforms, evenLit } from './earth/terrainMaterial.js';
import { radiusAt, latLonOf, tileXY, dirOf, R_M, EXAG, M2R } from './earth/geo.js';

// ?quality=low: lighter rendering (used by the automated render tests)
export const LOW = new URLSearchParams(location.search).get('quality') === 'low';

export class Globe {
  constructor(container) {
    this.container = container;
    this.low = LOW;
    // an ordinary depth buffer, its near and far planes fitted to the view each frame (see controls): a
    // logarithmic one would write the depth of every pixel from its shader, which turns off the graphics
    // card's early depth test, so that every hidden house and tree would be shaded in full (?logdepth=1
    // brings it back, should a card show the ground flickering through what stands on it)
    const logDepth = new URLSearchParams(location.search).get('logdepth') === '1';
    this.renderer = new THREE.WebGLRenderer({ antialias: !LOW, logarithmicDepthBuffer: logDepth, powerPreference: 'high-performance', preserveDrawingBuffer: LOW });
    this.renderer.setPixelRatio(LOW ? 1 : Math.min(window.devicePixelRatio, 2));
    this.renderer.setSize(container.clientWidth, container.clientHeight);
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.0;
    this.renderer.shadowMap.enabled = true;
    this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    // the shadows are drawn again only when they change (see updateSun), not with every frame
    this.renderer.shadowMap.autoUpdate = false;
    container.appendChild(this.renderer.domElement);
    this.maxAniso = this.renderer.capabilities.getMaxAnisotropy();
    this.scene = new THREE.Scene();
    this.scene.background = new THREE.Color(0x000000);
    this.camera = new THREE.PerspectiveCamera(38, container.clientWidth / container.clientHeight, 1e-5, 200);
    this.clock = new THREE.Clock();
    this.onFrame = [];
    this.shared = sharedUniforms();
    this.uniforms = this.shared;
    this.sunDir = this.shared.uSunDir.value.set(0.6, 0.35, 0.72).normalize();
    // the sun: one light for the whole globe, its shadows only near the camera
    this.sunLight = new THREE.DirectionalLight(0xfff4e6, 3.2);
    this.sunLight.castShadow = true;
    const sc = this.sunLight.shadow;
    // (the biases are set each frame, to the size of a texel of the shadow map on the ground)
    sc.mapSize.set(LOW ? 1024 : 4096, LOW ? 1024 : 4096);
    this.scene.add(this.sunLight, this.sunLight.target);
    window.addEventListener('resize', () => this.resize());
    this.placeholders();
  }

  placeholders() {
    const blank = (rgba) => {
      const t = new THREE.DataTexture(new Uint8Array(rgba), 1, 1, THREE.RGBAFormat);
      t.needsUpdate = true;
      return t;
    };
    this.blankImg = blank([40, 60, 40, 255]);
    this.blankImg.colorSpace = THREE.SRGBColorSpace;
    this.flatNrm = blank([128, 255, 128, 128]);
    this.blankWater = blank([0, 0, 0, 255]);
  }

  resize() {
    const w = this.container.clientWidth, h = this.container.clientHeight;
    this.renderer.setSize(w, h);
    this.camera.aspect = w / h;
    this.camera.updateProjectionMatrix();
  }

  /**
   * Sets up the game's map on the Earth: the province and fill (nearest land) textures, the warp
   * (real place -> map pixel) and the data textures of the map modes. Then the terrain and the sky.
   */
  build({ provinces, fill, warp, dataW, dataH, mapW, mapH }) {
    const nearest = (img) => {
      const t = new THREE.Texture(img);
      t.flipY = false;
      t.minFilter = t.magFilter = THREE.NearestFilter;
      t.generateMipmaps = false;
      t.colorSpace = THREE.NoColorSpace;
      t.needsUpdate = true;
      return t;
    };
    const s = this.shared;
    s.tProv.value = nearest(provinces);
    s.tFill.value = nearest(fill);
    const w = new THREE.DataTexture(warp, 1440, 720, THREE.RGFormat, THREE.FloatType);
    w.minFilter = w.magFilter = THREE.NearestFilter;
    w.needsUpdate = true;
    s.tWarp.value = w;
    s.uProvSize.value.set(mapW, mapH);
    const mk = () => {
      const t = new THREE.DataTexture(new Uint8Array(dataW * dataH * 4), dataW, dataH, THREE.RGBAFormat);
      t.minFilter = t.magFilter = THREE.NearestFilter;
      t.colorSpace = THREE.NoColorSpace;
      t.needsUpdate = true;
      return t;
    };
    this.dataTex = mk(); this.infoTex = mk(); this.ctrlTex = mk(); this.rgoTex = mk();
    s.tData.value = this.dataTex; s.tInfo.value = this.infoTex; s.tCtrl.value = this.ctrlTex; s.tRgo.value = this.rgoTex;
    s.uDataW.value = dataW;
    this.addBase();
    this.terrain = new Terrain(this);
    this.atmosphere = new Atmosphere(this);
  }

  /** a low-resolution Earth under everything, until the first tiles arrive */
  addBase() {
    const tex = new THREE.TextureLoader().load('/earth/bluemarble.jpg');
    tex.colorSpace = THREE.SRGBColorSpace;
    const g = new THREE.SphereGeometry(0.9992, 128, 64);
    // SphereGeometry's seam faces -z at u = 0; our longitude 0 faces +z
    g.rotateY(-Math.PI / 2);
    this.base = new THREE.Mesh(g, evenLit(new THREE.MeshStandardMaterial({ map: tex, roughness: 0.9 }), this.shared));
    this.scene.add(this.base);
  }

  setData(colour, info, ctrl) {
    this.dataTex.image.data.set(colour);
    this.dataTex.needsUpdate = true;
    if (info) { this.infoTex.image.data.set(info); this.infoTex.needsUpdate = true; }
    if (ctrl) { this.ctrlTex.image.data.set(ctrl); this.ctrlTex.needsUpdate = true; }
  }

  // ------------------------------------------------------------------ the ground

  /** the finest held tile at a place that passes a test, and the place's position within it */
  finest(lat, lon, test, zTop = 13) {
    const T = this.terrain;
    if (!T) return null;
    const [fx, fy] = tileXY(lat, lon, zTop);
    for (let z = zTop; z >= 1; z--) {
      const s = 1 << (zTop - z), X = fx / s, Y = fy / s, x = Math.floor(X), y = Math.floor(Y);
      const t = T.held(z, x, y);
      if (t && test(t)) return [t, X - x, Y - y];
    }
    return null;
  }

  /** height in metres at a place, from the finest loaded elevation (0 at sea) */
  heightAt(lat, lon) {
    const best = this.finest(lat, lon, t => t.state === 'ready' && t.heights);
    let h = best ? Math.max(0, this.terrain.heightIn(best[0], best[1], best[2])) : 0;
    // the ground levelled for a fort or works is the ground as it stands
    if (this.terrain && this.terrain.levels.length) {
      const lv = this.terrain.levelsAt(lat, lon);
      if (lv) h = Math.max(0, this.terrain.levelled(h, dirOf(lat, lon, this._lv || (this._lv = new THREE.Vector3())), lv));
    }
    return h;
  }

  /** the finest zoom level whose elevation is loaded at a place (0 if none) */
  demLevelAt(lat, lon) {
    const best = this.finest(lat, lon, t => t.state === 'ready' && t.heights);
    return best ? best[0].z : 0;
  }

  /** the finest zoom level whose land mask is loaded at a place (0 if none) */
  waterLevelAt(lat, lon) {
    const best = this.finest(lat, lon, t => !!t.landA);
    return best ? best[0].z : 0;
  }

  /**
   * Whether a place is the sea or water at its level: water (and not a river or lake by the sea mask)
   * no more than a few metres above the sea (an estuary's flats), not a lake or reservoir inland (the
   * sea mask counts the large ones as water: Hanningfield Reservoir, at 54 m, took a fleet).
   */
  isSea(lat, lon) {
    const best = this.finest(lat, lon, t => !!t.landA);
    if (best) {
      const [t, u, v] = best;
      const i = Math.min(255, Math.floor(u * 256)), j = Math.min(255, Math.floor(v * 256));
      if (t.landA[j * 256 + i] > 127 || t.seaLand && t.seaLand[j * 256 + i] > 127) return false;
    }
    return this.heightAt(lat, lon) < 8;
  }

  /** whether a place is land (from the finest loaded land mask) */
  isLand(lat, lon) {
    const best = this.finest(lat, lon, t => !!t.landA);
    if (best) {
      const [t, u, v] = best;
      const i = Math.min(255, Math.floor(u * 256)), j = Math.min(255, Math.floor(v * 256));
      return t.landA[j * 256 + i] > 127;
    }
    return this.heightAt(lat, lon) > 0;
  }

  /**
   * Whether a place is land with a margin: well inside the shore as the shader draws it (whose coast
   * wanders a little either side of the mask's middle), for what is built there.
   */
  isFirmLand(lat, lon) {
    const best = this.finest(lat, lon, t => !!t.landA);
    if (best) {
      const [t, u, v] = best;
      const i = Math.min(255, Math.floor(u * 256)), j = Math.min(255, Math.floor(v * 256));
      return t.landA[j * 256 + i] > 170;
    }
    return this.heightAt(lat, lon) > 0;
  }

  /** the radius of the drawn ground at a place */
  groundAt(lat, lon) { return radiusAt(this.heightAt(lat, lon)); }

  /** the point on the ground under a screen position: [lat, lon], or null */
  pick(clientX, clientY) {
    const rect = this.renderer.domElement.getBoundingClientRect();
    const ndc = new THREE.Vector2(((clientX - rect.left) / rect.width) * 2 - 1, -((clientY - rect.top) / rect.height) * 2 + 1);
    const ray = new THREE.Raycaster();
    ray.setFromCamera(ndc, this.camera);
    const o = ray.ray.origin, d = ray.ray.direction;
    let r = 1;
    let ll = null;
    for (let i = 0; i < 4; i++) {
      const b = o.dot(d), c = o.dot(o) - r * r, disc = b * b - c;
      if (disc < 0) return ll;
      const t = -b - Math.sqrt(disc);
      if (t < 0) return ll;
      ll = latLonOf(o.clone().addScaledVector(d, t));
      r = this.groundAt(ll[0], ll[1]);
    }
    return ll;
  }

  // ------------------------------------------------------------------ the frame

  start() {
    const loop = () => {
      requestAnimationFrame(loop);
      this.frame();
    };
    loop();
  }

  updateSun() {
    // the shadow camera covers the ground around the view's target, sized by the altitude
    const cam = this.camera.position;
    const target = this.focus || cam.clone().normalize();
    const alt = Math.max(1e-6, cam.length() - target.length());
    const span = THREE.MathUtils.clamp(alt * 1.6, 300 * M2R, 0.02);
    const l = this.sunLight;
    // shadows only matter close to the ground
    l.castShadow = alt < 0.002 && this.shadowSize !== 0;
    if (!l.castShadow) { this.shadowAt = null; return; }
    // The shadow map is drawn again when what it covers moves (the view is carried along, or comes down
    // or up), when the sun turns, and otherwise every third frame (for the trains, ships and towns that
    // move or appear in it). Turning the camera about the view, the commonest motion close to the ground,
    // leaves the map as it was: drawing every house and tree into it again each frame is the largest
    // single cost of the scene there.
    this.frames = (this.frames || 0) + 1;
    const S = this.shadowAt;
    const changed = !S || S.target.distanceTo(target) > span * 0.01 || Math.abs(S.span / span - 1) > 0.02 || S.sun.dot(this.sunDir) < 0.999999
      || S.size !== l.shadow.mapSize.x;
    if (!changed && this.frames % 3 !== 0) return;
    if (!S) this.shadowAt = { target: target.clone(), span, sun: this.sunDir.clone(), size: l.shadow.mapSize.x };
    else { S.target.copy(target); S.span = span; S.sun.copy(this.sunDir); S.size = l.shadow.mapSize.x; }
    l.target.position.copy(target);
    l.position.copy(target).addScaledVector(this.sunDir, span * 4 + 0.002);
    const sc = l.shadow.camera;
    sc.left = -span; sc.right = span; sc.top = span; sc.bottom = -span;
    sc.near = 0.0001; sc.far = span * 8 + 0.004;
    sc.updateProjectionMatrix();
    // the offsets that keep a surface from shadowing itself: about a texel of the map, in world units
    // (normal bias) and in the depth range (bias)
    const texel = 2 * span / l.shadow.mapSize.x;
    // (kept small: the normal offset moves the lookup up off the ground, and with the sun low that
    // slides every shadow away from what casts it, so that tents and houses seem to float)
    l.shadow.normalBias = texel * 0.55;
    l.shadow.bias = -texel * 0.9 / (sc.far - sc.near);
    l.shadow.needsUpdate = true;
    this.renderer.shadowMap.needsUpdate = true;
  }

  /** shadows: 0 off, else the size of the shadow map */
  setShadows(size) {
    this.shadowSize = size;
    const sc = this.sunLight.shadow;
    if (size > 0 && sc.mapSize.x !== size) {
      sc.mapSize.set(size, size);
      if (sc.map) { sc.map.dispose(); sc.map = null; }
    }
  }

  /** the share of the screen's pixels drawn */
  setResolution(k) {
    this.resolution = k;
    this.renderer.setPixelRatio((LOW ? 1 : Math.min(window.devicePixelRatio, 2)) * k);
    this.resize();
  }

  frame() {
    const t0 = performance.now();
    const dt = Math.min(0.05, this.clock.getDelta());
    // the time this frame has for building (towns, woods, fields): the layers share it, in their order,
    // so that however many are at work the frame keeps its pace (less of it while the camera moves)
    const cp = this.camera.position, moving = !this.lastCam || this.lastCam.distanceTo(cp) > 1e-9;
    this.lastCam = (this.lastCam || new THREE.Vector3()).copy(cp);
    this.moving = moving;
    this.workUntil = t0 + (moving ? 7 : 14);
    for (const f of this.onFrame) f(dt);
    this.shared.uTime.value = this.clock.elapsedTime;
    this.shared.uCamPos.value.copy(this.camera.position);
    if (this.terrain) {
      this.terrain.update();
      this.atmosphere.update();
      this.base.visible = this.terrain.visible.length < 4 || this.camera.position.length() > 2;
    }
    this.updateSun();
    const t1 = performance.now();
    this.renderer.render(this.scene, this.camera);
    // for the frame meter: the work of the frame on the page's side, and what it asked the card to draw
    const t2 = performance.now(), st = this.stats || (this.stats = { n: 0, upd: 0, draw: 0, gap: 0, worst: 0, last: t2 });
    st.n++; st.upd += t1 - t0; st.draw += t2 - t1;
    const gap = t2 - st.last; st.gap += gap; st.worst = Math.max(st.worst, gap); st.last = t2;
    st.calls = this.renderer.info.render.calls; st.tris = this.renderer.info.render.triangles;
  }
}
