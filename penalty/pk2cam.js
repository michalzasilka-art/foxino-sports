// PENALTY STAR, the new look: sizes and cameras (22 Dec 2026, C2). Metres; x = right as the shooter sees it, y up, z towards the shooter, goal line z = 0.
// Everything that decides where something stands on the screen is here, as plain numbers and functions: the pictures in tests use the same ones as the game.
export const G = { hw: 3.2, h: 2.9, post: 0.08, topZ: -1.2, botZ: -2.0, spot: 9, ball: 0.2, keep: 0.35, bubZ: 1.0, bubR: 0.66 };
// the four bubbles: 0 top left, 1 top right, 2 low left, 3 low right, always as the PLAYER sees them (in goal he looks the other way, so x turns round)
export const BUBBLES = [[-1.95, 2.14], [1.95, 2.14], [-1.95, 0.76], [1.95, 0.76]];
export const FOX_H = 1.55, ROB_H = 1.7;
const D2R = Math.PI / 180, cl = (v, a, b) => Math.max(a, Math.min(b, v)), sm = (a, b, v) => { const t = cl((v - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;

// a lens that stands `D` metres in front of the goal at height h, sees at least `half` metres to each side there (and at least `tall` metres of height in all),
// and has the goal line at `line` of the picture's height (0 top, 1 bottom)
function lens(aspect, { x = 0, h, D, half, tall, line, dir = -1 }) {
  const tv = Math.max(half / D / aspect, tall / 2 / D), pitch = -Math.atan(h / D) - Math.atan((1 - 2 * line) * tv);
  return { pos: [x, h, -dir * D], look: [x, h + Math.tan(pitch) * 10, -dir * D + dir * 10], fov: 2 * Math.atan(tv) / D2R };
}
// wide: 0 = a phone held upright, 1 = on its side, a laptop or the board
export const wideOf = (aspect) => sm(0.72, 1.5, aspect);

// 1. the question while Foxino shoots
export function askShoot(aspect) { const k = wideOf(aspect);
  return lens(aspect, { x: mix(0, 0.35, k), h: mix(1.95, 1.05, k), D: mix(14.7, 17.0, k), half: mix(3.4, 3.6, k), tall: mix(0, 6.4, k), line: mix(0.545, 0.75, k) }); }
// 2. the question while Foxino is in goal. Upright: close behind him, he is big and the ball comes at him between the bubbles, which hang half way to the spot.
//    With room to the sides: the same place a little further back, he fills 40% of the height, the bubbles hang in the goal mouth beside him.
export function askKeep(aspect) { const k = wideOf(aspect), far = k > 0.5;
  return far ? { ...lens(aspect, { x: 0, h: 2.0, D: 4.2, half: 2.9, tall: 3.6, line: 0.935, dir: 1 }), net: 0.2 } : { ...lens(aspect, { x: 0, h: 2.35, D: 3.4, half: 0.97, tall: 0, line: 0.94, dir: 1 }), net: 0.12 }; }
export function bubblesAt(keep, aspect) { const far = wideOf(aspect) > 0.5;
  return BUBBLES.map(([x, y]) => (!keep ? { x, y, z: G.bubZ, r: G.bubR } : far ? { x: -x, y, z: G.bubZ, r: G.bubR } : { x: -Math.sign(x) * 1.44, y: y > 1.4 ? 3.08 : 1.98, z: 5.2, r: 0.5 })); }
// where he stands before the run-up: beside the ball upright, further out to the left when there is room
export function foxStart(aspect) { const k = wideOf(aspect); return [mix(-0.42, Math.max(-1.75, 0.98 - 1.2 * aspect), k), 0, mix(10.9, 10.6, k)]; }   // (a laptop shows less to the sides than a phone: he comes a little nearer, so that all of him is in the picture)
export const ROB_START = [-0.6, 0, 10.8];
// 3. the shot: on the grass behind the ball
export function shotLow(aspect) { const k = wideOf(aspect); return { pos: [mix(0.55, 0.9, k), 0.3, mix(11.3, 11.2, k)], look: [mix(-0.12, -0.3, k), mix(0.95, 0.8, k), 0], fov: mix(56, 36, k) }; }

export function setCam(cam, v, aspect = cam.aspect) { cam.position.set(...v.pos); cam.up.set(0, 1, 0); cam.lookAt(...v.look); if (v.roll) cam.rotateZ(v.roll); if (cam.fov !== v.fov || cam.aspect !== aspect) { cam.fov = v.fov; cam.aspect = aspect; cam.updateProjectionMatrix(); } cam.updateMatrixWorld(); }
