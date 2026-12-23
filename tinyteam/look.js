// TINY TEAM · the look, in ONE place (23 Dec 2026, Coder 3): it is night in the giant house and everything in it has quietly come alive. Every colour, material, lamp and glow of the game comes from here;
// the light of the rooms is the table in rooms.js. Rules: MAGIC.md (dark warm rooms, pools of golden light, matt wood, cloth, paper, wax, brass; never plastic, never a white highlight).
//
// MATERIALS     material(kind, o)       the same call as toyMaterial(kind, o) of the toy kit, so a file only changes its import line. Kinds: matt wood cloth paper stone brass wax glow lampglass glass
//                                       (the toy kit's names work too: plastic shiny rubber -> matt, metal -> brass). { mixed: true } = the geometry says for every corner what it is made of (attribute aK, see KIND; clay.js does it)
//                                       { pure: 1 } = a colour that is a WORD in a task ("the yellow car"): the lamps give it light but not their orange, the haze covers it less, so yellow is yellow in the finished picture. part(name, { color: 'yellow' }) does it by itself; measured with tests/colours.js
//               floorMaterial({ kind: 'boards' | 'tiles' | 'slabs' | 'grass', size: [w, l], color, color2, line })   a whole floor from one rectangle; its pattern is worked out in the shader (no triangles)
//               paint(geometry, color)   light above, dark below · tint(color) = every painted colour passes here once
// LIGHT         const MAG = makeMagic(E, { area: { x, z, w, d, y }, low });     area = the floor its lamps can light, in metres (its corner x, z and its size); y = the height of the floor; dip: 0.2 = the pink edge of the sky lies lower (a lens that looks down); moon = where the moon hangs [x, y, z]
//               MAG.lamp({ x, z, r, color, k, wake })  -> L       a pool of light on everything round it. As many as you like: they cost nothing (one small picture seen from above). wake: 6 = it lights up when somebody comes within 6 m
//               MAG.window({ x, z, w, d, yaw })                   moonlight through a window with cross bars, on the floor and on whatever stands in it
//               MAG.carry(i, { x, y, z, r, color, k })            up to 4 lights that move (0, 1 = the two players, 2, 3 = things)
//               MAG.room('garden', 1.2)                           another room of the table, faded in 1.2 s (the core's E.room only sets the sky's side)
// GLOW          MAG.glow({ x, y, z, size, color, kind })  -> G    a small light picture: kind 'halo' | 'spark' (four points) | 'fly' (a firefly) | 'flame' | 'dust' | 'star' | 'bubble'. All together one drawing
//                                                                 (a glow fades out when the lens is right at it, so none of them can fill the picture)
//               MAG.flies(n, { x, y, z, w, h, d }, color) · MAG.dust(n, box) · MAG.beam({ x, z, w, d, h })     fireflies, dust in the moonlight, a moonbeam
//               MAG.puff(at, { n, color, size, up }) · MAG.trail({ width, color }) -> { add(x, y, z, dt) }        sparks that fly off, a line of light behind a wheel or a foot
//               MAG.who(points)  every frame: where the players are (for wake) · MAG.update(dt)
// A LEVEL       const NIGHT = makeNight(E, { low, fx });  once in the core. G.mag = NIGHT.open({ room: 'kids', area: { x: -20, z: -20, w: 40, d: 180 }, y: 0 }) before build(G) (area = the level's line `area`), NIGHT.update(rdt, G.P) in every picture, NIGHT.close() when the level is cleared
//               dress(object, { keep: 1, self: 1.22 })            an object that already wears materials of the toy kit (a figure, a loaded model) gets the same things in this look. For a figure exactly these numbers: he keeps his colours and stays clear in the dark
// THINGS        lantern(C, { x, y, z, s, MAG }) · candle(C, …) · mushroom(C, …) · string(C, points, { MAG })    shapes for clay.js; with MAG they bring their light with them
// SCREENS       CSS = the look of cards, buttons and pills (dark glass with a thin gold line): classes mg-glass, mg-paper, mg-btn
import * as THREE from '/penalty/lib/three.module.min.js';
import { paint as shade, roundBox } from '/sports/toy/toykit.js?v=4';
import { ROOMS } from './rooms.js?v=3';
export { roundBox, ROOMS };

const C3 = (c) => new THREE.Color(c), cl = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), PI = Math.PI;
export const LOOK = { tint: null };   // (color: THREE.Color) => THREE.Color, or null = as it is written
const Q0 = new THREE.Color(), KEPT = new Map();
export const tint = (c) => { if (!LOOK.tint) return c; const k = typeof c === 'number' ? c : Q0.set(c).getHex(); let r = KEPT.get(k); if (r == null) KEPT.set(k, (r = LOOK.tint(new THREE.Color(k)).getHex())); return r; };
export const paint = (g, color, o) => shade(g, tint(color), o);

// ---------- what things are made of
export const KIND = { matt: 0, wood: 1, cloth: 2, paper: 3, stone: 4, brass: 5, wax: 6, glow: 7, lampglass: 8, glass: 9, boards: 10, tiles: 11, slabs: 12, grass: 13 };
const ALIAS = { plastic: 'matt', shiny: 'matt', rubber: 'matt', pearl: 'wax', metal: 'brass' };
export const kindOf = (k) => KIND[ALIAS[k] || k] ?? 0;

// a small picture of noise that repeats without a seam: red = long streaks (wood), green = soft clouds, blue = fine grain
function grain() {
  const S = 256, d = new Uint8Array(S * S * 4); let a = 20261223; const rnd = () => { a = (a * 16807) % 2147483647; return (a & 0xfffffff) / 0x10000000; };
  const field = (nx, ny) => { const G = Float32Array.from({ length: nx * ny }, rnd), g = (p, q) => G[((q % ny + ny) % ny) * nx + ((p % nx + nx) % nx)]; return (u, v) => { const x = u * nx, y = v * ny, i = Math.floor(x), j = Math.floor(y); let fx = x - i, fy = y - j; fx = fx * fx * (3 - 2 * fx); fy = fy * fy * (3 - 2 * fy); return (g(i, j) * (1 - fx) + g(i + 1, j) * fx) * (1 - fy) + (g(i, j + 1) * (1 - fx) + g(i + 1, j + 1) * fx) * fy; }; };
  const w1 = field(3, 40), w2 = field(6, 110), w3 = field(4, 9), c1 = field(5, 5), c2 = field(11, 11), c3 = field(25, 25), f1 = field(128, 128);
  for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const u = x / S, v = y / S, k = (y * S + x) * 4, bend = (w3(u, v) - 0.5) * 0.06; d[k] = 255 * cl(w1(u, v + bend) * 0.55 + w2(u, v + bend) * 0.45); d[k + 1] = 255 * cl(c1(u, v) * 0.5 + c2(u, v) * 0.32 + c3(u, v) * 0.18); d[k + 2] = 255 * f1(u, v); d[k + 3] = 255; }
  const t = new THREE.DataTexture(d, S, S); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.needsUpdate = true; return t;
}
const black = () => { const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); t.needsUpdate = true; return t; };
const MV = 4;
// the light all materials share (makeMagic writes it)
export const LIGHT = { tGrain: { value: null }, tPool: { value: black() }, uArea: { value: new THREE.Vector4(0, 0, 1, 1) }, uGY: { value: 0 }, uAmbU: { value: C3(0x6a55a0) }, uAmbD: { value: C3(0x4a2c3c) }, uMoon: { value: C3(0x8088c0) }, uEdge: { value: C3(0x8f86d8) }, uGold: { value: C3(0xffc46a) }, uLampC: { value: C3(0xffb45c) }, uShaft: { value: new THREE.Vector2(0, 0) },
  uMv: { value: Array.from({ length: MV }, () => new THREE.Vector4(0, -999, 0, 1)) }, uMvC: { value: Array.from({ length: MV }, () => new THREE.Vector3()) }, uTime: { value: 0 }, uFlick: { value: 1 }, uRaw: { value: 0 }, uExp: { value: 1.35 } };

const FS = `
uniform vec3 diffuse, emissive; uniform float opacity;
uniform sampler2D tGrain, tPool; uniform vec4 uArea, uMv[${MV}]; uniform vec3 uMvC[${MV}], uAmbU, uAmbD, uMoon, uEdge, uGold, uLampC; uniform vec2 uShaft; uniform float uGY, uTime, uFlick, uExp, uKeep, uSelf, uRaw, uPure;
#ifdef MG_FLOOR
  uniform vec4 uFl; uniform vec3 uLine, uCol2;
#endif
varying vec3 vWp, vLp, vLn; varying float vKd;
varying vec3 vViewPosition;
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
float h21(vec2 p) { return fract(sin(dot(mod(p, 289.0), vec2(12.9898, 78.233))) * 43758.5453); }
float line(float d, float w, float f) { return 1.0 - smoothstep(w, w + f, d); }
void main() {
  vec4 diffuseColor = vec4(diffuse, opacity);
  #include <clipping_planes_fragment>
  #include <map_fragment>
  #include <color_fragment>
  #include <alphatest_fragment>
  #include <normal_fragment_begin>
  vec3 base = diffuseColor.rgb, V = normalize(vViewPosition), Nw = normalize(inverseTransformDirection(normal, viewMatrix)); float kd = floor(vKd + 0.5), nv = clamp(dot(normal, V), 0.0, 1.0), sheen = 0.0;
  vec3 col;
  if (kd == 7.0) col = base * uSelf;                                                    // light itself
  else {
    // ---- what it is made of: a pattern on its own colour
    vec3 an = abs(vLn); vec2 uv = an.y > max(an.x, an.z) * 1.02 ? vLp.xz : (an.x > an.z ? vLp.zy : vLp.xy); float cloud = texture2D(tGrain, uv * 0.045).g, metal = 0.0, wax = 0.0;
    #ifdef MG_FLOOR
      vec2 p = vWp.xz, fw = fwidth(p) * 0.9 + 0.012; float g = 0.0, id = 0.0; cloud = texture2D(tGrain, p * 0.013).g; vec2 q;
      if (uFl.x == 10.0) { float r = floor(p.y / uFl.y); q = vec2(p.x + h21(vec2(r, 7.0)) * uFl.z, p.y); vec2 c = floor(q / uFl.zy), e = abs(q - (c + 0.5) * uFl.zy); id = h21(c + 3.0); float far = 1.0 - smoothstep(0.35, 1.6, fw.y);
        float s = texture2D(tGrain, vec2(q.x * 0.022 + id * 7.0, q.y * 0.085 + id * 3.0)).r; base = mix(base, uCol2, id * 0.6); base *= mix(vec3(1.0), vec3(0.56, 0.5, 0.52) + 0.86 * s, 0.95 * far); g = max(line(uFl.y * 0.5 - e.y, 0.05, fw.y), line(uFl.z * 0.5 - e.x, 0.05, fw.x)); }
      else if (uFl.x == 11.0) { q = p + 0.5 * uFl.y; vec2 c = floor(q / uFl.y), o = q - (c + 0.5) * uFl.y, e = abs(o); id = h21(c + 11.0); base = mix(base, uCol2, mod(c.x + c.y, 2.0) * 0.55 + id * 0.3); float m = uFl.y * 0.5 - max(e.x, e.y), f2 = max(fw.x, fw.y); base *= 0.86 + 0.3 * texture2D(tGrain, p * 0.031 + id).g; base *= 0.8 + 0.2 * smoothstep(0.0, 0.9, m); g = line(m, 0.07, f2);
        if (id > 0.62) { float a = atan(o.x, o.y), r = length(o), pet = uFl.y * (0.17 + 0.13 * cos(a * 8.0)); f2 *= 1.2; float s = line(abs(r - pet), 0.05, f2) + line(abs(r - uFl.y * 0.36), 0.05, f2) + line(abs(r - uFl.y * 0.06), 0.03, f2); base = mix(base, uGold * 0.62, clamp(s, 0.0, 1.0) * 0.55); } }
      else if (uFl.x == 12.0) { float r = floor(p.y / uFl.y); q = vec2(p.x + mod(r, 2.0) * uFl.z * 0.5, p.y); vec2 c = floor(q / uFl.zy), e = abs(q - (c + 0.5) * uFl.zy); id = h21(c + 5.0); base = mix(base, uCol2, id * 0.8) * (0.72 + 0.55 * texture2D(tGrain, p * 0.05 + id).g); g = max(line(uFl.y * 0.5 - e.y, 0.09, fw.y), line(uFl.z * 0.5 - e.x, 0.09, fw.x)); }
      else { float a = texture2D(tGrain, p * 0.021).g, b = texture2D(tGrain, p * 0.17 + 0.3).g, s = texture2D(tGrain, p * vec2(0.62, 0.21)).b; base = mix(base, uCol2, smoothstep(0.36, 0.66, a)); base *= 0.7 + 0.34 * b + 0.3 * s * (1.0 - smoothstep(0.1, 0.5, fw.x)); }
      base = mix(base, uLine, g * 0.85);
    #else
      float nearK = 1.0 - smoothstep(26.0, 70.0, length(vViewPosition));
      if (kd == 1.0) { float s = texture2D(tGrain, (an.y < 0.5 ? uv.yx : uv) * vec2(0.05, 0.21) + 0.13).r; base *= mix(1.0, 0.55 + 0.95 * s, 0.85 * nearK); }
      else if (kd == 2.0) { vec2 w = uv * 17.0; float t = sin(w.x) * sin(w.y); base *= 0.92 + 0.22 * (cloud - 0.5) + 0.11 * t * nearK * (1.0 - smoothstep(0.02, 0.09, fwidth(uv.x) + fwidth(uv.y))); sheen = 0.5; }
      else if (kd == 3.0) { base *= 0.86 + 0.26 * cloud + 0.06 * (texture2D(tGrain, uv * 0.6).b - 0.5) * nearK; wax = 0.12; }
      else if (kd == 4.0) base *= 0.66 + 0.6 * cloud + 0.22 * (texture2D(tGrain, uv * 0.35).b - 0.5) * nearK;
      else if (kd == 5.0) { metal = 1.0; base *= 0.84 + 0.32 * cloud; }
      else if (kd == 6.0) wax = 0.5;
      else base *= 0.9 + 0.2 * cloud;
    #endif
    // ---- the light: the dark of the room, the moon through the windows, the lamps, what is carried
    float up = vWp.y - uGY; vec3 L = mix(uAmbD, uAmbU, 0.5 + 0.5 * Nw.y) * (0.72 + 0.28 * clamp(up * 0.22 + 0.2, 0.0, 1.0));
    vec2 gu = (vWp.xz - uArea.xy) * uArea.zw, mu = (vWp.xz - uShaft * up - uArea.xy) * uArea.zw;
    #if NUM_DIR_LIGHTS > 0
      float nl = dot(normal, directionalLights[0].direction);
    #else
      float nl = Nw.y;
    #endif
    float msk = texture2D(tPool, mu).a; L += uMoon * smoothstep(-0.1, 0.85, nl) * getShadowMask() * (0.16 + 1.25 * msk);
    vec3 pool = texture2D(tPool, gu + Nw.xz * 2.1 * uArea.zw).rgb * (0.80 + 0.20 * Nw.y) * exp(-max(0.0, up - 2.5) * 0.085) * uFlick;
    L += pool * (1.0 + wax);
    for (int i = 0; i < ${MV}; i++) { vec3 d = uMv[i].xyz - vWp; float r = length(d), a = clamp(1.0 - r / uMv[i].w, 0.0, 1.0); L += uMvC[i] * a * a * (0.30 + 0.70 * clamp(dot(Nw, d / max(r, 0.01)) * 0.6 + 0.4, 0.0, 1.0)); }
    float lum = dot(L, vec3(0.3, 0.5, 0.2)); if (uPure > 0.0) { float b = 1.22 * lum + 0.42 * exp(-2.2 * lum); L = mix(L, b * vec3(1.0, 1.02, 0.94), uPure * 0.94); lum = mix(lum, b, uPure); }          // (a colour word: the light without its own colour, never quite dark)
    if (kd == 8.0) col = (base * (0.55 + 1.25 * nv * nv) + base * 0.4 * pow(1.0 - nv, 2.0)) * uSelf;          // the glass of a lamp: brightest in the middle
    else {
      col = base * L;
      if (metal > 0.5) { vec3 R = reflect(-normalize(cameraPosition - vWp), Nw); float t = smoothstep(-0.25, 0.9, R.y) * 0.6 + 0.4 * smoothstep(0.55, 0.95, abs(R.x * 0.6 + R.z * 0.5) + 0.25); col = base * (L * 0.42 + (uGold * 0.55 + L * 0.7) * t * (0.35 + 0.75 * min(lum, 1.4))); }
      col += base * wax * 0.35 * uLampC * smoothstep(0.0, 1.0, lum);
      float fr = pow(1.0 - nv, 3.0); col += fr * (uEdge * 0.16 * clamp(Nw.y + 0.55, 0.0, 1.0) + L * base * (0.35 + sheen)) * (0.6 + uKeep * 0.8);          // a thin cool edge, never a white spot
      col += base * (uSelf - 1.0);
    }
    if (kd == 9.0) { col = base * (0.25 + L * 0.6) + pow(1.0 - nv, 2.0) * mix(base, uGold, 0.35) * 0.9; diffuseColor.a = clamp(0.10 + 0.75 * pow(1.0 - nv, 1.6), 0.0, 1.0); }
    col *= 1.0 - 0.72 * smoothstep(12.0, 36.0, up) * (1.0 - uKeep);                      // high things are lost in the dark
    col += emissive;
  }
  #ifdef USE_FOG
    { float ff = smoothstep(fogNear, fogFar, vFogDepth) * (1.0 - 0.6 * uKeep) * (1.0 - 0.55 * uPure); if (kd == 7.0 || kd == 8.0) ff *= 0.6; col = mix(col, fogColor, ff); }
  #endif
  col = 1.0 - exp(-max(col, 0.0) * uExp);
  gl_FragColor = vec4(col, diffuseColor.a);
  #include <colorspace_fragment>
  if (uRaw > 0.5) gl_FragColor.rgb = mix(vec3(dot(gl_FragColor.rgb, vec3(0.3, 0.5, 0.2))), gl_FragColor.rgb, 1.1) * mix(vec3(0.81, 0.73, 0.60), vec3(0.93, 0.90, 0.80), uPure) + vec3(0.070, 0.066, 0.130) * (1.0 - 0.6 * uPure);     // Low draws straight to the screen, without the picture finish of High: this puts it back on the same colours
  #include <premultiplied_alpha_fragment>
  #include <dithering_fragment>
}`;
const VHEAD = 'varying vec3 vWp, vLp, vLn; varying float vKd; uniform float uKd, uTime, uSway, uSwayH;\n#ifdef MG_MIX\n  attribute float aK;\n#endif\n';
const VTAIL = `#include <project_vertex>
  { vec4 wq = vec4(transformed, 1.0);
  #ifdef USE_INSTANCING
    wq = instanceMatrix * wq;
  #endif
  vWp = (modelMatrix * wq).xyz; vLp = position; vLn = normal;
  #ifdef MG_MIX
    vKd = aK;
  #else
    vKd = uKd;
  #endif
  }`;
const VSWAY = `#include <begin_vertex>
  if (uSway > 0.0) { float h = clamp(position.y / uSwayH, 0.0, 1.0); transformed.x += sin(uTime * 1.1 + modelMatrix[3].x + position.z * 0.15) * uSway * h * h; transformed.z += cos(uTime * 0.9 + modelMatrix[3].z) * uSway * 0.7 * h * h; }`;
const CACHE = new Map();
// o: color, map, vertexColors, mixed, side, alphaTest, transparent + opacity, keep (1 = stays clear far away), self (how much it shines by itself: 1 = not at all), sway + swayH, own (a private one)
export function material(kind = 'matt', o = {}) {
  if (kind === 'mixed') { kind = 'matt'; o = { ...o, mixed: true }; }   // (the things of parts.js: their geometry carries aK)
  const kd = kindOf(kind), key = o.own ? null : [kd, o.color != null ? C3(tint(o.color)).getHexString() : '', o.map ? o.map.uuid : '', o.vertexColors ? 1 : 0, o.mixed ? 1 : 0, o.side ?? 0, o.alphaTest || 0, o.transparent ? 1 : 0, o.opacity ?? '', o.keep || 0, o.pure || 0, o.self ?? '', o.sway || 0, o.swayH || 0, o.depthWrite ?? ''].join('|');
  if (key && CACHE.has(key)) return CACHE.get(key); if (!LIGHT.tGrain.value) LIGHT.tGrain.value = grain();
  const m = new THREE.MeshLambertMaterial({ color: o.color != null ? tint(o.color) : 0xffffff, map: o.map || null, vertexColors: !!o.vertexColors, side: o.side ?? THREE.FrontSide }); m.name = 'Magic_' + kind; m.defines = {}; m.forceSinglePass = true;
  if (o.mixed) m.defines.MG_MIX = ''; if (o.floor) m.defines.MG_FLOOR = ''; if (kd === 9 || o.transparent) { m.transparent = true; m.opacity = o.opacity ?? 1; m.depthWrite = o.depthWrite ?? kd !== 9; } if (o.alphaTest) m.alphaTest = o.alphaTest;
  const U = { uKd: { value: kd }, uKeep: { value: o.keep || 0 }, uPure: { value: o.pure || 0 }, uSelf: { value: o.self ?? (kd === 7 ? 1.35 : 1) }, uSway: { value: o.sway || 0 }, uSwayH: { value: o.swayH || 1 } }; if (o.floor) Object.assign(U, { uFl: { value: new THREE.Vector4(...o.floor) }, uLine: { value: C3(o.line ?? 0x1a0e14) }, uCol2: { value: C3(o.color2 ?? o.color) } });
  m.userData.toy = kind; m.userData.U = U; m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, LIGHT, U); sh.fragmentShader = FS; sh.vertexShader = VHEAD + sh.vertexShader.replace('#include <begin_vertex>', VSWAY).replace('#include <project_vertex>', VTAIL); }; m.customProgramCacheKey = () => 'magic2';
  if (key) CACHE.set(key, m); return m;
}
export const floorMaterial = (o) => material(o.kind, { color: o.color, color2: o.color2, line: o.line, floor: [KIND[o.kind], o.size[0], o.size[1] || o.size[0], 0], own: true });

// ---------- the sky: three colours, stars that twinkle, thin clouds lit from below, a big soft moon. It goes on under the horizon: the house floats in it
const SKY = `uniform float uRaw; uniform vec3 uTop, uMid, uHor, uMoonD; uniform float uStar, uCloud, uTime, uDip; uniform sampler2D tGrain; varying vec3 vD;
  float h21(vec2 p) { return fract(sin(dot(mod(p, 289.0), vec2(12.9898, 78.233))) * 43758.5453); }
  void main() { vec3 d = normalize(vD); float e = d.y + uDip, a = abs(e + 0.02); vec3 c = mix(uHor, uMid, smoothstep(0.0, 0.19, a)); c = mix(c, uTop, smoothstep(0.12, 0.58, a));
    vec2 q = d.xz / (0.42 + abs(e)); float n = texture2D(tGrain, q * vec2(0.10, 0.17) + uTime * 0.0012).g * 0.62 + texture2D(tGrain, q * vec2(0.23, 0.41) - uTime * 0.002).g * 0.38; c += mix(uHor, uMid, 0.35) * smoothstep(0.50, 0.78, n) * uCloud * 0.55 * (1.0 - smoothstep(0.35, 0.95, a));
    for (int k = 0; k < 2; k++) { float N = k == 0 ? 107.0 : 226.0; vec2 s = vec2(atan(d.x, d.z) / 6.2831853 * N + N, asin(clamp(d.y, -1.0, 1.0)) * (k == 0 ? 17.0 : 36.0) + float(k) * 7.3), i = floor(s); i.x = mod(i.x, N); float h = h21(i); vec2 o = fract(vec2(h * 17.3, h * 53.9)) * 0.4 + 0.3; float r = length(fract(s) - o), tw = 0.6 + 0.4 * sin(uTime * (1.0 + 2.0 * fract(h * 7.0)) + h * 40.0); c += mix(vec3(1.0, 0.86, 0.72), vec3(0.8, 0.86, 1.0), fract(h * 11.0)) * uStar * step(k == 0 ? 0.62 : 0.5, h) * tw * smoothstep(0.05, 0.22, a) * (k == 0 ? 1.0 : 0.65) * (smoothstep(0.085, 0.0, r) + 0.22 * smoothstep(0.3, 0.0, r)); }
    float m = dot(d, uMoonD); c += vec3(1.0, 0.90, 0.80) * (smoothstep(0.9977, 0.9982, m) * (0.62 + 0.55 * texture2D(tGrain, q * 1.3).g) + 0.30 * pow(max(m, 0.0), 160.0) + 0.10 * pow(max(m, 0.0), 14.0)) * step(0.001, uStar);
    gl_FragColor = vec4(1.0 - exp(-c * 1.2), 1.0);
    #include <colorspace_fragment>
    if (uRaw > 0.5) gl_FragColor.rgb = gl_FragColor.rgb * vec3(0.80, 0.71, 0.56) + vec3(0.075, 0.075, 0.130);
  }`;

// ---------- lights as small pictures (additive, one drawing)
const GK = { halo: 0, spark: 1, fly: 2, flame: 3, dust: 4, star: 5, bubble: 6 };
const GV = `attribute vec4 aA, aB, aC; uniform float uTime, uFogN, uFogF; varying vec2 vU; varying vec3 vC; varying float vK;
  void main() { vec3 p = aA.xyz; float s = aA.w, ph = aC.x, am = aC.y, sp = aC.z, k = aB.w, t = uTime * sp, w = 1.0; vU = position.xy * 2.0; vK = k; vec2 q = position.xy;
    if (k < 0.5) w = 0.90 + 0.10 * sin(t * 5.3 + ph * 40.0) * sin(t * 3.1 + ph * 17.0);
    else if (k < 1.5) { w = pow(0.5 + 0.5 * sin(t * 2.1 + ph * 47.0), 3.0); s *= 0.6 + 0.4 * w; }
    else if (k < 2.5) { p += vec3(sin(t * 0.61 + ph * 40.0), 0.55 * sin(t * 0.93 + ph * 23.0), cos(t * 0.53 + ph * 31.0)) * am; w = 0.25 + 0.75 * smoothstep(-0.35, 0.8, sin(t * 1.7 + ph * 60.0)); }
    else if (k < 3.5) { q.y *= 1.0 + 0.10 * sin(t * 11.0 + ph * 9.0); q.x += (q.y + 0.5) * (q.y + 0.5) * 0.10 * sin(t * 7.0 + ph * 30.0); w = 0.93 + 0.07 * sin(t * 13.0 + ph * 50.0); }
    else if (k > 5.5) { p += vec3(sin(t * 0.7 + ph * 40.0) * 0.5, sin(t * 0.5 + ph * 23.0), cos(t * 0.6 + ph * 31.0) * 0.5) * am; q *= 1.0 + 0.025 * sin(t * 4.0 + ph * 30.0) * vec2(1.0, -1.0); }
    else if (k < 4.5) { p.y -= mod(t * 0.35 + ph * am, max(am, 0.01)); p.x += sin(t * 0.4 + ph * 50.0) * 0.7; p.z += cos(t * 0.3 + ph * 70.0) * 0.7; w = 0.5 + 0.5 * sin(t + ph * 90.0); }
    vec4 mv = viewMatrix * vec4(p, 1.0); float dist = -mv.z; mv.xyz += normalize(-mv.xyz) * aC.w; mv.xy += q * s; vC = aB.rgb * w * (1.0 - 0.85 * smoothstep(uFogN, uFogF * 1.15, dist)) * smoothstep(0.3 * aA.w + 0.3, 0.8 * aA.w + 1.0, dist); gl_Position = projectionMatrix * mv; }`;
const GF = `uniform float uRaw; varying vec2 vU; varying vec3 vC; varying float vK;
  void main() { float r = length(vU), a = 0.0; bool fl = vK > 2.5 && vK < 3.5; vec3 c = vC; if (r > 1.0 && !fl) discard; float e = 1.0 - r;
    if (vK < 0.5) { a = e * e; a = a * a * (0.55 + 0.75 * e); }
    else if (vK < 1.5) { vec2 u = abs(vU); a = e * e * (0.035 / (u.x * u.y * 6.0 + 0.035)) + pow(e, 6.0); c = mix(c, vec3(1.0, 0.95, 0.85) * max(c.r, max(c.g, c.b)), 0.35 * pow(e, 3.0)); }
    else if (vK < 2.5) a = 0.32 * e * e + smoothstep(0.80, 0.94, e);
    else if (fl) { vec2 u = vec2(vU.x, vU.y * 0.5 + 0.5); float wd = 0.93 * pow(max(u.y, 0.0) + 0.02, 0.45) * pow(max(1.0 - u.y, 0.0), 0.72); float f = 1.0 - smoothstep(wd * 0.35, wd + 0.001, abs(u.x)), core = 1.0 - smoothstep(0.0, wd * 0.6 + 0.001, abs(u.x) + max(0.0, u.y - 0.45) * 0.55); a = f * 0.85; c = mix(c, vec3(1.0, 0.86, 0.52) * 1.4, core); c = mix(c, vec3(0.35, 0.3, 0.9), (1.0 - smoothstep(0.0, 0.16, u.y)) * 0.5); }
    else if (vK > 5.5) { float rim = smoothstep(0.62, 0.96, r) * (1.0 - smoothstep(0.965, 1.0, r)), gl = 1.0 - smoothstep(0.03, 0.17, length((vU - vec2(-0.42, 0.46)) * vec2(1.0, 1.5))), g2 = 1.0 - smoothstep(0.02, 0.10, length(vU - vec2(0.46, -0.48))); a = 0.75 * rim * rim + 0.05 + 0.75 * gl + 0.3 * g2; c = mix(c, c.brg, 0.5 * smoothstep(-0.6, 0.7, vU.y - vU.x) * rim); }
    else if (vK < 4.5) a = e * e * 0.55;
    else { float an = abs(mod(atan(vU.x, vU.y) + 0.6283185, 1.2566371) - 0.6283185), m = 0.424 * (r * cos(an) - 0.70) + 0.905 * r * sin(an); float s = 1.0 - smoothstep(-0.02, 0.03, m); a = s + 0.35 * e * e; c = mix(c, vec3(1.0, 0.93, 0.7), 0.35 * s * e); }
    gl_FragColor = vec4(c * a, 1.0);
    #include <colorspace_fragment>
    if (uRaw > 0.5) gl_FragColor.rgb *= gl_FragColor.rgb * vec3(0.72, 0.64, 0.48) + 0.08;
  }`;
const PV = 'attribute vec4 aA, aB, aC; uniform vec4 uBox; varying vec2 vU; varying vec4 vB; varying float vY; void main() { vU = position.xy * 2.0; vB = aB; vY = aC.x; vec2 q = position.xy * 2.0 * aA.zw, p = aA.xy + vec2(q.x * cos(aC.y) + q.y * sin(aC.y), -q.x * sin(aC.y) + q.y * cos(aC.y)); gl_Position = vec4((p - uBox.xy) / uBox.zw * 2.0 - 1.0, 0.0, 1.0); }';
const PF = `varying vec2 vU; varying vec4 vB; varying float vY;
  void main() { if (vY < 0.5) { float d = length(vU); if (d > 1.0) discard; float f = 1.0 - d * d; f = f * f / (1.0 + 2.6 * d * d); gl_FragColor = vec4(vB.rgb * vB.a * f, 0.0); }
    else { vec2 u = abs(vU); float e = (1.0 - smoothstep(0.90, 1.0, u.x)) * (1.0 - smoothstep(0.93, 1.0, u.y)), bx = smoothstep(0.022, 0.075, u.x), by = smoothstep(0.014, 0.05, abs(u.y - 0.34)), arch = 1.0 - smoothstep(0.92, 1.0, length(vec2(vU.x, max(0.0, -vU.y - 0.55) * 2.1))); gl_FragColor = vec4(0.0, 0.0, 0.0, e * bx * by * arch * vB.a); } }`;

export function makeMagic(E, { area = { x: -60, z: -60, w: 120, d: 120, y: 0 }, room = 'map', low = false, px = 5, max = 0, dip = 0, moon = [-0.3, 0.32, -0.9] } = {}) {
  const root = new THREE.Group(), N = max || (low ? 420 : 900); root.name = 'magic'; if (!LIGHT.tGrain.value) LIGHT.tGrain.value = grain();
  const seed = (() => { let a = 77; return () => { a = (a * 16807) % 2147483647; return (a & 0xffffff) / 0x1000000; }; })(), c4 = new THREE.Color();
  const aim = () => { const D = E.sunDir; if (D) LIGHT.uShaft.value.set(D.x / Math.max(0.2, D.y), D.z / Math.max(0.2, D.y)); }; aim();
  // the sky
  const SU = { uTop: { value: C3(0) }, uMid: { value: C3(0) }, uHor: { value: C3(0) }, uMoonD: { value: V3(...moon).normalize() }, uStar: { value: 1 }, uCloud: { value: 1 }, uDip: { value: dip }, uTime: LIGHT.uTime, uRaw: LIGHT.uRaw, tGrain: LIGHT.tGrain };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(100, 20, 14), new THREE.ShaderMaterial({ uniforms: SU, side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 vD; void main() { vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.0); gl_Position = p.xyww; }', fragmentShader: SKY })); sky.renderOrder = -998; sky.frustumCulled = false; sky.userData.noCast = true; sky.name = 'magicSky'; root.add(sky);

  // the pools: seen from above, drawn into one small picture whenever a lamp changes
  const inst = (n) => new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4), quad = new THREE.PlaneGeometry(1, 1), LMAX = 200, lamps = [], W = Math.min(1024, Math.round(area.w * px)), H = Math.min(1024, Math.round(area.d * px)), rt = new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false }), psc = new THREE.Scene(), pcam = new THREE.Camera(); let dirty = true;
  const pg = new THREE.InstancedBufferGeometry(), pA = inst(LMAX), pB = inst(LMAX), pC = inst(LMAX); pg.index = quad.index; pg.setAttribute('position', quad.getAttribute('position')); pg.setAttribute('aA', pA); pg.setAttribute('aB', pB); pg.setAttribute('aC', pC);
  const pm = new THREE.Mesh(pg, new THREE.ShaderMaterial({ uniforms: { uBox: { value: new THREE.Vector4(area.x, area.z, area.w, area.d) } }, vertexShader: PV, fragmentShader: PF, depthTest: false, depthWrite: false, transparent: true, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor })); pm.frustumCulled = false; psc.add(pm);
  const use = () => { LIGHT.uArea.value.set(area.x, area.z, 1 / area.w, 1 / area.d); LIGHT.uGY.value = area.y || 0; LIGHT.tPool.value = rt.texture; };
  const draw = () => { dirty = false; lamps.forEach((l, i) => { pA.setXYZW(i, l.x, l.z, l.rx, l.rz); pB.setXYZW(i, l.c.r, l.c.g, l.c.b, l.k * l.on); pC.setXYZW(i, l.win ? 1 : 0, l.yaw, 0, 0); }); pg.instanceCount = lamps.length; pA.needsUpdate = pB.needsUpdate = pC.needsUpdate = true; const R = E.renderer, old = R.getRenderTarget(), a = R.getClearAlpha(); R.getClearColor(c4); R.setClearColor(0, 0); R.setRenderTarget(rt); R.clear(); if (lamps.length) R.render(psc, pcam); R.setRenderTarget(old); R.setClearColor(c4, a); };

  // the glow
  const gg = new THREE.InstancedBufferGeometry(), A = inst(N), B = inst(N), K = inst(N); gg.index = quad.index; gg.setAttribute('position', quad.getAttribute('position')); gg.setAttribute('aA', A); gg.setAttribute('aB', B); gg.setAttribute('aC', K); gg.instanceCount = 0;
  const GU = { uTime: LIGHT.uTime, uRaw: LIGHT.uRaw, uFogN: { value: 40 }, uFogF: { value: 160 } }, gm = new THREE.Mesh(gg, new THREE.ShaderMaterial({ uniforms: GU, vertexShader: GV, fragmentShader: GF, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, fog: false })); gm.frustumCulled = false; gm.userData.noCast = true; gm.renderOrder = 6; gm.name = 'glow'; root.add(gm); let n = 0;
  const write = (i, o) => { A.setXYZW(i, o.x, o.y, o.z, o.size); B.setXYZW(i, o.c.r * o.k, o.c.g * o.k, o.c.b * o.k, GK[o.kind] ?? 0); A.needsUpdate = B.needsUpdate = true; };
  const glow = (o) => { if (n >= N) return { k: 0, set() {}, move() {}, tone() {} }; const i = n++, G = { x: o.x || 0, y: o.y || 0, z: o.z || 0, size: (o.size ?? 2) * (!o.kind || o.kind === 'halo' ? 1.3 : 1), kind: o.kind || 'halo', c: C3(o.color ?? 0xffb45c), k: o.k ?? 1, set(k) { if (k === G.k) return; G.k = k; write(i, G); }, move(x, y, z, s) { G.x = x; G.y = y; G.z = z; if (s != null) G.size = s; write(i, G); }, tone(c) { G.c.set(c); write(i, G); } }; K.setXYZW(i, o.phase ?? seed(), o.amp ?? 1, o.speed ?? 1, o.pull ?? 0); K.needsUpdate = true; gg.instanceCount = n; write(i, G); return G; };

  // sparks that fly off
  const PN = low ? 50 : 120, sparks = Array.from({ length: PN }, () => ({ t: 1, s: 1 })), spG = sparks.map(() => glow({ kind: 'spark', size: 0, k: 0, y: -999, speed: 4 })); let sp = 0;
  // moonbeams: tall see-through sheets, dark at their edges, as wide as the window's picture on the floor
  const beamM = new THREE.MeshBasicMaterial({ vertexColors: true, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false }), beams = [];

  const cur = { name: room }, now = {}, COL = ['sky0', 'sky1', 'sky2', 'haze', 'moonC', 'amb0', 'amb1', 'lamp', 'gold'], NUM = ['stars', 'clouds', 'moon', 'near', 'far'];
  const snap = (nm) => { const r = ROOMS[nm] || ROOMS.map; return { sky0: C3(r.sky[0]), sky1: C3(r.sky[1]), sky2: C3(r.sky[2]), haze: C3(r.haze), moonC: C3(r.sun[0]), amb0: C3(r.amb[0]), amb1: C3(r.amb[1]), lamp: C3(r.lamp), gold: C3(r.gold), stars: r.stars, clouds: r.clouds, moon: r.moon, near: r.fog[0], far: r.fog[1] }; };
  let from = snap(room), to = from, ft = 1, fd = 1;
  const setLight = (t) => { for (const k of COL) now[k] = (now[k] || new THREE.Color()).copy(from[k]).lerp(to[k], t); for (const k of NUM) now[k] = from[k] + (to[k] - from[k]) * t; SU.uTop.value.copy(now.sky0); SU.uMid.value.copy(now.sky1); SU.uHor.value.copy(now.sky2); SU.uStar.value = now.stars; SU.uCloud.value = now.clouds; LIGHT.uAmbU.value.copy(now.amb0).multiplyScalar(0.62); LIGHT.uAmbD.value.copy(now.amb1).multiplyScalar(0.62); LIGHT.uMoon.value.copy(now.moonC).multiplyScalar(now.moon); LIGHT.uEdge.value.copy(now.moonC); LIGHT.uGold.value.copy(now.gold); LIGHT.uLampC.value.copy(now.lamp); GU.uFogN.value = now.near; GU.uFogF.value = now.far; };
  setLight(1); use(); const PL = [];

  const MAG = { root, lamps, sky, low, onWake: null, air: 1, dim: 1, get now() { return now; }, get at() { return cur.name; }, glow, use, get count() { return n; },
    lamp(o) { const r = o.r ?? 8, L = { x: o.x, z: o.z, rx: o.rx ?? r, rz: o.rz ?? r, yaw: o.yaw || 0, c: C3(o.color ?? now.lamp), k: o.k ?? 1, on: o.wake ? 0.12 : 1, wake: o.wake || 0, win: !!o.win, with: o.with || [], base: (o.with || []).map((g) => g.k) }; if (L.wake) L.with.forEach((g, i) => g.set(L.base[i] * 0.2)); if (lamps.length < LMAX) lamps.push(L); dirty = true; return L; },
    window(o) { return MAG.lamp({ x: o.x, z: o.z, rx: (o.w || 14) / 2, rz: (o.d || 24) / 2, yaw: o.yaw || 0, k: o.k ?? 1, win: true }); },
    carry(i, o) { const v = LIGHT.uMv.value[i], c = LIGHT.uMvC.value[i]; if (!o) { c.set(0, 0, 0); return; } v.set(o.x, o.y, o.z, o.r ?? 7); c4.set(o.color ?? now.lamp); c.set(c4.r, c4.g, c4.b).multiplyScalar(o.k ?? 1); },
    room(nm, secs = 1.2) { if (nm === cur.name || !ROOMS[nm]) return; const mid = {}; for (const k of COL) mid[k] = now[k].clone(); for (const k of NUM) mid[k] = now[k]; from = mid; to = snap(nm); cur.name = nm; ft = 0; fd = Math.max(0.01, secs); },
    flies(m, b, color, o = {}) { for (let i = 0; i < (low ? Math.ceil(m * 0.6) : m); i++) glow({ kind: 'fly', x: b.x + (seed() - 0.5) * b.w, y: b.y + seed() * b.h, z: b.z + (seed() - 0.5) * b.d, size: (o.size ?? 0.9) * (0.7 + seed() * 0.6), color: color ?? 0xffd070, amp: o.amp ?? 1.8, speed: 0.6 + seed() * 0.7, k: o.k ?? 1 }); },
    dust(m, b, color, o = {}) { if (low) return; for (let i = 0; i < m; i++) glow({ kind: 'dust', x: b.x + (seed() - 0.5) * b.w, y: b.y + b.h, z: b.z + (seed() - 0.5) * b.d, size: 0.16 + seed() * 0.2, color: color ?? 0xb8b4ff, amp: b.h, speed: 0.7 + seed() * 0.6, k: o.k ?? 0.8 }); },
    // o: x, z = the middle of its light on the floor, w, d = its size, h = how high it is drawn, lean = the way to the moon (metres sideways per metre up: [x, z])
    beam(o) { if (low) return null; const P = [], I = [], F = [], c = C3(o.color ?? 0x8f8ce8), h = o.h ?? 26, lx = o.lean ? o.lean[0] : LIGHT.uShaft.value.x, lz = o.lean ? o.lean[1] : LIGHT.uShaft.value.y, sheets = o.sheets ?? 5, cy = Math.cos(o.yaw || 0), sy = Math.sin(o.yaw || 0), y0 = area.y || 0;
      for (let s = 0; s < sheets; s++) { const v = (s + 0.5) / sheets - 0.5; for (let j = 0; j <= 4; j++) for (let i = 0; i <= 6; i++) { const u = i / 6 - 0.5, a = u * o.w, b = v * o.d, y = h * j / 4, f = Math.pow(1 - j / 4, 1.4) * Math.min(1, j * 1.6 + 0.35) * Math.sin((u + 0.5) * PI) * (o.k ?? 0.16) * (0.72 + 0.28 * Math.cos(u * 34)); P.push(o.x + a * cy + b * sy + lx * y, y0 + y, o.z - a * sy + b * cy + lz * y); F.push(c.r * f, c.g * f, c.b * f); if (i < 6 && j < 4) { const k = s * 35 + j * 7 + i; I.push(k, k + 1, k + 7, k + 1, k + 8, k + 7); } } }
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(F, 3)); g.setIndex(I); const m = new THREE.Mesh(g, beamM); m.userData.noCast = true; m.renderOrder = 5; m.name = 'beam'; root.add(m); beams.push(m); return m; },
    puff(at, o = {}) { for (let i = 0; i < (o.n ?? 6); i++) { const j = sp++ % PN, s = sparks[j], a = seed() * 6.28, v = (o.out ?? 2.2) * (0.4 + seed() * 0.8); Object.assign(s, { t: 0, d: (o.secs ?? 0.7) * (0.7 + seed() * 0.6), x: at.x, y: at.y, z: at.z, vx: Math.cos(a) * v, vz: Math.sin(a) * v, vy: (o.up ?? 2.4) * (0.4 + seed()), s: (o.size ?? 1) * (0.6 + seed() * 0.7) }); spG[j].tone(o.color ?? now.gold); } },
    trail(o = {}) { const M = o.n || 34, P = new Float32Array(M * 6), F = new Float32Array(M * 6), I = [], g = new THREE.BufferGeometry(), pts = []; for (let i = 0; i < M - 1; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2); g.setAttribute('position', new THREE.BufferAttribute(P, 3).setUsage(THREE.DynamicDrawUsage)); g.setAttribute('color', new THREE.BufferAttribute(F, 3).setUsage(THREE.DynamicDrawUsage)); g.setIndex(I); g.setDrawRange(0, 0); const m = new THREE.Mesh(g, beamM); m.frustumCulled = false; m.userData.noCast = true; m.renderOrder = 4; m.name = 'trail'; root.add(m); const c = C3(o.color ?? 0xffc46a), w = o.width ?? 0.3, life = o.secs ?? 1.5;
      return { mesh: m, clear() { pts.length = 0; g.setDrawRange(0, 0); }, add(x, y, z, dt, k = 1) { for (const p of pts) p.t += dt; while (pts.length && pts[pts.length - 1].t > life) pts.pop(); const q = pts[0]; if (!q || Math.hypot(q.x - x, q.z - z) > (o.step ?? 0.45)) { pts.unshift({ x, y, z, t: 0, k }); if (pts.length > M) pts.pop(); } const n1 = pts.length;
        for (let i = 0; i < n1; i++) { const p = pts[i], a = pts[Math.max(0, i - 1)], b = pts[Math.min(n1 - 1, i + 1)], dx = a.x - b.x, dz = a.z - b.z, l = Math.hypot(dx, dz) || 1, f = Math.pow(Math.max(0, 1 - p.t / life), 1.6) * p.k * (i < 2 ? i / 2 : 1), ww = w * (0.5 + 0.5 * (1 - p.t / life)); P.set([p.x + dz / l * ww, p.y, p.z - dx / l * ww, p.x - dz / l * ww, p.y, p.z + dx / l * ww], i * 6); F.set([c.r * f, c.g * f, c.b * f, c.r * f, c.g * f, c.b * f], i * 6); }
        g.attributes.position.needsUpdate = g.attributes.color.needsUpdate = true; g.setDrawRange(0, Math.max(0, n1 - 1) * 6); } }; },
    who(list) { PL.length = 0; for (const p of list) if (p) PL.push(p); },
    dirty() { dirty = true; },
    sleep() { for (const L of lamps) if (L.wake) { L.awake = false; L.on = 0.12; L.with.forEach((g, i) => g.set(L.base[i] * 0.2)); } dirty = true; },
    update(dt) {
      LIGHT.uRaw.value = E.post && E.post.GFX.level === 0 ? 1 : 0; LIGHT.uTime.value += dt; const t = LIGHT.uTime.value; LIGHT.uFlick.value = MAG.dim * (1 + 0.028 * Math.sin(t * 7.1) * Math.sin(t * 3.7) + 0.015 * Math.sin(t * 13.3)); if (ft < 1) { ft = Math.min(1, ft + dt / fd); setLight(ft * ft * (3 - 2 * ft)); }
      if (E.scene.fog) { E.scene.fog.near = GU.uFogN.value = now.near * MAG.air; E.scene.fog.far = GU.uFogF.value = now.far * MAG.air; E.scene.fog.color.copy(now.haze); } E.fogColor = now.haze.getHex(); aim();
      for (const L of lamps) if (L.wake) { if (!L.awake) for (const p of PL) if (Math.hypot(p.x - L.x, p.z - L.z) < L.wake) { L.awake = true; if (MAG.onWake) MAG.onWake(L); break; } if (L.awake && L.on < 1) { L.on = Math.min(1, L.on + dt / 0.9); const k = 0.2 + 0.8 * L.on; L.with.forEach((g, i) => g.set(L.base[i] * k)); dirty = true; } }
      sparks.forEach((s, i) => { if (s.t >= 1) return; s.t += dt / s.d; s.vy -= 3.2 * dt; s.x += s.vx * dt; s.y += s.vy * dt; s.z += s.vz * dt; const G = spG[i]; if (s.t >= 1) { G.k = 0; G.move(0, -999, 0, 0); } else { G.k = 1.2 * (1 - s.t * s.t); G.move(s.x, s.y, s.z, s.s); } });
      if (dirty) draw(); },
    dispose() { rt.dispose(); pg.dispose(); gg.dispose(); for (const b of beams) b.geometry.dispose(); root.removeFromParent(); } };
  return MAG;
}

// ---------- for the core: one object that opens and closes the light of a level, and brings a small warm light with each of the two
export function dress(root, o = {}) {   // toy kit materials -> this look (the same kind, picture and corner colours). Private materials, so a figure can be hidden alone
  const M = new Map(), one = (m) => { const kind = m && m.userData && m.userData.toy; if (!kind || m.name.startsWith('Magic')) return m; const key = m.uuid; if (M.has(key)) return M.get(key); const k = kind === 'glow' ? 'glow' : kind === 'cloth' ? 'cloth' : kind === 'glass' ? 'glass' : kind === 'metal' ? (o.keep ? 'matt' : 'brass') : kind === 'wood' ? 'wood' : 'matt';
    const n = material(k, { color: m.color ? m.color.getHex() : null, map: m.map, vertexColors: m.vertexColors, side: m.side, alphaTest: m.alphaTest, transparent: m.transparent, opacity: m.opacity, keep: o.keep || 0, self: k === 'glow' ? undefined : o.self, own: true }); M.set(key, n); return n; };
  root.traverse((q) => { if (q.isMesh) q.material = Array.isArray(q.material) ? q.material.map(one) : one(q.material); }); return root;
}
export function makeNight(E, { low = false, fx = null } = {}) {
  let MAG = null, near = 0; const V = V3(), toySky = (on) => E.scene.traverse((q) => { if (q.name === 'toySky') q.visible = on; }), N = {
    get mag() { return MAG; },
    open(o = {}) { N.close(); const a = o.area || { x: -45, z: -45, w: 90, d: 90 }; MAG = makeMagic(E, { room: o.room || 'kitchen', low, area: { y: o.y || 0, ...a }, px: Math.min(low ? 4 : 8, 1000 / Math.max(a.w, a.d)), max: o.max || (low ? 420 : 800), dip: o.dip ?? 0.1, moon: o.moon }); E.scene.add(MAG.root); toySky(false); near = 0; return MAG; },
    // P = { a: { pos, out }, b: … }: each has a little light round him, and more of it when they stand together
    update(dt, P) { if (!MAG) return; if (P) { const a = P.a, b = P.b, d = a.pos.distanceTo(b.pos), k = d < 5 && !a.out && !b.out ? 1 - d / 5 : 0; near += (k - near) * (1 - Math.exp(-3 * dt)); MAG.carry(0, a.out ? null : { x: a.pos.x, y: a.pos.y + 1.7, z: a.pos.z, r: 4.2 + near * 1.6, color: 0xffc98a, k: 0.5 + near * 0.28 }); MAG.carry(1, b.out ? null : { x: b.pos.x, y: b.pos.y + 1.7, z: b.pos.z, r: 4.2 + near * 1.6, color: 0xb8c8ff, k: 0.42 + near * 0.28 }); MAG.who([a.pos, b.pos]); } MAG.update(dt); },
    close() { if (!MAG) return; for (let i = 0; i < MV; i++) MAG.carry(i, null); MAG.dispose(); MAG = null; toySky(true); } };
  // the toy effects of the core (dust, confetti, a hit) become sparks and small stars of light
  if (fx) { const old = { ...fx }, at = (p, y = 0) => V.set(p.x, p.y + y, p.z), use = (name, f) => { fx[name] = (p, k = 1, n) => { if (!MAG) return old[name] ? old[name](p, k, n) : undefined; f(p, k, n); }; };
    use('dust', (p, k) => MAG.puff(at(p, 0.12), { n: Math.round(3 + 3 * k), size: 0.42 * k + 0.2, up: 1.2, out: 1.4, secs: 0.55, color: MAG.now.gold })); use('hit', (p, k) => MAG.puff(at(p), { n: 9, size: 0.8 * k, up: 2, out: 3.4 })); use('land', (p, k) => MAG.puff(at(p, 0.1), { n: 6, size: 0.6 * k, up: 1.2, out: 2.2 }));
    use('confetti', (p, k, n) => { for (const c of [0xffc864, 0xff9ac0, 0xb89aff]) MAG.puff(at(p), { n: Math.max(3, Math.min(14, Math.round((n || 24) / 3))), size: 0.7 * k + 0.25, up: 5, out: 3 * k + 0.8, secs: 1.3, color: c }); }); use('reward', (p, k) => MAG.puff(at(p), { n: 12, size: 0.9 * k, up: 3.4, out: 2.6, secs: 0.9 })); }
  return N;
}

// ---------- things that carry light. C = clay (clay.js); with { MAG } the light comes with them (at the same place: only for things that stand still)
const spot = (o, y) => ({ x: o.x || 0, y: (o.y || 0) + y * (o.s ?? 1), z: o.z || 0 });
const shine = (o, at, q) => { const M = o.MAG; if (!M) return null; const col = o.light ?? q.light ?? 0xffb45c, s = o.s ?? 1, g = [M.glow({ ...at, size: (q.halo ?? 5) * s, color: col, k: (q.hk ?? 0.55) * (o.k ?? 1), pull: (q.pull ?? 0.8) * s })]; if (q.flame) g.push(M.glow({ ...at, size: q.flame * s, color: 0xff8a2a, kind: 'flame', k: 1.5, pull: 0.12 * s, speed: 0.8 })); return M.lamp({ x: at.x, z: at.z, r: o.r ?? q.r ?? 10, color: col, k: (o.k ?? 1) * (q.k ?? 1.5), wake: o.wake, with: g }); };
export function lantern(C, o = {}) {   // an old brass lantern, 2.6 high
  const c = o.color ?? 0xb07a34; C.in({ x: o.x, y: o.y, z: o.z, yaw: o.yaw, s: o.s }, () => { C.cyl({ r: 0.72, r2: 0.62, h: 0.26, n: 8, color: c, k: 'brass' }); C.turn({ y: 0.26, pts: [[0.46, 0], [0.46, 1.05]], n: 8, color: 0xffc070, grad: 0, k: 'lampglass' }); for (let i = 0; i < 4; i++) { const a = i * PI / 2 + PI / 4; C.box({ x: Math.cos(a) * 0.54, z: Math.sin(a) * 0.54, y: 0.2, w: 0.09, d: 0.09, h: 1.18, hard: 1, color: c, k: 'brass' }); } C.turn({ y: 1.32, pts: [[0.7, 0], [0.62, 0.12], [0.3, 0.42], [0.16, 0.5], [0.16, 0.62], [0, 0.64]], n: 8, color: c, k: 'brass' }); C.add(new THREE.TorusGeometry(0.2, 0.035, 4, 10), { y: 2.12, color: c, k: 'brass' }); });
  return shine(o, spot(o, 0.8), { halo: 6, r: 11, k: 1.55, pull: 2.4 }); }
export function candle(C, o = {}) {   // a candle in a brass dish; h = how tall, w = its radius
  const h = o.h ?? 2.2, w = o.w ?? 0.5, c = o.color ?? 0xf0d9b0; C.in({ x: o.x, y: o.y, z: o.z, yaw: o.yaw, s: o.s }, () => { if (o.dish !== false) C.turn({ pts: [[0, 0], [w * 1.7, 0], [w * 2.3, 0.22], [w * 2.2, 0.3], [w * 1.6, 0.14], [0, 0.14]], n: 12, color: 0xa8752e, k: 'brass' }); C.turn({ y: 0.12, pts: [[w * 1.06, 0], [w, h * 0.4], [w * 0.98, h - 0.1], [w * 0.88, h], [w * 0.6, h - 0.1], [0, h - 0.12]], n: 10, color: c, k: 'wax' }); for (const [a, b] of [[0.6, 0.45], [2.9, 0.7], [4.6, 0.3]]) C.ball({ x: Math.cos(a) * w * 0.9, z: Math.sin(a) * w * 0.9, y: h * b, r: w * 0.2, sy: 2.6, n: 6, color: c, k: 'wax' }); });
  return shine(o, spot(o, h + 0.55), { halo: 5.5, r: 9.5, k: 1.4, flame: 1.15, hk: 0.5 }); }
export function mushroom(C, o = {}) {   // it glows from below its hat, 3.2 high
  const c = o.color ?? 0x4a3a9c, g = o.glow ?? 0x6ff0d8; C.in({ x: o.x, y: o.y, z: o.z, yaw: o.yaw, s: o.s, roll: o.roll || 0 }, () => { C.turn({ pts: [[0.42, 0], [0.3, 0.5], [0.24, 1.5], [0.32, 2.05]], n: 9, color: 0xa89098, k: 'wax' }); C.turn({ y: 1.9, pts: [[0.3, 0.04], [0.95, 0.0], [1.45, 0.14]], n: 14, color: g, grad: 0, k: 'lampglass' }); C.turn({ y: 1.95, pts: [[1.5, 0.06], [1.56, 0.14], [1.42, 0.5], [1.0, 0.95], [0.5, 1.2], [0, 1.28]], n: 14, color: c, k: 'matt' }); for (const [a, r, y] of [[0.3, 1.15, 0.84], [1.7, 0.7, 1.13], [2.9, 1.22, 0.76], [4.1, 0.85, 1.05], [5.2, 1.25, 0.72]]) C.ball({ x: Math.cos(a) * r, z: Math.sin(a) * r, y: 1.86 + y, r: 0.13, sy: 0.6, n: 6, color: g, grad: 0, k: 'glow' }); });
  return shine(o, spot(o, 1.5), { halo: 6, r: 8, k: 1.1, light: g, hk: 0.42 }); }
// a string of small lights between points [x, y, z] that hangs through; every light is only a glow, the string a thin line
export function string(C, pts, o = {}) { const MAG = o.MAG, col = o.colors || [0xffc46a], P = []; for (let i = 0; i < pts.length - 1; i++) { const a = pts[i], b = pts[i + 1], L = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.max(2, Math.round(L / (o.gap ?? 1.6))); for (let j = i ? 1 : 0; j <= n; j++) { const t = j / n, s = (o.sag ?? 0.12) * L * 4 * t * (1 - t); P.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - s, a[2] + (b[2] - a[2]) * t]); } }
  if (C) C.tube({ pts: P.filter((_, i) => i % 2 === 0 || i === P.length - 1), r: 0.035, seg: P.length, n: 3, color: 0x2a1a20, grad: 0, k: 'matt' }); if (MAG) P.forEach((p, i) => { if (i % 2) MAG.glow({ x: p[0], y: p[1] - 0.12, z: p[2], size: o.size ?? 1.5, color: col[(i >> 1) % col.length], k: o.k ?? 0.9, pull: 0.2, speed: 0.4 }); }); return P; }

// ---------- cards and buttons: dark violet glass or old paper, a thin line of gold, a soft glow, quiet space
export const CSS = `
.mg-glass { color: #ffeccb; background: linear-gradient(180deg, rgba(52, 30, 78, .90), rgba(26, 14, 46, .94)); border: 1px solid rgba(255, 205, 128, .62); box-shadow: 0 0 0 3px rgba(20, 10, 36, .55), 0 0 26px rgba(255, 176, 84, .20), 0 14px 34px rgba(8, 3, 20, .55), inset 0 0 22px rgba(255, 190, 110, .08); }
.mg-paper { color: #3a2218; background: radial-gradient(120% 130% at 50% 38%, #fbeccb 0 52%, #ecd0a0 84%, #d9b27c 100%); border: 1px solid #b98a4a; box-shadow: 0 0 0 3px rgba(48, 26, 18, .5), 0 0 28px rgba(255, 190, 100, .28), 0 14px 30px rgba(8, 3, 20, .5); }
.mg-btn { border: 1px solid #ffe6b0; color: #3c1f0c; background: linear-gradient(180deg, #ffe3a0, #f6b250 55%, #e2902f); box-shadow: 0 0 0 3px rgba(70, 32, 20, .55), 0 0 24px rgba(255, 180, 80, .55), inset 0 0 14px rgba(255, 240, 200, .55); cursor: pointer; } .mg-btn:active { transform: translateY(1px); filter: brightness(1.08); }`;
