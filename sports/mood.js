// Foxino Sports moods (2026-12-15, Michal's style guide "Portrait mobile game style guide": "mood through light and palette swaps",
// "colour does the heavy lifting", "fog in the sky colour", "a MoodController with 4–6 presets ... blending over 2–3 seconds").
//  · MOODS: day, morning, sunset, night, snowfall. Each is a small palette: a sky gradient, three flat mountain ridges (far = pale,
//    near = deeper; their feet melt into the horizon haze, like the Alto games), the fog in the horizon colour, one sun (or moon), the
//    sky/ground light, a rim light for the riders and the grade.
//  · makeMood(ctx, name): draws the sky dome (no picture: a gradient and ridges in one shader, infinitely far) and sets the lights;
//    .to(name, secs) blends to another mood; .update(dt) runs the blend (it writes nothing once the blend is done, so a sport's own
//    light changes still win).
import * as THREE from '/penalty/lib/three.module.min.js';

export const MOODS = {
  // clear blue day: white snow with blue shadows; the riders' colours are the loudest thing on screen
  day: { top: 0x1a66d6, hor: 0xb2dcff, ridge: [0x9cc8f0, 0x74a8e6, 0x5689d6], sun: 0xfff1dc, sunI: 3.0, sunEl: 0.62, sunK: 0.55, sunAz: 3.14,
    hemiSky: 0xd8ebff, hemiGround: 0x9aaad0, hemi: 1.05, rim: 0xffffff, rimI: 0.55, exposure: 1.0, fogK: 1.0,
    grade: { sat: 1.12, warm: 0.2, gold: 0, vig: 0.45, con: 0.08, blur: 0, glow: 0 } },
  // early morning: peach horizon, lavender mountains, the snow takes a soft peach-lilac
  morning: { top: 0x6b98ec, hor: 0xffdcc6, ridge: [0xeec4c8, 0xc9a2c8, 0x9c86c0], sun: 0xffd4aa, sunI: 2.8, sunEl: 0.3, sunK: 0.9, sunAz: 1.2,
    hemiSky: 0xc9d1ff, hemiGround: 0xb69cb6, hemi: 0.85, rim: 0xffc79c, rimI: 0.85, exposure: 1.0, fogK: 1.0,
    grade: { sat: 1.1, warm: 0.6, gold: 0.15, vig: 0.6, con: 0.05, blur: 0, glow: 0 } },
  // sunset: the golden hour Michal asked for on 2026-12-02, as a mood among the others now
  sunset: { top: 0x4a3ea6, hor: 0xffb47e, ridge: [0xdc8f96, 0xa66a98, 0x6c4888], sun: 0xffa45e, sunI: 3.0, sunEl: 0.16, sunK: 1.0,
    hemiSky: 0x9ca2ff, hemiGround: 0x8c76a0, hemi: 0.65, rim: 0xff9a60, rimI: 1.05, exposure: 0.93, fogK: 1.0,
    grade: { sat: 1.14, warm: 0.5, gold: 0.8, vig: 0.9, con: 0.04, blur: 0, glow: 0.4 } },
  // night: deep blue and purple, stars, a cool moon; the lamps and lit windows glow
  night: { top: 0x070b33, hor: 0x2a3886, ridge: [0x27317c, 0x1b2468, 0x121952], sun: 0xb4c6ff, sunI: 1.2, sunEl: 0.55, sunK: 0.45, sunAz: 2.6, moon: 1, stars: 1,
    hemiSky: 0x6f86de, hemiGround: 0x1c2152, hemi: 0.7, rim: 0x9fb8ff, rimI: 1.25, exposure: 1.08, fogK: 0.9,
    grade: { sat: 1.1, warm: 0, gold: 0, vig: 1.0, con: 0.06, blur: 0, glow: 1.0 } },
  // canyon (2026-12-15, Canyon Flight): a warm desert afternoon: a deep blue sky over a peach haze, terracotta mesas, no snow
  canyon: { top: 0x2a72d8, hor: 0xffd2a6, ridge: [0xeaa77c, 0xd4805a, 0xb15f45], sun: 0xffe2b8, sunI: 3.0, sunEl: 0.5, sunK: 0.7, sunAz: 2.6,
    hemiSky: 0xcfe2ff, hemiGround: 0xc98a64, hemi: 0.95, rim: 0xffe6c8, rimI: 0.7, exposure: 1.0, fogK: 1.0, flakes: 0, flakeA: 0,
    grade: { sat: 1.1, warm: 0.4, gold: 0.1, vig: 0.5, con: 0.06, blur: 0, glow: 0 } },
  // snowfall: soft grey-blue, the haze comes close, lots of flakes
  snowfall: { top: 0x9daecf, hor: 0xe1e6f0, ridge: [0xd0d7e7, 0xbac3da, 0xa3adca], sun: 0xf2f5ff, sunI: 1.7, sunEl: 0.6, sunK: 0, sunAz: 3.14,
    hemiSky: 0xe6edff, hemiGround: 0xa6afc8, hemi: 1.2, rim: 0xffffff, rimI: 0.4, exposure: 1.0, fogK: 0.55, flakes: 1100, flakeA: 0.85,
    grade: { sat: 1.0, warm: 0, gold: 0, vig: 0.4, con: 0, blur: 0, glow: 0 } },
  // city (2026-12-17 overnight, BMX, from C2): a violet sky over a warm orange horizon, the low sun from the side, no snow
  city: { top: 0x3c3aa8, hor: 0xffae78, ridge: [0xe39a8e, 0xa874a0, 0x5c4c90], sun: 0xffb46e, sunI: 3.0, sunEl: 0.22, sunK: 0.9, sunAz: 2.2,
    hemiSky: 0xb0b6ff, hemiGround: 0xa08292, hemi: 0.85, rim: 0xffa66a, rimI: 1.0, exposure: 0.98, fogK: 1.0, flakes: 0, flakeA: 0,
    grade: { sat: 1.14, warm: 0.45, gold: 0.55, vig: 0.75, con: 0.05, blur: 0, glow: 0.3 } },
  // alpine (2026-12-17 overnight, Mountain Climb, from C3): white-capped ridges, crisp blue, sun on the wall
  alpine: { top: 0x1f5fd0, hor: 0xcfe6ff, ridge: [0xeef4fb, 0xbccde6, 0x90a9d2], sun: 0xfff3e0, sunI: 3.1, sunEl: 0.55, sunK: 0.6, sunAz: 3.14,
    hemiSky: 0xdcecff, hemiGround: 0x8f9c86, hemi: 1.0, rim: 0xffffff, rimI: 0.6, exposure: 1.0, fogK: 1.1, flakes: 0, flakeA: 0,
    grade: { sat: 1.12, warm: 0.25, gold: 0, vig: 0.45, con: 0.08, blur: 0, glow: 0 } },
  // (2026-12-17 overnight: JetSki, from C1)
  ocean: { top: 0x1670d8, hor: 0xbfeaff, ridge: [0x8fd0ea, 0x63b0dc, 0x3f8cc8], sun: 0xfff4e2, sunI: 3.1, sunEl: 0.58, sunK: 0.6, sunAz: 2.8,
    hemiSky: 0xd6f1ff, hemiGround: 0x5aa6c8, hemi: 1.1, rim: 0xffffff, rimI: 0.6, exposure: 1.02, fogK: 1.1, flakes: 0, flakeA: 0,
    grade: { sat: 1.15, warm: 0.15, gold: 0, vig: 0.4, con: 0.08, blur: 0, glow: 0 } },
};
export const MOOD_NAMES = Object.keys(MOODS);

const SKY_FS = `uniform vec3 uTop, uHor, uR0, uR1, uR2, uSun, uSunC; uniform float uSunK, uMoon, uStars, uSeed; varying vec3 vD;
  float ridge(float az, float s) {   // a mountain line round the whole circle: whole-number frequencies, so it meets itself at the back
    float h = .5 * sin(3. * az + s) + .26 * sin(7. * az + s * 2.3) + .14 * sin(13. * az + s * 3.7) + .07 * sin(29. * az + s * 1.3) + .035 * sin(61. * az + s * .7);
    return pow(clamp(h * .55 + .5, 0., 1.), 1.6); }
  float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  void main() { vec3 d = normalize(vD); float el = d.y, az = atan(d.x, -d.z);
    vec3 c = mix(uHor, uTop, pow(smoothstep(-.02, .5, el), .62));
    if (uStars > 0.) { vec2 g = vec2(az * 60., el * 90.); vec2 cell = floor(g); float h = h21(cell + uSeed); vec2 f = fract(g) - .5;
      c += vec3(.9, .95, 1.) * step(.985, h) * smoothstep(.18, .0, length(f)) * smoothstep(.05, .3, el) * uStars * (.6 + .4 * h21(cell * 1.7)); }
    float s = max(dot(d, uSun), 0.);
    if (uMoon > .5) c += uSunC * (smoothstep(.99935, .9996, s) * 1.4 + pow(s, 300.) * .25 + pow(s, 30.) * .08) * uSunK;
    else c += uSunC * (smoothstep(.9983, .9988, s) * 2.2 + pow(s, 700.) * .8 + pow(s, 45.) * .35 + pow(s, 6.) * .12) * uSunK;
    // three flat ridges, far to near; each foot melts into the haze
    float h0 = .05 + .17 * ridge(az, uSeed), h1 = .03 + .11 * ridge(az, uSeed + 2.1), h2 = .012 + .06 * ridge(az, uSeed + 4.7);
    if (el < h0) c = mix(uHor, uR0, smoothstep(-.01, h0 * .7, el));
    if (el < h1) c = mix(uHor, uR1, smoothstep(-.012, h1 * .6, el));
    if (el < h2) c = mix(uHor, uR2, smoothstep(-.014, h2 * .5, el));
    if (el < -.015) c = uHor;
    gl_FragColor = vec4(c, 1.0);
    #include <colorspace_fragment>
  }`;

export function makeMood({ scene, renderer, hemi, sun, rim, post, sunDir, onFog }, name = 'day', seed = 1.7) {
  const U = { uTop: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uR0: { value: new THREE.Color() }, uR1: { value: new THREE.Color() }, uR2: { value: new THREE.Color() },
    uSun: { value: new THREE.Vector3(0, 1, 0) }, uSunC: { value: new THREE.Color() }, uSunK: { value: 1 }, uMoon: { value: 0 }, uStars: { value: 0 }, uSeed: { value: seed } };
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(100, 48, 24), new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, depthTest: true, fog: false,
    vertexShader: 'varying vec3 vD; void main() { vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.0); gl_Position = p.xyww; }', fragmentShader: SKY_FS }));
  mesh.renderOrder = -1000; mesh.frustumCulled = false; mesh.userData.moodSky = 1; scene.add(mesh);
  const az0 = Math.atan2(sunDir ? sunDir.z : 0.8, sunDir ? sunDir.x : -0.4), az = new THREE.Vector2();
  const cur = { name, fog: new THREE.Color(), n: {} }, from = {}, to = {}; let k = 1, dur = 0;
  const COLS = ['top', 'hor', 'sun', 'hemiSky', 'hemiGround', 'rim'], NUMS = ['sunI', 'sunEl', 'sunK', 'sunAz', 'hemi', 'rimI', 'exposure', 'stars', 'moon'];
  const GR = ['sat', 'warm', 'gold', 'vig', 'con', 'glow'];
  const snap = (m) => { const o = { ridge: m.ridge.map((h) => new THREE.Color(h)), grade: { ...m.grade } }; for (const c of COLS) o[c] = new THREE.Color(m[c]); for (const n of NUMS) o[n] = m[n] ?? 0; return o; };
  let A = snap(MOODS[name] || MOODS.day), B = A;
  const sv = new THREE.Vector3();
  function write(t) {
    const L = (a, b) => a + (b - a) * t, C = (i, a, b) => _c[i].copy(a).lerp(b, t);
    U.uTop.value.copy(C(0, A.top, B.top)); U.uHor.value.copy(C(1, A.hor, B.hor));
    U.uR0.value.copy(C(2, A.ridge[0], B.ridge[0])); U.uR1.value.copy(C(3, A.ridge[1], B.ridge[1])); U.uR2.value.copy(C(4, A.ridge[2], B.ridge[2]));
    const el = L(A.sunEl, B.sunEl), a = az0 + L(A.sunAz, B.sunAz); az.set(Math.cos(a), Math.sin(a)); sv.set(az.x * Math.cos(Math.asin(el)), el, az.y * Math.cos(Math.asin(el))).normalize();
    U.uSun.value.set(sv.x, Math.max(0.05, el * 0.32), sv.z).normalize();   // (the disc sits low in the sky, where a phone in portrait can see it)
    U.uSunC.value.copy(C(5, A.sun, B.sun)); U.uSunK.value = L(A.sunK, B.sunK); U.uMoon.value = t < 0.5 ? A.moon : B.moon; U.uStars.value = L(A.stars, B.stars);
    sun.color.copy(U.uSunC.value); sun.intensity = L(A.sunI, B.sunI); if (sunDir) sunDir.copy(sv);
    hemi.color.copy(C(6, A.hemiSky, B.hemiSky)); hemi.groundColor.copy(C(7, A.hemiGround, B.hemiGround)); hemi.intensity = L(A.hemi, B.hemi);
    rim.color.copy(C(8, A.rim, B.rim)); rim.intensity = L(A.rimI, B.rimI); renderer.toneMappingExposure = L(A.exposure, B.exposure);
    cur.fog.copy(U.uHor.value); if (scene.fog) scene.fog.color.copy(cur.fog); if (onFog) onFog(cur.fog);
    if (post && post.setGrade) { const g = {}; for (const n of GR) g[n] = L(A.grade[n] ?? 0, B.grade[n] ?? 0); g.blur = 0; post.setGrade(g); }
  }
  const _c = Array.from({ length: 9 }, () => new THREE.Color());
  let envRT = null;
  function env() {   // the reflections (water, ice, shiny gear) from this sky
    try { const pm = new THREE.PMREMGenerator(renderer), es = new THREE.Scene(), m2 = mesh.clone(); if (!mesh.geometry.boundingSphere) mesh.geometry.computeBoundingSphere(); m2.geometry = new THREE.SphereGeometry(mesh.geometry.boundingSphere.radius, 16, 8); es.add(m2);   // (2026-12-18: a 256-tri copy of the sky for the six cube faces, not the 2.2k one: the full sky cost 13k triangles in the frame a mood change ends)
      const old = scene.environment, rt = pm.fromScene(es, 0.0, 0.1, 200); scene.environment = rt.texture; pm.dispose(); m2.geometry.dispose();
      if (envRT) envRT.dispose(); else if (old && old.dispose) old.dispose(); envRT = rt; } catch (e) {}   // (23 Dec 2026: the whole target is given back, not only its picture: before, every change of the sky left 768 x 1024 and its depth on the graphics chip, 9 MB)
  }
  write(1); env();
  return {
    mesh, get name() { return cur.name; }, get fog() { return cur.fog; }, get def() { return MOODS[cur.name]; },
    to(n, secs = 2.5) { if (!MOODS[n]) return; A = B === A ? A : snap(MOODS[cur.name]); B = snap(MOODS[n]); cur.name = n; k = 0; dur = Math.max(0.01, secs); },
    update(dt) { if (k >= 1) return false; k = Math.min(1, k + dt / dur); write(k * k * (3 - 2 * k)); if (k >= 1) { A = B; env(); } return true; },
  };
}
