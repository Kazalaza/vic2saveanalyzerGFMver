/* Clouds: a full-screen pass.  For every pixel the view ray is cut with a shell round the Earth, 9 km up; where it meets the shell
   (and the shell is nearer than the ground, or there is no ground: the limb) the cloud field is sampled there and laid over the
   picture.  The field is noise in metres, so it is the same whatever the zoom, with octaves dropped when they are finer than a pixel.
   The ground gets the shadows: its sun ray is cut with the same shell and the same field read there.  Nothing is fetched and nothing
   is a texture.  The weather differs by date (the seed), because what the sky was doing in 1850 is not known. */
import {PostProcessStage, Cartesian2, Texture, Sampler, PixelFormat, PixelDatatype, TextureMinificationFilter, TextureMagnificationFilter, TextureWrap} from "@cesium/engine";

/* The night lights live in a texture of their own (Web Mercator, latitudes up to ~68 degrees) that this pass adds to the picture on the night side.
   Drawn by the globe as an imagery layer they came out at a third of their strength, and lifting them again turned the 8-bit steps of the glow
   into visible rings; added here they are computed in float, so the glow is smooth. */
export const LIGHTS_Y0 = 0.23, LIGHTS_Y1 = 0.77;
export function makeLightsTexture(scene, W = 4096) {
  const H = Math.round((LIGHTS_Y1 - LIGHTS_Y0) * W), canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
  const ctx = canvas.getContext('2d'); ctx.fillStyle = '#000'; ctx.fillRect(0, 0, W, H);
  const texture = new Texture({context: scene.context, width: W, height: H, pixelFormat: PixelFormat.RGBA, pixelDatatype: PixelDatatype.UNSIGNED_BYTE,
    sampler: new Sampler({wrapS: TextureWrap.CLAMP_TO_EDGE, wrapT: TextureWrap.CLAMP_TO_EDGE, minificationFilter: TextureMinificationFilter.LINEAR, magnificationFilter: TextureMagnificationFilter.LINEAR})});
  texture.copyFrom({source: canvas});
  return {canvas, ctx, texture, W, H, upload() { texture.copyFrom({source: canvas}); }};
}

const FS = `
uniform sampler2D colorTexture;
in vec2 v_textureCoordinates;
uniform vec3 u_seed;
uniform float u_cover;
uniform float u_opacity;
uniform float u_time;
uniform vec3 u_shell;     // radii of the cloud shell: a+h, a+h, b+h
uniform float u_debug;
uniform float u_lit;       // 1 while the globe's own day/night shading is on
uniform sampler2D u_lights;
uniform float u_lightsOn;
uniform vec2 u_lightsY;

float hash13(vec3 p){ p = fract(p * 0.1031); p += dot(p, p.zyx + 31.32); return fract((p.x + p.y) * p.z); }
float vnoise(vec3 x){
  vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(mix(hash13(i), hash13(i + vec3(1,0,0)), f.x), mix(hash13(i + vec3(0,1,0)), hash13(i + vec3(1,1,0)), f.x), f.y),
             mix(mix(hash13(i + vec3(0,0,1)), hash13(i + vec3(1,0,1)), f.x), mix(hash13(i + vec3(0,1,1)), hash13(i + vec3(1,1,1)), f.x), f.y), f.z);
}
// metres -> noise space: the largest feature is about 3000 km
const float L0 = 3.0e6;
float fbm(vec3 P, float pxM, int oct){
  vec3 p = P / L0; float s = 0.0, a = 0.5, tot = 0.0;
  for (int i = 0; i < 9; i++) {
    if (i >= oct) break;
    float lam = L0 / exp2(float(i));
    float fade = clamp((lam / max(pxM, 1.0) - 1.5) / 3.0, 0.0, 1.0);
    s += a * fade * vnoise(p);  tot += a * fade;
    p = p * 2.01 + vec3(17.1, 3.7, 9.2); a *= 0.5;
  }
  return tot > 0.0 ? s / tot : 0.5;
}
float field(vec3 P, float pxM){
  vec3 n = normalize(P / u_shell);                      // direction on the unit sphere (ellipsoid-aware)
  vec3 W = P + vec3(u_time * 260.0, u_time * 90.0, 0.0);
  vec3 w = vec3(fbm(W + u_seed * 1.0e6, pxM * 4.0, 4), fbm(W + u_seed.yzx * 1.0e6 + 7.0e6, pxM * 4.0, 4), fbm(W + u_seed.zxy * 1.0e6 + 3.0e6, pxM * 4.0, 4)) - 0.5;
  float base = fbm(W + w * 1.6e6 + u_seed * 2.0e6, pxM, 9);
  float lat = asin(clamp(n.z, -1.0, 1.0));
  // storm tracks in the mid latitudes, the clear belts over the subtropical deserts, a band along the equator
  float bias = 0.10 * cos(lat * 4.0 - 0.6) * 1.0 + 0.07 * exp(-pow(lat / 0.12, 2.0)) - 0.05 * exp(-pow((abs(lat) - 0.45) / 0.14, 2.0));
  float c = base + bias + (u_cover - 0.5) * 0.6;
  return smoothstep(0.50, 0.70, c);
}
// ray (o + t d) with an ellipsoid: returns the two roots, x < y; (-1, -1) if it misses
vec2 hitEllipsoid(vec3 o, vec3 d, vec3 R){
  vec3 o2 = o / R, d2 = d / R;
  float a = dot(d2, d2), b = 2.0 * dot(o2, d2), c = dot(o2, o2) - 1.0, D = b * b - 4.0 * a * c;
  if (D < 0.0) return vec2(-1.0);
  float q = sqrt(D);
  return vec2((-b - q) / (2.0 * a), (-b + q) / (2.0 * a));
}
vec2 shell(vec3 o, vec3 d){ return hitEllipsoid(o, d, u_shell); }
void main(){
  vec2 uv = v_textureCoordinates;
  vec4 scene = texture(colorTexture, uv);
  // the ray through this pixel in eye space, from the projection's own terms (no division by the far plane's w, which is what the inverse
  // projection of a depth-1 point would need and which loses its precision for the frustums used at some heights)
  vec2 nd = uv * 2.0 - 1.0;
  vec3 de = normalize(vec3((nd.x + czm_projection[2][0]) / czm_projection[0][0], (nd.y + czm_projection[2][1]) / czm_projection[1][1], -1.0));
  vec3 d = normalize((czm_inverseView * vec4(de, 0.0)).xyz);
  vec3 o = czm_viewerPositionWC;
  // the ground is taken as the ellipsoid itself (terrain is a few km against a shell 9 km up), which needs no depth buffer
  vec2 gr = hitEllipsoid(o, d, u_shell - vec3(9000.0));
  float tg = gr.x > 0.0 ? gr.x : 1.0e30;
  vec3 sun = normalize(czm_sunDirectionWC);
  float camAlt = length(o / u_shell * 6.37e6) - 6.37e6;
  float fadeAlt = smoothstep(14000.0, 120000.0, camAlt);
  vec3 col = scene.rgb;
  float lightAt = 1.0;
  if (tg < 1.0e29) {
    vec3 pg0 = o + d * tg;
    vec3 ng = normalize(pg0 / (u_shell * u_shell));
    float Lg = dot(ng, sun);
    float diffG = clamp(Lg * 5.0 + 0.3, 0.3, 1.0);          // what the globe's shading did to this pixel
    float nb = 1.0 - clamp(Lg * 5.0, 0.0, 1.0);
    // the night side is lifted a little and cooled, like a chart by moonlight, so the land can still be read; then the lights go on top
    float nbs = nb * nb * (3.0 - 2.0 * nb) * u_lit;
    col *= 1.0 + vec3(1.8, 2.3, 3.6) * nbs;
    // night lights: added from their own texture, where it is night
    if (u_lightsOn > 0.5 && u_lit > 0.5) {
      float lat = atan(pg0.z, length(pg0.xy) * 0.99330562), lon = atan(pg0.y, pg0.x);
      float my = 0.5 - log(tan(0.7853982 + 0.5 * clamp(lat, -1.48, 1.48))) / 6.2831853;
      vec2 st = vec2(lon / 6.2831853 + 0.5, 1.0 - (my - u_lightsY.x) / (u_lightsY.y - u_lightsY.x));
      if (st.y > 0.0 && st.y < 1.0) col += texture(u_lights, st).rgb * (nb * nb * (3.0 - 2.0 * nb));
    }
    // the polar caps beyond the map tiles' 85.05 degrees: painted here, lit like the rest
    float p0 = length(pg0.xy) * 0.99330562;
    if (abs(pg0.z) > 11.9 * p0) col = vec3(0.72, 0.79, 0.86) * mix(1.0, diffG, u_lit);
    lightAt = Lg;
  }
  if (fadeAlt > 0.0) {
    float pxAngle = 2.0 * tan(0.5 * czm_frustumPlanes.z * 0.0 + 0.5) * 0.0;       // unused
    float pxPerRad = czm_viewport.w / (2.0 * tan(0.5 * atan(1.0 / czm_projection[1][1]) * 2.0));
    // ground shadow
    if (tg < 1.0e29) {
      vec3 pg = o + d * tg;
      float up = dot(normalize(pg / (u_shell * u_shell)), sun);
      if (up > 0.02) {
        vec2 s = shell(pg, sun);
        if (s.y > 0.0) {
          float pxM = max(1.0, tg / pxPerRad * 1.0);
          float dn = field(pg + sun * s.y, pxM * 2.0);
          col *= 1.0 - 0.55 * dn * smoothstep(0.02, 0.25, up) * u_opacity * fadeAlt;
        }
      }
    }
    vec2 r = shell(o, d);
    float t = r.x > 0.0 ? r.x : -1.0;                      // camera above the shell: the near hit
    
    if (t > 0.0 && t < tg) {
      vec3 P = o + d * t;
      float pxM = max(1.0, t / pxPerRad);
      float dn = field(P, pxM);
      if (u_debug > 0.5 && u_debug < 1.5) { out_FragColor = vec4(vec3(dn), 1.0); return; }
      if (u_debug > 1.5 && u_debug < 2.5) { out_FragColor = vec4(vec3(fract(length(P.xy) / 1.0e6), fract(t / 1.0e6), P.z / 7.0e6 * 0.5 + 0.5), 1.0); return; }
      vec3 nrm = normalize(P / (u_shell * u_shell));
      float L = dot(nrm, sun);
      float day = smoothstep(-0.12, 0.30, L);
      float dusk = exp(-pow((L - 0.02) / 0.14, 2.0));
      vec3 lit = vec3(1.0, 0.985, 0.96);
      vec3 shade = vec3(0.66, 0.70, 0.80);
      vec3 cc = mix(lit, shade, smoothstep(0.55, 1.0, dn) * 0.45);
      cc *= mix(0.07, 1.0, day);
      cc += vec3(1.0, 0.55, 0.28) * dusk * 0.42 * dn;
      cc = mix(cc, vec3(0.04, 0.06, 0.12), 0.0);
      float edge = czm_branchFreeTernary(t > 0.0, 1.0, 0.0);
      // at the limb the ray crosses the shell at a grazing angle: thicker, so it reads as a layer
      float graz = 1.0 / max(0.25, abs(dot(normalize(d), nrm)));
      float alpha = clamp(dn * (0.80 + 0.12 * (graz - 1.0)), 0.0, 0.94) * u_opacity * fadeAlt;
      col = mix(col, cc, alpha);
    }
  }
  out_FragColor = vec4(col, scene.a);
}
`;

export function makeClouds(state) {
  const stage = new PostProcessStage({
    name: 'clouds', fragmentShader: FS,
    uniforms: {
      u_seed: () => state.seed, u_cover: () => state.cover, u_opacity: () => state.on ? state.opacity : 0.0,
      u_time: () => (performance.now() - state.t0) / 1000, u_shell: () => state.shell, u_debug: () => state.debug || 0, u_lit: () => state.lit ? 1.0 : 0.0,
      u_lights: () => state.lightsTexture, u_lightsOn: () => state.lightsOn ? 1.0 : 0.0, u_lightsY: () => new Cartesian2(LIGHTS_Y0, LIGHTS_Y1),
    },
  });
  return stage;
}
