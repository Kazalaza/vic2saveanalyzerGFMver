// The terrain's material: three.js's physically based material, patched to draw a streamed tile of
// the real Earth: satellite imagery with fine detail close up, relief from an object-space normal map
// made from the elevation tiles, water (depth colour, moving waves, glint, foam at the coast) from the
// OpenStreetMap land mask, the game's provinces and nations warped onto the land, railways as track
// laid on the ground, day and night, and the haze of the air over distance.
import * as THREE from 'three';

export const RAIL_BINS = 4, RAIL_MAX = 192, TOWN_SLOTS = 24, LANDFIX_SLOTS = 40, LEVEL_SLOTS = 24;

const COMMON = /* glsl */`
uniform sampler2D tImg, tNrm, tWater;
uniform vec4 uImgRect, uNrmRect, uWaterRect;
uniform float uTileZ, uTileSizeM, uWaterZ;
uniform vec2 uWaveOrigin, uFieldOrigin;
uniform highp sampler2D tWarp, tProv, tFill, tData, tInfo, tCtrl, tRgo;
uniform float uCropsOn;
uniform int uDataW;
uniform vec2 uProvSize;
uniform float uOverlay, uProvBorders, uNationBorders, uHatch, uNightOn, uEven, uTime, uSurfaceArt;
uniform int uHover, uSelected, uSelectedOwner;
uniform vec3 uSunDir, uCamPos;
uniform highp sampler2D tRail;
uniform float uRailCount, uRailOn, uRailWidth;
uniform highp sampler2D tRoad;
uniform float uRoadCount, uRoadOn;
uniform sampler2D tUrban;
uniform float uUrban;
uniform vec4 uTowns[${TOWN_SLOTS}];
uniform vec4 uLandFix[${LANDFIX_SLOTS}];
uniform vec4 uLandFixB[${LANDFIX_SLOTS}];
uniform int uLandFixN;
uniform vec4 uLevels[${LEVEL_SLOTS}];
uniform int uLevelN;
uniform int uTownN;
uniform highp sampler2D tTownRoads;
varying vec3 vEarth;
varying vec2 vTileUv;

float hash3(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash2(i), hash2(i + vec2(1, 0)), f.x), mix(hash2(i + vec2(0, 1)), hash2(i + vec2(1, 1)), f.x), f.y);
}
// how much of a pattern of this period (metres) may show at pxM metres a pixel: none once a period
// spans fewer than about two pixels, so that nothing shimmers as the view moves
float aaw(float period, float pxM) { return 1.0 - smoothstep(0.3, 0.8, pxM / period); }
// value noise of a period, fading to its mean (0.5) where it would be finer than the pixels
float fnoise(vec2 tuv, float period, vec2 off, float pxM) { return mix(0.5, vnoise(tuv / period + off), aaw(period, pxM)); }

// ---- the game's provinces through the warp
vec2 warpAt(float lat, float lon) {
  vec2 rc = vec2((lon + 180.0) / 360.0 * 1440.0 - 0.5, (90.0 - lat) / 180.0 * 720.0 - 0.5);
  rc.y = clamp(rc.y, 0.0, 718.999);
  ivec2 i0 = ivec2(floor(rc));
  vec2 f = rc - vec2(i0);
  int ca = (i0.x % 1440 + 1440) % 1440, cb = (ca + 1) % 1440;
  vec2 a = texelFetch(tWarp, ivec2(ca, i0.y), 0).rg, b = texelFetch(tWarp, ivec2(cb, i0.y), 0).rg;
  vec2 c = texelFetch(tWarp, ivec2(ca, i0.y + 1), 0).rg, d = texelFetch(tWarp, ivec2(cb, i0.y + 1), 0).rg;
  float W = uProvSize.x;
  b.x -= floor((b.x - a.x) / W + 0.5) * W; c.x -= floor((c.x - a.x) / W + 0.5) * W; d.x -= floor((d.x - a.x) / W + 0.5) * W;
  return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}
ivec2 wrapT(ivec2 t) { t.x = (t.x % int(uProvSize.x) + int(uProvSize.x)) % int(uProvSize.x); t.y = clamp(t.y, 0, int(uProvSize.y) - 1); return t; }
int idOf(highp sampler2D tex, ivec2 t) { vec4 c = texelFetch(tex, wrapT(t), 0); return int(c.r * 255.0 + 0.5) + 256 * int(c.g * 255.0 + 0.5); }
vec4 dataOf(highp sampler2D tex, int id) { return texelFetch(tex, ivec2(id % uDataW, id / uDataW), 0); }
int ownerOf(int id) { vec4 c = dataOf(tInfo, id); return int(c.r * 255.0 + 0.5) + 256 * int(c.g * 255.0 + 0.5); }
int ctrlOf(int id) { vec4 c = dataOf(tInfo, id); return int(c.b * 255.0 + 0.5) + 256 * int(c.a * 255.0 + 0.5); }
float contourPx(float s0, float s1, float s2, float s3, vec2 f, float level, float px) {
  float v = mix(mix(s0, s1, f.x), mix(s2, s3, f.x), f.y);
  vec2 g = vec2((s1 - s0) * (1.0 - f.y) + (s3 - s2) * f.y, (s2 - s0) * (1.0 - f.x) + (s3 - s1) * f.x);
  return abs(v - level) / max(length(g), 1e-4) / max(px, 1e-4);
}

// ---- waves: trains of deep-water waves, from the long swell to ripples, each coming and going across
// the sea; every wave number is whole over 1 km (and the noise that modulates them periodic over it),
// so they run on unbroken across tiles
float hashP(vec2 c) { return fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453); }
float pnoise(vec2 p, float P) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  vec2 i0 = mod(i, P), i1 = mod(i + 1.0, P);
  return mix(mix(hashP(i0), hashP(vec2(i1.x, i0.y)), f.x), mix(hashP(vec2(i0.x, i1.y)), hashP(i1), f.x), f.y);
}
vec3 waveNormal(vec2 p, float footprint) {
  const float TAU = 6.2831853;
  // around a wind from the south-west, with some cross sea
  const vec2 KW[16] = vec2[16](vec2(2.0, 3.0), vec2(4.0, 3.0), vec2(-2.0, 5.0), vec2(8.0, 5.0), vec2(5.0, 12.0), vec2(14.0, 9.0),
    vec2(-6.0, 17.0), vec2(9.0, 22.0), vec2(25.0, 16.0), vec2(17.0, 38.0), vec2(45.0, 26.0), vec2(-20.0, 61.0),
    vec2(28.0, 70.0), vec2(80.0, 47.0), vec2(52.0, 125.0), vec2(140.0, 90.0));
  vec2 g = vec2(0.0);
  for (int i = 0; i < 16; i++) {
    vec2 k = KW[i] * TAU / 1000.0;
    float kl = length(k), wl = TAU / kl;
    // a train finer than two samples a wavelength would alias into a moire of streaks: it fades out first
    float fade = 1.0 - smoothstep(wl * 0.12, wl * 0.45, footprint);
    if (fade <= 0.0) continue;
    // each train's strength wanders over some eight wavelengths
    float P = max(1.0, floor(1000.0 / (wl * 8.0)));
    float env = 0.35 + 1.3 * pnoise(p / (1000.0 / P) + float(i) * 3.17, P);
    float ph = dot(k, p) - uTime * sqrt(9.81 * kl) + float(i) * 1.7;
    // sharper crests than a sine: the slope of a Gerstner-like profile
    float c = cos(ph);
    c = c * (1.0 + 0.35 * c);
    float slope = 0.05 * pow(wl / 100.0, 0.15);
    g += (k / kl) * c * slope * env * fade;
  }
  // a chop of noise over the trains of waves, drifting with the wind, so that no pattern repeats
  for (int o = 0; o < 3; o++) {
    float P = float(36 << (o * 1)) * 2.0;          // 72, 144, 288 cells over the kilometre: 14, 7, 3.5 m
    float cell = 1000.0 / P;
    float fadeN = 1.0 - smoothstep(cell * 0.25, cell * 0.9, footprint);
    if (fadeN <= 0.0) continue;
    vec2 q = p / cell + vec2(uTime * (0.35 + 0.2 * float(o)), uTime * 0.21) + float(o) * 11.3;
    float e = 0.05;
    float n0 = pnoise(q, P);
    vec2 dn = vec2(pnoise(q + vec2(e, 0.0), P) - n0, pnoise(q + vec2(0.0, e), P) - n0) / e;
    g += dn * 0.022 * fadeN / (1.0 + float(o) * 0.6);
  }
  return normalize(vec3(-g, 1.0));
}

// ---- railways: segments in tile coordinates, binned in a 4 x 4 grid
// layout: row 0 = bin headers (start, count) and, at x = 16, the first row of the index list;
// rows 1.. = segments (x0, y0, x1, y1); then the index list
float railDist = 1e9;
float railMask(vec2 uv, float mPerUv, float pxM, out float sleeper, out float steel) {
  sleeper = 0.0; steel = 0.0;
  railDist = 1e9;
  if (uRailCount < 0.5) return 0.0;
  ivec2 bin = clamp(ivec2(floor(uv * float(${RAIL_BINS}))), ivec2(0), ivec2(${RAIL_BINS - 1}));
  vec4 hdr = texelFetch(tRail, ivec2(bin.x + bin.y * ${RAIL_BINS}, 0), 0);
  int idxRow = int(texelFetch(tRail, ivec2(16, 0), 0).x);
  int start = int(hdr.x), count = int(hdr.y);
  float best = 1e9; vec2 dir = vec2(1.0, 0.0); float along = 0.0;
  for (int i = 0; i < 64; i++) {
    if (i >= count) break;
    int k = start + i;
    int idx = int(texelFetch(tRail, ivec2(k % 256, idxRow + k / 256), 0).x);
    vec4 s = texelFetch(tRail, ivec2(idx % 256, 1 + idx / 256), 0);
    vec2 a = s.xy, b = s.zw, ab = b - a;
    float l2 = dot(ab, ab);
    float t = l2 > 0.0 ? clamp(dot(uv - a, ab) / l2, 0.0, 1.0) : 0.0;
    float d = length(uv - (a + ab * t)) * mPerUv;
    if (d < best) { best = d; dir = l2 > 0.0 ? ab / sqrt(l2) : dir; along = dot(uv - a, dir) * mPerUv; }
  }
  railDist = best;
  // the bed 4.5 m wide, rails at standard gauge, sleepers every 0.65 m; never thinner than a line of a pixel and a half
  float halfW = max(uRailWidth * 0.5, pxM * 0.95);
  float bed = 1.0 - smoothstep(halfW - pxM * 0.5, halfW + pxM * 0.5, best);
  if (pxM < 0.5) {
    sleeper = step(fract(along / 0.65), 0.38) * (1.0 - smoothstep(1.3, 1.45, best));
    float r = abs(best - 0.72);
    steel = 1.0 - smoothstep(0.03, 0.03 + pxM, r);
  }
  return bed;
}
// ---- roads: the same layout as the railways'; a road between two province towns is marked by 4 added
// to its first coordinate
float roadDist(vec2 uv, float mPerUv, out float cls) {
  cls = 0.0;
  ivec2 bin = clamp(ivec2(floor(uv * float(${RAIL_BINS}))), ivec2(0), ivec2(${RAIL_BINS - 1}));
  vec4 hdr = texelFetch(tRoad, ivec2(bin.x + bin.y * ${RAIL_BINS}, 0), 0);
  int idxRow = int(texelFetch(tRoad, ivec2(16, 0), 0).x);
  int start = int(hdr.x), count = int(hdr.y);
  float best = 1e9;
  for (int i = 0; i < 64; i++) {
    if (i >= count) break;
    int k = start + i;
    int idx = int(texelFetch(tRoad, ivec2(k % 256, idxRow + k / 256), 0).x);
    vec4 s = texelFetch(tRoad, ivec2(idx % 256, 1 + idx / 256), 0);
    float c = s.x > 2.0 ? 1.0 : 0.0;
    vec2 a = vec2(s.x - 4.0 * c, s.y), b = s.zw, ab = b - a;
    float l2 = dot(ab, ab);
    float t = l2 > 0.0 ? clamp(dot(uv - a, ab) / l2, 0.0, 1.0) : 0.0;
    float d = length(uv - (a + ab * t)) * mPerUv;
    if (d < best) { best = d; cls = c; }
  }
  return best;
}
/** a band of the given width along the line found by the last railMask */
float railMaskWidth(vec2 uv, float mPerUv, float pxM, float width) {
  float halfW = max(width * 0.5, pxM * 0.9);
  return 1.0 - smoothstep(halfW - pxM * 0.5, halfW + pxM * 0.5, railDist);
}
`;

const VERT_HEAD = /* glsl */`
varying vec3 vEarth;
varying vec2 vTileUv;
`;

const MAP_FRAGMENT = /* glsl */`
  vec3 nE = normalize(vEarth);
  float latD = degrees(asin(clamp(nE.y, -1.0, 1.0)));
  float lonD = degrees(atan(nE.x, nE.z));
  vec2 uvI = uImgRect.xy + vTileUv * uImgRect.zw;
  vec2 uvN = uNrmRect.xy + vTileUv * uNrmRect.zw;
  vec2 uvW = uWaterRect.xy + vTileUv * uWaterRect.zw;
  vec4 nrm = texture2D(tNrm, uvN);
  float hM = (nrm.a * 255.0 - 128.0) * 2.0;
  // metres per screen pixel on the ground
  float mPerUv = uTileSizeM;
  vec2 tuv = vTileUv * mPerUv;
  float pxM = max(length(dFdx(tuv)), length(dFdy(tuv)));
  // the footprint along the line of sight (larger at a grazing view): what the waves must not be finer than
  float pxMax = pxM;
  // ---- land or water
  vec4 waterTex = texture2D(tWater, uvW);
  float landA = waterTex.a;
  float inlandW = smoothstep(0.55, 0.9, waterTex.r);      // rivers and lakes, rather than the sea
  // past the coarse mask's own resolution, the relief helps place the coast
  if (uWaterZ < 9.5 && uTileZ > 9.5 && landA > 0.04 && landA < 0.96) {
    float byHeight = smoothstep(-1.0, 2.0, hM);
    landA = mix(landA, byHeight, 0.6);
  }
  // the ground the landmarks stand on is land, whatever the masks (which at their 10 to 30 metres blur
  // a fortress's island or an embankment into the water about it)
  for (int i = 0; i < ${LANDFIX_SLOTS}; i++) {
    if (i >= uLandFixN) break;
    vec4 fa = uLandFix[i];
    vec3 ab = uLandFixB[i].xyz - fa.xyz;
    float tF = clamp(dot(nE - fa.xyz, ab) / max(dot(ab, ab), 1e-20), 0.0, 1.0);
    float dF = length(nE - fa.xyz - ab * tF);
    if (dF < fa.w) landA = max(landA, 1.0 - smoothstep(fa.w * 0.75, fa.w, dF));
  }
  float coastNoise = (fnoise(tuv, 35.0, vec2(0.0), pxM) - 0.5) * 0.18 * smoothstep(0.0, 0.2, 1.0 - landA);
  float land = smoothstep(0.45, 0.55, landA + coastNoise);
  vec3 img = texture2D(tImg, uvI).rgb;
  // Sentinel-2 cloudless is a little dark and cool: lift it towards the eye's colours
  img = pow(img, vec3(0.92)) * vec3(1.12, 1.1, 1.04);
  float detailFade = 1.0 - smoothstep(4.0, 60.0, pxM);
  float d1 = fnoise(tuv, 3.0, vec2(0.0), pxM) * 0.5 + fnoise(tuv, 11.0, vec2(0.0), pxM) * 0.3 + fnoise(tuv, 47.0, vec2(0.0), pxM) * 0.2;
  vec3 landCol = img * mix(1.0, 0.86 + 0.28 * d1, detailFade * 0.9);
  // ---- the streets and yards of the towns of the period, where their blocks stand (painted by the
  // towns into each tile, round the blocks they have laid)
  float urb = uUrban > 0.5 ? texture2D(tUrban, vTileUv).r : 0.0;
  if (urb > 0.0) {
    // setts, macadam and trodden earth between the blocks, with the odd garden
    vec3 street = vec3(0.13, 0.115, 0.098) * (0.84 + 0.32 * fnoise(tuv, 2.2, vec2(0.0), pxM));
    street = mix(street, vec3(0.05, 0.065, 0.035), smoothstep(0.62, 0.86, fnoise(tuv, 45.0, vec2(3.7), pxM)) * 0.5);
    landCol = mix(landCol, street, urb * 0.8);
  }
  // ---- water
  float depth = max(0.0, -hM);
  // the sea deepens from the shore; rivers and lakes (above the sea) keep their own dark, silty colour
  vec3 deep = vec3(0.004, 0.02, 0.05), shallow = vec3(0.016, 0.075, 0.082);
  vec3 seaCol = mix(shallow, deep, 1.0 - exp(-depth / 25.0));
  seaCol = mix(seaCol, img * vec3(0.5, 0.65, 0.72), exp(-depth / 5.0) * 0.4);
  vec3 lakeCol = mix(vec3(0.012, 0.022, 0.025), img * vec3(0.62, 0.68, 0.7), 0.5);
  vec3 waterCol = mix(seaCol, lakeCol, max(inlandW, smoothstep(0.5, 4.0, hM)));
  float foam = (1.0 - smoothstep(0.0, 0.12, abs(landA - 0.46))) * smoothstep(0.35, 0.8, fnoise(tuv, 9.0, vec2(uTime * 0.05), pxM)) * aaw(9.0, pxM);
  // surf on the sea's shores, none on the banks of rivers and lakes
  waterCol = mix(waterCol, vec3(0.75, 0.8, 0.82), foam * 0.45 * (1.0 - land) * (1.0 - inlandW));
  // pack ice on the polar seas (more of it in the nineteenth century than now)
  float iceN = smoothstep(73.0, 79.0, latD + (vnoise(vec2(lonD * 0.7, latD) * 1.3) - 0.5) * 5.0);
  float iceS = smoothstep(-66.0, -71.0, latD + (vnoise(vec2(lonD * 0.7, latD) * 1.3) - 0.5) * 4.0);
  float ice = max(iceN, iceS);
  vec3 iceCol = vec3(0.78, 0.84, 0.9) * (0.85 + 0.2 * fnoise(tuv, 300.0, vec2(7.0), pxM));
  waterCol = mix(waterCol, iceCol, ice);
  vec3 col = mix(waterCol, landCol, land);
  float isWater = (1.0 - land) * (1.0 - ice);
  // ---- the game's map, on land
  vec2 gpx = warpAt(latD, lonD);
  bool onMap = gpx.y >= 0.0 && gpx.y < uProvSize.y && land > 0.5;
  int pid = 0;
  float gPx = max(length(dFdx(gpx)), length(dFdy(gpx)));     // game pixels per screen pixel
  if (onMap) {
    vec2 pc = gpx - 0.5;
    ivec2 b0 = ivec2(floor(pc));
    vec2 fq = pc - floor(pc);
    int cid[4];
    float cw[4] = float[4]((1.0 - fq.x) * (1.0 - fq.y), fq.x * (1.0 - fq.y), (1.0 - fq.x) * fq.y, fq.x * fq.y);
    for (int i = 0; i < 4; i++) cid[i] = idOf(tFill, b0 + ivec2(i & 1, i >> 1));
    float best = -1.0; int bi = 0;
    for (int i = 0; i < 4; i++) {
      if (cid[i] == 0) continue;
      float s = 0.0;
      for (int j = 0; j < 4; j++) if (cid[j] == cid[i]) s += cw[j];
      if (s > best) { best = s; bi = i; }
    }
    pid = best > 0.0 ? cid[bi] : 0;
    if (pid > 0) {
      vec4 mode = dataOf(tData, pid);
      float lum = dot(col, vec3(0.299, 0.587, 0.114));
      if (mode.a > 0.0) {
        vec3 tint = mode.rgb * (0.35 + 0.9 * lum);
        col = mix(col, tint, mode.a * uOverlay);
      }
      int myOwner = ownerOf(pid);
      if (uHatch > 0.5) {
        int ctrl = ctrlOf(pid);
        if (ctrl != myOwner && ctrl != 0) {
          vec2 hp = gpx / max(gPx, 0.05);
          float stripe = step(0.5, fract((hp.x + hp.y) / 9.0));
          col = mix(col, dataOf(tCtrl, pid).rgb * (0.35 + 0.9 * lum), stripe * 0.7 * uOverlay);
        }
      }
      // borders: distance to the smooth contours of this province and this nation
      float sp[4], sn[4];
      for (int i = 0; i < 4; i++) {
        sp[i] = (cid[i] == 0 || cid[i] == pid) ? 1.0 : 0.0;
        sn[i] = (cid[i] == 0 || ownerOf(cid[i]) == myOwner) ? 1.0 : 0.0;
      }
      float dP = contourPx(sp[0], sp[1], sp[2], sp[3], fq, 0.5, gPx);
      float dN = contourPx(sn[0], sn[1], sn[2], sn[3], fq, 0.5, gPx);
      float near = clamp(0.4 / max(gPx, 0.02), 1.0, 4.0);
      float provLine = (1.0 - smoothstep(0.3 * near, 0.9 * near, dP)) * uProvBorders * (1.0 - smoothstep(1.5, 4.0, gPx));
      float natLine = (1.0 - smoothstep(0.7 * near, 1.7 * near, dN)) * uNationBorders;
      col = mix(col, col * 0.42, provLine * 0.7);
      col = mix(col, vec3(0.06, 0.035, 0.02), natLine * 0.85);
      // the crops of the province's farmland (its RGO), close to the ground: fields of their own stage each
      vec4 crop = dataOf(tRgo, pid);
      int cc = int(crop.r * 255.0 + 0.5);
      if (uCropsOn > 0.5 && cc > 0 && pxM < 90.0 && urb < 0.5) {
        float lumI = dot(img, vec3(0.299, 0.587, 0.114));
        float greenness = img.g - max(img.r, img.b);
        float wood = smoothstep(0.008, 0.03, greenness) * (1.0 - smoothstep(0.05, 0.11, lumI));
        float farm = smoothstep(0.035, 0.07, lumI) * (1.0 - smoothstep(0.32, 0.45, lumI)) * (1.0 - wood);
        float cosL = cos(radians(latD));
        vec2 fp = (uFieldOrigin + vTileUv * uTileSizeM) * cosL;          // ground metres, periodic over ten kilometres
        float cellM = 170.0;
        vec2 cellId = floor(fp / cellM);
        float h = hash2(mod(cellId, 10000.0 * cosL / cellM + 1.0));
        int gk = int(crop.g * 255.0 + 0.5);
        vec3 cropC = vec3(0.42, 0.30, 0.09);                                 // wheat, ripe
        if (cc == 1) cropC = gk == 2 ? vec3(0.34, 0.30, 0.13) : gk == 3 ? vec3(0.24, 0.30, 0.07) : gk == 4 ? vec3(0.11, 0.26, 0.06) : cropC;
        else if (cc == 2) cropC = vec3(0.58, 0.56, 0.48);
        else if (cc == 3 || cc == 4) cropC = vec3(0.09, 0.2, 0.04);
        else if (cc == 5) cropC = mix(vec3(0.42, 0.05, 0.04), vec3(0.6, 0.55, 0.55), step(0.6, h));
        else if (cc == 6) cropC = vec3(0.04, 0.1, 0.09);
        else if (cc >= 7) cropC = vec3(0.04, 0.09, 0.03);
        // some fields lie fallow or are ploughed; the crops in rows close up
        float stage = h < 0.22 ? 0.2 : 1.0;
        float rows = 1.0;
        if (pxM < 1.2) {
          float ang = hash2(cellId + 7.1) * 3.14159;
          float along = dot(fp, vec2(cos(ang), sin(ang)));
          rows = 0.75 + 0.25 * smoothstep(0.3, 0.7, abs(fract(along / (cc >= 7 ? 2.2 : 0.8)) - 0.5) * 2.0);
        }
        float k = farm * (1.0 - smoothstep(30.0, 90.0, pxM)) * 0.5 * stage;
        col = mix(col, cropC * (0.85 + 0.3 * h) * rows, k);
      }
      if (pid == uHover) col = mix(col, vec3(1.0, 0.95, 0.8), 0.16);
      if (uSelectedOwner > 0 && myOwner == uSelectedOwner) col = mix(col, vec3(1.0, 0.96, 0.85), 0.10 + 0.04 * sin(uTime * 2.5));
      if (pid == uSelected) col = mix(col, vec3(1.0, 0.85, 0.35), max(1.0 - smoothstep(0.0, 2.5 * near, dP), 0.16));
    }
  }
  // ---- roads: gravel and earth in the country, paved in the towns, a deck where they cross a river
  // (drawn about twice their width when narrower than a pixel, as a map draws them, and fainter as
  // they are narrower, so that they neither flicker nor vanish from some kilometres up)
  if (uRoadOn > 0.5 && uRoadCount > 0.5 && ice < 0.5) {
    float rcls;
    float rd = roadDist(vTileUv, mPerUv, rcls);
    float halfW = rcls > 0.5 ? 3.6 : 2.6;
    float wEff = max(halfW, pxM * 0.6), rpx = max(pxM * 0.7, 0.4);
    float rm = (1.0 - smoothstep(wEff - rpx, wEff + rpx, rd)) * min(1.0, 2.2 * halfW / wEff) * (1.0 - smoothstep(40.0, 90.0, pxM));
    if (rm > 0.0) {
      vec3 gravel = vec3(0.30, 0.255, 0.19) * (0.85 + 0.3 * fnoise(tuv, 4.0, vec2(5.1), pxM));
      vec3 paved = vec3(0.17, 0.158, 0.142) * (0.9 + 0.2 * fnoise(tuv, 1.3, vec2(1.7), pxM));
      vec3 rc = mix(gravel, paved, smoothstep(0.2, 0.6, urb));
      rc = mix(vec3(0.33, 0.3, 0.26), rc, smoothstep(0.35, 0.6, land));
      // (worn into the ground at its edges)
      float edge = smoothstep(halfW * 0.55, halfW, rd) * (1.0 - smoothstep(1.5, 6.0, pxM));
      rc *= 1.0 - 0.18 * edge;
      col = mix(col, rc, rm * 0.88);
    }
  }
  // ---- railways: on land only (over water each line goes on a bridge of its own, or stops at the shore)
  float sleeper, steel;
  float rail = uRailOn > 0.5 && ice < 0.5 && land > 0.02 ? railMask(vTileUv, mPerUv, pxM, sleeper, steel) * smoothstep(0.35, 0.6, land) : 0.0;
  if (rail > 0.0) {
    vec3 ballast = vec3(0.25, 0.235, 0.215) * (0.85 + 0.3 * fnoise(tuv, 0.4, vec2(0.0), pxM));
    vec3 trackCol = mix(ballast, vec3(0.17, 0.11, 0.07), sleeper);
    trackCol = mix(trackCol, vec3(0.55, 0.55, 0.58), steel);
    // (from afar the line of its grey ballast, which reads against fields, woods and streets alike: the dark
    // of its sleepers and rails, kept from afar, had left the lines hard to find)
    float faraway = smoothstep(1.5, 20.0, pxM);
    trackCol = mix(trackCol, vec3(0.215, 0.2, 0.185), faraway);
    col = mix(col, trackCol, rail * mix(1.0, 0.92, faraway));
  }
  diffuseColor.rgb = col;
`;

const NORMAL_FRAGMENT = /* glsl */`
  {
    vec3 nW = normalize(nrm.xyz * 2.0 - 1.0);
    vec3 upW = nE;
    vec3 eastW = normalize(cross(vec3(0.0, 1.0, 0.0), upW) + vec3(1e-6, 0.0, 0.0));
    vec3 northW = cross(upW, eastW);
    if (isWater > 0.5) {
      vec2 wp = uWaveOrigin + vTileUv * uTileSizeM;
      vec3 wn = waveNormal(wp, pxM);
      // rivers and lakes ripple; the sea runs in waves
      wn.xy *= mix(1.0, 0.3, inlandW);
      wn = normalize(wn);
      nW = normalize(eastW * wn.x + northW * wn.y + upW * wn.z);
    } else {
      // the ground levelled for a fort or works: its platform flat, its slopes the blend back to the land
      for (int i = 0; i < ${LEVEL_SLOTS}; i++) {
        if (i >= uLevelN) break;
        vec4 lv = uLevels[i];
        float d = length(nE - normalize(lv.xyz));
        float r0 = length(lv.xyz) - 1.0, r1 = lv.w;
        if (d < r1) nW = normalize(mix(nW, upW, 1.0 - smoothstep(r0, r1, d)));
      }
      // fine relief the elevation tiles are too coarse for
      float df = aaw(7.0, pxM);
      float g1 = vnoise(tuv / 7.0 + 3.1) - vnoise(tuv / 7.0 - 3.1);
      float g2 = vnoise(tuv / 7.0 + vec2(5.3, 1.7)) - vnoise(tuv / 7.0 - vec2(5.3, 1.7));
      nW = normalize(nW + (eastW * g1 + northW * g2) * 0.18 * df);
    }
    normal = normalize((viewMatrix * vec4(nW, 0.0)).xyz);
  }
`;

const ROUGH_FRAGMENT = /* glsl */`
  // water: a mirror close by, rougher where many waves fall within a pixel (the glint spreads rather than
  // breaking into the moire of waves too fine to be drawn)
  float roughnessFactor = mix(0.93, mix(0.07, 0.32, smoothstep(0.6, 12.0, pxMax)), isWater);
`;
const METAL_FRAGMENT = /* glsl */`
  float metalnessFactor = 0.0;
`;
const LIGHTS_END = /* glsl */`
  {
    float dayF = mix(1.0, smoothstep(-0.12, 0.25, dot(nE, uSunDir)), uNightOn);
    reflectedLight.indirectDiffuse *= 0.04 + 0.96 * dayF;
    reflectedLight.indirectSpecular *= 0.02 + 0.98 * dayF;
    // even light: the same brightness from pole to pole, the sun left out. Relief is kept by shading
    // each place from its own north-west, as a printed map does.
    if (uEven > 0.5) {
      vec3 wN = normalize((vec4(normal, 0.0) * viewMatrix).xyz);
      vec3 east = normalize(cross(vec3(0.0, 1.0, 0.0), nE) + vec3(1e-6, 0.0, 0.0));
      vec3 lamp = normalize(nE + (cross(nE, east) - east) * 0.7);
      float shade = clamp(1.0 + 1.2 * (dot(wN, lamp) - dot(nE, lamp)), 0.6, 1.3);
      reflectedLight.directDiffuse = vec3(0.0);
      reflectedLight.directSpecular = vec3(0.0);
      reflectedLight.indirectDiffuse = diffuseColor.rgb * 0.85 * shade;
      reflectedLight.indirectSpecular = vec3(0.0);
    }
  }
`;
// the haze of the air between the eye and the ground
export const HAZE = /* glsl */`
vec3 applyHaze(vec3 c, vec3 pWorld) {
  vec3 toP = pWorld - uCamPos;
  float dist = length(toP) * 6371.0;                       // km
  float hCam = max(0.0, length(uCamPos) - 1.0) * 6371.0, hP = max(0.0, length(pWorld) - 1.0) * 6371.0;
  // air density falls off with height (8 km scale height): the mean along the ray, roughly
  float h0 = min(hCam, hP), h1 = max(hCam, hP);
  float meanDensity = h1 - h0 > 0.5 ? 8.0 * (exp(-h0 / 8.0) - exp(-h1 / 8.0)) / (h1 - h0) : exp(-h0 / 8.0);
  float od = dist * meanDensity / 95.0;
  vec3 up = normalize(pWorld);
  float sunUp = dot(up, uSunDir);
  float day = mix(1.0, smoothstep(-0.15, 0.2, sunUp), uNightOn);
  vec3 sky = mix(vec3(0.85, 0.55, 0.35), vec3(0.45, 0.62, 0.95), smoothstep(-0.05, 0.35, sunUp));
  vec3 ext = exp(-od * vec3(0.55, 0.8, 1.25));
  return c * ext + sky * (1.0 - ext) * day * 0.75;
}
`;

/** the shared uniforms of every tile (the game map, overlays, sun, time) */
export function sharedUniforms() {
  return {
    tWarp: { value: null }, tProv: { value: null }, tFill: { value: null }, tData: { value: null }, tInfo: { value: null }, tCtrl: { value: null },
    uDataW: { value: 64 }, uProvSize: { value: new THREE.Vector2(5616, 2160) },
    uOverlay: { value: 1 }, uProvBorders: { value: 0.55 }, uNationBorders: { value: 1 }, uHatch: { value: 1 }, uNightOn: { value: 1 }, uEven: { value: 0 },
    uTime: { value: 0 }, uSurfaceArt: { value: 0 }, uHover: { value: -1 }, uSelected: { value: -1 }, uSelectedOwner: { value: -1 },
    uSunDir: { value: new THREE.Vector3(1, 0, 0) }, uCamPos: { value: new THREE.Vector3() }, uRailOn: { value: 1 }, uRailWidth: { value: 4.5 }, uRoadOn: { value: 1 },
    tRgo: { value: null }, uCropsOn: { value: 1 },
    uTowns: { value: Array.from({ length: TOWN_SLOTS }, () => new THREE.Vector4()) }, uTownN: { value: 0 },
    tTownRoads: { value: townRoadTexture() },
    uLandFix: { value: Array.from({ length: LANDFIX_SLOTS }, () => new THREE.Vector4()) },
    uLandFixB: { value: Array.from({ length: LANDFIX_SLOTS }, () => new THREE.Vector4()) }, uLandFixN: { value: 0 },
    uLevels: { value: Array.from({ length: LEVEL_SLOTS }, () => new THREE.Vector4()) }, uLevelN: { value: 0 },
  };
}

/** the main roads of the towns in the shader's slots: per town [count, angle x 7] (radians from east) */
let roadTex = null;
export function townRoadTexture() {
  if (!roadTex) {
    roadTex = new THREE.DataTexture(new Float32Array(4 * TOWN_SLOTS * 4), 4, TOWN_SLOTS, THREE.RGBAFormat, THREE.FloatType);
    roadTex.needsUpdate = true;
  }
  return roadTex;
}

let emptyRail = null;
export function emptyRailTexture() {
  if (!emptyRail) {
    emptyRail = new THREE.DataTexture(new Float32Array(256 * 4 * 4), 256, 4, THREE.RGBAFormat, THREE.FloatType);
    emptyRail.needsUpdate = true;
  }
  return emptyRail;
}

let emptyUrban = null;
/** a texture of no town at all */
export function emptyUrbanTexture() {
  if (!emptyUrban) {
    emptyUrban = new THREE.DataTexture(new Uint8Array(4), 1, 1, THREE.RedFormat, THREE.UnsignedByteType);
    emptyUrban.needsUpdate = true;
  }
  return emptyUrban;
}

/**
 * "Even light" for a plain material -- the Earth under the tiles and the polar caps -- so that they
 * brighten along with the ground drawn over them.
 */
export function evenLit(material, shared) {
  material.onBeforeCompile = shader => {
    shader.uniforms.uEven = shared.uEven;
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform float uEven;')
      .replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
  if (uEven > 0.5) {
    reflectedLight.directDiffuse = vec3(0.0);
    reflectedLight.directSpecular = vec3(0.0);
    reflectedLight.indirectDiffuse = diffuseColor.rgb * 0.85;
    reflectedLight.indirectSpecular = vec3(0.0);
  }`);
  };
  material.customProgramCacheKey = () => 'even-light';
  return material;
}

/** a material for one tile, sharing the program and the shared uniforms */
export function terrainMaterial(shared) {
  const m = new THREE.MeshStandardMaterial({ roughness: 0.93, metalness: 0 });
  const own = {
    tImg: { value: null }, tNrm: { value: null }, tWater: { value: null },
    uImgRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uNrmRect: { value: new THREE.Vector4(0, 0, 1, 1) }, uWaterRect: { value: new THREE.Vector4(0, 0, 1, 1) },
    uTileZ: { value: 0 }, uTileSizeM: { value: 1 }, uWaterZ: { value: 0 }, uWaveOrigin: { value: new THREE.Vector2() }, uFieldOrigin: { value: new THREE.Vector2() },
    tRail: { value: emptyRailTexture() }, uRailCount: { value: 0 },
    tRoad: { value: emptyRailTexture() }, uRoadCount: { value: 0 },
    tUrban: { value: emptyUrbanTexture() }, uUrban: { value: 0 },
  };
  m.userData.own = own;
  m.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, shared, own);
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\n' + VERT_HEAD)
      .replace('#include <project_vertex>', '#include <project_vertex>\n  vEarth = (modelMatrix * vec4(transformed, 1.0)).xyz;\n  vTileUv = uv;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\n' + COMMON + HAZE)
      .replace('#include <map_fragment>', MAP_FRAGMENT)
      .replace('#include <normal_fragment_maps>', NORMAL_FRAGMENT)
      .replace('#include <roughnessmap_fragment>', ROUGH_FRAGMENT)
      .replace('#include <metalnessmap_fragment>', METAL_FRAGMENT)
      .replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + LIGHTS_END)
      .replace('#include <opaque_fragment>', 'outgoingLight = applyHaze(outgoingLight, vEarth);\n#include <opaque_fragment>');
  };
  m.customProgramCacheKey = () => 'earth-terrain-v19';
  return m;
}
