// Sounds of the place: a soft bed of real recordings that follows the view, and changes with the hour
// of the day at the place. Far out, near silence (a faint deep hum); high up, the wind; close to the
// ground the place itself: the birds of its part of the world by day (the dawn chorus loudest), the
// insects and frogs by night, running water by rivers, waves and gulls by the sea. In the towns the
// murmur of the streets, horses on the setts and a smith at work, by day; near a church its bells for the
// Angelus (morning, noon and evening) and, at the hours of service, chant (Latin, or Orthodox), near a mosque the call to prayer at the
// hours of prayer; in the country the herds of its raw goods: cattle lowing, sheep, elephants. The
// recordings are listed with their makers and licences in /sound/CREDITS.txt.
import * as THREE from 'three';
import { provinceAt, offsetLL, latLonOf } from './earth/geo.js';

const FILES = {
  wind: 'wind.ogg', waves: 'waves.ogg', river: 'river.ogg', gulls: 'gulls.ogg', night: 'night.ogg',
  europe: 'birds-europe.ogg', namerica: 'birds-north-america.ogg', amazon: 'birds-amazon.ogg', seasia: 'birds-southeast-asia.ogg',
  southasia: 'birds-south-asia.ogg', eastasia: 'birds-east-asia.ogg', africa: 'birds-africa.ogg', australia: 'birds-australia.ogg',
  city: 'city.ogg', hooves: 'hooves.ogg', smithy: 'smithy.ogg', sheepField: 'sheep-field.ogg',
  chantLatin: 'chant-latin.ogg', chantOrthodox: 'chant-orthodox.ogg',
  bells: 'bells.ogg', adhan: 'adhan.ogg',
  cows: ['cow-1.ogg', 'cow-2.ogg', 'cow-3.ogg'], sheep: ['sheep-1.ogg'], elephant: ['elephant-1.ogg'],
};
/** how loud each recording sits in the mix, once levelled */
const LEVEL = { space: 0.5, wind: 0.75, waves: 0.8, river: 0.7, gulls: 0.5, night: 0.6,
  europe: 0.7, namerica: 0.55, amazon: 0.7, seasia: 0.65, southasia: 0.7, eastasia: 0.6, africa: 0.7, australia: 0.7,
  city: 0.55, hooves: 0.45, smithy: 0.35, sheepField: 0.5, chantLatin: 0.32, chantOrthodox: 0.32,
  bells: 0.22, adhan: 0.45, cows: 0.6, sheep: 0.5, elephant: 0.55 };
/** heard now and then, as calls cut from a recording, rather than as a bed */
const CALLS = new Set(['gulls', 'smithy']);
/** heard now and then, each time one whole recording of a few */
const CLIPS = new Set(['cows', 'sheep', 'elephant']);
/** played through once when the hour comes (bells, the call to prayer) */
const PIECES = new Set(['bells', 'adhan']);
const BIRDS = ['europe', 'namerica', 'amazon', 'seasia', 'southasia', 'eastasia', 'africa', 'australia'];
const LATIN = new Set(['catholic', 'protestant', 'reformed', 'anglican', 'mormon']);
const ORTHODOX = new Set(['orthodox', 'coptic', 'miaphysite', 'nestorian']);
const MUSLIM = new Set(['sunni', 'shiite', 'ibadi', 'druze']);
const smooth = THREE.MathUtils.smoothstep;
/** a bump: 0 outside a to d, 1 from b to c, eased between */
const bump = (x, a, b, c, d) => smooth(x, a, b) * (1 - smooth(x, c, d));

/** the chorus of a part of the world (null where hardly a bird sings: the poles) */
export function birdRegion(lat, lon, terrain) {
  if (Math.abs(lat) > 66) return null;
  const jungle = terrain === 'jungle';
  if (lon < -30) return lat > 24 ? 'namerica' : lat > -32 ? 'amazon' : 'namerica';
  if (lat < -10 && lon > 110) return 'australia';
  if (lon > -20 && lon < 52 && lat < 16) return jungle ? 'seasia' : 'africa';
  if (lat > 36 && lon < 60) return 'europe';
  if (lat > 50) return 'europe';
  if (lon >= 60 && lon < 92 && lat < 36) return 'southasia';
  if (lon >= 92 && lat >= 22) return 'eastasia';
  if (lon >= 92) return 'seasia';
  return 'europe';
}

/** the hours of prayer, by the local sun: dawn, midday, afternoon, sunset, night */
const PRAYERS = [5.0, 12.3, 15.6, 18.4, 19.9];

export class Ambience {
  constructor(globe, controls, state) {
    this.globe = globe;
    this.controls = controls;
    this.state = state;
    this.ctx = null;
    this.on = false;
    this.volume = 0.6;
    this.channels = {};
    this.wait = 0;
    this.listen = { sea: 0, inland: 0, at: null };
    document.addEventListener('visibilitychange', () => {
      if (!this.ctx) return;
      if (document.hidden) this.ctx.suspend(); else if (this.on) this.ctx.resume();
    });
  }

  /** sound on or off (the first switch-on, a click, is what lets the browser play) */
  setOn(on) {
    this.on = on;
    if (on && !this.ctx) {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      this.ctx = new AC();
      this.master = this.ctx.createGain();
      this.master.gain.value = this.masterGain();
      // a gentle limiter, so that the beds together never clip
      const limit = this.ctx.createDynamicsCompressor();
      limit.threshold.value = -10; limit.knee.value = 8; limit.ratio.value = 6; limit.attack.value = 0.01; limit.release.value = 0.4;
      this.master.connect(limit);
      limit.connect(this.ctx.destination);
    }
    if (!this.ctx) return;
    if (on) this.ctx.resume(); else this.ctx.suspend();
  }

  setVolume(v) {
    this.volume = THREE.MathUtils.clamp(v, 0, 1);
    if (this.master) this.master.gain.setTargetAtTime(this.masterGain(), this.ctx.currentTime, 0.2);
  }

  masterGain() { return this.volume * this.volume; }

  /** a channel: its recording(s), fetched on first need; a bed is started looping from a random point */
  channel(name) {
    let c = this.channels[name];
    if (c) return c;
    c = this.channels[name] = { gain: this.ctx.createGain(), source: null, loading: null, target: 0, buffers: [] };
    c.gain.gain.value = 0;
    c.gain.connect(this.master);
    if (name === 'space') { this.startSpace(c); return c; }
    const files = Array.isArray(FILES[name]) ? FILES[name] : [FILES[name]];
    c.loading = Promise.all(files.map(f => fetch('/sound/' + f).then(r => {
      if (!r.ok) throw new Error(name + ' ' + r.status);
      return r.arrayBuffer();
    }).then(b => this.ctx.decodeAudioData(b)))).then(bufs => {
      c.buffers = bufs;
      c.buffer = bufs[0];
      if (CALLS.has(name) || CLIPS.has(name)) { c.next = this.ctx.currentTime + 1 + Math.random() * 4; return; }
      if (PIECES.has(name)) { if (c.pending) { c.pending = false; this.piece(c, c.maxS || 0); } return; }
      const s = this.ctx.createBufferSource();
      s.buffer = c.buffer;
      s.loop = true;
      s.connect(c.gain);
      s.start(0, Math.random() * c.buffer.duration);
      c.source = s;
    }).catch(e => console.warn('sound', e));
    return c;
  }

  /** far out in space: near silence, a faint deep hum of filtered noise that slowly swells and ebbs */
  startSpace(c) {
    const ctx = this.ctx, n = ctx.sampleRate * 8, buf = ctx.createBuffer(1, n, ctx.sampleRate), d = buf.getChannelData(0);
    let last = 0;
    for (let i = 0; i < n; i++) { last = (last + 0.02 * (Math.random() * 2 - 1)) / 1.02; d[i] = last * 3.5; }
    // (the end faded into the opening samples, and the loop run from just after them, so that it does not click)
    for (let i = 0; i < 2000; i++) { const t = i / 2000; d[n - 2000 + i] = d[n - 2000 + i] * (1 - t) + d[i] * t; }
    const s = ctx.createBufferSource();
    s.buffer = buf; s.loop = true;
    s.loopStart = 2000 / ctx.sampleRate; s.loopEnd = n / ctx.sampleRate;
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 85; lp.Q.value = 0.4;
    const swell = ctx.createGain(); swell.gain.value = 0.7;
    const lfo = ctx.createOscillator(); lfo.frequency.value = 0.035;
    const depth = ctx.createGain(); depth.gain.value = 0.3;
    lfo.connect(depth); depth.connect(swell.gain);
    s.connect(lp); lp.connect(swell); swell.connect(c.gain);
    s.start(0, s.loopStart); lfo.start();
    c.source = s;
  }

  /** one whole recording, of the channel's few, now and then, to the left or right */
  clip(c, gapS) {
    const now = this.ctx.currentTime;
    if (!c.buffers.length || c.target < 0.01 || now < c.next) return;
    const buf = c.buffers[Math.floor(Math.random() * c.buffers.length)];
    const s = this.ctx.createBufferSource();
    s.buffer = buf;
    s.playbackRate.value = 0.92 + Math.random() * 0.16;
    const pan = this.ctx.createStereoPanner ? this.ctx.createStereoPanner() : null;
    if (pan) { pan.pan.value = Math.random() * 1.4 - 0.7; s.connect(pan); pan.connect(c.gain); } else s.connect(c.gain);
    s.start(now);
    c.next = now + buf.duration + gapS * (0.5 + Math.random()) / Math.max(0.3, Math.sqrt(c.target));
  }

  /** a piece played through once (the bells, the call to prayer), unless one is playing */
  piece(c, maxS = 0) {
    const now = this.ctx.currentTime;
    c.maxS = maxS;
    if (!c.buffer) { c.pending = true; return; }
    if ((c.until || 0) > now) return;
    const s = this.ctx.createBufferSource();
    s.buffer = c.buffer;
    // (a long recording heard only for its opening, faded out)
    if (maxS > 0 && c.buffer.duration > maxS) {
      const env = this.ctx.createGain();
      env.gain.setValueAtTime(1, now);
      env.gain.setValueAtTime(1, now + maxS - 4);
      env.gain.linearRampToValueAtTime(0, now + maxS);
      s.connect(env); env.connect(c.gain);
      s.start(now);
      s.stop(now + maxS + 0.1);
      c.until = now + maxS;
      return;
    }
    s.connect(c.gain);
    s.start(now);
    c.until = now + c.buffer.duration;
  }

  /** a call now and then: a few seconds of the recording, somewhere to the left or right, a little higher or lower */
  call(c) {
    const now = this.ctx.currentTime;
    if (!c.buffer || c.target < 0.01 || now < c.next) return;
    const s = this.ctx.createBufferSource();
    s.buffer = c.buffer;
    s.playbackRate.value = 0.94 + Math.random() * 0.12;
    const pan = this.ctx.createStereoPanner ? this.ctx.createStereoPanner() : null;
    const len = Math.min(c.buffer.duration, 3 + Math.random() * 4);
    const at = Math.random() * Math.max(0, c.buffer.duration - len);
    const env = this.ctx.createGain();
    env.gain.setValueAtTime(0, now);
    env.gain.linearRampToValueAtTime(1, now + 0.15);
    env.gain.setValueAtTime(1, now + len - 0.4);
    env.gain.linearRampToValueAtTime(0, now + len);
    s.connect(env);
    if (pan) { pan.pan.value = Math.random() * 1.6 - 0.8; env.connect(pan); pan.connect(c.gain); } else env.connect(c.gain);
    s.start(now, at, len);
    c.next = now + len + 3 + Math.random() * 9 / Math.max(0.3, c.target);
  }

  /** the water around a place: the share of sea (the game's seas) and of inland water (rivers, lakes) */
  waterAround(lat, lon, radiusM) {
    const g = this.globe;
    let sea = 0, inland = 0, n = 0;
    const probe = (la, lo) => {
      n++;
      if (g.isLand(la, lo)) return;
      const id = provinceAt(la, lo, false);
      const p = this.state.prov.get(id);
      if (!p || p.sea) sea++; else inland++;
    };
    probe(lat, lon);
    for (const r of [radiusM * 0.45, radiusM]) {
      for (let k = 0; k < 12; k++) {
        const a = k / 12 * Math.PI * 2 + (r > radiusM * 0.5 ? 0.26 : 0);
        const [la, lo] = offsetLL(lat, lon, Math.cos(a) * r, Math.sin(a) * r);
        probe(la, lo);
      }
    }
    return { sea: sea / n, inland: inland / n };
  }

  /** the local hour of the day at a place, by the scene's sun (0 to 24) */
  hourAt(lon) {
    const sun = this.globe.sunDir, sunLon = Math.atan2(sun.x, sun.z) * 180 / Math.PI;
    return (((12 + (lon - sunLon) / 15) % 24) + 24) % 24;
  }

  update(dt) {
    if (!this.on || !this.ctx || this.ctx.state !== 'running') return;
    this.wait -= dt;
    if (this.wait > 0) return;
    this.wait = 0.3;
    const C = this.controls, g = this.globe;
    const altKm = C.alt * 6371;
    const lat = C.lat, lon = C.lon;
    const target = {};
    for (const k of Object.keys(FILES)) target[k] = 0;
    target.space = 0;
    // far out: near silence; high up: the wind
    target.space = smooth(altKm, 1500, 9000);
    let wind = smooth(altKm, 1.2, 10) * (1 - smooth(altKm, 500, 2500));
    const triggers = [];
    // close to the ground: the place
    const near = 1 - smooth(altKm, 1.5, 25);
    if (near > 0.01) {
      const id = provinceAt(lat, lon, true);
      const p = this.state.prov.get(id);
      const terrain = p && p.terrain || '';
      const height = g.heightAt(lat, lon);
      const w = this.waterAround(lat, lon, THREE.MathUtils.clamp(altKm * 500, 700, 6000));
      // the day at the place: birds by day (the dawn chorus loudest), insects and frogs by night
      const up = C.target.clone().normalize();
      const sun = up.dot(g.sunDir);
      const nightOn = g.uniforms.uNightOn.value > 0.5;
      const day = nightOn ? smooth(sun, -0.12, 0.05) : 1;
      const hour = this.hourAt(lon);
      const dawn = nightOn ? bump(hour, 4.2, 5.5, 7.5, 9) : 0;
      const land = 1 - w.sea;
      const dry = /desert/.test(terrain) ? 0.15 : /arctic|tundra/.test(terrain) ? 0.1 : /mountain/.test(terrain) ? 0.6 : 1;
      // the town, close by: its streets by day, quieter at night
      const close = 1 - smooth(altKm, 0.25, 4);
      const L = this.state.layers || {};
      const heard = close > 0.01 && L.cities ? L.cities.soundsAt(up) : { inTown: 0, temples: [] };
      const town = close * heard.inTown;
      const busy = nightOn ? 0.2 + 0.8 * bump(hour, 5.5, 7.5, 20, 22.5) : 1;
      target.city = town * busy;
      target.hooves = town * busy * 0.8;
      target.smithy = town * (nightOn ? bump(hour, 6.5, 8, 18, 19.5) : 1) * 0.7;
      const region = birdRegion(lat, lon, terrain);
      if (region) target[region] = near * day * land * dry * (1 - 0.65 * town) * (1 + 0.7 * dawn);
      target.night = near * (1 - day) * land * (dry < 0.5 ? 0.3 : 1) * (1 - 0.5 * town);
      target.waves = near * smooth(w.sea, 0.12, 0.6);
      target.gulls = near * day * smooth(w.sea, 0.08, 0.35) * (1 - 0.6 * smooth(w.sea, 0.9, 1.0));
      // (a river of a few hundred metres fills a tenth of the circle probed: the Rhine at Koblenz, the Thames in London)
      target.river = near * smooth(w.inland, 0.01, 0.1) * (1 - smooth(w.sea, 0.3, 0.7));
      // the places of worship near: chant at the hours of service, bells for the Angelus, the call to prayer
      const church = heard.temples.find(t => LATIN.has(t.rel) || ORTHODOX.has(t.rel));
      const mosque = heard.temples.find(t => MUSLIM.has(t.rel));
      if (church) {
        const prox = close * (1 - smooth(church.d, 120, 1000));
        const service = nightOn ? 0.35 + 0.65 * Math.max(bump(hour, 6, 7, 9, 10), bump(hour, 16.5, 17.5, 19.5, 20.5)) : 1;
        // (the Latin chant of the Catholic Mass; the Orthodox liturgy's own; the Protestant churches, whose
        // services are hymns rather than chant, give it more faintly)
        const sung = church.rel === 'catholic' || ORTHODOX.has(church.rel) ? 1 : church.rel === 'anglican' ? 0.7 : 0.45;
        target[ORTHODOX.has(church.rel) ? 'chantOrthodox' : 'chantLatin'] = prox * service * sung;
        // the bells: the Angelus only, at morning, noon and evening (and never more than once in five
        // minutes, however the sun is turned), from the nearest church, briefly
        target.bells = close * (1 - smooth(church.d, 80, 600));
        const h = Math.floor(hour);
        const angelus = (h === 6 || h === 12 || h === 18) && this.lastHour !== undefined && h !== this.lastHour;
        const rested = !this.rungAt || performance.now() - this.rungAt > 300000;
        if (target.bells > 0.1 && angelus && rested) triggers.push('bells');
      }
      if (mosque) {
        const prox = close * (1 - smooth(mosque.d, 150, 1300));
        target.adhan = prox;
        // the call at the hours of prayer, and when a mosque is first come near (not more than every six minutes)
        const at = PRAYERS.findIndex(t => Math.abs(hour - t) < 0.25);
        const key = at >= 0 ? at + ':' + Math.floor(hour) : null;
        const due = key && key !== this.prayedKey;
        const fresh = !this.calledAt || performance.now() - this.calledAt > 360000;
        if (prox > 0.05 && (due || fresh)) {
          triggers.push('adhan');
          if (key) this.prayedKey = key;
          this.calledAt = performance.now();
        }
      }
      this.lastHour = Math.floor(hour);
      // the herds of the country near: cattle, sheep, elephants
      if (L.rgo && close > 0.01) {
        let cows = 0, sheep = 0, elephants = 0;
        for (const c of L.rgo.clusters) {
          const d = c.dir.angleTo(up) * 6371000;
          if (d > c.r + 900) continue;
          const f = 1 - smooth(d, c.r * 0.5, c.r + 900);
          const m = c.models || [];
          if (m.includes('cow')) cows = Math.max(cows, f);
          if (m.includes('sheep')) sheep = Math.max(sheep, f);
          if (m.includes('elephant')) elephants = Math.max(elephants, f);
        }
        target.cows = close * cows * day;
        target.sheep = close * sheep * day;
        target.sheepField = close * sheep * day;
        target.elephant = close * elephants * day;
      }
      // a breeze over the ground, stronger on heights, over ice and sand
      wind = Math.max(wind, near * (0.1 + (height > 1500 ? 0.45 : 0) + (Math.abs(lat) > 62 || /arctic|tundra/.test(terrain) ? 0.4 : 0)
        + (/desert/.test(terrain) ? 0.3 : 0)) * (1 - 0.5 * town));
    }
    target.wind = Math.min(1, wind);
    const now = this.ctx.currentTime;
    for (const [k, v] of Object.entries(target)) {
      const want = v * LEVEL[k];
      if (want < 0.005 && !this.channels[k]) continue;
      const c = this.channel(k);
      if (Math.abs(c.target - want) > 0.002) {
        c.target = want;
        c.gain.gain.setTargetAtTime(want, now, PIECES.has(k) ? 0.4 : 0.9);
      }
      if (CALLS.has(k)) this.call(c);
      if (CLIPS.has(k)) this.clip(c, k === 'elephant' ? 30 : k === 'sheep' ? 9 : 7);
    }
    for (const k of triggers) {
      const c = this.channel(k);
      if (c.target > 0.005) { this.piece(c, k === 'bells' ? 18 : 0); if (k === 'bells') this.rungAt = performance.now(); }
    }
  }
}

export { BIRDS };
