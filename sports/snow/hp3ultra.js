// HALFPIPE EXTREME on ULTRA (23 Dec 2026, C4): what only the Ultra level has and what is made by code. hp3.js loads this file only when ULTRA (/sports/ultra.js) is on: the other levels never see it.
//   fineShadow(E, sun)      a shadow map of 4096 points (2048 on a phone) and a soft edge as in nature: sharp under his board, the softer the higher he flies. Before the first picture
import * as THREE from '/penalty/lib/three.module.min.js';

const TAU = Math.PI * 2;
// Two looks into the shadow map: how far away is what stands before the sun here (8 points), then the edge that wide (20 points), turned for every pixel so that no steps show. Metres, not points: the size of the map only makes it finer.
export function fineShadow(E, sun, size = 4096) {
  if (!sun) return; const c = sun.shadow.camera, W = (c.right - c.left).toFixed(1), D = (c.far - c.near).toFixed(1), S = THREE.ShaderChunk, K = 'shadowmap_pars_fragment', mark = '#if defined( SHADOWMAP_TYPE_PCF )';
  sun.shadow.mapSize.set(size, size); if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } sun.shadow.bias = -0.0003; sun.shadow.normalBias = 0.02;
  if (S[K].includes('ULTRA_SHADOW') || !S[K].includes(mark)) return;
  S[K] = S[K].replace(mark, `#if 1 /* ULTRA_SHADOW */
      float turn = ${TAU.toFixed(5)} * fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(0.06711056, 0.00583715)))), zb = 0.0, nb = 0.0;
      for (int i = 0; i < 8; i++) { float r = sqrt((float(i) + 0.5) / 8.0) * 0.22 / ${W}, a = float(i) * 2.399963 + turn, d = unpackRGBAToDepth(texture2D(shadowMap, shadowCoord.xy + r * vec2(cos(a), sin(a)))); if (d < shadowCoord.z) { zb += d; nb += 1.0; } }
      if (nb > 0.5) { float wide = clamp((shadowCoord.z - zb / nb) * ${D} * 0.045, 0.014, 0.22) / ${W}; shadow = 0.0;
        for (int i = 0; i < 20; i++) { float r = sqrt((float(i) + 0.5) / 20.0) * wide, a = float(i) * 2.399963 + turn; shadow += texture2DCompare(shadowMap, shadowCoord.xy + r * vec2(cos(a), sin(a)), shadowCoord.z); }
        shadow *= 0.05; }
    #elif defined( SHADOWMAP_TYPE_PCF )`);
}
