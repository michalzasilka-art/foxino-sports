// TINY TEAM 2 · THE LOOK (23 Dec 2026, Coder 3): a bright, clean, shiny space future in full daylight. Everybody uses only this file for light, sky, colours and materials.
//
//   import { material, dress, fit, makeDay, makeTiles, USE, WAY, CARE, CSS } from './future.js?v=2';     shapes painted in it: forms.js
//
// FIVE MATERIALS    material('shell' | 'colour' | 'dark' | 'metal' | 'glow', { color, vertexColors, mixed, map, … })      no more than these in one picture. And the ground: 'matt' (so the shiny things look shiny)
//                   shell = satin pearl (70 % of the picture) · colour = the planet's strong colour, same gloss (20 %) · dark = smoked glass and rubber · metal = light, brushed · glow = lines and signs of light (10 %)
//                   for loose jobs: 'soft' (a figure's skin and fur), 'cloth', 'glass' (clear, see-through)
//                   { mixed: true }: the geometry says it for every corner (attribute aK, forms.js writes it), so a whole room is ONE drawing. { pure: 1 } for things whose colour is a WORD (red, blue …): they keep it in every light
// GLOW HAS A MEANING USE (turquoise) you can use it · WAY (warm yellow) here is the way · CARE (magenta) be careful. Nothing else glows in these three
// NO LIVE REFLECTIONS what you see in the shiny things is one small picture written in the shader (function pic: sky, horizon, a big window by the sun, a long lamp on the other side, the giant planet). It costs no texture and no second drawing
// A LEVEL           const DAY = makeDay(E, { low });  once.  DAY.open('diner')  light and sky of that planet · DAY.update(dt, [who, who]) in every picture (who = { x, y, z } or null) · DAY.close()
// TILES             const T = makeTiles({ low, accent }); T.add({ x, y, z, w: 2, d: 2, yaw, way: 3 }); … E.scene.add(T.done());  w, d = 1, 2 or 4 metres (any size works), y = the TOP, way = its number along the way: the line of light wakes under
//                   their feet and runs ahead over the next six numbers. h = T.add(…); h.move(x, y, z, yaw) for one that moves. T.update([who, who]) in every picture
// MODELS            fit(gltf.scene)  a Blender model whose materials are named F_Shell, F_Colour, F_Dark, F_Metal, F_Glow, F_Matt, F_Use, F_Way, F_Care (vertex colours stay) · dress(figure.root) a figure of the toy kit
import * as THREE from '/penalty/lib/three.module.min.js';

const C3 = (c) => new THREE.Color(c), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), PI = Math.PI;
export const USE = 0x19f0dc, WAY = 0xffc21f, CARE = 0xff2f9a, PEARL = 0xf3efec, SMOKE = 0x1b2036, STEEL = 0xdde0e8;
export const KIND = { matt: 0, shell: 1, colour: 2, dark: 3, metal: 4, soft: 5, cloth: 6, glow: 7, glass: 8, line: 9, accent: 10, top: 11, floor: 12 };
const ALIAS = { color: 'colour', pearl: 'shell', plastic: 'soft', shiny: 'colour', rubber: 'dark', wax: 'shell', brass: 'metal', lampglass: 'glow' };
export const kindOf = (k) => KIND[ALIAS[k] || k] ?? 0;

// ---------- the planets: their sky, their sun, their colours
//   sky = [straight up, in the middle, at the horizon, the mist below] · sun = [colour, strength, degrees from ahead (0 = behind the picture, 90 = from the left, 180 = behind the lens), degrees high]
//   shade = [light from the sky, light from the ground]: what lies in the shadow is soft blue, never black
//   big = the giant thing in the sky: at = [degrees to the right, degrees high], r = its radius in degrees, tones = four colours from pole to pole, air = its thin air, ring = [from, to in radii, colour, colour], tilt = [lean, towards you]
//   moons = [[degrees right, degrees high, radius, colour], …]
//   A level in which one walks to +z: DAY.open('diner1', { turn: 180 }): the sun, the planet and the moons turn with it
const RED = 0xe8402c;
//   HOT & COLD: no giant (big: null) but two suns, suns = [[degrees right, degrees high, radius, core, halo], …], side = the horizon on the left and on the right, duo = how the light is coloured on the hot (left) and on the cold half [sun, shade].
//   DAY.open('hotcold', { turn: 180, zip: 0 }): zip = the x of the line between the halves (it runs the way one walks). DAY.zip({ x, z, soft, k }) moves it; soft = how many metres the crossing is wide to each side, k 1 … 0 = the two lights become one (the zip is closed)
//   DAY.open(name, { planet: [27, 23] }) puts the giant somewhere else (degrees right, degrees high), when a roof would hide it
export const PLANETS = {
  // three days for the first picture: 1 = clear morning, 2 = high noon, 3 = rose afternoon
  diner1: { sky: [0x25127a, 0x4a58e8, 0xaed6ff, 0xe2ecff], stars: 0.9, sun: [0xfff2dc, 2.55, 128, 47], shade: [0x9db4ff, 0xf2d6cc], fog: [52, 230], strong: RED, ground: 0xe9d9cf,
    big: { at: [15, 11.5], r: 12, tones: [0xffe9d2, 0xf7b48e, 0xffd9b8, 0xe58a74], air: 0xbfe0ff, ring: [1.32, 2.25, 0xfff2dc, 0xd9b8f0], tilt: [0.36, 0.17] }, moons: [[-34, 27, 2.6, 0xd9e6ff], [-24, 13, 1.1, 0xffd6c0]] },
  diner2: { sky: [0x140f52, 0x2a3bb8, 0x6fb6f6, 0xc7e2ff], stars: 1, sun: [0xffffff, 2.6, 150, 62], shade: [0x8fa8ff, 0xe4d6e0], fog: [52, 230], strong: RED, ground: 0xe4dbd8,
    big: { at: [15, 11.5], r: 12, tones: [0xf2f0ff, 0xb9c4ff, 0xe9e0ff, 0x8d9df0], air: 0xa8e4ff, ring: [1.32, 2.25, 0xffe6c4, 0xffb79a], tilt: [0.36, 0.17] }, moons: [[-34, 27, 2.6, 0xffd9c4], [-24, 13, 1.1, 0xd4e4ff]] },
  diner3: { sky: [0x2a1470, 0x7a4fd6, 0xffc3c9, 0xffe6dc], stars: 0.9, sun: [0xffe2b4, 2.5, 112, 34], shade: [0xaaa4ff, 0xffcdb8], fog: [52, 230], strong: RED, ground: 0xf0d6c8,
    big: { at: [15, 11.5], r: 12, tones: [0xfff0c8, 0xffcf8e, 0xffe6b4, 0xf5a878], air: 0xffd9ec, ring: [1.32, 2.25, 0xffffff, 0xbfa8ff], tilt: [0.36, 0.17] }, moons: [[-34, 27, 2.6, 0xe6dcff], [-24, 13, 1.1, 0xffe0c8]] },
  hotcold: { sky: [0x25127a, 0x4a58e8, 0xaed6ff, 0xe2ecff], stars: 0.9, sun: [0xfff4e4, 2.5, 128, 47], shade: [0xa3b6ff, 0xeed8d0], fog: [52, 230], strong: 0xe8622e, ground: 0xe6dcd8, big: null, moons: [], suns: [[-20, 17, 3.5, 0xffd68c, 0xff9646], [22, 19, 2.25, 0xf4fbff, 0xbee1ff]], side: [0xff9a5c, 0x9fdcff], duo: { hot: [[1.13, 0.95, 0.74], [1.10, 0.97, 0.88]], cold: [[0.76, 0.95, 1.16], [0.88, 1.0, 1.10]], soft: 1.8 } },
};
PLANETS.diner = PLANETS.diner1;

// a small picture of noise that repeats without a seam: red = long streaks (brushed metal), green = soft clouds, blue = fine grain
function grain() {
  const S = 256, d = new Uint8Array(S * S * 4); let a = 20261223; const rnd = () => { a = (a * 16807) % 2147483647; return (a & 0xfffffff) / 0x10000000; };
  const field = (nx, ny) => { const G = Float32Array.from({ length: nx * ny }, rnd), g = (p, q) => G[((q % ny + ny) % ny) * nx + ((p % nx + nx) % nx)]; return (u, v) => { const x = u * nx, y = v * ny, i = Math.floor(x), j = Math.floor(y); let fx = x - i, fy = y - j; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); return (g(i, j) * (1 - fx) + g(i + 1, j) * fx) * (1 - fy) + (g(i, j + 1) * (1 - fx) + g(i + 1, j + 1) * fx) * fy; }; };
  const w1 = field(3, 40), w2 = field(6, 110), w3 = field(4, 9), c1 = field(5, 5), c2 = field(11, 11), c3 = field(25, 25), f1 = field(128, 128);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = x / S, v = y / S, k = (y * S + x) * 4, bend = (w3(u, v) - 0.5) * 0.06; d[k] = 255 * cl(w1(u, v + bend) * 0.55 + w2(u, v + bend) * 0.45); d[k + 1] = 255 * cl(c1(u, v) * 0.5 + c2(u, v) * 0.32 + c3(u, v) * 0.18); d[k + 2] = 255 * f1(u, v); d[k + 3] = 255; }
  const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
// the light all materials share (makeDay writes it)
export const LIGHT = { tGrain: { value: null }, uTime: { value: 0 }, uSunD: { value: V3(0.5, 0.7, 0.5).normalize() }, uSX: { value: V3(1, 0, 0) }, uSY: { value: V3(0, 1, 0) }, uSunC: { value: C3(0xffffff) }, uSkyL: { value: C3(0x7f9dff) }, uGndL: { value: C3(0xe6c3c0) }, uBox: { value: C3(0xffffff) }, uStrip: { value: C3(0xffffff) }, uLampD: { value: V3(-1, 0, 0) },
  uPicS: { value: C3(0) }, uPicH: { value: C3(0) }, uPicG: { value: C3(0) }, uPlD: { value: V3(0, 0.2, -1).normalize() }, uPlQ: { value: new THREE.Vector2(0.9, 0.02) }, uPlC: { value: C3(0xffffff) }, uWho: { value: [new THREE.Vector4(0, -999, 0, 0), new THREE.Vector4(0, -999, 0, 0)] }, uWhoC: { value: [C3(0x5a2fc0), C3(0x22a6c4)] }, uCur: { value: -99 }, uWayC: { value: C3(WAY) },
  uDuo: { value: new THREE.Vector4(1, 0, 0, 0) }, uDuoS: { value: [C3(0xffffff), C3(0xffffff)] }, uDuoL: { value: [C3(0xffffff), C3(0xffffff)] }, uDuoH: { value: [C3(0), C3(0)] } };   // (two lights side by side: the way to the left, where the line is, 1 / how soft (0 = off); hot and cold for the sun, for the shade, for the mist)

const PIC = `
uniform vec3 uSunD, uSX, uSY, uSunC, uSkyL, uGndL, uBox, uStrip, uLampD, uPicS, uPicH, uPicG, uPlD, uPlC; uniform vec2 uPlQ;
// the one small picture that shines in everything: d = the way you look into it, s = how soft (0.04 like lacquer, 0.35 like satin), lit = is this place in the sun
vec3 pic(vec3 d, float s, float lit) {
  float e = d.y; vec3 c = mix(uPicG, uPicH, smoothstep(-0.34 - s, 0.03 + s * 0.4, e)); c = mix(c, uPicS, smoothstep(0.03 - s * 0.4, 0.66 + s, e));
  c = mix(c, uPlC, 0.7 * smoothstep(uPlQ.x - s * 0.35 - 0.012, uPlQ.x + 0.012 + s * 0.25, dot(d, uPlD)));
  float a = dot(d, uLampD); c += uStrip * (1.0 - smoothstep(0.03 + s * 0.05, 0.055 + s * 0.55, abs(e - 0.36))) * smoothstep(0.15, 0.75, a) / (1.0 + s * 5.0);
  vec2 q = abs(vec2(dot(d, uSX), dot(d, uSY))); float b = length(max(q - vec2(0.24, 0.13), 0.0)) - 0.07;
  c += uBox * (1.0 - smoothstep(-0.55 * s - 0.004, 0.75 * s + 0.006, b)) * smoothstep(0.0, 0.2, dot(d, uSunD)) * lit / (1.0 + s * s * 26.0);
  return c;
}
vec3 tone(vec3 c) { float p = max(c.r, max(c.g, c.b)); if (p < 0.72) return c; float n = 1.0 - 0.0784 / (p - 0.44); c *= n / p; return mix(c, vec3(n), 1.0 - 1.0 / (0.12 * (p - n) + 1.0)); }`;

const FS = `
uniform vec3 diffuse, emissive; uniform float opacity, uTime, uSelf, uGlow, uPure, uKeep; uniform sampler2D tGrain; uniform vec4 uDuo; uniform vec3 uDuoS[2], uDuoL[2], uDuoH[2];
varying vec3 vWp, vLp, vLn; varying float vKd; varying vec3 vViewPosition;
#ifdef FT_TILE
  varying vec4 vTl; varying vec3 vTw; uniform vec3 uWayC, uWhoC[2]; uniform vec4 uWho[2];
#endif
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphatest_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
#include <clipping_planes_pars_fragment>
${PIC}
#ifdef FT_TILE
  vec4 twins(vec3 R) { vec4 mir = vec4(0.0); for (int i = 0; i < 2; i++) { vec3 q = uWho[i].xyz - vWp; float rl = dot(R.xz, R.xz) + 1e-4, t = dot(q.xz, R.xz) / rl, dl = length(q.xz - R.xz * t), y = t * R.y + vWp.y - uWho[i].y; mir = max(mir, vec4(uWhoC[i] * (0.55 + 0.45 * y), 1.0) * (uWho[i].w * step(0.0, t) * (1.0 - smoothstep(0.10 + 0.05 * y, 0.24 + 0.16 * y, dl)) * (1.0 - smoothstep(0.2, 1.7, y)) * step(-0.2, y))); } return mir; }   // the two in the floor, worked out, nothing is drawn twice
#endif
void main() {
  vec4 diffuseColor = vec4(diffuse, opacity);
  #include <clipping_planes_fragment>
  #include <map_fragment>
  #include <color_fragment>
  #include <alphatest_fragment>
  #include <normal_fragment_begin>
  vec3 base = diffuseColor.rgb, Nw = normalize(inverseTransformDirection(normal, viewMatrix)), Vw = normalize(cameraPosition - vWp), R = reflect(-Vw, Nw), col; float kd = floor(vKd + 0.5), nv = clamp(dot(Nw, Vw), 0.0, 1.0), nl = dot(Nw, uSunD);
  if (kd == 7.0) col = base * uGlow;                                                                      // light itself
  #ifdef FT_TILE
  else if (kd == 9.0) {                                                                                   // the line round a tile: asleep, awake under their feet, and the light that runs ahead
    #ifdef FT_KIT
      float on = vTw.y; for (int i = 0; i < 2; i++) { vec3 q = uWho[i].xyz - vWp; float d = length(q.xz); on = max(on, uWho[i].w * (1.0 - smoothstep(1.2, 3.8, d)) * (1.0 - smoothstep(0.6, 1.9, abs(q.y))) * (0.80 + 0.32 * sin(d * 5.0 - uTime * 6.0))); }
    #else
      float run = 0.5 + 0.5 * sin(atan(vTl.x / vTl.z, vTl.y / vTl.w) * 2.0 - uTime * 3.2), on = max(vTw.x * (0.72 + 0.42 * run), vTw.y);
    #endif
    col = mix(mix(vec3(0.62, 0.66, 0.78), uWayC, 0.34) * (0.60 + 0.45 * smoothstep(-0.2, 1.0, nl)), uWayC * 1.32, clamp(on, 0.0, 1.0)); }
  #endif
  else {
    float sh = getShadowMask(), sun = max(0.0, (nl + 0.12) / 1.12), lit = sh * smoothstep(-0.05, 0.25, nl), fr = pow(1.0 - nv, 4.0), gloss = 0.0, soft = 0.3, cloud = texture2D(tGrain, vWp.xz * 0.021 + vWp.y * 0.013).g;
    vec3 dS = vec3(1.0), dL = vec3(1.0); if (uDuo.w > 0.0) { float h = smoothstep(-1.0, 1.0, (dot(vWp.xz, uDuo.xy) - uDuo.z) * uDuo.w); dS = mix(uDuoS[1], uDuoS[0], h); dL = mix(uDuoL[1], uDuoL[0], h); }
    vec3 L = (mix(uGndL, uSkyL, 0.5 + 0.5 * Nw.y) + uPlC * 0.16 * max(0.0, dot(Nw, uPlD))) * dL + uSunC * dS * sun * sh;
    if (uPure > 0.0) L = mix(L, vec3(max(0.62, dot(L, vec3(0.3, 0.55, 0.15)))), 0.92 * uPure);
    if (kd == 1.0 || kd == 11.0) { base *= mix(vec3(1.02, 0.995, 0.985), vec3(0.90, 0.95, 1.08), pow(1.0 - nv, 1.6)); gloss = 0.065 + 0.44 * fr; soft = 0.20; }
    else if (kd == 2.0) { base = max(vec3(0.0), mix(vec3(dot(base, vec3(0.3, 0.55, 0.15))), base, 1.0 + 0.12 * (1.0 - uPure))) * (1.0 + 0.10 * (nv - 0.5)); gloss = 0.050 + 0.38 * fr; soft = 0.13; }
    else if (kd == 3.0) { gloss = 0.075 + 0.62 * fr; soft = 0.07; }
    else if (kd == 5.0) { gloss = 0.028 + 0.20 * fr; soft = 0.42; }
    else if (kd == 6.0) L += uSkyL * 0.35 * fr;
    else if (kd == 0.0) { base *= 0.94 + 0.12 * cloud; L += uSkyL * 0.12 * fr; }
    vec4 mir = vec4(0.0);
    #ifdef FT_TILE
      if (kd == 11.0) {                                                                                   // the top of a tile: seams every metre, four small screws, a thin line inside the edge
        vec2 h = vTl.zw * 0.5, a = abs(vTl.xy), fw = fwidth(vTl.xy) + 0.0015; float m = min(h.x - a.x, h.y - a.y), big = step(1.5, min(vTl.z, vTl.w)), near = 1.0 - smoothstep(0.02, 0.10, max(fw.x, fw.y));
        vec2 g = 0.5 - abs(fract(vTl.xy + h) - 0.5); float seam = max(1.0 - smoothstep(0.006, 0.006 + fw.x, g.x), 1.0 - smoothstep(0.006, 0.006 + fw.y, g.y)) * smoothstep(0.225, 0.235, m) * big;
        vec2 s = a - (h - 0.33); float r = length(s), f2 = max(fw.x, fw.y), screw = 1.0 - smoothstep(0.034, 0.034 + f2, r), slot = 1.0 - smoothstep(0.007, 0.007 + f2, abs(s.x * 0.8 + s.y * 0.6));
        float inl = 1.0 - smoothstep(0.008, 0.008 + f2, abs(m - 0.225)); base = mix(base, base * vec3(0.70, 0.73, 0.84), max(seam, inl) * 0.8 * near); base = mix(base, vec3(0.56, 0.60, 0.70) * (1.0 - 0.6 * slot), screw * near); soft = 0.10; gloss = 0.15 + 0.60 * fr; base *= 0.97 + 0.06 * cloud; mir = twins(R); L += uWayC * max(vTw.x, vTw.y) * 0.30 * exp(-m * 4.0); }
      #ifdef FT_KIT
      if (kd == 12.0) {                                                                                   // a wide floor of the kit: seams every two metres that go on from piece to piece, thin ones between
        vec2 fw = fwidth(vTl.xy) + 0.0015, g = (0.5 - abs(fract(vTl.xy * 0.5) - 0.5)) * 2.0, g1 = 0.5 - abs(fract(vTl.xy) - 0.5); float near = 1.0 - smoothstep(0.03, 0.14, max(fw.x, fw.y));
        float seam = max(1.0 - smoothstep(0.007, 0.007 + fw.x, g.x), 1.0 - smoothstep(0.007, 0.007 + fw.y, g.y)) * step(0.5, vTl.w), thin = max(1.0 - smoothstep(0.004, 0.004 + fw.x, g1.x), 1.0 - smoothstep(0.004, 0.004 + fw.y, g1.y)) * step(1.5, vTl.w);
        base = mix(base, base * vec3(0.70, 0.73, 0.84), max(seam * 0.85, thin * 0.30) * near); base *= 0.965 + 0.07 * cloud; soft = 0.12; gloss = 0.12 + 0.55 * fr; mir = twins(R); }
      #endif
    #endif
    if (kd == 4.0) { vec3 an = abs(vLn); float st = texture2D(tGrain, (an.y > 0.7 ? vLp.xz : vec2(vLp.x + vLp.z, vLp.y)) * vec2(0.11, 1.7)).r - 0.5; vec3 rm = pic(normalize(R + vec3(0.0, st * 0.22, 0.0)), 0.30, sh); rm = mix(rm, vec3(dot(rm, vec3(0.3, 0.55, 0.15))), 0.45); col = base * (rm * (0.52 + 0.45 * fr) + L * 0.46); }
    else if (kd == 8.0) { float a = clamp(0.10 + 0.62 * fr, 0.0, 1.0); col = base * L * a + pic(R, 0.05, sh) * (0.05 + 0.50 * fr); diffuseColor.a = a; }
    else { col = base * L * (1.0 - gloss); if (gloss > 0.0) { float sb = kd > 10.5 && kd < 12.5 ? lit * 0.42 : lit;   /* (the sun in a wide floor is a shimmer, not a white spot: the lines of the tiles stay to be seen) */ vec3 rf = 0.62 * pic(R, soft, sb) + 0.38 * pic(R, 0.045, sb); rf = rf * dL * (1.0 - mir.a) + mir.rgb; rf = mix(rf, vec3(dot(rf, vec3(0.3, 0.55, 0.15))), 0.7 * uPure); col += rf * gloss * (1.0 - 0.35 * uPure); } col += base * (uSelf - 1.0); }
    col = tone(col + emissive);
  }
  #ifdef USE_FOG
    vec3 fc = fogColor; if (uDuo.w > 0.0) { float s = dot(normalize(vWp.xz - cameraPosition.xz + 1e-4), uDuo.xy); fc = mix(mix(fc, uDuoH[0], 0.5 * smoothstep(0.04, 0.55, s)), uDuoH[1], 0.5 * smoothstep(0.04, 0.55, -s)); }
    col = mix(col, fc * (kd == 8.0 ? diffuseColor.a : 1.0), smoothstep(fogNear, fogFar, vFogDepth) * (1.0 - 0.6 * uKeep));
  #endif
  bool gl0 = kd == 8.0; gl_FragColor = vec4(gl0 ? col / max(diffuseColor.a, 0.02) : col, diffuseColor.a);
  #include <colorspace_fragment>
  if (gl0) gl_FragColor.rgb *= diffuseColor.a;
  #include <dithering_fragment>
}`;
const VHEAD = `varying vec3 vWp, vLp, vLn; varying float vKd; uniform float uKd;
#ifdef FT_MIX
  attribute float aK;
#endif
#ifdef FT_TILE
  attribute vec4 aT, aR; attribute vec3 aAcc; varying vec4 vTl; varying vec3 vTw; uniform vec4 uWho[2]; uniform float uCur, uTime;
#endif
`;
const VTAIL = `#include <project_vertex>
  { vec4 wq = vec4(transformed, 1.0);
  #ifdef USE_INSTANCING
    wq = instanceMatrix * wq;
  #endif
  vWp = (modelMatrix * wq).xyz; vLp = position; vLn = normal;
  #ifdef FT_MIX
    vKd = aK;
  #else
    vKd = uKd;
  #endif
  #ifdef FT_TILE
    if (aK > 9.5 && aK < 10.5) { vKd = 2.0; vColor.rgb *= aAcc; }
    float on = 0.0;
  #ifdef FT_KIT
    vTl = vec4(dot(aR.xy, position.xz) + aT.x, dot(aR.zw, position.xz) + aT.y, aT.zw);   // (the place on the whole platform: the seams go on from piece to piece, also when one is stretched)
  #else
    vTl = vec4(position.xz, aT.xy); mat4 M = modelMatrix * instanceMatrix;
    for (int i = 0; i < 2; i++) { vec3 q = transpose(mat3(M)) * (uWho[i].xyz - M[3].xyz); float d = max(abs(q.x) - aT.x * 0.5, abs(q.z) - aT.y * 0.5); on = max(on, uWho[i].w * (1.0 - smoothstep(-0.05, 0.55, d)) * (1.0 - smoothstep(0.5, 1.6, abs(q.y)))); }
  #endif
    float n = aT.z - uCur, go = aT.z > -0.5 && n > 0.2 && n < 6.5 ? 1.0 - n / 7.5 : 0.0, w = fract(uTime * 0.62 - n * 0.155); vTw = vec3(on, go * (0.42 + 0.85 * smoothstep(0.0, 0.10, w) * (1.0 - smoothstep(0.10, 0.62, w))), 0.0);
  #endif
  }`;
const CACHE = new Map();
// o: color, map, vertexColors, mixed, side, alphaTest, transparent + opacity, keep (1 = stays clear far away), self (how much it shines by itself), pure, own (a private one)
export function material(kind = 'matt', o = {}) {
  const kd = kindOf(kind), key = o.own || o.tile ? null : [kd, o.color != null ? C3(o.color).getHexString() : '', o.map ? o.map.uuid : '', o.vertexColors ? 1 : 0, o.mixed ? 1 : 0, o.side ?? 0, o.alphaTest || 0, o.transparent ? 1 : 0, o.opacity ?? '', o.keep || 0, o.pure || 0, o.self ?? '', o.glow ?? '', o.depthWrite ?? ''].join('|');
  if (key && CACHE.has(key)) return CACHE.get(key); if (!LIGHT.tGrain.value) LIGHT.tGrain.value = grain();
  const m = new THREE.MeshLambertMaterial({ color: o.color != null ? o.color : 0xffffff, map: o.map || null, vertexColors: !!o.vertexColors, side: o.side ?? THREE.FrontSide }); m.name = 'Future_' + kind; m.defines = {}; m.forceSinglePass = true;
  if (o.mixed) m.defines.FT_MIX = ''; if (o.tile) m.defines.FT_TILE = ''; if (o.tile === 'kit') m.defines.FT_KIT = ''; if (kd === 8 || o.transparent) { m.transparent = true; m.opacity = o.opacity ?? 1; m.depthWrite = o.depthWrite ?? kd !== 8; } if (kd === 8) m.premultipliedAlpha = true; if (o.alphaTest) m.alphaTest = o.alphaTest;
  const U = { uKd: { value: kd }, uKeep: { value: o.keep || 0 }, uPure: { value: o.pure || 0 }, uSelf: { value: o.self ?? (kd === 7 ? 1.45 : 1) }, uGlow: { value: o.glow ?? o.self ?? (kd === 7 ? 1.45 : 1) } };
  m.userData.toy = kind; m.userData.U = U; m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, LIGHT, U); sh.fragmentShader = FS; sh.vertexShader = VHEAD + sh.vertexShader.replace('#include <project_vertex>', VTAIL); }; m.customProgramCacheKey = () => 'future1';
  if (key) CACHE.set(key, m); return m;
}

// ---------- the sky: deep blue to violet, bright at the horizon, a sea of mist below; ONE giant planet with its ring, a few moons, few clear stars. No triangles, no pictures: it is worked out for every point
const SKY = `uniform vec3 uTop, uMid, uHor, uLow, uPA, uPB, uPC, uPD, uAir, uRA, uRB, uBig, uRN, uSunB, uMoonC[2]; uniform vec4 uMoon[2]; uniform vec2 uRg; uniform float uRad, uStar, uTime, uTwo; uniform vec4 uSu[2]; uniform vec3 uSuC[2], uSuH[2], uSide[2]; uniform vec2 uLeft; uniform sampler2D tGrain; varying vec3 vD;
  float h21(vec2 p) { return fract(sin(dot(mod(p, 289.0), vec2(12.9898, 78.233))) * 43758.5453); }
  float ringA(float r) { float t = (r - uRg.x) / (uRg.y - uRg.x); if (t < 0.0 || t > 1.0) return 0.0; float n = texture2D(tGrain, vec2(t * 0.31, 0.37)).g, k = smoothstep(0.0, 0.05, t) * (1.0 - smoothstep(0.90, 1.0, t)); k *= 0.34 + 0.66 * smoothstep(0.30, 0.62, n + 0.18 * sin(t * 44.0)); return k * (1.0 - 0.82 * (smoothstep(0.56, 0.575, t) - smoothstep(0.625, 0.64, t))); }
  void main() { vec3 d = normalize(vD); float e = d.y, up = max(e, 0.0), ce = sqrt(max(0.0, 1.0 - e * e)); vec3 hor = uHor; if (uTwo > 0.0) { float s = dot(d.xz, uLeft) / max(ce, 0.001); hor = mix(mix(hor, uSide[0], 0.5 * smoothstep(0.04, 0.55, s)), uSide[1], 0.5 * smoothstep(0.04, 0.55, -s)); }
    vec3 c = mix(hor, uMid, smoothstep(0.0, 0.17, up)); c = mix(c, uTop, smoothstep(0.10, 0.52, up)); vec3 clear = c;
    // stars: few, clear, only high up
    for (int k = 0; k < 2; k++) { float N = k == 0 ? 71.0 : 160.0; vec2 s = vec2(atan(d.x, d.z) / 6.2831853 * N + N, asin(clamp(e, -1.0, 1.0)) * (k == 0 ? 11.3 : 25.5) + float(k) * 7.3), i = floor(s); i.x = mod(i.x, N); float h = h21(i); vec2 o = fract(vec2(h * 17.3, h * 53.9)) * 0.4 + 0.3, q = (fract(s) - o) * vec2(ce, 1.0); float r = length(q), tw = 0.75 + 0.25 * sin(uTime * (0.8 + 1.6 * fract(h * 7.0)) + h * 40.0), a = smoothstep(k == 0 ? 0.055 : 0.07, 0.0, r); if (k == 0) a += 0.5 * smoothstep(0.24, 0.0, r) * (0.004 / (abs(q.x * q.y) + 0.004)); c += vec3(1.0, 0.97, 0.92) * uStar * step(k == 0 ? 0.80 : 0.72, h) * tw * smoothstep(0.08, 0.32, e) * a; }
    // two small moons
    for (int k = 0; k < 2; k++) { float m = dot(d, uMoon[k].xyz), r = uMoon[k].w; if (m > cos(r * 1.02)) { vec3 q = (d - uMoon[k].xyz * m) / sin(r); float l = dot(q, q), nz = sqrt(max(0.0, 1.0 - l)); vec3 n = q - uMoon[k].xyz * nz; float s = smoothstep(-0.15, 0.7, dot(n, uSunB)); float t = texture2D(tGrain, q.xy * 0.21 + q.z * 0.3 + 0.2).g; c = mix(c, mix(clear * 1.12, uMoonC[k] * (0.82 + 0.3 * t), s), (1.0 - smoothstep(0.965, 1.0, l)) * 0.96); } }
    // the giant: a ball at distance 1 with the radius sin(uRad), its ring in the plane uRN
    float R = sin(uRad), b = dot(d, uBig), disc = b * b - 1.0 + R * R, w = fwidth(disc) + 1e-5; float t0 = b - sqrt(max(disc, 0.0)), dn = dot(d, uRN), tr = dot(uBig, uRN) / (abs(dn) < 1e-4 ? 1e-4 : dn); vec3 Q = (d * tr - uBig) / R; float rr = length(Q), ra = tr > 0.0 && b > 0.0 ? ringA(rr) : 0.0, ball = b > 0.0 ? smoothstep(-w, w, disc) : 0.0;
    vec3 rc = vec3(0.0); if (ra > 0.0) { float al = dot(Q, uSunB), sd = al < 0.0 ? smoothstep(0.93, 1.03, length(Q - uSunB * al)) : 1.0; rc = mix(uRA, uRB, smoothstep(uRg.x, uRg.y, rr) * 0.8 + 0.2 * texture2D(tGrain, vec2(rr * 0.4, 0.8)).g) * (0.30 + 0.75 * sd); ra *= 0.92; }
    float halo = b > 0.0 ? exp(min(disc, 0.0) * 26.0) * (1.0 - ball) : 0.0; vec3 hn = normalize(d - uBig * b); c += uAir * halo * 0.34 * (0.35 + 0.65 * smoothstep(-0.4, 0.8, dot(hn, uSunB)));
    if (ra > 0.0) c = mix(c, rc, ra * (1.0 - ball));
    if (ball > 0.0) { vec3 P = (d * t0 - uBig) / R; float lat = dot(P, uRN), nz = clamp(-dot(P, d), 0.0, 1.0); vec3 ax = normalize(cross(uRN, vec3(0.0, 0.0, 1.0))), ay = cross(uRN, ax); float lon = atan(dot(P, ax), dot(P, ay)) * 0.1591549 + uTime * 0.0006;
      float n1 = textureLod(tGrain, vec2(lon * 2.0, lat * 0.35), 0.0).g, n2 = textureLod(tGrain, vec2(lon * 5.0 + 0.3, lat * 1.1 + n1 * 0.10), 0.0).g, y = lat + (n1 - 0.5) * 0.13 + (n2 - 0.5) * 0.05, g = y * 0.5 + 0.5;
      vec3 p = mix(uPA, uPB, smoothstep(0.16, 0.30, g)); p = mix(p, uPC, smoothstep(0.36, 0.46, g)); p = mix(p, uPD, smoothstep(0.53, 0.57, g) * (1.0 - smoothstep(0.60, 0.66, g)) * 0.9); p = mix(p, uPB, smoothstep(0.72, 0.78, g) * (1.0 - smoothstep(0.82, 0.90, g)) * 0.7); p = mix(p, uPA, smoothstep(0.88, 1.0, g)); p *= 0.90 + 0.20 * n2;
      float ln = dot(P, uSunB), day = smoothstep(-0.22, 0.75, ln), s = -dot(P, uRN) / (abs(dot(uSunB, uRN)) < 1e-3 ? 1e-3 : dot(uSunB, uRN)); if (s > 0.0) day *= 1.0 - 0.55 * ringA(length(P + uSunB * s)); float rim = pow(1.0 - nz, 3.0);
      p = mix(mix(clear, p, 0.16) * 0.92, p * 1.04, day); p = mix(p, uAir, rim * (0.18 + 0.62 * day)); c = mix(c, p, ball); if (ra > 0.0 && tr <= t0) c = mix(c, rc, ra * ball); }
    // two suns side by side, each with its own halo
    if (uTwo > 0.0) for (int k = 0; k < 2; k++) { float a = acos(clamp(dot(d, uSu[k].xyz), -1.0, 1.0)) / uSu[k].w, o = max(a - 1.0, 0.0); c += uSuH[k] * (0.50 * exp(-o * 1.1) + 0.17 * exp(-o * 0.26)); c = mix(c, uSuC[k] * (1.14 - 0.20 * a * a), 1.0 - smoothstep(0.95, 1.04, a)); }
    // the mist: everything far sinks into it, below it is a slow sea of soft cloud
    c = mix(c, hor, exp(-max(e + 0.01, 0.0) * 17.0) * 0.85);
    if (e < 0.03) { float dn1 = max(-e, 0.0); vec2 q = d.xz / (0.07 + dn1); float n = texture2D(tGrain, q * 0.055 + uTime * 0.0011).g * 0.60 + texture2D(tGrain, q * 0.142 - uTime * 0.0016).g * 0.28 + texture2D(tGrain, q * 0.36 + uTime * 0.0021).g * 0.12, n2 = texture2D(tGrain, q * 0.055 + uTime * 0.0011 + 0.012).g * 0.60 + texture2D(tGrain, q * 0.142 - uTime * 0.0016 + 0.02).g * 0.40;
      vec3 deep = mix(hor, mix(uMid, uTop, 0.35), smoothstep(0.02, 0.75, dn1)), puff = mix(mix(hor, uMid, 0.18), uLow, smoothstep(-0.05, 0.07, n - n2 + 0.02)); c = mix(c, mix(deep, puff, smoothstep(0.47, 0.64, n) * (0.90 - 0.35 * smoothstep(0.3, 1.0, dn1))), smoothstep(0.03, -0.05, e)); }
    gl_FragColor = vec4(min(c, vec3(0.94)), 1.0);
    #include <colorspace_fragment>
    gl_FragColor.rgb += (h21(gl_FragCoord.xy) - 0.5) / 255.0;
  }`;

// degrees (to the right of straight ahead = -z, high) -> a direction
const dir = (az, el) => { const a = az * PI / 180, h = el * PI / 180; return V3(Math.sin(a) * Math.cos(h), Math.sin(h), -Math.cos(a) * Math.cos(h)); };
export function makeDay(E, { low = false } = {}) {
  const c0 = () => ({ value: C3(0) }), SU = { uTop: c0(), uMid: c0(), uHor: c0(), uLow: c0(), uPA: c0(), uPB: c0(), uPC: c0(), uPD: c0(), uAir: c0(), uRA: c0(), uRB: c0(), uBig: { value: V3() }, uRN: { value: V3(0, 1, 0) }, uSunB: { value: V3() }, uMoon: { value: [new THREE.Vector4(), new THREE.Vector4()] }, uMoonC: { value: [C3(0), C3(0)] }, uRg: { value: new THREE.Vector2(1.3, 2.2) }, uRad: { value: 0.4 }, uStar: { value: 1 }, uTwo: { value: 0 }, uLeft: { value: new THREE.Vector2(1, 0) }, uSu: { value: [new THREE.Vector4(0, 1, 0, 1), new THREE.Vector4(0, 1, 0, 1)] }, uSuC: { value: [C3(0), C3(0)] }, uSuH: { value: [C3(0), C3(0)] }, uSide: { value: [C3(0), C3(0)] }, uTime: LIGHT.uTime, tGrain: LIGHT.tGrain };
  if (!LIGHT.tGrain.value) LIGHT.tGrain.value = grain();
  const sky = new THREE.Mesh(new THREE.SphereGeometry(100, 16, 10), new THREE.ShaderMaterial({ uniforms: SU, side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 vD; void main() { vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.0); gl_Position = p.xyww; }', fragmentShader: SKY })); sky.renderOrder = -998; sky.frustumCulled = false; sky.userData.noCast = true; sky.name = 'futureSky';
  let duo = null, zip = {}; const haze = C3(0), DAY = { sky, low, name: '', get def() { return PLANETS[DAY.name]; },
    open(name = 'diner', o = {}) {
      const p = { ...(PLANETS[name] || PLANETS.diner), ...o }, [t, m, h, l] = p.sky, U = o.turn || 0; DAY.name = name; SU.uTop.value.set(t); SU.uMid.value.set(m); SU.uHor.value.set(h); SU.uLow.value.set(l); SU.uStar.value = p.stars ?? 1;
      const D = dir(U - p.sun[2], p.sun[3]), B = p.big ? (o.planet ? { ...p.big, at: o.planet } : p.big) : { at: [0, -90], r: 0.02, tones: [0, 0, 0, 0], air: 0, ring: [1.3, 1.4, 0, 0], tilt: [0, 0] }, K = C3(p.sun[0]); LIGHT.uSunD.value.copy(D); LIGHT.uSX.value.set(D.z, 0, -D.x).normalize(); LIGHT.uSY.value.crossVectors(D, LIGHT.uSX.value).normalize(); LIGHT.uLampD.value.set(-D.x, 0, -D.z).normalize();
      LIGHT.uSunC.value.copy(K).multiplyScalar(p.sun[1] * 0.50); LIGHT.uSkyL.value.set(p.shade[0]).multiplyScalar(0.58); LIGHT.uGndL.value.set(p.shade[1]).multiplyScalar(0.50); LIGHT.uBox.value.copy(K).multiplyScalar(p.sun[1] * 3.4); LIGHT.uStrip.value.set(h).multiplyScalar(2.0);
      LIGHT.uPicS.value.set(m).lerp(C3(t), 0.35).multiplyScalar(1.1); LIGHT.uPicH.value.set(h).multiplyScalar(1.25); LIGHT.uPicG.value.set(p.ground).multiplyScalar(0.42);
      const q = dir(U + B.at[0], B.at[1]), z = q.clone().negate(), x = V3(0, 1, 0).cross(z).normalize(), y = z.clone().cross(x), rad = B.r * PI / 180; SU.uBig.value.copy(q); SU.uRad.value = rad; LIGHT.uPlD.value.copy(q); LIGHT.uPlQ.value.set(Math.cos(rad), rad); LIGHT.uPlC.value.set(B.tones[2]).multiplyScalar(0.85); if (!p.big) LIGHT.uPlQ.value.x = 9;
      SU.uRN.value.copy(y).applyAxisAngle(x, B.tilt[1]).applyAxisAngle(z, B.tilt[0]).normalize(); SU.uSunB.value.copy(D).addScaledVector(z, 0.35).normalize(); [SU.uPA, SU.uPB, SU.uPC, SU.uPD].forEach((u, i) => u.value.set(B.tones[i])); SU.uAir.value.set(B.air); SU.uRg.value.set(B.ring[0], B.ring[1]); SU.uRA.value.set(B.ring[2]); SU.uRB.value.set(B.ring[3]);
      for (const v of SU.uMoon.value) v.set(0, -1, 0, 0); (p.moons || []).slice(0, 2).forEach(([a, e, r, c], i) => { const v = dir(U + a, e); SU.uMoon.value[i].set(v.x, v.y, v.z, r * PI / 180); SU.uMoonC.value[i].set(c); });
      SU.uTwo.value = p.suns ? 1 : 0; if (p.suns) p.suns.forEach(([a, e, r, c, g], i) => { const v = dir(U + a, e); SU.uSu.value[i].set(v.x, v.y, v.z, r * PI / 180); SU.uSuC.value[i].set(c); SU.uSuH.value[i].set(g); SU.uSide.value[i].set(p.side[i]); LIGHT.uDuoH.value[i].set(p.side[i]); });
      { const f = dir(U, 0); duo = p.duo || null; SU.uLeft.value.set(f.z, -f.x); zip = { x: o.zip || 0, z: 0, soft: duo ? duo.soft : 1, k: 1 }; DAY.zip(); }
      haze.set(h); if (E.scene.fog) { E.scene.fog.near = p.fog[0]; E.scene.fog.far = p.fog[1]; E.scene.fog.color.copy(haze); } E.fogColor = haze.getHex(); if (E.sunDir) E.sunDir.copy(D); if (E.sun && E.sun.shadow) { const Sh = E.sun.shadow, px = (Sh.camera.right - Sh.camera.left) / (Sh.mapSize.x || 1024); Sh.bias = -0.00015; Sh.normalBias = Math.max(0.012, px * 0.8); Sh.radius = 3; }   /* (as big as one point of the shadow picture: a wide place needs more, else round things get a comb of stripes) */ if (sky.parent !== E.scene) E.scene.add(sky);
      // the old moods of the sports games are switched off: no painted sky, no picture of the sky for reflections, a plain picture finish
      if (E.moodc && !E.moodc.future) { const old = E.moodc; if (old.mesh) old.mesh.removeFromParent(); if (E.scene.environment) { E.scene.environment.dispose(); E.scene.environment = null; } E.moodc = { future: true, name: 'future', get fog() { return haze; }, def: null, to() {}, update: () => false }; }
      E.scene.traverse((s) => { if (s.name === 'toySky') s.visible = false; }); if (E.post && E.post.setGrade) E.post.setGrade({ sat: 1.03, warm: 0, gold: 0, vig: 0.28, con: 0, glow: 0.6, blur: 0 }); return DAY; },
    update(dt, who) { LIGHT.uTime.value += dt; if (who) for (let i = 0; i < 2; i++) { const p = who[i], v = LIGHT.uWho.value[i]; if (p) v.set(p.x, p.y, p.z, 1); else v.w = 0; } },
    // two lights side by side: where the line is, how soft, how strong
    zip(o = {}) { Object.assign(zip, o); const L = SU.uLeft.value, k = zip.k; LIGHT.uDuo.value.set(L.x, L.y, L.x * zip.x + L.y * zip.z, duo && k > 0.001 ? 1 / Math.max(0.05, zip.soft) : 0); if (duo) [duo.hot, duo.cold].forEach((t, i) => { LIGHT.uDuoS.value[i].setRGB(...t[0].map((v) => 1 + (v - 1) * k)); LIGHT.uDuoL.value[i].setRGB(...t[1].map((v) => 1 + (v - 1) * k)); }); return DAY; },
    close() { LIGHT.uDuo.value.w = 0; sky.removeFromParent(); } };
  return DAY;
}

// ---------- the tiles of all planets
export function roundRect(w, d, r, n = 5) {   // points and outward directions, going round
  const P = []; r = Math.min(r, w / 2, d / 2);
  for (const [sx, sz, a0] of [[1, 1, 0], [-1, 1, PI / 2], [-1, -1, PI], [1, -1, PI * 1.5]]) for (let i = 0; i <= n; i++) { const a = a0 + i / n * PI / 2, c = Math.cos(a), s = Math.sin(a); P.push([sx * (w / 2 - r) + c * r, sz * (d / 2 - r) + s * r, c, s]); }
  return P;
}
// a shape that goes round a rounded rectangle: S = pieces from the middle of the top outwards and down, each { a: [inset, y], b: [inset, y], k, color, n: [[out, up], [out, up]] for a soft edge }; top, foot = { y, inset, k, color }
export function sweepGeo(w, d, r, n, S, { top = null, foot = null, lips = true } = {}) {
  const O = roundRect(w, d, r, n), N = O.length, P = [], M = [], K = [], C = [], I = [], c = C3(0);
  const ring = ([ins, y], [out, up], k, col) => { c.set(col); for (const [x, z, a, b] of O) { P.push(x - a * ins, y, z - b * ins); M.push(a * out, up, b * out); K.push(k); C.push(c.r, c.g, c.b); } };
  const cap = (o, up) => { const m = P.length / 3, k = kindOf(o.k); c.set(o.color); P.push(0, o.y, 0); M.push(0, up, 0); K.push(k); C.push(c.r, c.g, c.b); ring([o.inset || 0, o.y], [0, up], k, o.color); for (let i = 0; i < N; i++) up > 0 ? I.push(m, m + 1 + (i + 1) % N, m + 1 + i) : I.push(m, m + 1 + i, m + 1 + (i + 1) % N); };
  if (top) cap(top, 1);
  // (lips: where the next piece begins further out than the last one ended, the step between them gets a lid; you look at things from above)
  if (lips) { const A = []; for (const s of S) { const q = A[A.length - 1]; if (q && s.a[0] < q.b[0] - 0.004) A.push({ a: q.b, b: s.a, k: s.k, color: s.color }); A.push(s); } S = A; }
  for (const s of S) { const a = P.length / 3, to = s.a[0] - s.b[0], ty = s.b[1] - s.a[1], l = Math.hypot(to, ty) || 1, f = [-ty / l, to / l], k = kindOf(s.k); ring(s.a, s.n ? s.n[0] : f, k, s.color); ring(s.b, s.n ? s.n[1] : f, k, s.color); for (let i = 0; i < N; i++) { const j = (i + 1) % N; I.push(a + N + i, a + i, a + N + j, a + N + j, a + i, a + j); } }
  if (foot) cap(foot, -1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(M, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(C, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 1)); g.setIndex(I); g.computeBoundingSphere(); return g;
}
export function tileGeo(w, d, { low = false, shell = PEARL } = {}) {   // its top is y = 0, it is 0.5 m thick
  const q = 0.7071, S = [
    { a: [0.160, 0], b: [0.150, -0.012], k: 'dark', color: SMOKE }, { a: [0.150, -0.012], b: [0.078, -0.012], k: 'line', color: 0xffffff, n: [[0, 1], [0, 1]] },
    { a: [0.075, -0.004], b: [0.022, -0.022], k: 'shell', color: shell, n: [[0.12, 0.99], [q, q]] }, { a: [0.022, -0.022], b: [0, -0.075], k: 'shell', color: shell, n: [[q, q], [1, 0.05]] }, { a: [0, -0.075], b: [0.004, -0.235], k: 'shell', color: shell },
    { a: [0.03, -0.235], b: [0.05, -0.275], k: 'dark', color: SMOKE }, { a: [0.022, -0.275], b: [0.05, -0.40], k: 'accent', color: 0xffffff, n: [[1, 0.1], [0.86, -0.5]] }, { a: [0.05, -0.40], b: [0.30, -0.5], k: 'dark', color: SMOKE }];
  return sweepGeo(w, d, Math.min(0.42, Math.min(w, d) * 0.30), low ? 3 : 4, S, { top: { y: 0, inset: 0.160, k: 'top', color: shell }, foot: { y: -0.5, inset: 0.30, k: 'dark', color: SMOKE }, lips: false });
}
export function makeTiles({ low = false, accent = RED, shell = PEARL, cast = true } = {}) {
  const L = new Map(), root = new THREE.Group(), all = [], m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = V3(0, 1, 0), one = V3(1, 1, 1), p = V3(), c = C3(0); root.name = 'tiles';
  const T = { root, all, front: -99,
    add(o) { const w = o.w ?? 2, d = o.d ?? w, k = w + 'x' + d; if (!L.has(k)) L.set(k, []); const h = { ...o, y: o.y ?? 0, w, d, way: o.way ?? -1, yaw: o.yaw || 0, i: L.get(k).length, k, mesh: null, move(x, y, z, yaw = h.yaw) { h.x = x; h.y = y; h.z = z; h.yaw = yaw; if (h.mesh) { h.mesh.setMatrixAt(h.i, m4.compose(p.set(x, y, z), q.setFromAxisAngle(Y, yaw), one)); h.mesh.instanceMatrix.needsUpdate = true; } } }; L.get(k).push(h); all.push(h); return h; },
    done() { for (const [, A] of L) { const g = tileGeo(A[0].w, A[0].d, { low, shell }), n = A.length, aT = new Float32Array(n * 4), aC = new Float32Array(n * 3), mesh = new THREE.InstancedMesh(g, material('shell', { mixed: true, tile: true, vertexColors: true }), n); A.forEach((h, i) => { aT.set([h.w, h.d, h.way, 0], i * 4); c.set(h.color ?? accent).toArray(aC, i * 3); h.mesh = mesh; h.move(h.x || 0, h.y, h.z || 0); }); g.setAttribute('aT', new THREE.InstancedBufferAttribute(aT, 4)); g.setAttribute('aAcc', new THREE.InstancedBufferAttribute(aC, 3)); mesh.castShadow = cast; mesh.receiveShadow = true; mesh.frustumCulled = false; mesh.name = 'tiles_' + A[0].k; root.add(mesh); } return root; },
    // which tile is a place on? (the way ahead starts at the furthest of the two)
    at(x, y, z) { for (const h of all) { const dx = x - h.x, dz = z - h.z, cs = Math.cos(h.yaw), sn = Math.sin(h.yaw), u = dx * cs - dz * sn, v = dx * sn + dz * cs; if (Math.abs(u) <= h.w / 2 && Math.abs(v) <= h.d / 2 && Math.abs(y - h.y) < 0.6) return h; } return null; },
    update(who) { let best = -99; for (const w of who) { const h = w && T.at(w.x, w.y, w.z); if (h && h.way > best) best = h.way; } if (best > -90) LIGHT.uCur.value = T.front = best; },
    dispose() { root.traverse((o) => { if (o.isMesh) { o.geometry.dispose(); if (o.dispose) o.dispose(); } }); root.removeFromParent(); } };
  return T;
}

// ---------- things that already have materials
export function dress(root, o = {}) {   // a figure of the toy kit -> this look; private materials, so one figure can be hidden alone
  const M = new Map(), one = (m) => { const kind = m && m.userData && m.userData.toy; if (!kind || m.name.startsWith('Future')) return m; if (M.has(m.uuid)) return M.get(m.uuid); const k = { glow: 'glow', cloth: 'cloth', glass: 'glass', metal: 'metal', shiny: 'colour' }[kind] || 'soft';
    const n = material(k, { color: m.color ? m.color.getHex() : null, map: m.map, vertexColors: m.vertexColors, side: m.side, alphaTest: m.alphaTest, transparent: m.transparent, opacity: m.opacity, keep: o.keep ?? 1, self: k === 'glow' ? undefined : o.self, own: true }); M.set(m.uuid, n); return n; };
  root.traverse((q) => { if (q.isMesh) q.material = Array.isArray(q.material) ? q.material.map(one) : one(q.material); }); return root;
}
const FNAME = { shell: ['shell'], colour: ['colour'], color: ['colour'], dark: ['dark'], metal: ['metal'], glow: ['glow'], matt: ['matt'], glass: ['glass'], use: ['glow', USE], way: ['glow', WAY], care: ['glow', CARE] };
// what a material of a model means here: [kind, colour]. Names: F_Shell or plain shell, both work. The colour = the material's x what is painted into the corners (white materials with painted corners and coloured ones with grey corners both work)
//   o.colour = the planet's strong colour for F_Colour, o.colours = { 1: …, 2: …, 3: … } for F_Colour-1, -2, -3 (the doors), o.ground = for F_Matt. A white material stays as it is painted
export function meaning(m, o = {}) { const f = /^(?:F_)?([A-Za-z]+)(?:-(\d+))?/.exec(m.name || '') || ['', 'matt'], [kind, c] = FNAME[f[1].toLowerCase()] || ['matt'], own = f[2] ? o.colours && o.colours[f[2]] : kind === 'colour' ? o.colour : kind === 'matt' ? o.ground : null, hex = m.color ? m.color.getHex() : 0xffffff; return [kind, c ?? (own != null && hex !== 0xffffff ? own : hex), c != null]; }
export function fit(root, o = {}) {   // a Blender model with materials named F_Shell, F_Colour … (userData.sh = 1 tells the engine's sweep in sports/look.js, which turns the shadow of every new mesh on, to leave it as it is set here); o.one = one drawing for every node (its names, places, turns and shapes stay; o.plain = names of nodes that keep their own meshes, for pictures)
  if (o.one) return oneMesh(root, o);
  root.traverse((q) => { if (!q.isMesh) return; const [k, c, light] = meaning(q.material, o); q.material = material(k, { color: c, vertexColors: !!q.geometry.attributes.color && !light }); q.castShadow = o.cast ?? (k !== 'glow' && k !== 'glass'); q.receiveShadow = true; q.userData.sh = 1; }); return root;
}
// several meshes -> one shape with the number of the material in every corner. kind(name of the kind, height, up) can change the number
export function join(A, inv, o = {}) {
  const nv = A.reduce((a, m) => a + m.geometry.attributes.position.count, 0), P = new Float32Array(nv * 3), N = new Float32Array(nv * 3), C = new Float32Array(nv * 3), K = new Float32Array(nv), I = [], v = V3(), col = C3(0), shapes = {}; let a = 0;
  for (const m of A) { const g = m.geometry, p = g.attributes.position, n = g.attributes.normal, [kn, hex, light] = meaning(m.material, o), c = light ? null : g.attributes.color, T = new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld), R = new THREE.Matrix3().getNormalMatrix(T), D = new THREE.Matrix3().setFromMatrix4(T), turned = T.determinant() < 0, bk = kindOf(kn); col.set(hex); if (o.white && o.white === kn) col.set(0xffffff);
    for (let i = 0; i < p.count; i++) { const j = a + i, r = c ? c.getX(i) : 1, u = c ? c.getY(i) : 1, b = c ? c.getZ(i) : 1; v.fromBufferAttribute(n, i).applyMatrix3(R).normalize().toArray(N, j * 3); const up = v.y; v.fromBufferAttribute(p, i).applyMatrix4(T).toArray(P, j * 3); C[j * 3] = col.r * r; C[j * 3 + 1] = col.g * u; C[j * 3 + 2] = col.b * b; K[j] = o.kind ? kindOf(o.kind(kn, v.y, up) || kn) : bk; }
    const M = g.morphAttributes.position; if (M) M.forEach((t, x) => { const name = Object.keys(m.morphTargetDictionary || {}).find((k) => m.morphTargetDictionary[k] === x) || String(x), S = shapes[name] = shapes[name] || new Float32Array(nv * 3); for (let i = 0; i < t.count; i++) { v.fromBufferAttribute(t, i); if (!g.morphTargetsRelative) v.sub(new THREE.Vector3().fromBufferAttribute(p, i)); v.applyMatrix3(D).toArray(S, (a + i) * 3); } });
    const x = g.index, q = x ? x.count : p.count, at = (i) => a + (x ? x.getX(i) : i); for (let i = 0; i < q; i += 3) turned ? I.push(at(i), at(i + 2), at(i + 1)) : I.push(at(i), at(i + 1), at(i + 2)); a += p.count; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); g.setAttribute('color', new THREE.BufferAttribute(C, 3)); g.setAttribute('aK', new THREE.BufferAttribute(K, 1)); g.setIndex(I);
  const S = Object.entries(shapes); if (S.length) { g.morphTargetsRelative = true; g.morphAttributes.position = S.map(([name, d]) => { const t = new THREE.BufferAttribute(d, 3); t.name = name; return t; }); }
  g.computeBoundingBox(); g.computeBoundingSphere(); return g;
}
// one drawing for every node (after an idea of Blender D). Glass stays its own drawing
function oneMesh(root, o = {}) {
  const cast = o.cast ?? true, bare = (q) => !q.name || /^mesh_/.test(q.name), todo = [], kd = (m) => meaning(m.material)[0]; root.updateMatrixWorld(true); root.traverse((q) => { if (q === root || !bare(q)) todo.push(q); });
  for (const node of todo) {
    const L = [], out = [], inv = node.matrixWorld.clone().invert(); (function down(q) { for (const c of q.children) if (bare(c)) { if (c.isMesh) L.push(c); down(c); } })(node); if (node.isMesh) L.push(node); if (!L.length) continue;
    if (o.plain && o.plain.test(node.name)) { for (const m of L) { const [k, c, light] = meaning(m.material, o); m.material = material(k, { color: c, vertexColors: !!m.geometry.attributes.color && !light }); m.receiveShadow = true; m.castShadow = false; m.userData.sh = 1; } continue; }
    for (const glass of [false, true]) { const A = L.filter((m) => (kd(m) === 'glass') === glass); if (!A.length) continue; const m = new THREE.Mesh(join(A, inv, o), glass ? material('glass', { vertexColors: true }) : material('shell', { mixed: true, vertexColors: true, glow: 1.45 })); m.castShadow = cast && !glass && !A.every((q) => kd(q) === 'glow'); m.receiveShadow = !glass; m.userData.sh = 1; out.push(m); }
    for (const m of L) if (m !== node) m.removeFromParent();
    if (!node.isMesh) node.add(...out); else { const h = new THREE.Group(), up = node.parent; h.name = node.name; h.position.copy(node.position); h.quaternion.copy(node.quaternion); h.scale.copy(node.scale); h.userData = node.userData; for (const c of [...node.children]) h.add(c); h.add(...out); if (up) { up.add(h); node.removeFromParent(); } else root = h; }
  }
  root.traverse((q) => { for (const c of [...q.children]) if (bare(c) && !c.isMesh && !c.children.length) c.removeFromParent(); }); return root;
}

// ---------- screens: clear glass with a soft edge of light, round clear letters, big buttons that press in. The words of a task stay dark on light
// is the picture too full? (figs.js counts its triangles after every picture: E.full.) Everything with a near and a far form asks here and takes the far one earlier until there is room again
export const full = () => !!(typeof window !== 'undefined' && window.TT && window.TT.E && window.TT.E.full);
export const CSS = `
.ft-glass { color: #1c2350; background: linear-gradient(180deg, rgba(255,255,255,.94), rgba(236,243,255,.88)); border: 2px solid rgba(255,255,255,.95); border-radius: 26px; box-shadow: 0 0 0 5px rgba(150,190,255,.30), 0 0 34px rgba(140,190,255,.45), 0 14px 34px rgba(24,20,90,.30), inset 0 2px 0 #fff, inset 0 -10px 24px rgba(120,150,255,.16); }
.ft-smoke { color: #f4f7ff; background: linear-gradient(180deg, rgba(38,44,96,.82), rgba(22,24,64,.86)); border: 1.5px solid rgba(170,200,255,.55); border-radius: 22px; box-shadow: 0 0 0 4px rgba(20,18,70,.18), 0 10px 26px rgba(16,12,70,.32), inset 0 1.5px 0 rgba(255,255,255,.35); }
.ft-btn { color: #3a1c00; border: 0; border-radius: 22px; background: linear-gradient(180deg, #ffe27a, #ffc21f 58%, #ffae12); box-shadow: 0 7px 0 #c9760a, 0 14px 22px rgba(24,20,90,.30), inset 0 2.5px 0 rgba(255,255,255,.75), inset 0 -6px 12px rgba(255,120,0,.22); cursor: pointer; transition: transform .07s, box-shadow .07s; } .ft-btn:active { transform: translateY(6px); box-shadow: 0 1px 0 #c9760a, 0 4px 8px rgba(24,20,90,.30), inset 0 3px 8px rgba(160,70,0,.35); }
.ft-btn.use { color: #00333a; background: linear-gradient(180deg, #a6fff4, #19f0dc 58%, #0fd4c6); box-shadow: 0 7px 0 #0a8f93, 0 14px 22px rgba(24,20,90,.30), inset 0 2.5px 0 rgba(255,255,255,.8); } .ft-btn.use:active { box-shadow: 0 1px 0 #0a8f93, 0 4px 8px rgba(24,20,90,.3), inset 0 3px 8px rgba(0,90,90,.35); }`;
