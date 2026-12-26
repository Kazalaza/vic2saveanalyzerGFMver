// Towns of the period at their true places and true extent. Every populated province raises its town
// as large as its urban people make it, and a large province besides several towns of its own, named
// as they really are and spread over it, while a small province crowds its people into its one town.
// Each town is laid out as towns grow (districts of streets on their own bearings, crooked blocks in
// the old core, broader and more regular ones further out, or the grid of a planned town; ribbons of
// building along its roads), and its people live by their means: the rich in their villas and squares
// on the town's better side, the middle classes in its terraces and town houses, the working streets
// and, where the poor go short, poor quarters and tenements, and slums of hovels and shanties where
// their life needs go unmet. It is built in the manner of its people and its land and its years, with
// places of worship of each of its faiths in proportion to their followers, its capital's palace, the
// factories of the save (each of its trade and grown with its level), its fort and naval base where the
// save has them, its harbour, its railway stations, and its walls where the forts still stand.
//
// A town far off is drawn as the masses of its blocks; near the view's centre its blocks are built
// house by house, a district at a time as the camera moves. Every building is set on its own lot, its
// lot within its block, and its block clear of the streets, the railways, the water and every special
// building, so that nothing stands in anything else.
import * as THREE from 'three';
import { dirOf, latLonOf, M2R, radiusAt, offsetLL, tileLat, tileLon } from './earth/geo.js';
import { SHAPES, SHAPE_NAMES, pbrBuildingMaterial, smokeMaterial, rng } from './buildings.js';
import { LOW } from './globe.js';
import { TOWN_SLOTS } from './earth/terrainMaterial.js';
import { Batch, Site, Frame, GroundFrame, pick, lerp, FOOTING } from './town/kit.js';
import { styleOf, townStyle, plan, palette, CLASSES, AREA_PER_HEAD } from './town/styles.js';
import { fillRows, fillTenement, fillLots, fillCourtyards, fillHalls, fillStilts, fillClusters, fillSlum, tree } from './town/houses.js';
import { templeKind, foot, temple, palace } from './town/temples.js';
import { worksKind, worksRadius, works, WORKS_NAMES } from './town/works.js';
import { fort, fortRadius } from './town/defences.js';
import { navalBase, harbour, groundFor } from './town/port.js';
import { shipGeometries, warshipOf, SHIP_SIZE, WhiteWater } from './ships.js';

let TOWN_ALT = 0.009;                   // towns are drawn below this altitude (57 km)
let FAR_REACH = 0.009;                  // and within this angle of the view's centre (57 km)
let NEAR_M = LOW ? 750 : 2200;          // built house by house within this distance of the view's centre
let NEAR_ALT = 0.0026;  
/** the reach of the towns and of their house-by-house districts, scaled by the draw distance setting */
export function setTownReach(k, kNear = k) { TOWN_ALT = 0.009 * k; FAR_REACH = 0.009 * k; NEAR_M = (LOW ? 750 : 2200) * kNear; NEAR_ALT = 0.0026 * Math.max(1, kNear); }                // and below this altitude (17 km)
const CHUNK = 600;                      // metres: the districts built house by house together
// built-up area per townsman (km2), by how the town is built: the terraced towns of Europe some 7,000 to
// the square kilometre over their whole extent (their cores two or three times as dense, their suburbs
// less), the courtyard towns of Asia and Africa and the towns of halls denser, the towns of detached
// houses and the gridded towns of the Americas and the colonies more open
const KM2_PER_URBAN = { rows: 1.45e-4, detached: 1.8e-4, courtyard: 1.1e-4, halls: 1.2e-4, stilts: 1.5e-4, clusters: 1.6e-4 };
const km2PerHead = S => S.grid && (S.kind === 'detached' || S.kind === 'courtyard' && S.id !== 'chinese') ? 2.1e-4 : KM2_PER_URBAN[S.kind] || 1.5e-4;

/** a province's urban population: the trades of the town, part of the clergy, officers and soldiers, nobles */
const URBAN_SHARE = { artisans: 1, craftsmen: 1, clerks: 1, capitalists: 1, bureaucrats: 0.9, clergymen: 0.5, officers: 0.6, soldiers: 0.3, aristocrats: 0.3 };
export function urbanOf(p) {
  const t = p.types || {};
  let u = 0;
  for (const [k, v] of Object.entries(t)) u += v * (URBAN_SHARE[k] || 0);
  return u || p.pop * 0.05;
}

const pretty = s => String(s || '').replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());

// ---------------------------------------------------------------------------- the layer

export class Cities {
  constructor(globe) {
    this.globe = globe;
    this.visible = true;
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.built = new Map();
    this.exclude = [];
    this.time = 0;
    this.pending = 0;
    this.onBuilt = null;          // (dir, radius) when a town is built (for the woods to clear the ground)
    this.features = [];           // the special buildings in view, for their tooltips
    this.onMoved = null;          // (key, lat, lon) when a town is settled on the land (for its name)
    this.urbanQueue = new Set();  // ground tiles whose streets are to be painted again
    globe.terrain.onTileShown.push(t => this.paintUrban(t));
  }

  /** the towns built are laid out again (the railways or the roads they keep to have come) */
  invalidate() { for (const town of this.built.values()) town.stale = true; this.nearAt = null; }

  /** the roads the towns lay their main streets along; when they come, the towns built are laid out again */
  setRoads(roads) {
    this.roads = roads;
    roads.onLoad.push(() => { for (const town of this.built.values()) town.stale = true; this.nearAt = null; });
  }

  /**
   * A town the map sets in the water (its place a little off the coast as the finest coast loaded draws
   * it, an island the game's map draws elsewhere) is settled on the nearest land that holds it: the
   * nearest place within 8 km where most of the ground about its middle is firm land. A town whose
   * middle is on land stays where it is, however much water lies within its reach (a great port on its
   * bays and straits, Constantinople on the Golden Horn and the Bosphorus, grows over the land about
   * them as it is).
   */
  settle(t) {
    if (t.settled) return;
    const g = this.globe;
    if (g.waterLevelAt(t.lat, t.lon) < 11) return;
    t.settled = true;
    const share = (lat, lon, r) => {
      let n = 0, k = 0;
      for (const f of [0, 0.35, 0.7]) for (let i = 0; i < (f ? 8 : 1); i++) {
        const a = i / 8 * Math.PI * 2 + f;
        const [la, lo] = offsetLL(lat, lon, Math.cos(a) * r * f, Math.sin(a) * r * f);
        n++; if (g.isFirmLand(la, lo)) k++;
      }
      return k / n;
    };
    const R = THREE.MathUtils.clamp(t.R * 0.35, 120, 450);
    if (g.isFirmLand(t.lat, t.lon) && share(t.lat, t.lon, R) >= 0.5) return;
    let best = null;
    for (let d = 120; d <= 8000; d += d < 1200 ? 120 : 400) {
      for (let i = 0; i < 24; i++) {
        const a = i / 24 * Math.PI * 2;
        const [la, lo] = offsetLL(t.lat, t.lon, Math.cos(a) * d, Math.sin(a) * d);
        const sh = share(la, lo, R);
        if (sh >= 0.7 && (!best || sh > best.sh)) best = { la, lo, sh };
      }
      if (best) break;
    }
    if (!best) return;
    t.lat = best.la; t.lon = best.lo;
    t.dir = dirOf(best.la, best.lo);
    if (this.onMoved) this.onMoved(t.main ? t.p.id : t.key, best.la, best.lo);
  }

  /** the streets and yards of the towns on a ground tile: painted round the blocks they have laid */
  paintUrban(t) {
    if (!t.material) return;
    const terrain = this.globe.terrain;
    if (t.z < 12) { if (t.urbanTex) terrain.setUrban(t, null); return; }
    const towns = [];
    for (const town of this.built.values())
      if (town.group.parent && town.blocks.length && t.centre.angleTo(town.site.up) < t.geoRadius + (town.extent || town.R * 3) * M2R) towns.push(town);
    if (!towns.length) { if (t.urbanTex) terrain.setUrban(t, null); return; }
    const S = t.z >= 14 ? 256 : 128;
    const data = new Uint8Array(S * S);
    const n = 1 << t.z;
    const v = new THREE.Vector3();
    let any = false;
    for (const town of towns) {
      const site = town.site;
      // (a village's lanes are trodden earth, hardly to be told from the land; a city's streets paved)
      const strength = 0.5 + 0.5 * (town.big || 0);
      const local = (lat, lon) => { dirOf(lat, lon, v).sub(site.up).multiplyScalar(1 / M2R); return [v.dot(site.E), v.dot(site.N)]; };
      const la0 = tileLat(t.y, t.z), la1 = tileLat(t.y + 1, t.z), lo0 = tileLon(t.x, t.z), lo1 = tileLon(t.x + 1, t.z);
      const p00 = local(la0, lo0), p10 = local(la0, lo1), p01 = local(la1, lo0);
      // local = p00 + A (u, v); and its inverse
      const ax = p10[0] - p00[0], ay = p10[1] - p00[1], bx = p01[0] - p00[0], by = p01[1] - p00[1];
      const det = ax * by - ay * bx;
      if (Math.abs(det) < 1e-9) continue;
      const toUV = (x, y) => { const dx = x - p00[0], dy = y - p00[1]; return [(dx * by - dy * bx) / det, (ax * dy - ay * dx) / det]; };
      const pxM = Math.sqrt(Math.abs(det)) / S;
      for (const b of town.blocks) {
        const street = Math.max(6, Math.min(16, b.w * 0.1)), soft = Math.max(2.5, pxM * 0.8);
        // (the streets round it paved or trodden; its yards and gardens within only a little: the land's own
        // ground shows through them, the more so further out)
        const yard = b.use === 'park' ? 0 : b.use === 'square' ? 230 : Math.round(255 * THREE.MathUtils.clamp(0.42 - b.rr * 0.3, 0.1, 0.4));
        const hw = b.w / 2 + street, hh = b.h / 2 + street;
        const c = Math.cos(b.ang), sn = Math.sin(b.ang);
        let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9;
        for (const [eu, ev] of [[hw, hh], [-hw, hh], [hw, -hh], [-hw, -hh]]) {
          const [uu, vv] = toUV(b.x + c * eu - sn * ev, b.y + sn * eu + c * ev);
          u0 = Math.min(u0, uu); u1 = Math.max(u1, uu); v0 = Math.min(v0, vv); v1 = Math.max(v1, vv);
        }
        if (u1 < 0 || u0 > 1 || v1 < 0 || v0 > 1) continue;
        const i0 = Math.max(0, Math.floor(u0 * S)), i1 = Math.min(S - 1, Math.ceil(u1 * S));
        const j0 = Math.max(0, Math.floor(v0 * S)), j1 = Math.min(S - 1, Math.ceil(v1 * S));
        for (let j = j0; j <= j1; j++) {
          const vv = (j + 0.5) / S;
          for (let i = i0; i <= i1; i++) {
            const uu = (i + 0.5) / S;
            const lx = p00[0] + ax * uu + bx * vv - b.x, ly = p00[1] + ay * uu + by * vv - b.y;
            const du = Math.abs(lx * c + ly * sn) - b.w / 2, dv = Math.abs(-lx * sn + ly * c) - b.h / 2;
            const d = Math.max(du, dv);
            if (d > street) continue;
            const val = Math.round(strength * (d < -soft ? yard : d < 0 ? yard + (255 - yard) * (d + soft) / soft : d < street - soft ? 255 : 255 * (street - d) / soft));
            const o = j * S + i;
            if (val > data[o]) { data[o] = val; any = true; }
          }
        }
      }
    }
    if (!any) { if (t.urbanTex) terrain.setUrban(t, null); return; }
    const tex = new THREE.DataTexture(data, S, S, THREE.RedFormat, THREE.UnsignedByteType);
    tex.minFilter = THREE.LinearFilter; tex.magFilter = THREE.LinearFilter;
    tex.needsUpdate = true;
    terrain.setUrban(t, tex);
  }

  /** the ground tiles about a town, to be painted again */
  repaintAbout(town) {
    for (const t of this.globe.terrain.tiles.values())
      if (t.state === 'ready' && t.material && t.z >= 12 && t.centre.angleTo(town.site.up) < t.geoRadius + (town.extent || town.R * 3) * M2R) this.urbanQueue.add(t);
  }

  setExclusions(list) { this.exclude = list || []; }

  setWorld(world) {
    this.nearAt = null;
    for (const t of this.built.values()) t.dispose();
    this.built.clear();
    this.world = world;
    this.provById = new Map(world.provinces.map(p => [p.id, p]));
    this.year = world.meta.year || 1836;
    if (this.mats) for (const m of Object.values(this.mats)) m.dispose();
    this.mats = {
      body: pbrBuildingMaterial(this.globe, { year: this.year, floor: 3.4 / 6371000 }),
      roof: pbrBuildingMaterial(this.globe, { year: this.year, glow: 0, roughness: 0.72 }),
      ship: pbrBuildingMaterial(this.globe, { vertexColors: true, glow: 0, roughness: 0.7 }),
    };
    if (!this.smokeMat) this.smokeMat = smokeMaterial(this.globe, 120 * M2R, 40 * M2R);
    this.shipGeoms = shipGeometries(this.year);
    const religions = world.peoples.religions;
    const median = Math.max(1e-6, world.meta.medianGdpPerCapita || 1);
    this.towns = [];
    for (const p of world.provinces) {
      if (p.sea || !(p.pop > 0) || !p.rc || p.offshore) continue;
      const urban = urbanOf(p);
      const style = styleOf(p, p.rc[0], p.rc[1], religions[p.religion] && religions[p.religion].group);
      const wealth = (p.gdpPc || median) / median;
      const owner = world.nations[p.owner];
      const capital = owner && owner.capital === p.id;
      // a small province's people crowd into its one town; a large one spreads them over several
      const sats = (p.towns || []).filter(t => Array.isArray(t) && t.length >= 4);
      const mainShare = sats.length ? THREE.MathUtils.clamp(0.62 + (capital ? 0.15 : 0) + (p.coastal ? 0.04 : 0), 0.55, 0.85) : 1;
      const weights = sats.map(s => Math.sqrt(Math.max(1000, s[3])));
      const wSum = weights.reduce((a, b) => a + b, 0) || 1;
      const mk = (name, lat, lon, u, main) => {
        const S = townStyle(style, u);
        const area = THREE.MathUtils.clamp(u * km2PerHead(S), 0.02, 160);
        return { p, name, lat, lon, dir: dirOf(lat, lon), urban: u, style: S, wealth, capital: main && capital, main, R: Math.sqrt(area / Math.PI) * 1000, key: p.id + (main ? '' : ':' + name) };
      };
      this.towns.push(mk(p.name, p.rc[0], p.rc[1], urban * mainShare, true));
      sats.forEach((s, i) => this.towns.push(mk(s[0], s[1], s[2], Math.max(300, urban * (1 - mainShare) * weights[i] / wSum), false)));
    }
  }

  idle() { return this.pending === 0; }

  /** the places of the satellite towns, for their names (main towns are the provinces' own) */
  satellitePlaces() {
    return (this.towns || []).filter(t => !t.main).map(t => ({ id: t.key, name: t.name, v: t.dir, lat: t.lat, lon: t.lon, pop: t.urban }));
  }

  /**
   * What is heard at a place: how far it lies within a town (0 outside, 1 in its streets, by the size of
   * the town), and the places of worship near it ({dir, rel, d} in metres), nearest first.
   */
  soundsAt(dir, radiusM = 1200) {
    let inTown = 0;
    const temples = [];
    for (const town of this.built.values()) {
      const d = town.t.dir.angleTo(dir) / M2R, R = town.R;
      if (d > R * 1.6 + radiusM) continue;
      const size = THREE.MathUtils.clamp((Math.log10(Math.max(1000, town.t.urban)) - 3) / 2.2, 0.25, 1);
      inTown = Math.max(inTown, (1 - THREE.MathUtils.smoothstep(d, R * 0.7, R * 1.5)) * size);
      for (const b of town.blocks || []) {
        if (b.use !== 'temple' || !b.temple) continue;
        const td = town.site.dirAt(b.x, b.y).angleTo(dir) / M2R;
        if (td < radiusM) temples.push({ rel: b.temple.rel, d: td, kind: b.temple.kind });
      }
    }
    temples.sort((a, b) => a.d - b.d);
    return { inTown, temples };
  }

  /**
   * The towns near a place (their centres and radii in radians), for everything else to keep out of:
   * every town, built yet or not (a camp pitched before the town near it is built must still not stand
   * in its streets), and the special buildings of those built.
   */
  townsNear(centre, radius) {
    const out = [];
    for (const t of this.towns || []) {
      const r = (this.built.get(t.key) ? this.built.get(t.key).R : t.R) * 1.12 * M2R;
      if (t.dir.dot(centre) > Math.cos(Math.min(Math.PI, radius + r + t.R * 0.7 * M2R)) && t.dir.angleTo(centre) < radius + r) out.push({ dir: t.dir, r });
    }
    for (const town of this.built.values())
      for (const s of town.spotsOut) if (s.dir.angleTo(centre) < radius + s.r) out.push(s);
    return out;
  }

  /** the special building (factory, fort, naval base) nearest a screen point, for its tooltip */
  /**
   * The special building (factory, fort, naval base) under the cursor: the ground point under it
   * ({@code ground}, a unit direction) within the building's own footprint, the most closely
   * centred (relative to its size) when footprints overlap; or, from above, the nearest on the screen.
   * Returns { item, score } (score < 1 inside the footprint).
   */
  pickAt(x, y, ground) {
    if (!this.visible || !this.group.visible) return null;
    let best = null, bestS = 1;
    const cam = this.globe.camera, h = window.innerHeight, w = window.innerWidth;
    const pxPerRad = h / (2 * Math.tan(cam.fov * Math.PI / 360));
    const v = new THREE.Vector3();
    for (const town of this.built.values()) for (const f of town.tips) {
      if (!f.dir) f.dir = f.pos.clone().normalize();
      let sc = 9;
      if (ground) sc = f.dir.angleTo(ground) / (f.r * M2R);
      // a building seen small on the screen is still found within a few pixels of it
      v.copy(f.pos);
      if (v.dot(cam.position) >= v.lengthSq()) {
        const dist = cam.position.distanceTo(f.pos);
        v.project(cam);
        if (v.z <= 1) {
          const sx = (v.x + 1) / 2 * w, sy = (1 - v.y) / 2 * h;
          const pr = Math.max(14, f.r * M2R / dist * pxPerRad);
          sc = Math.min(sc, Math.hypot(sx - x, sy - y) / pr);
        }
      }
      if (sc < bestS) { bestS = sc; best = f; }
    }
    return best ? { item: best, score: bestS } : null;
  }

  pick(x, y, ground) { const r = this.pickAt(x, y, ground); return r ? r.item : null; }

  update(controls, dt) {
    this.time += dt || 0;
    const u = this.globe.shared;
    if (!this.towns) { u.uTownN.value = 0; return; }
    const show = this.visible && controls.alt < TOWN_ALT;
    this.group.visible = show;
    if (this.smokeMat) {
      this.smokeMat.uniforms.uTime.value = this.time;
      this.smokeMat.uniforms.uPx.value = this.globe.renderer.domElement.height / (2 * Math.tan(this.globe.camera.fov * Math.PI / 360));
    }
    this.pending = 0;
    if (!show) { u.uTownN.value = 0; return; }
    const g = this.globe;
    const target = controls.target.clone().normalize();
    // the towns within reach: looked for again only once the view has moved a little
    if (!this.nearAt || this.nearAt.angleTo(target) > 250 * M2R) {
      const near = [];
      const c = Math.cos(FAR_REACH + 0.02);
      for (const t of this.towns) {
        if (t.dir.dot(target) < c) continue;
        const d = t.dir.angleTo(target);
        if (d - t.R * 1.9 * M2R > FAR_REACH) continue;
        near.push([t, d]);
      }
      near.sort((a, b) => a[1] - b[1]);
      this.near = near;
      this.nearAt = target.clone();
    }
    const near = this.near;
    // building is spread over frames: the frame's time for building (a few milliseconds while the camera
    // moves, so that the view keeps its pace, more once it is still), which the towns have first
    const t0 = performance.now(), until = Math.max(t0 + 1, g.workUntil || t0 + 7);
    const budget = () => performance.now() < until;
    const nearOn = controls.alt < NEAR_ALT;
    // the detail reaches further at the finer settings of the ground
    const q = g.terrain ? THREE.MathUtils.clamp(g.terrain.quality, 0.75, 1.8) : 1;
    const reach = { target: NEAR_M / Math.pow(q, 0.8), cam: NEAR_M * 2.4 / Math.pow(q, 0.8), cam3: g.camera.position };
    for (const [t] of near) {
      let town = this.built.get(t.key);
      // built on the finest elevation and shores at hand, and again as finer ones come
      const level = Math.min(g.demLevelAt(t.lat, t.lon), g.waterLevelAt(t.lat, t.lon));
      if (!town) {
        if (level < 11 || !budget()) { this.pending++; continue; }
        this.settle(t);
        town = new Town(this, t, level);
        this.built.set(t.key, town);
        town.attach();
        this.repaintAbout(town);
        if (this.onBuilt) this.onBuilt(t.dir, t.R * 2.2 * M2R);
      } else if ((level > town.level || town.stale) && !town.next && budget()) {
        // finer ground (or the roads come): the town is built again beside the old one, and takes its place once it is ready
        town.stale = false;
        town.next = new Town(this, t, Math.max(level, town.level));
      }
      if (town.next) {
        const ready = town.next.update(target, nearOn, budget, false, reach);
        if (ready) {
          const nt = town.next;
          town.dispose();
          nt.attach();
          this.built.set(t.key, nt);
          town = nt;
          this.repaintAbout(nt);
          // (its fort, works and harbour may stand a little elsewhere on the finer ground: the woods there are planted again)
          if (this.onBuilt) this.onBuilt(t.dir, t.R * 2.2 * M2R);
        } else this.pending++;
      }
      if (!town.update(target, nearOn, budget, true, reach)) this.pending++;
    }
    // a town too far to be more than a few pixels across is not drawn at all (it costs as many draws as
    // a near one), nor one behind the horizon
    {
      const cam = g.camera, cpos = cam.position, pxPerRad = g.renderer.domElement.height / (2 * Math.tan(cam.fov * Math.PI / 360));
      for (const town of this.built.values()) {
        const c = town.site.origin, dist = cpos.distanceTo(c);
        const px = town.R * 2 * M2R / Math.max(1e-9, dist) * pxPerRad;
        town.group.visible = px > 3 && c.dot(cpos) > c.lengthSq() * 0.999;
      }
    }
    // the streets of the towns built or rebuilt, painted into the ground tiles about them (a few a frame)
    if (this.urbanQueue.size) {
      for (const tile of this.urbanQueue) {
        this.urbanQueue.delete(tile);
        if (tile.state === 'ready') this.paintUrban(tile);
        if (performance.now() > until + 2) break;
      }
    }
    if (this.built.size > 40)
      for (const [id, town] of this.built) if (town.t.dir.angleTo(target) > FAR_REACH * 2.5) { town.dispose(); this.built.delete(id); this.repaintAbout(town); }
  }
}

// ---------------------------------------------------------------------------- a town

/** a binary heap of items by a number */
class MinHeap {
  constructor() { this.items = []; this.keys = []; }
  get size() { return this.items.length; }
  push(item, key) {
    const it = this.items, ks = this.keys;
    let i = it.length;
    it.push(item); ks.push(key);
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (ks[p] <= key) break;
      it[i] = it[p]; ks[i] = ks[p]; i = p;
    }
    it[i] = item; ks[i] = key;
  }
  pop() {
    const it = this.items, ks = this.keys;
    const top = it[0], last = it.pop(), lk = ks.pop();
    if (it.length) {
      let i = 0;
      for (;;) {
        const l = 2 * i + 1;
        if (l >= it.length) break;
        const r = l + 1, c = r < it.length && ks[r] < ks[l] ? r : l;
        if (ks[c] >= lk) break;
        it[i] = it[c]; ks[i] = ks[c]; i = c;
      }
      it[i] = last; ks[i] = lk;
    }
    return top;
  }
}

class Town {
  constructor(layer, t, level) {
    this.layer = layer;
    this.t = t;
    this.level = level;
    this.globe = layer.globe;
    this.year = layer.year;
    this.group = new THREE.Group();
    this.site = new Site(t.lat, t.lon, this.globe);
    this.S = t.style;
    this.blocks = [];
    this.chunks = new Map();
    this.spots = [];          // circles kept clear of blocks: the palace, works, fort, naval base, harbour
    this.spotsOut = [];       // the same, for everything else to keep out of
    this.tips = [];           // the special buildings' tooltips
    this.moored = [];         // ships at moorings: [kind, b, u, v, rot, frame]
    try {
      this.plan();
      this.centreFeatures();
      this.layout();
      this.outerFeatures();
      this.chunkBlocks();
      this.temples();
      this.buildFar();
    } catch (e) { console.warn('town', t.name, e); }
    if (this.levels && this.levels.length) this.globe.terrain.relevel(...this.levels);
  }

  attach() { if (!this.group.parent) this.layer.group.add(this.group); }

  dispose() {
    if (this.group.parent) this.layer.group.remove(this.group);
    // the ground levelled for its works and its fort goes back to the land
    if (this.levels && this.levels.length) this.globe.terrain.removeLevels(this.levels);
    this.levels = [];
    this.group.traverse(o => { if (o.isInstancedMesh) o.dispose(); if (o.isPoints) o.geometry.dispose(); });
    if (this.next) { this.next.dispose(); this.next = null; }
  }

  /** the town's outline, its main roads, what it must keep clear of */
  plan() {
    const t = this.t, S = this.S, Y = this.year;
    const R = this.R = t.R;
    this.rnd = rng(t.p.id * 7919 + (t.main ? 13 : Math.floor(t.lat * 1000 + t.lon * 100)));
    const rnd = this.rnd;
    this.western = /brick|french|central|mediterranean|nordic|russian|balkan|american|antipodes|colonial/.test(S.id);
    this.big = THREE.MathUtils.clamp(Math.log10(Math.max(1000, t.urban)) - 3, 0, 2) / 2;      // 0 a village, 1 a great city
    this.era = THREE.MathUtils.clamp((Y - 1850) / 80, 0, 1);
    // the outline: a circle disturbed by a few long waves
    this.wave = [0, 1, 2].map(() => [rnd() * Math.PI * 2, 0.06 + rnd() * 0.1]);
    // the roads through the town, as the analyzer laid them between the towns (its main streets), in
    // metres east and north of its middle; each segment with its box, for the distance to the nearest
    const roads = this.layer.roads;
    this.roadSegs = [];
    if (roads && roads.loaded) {
      for (const line of roads.near(t.lat, t.lon, R * 3 + 1500, this.site)) {
        for (let i = 0; i + 1 < line.pts.length; i++) {
          const [ax, ay] = line.pts[i], [bx, by] = line.pts[i + 1];
          this.roadSegs.push({ ax, ay, bx, by, cls: line.cls, x0: Math.min(ax, bx), x1: Math.max(ax, bx), y0: Math.min(ay, by), y1: Math.max(ay, by) });
        }
      }
    }
    this.roadsKnown = !!(roads && roads.loaded);
    this.excl = this.layer.exclude.filter(e => e.dir.angleTo(this.site.up) < e.r + R * 2.2 * M2R);
    // the better side of town (the West End, upwind of the smoke in the westerlies), and the works' side
    this.goodSide = Math.abs(t.lat) > 30 && this.western ? Math.PI + (rnd() - 0.5) * 0.8 : rnd() * Math.PI * 2;
    // a town keeps off the railways, their stations, the landmarks and the camps (not off other towns, nor
    // off the fields and herds of the country, which give way to it)
    const ko = this.globe.keepOut;
    this.blocked = ko ? ko.tester(this.site.up, (R * 2.4 + 2500) * M2R, 0, ['rail', 'station', 'landmark', 'camp']) : () => false;
  }

  edgeAt(phi) {
    let f = 1;
    this.wave.forEach(([ph, a], i) => { f += a * Math.sin(phi * (i + 2) + ph); });
    return this.R * f;
  }

  /** distance (metres) from a point to the nearest road through the town */
  roadDist(x, y) {
    let best = 1e9;
    for (const g of this.roadSegs) {
      if (x < g.x0 - best || x > g.x1 + best || y < g.y0 - best || y > g.y1 + best) continue;
      const dx = g.bx - g.ax, dy = g.by - g.ay, l2 = dx * dx + dy * dy;
      const t = l2 > 0 ? Math.max(0, Math.min(1, ((x - g.ax) * dx + (y - g.ay) * dy) / l2)) : 0;
      best = Math.min(best, Math.hypot(x - g.ax - dx * t, y - g.ay - dy * t));
    }
    return best;
  }

  /** the nearest road within max metres of a point: its nearest point and its bearing (from east), or null */
  nearestRoad(x, y, max) {
    let best = null, bd = max;
    for (const g of this.roadSegs) {
      if (x < g.x0 - bd || x > g.x1 + bd || y < g.y0 - bd || y > g.y1 + bd) continue;
      const dx = g.bx - g.ax, dy = g.by - g.ay, l2 = dx * dx + dy * dy;
      if (l2 < 1) continue;
      const t = Math.max(0, Math.min(1, ((x - g.ax) * dx + (y - g.ay) * dy) / l2));
      const px = g.ax + dx * t, py = g.ay + dy * t, d = Math.hypot(x - px, y - py);
      if (d < bd) { bd = d; best = { x: px, y: py, ang: Math.atan2(dy, dx), d, cls: g.cls }; }
    }
    return best;
  }

  free(b) { return !this.excl.some(e => e.dir.angleTo(b.dir) < e.r) && !this.blocked(b.dir); }
  clear(x, y, r) { return !this.spots.some(([sx, sy, sr]) => Math.hypot(x - sx, y - sy) < sr + r); }

  /** reserves a circle (metres) for a special building */
  /** the radius of the water as drawn off a shore at (x, y) facing ang (over a harbour's flats a little above the sea's level) */
  waterR(x, y, ang) {
    let r = 1;
    for (const d of [60, 120, 200]) {
      const p = this.site.place(x + Math.cos(ang) * d, y + Math.sin(ang) * d, true);
      if (p && p.sea) r = Math.max(r, p.r);
    }
    return r;
  }

  reserve(x, y, r) {
    this.spots.push([x, y, r]);
    this.spotsOut.push({ dir: this.site.dirAt(x, y), r: r * M2R });
  }

  /** whether a disc of ground (metres) is all land and clear */
  openGround(x, y, r, needDry = true) {
    for (let k = 0; k <= 8; k++) {
      const a = k / 8 * Math.PI * 2, d = k === 8 ? 0 : r;
      const px = x + Math.cos(a) * d, py = y + Math.sin(a) * d;
      if (needDry && !this.site.dry(px, py)) return false;
      if (this.blocked(this.site.dirAt(px, py))) return false;
    }
    return this.clear(x, y, r) && !this.excl.some(e => e.dir.angleTo(this.site.dirAt(x, y)) < e.r + r * M2R);
  }

  /** the shore nearest the town toward open water: {x, y, ang (seaward)} or null */
  shore(from = 0, minOpen = 400) {
    const site = this.site, reach = this.R + 3000;
    let best = null;
    for (let k = 0; k < 32; k++) {
      const a = from + k / 32 * Math.PI * 2;
      const c = Math.cos(a), s = Math.sin(a);
      let last = null;
      for (let d = 0; d < reach; d += 40) {
        if (site.dry(c * d, s * d)) { last = d; continue; }
        if (last === null) break;
        // open water beyond: not a canal or a narrow river
        let open = true;
        for (let e = 60; e <= minOpen; e += 60) if (site.dry(c * (d + e), s * (d + e))) { open = false; break; }
        if (open && (!best || d < best.d)) best = { x: c * last, y: s * last, ang: a, d };
        break;
      }
    }
    return best;
  }

  // ------------------------------------------------------------------ the special buildings

  /** the context the port builders work in */
  portCtx(batch) {
    const site = this.site;
    const taken = [];
    return {
      site, batch, rnd: this.rnd, year: this.year, taken,
      free: b => this.free(b),
      clear: (x, y, r) => this.clear(x, y, r) && !taken.some(([tx, ty, tr]) => Math.hypot(tx - x, ty - y) < tr + r * 0.6) && !this.blockNear(x, y, r),
      waterR: 1,
    };
  }

  /** the palace, the naval base and the merchant harbour: laid before the streets, which keep clear of them */
  centreFeatures() {
    const t = this.t, p = t.p, Y = this.year, site = this.site, R = this.R, rnd = this.rnd;
    const batch = this.special = new Batch();
    // the capital's palace (unless the ruler's own stands in the town as a landmark: the Forbidden City)
    const ruled = this.excl.some(e => e.palace && e.dir.angleTo(site.up) < R * 1.2 * M2R);
    if (t.capital && R > 200 && !ruled) {
      for (let tries = 0; tries < 16; tries++) {
        const a = rnd() * Math.PI * 2, r = R * (0.15 + rnd() * 0.25);
        const x = Math.cos(a) * r, y = Math.sin(a) * r;
        if (!this.openGround(x, y, 110)) continue;
        const g = groundFor(this.portCtx(batch), x, y, 220, 170, a, 6);
        if (!g) continue;
        palace(new Frame(site, batch, g.b, x, y, a, g.footing), this.S.id, 220, 170, rnd, Y);
        this.reserve(x, y, 140);
        break;
      }
    }
    if (!t.main) return;
    // the naval base on the open shore; the merchant harbour beside it (or alone, in a trading town)
    this.moorFrame = new Frame(site, batch, { dir: site.up, r: 1, sea: true, x: 0, y: 0 }, 0, 0, 0, 0);
    let sh = null;
    if (p.navalBase > 0) {
      sh = this.shore(this.goodSide + Math.PI, 600);
      if (sh) {
        const ctx = this.portCtx(batch);
        ctx.waterR = this.waterR(sh.x, sh.y, sh.ang);
        ctx.shipL = SHIP_SIZE[warshipOf(Y)][0];
        const nb = navalBase(ctx, sh, p.navalBase);
        if (nb) {
          for (const m of nb.moorings) this.moored.push([warshipOf(Y), this.moorFrame, m]);
          for (const [x, y, r] of nb.spots) this.reserve(x, y, r);
          for (const [x, y, r] of ctx.taken) this.reserve(x, y, r);
          const [tx, ty, tr] = nb.tip;
          this.tip({ kind: 'naval', name: 'Naval base', level: p.navalBase, province: p.name, ships: nb.moorings.length }, tx, ty, tr, 20);
        }
      }
    }
    if (p.coastal && (t.urban > 6000 || p.navalBase > 0)) {
      const hs = this.shore(sh ? sh.ang + 1.2 : rnd() * 6.28, 300);
      if (hs && this.clear(hs.x, hs.y, 150)) {
        const ctx = this.portCtx(batch);
        ctx.waterR = this.waterR(hs.x, hs.y, hs.ang);
        const hb = harbour(ctx, hs, Math.min(2, t.urban / 40000));
        if (hb) {
          const steam = THREE.MathUtils.clamp((Y - 1845) / 45, 0, 1);
          for (const m of hb.moorings) this.moored.push([rnd() < steam ? 'steam' : 'sail', this.moorFrame, m]);
          for (const [x, y, r] of hb.spots) this.reserve(x, y, r);
          for (const [x, y, r] of ctx.taken) this.reserve(x, y, r);
        }
      }
    }
  }

  /** the town's outline as grown: for each of 72 bearings, how far its blocks reach (metres) */
  outline(filter = () => true) {
    const bins = new Array(72).fill(0);
    for (const b of this.blocks) {
      if (!filter(b)) continue;
      const a = Math.atan2(b.y, b.x), k = ((Math.round(a / (Math.PI * 2) * 72) % 72) + 72) % 72;
      bins[k] = Math.max(bins[k], Math.hypot(b.x, b.y) + Math.hypot(b.w, b.h) * 0.5);
    }
    // bearings no block reaches take their neighbours' reach, smoothed round the circle
    const any = bins.some(v => v > 0);
    if (!any) return bins.map(() => this.R * 0.5);
    for (let pass = 0; pass < 72 && bins.some(v => v === 0); pass++)
      for (let k = 0; k < 72; k++) if (bins[k] === 0) { const a = bins[(k + 71) % 72], c = bins[(k + 1) % 72]; if (a || c) bins[k] = Math.max(a, c) * 0.92; }
    return bins.map((v, k) => (bins[(k + 71) % 72] + 2 * v + bins[(k + 1) % 72]) / 4);
  }

  /** a block within r metres of a point */
  blockNear(x, y, r) {
    for (const b of this.blocks) if (Math.hypot(b.x - x, b.y - y) < r + Math.hypot(b.w, b.h) * 0.5) return true;
    return false;
  }

  /**
   * Levels the ground for a works or a fort: flat within r0 of (x, y), blended back to the land by r1,
   * at the height that cuts as much as it fills (the mean of the ground under it). Returns the height.
   */
  levelGround(x, y, r0, r1) {
    let sum = 0, n = 0;
    for (const f of [0, 0.4, 0.75, 1]) for (let k = 0; k < (f ? 12 : 1); k++) {
      sum += this.site.height(x + Math.cos(k * 0.5236) * r0 * f, y + Math.sin(k * 0.5236) * r0 * f);
      n++;
    }
    const h = Math.max(0.5, sum / n);
    // (it holds at once for every height asked; the ground under it is laid again once the town is built)
    const L = this.globe.terrain.addLevelQuiet(this.site.dirAt(x, y), r0 * M2R, r1 * M2R, h);
    (this.levels || (this.levels = [])).push(L);
    return h;
  }

  /** the works of the save on the town's works side at its edge, the fort on high level ground beyond it, the walls round the old town */
  outerFeatures() {
    const t = this.t, p = t.p, Y = this.year, site = this.site, R = this.R, rnd = this.rnd;
    const batch = this.special;
    const edge = this.outline();
    const edgeAt = a => edge[((Math.round(a / (Math.PI * 2) * 72) % 72) + 72) % 72];
    const ctx = this.portCtx(batch);
    // walls of fortified towns round the old core (in Asia and Africa, and in Europe until they came down;
    // never in a colony, whose towns its rulers laid out open)
    const owner = this.layer.world && this.layer.world.nations[p.owner];
    const capP = owner && this.layer.provById ? this.layer.provById.get(owner.capital) : null;
    const colony = (p.colonial || 0) > 0 || capP && capP.continent && p.continent && capP.continent !== p.continent;
    if (t.main && p.fort > 0 && R > 150 && !colony && (!this.western || (Y < 1870 && p.fort >= 3)) && this.blocks.length > 12) this.walls(batch);
    if (t.main) {
      // the factories of the save, on the works' side at the town's edge, each of its trade and level, on ground levelled for it
      for (const w of p.works || []) {
        const [building, good, level, workers, craftsmen, clerks, income, idle] = w;
        const kind = worksKind(building, good);
        const r = worksRadius(kind, level);
        let placed = null;
        for (let tries = 0; tries < 48 && !placed; tries++) {
          const a = this.goodSide + Math.PI + (rnd() - 0.5) * (tries < 24 ? 1.8 : 6.2);
          const d = edgeAt(a) + r * (0.75 + rnd() * 0.6) + (tries > 30 ? R * 0.3 : 0);
          const x = Math.cos(a) * d, y = Math.sin(a) * d;
          if (!this.openGround(x, y, r) || this.blockNear(x, y, r * 0.9)) continue;
          if (!groundFor(ctx, x, y, r * 1.5, r * 1.5, a, Math.max(5, r * 0.06))) continue;
          placed = { x, y, rot: a + Math.PI / 2 };
        }
        if (!placed) continue;
        this.levelGround(placed.x, placed.y, r * 0.95, r * 1.45);
        const b = site.place(placed.x, placed.y);
        if (!b) continue;
        const F = new GroundFrame(site, batch, b, placed.x, placed.y, placed.rot, 3);
        const stacks = works(F, kind, level, rnd, Y, idle);
        for (const [u, v, z] of stacks) F.smoke(u, v, z, rnd);
        this.reserve(placed.x, placed.y, r);
        this.tip({ kind: 'works', name: pretty(building), family: WORKS_NAMES[kind], good, level, workers, craftsmen, clerks, income, idle, capacity: Math.max(1, level) * 10000 },
          placed.x, placed.y, r, 25);
      }
    }
    // the fort, on the highest open ground near the town that is level enough to build on, the ground under
    // it levelled (cut and filled, its slopes blended back to the land as a glacis is)
    if (p.fort > 0) {
      const r = fortRadius(p.fort);
      let best = null;
      for (let tries = 0; tries < 64; tries++) {
        const a = rnd() * Math.PI * 2, d = edgeAt(a) + r * 1.3 + rnd() * (tries < 32 ? R * 0.5 : R * 1.4);
        const x = Math.cos(a) * d, y = Math.sin(a) * d;
        if (!this.openGround(x, y, r * 1.3) || this.blockNear(x, y, r * 1.4)) continue;
        let lo = Infinity, hi = -Infinity;
        for (const f of [0, 0.5, 1]) for (let k = 0; k < (f ? 10 : 1); k++) {
          const hh = site.height(x + Math.cos(k * 0.628) * r * f, y + Math.sin(k * 0.628) * r * f);
          lo = Math.min(lo, hh); hi = Math.max(hi, hh);
        }
        const rise = hi - lo, level = rise < Math.max(6, r * 0.05);
        const h = site.height(x, y) - d * 0.002;
        const score = level ? 1e6 + h : -rise;
        if (!best || score > best.score) best = { x, y, score };
      }
      if (best) {
        this.levelGround(best.x, best.y, r * 1.08, r * 1.9);
        const b = site.place(best.x, best.y);
        if (b) {
          fort(new Frame(site, batch, b, best.x, best.y, rnd() * Math.PI, 3), p.fort, rnd, Y);
          this.reserve(best.x, best.y, r * 1.5);
          this.tip({ kind: 'fort', name: p.fort >= 3 && Y >= 1860 ? 'Polygonal fort' : 'Star fort', level: p.fort, province: p.name }, best.x, best.y, r, 15);
        }
      }
    }
  }

  /**
   * The walls round the old town (its blocks of the inner half): a circuit a little outside them, in
   * lengths of some twenty metres each on its own ground, with towers, broken where a road goes through
   * (a gate) and where water or what else stands there lies; the blocks of the newer town on its line
   * give way to it.
   */
  walls(batch) {
    const site = this.site;
    const core = this.outline(b => b.rr < 0.55);
    const ring = core.map(v => v + 18);
    const at = a => { const f = (a / (Math.PI * 2) * 72 % 72 + 72) % 72, k = Math.floor(f), u = f - k; return ring[k] * (1 - u) + ring[(k + 1) % 72] * u; };
    // the blocks on its line give way
    this.blocks = this.blocks.filter(b => {
      const r = Math.hypot(b.x, b.y), w = at(Math.atan2(b.y, b.x)), half = Math.hypot(b.w, b.h) * 0.5;
      return Math.abs(r - w) > half + 10 || b.rr < 0.55 && r < w;
    });
    const kept = new Set(this.blocks);
    for (const d of new Set(this.blocks.map(b => b.district))) d.blocks = d.blocks.filter(b => kept.has(b));
    const S = this.S, western = this.western;
    const wallC = western ? '#a8a092' : S.id === 'indic' || S.id === 'newar' ? '#a85a3c' : S.id === 'chinese' || S.id === 'korean' ? '#7c766c' : '#c8b088';
    const C = ring.reduce((a, b) => a + b, 0) / 72 * Math.PI * 2;
    const pieces = Math.max(48, Math.round(C / 22));
    let run = 0;
    for (let k = 0; k < pieces; k++) {
      const a0 = k / pieces * Math.PI * 2, a1 = (k + 1) / pieces * Math.PI * 2;
      const x0 = Math.cos(a0) * at(a0), y0 = Math.sin(a0) * at(a0), x1 = Math.cos(a1) * at(a1), y1 = Math.sin(a1) * at(a1);
      const mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
      const b = site.place(mx, my);
      if (!b || !this.free(b) || this.roadDist(mx, my) < 10 || !site.dry(x0, y0) || !site.dry(x1, y1)) { run = 0; continue; }
      const len = Math.hypot(x1 - x0, y1 - y0) * 1.06, along = Math.atan2(y1 - y0, x1 - x0);
      site.put(batch, 'slab', b, 0, 0, 0, len, 6, 10, along, wallC);
      if (run++ % 6 === 0) site.put(batch, S.id === 'chinese' || S.id === 'korean' ? 'slab' : 'frustum', b, 0, 0, 0, 14, 14, 15, along, wallC);
    }
    this.wallRing = at;
  }

  tip(info, x, y, r, z) {
    const b = this.site.place(x, y, true);
    const pos = (b ? b.dir : this.site.up).clone().multiplyScalar((b ? b.r : 1) + z * M2R);
    this.tips.push({ ...info, pos, r, town: this.t.name });
  }

  // ------------------------------------------------------------------ the plan of the streets

  /**
   * The plan of the streets. The town is laid out in districts, each a lattice of blocks on its own
   * bearing (a planned town: one lattice throughout), the districts along a road turned to it and set so
   * that the road runs down one of their streets. The town is then grown, block by block, from its middle
   * outward over its neighbouring blocks, always onto the block that is nearest by the way it has grown
   * (a block on a slope counting as further, one on a road as nearer, so that the town keeps to the level
   * ground and reaches out along its roads), never onto water, a slope too steep to build on, the
   * railways or what else stands there, until it holds as many blocks as its people fill. A town is thus
   * always one town, as compact as its ground allows: on a hillside it fills the valley floor and the
   * gentler slopes; by a river or a bay it takes both shores near its middle.
   */
  layout() {
    const R = this.R, S = this.S, rnd = this.rnd, site = this.site;
    const grid = !!S.grid;
    const D = THREE.MathUtils.clamp(R * 0.42, 200, 850);           // district size
    const reach = R * 2.8 + 500;
    const n = Math.ceil(reach / D) + 1;
    // a planned town on the bearing of its main road through the middle, else of its own
    const mid = this.nearestRoad(0, 0, Math.max(300, R * 0.5));
    const a0 = grid ? (mid ? mid.ang : S.id === 'chinese' || S.id === 'korean' ? 0 : rnd() * Math.PI / 2) : rnd() * Math.PI / 2;
    const seeds = new Map();
    const gridB = (S.block[0] + S.block[1]) / 2;
    for (let i = -n; i <= n; i++) for (let j = -n; j <= n; j++) {
      let x = (i + (rnd() - 0.5) * 0.8) * D, y = (j + (rnd() - 0.5) * 0.8) * D;
      const core = Math.hypot(x, y) / R < 0.38;
      const [b0, b1] = S.block;
      const B = grid ? gridB : core ? b0 + rnd() * (b1 - b0) * 0.35 : b0 + (b1 - b0) * (0.35 + rnd() * 0.65);
      const irregular = grid ? 0.02 : core || !this.western ? 0.22 : 0.06;
      let ang = a0 + (grid ? 0 : (rnd() - 0.5) * (core ? 1.6 : 0.7));
      // a district along a road: its streets along the road, the road down the middle of one of them
      // (its lattice set from the road's nearest point, where the streets between its rows of blocks run)
      let ox = null, oy = null;
      const rd = this.nearestRoad(x, y, D * 0.75);
      if (rd && !grid) { ang = rd.ang + (rnd() - 0.5) * 0.06; ox = rd.x; oy = rd.y; }
      seeds.set(i + ',' + j, { x, y, ox, oy, ang, B, irregular, blocks: [] });
    }
    const nearest = (x, y) => {
      const ci = Math.round(x / D), cj = Math.round(y / D);
      let d1 = 1e18, d2 = 1e18, best = null;
      for (let i = ci - 2; i <= ci + 2; i++) for (let j = cj - 2; j <= cj + 2; j++) {
        const s = seeds.get(i + ',' + j);
        if (!s) continue;
        const d = (x - s.x) ** 2 + (y - s.y) ** 2;
        if (d < d1) { d2 = d1; d1 = d; best = s; } else if (d < d2) d2 = d;
      }
      return [best, (Math.sqrt(d2) - Math.sqrt(d1)) / 2];
    };
    // the places of blocks within reach (where they would stand; the ground is looked at as the town grows)
    const slots = [];
    for (const s of seeds.values()) {
      if (Math.hypot(s.x, s.y) > reach + D) continue;
      const c = Math.cos(s.ang), sn = Math.sin(s.ang), B = s.B;
      // the lattice's origin: on the road (a street runs along it), or at the district's middle
      const lx0 = s.ox !== null ? s.ox : grid ? Math.round(s.x / B) * B : s.x, ly0 = s.oy !== null ? s.oy : grid ? Math.round(s.y / B) * B : s.y;
      const offU = s.ox !== null ? 0 : 0.5, offV = s.ox !== null ? 0.5 : 0.5;
      // (from the road's point, the lattice must still cover the district)
      const du = (s.x - lx0) * c + (s.y - ly0) * sn, dv = -(s.x - lx0) * sn + (s.y - ly0) * c;
      const m = Math.ceil(D * 0.95 / B) + 1;
      const iu0 = Math.round(du / B), iv0 = Math.round(dv / B);
      for (let i = iu0 - m; i < iu0 + m; i++) for (let j = iv0 - m; j < iv0 + m; j++) {
        const lu = (i + offU) * B + (rnd() - 0.5) * B * s.irregular, lv = (j + offV) * B + (rnd() - 0.5) * B * s.irregular;
        const x = lx0 + c * lu - sn * lv, y = ly0 + sn * lu + c * lv;
        const r = Math.hypot(x, y);
        if (r > reach) continue;
        const [owner, edgeD] = nearest(x, y);
        if (owner !== s || !grid && edgeD < B * 0.14) continue;     // a street between districts
        const sz = 0.885 + (rnd() - 0.5) * 0.05;
        const w = B * sz * (0.9 + rnd() * 0.2), h = B * sz * (0.85 + rnd() * 0.3);
        // no block across a road (where a road bends away from the street it runs down)
        const road = this.roadDist(x, y);
        if (road < Math.min(w, h) * 0.5 + 4 && !(s.ox !== null && road > Math.min(w, h) * 0.38)) continue;
        slots.push({ x, y, w, h, ang: s.ang + (rnd() - 0.5) * s.irregular * 0.6, B, s, r, road, seed: Math.floor(rnd() * 1e9), state: 0, cost: Infinity });
      }
    }
    if (!slots.length) return;
    // (why slots were refused, for inspection: window.greatAnalyzer.layers.cities.built.get(id).stats)
    const why = this.stats = { slots: slots.length, want: 0, clear: 0, water: 0, blocked: 0, excl: 0, steep: 0, built: 0 };
    // as many blocks as the town's people fill: the blocks of its outline if all its ground could be built on
    let want = 0;
    for (const q of slots) if (q.r < this.edgeAt(Math.atan2(q.y, q.x)) * 0.93) want++;
    want = Math.max(1, want);
    why.want = want;
    // the slots by cell, for their neighbours
    const Bmax = Math.max(...slots.map(q => q.B)), cell = Bmax * 1.8;
    const hash = new Map();
    const hk = (x, y) => Math.floor(x / cell) + ',' + Math.floor(y / cell);
    for (const q of slots) { const k = hk(q.x, q.y); (hash.get(k) || hash.set(k, []).get(k)).push(q); }
    const neighbours = q => {
      const out = [], ci = Math.floor(q.x / cell), cj = Math.floor(q.y / cell), lim = Math.max(q.B, 60) * 1.75;
      for (let i = ci - 1; i <= ci + 1; i++) for (let j = cj - 1; j <= cj + 1; j++)
        for (const o of hash.get(i + ',' + j) || []) if (o !== q && Math.hypot(o.x - q.x, o.y - q.y) < lim) out.push(o);
      return out;
    };
    // whether a block can stand at a slot: all of it on firm land, clear, not across a road, and on ground a town is built on
    // (no steeper than about one in three across it; each house stands on its own ground, each mass of a
    // block seen from afar reaches down to the lowest ground under it); its slope, 0 level to 1 the steepest
    const test = q => {
      if (q.state) return q.state > 0;
      const ca = Math.cos(q.ang), sa = Math.sin(q.ang);
      if (!this.clear(q.x, q.y, Math.hypot(q.w, q.h) * 0.5)) { q.state = -1; why.clear++; return false; }
      for (const [u, v] of [[0, 0], [0.5, 0.5], [-0.5, 0.5], [0.5, -0.5], [-0.5, -0.5], [0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5]]) {
        const px = q.x + ca * u * q.w - sa * v * q.h, py = q.y + sa * u * q.w + ca * v * q.h;
        const d = site.dirAt(px, py);
        const [la, lo] = latLonOf(d);
        if (!this.globe.isFirmLand(la, lo)) { q.state = -1; why.water++; return false; }
        if (this.blocked(d)) { q.state = -1; why.blocked++; return false; }
        if (this.excl.some(e => e.dir.angleTo(d) < e.r)) { q.state = -1; why.excl++; return false; }
      }
      const hc = site.height(q.x, q.y);
      let rise = 0;
      for (const [u, v] of [[0.5, 0.5], [-0.5, 0.5], [0.5, -0.5], [-0.5, -0.5]])
        rise = Math.max(rise, Math.abs(site.height(q.x + ca * u * q.w - sa * v * q.h, q.y + sa * u * q.w + ca * v * q.h) - hc));
      const lim = 0.33 * Math.hypot(q.w, q.h) * 0.5;
      if (rise > lim) { q.state = -1; why.steep++; return false; }
      q.slope = rise / lim;
      q.b = site.place(q.x, q.y);
      if (!q.b) { q.state = -1; why.water++; return false; }
      q.state = 1;
      return true;
    };
    // the growth: from every good block near the middle (both shores of a river, both sides of a ridge),
    // over the nearest block by the way grown
    const heap = new MinHeap();
    // (a great port's quarters on the far side of its harbour or strait, Galata across the Golden Horn,
    // grow from their own shores as much as from the middle)
    // (each looked at only when its turn comes: a great city has thousands within reach of its middle)
    let start = slots.filter(q => q.r < Math.max(Bmax * 1.5, R * 0.45));
    if (!start.length) start = slots.slice().sort((a, b) => a.r - b.r).slice(0, 600);
    for (const q of start) { q.cost = q.r * 1.2; heap.push(q, q.cost); }
    const built = [];
    while (heap.size && built.length < want) {
      const q = heap.pop();
      if (q.done || !test(q)) continue;
      q.done = true;
      built.push(q);
      for (const o of neighbours(q)) {
        if (o.done || !test(o)) continue;
        const step = Math.hypot(o.x - q.x, o.y - q.y) * (1 + 2.2 * o.slope) * (o.road < o.B * 1.2 ? 0.6 : 1);
        // (a pull back toward the middle, so that the town stays round where nothing shapes it)
        const c = q.cost + step + 0.15 * Math.max(0, o.r - q.r);
        if (c < o.cost) { o.cost = c; heap.push(o, c); }
      }
    }
    // the blocks; those with few neighbours built round them are the town's edge (built only toward the town)
    const Req = Math.max(R * 0.5, Math.sqrt(built.length / Math.PI) * built.reduce((a, q) => a + q.B, 0) / Math.max(1, built.length));
    for (const q of built) {
      let mates = 0;
      for (const o of neighbours(q)) if (o.done) mates++;
      const blk = { x: q.x, y: q.y, ang: q.ang, w: q.w, h: q.h, rr: q.r / Req, road: q.road, b: q.b, seed: q.seed, district: q.s, cls: 2, use: 'houses', edge: mates < 5 };
      if (q.r < Req * 0.9 && rnd() < 0.025) blk.use = 'park';
      this.blocks.push(blk);
      q.s.blocks.push(blk);
    }
    this.Req = Req;
    why.built = built.length;
    this.assignClasses([...seeds.values()].filter(s => s.blocks.length));
  }

  /** the blocks in their districts of building (built house by house together) */
  chunkBlocks() {
    // (how far the town reaches, for the ground tiles its streets are painted into)
    this.extent = this.blocks.reduce((m, b) => Math.max(m, Math.hypot(b.x, b.y) + Math.hypot(b.w, b.h) * 0.5 + 40), this.R);
    for (const blk of this.blocks) {
      const ci = Math.floor(blk.x / CHUNK), cj = Math.floor(blk.y / CHUNK), key = ci + ',' + cj;
      let ch = this.chunks.get(key);
      if (!ch) { ch = { key, cx: (ci + 0.5) * CHUNK, cy: (cj + 0.5) * CHUNK, blocks: [], near: null, farBatch: null }; this.chunks.set(key, ch); }
      ch.blocks.push(blk);
    }
  }

  /**
   * Who lives where: each district (or, in a small town, each block) is ranked by how desirable it is
   * (the better side of town, near the middle but not in the old crowded core, away from the works and
   * the railway), and the classes are dealt out from the top, each to as much ground as its people take
   * (the rich take much ground to a head, the slums little).
   */
  assignClasses(districts) {
    const t = this.t, p = t.p, rnd = this.rnd;
    let H = (p.housing || [0, 0, 1, 0, 0, 0]).slice(0, 6);
    if (!t.main) H = H.map((v, i) => v * (i === 5 ? 0.3 : 1));      // the rich live in the main town
    // the wealth of the province lifts or lowers how its people are housed
    const wealth = t.wealth;
    const areas = H.map((v, i) => v * AREA_PER_HEAD[i]);
    const total = areas.reduce((a, b) => a + b, 0);
    if (total <= 0) return;
    const units = districts.length >= 5 ? districts : this.blocks.map(b => ({ blocks: [b], x: b.x, y: b.y }));
    const worksSpots = this.tips.filter(f => f.kind === 'works');
    const score = u => {
      const a = Math.atan2(u.y, u.x), rr = Math.hypot(u.x, u.y) / Math.max(1, this.R);
      let s = 0.9 * Math.cos(a - this.goodSide) - 0.6 * Math.abs(rr - 0.45) + (rnd() - 0.5) * 0.5;
      for (const f of worksSpots) {
        const [fx, fy] = this.toLocal(f.pos);
        s -= 0.7 * Math.exp(-Math.hypot(fx - u.x, fy - u.y) / Math.max(250, this.R * 0.35));
      }
      return s;
    };
    for (const u of units) u.score = score(u);
    units.sort((a, b) => b.score - a.score);
    const totalBlocks = units.reduce((s, u) => s + u.blocks.length, 0);
    // the share of the ground of each class, from the top (rich) down
    let cls = 5, used = 0, quota = areas[5] / total * totalBlocks;
    for (const u of units) {
      while (cls > 0 && used >= quota - 1e-9) { cls--; quota += areas[cls] / total * totalBlocks; }
      for (const blk of u.blocks) {
        // a little mixing: a block now and then a class better or worse than its district
        let c = cls;
        const r = rnd();
        if (r < 0.08 && c < 5) c++; else if (r > 0.9 && c > 0) c--;
        if (wealth > 1.8 && c < 4 && rnd() < 0.25) c++;
        if (wealth < 0.45 && c > 0 && rnd() < 0.25) c--;
        blk.cls = c;
      }
      used += u.blocks.length;
    }
  }

  toLocal(v) {
    const d = v.clone().normalize().sub(this.site.up).multiplyScalar(1 / M2R);
    return [d.dot(this.site.E), d.dot(this.site.N)];
  }

  // ------------------------------------------------------------------ the places of worship

  /**
   * The town's places of worship, one for every several thousand townspeople, shared among its faiths in
   * proportion to their followers (the largest remainders, and at least one for any faith of a sizeable
   * minority), each given a block of its own: the greatest, of the town's main faith, at the middle.
   */
  temples() {
    const t = this.t, p = t.p, rnd = this.rnd, Y = this.year;
    const people = t.urban * 4;
    let n = THREE.MathUtils.clamp(Math.round(people / 9000), 1, t.main ? 60 : 4);
    if (this.blocks.length < 4) n = Math.min(n, 1);
    const rels = Object.entries(p.religionsAll || p.religions || { [p.religion]: 1 }).filter(([, v]) => v > 0);
    const sum = rels.reduce((s, [, v]) => s + v, 0) || 1;
    const alloc = rels.map(([r, v]) => ({ r, exact: n * v / sum, k: Math.floor(n * v / sum) }));
    let left = n - alloc.reduce((s, a) => s + a.k, 0);
    alloc.slice().sort((a, b) => (b.exact - b.k) - (a.exact - a.k)).forEach(a => { if (left > 0) { a.k++; left--; } });
    if (n >= 3) for (const a of alloc) if (a.k === 0 && a.exact / n >= 0.06) {
      a.k = 1;
      const top = alloc.reduce((m, x) => x.k > m.k ? x : m, alloc[0]);
      if (top.k > 1) top.k--;
    }
    const list = [];
    alloc.sort((a, b) => b.exact - a.exact);
    for (const a of alloc) for (let i = 0; i < a.k; i++) list.push(a.r);
    // blocks for them: the first at the middle, the rest spread about the town, apart from one another
    const cands = this.blocks.filter(b => b.use === 'houses' && b.rr < 0.95).sort((a, b) => a.rr - b.rr);
    const taken = [];
    list.forEach((rel, i) => {
      const kind = templeKind(rel, this.S.id, t.lat, t.lon);
      const [fu, fv] = foot(kind);
      const want = i === 0 ? THREE.MathUtils.clamp(1 + this.big * 1.4, 1, 2.4) : 0.8 + rnd() * 0.45;
      let best = null;
      const pool = i === 0 ? cands.slice(0, Math.max(3, Math.ceil(cands.length * 0.04))) : cands;
      for (let tries = 0; tries < 60 && !best; tries++) {
        const b = i === 0 ? pool[tries % pool.length] : pool[Math.floor(rnd() * pool.length)];
        if (!b || b.use !== 'houses') continue;
        if (taken.some(q => Math.hypot(q.x - b.x, q.y - b.y) < Math.max(220, this.R * 0.18))) continue;
        const k = Math.min(want, 0.9 * Math.min(b.w / fu, b.h / fv));
        if (k < 0.45) continue;
        best = { b, k };
      }
      if (!best) return;
      const { b, k } = best;
      b.use = 'temple';
      b.temple = { kind, k, rel };
      taken.push(b);
      // the square before the town's great church, mosque or temple
      if (i === 0) {
        const sq = this.blocks.find(q => q.use === 'houses' && Math.hypot(q.x - b.x, q.y - b.y) < Math.hypot(b.w, b.h) * 1.25);
        if (sq) sq.use = 'square';
      }
    });
  }

  // ------------------------------------------------------------------ far: the masses of the blocks

  ctx(blk, R) {
    const S = this.S, P = plan(S, CLASSES[blk.cls], this.big, this.t.wealth, this.year);
    return {
      style: S, P, R, year: this.year, highland: S.highland, centre: Math.exp(-blk.rr * blk.rr * 2.2) * this.big,
      main: blk.road < Math.max(25, blk.w * 0.9), mansard: S.mansard && this.year >= S.mansard && P.k >= 3 && this.big > 0.3,
      chimneys: Math.abs(this.t.lat) > 38 && /brick|french|central|nordic|russian|american|antipodes|balkan|japanese/.test(S.id) && S.id !== 'japanese',
      free: b => this.free(b),
    };
  }

  buildFar() {
    const site = this.site;
    for (const ch of this.chunks.values()) {
      const batch = new Batch();
      for (const blk of ch.blocks) this.far(batch, blk);
      ch.farBatch = batch;
    }
    this.farMeshes = this.frameGroup();
    this.group.add(this.farMeshes);
    this.refreshFar();
    // the special buildings and the moored ships stand at every distance
    this.group.add(this.meshesOf(this.special));
    if (this.moored.length) this.group.add(this.ships());
    void site;
  }

  /** a block from afar: its ranges of houses round the yards, or its huts; its temple; its trees */
  far(batch, blk) {
    const site = this.site, S = this.S, R = rng(blk.seed);
    if (blk.use === 'park') { this.trees(batch, blk, R, 0.4); return; }
    if (blk.use === 'square') return;
    if (blk.use === 'temple') { this.templeOf(batch, blk); return; }
    const P = plan(S, CLASSES[blk.cls], this.big, this.t.wealth, this.year);
    const pal = palette(S, P.k);
    const h = Math.max(1, Math.round(lerp(P.s0, P.s1, 0.5) + (P.tenement ? 2 : 0))) * 3.4 + 1;
    const roofC = S.roof === 'flat' ? pick(R, pal.walls) : pick(R, pal.roofs);
    if (S.kind === 'clusters' || S.kind === 'stilts' || P.k === 0 && (S.kind !== 'rows' || S.slum)) { this.huts(batch, blk, R, 0.5); return; }
    // each mass on the ground at its own middle, reaching down to the lowest ground under its length (on a
    // hillside a whole block set at the ground of its middle stood out of the slope below and sank into it above)
    const put = (kind, ox, oy, z, sx, sy, sz, rot, col) => {
      const px = blk.x + ox, py = blk.y + oy;
      const b = site.place(px, py) || blk.b;
      let foot = FOOTING;
      if (z === 0) {
        const c = Math.cos(rot), sn = Math.sin(rot);
        for (const [u, v] of [[0.5, 0], [-0.5, 0], [0, 0.5], [0, -0.5]]) {
          const e = site.place(px + c * u * sx - sn * v * sy, py + sn * u * sx + c * v * sy);
          if (e) foot = Math.max(foot, FOOTING + (b.r - e.r) / M2R);
        }
      }
      site.put(batch, kind, b, 0, 0, z, sx, sy, sz, rot, col, foot);
    };
    if (LOW) { put('box', 0, 0, 0, blk.w * 0.9, blk.h * 0.9, h, blk.ang, roofC); return; }
    const detached = (S.kind === 'detached' && !P.rows) || P.k === 5 && blk.rr > 0.4;
    if (detached) {
      // houses in their gardens: a mass here and there
      const n = Math.max(1, Math.round(blk.w * blk.h / (P.k >= 4 ? 1800 : 700)));
      for (let i = 0; i < n; i++) {
        const ox = (R() - 0.5) * blk.w * 0.7, oy = (R() - 0.5) * blk.h * 0.7;
        put('box', ox, oy, 0, 10 + P.k * 3, 8 + P.k * 2, h * 0.8, blk.ang, pick(R, pal.walls));
        put(S.roof === 'flat' ? 'box' : 'hip', ox, oy, h * 0.8, 11 + P.k * 3, 9 + P.k * 2, S.roof === 'flat' ? 0.6 : 3, blk.ang, roofC);
      }
      return;
    }
    // four ranges round the block's yards (in the suburbs only along the streets built up)
    const d = S.kind === 'halls' ? 11 : P.k >= 3 ? 15 : 11;
    const sides = S.kind === 'rows' || S.kind === 'detached' ? this.sidesOf(blk, P) : [0, 1, 2, 3];
    for (const k of sides) {
      const a = blk.ang + k * Math.PI / 2;
      const len = (k % 2 ? blk.h - 2 * d : blk.w);
      const off = (k % 2 ? blk.w : blk.h) / 2 - d / 2;
      const ox = -Math.sin(a) * off, oy = Math.cos(a) * off;
      put('box', ox, oy, 0, len, d, h, a, pick(R, pal.walls));
      put(S.roof === 'flat' ? 'box' : S.roof === 'gable' ? 'gable' : 'hip', ox, oy, h, len, d * 1.02, S.roof === 'flat' ? 0.6 : d * 0.32, a, roofC);
    }
  }

  templeOf(batch, blk) {
    const { kind, k } = blk.temple;
    const R = rng(blk.seed);
    // (its walls reach down to the lowest ground under the block: on a hillside its lower side stands on a terrace)
    const site = this.site, c = Math.cos(blk.ang), sn = Math.sin(blk.ang);
    let foot = FOOTING;
    for (const [u, v] of [[0.5, 0.5], [-0.5, 0.5], [0.5, -0.5], [-0.5, -0.5]]) {
      const e = site.place(blk.x + c * u * blk.w * 0.8 - sn * v * blk.h * 0.8, blk.y + sn * u * blk.w * 0.8 + c * v * blk.h * 0.8);
      if (e) foot = Math.max(foot, FOOTING + (blk.b.r - e.r) / M2R);
    }
    temple(new Frame(site, batch, blk.b, blk.x, blk.y, blk.ang, foot), kind, k, R, this.year);
  }

  /** packs the far masses of the districts not built house by house into one set of meshes */
  refreshFar() {
    const totals = {};
    for (const k of SHAPE_NAMES) totals[k] = 0;
    for (const ch of this.chunks.values()) if (!ch.near) for (const k of SHAPE_NAMES) totals[k] += ch.farBatch.parts[k].n;
    for (const mesh of [...this.farMeshes.children]) { this.farMeshes.remove(mesh); mesh.dispose(); }
    for (const k of SHAPE_NAMES) {
      const n = totals[k];
      if (!n) continue;
      const mesh = this.newMesh(k, n);
      let o = 0;
      for (const ch of this.chunks.values()) {
        if (ch.near) continue;
        const P = ch.farBatch.parts[k];
        if (!P.n) continue;
        mesh.instanceMatrix.array.set(P.m.subarray(0, P.n * 16), o * 16);
        mesh.instanceColor.array.set(P.c.subarray(0, P.n * 3), o * 3);
        o += P.n;
      }
      this.farMeshes.add(mesh);
    }
  }

  newMesh(kind, n) {
    const mats = this.layer.mats;
    const mesh = new THREE.InstancedMesh(SHAPES[kind], kind === 'box' || kind === 'cyl' ? mats.body : mats.roof, n);
    mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(n * 3), 3);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    // the whole town's bounds (instances are placed relative to its origin)
    mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(), (this.R * 2.2 + 3000) * M2R);
    return mesh;
  }

  frameGroup() { const g = new THREE.Group(); g.position.copy(this.site.origin); return g; }

  superOf(ch) { return Math.floor(ch.cx / (CHUNK * 3)) + ',' + Math.floor(ch.cy / (CHUNK * 3)); }

  /** (re)draws one group of districts built house by house, from the batches of its districts */
  refreshSuper(key) {
    if (!this.supers) this.supers = new Map();
    const old = this.supers.get(key);
    if (old) { this.group.remove(old); old.traverse(o => { if (o.isInstancedMesh) o.dispose(); if (o.isPoints) o.geometry.dispose(); }); this.supers.delete(key); }
    const batches = [];
    for (const ch of this.chunks.values()) if (ch.near && this.superOf(ch) === key) batches.push(ch.near);
    if (!batches.length) return;
    const merged = new Batch();
    for (const k of SHAPE_NAMES) {
      let n = 0;
      for (const b of batches) n += b.parts[k].n;
      if (!n) continue;
      const P = merged.parts[k];
      P.m = new Float32Array(n * 16); P.c = new Float32Array(n * 3); P.n = n;
      let o = 0;
      for (const b of batches) {
        const Q = b.parts[k];
        if (!Q.n) continue;
        P.m.set(Q.m.subarray(0, Q.n * 16), o * 16); P.c.set(Q.c.subarray(0, Q.n * 3), o * 3);
        o += Q.n;
      }
    }
    for (const b of batches) for (const v of b.smoke) merged.smoke.push(v);
    const g = this.meshesOf(merged);
    this.supers.set(key, g);
    this.group.add(g);
  }

  meshesOf(batch) {
    const wrap = new THREE.Group(), g = this.frameGroup();
    wrap.add(g);
    for (const k of SHAPE_NAMES) {
      const P = batch.parts[k];
      if (!P.n) continue;
      const mesh = this.newMesh(k, P.n);
      mesh.instanceMatrix.array.set(P.m.subarray(0, P.n * 16));
      mesh.instanceColor.array.set(P.c.subarray(0, P.n * 3));
      g.add(mesh);
    }
    if (batch.smoke.length) {
      const s = batch.smoke, n = s.length / 4;
      const pos = new Float32Array(n * 3), seed = new Float32Array(n);
      for (let i = 0; i < n; i++) { pos[i * 3] = s[i * 4]; pos[i * 3 + 1] = s[i * 4 + 1]; pos[i * 3 + 2] = s[i * 4 + 2]; seed[i] = s[i * 4 + 3]; }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
      geo.setAttribute('aSeed', new THREE.BufferAttribute(seed, 1));
      geo.computeBoundingSphere();
      geo.boundingSphere.radius += 500 * M2R;
      const pts = new THREE.Points(geo, this.layer.smokeMat);
      pts.renderOrder = 4;
      wrap.add(pts);
    }
    return wrap;
  }

  /** the ships at the town's moorings (warships at the naval base, merchantmen at the piers), afloat with their foam */
  ships() {
    const g = this.frameGroup(), site = this.site;
    const byKind = new Map();
    for (const [kind, FW, [u, v, rot]] of this.moored) {
      const [x, y] = FW.at(u, v);
      const dir = site.dirAt(x, y);
      const [la, lo] = latLonOf(dir);
      if (this.globe.isLand(la, lo)) continue;
      (byKind.get(kind) || byKind.set(kind, []).get(kind)).push({ dir, ang: FW.rot + rot, r: this.globe.groundAt(la, lo) });
    }
    const water = new WhiteWater(this.globe, this.moored.length);
    water.begin(0);
    const m4 = new THREE.Matrix4(), e = new THREE.Vector3(), n = new THREE.Vector3();
    for (const [kind, list] of byKind) {
      const [L, B] = SHIP_SIZE[kind];
      const keep = list.filter(s => {
        // the whole hull on the water
        for (const [a, b] of [[0.5, 0], [-0.5, 0], [0, 0.7], [0, -0.7]]) {
          const dx = Math.cos(s.ang) * a * L - Math.sin(s.ang) * b * B, dy = Math.sin(s.ang) * a * L + Math.cos(s.ang) * b * B;
          const [px, py] = this.toLocal(s.dir);
          if (site.dry(px + dx, py + dy)) return false;
        }
        return true;
      });
      if (!keep.length) continue;
      const mesh = new THREE.InstancedMesh(this.layer.shipGeoms[kind], this.layer.mats.ship, keep.length);
      keep.forEach((s, i) => {
        const up = s.dir;
        e.copy(site.E).multiplyScalar(Math.cos(s.ang)).addScaledVector(site.N, Math.sin(s.ang));
        e.addScaledVector(up, -e.dot(up)).normalize();
        n.crossVectors(up, e);
        // (on the water as drawn, which over the flats of a harbour lies a little above the sea's level)
        const at = up.clone().multiplyScalar(s.r || 1).sub(this.site.origin);
        m4.makeBasis(e.clone().multiplyScalar(M2R), n.clone().multiplyScalar(M2R), up.clone().multiplyScalar(M2R)).setPosition(at);
        mesh.setMatrixAt(i, m4);
        water.add(at, e.clone(), up.clone(), L, B, 1, 0, i * 0.37);
      });
      mesh.castShadow = mesh.receiveShadow = true;
      mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(), (this.R * 2.2 + 4000) * M2R);
      g.add(mesh);
    }
    water.end();
    g.add(water.wakes, water.rings);
    return g;
  }

  // ------------------------------------------------------------------ near: house by house

  /**
   * Keeps the districts near the view built house by house: those near the view's centre, and those
   * near the camera itself (the foreground of a tilted view lies far from its centre). A district is
   * built when it comes within reach and taken down only when it is well out of it, so that none
   * flickers at the edge. Returns false while work remains. live: whether the town is in the scene (a
   * town being rebuilt beside its old self is made ready without being shown).
   */
  update(target, nearOn, budget, live, reach = { target: NEAR_M, cam: NEAR_M * 2.4, cam3: null }) {
    if (!this.farMeshes) return true;
    const d = target.clone().sub(this.site.up).multiplyScalar(1 / M2R);
    const tx = d.dot(this.site.E), ty = d.dot(this.site.N);
    let cx = 1e9, cy = 1e9, cz = 1e9;
    if (reach.cam3) {
      const c = reach.cam3.clone().sub(this.site.up).multiplyScalar(1 / M2R);
      cx = c.dot(this.site.E); cy = c.dot(this.site.N); cz = c.dot(this.site.up);
    }
    let changed = false, done = true;
    const inR = reach.target + CHUNK * 0.7, camR = reach.cam + CHUNK * 0.7;
    const dirty = new Set();
    for (const ch of this.chunks.values()) {
      const dist = Math.hypot(ch.cx - tx, ch.cy - ty), distCam = Math.hypot(ch.cx - cx, ch.cy - cy, cz);
      const want = nearOn && (dist < inR || distCam < camR), keep = nearOn && (dist < inR * 1.35 || distCam < camR * 1.35);
      if (want && !ch.near) {
        if (!budget()) { done = false; continue; }
        const batch = new Batch();
        for (const blk of ch.blocks) this.detail(batch, blk);
        ch.near = batch;
        dirty.add(this.superOf(ch));
        changed = true;
      } else if (!keep && ch.near) {
        ch.near = null;
        dirty.add(this.superOf(ch));
        changed = true;
      }
    }
    // the districts built house by house are drawn together, a few at a time (each group of three by
    // three districts in one set of meshes), so that a city close up costs tens of draws, not hundreds
    for (const key of dirty) this.refreshSuper(key);
    if (changed) this.refreshFar();
    void live;
    return done;
  }

  detail(batch, blk) {
    const R = rng(blk.seed);
    if (blk.use === 'park') { this.trees(batch, blk, R, 1); return; }
    if (blk.use === 'square') { this.square(batch, blk, R); return; }
    if (blk.use === 'temple') { this.templeOf(batch, blk); return; }
    const ctx = this.ctx(blk, R);
    const { style: S, P } = ctx;
    const kind = S.kind;
    if (P.k === 0) {
      // the slums: hovels and shanties (in a town of rows, behind a broken front of cottages; in a town
      // of shophouses, its kampongs on stilts)
      if (S.slum === 'stilts') fillStilts(this.site, batch, blk, ctx);
      else if (kind === 'rows' && this.western) fillSlum(this.site, batch, blk, ctx);
      else fillClusters(this.site, batch, blk, ctx, true);
      return;
    }
    if (P.tenement) { fillTenement(this.site, batch, blk, ctx); return; }
    if (kind === 'clusters') { fillClusters(this.site, batch, blk, ctx); return; }
    if (kind === 'stilts') { fillStilts(this.site, batch, blk, ctx); return; }
    if (kind === 'halls') { fillHalls(this.site, batch, blk, ctx); return; }
    if (kind === 'courtyard') { fillCourtyards(this.site, batch, blk, ctx); return; }
    if (kind === 'detached' && !P.rows || P.k === 5 && blk.rr > 0.35) { fillLots(this.site, batch, blk, ctx); return; }
    fillRows(this.site, batch, blk, ctx, this.sidesOf(blk, P));
  }

  /**
   * The streets of a block that are built up: all four in the town proper; in its suburbs (its outer
   * blocks) the two along its longer sides, gardens between them; at its edge the one facing the town.
   */
  sidesOf(blk, P) {
    if (P.k >= 4 || P.tenement || blk.rr < 0.82) return [0, 1, 2, 3];
    if (blk.rr < 1.02) return blk.w >= blk.h ? [0, 2] : [1, 3];
    return blk.w >= blk.h ? [0] : [1];
  }

  /** a square: paving, a fountain or a statue on its plinth, a few trees round it */
  square(batch, blk, R) {
    const F = new GroundFrame(this.site, batch, blk.b, blk.x, blk.y, blk.ang);
    F.put('cyl', 0, 0, 0, 6, 6, 1.2, '#b8b0a0');
    if (R() < 0.5) F.put('cyl', 0, 0, 1.2, 1.4, 1.4, 5, '#8a8478');
    else F.put('cyl', 0, 0, 1.2, 4.4, 4.4, 0.8, '#6a8a9a');
    for (let k = 0; k < 8; k++) {
      const a = k / 8 * Math.PI * 2;
      tree(F, Math.cos(a) * blk.w * 0.38, Math.sin(a) * blk.h * 0.38, R, 0.8);
    }
  }

  huts(batch, blk, R, share) {
    const site = this.site, pal = palette(this.S, Math.max(0, blk.cls));
    const n = Math.max(3, Math.round(blk.w * blk.h / 420 * share));
    const placed = [];
    for (let k = 0, tries = 0; k < n && tries < n * 4; tries++) {
      const ox = (R() - 0.5) * blk.w * 0.85, oy = (R() - 0.5) * blk.h * 0.85, r = 3 + R() * 2.5;
      if (placed.some(([x, y, q]) => Math.hypot(x - ox, y - oy) < q + r + 1)) continue;
      placed.push([ox, oy, r]);
      k++;
      const h = 2.2 + R() * 0.8;
      // each hut on its own ground
      const b = site.place(blk.x + ox, blk.y + oy);
      if (!b) continue;
      if (this.S.kind === 'stilts' || this.S.slum === 'stilts') {
        // a house on its posts: a long frame under a steep thatch, along the block
        const a = blk.ang + (R() < 0.5 ? 0 : Math.PI / 2);
        site.put(batch, 'box', b, 0, 0, 0, r * 2.6, r * 1.8, h + 1.6, a, pick(R, pal.walls), 2);
        site.put(batch, 'gable', b, 0, 0, h + 1.6, r * 2.9, r * 2.1, r * 0.9, a, pick(R, pal.roofs));
        continue;
      }
      site.put(batch, 'cyl', b, 0, 0, 0, r * 2, r * 2, h, 0, pick(R, pal.walls));
      site.put(batch, this.S.roof === 'yurt' ? 'dome' : 'cone', b, 0, 0, h, r * 2.4, r * 2.4, r * 1.2, 0, pick(R, pal.roofs));
    }
  }

  /** a park or garden: trees */
  trees(batch, blk, R, share) {
    const F = new GroundFrame(this.site, batch, blk.b, blk.x, blk.y, blk.ang);
    const n = Math.round(blk.w * blk.h / 160 * share);
    const placed = [];
    for (let k = 0, tries = 0; k < n && tries < n * 3; tries++) {
      const u = (R() - 0.5) * blk.w * 0.9, v = (R() - 0.5) * blk.h * 0.9;
      if (placed.some(([a, b]) => Math.hypot(a - u, b - v) < 7)) continue;
      placed.push([u, v]);
      k++;
      tree(F, u, v, R);
    }
  }
}
