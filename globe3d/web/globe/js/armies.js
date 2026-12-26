// Armies and fleets where the save has them. From afar each is a counter pinned to its place on the
// map, in its nation's flag, with its strength (men, or ships), edged in red when it is losing men to
// attrition or laying siege; counters never sprawl, and where several stand together they stack.
// Close to the ground each is drawn at its true size and on its own ground: an army is its camp, the
// tents of each regiment in lines, the headquarters' marquees and flag in front, the guns and wagons
// parked behind, pitched on open, level land clear of towns, railways, woods and water, and apart from
// any other camp; a fleet is its ships (ships of the line, then ironclads, then battleships), in line
// ahead out at sea or moored in a row off the town in port, afloat at their waterline.
import * as THREE from 'three';
import { dirOf, frame, latLonOf, M2R, R_M } from './earth/geo.js';
import { ModelBuilder, pbrBuildingMaterial } from './buildings.js';
import { shipGeometries, warshipOf, shipKindOf, SHIP_SIZE, WhiteWater } from './ships.js';

const SHOW_ALT = 0.12;          // counters up to 765 km
let NEAR_ALT = 0.007;           // the camps and fleets themselves below 45 km
let REACH = 0.006;              // and within 38 km of the view's centre
/** the reach of the camps and fleets, scaled by the draw distance setting */
/** half the width (metres) of each part of a camp, over which it finds the ground it stands on */
const FOOT_M = { tent: 3, marquee: 6.5, pole: 0.6, gun: 2.5, wagon: 3, fire: 1.2 };
export function setArmyReach(k) { NEAR_ALT = 0.007 * k; REACH = 0.006 * k; }
const MEN_PER_TENT = 14;

function bellTent(M) { M.cyl(0, 0, 0, 2.1, 1.1, '#e8e2d2').cone(0, 0, 1.1, 2.25, 2.4, '#efe9da').cyl(0, 0, 3.4, 0.05, 0.6, '#5a4630'); }
function marquee(M) { M.add('box', 0, 0, 0, 9, 5.5, 2.4, '#e6dfcc').gable(0, 0, 2.4, 9.4, 6, 1.9, '#ece4d0'); }
function pole(M) { M.add('cyl', 0, 0, 0, 0.3, 0.3, 14, '#4a3a2a').cone(0, 0, 14, 0.35, 0.8, '#c8a040'); }
function gun(M) {
  M.add('cyl', 0, 0, 0.75, 0.38, 0.38, 2.6, '#2e3032', 0, 0, Math.PI / 2).add('box', -1.2, 0, 0.3, 2.2, 0.4, 0.4, '#5a4030');
  for (const y of [0.75, -0.75]) M.add('cyl', 0, y, 0.7, 1.4, 1.4, 0.12, '#4a3626', 0, Math.PI / 2);
}
function wagon(M) {
  M.add('box', 0, 0, 0.8, 3.8, 1.6, 0.5, '#6a4a30').add('dome', 0, 0, 1.3, 4.0, 1.8, 1.3, '#e2dccb');
  for (const x of [-1.3, 1.3]) for (const y of [0.85, -0.85]) M.add('cyl', x, y, 0.62, 1.25, 1.25, 0.12, '#3a2a1e', 0, Math.PI / 2);
}
function fire(M) { M.add('cyl', 0, 0, 0, 1.2, 1.2, 0.2, '#3a3028'); }

export class ArmyLayer {
  constructor(globe, root) {
    this.globe = globe;
    this.root = root;
    this.visible = false;
    this.group = new THREE.Group();
    globe.scene.add(this.group);
    this.items = [];
    this.screen = [];
    this.counters = [];
    this.keepOut = null;
    this.time = 0;
  }

  setKeepOut(k) { this.keepOut = k; }

  setWorld(world, provById) {
    for (const it of this.items) this.disposeItem(it);
    for (const el of this.counters) el.remove();
    this.counters = [];
    this.items = [];
    this.world = world;
    this.year = world.meta.year || 1836;
    const count = new Map();
    for (const a of world.armies || []) {
      if (a.embarked) continue;
      const p = provById.get(a.location);
      // a fleet in port lies off its town (the game's spot for units in a coastal province is inland)
      const ll = p && (a.navy && !p.sea && p.rc ? p.rc : p.ru || p.rc || p.rcen);
      if (!ll) continue;
      const n = world.nations[a.tag];
      const colour = n && Array.isArray(n.colour) ? new THREE.Color().setRGB(n.colour[0] / 255, n.colour[1] / 255, n.colour[2] / 255, THREE.SRGBColorSpace) : new THREE.Color(0xaaaaaa);
      const k = count.get(a.location) || 0;
      count.set(a.location, k + 1);
      this.items.push({
        a, p, slot: k, colour, lat: ll[0], lon: ll[1], dir: dirOf(ll[0], ll[1]), fleet: !!a.navy,
        inPort: !!a.navy && !p.sea, town: p.rc ? dirOf(p.rc[0], p.rc[1]) : null,
        troubled: !a.navy && (a.lossPerMonth > 0 || a.besieging),
        site: null, built: null,
      });
    }
    if (!this.geoms) {
      // (the canvas reaches 6 m into the ground: each part is set on the highest ground under it, and
      // reaches down to the lowest, so that on a slope, or where the ground drawn at a coarser level lies
      // a little lower than the elevation the camp was pitched on, none is buried and none stands on air)
      const M = f => { const b = new ModelBuilder(); f(b); return b.build({ footing: 6 }); };
      this.geoms = { tent: M(bellTent), marquee: M(marquee), pole: M(pole), gun: M(gun), wagon: M(wagon), fire: M(fire) };
      this.mat = pbrBuildingMaterial(this.globe, { vertexColors: true, glow: 0, roughness: 0.85 });
    }
    if (!this.shipGeoms || this.shipYear !== this.year) {
      this.shipGeoms = shipGeometries(this.year);
      this.shipYear = this.year;
      this.shipMat = pbrBuildingMaterial(this.globe, { vertexColors: true, glow: 0, roughness: 0.7 });
    }
    this.group.visible = this.visible && this.items.length > 0;
  }

  setVisible(on) {
    this.visible = on;
    this.group.visible = on && this.items.length > 0;
    if (!on) for (const el of this.counters) el.style.display = 'none';
  }

  /** the camps' and fleets' grounds, for the woods and the towns to keep clear of */
  keepOutNear(centre, radius) {
    const out = [];
    for (const it of this.items) if (it.site && !it.fleet && it.site.dir.angleTo(centre) < radius + it.site.r * M2R) out.push({ dir: it.site.dir, r: it.site.r * M2R });
    return out;
  }

  disposeItem(it) {
    if (it.built) { this.group.remove(it.built); it.built.traverse(o => { if (o.isInstancedMesh) o.dispose(); if (o.isMesh && o.userData.own) { o.geometry.dispose(); o.material.dispose(); } }); it.built = null; }
  }

  // ------------------------------------------------------------------ where each stands

  /** an army's camp ground: open, level land near its place, clear of everything and of the other camps */
  chooseCampSite(it) {
    const g = this.globe, men = it.a.men || 3000;
    const tents = Math.min(3200, Math.max(24, Math.round(men / MEN_PER_TENT)));
    const regiments = Math.max(1, Math.min(60, it.a.units || Math.round(men / 3000)));
    // the camp's half-size: regiments in rows of five blocks, each block some 70 m by 150 m with its street
    const perRow = Math.min(5, regiments), rows = Math.ceil(regiments / perRow);
    const halfW = perRow * 45, halfH = rows * 95 + 60;
    const r = Math.hypot(halfW, halfH);
    const f = frame(it.lat, it.lon);
    const blocked = this.keepOut ? this.keepOut.tester(it.dir, 0.004, 0) : () => false;
    const v = new THREE.Vector3();
    const at = (x, y) => v.copy(f.up).addScaledVector(f.east, x * M2R).addScaledVector(f.north, y * M2R).normalize();
    const ok = (x, y) => {
      const c = at(x, y).clone();
      const [la, lo] = latLonOf(c);
      if (!g.isLand(la, lo) || blocked(c)) return false;
      // the whole ground: on land, clear, and level (no more than 7 in 100 across it)
      const h0 = g.heightAt(la, lo);
      for (const [dx, dy] of [[halfW, halfH], [-halfW, halfH], [halfW, -halfH], [-halfW, -halfH], [halfW, 0], [-halfW, 0], [0, halfH], [0, -halfH]]) {
        const q = at(x + dx, y + dy);
        const [qa, qo] = latLonOf(q);
        if (!g.isLand(qa, qo) || blocked(q)) return false;
        if (Math.abs(g.heightAt(qa, qo) - h0) > 0.07 * Math.hypot(dx, dy)) return false;
      }
      for (const o of this.items) if (o !== it && o.site && !o.fleet && o.site.dir.angleTo(c) < (o.site.r + r + 150) * M2R) return false;
      return true;
    };
    let best = null;
    // a spiral out from the army's place, a little further for each army before it in the province
    const start = it.slot * 1.3 * r;
    for (let d = start; d < 14000 && !best; d += 260) {
      const steps = Math.max(1, Math.round(2 * Math.PI * d / 420));
      for (let k = 0; k < steps; k++) {
        const ang = k / steps * Math.PI * 2 + it.slot;
        const x = Math.cos(ang) * d, y = Math.sin(ang) * d;
        if (ok(x, y)) { best = [x, y]; break; }
      }
    }
    if (!best) best = [start, 0];
    const dir = at(best[0], best[1]).clone();
    const [la, lo] = latLonOf(dir);
    return { dir, lat: la, lon: lo, r, halfW, halfH, tents, regiments, bearing: ((it.a.location * 37 + it.slot * 11) % 90) * Math.PI / 180 - Math.PI / 4 };
  }

  /**
   * A fleet's anchorage and the berth of each of its ships. In port the ships lie at anchor in a
   * compact group off the town, rows of them all swung the same way to the wind; at sea they keep
   * station in columns in line ahead, a column of up to eight ships, the columns abreast. Each ship
   * is placed only where the whole of it, with room around, is afloat (by the finest land mask
   * loaded), and one whose berth would be on land or in shallows too narrow for it takes the next
   * free berth further out, so that the group stays together and no ship ever lies on the shore.
   */
  chooseFleetSite(it) {
    const g = this.globe;
    // the fleet's ships by class, from its units in the save (the largest first, in the middle berths)
    const kinds = [];
    for (const [type, k] of Object.entries(it.a.types || {})) for (let i = 0; i < k; i++) kinds.push(shipKindOf(type, this.year));
    if (!kinds.length) for (let i = 0; i < (it.a.units || 1); i++) kinds.push(warshipOf(this.year));
    kinds.sort((a, b) => SHIP_SIZE[b][0] - SHIP_SIZE[a][0]);
    it.kinds = kinds.slice(0, 48);
    const kind = it.kinds[0];
    // the berths as large as its largest ship
    const [L, B] = SHIP_SIZE[kind];
    const n = it.kinds.length;
    // in port: off the town; a town inland (Peking's port is on the coast, far from it) from the
    // province's own place for its units, then the middle of the province
    const centres = [it.inPort && it.town ? it.town : it.dir];
    for (const ll of [it.p.ru, it.p.rcen]) if (it.inPort && ll) centres.push(dirOf(ll[0], ll[1]));
    // on the sea (a fleet does not anchor on a lake or a reservoir inland), else on any water near (a
    // river port beyond the sea mask's reach)
    for (const seaOnly of [true, false])
      for (const centre of centres) {
        const site = this.fleetSiteFrom(it, centre, kind, L, B, n, seaOnly);
        if (site) return site;
      }
    return null;
  }

  fleetSiteFrom(it, centre, kind, L, B, n, seaOnly = false) {
    const g = this.globe;
    const [cl, cn] = latLonOf(centre);
    const f = frame(cl, cn);
    const v = new THREE.Vector3();
    const at = (x, y) => v.copy(f.up).addScaledVector(f.east, x * M2R).addScaledVector(f.north, y * M2R).normalize();
    const wet = (x, y) => { const [la, lo] = latLonOf(at(x, y)); return seaOnly ? g.isSea(la, lo) : !g.isLand(la, lo); };
    // the berths, in the formation's own frame (x ahead, y to port), nearest the middle first
    const rowGap = it.inPort ? L * 1.9 : L * 2.0, colGap = it.inPort ? L * 1.15 : B * 7;
    const perCol = it.inPort ? Math.max(1, Math.round(Math.sqrt(n * 1.4))) : Math.min(8, n);
    const berths = [];
    for (let c = -12; c <= 12; c++) for (let r = -14; r <= 14; r++) {
      // rows staggered at anchor, so that no ship swings into the one ahead
      const x = r * rowGap + (it.inPort && (c & 1) ? rowGap / 2 : 0), y = c * colGap;
      const cols = Math.max(1, Math.ceil(n / perCol));
      const shape = it.inPort ? Math.hypot(r / (perCol / 2 + 0.5), c / (cols / 2 + 0.5)) : Math.abs(r + 0.25) / (perCol / 2) + Math.abs(c) * 1.01;
      berths.push([x, y, shape]);
    }
    berths.sort((a, b) => a[2] - b[2] || Math.hypot(a[0], a[1]) - Math.hypot(b[0], b[1]));
    const margin = Math.max(18, B * 1.5);
    const afloat = (x, y, ca, sa) => {
      for (const [a, b] of [[0.5, 0], [-0.5, 0], [0.5, 0.5], [0.5, -0.5], [-0.5, 0.5], [-0.5, -0.5], [0, 0.5], [0, -0.5], [0, 0]]) {
        const ex = a * (L + margin * 2), ey = b * (B + margin * 2);
        if (!wet(x + ca * ex - sa * ey, y + sa * ex + ca * ey)) return false;
      }
      return true;
    };
    // the formation laid from a centre on open water, at a heading: the ships that find a berth
    const lay = (x0, y0, hd) => {
      const ca = Math.cos(hd), sa = Math.sin(hd), ships = [];
      let tried = 0;
      for (const [bx, by] of berths) {
        if (ships.length >= n || tried++ > n * 3 + 6) break;
        const x = x0 + ca * bx - sa * by, y = y0 + sa * bx + ca * by;
        if (afloat(x, y, ca, sa)) ships.push([x - x0, y - y0, hd + (it.inPort ? ((ships.length * 7919) % 17 - 8) * 0.012 : 0)]);
      }
      return ships;
    };
    const others = this.items.filter(o => o !== it && o.site && o.fleet && !o.site.none);
    const spread = it.inPort ? Math.sqrt(n) * L * 0.55 : Math.min(8, n) * L;
    let best = null;
    const start = it.inPort ? 150 : it.slot * 2500;
    for (let d = start; d < 30000 && !best; d += d < 4000 ? 150 : 400) {
      const steps = Math.max(1, Math.round(2 * Math.PI * d / 300));
      for (let k = 0; k < steps && !best; k++) {
        const a = k / steps * Math.PI * 2 + it.slot * 0.7;
        const x = Math.cos(a) * d, y = Math.sin(a) * d;
        if (!wet(x, y)) continue;
        // room enough for the whole group, roughly, before its berths are tried one by one
        let room = true;
        for (let q = 0; q < 8 && room; q++) room = wet(x + Math.cos(q * 0.785) * spread, y + Math.sin(q * 0.785) * spread);
        if (!room) continue;
        const here = at(x, y).clone();
        if (others.some(o => o.site.dir.angleTo(here) < (o.site.r + 400) * M2R)) continue;
        // the ships head to the wind at anchor (from the south-west), along the shore at sea
        for (const hd of it.inPort ? [Math.PI / 4, Math.PI * 0.75, -Math.PI / 4, 0] : [a + Math.PI / 2, a, a + Math.PI / 4]) {
          const ships = lay(x, y, hd);
          if (ships.length >= n) { best = [x, y, ships]; break; }
        }
      }
    }
    if (!best) return null;
    const dir = at(best[0], best[1]).clone();
    const [la, lo] = latLonOf(dir);
    let r = L;
    for (const [x, y] of best[2]) r = Math.max(r, Math.hypot(x, y) + L);
    return { dir, lat: la, lon: lo, r, kind, n, ships: best[2], bearing: 0, waterZ: g.waterLevelAt(la, lo) };
  }

  // ------------------------------------------------------------------ building them near

  build(it) {
    const g = this.globe, s = it.site;
    const f = frame(s.lat, s.lon);
    const origin = f.up.clone().multiplyScalar(g.groundAt(s.lat, s.lon));
    const root = new THREE.Group();
    root.position.copy(origin);
    const lists = {};
    const v = new THREE.Vector3(), w = new THREE.Vector3(), m4 = new THREE.Matrix4(), e = new THREE.Vector3(), n = new THREE.Vector3(), u = new THREE.Vector3();
    const ca = Math.cos(s.bearing), sa = Math.sin(s.bearing);
    /** a part at (x, y) metres in the site's own frame, turned rot, on its own ground; false over water */
    const put = (kind, x, y, rot, scale = 1, sea = false) => {
      const ex = ca * x - sa * y, ny = sa * x + ca * y;
      v.copy(f.up).addScaledVector(f.east, ex * M2R).addScaledVector(f.north, ny * M2R).normalize();
      const [la, lo] = latLonOf(v);
      if (!sea && !g.isLand(la, lo)) return false;
      // (on the highest ground under its footprint, a little above it, its canvas reaching down below the
      // lowest: wherever the ground slopes, or as drawn lies a metre higher or a few lower, no tent is
      // buried and none stands on air)
      // (a ship on the water as drawn: in an estuary or a harbour over tidal flats the elevation, and so
      // the water drawn over it, lies a few metres above the sea's level; a ship set at sea level sank in it)
      let r = sea ? g.groundAt(la, lo) : 1;
      if (!sea) {
        const half = (FOOT_M[kind] || 2.5) * M2R;
        r = g.groundAt(la, lo);
        for (const [du, dv] of [[1, 0], [-1, 0], [0, 1], [0, -1], [0.7, 0.7], [-0.7, -0.7], [0.7, -0.7], [-0.7, 0.7]]) {
          w.copy(v).addScaledVector(f.east, du * half).addScaledVector(f.north, dv * half).normalize();
          const [la2, lo2] = latLonOf(w);
          r = Math.max(r, g.groundAt(la2, lo2));
        }
        r += (kind === 'gun' || kind === 'wagon' ? 0.05 : 0.3) * M2R;
      }
      const a = s.bearing + rot, c = Math.cos(a), sn = Math.sin(a);
      u.copy(v);
      e.copy(f.east).multiplyScalar(c).addScaledVector(f.north, sn);
      e.addScaledVector(u, -e.dot(u)).normalize();
      n.crossVectors(u, e);
      m4.makeBasis(e.multiplyScalar(scale * M2R), n.multiplyScalar(scale * M2R), u.clone().multiplyScalar(scale * M2R));
      m4.setPosition(v.clone().multiplyScalar(r).sub(origin));
      (lists[kind] || (lists[kind] = [])).push(m4.clone());
      return true;
    };
    if (!it.fleet) {
      // the regiments' blocks of tents, five abreast, streets between; then the guns and the wagons behind
      const perRow = Math.min(5, s.regiments), rows = Math.ceil(s.regiments / perRow);
      const tentsPer = Math.max(6, Math.round(s.tents / s.regiments));
      const cols = 8, lines = Math.ceil(tentsPer / cols);
      let left = s.tents;
      for (let rg = 0; rg < s.regiments && left > 0; rg++) {
        const bi = rg % perRow, bj = Math.floor(rg / perRow);
        const bx = (bi - (perRow - 1) / 2) * 90, by = (bj - (rows - 1) / 2) * 190;
        for (let k = 0; k < tentsPer && left > 0; k++, left--) {
          const i = k % cols, j = Math.floor(k / cols);
          put('tent', bx + (i - (cols - 1) / 2) * 7.5, by + (j - (lines - 1) / 2) * 8.5, 0);
        }
        if (rg % 2 === 0) put('fire', bx, by - lines * 4.6 - 6, 0);
      }
      const front = rows * 95 + 25, back = -(rows * 95 + 25);
      put('marquee', -12, front, 0); put('marquee', 12, front, 0); put('pole', 0, front + 10, 0);
      // the guns of its artillery regiments (four to a battery), where the save says what the army is made of
      const types = it.a.types || null;
      const artillery = types ? Object.entries(types).filter(([t]) => /artillery|gun|cannon|howitzer/i.test(t)).reduce((a, [, k]) => a + k, 0) : -1;
      const guns = artillery >= 0 ? Math.min(60, artillery * 4) : Math.min(24, Math.round(s.regiments * 0.6));
      for (let k = 0; k < guns; k++) put('gun', (k % 15 - (Math.min(15, guns) - 1) / 2) * 9, back - Math.floor(k / 15) * 12, Math.PI / 2);
      const wagons = Math.min(40, Math.round(s.regiments * 1.2));
      const gunRows = Math.max(1, Math.ceil(guns / 15));
      for (let k = 0; k < wagons; k++) put('wagon', (k % 10 - 4.5) * 8, back - 10 - gunRows * 12 - Math.floor(k / 10) * 9, Math.PI / 2);
      for (const [k, list] of Object.entries(lists)) {
        const mesh = new THREE.InstancedMesh(this.geoms[k], this.mat, list.length);
        list.forEach((mm, i) => mesh.setMatrixAt(i, mm));
        if (k === 'tent' || k === 'marquee') {
          // the tents of a nation's army in its own canvas: off-white, a little of the nation's colour in it
          const c = new THREE.Color(1, 1, 1).lerp(it.colour, 0.08);
          for (let i = 0; i < list.length; i++) mesh.setColorAt(i, c);
        }
        mesh.castShadow = mesh.receiveShadow = true;
        mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(), (s.r + 300) * M2R);
        root.add(mesh);
      }
      // the nation's own flag on the headquarters' pole
      root.add(this.flagMesh(it, f, s, 0, front + 10, 13.2, origin));
    } else {
      // each ship of its own class: ships of the line, frigates, ironclads, monitors, cruisers,
      // battleships, dreadnoughts, transports
      const byKind = {}, ships = [];
      s.ships.forEach(([x, y, hd], i) => {
        const k = (it.kinds && it.kinds[i]) || s.kind;
        if (!put('ship', x, y, hd, 1, true)) return;
        const mm = lists.ship[lists.ship.length - 1];
        (byKind[k] || (byKind[k] = [])).push(mm);
        ships.push([mm, k]);
      });
      for (const [k, list] of Object.entries(byKind)) {
        const mesh = new THREE.InstancedMesh(this.shipGeoms[k] || this.shipGeoms[s.kind], this.shipMat, list.length);
        list.forEach((mm, i) => mesh.setMatrixAt(i, mm));
        mesh.castShadow = mesh.receiveShadow = true;
        mesh.boundingSphere = new THREE.Sphere(new THREE.Vector3(), (s.r + 500) * M2R);
        root.add(mesh);
      }
      // the foam at each waterline (the fleet rides at anchor, or lies to)
      const water = new WhiteWater(this.globe, ships.length);
      water.begin(0);
      const pos = new THREE.Vector3(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), fw = new THREE.Vector3(), up = new THREE.Vector3();
      for (const [mm, k] of ships) {
        const [L, B] = SHIP_SIZE[k] || SHIP_SIZE[s.kind];
        mm.decompose(pos, q, sc);
        fw.set(1, 0, 0).applyQuaternion(q); up.set(0, 0, 1).applyQuaternion(q);
        water.add(pos, fw, up, L, B, 1, it.inPort ? 0 : 0.12, Math.random());
      }
      water.end();
      root.add(water.wakes, water.rings);
      it.water = water;
    }
    this.group.add(root);
    return root;
  }

  /** a flag of the nation's own colours (its flag image, where the analyzer has one), on a pole at (x, y) */
  flagMesh(it, f, s, x, y, z, origin) {
    const tex = new THREE.TextureLoader().load('api/flag/' + it.a.tag + '.png');
    tex.colorSpace = THREE.SRGBColorSpace;
    const mat = new THREE.MeshStandardMaterial({ map: tex, side: THREE.DoubleSide, roughness: 0.8, color: 0xffffff });
    const geo = new THREE.PlaneGeometry(6, 4, 8, 1);
    const p = geo.getAttribute('position');
    for (let i = 0; i < p.count; i++) p.setZ(i, Math.sin((p.getX(i) + 3) * 0.9) * 0.35 * (p.getX(i) + 3) / 6);
    geo.computeVertexNormals();
    const mesh = new THREE.Mesh(geo, mat);
    mesh.userData.own = true;
    const ca = Math.cos(s.bearing), sa = Math.sin(s.bearing);
    const ex = ca * x - sa * y, ny = sa * x + ca * y;
    const v = f.up.clone().addScaledVector(f.east, ex * M2R).addScaledVector(f.north, ny * M2R).normalize();
    const [la, lo] = latLonOf(v);
    const base = v.clone().multiplyScalar(this.globe.groundAt(la, lo) + z * M2R);
    const east = f.east.clone().multiplyScalar(ca).addScaledVector(f.north, sa);
    // the flag flies from the pole, its plane upright: x along the bearing, y up
    const m = new THREE.Matrix4().makeBasis(east.clone().multiplyScalar(M2R), v.clone().multiplyScalar(M2R), east.clone().cross(v).normalize().multiplyScalar(M2R));
    m.setPosition(base.clone().addScaledVector(east, 3 * M2R).sub(origin));
    mesh.matrixAutoUpdate = false;
    mesh.matrix.copy(m);
    mesh.castShadow = true;
    return mesh;
  }

  // ------------------------------------------------------------------ each frame

  counter(i) {
    if (!this.counters[i]) {
      const el = document.createElement('div');
      el.className = 'army-counter';
      el.innerHTML = '<img><span class="sym"></span><span class="n"></span>';
      this.root.appendChild(el);
      this.counters[i] = el;
    }
    return this.counters[i];
  }

  update(controls, dt) {
    this.time += dt || 0;
    if (!this.visible || !this.items.length) { for (const el of this.counters) el.style.display = 'none'; return; }
    const g = this.globe, alt = controls.alt;
    const show = alt < SHOW_ALT;
    this.group.visible = show;
    this.screen = [];
    const target = controls.target.clone().normalize();
    const cam = g.camera, camPos = cam.position, w = window.innerWidth, h = window.innerHeight;
    // near the ground: the camps and fleets themselves (their places are chosen once the ground is known)
    let budget = 2;
    for (const it of this.items) {
      const here = it.site && !it.site.none ? it.site.dir : it.dir;
      const near = show && alt < NEAR_ALT && here.angleTo(target) < REACH + alt * 2;
      // sited and built on the finest ground and shores the services have (and again when finer come)
      const level = near ? (it.fleet ? g.waterLevelAt(it.lat, it.lon) : g.demLevelAt(it.lat, it.lon)) : 0;
      if (near && it.site && it.level < 13 && level > it.level && budget > 0) {
        this.disposeItem(it);
        it.site = null;
      }
      if (near && !it.site && budget > 0 && level >= 12) {
        budget--;
        it.level = level;
        it.site = it.fleet ? this.chooseFleetSite(it) : this.chooseCampSite(it);
        if (!it.site) it.site = { dir: it.dir, lat: it.lat, lon: it.lon, r: 300, none: true };
      }
      if (near && it.site && !it.site.none && !it.built && budget-- > 0) it.built = this.build(it);
      if (!near && it.built && here.angleTo(target) > REACH * 3) this.disposeItem(it);
      if (it.built) it.built.visible = near;
    }
    // the counters, from higher up: faded out as the camps themselves come into sight
    const fade = THREE.MathUtils.smoothstep(alt, NEAR_ALT * 0.5, NEAR_ALT * 1.1);
    const placed = [];
    const v = new THREE.Vector3();
    let used = 0;
    const order = this.items.slice().sort((a, b) => (b.a.men || b.a.units * 1000) - (a.a.men || a.a.units * 1000));
    for (const it of order) {
      const d = it.site ? it.site.dir : it.dir;
      const [la, lo] = it.site ? [it.site.lat, it.site.lon] : [it.lat, it.lon];
      v.copy(d).multiplyScalar(g.groundAt(la, lo) + 40 * M2R);
      if (v.dot(camPos) < v.lengthSq()) continue;          // over the horizon
      const p = v.clone().project(cam);
      if (p.z > 1) continue;
      let x = (p.x + 1) / 2 * w, y = (1 - p.y) / 2 * h;
      if (x < -40 || x > w + 40 || y < 50 || y > h + 20) continue;
      this.screen.push([it.a, x, y]);
      if (fade < 0.02 || !show) continue;
      // stack the counters that would overlap
      const bw = 64, bh = 20;
      for (let k = 0; k < 6; k++) {
        if (!placed.some(q => Math.abs(q[0] - x) < bw && Math.abs(q[1] - y) < bh)) break;
        y += bh + 2;
      }
      placed.push([x, y]);
      const el = this.counter(used++);
      const a = it.a;
      el.firstChild.src = 'api/flag/' + a.tag + '.png';
      el.children[1].textContent = a.navy ? '⚓' : '⚔';
      el.children[2].textContent = a.navy ? a.units + (a.units === 1 ? ' ship' : ' ships') : (a.men >= 10000 ? Math.round(a.men / 1000) + 'k' : (Math.round(a.men / 100) / 10) + 'k');
      el.classList.toggle('troubled', it.troubled);
      el.style.left = x + 'px';
      el.style.top = y + 'px';
      el.style.opacity = fade.toFixed(2);
      el.style.display = '';
      this.screen[this.screen.length - 1] = [it.a, x, y];
    }
    for (let i = used; i < this.counters.length; i++) this.counters[i].style.display = 'none';
  }

  /** the army or fleet under a screen point */
  pick(x, y) {
    if (!this.visible || !this.group.visible) return null;
    let best = null, bestD = 22;
    for (const [a, sx, sy] of this.screen) {
      const d = Math.hypot(sx - x, sy - y);
      if (d < bestD) { bestD = d; best = a; }
    }
    return best;
  }
}
