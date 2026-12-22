// FOXINO SPORTS · toy kit: Michal's "Polished toy" style guide as shared code (22 Dec 2026, C3). Smooth, chunky, rounded, like thick soft plastic: one
// warm sun, blue-violet shade, a soft highlight, a light rim, haze in the sky's colour. Used by Aqua Islands 2 and Toy Trail, later by every game.
//
//   import { PALETTE, WORLDS, toyMaterial, applyToy, toyWorld, makeBlobs } from '../toy/toykit.js?v=1';
//   export default { look2: true, mood: 'toy-meadow', light: { sunDir: [-0.5, 0.8, 0.4], fog: [45, 230], env: 0.4, flakes: 0 }, … }   // the engine starts in that world's light
//   const W = toyWorld(E, 'meadow');       // in build(): sky, clouds, haze, sun, shade, no tone mapping (so a colour on screen IS its hex)
//   W.fadeTo('autumn', 2.5);               // the next world: everything blends
//   W.update(dt);                          // every frame, from the game's update()
//   applyToy(gltf.scene);                  // a model by its material names (M_Toy, M_ToyShiny, …) and any textured body (its picture stays)
//   new THREE.Mesh(geo, toyMaterial('plastic', { color: PALETTE.orange }))
// In a game that keeps its own light (Aqua's map) only call applyToy / toyMaterial and toyTone(E.renderer): they follow the engine's own sun, shadows and
// fog, and turn its tone mapping round, so the riders keep the guide's colours there too.
//
// How a colour is made (one shared shader; the numbers are fitted to the guide's own ramps, see SHADE):
//   lit side   = the colour itself under a slightly warm sun, a little lighter and yellower where it faces the sun squarely
//   shade side = the colour turned toward blue-violet and about a third darker, never black (lime -> green-teal, orange -> red, sand -> clay-rose)
//   between    = smoothstep(-0.15, 0.55, N.L) x the sun's shadow map    + a MatCap highlight + a warm rim on the upper edges    then the haze
import * as THREE from '/penalty/lib/three.module.min.js';
import { MOODS } from '/sports/mood.js?v=4';   // (the same module the engine uses: the ten worlds are added to it as 'toy-<name>')

export const PALETTE = { lime: 0x8edb4b, leaf: 0x3db66b, teal: 0x12776f, sky: 0x4cc3ff, blue: 0x2f6bff, indigo: 0x3a2e8c, violet: 0x8b5cf6, magenta: 0xe84fb5,
  coral: 0xff6b5e, orange: 0xff9130, gold: 0xffc928, cream: 0xfff3da, sand: 0xf2ce8b, clay: 0xa8623a, slate: 0x6b7394, ink: 0x221c46 };
// light / base / shade / deep, for what is painted by code (the shader makes the shade side by itself)
export const RAMPS = { lime: [0xd2f277, 0x8edb4b, 0x3fa66b, 0x1f6a70], orange: [0xffc45c, 0xff9130, 0xd9554a, 0x8c2f63], blue: [0x62a8ff, 0x2f6bff, 0x3b3fcb, 0x2f2585],
  coral: [0xffa07a, 0xff6b5e, 0xcc3f6e, 0x7d2a6b], sand: [0xffebb8, 0xf2ce8b, 0xc98f78, 0x80587f], slate: [0xa3b0cc, 0x6b7394, 0x4c4f80, 0x332f62] };
// (2026-12-22, Michal: "That MTB should be in normal forest") forest = Toy Trail's one green forest by day; its extra colours are for the course and the plants. canopy = how much of the
// ground lies under leaves everywhere (0 .. 1), soft = the shade is this much lighter than the guide's (it must never get dark in there)
// (2026-12-22 evening, Michal: "do not make the MTB childish make it extreme") wild = the same forest with the guide's ADVENTURE preset (page 8): golden light from the side, blue shadows,
// deeper greens (deep: every green surface is darkened in the shader, so ground and plant here are the colours BEFORE that), earth instead of sand, more contrast and colour. grade = [contrast, saturation, split toning, warmth], done inside the material, so Low looks the same as High
// the ten worlds: the guide's six colours each (page 7), its sun and haze (pages 7 to 9). sun: [colour, degrees above the horizon]; skies: [top, middle, haze]
export const WORLDS = {
  // (2026-12-22 night, HALFPIPE EXTREME) one run from golden evening through the blue hour into the floodlit arena. snow = [in the light, lying flat, in the shade] of the 'snow' material, glit = its glitter,
  // kick = the riders' edge light [the sun's side, the other side], lamp = the colour of the pools SH.lamp() puts on the ground, glow = [colour, strength] round the sun in the sky, stars 0 .. 1, farK = how bright the far things stay (night: he stands in the light, the rest sinks)
  'alps-gold': { ground: 0xf6e2cf, second: 0xb9b6ea, structure: 0x5c4338, accent: 0xff5a3c, sky: 0x8fb0ea, shadow: 0x5b57c4, sun: [0xffbe78, 17], skies: [0x2f62bd, 0x97b0e4, 0xffcf9c], cloud: 0xfff0dc, clouds: 0.55, soft: 0.95, lean: 0.3, air: 0.6, warm: 0.62, rim: 2.2, deep: 0.55, vig: 0.7, dap: [2, 0, 0], rimC: 0xffd49a, grade: [0.16, 0, 0.32, 0.2],
    snow: [0xfff2da, 0xf3d3bf, 0x767ad6], glit: 1, rel: 0.45, kick: [0xffb347, 0x6f7dff], lamp: 0xffb060, glow: [0xffc070, 1], stars: 0, farK: 1 },
  'alps-blue': { ground: 0xb8c9f4, second: 0x7f97dc, structure: 0x4a3a40, accent: 0xff7a3c, sky: 0x4a6fc4, shadow: 0x2f46a8, sun: [0xb9ccff, 52], skies: [0x12205c, 0x2c48a2, 0x8582d4], cloud: 0x626fc2, clouds: 0.5, soft: 0.62, lean: 0.36, air: 0.6, warm: 0.5, rim: 2.2, deep: 0.5, vig: 0.75, dap: [2, 0, 0], rimC: 0xbcd0ff, grade: [0.14, 0, 0.2, 0],
    snow: [0xa3b8f6, 0x7089dc, 0x293c90], glit: 0.55, rel: 0.5, kick: [0xffa04a, 0x7fb0ff], lamp: 0xffa548, lampK: 1.9, lampH: 0.62, dim: 0xb8bede, glow: [0xff9a9a, 0.5], stars: 0.35, farK: 0.9 },
  'alps-night': { ground: 0xdfe6ff, second: 0x3b4796, structure: 0x262a4e, accent: 0xff5a3c, sky: 0x10154a, shadow: 0x141c62, sun: [0xf2f5ff, 42], skies: [0x03051a, 0x0a103c, 0x1c2566], cloud: 0x25307f, clouds: 0, dark: 1, spot: 1, soft: 0.78, lean: 0.36, air: 0.75, warm: 0.2, rim: 2.9, deep: 0.4, vig: 0.85, dap: [2, 0, 0], rimC: 0xe6ecff, grade: [0.2, 0.06, 0.24, 0],
    snow: [0xc6d2fb, 0x7384dc, 0x25338a], glit: 0.9, rel: 0.5, flood: [0xfffdf6, 0xcfdbff, 0x465fd2], kick: [0xfff6e4, 0x4f9dff], lamp: 0xdfe8ff, glow: [0x4a5bd0, 0.12], stars: 1, farK: 0.42 },
  wild: { ground: 0x86c846, second: 0x76b93f, structure: 0x7d4a2c, accent: 0xff6b5e, sky: 0x8fcdf0, shadow: 0x4f5bc8, trail: 0xb07a4e, rut: 0x7f5236, line: 0xcf9f6c, dust: 0xc99a68, plant: 0x2f8f50, plantShade: 0x0f5a5e, moss: 0x7da63a, wood: 0x7d4a2c, stone: 0x6b7394, haze: 0xe6dfb4,
    sun: [0xffca80, 33], skies: [0x3f8fdc, 0x9ed2ec, 0xeadfb0], cloud: 0xfff1d6, clouds: 0.8, canopy: 0.4, soft: 0.9, lean: 0.2, air: 0.42, warm: 0.3, rim: 2.1, deep: 0.85, vig: 0.7, dap: [2.1, 0.35, 0.95], canK: 1.5, rimC: 0xffd894, grade: [0.2, 0.0, 0.34, 0.25] },
  forest: { ground: 0x8edb4b, second: 0x7ccb4a, structure: 0xa8623a, accent: 0xff6b5e, sky: 0x7fd6ff, shadow: 0x2f6e8c, trail: 0xf2ce8b, plant: 0x3db66b, plantShade: 0x12776f, wood: 0xa8623a, stone: 0x6b7394, haze: 0xcfefe6,
    sun: [0xfff1cf, 54], skies: [0x3fa3f2, 0x7fd6ff, 0xcfefe6], cloud: 0xffffff, clouds: 1, canopy: 0.27, soft: 1.18 },
  meadow: { ground: 0x8edb4b, second: 0x5fc46a, structure: 0xf2ce8b, accent: 0xff6b5e, sky: 0x7fd6ff, shadow: 0x2f6e8c, sun: [0xfff6dd, 52], skies: [0x3fa3f2, 0x7fd6ff, 0xe2f5ff], cloud: 0xffffff, clouds: 1 },
  desert: { ground: 0xffc983, second: 0xf08a4b, structure: 0xb5533c, accent: 0x2ec4b6, sky: 0x8fe0ff, shadow: 0x7a3e78, sun: [0xffcf94, 30], skies: [0x4fb4ec, 0x9fdff5, 0xffdcb8], cloud: 0xfff1e0, clouds: 0.8 },
  snow: { ground: 0xeaf6ff, second: 0xb9ddf7, structure: 0xa8623a, accent: 0xff5d5d, sky: 0x8cc8ff, shadow: 0x5468b8, sun: [0xffe7b8, 30], skies: [0x5b9cf0, 0x8cc8ff, 0xe4f3ff], cloud: 0xffffff, clouds: 1 },
  beach: { ground: 0xffe3a3, second: 0x3ed6c5, structure: 0x3db66b, accent: 0xff7aa8, sky: 0x5ccbff, shadow: 0x2c6fa8, sun: [0xfff8e6, 56], skies: [0x2b9cf0, 0x5ccbff, 0xcdf6f5], cloud: 0xffffff, clouds: 1 },
  night: { ground: 0x3b3f7a, second: 0x5a57b0, structure: 0x8b5cf6, accent: 0xff9e7a, sky: 0x221c5a, shadow: 0x17133d, sun: [0x9db4ff, 45], skies: [0x17133d, 0x2b2670, 0x4b4aa0], cloud: 0x5a57b0, clouds: 0.7, dark: 1 },
  cave: { ground: 0x4b3ba6, second: 0x7a5be0, structure: 0x3fd0e0, accent: 0xff8fc7, sky: 0x2a1f66, shadow: 0x1c1548, sun: [0xa8ecff, 58], skies: [0x1c1548, 0x2a1f66, 0x5a48b8], cloud: 0x5a48b8, clouds: 0, dark: 1 },
  candy: { ground: 0xffc2d9, second: 0xff8db8, structure: 0xfff3da, accent: 0x5ed6c0, sky: 0xbde7ff, shadow: 0xa0488f, sun: [0xffeef2, 50], skies: [0x8fd0ff, 0xbde7ff, 0xfff3e2], cloud: 0xffffff, clouds: 1 },
  autumn: { ground: 0xe8b04a, second: 0xc9783a, structure: 0x8a4b2e, accent: 0xe8453c, sky: 0xffd9a0, shadow: 0x5a3a6e, sun: [0xffd09a, 32], skies: [0xf6a96a, 0xffd9a0, 0xfff0c4], cloud: 0xfff4dc, clouds: 0.9 },
  factory: { ground: 0xf4d35e, second: 0x6b7394, structure: 0x2f6bff, accent: 0xff9130, sky: 0xcfe3f5, shadow: 0x3a3f6b, sun: [0xfff1dc, 60], skies: [0x9fc3e8, 0xcfe3f5, 0xecf5fd], cloud: 0xffffff, clouds: 0 },
  undersea: { ground: 0xf5dca0, second: 0x2fb8c6, structure: 0xff7f6b, accent: 0xff9ac8, sky: 0x2e8fd6, shadow: 0x1e3f8a, sun: [0xd2f8ff, 66], skies: [0x59c6ea, 0x2e8fd6, 0x2a7cc8], cloud: 0xbfeeff, clouds: 0 },
};
const C = (h) => new THREE.Color(h), LIN = (r, g, b) => new THREE.Color().setRGB(r, g, b, THREE.LinearSRGBColorSpace);

// ---------- the highlight pictures (MatCaps), drawn here: no downloads. One light from the top left in all four, so every object matches
const CAPS = {};
function matcap(name) {
  if (CAPS[name]) return CAPS[name];
  const S = 128, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, S, S);
  const spot = (x, y, r, rgb, a, soft = 0, sy = 1) => { g.save(); g.translate(x * S, y * S); g.scale(1, sy); const q = g.createRadialGradient(0, 0, r * S * soft, 0, 0, r * S); q.addColorStop(0, `rgba(${rgb},${a})`); q.addColorStop(1, `rgba(${rgb},0)`); g.globalCompositeOperation = 'lighter'; g.fillStyle = q; g.beginPath(); g.arc(0, 0, r * S, 0, 7); g.fill(); g.restore(); };
  if (name === 'soft') { spot(0.36, 0.25, 0.3, '255,246,224', 0.95, 0.12, 0.8); spot(0.42, 0.2, 0.5, '255,226,170', 0.28); spot(0.5, 1.0, 0.44, '120,96,230', 0.34, 0, 0.6); }
  else if (name === 'candy') { spot(0.34, 0.24, 0.17, '255,255,255', 1, 0.55, 0.72); spot(0.64, 0.72, 0.09, '255,255,255', 0.75, 0.4); spot(0.4, 0.2, 0.46, '255,236,200', 0.34); const q = g.createRadialGradient(S / 2, S / 2, S * 0.4, S / 2, S / 2, S * 0.5); q.addColorStop(0, 'rgba(255,255,255,0)'); q.addColorStop(1, 'rgba(214,226,255,0.5)'); g.fillStyle = q; g.fillRect(0, 0, S, S); }
  else if (name === 'metal') { const q = g.createLinearGradient(0, 0, 0, S); for (const [t, k] of [[0, '#e9eeff'], [0.24, '#ffffff'], [0.4, '#c3c9ec'], [0.5, '#51508c'], [0.58, '#6d6ab0'], [0.8, '#a9a4dc'], [1, '#7d74c4']]) q.addColorStop(t, k); g.fillStyle = q; g.fillRect(0, 0, S, S); spot(0.33, 0.26, 0.2, '255,255,255', 0.9, 0.3, 0.5); }
  else if (name === 'pearl') { spot(0.36, 0.26, 0.34, '255,250,245', 0.8, 0.1); spot(0.74, 0.6, 0.4, '255,150,205', 0.32); spot(0.26, 0.76, 0.4, '110,190,255', 0.34); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; return (CAPS[name] = t);
}

// ---------- the light every toy material shares (one set of uniforms: a world change touches these, never the materials)
// SHADE: shade = colour x M + A + a small turn for greens and for reds (gx, rx in the shader); fitted to the guide's six ramps in linear light
const SHADE = { M: [0.535, 0.429, 0.518], A: [0, 0, 0.0727] };
export const LIGHT = { uSunC: { value: LIN(1.03, 1.0, 0.93) }, uShM: { value: LIN(...SHADE.M) }, uShA: { value: LIN(...SHADE.A) }, uRimC: { value: C(0xffedc7) },
  uRimW: { value: 1 }, uDeep: { value: 0 }, uDapK: { value: new THREE.Vector3(1.2, 1, 1) }, uSunXZ: { value: new THREE.Vector2(1, 0) }, uGrade: { value: new THREE.Vector4(0, 0, 0, 0) },
  uTime: { value: 0 }, uWind: { value: 1 }, uTone: { value: 0 }, uPush: { value: new THREE.Vector4(0, -999, 0, 1) },
  uSnL: { value: C(0xffffff) }, uSnM: { value: C(0xeaf2ff) }, uSnS: { value: C(0x8f9fe0) }, uSnT: { value: null }, uGlit: { value: 0.6 }, uRel: { value: 0.8 }, uFloodK: { value: 0 }, uFlL: { value: C(0xffffff) }, uFlM: { value: C(0xd8e2ff) }, uFlS: { value: C(0x5a72dc) }, uKickA: { value: LIN(1.0, 0.70, 0.27) }, uKickB: { value: LIN(0.10, 0.20, 0.42) }, uLampC: { value: C(0) }, uSpotK: { value: 0 }, uLampK: { value: 1 }, uLampH: { value: 0 }, uDim: { value: C(0xffffff) }, uFarK: { value: 1 },
  uShMap: { value: null }, uShBox: { value: new THREE.Vector4(0, 0, 0, 0) }, uDap: { value: null }, uCanopy: { value: 0 } };   // (the ground's: the shade of the trees round him, the sun patches, how thick the leaves are)

const FS = `
uniform vec3 diffuse, emissive; uniform float opacity;
uniform sampler2D tCap; uniform float uCapK, uRimK, uMetal, uKeep, uTone, uRimW, uDeep, uKick, uFarK; uniform vec3 uSunC, uShM, uShA, uRimC, uKickA, uKickB, uDim; uniform vec4 uGrade;
#ifdef TOY_SNOW
  uniform sampler2D uSnT; uniform vec3 uSnL, uSnM, uSnS; uniform float uGlit, uRel, uPlain, uFlood, uFloodK; uniform vec3 uFlL, uFlM, uFlS;
#endif
#ifdef TOY_GROUND
  uniform sampler2D uShMap, uDap; uniform vec4 uShBox; uniform float uCanopy, uTime, uSpotK, uLampK, uLampH; uniform vec4 uPush; uniform vec3 uDapK, uLampC; uniform vec2 uSunXZ; varying vec2 vToyP;
#endif
varying vec3 vViewPosition;
#include <common>
#include <packing>
#include <dithering_pars_fragment>
#include <color_pars_fragment>
#include <uv_pars_fragment>
#include <map_pars_fragment>
#include <alphamap_pars_fragment>
#include <alphatest_pars_fragment>
#include <fog_pars_fragment>
#include <bsdfs>
#include <lights_pars_begin>
#include <normal_pars_fragment>
#include <shadowmap_pars_fragment>
#include <shadowmask_pars_fragment>
#include <logdepthbuf_pars_fragment>
#include <clipping_planes_pars_fragment>
// the engine's filmic curve turned round: in a game that keeps it (Aqua's own map) the toy colours still come out as their hex
vec3 toyUntone(vec3 c) { c = clamp(c, 0.0, 0.94);
  c = mat3(0.643038, 0.059269, 0.005962, 0.311187, 0.931436, 0.063929, 0.045775, 0.009295, 0.930118) * c;
  vec3 a = 0.983729 * c - 1.0, b = 0.4329510 * c - 0.0245786, d = 0.238081 * c + 0.000090537;
  vec3 v = (-b - sqrt(max(b * b - 4.0 * a * d, 0.0))) / (2.0 * a);
  return mat3(1.764741, -0.147028, -0.036337, -0.675778, 1.160252, -0.162436, -0.088963, -0.013223, 1.198770) * v * 0.6 / uTone; }   // (may go below 0 for a pure blue: the curve needs that)
void main() {
  vec4 diffuseColor = vec4(diffuse, opacity);
  #include <clipping_planes_fragment>
  #include <logdepthbuf_fragment>
  #include <map_fragment>
  #include <color_fragment>
  #include <alphamap_fragment>
  #include <alphatest_fragment>
  #include <normal_fragment_begin>
  vec3 base = diffuseColor.rgb, V = normalize(vViewPosition), Nw = inverseTransformDirection(normal, viewMatrix);
  #ifdef TOY_GLOW
    vec3 col = base;
    #ifdef TOY_EDGE
      float ed = clamp(dot(normal, V), 0.0, 1.0);
      col = mix(base * vec3(0.62, 0.5, 0.78) + vec3(0.0, 0.0, 0.05), mix(base, vec3(1.0), 0.14 * smoothstep(0.7, 1.0, ed)), smoothstep(0.05, 0.45, ed));
    #endif
  #else
    #if NUM_DIR_LIGHTS > 0
      float nl = dot(normal, directionalLights[0].direction);
    #else
      float nl = dot(Nw, vec3(0.45, 0.75, 0.48));
    #endif
    float lit = smoothstep(-0.15, 0.55, nl) * getShadowMask();
    #ifdef TOY_GROUND   // the shade of the trees, and in it the sun that falls through the leaves: soft round patches that wander a little
      vec2 sq = (vToyP - uShBox.xy) * uShBox.z, sf = smoothstep(vec2(0.5), vec2(0.42), abs(sq)); vec2 shp = texture2D(uShMap, vec2(sq.x + 0.5, 0.5 - sq.y)).rg * (sf.x * sf.y * uShBox.w); float cov = max(shp.r, uCanopy);   // (red = shade, green = a lamp's pool)
      vec2 vP = vec2(dot(vToyP, vec2(-uSunXZ.y, uSunXZ.x)), dot(vToyP, uSunXZ) / uDapK.x);   // (a low sun draws its patches long, away from it)
      vec2 dw = vec2(sin(uTime * 0.53), cos(uTime * 0.41)) * 0.022; float spots = smoothstep(0.24, 0.86, texture2D(uDap, vP * 0.17 + dw).r * 0.62 + texture2D(uDap, vP.yx * 0.107 - dw * 1.4 + 0.37).r * 0.62);
      spots = max(spots, 0.75 * uDapK.y * smoothstep(0.5, 0.95, texture2D(uDap, vP * 0.43 + dw * 1.9 + 0.11).r));   // (small ones among the big, like single leaves)
      spots *= step(0.001, uDapK.z);   // (no leaves over the snow)
      lit *= 1.0 - cov * (1.0 - 0.9 * spots);
    #endif
    float gx = max(0.0, base.g - max(base.r, base.b)), rx = max(0.0, base.r - max(base.g, base.b));   // (green turns toward teal, orange and red toward coral-red)
    float wl = min(base.r, min(base.g, base.b)) * clamp((base.r - base.b) * 3.0, 0.0, 1.0);   // (cream and pale wood: their shade stays a warm rose-beige, not lavender)
    base = mix(base, base * vec3(0.46, 0.66, 0.60), uDeep * smoothstep(0.01, 0.22, gx));   // (a world may deepen every green at once: the trees of the friendly forest become the wild one's)
    vec3 shade = max(base * uShM + uShA + gx * vec3(-0.22, 0.18, 0.08) + rx * vec3(0.13 * min(1.0, base.r * 1.6 - 0.35), -0.035, -0.02) + wl * vec3(0.11, 0.085, -0.17), 0.0) * (0.93 + 0.12 * Nw.y);
    vec3 sunny = mix(base, base * 0.92 + vec3(0.154, 0.17, 0.07), 0.22 * smoothstep(0.80, 1.0, nl)) * uSunC;
    vec3 col = mix(shade, sunny, lit);
    #ifdef TOY_GROUND
      col += base * vec3(0.17, 0.14, 0.05) * spots * min(1.0, cov * 1.8) * float(TOY_GROUND) * 0.5 * uDapK.z;   // (brighter on the trail: ground 2)
    #endif
    #ifdef TOY_SNOW   // snow: three colours by how it lies to the light, wind ripples (the picture's height towards the sun against the height away from it), glitter that lights up as he passes
      #ifdef USE_FOG
        float sd = vFogDepth;
      #else
        float sd = 20.0;
      #endif
      vec2 sp = vToyP * vec2(0.052, 0.118), sx = vec2(uSunXZ.x * 0.004, (uSunXZ.y < 0.0 ? -1.0 : 1.0) * 0.0125);   // (long across the slope, short down it)
      float near1 = (1.0 - smoothstep(14.0, 46.0, sd)) * (0.06 + 0.94 * smoothstep(0.52, 0.92, Nw.y)) * (1.0 - uPlain) * (0.22 + 0.78 * smoothstep(0.24, 0.62, texture2D(uSnT, vToyP * vec2(0.0085, 0.0125) + 0.21).r)), rel = (texture2D(uSnT, sp + sx).r - texture2D(uSnT, sp - sx).r) * near1;
      #if TOY_SNOW > 1
        vec2 sp2 = vToyP * vec2(0.19, 0.46) + 0.37, sx2 = vec2(uSunXZ.x * 0.005, (uSunXZ.y < 0.0 ? -1.0 : 1.0) * 0.014); rel += 0.34 * (texture2D(uSnT, sp2 + sx2).r - texture2D(uSnT, sp2 - sx2).r) * (1.0 - smoothstep(6.0, 24.0, sd)) * smoothstep(0.52, 0.92, Nw.y) * (1.0 - uPlain);
      #endif
      float sm = getShadowMask() * (1.0 - cov), rm = rel * uRel, sl = nl - rm, s1 = smoothstep(-0.16, 0.34, sl) * sm, s2 = smoothstep(0.34, 0.92, sl) * sm;
      col = mix(mix(uSnS, uSnM, s1), uSnL, s2) * min(vec3(1.12), base / vec3(0.81, 0.88, 0.97)); col = mix(col, uSnS, 0.55 * smoothstep(0.03, 0.42, rm) * near1); col += uSnL * 0.10 * smoothstep(0.03, 0.35, -rm) * sm;   // (the wind's marks: the lee side goes blue, the crest catches the light, also when the light stands high)
      float fl = uFlood * uFloodK; if (fl > 0.0) { float ft = nl - rm * 0.6, fd = smoothstep(-0.10, 0.24, ft) * sm; vec3 fb = min(vec3(1.1), base / vec3(0.81, 0.88, 0.97)); col = mix(col, mix(uFlS * (0.72 + 0.5 * clamp(Nw.y + 0.25, 0.0, 1.0)), mix(uFlM, uFlL, smoothstep(0.52, 0.94, ft)), fd) * fb, fl); }   // (under the floodlights: white where they hit, a hard edge, clear blue in the shade)
      #if TOY_SNOW > 1
        { vec2 gp = vToyP * 11.0, gc = floor(gp); float gh = fract(sin(dot(mod(gc, 289.0), vec2(12.9898, 78.233))) * 43758.5453); vec2 go = fract(vec2(gh * 13.7, gh * 71.3)) * 0.6 + 0.2;
          float tw = fract(gh * 97.0 + dot(V, vec3(5.3, 7.9, 3.7))); col += uSnL * uGlit * s1 * s1 * (0.35 + 0.65 * s2) * step(0.80, gh) * smoothstep(0.095, 0.03, length(fract(gp) - go)) * smoothstep(1.6, 4.5, sd) * smoothstep(0.84, 0.98, tw) * (1.0 - smoothstep(7.0, 20.0, sd)); }
      #endif
    #endif
    #ifdef TOY_SNOW
      vec3 snow0 = col;
    #endif
    #ifdef TOY_GROUND
      { float sp = 0.0; if (uSpotK > 0.0) { vec2 q = vToyP - uPush.xz; sp = uSpotK * (1.0 - smoothstep(1.0, 8.0, length(q))) * 0.30; } float la = min(min(0.74 + 0.4 * (uLampK - 1.0), 0.93), shp.g * 0.8 * uLampK + sp) * (0.35 + 0.65 * smoothstep(-0.1, 0.6, nl)); col = mix(col, uLampC * min(vec3(1.0), base * 1.12) * (0.82 + 0.3 * dot(col, vec3(0.3, 0.5, 0.2))), la); col += uLampC * shp.g * shp.g * uLampH * (1.0 - 0.6 * min(col, 1.0));
        #ifdef TOY_SNOW
          col = max(col, snow0 * step(0.001, uFlood * uFloodK));   // (a pool never darkens what the floodlights already light)
        #endif
      }   // (night: a follow spot, he is always in the light)
    #endif
    vec3 mx = normalize(vec3(V.z, 0.0, -V.x)), my = cross(V, mx);
    vec3 cap = texture2D(tCap, vec2(dot(mx, normal), dot(my, normal)) * 0.495 + 0.5).rgb;
    #ifdef TOY_METAL
      col = mix(col, (base * 0.75 + 0.12) * cap * 1.35, uMetal);
    #else
      #ifndef TOY_SNOW
        col += cap * uCapK * (0.35 + 0.65 * lit);
      #endif
    #endif
    float fr = 1.0 - clamp(dot(normal, V), 0.0, 1.0);
    float rr = smoothstep(0.52, 1.0, fr); rr *= rr;   // (only the round edges: the guide's plain pow(1 - N.V, 3) also greyed every flat top seen from a chase camera)
    #ifndef TOY_SNOW
    col += rr * clamp(Nw.y + 0.4, 0.0, 1.0) * uRimC * uRimK * uRimW * (0.35 + 0.65 * smoothstep(0.0, 0.5, base));
    if (uKick > 0.0 && uRimW > 1.0) {   // (a rider in the wild world: the low sun burns a gold line along his side of the body, the sky a thin cool one along the other: he never sinks into the dark wood)
      float ke = smoothstep(0.32, 0.78, fr) * uKick * (uRimW - 1.0), kc = smoothstep(0.55, 0.95, fr) * uKick * (uRimW - 1.0);
      col = mix(col, uKickA, min(0.92, 1.35 * ke * smoothstep(-0.30, 0.45, nl) * (0.35 + 0.65 * smoothstep(0.01, 0.09, dot(base, vec3(0.3, 0.55, 0.15)))))); col += kc * (1.0 - smoothstep(-0.45, 0.15, nl)) * uKickB; }
    #endif
    #ifdef TOY_GLASS
      col = mix(col * 1.08 + 0.05, base * vec3(0.55, 0.5, 0.8), smoothstep(0.35, 0.95, fr) * 0.65);
      diffuseColor.a = clamp(opacity + 0.5 * smoothstep(0.3, 0.95, fr) + max(cap.r, cap.b) * 0.8, 0.0, 1.0);
    #endif
  #endif
  #if !defined(TOY_SNOW) && !defined(TOY_GLOW)   // (a world may sink trees, rock and steel into the dusk; riders and warm colours, a red train, lit timber, keep theirs)
    col *= mix(uDim, vec3(1.0), clamp(step(0.001, uKick) + 3.0 * (base.r - max(base.g, base.b)), 0.0, 1.0));
  #endif
  #ifndef TOY_SNOW   // (its three colours are the finished ones)
  if (uGrade.x + uGrade.y > 0.0) {   // (the Adventure grade: contrast round the middle, more colour, blue in the darks and gold in the lights)
    vec3 g = sqrt(max(col, 0.0)); float l = dot(g, vec3(0.3, 0.55, 0.15)); g = mix(vec3(l), g, 1.0 + uGrade.y); g = (g - 0.52) * (1.0 + uGrade.x) + 0.52;
    g += uGrade.z * (vec3(-0.020, -0.012, 0.055) * (1.0 - smoothstep(0.10, 0.50, l)) + vec3(0.040, 0.018, -0.045) * smoothstep(0.50, 0.95, l)); g = max(g * mix(vec3(1.0), vec3(1.03, 1.0, 0.94), uGrade.w), 0.0); col = g * g; }
  #endif
  #ifdef TOY_SNOW
    float lit9 = uFlood * uFloodK;
  #else
    float lit9 = 0.0;
  #endif
  #if defined(USE_FOG) && !defined(TOY_GLOW)
    col *= mix(vec3(1.0), vec3(uFarK * 0.8, uFarK * 0.92, uFarK + 0.35 * (1.0 - uFarK)), smoothstep(16.0, 90.0, vFogDepth) * (1.0 - 0.85 * lit9));   // (night: the far things sink into the dark, he stands in the light)
  #endif
  col += emissive;   // (a flash: material.emissive on a private material, { own: true })
  #ifdef USE_FOG
    { float gy = dot(col, vec3(0.3, 0.55, 0.15)); col = mix(col, vec3(gy), 0.2 * (1.0 - uKeep) * smoothstep(fogNear * 0.35, fogNear, vFogDepth)); }   // (the middle distance: 20% less colour)
  #endif
  if (uTone > 0.0) col = toyUntone(col);
  gl_FragColor = vec4(col, diffuseColor.a);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
  #ifdef USE_FOG
    { float ff = smoothstep(fogNear, fogFar, vFogDepth) * (1.0 - 0.75 * uKeep) * (1.0 - 0.6 * lit9); gl_FragColor.rgb = mix(gl_FragColor.rgb, fogColor, ff); }
  #endif
  #include <premultiplied_alpha_fragment>
  #include <dithering_fragment>
}`;
const GROUND = `#include <project_vertex>
  { vec4 wq = vec4(transformed, 1.0);
  #ifdef USE_INSTANCING
    wq = instanceMatrix * wq;
  #endif
  vToyP = (modelMatrix * wq).xz; }`;
// leaves, grass and flags sway, more near the rider (o.sway = how far the top moves, in metres; the foot stays)
const SWAY = `#include <begin_vertex>
{ mat4 mm = modelMatrix;
  #ifdef USE_INSTANCING
    mm = modelMatrix * instanceMatrix;
  #endif
  vec3 o = mm[3].xyz; float h = clamp(position.y / uSwayH, 0.0, 1.0); h *= h; float ph = dot(o.xz, vec2(0.61, 0.43));
  vec2 s = vec2(sin(uTime * 1.7 + ph), cos(uTime * 1.3 + ph * 1.7)) * uWind; vec2 dv = o.xz - uPush.xz; float dd = length(dv) + 0.001;
  s += dv / dd * (1.0 - smoothstep(0.5, 3.2, dd)) * step(abs(o.y - uPush.y), 4.0) * uPush.w * 2.2;
  transformed += (vec4(vec3(s.x, 0.0, s.y) * uSway * h, 0.0) * mm).xyz / max(dot(mm[0].xyz, mm[0].xyz), 0.0001); }`;

// ---------- the material family (the guide's table, page 15): cap = highlight picture, k = its strength, rim = the light edge
export const KINDS = { plastic: { cap: 'soft', k: 0.2, rim: 0.25 }, shiny: { cap: 'candy', k: 0.42, rim: 0.3 }, wood: { cap: 'soft', k: 0.09, rim: 0.16 }, stone: { cap: 'soft', k: 0.04, rim: 0.14 }, metal: { cap: 'metal', k: 0.6, rim: 0.2, metal: 0.6 },
  cloth: { cap: 'soft', k: 0.03, rim: 0.34 }, rubber: { cap: 'soft', k: 0.07, rim: 0.1 }, pearl: { cap: 'pearl', k: 0.42, rim: 0.3 }, glass: { cap: 'candy', k: 0.75, rim: 0.3, glass: true }, glow: { cap: 'soft', k: 0, rim: 0, glow: true },
  snow: { cap: 'soft', k: 0, rim: 0, snow: true } };   // (snow: always a ground material; low: true = without the fine ripples and the glitter; plain: 0 .. 1 = how much of the wind ridges is taken away, true = all: roofs, cushions, small things; a model's M_ToySnow gets 1 from applyToy; flood: 0 .. 1 = it lies under floodlights: at night hard white light and clear blue shade)
const CACHE = new Map();
// toyMaterial(kind, o): one shared material per look (the same call gives the same material back, so never change its numbers; { own: true } = a private one)
// o: color, map, vertexColors, side, alphaTest, transparent + opacity · keep: 1 = keeps its full colour far away (gates, signs, goals) · sway + swayH (metres)
//    ground: 1 = grass, 2 = the trail and wooden decks: takes the shade of the trees (makeShade) and the moving sun patches
//    edge: a bright middle and a darker rim on a glow (effects) · cap, rim: the strength of the highlight and of the light edge
export function toyMaterial(kind = 'plastic', o = {}) {
  const D = KINDS[kind] || KINDS.plastic, key = o.own ? null : [kind, o.color != null ? C(o.color).getHexString() : '', o.map ? o.map.uuid : '', o.vertexColors ? 1 : 0, o.side ?? 0, o.sway || 0, o.swayH || 0, o.keep || 0, o.opacity ?? '', o.edge ? 1 : 0, o.transparent ? 1 : 0, o.alphaTest || 0, o.cap ?? '', o.rim ?? '', o.depthWrite ?? '', o.thin ? 1 : 0, o.ground || 0, o.kick || 0, o.low ? 1 : 0, +o.plain || 0, +o.flood || 0].join('|');
  if (key && CACHE.has(key)) return CACHE.get(key);
  const m = new THREE.MeshLambertMaterial({ color: o.color ?? 0xffffff, map: o.map || null, vertexColors: !!o.vertexColors, side: o.side ?? THREE.FrontSide });
  m.name = 'Toy_' + kind; m.defines = {}; m.forceSinglePass = true;   // (a see-through two-sided material would be drawn twice)
  if (D.glow) m.defines.TOY_GLOW = ''; if (o.edge) m.defines.TOY_EDGE = ''; if (D.metal) m.defines.TOY_METAL = ''; if (D.snow) { o = { ...o, ground: o.ground || 1 }; m.defines.TOY_SNOW = o.low ? 1 : 2; snowTex(); } if (o.ground) { m.defines.TOY_GROUND = o.ground; groundTex(); }
  if (o.transparent) { m.transparent = true; m.opacity = o.opacity ?? 1; }
  if (D.glass) { m.defines.TOY_GLASS = ''; m.transparent = true; m.opacity = o.opacity ?? 0.34; m.depthWrite = false; }
  if (o.alphaTest) m.alphaTest = o.alphaTest; if (o.depthWrite != null) m.depthWrite = o.depthWrite;
  const U = { tCap: { value: matcap(D.cap) }, uCapK: { value: o.cap ?? D.k }, uRimK: { value: o.rim ?? D.rim }, uMetal: { value: D.metal || 0 }, uKeep: { value: o.keep || 0 }, uKick: { value: o.kick || 0 }, uPlain: { value: +o.plain || 0 }, uFlood: { value: +o.flood || 0 }, uSway: { value: o.sway || 0 }, uSwayH: { value: o.swayH || 1 } };
  m.userData.toy = kind; const sway = !!o.sway, thin = !!o.thin, gr = !!o.ground;   // (thin: the effects' rings, whose tube gets thinner: attributes aCore + aThin)
  m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U, LIGHT); sh.fragmentShader = FS; if (sway) sh.vertexShader = 'uniform float uTime, uWind, uSway, uSwayH; uniform vec4 uPush;\n' + sh.vertexShader.replace('#include <begin_vertex>', SWAY); if (thin) sh.vertexShader = 'attribute vec3 aCore; attribute float aThin;\n' + sh.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\n  transformed = mix(aCore, transformed, aThin);'); };
  if (gr) { const f = m.onBeforeCompile; m.onBeforeCompile = (sh, r) => { f(sh, r); sh.vertexShader = 'varying vec2 vToyP;\n' + sh.vertexShader.replace('#include <project_vertex>', GROUND); }; }
  m.customProgramCacheKey = () => 'toy2' + (sway ? 's' : '') + (thin ? 't' : '') + (gr ? 'g' : '');
  if (key) CACHE.set(key, m); return m;
}

// ---------- the ground's light: the shade of everything that stands still, and the sun through the leaves
// the patches: soft round spots of several sizes on a picture that repeats without a seam (drawn once, 256 px)
function groundTex() {
  if (LIGHT.uDap.value) return; const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'lighten';
  let a = 7; const rnd = () => { a = (a * 16807) % 2147483647; return a / 2147483647; }; for (let i = 0; i < 54; i++) { const x = rnd() * S, y = rnd() * S, r = 9 + 23 * Math.pow(rnd(), 1.8); for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) { if (x + dx < -r || x + dx > S + r || y + dy < -r || y + dy > S + r) continue; const q = g.createRadialGradient(x + dx, y + dy, r * 0.12, x + dx, y + dy, r); q.addColorStop(0, '#fff'); q.addColorStop(0.5, '#8a8a8a'); q.addColorStop(1, '#000'); g.fillStyle = q; g.beginPath(); g.arc(x + dx, y + dy, r, 0, 7); g.fill(); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; LIGHT.uDap.value = t; if (!LIGHT.uShMap.value) { const d = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); d.needsUpdate = true; LIGHT.uShMap.value = d; }
}
// the snow's height: long low drifts that lie across the wind, soft towards it and steep behind (256 px, repeats without a seam)
function snowTex() {
  if (LIGHT.uSnT.value) return; const S = 256, c = document.createElement('canvas'); c.width = c.height = S; const g = c.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, S, S); g.globalCompositeOperation = 'lighten'; let a = 11; const rnd = () => { a = (a * 16807) % 2147483647; return a / 2147483647; };
  for (let i = 0; i < 90; i++) { const x = rnd() * S, y = rnd() * S, rx = 22 + 62 * rnd() * rnd(), ry = 7 + 15 * rnd(), v = Math.round(90 + 165 * rnd()), t = (rnd() - 0.5) * 0.5; for (const dx of [-S, 0, S]) for (const dy of [-S, 0, S]) { if (x + dx < -rx || x + dx > S + rx || y + dy < -rx || y + dy > S + rx) continue; g.save(); g.translate(x + dx, y + dy); g.rotate(t); g.scale(rx, ry); const q = g.createRadialGradient(0, 0.55, 0.02, 0, 0, 1); q.addColorStop(0, `rgb(${v},${v},${v})`); q.addColorStop(0.55, `rgb(${v * 0.55 | 0},${v * 0.55 | 0},${v * 0.55 | 0})`); q.addColorStop(1, '#000'); g.fillStyle = q; g.beginPath(); g.arc(0, 0, 1, 0, 7); g.fill(); g.restore(); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; LIGHT.uSnT.value = t;
}
// makeShade(E): the shade of all trees, houses and rocks on the ground (materials with ground: 1 or 2). No real shadows: a small picture of the 76 m round him, seen from above, drawn
// again only when he has come 7 m further (one draw of soft spots). The colour is the material's own shade, so sand goes warm and grass blue-green, and spots never add up to black.
//   const SH = makeShade(E); SH.add(x, z, radius, height, { k: 0.9 });    // once for each; radius = its crown, height = its top
//   SH.lamp(x, z, radius, { k: 0.8 });                                   // a lantern, a window, a floodlight: a pool of light on the ground in the world's lamp colour
//   SH.update(x, z, dirX, dirZ);                                         // every frame: his place, and where the way goes
export function makeShade(E, o = {}) {
  const SIZE = o.size || 76, MAX = o.max || 700, L = [], P = E.renderer.getPixelRatio() > 1.2 || !(E.Q && E.Q.level === 'low') ? 512 : 256, rt = new THREE.WebGLRenderTarget(P, P, { depthBuffer: false, generateMipmaps: false }), sc = new THREE.Scene(), cam = new THREE.OrthographicCamera(-SIZE / 2, SIZE / 2, SIZE / 2, -SIZE / 2, 1, 1000);
  cam.position.y = 500; cam.rotation.x = -Math.PI / 2; groundTex(); const pg = new THREE.PlaneGeometry(2, 2); pg.rotateX(-Math.PI / 2);
  const m = new THREE.ShaderMaterial({ depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendEquation: THREE.MaxEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, vertexShader: 'attribute float aK; varying vec2 vU; varying float vK; void main() { vU = uv * 2.0 - 1.0; vK = aK; gl_Position = projectionMatrix * viewMatrix * instanceMatrix * vec4(position, 1.0); }', fragmentShader: 'varying vec2 vU; varying float vK; void main() { float d = length(vU); gl_FragColor = vK < 0.0 ? vec4(0.0, -vK * (1.0 - d) * (1.0 - d) * step(d, 1.0), 0.0, 1.0) : vec4(vK * (1.0 - smoothstep(0.55, 1.0, d)), 0.0, 0.0, 1.0); }' });
  const im = new THREE.InstancedMesh(pg, m, MAX), aK = new THREE.InstancedBufferAttribute(new Float32Array(MAX), 1); pg.setAttribute('aK', aK); im.frustumCulled = false; sc.add(im); const X = new THREE.Object3D(), dir = new THREE.Vector3(-0.5, 0.8, 0.35), col = new THREE.Color(); let cx = 1e9, cz = 1e9, n0 = -1;
  const SH = { list: L, map: rt.texture,
    add(x, z, r = 1, h = 2, q = {}) { L.push({ x, z, r, h, k: q.k ?? 0.92, rx: q.rx, rz: q.rz, yaw: q.yaw || 0 }); },
    lamp(x, z, r = 4, q = {}) { L.push({ x, z, r, h: 0, k: -(q.k ?? 0.8), lamp: 1 }); }, clear() { L.length = 0; cx = 1e9; },
    update(x, z, dx = 0, dz = 0) {
      const l = Math.hypot(dx, dz) || 1, wx = x + dx / l * SIZE * 0.3, wz = z + dz / l * SIZE * 0.3; if (Math.hypot(wx - cx, wz - cz) < 7 && n0 === L.length) return; n0 = L.length; const t = SIZE / P; cx = Math.round(wx / t) * t; cz = Math.round(wz / t) * t;
      if (E.sun && E.sun.position.lengthSq() > 1) dir.copy(E.sun.position).sub(E.sun.target.position).normalize(); const el = Math.max(0.35, dir.y), hx = -dir.x / el, hz = -dir.z / el, yaw = Math.atan2(hx, hz), st = 1 / el; let n = 0;
      const put = (px, pz, rx, rz, a, k) => { if (n >= MAX || Math.abs(px - cx) > SIZE / 2 + rz || Math.abs(pz - cz) > SIZE / 2 + rz) return; X.position.set(px, 0, pz); X.rotation.set(0, a, 0); X.scale.set(rx, 1, rz); X.updateMatrix(); im.setMatrixAt(n, X.matrix); aK.setX(n++, k); };
      for (const s of L) { if (Math.abs(s.x - cx) > SIZE || Math.abs(s.z - cz) > SIZE) continue; if (s.lamp) { put(s.x, s.z, s.r, s.r, 0, s.k); continue; } const c = Math.max(0, s.h - s.r); put(s.x + hx * c, s.z + hz * c, (s.rx || s.r) * 1.12, (s.rz || s.r) * 1.12 * st, s.rx ? s.yaw : yaw, s.k); if (c > 0.3) put(s.x + hx * c * 0.45, s.z + hz * c * 0.45, Math.min(0.3, s.r * 0.3), c * Math.hypot(hx, hz) * 0.62, yaw, s.k * 0.85); put(s.x, s.z, Math.min(s.r, 0.55 + s.r * 0.2), Math.min(s.r, 0.55 + s.r * 0.2), 0, 1); }   // (the crown, the trunk, the foot)
      im.count = n; im.instanceMatrix.needsUpdate = true; aK.needsUpdate = true; cam.position.set(cx, 500, cz); cam.updateMatrixWorld(); const R = E.renderer, old = R.getRenderTarget(), ca = R.getClearAlpha(); R.getClearColor(col); R.setClearColor(0, 1); R.setRenderTarget(rt); R.clear(); if (n) R.render(sc, cam); R.setRenderTarget(old); R.setClearColor(col, ca);
      LIGHT.uShMap.value = rt.texture; LIGHT.uShBox.value.set(cx, cz, 1 / SIZE, 1); },
    dispose() { rt.dispose(); pg.dispose(); m.dispose(); LIGHT.uShBox.value.w = 0; } };
  return SH;
}

// ---------- a whole model, by its material names: M_Toy (soft plastic), M_ToyShiny, M_ToyWood, M_ToyStone, M_ToyMetal, M_ToyCloth, M_ToyRubber, M_ToyGlass, M_ToyGlow, M_ToyPearl.
// Anything else becomes soft plastic with its own picture and colour (the riders' shipped bodies).
// o: kind (for the unnamed ones) · only(mesh, material) => do it? · own: true = private materials, for a rider that is faded or flashed by code (opacity, transparent,
// emissive; a clone() of a toy material loses the look, so never clone one) · cast: false = no real shadow (everything but the main riders) · keep, cap, sway, swayH as in toyMaterial
const BYNAME = [[/ToyShiny/i, 'shiny'], [/ToyMetal/i, 'metal'], [/ToyGlass/i, 'glass'], [/ToyGlow/i, 'glow'], [/ToyCloth/i, 'cloth'], [/ToyWood/i, 'wood'], [/ToyStone/i, 'stone'], [/ToyRubber/i, 'rubber'], [/ToyPearl/i, 'pearl'], [/ToySnow/i, 'snow']];
export function applyToy(root, o = {}) {
  let kick = o.kick; if (kick == null) { kick = 0; root.traverse((n) => { if (n.isSkinnedMesh) kick = 0.9; }); }   // (anything with bones is a rider, his bike belongs to him)
  root.traverse((n) => {
    if (!n.isMesh) return; const arr = Array.isArray(n.material);
    const ms = (arr ? n.material : [n.material]).map((m) => {
      if (!m || (m.userData && m.userData.toy) || (o.only && !o.only(n, m))) return m;
      const nm = m.name || '', hit = BYNAME.find(([r]) => r.test(nm)), kind = hit ? hit[1] : /Glow/i.test(nm) ? 'glow' : o.kind || 'plastic';
      if (m.map) m.map.colorSpace = THREE.SRGBColorSpace;
      return toyMaterial(kind, { color: m.color ? m.color.getHex() : 0xffffff, map: m.map || null, vertexColors: !!n.geometry.getAttribute('color') && (m.vertexColors || /M_Toy/i.test(nm)), side: m.side === THREE.DoubleSide ? THREE.DoubleSide : THREE.FrontSide,
        transparent: kind !== 'glass' && m.transparent, opacity: (m.transparent || kind === 'glass') && m.opacity < 1 ? m.opacity : undefined, alphaTest: m.alphaTest || 0, own: o.own, kick, low: kind === 'snow' ? o.low : undefined, plain: kind === 'snow' ? o.plain ?? 1 : undefined, flood: kind === 'snow' ? o.flood : undefined, keep: o.keep || 0, sway: o.sway || 0, swayH: o.swayH || 1,
        cap: o.cap ?? (m.map && kind === 'plastic' ? 0.1 : undefined) });   // (a painted body has its own light and dark: half the highlight)
    });
    n.material = arr ? ms : ms[0]; if (o.cast === false) { n.castShadow = false; n.userData.noCast = true; }
  });
  return root;
}
// new colours for one mesh ("one mesh, colours by swap"): vertex colours near a `from` colour take the `to` colour and keep their painted light and dark.
// swapColors(geometry, [[0xff9130, 0x2f6bff], …]) gives a copy
export function swapColors(geo, pairs) {
  const g = geo.clone(), a = g.getAttribute('color'); if (!a) return g;
  const lum = (c) => c.r * 0.3 + c.g * 0.55 + c.b * 0.15, F = pairs.map(([f, t]) => { const F0 = C(f); return { h: F0.getHSL({}), l: lum(F0), to: C(t) }; }), c = new THREE.Color(), h = {}, out = new Float32Array(a.count * 3);
  for (let i = 0; i < a.count; i++) {
    c.fromBufferAttribute(a, i); c.getHSL(h); let best = null, bd = 0.2;
    for (const q of F) { let dh = Math.abs(q.h.h - h.h); dh = Math.min(dh, 1 - dh); const d = dh * 2.2 * Math.min(q.h.s, h.s) + Math.abs(q.h.s - h.s) * 0.35 + Math.abs(q.h.l - h.l) * 0.35; if (d < bd) { bd = d; best = q; } }
    if (best) { const k = Math.min(1.35, Math.max(0.3, lum(c) / Math.max(0.02, best.l))); c.copy(best.to).multiplyScalar(k); }
    c.toArray(out, i * 3);
  }
  g.setAttribute('color', new THREE.BufferAttribute(out, 3)); return g;
}

// ---------- many pieces of a kit, drawn cheaply: one instanced draw per piece and detail level, only what the lens can see, the near ones in full detail
//   const F = makeField(E, gltf.scene, items, { lod: { meadow_tree_round_01: [16, 40] }, far: 150, sway: { meadow_tree_round_01: [0.05, 4.4] }, shade: SH });
//   info: the kit's .json (lod_from, shadow { r, h, rx, rz } of every piece): then lod is not needed and the shade has the right size
//   items: [{ piece, x, y, z, yaw, scale, tint }]   piece = the node's name without _LOD1 .. _LOD4 (as many levels as the kit has); tint = a colour it is multiplied with (0xffffff = none; small changes keep a wood from looking cloned)
//   budget: triangles the field may use (46,000, on Low 30,000): when the lens sees more wood than that, the lighter versions begin nearer, until it fits. Small things (under 0.9 m) end at 55 m
//   F.update();   every frame, after the camera has moved. F.tris, F.drawn = what it drew, F.k = how near the lighter versions begin now (1 = as the kit says)
export function makeField(E, kit, items, o = {}) {
  kit.updateMatrixWorld(true); const K = new Map(), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), V = new THREE.Vector3(), S = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0), f = new THREE.Vector3(), lastP = new THREE.Vector3(1e9, 0, 0), lastF = new THREE.Vector3(), white = new THREE.Color(1, 1, 1), box = new THREE.Box3();
  const by = {}; for (const it of items) (by[it.piece] = by[it.piece] || []).push(it);
  for (const [name, L] of Object.entries(by)) {
    const inf = o.info && (o.info.pieces || o.info)[name], node = kit.getObjectByName(name); if (!node) { console.warn('toy field: no piece', name); continue; } const sw = (o.sway && o.sway[name]) || null, lv = [0, 1, 2, 3, 4].map((l) => (l ? kit.getObjectByName(`${name}_LOD${l}`) : node)).filter(Boolean), inv = new THREE.Matrix4();
    const levels = lv.map((nd, l) => { inv.copy(nd.matrixWorld).invert(); const parts = []; nd.traverse((m) => { if (!m.isMesh || (l === 0 && /_LOD\d/.test(m.name + (m.parent ? m.parent.name : '')))) return; const one = new THREE.Object3D(); const c = m.clone(false); one.add(c); applyToy(one, { cast: false, sway: sw ? sw[0] : 0, swayH: sw ? sw[1] : 1 }); const im = new THREE.InstancedMesh(m.geometry, c.material, L.length); im.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(L.length * 3).fill(1), 3); im.instanceMatrix.setUsage(THREE.DynamicDrawUsage); im.frustumCulled = false; im.castShadow = false; im.receiveShadow = false; im.userData.noCast = true; im.count = 0; im.visible = false; im.name = `F_${name}_${l}`; E.scene.add(im); parts.push({ im, loc: new THREE.Matrix4().multiplyMatrices(inv, m.matrixWorld), tri: (m.geometry.index ? m.geometry.index.count : m.geometry.getAttribute('position').count) / 3 }); }); return parts; });
    box.setFromObject(node); const r0 = Math.max(box.max.x - box.min.x, box.max.z - box.min.z) / 2, h0 = box.max.y - box.min.y;
    for (const it of L) { const k = it.scale || 1; it._m = new THREE.Matrix4().compose(V.set(it.x, it.y || 0, it.z), Q.setFromAxisAngle(UP, it.yaw || 0), S.setScalar(k)); it._r = r0 * k; it._c = it.tint != null ? C(it.tint) : white; if (o.shade && !(inf && inf.shadow === null)) { const s = (inf && inf.shadow) || { r: r0 * 0.92, h: h0 }; o.shade.add(it.x, it.z, s.r * k, s.h * k, s.rx ? { rx: s.rx * k, rz: s.rz * k, yaw: it.yaw || 0 } : {}); } }
    K.set(name, { far: h0 < 0.9 ? Math.min(55, o.far || 160) : o.far || 160, L, levels, lod: (o.lod && o.lod[name]) || (inf && inf.lod_from) || [18, 45], h: h0 });
  }
  const BUD = o.budget || (E.Q && E.Q.level === 'low' ? 30000 : 46000), F = { tris: 0, drawn: 0, k: 1, pieces: K,
    update(force) {
      const cam = E.camera; cam.updateMatrixWorld(); const e = cam.matrixWorld.elements; f.set(-e[8], 0, -e[10]).normalize(); V.set(e[12], e[13], e[14]); if (!force && lastP.distanceToSquared(V) < 0.5 && lastF.dot(f) > 0.9998) return; lastP.copy(V); lastF.copy(f);
      const th = Math.tan(cam.fov * Math.PI / 360) * cam.aspect * 1.08 + 0.05, qd = (E.Q && E.Q.dist) || 1, px = V.x, pz = V.z; if (F.tris > BUD) F.k = Math.max(0.12, F.k * (F.tris > BUD * 1.25 ? 0.8 : 0.95)); else if (F.tris < BUD * 0.86 && F.k < 1) F.k = Math.min(1, F.k * 1.03); F.tris = F.drawn = 0;
      for (const g of K.values()) { const n = g.levels.map(() => 0), last = g.levels.length - 1, far = g.far * qd;
        for (const it of g.L) { const dx = it.x - px, dz = it.z - pz, zf = dx * f.x + dz * f.z, r = it._r + 1.5; if (zf < -r || zf > far) continue; if (Math.abs(dx * -f.z + dz * f.x) > Math.max(0, zf + r) * th + r) continue; let l = 0; while (l < last && zf >= (g.lod[l] ?? 1e9) * F.k) l++; const j = n[l]++; for (const p of g.levels[l]) { p.im.setMatrixAt(j, M4.multiplyMatrices(it._m, p.loc)); p.im.instanceColor.setXYZ(j, it._c.r, it._c.g, it._c.b); } }
        g.levels.forEach((ps, l) => { for (const p of ps) { p.im.count = n[l]; p.im.visible = n[l] > 0; if (n[l]) { p.im.instanceMatrix.needsUpdate = true; p.im.instanceColor.needsUpdate = true; F.tris += n[l] * p.tri; F.drawn++; } } }); } },
    dispose() { for (const g of K.values()) for (const ps of g.levels) for (const p of ps) { E.scene.remove(p.im); p.im.dispose(); } } };
  return F;
}

// ---------- shapes made by code in the same style
// roundBox(w, h, d, r, seg): a rounded box whose flat sides stay flat and whose edges are round and smooth (the guide's bevel with weighted normals), foot at y = 0.
// seg 1 = 108 triangles (a normal prop), seg 2 = 300 (a hero prop close to the camera)
export function roundBox(w, h, d, r = Math.min(w, h, d) * 0.12, seg = 1) {
  const n = seg * 2 + 1, g = new THREE.BoxGeometry(1, 1, 1, n, n, n), p = g.getAttribute('position'), nn = g.getAttribute('normal'), H = [w / 2, h / 2, d / 2], e = new THREE.Vector3(), q = [0, 0, 0]; r = Math.min(r, ...H);
  for (let i = 0; i < p.count; i++) {
    const s = [p.getX(i), p.getY(i), p.getZ(i)];
    for (let k = 0; k < 3; k++) { const j = Math.round((s[k] + 0.5) * n), low = j <= seg, v = low ? j / seg - 1 : (j - seg - 1) / seg; q[k] = (low ? -1 : 1) * (H[k] - r); e.setComponent(k, Math.tan(v * Math.PI / 4)); }
    e.normalize(); p.setXYZ(i, q[0] + e.x * r, q[1] + e.y * r + h / 2, q[2] + e.z * r); nn.setXYZ(i, e.x, e.y, e.z);
  }
  g.computeBoundingSphere(); return g;
}
// paint(geo, colour, { y0, y1 }): the guide's gradient trick into the vertex colours: the top 10% lighter and warmer, the bottom 15% darker and more violet
export function paint(geo, color, o = {}) {
  const p = geo.getAttribute('position'); geo.computeBoundingBox(); const y0 = o.y0 ?? geo.boundingBox.min.y, y1 = o.y1 ?? geo.boundingBox.max.y, b = C(color), top = b.clone().multiply(LIN(1.18, 1.14, 1.0)), bot = b.clone().multiply(LIN(0.7, 0.64, 0.88)), c = new THREE.Color(), a = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) { const t = Math.min(1, Math.max(0, (p.getY(i) - y0) / Math.max(1e-6, y1 - y0))); if (t < 0.5) c.copy(bot).lerp(b, Math.min(1, t * 2.6)); else c.copy(b).lerp(top, (t - 0.5) * 2); c.toArray(a, i * 3); }
  geo.setAttribute('color', new THREE.BufferAttribute(a, 3)); return geo;
}

// ---------- contact patches: a small soft violet patch under everything that stands or rides; under a moving thing it shrinks as it rises. One draw call
// const B = makeBlobs(E.scene, 24); B.set(i, x, groundY, z, radius, heightAboveGround, groundNormal); B.hide(i)
export function makeBlobs(scene, n = 32, o = {}) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d'), q = g.createRadialGradient(32, 32, 0, 32, 32, 32); q.addColorStop(0, 'rgba(255,255,255,1)'); q.addColorStop(0.45, 'rgba(255,255,255,.72)'); q.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = q; g.fillRect(0, 0, 64, 64);
  const m = new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), color: o.color ?? 0x3a2a78, transparent: true, opacity: o.opacity ?? 0.5, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), pg = new THREE.PlaneGeometry(2, 2); pg.rotateX(-Math.PI / 2);
  const im = new THREE.InstancedMesh(pg, m, n), M = new THREE.Matrix4(), Q = new THREE.Quaternion(), P = new THREE.Vector3(), S = new THREE.Vector3(), UP = new THREE.Vector3(0, 1, 0);
  im.frustumCulled = false; im.userData.noCast = true; im.renderOrder = 1; im.name = 'toyBlobs'; M.makeScale(0, 0, 0); for (let i = 0; i < n; i++) im.setMatrixAt(i, M); scene.add(im);
  return { mesh: im,
    set(i, x, y, z, r = 0.6, h = 0, nrm = null) { const k = Math.max(0, r * (1 - h / (o.reach ?? 6))); if (nrm) Q.setFromUnitVectors(UP, nrm); else Q.identity(); M.compose(P.set(x, y + 0.02, z), Q, S.set(k, 1, k)); im.setMatrixAt(i, M); im.instanceMatrix.needsUpdate = true; },
    hide(i) { M.makeScale(0, 0, 0); im.setMatrixAt(i, M); im.instanceMatrix.needsUpdate = true; }, count(k) { im.count = k; } };
}

// ---------- the sky: three colours, the lightest part behind the path, big round clouds (one small picture, drawn once, tinted per world, four times round)
let CLOUDS = null;
function clouds() {
  if (CLOUDS) return CLOUDS; const W = 1536, H = 384, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d');
  // red = how much light, alpha = the cloud: a flat foot, big round heads, light from the top left, a darker belly
  const puff = (cx, by, s, L) => {
    const u = document.createElement('canvas'); u.width = W; u.height = H; const x = u.getContext('2d'), wd = Math.max(...L.map(([a, , r]) => Math.abs(a) + r)) * s; x.fillStyle = 'rgb(120,0,0)'; x.beginPath();
    for (const [a, b, r] of L) { x.moveTo(cx + a * s + r * s, by - b * s); x.arc(cx + a * s, by - b * s, r * s, 0, 7); } x.fill(); x.beginPath(); x.roundRect(cx - wd * 1.02, by - s * 0.5, wd * 2.04, s * 0.5, s * 0.25); x.fill(); x.clearRect(0, by, W, H);
    x.globalCompositeOperation = 'source-atop';
    for (const [a, b, r] of L) { const px = cx + a * s, py = by - b * s, R = r * s, q = x.createRadialGradient(px - R * 0.3, py - R * 0.42, R * 0.1, px, py, R * 1.04); q.addColorStop(0, 'rgba(255,0,0,1)'); q.addColorStop(0.6, 'rgba(240,0,0,.92)'); q.addColorStop(1, 'rgba(180,0,0,0)'); x.fillStyle = q; x.beginPath(); x.arc(px, py, R, 0, 7); x.fill(); }
    const f = x.createLinearGradient(0, by - s * 0.75, 0, by); f.addColorStop(0, 'rgba(110,0,0,0)'); f.addColorStop(1, 'rgba(95,0,0,.8)'); x.fillStyle = f; x.fillRect(0, by - s * 0.75, W, s * 0.75); g.drawImage(u, 0, 0); };
  const A = [[-1.15, 0.42, 0.52], [-0.45, 0.72, 0.78], [0.42, 0.62, 0.66], [1.1, 0.4, 0.48]], B = [[-0.8, 0.42, 0.5], [0, 0.66, 0.72], [0.85, 0.42, 0.5]], D = [[-1.5, 0.38, 0.44], [-0.8, 0.62, 0.66], [0.1, 0.84, 0.86], [0.95, 0.56, 0.62], [1.6, 0.34, 0.4]];
  puff(190, 318, 66, D); puff(560, 222, 46, B); puff(900, 300, 58, A); puff(1300, 246, 62, D);
  const t = new THREE.CanvasTexture(c); t.wrapS = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.premultiplyAlpha = false; t.anisotropy = 2; return (CLOUDS = t);
}
const SKY_FS = `uniform vec3 uTop, uMid, uHor, uCl, uClS, uAhead; uniform float uClA, uDrift, uDark, uStar, uGlK; uniform vec3 uGlC, uSunD; uniform sampler2D tCl; varying vec3 vD;
  void main() { vec3 d = normalize(vD); float e = d.y, ah = max(0.0, dot(normalize(d.xz + 1e-5), uAhead.xz)); ah *= ah;
    vec3 c = mix(uHor, uMid, smoothstep(0.0, 0.15 + 0.07 * ah, e)); c = mix(c, uTop, smoothstep(0.14, 0.62, e));
    c = mix(c, mix(uHor, vec3(1.0), 0.4 * (1.0 - uDark)), ah * 0.45 * (1.0 - smoothstep(0.0, 0.16, abs(e - 0.01))));
    if (uGlK > 0.0) { float s = max(0.0, dot(d, uSunD)); c += uGlC * uGlK * (0.42 * pow(s, 9.0) + 0.5 * pow(s, 90.0) + 1.6 * smoothstep(0.99925, 0.9997, s)); }   // (the low sun itself and the light round it)
    if (uStar > 0.0 && e > 0.02) { vec2 q = d.xz / (0.35 + e) * 34.0, i = floor(q); float h = fract(sin(dot(i, vec2(12.9898, 78.233))) * 43758.5453); vec2 o = fract(vec2(h * 17.3, h * 53.9)) * 0.7 + 0.15; c += vec3(0.85, 0.9, 1.0) * uStar * step(0.62, h) * (0.35 + 0.65 * fract(h * 31.0)) * smoothstep(0.09, 0.03, length(fract(q) - o)) * smoothstep(0.04, 0.3, e); }
    float v = (e - 0.02) / 0.36, g = length(vec2(dFdx(e), dFdy(e)));
    if (uClA > 0.01 && v > 0.0 && v < 1.0) { float u = atan(d.x, -d.z) / 1.5707963 + uDrift; vec4 k = textureGrad(tCl, vec2(u, v), vec2(g * 0.64, 0.0), vec2(0.0, g * 2.78));
      float w = clamp(g * 40.0, 0.06, 0.45); vec3 cc = mix(uClS, uCl, smoothstep(0.36, 0.86, k.r)); c = mix(c, mix(cc, uHor, 0.3 * (1.0 - v)), smoothstep(0.5 - w, 0.5 + w, k.a) * uClA); }
    gl_FragColor = vec4(c, 1.0);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

// ---------- the worlds in the engine's own light (mood.js): the sun and its height, the sky light, the haze, a neutral grade. The sun's side comes from the game's light.sunDir
const sunTint = (h, warm = 0.34) => { const c = C(h), l = c.r * 0.2126 + c.g * 0.7152 + c.b * 0.0722; return c.multiplyScalar(1 / Math.max(0.2, l)).lerp(LIN(1, 1, 1), 1 - warm); };   // (the sun's warmth, not its brightness: a lit side stays its own colour)
for (const [n, w] of Object.entries(WORLDS)) MOODS['toy-' + n] = { top: w.skies[0], hor: w.skies[2], ridge: [w.skies[2], w.skies[2], w.skies[2]], sun: w.sun[0], sunI: w.dark ? 1.6 : 2.6, sunEl: Math.sin(w.sun[1] * Math.PI / 180), sunK: 0, sunAz: 0,
  hemiSky: w.dark ? w.skies[2] : 0xbfe3ff, hemiGround: w.dark ? w.shadow : 0x8a78c8, hemi: w.dark ? 1.4 : 1.1, rim: 0xffedc7, rimI: 0.5, exposure: 1, fogK: 1, flakes: 0, flakeA: 0, grade: { sat: 1, warm: 0, gold: 0, vig: w.vig || 0, con: 0, blur: 0, glow: 0 } };
// the fitted shade, leaning a little toward the world's own shadow colour
function shadeOf(w) { const s = C(w.shadow), l = Math.max(0.02, s.r * 0.3 + s.g * 0.5 + s.b * 0.2), k = w.lean || 0.16, sh = [s.r, s.g, s.b]; const so = w.soft || 1; return [LIN(...SHADE.M.map((v, i) => so * v * (1 - k + k * Math.min(2.2, sh[i] / l)) * (w.dark ? 0.8 : 1))), LIN(...SHADE.A.map((v) => v * (w.air ?? (w.dark ? 0.6 : 1))))]; }
// for a game that keeps its own light (Aqua's map): the toy materials learn which tone mapping is on. Once in build(), and again whenever it changes
export function toyTone(renderer) { LIGHT.uTone.value = renderer.toneMapping === THREE.ACESFilmicToneMapping ? Math.max(0.05, renderer.toneMappingExposure) : 0; }

// toyWorld(E, name, o): o.ahead = the direction the path runs (Vector3; the lightest sky is there), o.fog = [near, far] metres, o.tone: false keeps the engine's tone mapping
export function toyWorld(E, name = 'meadow', o = {}) {
  let canK = (WORLDS[name] || {}).canK || 1;   // (a world may want the wood darker than the game says)
  const U = { uTop: { value: C(0) }, uMid: { value: C(0) }, uHor: { value: C(0) }, uCl: { value: C(0) }, uClS: { value: C(0) }, uAhead: { value: new THREE.Vector3(0, 0, -1) }, uClA: { value: 0 }, uDrift: { value: 0 }, uDark: { value: 0 }, uStar: { value: 0 }, uGlK: { value: 0 }, uGlC: { value: C(0) }, uSunD: { value: new THREE.Vector3(0.8, 0.3, 0) }, tCl: { value: clouds() } };
  const sky = new THREE.Mesh(new THREE.SphereGeometry(100, 16, 10), new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, fog: false, vertexShader: 'varying vec3 vD; void main() { vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.0); gl_Position = p.xyww; }', fragmentShader: SKY_FS }));
  sky.renderOrder = -999; sky.frustumCulled = false; sky.userData.noCast = true; sky.name = 'toySky'; E.scene.add(sky);
  const COLS = ['top', 'mid', 'hor', 'cl', 'cls', 'sun', 'm', 'a', 'rim', 'snL', 'snM', 'snS', 'kA', 'kB', 'lamp', 'gl', 'dim', 'fL', 'fM', 'fS'], TO = [U.uTop, U.uMid, U.uHor, U.uCl, U.uClS, LIGHT.uSunC, LIGHT.uShM, LIGHT.uShA, LIGHT.uRimC, LIGHT.uSnL, LIGHT.uSnM, LIGHT.uSnS, LIGHT.uKickA, LIGHT.uKickB, LIGHT.uLampC, U.uGlC, LIGHT.uDim, LIGHT.uFlL, LIGHT.uFlM, LIGHT.uFlS],
    NUMS = ['fl', 'lk', 'lh', 'glit', 'rel', 'stars', 'gk', 'fk', 'spot'], TN = [LIGHT.uFloodK, LIGHT.uLampK, LIGHT.uLampH, LIGHT.uGlit, LIGHT.uRel, U.uStar, U.uGlK, LIGHT.uFarK, LIGHT.uSpotK], dist = (E.Q && E.Q.dist) || 1;
  const snap = (n) => { const w = WORLDS[n] || WORLDS.meadow, [m, a] = shadeOf(w), cl = C(w.cloud); return { top: C(w.skies[0]), mid: C(w.skies[1]), hor: C(w.skies[2]), cl, cls: cl.clone().multiply(LIN(0.6, 0.68, 0.96)), cla: w.clouds, dark: w.dark ? 1 : 0, can: w.canopy || 0, sun: sunTint(w.sun[0], w.warm), m, a, rim: C(w.rimC ?? 0xffedc7), rw: w.rim || 1, deep: w.deep || 0, gr: w.grade || [0, 0, 0, 0], snL: C(w.snow ? w.snow[0] : 0xffffff), snM: C(w.snow ? w.snow[1] : 0xeaf2ff), snS: C(w.snow ? w.snow[2] : 0x8f9fe0), kA: w.kick ? C(w.kick[0]) : LIN(1.0, 0.70, 0.27), kB: w.kick ? C(w.kick[1]).multiplyScalar(0.55) : LIN(0.10, 0.20, 0.42), lamp: C(w.lamp || 0), gl: C(w.glow ? w.glow[0] : 0), fl: w.flood ? 1 : 0, fL: C(w.flood ? w.flood[0] : 0xffffff), fM: C(w.flood ? w.flood[1] : 0xd8e2ff), fS: C(w.flood ? w.flood[2] : 0x5a72dc), lk: w.lampK ?? 1, lh: w.lampH ?? 0, dim: C(w.dim ?? 0xffffff), glit: w.glit ?? 0.6, rel: w.rel ?? 0.8, stars: w.stars || 0, gk: w.glow ? w.glow[1] : 0, fk: w.farK ?? 1, spot: w.spot || 0, dap: w.dap || [1.2, 1, 1], fog: (o.fogs && o.fogs[n]) || o.fog || null }; };
  let A = snap(name), B = A, k = 1, dur = 1, cur = name; const fogC = new THREE.Color(), L = (a, b, t) => a + (b - a) * t;
  const write = (t) => {
    COLS.forEach((f, i) => TO[i].value.copy(A[f]).lerp(B[f], t)); NUMS.forEach((f, i) => { TN[i].value = L(A[f], B[f], t); }); U.uClA.value = L(A.cla, B.cla, t); U.uDark.value = L(A.dark, B.dark, t); LIGHT.uCanopy.value = L(A.can, B.can, t); LIGHT.uRimW.value = L(A.rw, B.rw, t); LIGHT.uDeep.value = L(A.deep, B.deep, t); LIGHT.uDapK.value.set(...[0, 1, 2].map((i) => L(A.dap[i], B.dap[i], t))); LIGHT.uGrade.value.set(...[0, 1, 2, 3].map((i) => L(A.gr[i], B.gr[i], t))); fogC.copy(U.uHor.value);
    const F = E.scene.fog; if (F) { F.color.copy(fogC); if (A.fog && B.fog) { F.near = L(A.fog[0], B.fog[0], t) * dist; F.far = L(A.fog[1], B.fog[1], t) * dist; } } if (E.fogColor != null) E.fogColor = fogC.getHex(); };
  const mood = (n, s) => { const M = E.moodc; if (M && M.to) { if (M.mesh) M.mesh.visible = false; if (M.name !== 'toy-' + n) M.to('toy-' + n, s); } };
  const W = {
    sky, U, get name() { return cur; }, get def() { return WORLDS[cur]; },
    fadeTo(n, secs = 2.5) { canK = (WORLDS[n] || {}).canK || 1;
      if (!WORLDS[n] || n === cur) return; const t = k * k * (3 - 2 * k), mid = { ...B }; if (k < 1) { for (const f of COLS) mid[f] = A[f].clone().lerp(B[f], t); for (const f of NUMS) mid[f] = L(A[f], B[f], t); mid.cla = L(A.cla, B.cla, t); mid.dark = L(A.dark, B.dark, t); mid.can = L(A.can, B.can, t); mid.rw = L(A.rw, B.rw, t); mid.deep = L(A.deep, B.deep, t); mid.dap = [0, 1, 2].map((i) => L(A.dap[i], B.dap[i], t)); mid.gr = [0, 1, 2, 3].map((i) => L(A.gr[i], B.gr[i], t)); if (A.fog && B.fog) mid.fog = [0, 1].map((i) => L(A.fog[i], B.fog[i], t)); }
      A = mid; B = snap(n); cur = n; k = 0; dur = Math.max(0.01, secs); mood(n, secs); },
    canopy(v) { LIGHT.uCanopy.value = Math.min(0.75, v * canK); },   // (thick pines 0.5, an open clearing 0.1: change it slowly along the way)
    ahead(v) { U.uAhead.value.set(v.x, 0, v.z).normalize(); },
    push(x, y, z, on = 1) { LIGHT.uPush.value.set(x, y, z, on); },   // (the rider's place: grass and leaves bend away from him)
    update(dt) {
      LIGHT.uTime.value += dt; if (E.sun) { const a = E.sun.position, b = E.sun.target.position, l = Math.hypot(a.x - b.x, a.z - b.z); if (l > 0.01) LIGHT.uSunXZ.value.set((a.x - b.x) / l, (a.z - b.z) / l); U.uSunD.value.copy(a).sub(b).normalize(); } U.uDrift.value += dt * 0.0012; if (o.tone !== false && E.renderer.toneMapping !== THREE.NoToneMapping) E.renderer.toneMapping = THREE.NoToneMapping; toyTone(E.renderer);
      if (k < 1) { k = Math.min(1, k + dt / dur); write(k * k * (3 - 2 * k)); if (k >= 1) A = B; } },
    dispose() { E.scene.remove(sky); sky.geometry.dispose(); sky.material.dispose(); },
  };
  if (o.ahead) W.ahead(o.ahead); write(1); mood(name, 0.01); W.update(0); return W;
}
