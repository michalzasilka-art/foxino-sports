import { makePodiumHP } from './podium-halfpipe.js?v=3';   // (2026-12-03: the 3D podium scene at the end of a run)
import { makeFlame } from './flamekit.js?v=1';   // (2026-11-27, R8: Patrik's Flame Kit, copied from Foxino Adventures, for the igloo's campfire)
import { setSnowText, hpuiInstall, trickName, drawSign, SNOW } from './hpui.js?v=4';   // (2026-11-28: the Snowboard text and score look)
import { hpWorld } from './hpworld.js?v=17';
import { MOODS } from '../mood.js?v=4';   // (the same address as engine.js: the same object, so the preset below is there when the engine asks)
// (2026-12-21, lead: "a chain of islands in the sky") Sky Peaks' own sky: his maps' blues, the horizon and the fog clearly blue, no mountain ridges
// (their three colours are the horizon's: the bands melt away), a bright midday sun, a stronger fill and rim so Foxino's purple and orange read from behind
if (!MOODS.skypeaks) MOODS.skypeaks = { top: 0x3f9bef, hor: 0x98ddff, ridge: [0x98ddff, 0x98ddff, 0x98ddff], sun: 0xfff6e8, sunI: 2.0, sunEl: 0.62, sunK: 0, sunAz: 3.14,
  hemiSky: 0xe8f4ff, hemiGround: 0xa8bcd8, hemi: 0.3, rim: 0xffffff, rimI: 1.1, exposure: 1.05, fogK: 1.2, flakes: 0, flakeA: 0, grade: { sat: 1.1, warm: 0, gold: 0, vig: 0.22, con: 0.1, blur: 0, glow: 0 } };   // (2026-12-21, Sky Peaks: the new course's world: islands, clouds, the lanes' models)
const HP2 = !/[?&]hp=old/.test(location.search + (() => { try { return window.parent !== window ? '&' + window.parent.location.search.slice(1) : ''; } catch (e) { return ''; } })());   // (2026-12-21, Michal: "completly redesign ... the halfpipe game": the new course is the game; ?hp=old = the course before)
const HP2_ORDER = ['k1', 'r1', 'r2', 'rv', 'k2', 'k4', 'h2', 'h3', 'p', 'r3', 'r4', 'k3', 'big'];   // (Sky Peaks: one fixed run; the campfire cave rides between the table top and the houses; see models/hp2/course.json)
// (2026-12-22, Michal: "add some interesting jumps, like jumping over a river, or going onto a normal Austrian house that is covered in snow and
// jumping on them") the river jump, and the two houses: k4 = the kicker up onto roof 1, h2 = the hop over the lane (no question), h3 = off roof 2.
// Their places, shapes and flights come from course.json (layout); a roof has no ramp of its own (len 0)
const HP2_MORE = [{ k: 'kick', id: 'rv', name: 'RIVER JUMP', s: 0, len: 5.4, lip: 2.4, w: 4.8, back: 2.2, T: 2.05, H: 3.7, lipC: 0x19c8c0 },
  { k: 'kick', id: 'h2', name: 'ROOF HOP', s: 0, len: 0, lip: 6.6, w: 3.4, back: 0, T: 1.15, H: 1.7, roof: true, noQ: true }, { k: 'kick', id: 'h3', name: 'ROOF DROP', s: 0, len: 0, lip: 7.2, w: 3.4, back: 0, T: 2.2, H: 4.4, roof: true }];
import { tripoLoad, tripoField, tripoTick, tripoReset, tripoLodK, lampGlow, pineImpostor, forestWall, freeBakes, lodTrees } from './tripodress.js?v=4';   // (2026-12-01: the Tripo scene dressing)
// HALFPIPE (the snowboard run): a night course under the floodlights, top to bottom. (2026-11-25, the user: "make there more
// jumps starting with classic jump going on to sliding bar going on to 3 question U ramp and finishing of with 2 question big jump")
//   (2026-11-25, then: "you need to answer a question on the first jump and on the bar. Dont make it all in u ramp make the first and last
//   section outside and the last jump should appear a lot bigger")
//   1. a classic kicker (a question in the air)   2. a candy-cane rail (a question on it): both on the open slope   3. the U-ramp: 3 airs,
//   a question at the top of each   4. out on the open slope again: the BIG AIR, a huge kicker, one long jump, 2 questions in the air. Right words = big tricks (bigger with every right answer in a row); highest score wins.
// With a friend: each phone shows the friend one kicker-length behind (when you land the first jump, they are just leaving its lip).
// (2026-11-25, the user: "longer map surrounded by deep forest, with more unique jumps, so one run equals 12 questions") the course, top to
// bottom: kicker · candy-cane rail · box · table-top · the halfpipe (3 airs) · rainbow rail · gap jump · step-up · the BIG AIR (2 questions)
const HITS = 5, QN = HP2 ? 17 : 15;   // (the pipe airs; all the questions)   (2026-11-27, S3, Michal: "Make each now 15 questions long": 3 → 5 pipe airs + the FUN BOX = 15)
const FEAT = [   // the open-slope features in order (s/a: metres down the hill). kick = a kicker (a question in the air), rail = a rail or box (a question on it)
  { k: 'kick', id: 'k1', name: 'KICKER', s: 16, len: 4, lip: 1.0, w: 3.6, back: 1.4, T: 1.05, H: 1.4, lipC: 0x36b5e0 },
  { k: 'rail', id: 'r1', name: 'RAIL', a: 44, b: 57, h: 0.5, look: 'cane' },
  { k: 'rail', id: 'r2', name: 'BOX', a: 72, b: 85, h: 0.42, look: 'box' },
  { k: 'kick', id: 'k2', name: 'TABLE TOP', s: 100, len: 4.5, lip: 1.3, w: 5, table: 6, back: 1.8, T: 1.45, H: 1.9, lipC: 0xffb020, spon: 'face' },
  { k: 'pipe', id: 'p', name: 'HALFPIPE' },
  { k: 'rail', id: 'r4', name: 'FUN BOX', a: 0, b: 12, h: 0.5, look: 'box' },   // (S3: a 4th rail section)
  { k: 'rail', id: 'r3', name: 'RAINBOW RAIL', a: 236, b: 250, h: 0.45, arch: 1.0, look: 'rainbow' },
  { k: 'kick', id: 'k3', name: 'GAP JUMP', s: 268, len: 5, lip: 1.5, w: 4.4, back: 1.6, T: 1.35, H: 1.9, lipC: 0x9a5cf0, spon: 'red', gap: true },
  { k: 'kick', id: 'k4', name: 'STEP-UP', s: 298, len: 4, lip: 1.15, w: 4, back: 1.4, T: 1.15, H: 1.6, lipC: 0x2fbf6a, spon: 'face' },
  { k: 'big', id: 'big', name: 'BIG AIR' }];
const BIG = { k: 'big', id: 'big', s: 344, len: 12, lip: 4.6, w: 9, back: 5, T: 3.6, H: 8.5, spon: 'red' };    // the BIG air kicker (out on the open slope below the pipe)
const RAIL = FEAT[1], KICKS = FEAT.filter((f) => f.k === 'kick'), RAILS = FEAT.filter((f) => f.k === 'rail');
let PIPE_A = 136, PIPE_B = 216, STOP_Z = 446, COURSE_END = 458; const DECK = 3.0, GAP = 9.6;   /* (N2, night 27→28 Nov, Michal: "make u ram slimmer": decks 4.5 → 3 m) */   // (the halfpipe from / to; its decks; where the run stops; the friend's distance behind: the kicker's air, so they take off as you land)
// (2026-11-25, the user: "time pressure: when the time runs out or you answer wrong, you fall, then get up, and you lose the streak · better streak =
// more points and a bit faster · faster answering = more points") every question has a clock; a miss = a wipeout; the streak adds the most points
// and the speed; the quicker the answer, a smaller bonus (the rule: see score() in run)
const LIMIT = 4.7, FALL = 1.7;   /* (2026-11-26 night, the user: "decrease the time to answer in every discipline": 7 → 4.7 s, a third shorter) */
const funHump = (u) => u < 1 || u > 11 ? 0 : u < 3 ? 0.05 * (1 - Math.cos(Math.PI * (u - 1) / 2)) : u <= 9 ? 0.1 : 0.05 * (1 + Math.cos(Math.PI * (u - 9) / 2));   // (N10: lane B's fun box, 12 m: up 0.1 m from 1–3 m, flat to 9 m, down by 11 m)
const railH = (R, z) => R.h + (R.arch ? R.arch * Math.sin(Math.PI * Math.max(0, Math.min(1, (z - R.a) / (R.b - R.a)))) : 0) + (R.fun ? funHump((z - R.a) / (R.b - R.a) * 12) : 0);
// the rail: a right word = a slide (bigger with the streak), a wrong one = a wobble
// (2026-11-27, S2, Michal: "add tricks on pipes & bars for right answers") a real jib for every right word on a rail/box, climbing with the streak:
// [name, yaw on the rail (0 = along it, ±π/2 = across), points, clip, entry ('shifty' | '270'), exit ('270')]; a turned-round trick (tail press,
// tailslide) is the same clip with the yaw half a turn on. Entry and exit are a hop with the turn; the clip holds the balanced middle.
const RAIL_TRICKS = [['50-50', 0, 100, 'ride'], ['BOARDSLIDE', Math.PI / 2, 150, 'boardslide'], ['NOSE PRESS', 0, 200, 'press'], ['LIPSLIDE', -Math.PI / 2, 240, 'boardslide'],
  ['SHIFTY 50-50', 0, 280, 'ride', 'shifty'], ['TAIL PRESS', Math.PI, 320, 'press'], ['NOSESLIDE', Math.PI / 2, 380, 'noseslide'], ['TAILSLIDE', -Math.PI / 2, 440, 'noseslide'],
  ['270 ON BOARDSLIDE', Math.PI / 2, 520, 'boardslide', '270'], ['BACK LIPSLIDE 270 OUT', -Math.PI / 2, 600, 'boardslide', '', '270'], ['270 ON NOSESLIDE 270 OUT', Math.PI / 2, 720, 'noseslide', '270', '270']];
// the clips the new rider may not have (S2 folded some in): a stand-in that looks right
const CLIPSUB = { takeoff: ['windup_flip', 1], air_tuck: ['grab_indy', 0.2], press: ['ride', 1], noseslide: ['boardslide', 1], shifty: ['ride', 1] };
const clipOr = (has, name, sp = 1) => (!has || has[name] || !CLIPSUB[name]) ? [name, sp] : [CLIPSUB[name][0], sp * CLIPSUB[name][1]];
const OOPS = ['OOPS', 0, 0, 0, '', 20];
// (N7–N8, night 27→28 Nov, Michal: "make more tricks and make them realistic ... we have 3 for 10 answers right streak then pick one of the 3")
// TEN streak levels, each with THREE real snowboard tricks of the same difficulty; the game picks one of the three at random (never the same one
// twice in a row). [name, spins (− = the other way: backside), flips (− = frontflip), cork (off-axis flips), grab, points]
// (2026-12-08, Michal: "make the tricks realistic no 1440 spin make new tricks") one ladder PER FEATURE, sized to its air, the way real riders do it:
// a small kicker tops out at a 540, a big kicker / table top at a cork 720, the halfpipe at a 900, only the BIG AIR goes to a 1080 (no 1260/1440, no
// triple corks). New grabs: mute, nose, japan, crail (their own clips from the v5 rider; an older rider borrows the nearest grab, GRAB_SUB).
// A rodeo / misty is a full off-axis flip with the spin (it used to be half a flip: he landed upside down). A half-turn spin (180, 540, 900) lands
// switch and pivots back round ("revert", see the landing), it no longer snaps round in one frame.
const lv = (L) => L.map((row, i) => row.map(([n, sp = 0, fl = 0, ck = 0, g = 'indy']) => [n, sp, fl, ck, g, 100 + 60 * i]));
const KICK_S = lv([   // small kickers, drops and pillows (air ≤ 1.2 s): grabs, 180s, 360s, a backflip, a 540 at the top
  [['INDY GRAB'], ['MUTE GRAB', 0, 0, 0, 'mute'], ['MELON GRAB', 0, 0, 0, 'melon']],
  [['NOSE GRAB', 0, 0, 0, 'nose'], ['TAIL GRAB', 0, 0, 0, 'tail'], ['STALEFISH', 0, 0, 0, 'stale']],
  [['FRONTSIDE 180 INDY', 0.5], ['BACKSIDE 180 MELON', -0.5, 0, 0, 'melon'], ['FRONTSIDE 180 NOSE GRAB', 0.5, 0, 0, 'nose']],
  [['JAPAN AIR', 0, 0, 0, 'japan'], ['METHOD AIR', 0, 0, 0, 'method'], ['CRAIL GRAB', 0, 0, 0, 'crail']],
  [['FRONTSIDE 360 INDY', 1], ['BACKSIDE 360 MELON', -1, 0, 0, 'melon'], ['FRONTSIDE 360 MUTE', 1, 0, 0, 'mute']],
  [['BACKSIDE 360 JAPAN', -1, 0, 0, 'japan'], ['FRONTSIDE 360 TAIL GRAB', 1, 0, 0, 'tail'], ['BACKSIDE 360 NOSE GRAB', -1, 0, 0, 'nose']],
  [['BACKFLIP INDY', 0, 1], ['FRONTFLIP MUTE', 0, -1, 0, 'mute'], ['BACKFLIP MELON', 0, 1, 0, 'melon']],
  [['FRONTSIDE 540 INDY', 1.5], ['BACKSIDE 540 MELON', -1.5, 0, 0, 'melon'], ['FRONTSIDE 540 TAIL GRAB', 1.5, 0, 0, 'tail']],
  [['BACKFLIP JAPAN', 0, 1, 0, 'japan'], ['BACKSIDE 540 STALEFISH', -1.5, 0, 0, 'stale'], ['FRONTSIDE 540 MUTE', 1.5, 0, 0, 'mute']],
  [['BACKSIDE 540 JAPAN', -1.5, 0, 0, 'japan'], ['FRONTSIDE 540 CRAIL', 1.5, 0, 0, 'crail'], ['BACKFLIP METHOD', 0, 1, 0, 'method']]]);   // (no rodeo here: a spin AND a flip in ~0.5 s of air is not believable)
const KICK_M = lv([   // the bigger kickers: table top, gap jump, wind lips, rock drops (air > 1.2 s): up to a cork 720 / rodeo 720
  [['METHOD AIR', 0, 0, 0, 'method'], ['MUTE GRAB', 0, 0, 0, 'mute'], ['STALEFISH', 0, 0, 0, 'stale']],
  [['NOSE GRAB', 0, 0, 0, 'nose'], ['JAPAN AIR', 0, 0, 0, 'japan'], ['TAIL GRAB', 0, 0, 0, 'tail']],
  [['FRONTSIDE 360 INDY', 1], ['BACKSIDE 360 MELON', -1, 0, 0, 'melon'], ['FRONTSIDE 360 NOSE GRAB', 1, 0, 0, 'nose']],
  [['BACKFLIP INDY', 0, 1], ['FRONTFLIP MUTE', 0, -1, 0, 'mute'], ['BACKSIDE 360 CRAIL', -1, 0, 0, 'crail']],
  [['FRONTSIDE 540 INDY', 1.5], ['BACKSIDE 540 MELON', -1.5, 0, 0, 'melon'], ['FRONTSIDE 540 JAPAN', 1.5, 0, 0, 'japan']],
  [['BACKFLIP JAPAN', 0, 1, 0, 'japan'], ['BACKSIDE RODEO 540', -1.5, 1, 0, 'melon'], ['FRONTSIDE MISTY 540', 1.5, -1, 0, 'indy']],
  [['FRONTSIDE 720 INDY', 2], ['BACKSIDE 720 MELON', -2, 0, 0, 'melon'], ['FRONTSIDE 720 MUTE', 2, 0, 0, 'mute']],
  [['CORK 540 INDY', 1.5, 0, 1], ['BACKSIDE 720 STALEFISH', -2, 0, 0, 'stale'], ['FRONTSIDE 720 TAIL GRAB', 2, 0, 0, 'tail']],
  [['CORK 720 MUTE', 2, 0, 1, 'mute'], ['BACKSIDE CORK 720 MELON', -2, 0, 1, 'melon'], ['BACKFLIP CRAIL', 0, 1, 0, 'crail']],
  [['CORK 720 JAPAN', 2, 0, 1, 'japan'], ['BACKSIDE RODEO 720', -2, 1, 0, 'melon'], ['FRONTSIDE 720 CRAIL', 2, 0, 0, 'crail']]]);
const BIG_LV = lv([   // the BIG AIR (8.5 m up, 3.6 s): one trick over the whole flight, up to a double cork 1080; question 2 = the landing
  [['METHOD AIR', 0, 0, 0, 'method'], ['STALEFISH', 0, 0, 0, 'stale'], ['JAPAN AIR', 0, 0, 0, 'japan']],
  [['FRONTSIDE 360 INDY', 1], ['BACKSIDE 360 MELON', -1, 0, 0, 'melon'], ['FRONTSIDE 360 MUTE', 1, 0, 0, 'mute']],
  [['BACKFLIP INDY', 0, 1], ['FRONTFLIP MUTE', 0, -1, 0, 'mute'], ['BACKFLIP NOSE GRAB', 0, 1, 0, 'nose']],
  [['FRONTSIDE 540 JAPAN', 1.5, 0, 0, 'japan'], ['BACKSIDE 540 MELON', -1.5, 0, 0, 'melon'], ['FRONTSIDE 540 TAIL GRAB', 1.5, 0, 0, 'tail']],
  [['FRONTSIDE 720 INDY', 2], ['BACKSIDE 720 MELON', -2, 0, 0, 'melon'], ['FRONTSIDE 720 MUTE', 2, 0, 0, 'mute']],
  [['BACKSIDE RODEO 540', -1.5, 1, 0, 'melon'], ['CORK 720 TAIL GRAB', 2, 0, 1, 'tail'], ['FRONTSIDE MISTY 540', 1.5, -1, 0, 'indy']],
  [['FRONTSIDE 900 INDY', 2.5], ['BACKSIDE 900 MELON', -2.5, 0, 0, 'melon'], ['CORK 900 MUTE', 2.5, 0, 1, 'mute']],
  [['BACKSIDE RODEO 900', -2.5, 1, 0, 'melon'], ['CORK 900 JAPAN', 2.5, 0, 1, 'japan'], ['FRONTSIDE 900 NOSE GRAB', 2.5, 0, 0, 'nose']],
  [['FRONTSIDE 1080 INDY', 3], ['BACKSIDE 1080 MELON', -3, 0, 0, 'melon'], ['CORK 1080 MUTE', 3, 0, 1, 'mute']],
  [['DOUBLE CORK 1080', 3, 0, 2, 'tail'], ['BACKSIDE DOUBLE CORK 1080', -3, 0, 2, 'melon'], ['DOUBLE BACKFLIP', 0, 2, 0, 'indy']]]);
// the HALFPIPE: every air already turns him 180° (up the wall, down again: the game's own turn), so the extra spin is in whole turns and the name
// counts the 180 in, like the judges do: +1 turn = a 540, +2 = a 900. '%' = FRONTSIDE or BACKSIDE, from the wall he is on (the spin goes the way
// that wall turns him). Inverts: McTwist (an inverted 540), Crippler, Michalchuk; corks at the top. No 1080+ in this pipe.
const PIPE_LV = lv([
  [['% AIR'], ['MUTE AIR', 0, 0, 0, 'mute'], ['METHOD AIR', 0, 0, 0, 'method']],
  [['STALEFISH AIR', 0, 0, 0, 'stale'], ['NOSE GRAB AIR', 0, 0, 0, 'nose'], ['JAPAN AIR', 0, 0, 0, 'japan']],
  [['% 540 INDY', 1], ['% 540 MELON', 1, 0, 0, 'melon'], ['% 540 MUTE', 1, 0, 0, 'mute']],
  [['% 540 TAIL GRAB', 1, 0, 0, 'tail'], ['% 540 STALEFISH', 1, 0, 0, 'stale'], ['% 540 NOSE GRAB', 1, 0, 0, 'nose']],
  [['MICHALCHUK', 0, 1, 0, 'melon'], ['CRIPPLER', 0, -1, 0, 'indy'], ['% 540 CRAIL', 1, 0, 0, 'crail']],
  [['McTWIST', 1, -1, 0, 'mute'], ['% 540 JAPAN', 1, 0, 0, 'japan'], ['MICHALCHUK JAPAN', 0, 1, 0, 'japan']],
  [['% 900 INDY', 2], ['% 900 MELON', 2, 0, 0, 'melon'], ['% 900 MUTE', 2, 0, 0, 'mute']],
  [['% 900 TAIL GRAB', 2, 0, 0, 'tail'], ['% 900 STALEFISH', 2, 0, 0, 'stale'], ['McTWIST JAPAN', 1, -1, 0, 'japan']],
  [['% CORK 540 INDY', 1, 0, 1], ['% CORK 540 MUTE', 1, 0, 1, 'mute'], ['% CORK 540 METHOD', 1, 0, 1, 'method']],
  [['% CORK 900 MELON', 2, 0, 1, 'melon'], ['% CORK 900 JAPAN', 2, 0, 1, 'japan'], ['% 900 CRAIL', 2, 0, 0, 'crail']]]);
// (Sky Peaks 2, 2026-12-22, Michal: "make the jumps crazier") the airs are longer, so every feature moves up a ladder: the kicker to a cork 720 (KICK_M),
// the table top, step-up and gap to a 900 and a double cork, the pipe to a 1080 and a double cork, the Big Air to a 1260 and a triple cork. Still
// no 1440 (Michal, 8 Dec). A 1080 in the pipe, a 1260 on the Big Air land switch and revert, like the 180s and 540s do.
const KICK_L = lv([   // (Sky Peaks 2) the table top, the step-up, the gap jump (1.7-2.4 s of air): up to a 900 and a double cork
  [['METHOD AIR', 0, 0, 0, 'method'], ['MUTE GRAB', 0, 0, 0, 'mute'], ['STALEFISH', 0, 0, 0, 'stale']],
  [['NOSE GRAB', 0, 0, 0, 'nose'], ['JAPAN AIR', 0, 0, 0, 'japan'], ['TAIL GRAB', 0, 0, 0, 'tail']],
  [['FRONTSIDE 360 INDY', 1], ['BACKSIDE 360 MELON', -1, 0, 0, 'melon'], ['FRONTSIDE 360 NOSE GRAB', 1, 0, 0, 'nose']],
  [['BACKFLIP INDY', 0, 1], ['FRONTFLIP MUTE', 0, -1, 0, 'mute'], ['BACKSIDE 360 CRAIL', -1, 0, 0, 'crail']],
  [['FRONTSIDE 540 INDY', 1.5], ['BACKSIDE 540 MELON', -1.5, 0, 0, 'melon'], ['FRONTSIDE 540 JAPAN', 1.5, 0, 0, 'japan']],
  [['FRONTSIDE 720 INDY', 2], ['BACKSIDE 720 MELON', -2, 0, 0, 'melon'], ['BACKSIDE RODEO 540', -1.5, 1, 0, 'melon']],
  [['CORK 720 MUTE', 2, 0, 1, 'mute'], ['BACKSIDE CORK 720 MELON', -2, 0, 1, 'melon'], ['FRONTSIDE MISTY 720', 2, -1, 0, 'indy']],
  [['FRONTSIDE 900 INDY', 2.5], ['BACKSIDE 900 MELON', -2.5, 0, 0, 'melon'], ['BACKSIDE RODEO 900', -2.5, 1, 0, 'melon']],
  [['CORK 900 JAPAN', 2.5, 0, 1, 'japan'], ['DOUBLE BACKFLIP', 0, 2, 0, 'indy'], ['BACKSIDE CORK 900 MELON', -2.5, 0, 1, 'melon']],
  [['DOUBLE CORK 900', 2.5, 0, 2, 'mute'], ['BACKSIDE DOUBLE CORK 900', -2.5, 0, 2, 'melon'], ['DOUBLE BACKFLIP JAPAN', 0, 2, 0, 'japan']]]);
const PIPE_L = lv([   // (Sky Peaks 2) the pipe, 40 % higher: up to a 1080 and a double cork ('%' and the counting as PIPE_LV: +2.5 turns = a 1080, lands switch)
  [['% AIR'], ['MUTE AIR', 0, 0, 0, 'mute'], ['METHOD AIR', 0, 0, 0, 'method']],
  [['STALEFISH AIR', 0, 0, 0, 'stale'], ['NOSE GRAB AIR', 0, 0, 0, 'nose'], ['JAPAN AIR', 0, 0, 0, 'japan']],
  [['% 540 INDY', 1], ['% 540 MELON', 1, 0, 0, 'melon'], ['% 540 MUTE', 1, 0, 0, 'mute']],
  [['MICHALCHUK', 0, 1, 0, 'melon'], ['CRIPPLER', 0, -1, 0, 'indy'], ['% 540 CRAIL', 1, 0, 0, 'crail']],
  [['McTWIST', 1, -1, 0, 'mute'], ['% 540 JAPAN', 1, 0, 0, 'japan'], ['% 540 TAIL GRAB', 1, 0, 0, 'tail']],
  [['% 900 INDY', 2], ['% 900 MELON', 2, 0, 0, 'melon'], ['% 900 MUTE', 2, 0, 0, 'mute']],
  [['% CORK 540 INDY', 1, 0, 1], ['McTWIST JAPAN', 1, -1, 0, 'japan'], ['% 900 STALEFISH', 2, 0, 0, 'stale']],
  [['% CORK 900 MELON', 2, 0, 1, 'melon'], ['% CORK 900 JAPAN', 2, 0, 1, 'japan'], ['% 900 CRAIL', 2, 0, 0, 'crail']],
  [['% 1080 INDY', 2.5], ['% 1080 MUTE', 2.5, 0, 0, 'mute'], ['% CORK 1080 MELON', 2.5, 0, 1, 'melon']],
  [['% DOUBLE CORK 1080', 2.5, 0, 2, 'mute'], ['% DOUBLE CORK 1080 JAPAN', 2.5, 0, 2, 'japan'], ['% DOUBLE CORK 900 MELON', 2, 0, 2, 'melon']]]);
const BIG_L = lv([   // (Sky Peaks 2) the Big Air, 14 m up and 4.6 s: up to a 1260 and a triple cork
  [['METHOD AIR', 0, 0, 0, 'method'], ['STALEFISH', 0, 0, 0, 'stale'], ['JAPAN AIR', 0, 0, 0, 'japan']],
  [['FRONTSIDE 360 INDY', 1], ['BACKSIDE 360 MELON', -1, 0, 0, 'melon'], ['FRONTSIDE 360 MUTE', 1, 0, 0, 'mute']],
  [['BACKFLIP INDY', 0, 1], ['FRONTFLIP MUTE', 0, -1, 0, 'mute'], ['BACKSIDE 540 MELON', -1.5, 0, 0, 'melon']],
  [['FRONTSIDE 720 INDY', 2], ['BACKSIDE 720 MELON', -2, 0, 0, 'melon'], ['CORK 720 TAIL GRAB', 2, 0, 1, 'tail']],
  [['FRONTSIDE 900 INDY', 2.5], ['BACKSIDE RODEO 900', -2.5, 1, 0, 'melon'], ['CORK 900 MUTE', 2.5, 0, 1, 'mute']],
  [['FRONTSIDE 1080 INDY', 3], ['BACKSIDE 1080 MELON', -3, 0, 0, 'melon'], ['CORK 1080 MUTE', 3, 0, 1, 'mute']],
  [['DOUBLE CORK 1080', 3, 0, 2, 'tail'], ['BACKSIDE DOUBLE CORK 1080', -3, 0, 2, 'melon'], ['DOUBLE BACKFLIP', 0, 2, 0, 'indy']],
  [['FRONTSIDE 1260 INDY', 3.5], ['BACKSIDE 1260 MELON', -3.5, 0, 0, 'melon'], ['CORK 1260 MUTE', 3.5, 0, 1, 'mute']],
  [['DOUBLE CORK 1260', 3.5, 0, 2, 'mute'], ['BACKSIDE DOUBLE CORK 1260', -3.5, 0, 2, 'melon'], ['DOUBLE CORK 1260 JAPAN', 3.5, 0, 2, 'japan']],
  [['TRIPLE CORK 1260', 3.5, 0, 3, 'mute'], ['BACKSIDE TRIPLE CORK 1260', -3.5, 0, 3, 'melon'], ['TRIPLE CORK 1260 JAPAN', 3.5, 0, 3, 'japan']]]);
const ladderOf = (F) => HP2 ? (F === 'pipe' ? PIPE_L : F && F.k === 'big' ? BIG_L : F && F.T > 1.65 ? KICK_L : F && F.T > 1.2 ? KICK_M : KICK_S) : F === 'pipe' ? PIPE_LV : F && F.k === 'big' ? BIG_LV : F && F.T > 1.2 ? KICK_M : KICK_S;
// the rails the same way: ten levels of three real jibs [name, the board's turn on the rail, points, clip, 270 on, 270 out]
const RAIL_LV = [
  [['50-50', 0, 100, 'ride'], ['BOARDSLIDE', Math.PI / 2, 100, 'boardslide'], ['SHIFTY 50-50', 0, 100, 'ride', 'shifty']],
  [['LIPSLIDE', -Math.PI / 2, 140, 'boardslide'], ['NOSE PRESS', 0, 140, 'press'], ['TAIL PRESS', Math.PI, 140, 'press']],
  [['NOSESLIDE', Math.PI / 2, 180, 'noseslide'], ['TAILSLIDE', -Math.PI / 2, 180, 'noseslide'], ['BACK BOARDSLIDE', -Math.PI / 2, 180, 'boardslide']],
  [['FRONTSIDE BOARDSLIDE', Math.PI / 2, 230, 'boardslide'], ['SWITCH NOSE PRESS', Math.PI, 230, 'press'], ['SHIFTY NOSESLIDE', Math.PI / 2, 230, 'noseslide', 'shifty']],
  [['270 ON BOARDSLIDE', Math.PI / 2, 280, 'boardslide', '270'], ['270 ON LIPSLIDE', -Math.PI / 2, 280, 'boardslide', '270'], ['270 ON NOSESLIDE', Math.PI / 2, 280, 'noseslide', '270']],
  [['BOARDSLIDE 270 OUT', Math.PI / 2, 340, 'boardslide', '', '270'], ['LIPSLIDE 270 OUT', -Math.PI / 2, 340, 'boardslide', '', '270'], ['TAILSLIDE 270 OUT', -Math.PI / 2, 340, 'noseslide', '', '270']],
  // (2026-12-08) a 270 on and a 270 back out the other way is a PRETZEL; a 270 on can't end in a press along the rail (those rows were swapped)
  [['270 ON NOSESLIDE PRETZEL 270', Math.PI / 2, 400, 'noseslide', '270', '270'], ['270 ON BOARDSLIDE PRETZEL 270', Math.PI / 2, 400, 'boardslide', '270', '270'], ['270 ON TAILSLIDE PRETZEL 270', -Math.PI / 2, 400, 'noseslide', '270', '270']],
  [['BACK LIPSLIDE 270 OUT', -Math.PI / 2, 480, 'boardslide', '', '270'], ['NOSESLIDE 270 OUT', Math.PI / 2, 480, 'noseslide', '', '270'], ['SHIFTY BOARDSLIDE 270 OUT', Math.PI / 2, 480, 'boardslide', 'shifty', '270']],
  [['270 ON LIPSLIDE PRETZEL 270', -Math.PI / 2, 580, 'boardslide', '270', '270'], ['SHIFTY TAILSLIDE 270 OUT', -Math.PI / 2, 580, 'noseslide', 'shifty', '270'], ['270 ON NOSESLIDE PRETZEL 270', Math.PI / 2, 580, 'noseslide', '270', '270']],
  [['270 ON BOARDSLIDE PRETZEL 270', Math.PI / 2, 720, 'boardslide', '270', '270'], ['270 ON TAILSLIDE PRETZEL 270', -Math.PI / 2, 800, 'noseslide', '270', '270'], ['270 ON LIPSLIDE PRETZEL 270!!', -Math.PI / 2, 900, 'boardslide', '270', '270']]];
const LV_LAST = {};
function pickLv(T, lv, key) { const L = T[Math.max(0, Math.min(T.length - 1, lv))]; let i = Math.floor(Math.random() * L.length); if (L.length > 1 && LV_LAST[key] === L[i][0]) i = (i + 1 + Math.floor(Math.random() * (L.length - 1))) % L.length; LV_LAST[key] = L[i][0]; return L[i]; }   // (N8: one of the three, never the same twice in a row)
const S = { a: null, ghost: null, L: 190, SL: Math.tan(17 * Math.PI / 180), R: 5.6, FLAT: 4.6, WALLV: 0.4, s: 0, d: 0, side: 1, phase: 'menu', u: 0, air: 0, airT: 1.15, airH: 3.2, trick: null, spin: 0, flip: 0, pts: 0, hit: 0, v: 8, wob: 0, landT: 0, shotT: 0, asking: false, airTr: [], fbuf: [] };
const W = () => S.FLAT + S.R;
// (2026-11-25, the user: "make the snowboard on the same angle as the hill itself because rn its 0' and it looks like hes slowing down") the
// rider, his board and the friend are tilted with the run's slope (nose down the hill), then rolled on the walls, turned, and tipped up on a kicker
const SLA = () => Math.atan(S.SL), LEAN = 0.09, FRONT = /[?&]front=-1/.test(location.search) ? -1 : 1;   // (FRONT: which way his nose (and so his front hand and his look) points)   // (the slope; Foxino leans a little forward over the board, down the hill)
function pipeY(ad) { if (ad <= S.FLAT) return 0; if (ad <= W()) { const x = ad - S.FLAT; return S.R - Math.sqrt(Math.max(0, S.R * S.R - x * x)); } return S.R + S.WALLV; }
function wallAng(ad) { if (ad <= S.FLAT) return 0; return Math.asin(Math.min(1, (ad - S.FLAT) / S.R)); }
// (2026-11-26, S1, Michal: "Make the turn to jump on the U-ramp more natural") the ride across the U-ramp is physical: along the pipe's curve
// (the flat, the round transition, the short vertical at the top), with the speed of a body under gravity, so he carves fast across the bottom,
// slows as he climbs and still goes UP at the lip; the air is the matching parabola (its height and time give the gravity and the lip speed).
// His heading follows where he is really going (across + down the pipe), so at the top of each air it turns smoothly through "down the pipe"
// and he lands already facing down the same wall: no snap. The lean eases from the wall's angle to upright at the air's top and back.
const PIPE = { a: (lat) => 0 };
function pipeArc() { const F = S.FLAT, R = S.R, La = F + R * Math.PI / 2 + S.WALLV; return { La, at: (a) => { const s = Math.sign(a) || 1, x = Math.abs(a); if (x <= F) return [a, 0, 0];
  if (x <= F + R * Math.PI / 2) { const ph = (x - F) / R; return [s * (F + R * Math.sin(ph)), R * (1 - Math.cos(ph)), s * ph]; } return [s * (F + R), R + (x - F - R * Math.PI / 2), s * Math.PI / 2]; } }; }
function pipeRun(H, T) {   // one crossing for an air of height H and time T: the time table u -> arc position, its duration, the lip speed
  const g = 8 * H / (T * T), vL = g * T / 2, A = pipeArc(), hLip = A.at(A.La)[1], N = 160, ts = [0];
  for (let i = 1; i <= N; i++) { const a0 = -A.La + 2 * A.La * (i - 1) / N, a1 = -A.La + 2 * A.La * i / N, am = (a0 + a1) / 2, v = Math.sqrt(vL * vL + 2 * g * (hLip - A.at(am)[1])); ts.push(ts[i - 1] + (a1 - a0) / v); }
  const Tc = ts[N]; return { A, g, vL, Tc, hLip, aAt: (u) => { const t = Math.max(0, Math.min(1, u)) * Tc; let lo = 0, hi = N; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (ts[m] <= t) lo = m; else hi = m; } const k = (t - ts[lo]) / Math.max(1e-6, ts[hi] - ts[lo]); return -A.La + 2 * A.La * (lo + k) / N; },
    vAt: (a) => Math.sqrt(vL * vL + 2 * g * (hLip - A.at(a)[1])) }; }
// (2026-11-26, R2, Michal: "make the map randomly generated every time that one time you can have uramp first and one time the big jump
// first and really random") every run lays the 9 sections out in a new order: the 4 kickers, the rail, the box, the rainbow rail, the
// halfpipe (3 airs; 5 since S3) and the BIG AIR (2 questions) = always 12 questions (15 since S3, with the FUN BOX). Never 3 kickers or 3 rails in a row; never the same order twice
// in a row (solo: remembered on this phone; a party: both phones build the SAME course from the party code + round; ?seed=123 repeats one).
// Each section gets the room its airs need (the run-in for the question, the air in slow motion, the landing), so the joins are always rideable.
const SECT = FEAT.slice(), RLEN = Object.fromEntries(RAILS.map((r) => [r.id, r.b - r.a]));
// (2026-11-27, S5, Michal: "Norway will be part freeride and part normal jumps and pipes. In the freeride part you will go through a narrow path
// in the forest, then do some natural jumps, and instead of a pipe there will be a fallen log over a (frozen) river") NORWAY = two halves, each in a
// random order: the PARK (kicker, rail, box, table top, the U-ramp: 9 questions), then the FREERIDE down a narrow winding forest path (a rock drop,
// a wind lip, a log kicker, the fallen log over the frozen river: 4), out of the trees over THE CORNICE (a big natural jump: 2) = 15.
const PARK = SECT.filter((F) => ['k1', 'r1', 'r2', 'k2', 'p'].includes(F.id));
const NFEAT = [
  { k: 'kick', id: 'n1', name: 'ROCK DROP', s: 0, len: 3.6, lip: 1.2, w: 4.2, back: 0.9, T: 1.25, H: 1.8, lipC: 0xdfe8ff, look: 'rock', fr: 1 },
  { k: 'kick', id: 'n2', name: 'WIND LIP', s: 0, len: 5, lip: 1.4, w: 5.2, back: 2.4, T: 1.35, H: 1.9, lipC: 0xffffff, look: 'wind', fr: 1 },
  { k: 'kick', id: 'n3', name: 'LOG KICKER', s: 0, len: 4, lip: 1.1, w: 4.2, back: 1.3, T: 1.15, H: 1.6, lipC: 0x8a5a32, look: 'log', fr: 1 },
  { k: 'rail', id: 'lg', name: 'FALLEN LOG', a: 0, b: 14, h: 0.55, look: 'log', fr: 1 }];
const NBIG = { k: 'big', id: 'big', name: 'THE CORNICE' }; RLEN.lg = 14;
const PG = 12;   // (the forest path: extra room before every freeride section, for the path to wind)
// (2026-11-27, S6, Michal: "In Alaska it will be mostly freeride, so lots of natural jumps, riding through an ice cave") ALASKA = no park: 10 natural
// jumps down the big mountain (wind lips, rock drops, pillow lines, spines, a cornice drop, a step-down), a FALLEN SPRUCE to slide, the ICE CAVE (a
// glowing glacier cave on a detour: an ICE LIP to pop and an ICE LEDGE to slide inside), and THE BIG LINE (a huge cornice: 2) = 15. Random order;
// the cave never first; jumps may follow jumps (it is freeride).
const AFEAT = [
  { k: 'kick', id: 'a1', name: 'WIND LIP', s: 0, len: 5, lip: 1.4, w: 5.2, back: 2.4, T: 1.35, H: 1.9, look: 'wind' },
  { k: 'kick', id: 'a2', name: 'ROCK DROP', s: 0, len: 3.6, lip: 1.2, w: 4.2, back: 0.9, T: 1.25, H: 1.8, look: 'rock' },
  { k: 'kick', id: 'a3', name: 'PILLOW LINE', s: 0, len: 4.2, lip: 1.15, w: 4.6, back: 1.6, T: 1.2, H: 1.7, look: 'pillow' },
  { k: 'kick', id: 'a4', name: 'SPINE', s: 0, len: 4.4, lip: 1.3, w: 3.0, back: 1.4, T: 1.3, H: 1.8, look: 'spine' },
  { k: 'kick', id: 'a5', name: 'CORNICE DROP', s: 0, len: 4.6, lip: 1.5, w: 5.6, back: 1.0, T: 1.4, H: 2.0, look: 'cornice' },
  { k: 'kick', id: 'a6', name: 'BIG ROCK DROP', s: 0, len: 4, lip: 1.6, w: 4.6, back: 1.0, T: 1.45, H: 2.1, look: 'rock' },
  { k: 'kick', id: 'a7', name: 'SNOW PILLOW', s: 0, len: 3.8, lip: 1.0, w: 4.4, back: 1.4, T: 1.1, H: 1.5, look: 'pillow' },
  { k: 'kick', id: 'a8', name: 'RIDGE HIT', s: 0, len: 4.4, lip: 1.3, w: 3.2, back: 1.4, T: 1.3, H: 1.8, look: 'spine' },
  { k: 'kick', id: 'a9', name: 'WIND SCOOP', s: 0, len: 5, lip: 1.5, w: 5.4, back: 2.4, T: 1.4, H: 2.0, look: 'wind' },
  { k: 'kick', id: 'a10', name: 'STEP-DOWN', s: 0, len: 3.8, lip: 1.2, w: 4.4, back: 0.9, T: 1.3, H: 1.8, look: 'rock' },
  { k: 'kick', id: 'ic', name: 'ICE LIP', s: 0, len: 4, lip: 1.1, w: 4.2, back: 1.3, T: 1.15, H: 1.6, look: 'icelip', cave: 1 },
  { k: 'rail', id: 'sp', name: 'FALLEN SPRUCE', a: 0, b: 14, h: 0.55, look: 'log' },
  { k: 'rail', id: 'il', name: 'ICE LEDGE', a: 0, b: 12, h: 0.5, look: 'ice', cave: 1 }];
const ABIG = { k: 'big', id: 'big', name: 'THE BIG LINE' }; RLEN.sp = 14; RLEN.il = 12;
const rng32 = (a) => () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
const hashStr = (str) => { let h = 2166136261; for (const ch of String(str)) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return h >>> 0; };
const okOrder = (o) => { for (let i = 2; i < o.length; i++) if (o[i].k === o[i - 1].k && o[i].k === o[i - 2].k) return false; return true; };
const orderKey = (o) => o.map((f) => f.id).join(',');
function shuffleOrder(seed) { const r = rng32(seed), sh = (L) => { const o = L.slice(); for (let i = o.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [o[i], o[j]] = [o[j], o[i]]; } return o; }, nor = S.loc && S.loc.id === 'norway';
  if (S.loc && S.loc.id === 'alaska') { const o = sh(AFEAT.filter((F) => !F.cave)), cv = sh(AFEAT.filter((F) => F.cave)); o.splice(1 + Math.floor(r() * (o.length - 1)), 0, ...cv); return [...o, ABIG]; }   // (S6: the cave's two sections together, never first)
  for (let n = 0; n < 400; n++) { const o = nor ? [...sh(PARK), ...sh(NFEAT), NBIG] : sh(SECT); if (okOrder(o)) return o; } return nor ? [...PARK, ...NFEAT, NBIG] : SECT.slice(); }   // (S5: Norway = the park half, then the freeride half, the cornice last)
// the seed for one run: ?seed= (a test), a party (the same on both phones: party code + round + list index), or random (solo)
function runSeeds(runN) {
  if (S.forceSeed != null) return { fixed: true, cur: hashStr('seed:' + S.forceSeed), prev: null };   // (the class board: the round's seed from the teacher's page)
  const q = new URLSearchParams(location.search), fixed = q.get('seed');
  if (fixed != null) return { fixed: true, cur: hashStr('seed:' + fixed), prev: null };
  if (/^(host|join)$/.test(q.get('mp') || '')) { const party = q.get('mps') || [q.get('name') || '', q.get('fname') || ''].map((x) => x.slice(0, 12)).sort().join('|'), sd = (r, i) => hashStr(`${party}|${r}|${i}|${runN}`), r0 = +(q.get('mpr') || 0), i0 = +(q.get('mpi') || 0); return { party: true, cur: sd(r0, i0), prev: i0 > 0 ? sd(r0, i0 - 1) : sd(r0 - 1, i0) }; }   // (prev = the game before: the one before in this list, else the last round's)
  return { cur: (Math.random() * 4294967296) >>> 0, prev: null };
}
const lsGet = (k) => { try { return localStorage.getItem(k) || ''; } catch (e) { return ''; } }, lsSet = (k, v) => { try { if (!new URLSearchParams(location.search).has('seed')) localStorage.setItem(k, v); } catch (e) {} };
function pickOrder(sd) {
  if (HP2) return HP2_ORDER.map((id) => SECT.concat(HP2_MORE).find((F) => F.id === id));
  if (sd.fixed) return shuffleOrder(sd.cur);
  if (sd.party) { const prev = orderKey(shuffleOrder(sd.prev)); let o = shuffleOrder(sd.cur); for (let k = 1; orderKey(o) === prev && k < 9; k++) o = shuffleOrder(sd.cur + k); return o; }   // (the round before is worked out the same way, so it never repeats)
  const last = lsGet('hp-order'); let o; for (let k = 0; k < 12; k++) { o = shuffleOrder(k ? (Math.random() * 4294967296) >>> 0 : sd.cur); if (orderKey(o) !== last) break; } return o;
}
// (2026-11-26, R3, Michal: "also do generation on different map like one time it can be straight down one time it can be to the right through some rock
// gap one time ti can go to left through some snowtunel ... Or one time to the right and right to deive through igluu") every run also picks a ROUTE:
// the shape of the path down the mountain. Straight down, or a detour: the path bends out (right or left), runs through the route's zone (which
// can hold some of the shuffled sections: their questions and tricks work there as anywhere), and bends back onto the main slope.
// Only the READY routes are picked; ?route=<id> forces one (tests; 'right' / 'left' = a detour with an empty zone). The zones plug in here:
// R4 the rock gap (right), R5 the snow tunnel with rails (left), R6–R8 the igloo (right): set ready, host (which sections can be inside), dress().
// ("right" = to the right on the screen, behind him looking down the hill = -x)
// (2026-11-26, R4, Michal: "one time it can be to the right through some rock gap") THE ROCK GAP: on the right detour the path runs into a narrow
// passage between two low-poly rock walls with snowy tops (made in code, flat-shaded, vertex colours: the course's look); they close in to ~8 m
// either side of the line in the middle and open again; boulders at their feet (the snow-props rocks, instanced), icicles under the overhangs,
// warm lanterns on the walls and two of the floodlights' glows moved into the gap so it reads at night; snow puffs drift off the tops as he passes.
// The ride line stays clear (nothing to dodge): any kicker or rail inside works as everywhere (questions, slow motion, tricks).
const inGap = (z) => !!S.gap && z > S.gap.zA - 4 && z < S.gap.zB + 4;
const gapClose = (z) => { const G = S.gap; if (!G) return 0; const u = (z - G.zA) / (G.zB - G.zA); return u <= 0 || u >= 1 ? 0 : Math.pow(Math.sin(Math.PI * u), 0.55); };
const gapHW = (z) => S.gap && (S.gap.kind === 'tunnel' || S.gap.kind === 'forest' || S.gap.kind === 'icecave') ? S.gap.hw : 14 - 8 * gapClose(z);   // (the half-width between the walls: 14 at the mouths, ~6 in the middle: a narrow passage, the ride line clear)
const hsh = (a, b) => { const x = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return x - Math.floor(x); };
function makeRockGap(E, g, Z) {
  const { THREE } = E, G = S.gap, pos = [], col = [], rows = [], C = new THREE.Color(), snow = new THREE.Color(0xeef3ff), rockA = new THREE.Color(0x7a77a6), rockB = new THREE.Color(0x5b587f);
  for (let z = G.zA; z <= G.zB + 0.01; z += 3) { const k = gapClose(z), hw = gapHW(z), H = 1.2 + 11 * k * (0.85 + 0.3 * hsh(z, 1)), cx = X(z);
    rows.push([-1, 1].map((sd) => { const gy = (lx) => gY(cx + sd * lx, z), n = (i) => (hsh(z, i + (sd > 0 ? 7 : 0)) - 0.5);
      return [[hw - 0.3, gy(hw) - 0.6], [hw + 0.5 + n(1) * 0.8, gy(hw) + H * 0.45], [hw - 0.5 + n(2) * 0.6, gy(hw) + H * 0.82], [hw + 1.8 + n(3), gy(hw) + H], [hw + 5 + n(4) * 2, gy(hw) + H * 0.7], [hw + 9, gy(hw + 9) - 0.4]]
        .map(([lx, y]) => [cx + sd * lx, y, z]); })); }
  const tri = (a, b, c) => { pos.push(...a, ...b, ...c); const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) || 1; ny /= l;
    if (Math.abs(ny) > 0.62) C.copy(snow); else C.copy(rockA).lerp(rockB, hsh(a[0], a[2])); for (let i = 0; i < 3; i++) col.push(C.r, C.g, C.b); };
  for (let r = 0; r < rows.length - 1; r++) for (let sd = 0; sd < 2; sd++) { const A = rows[r][sd], B = rows[r + 1][sd];
    for (let i = 0; i < A.length - 1; i++) { if (sd === 0) { tri(A[i], B[i], B[i + 1]); tri(A[i], B[i + 1], A[i + 1]); } else { tri(A[i], A[i + 1], B[i + 1]); tri(A[i], B[i + 1], B[i]); } } }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const walls = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, flatShading: true, side: THREE.DoubleSide, emissive: 0x1c1838 })); walls.castShadow = false; walls.receiveShadow = true; walls.userData.noCast = true; g.add(walls);
  // boulders at the walls' feet (never on the ride line), icicles under the overhangs, lanterns on the walls
  const rocks = [], ice = [], lamps = [];
  for (let z = G.zA + 6; z < G.zB - 4; z += 7) for (const sd of [-1, 1]) { const k = gapClose(z); if (k < 0.15) continue; const hw = gapHW(z), cx = X(z);
    if (hsh(z, sd + 3) < 0.7) { const lx = hw - 0.6 - hsh(z, sd + 4) * 0.8, x = cx + sd * lx; rocks.push([1 + (hsh(z, sd) < 0.5 ? 0 : 1), x, gY(x, z) - 0.25, z, hsh(z, sd + 5) * 6.28, 0.55 + 0.6 * hsh(z, sd + 6)]); } }
  for (let z = G.zA + 4; z < G.zB - 4; z += 2.2) for (const sd of [-1, 1]) { const k = gapClose(z); if (k < 0.3 || hsh(z, sd + 9) < 0.35) continue; const r = rows[Math.min(rows.length - 1, Math.round((z - G.zA) / 3))][sd < 0 ? 0 : 1][2]; ice.push([r[0] - sd * 0.15, r[1] - 0.1, z, 0.6 + hsh(z, sd + 10) * 1.1]); }
  for (let z = G.zA + 14; z < G.zB - 10; z += 16) for (const sd of [-1, 1]) { const r = rows[Math.min(rows.length - 1, Math.round((z - G.zA) / 3))][sd < 0 ? 0 : 1][1]; lamps.push([r[0] - sd * 0.35, r[1] - 0.6, z]); }
  if (rocks.length) g.add(E.instanceField(rocks, (t) => `Rock${t}`));
  const icg = new THREE.ConeGeometry(0.13, 1, 5); icg.translate(0, -0.5, 0); const icm = new THREE.InstancedMesh(icg, new THREE.MeshStandardMaterial({ color: 0xcfe9ff, roughness: 0.2, metalness: 0.1, emissive: 0x2a4a6a }), ice.length), M4 = new THREE.Matrix4();
  ice.forEach(([x, y, z, l], i) => { icm.setMatrixAt(i, M4.makeScale(1, l, 1).setPosition(x, y, z)); }); icm.userData.noCast = true; g.add(icm);
  const lg = new THREE.SphereGeometry(0.22, 8, 6), lm = new THREE.InstancedMesh(lg, new THREE.MeshBasicMaterial({ color: 0xffc46b, toneMapped: false }), lamps.length); lamps.forEach(([x, y, z], i) => lm.setMatrixAt(i, M4.makeTranslation(x, y, z))); lm.userData.noCast = true; g.add(lm);
  E.far(walls); E.far(icm); E.far(lm);
  S.gapTris = pos.length / 9 + ice.length * 10 + lamps.length * 80;
}
// (2026-11-27, R5, Michal: "one time ti can go to left through some snowtunel a here are bars to slide on") THE SNOW TUNNEL: the left detour
// runs through a tunnel carved in deep snow: a rounded snowy shell outside, an icy blue arch inside (a soft glow), thick snowy mouths, icicles at
// both ends, cool lanterns and glints on the ice, two of the floodlight glows inside (tinted blue). It holds the course's rails (1–2): their
// questions (on the approach, in slow motion) and S2's jib tricks work as everywhere. The camera stays under the roof and inside the walls.
// (S6) {ice: true} = Alaska's ICE CAVE in a glacier: glowing deep-blue ice walls with pale streaks, a glacier-blue shell, many more icicles, shafts of
// light falling through cracks in the roof (no lanterns), its own blue glows. The same shape and camera rules as the snow tunnel.
function makeTunnel(E, g, Z, opt = {}) {
  const ic = !!opt.ice, { THREE } = E, G = S.gap, hw = G.hw, H = G.h, N = 14, inner = [], outer = [], ci = [], co = [], C = new THREE.Color(), iceA = new THREE.Color(ic ? 0x2f8fe0 : 0x8ccaf5), iceB = new THREE.Color(ic ? 0x9fe8ff : 0xd2ecff), snowC = new THREE.Color(ic ? 0xcfe8ff : 0xf1f5ff), rows = [];
  for (let z = G.zA; z <= G.zB + 0.01; z += 2.5) { const cx = X(z), base = gY(cx, z) - 0.35, ri = [], ro = [];
    for (let k = 0; k <= N; k++) { const th = Math.PI * k / N, wob = 1 + (hsh(z, k) - 0.5) * 0.06;
      ri.push([cx + hw * wob * Math.cos(th), base + H * Math.sin(th) * (0.97 + hsh(z, k + 30) * 0.06), z]);
      ro.push([cx + (hw + 2.4 + hsh(z, k + 60) * 0.8) * Math.cos(th), base - 0.4 + (H + 2.6 + hsh(z, k + 90) * 0.8) * Math.sin(th), z]); }
    rows.push([ri, ro]); }
  const quad = (P, Cs, a, b, c, d, col) => { P.push(...a, ...b, ...c, ...a, ...c, ...d); for (let i = 0; i < 6; i++) Cs.push(col.r, col.g, col.b); };
  for (let r = 0; r < rows.length - 1; r++) for (let k = 0; k < N; k++) { const A = rows[r], B = rows[r + 1];
    C.copy(iceA).lerp(iceB, hsh(r, k)); if (hsh(k, r + 5) > 0.93) C.lerp(snowC, 0.7); quad(inner, ci, A[0][k], B[0][k], B[0][k + 1], A[0][k + 1], C.clone());
    C.copy(snowC).multiplyScalar(0.94 + hsh(r, k + 7) * 0.06); quad(outer, co, A[1][k], A[1][k + 1], B[1][k + 1], B[1][k], C.clone()); }
  for (const r of [0, rows.length - 1]) for (let k = 0; k < N; k++) { const R = rows[r]; C.copy(snowC); quad(outer, co, R[0][k], R[1][k], R[1][k + 1], R[0][k + 1], C.clone()); }   // (the two mouths: thick snowy arches)
  const mk = (P, Cs, mat) => { const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(Cs, 3)); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, mat); m.castShadow = false; m.receiveShadow = true; m.userData.noCast = true; g.add(m); E.far(m); return m; };
  mk(inner, ci, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: ic ? 0.12 : 0.25, metalness: 0.1, flatShading: true, side: THREE.DoubleSide, emissive: ic ? 0x2470d0 : 0x1d4a80, emissiveIntensity: ic ? 0.95 : 0.55 }));
  mk(outer, co, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.9, flatShading: true, side: THREE.DoubleSide }));
  // icicles hanging from the roof near both mouths, cool lanterns along the walls, glints on the ice
  const ice = [], lamps = [], glint = [], shafts = [], M4 = new THREE.Matrix4();
  for (let r = 0; r < rows.length; r++) { const z = rows[r][0][0][2], nearMouth = r < 4 || r > rows.length - 5;
    for (let k = 3; k <= N - 3; k++) { if (hsh(r, k + 11) < (ic ? (nearMouth ? 0.25 : 0.55) : nearMouth ? 0.45 : 0.85)) continue; const p = rows[r][0][k]; ice.push([p[0], p[1] - 0.05, z, 0.5 + hsh(r, k + 12) * (nearMouth ? 1.3 : 0.7)]); }
    if (!ic && r % 5 === 2) for (const k of [2, N - 2]) { const p = rows[r][0][k], cx = X(z); lamps.push([p[0] + (cx - p[0]) * 0.06, p[1], z]); }
    if (ic && r % 5 === 3 && r > 1 && r < rows.length - 2) shafts.push([X(z) + (r % 10 === 3 ? 2.4 : -2.6), gY(X(z), z) - 0.3, z]);
    for (let k = 1; k < N; k++) if (hsh(r, k + 40) > 0.82) { const p = rows[r][0][k], cx = X(z); glint.push(p[0] + (cx - p[0]) * 0.02, p[1] - 0.05, z); } }
  const icg = new THREE.ConeGeometry(0.12, 1, 5); icg.translate(0, -0.5, 0); const icm = new THREE.InstancedMesh(icg, new THREE.MeshStandardMaterial({ color: 0xd6f0ff, roughness: 0.15, metalness: 0.1, emissive: 0x2a5a8a }), Math.max(1, ice.length));
  ice.forEach(([x, y, z, l], i) => icm.setMatrixAt(i, M4.makeScale(1, l, 1).setPosition(x, y, z))); icm.count = ice.length; icm.userData.noCast = true; g.add(icm); E.far(icm);
  const lm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.2, 8, 6), new THREE.MeshBasicMaterial({ color: 0xc4ecff, toneMapped: false }), Math.max(1, lamps.length)); lamps.forEach(([x, y, z], i) => lm.setMatrixAt(i, M4.makeTranslation(x, y, z))); lm.count = lamps.length; lm.userData.noCast = true; g.add(lm); E.far(lm);
  if (shafts.length) { const sg = new THREE.CylinderGeometry(0.45, 1.5, H, 10, 1, true); sg.translate(0, H / 2, 0); const sm = new THREE.InstancedMesh(sg, new THREE.MeshBasicMaterial({ color: 0xcdefff, transparent: true, opacity: 0.17, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, toneMapped: false, fog: false }), shafts.length);
    shafts.forEach(([x, y, z], i) => sm.setMatrixAt(i, M4.makeTranslation(x, y, z))); sm.userData.noCast = true; g.add(sm); }   // (S6: light falling through the cracks in the roof)
  const gg = new THREE.BufferGeometry(); gg.setAttribute('position', new THREE.Float32BufferAttribute(glint, 3)); const pts = new THREE.Points(gg, new THREE.PointsMaterial({ color: 0xffffff, size: 0.14, sizeAttenuation: true, transparent: true, opacity: 0.9, depthWrite: false })); pts.userData.noCast = true; g.add(pts);
}
// (2026-11-27, R6, Michal: "one time to the right and right to deive through igluu ... you just ride and break thriugh their wall on the way out
// on the way in youre going theough entrence") THE IGLOO: on the right detour he rides IN through the igloo's entrance tunnel, across the round
// inside (snow blocks, warm light, furs, a little table and pots), and SMASHES OUT through the far wall: the blocks burst outward (pooled chunks),
// a snow puff, a crunch, a short slow-motion moment. Every igloo run; never tied to an answer. A clear spot beside his line waits for the fire and
// the people (R7/R8): a placeholder glow for now. The camera comes lower and closer round the igloo, so it never touches the dome or the tunnel.
const IG = { wall: null, deb: null, vel: [], t: -1, grp: null };
const IG_JUMP = { name: 'IGLOO JUMP', len: 3.4, lip: 0.85, w: 3.0, back: 1.2, T: 1.05, H: 1.45, table: 0, gap: false, look: 'igloo', spon: null, lipC: 0xdfe8ff, arch: 0 }, IG_WALL = 4.4;   // (2026-12-01: the small snow kicker in the igloo; the far wall 4.4 m past its lip: he is in the air, ~2 m up)
function makeIgloo(E, g, Z) {
  const { THREE } = E, G = S.gap, Rd = G.R, cx = X(G.cz), grp = new THREE.Group(); grp.position.set(cx, gY(cx, G.cz) - 0.15, G.cz); grp.rotation.x = Math.atan(S.SL); IG.grp = grp;
  IG.cut = false; IG.bonk = null; IG.cine = null; IG.holeC = null; holeU(E).uHoleOn.value = 0; if (IG.black) IG.black.style.opacity = '0'; S.igMiss = false;   // (2026-12-01: a whole wall again)
  const blockC = (i, j, k = 0) => new THREE.Color().setHSL(0.58, 0.25 + 0.1 * hsh(i, j + k), 0.9 + 0.07 * hsh(j, i + k));
  // (W3 2026-11-27, Michal: "the igloo wall where you break out ... the same as the regular ... you don't know where you are going until you break
  // the wall") the dome: smooth snow blocks (soft shading from the sphere's own normals, block-coloured courses), the doorway in cut out; the
  // exit patch is NOT a different wall: it is the dome itself, split into chunks that only fly when he hits it (nothing marks where it is)
  const sg = new THREE.SphereGeometry(Rd, 64, 18, 0, Math.PI * 2, 0, Math.PI / 2).toNonIndexed(), P = sg.attributes.position, cols = [], keep = [], nrm = [], plug = new Map();
  const inPlug = (mx, my, mz) => mz > 0 && Math.abs(mx) < 3.0 && my < 4.7, cellOf = (mx, my) => { const r = Math.floor(my / 0.78), j = (r % 2) * 0.5; return r * 16 + Math.floor((mx + 3.0) / 0.86 + j + (hsh(r, 3) - 0.5) * 0.4); };
  for (let t = 0; t < P.count; t += 3) { let mx = 0, my = 0, mz = 0; for (let k = 0; k < 3; k++) { mx += P.getX(t + k) / 3; my += P.getY(t + k) / 3; mz += P.getZ(t + k) / 3; }
    if (mz < 0) { let cut = false; for (let k = 0; k < 3; k++) if (Math.abs(P.getX(t + k)) < 2.5 && P.getY(t + k) < 4.1) cut = true; if (cut) continue; }   // (the doorway in)
    const c = blockC(Math.round(my * 1.4), Math.round(Math.atan2(mx, mz) * 4)), dst = inPlug(mx, my, mz) ? (plug.get(cellOf(mx, my)) || (plug.set(cellOf(mx, my), { p: [], c: [], n: [] }), plug.get(cellOf(mx, my)))) : { p: keep, c: cols, n: nrm };
    for (let k = 0; k < 3; k++) { const x = P.getX(t + k), y = P.getY(t + k), z = P.getZ(t + k), l = Math.hypot(x, y, z) || 1; dst.p.push(x, y, z); dst.c.push(c.r, c.g, c.b); dst.n.push(x / l, y / l, z / l); } }
  const domeM = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.85, side: THREE.DoubleSide, emissive: 0x3a2a1a, emissiveIntensity: 0.35 }); holeMat(E, domeM);
  const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.Float32BufferAttribute(keep, 3)); dg.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3)); dg.setAttribute('normal', new THREE.Float32BufferAttribute(nrm, 3));
  const dome = new THREE.Mesh(dg, domeM); dome.userData.noCast = true; grp.add(dome); IG.dome = dome;
  // the entrance tunnel (a half-pipe of blocks on the uphill side)
  const tg = new THREE.CylinderGeometry(2.6, 2.6, 7, 24, 3, true, Math.PI / 2, Math.PI); tg.rotateX(Math.PI / 2); tg.translate(0, 0, -Rd - 2.2);
  const tunnel = new THREE.Mesh(tg, new THREE.MeshStandardMaterial({ color: 0xe9f1ff, roughness: 0.85, side: THREE.DoubleSide })); tunnel.userData.noCast = true; grp.add(tunnel); IG.tunnel = tunnel;
  // the exit patch's chunks: each a piece of the dome (the same colours, the same surface) with a little thickness, its pivot at its middle
  IG.chunks = []; IG.t = -1; IG.fx = null; const chM = domeM, inM = new THREE.MeshStandardMaterial({ color: 0xe6eefa, roughness: 0.9, side: THREE.DoubleSide }); holeMat(E, inM);
  for (const [, d] of plug) { if (!d.p.length) continue; let cx0 = 0, cy0 = 0, cz0 = 0; const n = d.p.length / 3; for (let i = 0; i < d.p.length; i += 3) { cx0 += d.p[i] / n; cy0 += d.p[i + 1] / n; cz0 += d.p[i + 2] / n; }
    const pos = [], col = [], nn = [], back = []; for (let i = 0; i < d.p.length; i += 3) { pos.push(d.p[i] - cx0, d.p[i + 1] - cy0, d.p[i + 2] - cz0); col.push(d.c[i], d.c[i + 1], d.c[i + 2]); nn.push(d.n[i], d.n[i + 1], d.n[i + 2]); back.push(d.p[i] - cx0 + d.n[i] * 0.45, d.p[i + 1] - cy0 + d.n[i + 1] * 0.45, d.p[i + 2] - cz0 + d.n[i + 2] * 0.45); }
    const cg = new THREE.BufferGeometry(); cg.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); cg.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); cg.setAttribute('normal', new THREE.Float32BufferAttribute(nn, 3));
    const ch = new THREE.Group(), face = new THREE.Mesh(cg, chM), bg2 = new THREE.BufferGeometry(); bg2.setAttribute('position', new THREE.Float32BufferAttribute(back, 3)); bg2.computeVertexNormals(); const bk = new THREE.Mesh(bg2, inM);
    ch.add(face, bk); ch.position.set(cx0, cy0, cz0); face.userData.noCast = bk.userData.noCast = true; grp.add(ch); IG.chunks.push({ o: ch, p0: ch.position.clone(), v: null, w: null }); }
  IG.slots = IG.chunks.map((c) => [c.p0.x, c.p0.y, c.p0.z]);
  const igTok = grp; igKit(E).then((kit) => { if (IG.grp === igTok && IG.t < 0) { iglooKitDress(E, grp, kit); for (const sp of IG.warmSp || []) sp.material.map = igSprite(THREE, sp.userData.k); precompile(E, grp); } }).catch((e) => console.warn('igloo kit', e));
  IG.props = []; igCosy(THREE, grp, Rd);
  // inside: furs (rugs), a little table, pots, and the fire spot (a ring of stones + a warm glow) beside his line
  const fx = 4.4, fz = 0.5, rugM = [0x8a5a3a, 0x6e4a32, 0xa57148].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 1 }));
  for (const [x, z, r, m] of [[fx - 1.6, fz - 1.4, 1.3, 0], [fx + 0.6, fz + 1.9, 1.1, 1], [fx - 1.2, fz + 1.7, 1.0, 2], [-4.6, 2.5, 1.2, 1]]) { const rug = new THREE.Mesh(new THREE.CircleGeometry(r, 9), rugM[m]); rug.rotation.x = -Math.PI / 2; rug.position.set(x, 0.18, z); grp.add(rug); IG.props.push(rug); }
  const wood = new THREE.MeshStandardMaterial({ color: 0x7a4f2e, roughness: 0.9 }), table = new THREE.Group(), part = (geo, x, y, z) => { const m = new THREE.Mesh(geo, wood); m.position.set(x, y, z); table.add(m); }; part(new THREE.BoxGeometry(1.4, 0.1, 0.8), 0, 0.62, 0);
  for (const [a, b] of [[-0.6, -0.3], [0.6, -0.3], [-0.6, 0.3], [0.6, 0.3]]) part(new THREE.BoxGeometry(0.08, 0.6, 0.08), a, 0.3, b); table.position.set(-4.8, 0.15, -2.2); grp.add(table); IG.props.push(table);
  const potM = new THREE.MeshStandardMaterial({ color: 0x3d3f52, roughness: 0.6, metalness: 0.3 }); for (const [x, z, s2] of [[-4.6, -2.1, 0.22], [-4.95, -2.35, 0.16], [-6.2, 0.8, 0.3], [6.4, -2.6, 0.26]]) { const pot = new THREE.Mesh(new THREE.CylinderGeometry(s2, s2 * 0.85, s2 * 1.4, 8), potM); pot.position.set(x, x === -6.2 || x === 6.4 ? 0.15 + s2 * 0.7 : 0.69 + s2 * 0.7, z); grp.add(pot); IG.props.push(pot); }
  // (2026-11-27, R8, Michal: "the fire should be copied from the source as it was in adventure game") Foxino Adventures' campfire, copied:
  // its fire pit (camp-firepit.glb: the ring of stones and the logs), Patrik's three flames (a big one and two smaller, the same offsets), the
  // embers floating up, the warm light flickering by the same formula; all ×2 (the Adventures camp is at a smaller scale). New here only: a
  // little smoke that rises and fades well under the roof.
  const SC = 2, base = 0.15; IG.flames = []; IG.embers = []; IG.smoke = [];
  // (as Adventures' inst() dresses a model: glow parts unlit and bright, the rest matte and flat-shaded; the tripod with its pot over the fire)
  const dressKit = (o) => o.traverse((m) => { if (!m.isMesh) return; m.castShadow = false; m.userData.noCast = true; const ms = Array.isArray(m.material) ? m.material : [m.material];
    m.material = ms.map((mt) => { mt = mt.clone(); if (/glow/i.test(mt.name)) return new THREE.MeshBasicMaterial({ color: mt.color, vertexColors: mt.vertexColors, toneMapped: false }); if (mt.isMeshStandardMaterial) { mt.roughness = Math.max(0.75, mt.roughness ?? 1); mt.metalness = Math.min(0.15, mt.metalness ?? 0); mt.flatShading = true; } return mt; }); if (m.material.length === 1) m.material = m.material[0]; });
  if (S.firepit) { const fp = S.firepit.clone(true); dressKit(fp); fp.scale.set(SC, SC * 1.35, SC); fp.position.set(fx, base + 0.006, fz); fp.rotation.y = 0.3; grp.add(fp); }   // (a little taller: it reads from the game's higher camera)
  if (S.tripod) { const tp = S.tripod.clone(true); dressKit(tp); tp.scale.setScalar(0.86 * SC); tp.position.set(fx, base + 0.006, fz); tp.rotation.y = 0.3; grp.add(tp); }
  else { const stoneM = new THREE.MeshStandardMaterial({ color: 0x55586a, roughness: 1, flatShading: true }); for (let i = 0; i < 8; i++) { const a2 = i * Math.PI / 4, st = new THREE.Mesh(new THREE.DodecahedronGeometry(0.22, 0), stoneM); st.position.set(fx + Math.cos(a2) * 0.75, 0.25, fz + Math.sin(a2) * 0.75); grp.add(st); } }
  for (const [dx, dy, dz, sc, seed, map] of [[0, 0.08, 0, 1.25, 1, 0], [0.14, 0.06, -0.08, 0.85, 2, 1], [-0.13, 0.06, 0.07, 0.75, 3, 0]]) {
    const fk = makeFlame({ height: 0.5, width: 1, seed, map }), fg = new THREE.Group(); fk.object.position.y = -0.04; fg.add(fk.object); fg.position.set(fx + dx * SC, base + dy * SC, fz + dz * SC); fg.scale.setScalar(sc * SC); grp.add(fg); IG.flames.push(fk); }
  { const em = new THREE.MeshBasicMaterial({ color: '#ffb24a', toneMapped: false }), eg = new THREE.OctahedronGeometry(0.018 * SC, 0);
    for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(eg, em); grp.add(m); IG.embers.push({ m, t: i / 12 * 2.4, x: (hsh(i, 1) - 0.5) * 0.2, z: (hsh(i, 2) - 0.5) * 0.2 }); } }
  { const c = document.createElement('canvas'); c.width = c.height = 64; const x2 = c.getContext('2d'), gr = x2.createRadialGradient(32, 32, 2, 32, 32, 31); gr.addColorStop(0, 'rgba(210,205,215,.55)'); gr.addColorStop(1, 'rgba(210,205,215,0)'); x2.fillStyle = gr; x2.fillRect(0, 0, 64, 64);
    const st = new THREE.CanvasTexture(c); for (let i = 0; i < 8; i++) { const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: st, transparent: true, depthWrite: false, opacity: 0 })); grp.add(sp); IG.smoke.push({ sp, t: i / 8 * 3.2 }); } }
  IG.fire = { x: fx, y: base, z: fz, SC };
  g.add(grp); grp.traverse((o) => { if (o.isMesh) E.far(o); });   // (the wall and the debris switch on and off themselves: the far-culling would undo that)
  IG.warm = false; IG.warmSp = ['puff', 'spark'].map((k) => { const sp = new THREE.Sprite(igFxMat(THREE, k)); sp.visible = false; sp.userData.k = k; grp.add(sp); return sp; });   // (2026-12-01: the burst's two sprite looks, hidden, so their shaders and pictures are ready before the wall breaks)
  precompile(E, grp);   // (now that it's in the scene: before, it was compiled while not in it, so not at all)
  IG.fireWorld = new THREE.Vector3(fx, 1.6, fz).applyMatrix4(grp.matrixWorld.compose(grp.position, grp.quaternion, grp.scale));
}
// (W3) the lanes' smooth igloo: the shell (dome + tunnel, the exit patch cut out along block joints) and that patch pre-fractured into chunks
// that share the shell's own material, so nothing tells you where the wall will break (lane A's whole plug stands in until lane B's chunks arrive)
function iglooKitDress(E, grp, kit) {
  const { THREE } = E, chunkSrc = kit.SM_Igloo_WallChunks || kit.SM_Igloo_ExitPlug; if (!kit.SM_Igloo_Shell || !chunkSrc) return;
  const drop = (o) => { if (o && o.parent) o.parent.remove(o); }, shell = kit.SM_Igloo_Shell.clone(true); let snowM = null;
  shell.traverse((m) => { if (!m.isMesh) return; m.userData.noCast = true; m.castShadow = false; m.receiveShadow = true; if (!snowM) snowM = m.material; });
  if (snowM) { snowM.side = THREE.DoubleSide; snowM.emissive && snowM.emissive.setHex(0x3a2a1a); snowM.emissiveIntensity = 0.3; }   // (the same cosy warmth as before)
  drop(IG.dome); drop(IG.tunnel); for (const c of IG.chunks) drop(c.o); grp.add(shell); E.far(shell); shell.traverse((m) => { if (m.isMesh) [].concat(m.material).forEach((mt) => holeMat(E, mt)); });
  const src = chunkSrc.clone(true), nodes = []; src.updateMatrixWorld(true); let solid = null;
  if (kit.SM_Igloo_WallChunks && kit.SM_Igloo_ExitPlug) { solid = kit.SM_Igloo_ExitPlug.clone(true); solid.traverse((m) => { if (m.isMesh) { m.userData.noCast = true; m.castShadow = false; m.receiveShadow = true; if (snowM) m.material = snowM; } }); }
  src.traverse((o) => { if (/^WallChunk_\d+$/i.test(o.name) && !nodes.some((n) => { let p = o.parent; while (p) { if (p === n) return true; p = p.parent; } return false; })) nodes.push(o); }); if (!nodes.length) src.traverse((o) => { if (o.isMesh && !nodes.length) nodes.push(o); });   // (each chunk node whole: its snow faces and its cut faces fly together)
  IG.chunks = nodes.map((nd) => { const w = new THREE.Vector3(); nd.getWorldPosition(w);
    nd.traverse((m) => { if (!m.isMesh) return; m.userData.noCast = true; m.castShadow = false; const ms = Array.isArray(m.material) ? m.material : [m.material]; m.material = ms.map((mt) => { const r = /fracture/i.test(mt.name || '') ? mt : snowM || mt; holeMat(E, r); return r; }); if (m.material.length === 1) m.material = m.material[0]; });
    const ch = new THREE.Group(); ch.position.copy(w); nd.position.set(0, 0, 0); nd.quaternion.identity(); nd.scale.set(1, 1, 1); ch.add(nd); if (!solid) { grp.add(ch); E.far(ch); } return { o: ch, p0: w.clone(), v: null, w: null }; });
  if (solid) { IG.solid = solid; IG.chunkGrp = grp; grp.add(solid); E.far(solid); solid.traverse((m) => { if (m.isMesh) [].concat(m.material).forEach((mt) => holeMat(E, mt)); }); }   // (N13: the wall stays ONE solid piece until the hit, so no chunk seams give away where he'll break out; the chunks go in at the smash)
  IG.slots = IG.chunks.map((c) => [c.p0.x, c.p0.y, c.p0.z]);
  FAM.on = false; iglooFamily(E, grp); const L = kit.layout && kit.layout.props; IG.inside = (IG.inside || []).filter((o) => FAM.list.some((F) => F.o === o)); if (L && L.every((it) => kit[it.model.replace('.glb', '')])) { for (const o of IG.props) drop(o);
    for (const it of L) { const o = kit[it.model.replace('.glb', '')].clone(true); o.position.set(it.x, it.y, it.z); o.rotation.y = (it.rot_y_deg || 0) * Math.PI / 180;
      o.traverse((m) => { if (!m.isMesh) return; m.userData.noCast = true; m.castShadow = false; m.receiveShadow = true; if (/glow/i.test(m.name) || /glow/i.test((m.material && m.material.name) || '')) m.material = new THREE.MeshBasicMaterial({ color: 0xffc070, toneMapped: false }); }); grp.add(o); IG.inside.push(o);
      if (/Lantern/.test(it.model)) { const top = Math.sqrt(Math.max(0, 81 - it.x * it.x - it.z * it.z)) - 0.1, cord = new THREE.Mesh(new THREE.CylinderGeometry(0.015, 0.015, top - it.y, 6), new THREE.MeshStandardMaterial({ color: 0x5a4636, roughness: 0.9 })); cord.position.set(it.x, (top + it.y) / 2, it.z); grp.add(cord); IG.inside.push(cord); } } }   // (lane C's cosy props where its layout puts them; a cord up to the dome for the lantern)
}
// (N13, night 27→28 Nov: "make it cosier, a few more Christmas touches") a garland of pine with warm bulbs round the inside of the dome (broken at the
// doorway and over the exit patch, so it never marks where you'll break out), a small decorated tree with a star and gifts beside it
function igCosy(THREE, grp, Rd) {
  const gm = new THREE.MeshStandardMaterial({ color: 0x2f7a3a, roughness: 0.9 }), M4 = new THREE.Matrix4(), V = new THREE.Vector3(), Q = new THREE.Quaternion(), bulbs = [], gy = 2.7, gr = Math.sqrt(Rd * Rd - gy * gy) - 0.25;
  for (const [a0, a1] of [[0.42, Math.PI - 0.36], [Math.PI + 0.36, 2 * Math.PI - 0.42]]) {   // (angles from +Z: the exit patch near 0, the doorway near π)
    const pts = []; for (let a = a0; a <= a1 + 1e-6; a += 0.12) pts.push(new THREE.Vector3(Math.sin(a) * gr, gy - 0.25 * Math.pow(Math.sin((a - a0) / (a1 - a0) * Math.PI * 6), 2), Math.cos(a) * gr));
    const cv = new THREE.CatmullRomCurve3(pts), tube = new THREE.Mesh(new THREE.TubeGeometry(cv, 44, 0.1, 4, false), gm); tube.userData.noCast = true; grp.add(tube);
    for (let k = 0.01; k < 1; k += 0.035) bulbs.push(cv.getPoint(k)); }
  const cols = [0xffc070, 0xff6a5a, 0x7fd8ff, 0xffe27a, 0x9cff8a], bm = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.08, 0), new THREE.MeshBasicMaterial({ toneMapped: false }), bulbs.length);
  bulbs.forEach((p, i) => { bm.setMatrixAt(i, M4.makeTranslation(p.x, p.y - 0.12, p.z)); bm.setColorAt(i, new THREE.Color(cols[i % cols.length])); }); bm.userData.noCast = true; grp.add(bm);
  const tx = -6.1, tz = -1.4, tree = new THREE.Group(), tm = new THREE.MeshStandardMaterial({ color: 0x2c7a44, roughness: 0.85 }), sm = new THREE.MeshStandardMaterial({ color: 0xf4f8ff, roughness: 0.9 });
  [[1.05, 1.3, 0.55], [0.82, 1.1, 1.25], [0.58, 0.95, 1.9], [0.34, 0.75, 2.45]].forEach(([r, h, y]) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 10), tm); c.position.y = y; tree.add(c); const sn = new THREE.Mesh(new THREE.ConeGeometry(r * 0.55, h * 0.35, 10), sm); sn.position.y = y + h * 0.33; tree.add(sn); });
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.15, 0.4, 6), new THREE.MeshStandardMaterial({ color: 0x6b4426, roughness: 0.9 })); trunk.position.y = 0.2; tree.add(trunk);
  const star = new THREE.Mesh(new THREE.OctahedronGeometry(0.2, 0), new THREE.MeshBasicMaterial({ color: 0xffd84a, toneMapped: false })); star.position.y = 3.0; star.scale.set(1, 1.3, 0.5); tree.add(star);
  const tb = new THREE.InstancedMesh(new THREE.OctahedronGeometry(0.07, 0), new THREE.MeshBasicMaterial({ toneMapped: false }), 22); for (let i = 0; i < 22; i++) { const y = 0.5 + (i / 22) * 2.1, r = 0.95 * (1 - (y - 0.3) / 2.6) + 0.12, a = i * 2.4; tb.setMatrixAt(i, M4.makeTranslation(Math.cos(a) * r, y, Math.sin(a) * r)); tb.setColorAt(i, new THREE.Color(cols[i % cols.length])); } tree.add(tb);
  tree.position.set(tx, 0.12, tz); tree.traverse((o) => { o.userData.noCast = true; }); grp.add(tree);
  [[0.95, 0.4, 0xd83a4a, 0xffd23f], [-0.1, 0.9, 0x3a7ad8, 0xffffff], [0.6, -0.8, 0x2fbf6a, 0xff5fa2], [-0.9, 0.1, 0xffc23a, 0xd83a4a]].forEach(([dx, dz, c, rib], i) => { const s2 = 0.32 + (i % 2) * 0.1, gb = new THREE.Group(), box = new THREE.Mesh(new THREE.BoxGeometry(s2, s2 * 0.8, s2), new THREE.MeshStandardMaterial({ color: c, roughness: 0.6 })), rm = new THREE.MeshStandardMaterial({ color: rib, roughness: 0.5 });
    gb.add(box); for (const [w, d] of [[s2 + 0.01, 0.06], [0.06, s2 + 0.01]]) { const r2 = new THREE.Mesh(new THREE.BoxGeometry(w, s2 * 0.8 + 0.01, d), rm); gb.add(r2); } gb.position.set(tx + dx, 0.12 + s2 * 0.4, tz + dz); gb.rotation.y = i * 0.7; gb.traverse((o) => { o.userData.noCast = true; }); grp.add(gb); });
}
// (R7, night 27→28 Nov: "the family inside the igloo, idle, then a shocked reaction when Foxino smashes out") the igloo family (Michal's Tripo
// characters: a polar bear, an arctic hare, a snowy owl) on the rugs beside his line. No clips needed: their own bones are posed in code: a breathing
// idle, a turn to watch him ride past, and on the burst a little jump, a lean back and both arms thrown up.
const FAM = { list: [], on: false };
function iglooFamily(E, grp) {
  if (FAM.on) return; FAM.on = true; FAM.list = []; const { THREE } = E;
  const kx = innerWidth < innerHeight ? 1.1 : innerWidth / innerHeight < 1.5 ? 1.4 : 1.7, owlY = 0.55, ox = kx * 0.5;   /* (all three in frame at the burst: their side offset follows how wide the camera sees) */
  const spots = [['igloo-bear', 1.5, kx, 6.9, -Math.PI + 0.35], ['igloo-hare', 1.25, -kx, 7.2, Math.PI - 0.35], ['igloo-owl', 1.0, ox, 8.3, -Math.PI + 0.1]];
  { const blk = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.5, owlY, 18), new THREE.MeshStandardMaterial({ color: 0xeef2fd, roughness: 0.9 })); blk.position.set(ox, 0.1 + owlY / 2, 8.3); blk.userData.noCast = true; grp.add(blk); (IG.inside || (IG.inside = [])).push(blk); }   /* (the owl's snow block, between the bear and the wall) */   /* (in view ahead of him as he rides toward the exit wall, facing his line) */
  spots.forEach(([n, ht, x, z, yaw], i) => E.loadGLB(`models/igloo/family/${n}.glb?v=2`).then((gl) => { if (!IG.grp || IG.grp !== grp) return; const o = gl.scene; o.updateMatrixWorld(true);
    const bb = new THREE.Box3().setFromObject(o), sc = ht / Math.max(0.01, bb.max.y - bb.min.y); o.scale.setScalar(sc); o.position.set(x, 0.1 + (n === 'igloo-owl' ? owlY : 0) - bb.min.y * sc, z); o.rotation.y = yaw;
    const bones = {}; o.traverse((m) => { if (m.isMesh) { m.castShadow = false; m.userData.noCast = true; m.receiveShadow = true; m.frustumCulled = false; } if (m.isBone) { const k = m.name.replace(/^mixamorig[:_]?/i, ''); if (!bones[k]) bones[k] = m; } });
    const B = (k) => bones[k] || null, F = { o, y0: o.position.y, yaw, i, spine: B('Spine') || B('Spine1'), chest: B('Spine2') || B('Spine1'), head: B('Head'), la: B('LeftArm'), ra: B('RightArm'), lf: B('LeftForeArm'), rf: B('RightForeArm') };
    F.rest = {}; for (const k of ['spine', 'chest', 'head', 'la', 'ra', 'lf', 'rf']) if (F[k]) F.rest[k] = F[k].quaternion.clone();
    grp.add(o); (IG.inside || (IG.inside = [])).push(o); FAM.list.push(F); precompile(E, o); }).catch(() => {}));   /* (2026-12-01: its shaders and textures ready long before he rides in) */
}
const _fq = { q: null, e: null, v: null };
function famTick(E, dt) {
  if (!FAM.list.length) return; const { THREE } = E, t = performance.now() / 1000, sh = IG.t >= 0 ? Math.min(1, IG.t / 0.22) * (1 - Math.min(1, Math.max(0, IG.t - 1.6) / 0.8)) : 0;
  const q = _fq.q || (_fq.q = new THREE.Quaternion()), e = _fq.e || (_fq.e = new THREE.Euler()), v = _fq.v || (_fq.v = new THREE.Vector3()), rp = S.a && S.a.g.position;
  for (const F of FAM.list) { F.o.visible = !S.gap || E.camera.position.z < S.gap.exit - 0.3;   /* (once the camera is out, they're behind the wall: not drawn) */ const set = (k, x, y, z) => { if (!F[k]) return; F[k].quaternion.copy(F.rest[k]).multiply(q.setFromEuler(e.set(x, y, z))); };
    const br = Math.sin(t * 1.9 + F.i * 1.7);
    // watching him: the whole body turns a little toward him (in the igloo's own frame), up to ±0.7 rad from where it stood
    if (rp && F.o.parent) { v.copy(rp); F.o.parent.worldToLocal(v); const want = Math.atan2(v.x - F.o.position.x, v.z - F.o.position.z); let d = want - F.yaw; d = Math.atan2(Math.sin(d), Math.cos(d)); F.o.rotation.y += (F.yaw + Math.max(-0.7, Math.min(0.7, d)) - F.o.rotation.y) * Math.min(1, dt * 3); }
    set('spine', 0.03 * br - 0.25 * sh, 0, 0); set('chest', 0.02 * br - 0.15 * sh, 0, 0); set('head', -0.04 * br - 0.35 * sh, 0, 0.05 * Math.sin(t * 0.7 + F.i));
    F.o.updateMatrixWorld(true); for (const [k, sd] of [['la', 1], ['ra', -1]]) { const bn = F[k]; if (!bn) continue; bn.quaternion.copy(F.rest[k]); if (sh <= 0.001 || !bn.children.length) continue;   // (arms thrown up: aimed in world space, so it works whatever the rig's bone axes are)
      bn.updateMatrixWorld(true); const c0 = bn.getWorldPosition(new THREE.Vector3()), c1 = bn.children[0].getWorldPosition(new THREE.Vector3()), cur = c1.sub(c0).normalize();
      const fq = F.o.getWorldQuaternion(new THREE.Quaternion()), tgt = new THREE.Vector3(sd * 0.42, 0.9, 0.12).normalize().applyQuaternion(fq), wq = bn.getWorldQuaternion(new THREE.Quaternion()), pq = bn.parent.getWorldQuaternion(new THREE.Quaternion()).invert();
      const up = pq.multiply(new THREE.Quaternion().setFromUnitVectors(cur, tgt).multiply(wq)); bn.quaternion.slerp(up, sh); }
    set('lf', 0, 0, 0); set('rf', 0, 0, 0);
    F.o.position.y = F.y0 + 0.28 * Math.max(0, Math.sin(Math.min(1, IG.t >= 0 ? IG.t / 0.55 : 0) * Math.PI)) + 0.008 * br; }
}
function iglooFire(E, dt) {
  famTick(E, dt); const F = IG.fire; if (!F) return; const T = E.T;
  for (const fk of IG.flames) fk.update(dt, E.camera);
  for (const e of IG.embers) { e.t = (e.t + dt) % 2.4; const k = e.t / 2.4; e.m.position.set(F.x + (e.x + Math.sin(T * 2 + e.t * 5) * 0.08 * k) * F.SC, F.y + (0.5 + k * 2.2) * F.SC * 0.8, F.z + e.z * F.SC); e.m.scale.setScalar(1 - k); }
  for (const p of IG.smoke) { p.t = (p.t + dt) % 3.2; const k = p.t / 3.2; p.sp.position.set(F.x + Math.sin(T * 0.7 + p.t * 3) * 0.3 * k, F.y + 1.6 + k * 2.6, F.z + Math.cos(T * 0.5 + p.t * 2) * 0.2 * k); p.sp.scale.setScalar(0.5 + k * 1.6); p.sp.material.opacity = 0.35 * Math.sin(Math.PI * k); }   // (gone by ~4.4 m: well under the roof)
  if (IG.light) { const k = 1 + Math.sin(T * 17) * 0.12 + Math.sin(T * 7.3) * 0.08; IG.light.intensity = IG.lightI * k; }   // (the Adventures flicker)
}
// (W3) the break: the chunks burst outward and up with spin, bounce and fade; snow dust billows, ice sparkles fly, light streams in through
// the hole with a short flash, the camera shakes and the moment slows a little, a crunch. A friend in a party breaks it on your phone too
// (when their rider reaches it), without your shake or slow motion.
const IGFX_TEX = {};
// (W3) the Blender lanes' igloo pieces, loaded only for igloo runs; each one that has arrived replaces its code stand-in
const IG_FILES = ['SM_Shard_1', 'SM_Shard_2', 'SM_Shard_3', 'SM_Shard_4', 'SM_LightBurst', 'SM_Igloo_Shell', 'SM_Igloo_ExitPlug', 'SM_Igloo_WallChunks', 'SM_Igloo_Rug_1', 'SM_Igloo_Rug_2', 'SM_Igloo_Rug_3', 'SM_Igloo_SleepFurs', 'SM_Igloo_Table', 'SM_Igloo_Pots', 'SM_Igloo_Shelf', 'SM_Igloo_Lantern'];
let IG_KIT_P = null, IG_KIT = null;
function igKit(E) {
  if (IG_KIT_P) return IG_KIT_P; const { THREE } = E, tl = new THREE.TextureLoader(), tex = (n) => new Promise((res) => tl.load(`models/igloo/${n}.png?v=1`, (t) => { t.colorSpace = THREE.SRGBColorSpace; res(t); }, undefined, () => res(null)));
  return (IG_KIT_P = Promise.all([...IG_FILES.map((n) => E.loadGLB(`models/igloo/${n}.glb?v=2`).then((gl) => [n, gl.scene]).catch(() => [n, null])), tex('T_SnowPuff').then((t) => ['puff', t]), tex('T_Sparkle').then((t) => ['spark', t]), fetch('models/igloo/igloo_props_layout.json?v=1').then((r) => r.json()).then((j) => ['layout', j]).catch(() => ['layout', null])]).then((L) => (IG_KIT = Object.fromEntries(L.filter(([, o]) => o)))));
}
function igSprite(THREE, kind) {
  if (IG_KIT && IG_KIT[kind]) return IG_KIT[kind]; if (IGFX_TEX[kind]) return IGFX_TEX[kind]; const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d');
  if (kind === 'puff') { for (let i = 0; i < 7; i++) { const px = 40 + Math.random() * 48, py = 40 + Math.random() * 48, r = 26 + Math.random() * 30, g = x.createRadialGradient(px, py, 0, px, py, r); g.addColorStop(0, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); } }
  else if (kind === 'spark') { const g = x.createRadialGradient(64, 64, 0, 64, 64, 22); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(180,225,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); x.strokeStyle = 'rgba(230,246,255,.95)'; x.lineCap = 'round'; for (const [w, l] of [[3, 60], [2, 38]]) { x.lineWidth = w; for (let k = 0; k < 4; k++) { const a = k * Math.PI / 2 + (l < 50 ? Math.PI / 4 : 0); x.beginPath(); x.moveTo(64 - Math.cos(a) * l, 64 - Math.sin(a) * l); x.lineTo(64 + Math.cos(a) * l, 64 + Math.sin(a) * l); x.stroke(); } } }
  else { const g = x.createLinearGradient(0, 0, 0, 128); g.addColorStop(0, 'rgba(255,255,255,.9)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return (IGFX_TEX[kind] = t);
}
// (2026-12-01, Michal: "Make the igloo part not through the wall but there will be hole in exact shape as your body and there will be small jump
// in the igloo when you guess wrong the screen will go black and quickly you will spawn from 0 speed after the jump") THE IGLOO JUMP: a small snow
// kicker in the middle of the igloo with one of the run's questions. A right word = he flies off it and straight through the far wall, which is
// left with a hole in the exact shape of his body (his silhouette at that moment, seen along his flight, cut out of the wall's snow by its shader,
// with a shaded rim for the wall's thickness); the camera stays inside a moment looking at the hole, then cuts to him outside. A wrong word (or
// the clock) = he flies into the wall: BONK, the screen goes black, and he is back on the slope just past the landing, standing (speed 0).
const HOLE = { rt: null, cam: null, white: null, u: null };
function holeU(E) {
  if (HOLE.u) return HOLE.u; const { THREE } = E; HOLE.rt = new THREE.WebGLRenderTarget(512, 512);
  HOLE.cam = new THREE.OrthographicCamera(-1.7, 1.7, 1.7, -1.7, 2.6, 8.6); HOLE.cam.layers.set(7);   // (3.4 m square round him; the cut only reaches 2.4 m either side of him along his flight: just the wall he goes through)
  HOLE.white = new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, fog: false, toneMapped: false });
  return (HOLE.u = { uHoleT: { value: HOLE.rt.texture }, uHoleM: { value: new THREE.Matrix4() }, uHoleOn: { value: 0 } });
}
// a wall material that can have the hole: anything inside the silhouette (a hair wider) is not drawn; a band round it is shaded (the cut snow)
function holeMat(E, m) {
  if (!m || !m.isMeshStandardMaterial || m.userData.igHole) return; m.userData.igHole = true; const U = holeU(E);
  m.onBeforeCompile = (sh) => { Object.assign(sh.uniforms, U);
    sh.vertexShader = 'varying vec3 vHoleW;\n' + sh.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n  vHoleW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    sh.fragmentShader = 'uniform sampler2D uHoleT; uniform mat4 uHoleM; uniform float uHoleOn; varying vec3 vHoleW;\n'
      + 'float igHole(float r) { vec4 c = uHoleM * vec4(vHoleW, 1.0); if (abs(c.x) > 0.99 || abs(c.y) > 0.99 || abs(c.z) > 1.0) return 0.0; vec2 uv = c.xy * 0.5 + 0.5; float m = texture2D(uHoleT, uv).r, d = r * 0.7071;\n'
      + '  m = max(m, max(max(texture2D(uHoleT, uv + vec2(r, 0.0)).r, texture2D(uHoleT, uv - vec2(r, 0.0)).r), max(texture2D(uHoleT, uv + vec2(0.0, r)).r, texture2D(uHoleT, uv - vec2(0.0, r)).r)));\n'
      + '  return max(m, max(max(texture2D(uHoleT, uv + vec2(d, d)).r, texture2D(uHoleT, uv - vec2(d, d)).r), max(texture2D(uHoleT, uv + vec2(d, -d)).r, texture2D(uHoleT, uv - vec2(-d, d)).r))); }\n'
      + sh.fragmentShader.replace('#include <clipping_planes_fragment>', '#include <clipping_planes_fragment>\n  float igR = 0.0; if (uHoleOn > 0.5) { if (igHole(0.005) > 0.5) discard; igR = smoothstep(0.3, 0.7, igHole(0.017)); }')
        .replace('#include <color_fragment>', '#include <color_fragment>\n  diffuseColor.rgb *= mix(vec3(1.0), vec3(0.62, 0.7, 0.88), igR); totalEmissiveRadiance *= 1.0 - 0.6 * igR;'); };
  m.customProgramCacheKey = () => 'ighole1'; m.needsUpdate = true;
}
const igFxMat = (THREE, k) => k === 'puff' ? new THREE.SpriteMaterial({ map: igSprite(THREE, 'puff'), transparent: true, depthWrite: false, opacity: 0, color: 0xeef5ff }) : new THREE.SpriteMaterial({ map: igSprite(THREE, 'spark'), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: 0, toneMapped: false });
// (2026-12-01) his silhouette seen along his flight, drawn white into the hole's picture; warm = once early in the run, the same drawing with no
// hole made, so its shaders are ready (built on the frame of the burst, they froze it)
function holeShot(E, warm) {
  const { THREE } = E, a = S.a, grp = IG.grp, U = holeU(E), R = E.renderer, cam = HOLE.cam, sc = E.scene;
  const q = grp.getWorldQuaternion(new THREE.Quaternion()), dir = new THREE.Vector3(0, 0, 1).applyQuaternion(q), up = new THREE.Vector3(0, 1, 0).applyQuaternion(q);
  a.g.updateMatrixWorld(true); const c = a.g.localToWorld(new THREE.Vector3(0, 0.75, 0));
  cam.position.copy(c).addScaledVector(dir, -5); cam.up.copy(up); cam.lookAt(c); cam.updateMatrixWorld(true); cam.updateProjectionMatrix();
  a.g.traverse((o) => o.layers.enable(7));
  const keep = { ov: sc.overrideMaterial, bg: sc.background, fog: sc.fog, rt: R.getRenderTarget(), cc: R.getClearColor(new THREE.Color()), ca: R.getClearAlpha(), sm: R.shadowMap.autoUpdate };
  try { sc.overrideMaterial = HOLE.white; sc.background = null; sc.fog = null; R.shadowMap.autoUpdate = false; R.setRenderTarget(HOLE.rt); R.setClearColor(0x000000, 1); R.clear(true, true, false); R.render(sc, cam); }
  finally { R.setRenderTarget(keep.rt); R.setClearColor(keep.cc, keep.ca); R.shadowMap.autoUpdate = keep.sm; sc.overrideMaterial = keep.ov; sc.background = keep.bg; sc.fog = keep.fog; a.g.traverse((o) => o.layers.disable(7)); }
  if (warm) return; U.uHoleM.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); U.uHoleOn.value = 1; return { c, dir };
}
// the right word: his silhouette now, seen along his flight, becomes the hole
function iglooCut(E) {
  const { THREE } = E, a = S.a, grp = IG.grp; if (!a || !grp || IG.cut) return; IG.cut = true; IG.t = 0; const { c, dir } = holeShot(E);
  IG.holeC = c.clone().addScaledVector(dir, 1.1); IG.cine = { t: 0 };
  // a little snow round the hole (puffs blown outward, sparkles), no flying wall
  const hole = grp.worldToLocal(IG.holeC.clone()), fx = IG.fx = { puffs: [], sparks: [], shards: [], beam: null, t: 0 };
  for (let i = 0; i < 6; i++) { const sp = new THREE.Sprite(igFxMat(THREE, 'puff')); const sd = i % 2 ? 1 : -1; sp.position.copy(hole).add(new THREE.Vector3(sd * (0.3 + Math.random() * 0.6), (Math.random() - 0.5) * 1.4, 0.4 + Math.random() * 0.6)); sp.userData = { v: new THREE.Vector3(sd * (0.6 + Math.random() * 1.2), 0.3 + Math.random() * 0.8, 3 + Math.random() * 3), d: Math.random() * 0.1, s0: 0.6 + Math.random() * 0.5 }; grp.add(sp); fx.puffs.push(sp); }
  for (let i = 0; i < 22; i++) { const sp = new THREE.Sprite(igFxMat(THREE, 'spark')); sp.position.copy(hole).add(new THREE.Vector3((Math.random() - 0.5) * 1.6, (Math.random() - 0.5) * 1.8, 0.1)); sp.userData = { v: new THREE.Vector3((Math.random() - 0.5) * 4, 0.6 + Math.random() * 3, 1 + Math.random() * 5), d: Math.random() * 0.2, s0: 0.2 + Math.random() * 0.25 }; grp.add(sp); fx.sparks.push(sp); }
  E.spray.emit(IG.holeC, 40, 0, 2, 5, 1.8, 0.18); E.shake(0.45); try { E.sfx.thud && E.sfx.thud(); E.sfx.pop && E.sfx.pop(true); } catch (e) {}
  if (!S.asking) { E.slow = 0.5; setTimeout(() => { if (!S.asking && E.slow === 0.5) E.slow = 1; }, 700); }   // (a short slow-motion moment as he bursts out)
}
// the wrong word: into the wall, BONK, black
function iglooBonk(E) {
  if (IG.bonk) return; IG.bonk = { t: 0, moved: false, out: false }; S.v *= 0.15; E.shake(0.7); try { E.sfx.thud && E.sfx.thud(); } catch (e) {}
  let d = IG.black; if (!d) { d = IG.black = document.createElement('div'); d.style.cssText = 'position:fixed;inset:0;pointer-events:none;background:#000;opacity:0'; const cv = E.renderer.domElement; cv.parentNode.insertBefore(d, cv.nextSibling); }
  d.style.transition = 'opacity .1s ease-in'; d.style.opacity = '1';
}
// while it's black: back on the slope just past the jump's landing, standing still; then the screen comes back (real time, not slowed)
function bonkTick(E, rdt) {
  const B = IG.bonk; if (!B) return; B.t += rdt;
  if (!B.moved && B.t >= 0.16) { B.moved = true; Object.assign(S, { s: S.gap.exit + 6, v: 0, phase: 'line', d: 0, air: 0, airTr: [], bOops: false, pend: null, spin: 0, flip: 0, cork: 0, tc: null, trick: null, fall: 0, fr: 0, wob: 0, landT: 0, landClk: 0, dPrev: null, head: 0, pitch: 0, igMiss: false }); E.combo = 0; E.snapCam(); }
  if (B.moved && !B.out && B.t >= 0.42) { B.out = true; IG.black.style.transition = 'opacity .35s ease-out'; IG.black.style.opacity = '0'; }
}
function iglooTick(E, dt) {
  if (IG.t < 0 || !IG.chunks) return; IG.t += dt; S.igT = IG.t;
  for (const c of IG.chunks) { if (!c.v || !c.o.parent) continue; const o = c.o; c.v.y -= 9.8 * dt; o.position.addScaledVector(c.v, dt);
    if (o.position.y < 0.25) { o.position.y = 0.25; c.v.y = Math.abs(c.v.y) * 0.32; c.v.x *= 0.72; c.v.z *= 0.72; c.w.multiplyScalar(0.7); }   // (a bounce on the snow)
    o.rotation.x += c.w.x * dt; o.rotation.y += c.w.y * dt; o.rotation.z += c.w.z * dt;
    const k = Math.max(0, 1 - Math.max(0, IG.t - 2.3) / 0.9); o.scale.setScalar(k); if (k <= 0) o.parent.remove(o); }
  const F = IG.fx; if (F) { F.t += dt; const t = F.t;
    for (const sp of F.puffs) { const u = sp.userData, a = Math.max(0, t - u.d); sp.position.addScaledVector(u.v, dt); u.v.multiplyScalar(Math.pow(0.55, dt)); sp.scale.setScalar(u.s0 * (1 + a * 2.0)); sp.material.opacity = a <= 0 ? 0 : Math.min(0.5, a * 5) * Math.max(0, 1 - a / 1.1); }   // (blown outward ahead of him, never a white-out round the camera)
    for (const sp of F.sparks) { const u = sp.userData, a = Math.max(0, t - u.d); sp.position.addScaledVector(u.v, dt); u.v.y -= 6 * dt; sp.scale.setScalar(u.s0 * (0.8 + 0.4 * Math.sin(t * 30 + u.s0 * 50))); sp.material.opacity = a <= 0 ? 0 : Math.min(1, a * 10) * Math.max(0, 1 - a / 0.9); }
    if (F.beamM) for (const m of F.beamM) m.opacity = 0.75 * Math.min(1, t * 8) * Math.max(0, 1 - t / 0.9);
    for (const o of F.shards || []) { const u = o.userData; u.v.y -= 9.8 * dt; o.position.addScaledVector(u.v, dt); if (o.position.y < 0.2) { o.position.y = 0.2; u.v.y = Math.abs(u.v.y) * 0.3; u.v.x *= 0.7; u.v.z *= 0.7; } o.rotation.x += u.w.x * dt; o.rotation.y += u.w.y * dt; o.rotation.z += u.w.z * dt; if (t > 1.6) o.scale.multiplyScalar(Math.pow(0.02, dt)); }
    if (t > 2.4) { for (const o of [...F.puffs, ...F.sparks, ...(F.shards || []), F.beam]) { if (o && o.parent) o.parent.remove(o); } IG.fx = null; } }
  if (IG.t > 3.4) IG.t = 99;
}
// (W2 2026-11-27) THE ICE CAVE under the Austria slope: a rock cave mostly coated in glowing ice. Smooth (no low poly): a rounded arch on the
// lanes' shared profile (16 m wide, 6.2 m high, its walls bulging a little), a rock-and-ice texture that glows where the ice is, an icy floor, the
// snow cap over it (the slope's surface), a rock face with an icicle fringe at both mouths, frozen pillars and crystals along the walls, icicles on
// the ceiling (never below 4.3 m over the ride line), a thin ice bridge across the roof, warm lanterns and cool glows. The models from the Blender
// lanes replace these pieces as they arrive (CAVE_KIT).
const CAVE_PROF = [[8, 0], [7.95, 0.8], [7.75, 1.7], [7.35, 2.6], [6.75, 3.45], [5.95, 4.25], [4.95, 4.95], [3.75, 5.55], [2.45, 5.95], [1.2, 6.15], [0, 6.2]];
// (W2 rev) the natural shape: the lanes' even ring is bent in WORLD space (so the joins stay seamless): wider and narrower, the roof higher and
// lower, each wall bulging on its own, a wide chamber round the ice lip; nothing changes within 3 m of the mouths (their rock faces fit the ring)
const caveT = (z) => { const C = S.cave; return C ? ss5((z - (C.m1 + 3)) / 8) * ss5((C.m2 - 3.3 - z) / 8) : 0; };
const caveCh = (z) => { const C = S.cave; return C && C.zc != null ? Math.exp(-Math.pow((z - C.zc) / 11, 2)) : 0; };
const caveW = (z) => 1 + caveT(z) * (0.3 * caveCh(z) + 0.09 * Math.sin(z * 0.23) + 0.06 * Math.sin(z * 0.61 + 1.3));
const caveH = (z) => Math.max(0.9, 1 + caveT(z) * (0.2 * caveCh(z) + 0.08 * Math.sin(z * 0.19 + 2) + 0.05 * Math.sin(z * 0.47)));
function caveWarp(lx, ly, z) {   // a point of the ring (lx across from the ride line, ly up from the floor) to the cave's own shape
  const t = caveT(z); if (!t) return [lx, ly]; const sd = Math.sign(lx) || 1, up = Math.max(0, Math.min(1, ly / 6.2)), bulge = t * 0.5 * Math.sin(z * 0.29 + sd * 1.7) * Math.sin(Math.PI * Math.min(1, up * 1.3));
  return [lx * caveW(z) + sd * bulge, ly * caveH(z) * (1 + t * 0.07 * Math.sin(lx * 0.8 + z * 0.33))]; }
const caveRing = () => { const R = [[8.2, -0.7], ...CAVE_PROF]; return [...R, ...R.slice(0, -1).reverse().map(([x, y]) => [-x, y])]; };   // (+x floor edge over the top to the −x floor edge)
let CAVE_TEX = null, FLOOR_TEX = null;
function floorTex(THREE) {   // (W2 rev) frozen cave ground: dark blue-grey ice over grey-brown rock, frost and scratches; tiles every 4 m
  if (FLOOR_TEX) return FLOOR_TEX; const cv = document.createElement('canvas'); cv.width = cv.height = 512; const x = cv.getContext('2d'); let sd = 3; const rn = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  x.fillStyle = '#3c4f66'; x.fillRect(0, 0, 512, 512);
  const blob = (col, n, r0, r1) => { for (let i = 0; i < n; i++) { const cx = rn() * 512, cy = rn() * 512, r = r0 + rn() * (r1 - r0); for (const [ox, oy] of [[0, 0], [512, 0], [-512, 0], [0, 512], [0, -512]]) { x.fillStyle = col(); x.beginPath(); x.ellipse(cx + ox, cy + oy, r, r * (0.5 + rn() * 0.5), rn() * 3, 0, 7); x.fill(); } } };
  for (let i = 0; i < 22; i++) { const cx = rn() * 512, cy = rn() * 512, r = 14 + rn() * 34, n = 7 + (rn() * 5 | 0), pts = []; for (let k = 0; k < n; k++) { const a = k / n * 6.283, rr = r * (0.55 + rn() * 0.6); pts.push([Math.cos(a) * rr, Math.sin(a) * rr * 0.7]); }
    for (const [ox, oy] of [[0, 0], [512, 0], [-512, 0], [0, 512], [0, -512]]) { x.fillStyle = `rgba(${86 + rn() * 16},${78 + rn() * 12},${70 + rn() * 10},.55)`; x.beginPath(); pts.forEach(([px, py], k) => (k ? x.lineTo : x.moveTo).call(x, cx + ox + px, cy + oy + py)); x.closePath(); x.fill(); } }   // (rock showing through: irregular patches)
  { const g = x.createLinearGradient(0, 0, 512, 512); g.addColorStop(0, 'rgba(110,160,200,.12)'); g.addColorStop(0.5, 'rgba(70,110,150,.04)'); g.addColorStop(1, 'rgba(110,160,200,.12)'); x.fillStyle = g; x.fillRect(0, 0, 512, 512); }   // (a faint sheen of clear ice)
  x.strokeStyle = 'rgba(225,240,255,.28)'; for (let i = 0; i < 70; i++) { const px = rn() * 512, py = rn() * 512, a = rn() * 6.3, l = 10 + rn() * 50; x.lineWidth = 0.6 + rn() * 1.4; x.beginPath(); x.moveTo(px, py); x.lineTo(px + Math.cos(a) * l, py + Math.sin(a) * l); x.stroke(); }   // (frost and scratches)
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return (FLOOR_TEX = t);
}
function caveTex(THREE) {
  if (CAVE_TEX) return CAVE_TEX; const cv = document.createElement('canvas'); cv.width = cv.height = 512; const x = cv.getContext('2d'); let sd = 7; const rn = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  x.fillStyle = '#4a4540'; x.fillRect(0, 0, 512, 512);   // (W2 rev: grey-brown rock first)
  for (let i = 0; i < 90; i++) { const cx = rn() * 512, cy = rn() * 512, r = 10 + rn() * 40; x.fillStyle = `rgba(${78 + rn() * 34},${70 + rn() * 26},${64 + rn() * 22},.55)`; x.beginPath(); x.ellipse(cx, cy, r, r * (0.5 + rn() * 0.6), rn() * 3, 0, 7); x.fill(); }   // (the rock: blue-grey blotches)
  const ice = (cx, cy, rw, rh, a) => { for (const [ox, oy] of [[0, 0], [512, 0], [-512, 0], [0, 512], [0, -512]]) { const g = x.createRadialGradient(cx + ox, cy + oy, 0, cx + ox, cy + oy, Math.max(rw, rh)); g.addColorStop(0, `rgba(196,240,255,${a})`); g.addColorStop(0.55, `rgba(120,206,250,${a * 0.9})`); g.addColorStop(1, 'rgba(90,170,240,0)'); x.fillStyle = g; x.beginPath(); x.ellipse(cx + ox, cy + oy, rw, rh, 0, 0, 7); x.fill(); } };
  for (let i = 0; i < 34; i++) ice(rn() * 512, rn() * 512, 30 + rn() * 70, 40 + rn() * 90, 0.45 + rn() * 0.35);   // (ice sheets and flows over the rock, about two thirds)   // (mostly covered in ice)
  x.globalCompositeOperation = 'lighter'; x.strokeStyle = 'rgba(220,248,255,.16)'; x.lineCap = 'round';
  for (let i = 0; i < 26; i++) { const px = rn() * 512, py = rn() * 512, l = 20 + rn() * 50; x.lineWidth = 3 + rn() * 6; x.beginPath(); x.moveTo(px, py); x.bezierCurveTo(px + (rn() - 0.5) * 20, py + l * 0.3, px + (rn() - 0.5) * 20, py + l * 0.7, px + (rn() - 0.5) * 10, py + l); x.stroke(); }   // (frozen drips and pale streaks)
  x.globalCompositeOperation = 'source-over';
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return (CAVE_TEX = t);
}
// (N1, night 27→28 Nov, Michal: "make the cave entrence and exit normaly visible because right now its just a hollow ground") a rocky outcrop round
// each mouth, rising well above the slope so it reads as a cave in a rocky hillside from the approach: two tall snow-capped rock shoulders, a snowy
// rock overhang across the top of the opening with icicles off its front (all above 4.4 m over the ride line), boulders spilling down the banks.
// Smooth rocks (a noisy sphere), grey-brown, each with a soft snow cap.
let CF_GEO = null;
function caveFrame(E, g, m, dir) {
  const { THREE } = E, cx = X(m), fl = gY(cx, m), sf = (x, z) => gYU(x, z), M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), V3 = new THREE.Vector3(), E3 = new THREE.Euler();
  if (!CF_GEO) { const mk = (d) => { const geo = new THREE.IcosahedronGeometry(1, d), p = geo.attributes.position, v = new THREE.Vector3(), col = []; for (let i = 0; i < p.count; i++) { v.fromBufferAttribute(p, i).normalize(); const st = Math.floor(v.y * 3.2 + 3.2), ledge = (v.y * 3.2 + 3.2) - st, w = 1 + 0.14 * Math.sin(v.x * 2.3 + v.z * 1.7) + 0.08 * Math.sin(v.z * 5.1 + v.y) - 0.07 * (ledge < 0.25 ? 1 - ledge / 0.25 : 0) + 0.04 * Math.sin(st * 2.7 + v.x * 3); p.setXYZ(i, v.x * w, v.y * w * 0.96, v.z * w); }   /* (N13: strata ledges stepping round the rock, faceted faces) */
    const ng = geo.index ? geo.toNonIndexed() : geo, P2 = ng.attributes.position; for (let t = 0; t < P2.count; t += 3) { const yy = (P2.getY(t) + P2.getY(t + 1) + P2.getY(t + 2)) / 3, crack = Math.abs(Math.sin(yy * 10.1)) < 0.18, sh = (crack ? 0.62 : 0.88) + 0.14 * Math.abs(Math.sin(t * 12.9898)); for (let k = 0; k < 3; k++) col.push(sh, sh * 0.97, sh * 0.93); } ng.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); ng.computeVertexNormals(); return ng; };   /* (faces a little different in shade, darker crack bands) */ CF_GEO = { big: mk(2), small: mk(1) }; }
  const rocks = [], caps = [], tips = [], out = -dir;   // (out: towards the approach side)
  const add = (x, y, z, sx, sy, sz, ry, big, cap = true) => { rocks.push([x, y, z, sx, sy, sz, ry, big]); if (cap) caps.push([x, y + sy * 0.62, z, sx * 0.92, sy * 0.36, sz * 0.92, ry, false]); };
  for (const sd of [-1, 1]) {   // the shoulders: a tall rock mass each side of the opening, stepping down outward
    const x1 = cx + sd * 11.2, z1 = m - out * 1.5; add(x1, sf(x1, z1) + 1.2, z1, 3.4, 5.2, 3.6, sd * 0.4, true);
    const x2 = cx + sd * 14.6, z2 = m - out * 0.2; add(x2, sf(x2, z2) + 0.2, z2, 3.0, 3.6, 3.2, sd * 1.3, true);
    const x3 = cx + sd * 17.6, z3 = m + out * 1.2; add(x3, sf(x3, z3) - 0.4, z3, 2.4, 2.4, 2.6, sd * 2.1, false);
    for (let i = 0; i < 4; i++) { const z = m + out * (2.5 + i * 2.6 + hsh(i, sd + m) * 1.5), x = cx + sd * (9.4 + i * 0.9 + hsh(sd, i) * 1.8), s = 1.8 - i * 0.28 + hsh(i, m) * 0.5; add(x, gY(x, z) + s * 0.15, z, s * 1.2, s, s * 1.1, i * 1.7 + sd, false, i < 2); } }   // (boulders spilling down the gully's banks)
  { const yo = fl + 8.9, zo = m + out * 1.6; for (const [x, sx, sy] of [[-6.4, 3.8, 2.0], [-2.2, 3.6, 2.3], [2.2, 3.7, 2.2], [6.4, 3.8, 1.9]]) add(cx + x, yo + (hsh(x, m) - 0.5) * 0.5, zo, sx, sy, 3.2, x * 0.2, true);   // the overhang across the top of the opening
    for (let x = -7.5; x <= 7.5; x += 0.55 + hsh(x, m) * 0.5) { const l = 0.6 + hsh(m, x) * 1.9, top = yo - 1.6; if (top - l < fl + 4.6) continue; tips.push([cx + x, top, zo + out * (1.4 + hsh(x, 3) * 0.6), l]); } }   // (icicles off its front edge, never below 4.6 m)
  const rockM = new THREE.MeshStandardMaterial({ color: 0x77706a, roughness: 0.82, vertexColors: true }), capM = new THREE.MeshStandardMaterial({ color: 0xf2f6ff, roughness: 0.85 }), iceM = new THREE.MeshStandardMaterial({ color: 0xcfeeff, roughness: 0.12, metalness: 0.05, emissive: 0x2a6fc0, emissiveIntensity: 0.4 });
  const inst = (list, geoK, mat) => { for (const big of [true, false]) { const L = list.filter((r) => r[7] === big); if (!L.length) continue; const im = new THREE.InstancedMesh(CF_GEO[big ? 'big' : 'small'], mat, L.length);
    L.forEach(([x, y, z, sx, sy, sz, ry], i) => im.setMatrixAt(i, M4.compose(V3.set(x, y, z), Q.setFromEuler(E3.set(0, ry, 0)), new THREE.Vector3(sx, sy, sz)))); im.castShadow = false; im.receiveShadow = true; im.userData.noCast = true; g.add(im); (S.caveFr || (S.caveFr = [])).push([im, m, dir]); } };
  inst(rocks, 0, rockM); inst(caps, 0, capM);
  if (tips.length) { const ig = new THREE.ConeGeometry(0.13, 1, 8, 1); ig.rotateX(Math.PI); ig.translate(0, -0.5, 0); const im = new THREE.InstancedMesh(ig, iceM, tips.length); tips.forEach(([x, y, z, l], i) => im.setMatrixAt(i, M4.compose(V3.set(x, y, z), Q.identity(), new THREE.Vector3(1 + l * 0.2, l, 1 + l * 0.2)))); im.userData.noCast = true; g.add(im); S.caveFr.push([im, m, dir]); }
}
// (N1 fix) every new material gets its shader built at once, in the background (KHR_parallel_shader_compile where the phone has it), the hidden
// pieces too, so nothing stalls the ride when the cave or the igloo first comes into view (it froze the test for ~12 s before)
// (2026-12-01, Michal: "at the igloo ... it lags") built for the post pass's target (the scene is drawn into it, not the screen: other shaders
// before, so everything compiled again the first time it showed: the igloo, its fire, the wall burst), lights never unhidden (that changes every
// shader), and the textures sent to the GPU now, not on the frame they first show (the igloo family's and props' froze the entry)
const UPLOADED = new WeakSet();
function precompile(E, root) {
  const R = E.renderer; if (!R || !root) return; const hid = []; root.traverse((o) => { if (!o.visible && !o.isLight) { hid.push(o); o.visible = true; } });
  const prevRT = R.getRenderTarget(), rt = E.POSTFX && E.POSTFX.target ? E.POSTFX.target() : prevRT;
  try { R.setRenderTarget(rt); R.compileAsync ? R.compileAsync(E.scene, E.camera).catch(() => {}) : R.compile(E.scene, E.camera); } catch (e) {} finally { R.setRenderTarget(prevRT); }
  for (const o of hid) o.visible = false;
  root.traverse((o) => { if (!o.material) return; for (const m of [].concat(o.material)) for (const k in m) { const t = m[k]; if (t && t.isTexture && !t.isRenderTargetTexture && t.image && !UPLOADED.has(t)) { UPLOADED.add(t); try { R.initTexture(t); } catch (e) {} } } });
}
// (N10–N12, night 27→28 Nov) the Blender lanes' smooth course models (MODEL-RULES, snowy Christmas): kickers whose riding surfaces sit exactly on the
// game's profile, rails and boxes on their slide lines, the slim U-ramp in 10 m sections, the arches, boards, a start hut, flags and fences. Each one
// replaces its code-built stand-in once loaded (built level: tilted to the slope and stretched by 1/cos, so heights and lengths stay the physics' own).
const NK_FILES = { kickers: ['SM_Kicker', 'SM_TableTop', 'SM_GapJump', 'SM_StepUp', 'SM_BigAir'], rails: ['SM_Rail_Cane', 'SM_Box', 'SM_Rail_Rainbow', 'SM_FunBox'], upipe: ['SM_UPipe_Section', 'SM_UPipe_Light'], trees: ['SM_Tree_Tall', 'SM_Tree_Full', 'SM_Tree_Young'], furniture: ['SM_Arch_Start', 'SM_Arch_Finish', 'SM_Board', 'SM_Fence', 'SM_FlagPole', 'SM_StartHut'] };
let NK_P = null;
function nightKit(E) { return NK_P || (NK_P = Promise.all(Object.entries(NK_FILES).flatMap(([d, L]) => L.map((n) => E.loadGLB(`models/night/${d}/${n}.glb?v=1`).then((gl) => [n, gl.scene]).catch(() => [n, null])))).then((L) => Object.fromEntries(L.filter(([, o]) => o))).then(thinKit)); }
// (2026-12-04, Prompt Queue: "bring Snowboard under 100k triangles on phones without making it look worse") the course kit's pieces were exported
// with far more triangles than their flat faces need: the fence 850, a sponsor board 662, the Big Air 3,760. meshoptimizer's simplifier takes out the
// triangles that change the shape by less than half a percent of the piece's size (borders and texture seams locked, the kept corners keep their own
// UVs and normals): fence 452, board 368, Big Air 752, a kicker ~280, a U-pipe section 138. Once per kit, before any copy is placed; the trees keep
// their own two levels. If the simplifier cannot load, the pieces stay as they are.
async function thinKit(kit, skip = /^SM_Tree/) {
  try { const { MeshoptSimplifier: SIMP } = await import('/adventures/lib/meshopt_simplifier.module.js'); await SIMP.ready; const seen = new Set();
    for (const [name, root] of Object.entries(kit)) { if (!root || skip.test(name)) continue; root.traverse((o) => { const g = o.isMesh && !o.isSkinnedMesh && o.geometry; if (!g || !g.index || seen.has(g) || g.index.count < 240 || g.morphAttributes.position) return; seen.add(g);
      const pos = g.attributes.position; let P = pos.array; if (pos.isInterleavedBufferAttribute || !(P instanceof Float32Array) || pos.normalized) { P = new Float32Array(pos.count * 3); for (let i = 0; i < pos.count; i++) { P[i * 3] = pos.getX(i); P[i * 3 + 1] = pos.getY(i); P[i * 3 + 2] = pos.getZ(i); } }
      const [ni] = SIMP.simplify(new Uint32Array(g.index.array), P, 3, Math.floor(g.index.count * 0.2 / 3) * 3, 0.005, ['LockBorder']); if (ni.length >= 3 && ni.length < g.index.count * 0.9) { g.setIndex(Array.from(ni)); g.userData.thin = true; } }); }
  } catch (e) { console.warn('thinKit', e); }
  return kit;
}
function signTex(tex) { const t = tex.clone(); t.flipY = false; t.needsUpdate = true; return t; }   // (glTF UVs: the SignFace wants flipY = false)
// (N9) lane D's trees (Tall 9 m, Full 6 m, Young 2.5 m; each LOD0 ~890 tris and LOD1 ~120): instanced per 24 m cell, the detailed LOD0 with
// shadows only in the cells near the camera, the cheap tier-cone LOD1 out to the draw distance (treeLod picks every frame)
const TREE_T = ['SM_Tree_Tall', 'SM_Tree_Full', 'SM_Tree_Young'];
// (2026-12-01, Michal sent ChatGPT's "upgraded look" picture of the big air and its list: aurora sky, layered mountains, snow-covered pines,
// warm floodlights, a frosted HUD ... "use tripo ai for a lot of things") THE TRIPO DRESSING of the Snowboard course: the floodlight towers
// swapped for the Tripo tower (its lamp panel glowing warm), short runs of the snowflake sponsor fence along both edges with cheering kids
// behind them and snowy rocks at the ends, big snowy pines beside the fences, and a ring of big purple-blue snowy peaks far away (models/tripo)
const TRIPO_SB = ['sb-floodlight', 'sb-pine-a', 'sb-fence', 'sb-kid-red', 'sb-kid-blue', 'sb-kid-yellow', 'sb-rock'];
function tripoHalfpipe(E, g, lights) {
  S.tripoTrees = false; tripoReset(); if (S.wild) return;
  tripoLoad(E, TRIPO_SB).then((T) => { if (S.cg !== g) return; const { THREE } = E, tilt = Math.atan(S.SL), H = (a, b) => hsh(a, b);
    if (T['sb-floodlight'] && lights.length) { lampGlow(T['sb-floodlight'].mat); const F = new THREE.Group();
      tripoField(E, T['sb-floodlight'], lights.map(([, x, y, z]) => [x, y - 0.1, z, x < X(z) ? Math.PI / 2 : -Math.PI / 2, 9.5]), { parent: F, cell: 40, ahead: 80, back: 10 });   /* (only the towers within ~120 m ahead are drawn) */
      if (S.lightField && S.lightField.parent) S.lightField.parent.remove(S.lightField); S.lightField = F; g.add(F); }
    const free = (z) => z > 14 && z < STOP_Z - 6 && !inGap(z) && !(z > PIPE_A - 8 && z < PIPE_B + 8) && !(S.forest && z > S.forest.zA - 8 && z < S.forest.zB + 6) && !inRiver(z, 4);
    const fence = [], rocks = [], pines = [[], []], kids = [[], [], []];
    for (let z0 = 21; z0 < STOP_Z; z0 += 26) { if (!free(z0 - 6) || !free(z0 + 6)) continue;
      for (const sd of [-1, 1]) { const face = sd < 0 ? Math.PI / 2 : -Math.PI / 2;
        for (const dz of [-1.65, 1.65]) { const z = z0 + dz, x = X(z) + sd * 10.4 * pk(z); fence.push([x, gY(x, z) - 0.06, z, face, 3.3, tilt]); }
        { const z = z0 - 4, x = X(z) + sd * 10.6 * pk(z); rocks.push([x, gY(x, z) - 0.25, z, H(z, sd) * 6.3, 0.9 + H(sd, z) * 0.5]); }
        for (const [k, dz] of (sd < 0 ? [[0, -1.2], [1, 1.6]] : [[0, 0.4]])) { const z = z0 + dz, x = X(z) + sd * (11.7 * pk(z) + H(z, k) * 0.5), t = Math.floor(H(z0, sd + k * 3) * 3) % 3; kids[t].push([x, gY(x, z) - 0.05, z, face - sd * 0.45, 1.2 + H(k, z) * 0.15]); }
        { const k = (z0 / 26 | 0) % 2, z = z0 + (k ? 4.4 : -4.4), x = X(z) + sd * (14 * pk(z) + H(z, sd) * 1.5); pines[k].push([x, gY(x, z) - 0.2, z, H(x, z) * 6.3, 7 + H(z, k) * 2.5]); } } }   // (per side: 2 fence panels, a rock, 1–2 kids, one big pine)
    tripoField(E, T['sb-fence'], fence, { parent: g, by: 'x', cell: 26, ahead: 45 }); tripoField(E, T['sb-rock'], rocks, { parent: g, cell: 26, ahead: 45 });
    kids.forEach((L, i) => tripoField(E, T[['sb-kid-red', 'sb-kid-blue', 'sb-kid-yellow'][i]], L, { parent: g, cell: 26, ahead: 42 }));
    const bigPines = [...pines[0], ...pines[1]];   // (the big pines by the fences: in the side forest's trees below)
    // (Michal: "make all the trees the same") every tree on the course is the Tripo pine. (Michal, later the same day: "make it look 3D, not this
    // paper style ... behind it like wallpaper 2D ... deeper and deeper with fog ... make the trees next to the slope the best quality you can")
    // the rows next to the slope (out to 47 m from the line): the nearest ones in view are the model, the rest the pine's lit picture turned to
    // the camera (tripodress.js lodTrees); behind them the forest wallpaper (forestWall) instead of the crossed-quad deep forest
    const P = T['sb-pine-a']; if (P) { freeBakes(); const IMP = pineImpostor(E, P); S.tripoTrees = true; for (const o of [S.treeField, S.firField, S.forestGrp]) if (o && o.parent) o.parent.remove(o);
      if (S.trees) { for (const C of S.trees) for (const o of [C.g0, C.g1]) if (o.parent) o.parent.remove(o); S.trees = null; }
      const lat = (x, z) => Math.abs(x - X(z)), near = (S.treeItems || []).map(([, x, y, z, r, sc]) => [x, y - 0.1, z, r, 7.5 * sc]);
      for (const [x, y, z, s, r] of S.forestItems || []) { const l = lat(x, z); if (l < 47) near.push([x, y - 0.05, z, r, 6.4 * s]); }
      const wide = innerWidth > innerHeight;
      lodTrees(E, P, IMP, [...near, ...bigPines], { parent: g, n3d: +(new URLSearchParams(location.search).get('n3') || (wide ? 9 : 14)) });
      S.wall = forestWall(E, P, { X, gY, z0: -90, z1: COURSE_END + 130, parent: g, seed: (S.runN || 0) * 3 }); }
    if (S.mount && S.loc && S.loc.id === 'austria') S.mount.visible = false;   // (Michal: "remove the mountains keep the mountains on the image background": the sky picture has them)
  }).catch((e) => console.warn('tripo dressing', e));
}
function buildTrees(E, g, kit) {
  if (S.tripoTrees) return false;   // (2026-12-01: the Tripo pine is every tree now)
  const { THREE } = E, items = S.treeItems || []; if (!items.length || !TREE_T.every((k) => kit[k])) return false;
  const protos = TREE_T.map((k) => { const P = { lod0: [], lod1: [] }; kit[k].updateMatrixWorld(true); kit[k].traverse((m) => { if (!m.isMesh) return; let l1 = false; for (let q = m; q; q = q.parent) if (/_LOD1$/i.test(q.name || '')) l1 = true; (l1 ? P.lod1 : P.lod0).push(m); }); return P; });
  const cells = new Map(), CS = 24; for (const it of items) { const key = `${Math.floor(it[1] / CS)},${Math.floor(it[3] / CS)}`; if (!cells.has(key)) cells.set(key, []); cells.get(key).push(it); }
  const m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), p = new THREE.Vector3(), sc = new THREE.Vector3(); S.trees = [];
  for (const [, L] of cells) { const g0 = new THREE.Group(), g1 = new THREE.Group(), c = new THREE.Vector3(); for (const it of L) c.add(p.set(it[1], it[2], it[3])); c.divideScalar(L.length); let r = 0; for (const it of L) r = Math.max(r, Math.hypot(it[1] - c.x, it[3] - c.z));
    for (let t = 0; t < 3; t++) { const T = L.filter((it) => it[0] === t); if (!T.length) continue;
      for (const [lv, grp] of [['lod0', g0], ['lod1', g1]]) for (const part of protos[t][lv]) { const im = new THREE.InstancedMesh(part.geometry, part.material, T.length);
        T.forEach((it, i) => { q.setFromAxisAngle(Y, it[4]); im.setMatrixAt(i, m4.compose(p.set(it[1], it[2], it[3]), q, sc.setScalar(it[5])).multiply(part.matrixWorld)); });
        im.instanceMatrix.needsUpdate = true; im.computeBoundingSphere(); im.castShadow = lv === 'lod0'; im.userData.noCast = lv !== 'lod0'; im.receiveShadow = true; grp.add(im); } }
    g0.visible = g1.visible = false; g.add(g0, g1); S.trees.push({ c, r, g0, g1 }); }
  for (const o of [S.treeField, S.firField]) if (o && o.parent) o.parent.remove(o); return true;
}
function lightClear(E) {   // (D4: a floodlight tower standing between the lens and Foxino is hidden, so no pole ever cuts across him)
  const F = S.lightField; if (!F || !S.a) return; const THREE = E.THREE, c = E.camera.position, r = S.a.g.position, M = S._lm || (S._lm = new THREE.Matrix4()), Z = S._lz || (S._lz = new THREE.Matrix4().makeScale(0, 0, 0)), p = S._lp || (S._lp = new THREE.Vector3());
  const dx = r.x - c.x, dz = r.z - c.z, L2 = dx * dx + dz * dz; if (L2 < 1) return;
  for (const im of F.children) { if (!im.isInstancedMesh) continue; if (!im.userData.m0) { im.userData.m0 = []; for (let i = 0; i < im.count; i++) { const m = new THREE.Matrix4(); im.getMatrixAt(i, m); im.userData.m0.push(m); } im.userData.hid = [] }
    let ch = false; for (let i = 0; i < im.count; i++) { p.setFromMatrixPosition(im.userData.m0[i]); const t = ((p.x - c.x) * dx + (p.z - c.z) * dz) / L2, ex = c.x + dx * t - p.x, ez = c.z + dz * t - p.z, block = t > 0.05 && t < 1.02 && ex * ex + ez * ez < 1.2;
      if (block !== !!im.userData.hid[i]) { im.userData.hid[i] = block; im.setMatrixAt(i, block ? Z : im.userData.m0[i]); ch = true; } } if (ch) im.instanceMatrix.needsUpdate = true; }
}
// (2026-12-04, Prompt Queue: "Snowboard draws about 200k triangles a frame on phones; the limit is 100k") everything that is switched on and off by
// its distance from the camera, in one place, and now run on the start screen and during the drop-in too: there the update returned early, so
// all 93 groups of Tripo scenery along the whole course (236k triangles) were drawn until the ride began
function viewLod(E) {
  // the triangle guard (as in Mountain Bike): a frame near the limit pulls the Tripo scenery's switch-on distance in (down to 55 %), a light one
  // lets it out again slowly; the usual frame never touches it
  S.lodK = S.lodK ?? 1; if (E.tris > 93000) S.lodK = Math.max(0.55, S.lodK - 0.06); else if (E.tris < 82000 && S.lodK < 1) S.lodK = Math.min(1, S.lodK + 0.004); tripoLodK(S.lodK * (E.Q ? E.Q.dist : 1));
  if (S.cave && S.caveFr) { const cz = E.camera.position.z; for (const [o, mz, dr] of S.caveFr) o.visible = dr < 0 ? mz - cz > -8 && mz - cz < 75 : mz - cz > -6 && mz - cz < 12; }   // (N1: each mouth's outcrop only near it)
  if (S.cave && S.caveIn) { const cz = E.camera.position.z; for (const [o, z, big] of S.caveIn) o.visible = z - cz > (big ? -14 : -10) && z - cz < (big ? 46 : 32); }   // (W2: the cave's small pieces only within ~40 m ahead: from outside the mouth nothing deep inside can be seen)
  treeLod(E); lightClear(E); tripoTick(E);
}
function treeLod(E) { if (!S.trees) return; const cp = E.camera.position, dd = E.drawDist; for (const C of S.trees) { const d = Math.hypot(C.c.x - cp.x, C.c.z - cp.z) - C.r; C.g0.visible = d < 6; C.g1.visible = d >= 6 && d < dd; } }
// (N17/N18, Michal: "redesign the signs ... like GTA does it: a real company, just change the name ... snowy Christmas style") the 8 parody brand
// billboards (made with ChatGPT; made-up names, our own logos, kid-safe), lit like backlit boards at night; the old drawn sponsor shows until a picture loads
const BRANDS = ['redfox', 'foxface', 'burrow', 'oakleaf', 'gofox', 'snowcoa', 'mittendo', 'polarpanda'], BRAND_T = {};
function brandMat(THREE, i, fallback) {
  const n = BRANDS[((i % BRANDS.length) + BRANDS.length) % BRANDS.length], m = new THREE.MeshStandardMaterial({ map: signTex(fallback), roughness: 0.6, emissive: 0xffffff, emissiveIntensity: 0.45, emissiveMap: null });
  const use = (t) => { m.map = t; m.emissiveMap = t; m.needsUpdate = true; };
  if (BRAND_T[n] && BRAND_T[n].image) use(BRAND_T[n]); else { const t = BRAND_T[n] || (BRAND_T[n] = new THREE.TextureLoader().load(`models/night/brands/${n}.jpg?v=1`, () => { for (const f of t.users || []) f(t); t.users = null; })); t.flipY = false; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; if (t.users === null && t.image) use(t); else (t.users || (t.users = [])).push(use); }
  return m;
}
function nightKitDress(E, g, kit) {
  buildTrees(E, g, kit);
  const { THREE } = E, tilt = Math.atan(S.SL), cs = Math.cos(tilt), drop = (o) => { if (o && o.parent) o.parent.remove(o); };
  const put = (name, x, y, z, ry = 0, sc = [1, 1, 1], tilted = false) => { const src = kit[name]; if (!src) return null; const o = src.clone(true), cast = /^SM_(Kicker|BigKicker|Rail|FunBox)/.test(name); o.traverse((m) => { if (m.isMesh) { m.castShadow = cast; m.userData.noCast = !cast; m.receiveShadow = true;   /* (N13: only the features you ride cast shadows; signs, arches, flags and fences don't, to keep the frame under 100k) */ if (/glow/i.test(m.name) || /glow/i.test((m.material && m.material.name) || '')) { m.material = new THREE.MeshBasicMaterial({ color: 0xffd08a, toneMapped: false }); m.castShadow = false; } } });
    o.position.set(x, y, z); o.rotation.set(0, ry, 0, 'YXZ'); o.scale.set(...sc);
    // (2026-12-07, the class board's 20-rider check) tilted: the slope's shear (each metre down the hill, SL lower), the 1/cos stretches undone: heights
    // above the slope stay the model's own, the same as the run's shapes (pipeY, kickH); a tilt made them 1/cos² too tall and moved the tops down the hill
    if (tilted) { o.scale.set(sc[0], sc[1] * cs, sc[2] * cs); o.position.set(0, 0, 0); o.updateMatrix(); const M = new THREE.Matrix4().makeTranslation(x, y, z).multiply(new THREE.Matrix4().set(1, 0, 0, 0, 0, 1, -S.SL, 0, 0, 0, 1, 0, 0, 0, 0, 1)).multiply(o.matrix);
      o.position.set(x, y, z); o.matrixAutoUpdate = false; o.matrix.copy(M); o.matrixWorldNeedsUpdate = true; }
    g.add(o); E.far(o); return o; };
  const lipM = (c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.45, emissive: new THREE.Color(c).multiplyScalar(0.25) });
  const KM = { k1: 'SM_Kicker', k2: 'SM_TableTop', k3: 'SM_GapJump', k4: 'SM_StepUp' };
  for (const K of [...KICKS, BIG]) { const name = K === BIG ? 'SM_BigAir' : KM[K.id]; if (K.look || !K.mesh || !kit[name]) continue; drop(K.mesh);
    const o = put(name, K.x || X(K.s), -K.s * S.SL + CV(K.s), K.s, 0, [1, 1 / cs, 1 / cs], true); if (o) { o.traverse((m) => { if (m.isMesh && /lip/i.test(m.name)) m.material = lipM(K === BIG ? 0xff4d8d : K.lipC || 0x36b5e0); }); K.mesh = o; } }
  const RM = (R) => (R.look === 'cane' ? 'SM_Rail_Cane' : R.look === 'rainbow' ? 'SM_Rail_Rainbow' : R.id === 'r4' ? 'SM_FunBox' : R.look === 'box' ? 'SM_Box' : null);
  for (const R of RAILS) { const name = RM(R); if (!name || !R.mesh || !kit[name]) continue; drop(R.mesh); const L = R.b - R.a; R.mesh = put(name, R.x || X(R.a), -R.a * S.SL + CV(R.a), R.a, 0, [1, 1 / cs, L / cs / (name === 'SM_Rail_Rainbow' ? 14 : name === 'SM_FunBox' ? 12 : 13)], true); if (name === 'SM_FunBox') R.fun = true; }
  if (S.pipeMesh && kit.SM_UPipe_Section && PIPE_A < 1e8) { drop(S.pipeMesh); const n = Math.max(1, Math.round((PIPE_B - PIPE_A) / cs / 10)), L = (PIPE_B - PIPE_A) / n, px = S.pipeX || 0;
    const aniso = E.renderer && E.renderer.capabilities ? E.renderer.capabilities.getMaxAnisotropy() : 8; kit.SM_UPipe_Section.traverse((m) => { if (!m.isMesh) return; const mt = m.material; for (const k of ['map', 'normalMap', 'roughnessMap']) if (mt[k]) { mt[k].anisotropy = aniso; mt[k].needsUpdate = true; } if (mt.normalScale) mt.normalScale.set(0.35, 0.35); });   // (N13: no moiré from the grooming lines)
    for (let i = 0; i < n; i++) { const z = PIPE_A + i * L; put('SM_UPipe_Section', px, -z * S.SL, z, 0, [1, 1 / cs, L / cs / 10], true); }
    g.add(pipeCaps(THREE, S.wallM));   // (snow end walls either side; the channel itself stays open at both ends)
    if (kit.SM_UPipe_Light) for (let z = PIPE_A + 6; z < PIPE_B - 4; z += 12.5) for (const sd of [-1, 1]) put('SM_UPipe_Light', px + sd * (W() + DECK - 0.5), -z * S.SL + S.R + S.WALLV, z, sd > 0 ? Math.PI : 0); }
  for (const a of S.arches || []) { const A = a.userData.arch, fin = /FINISH/.test(A.text), name = fin ? 'SM_Arch_Finish' : 'SM_Arch_Start'; if (!kit[name]) continue; const o = put(name, X(A.z), -A.z * S.SL + V(A.z), A.z, 0, [A.hw / (fin ? 12 : 10), 1, 1]); if (!o) continue;
    o.traverse((m) => { if (!m.isMesh || !/signface/i.test(m.name)) return; const bm = A.b.material; m.material = new THREE.MeshBasicMaterial({ map: signTex(bm.map), transparent: true, toneMapped: false }); m.userData.h = 2.2; S.banners = (S.banners || []).filter((b) => b !== A.b).concat(m); }); drop(a); }
  for (const b of S.boards || []) { const B = b.userData.board; if (!kit.SM_Board) break; const o = put('SM_Board', B.x, B.y0 - 0.05, B.z, B.ry - Math.PI); if (!o) continue; const bi = S.boards.indexOf(b); o.traverse((m) => { if (m.isMesh && /signface/i.test(m.name)) m.material = brandMat(THREE, bi, sponsorTex(THREE, B.kind)); }); drop(b); }
  { const z = -5, x = X(z) + 9.5; if (kit.SM_StartHut) put('SM_StartHut', x, gY(x, z) - 0.05, z, -Math.PI / 2 - 0.2);   // the start: a little hut and the team flags
    if (kit.SM_FlagPole) [0xff5fa2, 0x36b5e0, 0xffc23a, 0x2fbf6a].forEach((c, i) => { const zz = 2 + i * 5, xx = X(zz) + (i % 2 ? 1 : -1) * 13.5, o = put('SM_FlagPole', xx, gY(xx, zz) - 0.1, zz, i % 2 ? Math.PI : 0); if (o) o.traverse((m) => { if (m.isMesh && /flagcloth/i.test(m.name)) m.material = new THREE.MeshStandardMaterial({ color: c, roughness: 0.8, side: THREE.DoubleSide }); }); });
    if (kit.SM_Fence) for (let zz = STOP_Z - 20; zz < STOP_Z + 14; zz += 4) for (const sd of [-1, 1]) { const xx = X(zz) + sd * 15; put('SM_Fence', xx, gY(xx, zz) - 0.05, zz, Math.PI / 2); } }   // (fences either side of the finish)
}
function pipeCaps(THREE, mat) {   // (N12/N13) the ends of the U-ramp's banks: (N13) no upright end wall any more but a snow ramp sloping from the bank's top edge down to the
  // ground (uphill at the drop-in, downhill at the exit), like a real superpipe's ends; built in the lanes' sections' own frame (tilted to the slope), so it meets them exactly
  const prof = []; for (let i = 0; i <= 24; i++) { const x = S.FLAT + S.R * i / 24; prof.push([x, pipeY(x)]); } const top = S.R + S.WALLV; prof.push([W(), top]); prof.push([W() + DECK, top]);
  const K = 1.45, zr = (h) => K * h + 0.6 * Math.max(0, h - 0.2), mk = (dir) => { const pos = [], idx = [];   // (shared vertices, so the ramp shades smoothly, no bands)
    for (const sd of [1, -1]) { const o = pos.length / 3, n = prof.length; for (const [x, h] of prof) pos.push(sd * x, h, 0); for (const [x, h] of prof) pos.push(sd * x, 0, dir * zr(h));
      const flip = (sd > 0) === (dir < 0); for (let i = 0; i < n - 1; i++) { const A = o + i, B = o + i + 1, C = o + n + i + 1, D = o + n + i; if (flip) idx.push(A, B, C, A, C, D); else idx.push(A, C, B, A, D, C); }
      const q = pos.length / 3, xo = sd * (W() + DECK); pos.push(xo, top, 0, xo, 0, 0, xo, 0, dir * zr(top)); if (flip) idx.push(q, q + 2, q + 1); else idx.push(q, q + 1, q + 2); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals(); return geo; };
  const grp = new THREE.Group(), tilt = Math.atan(S.SL), cs = Math.cos(tilt), sm = new THREE.MeshStandardMaterial({ color: 0xe8eefc, roughness: 0.85, side: THREE.DoubleSide });
  for (const [z, dir] of [[PIPE_A, -1], [PIPE_B, 1]]) { const m = new THREE.Mesh(mk(dir), sm); m.position.set(S.pipeX || 0, -z * S.SL, z);   // (2026-12-07: sheared to the slope, not tilted: a tilt put the ramp's top h·SL down the hill)
    m.matrixAutoUpdate = false; m.matrix.makeTranslation(S.pipeX || 0, -z * S.SL, z).multiply(new THREE.Matrix4().set(1, 0, 0, 0, 0, 1, -S.SL, 0, 0, 0, 1, 0, 0, 0, 0, 1)); m.matrixWorldNeedsUpdate = true; m.receiveShadow = false; m.userData.noCast = true; grp.add(m); }
  return grp;
}
let CAVE_FLOOR = null;
function caveFloorMat(THREE) {   // (W2 rev) lane D's frozen cave floor (base colour, normal, roughness; one repeat = 4 m); the code texture until they have loaded
  if (CAVE_FLOOR) return CAVE_FLOOR; const m = CAVE_FLOOR = new THREE.MeshStandardMaterial({ map: floorTex(THREE), vertexColors: true, transparent: true, roughness: 0.32, metalness: 0.04, emissive: 0x0d2340, emissiveIntensity: 0.3 }), tl = new THREE.TextureLoader();
  const ld = (n, f) => tl.load(`models/icecave/T_CaveFloor_${n}.jpg?v=1`, (t) => { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; f(t); m.needsUpdate = true; }, undefined, () => {});
  ld('BaseColor', (t) => { t.colorSpace = THREE.SRGBColorSpace; m.map = t; m.color.setScalar(1.25); }); ld('Normal', (t) => { m.normalMap = t; }); ld('Roughness', (t) => { m.roughnessMap = t; m.roughness = 1; });
  return m;
}
function makeIceCave(E, g, Z) {
  S.caveCode = {}; const { THREE } = E, C = S.cave, m1 = C.m1, m2 = C.m2, ring = caveRing(), K = ring.length, M4 = new THREE.Matrix4(), Q = new THREE.Quaternion(), V3 = new THREE.Vector3(), One = new THREE.Vector3(1, 1, 1);
  const fy = (z) => gY(X(z), z), up = (x, z) => gYU(x, z), tex = caveTex(THREE);
  const add = (m, far = true) => { m.userData.noCast = true; m.castShadow = false; m.receiveShadow = true; g.add(m); if (far) E.far(m); return m; };
  const iceWall = new THREE.MeshStandardMaterial({ map: tex, emissiveMap: tex, emissive: 0x3f86e0, emissiveIntensity: 0.26, roughness: 0.35, metalness: 0.05, side: THREE.DoubleSide });
  // the shell: rows down the cave, each the ring, its walls bulging smoothly in and out (none at the mouths, so the rock faces fit)
  const pos = [], uv = [], idx = [], rows = []; for (let z = m1 + 0.3; z < m2 - 0.3 + 1e-6; z += 1.25) rows.push(Math.min(z, m2 - 0.3));
  rows.forEach((z, r) => { const cx = X(z), b = fy(z), tap = Math.min(1, (z - m1) / 2.5, (m2 - z) / 2.5); let acc = 0;
    ring.forEach(([px, py], k) => { const top = Math.max(0, py) / 6.2, d = tap <= 0 ? 0 : tap * (0.22 * Math.sin(z * 0.9 + k * 1.7) + 0.16 * Math.sin(z * 0.37 - k * 0.8) + 0.1 * Math.sin(z * 1.9 + k * 2.9)) * (0.35 + 0.65 * Math.sin(Math.PI * Math.min(1, top + 0.1))), nl = Math.hypot(px / 8, py / 6.2) || 1;
      const [wx, wy] = caveWarp(px + d * (px / 8) / nl, py + d * (py / 6.2) / nl, z); pos.push(cx + wx, b + wy, z); if (k) acc += Math.hypot(px - ring[k - 1][0], py - ring[k - 1][1]); uv.push(acc / 6.7, (z - m1) / 6.7); }); });
  for (let r = 0; r < rows.length - 1; r++) for (let k = 0; k < K - 1; k++) { const a = r * K + k, b2 = a + 1, c = a + K, d = c + 1; idx.push(a, b2, c, b2, d, c); }
  { const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals(); S.caveCode.shell = add(new THREE.Mesh(geo, iceWall)); }
  // the floor (icy snow) and the snow cap over the cave (the slope's own surface)
  const grid = (xs, zs, f, mat, wf = () => 1, col = null, al = null) => { const P = [], I = [], Cs = []; for (const z of zs) for (const x of xs) { const wx = X(z) + x * wf(z); P.push(wx, f(wx, z), z); if (col) { const c = col(x, z); Cs.push(c, c, c * 1.04); if (al) Cs.push(al(x, z)); } } for (let j = 0; j < zs.length - 1; j++) for (let i = 0; i < xs.length - 1; i++) { const a = j * xs.length + i, b2 = a + 1, c = a + xs.length, d = c + 1; I.push(a, c, b2, b2, c, d); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); if (col) geo.setAttribute('color', new THREE.Float32BufferAttribute(Cs, al ? 4 : 3));
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(zs.flatMap((z) => xs.map((x) => [x * wf(z) / 4, z / 4])).flat(), 2)); geo.setIndex(I); geo.computeVertexNormals(); return add(new THREE.Mesh(geo, mat)); };
  const zsC = []; for (let z = m1; z < m2; z += 2.5) zsC.push(z); zsC.push(m2);
  grid([-14, -11.3, -8.6, -4.3, 0, 4.3, 8.6, 11.3, 14], zsC, (x, z) => up(x, z) + 0.02, S.snowM);   // (the snow over the cave: the slope's own surface)
  { const zf = [m1 - 4.5, m1 - 3, m1 - 1.5, ...zsC, m2 + 1.5, m2 + 3, m2 + 4.5], fade = (x, z) => Math.min(1, ss5((z - (m1 - 4.5)) / 4), ss5((m2 + 4.5 - z) / 4));   // (W2 rev: past each mouth the frozen floor fades into the snow in ~4 m)
    S.caveCode.floor = grid([-8.4, -6.6, -4.6, -2.6, -1.2, 0, 1.2, 2.6, 4.6, 6.6, 8.4], zf, (x, z) => gY(x, z) + 0.03, caveFloorMat(THREE), caveW, (x) => Math.abs(x) < 2.7 ? 1 : 0.62, fade); }   // (frozen ground, rock showing; the ride line a little lighter)
  // the two rock faces with the opening (the arch, no bulges) and the flanks down into the trench; a snow cornice along each top
  const rockM = new THREE.MeshStandardMaterial({ map: floorTex(THREE), color: 0x8a7f76, roughness: 0.85, metalness: 0, side: THREE.DoubleSide });   // (W2 rev: the rock faces' sides: dark grey-brown rock, behind the lanes' cliff)
  const snowLip = new THREE.MeshStandardMaterial({ color: 0xf1f6ff, roughness: 0.85 }), iceM = new THREE.MeshStandardMaterial({ color: 0xc8eeff, roughness: 0.12, metalness: 0.08, emissive: 0x2a6fc0, emissiveIntensity: 0.55 });
  const tips = [], crys = [], drops = [], lamps = [], glows = [];
  S.caveCode.mouth = []; for (const [mm, dir] of [[m1, -1], [m2, 1]]) { const m = mm - dir * 1.4, cx = X(m), b = fy(m), P = [], I = [], vs = [];   // (the rock face 0.6 m into the hill: the cap's snow overhangs it)
    const arch = ring.slice(1, -1).map(([px, py]) => [px, b + py]);   // (+8 … −8 over the top)
    const cols = [...[14, 12.5, 11, 9.6].map((x) => [x, gY(cx + x, m)]), ...arch, ...[9.6, 11, 12.5, 14].map((x) => [-x, gY(cx - x, m)])];
    cols.forEach(([x, y]) => { const side = Math.abs(x) > 9, zb = side ? mm - dir * 0.4 : m, zt = side ? mm - dir * 3.6 : m, yb = side ? gY(X(zb) + x, zb) : y; vs.push([X(zb) + x, yb - 0.3, zb], [X(zt) + x, up(X(zt) + x, zt) + 0.05, zt]); });   // (W2 rev: the sides lean back into the hill: a snowy slope above the lanes' cliff shoulders)
    vs.forEach((v) => P.push(...v)); for (let i = 0; i < cols.length - 1; i++) { const a = i * 2; I.push(a, a + 2, a + 1, a + 1, a + 2, a + 3); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.setIndex(I);
    geo.setAttribute('uv', new THREE.Float32BufferAttribute(cols.flatMap(([x, y]) => [x / 6.7, (y - b) / 6.7, x / 6.7, (up(cx + x, m) - b) / 6.7]), 2)); geo.computeVertexNormals(); add(new THREE.Mesh(geo, S.snowM || rockM));
    const lip = new THREE.CatmullRomCurve3([-9.5, -6, -3, 0, 3, 6, 9.5].map((x, i, A) => new THREE.Vector3(cx + x, up(cx + x, m) - (i === 0 || i === A.length - 1 ? 0.5 : 0.05), m + dir * 0.35)));
    { const lg = new THREE.TubeGeometry(lip, 30, 0.6, 10, false); lg.scale(1, 0.7, 1); S.caveCode.mouth.push(add(new THREE.Mesh(lg, snowLip))); }   // (a soft snow overhang just over the opening, sinking into the snow at its ends)
    for (let x = -5.6; x <= 5.61; x += 0.7) { const ay = CAVE_PROF.reduce((y, [px, py], i) => { const q = CAVE_PROF[i + 1]; return q && Math.abs(x) <= px && Math.abs(x) >= q[0] ? py + (q[1] - py) * (px - Math.abs(x)) / (px - q[0]) : y; }, 6.2), room = ay - 4.3;
      if (room > 0.2) tips.push([cx + x + (hsh(m, x) - 0.5) * 0.2, b + ay + 0.05, m + dir * 0.1, Math.min(room, 0.5 + hsh(x, m) * 1.4)]); }   // (the icicle fringe on the lip: never below 4.3 m)
  }
  // inside: icicles on the ceiling, frozen pillars and crystals at the walls, warm lanterns, cool glows, a thin ice bridge
  for (let z = m1 + 1.5; z < m2 - 1; z += 1.25) { const cx = X(z), b = fy(z);
    for (let k = 6; k < K - 6; k++) { const [px, py] = ring[k]; if (py < 4.6 || hsh(z, k) < 0.72) continue; const [wx, wy] = caveWarp(px * 0.97, py - 0.1, z); if (wy < 4.7) continue; tips.push([cx + wx, b + wy, z, Math.min(wy - 4.3, 0.35 + hsh(k, z) * 1.1)]); }
    for (const sd of [-1, 1]) if (hsh(z, sd + 9) > 0.6) crys.push([cx + sd * (7.2 + hsh(z, sd) * 0.5) * caveW(z), b, z, 0.5 + hsh(sd, z) * 0.9, hsh(z, 3) * 6.3]); }
  const pillars = []; for (let z = m1 + 7, i = 0; z < m2 - 5; z += 13, i++) pillars.push([X(z) + (i % 2 ? 1 : -1) * 7.25 * caveW(z), fy(z), z]);
  for (let z = m1 + 9, i = 0; z < m2 - 2; z += 11, i++) { const sd = i % 2 ? 1 : -1; lamps.push([X(z) + sd * 7.0 * caveW(z), fy(z) + 2.4, z]); }   // (none in the first metres: the way in is darker)
  for (let z = m1 + 10; z < m2 - 1; z += 9) for (const sd of [-1, 1]) if (hsh(z, sd) > 0.35) glows.push([X(z) + sd * 6.6 * caveW(z), fy(z) + 1.1, z]);
  const icG = new THREE.ConeGeometry(0.11, 1, 8, 1); icG.rotateX(Math.PI); icG.translate(0, -0.5, 0);   // (base at the top, tip down)
  const icm = new THREE.InstancedMesh(icG, iceM, tips.length); S.caveCode.icm = icm; tips.forEach(([x, y, z, l], i) => icm.setMatrixAt(i, M4.compose(V3.set(x, y, z), Q.identity(), new THREE.Vector3(1 + l * 0.25, l, 1 + l * 0.25)))); add(icm);
  const crG = new THREE.OctahedronGeometry(0.5, 1); crG.scale(0.55, 1.6, 0.55); crG.translate(0, 0.55, 0); const crm = new THREE.InstancedMesh(crG, iceM, crys.length); S.caveCode.crm = crm;
  crys.forEach(([x, y, z, s2, r], i) => crm.setMatrixAt(i, M4.compose(V3.set(x, y - 0.1, z), Q.setFromAxisAngle(new THREE.Vector3(Math.cos(r), 0.35, Math.sin(r)).normalize(), 0.35), new THREE.Vector3(s2, s2, s2)))); add(crm);
  const piG = new THREE.CylinderGeometry(0.42, 0.62, 1, 16, 6), pp = piG.attributes.position; for (let i = 0; i < pp.count; i++) { const yy = pp.getY(i), a = Math.atan2(pp.getZ(i), pp.getX(i)), w = 1 + 0.12 * Math.sin(yy * 9 + a * 3) + 0.18 * Math.max(0, -yy) ; pp.setX(i, pp.getX(i) * w); pp.setZ(i, pp.getZ(i) * w); } piG.translate(0, 0.5, 0); piG.computeVertexNormals();
  const pim = new THREE.InstancedMesh(piG, iceM, Math.max(1, pillars.length)); pillars.forEach(([x, y, z], i) => pim.setMatrixAt(i, M4.compose(V3.set(x, y - 0.2, z), Q.identity(), new THREE.Vector3(1, 3.35, 1)))); pim.count = pillars.length; add(pim); S.caveCode.pim = pim;
  if (m2 - m1 > 26) { let z = m1 + (m2 - m1) * 0.72; if (caveCh(z) > 0.3) z = m1 + (m2 - m1) * 0.28; S.caveCode.bridgeZ = z; const cx = X(z), b = fy(z), br = new THREE.CatmullRomCurve3([[-4.9, 5.0], [-2.5, 5.05], [0, 4.85], [2.5, 5.05], [4.9, 5.0]].map(([x, y]) => { const [wx, wy] = caveWarp(x, y, z); return new THREE.Vector3(cx + wx, b + wy, z); }));
    S.caveCode.bridge = add(new THREE.Mesh(new THREE.TubeGeometry(br, 36, 0.32, 10, false), iceM)); }   // (the ice bridge: high over the ride line)
  { const rg = new THREE.IcosahedronGeometry(1, 1), rp = rg.attributes.position, V0 = new THREE.Vector3(); for (let i = 0; i < rp.count; i++) { V0.fromBufferAttribute(rp, i); const w = 1 + 0.18 * Math.sin(V0.x * 3.1 + V0.z * 2.3) + 0.12 * Math.sin(V0.y * 4.7); rp.setXYZ(i, V0.x * w, V0.y * w * 0.62, V0.z * w); } rg.computeVertexNormals();
    const rocks = []; for (let z = m1 + 1.5; z < m2 - 1; z += 2.3) for (const sd of [-1, 1]) if (hsh(z, sd + 21) > 0.3) rocks.push([X(z) + sd * (8 * caveW(z) - 0.55 - hsh(z, sd) * 0.5), fy(z) - 0.1, z, 0.45 + hsh(sd, z + 1) * 0.6, hsh(z, 5) * 6.3]);
    const rkM = new THREE.MeshStandardMaterial({ color: 0x5a524c, roughness: 0.78, metalness: 0 }), rkI = new THREE.InstancedMesh(rg, rkM, rocks.length);
    rocks.forEach(([x, y, z, s2, r], i) => rkI.setMatrixAt(i, M4.compose(V3.set(x, y, z), Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), r), new THREE.Vector3(s2 * 1.3, s2, s2)))); S.caveCode.rocks = add(rkI); }   // (grey-brown rubble along the wall base)
  { const bk = []; for (const [za, zb] of [[m1 - 26, m1 - 6], [m2 + 6, m2 + 26]]) for (let z0 = za, i = 0; z0 < zb; z0 += 1.4 + hsh(z0, 77) * 2.6, i++) for (const sd of [-1, 1]) { const z = z0 + (hsh(z0, sd + 5) - 0.5) * 1.6; if (hsh(z, sd + 31) < 0.5) continue; const ax = CHW + 0.4 + Math.pow(hsh(z, sd + 32), 0.7) * 3.6, x = X(z) + sd * ax;   /* (N1: scattered, never in rows) */ { const s3 = 0.55 + hsh(sd, z + 3) * 0.75; bk.push([x, gY(x, z) - s3 * 0.45, z, s3, hsh(z, 7) * 6.3]); } }
    const bg2 = new THREE.IcosahedronGeometry(1, 1), bp = bg2.attributes.position, W0 = new THREE.Vector3(); for (let i = 0; i < bp.count; i++) { W0.fromBufferAttribute(bp, i); const w = 1 + 0.2 * Math.sin(W0.x * 2.7 + W0.z * 1.9) + 0.12 * Math.sin(W0.y * 5.1); bp.setXYZ(i, W0.x * w * 1.15, W0.y * w * 0.9, W0.z * w); } bg2.computeVertexNormals();
    const bkI = new THREE.InstancedMesh(bg2, new THREE.MeshStandardMaterial({ color: 0x5f5852, roughness: 0.85 }), bk.length);
    bk.forEach(([x, y, z, s2, r], i) => bkI.setMatrixAt(i, M4.compose(V3.set(x, y, z), Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), r), new THREE.Vector3(s2, s2, s2)))); bkI.receiveShadow = true; bkI.castShadow = false; g.add(bkI); E.far(bkI); }   // (W2 rev: rock showing low on the gully's banks)
  S.caveFr = []; caveFrame(E, g, m1, -1); caveFrame(E, g, m2, 1);
  const lm = new THREE.InstancedMesh(new THREE.SphereGeometry(0.16, 12, 8), new THREE.MeshBasicMaterial({ color: 0xffc070, toneMapped: false }), Math.max(1, lamps.length)); lamps.forEach(([x, y, z], i) => lm.setMatrixAt(i, M4.makeTranslation(x, y, z))); lm.count = lamps.length; add(lm); S.caveCode.lm = lm;
  const spr = (col, a) => { const c = document.createElement('canvas'); c.width = c.height = 64; const x2 = c.getContext('2d'), gr = x2.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, `rgba(${col},${a})`); gr.addColorStop(1, `rgba(${col},0)`); x2.fillStyle = gr; x2.fillRect(0, 0, 64, 64); return new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(c), blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, toneMapped: false, fog: false }); };
  const warm = spr('255,184,96', 0.85), cool = spr('110,200,255', 0.45);
  for (const [x, y, z] of lamps) { const sp = new THREE.Sprite(warm); sp.position.set(x, y, z); sp.scale.setScalar(2.4); sp.userData.noCast = true; g.add(sp); }
  for (const [x, y, z] of glows) { const sp = new THREE.Sprite(cool); sp.position.set(x, y, z); sp.scale.set(5, 3.2, 1); sp.userData.noCast = true; g.add(sp); }
  S.caveTris = idx.length / 3 + tips.length * 16 + crys.length * 64 + pillars.length * 192;
  precompile(E, g); const tok = S.cave; caveKit(E).then((kit) => { if (S.cave === tok && kit) { caveKitDress(E, g, kit, { tips, crys, pillars, lamps }); precompile(E, g); } }).catch((e) => console.warn('cave kit', e));   // (the lanes' models, when they have loaded)
}
// (W2) the Blender lanes' smooth models for the cave (MODEL-RULES: smooth, PBR, Unity-ready), loaded only when a run takes the cave; each one that
// has arrived replaces its code-built stand-in (missing ones keep the stand-in)
const CAVE_FILES = ['SM_Icicle_Cluster_1', 'SM_Icicle_Cluster_2', 'SM_Ice_Pillar_1', 'SM_Ice_Pillar_2', 'SM_Ice_Crystal_1', 'SM_Ice_Crystal_2', 'SM_Rock_Ice_1', 'SM_Rock_Ice_2', 'SM_Lantern_Ice_1', 'SM_Lantern_Ice_2', 'SM_IceLedge', 'SM_IceLip_Sides', 'SM_IceBridge', 'SM_IceCave_Entrance', 'SM_IceCave_Exit', 'SM_IceCave_Segment_A', 'SM_IceCave_Segment_B', 'SM_IceCave_Segment_C', 'SM_Rock_Edge_1', 'SM_Rock_Edge_2', 'SM_Rock_Edge_3', 'SM_Boulder_1', 'SM_Boulder_2'];
let CAVE_KIT_P = null;
function caveKit(E) {
  return CAVE_KIT_P || (CAVE_KIT_P = Promise.all(CAVE_FILES.map((n) => E.loadGLB(`models/icecave/${n}.glb?v=5`).then((gl) => [n, gl.scene]).catch(() => [n, null]))).then((L) => Object.fromEntries(L.filter(([, o]) => o))));
}
const fyAt = (z) => gY(X(z), z);
function caveKitDress(E, g, kit, P) {
  const { THREE } = E, C = S.cave, tilt = Math.atan(S.SL), cs = Math.cos(tilt), drop = (o) => { if (o && o.parent) o.parent.remove(o); };
  const prep = (o) => { o.traverse((m) => { if (!m.isMesh) return; m.castShadow = false; m.receiveShadow = true; m.userData.noCast = true; if (/glow/i.test(m.name) || /glow/i.test((m.material && m.material.name) || '')) m.material = new THREE.MeshBasicMaterial({ color: 0xffc070, toneMapped: false }); }); return o; };
  S.caveIn = []; const put = (name, x, y, z, ry = 0, sc = [1, 1, 1], tilted = false) => { const src = kit[name]; if (!src) return null; const o = prep(src.clone(true)); o.position.set(x, y, z); o.rotation.set(tilted ? tilt : 0, ry, 0, 'YXZ'); o.scale.set(...sc); g.add(o);
    if (/Icicle|Crystal|Rock|Pillar|Lantern|Bridge|Boulder/.test(name)) { o.visible = false; S.caveIn.push([o, z]); } else if (!/Segment/.test(name)) E.far(o); return o; };   // (the small pieces inside: drawn only near the camera, see the tick)
  const has = (...n) => n.every((k) => kit[k]);
  const mouths = has('SM_IceCave_Entrance', 'SM_IceCave_Exit'); if (mouths) { for (const o of S.caveCode.mouth) drop(o);
    const segs = has('SM_IceCave_Segment_A', 'SM_IceCave_Segment_B'), sk = segs ? 1 : 1.012;   // (no lanes' shell yet: a hair wider than the code shell, so its inside never fights it)
    put('SM_IceCave_Entrance', X(C.m1), fyAt(C.m1), C.m1, 0, [sk, sk, 1], true); put('SM_IceCave_Exit', X(C.m2 - 3.3), fyAt(C.m2 - 3.3), C.m2 - 3.3, 0, [sk, sk, 1], true);
    if (segs) { drop(S.caveCode.shell); const za = C.m1 + 3, zb = C.m2 - 3.3, n = Math.max(1, Math.round((zb - za) / cs / 10)), L = (zb - za) / n;
      const kinds = ['SM_IceCave_Segment_A', 'SM_IceCave_Segment_B', 'SM_IceCave_Segment_C'].filter((k) => kit[k]);
      for (let i = 0; i < n; i++) { const z = za + i * L, o = put(kinds[Math.floor(hsh(i, C.m1) * kinds.length) % kinds.length], X(z), fyAt(z), z, 0, [1, 1, L / cs / 10], true); if (!o) continue;
        o.traverse((m) => { if (!m.isMesh) return; m.geometry = m.geometry.clone(); const pa = m.geometry.attributes.position, mw = m.matrix.elements;   // (bend the cave: the same world-space warp as everything else)
          for (let v = 0; v < pa.count; v++) { const lx = pa.getX(v), ly = pa.getY(v), lz = pa.getZ(v); if (Math.abs(lx) > 8.6 || ly > 6.6) continue; const [wx, wy] = caveWarp(lx, ly, z + lz * L / 10); pa.setXY(v, wx, wy); }
          pa.needsUpdate = true; m.geometry.computeBoundingSphere(); });
        o.visible = false; S.caveIn.push([o, z + L / 2, 1]); } } }
  if (has('SM_Icicle_Cluster_1', 'SM_Icicle_Cluster_2')) {   // (clusters on the high ceiling; the code icicles stay only on the mouths' lips)
    drop(S.caveCode.icm); const ic = new THREE.InstancedMesh(S.caveCode.icm.geometry, S.caveCode.icm.material, P.tips.length); let n = 0; const M4 = new THREE.Matrix4(), V = new THREE.Vector3(), Q = new THREE.Quaternion();
    P.tips.forEach(([x, y, z, l], i) => { const inside = z > C.m1 + 1 && z < C.m2 - 1; if (!inside) { if (mouths) return; ic.setMatrixAt(n++, M4.compose(V.set(x, y, z), Q.identity(), new THREE.Vector3(1 + l * 0.25, l, 1 + l * 0.25))); return; }
      if (i % 6) return; const big = y - fyAt(z) > 5.75 && i % 2; put(big ? 'SM_Icicle_Cluster_2' : 'SM_Icicle_Cluster_1', x, y + 0.08, z, i * 1.3); });
    ic.count = n; ic.userData.noCast = true; g.add(ic); E.far(ic); }
  if (has('SM_Ice_Crystal_1', 'SM_Ice_Crystal_2')) { drop(S.caveCode.crm); P.crys.forEach(([x, y, z, s2, r], i) => { if (i % 4) return; const k = 0.7 + s2 * 0.5; put(i % 4 ? 'SM_Ice_Crystal_1' : 'SM_Ice_Crystal_2', x, y - 0.05, z, r, [k, k, k]); if (i % 12 === 0 && kit.SM_Rock_Ice_1) put(i % 24 ? 'SM_Rock_Ice_1' : 'SM_Rock_Ice_2', x + Math.sign(x - X(z)) * 0.2, y - 0.15, z + 2.2, r * 2, [0.8, 0.8, 0.8]); }); }
  if (has('SM_Ice_Pillar_1', 'SM_Ice_Pillar_2')) { drop(S.caveCode.pim); P.pillars.forEach(([x, y, z], i) => put(i % 2 ? 'SM_Ice_Pillar_2' : 'SM_Ice_Pillar_1', X(z) + Math.sign(x - X(z)) * 7.4 * caveW(z), y - 0.1, z, i, [0.62, 0.52, 0.62])); }   // (a frozen column from the floor up into the leaning wall)
  if (kit.SM_Lantern_Ice_2) { drop(S.caveCode.lm); P.lamps.forEach(([x, y, z]) => { const sd = Math.sign(x - X(z)) || 1; put('SM_Lantern_Ice_2', X(z) + sd * 7.1 * caveW(z), fyAt(z) - 0.02, z, sd > 0 ? -Math.PI / 2 : Math.PI / 2, [1.3, 1.3, 1.3]); }); }
  if (kit.SM_IceBridge && S.caveCode.bridge) { const z = S.caveCode.bridgeZ; drop(S.caveCode.bridge); put('SM_IceBridge', X(z), fyAt(z), z - 0.75, 0, [caveW(z), caveH(z) * 0.98, 1]); }
  const edges = ['SM_Rock_Edge_1', 'SM_Rock_Edge_2', 'SM_Rock_Edge_3'].filter((k) => kit[k]);
  if (edges.length) { drop(S.caveCode.rocks); for (let z = C.m1 + 2, i = 0; z < C.m2 - 2; z += 3.6, i++) for (const sd of [-1, 1]) { if (hsh(z, sd + 21) < 0.45) continue; const k = 0.8 + hsh(sd, z) * 0.6;
      put(edges[(i + (sd > 0 ? 1 : 0)) % edges.length], X(z) + sd * (8 * caveW(z) - 0.45), fyAt(z) - 0.08, z, sd > 0 ? Math.PI : 0, [k, k, k]); }   /* (turned round for the right wall: its flat back to the rock) */
    const bz = ['SM_Boulder_1', 'SM_Boulder_2'].filter((k) => kit[k]); if (bz.length) for (let z = C.m1 + 6, i = 0; z < C.m2 - 4; z += 17, i++) { const sd = i % 2 ? 1 : -1; put(bz[i % bz.length], X(z) + sd * (8 * caveW(z) - 1.6), fyAt(z) - 0.2, z, hsh(z, 9) * 6.3); } }
  for (const F of S.secs) { if (!S.inZone.includes(F.id)) continue;
    if (F.k === 'rail' && kit.SM_IceLedge) { const o = put('SM_IceLedge', F.x || X(F.a), -F.a * S.SL + CV(F.a) - 0.02, F.a, 0, [1, F.h / 0.5, (F.b - F.a) / cs / 12], true); if (o) drop(F.mesh); }
    if (F.k === 'kick' && kit.SM_IceLip_Sides) put('SM_IceLip_Sides', F.x || X(F.s), -F.s * S.SL + CV(F.s) - 0.05, F.s, 0, [F.w / 4.2, F.lip / 1.3, (F.len + 0.3) / 4 / cs], true); }
}
const ROUTES = [
  { id: 'straight', name: 'STRAIGHT DOWN', ready: true },
  { id: 'rockgap', name: 'THE ROCK GAP', side: -1, n: 2, ready: true, host: (F) => F.k === 'kick' || F.k === 'rail', dress: (E, g, Z) => makeRockGap(E, g, Z) },   // (R4)
  { id: 'tunnel', name: 'THE SNOW TUNNEL', side: 1, n: 2, ready: true, host: (F) => F.k === 'rail', dress: (E, g, Z) => makeTunnel(E, g, Z) },   // (R5: the rails (bars) ride inside)
  { id: 'igloo', name: 'THE IGLOO', side: -1, n: 1, ready: true, host: (F) => F.k === 'kick', dress: (E, g, Z) => makeIgloo(E, g, Z) },   // (R6: the igloo; 2026-12-01: one of the run's jumps becomes the small IGLOO JUMP inside it)
  { id: 'right', name: 'DETOUR RIGHT', side: -1, n: 2, test: true, host: (F) => F.k === 'kick' || F.k === 'rail' },
  { id: 'left', name: 'DETOUR LEFT', side: 1, n: 2, test: true, host: (F) => F.k === 'kick' || F.k === 'rail' },
  { id: 'forest', name: 'THE FOREST PATH', ready: true },
  { id: 'icecave', name: 'THE ICE CAVE', side: 1, n: 2, ready: true, pair: true, host: (F) => F.k === 'kick' || F.k === 'rail', dress: (E, g, Z) => (S.cave ? makeIceCave(E, g, Z) : makeTunnel(E, g, Z, { ice: true })) }];   // (W2 2026-11-27: Austria's ice cave UNDER the ground; S6's glacier version stays for Alaska)   // (S6: Alaska's glacier cave on the left detour)   // (S5: Norway's own: the freeride half down the narrow forest path; laid out in layout())
// (2026-11-27, S4, Michal: "Make 3 different locations for it: Austria (current one), Norway, Alaska ... Before each game, let there be a little
// cutscene of the cart rotating and zooming on that location, the lighting, and you're riding") the LOCATION is picked first (the same seed:
// the same on both phones; never twice in a row once several are ready; ?loc=<id> for tests), then its routes and the order. Austria = the course
// as it was; Norway (S5) and Alaska (S6) get their own terrain, sky, light, scenery, parts and routes: set ready and fill them in.
const LOCS = [
  { id: 'austria', name: 'AUSTRIA', sub: 'The Tyrol Alps · night run', flag: ['#ef3340', '#ffffff', '#ef3340'], ready: true, routes: ['straight', 'rockgap', 'tunnel', 'igloo', 'icecave'] },   // (W2: + the ice cave)
  { id: 'norway', name: 'NORWAY', sub: 'Fjord forest · the frozen river', flag: 'norway', ready: false, routes: ['forest'] },   // (S5; W1 2026-11-27, Michal: "only Austria map on the snowboard, no other": off, even with ?loc=)
  { id: 'alaska', name: 'ALASKA', sub: 'Big mountain · the ice cave', flag: 'alaska', ready: false, routes: ['icecave'] },
  { id: 'peaks', name: 'SKY PEAKS', sub: 'Islands in the sky · the frozen pipe', flag: ['#59aff5', '#98ddff', '#ddefff'], ready: true, hp2: true, routes: ['straight'] }];   // (2026-12-21: the new course)   // (S6; W1: off, see Norway)
function pickLoc(sd) {
  if (HP2) return LOCS.find((l) => l.hp2);
  const want = new URLSearchParams(QALL).get('loc'), forced = want && LOCS.find((l) => l.id === want && l.ready); if (forced) return forced;
  const wr = new URLSearchParams(QALL).get('route'), rl = wr && LOCS.find((l) => l.ready && l.routes.includes(wr)); if (rl) return rl;   // (a test's ?route=igloo: the location that has it)
  const can = LOCS.filter((l) => l.ready && !l.hp2); if (can.length === 1) return can[0];
  const at = (seed) => can[Math.floor(rng32(seed ^ 0x1b873593)() * can.length)];
  if (sd.fixed) return at(sd.cur);
  if (sd.party) { const prev = at(sd.prev); let l = at(sd.cur); for (let k = 1; l === prev && k < 9; k++) l = at(sd.cur + k); return l; }
  const last = lsGet('hp-loc'); let l = at(sd.cur); for (let k = 1; l.id === last && k < 12; k++) l = at(sd.cur + k * 7919); return l;
}
function pickRoute(sd, loc = LOCS[0]) {
  const want = new URLSearchParams(QALL).get('route'),   /* (also on the lobby's address: /sports/?route=right) */ forced = want && ROUTES.find((r) => r.id === want && (r.test || !loc || loc.routes.includes(r.id))); if (forced) return forced;
  const can = ROUTES.filter((r) => r.ready && !r.test && (!loc || loc.routes.includes(r.id)) && !((CLS || CAST) && r.id === 'igloo')); if (can.length === 1) return can[0];
  const at = (seed) => can[Math.floor(rng32(seed ^ 0x5bd1e995)() * can.length)];
  if (sd.fixed) return at(sd.cur);
  if (sd.party) { const prev = at(sd.prev); let r = at(sd.cur); for (let k = 1; r === prev && k < 9; k++) r = at(sd.cur + k); return r; }   // (never the same route twice in a row)
  const last = lsGet('hp-route'); let r = at(sd.cur); for (let k = 1; r.id === last && k < 12; k++) r = at(sd.cur + k * 7919); return r;
}
// the path: a table down the hill of how far the course swings sideways (X) and its gentle rolls (V, a real run, not a flat strip)
const PZ0 = -140, PST = 0.25, PN = Math.round((1000 - PZ0) / PST) + 1, PX = new Float32Array(PN), PV = new Float32Array(PN);
const tab = (T, z) => { const f = Math.max(0, Math.min(PN - 1.001, (z - PZ0) / PST)), i = f | 0; return T[i] + (T[i + 1] - T[i]) * (f - i); };
const PC = new Float32Array(PN), CV = (z) => tab(PC, z), CAVE_D = -8.3, CHW = 8.6, CAVE_RAMP = 26;   // (W2) the ice cave's depth under the slope (0, or down to CAVE_D through the cave)
const gYU = (x, z) => gY(x, z) - (S.cave ? CV(z) * caveMask(Math.abs(x - X(z)), z, Math.sign(x - X(z)) || 1) : 0);   // (W2: the slope's own surface, as if there were no cave)
const caveNear = (z) => { const C = S.cave; if (!C) return 0; const d = Math.min(Math.abs(z - C.m1), Math.abs(z - C.m2)); return 1 - ss5((d - 3) / 15); };
const caveMask = (ax, z = 0, sd = 1) => { if (ax <= CHW) return 1; const n = caveNear(z), bw = (10.5 + (1 - n) * (1.1 * Math.sin(z * 0.21 + sd * 1.3) + 0.6 * Math.sin(z * 0.53 + sd * 2.1))) * (1 - n) + 6.3 * n; const t = (ax - CHW) / bw; return t >= 1 ? 0 : 1 - ss5(t); };   // (W2 rev: a gully with soft rounded shoulders, its edges wandering)   // (W2: only the course's strip sinks; the trench walls rise to the slope by 14 m out)
const X = (z) => tab(PX, z), routeX = X, V = (z) => tab(PV, z) + tab(PC, z), Xd = (z) => X(z + 0.5) - X(z - 0.5), Xdd = (z) => (X(z + 2) - 2 * X(z) + X(z - 2)) / 4, Vd = (z) => V(z + 0.5) - V(z - 0.5);
const bankAt = (z) => Math.max(-0.14, Math.min(0.14, 0.5 * Math.atan(72 * Xdd(z) / 9.8)));   // (the piste banks a little into a turn)
// (N3) how much he may carve here: full on the open slope, fading to zero 12 m before / 5 m after anything that needs a straight line
const carveAmp = (z) => { const B = S.carveBusy; if (!B) return 0; let d = 1e9; for (const [a, b] of B) { if (z >= a && z <= b) return 0; d = Math.min(d, z < a ? (a - z) / 8 : (z - b) / 4); } return 1.45 * ss5(Math.min(1, d)); };
const ss5 = (t) => { t = Math.max(0, Math.min(1, t)); return t * t * t * (t * (t * 6 - 15) + 10); };
// (2026-12-01, Michal: "make the slope in some parts thinner") the course's width factor: 1, or down to NARROW in the long free stretches between
// the sections (eased in and out over 8 m), so the groomed piste, its blue edge lines, the boards, floodlights, fences, kids and the tree rows close in
const NARROW = 0.6, pk = (z) => { let k = 1; for (const [a, b] of S.narrow || []) { const t = Math.min(ss5((z - a) / 8), ss5((b - z) / 8)); if (t > 0) k = Math.min(k, 1 - (1 - NARROW) * t); } return k; };
const TURN = 45, SWING = 16;
function layout(o, route, seed) {
  S.hpCave = null;
  // the detour: which shuffled sections ride inside its zone (n in a row that the zone can hold, never the first section)
  let i0 = -1, n = 0; if (route.side && route.n === 0) { const r = rng32(seed ^ 0x27d4eb2f); i0 = 1 + Math.floor(r() * (o.length - 1)); }   // (R6: an empty zone (the igloo) between two sections)
  else if (route.side) { const r = rng32(seed ^ 0x27d4eb2f), N = route.n || 1, cand = [];
    for (let i = 1; i + N <= o.length; i++) if (o.slice(i, i + N).every((F) => route.host(F))) cand.push(i);
    if (cand.length) { i0 = cand[Math.floor(r() * cand.length)]; n = N; } else { for (let i = 1; i < o.length; i++) if (route.host(o[i])) { i0 = i; n = 1; break; } } }
  for (const F of o) if (F._b) { Object.assign(F, F._b); delete F._b; }   // (W2: a section dressed for the cave last run goes back to itself)
  if (route.id === 'igloo' && i0 >= 0 && n > 0) { const F = o[i0]; F._b = Object.fromEntries(['name', 'look', 'spon', 'arch', 'len', 'lip', 'w', 'back', 'T', 'H', 'table', 'gap', 'lipC'].map((k) => [k, F[k]])); Object.assign(F, IG_JUMP); }   // (2026-12-01: the jump in the igloo is the small IGLOO JUMP, its question the same)
  if (route.pair && n === 2) { const r2 = rng32(seed ^ 0x165667b1), mixed = []; for (let i = 1; i + 2 <= o.length; i++) if (route.host(o[i]) && route.host(o[i + 1]) && o[i].k !== o[i + 1].k) mixed.push(i); if (mixed.length) i0 = mixed[Math.floor(r2() * mixed.length)]; }   // (W2: a jump AND a rail in the cave when the order allows)
  const nor = S.loc && S.loc.id === 'norway', FR = { a: null, b: null }; S.forest = null; S.river = null;
  KICKS.length = 0; KICKS.push(...o.filter((F) => F.k === 'kick')); RAILS.length = 0; RAILS.push(...o.filter((F) => F.k === 'rail'));   // (S5: this run's sections)
  const ak = S.loc && S.loc.id === 'alaska'; S.wild = ak; PIPE_A = PIPE_B = 1e9;   // (S6: Alaska has no U-ramp: the pipe is nowhere unless the order has it)
  Object.assign(BIG, nor ? { name: 'THE CORNICE', spon: null, look: 'cornice' } : ak ? { name: 'THE BIG LINE', spon: null, look: 'cornice' } : { name: 'BIG AIR', spon: 'red', look: null });
  let z = 6; const Z = { side: route.side || 0 }, caveRun = route.id === 'icecave' && i0 >= 0 && !(S.loc && S.loc.id === 'alaska');
  o.forEach((F, i) => { const last = i === o.length - 1;
    if (F.fr) { if (FR.a == null) FR.a = z; z += PG; }
    if (i === i0) { Z.a = z; z += TURN; Z.b = z; if (route.n === 0) { z += route.len; Z.c = z; z += TURN; Z.d = z; } else if (caveRun) { z += CAVE_RAMP + 2; Z.m1 = z - 2; } else if (route.id === 'igloo') z += 12; }   // (2026-12-01: straight in through the igloo's door to its jump)   // (W2: the ramp down to the cave mouth, dead straight)
    if (F.k === 'kick') { F.s = z + 12; z = F.s + F.len + (F.table || 0) + F.back + F.T * 11 + 4; if (HP2 && F.id === 'k2') { S.hpCave = { a: z + 2, b: z + 26 }; z += 28; } }   // (Sky Peaks: the campfire cave's room after the table top)
    else if (F.k === 'rail') { F.a = z + 6; F.b = F.a + RLEN[F.id]; z = F.b + 12; if (HP2 && F.id === 'r4') F.fun = true; }
    else if (F.k === 'pipe') { PIPE_A = z + 14; PIPE_B = PIPE_A + 125; z = PIPE_B + 12; }   // (S3: 5 airs need 125 m)
    else { BIG.s = z + 32; z = BIG.s + BIG.len + 96 + (last ? 20 : 22); }   /* (the big air: up to ~95 m of flight at full speed with slow-motion tricks) */
    if (F.fr) FR.b = z;
    if (i0 >= 0 && n > 0 && i === i0 + n - 1) { if (caveRun) { Z.m2 = z + 2; z += CAVE_RAMP + 6; } Z.c = z; z += TURN; Z.d = z; } });   // (W2: the climb back up, straight, before the turn home)
  if (HP2 && S.hpC) z = S.hpC.finish.gateZ + 13;   // (Sky Peaks: after the big air he rides on through the finish gate; 'end' starts 1 m past it)
  if (HP2 && S.hpC && S.hpC.version >= 2) for (const c of S.hpC.sections) {   // (Sky Peaks 2: the course is course.json's numbers, the shapes and the fixed flights too)
    const F = c.id === 'big' ? BIG : o.find((f) => f.id === c.id);
    if (c.kind === 'kicker' || c.kind === 'bigair') { Object.assign(F, { s: c.s, len: c.len, lip: c.lip, w: c.width, table: c.table, back: c.back, T: c.airTime, H: c.airHeight, D: c.flight.D, land: c.flight.landH || 0, name: c.name, dip: c.dip || null, onto: c.onto || null, rings: c.rings || null, cabin: c.cabin || null, apex: c.flight.apex }); }
    else if (c.kind === 'roof') Object.assign(F, { s: c.lipZ, lip: c.lip, T: c.airTime, H: c.airHeight, D: c.flight.D, land: c.flight.landH || 0, onto: c.onto || null, apex: c.flight.apex });
    else if (c.kind === 'pipe') { PIPE_A = c.a; PIPE_B = c.b; } else if (c.kind === 'cave') S.hpCave = { a: c.a, b: c.b }; else if (F) { F.a = c.a; F.b = c.b; } }
  STOP_Z = z; COURSE_END = STOP_Z + 12; FEAT.length = 0; FEAT.push(...o); S.secs = o; S.big = BIG; S.pipeA = () => PIPE_A; S.order = orderKey(o); S.L = COURSE_END; S.lastF = o[o.length - 1];
  S.route = route; S.zone = i0 >= 0 ? Z : null; S.gap = route.id === 'igloo' && i0 >= 0 ? ((ex) => ({ kind: 'igloo', zA: Z.b - 2, zB: Z.c + 2, hw: 8, ent: ex - 24, cz: ex - 9, R: 9, exit: ex }))(o[i0].s + o[i0].len + IG_WALL) : route.id === 'rockgap' && i0 >= 0 ? { kind: 'rockgap', zA: Z.b - 14, zB: Z.c + 14 } : route.id === 'tunnel' && i0 >= 0 ? { kind: 'tunnel', zA: Z.b - 8, zB: Z.c + 8, hw: 7, h: 6.4 } : route.id === 'icecave' && i0 >= 0 ? { kind: 'icecave', zA: Z.b - 8, zB: Z.c + 8, hw: 8, h: 8.2 } : null; S.inZone = i0 >= 0 ? o.slice(i0, i0 + n).map((F) => F.id) : []; if (route.n === 0 && i0 >= 0) S.inZone = ['(empty)'];
  // (W2, Michal: "the ice cave ... you go into the ground. There is some ice, there is some rock. It's basically a rock cave covered in ice, mostly")
  // on Austria the cave route dips DOWN into the ground: through the end of the turn the course sinks into a trench (CAVE_D under the slope), rides
  // in through a cave mouth in a rock face, along a rock cave mostly coated in glowing ice (the jump becomes an ICE LIP, the rail an ICE LEDGE: the same
  // questions), out through the far mouth and climbs back up to the slope. The sides of the course stay up; above the cave is the snow surface.
  PC.fill(0); S.cave = null;
  if (route.id === 'icecave' && i0 >= 0 && !(S.loc && S.loc.id === 'alaska')) {
    const z0 = Z.b + 1, z1 = Z.m1 - 1, z2 = Z.m2 + 1, z3 = Z.c - 3;
    for (let i = 0; i < PN; i++) { const zz = PZ0 + i * PST; if (zz > z0 && zz < z3) PC[i] = CAVE_D * ss5((zz - z0) / (z1 - z0)) * (1 - ss5((zz - z2) / (z3 - z2))); }
    S.cave = { m1: Z.m1, m2: Z.m2, D: CAVE_D, H: 5.6 }; { const KZ = o.slice(i0, i0 + n).find((F) => F.k === 'kick'); S.cave.zc = KZ ? KZ.s + KZ.len : (Z.m1 + Z.m2) / 2; }   // (the wide chamber is round the ice lip)   // (the mouths where the detour runs dead straight: the lanes' straight segments fit) S.gap.zA = S.cave.m1; S.gap.zB = S.cave.m2; S.gap.h = S.cave.H; S.gap.hw = 7.6;
    for (const F of o.slice(i0, i0 + n)) { F._b = { name: F.name, look: F.look, spon: F.spon, arch: F.arch }; if (F.k === 'kick') Object.assign(F, { name: 'ICE LIP', look: 'icelip', spon: null }); else Object.assign(F, { name: 'ICE LEDGE', look: 'ice', arch: 0 }); } }
  // X: 0 on the main slope; in a detour it bends out over TURN metres (a smooth S), holds SWING metres to the side through the zone, bends back
  for (let i = 0; i < PN; i++) { const zz = PZ0 + i * PST; let x = 0; if (S.zone) { const D = Z.side * SWING; x = zz < Z.a ? 0 : zz < Z.b ? D * ss5((zz - Z.a) / TURN) : zz < Z.c ? D : zz < Z.d ? D * (1 - ss5((zz - Z.c) / TURN)) : 0; } PX[i] = x; }
  // (S5) Norway's forest path winds: every freeride section sits a little to one side (the sides take turns), the path swings smoothly between them
  // (only in the free stretches: each kicker, log and landing is straight), and back to the middle for the cornice's run-in
  if (nor && FR.a != null) { const r = rng32(seed ^ 0x2545f491), sp = []; let sg = r() < 0.5 ? -1 : 1;
    for (const F of o) if (F.fr) { const p = F.k === 'kick' ? F.s - 5 : F.a - 4, q = F.k === 'kick' ? F.s + F.len + (F.table || 0) + F.back + F.T * 11 + 2 : F.b + 4; sp.push([p, q, sg * (1.6 + r() * 2.6)]); sg = -sg; }
    const pts = [[FR.a, 0], ...sp.flatMap(([p, q, ox]) => [[p, ox], [q, ox]]), [BIG.s - 14, 0]];
    for (let i = 0; i < PN; i++) { const zz = PZ0 + i * PST; if (zz <= FR.a || zz >= BIG.s - 14) continue; let j = 0; while (j < pts.length - 2 && zz > pts[j + 1][0]) j++; const [z0, x0] = pts[j], [z1, x1] = pts[j + 1]; PX[i] = x0 + (x1 - x0) * ss5((zz - z0) / Math.max(1e-3, z1 - z0)); }
    S.forest = { zA: FR.a + 6, zB: FR.b }; S.gap = { kind: 'forest', zA: S.forest.zA - 6, zB: S.forest.zB + 4, hw: 5.6 };
    const lg = o.find((F) => F.id === 'lg'); if (lg) S.river = { a: lg.a + 2.6, b: lg.b - 2.6 }; }
  // V: gentle rolls (whoops) in the free stretches between the sections; flat on every feature, its run-in and landing, the pipe, the turns
  const busy = [[-1e9, 8], [STOP_Z - 24, 1e9]];
  for (const F of o) { if (F.k === 'kick') busy.push([F.s - (F.D ? 26 : 5), kEnd(F)]); else if (F.k === 'rail') busy.push([F.a - 4, F.b + 4]); else if (F.k === 'pipe') busy.push([PIPE_A - 6, PIPE_B + 6]); else busy.push([BIG.s - 10, BIG.s + BIG.len + 100]); }
  if (S.zone) busy.push([Z.a - 2, Z.b + 2], [Z.c - 2, Z.d + 2]); if (S.cave) busy.push([Z.b, Z.c]); if (S.gap && S.gap.kind === 'igloo') busy.push([Z.b, Z.c]);   // (no rolls through the igloo)
  busy.sort((p, q) => p[0] - q[0]); S.carveBusy = busy.map((b) => [b[0] - 1, b[1] + 1]).concat(S.gap ? [[S.gap.zA - 30, S.gap.zB + 30]] : [], S.zone ? [[S.zone.a - 4, (S.zone.d || S.zone.c) + 4]] : []); const free = []; let at = -1e9; for (const [p, q] of busy) { if (p > at + 12) free.push([at, p]); at = Math.max(at, q); }
  { const keep = [[-1e9, 26], [PIPE_A - 14, PIPE_B + 14], [BIG.s - 40, BIG.s + BIG.len + 100], [STOP_Z - 30, 1e9]]; if (S.zone) keep.push([S.zone.a - 6, (S.zone.d || S.zone.c) + 6]); if (S.gap) keep.push([S.gap.zA - 10, S.gap.zB + 10]);
    keep.sort((p2, q2) => p2[0] - q2[0]); const open = []; let at2 = -1e9; for (const [p2, q2] of keep) { if (p2 > at2 + 30) open.push([at2 + 2, p2 - 2]); at2 = Math.max(at2, q2); }
    S.narrow = HP2 || S.wild || S.forest ? [] : open.filter((r, i) => i % 2 === 0); }   // (the thinner parts: every other stretch between the start, the U-ramp, the big air, the detour and the finish)   // (the thinner parts: the long free stretches)
  PV.fill(0); S.rolls = 0;
  if (!HP2) for (const [fa, fb] of free) {   /* (Sky Peaks: a flat piste, no rolls: the lanes build on the plane) */ const L = fb - fa, nn = Math.max(1, Math.round(L / 22)), w = L / nn, fast = Math.abs(fb - (BIG.s - 10)) < 1, A = Math.min(1.5, w * w * 0.005) * (fast ? 0.35 : 1);   /* (on the big air's run-in he goes 15 m/s: lower rolls) */   /* (up to 1.5 m; a short roll lower, so he never lifts off a crest at riding speed) */
    for (let i = Math.max(0, Math.floor((fa - PZ0) / PST)); i < PN && PZ0 + i * PST <= fb; i++) { const zz = PZ0 + i * PST; PV[i] = A * Math.pow(Math.sin(Math.PI * (zz - fa) / w), 2); } S.rolls += nn; }
  for (const K of KICKS) K.x = X(K.s); for (const R of RAILS) R.x = X(R.a); BIG.x = X(BIG.s); S.pipeX = X(PIPE_A);
  lsSet('hp-order', S.order); lsSet('hp-route', route.id);
  if (HP2 && S.hpC) hpCheck();
}
// (Sky Peaks) the run as laid out must be the course the lanes built to (models/hp2/course.json): a warning names any piece that moved
function hpCheck() { const C = S.hpC, bad = []; for (const c of C.sections) { const F = c.id === 'cave' ? S.hpCave : c.id === 'p' ? { a: PIPE_A, b: PIPE_B } : c.id === 'big' ? BIG : FEAT.find((f) => f.id === c.id); if (!F) { bad.push(c.id + ' missing'); continue; }
  for (const k of ['s', 'a', 'b']) if (c[k] != null && Math.abs((F[k] ?? NaN) - c[k]) > 0.01) bad.push(`${c.id}.${k} ${F[k]} vs ${c[k]}`); }
  if (Math.abs(S.R + S.WALLV - C.sections.find((c) => c.id === 'p').top) > 0.01) bad.push('pipe top'); S.hpBad = bad; if (bad.length) console.warn('Sky Peaks: the course moved', bad); }
// (Sky Peaks 2, 2026-12-22, Michal: "make the jumps crazier") the jumps' extras: the rings light up when he flies through after a right answer (a
// glow, snow and stars), a spray and speed lines at the take-off, a big snow puff on the landing; the code's stand-ins for the cabin, the rings,
// the river and the houses until the lanes' models have them (each one steps aside when a scenery model brings its own, by node name)
const HJ = { rings: [], stars: null, sv: [], lines: null, linesT: 0, cabin: null };
function hpPump(a) { if (S.phase !== 'line' || S.fall > 0) return 0; const K = [...KICKS, BIG].find((F) => F.D && (F === BIG ? !S.b1 : !S.done[F.id]) && S.s < F.s + F.len && S.s > F.s - 30); if (!K) return 0;
  const ttl = (K.s + K.len - S.s) / Math.max(2, S.v), d = (a.dur && a.dur.pump) || 1; return ttl < d ? Math.max(0.7, Math.min(2, d / Math.max(0.2, ttl))) : 0; }   // (a deeper crouch into the lip, then the pop: the pump clip, timed to end on the lip)
function hpJumpBuild(E, feat, g) {
  const { THREE } = E; HJ.rings = []; HJ.sv = []; const acc = (K) => new THREE.Color(((S.hpC.sections.find((c) => c.id === K.id) || {}).accent) || '#36b5e0');
  for (const K of [...KICKS, BIG]) for (const R of K.rings || []) { const grp = new THREE.Group(); grp.position.set(R.x || 0, R.y, R.z); grp.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), new THREE.Vector3(...R.axis));
    const rm = (R.rIn + R.rOut) / 2, tu = (R.rOut - R.rIn) / 2, stand = new THREE.Group(), c = acc(K);
    stand.add(new THREE.Mesh(new THREE.TorusGeometry(rm, tu, 5, 22), new THREE.MeshStandardMaterial({ color: 0xf5fbff, roughness: 0.85, flatShading: true })));
    const st = new THREE.Mesh(new THREE.TorusGeometry(rm, tu * 1.06, 5, 22), new THREE.MeshStandardMaterial({ color: c, roughness: 0.6, flatShading: true, emissive: c.clone().multiplyScalar(0.25) })); st.scale.z = 0.35; stand.add(st);
    const glow = new THREE.Mesh(new THREE.TorusGeometry(rm, tu * 1.7, 6, 32), new THREE.MeshBasicMaterial({ color: c.clone().lerp(new THREE.Color(0xffffff), 0.45), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, toneMapped: false, fog: false }));
    glow.visible = false; grp.add(stand, glow); g.add(grp); HJ.rings.push({ K, R, grp, stand, glow, rm, t: -1, passed: false, done: false }); }
  HJ.houses = houses().map((B) => { const L = B.strip.line, w = B.strip.width / 2, V = B.eaveHalfWidth, W2 = B.wallHalfWidth, wd = 1.75, grp = new THREE.Group(), roof = [], wall = [], q = (o, a, b, c, d) => o.push(...a, ...b, ...c, ...a, ...c, ...d);   // (a stand-in farmhouse: the ridge strip he rides, a wide roof, walls)
    for (let i = 0; i < L.length - 1; i += 2) { const [za, , ya] = L[i], [zb, , yb] = L[i + 2]; q(roof, [-w, ya, za], [-w, yb, zb], [w, yb, zb], [w, ya, za]); for (const s of [-1, 1]) { q(roof, [s * w, ya, za], [s * w, yb, zb], [s * V, yb - wd, zb], [s * V, ya - wd, za]); q(roof, [s * V, ya - wd, za], [s * V, yb - wd, zb], [s * V, yb - wd - 0.4, zb], [s * V, ya - wd - 0.4, za]); } }
    for (const [zz, , y] of [L[0], L[L.length - 1]]) q(roof, [-w, y, zz], [w, y, zz], [V, y - wd - 0.4, zz], [-V, y - wd - 0.4, zz]);
    const za = B.z0 + 1.2, zb = B.z1 - 1.2, top = (z) => -z * S.SL + roofH(z) - wd - 0.3, bot = (z) => -z * S.SL - 0.5; for (const s of [-1, 1]) q(wall, [s * W2, bot(za), za], [s * W2, top(za), za], [s * W2, top(zb), zb], [s * W2, bot(zb), zb]); for (const zz of [za, zb]) q(wall, [-W2, bot(zz), zz], [W2, bot(zz), zz], [W2, top(zz) + 0.9, zz], [-W2, top(zz) + 0.9, zz]);
    for (const [arr, col] of [[roof, 0xf5fbff], [wall, 0x9a6a3e]]) { const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(arr, 3)); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ color: col, roughness: 0.9, flatShading: true, side: THREE.DoubleSide })); m.castShadow = m.receiveShadow = true; grp.add(m); }
    grp.name = 'HP2_' + B.id; grp.userData.id = B.id; g.add(grp); return grp; });
  { const V = S.hpC.river; HJ.river = null; if (V) { const w = new THREE.Mesh(new THREE.PlaneGeometry(90, V.z1 - V.z0), new THREE.MeshStandardMaterial({ color: 0x35c3dd, roughness: 0.35 })); w.rotation.x = -Math.PI / 2; w.position.set(0, V.y, (V.z0 + V.z1) / 2); w.name = 'HP2_River'; g.add(w); HJ.river = w; } }
  const K1 = KICKS.find((K) => K.cabin); if (K1) { const C = K1.cabin, w = C.x1 - C.x0, d = C.z1 - C.z0, zc = (C.z0 + C.z1) / 2, cab = new THREE.Group(), wall = Math.min(1.7, C.top - 0.9);   // (a stand-in log cabin at its limits)
    const wm = new THREE.Mesh(new THREE.BoxGeometry(w - 0.6, wall, d - 0.5), new THREE.MeshStandardMaterial({ color: 0x8a5a32, roughness: 0.9, flatShading: true })); wm.position.y = wall / 2; cab.add(wm);
    const tri = new THREE.Shape(); tri.moveTo(-w / 2, 0); tri.lineTo(w / 2, 0); tri.lineTo(0, C.top - wall - 0.05); tri.closePath(); const rg = new THREE.ExtrudeGeometry(tri, { depth: d, bevelEnabled: false }); rg.translate(0, wall, -d / 2); cab.add(new THREE.Mesh(rg, new THREE.MeshStandardMaterial({ color: 0xf5fbff, roughness: 0.9, flatShading: true })));
    cab.position.set(X(zc), -zc * S.SL, zc); cab.name = 'HP2_Cabin'; g.add(cab); HJ.cabin = cab; }
  if (!HJ.stars) { const N = 48, geo = new THREE.OctahedronGeometry(0.16, 0); geo.scale(1, 1.3, 0.45); const im = HJ.stars = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false, fog: false }), N); im.setColorAt(0, new THREE.Color(0xffd84a)); im.frustumCulled = false; im.count = 0; im.userData.p = []; E.scene.add(im); }
}
function hpScenery(root, id) {   // (a lane's scenery world: its own ring or cabin replaces ours)
  const names = []; root.traverse((o) => names.push(o.name || '')); const has = (re) => names.some((n) => re.test(n));
  const RN = { ring_k2: /^(Ring_k2|W2_Snow_Ring)/i, ring_big_1: /^(Ring_big_1|SkyRing_1)/i, ring_big_2: /^(Ring_big_2|SkyRing_2)/i };   // (the lanes' node names)
  for (const R of HJ.rings) { const re = RN[R.R.id]; if (!re || !has(re)) continue; R.stand.visible = false; R.stripe = [];
    root.traverse((o) => { let p = o, mine = false; for (; p; p = p.parent) if (re.test(p.name || '')) { mine = true; break; } if (mine && o.isMesh && o.material && /stripe/i.test(`${o.name} ${(o.parent && o.parent.name) || ''} ${o.material.name}`)) { o.material = o.material.clone(); if (o.material.emissive.getHex() === 0) { const c = S.hpC.sections.find((q) => (q.rings || []).some((r) => r.id === R.R.id)); o.material.emissive.set((c && c.accent) || '#ffc21a').multiplyScalar(0.42); }   /* (its own soft glow: the stripe faces the rider in the shade) */ R.stripe.push({ m: o.material, e0: o.material.emissiveIntensity }); } }); }   // (its accent stripe lights up with the glow)
  if (HJ.cabin && has(/^(Cabin_k1|W1_Jump_Cabin)/i)) HJ.cabin.visible = false;
  if (HJ.river && has(/^W1_River/i)) HJ.river.visible = false;
  for (const H of HJ.houses || []) if (has(new RegExp('^House_?' + H.userData.id.slice(-1), 'i'))) H.visible = false; }
function hpTakeoff(E, K) { const p = S.a.g.position, big = K === BIG; E.spray.emit(p, big ? 46 : 30, 0, 3.4, Math.min(8, K.D / K.T * 0.5), 2.4, 0.15); try { E.sfx.whoosh && E.sfx.whoosh(); } catch (e) {}
  let el = HJ.lines; if (!el) { const cvs = E.renderer.domElement; el = HJ.lines = document.createElement('div'); el.style.cssText = 'position:fixed;inset:0;pointer-events:none;opacity:0;background:repeating-conic-gradient(from 3deg at 50% 46%,rgba(255,255,255,0) 0deg 5deg,rgba(255,255,255,.55) 5deg 5.5deg,rgba(255,255,255,0) 5.5deg 11deg);-webkit-mask-image:radial-gradient(ellipse 70% 60% at 50% 46%,transparent 55%,#000 100%);mask-image:radial-gradient(ellipse 70% 60% at 50% 46%,transparent 55%,#000 100%)'; cvs.parentNode.insertBefore(el, cvs.nextSibling); }
  HJ.linesT = big ? 1.1 : 0.75; HJ.linesT0 = HJ.linesT; }
function hpAirTick(E, f) { for (const R of HJ.rings) { if (R.K !== S.fK || R.done) continue; if (!R.passed && S.s >= R.R.z) R.passed = true;
    if (R.passed && !S.asking) { R.done = true; if (!S.bOops && S.airTr.some((t) => !t.fail)) hpRingLight(E, R); } } }
function hpRingLight(E, R) { const { THREE } = E; R.t = 0; R.glow.visible = true; const q = R.grp.quaternion, c = R.grp.position;
  for (let i = 0; i < 24; i++) { const a = (i / 24) * Math.PI * 2, d = new THREE.Vector3(Math.cos(a), Math.sin(a), 0).applyQuaternion(q), p = c.clone().addScaledVector(d, R.rm); E.spray.emit(p, 2, d.x * 3, 1 + d.y * 3, d.z * 3, 1.2, 0.16);
    HJ.sv.push({ p, v: d.multiplyScalar(4 + Math.random() * 3).add(new THREE.Vector3(0, 1.5, 0)), life: 1.2 + Math.random() * 0.4, spin: Math.random() * 6 }); }
  try { E.sfx.star && E.sfx.star(3); } catch (e) {} }
function hpLand(E, K, big) { const p = S.a.g.position; if (K) { E.spray.emit(p, big ? 60 : 36, 0, 3.2, 2, 4.2, big ? 0.24 : 0.2); E.spray.emit(p, big ? 24 : 14, 3.5, 1.5, 1, 1.5, 0.18); E.spray.emit(p, big ? 24 : 14, -3.5, 1.5, 1, 1.5, 0.18); if (!S.bOops) E.shake(big ? 0.35 : 0.22); if (K.onto) hpRoofSnow(E, K.id === 'k4'); } else E.spray.emit(p, 16, 0, 2.6, 0, 2.6, 0.16); }
function hpSplash(E) { const p = S.a.g.position.clone(); p.y = S.hpC.river.y + 0.1; for (const [n, vy, sp, sz] of [[46, 6.5, 2.6, 0.3], [36, 4, 4.6, 0.24], [24, 2, 6, 0.2]]) E.spray.emit(p, n, 0, vy, 2, sp, sz);
  for (let i = 0; i < 30; i++) { const a = (i / 30) * Math.PI * 2, r = 1.5 + Math.random() * 3; HJ.sv.push({ p: p.clone(), v: new E.THREE.Vector3(Math.cos(a) * r, 4 + Math.random() * 4.5, Math.sin(a) * r + 1.5), life: 1.0 + Math.random() * 0.5, spin: Math.random() * 6, g: 9, drop: true }); }   // (drops of water)
  E.shake(0.4); try { (E.sfx.splash || E.sfx.thud)(); } catch (e) {} }
function hpRoofSnow(E, big) { const p = S.a.g.position, B = roofAt(S.s); if (!B) return; for (const s of [-1, 1]) for (let i = 0; i < (big ? 4 : 2); i++) { const q = p.clone(); q.x = s * B.eaveHalfWidth; q.y -= 1.9; q.z += (i - 1.5) * 1.4; E.spray.emit(q, 7, s * 0.8, 0.2, 0.6, 0.7, 0.24); } }   // (his weight shakes some snow off the eaves)
function hpJumpTick(E, rdt) { const { THREE } = E;
  for (const R of HJ.rings) if (R.t >= 0) { R.t += rdt; const k = R.t / 1.3; for (const s of R.stripe || []) s.m.emissiveIntensity = s.e0 + 3 * Math.max(0, 1 - R.t / 1.3); if (k >= 1) { R.t = -1; R.glow.visible = false; continue; } R.glow.material.opacity = (k < 0.12 ? k / 0.12 : 1 - (k - 0.12) / 0.88) * 0.95; R.glow.scale.setScalar(1 + 0.25 * k); }
  const im = HJ.stars; if (im) { const M = HJ.m || (HJ.m = new THREE.Matrix4()), Q = HJ.q || (HJ.q = new THREE.Quaternion()), sc = new THREE.Vector3(); HJ.sv = HJ.sv.filter((s) => (s.life -= rdt) > 0); let n = 0;
    for (const s of HJ.sv) { if (n >= 48) break; s.v.y -= (s.g || 3) * rdt; s.p.addScaledVector(s.v, rdt); s.spin += rdt * 6; Q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), s.spin); sc.setScalar(Math.min(1, s.life * 1.5) * (s.drop ? 0.4 : 1)); M.compose(s.p, Q, sc); im.setColorAt(n, s.drop ? HJ.cD || (HJ.cD = new THREE.Color(0xbdf2ff)) : HJ.cS || (HJ.cS = new THREE.Color(0xffd84a))); im.setMatrixAt(n++, M); }
    im.count = n; im.instanceMatrix.needsUpdate = true; if (n) im.instanceColor.needsUpdate = true; }
  if (HJ.lines && HJ.linesT > 0) { HJ.linesT = Math.max(0, HJ.linesT - rdt); const k = HJ.linesT / HJ.linesT0; HJ.lines.style.opacity = (0.55 * Math.min(1, k * 2.5) * k).toFixed(3); if (!HJ.linesT) HJ.lines.style.opacity = '0'; } }
function hpJumpReset() { S.landS = null; for (const R of HJ.rings) { R.passed = R.done = false; R.t = -1; R.glow.visible = false; for (const s of R.stripe || []) s.m.emissiveIntensity = s.e0; } HJ.sv = []; HJ.linesT = 0; if (HJ.lines) HJ.lines.style.opacity = '0'; }
// (S5) each location's look: the painted sky (Norway: the northern lights), the fog, the ambient light, the rim light (Norway: aurora green), the mountains
function applyLook(E) {
  const nor = S.loc && S.loc.id === 'norway', ak = S.loc && S.loc.id === 'alaska', { THREE } = E;
  if (!S.look0) S.look0 = { fog: E.fogColor, hs: E.hemi.color.getHex(), hg: E.hemi.groundColor.getHex(), hi: E.hemi.intensity, rc: E.rim.color.getHex(), ri: E.rim.intensity };
  if (!S.sky) { S.sky = E.scene.children.find((o) => o.material && o.material.uniforms && o.material.uniforms.uYaw); if (S.sky) { const U = S.sky.material.uniforms; S.skyA = { map: U.map.value, b: U.uB.value, s: U.uS.value, y: U.uYaw.value }; } }
  if (S.sky) { const U = S.sky.material.uniforms;
    if (ak) { if (!S.skyK) { const t = S.skyK = new THREE.TextureLoader().load('sky/alaska-night.webp?v=1'); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; } U.map.value = S.skyK; U.uB.value = 0.59; U.uS.value = 0.75; U.uYaw.value = 0.9; }   /* (the big round moon ~18° off his line, ~16° up: in the riding view) */
    else if (nor) { if (!S.skyN) { const t = S.skyN = new THREE.TextureLoader().load('sky/norway-night.webp?v=1'); t.colorSpace = THREE.SRGBColorSpace; t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; } U.map.value = S.skyN; U.uB.value = 0.38; U.uS.value = 1.05; U.uYaw.value = 0.25;   /* (the lower curtain of the northern lights just over the mountains, in the riding view) */ }
    else { U.map.value = S.skyA.map; U.uB.value = S.skyA.b; U.uS.value = S.skyA.s; U.uYaw.value = S.skyA.y; } }
  const L0 = S.look0; E.fogColor = ak ? 0x2d3274 : nor ? 0x1d3c6c : L0.fog; E.hemi.color.setHex(ak ? 0x8a9fe0 : nor ? 0x6a9cd8 : L0.hs); E.hemi.groundColor.setHex(ak ? 0x2a2a5e : nor ? 0x24305c : L0.hg); E.hemi.intensity = ak ? 0.6 : nor ? 0.55 : L0.hi;
  E.rim.color.setHex(ak ? 0xc7d8ff : nor ? 0x7dffc0 : L0.rc); E.rim.intensity = ak ? 1.3 : nor ? 1.5 : L0.ri;
  if (S.mount) { S.mount.visible = !ak; S.mount.traverse((o) => { if (o.isMesh) o.material.color.setHex(nor ? 0x5a78a8 : E.moodc ? E.moodc.def.ridge[2] : 0x8890c8); }); }   // (2026-12-15, ?look=2: the mountains take the mood's near-ridge colour)
  if (ak && !S.peaks) { S.peaks = makePeaks(THREE); E.scene.add(S.peaks); } if (S.peaks) S.peaks.visible = ak;   // (S6: Alaska's own huge peaks instead)
}
export const _S = S; export const _IG = IG; export const _dbg = () => ({ QC, SIGN }); export const _fx = { trickCard: (...a) => trickCard(...a), scoreFly: (...a) => scoreFly(...a) };   /* (tests: the pop-up gallery) */
// (2026-11-25) the Snowboard Foxino with his own clips: ?nb=1 while it is tested (the old rider stays the default until then)
const QALL = (() => { let q = location.search; try { if (window.parent !== window) q += '&' + window.parent.location.search.slice(1); } catch (e) {} return q; })();   // (the switch also works on the Sports lobby's address: /sports/?nb=2)
const NB = !/[?&]nb=0/.test(QALL), RIDER_URL = /[?&]nb=1/.test(QALL) ? 'models/foxino-snowboard.glb?v=1' : 'models/foxino-snowrider.glb?v=5';   /* (F5: v3 = with his face; S2: v4 = the new tricks: press, noseslide, shifty, reworked grabs and wind-ups; 2026-12-08: v5 = four new grabs: mute, nose, japan, crail) */   /* (2026-11-25 night: the snowrider (v2 clips) is the default rider; ?nb=0 = the old rider, ?nb=1 = the first Snowboard Foxino) */   /* (2026-11-25: ?nb=2 = the snowrider: the whole Foxino on his board in a purple jacket and black ski pants (Tripo + Claudee RCC, 19 clips), behind a switch until it is approved) */   /* (2026-11-25 02:00: the old rider is the default again for the school test: the new Snowboard Foxino read dark and hunched at phone size; ?nb=1 = the new one) */
if (/[?&]bot=/.test(QALL)) { window.HPS = S; window.HPJ = HJ; }   /* (tests: a bot run can read the rider's state) */
// (2026-12-07, Michal: "make multiplayer for every game ... snowboard: they will go behind each other") CLASS GAMES: ?cls=1 = a student's phone in
// /sports/mtbclass/: the run as alone, started by the teacher's START, and it streams where it is on the course (by the metre, not by the clock: the
// question pauses don't matter) to the whiteboard. ?cast=1 = the teacher's whiteboard: hpcast.js draws the whole class as one line on this course.
// The class seed (?seed=, or the board's {cast:'seed'}) gives every phone and the board the same course; no igloo in class (its wall breaks per rider).
const QS0 = new URLSearchParams(location.search), CLS = QS0.get('cls') === '1' && window.parent !== window, CAST = QS0.get('cast') === '1';
const clsPost = (m) => { try { window.parent.postMessage(m, '*'); } catch (e) { /* no parent */ } };
const CLSQ = { b: [], last: null, t: 0 };
function clsFlush(force = false) { const t = performance.now(); if (!CLSQ.b.length || (!force && t - CLSQ.t < 250)) return; CLSQ.t = t; clsPost({ cls: 'up', m: { t: 'p', b: CLSQ.b.splice(0) } }); }
// one sample each 0.7 m on the slope (0.3 m in the air and on a rail), at every change of phase, clip or trick, or of the points: what the board needs
// to ride this student's run again at any speed. [s, d, y, roll, head, pitch, fr, spin, flip, cork, phase, clip, clip speed, points, trick]
function clsSample(st) {
  const L = CLSQ.last, fine = !!AIRS[st.ph] || st.ph === 'rail';
  if (L && L.ph === st.ph && L.cl === st.cl && L.tr === st.tr && L.pts === st.pts && Math.abs(st.s - L.s) < (fine ? 0.3 : 0.7)) { clsFlush(); return; }
  CLSQ.last = st; const r = (v, k = 100) => Math.round((v || 0) * k) / k;
  CLSQ.b.push([r(st.s), r(st.d), r(st.y), r(st.roll), r(st.head), r(st.pitch), r(st.fr), r(st.spin), r(st.flip), r(st.cork), st.ph, st.cl || '', r(st.cs, 1000), st.pts | 0, st.tr || '']); clsFlush();
}
if (CLS) setInterval(() => { if (S.clsGo && performance.now() - CLSQ.t > 1800) { CLSQ.t = performance.now(); clsPost({ cls: 'up', m: { t: 'hb' } }); } }, 1000);   // (a heartbeat while a question holds the run still: the board knows the phone is there)
if (CLS) addEventListener('message', (e) => { if (e.source !== window.parent) return; const m = e.data; if (!m || typeof m !== 'object' || !m.cls) return;
  if (m.cls === 'go') S.clsGo = true;
  else if (m.cls === 'msg' && m.m && m.m.t === 'rank') { let el = document.getElementById('clsRank'); if (!el) { el = document.createElement('div'); el.id = 'clsRank'; el.style.cssText = "position:fixed;left:50%;top:calc(env(safe-area-inset-top,0px) + 64px);transform:translateX(-50%);z-index:30;padding:4px 12px 6px;border-radius:999px;background:rgba(42,11,87,.78);color:#fff;font:400 17px/1 'Lilita One',sans-serif;letter-spacing:.04em;pointer-events:none;box-shadow:0 0 0 2px #7e34f2"; document.body.appendChild(el); }
    el.innerHTML = `P${m.m.p}<small style="font-size:.7em;opacity:.8"> / ${m.m.n}</small>`; } });
// (2026-11-25 night, the user: "The snowboard foxino should have bend knees bend a bit forward and jump while jump and until he makes a trick it
// is natural like hes slowly going to do that trick because we already know what he will do if he fails he falls. Make it on every trick")
// every trick's time in the air: a wind-up (his body leads, the board barely turns), the turn with the grab, then he spots the landing.
// A missed word = he still goes for the trick he was about to do, but late: still turning as he lands, so he crashes. The air runs at TSLOW
// while a trick is on, so the build-up reads.
const TW = { wind: 0.28, spot: 0.84 }, TSLOW = 0.72, GRAB = { stale: 'stalefish' };
// (2026-12-08) the new grabs (mute, nose, japan, crail) have their own clips in the v5 rider; a rider without one borrows the nearest grab
const GRAB_SUB = { mute: 'indy', nose: 'melon', japan: 'method', crail: 'indy' };
const grabClip = (g) => { g = g || 'indy'; const c = 'grab_' + (GRAB[g] || g), h = S.a && S.a.has; return h && !h[c] && GRAB_SUB[g] ? 'grab_' + (GRAB[GRAB_SUB[g]] || GRAB_SUB[g]) : c; };
// (the trick starts when the word is answered: the less air is left, the slower the air runs, so every trick takes about the same time)
const slowFor = (len) => Math.max(0.3, Math.min(TSLOW, len / 0.5 * TSLOW));
function trickAt(T, w, fail) {
  w = Math.max(0, Math.min(1, w));
  const k = fail ? Math.pow(Math.max(0, (w - TW.wind) / (1 - TW.wind)), 1.5) : w < TW.wind ? 0.04 * smoothStep(w / TW.wind) : 0.04 + 0.96 * ((x) => 0.4 * x + 0.6 * ss5(x))(Math.max(0, Math.min(1, (w - TW.wind) / (TW.spot - TW.wind + 0.06))));   // (S2: the turn eases in and out, quicker in the middle, like a real rider's; 2026-12-08: steadier, 40 % linear: the peak was ~1.9× the mean, up to 1,500°/s in the pipe)
  const seg = w < TW.wind ? 'wind' : fail || w < TW.spot ? 'grab' : 'spot';
  const grab = grabClip(T[4]), clip = seg === 'wind' ? (T[1] ? 'windup_spin' : 'windup_flip') : seg === 'grab' || S.noSpot ? grab : 'spot_land';   // (S2: a rider whose grabs end by spotting the landing keeps the grab clip to the end)
  const frac = seg === 'wind' ? TW.wind : seg === 'grab' ? (fail || S.noSpot ? 1 - TW.wind : TW.spot - TW.wind) : S.noSpot ? 1 - TW.wind : 1 - TW.spot;
  return { k, clip, frac };
}
// (2026-12-08) a pipe trick: '%' = the wall's side, the extra spin the way that wall turns him (S.side at the air: the pHead turn is -S.side)
const sideTrick = (T) => { if (!T || !/%/.test(T[0]) && !T[1]) return T; const nat = -S.side || 1, fs = nat * FRONT > 0; const U = T.slice(); U[0] = T[0].replace('%', fs ? 'FRONTSIDE' : 'BACKSIDE'); U[1] = Math.abs(T[1]) * nat; return U; };
const failTrick = (c0, F) => { const T = pickLv(ladderOf(F), c0, 'fail'); return Object.assign((F === 'pipe' ? sideTrick(T) : T).slice(), { fail: true }); };
// the clip for where he is: on the walls he carves, at the lips he pumps, in the air a tuck or the trick's grab, then the landing
function clipFor(st) {
  if (st.ph === 'menu' || st.ph === 'drop') return ['stance_idle', 1];
  if (st.fall && st.has && st.has.wipeout) return [st.fallBack && st.has.wipeout_back ? 'wipeout_back' : 'wipeout', 1];   // (the snowrider's own wipeout: down, slide, up)
  if (st.rail && st.has) return clipOr(st.has, st.railClip || 'ride');   // (S2: the jib's own clip: 50-50 / boardslide / press / noseslide, shifty on the hop)
  if (st.ph === 'stop' || st.ph === 'out' && st.u > 0.7) return ['cheer', 1];
  if (st.ph === 'air' && st.tc && st.has && st.has[st.tc[0]]) return st.tc;
  if (st.ph === 'air' && st.tc && st.has && /^(spot_land|air_tuck)$/.test(st.tc[0])) return st.lastGrab && st.has[st.lastGrab] ? [st.lastGrab, 0.5] : clipOr(st.has, 'air_tuck');
  if (st.ph === 'air' && st.has && st.has.windup_spin) return st.air < 0.3 ? clipOr(st.has, 'takeoff') : clipOr(st.has, 'air_tuck');
  if (st.ph === 'air') { if (st.gk && st.gkk > 0.02) return [grabClip(st.gk), st.gs || 1]; return st.air < 0.32 && !st.tr ? ['takeoff', 1.3] : ['air_tuck', 1]; }
  if (st.landT > 0) return [st.oops && (!st.has || st.has.land_wobble) ? 'land_wobble' : 'land', st.oops ? 1.2 : 1.4];
  if (st.pump) return ['pump', st.pump];   // (S1: compress into the transition, extend up the wall to the lip)
  return [st.roll > 0.2 ? 'carve_left' : st.roll < -0.2 ? 'carve_right' : 'ride', 1];
}
let FX = null; function fxRoot() { if (FX) return FX; const st = document.createElement('style'); st.textContent = `
#trickCard{position:fixed;left:50%;top:calc(env(safe-area-inset-top,0px) + 84px);transform:translateX(-50%) scale(.5);opacity:0;z-index:31;pointer-events:none;text-align:center;font-family:'Lilita One','Arial Black',sans-serif;white-space:nowrap}
#trickCard.go{animation:tcIn .75s cubic-bezier(.2,1.4,.4,1) forwards} #trickCard.out{animation:none;transition:opacity .6s,transform .6s;opacity:0;transform:translateX(-50%) translateY(-16px) scale(.9)} body.asking #trickCard{display:none}
#trickCard b{display:block;font-size:clamp(24px,7vw,40px);font-weight:400;color:#fff;-webkit-text-stroke:2px #2a1e5c;paint-order:stroke fill;text-shadow:0 4px 0 #2a1e5c,0 0 18px rgba(255,120,220,.6)}
#trickCard i{display:inline-block;margin-top:4px;padding:3px 10px;border-radius:999px;background:#ff5fa8;color:#fff;font-style:normal;font-size:clamp(12px,3.4vw,15px);box-shadow:0 3px 0 #2a1e5c}
#trickCard.lv3 b{color:#ffe27a} #trickCard.lv6 b{color:#7fe8ff;font-size:clamp(28px,8vw,46px)} #trickCard.lv9 b{color:#ff9ad6;font-size:clamp(30px,8.6vw,50px);animation:tcShake .12s linear infinite}
#trickCard.oops b{color:#ffb0b0} #trickCard i.x{background:#2fbf6a;margin-left:6px}
body.tabs #labels{top:auto;bottom:0;left:0;right:0;height:auto;display:flex;justify-content:center;align-items:stretch;gap:10px;padding:0 max(12px,env(safe-area-inset-right,0px)) calc(env(safe-area-inset-bottom,0px) + 52px) max(12px,env(safe-area-inset-left,0px))}
body.tabs .blabel{position:relative;left:auto;top:auto;transform:none!important;flex:1 1 0;max-width:230px;min-width:0;padding:0}
body.tabs .blabel span{height:100%;box-sizing:border-box;min-height:60px;display:flex;align-items:center;justify-content:center;padding:10px 8px;border-radius:18px;background:#2a1e5c;border:4px solid var(--c);box-shadow:0 5px 0 #140d33;font-size:clamp(19px,5.2vw,30px);overflow-wrap:anywhere}
body.tabs .blabel.long span{font-size:clamp(15px,4vw,22px)} body.tabs .blabel.on.wrong{opacity:.3}
@media (min-aspect-ratio:1/1){body.tabs #labels{padding-bottom:calc(env(safe-area-inset-bottom,0px) + 40px)} body.tabs .blabel{max-width:210px} body.tabs .blabel span{min-height:48px;font-size:clamp(17px,3.2vw,26px)}}
.hpClock{position:fixed!important;left:max(16px,env(safe-area-inset-left,0px))!important;right:max(16px,env(safe-area-inset-right,0px))!important;bottom:calc(env(safe-area-inset-bottom,0px) + 124px)!important;height:8px!important;z-index:4;background:rgba(255,255,255,.35)!important}
@media (min-aspect-ratio:1/1){.hpClock{bottom:calc(env(safe-area-inset-bottom,0px) + 98px)!important;left:25%!important;right:25%!important}}
@media (min-aspect-ratio:3/2) and (max-height:560px){body.tabs #labels{top:0;bottom:0;left:auto;right:0;width:auto;flex-direction:column;justify-content:flex-end;align-items:stretch;gap:8px;padding:0 max(12px,env(safe-area-inset-right,0px)) calc(env(safe-area-inset-bottom,0px) + 40px) 0}
 body.tabs .blabel{flex:0 0 auto;width:min(210px,23vw);max-width:none} body.tabs .blabel span{min-height:50px}
 .hpClock{left:auto!important;right:max(12px,env(safe-area-inset-right,0px))!important;width:min(210px,23vw);bottom:calc(env(safe-area-inset-bottom,0px) + 222px)!important}}   /* (a landscape phone: the buttons in a column at the lower right, clear of Foxino in the middle) */
.hpTime{position:absolute;left:14px;right:14px;bottom:5px;height:6px;border-radius:3px;background:rgba(42,30,92,.14);overflow:hidden;pointer-events:none}
.hpTime i{position:absolute;inset:0;border-radius:3px;background:linear-gradient(90deg,#ff5f6d,#ffb020,#2fbf6a);transform-origin:left;animation:hpT var(--t) linear forwards}
@keyframes hpT{from{transform:scaleX(1)}to{transform:scaleX(0)}}
.scoreFly{position:fixed;z-index:32;pointer-events:none;transform:translate(-50%,-50%);font:400 clamp(30px,8vw,48px)/1 'Lilita One',sans-serif;color:#ffe27a;-webkit-text-stroke:2px #2a1e5c;paint-order:stroke fill;text-shadow:0 4px 0 #2a1e5c,0 0 22px rgba(255,214,90,.8)}
body:has(#trickCard) #combo{display:none} #hudBig.bump{animation:hbBump .4s cubic-bezier(.2,1.8,.4,1)} 
@keyframes tcIn{to{opacity:1;transform:translateX(-50%) scale(1)}} @keyframes tcShake{0%,100%{transform:translate(0,0)}25%{transform:translate(1px,-1px)}75%{transform:translate(-1px,1px)}} @keyframes hbBump{0%{transform:scale(1)}40%{transform:scale(1.5);color:#ffe27a}100%{transform:scale(1)}}`;
  document.head.appendChild(st); FX = document.createElement('div'); FX.id = 'trickCard'; document.body.appendChild(FX); return FX; }
let CARDN = 0;
function trickCard(name, streak, oops = false, extra = '') { const c = fxRoot(); c.style.setProperty('--n', String(name).length);   /* (the comic font is wide: a long trick name is sized to fit the screen) */ c.className = ''; c.dataset.gen = String(++CARDN); void c.offsetWidth; c.innerHTML = `<b>${name}</b>${streak >= 2 ? `<i>🔥 ${streak} in a row</i>` : ''}${extra ? `<i class="x">${extra}</i>` : ''}`;
  c.classList.add('go'); if (oops) { c.classList.add('oops'); const gen = c.dataset.gen; setTimeout(() => { if (c.dataset.gen === gen) c.classList.add('out'); }, 2600); }   /* (R6: a WIPEOUT!/TOO SLOW! card fades by itself: no points follow it) */ else if (streak >= 9) c.classList.add('lv9'); else if (streak >= 6) c.classList.add('lv6'); else if (streak >= 3) c.classList.add('lv3');  const nb = c.querySelector('b'); if (nb && document.body.classList.contains('hpui')) trickName(nb, name, streak, oops); }
// on landing: the trick's points count up over Foxino, then fly into the total at the top, which ticks up and bumps
async function scoreFly(E, pts, at) { void at; if (!(pts > 0)) return; while (S.fall > 0) await new Promise((r) => setTimeout(r, 120));   /* (no score while he is down in a crash) */
  // (2026-11-30, Michal: "show ONLY the total score. No +points pop-ups": the total on the plaque ticks up and bumps, nothing flies)
  const from = S.pts, t2 = performance.now(), tick = 700; S.shown = from; const hbEl = document.getElementById('hudBig'); if (hbEl) { hbEl.classList.remove('bump'); void hbEl.offsetWidth; hbEl.classList.add('bump'); } try { E.sfx.star && E.sfx.star(); } catch (e) {}
  await new Promise((res) => { const f = () => { const k = Math.min(1, (performance.now() - t2) / tick); S.shown = from + pts * k; if (k < 1) requestAnimationFrame(f); else res(); }; requestAnimationFrame(f); }); S.shown = null; }
const AIRS = { air: 1, kair: 1, bair: 1 };   // (the three kinds of air: pipe, kicker, big air)
const kickH = (K, z) => K.lip * Math.pow(Math.max(0, Math.min(1, (z - K.s) / K.len)), 1.7);
// (Sky Peaks 2) where a kicker's ride ends (the fixed landing, or the end of the roof he lands on), the roof strip's height under him, and the solid
// height over the plane at z of any jump (ramp, table, back, roof, cabin: for the camera)
const FIN = (o) => o.ph === 'end' || o.ph === 'stop';   // (over the finish line)
const houses = () => (HP2 && S.hpC && S.hpC.houses) || [], roofAt = (z) => houses().find((B) => z >= B.z0 && z <= B.z1);
const roofH = (z) => { const B = roofAt(z); if (!B) return 0; const L = B.strip.line, n = L.length - 1, u = (z - B.z0) / (B.z1 - B.z0) * n, i = Math.min(n - 1, Math.floor(u)); return L[i][1] + (L[i + 1][1] - L[i][1]) * (u - i); };
const kEnd = (K) => K.D ? (K.onto ? houses().find((B) => B.id === K.onto).z1 : K.s + K.len + Math.max(K.D, 0.35 + (K.table || 0) + K.back) + 3) : K.s + K.len + (K.table || 0) + K.back + K.T * 11 + 2;
const featH = (z) => { let h = roofH(z); for (const K of [...KICKS, BIG]) { if (!K.len) continue; const e = K.s + K.len; if (z >= K.s && z < e) h = Math.max(h, kickH(K, z)); else if (z >= e && z < e + 0.35 + (K.table || 0)) h = Math.max(h, K.lip); else if (z >= e + 0.35 + (K.table || 0) && z < e + 0.35 + (K.table || 0) + K.back) h = Math.max(h, K.lip * (1 - (z - e - 0.35 - (K.table || 0)) / K.back)); if (K.cabin && z > K.cabin.z0 - 1 && z < K.cabin.z1 + 1) h = Math.max(h, K.cabin.top); } return h; };
const kickSlope = (K, z) => { const zz = Math.max(0, Math.min(1, (z - K.s) / K.len)); return K.lip * 1.7 * Math.pow(zz, 0.7) / K.len; };
// a kicker made in code: the curved ramp up to the lip, a short table, the back down to the snow; a blue line on the lip
function makeKicker(THREE, K, mat, lipMat, sideMat) {
  const prof = [], n = 12; for (let i = 0; i <= n; i++) prof.push([K.len * i / n, K.lip * Math.pow(i / n, 1.7)]); prof.push([K.len + 0.35 + (K.table || 0), K.lip]); prof.push([K.len + 0.35 + (K.table || 0) + K.back, 0]);
  const hw = K.w / 2, Y = (z, h) => -(K.s + z) * S.SL + h, Z = (z) => K.s + z, pos = [], side = [], kx = K.x || 0;
  const quad = (a, b, c, d, o = pos) => o.push(...a, ...b, ...c, ...a, ...c, ...d);
  for (let i = 0; i < prof.length - 1; i++) { const [z0, h0] = prof[i], [z1, h1] = prof[i + 1];
    quad([kx - hw, Y(z0, h0) + 0.02, Z(z0)], [kx + hw, Y(z0, h0) + 0.02, Z(z0)], [kx + hw, Y(z1, h1) + 0.02, Z(z1)], [kx - hw, Y(z1, h1) + 0.02, Z(z1)]);
    for (const x of [kx - hw, kx + hw]) quad([x, Y(z0, -0.3), Z(z0)], [x, Y(z0, h0) + 0.02, Z(z0)], [x, Y(z1, h1) + 0.02, Z(z1)], [x, Y(z1, -0.3), Z(z1)], side); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = true;
  const g2 = new THREE.BufferGeometry(); g2.setAttribute('position', new THREE.Float32BufferAttribute(side, 3)); g2.computeVertexNormals(); const sm = new THREE.Mesh(g2, sideMat); sm.receiveShadow = true;   // (the sides a pale blue: the kicker reads against the snow)
  const lipB = new THREE.Mesh(new THREE.BoxGeometry(K.w + 0.04, 0.09, 0.36), lipMat); lipB.position.set(kx, Y(K.len + 0.17, K.lip) + 0.06, Z(K.len + 0.17));
  const grp = new THREE.Group(); grp.add(m, sm, lipB);
  // (2026-11-25) the sponsor on both sides of the kicker (a parody brand: see sponsorTex)
  if (K.spon) { const tex = sponsorTex(THREE, K.spon), L = Math.min(K.len + (K.table || 0), 9), h = Math.max(0.55, Math.min(2.2, K.lip * 0.62)), dm = new THREE.MeshBasicMaterial({ map: tex, transparent: true, polygonOffset: true, polygonOffsetFactor: -2 });
    for (const sd of [-1, 1]) { const zc = K.s + K.len * 0.55 + (K.table || 0) * 0.5, hz = Math.min(K.lip, kickH(K, zc) || K.lip), d = new THREE.Mesh(new THREE.PlaneGeometry(L * 0.8, Math.min(h, hz * 0.8 + 0.25)), dm);
      d.position.set(kx + sd * (hw + 0.02), -zc * S.SL + Math.max(0.3, hz * 0.45), zc); d.rotation.set(0, sd > 0 ? Math.PI / 2 : -Math.PI / 2, 0); d.rotateX(sd > 0 ? -Math.atan(S.SL) : Math.atan(S.SL)); grp.add(d); } }
  return grp;
}
// the rails: a candy-cane bar on three posts, a wide purple box, a rainbow rail (an arch)
function makeRail(THREE, R) {
  const g = new THREE.Group(), postM = new THREE.MeshStandardMaterial({ color: 0x5b5f8c, roughness: 0.6 }), N = R.arch ? 14 : 1, pt = (z) => new THREE.Vector3(R.x || 0, -z * S.SL + railH(R, z), z);
  if (R.look === 'ice') {   // (S6) the ICE LEDGE in the ice cave: a long glassy block of glacier ice on an ice base
    const len = Math.hypot(R.b - R.a, (R.b - R.a) * S.SL), im = new THREE.MeshStandardMaterial({ color: 0xa8e4ff, roughness: 0.1, metalness: 0.15, emissive: 0x2a7fd0, emissiveIntensity: 0.7, flatShading: true }), A = pt(R.a), B = pt(R.b);
    const top = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.22, len), im); top.position.copy(A).lerp(B, 0.5).add(new THREE.Vector3(0, -0.11, 0)); top.rotation.x = Math.atan(S.SL); top.castShadow = true; g.add(top);
    const base = new THREE.Mesh(new THREE.BoxGeometry(1.3, R.h, len * 0.96), new THREE.MeshStandardMaterial({ color: 0x5fb6ee, roughness: 0.2, emissive: 0x1d5aa8, emissiveIntensity: 0.6, flatShading: true })); base.position.copy(A).lerp(B, 0.5).add(new THREE.Vector3(0, -0.22 - R.h / 2 + 0.02, 0)); base.rotation.x = Math.atan(S.SL); g.add(base);
    return g; }
  if (R.look === 'box') {   // a wide low box: a purple top with a yellow edge
    const len = Math.hypot(R.b - R.a, (R.b - R.a) * S.SL), box = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.16, len), [0x2a2f5c, 0x2a2f5c, 0x8b55e8, 0x2a2f5c, 0xffc23a, 0xffc23a].map((c) => new THREE.MeshStandardMaterial({ color: c, roughness: 0.5 })));
    const A = pt(R.a), B = pt(R.b); box.position.copy(A).lerp(B, 0.5).add(new THREE.Vector3(0, -0.08, 0)); box.rotation.x = Math.atan(S.SL); box.castShadow = true; g.add(box);
    for (const f of [0.1, 0.5, 0.9]) { const p = A.clone().lerp(B, f), post = new THREE.Mesh(new THREE.BoxGeometry(0.5, R.h, 0.18), postM); post.position.set(p.x, p.y - R.h / 2 - 0.1, p.z); g.add(post); }
    return g; }
  const cv = document.createElement('canvas'); cv.width = 16; cv.height = 64; const x = cv.getContext('2d');
  if (R.look === 'rainbow') { ['#e8304a', '#ff9f1c', '#ffd23f', '#2fbf6a', '#36b5e0', '#8b55e8'].forEach((c, i) => { x.fillStyle = c; x.fillRect(0, i * 64 / 6, 16, 64 / 6 + 1); }); }
  else { x.fillStyle = '#fff'; x.fillRect(0, 0, 16, 64); x.fillStyle = '#e8304a'; x.fillRect(0, 0, 16, 32); }
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping;
  const mat = new THREE.MeshStandardMaterial({ map: tx, roughness: 0.35, metalness: 0.2 });
  for (let i = 0; i < N; i++) { const A = pt(R.a + (R.b - R.a) * i / N), B = pt(R.a + (R.b - R.a) * (i + 1) / N), len = A.distanceTo(B), t2 = tx.clone(); t2.repeat.set(1, len / 0.5); t2.needsUpdate = true;
    const bar = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, len + 0.02, 8, 1), R.look === 'rainbow' ? mat : new THREE.MeshStandardMaterial({ map: t2, roughness: 0.35, metalness: 0.2 }));
    bar.position.copy(A).lerp(B, 0.5); bar.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), B.clone().sub(A).normalize()); bar.castShadow = true; g.add(bar); }
  for (const f of R.arch ? [0.03, 0.3, 0.5, 0.7, 0.97] : [0.04, 0.5, 0.96]) { const z = R.a + (R.b - R.a) * f, p = pt(z), hh = railH(R, z) + 0.3, post = new THREE.Mesh(new THREE.BoxGeometry(0.1, hh, 0.1), postM); post.position.set(p.x, p.y - hh / 2, p.z); g.add(post); }
  return g;
}
// (2026-11-25, the user: "add the blue lines like in a real snow park") blue dye on the snow: dashed edges down the open slope, lines framing
// every kicker and rail, a line at each take-off approach and landing, along the pipe's flat bottom; one mesh
function makeBlueLines(THREE) {
  const pos = [], q = (x0, z0, x1, z1, w) => { x0 += X(z0); x1 += X(z1); const dx = x1 - x0, dz = z1 - z0, L = Math.hypot(dx, dz) || 1, nx = -dz / L * w / 2, nz = dx / L * w / 2, Y = (x, z) => gY(x, z) + 0.035;
    const a = [x0 + nx, Y(x0 + nx, z0 + nz), z0 + nz], b = [x1 + nx, Y(x1 + nx, z1 + nz), z1 + nz], c = [x1 - nx, Y(x1 - nx, z1 - nz), z1 - nz], d = [x0 - nx, Y(x0 - nx, z0 - nz), z0 - nz]; pos.push(...a, ...b, ...c, ...a, ...c, ...d); };
  for (const [a, b] of [[-4, PIPE_A - 4], [PIPE_B + 4, STOP_Z + 4]]) for (const sd of [-1, 1]) for (let z = a; z < b; z += 5) if (!inGap(z) && !(S.forest && z > S.forest.zA - 8)) q(sd * 9.5 * pk(z), z, sd * 9.5 * pk(z + 2.6), z + 2.6, 0.2);   // (the dashed edges)
  for (const K of [...KICKS, BIG].filter((K) => !K.look)) { const hw = K.w / 2 + 0.35, e = K.s + K.len + 0.35 + (K.table || 0) + K.back, land = K.s + K.len + K.T * (K === BIG ? 15 : 8.5);
    q(-hw - 0.6, K.s - 3, hw + 0.6, K.s - 3, 0.28); for (const sd of [-1, 1]) q(sd * hw, K.s - 3, sd * hw, e, 0.2);   // (the approach line, the kicker framed)
    q(-hw - 1.2, land - 2, hw + 1.2, land - 2, 0.3); q(-hw - 1.2, land + 2, hw + 1.2, land + 2, 0.3); }   // (the landing zone)
  for (const R of RAILS.filter((R) => R.look !== 'log')) { q(-1.6, R.a - 3, 1.6, R.a - 3, 0.26); for (const sd of [-1, 1]) q(sd * 0.9, R.a - 3, sd * 0.9, R.a, 0.16); }
  for (const sd of [-1, 1]) q(sd * S.FLAT, PIPE_A + 1, sd * S.FLAT, PIPE_B - 1, 0.22);   // (the pipe's flat bottom edges)
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: 0x2b6be8, transparent: true, opacity: 0.85, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3 })); m.renderOrder = 1; return m;
}
// (2026-11-25, the user: "add sponsors that imitate real companies ... Red Fox (Red Bull), The Fox Face (The North Face)") our own PARODY brands,
// drawn here: their own fox logos, colours and lettering (nothing copied from the real brands)
const SPONSOR = {};
function sponsorTex(THREE, kind) { if (SPONSOR[kind]) return SPONSOR[kind];
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  const fox = (x, y, r, col, face) => { g.fillStyle = col; g.beginPath(); g.moveTo(x - r, y - r * 0.2); g.lineTo(x - r * 0.75, y - r * 1.15); g.lineTo(x - r * 0.25, y - r * 0.55); g.lineTo(x + r * 0.25, y - r * 0.55); g.lineTo(x + r * 0.75, y - r * 1.15); g.lineTo(x + r, y - r * 0.2); g.lineTo(x, y + r * 0.95); g.closePath(); g.fill();
    g.fillStyle = face; g.beginPath(); g.moveTo(x - r * 0.55, y + r * 0.05); g.lineTo(x, y + r * 0.8); g.lineTo(x + r * 0.55, y + r * 0.05); g.lineTo(x, y + r * 0.3); g.closePath(); g.fill(); g.beginPath(); g.arc(x, y + r * 0.72, r * 0.1, 0, 7); g.fillStyle = '#1b1b2a'; g.fill(); };
  const round = (x, y, w, h, r, col) => { g.fillStyle = col; g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.fill(); };
  if (kind === 'red') {   // RED FOX: a cream card, an orange fox head, navy lettering, "GIVES YOU SPEED!"
    round(6, 6, 500, 244, 34, '#fff6e6'); round(6, 196, 500, 54, 0, '#ff5a1f'); fox(110, 104, 70, '#ff5a1f', '#fff6e6');
    g.fillStyle = '#16205a'; g.font = '900 italic 84px "Lilita One", "Arial Black", sans-serif'; g.textBaseline = 'middle'; g.fillText('RED', 200, 72); g.fillText('FOX', 200, 148);
    g.fillStyle = '#fff6e6'; g.font = '800 30px "Lilita One", "Arial Black", sans-serif'; g.textAlign = 'center'; g.fillText('GIVES YOU SPEED!', 256, 224); }
  else {   // THE FOX FACE: a dark teal card, a white fox face in a rounded square, white lettering, "NEVER STOP RIDING"
    round(6, 6, 500, 244, 30, '#0f3d44'); round(28, 40, 150, 150, 28, '#ffffff'); fox(103, 112, 52, '#ff8a2a', '#ffffff');
    g.fillStyle = '#ffffff'; g.textBaseline = 'middle'; g.font = '800 40px "Lilita One", "Arial Black", sans-serif'; g.fillText('THE', 200, 66); g.font = '900 64px "Lilita One", "Arial Black", sans-serif'; g.fillText('FOX FACE', 196, 124);
    g.fillStyle = '#7fe0d4'; g.font = '800 24px "Lilita One", "Arial Black", sans-serif'; g.fillText('NEVER STOP RIDING', 200, 182); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return (SPONSOR[kind] = t); }
// a sponsor board standing in the snow beside the course, facing the riders coming down
function makeBoard(THREE, kind, x, z) { const rx = x; x = X(z) + rx; const grp = new THREE.Group(), y0 = gY(x, z), post = new THREE.MeshStandardMaterial({ color: 0x2a2f5c, roughness: 0.6 });
  const b = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.6), new THREE.MeshStandardMaterial({ map: sponsorTex(THREE, kind), roughness: 0.6 })); b.position.set(x, y0 + 1.35, z); b.rotation.y = Math.PI + (rx > 0 ? 0.35 : -0.35); grp.add(b);
  for (const sd of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.12, 1.5, 0.12), post); p.position.set(x + sd * 1.4 * Math.cos(b.rotation.y), y0 + 0.7, z - sd * 1.4 * Math.sin(b.rotation.y)); grp.add(p); }
  grp.userData.board = { kind, x, y0, z, ry: b.rotation.y }; (S.boards || (S.boards = [])).push(grp); return grp; }
// (2026-11-25, the user: "surrounded by deep forest") rows and rows of low-poly firs (two stacked 6-sided cones, 12 triangles), dark at the
// bottom and snowy at the top, in 50 m chunks (so the ones behind the camera are skipped) all down both sides of the course
// (round D, Michal: "smooth, not low poly") the deep forest: painted snowy firs on crossed quads (4 triangles each, lit like the snow around them)
// instead of faceted 24-triangle cones: softer, rounder silhouettes with snow on every tier, and ~9k fewer triangles in view
let FIR_TEX = null;
function firTex(THREE) { if (FIR_TEX) return FIR_TEX; const c = document.createElement('canvas'); c.width = 256; c.height = 512; const g = c.getContext('2d'); g.fillStyle = '#4a3324'; g.fillRect(118, 430, 20, 82);
  for (let i = 0; i < 6; i++) { const y = 40 + i * 68, w = 34 + i * 17; g.fillStyle = ['#1f4a3c', '#24543f', '#1c4436'][i % 3]; g.beginPath(); g.moveTo(128, y - 42); g.quadraticCurveTo(128 - w * 0.5, y + 10, 128 - w, y + 52); g.quadraticCurveTo(128, y + 62, 128 + w, y + 52); g.quadraticCurveTo(128 + w * 0.5, y + 10, 128, y - 42); g.fill();
    g.fillStyle = '#eef3ff'; g.beginPath(); g.moveTo(128, y - 42); g.quadraticCurveTo(128 - w * 0.4, y + 2, 128 - w * 0.62, y + 22); g.quadraticCurveTo(128 - w * 0.2, y + 14, 128, y + 26); g.quadraticCurveTo(128 + w * 0.2, y + 14, 128 + w * 0.62, y + 22); g.quadraticCurveTo(128 + w * 0.4, y + 2, 128, y - 42); g.fill(); }
  const t = FIR_TEX = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
function makeForest(THREE, rnd) {
  const q1 = new THREE.PlaneGeometry(3.4, 5.8), q2 = q1.clone().rotateY(Math.PI / 2), geo = new THREE.BufferGeometry(), pa = [...q1.attributes.position.array, ...q2.attributes.position.array], ua = [...q1.attributes.uv.array, ...q2.attributes.uv.array];
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pa, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(ua, 2)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(new Array(pa.length / 3).fill(0).flatMap(() => [0, 1, 0]), 3)); geo.setIndex([0, 2, 1, 2, 3, 1, 4, 6, 5, 6, 7, 5]); geo.translate(0, 2.75, 0);
  const mat = S.forestMat = new THREE.MeshStandardMaterial({ map: firTex(THREE), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.95, color: 0xd6dcf0 }), grp = new THREE.Group(), m4 = new THREE.Matrix4(), q = new THREE.Quaternion(), sc = new THREE.Vector3(), ps = new THREE.Vector3(), Y = new THREE.Vector3(0, 1, 0);
  const FO = S.forest, inF = (z) => !!FO && z > FO.zA - 8 && z < FO.zB + 6; S.forestItems = []; S.forestGrp = grp;   // (2026-12-01: the Tripo side forest takes these places)
  for (let z0 = -90; z0 < COURSE_END + 90; z0 += 50) { const items = [];
    for (let z = z0; z < z0 + 50; z += inF(z) ? 2.3 : 3.1) for (const sd of [-1, 1]) { if (inF(z)) {   // (S5: the forest path: trees close on both sides, deep behind; none on the river)
        if (!inRiver(z, 1.2)) for (const [x0, span, p, s0, sr] of [[7, 3, 1, 0.8, 0.45], [10.5, 5, 1, 0.9, 0.7], [15.5, 8, 0.9, 0.9, 0.9], [23.5, 14, 0.8, 0.9, 0.9], [37.5, 22, 0.6, 0.9, 0.9]]) if (rnd() < p) { const zz = z + rnd() * 2.3, x = X(zz) + sd * (x0 + rnd() * span), s = s0 + rnd() * sr; items.push([x, gY(x, zz) - 0.2, zz, s, rnd() * 6.28]); }
        continue; }
      const near = (z > PIPE_A - 3 && z < PIPE_B + 3 ? W() + DECK + 8 : 21);
      for (const [x0, span, p] of [[near, 10, 1], [near + 10, 14, 0.75], [near + 24, 28, 0.4]]) if (rnd() < p * (S.wild ? 0.42 : 1)) { const zz0 = z + rnd() * 3.1, x = X(zz0) + sd * (x0 + rnd() * span), zz = zz0, s = 0.9 + rnd() * 0.9; if (inRiver(zz, 1.2)) continue; items.push([x, gY(x, zz) - 0.2, zz, s, rnd() * 6.28]); } }
    S.forestItems.push(...items); const im = new THREE.InstancedMesh(geo, mat, items.length); items.forEach(([x, y, z, s, r], i) => { m4.compose(ps.set(x, y, z), q.setFromAxisAngle(Y, r), S.wild ? sc.set(s * 0.7, s * (0.9 + (i % 5) * 0.08) * 1.5, s * 0.7) : sc.set(s, s * (0.9 + (i % 5) * 0.08), s));   /* (S6: Alaska: sparse, tall, narrow spruce) */ im.setMatrixAt(i, m4); });
    im.computeBoundingSphere(); im.receiveShadow = false; im.castShadow = false; im.userData.noCast = true; grp.add(im); }
  return grp;
}
// the open slope: flat down the course (|x| < 14), rolling gently up into snowy hills beside it
// (S5) in Norway's forest the open slope narrows to a path (flat ~5.6 m either side, snowy banks up into the trees); the frozen river cuts a channel across
const fz = (z) => { const F = S.forest; return F ? ss5((z - (F.zA - 14)) / 12) * (1 - ss5((z - (F.zB + 4)) / 12)) : 0; };
const riverDip = (z) => { const R = S.river; return R ? 1.9 * ss5((z - (R.a - 1.6)) / 1.6) * (1 - ss5((z - R.b) / 1.6)) : 0; };
const inRiver = (z, m = 0) => !!S.river && z > S.river.a - 1.6 - m && z < S.river.b + 1.6 + m;
function gY(x, z) { const lx = x - X(z), ax = Math.abs(lx), f = fz(z), fw = 14 - 8.4 * f, k = Math.max(0, Math.min(1, (ax - fw) / 12)), bk = f ? f * 1.1 * Math.pow(Math.max(0, Math.min(1, (ax - fw) / 3)), 2) : 0; return -z * S.SL + tab(PV, z) + (S.cave ? CV(z) * caveMask(ax, z, Math.sign(lx) || 1) : 0) - Math.sign(lx) * Math.min(ax, 16) * Math.tan(bankAt(z)) + k * k * (3 - 2 * k) * ((ax - fw) * 0.16 + Math.sin(x * 0.13 + z * 0.07) * 0.9 + Math.sin(x * 0.05 - z * 0.11) * 1.3) * (S.wild ? 2.3 : 1) + bk - (S.river ? riverDip(z) : 0); }   // (R3: along the route: its swing X, its rolls V, banked a little in the turns)
function gridMesh(THREE, xs, zs, f, mat, xo = () => 0, wx = null, gapMid = false) {   // (wx(x, z): an x offset reshaped per row: the thinner parts; gapMid: no quad across x = 0)
  const pos = [], idx = []; for (const z of zs) { const o = xo(z); for (const x0 of xs) { const x = wx ? wx(x0, z) : x0; pos.push(o + x, f(o + x, z), z); } }
  for (let j = 0; j < zs.length - 1; j++) for (let i = 0; i < xs.length - 1; i++) { if (gapMid && xs[i] < 0 && xs[i + 1] > 0) continue; const a = j * xs.length + i, b = a + 1, c = a + xs.length, d = c + 1; idx.push(a, c, b, b, c, d); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setIndex(idx); g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat); m.receiveShadow = true; return m;
}
// (N13: "the gully bank reads as a big flat white wall") the gully's banks get snow-slope shading: the steeper the face, the cooler and a little
// darker (blue-grey in the hollows, bright on the tops), so the banks read as snowy slopes; the same snow shader (sparkle, grain) on top
const SLOPE_M = new Map();
function slopeTint(THREE, mesh) {
  const g = mesh.geometry, n = g.attributes.normal, P = g.attributes.position, col = []; for (let i = 0; i < n.count; i++) { const ny = Math.max(0, Math.min(1, n.getY(i))), k = Math.pow(1 - ny, 0.8), x = P.getX(i), z = P.getZ(i), dp = Math.max(0, Math.min(1, (gYU(x, z) - P.getY(i)) / 8)),
    drift = 0.94 + 0.06 * Math.sin(x * 0.37 + z * 0.21) * Math.sin(z * 0.43 - x * 0.19), v = (1 - 0.3 * k) * (1 - 0.3 * dp) * drift; col.push(v * (1 - 0.06 * k - 0.12 * dp), v * (1 - 0.02 * k - 0.05 * dp), v); }   // (the deeper in the trench, the darker and bluer: the light falls off down into the gully)
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); let m = SLOPE_M.get(mesh.material);
  if (!m) { const src = mesh.material; m = src.clone(); m.vertexColors = true; m.onBeforeCompile = src.onBeforeCompile; m.customProgramCacheKey = () => 'slope-' + (src.customProgramCacheKey ? src.customProgramCacheKey() : src.uuid); SLOPE_M.set(src, m); }
  mesh.material = m; return mesh;
}
function makeGround(THREE, snowM, pisteM) {   // (R3: in 50 m pieces that follow the route; the far pieces are not drawn)
  const side = [14, 17, 21, 26, 32, 40, 50, 62, 78, 98, 124], xs = [...side.map((x) => -x).reverse(), ...side], grp = new THREE.Group(), mid = [-11, -8, -5.5, -3, 0, 3, 5.5, 8, 11], xsF = [...side.map((x) => -x).reverse(), ...mid, ...side];
  for (let z0 = -100; z0 < COURSE_END + 130; z0 += 50) { const zs = []; for (let z = z0; z <= z0 + 50; z += 2.5) zs.push(z);
    const R = S.river, F = S.forest, inF = F && z0 + 50 > F.zA - 30 && z0 < F.zB + 22;   // (S5: the forest's banks and the river's channel need the extra rows)
    if (R) { for (const q of [R.a - 1.6, R.a - 0.8, R.a, R.b, R.b + 0.8, R.b + 1.6]) if (q > z0 && q < z0 + 50) zs.push(q); zs.sort((a, b) => a - b); }
    const C = S.cave, inC = C && z0 + 50 > C.m1 - 40 && z0 < C.m2 + 40;   // (W2: the trench down to the cave and up from it)
    if (C) { for (const q of [C.m1, C.m2]) if (q > z0 && q < z0 + 50) zs.push(q); if (inC) for (let q = z0 + 1.25; q < z0 + 50; q += 2.5) if ((q > C.m1 - 34 && q < C.m1) || (q > C.m2 && q < C.m2 + 34)) zs.push(q);   /* (only along the gully's banks) */ zs.sort((a, b) => a - b); }
    // (2026-12-07, the class board's 20-rider check: the riders sank 0.3–0.5 m into the snow in the turns) the snow has no quad across the piste (its
    // triangles, 28 m wide, bulged up through the piste where the bank twists); in the forest it runs under the piste 0.25 m lower than its own slope
    const underP = (x, z) => gY(x, z) - 0.25 * (1 - ss5((Math.abs(x - X(z)) - 11) / 3));
    if (!inC) grp.add(slopeTint(THREE, gridMesh(THREE, inF ? xsF : xs, zs, inF ? underP : gY, snowM, X, inF ? null : (x, z) => Math.sign(x) * (Math.abs(x) - 14 + 14 * pk(z)), !inF)));   /* (round D: soft drifts and slope shading on all the snow, not only the gully) */
    else { const sC = [14, 15.3, 16.6, 18, 19.5, 21, 26, 32, 40, 50, 62, 78, 98, 124], fC = (x, z) => (z > C.m1 + 0.01 && z < C.m2 - 0.01 ? gYU(x, z) : gY(x, z));
      grp.add(slopeTint(THREE, gridMesh(THREE, sC.map((x) => -x).reverse(), zs, fC, snowM, X)), slopeTint(THREE, gridMesh(THREE, sC, zs, fC, snowM, X)));   // (W2: the slopes either side, whole; the gully's upper banks)
    }   // (the middle is the piste's: no second layer under it)   // (the middle follows the trench down; none over the cave: its roof is makeIceCave's)
    const pxs = inF ? [-14, ...mid, 14] : inC ? [-14, -12.6, -11.3, -10, -CHW, -6, -3, 0, 3, 6, CHW, 10, 11.3, 12.6, 14] : [-14, -7, 0, 7, 14];
    const runs = C ? [zs.filter((z) => z <= C.m1 + 1e-6), zs.filter((z) => z >= C.m2 - 1e-6)] : [zs];   // (none over the cave: its roof is the snow cap)
    for (const r of runs) if (r.length > 1) { const pm = gridMesh(THREE, pxs, r, (x, z) => gY(x, z) + 0.02, pisteM, X, inF || inC ? null : (x, z) => x * pk(z)); grp.add(slopeTint(THREE, pm)); } }   // (the groomed course: piste lines)
  return grp;
}
// the halfpipe, built standing on the slope from PIPE_A to PIPE_B: the curved walls, the vertical bit, the decks, the outer walls, both ends closed
function makePipe(THREE, mat) {
  const prof = []; for (let i = 0; i <= 10; i++) { const x = S.FLAT + S.R * i / 10; prof.push([x, pipeY(x)]); }
  const top = S.R + S.WALLV; prof.push([W(), top]); prof.push([W() + DECK, top]); prof.push([W() + DECK, -0.6]);
  const pos = [], quad = (a, b, c, d) => pos.push(...a, ...b, ...c, ...a, ...c, ...d);
  for (const sd of [1, -1]) for (let z0 = PIPE_A; z0 < PIPE_B; z0 += 8) { const z1 = Math.min(PIPE_B, z0 + 8);
    for (let i = 0; i < prof.length - 1; i++) { const [x0, h0] = prof[i], [x1, h1] = prof[i + 1], Y = (z, h) => -z * S.SL + h;
      const o = S.pipeX || 0; quad([o + sd * x0, Y(z0, h0), z0], [o + sd * x1, Y(z0, h1), z0], [o + sd * x1, Y(z1, h1), z1], [o + sd * x0, Y(z1, h0), z1]); } }
  // the two ends: each side's cross-section filled down to the snow
  for (const z of [PIPE_A, PIPE_B]) for (const sd of [1, -1]) for (let i = 0; i < prof.length - 1; i++) { const [x0, h0] = prof[i], [x1, h1] = prof[i + 1], b = -z * S.SL - 0.6;
    const o = S.pipeX || 0; quad([o + sd * x0, -z * S.SL + h0, z], [o + sd * x1, -z * S.SL + h1, z], [o + sd * x1, b, z], [o + sd * x0, b, z]); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
  const m = new THREE.Mesh(g, mat); m.receiveShadow = true; m.castShadow = false; m.userData.noCast = true;   // (2026-11-25: its own shadow cost ~10k triangles a frame in the shadow pass; it still takes the others')
  // the blue coping along both lips
  const grp = new THREE.Group(); grp.add(m); const cop = new THREE.MeshStandardMaterial({ color: 0x36b5e0, roughness: 0.45, emissive: 0x0d3a52 }), len = (PIPE_B - PIPE_A) / Math.cos(Math.atan(S.SL));
  for (const sd of [1, -1]) { const c = new THREE.Mesh(new THREE.BoxGeometry(0.28, 0.14, len), cop); const zm = (PIPE_A + PIPE_B) / 2; c.position.set((S.pipeX || 0) + sd * (W() + 0.1), -zm * S.SL + top + 0.05, zm); c.rotation.x = Math.atan(S.SL); grp.add(c); }
  return grp;
}
// (S5) Norway's natural jumps: the same kicker shape (the same air) dressed as nature: a ROCK DROP (rock sides, snowy boulders at the lip), a WIND LIP
// (all snow, a curled lip), a LOG KICKER (a snow ramp up to a log lying across), THE CORNICE (the big air as a huge snow lip between snowy rocks)
function makeNatural(THREE, K, M) {
  const big = K === BIG, icy = K.look === 'icelip', grp = makeKicker(THREE, K, icy ? M.ice : M.snow, icy ? M.ice : M.snow, K.look === 'rock' ? M.rock : icy ? M.ice : M.snowSide), kx = K.x || 0, hw = K.w / 2, zl = K.s + K.len, yl = -zl * S.SL + K.lip;
  const add = (geo, mat, x, y, z, sx, sy, sz, rx = 0, ry = 0, rz = 0) => { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); m.scale.set(sx, sy, sz); m.rotation.set(rx, ry, rz); m.castShadow = true; m.receiveShadow = true; grp.add(m); return m; };
  const ico = M.ico || (M.ico = new THREE.IcosahedronGeometry(1, 0)), cyl = M.cyl || (M.cyl = new THREE.CylinderGeometry(1, 1, 1, 9, 1));
  if (K.look === 'rock' || big || K.look === 'cornice') for (const sd of [-1, 1]) { const s = big ? 2.4 : 1.15, x = kx + sd * (hw + s * 0.75), z = zl - s * 0.3, y0 = -z * S.SL;
    add(ico, M.rock, x, y0 + s * 0.45, z, s * 1.1, s * 0.95, s, 0, sd, 0); add(ico, M.snow, x, y0 + s * 1.12, z, s * 0.92, s * 0.3, s * 0.82, 0, sd + 0.3, 0);
    add(ico, M.rock, x + sd * s * 1.1, y0 + s * 0.25, z - s * 1.6, s * 0.7, s * 0.6, s * 0.75, 0, sd * 2, 0); }
  if (K.look === 'rock') add(ico, M.rock, kx, yl - 0.75, zl + 0.75, hw * 0.9, 0.7, 0.7, 0, 0.4, 0);   // (the rock face under the lip)
  if (K.look === 'wind' || big || K.look === 'cornice') { const r = big ? 0.55 : K.look === 'cornice' ? 0.45 : 0.32; add(cyl, M.snow, kx, yl - r, zl + r * 0.4, r, K.w + 0.3, r * 1.25, 0, 0, Math.PI / 2); }   // (the curled lip)
  if (K.look === 'cornice' && !big) add(ico, M.snow, kx, yl - 0.25, zl + 0.6, hw * 0.95, 0.38, 0.9, 0, 0, 0);   // (S6: the cornice's overhanging snow)
  if (K.look === 'pillow') { const pg = M.pil || (M.pil = new THREE.IcosahedronGeometry(1, 1)); for (const sd of [-1, 1]) for (const [dz, s] of [[-5, 1.1], [-1.5, 1.4], [1.5, 1.25], [K.len + 2.5, 1.0]]) { const z = K.s + dz; add(pg, M.snow, kx + sd * (hw + s * 0.95), -z * S.SL + s * 0.25, z, s * 1.25, s * 0.7, s * 1.3, 0, sd, 0); } }   // (S6: round snow pillows either side)
  if (K.look === 'spine') { const P = [];   // (S6: sharp snow spines running down either side: a triangular ridge, its crest following the slope)
    for (const sd of [-1, 1]) { const x0 = kx + sd * (hw + 1.7), za = K.s - 9, zb = K.s + K.len + 3, hh = 1.9, ww = 1.6, y = (z) => -z * S.SL - 0.2, A = [x0 - ww, y(za), za], B = [x0 + ww, y(za), za], Ct = [x0, y(za) + hh * 0.4, za], A2 = [x0 - ww, y(zb), zb], B2 = [x0 + ww, y(zb), zb], C2 = [x0, y(zb) + hh * 0.4, zb], Cm = [x0, y((za + zb) / 2) + hh, (za + zb) / 2];
      P.push(...A, ...Ct, ...Cm, ...Ct, ...B, ...Cm, ...A, ...Cm, ...A2, ...Cm, ...C2, ...A2, ...B, ...B2, ...Cm, ...Cm, ...B2, ...C2); }
    const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); geo.computeVertexNormals(); const m = new THREE.Mesh(geo, M.snowSide); m.receiveShadow = true; m.castShadow = true; grp.add(m); }
  if (icy) for (const sd of [-1, 1]) add(ico, M.ice, kx + sd * (hw + 0.7), -(zl - 0.5) * S.SL + 0.5, zl - 0.5, 0.8, 1.1, 0.9, 0, sd, 0);   // (S6: blocks of ice at the lip)
  if (K.look === 'log') { add(cyl, M.bark, kx, yl - 0.3, zl + 0.12, 0.32, K.w + 1.4, 0.32, 0, 0, Math.PI / 2); add(cyl, M.snow, kx, yl + 0.02, zl + 0.12, 0.2, K.w + 0.9, 0.24, 0, 0, Math.PI / 2); }
  return grp;
}
// (S5) the FALLEN LOG over the frozen river: a long trunk lying down the hill (snow along its top, a root ball at the top end, broken branch stubs)
let LOGM = null;
function makeLog(THREE, R) {   // (S6: chunkier, a thick snow cap along the top, broken branch stubs sticking up, so it reads as a real fallen tree from behind)
  const M = LOGM || (LOGM = { bark: new THREE.MeshStandardMaterial({ color: 0x6b4426, roughness: 0.95, flatShading: true }), bark2: new THREE.MeshStandardMaterial({ color: 0x8a5a34, roughness: 0.95, flatShading: true }), root: new THREE.MeshStandardMaterial({ color: 0x4a2f1c, roughness: 1, flatShading: true }), snow: new THREE.MeshStandardMaterial({ color: 0xf4f7ff, roughness: 0.9, flatShading: true }) });
  const g = new THREE.Group(), r = 0.68, pt = (z) => new THREE.Vector3(R.x || 0, -z * S.SL + railH(R, z), z), A = pt(R.a - 1.6), B = pt(R.b + 1.6), len = A.distanceTo(B), dir = B.clone().sub(A).normalize(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  const up = new THREE.Vector3(0, 1, 0), C = A.clone().lerp(B, 0.5).addScaledVector(up, -0.72);   // (the log's axis: its snow cap's top is where the board slides)
  const log = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.86, r, len, 10, 1), M.bark); log.position.copy(C); log.quaternion.copy(q); log.castShadow = true; log.receiveShadow = true; g.add(log);
  const end = new THREE.Mesh(new THREE.CircleGeometry(r * 0.84, 10), M.bark2); end.position.copy(B).addScaledVector(up, -0.72).addScaledVector(dir, 0.01); end.lookAt(end.position.clone().add(dir)); g.add(end);   // (the broken end: paler wood)
  const cap = new THREE.Mesh(new THREE.CylinderGeometry(r * 0.78, r * 0.78, len * 0.94, 10, 1), M.snow); cap.position.copy(C).addScaledVector(up, r * 0.7); cap.quaternion.copy(q); cap.scale.set(1.08, 1, 0.42); cap.receiveShadow = true; g.add(cap);
  const rb = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), M.root); rb.position.copy(B).add(new THREE.Vector3(0.4, -0.95, 0.7)); rb.scale.set(1.5, 1.25, 0.6); rb.castShadow = true; g.add(rb);   // (the root ball at the far end: ahead of him, never filling the camera)
  for (const [dz, sx, sy, sz] of [[-0.4, 1.7, 1.0, 1.7], [0.9, 1.25, 0.65, 1.2]]) { const d = new THREE.Mesh(new THREE.IcosahedronGeometry(1, 0), M.snow); d.position.set(A.x + (dz > 0 ? 0.4 : -0.25), A.y - 0.75 + (dz > 0 ? 0.05 : 0.15), A.z + dz); d.scale.set(sx, sy, sz); d.receiveShadow = true; g.add(d); }   // (its top end buried in a snowdrift)
  for (const [f, sd, l, tilt] of [[0.22, 1, 1.5, 0.55], [0.47, -1, 1.2, 0.7], [0.7, 1, 1.0, 0.85], [0.86, -1, 1.35, 0.5]]) {   // (broken branch stubs out of the sides, angled up and out: visible from the game camera)
    const b = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.16, l, 6, 1), M.bark); b.position.copy(C.clone().lerp(C, 0)).copy(A.clone().lerp(B, f)).addScaledVector(up, -0.5).add(new THREE.Vector3(sd * (r * 0.9 + l * 0.5 * Math.sin(tilt)), l * 0.5 * Math.cos(tilt), 0)); b.rotation.z = -sd * tilt; b.castShadow = true; g.add(b);
    const sc = new THREE.Mesh(new THREE.IcosahedronGeometry(0.17, 0), M.snow); sc.position.copy(b.position).add(new THREE.Vector3(sd * l * 0.25 * Math.sin(tilt), l * 0.3 * Math.cos(tilt) + 0.08, 0)); sc.scale.set(1.2, 0.55, 1.2); g.add(sc); }
  return g;
}
// (S5) the frozen river: cracked blue ice down in its channel, right across the valley
function makeIce(THREE) {
  const R = S.river; if (!R) return null; const cv = document.createElement('canvas'); cv.width = cv.height = 256; const x = cv.getContext('2d');
  const gr = x.createLinearGradient(0, 0, 256, 256); gr.addColorStop(0, '#a6dcf6'); gr.addColorStop(0.5, '#62ade3'); gr.addColorStop(1, '#93d2f3'); x.fillStyle = gr; x.fillRect(0, 0, 256, 256);
  let sd = 11; const rn = () => ((sd = (sd * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < 16; i++) { const cx = rn() * 256, cy = rn() * 256, rr = 14 + rn() * 40, rg = x.createRadialGradient(cx, cy, 0, cx, cy, rr); rg.addColorStop(0, 'rgba(235,250,255,.38)'); rg.addColorStop(1, 'rgba(235,250,255,0)'); x.fillStyle = rg; x.fillRect(0, 0, 256, 256); }
  x.strokeStyle = 'rgba(255,255,255,.9)'; x.lineCap = 'round';
  const crack = (px, py, a, n, w) => { x.lineWidth = w; x.beginPath(); x.moveTo(px, py); for (let i = 0; i < n; i++) { a += (rn() - 0.5) * 1.1; px += Math.cos(a) * 9; py += Math.sin(a) * 9; x.lineTo(px, py); if (rn() < 0.18 && w > 0.8) { x.stroke(); crack(px, py, a + (rn() < 0.5 ? 1 : -1) * 0.9, 4 + rn() * 5, w * 0.6); x.lineWidth = w; x.beginPath(); x.moveTo(px, py); } } x.stroke(); };
  for (let i = 0; i < 7; i++) crack(rn() * 256, rn() * 256, rn() * 6.28, 9 + rn() * 10, 1.8);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; tx.wrapS = tx.wrapT = THREE.RepeatWrapping; tx.anisotropy = 4;
  const pos = [], uv = [], idx = [], xs = [], zs = [R.a - 0.9, R.a - 0.3, R.a + 1.5, (R.a + R.b) / 2, R.b - 1.5, R.b + 0.3, R.b + 0.9]; for (let v = -126; v <= 126; v += 6) xs.push(v);
  for (const z of zs) for (const v of xs) { const wx = X(z) + v; pos.push(wx, gY(wx, z) + 0.05, z); uv.push(wx / 9, z / 9); }
  for (let j = 0; j < zs.length - 1; j++) for (let i = 0; i < xs.length - 1; i++) { const a = j * xs.length + i, b = a + 1, c = a + xs.length, d = c + 1; idx.push(a, c, b, b, c, d); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); geo.setIndex(idx); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map: tx, roughness: 0.16, metalness: 0.08, emissive: 0x1b4f7a, emissiveIntensity: 0.55 })); m.receiveShadow = true; m.userData.noCast = true; return m;
}
// (S5) lanterns on posts along the forest path (taking turns left and right), so the narrow path reads at night
function makeLanterns(THREE) {
  const F = S.forest; if (!F) return null; const items = []; for (let z = F.zA - 2, i = 0; z < F.zB + 4; z += 13, i++) { if (inRiver(z, 1)) continue; const sd = i % 2 ? 1 : -1, x = X(z) + sd * 4.9; items.push([x, gY(x, z), z]); }
  const g = new THREE.Group(), m4 = new THREE.Matrix4(), parts = [[new THREE.BoxGeometry(0.14, 1.7, 0.14), new THREE.MeshStandardMaterial({ color: 0x3b2a1e, roughness: 0.9 }), 0.85], [new THREE.BoxGeometry(0.3, 0.34, 0.3), new THREE.MeshBasicMaterial({ color: 0xffc36a, toneMapped: false }), 1.85], [new THREE.ConeGeometry(0.3, 0.22, 4), new THREE.MeshStandardMaterial({ color: 0x2a1d15, roughness: 0.9 }), 2.13]];
  for (const [geo, mat, dy] of parts) { const im = new THREE.InstancedMesh(geo, mat, items.length); items.forEach(([x, y, z], i) => im.setMatrixAt(i, m4.makeTranslation(x, y + dy, z))); im.computeBoundingSphere(); im.userData.noCast = true; g.add(im); }
  return g;
}
// (S5) the Norwegian night out on the hills: red wooden cabins with snowy roofs and warm windows, and a stave church on a hill (a dark silhouette
// with its stacked roofs, against the northern lights)
function makeVillage(THREE, rnd, ak = false) {
  const g = new THREE.Group(), m4 = new THREE.Matrix4(), mm = new THREE.Matrix4(), q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), one = new THREE.Vector3(1, 1, 1), cab = [];
  for (let i = 0; i < (ak ? 3 : 10); i++) { const z = 20 + rnd() * (COURSE_END - 20), sd = i % 2 ? 1 : -1, x = X(z) + sd * (46 + rnd() * 40); if (inRiver(z, 6)) continue; cab.push([x, gY(x, z) - 0.2, z, (sd > 0 ? -Math.PI / 2 : Math.PI / 2) + (rnd() - 0.5) * 0.8, 0.9 + rnd() * 0.4]); }
  const roofG = new THREE.CylinderGeometry(1, 1, 1, 3, 1); roofG.rotateZ(Math.PI / 2); roofG.rotateX(-Math.PI / 2);   // (a prism along the cabin, its ridge up)
  const parts = [[new THREE.BoxGeometry(4.2, 2.6, 3.4), new THREE.MeshStandardMaterial({ color: ak ? 0x5a3b26 : 0x8b2a1f, roughness: 0.9, flatShading: true }), [0, 1.3, 0], [1, 1, 1], 0],
    [roofG, new THREE.MeshStandardMaterial({ color: 0xf2f6ff, roughness: 0.9, flatShading: true }), [0, 3.15, 0], [4.8, 1.35, 2.3], 0],
    [new THREE.PlaneGeometry(0.8, 0.7), new THREE.MeshBasicMaterial({ color: 0xffb347, toneMapped: false }), [-0.9, 1.4, 1.72], [1, 1, 1], 0],
    [new THREE.PlaneGeometry(0.8, 0.7), new THREE.MeshBasicMaterial({ color: 0xffb347, toneMapped: false }), [0.9, 1.4, 1.72], [1, 1, 1], 0]];
  for (const [geo, mat, off, sc] of parts) { const im = new THREE.InstancedMesh(geo, mat, cab.length);
    cab.forEach(([x, y, z, ry, s], i) => { m4.compose(new THREE.Vector3(x, y, z), q.setFromAxisAngle(Y, ry), new THREE.Vector3(s, s, s)); mm.compose(new THREE.Vector3(...off), new THREE.Quaternion(), new THREE.Vector3(...sc)); im.setMatrixAt(i, m4.clone().multiply(mm)); });
    im.computeBoundingSphere(); im.userData.noCast = true; g.add(im); }
  if (ak) return g;   // (Alaska: log cabins only)
  // the stave church: far out on a hill, the same side every run; ~120 triangles, always drawn (it is the skyline)
  const wood = new THREE.MeshStandardMaterial({ color: 0x3a2618, roughness: 0.95, flatShading: true }), roof = new THREE.MeshStandardMaterial({ color: 0x241913, roughness: 0.95, flatShading: true }), win = new THREE.MeshBasicMaterial({ color: 0xffb04a, toneMapped: false });
  const ch = new THREE.Group(), box = (w, h, d, y, m) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.y = y; ch.add(b); }, pyr = (r, h, y) => { const c = new THREE.Mesh(new THREE.ConeGeometry(r, h, 4, 1), roof); c.position.y = y; c.rotation.y = Math.PI / 4; ch.add(c); };
  box(6, 4, 8, 2, wood); pyr(5.6, 2.8, 5.4); box(3.6, 2.4, 3.6, 7.4, wood); pyr(3.6, 2.2, 9.6); box(2, 1.8, 2, 11.4, wood); pyr(1.7, 5, 14.8); box(0.7, 1.1, 0.05, 2.2, win); ch.children[ch.children.length - 1].position.z = 4.03;
  const cz = STOP_Z * 0.42, cx = X(cz) - 92; ch.position.set(cx, gY(cx, cz) - 0.4, cz); ch.rotation.y = Math.PI / 2 + 0.4; ch.scale.setScalar(1.5); ch.traverse((o) => { if (o.isMesh) o.userData.noCast = true; }); g.add(ch);
  return g;
}
// (S6) the heli drop's landing spot at the top of the Alaska run: an orange pad with an H, a pole with an orange flag (a freeride nod)
function makeHeli(THREE) {
  const g = new THREE.Group(), z = -6, x = X(z) + 11, y = gY(x, z), cv = document.createElement('canvas'); cv.width = cv.height = 128; const c = cv.getContext('2d');
  c.fillStyle = '#ff7a1a'; c.beginPath(); c.arc(64, 64, 62, 0, 7); c.fill(); c.strokeStyle = '#fff'; c.lineWidth = 8; c.beginPath(); c.arc(64, 64, 50, 0, 7); c.stroke(); c.fillStyle = '#fff'; c.font = '900 64px Arial Black, sans-serif'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('H', 64, 68);
  const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.SRGBColorSpace; const pad = new THREE.Mesh(new THREE.CircleGeometry(2.3, 20), new THREE.MeshStandardMaterial({ map: tx, roughness: 0.8, polygonOffset: true, polygonOffsetFactor: -2 })); pad.position.set(x, y + 0.06, z); pad.rotation.x = -Math.PI / 2 + Math.atan(S.SL); pad.receiveShadow = true; g.add(pad);
  const pole = new THREE.Mesh(new THREE.CylinderGeometry(0.05, 0.06, 3.4, 6), new THREE.MeshStandardMaterial({ color: 0xdfe4f0, roughness: 0.6 })); pole.position.set(x + 2.8, y + 1.7, z); g.add(pole);
  const flag = new THREE.Mesh(new THREE.PlaneGeometry(1.3, 0.75), new THREE.MeshStandardMaterial({ color: 0xff7a1a, roughness: 0.7, side: THREE.DoubleSide, emissive: 0x5a2000 })); flag.position.set(x + 3.45, y + 3.0, z); flag.rotation.y = 0.5; g.add(flag);
  return g;
}
// (S6) Alaska's huge steep peaks: a ring of tall craggy low-poly mountains (white snow, blue-grey rock on the steep faces, glacier blue), always far
// away (they follow the camera, like the painted mountains), drawn crisp (no fog: their own haze in the colours); ~700 triangles
function makePeaks(THREE) {
  let sd = 5; const rn = () => ((sd = (sd * 16807) % 2147483647) / 2147483647), pos = [], col = [], C = new THREE.Color(), haze = new THREE.Color(0x5c68b8), nv = new THREE.Vector3(), tv = new THREE.Vector3(), MOON = new THREE.Vector3(-0.5, 0.6, 0.62).normalize();
  for (let i = 0; i < 18; i++) { const a = (i / 18) * Math.PI * 2 + rn() * 0.25, d = 430 + rn() * 140, R = 70 + rn() * 70, Hh = 170 + rn() * 170, cx = Math.sin(a) * d, cz = Math.cos(a) * d, n = 6, rings = [[1, 0], [0.62, 0.4], [0.28, 0.75]];
    const ring = (rk, hk, k) => { const th = (k / n) * Math.PI * 2 + i, w = rk * (0.8 + rn() * 0.4); return [cx + Math.cos(th) * R * w, Hh * hk + (rk < 1 ? (rn() - 0.5) * Hh * 0.08 : 0), cz + Math.sin(th) * R * w]; };
    const V = rings.map(([rk, hk]) => Array.from({ length: n }, (_, k) => ring(rk, hk, k))), top = [cx + (rn() - 0.5) * R * 0.3, Hh, cz + (rn() - 0.5) * R * 0.3];
    const tri = (p, q, r, hk) => { pos.push(...p, ...q, ...r); const steep = rn() < 0.4; nv.set(q[0] - p[0], q[1] - p[1], q[2] - p[2]).cross(tv.set(r[0] - p[0], r[1] - p[1], r[2] - p[2])).normalize(); const lit = 0.58 + 0.5 * Math.max(0, Math.abs(nv.dot(MOON)));   // (moonlight baked in: they are drawn unlit)
      C.set(hk > 0.55 ? 0xf4f7ff : steep ? 0x6a76a2 : hk > 0.3 && rn() < 0.4 ? 0x9fd4ff : 0xe6edff).multiplyScalar(lit).lerp(haze, 0.22 + (d - 430) / 140 * 0.1); for (let j = 0; j < 3; j++) col.push(C.r, C.g, C.b); };
    for (let rI = 0; rI < 2; rI++) for (let k = 0; k < n; k++) { const a0 = V[rI][k], a1 = V[rI][(k + 1) % n], b0 = V[rI + 1][k], b1 = V[rI + 1][(k + 1) % n]; tri(a0, b0, a1, rings[rI][1] + 0.2); tri(a1, b0, b1, rings[rI + 1][1]); }
    for (let k = 0; k < n; k++) tri(V[2][k], top, V[2][(k + 1) % n], 0.9); }
  const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); geo.computeVertexNormals();
  const m = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, fog: false, side: THREE.DoubleSide })); m.frustumCulled = false; m.userData.noCast = true; m.renderOrder = -500; return m;
}
function lookTick(E) { if (S.peaks && S.peaks.visible) { const c = E.camera.position; S.peaks.position.set(c.x, c.y - 165, c.z); } }
// an arch over the course: two posts and a banner facing the riders coming down
function bannerFade(E, rdt) {   // (S5) an arch's banner never sits behind the HUD (the score and "HALFPIPE · AIR 1 OF 5" at the top): it fades out there
  const B = S.banners; if (!B || !B.length) return; S.hudT = (S.hudT ?? 9) + rdt;
  if (S.hudT > 0.5) { S.hudT = 0; const el = document.getElementById('hudMain'), hd = document.getElementById('hud'), r = el && hd && !hd.classList.contains('hidden') ? el.getBoundingClientRect() : null; S.hudB = r && r.height ? r.bottom + 28 : 0;   /* (with a margin: it is gone before it touches the title) */ }
  const yH = 1 - 2 * (S.hudB || 0) / innerHeight, v = S._bv || (S._bv = new E.THREE.Vector3());
  const wp = S._bw || (S._bw = new E.THREE.Vector3()), cp = E.camera.position;
  for (const b of B) { const h = b.userData.h / 2; b.getWorldPosition(wp); v.set(wp.x, wp.y + h, wp.z).project(E.camera); const top = v.y, front = v.z < 1; v.set(wp.x, wp.y - h, wp.z).project(E.camera);   /* (v96: world positions: the lanes' arches hang their banner inside the model) */
    const near = Math.abs(wp.z - cp.z) < 9 && Math.abs(wp.y - cp.y) < 6;   /* (v96: the lens passing close under or by an arch: the banner fades, so it never fills the top of the screen or covers the score) */
    const over = (S.hudB > 0 && front && v.y < 1 && top > yH) || near, o = E.damp(b.material.opacity, over ? 0 : 1, 12, rdt); b.material.transparent = true; b.material.opacity = o; b.visible = o > 0.02; }
}
function makeArch(E, text, color, z, hw, h, mat = null) {
  const { THREE } = E, grp = new THREE.Group(), postM = new THREE.MeshStandardMaterial({ color: 0x2a2f5c, roughness: 0.6 }), y0 = -z * S.SL + V(z), ax = X(z);
  for (const sd of [-1, 1]) { const p = new THREE.Mesh(new THREE.BoxGeometry(0.35, h + 1.6, 0.35), postM); p.position.set(ax + sd * hw, y0 + (h + 1.6) / 2 - 0.3, z); p.castShadow = true; grp.add(p); }
  const bh = mat ? hw : Math.min(2.2, hw * 2 / 8), b = new THREE.Mesh(new THREE.PlaneGeometry(hw * 2, bh), mat || E.bannerMaterial(text, color)); b.position.set(ax, y0 + h + 0.6, z); b.rotation.y = Math.PI; grp.add(b);
  b.material.transparent = true; b.userData.h = bh; (S.banners || (S.banners = [])).push(b);   // (S5: it fades out while it would sit behind the HUD's title)
  grp.userData.arch = { text, color, z, hw, h, b }; (S.arches || (S.arches = [])).push(grp); return grp;
}
// (2026-11-26, H33, Michal: "Make the questions or the sentences as questions in a 3D soace not in the tab and answers normal tabs for answers")
// The sentence flies in as a 3D sign floating ahead on the slope (in the camera's space, so it is always in his view and the same size on every
// screen; facing the camera; drawn over the scenery, high in the view, clear of Foxino); the answers are three big buttons at the bottom.
// The sign keeps everything the card had: what the question is for and its number, the sentence with its hints "(be)", the gap, then the
// right word filled in (green) and "Yes!" / "The right word: …"; the answer clock runs just above the buttons. Then it flies off up the hill.
const SIGN = { m: null, cv: null, tex: null, on: false, t0: 0, out: 0, who: '', q: null, res: null, ar: 3 };
if (window.HPS === S) S.SIGN = SIGN;   // (tests: the question sign's place on screen)
// (2026-11-28, Michal: "go back to the first design of questions") the question is the H33 3D sign again (v060-v080): a card in the camera's
// view, high up, flying in and off. The cloud code below (QC, qcBuild, qcBurst, qcBits) is kept but not used.
function signDraw(E) {   // (2026-11-28, Michal's IN RHYTHM! / STROKE card style; drawn by hpui.drawSign since 2026-11-30) the ChatGPT icy panel (only its plain middle band stretches), the header in its violet pill, the sentence in snowy lilac letters, the gap as a gold bar
  const { THREE } = E, q = SIGN.q, r = SIGN.res; if (!q) return;
  const cv = SIGN.cv || (SIGN.cv = document.createElement('canvas')), { W, H } = drawSign(cv, SIGN.who, q, r, SNOW, 'Tap the right word'); SIGN.ar = W / H;
  if (SIGN.tex && (SIGN.tex.image.width !== W || SIGN.tw !== W || SIGN.th !== H)) { SIGN.tex.dispose(); SIGN.tex = null; }   // (a new size = a new texture: a GPU texture keeps its first size)
  if (!SIGN.tex) { const c2 = document.createElement('canvas'); c2.width = W; c2.height = H; SIGN.tex = new THREE.CanvasTexture(c2); SIGN.tex.colorSpace = THREE.SRGBColorSpace; SIGN.tex.anisotropy = 4; SIGN.tw = W; SIGN.th = H; }
  SIGN.tex.image.getContext('2d').clearRect(0, 0, W, H); SIGN.tex.image.getContext('2d').drawImage(cv, 0, 0); SIGN.tex.needsUpdate = true; if (SIGN.m) { SIGN.m.material.map = SIGN.tex; SIGN.m.material.needsUpdate = true; }
}
function signShow(E, who, q) {
  const { THREE } = E; SIGN.who = who; SIGN.q = q; SIGN.res = null; signDraw(E);
  if (!SIGN.m) { SIGN.m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: SIGN.tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, fog: false })); SIGN.m.renderOrder = 30; SIGN.m.frustumCulled = false; SIGN.m.userData.noCast = true; }
  if (!E.camera.parent) E.scene.add(E.camera); if (SIGN.m.parent !== E.camera) E.camera.add(SIGN.m);
  SIGN.m.material.map = SIGN.tex; SIGN.m.material.needsUpdate = true; SIGN.on = true; SIGN.t0 = performance.now(); SIGN.out = 0; SIGN.m.visible = true; signPlace(E);
}
function signAnswer(E, r) { if (!SIGN.on || !SIGN.q) return; SIGN.res = r; signDraw(E); SIGN.out = performance.now() + (r.ok ? -280 : 1500); }   /* (2026-12-01, Michal: a right answer: the question goes at once, ~0.1 s) */
function signPlace(E) {   // every frame: where the sign floats in the camera's view (and its fly-in / fly-off)
  const m = SIGN.m; if (!m || !SIGN.on) return; const now = performance.now(), cam = E.camera, D = 10;
  const vh = 2 * D * Math.tan(cam.fov * Math.PI / 360), vw = vh * cam.aspect, land = cam.aspect > 1;
  let w = Math.min(vw * (land ? 0.62 : 0.94), vh * (land ? 0.36 : 0.27) * SIGN.ar), h = w / SIGN.ar;
  const topPx = (land ? 14 : 62) / innerHeight, fy = topPx + (h / vh) / 2;   /* (2026-11-30, Michal: "move the tab of the questions more up": right under the Leave button on a phone (the score is hidden while asking), at the top on a wide screen) */
  const kin = Math.min(1, (now - SIGN.t0) / 420), e = 1 - Math.pow(1 - kin, 3), kout = SIGN.out ? Math.max(0, Math.min(1, (now - SIGN.out) / 380)) : 0;
  const d = D + (1 - e) * 34 + kout * 22, sway = Math.sin(now / 900) * 0.025;
  m.position.set(0, vh * (0.5 - fy) * d / D + kout * 3, -d); m.rotation.set(-0.08 * (1 - e) + sway * 0.4, sway, sway * 0.5); m.scale.set(w, h, 1);
  m.material.opacity = Math.min(1, kin * 2) * (1 - kout); SIGN.botPx = (fy + (h / vh) / 2) * innerHeight;   // (where its bottom edge is on screen: the count-ups stay below it)
  if (kout >= 1) { SIGN.on = false; m.visible = false; }
}
// (N14–N16 rev, Michal: "the questions ... cloudy style, just the text floating in the space above each jump like a cloud, and each time you jump
// you destroy them after each answer; make the camera centre on them; figure out the U-ramp") the question is a real puffy 3D cloud in the world
// over the jump it is for, the sentence on its face (always turned to the camera; never smaller than a readable size on screen, growing as he
// comes closer). After the answer it waits for him: he takes off and flies INTO it, and it bursts into puffs and scattering bits of the sentence.
const QC = { g: null, body: null, text: null, pos: null, chase: 0, bits: [] };
function qcBuild(E) {
  const { THREE } = E, g = new THREE.Group(), body = new THREE.Group(), pm = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xcfc6ff, emissiveIntensity: 0.55, roughness: 1, transparent: true, depthTest: false, depthWrite: false }),   /* (D4b: drawn after the world, so no wall or slope ever cuts a cloud) */ sg = new THREE.SphereGeometry(1, 12, 8);
  const P = [[0, 0, -0.55, 0.8], [-0.55, 0.15, -0.35, 0.5], [0.55, 0.12, -0.35, 0.52], [-0.3, 0.55, -0.4, 0.45], [0.28, 0.6, -0.42, 0.5], [0, 0.72, -0.5, 0.42], [-0.82, -0.12, -0.3, 0.36], [0.84, -0.1, -0.3, 0.38],
    [-0.45, -0.5, -0.3, 0.4], [0.4, -0.52, -0.3, 0.42], [0, -0.6, -0.35, 0.4], [-0.95, 0.25, -0.25, 0.28], [0.95, 0.28, -0.25, 0.3]];
  for (const [x, y, z, r] of P) { const m = new THREE.Mesh(sg, pm); m.position.set(x, y, z); m.scale.setScalar(r); m.userData.noCast = true; m.castShadow = false; m.renderOrder = 29; body.add(m); }
  const text = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: SIGN.tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, fog: false })); text.renderOrder = 31; text.frustumCulled = false;
  body.traverse((o) => { o.frustumCulled = false; }); g.add(body, text); g.userData.pm = pm; E.scene.add(g); Object.assign(QC, { g, body, text }); return g;
}
function qcBurst(E, quick = false) {   // the cloud bursts: its puffs fly apart and fade, the sentence breaks into tiles that tumble away
  const { THREE } = E, g = QC.g; if (!g) return; g.updateMatrixWorld(true); const wp = new THREE.Vector3(), wq = new THREE.Quaternion(), ws = new THREE.Vector3();
  const cam = E.camera, tanF = Math.tan(cam.fov * Math.PI / 360), ok = SIGN.res && SIGN.res.ok;
  for (const m of [...QC.body.children]) for (let rep2 = 0; rep2 < 2; rep2++) { m.matrixWorld.decompose(wp, wq, ws); wp.add(new THREE.Vector3((Math.random() - 0.5) * ws.x, (Math.random() - 0.5) * ws.y, (Math.random() - 0.5) * ws.z));   /* (v95: soft feathered puffs: the igloo's puff sprite, two per cloud puff, never bigger than a third of the screen near the lens) */
    const pm = new THREE.SpriteMaterial({ map: igSprite(THREE, 'puff'), transparent: true, depthWrite: false, color: ok ? 0xf2fff6 : 0xfff4f8, opacity: 0.8 }), b = new THREE.Sprite(pm), dist = Math.max(1, wp.distanceTo(cam.position)), cap = 0.33 * 2 * dist * tanF, sz = Math.min(cap, (ws.x + ws.y) * (0.5 + Math.random() * 0.6)); b.position.copy(wp); b.scale.setScalar(sz); ws.setScalar(sz); b.frustumCulled = false; E.scene.add(b);
    pm.opacity = 0.55 + Math.random() * 0.3; const fw = new THREE.Vector3(0, 0, -1).applyQuaternion(E.camera.quaternion), out = wp.clone().sub(g.position).normalize().addScaledVector(fw, 0.8).normalize(); QC.bits.push({ o: b, v: out.multiplyScalar(quick ? 2 : 6 + Math.random() * 4).add(new THREE.Vector3(0, 1.5, 0)), s0: ws.x, t: 0, life: quick ? 0.3 : 0.6 + Math.random() * 0.35, grow: 1.2, a0: pm.opacity }); }
  if (!quick) { const tw = QC.text.scale.x, th = QC.text.scale.y, tex = QC.text.material.map, cq = E.camera.quaternion;
    for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) { const geo = new THREE.PlaneGeometry(tw / 4, th / 2), uv = geo.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setXY(k, (i + uv.getX(k)) / 4, (j + uv.getY(k)) / 2); geo.attributes.uv.needsUpdate = true;
      const b = new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthTest: false, depthWrite: false, toneMapped: false, fog: false })); b.renderOrder = 32; b.frustumCulled = false;
      const off = new THREE.Vector3((i - 1.5) * tw / 4, (j - 0.5) * th / 2, 0.05).applyQuaternion(cq); b.position.copy(g.position).add(off); b.quaternion.copy(cq); E.scene.add(b);
      QC.bits.push({ o: b, v: off.clone().normalize().multiplyScalar(4 + Math.random() * 4).add(new THREE.Vector3(0, 2 + Math.random() * 2, 0)), w: new THREE.Vector3((Math.random() - 0.5) * 6, (Math.random() - 0.5) * 6, (Math.random() - 0.5) * 8), s0: 1, t: 0, life: 0.9, grow: 0.6 }); }
    try { E.sfx.whoosh ? E.sfx.whoosh() : E.sfx.star && E.sfx.star(1); } catch (e) {} }
  E.scene.remove(g); QC.g = null; SIGN.on = false; SIGN.m = null; S.qAt = null; S.qAtFn = null;
}
function qcBits(E, dt) { if (!QC.bits.length) return; QC.bits = QC.bits.filter((b) => { b.t += dt; const k = b.t / b.life; if (k >= 1) { E.scene.remove(b.o); b.o.material.dispose(); if (b.o.geometry.type === 'PlaneGeometry') b.o.geometry.dispose(); return false; }
  b.v.y -= 3 * dt; b.v.multiplyScalar(1 - 1.5 * dt); b.o.position.addScaledVector(b.v, dt); if (b.w) { b.o.rotation.x += b.w.x * dt; b.o.rotation.y += b.w.y * dt; b.o.rotation.z += b.w.z * dt; } else b.o.scale.setScalar(b.s0 * (1 + (b.grow - 1) * k)); b.o.material.opacity = (b.a0 ?? 1) * (1 - k) * (1 - k * 0.5); return true; }); }
// a question with a clock: the bar runs down just above the answer buttons; when it is empty the question is gone (a miss)
async function askT(E, opts) { let bar = null, to = null;
  opts.tabs = true; opts.onQ = (q) => signShow(E, opts.who || '', q);
  const r = await Promise.race([E.ask(opts), new Promise((res) => { to = setTimeout(() => res({ ok: false, timeout: true, grade: 'bad', secs: LIMIT }), LIMIT * 1000);
    setTimeout(() => { bar = document.createElement('div'); bar.className = 'hpTime hpClock'; bar.innerHTML = '<i></i>'; bar.style.setProperty('--t', LIMIT + 's'); document.body.appendChild(bar); }, 0); })]);
  clearTimeout(to); if (bar) bar.remove(); signAnswer(E, r); if (r.timeout) { E.cancelAsk(); E.combo = 0; } return r; }
export default {
  id: 'halfpipe', blurb: HP2 ? 'Fly over a river, ride on snowy roofs, then the halfpipe and a HUGE big air!' : 'A kicker, a rail, the halfpipe and a HUGE big air. Right words make big tricks!',
  look2: HP2, mood: 'skypeaks', moodSeed: 1.3,   // (Sky Peaks: a bright midday blue sky, crisp shadows; the old course keeps its golden evening)
  light: HP2 ? { sunDir: [-0.4, 0.75, 0.5], fog: [200, 760], exposure: 1.0, env: 0.5, flakes: 60, flakeA: 0.3 } : { sky: 'alpine-gold', skyYaw: 0.1, skyBase: 0.24, skySpan: 0.8, sunDisc: true,   /* (2026-12-02, Michal: the golden-hour picture for all games: the night became a golden evening, the sun low ahead down the hill) */   /* (the camera looks down a 17° hill: the painted mountains fill the band just under the horizon, over the treeline) */ sunDir: [-0.35, 0.5, 0.8], sun: 0xffb874, sunI: 3.3, hemiSky: 0x9aa6ff, hemiGround: 0x8f7aa0, hemi: 0.6, rim: 0xff9f6a, rimI: 1.0, exposure: 0.9, fog: [70, 380], fogColor: 0xf2c49c, env: 0.4, flakes: 220, flakeA: 0.5 },
  bestShown: (s) => `${s} points`, bestKey: HP2 ? 'halfpipe17' : 'halfpipe15',   // (S3: 15-question runs score more: their own best, not compared with the 12-question ones)
  async build(E, prog) { hpuiInstall(E); { const st = document.createElement('style'); st.textContent = '#combo{display:none!important}'; document.head.appendChild(st); }   /* (2026-11-30: only the total score on screen: no streak pill) */   /* (2026-11-28: the new text and score look) */
    const { THREE } = E;
    const [g, J] = await Promise.all([E.loadGLB('models/halfpipe.glb?v=1'), E.loadJSON('models/halfpipe.json?v=1')]);
    Object.assign(S, { L: COURSE_END, SL: Math.tan(J.slope * Math.PI / 180), R: 4.8, FLAT: 2.6, WALLV: 0.3 });   // (N2: the slimmer U-ramp: floor 9.2 → 5.2 m, walls R 5.6 → 4.8, ~21 m wide instead of 29)
    // (2026-11-25, the user: "dont make it all in u ramp make the first and last section outside and the last jump should appear a lot bigger")
    // the course is made here: one long open slope, a short halfpipe standing on it in the middle, the kickers and the rail. The old long pipe
    // model is only used for its snow materials (the same look).
    const names = new Map(); g.scene.traverse((o) => { if (o.isMesh && o.material) names.set(o, o.material.name); });
    E.dressModel(g.scene, { banner: () => E.bannerMaterial('', '#36b5e0') });
    let snowM = null, pisteM = null; for (const [o, n] of names) { if (n === 'Snow' && !snowM) snowM = o.material; if (n === 'Piste' && !pisteM) pisteM = o.material; }
    snowM = snowM || new THREE.MeshStandardMaterial({ color: 0xeef2fd, roughness: 0.88 }); pisteM = pisteM || new THREE.MeshStandardMaterial({ color: 0xe4ebfb, roughness: 0.8 });
    const wallM = pisteM.clone(); wallM.side = THREE.DoubleSide; wallM.onBeforeCompile = pisteM.onBeforeCompile;
    prog(30, 'Planting the trees…');
    if (HP2) S.hpC = await E.loadJSON('models/hp2/course.json?v=4'); else [S.firepit, S.tripod] = await Promise.all(['camp-firepit', 'camp-tripod'].map((n) => E.loadGLB(`models/${n}.glb?v=1`).then((gl) => gl.scene).catch(() => null)));   // (R8: the Adventures fire pit and its tripod with the pot)
    S.wallM = wallM; S.snowM = snowM; S.pisteM = pisteM; this.course(E);   // (R2/R3: the ground, the pipe, the features and everything round them, for this run's order and route)   // (R2: the pipe, the features and everything round them, for this run's order)
    if (!HP2) { S.mount = await E.addMountains(-240, 0x8890c8); applyLook(E); }   // (Sky Peaks: the mood's sky and far peaks)   // (S5: the location's sky, light and mountains)
    prog(60, 'Waxing the board…');
    S.a = NB ? await E.makeBoarder({ url: RIDER_URL }) : await E.makeActor({ gear: 'board' });
    if (HP2) hpLift(S.a.g, 0.42);   // (2026-12-22: the sun now comes from the front right for the snow facets, so from behind he needs more of his own colour)
    if (/[?&]party=1/.test(location.search)) { S.ghost = NB ? await E.makeBoarder({ friend: true, url: RIDER_URL }) : await E.makeActor({ gear: 'board', kit: E.FRIEND_KIT }); S.ghost.g.visible = false; S.ghost.g.traverse((o) => { o.castShadow = false; o.userData.noCast = true; }); if (HP2) hpLift(S.ghost.g, 0.2); }   /* (2026-11-25: the friend casts no shadow: under 100k a frame) */
    E.groundAt = (x, z) => gY(x, z) + (z > PIPE_A && z < PIPE_B && Math.abs(x - (S.pipeX || 0)) < W() + DECK ? pipeY(Math.abs(x - (S.pipeX || 0))) : 0) - 0.2;
    S.dd0 = E.drawDist = E.MP.on ? 118 : 155;   /* (2026-11-25: the longer course in deep forest: the far rows are the cheap firs; under 100k a frame) */
    this.reset(E);
  },
  // (2026-11-26, R2) the course for one run: lays the sections out in a new order, then builds everything that depends on where they are
  // (the pipe, the kickers and rails, the blue lines, the arches, the boards, the trees and lights next to the pipe, the Christmas kit) in one
  // group, so PLAY AGAIN gets a new course without reloading. The ground, the rocks (all outside the pipe's decks) and the mountains stay.
  course(E) {
    const { THREE } = E, old = S.cg; if (old) E.scene.remove(old);   // (2026-12-02, perf audit: the old course is given back below, once the new one stands)
    const sd = runSeeds(S.runN || 0); S.loc = pickLoc(sd); lsSet('hp-loc', S.loc.id); layout(pickOrder(sd), pickRoute(sd, S.loc), sd.cur); S.L = COURSE_END;   // (S4: the location first)
    if (HP2) return this.course2(E, old);
    S.banners = []; applyLook(E); const nor = S.loc.id === 'norway', FO = S.forest, inF = (z) => !!FO && z > FO.zA - 8 && z < FO.zB + 6;
    S.arches = []; S.boards = []; const g = new THREE.Group(); S.cg = g; const ground = makeGround(THREE, S.snowM, S.wild ? S.snowM : S.pisteM); g.add(ground); if (PIPE_A < 1e8) g.add(S.pipeMesh = makePipe(THREE, S.wallM));   // (S6: Alaska: no groomed piste, no U-ramp)
    let seed = 7; const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
    const trees = [], lights = [], inPipe = (z) => z > PIPE_A - 3 && z < PIPE_B + 3;
    // (2026-11-25, the user: "surrounded by deep forest") a thick wall of pines on both sides all the way down, thinning out into the hills
    // (the detailed pines: one row along the course; behind them the deep forest of cheap low-poly firs, see makeForest)
    for (let z = -80; z < COURSE_END + 70; z += 12) for (const sd of [-1, 1]) { if (S.wild && (z / 12 | 0) % 2) continue; const near = (inPipe(z) ? W() + DECK + 4 : inF(z) ? 8.6 : 16.5 * pk(z)), rx = sd * (near + rnd() * 5), zz = z + rnd() * 4, x = X(zz) + rx; if (inRiver(zz, 2.5)) { rnd(); rnd(); rnd(); continue; } trees.push([1 + Math.floor(rnd() * 3), x, gY(x, zz) - 0.15, zz, rnd() * 6.28, 0.85 + rnd() * 0.6]); }
    g.add(makeForest(THREE, rnd));
    for (let z = 6; z < COURSE_END; z += 40) for (const sd of [-1, 1]) { if (inGap(z) || S.wild) continue;   /* (S6: no floodlights on the wild mountain) */ const x = X(z) + sd * (inPipe(z) ? W() + DECK + 2.5 : 12.5 * pk(z)); lights.push([0, x, gY(x, z), z, sd < 0 ? 0 : Math.PI, 1]); }
    S.treeField = E.instanceField(trees, (t) => `Pine${t}`); g.add(S.treeField, (S.lightField = E.instanceField(lights, () => 'Floodlight', 400)));
    S.treeItems = trees.map(([t, x, y, z, r, s]) => [t - 1, x, y, z, r, s * [0.85, 0.95, 1.5][t - 1]]); S.trees = null;   // (N9: lane D's trees take these places once they load)
    // the floodlights' glow on the snow: 7 warm point lights spread down the course (no shadows; always 7, so no shader rebuild)
    const gz = S.gap ? (S.gap.kind === 'forest' ? [0.15, 0.5, 0.85] : S.cave ? [0.5, 0.86] : [0.3, 0.72]).map((f) => S.gap.zA + (S.gap.zB - S.gap.zA) * f) : [];   // (R4: two of the glows light the rock gap)
    for (let i = 0; i < 7; i++) { const z = i < gz.length ? gz[i] : 14 + i * (STOP_Z - 14) / 6, inG = i < gz.length, tun = inG && (S.gap.kind === 'tunnel' || S.gap.kind === 'icecave'), igl = inG && S.gap.kind === 'igloo', fo = inG && S.gap.kind === 'forest', pl = new THREE.PointLight(tun ? (S.cave && i === 1 ? 0xffb46a : 0xa8dcff) : igl ? 0xffc47a : fo ? 0xffc890 : S.wild ? 0x9fb8ff : 0xffe2b0, igl ? 45 : fo ? 55 : inG ? 70 : S.wild ? 28 : 60, igl ? 24 : fo ? 40 : 55, 1.6); const iz = igl ? S.gap.cz + (i ? 0.5 : -2) : z; pl.position.set(X(iz) + (igl ? (i ? 4.4 : -3) : inG ? (i % 2 ? 3 : -3) : i % 2 ? 9 : -9), -iz * S.SL + V(iz) + (tun ? 4.6 : igl ? (i ? 1.4 : 3.2) : fo ? 5 : inG ? 8 : 12), iz); g.add(pl); if (igl && i === 1) { pl.intensity *= 1.12; IG.light = pl; IG.lightI = pl.intensity; } }   // (R8: the fire's own flickering light)   // (R6: warm light inside the igloo, by the fire spot)
    const rocks = []; for (let i = 0; i < 46; i++) { const sd = rnd() < 0.5 ? -1 : 1, z = -50 + rnd() * (COURSE_END + 60), x = X(z) + sd * (17 + rnd() * 60); if (inRiver(z, 2)) { rnd(); rnd(); continue; } rocks.push([1 + Math.floor(rnd() * 2), x, gY(x, z) - 0.3, z, rnd() * 6.28, 0.9 + rnd() * 0.7]); }
    if (S.wild) for (let i = 0; i < 70; i++) { const sd = rnd() < 0.5 ? -1 : 1, z = -40 + rnd() * (COURSE_END + 50), x = X(z) + sd * (12.5 + rnd() * 48); if (inGap(z)) { rnd(); rnd(); rnd(); continue; } rocks.push([1 + Math.floor(rnd() * 2), x, gY(x, z) - 0.4, z, rnd() * 6.28, 1 + rnd() * 1.6]); }   // (S6: a rocky big mountain)
    if (S.cave) { const C = S.cave, hh = (i, k) => { const v = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return v - Math.floor(v); }, firs = []; let i = 0;   // (N13: rocks and small firs along the top edges of the gully's banks)
      for (const [za, zb] of [[C.m1 - 34, C.m1 - 3], [C.m2 + 3, C.m2 + 34]]) for (let z = za; z < zb; z += 4.6, i++) for (const sd of [-1, 1]) { const x = X(z) + sd * (15.5 + hh(i, sd) * 4);
        rocks.push([hh(i, sd + 5) < 0.5 ? 1 : 2, x, gY(x, z) - 0.35, z, hh(i, 7) * 6.28, 0.6 + hh(i, sd + 9) * 0.7]);
        if (hh(i, sd + 13) < 0.32) { const x2 = X(z) + sd * (19 + hh(i, sd + 17) * 5), z2 = z + 1.3; firs.push([1 + Math.floor(hh(i, sd + 19) * 3), x2, gY(x2, z2) - 0.15, z2, hh(i, 23) * 6.28, 0.45 + hh(i, sd + 29) * 0.3]); } }
      if (firs.length) { S.firField = E.instanceField(firs, (t) => `Pine${t}`); g.add(S.firField); for (const [, x, y, z, r, s] of firs) S.treeItems.push([2, x, y, z, r, s * 1.8]); } }
    g.add(E.instanceField(rocks, (t) => `Rock${t}`));
    // the features: the kickers, the rails, the BIG kicker; arches over the pipe's entrance, the big air and the finish
    const M = S.fm || (S.fm = { snow: new THREE.MeshStandardMaterial({ color: 0xf2f5ff, roughness: 0.9, flatShading: true, side: THREE.DoubleSide }), sideM: new THREE.MeshStandardMaterial({ color: 0x9fb4f2, roughness: 0.8, flatShading: true, side: THREE.DoubleSide }), bigLip: new THREE.MeshStandardMaterial({ color: 0xff4d8d, roughness: 0.5, emissive: 0x5a0d2a }) });
    if (!M.rock) Object.assign(M, { rock: new THREE.MeshStandardMaterial({ color: 0x5f667c, roughness: 0.95, flatShading: true, side: THREE.DoubleSide }), snowSide: new THREE.MeshStandardMaterial({ color: 0xd9e5ff, roughness: 0.9, flatShading: true, side: THREE.DoubleSide }), bark: new THREE.MeshStandardMaterial({ color: 0x6b4426, roughness: 0.95, flatShading: true }) });   // (S5: nature)
    if (!M.ice) M.ice = new THREE.MeshStandardMaterial({ color: 0xa6e2ff, roughness: 0.1, metalness: 0.12, emissive: 0x2470c8, emissiveIntensity: 0.65, flatShading: true, side: THREE.DoubleSide });   // (S6: glacier ice)
    const sink = (o, z) => { const d = CV(z); if (d) o.position.y += d; return o; };   // (W2: a jump or rail inside the ice cave sits on its sunken floor)
    for (const K of KICKS) g.add(K.mesh = sink(K.look ? makeNatural(THREE, K, M) : makeKicker(THREE, K, M.snow, new THREE.MeshStandardMaterial({ color: K.lipC, roughness: 0.5, emissive: new THREE.Color(K.lipC).multiplyScalar(0.25) }), M.sideM), K.s));
    g.add(BIG.mesh = BIG.look ? makeNatural(THREE, BIG, M) : makeKicker(THREE, BIG, M.snow, M.bigLip, M.sideM)); for (const R of RAILS) g.add(R.mesh = sink(R.look === 'log' ? makeLog(THREE, R) : makeRail(THREE, R), R.a));
    if (!S.wild) g.add(makeBlueLines(THREE));
    if (PIPE_A < 1e8) g.add(makeArch(E, 'DROP IN', '#36b5e0', PIPE_A - 3, W() + DECK + 0.3, 9.5)); if (!S.wild) g.add(nor && FO ? makeArch(E, 'FREERIDE', '#2f7a52', FO.zA - 6, 6.4, 6) : makeArch(E, 'RED FOX BIG AIR', '#ff5a1f', BIG.s - 10, 8, 7.5)); g.add(makeArch(E, 'FINISH', '#0f3d44', STOP_Z + 8, 9, 6.5));
    if (nor) { for (const o of [makeIce(THREE), makeLanterns(THREE)]) if (o) { g.add(o); E.far(o); } g.add(makeVillage(THREE, rnd)); }
    if (S.wild) { g.add(makeVillage(THREE, rnd, true), makeHeli(THREE)); }   // (S6: a far-off log cabin or two and the heli drop's landing flag at the top)   // (S5: the frozen river, the path's lanterns, the cabins and the stave church)
    // the sponsor boards down both edges of the open slopes (the parody brands, taking turns)
    let bi = 0; for (const [a, b] of [[8, PIPE_A - 10], [PIPE_B + 10, STOP_Z - 6]]) for (let z = a; z < b; z += 26) for (const sd of [-1, 1]) if (!S.wild && !inGap(z) && !(FO && z > FO.zA - 8))   /* (S5: none from the forest on: the freeride half is nature) */ g.add(makeBoard(THREE, (bi++ + (sd > 0 ? 1 : 0)) % 2 ? 'red' : 'face', sd * 12 * pk(z), z));
    E.scene.add(g); E.far(ground);
    if (S.route && S.route.dress && S.zone) S.route.dress(E, g, S.zone);
    tripoHalfpipe(E, g, lights);   // (2026-12-01: the Tripo floodlights, fences, kids, pines, rocks and peaks)   // (R4+: the route's zone: the rock gap, the snow tunnel, the igloo)
    if (!S.wild) nightKit(E).then((kit) => { if (S.cg === g) { nightKitDress(E, g, kit); precompile(E, g); } }).catch((e) => console.warn('night kit', e));   // (N10–N12: the lanes' smooth course models replace the code-built ones as they load)
    if (S.X) this.xmas(E, S.X);   // (a new run: the Christmas kit again, round the new course)
    precompile(E, g);   // (2026-12-01: every piece of the course, shaders for the real target and textures on the GPU, before the ride: nothing builds when it first comes into view)
    if (old && E.disposeUnused) setTimeout(() => { if (!old.parent && S.cg !== old) E.disposeUnused(old); }, 5000);   // (2026-12-02, perf audit: PLAY AGAIN no longer piles the old courses up on the GPU and in the far-cull list)
  },
  // (2026-12-21) Sky Peaks: the ride's own pieces (the pipe, kickers, rails, big air: the game's exact shapes until lane B's models replace them),
  // the START and FINISH arches (game text), the world round it (hpworld.js). No forest, floodlights, boards or Christmas kit.
  course2(E, old) {
    const { THREE } = E, C = S.hpC, g = new THREE.Group(); S.cg = g; S.banners = []; S.arches = []; S.boards = []; S.trees = null; S.treeItems = []; S.lightField = null;
    const M = S.fm || (S.fm = { snow: new THREE.MeshStandardMaterial({ color: 0xf2f5ff, roughness: 0.9, flatShading: true, side: THREE.DoubleSide }), sideM: new THREE.MeshStandardMaterial({ color: 0x9fb4f2, roughness: 0.8, flatShading: true, side: THREE.DoubleSide }), bigLip: new THREE.MeshStandardMaterial({ color: 0xff4d8d, roughness: 0.5, emissive: 0x5a0d2a }) });
    const acc = (id) => { const c = C.sections.find((s) => s.id === id); return c && c.accent ? new THREE.Color(c.accent).getHex() : 0x36b5e0; };
    const feat = new THREE.Group(); feat.name = 'HP2_CodeCourse'; g.add(feat); S.hpFeat = feat;
    feat.add(S.pipeMesh = makePipe(THREE, S.wallM)); S.pipeMesh.userData.hz = PIPE_A;
    for (const K of KICKS) if (!K.roof) feat.add(K.mesh = makeKicker(THREE, K, M.snow, new THREE.MeshStandardMaterial({ color: acc(K.id), roughness: 0.5, emissive: new THREE.Color(acc(K.id)).multiplyScalar(0.25) }), M.sideM));
    feat.add(BIG.mesh = makeKicker(THREE, Object.assign(BIG, { spon: null }), M.snow, M.bigLip, M.sideM)); for (const R of RAILS) feat.add(R.mesh = makeRail(THREE, R));
    for (const K of KICKS) if (!K.roof) K.mesh.userData.hz = K.s; BIG.mesh.userData.hz = BIG.s; for (const R of RAILS) R.mesh.userData.hz = R.a;
    g.add(makeArch(E, 'START', '#119cff', C.start.gateZ, 7.6, 4.9), makeArch(E, 'FINISH', '#ff7032', C.finish.gateZ, 6.6, 6.5));
    if (!E.scene.userData.hpQF) { E.scene.userData.hpQF = 1; const prev = E.scene.onBeforeRender; E.scene.onBeforeRender = function (...a) { try { hpQFrame(E); } catch (err) { console.warn('[hp] question frame', err); } if (prev) return prev.apply(this, a); }; }
    // (lane B's course, world by world: in a world that has it, the code-built jumps, rails and pipe step aside; the ride itself stays the code's numbers, which B's models follow to the mm)
    const onWorld = (i, root) => { if (S.cg !== g) return; const w = C.worlds[i - 1]; for (const o of feat.children) { const z = o.userData.hz; if (z != null && z >= w.z0 && z < w.z1) o.visible = false; }
      // (B's START and FINISH gates have their own posts and a plain banner: the game's word goes onto that banner's uphill face, our own posts go)
      for (const A of S.arches) { const a = A.userData.arch; if (!a || a.z < w.z0 || a.z >= w.z1) continue; let gate = null; root.traverse((o) => { if (!gate && /gate/i.test(o.name || '')) gate = o; });   // (the named node; after the pack its mesh is an unnamed child) if (!gate) continue;
        root.updateMatrixWorld(true); const bb = new THREE.Box3().setFromObject(gate), y0 = -a.z * S.SL, low = y0 + (a.text === 'START' ? 7.0 : 7.5), hi = bb.max.y, inner = Math.max(4, Math.min(-bb.min.x, bb.max.x) - 1.6);
        for (const o of A.children) if (o !== a.b) o.visible = false;
        const bw = inner * 2 * 0.86, bh = Math.max(0.8, Math.min(hi - low - 0.15, bw / 8)); a.b.scale.set(bw / (a.hw * 2), bh / a.b.userData.h, 1); a.b.position.set(X(a.z), low + (hi - low) / 2, bb.min.z - 0.04); } };
    if (C.version >= 2) hpJumpBuild(E, feat, g);   // (Sky Peaks 2: the rings, the cabin and step stand-ins, the stars)
    S.hpW = hpWorld(E, g, Object.assign({ SL: S.SL, onWorld, onScenery: (i, root) => { if (S.cg === g) hpScenery(root, i); } }, C)); S.hpW.ready.then(() => { if (S.cg === g) precompile(E, g); });
    E.scene.add(g); precompile(E, g);
    if (old && E.disposeUnused) setTimeout(() => { if (!old.parent && S.cg !== old) E.disposeUnused(old); }, 5000);
  },
  // Christmas: lights along the pipe's lips and down both edges of the open slopes, trees, gifts and snowmen beside the course
  xmas(E, X) {
    S.X = X; if (!X.ok || S.wild || HP2) return;   /* (S6: no Christmas kit on the wild Alaska mountain) */ const n0 = E.scene.children.length; const { THREE } = E, W0 = W(), deckY = (z) => -z * S.SL + S.R + S.WALLV, P = (x, z, dy = 0) => new THREE.Vector3((S.pipeX || 0) + x, deckY(z) + dy, z), G = (x, z, dy = 0) => new THREE.Vector3(routeX(z) + x, gY(routeX(z) + x, z) + dy, z);   // (R3: x along the route; X here is the kit)
    for (const sd of [1, -1]) for (let z0 = PIPE_A; z0 < PIPE_B; z0 += 32) { const posts = []; for (let z = z0; z <= Math.min(PIPE_B, z0 + 32); z += 6.4) posts.push(P(sd * (W0 + 0.45), z, 1.15)); if (posts.length > 1) X.lights(posts, { sag: 0.25, per: 6, size: 0.14, glow: 1.1 }); }
    for (const [a, b] of [[-6, PIPE_A - 6], [PIPE_B + 4, STOP_Z + 6]]) for (const sd of [1, -1]) for (let z0 = a; z0 < b - 3; z0 += 30)   /* (R2: never a string with one post: the stretches have any length now) */ { if (inGap(z0) || inGap(Math.min(b, z0 + 30))) continue; const posts = []; for (let z = z0; z <= Math.min(b, z0 + 30); z += 6) posts.push(G(sd * 11, z, 1.0)); if (posts.length > 1) X.lights(posts, { sag: 0.25, per: 6, size: 0.13, glow: 1.1 }); }
    const spots = []; for (let z = 8, i = 0; z < STOP_Z - 10; z += 31) if ((z < PIPE_A - 14 || z > PIPE_B + 6) && !inGap(z) && !inGap(z + 10)) spots.push([z, i++]);   /* (R2: beside the open slopes of this run's course, never on the pipe's decks) */
    for (const [z, i] of spots) { const sd = i % 2 ? 1 : -1;
      X.put(i % 2 ? 'XmasTree_Small' : 'XmasTree_Big', G(sd * 15, z), i, i % 2 ? 1.9 : 1.3); X.put('XmasTree_Small', G(-sd * 14, z + 10), -i, 1.8);
      X.put(['Gift_A', 'Gift_B', 'Gift_C'][i % 3], G(sd * 13, z - 1.5), i); X.put('Gift_B', G(sd * 13.3, z + 1.4), -i);
      if (i % 2 === 0) X.put('Snowman', G(-sd * 13, z - 6), sd * 1.2); }
    for (const sd of [1, -1]) { X.put('Lantern', G(sd * 3.5, -3), sd); X.put('XmasTree_Small', G(sd * 6, -8), sd, 1.6); X.put('XmasTree_Small', P(sd * (W0 + 3), PIPE_A + 3), sd, 1.6); }
    X.put('Sleigh', G(8, STOP_Z + 2), 2.4);   // (2026-11-26, Michal: "Make sure the tree at the finish line is removed": the big tree that stood on the line past the stop is gone; the finish is open)
    if (!BIG.look) for (const sd of [1, -1]) { const posts = []; for (let i = 0; i <= 8; i++) { const z = BIG.s + (BIG.len + 0.35) * i / 8; posts.push(new THREE.Vector3((BIG.x || 0) + sd * (BIG.w / 2 + 0.1), -z * S.SL + kickH(BIG, z) + 0.5, z)); } X.lights(posts, { sag: 0.1, per: 4, size: 0.12, glow: 1.2 }); }
    for (const R of RAILS.filter((R) => R.look !== 'log' && R.look !== 'ice')) { X.put('CandyCane', G(1.2, R.a - 1), 1); X.put('CandyCane', G(-1.2, R.b + 1), -1); }
    if (S.cg) for (const o of E.scene.children.slice(n0)) S.cg.add(o);   // (R2: the kit joins this run's course group: a new run rebuilds it)
    E.scene.updateMatrixWorld();   // (S4: the kit's world positions before the first far-cull: else the first intro frame drew every tree and snowman, ~105k)
  },
  reset(E) { { const l = S.fbuf[S.fbuf.length - 1]; if (l && FIN(l)) { S.fbuf = []; S.gOn = false; } }   /* (2026-12-22: a rematch on the same page: the friend's last run is over, their next one starts afresh; one they have begun already stays) */ if (HP2) hpJumpReset(); if (S.pod) S.pod.hide(); if (QC.g) qcBurst(E, true); SIGN.on = false; if (SIGN.m) SIGN.m.visible = false; Object.assign(S, { pend: null, nextTrick: null, airN: 0, pN: 0, s: 1, d: 0, side: 1, phase: 'menu', u: 0, air: 0, trick: null, airTr: [], bOops: false, spin: 0, flip: 0, cork: 0, pts: 0, shown: null, due: 0, hit: 0, v: 4, wob: 0, landT: 0, shotT: 0, asking: false, k1: 0, r1: 0, p1: 0, b1: 0, done: {}, kick: null, rail: null, fall: 0, fr: 0, railFall: false, rt: null, railWob: false, railYaw: 0, railClip: "", head: 0, fbuf: [], fAt: 0, fTrickK: '', gOn: false, fin: false, pr: null, pHead: null, pRoll: 0, pRoll0: null, igMiss: false }); E.snapCam(); },
  menu() { S.phase = 'menu'; },
  // (2026-12-07) the teacher's whiteboard (?cast=1): hpcast.js draws the class's line, the cameras and the standings
  async cast(E) { const m = await import('./hpcast.js?v=4'), self = this; S.castM = m.default; if (S.a) S.a.g.visible = false;
    await S.castM.start(E, { THREE: E.THREE, S, FEAT, KICKS, RAILS, BIG, get PIPE_A() { return PIPE_A; }, get PIPE_B() { return PIPE_B; }, get STOP_Z() { return STOP_Z; }, kEnd, roofH, houses, X, V, gY, pipeY, W, DECK, SLA, AIRS, RIDER_URL, inGap, gapHW, course: () => self.course(E), podium: makePodiumHP, tick: (rdt) => { bannerFade(E, rdt); lookTick(E); viewLod(E); } }); },
  // (2026-12-03, Michal through the Prompt Queue) the 3D podium scene (podium-halfpipe.js), through the engine's hook: after the run, before the
  // result goes on to the lobby or the end screen. With a friend: the higher score on the 1st step, the other on the 2nd. Alone the medal picks
  // the step (gold 1st, silver 2nd, bronze 3rd, none: on the snow beside it).
  async podium(E, res) {
    if (!S.a || S.phase !== 'stop' || CLS) return; if (!S.pod) S.pod = makePodiumHP(E, HP2 ? { flagX0: 3.3, bunting: false } : {});
    const QP = new URLSearchParams(location.search), bot = QP.has('bot'), me = { actor: S.a, name: (QP.get('name') || '').slice(0, 12) || 'You', score: `${S.pts} pts`, sub: `${E.right}/${E.asked} right`, me: true }, list = [me];
    const f = S.ghost && E.friend && (E.friend.p != null || E.friend.done) ? E.friend : null;
    if (f) { if (!f.done) { E.banner(`WAITING FOR ${String(f.name || QP.get('fname') || 'your friend').toUpperCase()}…`, '', 2200); const t0 = performance.now(); await E.until(() => f.done || performance.now() - t0 > 8000); }
      const fs = f.score ?? (parseInt(f.v, 10) || 0), win = S.pts >= fs, fr = { actor: S.ghost, name: String(f.name || QP.get('fname') || 'Friend').slice(0, 12), score: `${fs} pts`, sub: '' };
      me.step = win ? 0 : 1; fr.step = win ? 1 : 0; me.cheer = win; fr.cheer = !win; list.push(fr); }
    else { const m = res && res.medal != null ? res.medal : E.medalFor(); me.step = [-1, 2, 1, 0][m] ?? -1; me.cheer = m > 0; me.sub = `${['no medal yet', 'bronze', 'silver', 'gold'][m] || ''} · ${E.right}/${E.asked} right`; }
    E.cine(false); if (HP2) S.pod.show(list, S.a.g.position.clone(), Math.PI, S.SL); else S.pod.show(list, S.a.g.position.clone());   // (Sky Peaks: looking down the hill, the frozen fox behind the podium)
    await S.pod.next(bot ? 5000 : 30000);
  },
  // (S4) the intro: a location card (its flag, its name) spins in and zooms into the place (~1.3 s; a tap skips it: alone you go straight on, in a
  // party it only hides it, so nobody starts earlier); then the camera sweeps from a high, wide look at the slope and the sky down to behind him,
  // while the 3-2-1 runs, and lands there on GO. ?nointro=1 for tests.
  async intro(E) {
    if (/[?&]nointro=1/.test(QALL)) { S.intro = null; return; }
    const L = S.loc || LOCS[0], party = !!(E.MP && E.MP.on), CARD = (S.runN || 0) > 0 ? 1000 : 1300;
    S.intro = { t0: performance.now(), card: CARD, sweep: CARD + 2400, skip: false }; E.snapCam(); E.camFov = 52; E.camera.fov = 52; E.camera.updateProjectionMatrix();   /* (the intro lens from the first frame: the wider 60° first frame drew ~105k) */
    const flag = L.flag === 'norway' ? '<i class="nor"></i>' : L.flag === 'alaska' ? '<i class="ak"></i>' : L.flag.map((c) => `<i style="background:${c}"></i>`).join('');
    const ov = document.createElement('div'); ov.id = 'hpIntro'; ov.innerHTML = `<div class="hpCard" style="--d:${CARD}ms"><div class="hpFlag">${flag}</div><b>${L.name}</b><small>${L.sub}</small></div><div class="hpSkip">tap to skip</div>`;
    if (!document.getElementById('hpIntroCss')) { const st = document.createElement('style'); st.id = 'hpIntroCss'; st.textContent = `
#hpIntro{position:fixed;inset:0;z-index:40;display:flex;align-items:center;justify-content:center;perspective:900px;background:radial-gradient(circle,rgba(26,12,70,.55),rgba(26,12,70,.15) 70%);animation:hpFade var(--d,1300ms) linear forwards;pointer-events:auto}
.hpCard{width:min(72vw,330px);padding:16px 16px 14px;border-radius:24px;background:#fff;text-align:center;box-shadow:0 9px 0 #2a0b57,0 0 0 5px #7e34f2,0 18px 40px rgba(0,0,0,.35);animation:hpCard var(--d,1300ms) cubic-bezier(.25,.8,.25,1) forwards;transform-style:preserve-3d}
.hpFlag{display:flex;flex-direction:column;height:clamp(70px,20vw,96px);border-radius:12px;overflow:hidden;margin-bottom:10px;box-shadow:inset 0 0 0 3px rgba(42,11,87,.15)} .hpFlag i{flex:1;display:block}
.hpFlag i.nor{background:linear-gradient(90deg,transparent 28%,#fff 28%,#fff 31%,#00205b 31%,#00205b 39%,#fff 39%,#fff 42%,transparent 42%),linear-gradient(0deg,transparent 40%,#fff 40%,#fff 44%,#00205b 44%,#00205b 56%,#fff 56%,#fff 60%,transparent 60%),#ba0c2f}
.hpFlag i.ak{background:radial-gradient(circle at 84% 20%,#ffd200 0 5.5%,transparent 6.5%),radial-gradient(circle at 12% 50%,#ffd200 0 3%,transparent 4%),radial-gradient(circle at 22% 56%,#ffd200 0 3%,transparent 4%),radial-gradient(circle at 31% 63%,#ffd200 0 3%,transparent 4%),radial-gradient(circle at 40% 69%,#ffd200 0 3%,transparent 4%),radial-gradient(circle at 43% 86%,#ffd200 0 3%,transparent 4%),radial-gradient(circle at 57% 88%,#ffd200 0 3%,transparent 4%),radial-gradient(circle at 60% 71%,#ffd200 0 3%,transparent 4%),#0f204b}
.hpCard b{display:block;font:400 clamp(32px,10vw,50px)/1 'FoxComic','Lilita One',sans-serif;color:#7e34f2;letter-spacing:.04em;-webkit-text-stroke:.05em #2a0b57;paint-order:stroke fill}
.hpCard small{display:block;margin-top:6px;font:700 clamp(12px,3.4vw,15px)/1.2 'Lilita One',sans-serif;color:#6a5aa0}
.hpSkip{position:fixed;bottom:calc(env(safe-area-inset-bottom,0px) + 54px);left:0;right:0;text-align:center;font:700 13px 'Lilita One',sans-serif;color:rgba(255,255,255,.75)}
@keyframes hpCard{0%{transform:rotateY(-540deg) scale(.3);opacity:0}52%{transform:rotateY(0) scale(1);opacity:1}76%{transform:rotateY(0) scale(1.04);opacity:1}100%{transform:rotateY(0) scale(6);opacity:0}}
@keyframes hpFade{0%,70%{opacity:1}100%{opacity:0}}`; document.head.appendChild(st); }
    document.body.appendChild(ov); ov.addEventListener('pointerdown', () => { S.intro.skip = true; ov.remove(); });
    await new Promise((res) => { const tick = () => { if (!S.intro) return res(); const t = performance.now() - S.intro.t0; if (t >= CARD || (S.intro.skip && !party)) return res(); requestAnimationFrame(tick); }; tick(); });
    ov.remove(); if (S.intro && S.intro.skip && !party) S.intro.t0 = performance.now() - CARD;   // (alone: the sweep starts now)
  },
  introCam(E, THREE, Pp) {   // the sweep: high and wide, looking back up the slope at the sky; round behind him; his riding view (where the follow camera starts)
    const I = S.intro, t = performance.now() - I.t0, u = ss5((t - I.card * 0.75) / (I.sweep - I.card * 0.75)), sl = Math.atan(S.SL);
    const P = (dx, dy, dz) => new THREE.Vector3(Pp.x + dx, Pp.y + dy, Pp.z + dz), b2 = (a, b, c, k) => a.clone().multiplyScalar((1 - k) * (1 - k)).add(b.clone().multiplyScalar(2 * k * (1 - k))).add(c.clone().multiplyScalar(k * k));
    const pos = b2(P(7, 12, -9), P(-13, 8, -13), P(0, 2.6, -6.2), u), look = b2(P(-8, 6, 90), P(4, 0, 26), P(0, 0.7, 4), u);   // (S5: higher and looking out further first: the valley, the forest, the lights and the sky, over the arches)   // (first out over the valley: the night sky, the mountains, the lit slope; then round behind him)
    E.cam(pos, look, u >= 1 ? 8 : 40, 60 - 8 * (1 - u)); if (u >= 1) I.done = true; },
  async run(E) {
    if (S.ran) { S.runN = (S.runN || 0) + 1; this.course(E); } S.ran = true;   // (R2: PLAY AGAIN = a new order)
    this.reset(E); S.phase = 'drop'; fxRoot();
    if (CLS) { clsPost({ cls: 'ready' }); await E.until(() => S.clsGo); }   /* (the class: every phone starts when the teacher presses START) */   // (H33: the answer-button styles are there from the first question)
    await this.intro(E);   // (S4: the location card spins in and zooms into the place; the camera sweeps down to him during the count)
    E.banner('3', '', 700); await E.wait(0.8); E.banner('2', '', 700); await E.wait(0.8); E.banner('1', '', 700); await E.wait(0.8);
    E.banner('GO!', S.loc && S.loc.id === 'alaska' ? `${QN} QUESTIONS · NATURAL JUMPS · ICE CAVE · BIG LINE` : S.loc && S.loc.id === 'norway' ? `${QN} QUESTIONS · PARK · FOREST PATH · FROZEN RIVER` : HP2 ? `${QN} QUESTIONS · RIVER · ROOFS · PIPE · BIG AIR` : `${QN} QUESTIONS · KICKERS · RAILS · PIPE · BIG AIR`, 900); S.phase = 'line'; if (HP2) E.snapCam();   // (Sky Peaks: the ride camera from the first frame after GO; easing in from the sweep left him off the side for two frames)
    const at = (dy = 1.5) => S.a.g.position.clone().setY(S.a.g.position.y + dy);
    let chain = Promise.resolve();   // (the points fly into the total one after another)
    const free = (pts) => { chain = chain.then(() => scoreFly(E, pts, at())).then(() => { S.pts += pts; E.send({ p: Math.min(0.95, S.s / STOP_Z), v: `${S.pts}` }); }); };
    const anchors = (out) => E.around(S.a.g.position.clone().setY(S.a.g.position.y + 0.9), out, 2.3, 1.5);
    const ask = (who, slow, at, lean = 0.32, fn = null) => { S.qAt = at || null; S.qLean = lean; S.qAtFn = fn; return askT(E, { who: `${who} · ${S.hit + 1}/${QN}`, num: `${S.pts} pts`, size: 0.95, anchors, slow }); };
    const over = (z, up) => new E.THREE.Vector3(X(z), -z * S.SL + V(z) + up, z);   // (N14: the point a question's cloud floats over: up above the course at z)
    const pipeQ = () => { const c = E.camera, f = new E.THREE.Vector3(0, 0, -1).applyQuaternion(c.quaternion).setY(0).normalize(); return c.position.clone().addScaledVector(f, 12).add(new E.THREE.Vector3(0, 3.2, 0)); };   /* (D4: in the U-ramp the cloud hangs 12 m ahead of the lens, up over the pipe: always centred on screen, never behind a wall) */
    // (2026-11-26 night, the user: "when youre waiting for answer it is like doing stuff slow mo") while a question is up he keeps riding in slow
    // motion toward the moment it is for (the lip, the end of the rail), timed so he gets there as the clock runs out; an answer = full speed
    const slowTo = (tKey) => Math.max(0.08, Math.min(0.6, tKey / LIMIT));
    const ladder = (r, F) => { const T = pickLv(ladderOf(F), E.combo - 1 + (r.grade === 'perfect' ? 1 : 0), 'air'); return F === 'pipe' ? sideTrick(T) : T; };   // (N7–N8: the streak's level, one of its three tricks at random; 2026-12-08: from the feature's own ladder)
    // the points (2026-11-30, Michal: "one clean, simple rule ... a bigger streak gives more points, answering faster a smaller bonus; show only the
    // total"): a right answer = 100, +50 for every right answer in a row before it (up to +450), + up to 40 for a quick answer; a wrong one = 0.
    // Nothing but the total is shown: no multiplier, no "+points", no chips.
    const score = (r) => { const streak = Math.min(9, Math.max(0, E.combo - 1)), fast = Math.round(40 * Math.max(0, 1 - (r.secs || LIMIT) / LIMIT)); return { pts: 100 + 50 * streak + fast, chip: '' }; };
    // (2026-11-25, the user: "make the congratulation text remove": no PERFECT!/GREAT!/GOOD! pop-ups over Foxino any more; a soft flash, a small
    // shake and the sound only; the trick card (or WIPEOUT! / TOO SLOW!) still says what happened)
    const react = (r) => { try { if (r.ok) { E.flash('rgba(120,255,170,.35)'); E.shake(0.2); E.sfx.star && E.sfx.star(Math.min(3, E.combo)); } else { E.flash('rgba(255,80,100,.45)'); E.shake(0.45); E.sfx.thud && E.sfx.thud(); } } catch (e) {} };
    // a trick decided before the take-off waits in S.pend; one answered in the air goes straight in
    const giveTrick = (tr, oops, phase) => { if (S.phase === phase) { const f = S.air / S.airT; if (tr) S.airTr.push({ ...tr, f0: f + 0.02 }); if (oops) S.bOops = true; } else S.pend = { tr, oops }; };
    for (const F of FEAT) {
      if (F.noQ) { await E.until(() => S.done[F.id] && S.phase !== 'kair'); continue; }   // (Sky Peaks 2: the hop between the two roofs)
      if (F.k === 'kick') {   // a kicker: (2026-12-02, Michal: "ask the question once you jump, not before") the question right after the take-off, the air
        // floating in slow motion while it is up (at most half the flight goes by); a right word = a trick in the rest of the air; a miss = a crash
        await E.until(() => (S.phase === 'kair' && S.kick === F) || (S.phase === 'line' && S.s > F.s + F.len + 3));
        const igJ = F.look === 'igloo';   // (2026-12-01: the IGLOO JUMP: its cloud lower, under the dome; a miss = into the wall, see iglooBonk)
        const left = S.phase === 'kair' ? (1 - S.air / S.airT) * S.airT : 0.3, toWall = igJ && S.gap ? Math.max(0.1, (S.gap.exit - 1.3 - S.s) / Math.max(3, S.v)) : 9;
        const c0 = E.combo; S.asking = true; const r = await ask(F.name, slowTo(Math.min(left * 0.45, toWall * 0.5)), igJ ? over(F.s + F.len + 0.5, 3.0) : S.a.g.position.clone().add(new E.THREE.Vector3(0, 2.2, 6))); S.asking = false; S.hit++; let due = 0;
        const inAir = S.phase === 'kair' && S.kick === F, f = inAir ? S.air / S.airT : 1;
        if (r.ok) { const T = ladder(r, F), sc = score(r, T[5]); if (inAir) S.airTr.push({ T, f0: f + 0.02, f1: 0.95 }); due = sc.pts; trickCard(T[0], 0, false, ''); }
        else if (igJ) { S.igMiss = true; E.combo = 0; trickCard(r.timeout ? 'TOO SLOW!' : 'OUCH!', 0, true); }
        else { if (inAir) { if (S.a.isClip) S.airTr.push({ T: failTrick(c0, F), f0: f + 0.02, f1: 0.995, fail: true }); S.bOops = true; } trickCard(r.timeout ? 'TOO SLOW!' : 'WIPEOUT!', 0, true); }
        react(r); await E.until(() => S.phase !== 'kair'); if (due) free(due);
      } else if (F.k === 'rail') {   // a rail or box: the question on it (sliding on in slow motion); a right word = a slide; a miss = a wobble, then off and down at the end
        // (S2: the question on the approach, in slow motion up to the hop, so the trick (its 270 or shifty on) is known before he gets on)
        await E.until(() => (S.phase === 'line' && S.s >= Math.max(F.a - 1.4 - Math.max(4, S.v) * 1.25, HP2 && S.landS != null ? S.landS + 2.5 : -1e9)) || (S.phase === 'rail' && S.rail === F));
        S.asking = true; const r = await ask(F.name, slowTo(Math.max(0.3, (F.a - 1.4 - S.s) / Math.max(2, S.v))), over(F.a + 2.5, 2.8)); S.asking = false; S.hit++; let due = 0;
        const onIt = S.phase === 'rail' && S.rail === F;
        if (r.ok) { const T = pickLv(RAIL_LV, E.combo - 1 + (r.grade === 'perfect' ? 1 : 0), 'rail'), sc = score(r, T[2]); S.rt = { T, z0: onIt ? S.s : null, rail: F }; due = sc.pts; trickCard(T[0], 0, false, ''); }
        else { S.wob = 1.3; S.railWob = true; S.railFall = true; trickCard(r.timeout ? 'TOO SLOW!' : 'WOBBLE!', 0, true); }
        react(r); await E.until(() => S.phase === 'rail' && S.rail === F); await E.until(() => S.phase !== 'rail'); if (due) free(due);
      } else if (F.k === 'pipe') {   // the U-ramp: a question while he rides up the wall to each of the 3 airs (slow motion, knees loading at the lip)
        for (let i = 0; i < HITS; i++) {
          await E.until(() => S.phase === 'air' && S.pN > i);   /* (2026-12-02: the question once he is in the air, not on the wall) */
          const tKey = S.phase === 'air' ? (1 - S.air / S.airT) * S.airT * 0.45 : 0.3;
          const c0 = E.combo; S.asking = true; const r = await ask(`HALFPIPE AIR ${i + 1}`, slowTo(tKey), null, 0, () => pipeQ());   /* (no camera lean in the U-ramp: it would push him down behind the answer buttons) */ S.asking = false; S.hit++;
          const T = r.ok ? ladder(r, 'pipe') : S.a.isClip ? failTrick(c0, 'pipe') : OOPS;
          if (r.ok) { const sc = score(r, T[5]); S.due = sc.pts; trickCard(T[0], 0, false, ''); } else { S.due = 0; trickCard(r.timeout ? 'TOO SLOW!' : 'WIPEOUT!', 0, true); }
          if (S.phase === 'air' && S.pN === i + 1) { S.trick = T; S.tw0 = Math.min(0.8, S.air / S.airT); S.spin = 0; S.flip = 0; }   /* (landed already: no trick carried to the next air) */
          react(r);
          await E.until(() => S.phase !== 'air' || S.pN > i + 1); if (S.due) free(S.due); S.due = 0;
          E.send({ p: Math.min(0.95, S.s / STOP_Z), v: `${S.pts}` });
        }
      } else if (F.k === 'big') {   // the BIG AIR: question 1 on the run-in (slow motion to the lip), question 2 at the top of the flight (a slow float)
        await E.until(() => S.phase === 'bair' || (S.phase === 'line' && S.s > BIG.s + BIG.len + 3)); let due = 0, failed = false;   /* (2026-12-02: question 1 right after the take-off) */
        { const c0 = E.combo; S.asking = true; const left = S.phase === 'bair' ? (1 - S.air / S.airT) * S.airT : 0.3; const r = await ask(`${BIG.name || 'BIG AIR'} 1`, slowTo(left * 0.28), S.a.g.position.clone().add(new E.THREE.Vector3(0, 2.5, 7))); S.asking = false; S.hit++;
          const inAir = S.phase === 'bair', f = inAir ? S.air / S.airT : 1;
          if (r.ok) { const T = ladder(r, F), sc = score(r, T[5]); if (inAir) S.airTr.push({ T, f0: f + 0.02, f1: 0.95 }); due += sc.pts; trickCard(T[0], 0, false, ''); }   /* (2026-12-08: ONE trick over the whole flight, like a real big air; it used to be two spins in one air) */
          else { failed = true; if (inAir) { if (S.a.isClip) S.airTr.push({ T: failTrick(c0, F), f0: f + 0.02, f1: 0.995, fail: true }); S.bOops = true; } trickCard(r.timeout ? 'TOO SLOW!' : 'WIPEOUT!', 0, true); }
          react(r); }
        await E.until(() => S.phase !== 'line' || S.s > BIG.s + BIG.len + 1);
        if (!failed) { await E.until(() => S.phase !== 'bair' || S.air / S.airT >= 0.52);
          if (S.phase === 'bair') { const c0 = E.combo; S.asking = true; const r = await ask(`${BIG.name || 'BIG AIR'} 2`, slowTo((0.93 - S.air / S.airT) * S.airT * 0.6), S.a.g.position.clone().add(new E.THREE.Vector3(0, 2.5, 7))); S.asking = false; S.hit++; const f = S.air / S.airT;
            // (2026-12-08) question 2 = the landing: right = he spots it and STOMPS it; wrong = the spin slows (the same point of the trick now, but only ~70 %
            // of it done at touch-down): he lands under-rotated and crashes, no second spin glued on
            if (r.ok) { const sc = score(r, 0); due += sc.pts; trickCard('STOMPED IT!', 0, false, ''); }
            else { const tr = S.airTr[S.airTr.length - 1]; if (tr && !tr.fail) { const w = (f - tr.f0) / Math.max(0.05, tr.f1 - tr.f0); if (w < 0.66) { const D = (1 - f) / (0.7 - w); tr.f0 = f - w * D; tr.f1 = tr.f0 + D; } } S.bOops = true; trickCard(r.timeout ? 'TOO SLOW!' : tr && (tr.T[1] || tr.T[2] || tr.T[3]) ? 'UNDER-ROTATED!' : 'WIPEOUT!', 0, true); }
            react(r); } }
        else S.hit++;   /* (a crash on question 1: no second trick in that air) */
        await E.until(() => S.phase !== 'bair'); if (due) free(due);   /* (R2: no waiting for the count-ups here: a section can follow the big air) */
      }
    }
    S.fin = true;   // (R2: every section done: he rides out to the finish and stops, whatever came last)
    await chain; E.send({ p: 1, v: `${S.pts}` });
    await E.until(() => S.phase === 'stop');
    { const tc = document.getElementById('trickCard'); if (tc) tc.classList.add('out'); }   /* (2026-11-30: the last trick's ribbon makes way for the total) */
    E.banner(`${S.pts}`, 'POINTS', 1800); { const bn = document.getElementById('banner'); if (bn) bn.classList.add('cm-lift'); }   /* (2026-11-26: the finish is clear: the points call-out sits high, over the sky, so his cheer shows) */ E.cine(true); E.shake(0.3);
    await E.wait(2.4); E.cine(false);
    if (CLS) { clsFlush(true); clsPost({ cls: 'up', m: { t: 'fin', pts: S.pts, right: E.right, asked: E.asked } }); }   /* (the class board: this run is done) */
    E.finish({ score: S.pts, shown: `${S.pts}`, unit: 'points', better: 'high', line: `${QN} questions` });
  },
  // a wipeout (a wrong word or the clock ran out): he goes down, slides, gets up; the streak is gone
  wipe(E) { if (S.fall > 0) return; const dr = S.a && S.a.dur; S.fall = dr ? Math.max(FALL, (S.fallBack && dr.wipeout_back ? dr.wipeout_back : dr.wipeout || FALL) - 0.1) : FALL; E.combo = 0; E.shake(0.55); E.spray.emit(S.a.g.position, 36, 0, 2.2, 2, 2.4); try { E.sfx.thud && E.sfx.thud(); } catch (e) {} },
  // takeoff from a kicker: a parabola from the lip down to the slope (heights over the slope line)
  takeoff(E, ph, K) { S.tc = null; S.phase = ph; S.air = 0; S.airT = K.T; S.airH = K.H; S.lip = K.lip; S.airN = (S.airN || 0) + 1; S.airTr = []; S.bOops = false; S.trick = null;
    if (S.pend) { if (S.pend.tr) S.airTr.push(S.pend.tr); if (S.pend.oops) S.bOops = true; S.pend = null; } S.ok8 = S.bOops ? 0.8 : 1; E.spray.emit(S.a.g.position, 16, 0, 3, 3, 1.6);
    // (Sky Peaks 2: a fixed flight: from where he leaves the lip to lip + D, whatever his speed or answer, so the cabin, the rings, the gap and the
    // step are always cleared the same way; the slow motion of a trick or a question slows the whole flight evenly)
    S.fK = HP2 && K.D ? K : null; if (S.fK) { S.fz0 = S.s; S.fD = K.s + K.len + K.D - S.s; S.fLand = K.land || 0; S.v = K.D / K.T; S.dipK = 0; S.splash = false; S.ringsLit = {}; if (K.roof) S.fall = 0; if (K.noQ && E.combo > 0) S.airTr.push({ T: ['', 0, 0, 0, Math.random() < 0.5 ? 'melon' : 'indy', 0], f0: 0.06, f1: 0.94 });   /* (the hop over the lane: no question; on a streak a quick grab) */ if (HP2) hpTakeoff(E, K); } },
  update(E, dt, rdt) {
    if (HP2 && S.hpW) S.hpW.update(rdt); if (HP2) hpJumpTick(E, rdt);   // (first, in every phase: the menu, the countdown, the class board and the podium too; from the start line the camera sees down the whole course)
    if (CAST) { if (S.castM) S.castM.update(E, dt, rdt); return; }
    const a = S.a; if (!a) return; if (S.pod && S.pod.on) { S.pod.update(dt, rdt); return; }   /* (the podium scene places the riders and drives the camera) */ const t = E.T, { THREE } = E;
    let y = 0, roll = 0, pitch = 0, P, act = null;
    if (S.phase === 'menu' || S.phase === 'drop') {
      S.s = 1; S.d = 0; S.v = 4; y = 0;
      a.g.position.set(0, -S.s * S.SL, S.s); a.g.rotation.set(0, 0, 0); a.g.rotateX(SLA());
      if (a.isClip) { a.want('stance_idle'); a.update(dt || rdt); } else { a.pose(this.ridePose(t, 0), 8, rdt); a.update(); }
      const Pp = a.g.position, ang = HP2 ? 0.34 + 0.22 * Math.sin(t * 0.25) : t * 0.15 + 0.6;   // (Sky Peaks, lead: "turn the menu camera so the cabin, pines and blue sky are behind him": from his downhill right, low, looking up the hill to the hut)
      bannerFade(E, rdt); lookTick(E); if (S.phase === 'drop' && S.intro) this.introCam(E, THREE, Pp); else if (HP2) E.cam(new THREE.Vector3(Pp.x + Math.cos(ang) * 5.4, Pp.y + 0.45, Pp.z + Math.sin(ang) * 5.4), new THREE.Vector3(Pp.x - 0.4, Pp.y + 1.25, Pp.z - 0.3), 3, 50); else E.cam(new THREE.Vector3(Pp.x + Math.cos(ang) * 3.6, Pp.y + 1.5, Pp.z + Math.sin(ang) * 3.6), new THREE.Vector3(Pp.x, Pp.y + 0.8, Pp.z), 3, 50);
      E.focusAt = Pp; E.focus = 4; E.hud('0', 'SNOWBOARD'); if (S.ghost && E.MP.on) this.friendGhost(E, t, rdt); viewLod(E); return;
    }
    S.s += S.v * dt;
    if (S.fall > 0) { S.fall = Math.max(0, S.fall - dt); const k = 1 - S.fall / FALL; S.fr = a.isClip && (a.clips || []).includes('wipeout') ? 0 : 1.35 * (k < 0.18 ? k / 0.18 : k < 0.62 ? 1 : 1 - (k - 0.62) / 0.38); } else S.fr = 0;   // (down, sliding, back up)
    if (S.phase === 'cross' || S.phase === 'out') {
      // from one lip across the flat to the other lip (u: 0 -> 1)
      if (!S.pr) { const lv = Math.min(11, E.combo); S.pr = HP2 ? pipeRun(4.48 + lv * 0.224, 1.36 + lv * 0.071) : pipeRun(3.2 + lv * 0.16, 1.15 + lv * 0.06); }   /* (Sky Peaks 2: the airs 40 % higher, the time as a body under the same gravity) */   // (S1: this crossing's physics, for the air it leads to)
      S.u += dt / S.pr.Tc * (S.fall > 0 ? 0.55 : 1); S.v = E.damp(S.v, 6.5 * (1 + Math.min(6, E.combo) * 0.025), 2.5, dt);   /* (R2: a fast entry (after the big air) settles to the pipe's speed) */
      const u = Math.min(1, S.u), aa = S.pr.aAt(u), [lat, hh, wa] = S.pr.A.at(aa);
      S.d = S.side * lat; y = hh; roll = Math.sign(S.d) * Math.abs(wa) * (1 - 0.28 * smoothStep(Math.abs(wa) / (Math.PI / 2)));   // (he leans with the wall, a little less near the top)
      S.pHead = S.side * Math.atan2(S.pr.vAt(aa), Math.max(2, S.v)) - S.side * 0.24 * ss5((u - 0.76) / 0.24); S.pRoll = roll;   /* (N4: he starts turning his shoulders before the lip) */   // (his heading: where he really goes, across and down the pipe)
      S.wob = Math.max(0, S.wob - dt);
      P = S.fall > 0 ? this.ridePose(t, 1) : S.wob > 0 ? E.SP.wobble(t) : this.ridePose(t, Math.sin(Math.PI * u));
      if (Math.abs(S.d) < S.FLAT && dt > 0.002) E.spray.emit(a.g.position, 1, 0, 0.8, 0, 0.8, 0.09);
      if (S.pN >= HITS && S.u >= 0.5) { S.phase = 'line'; S.d = 0; }   // (the 3 pipe airs done: straight down the middle to the big air)
      else if (S.u >= 1) { const lv = Math.min(11, E.combo); S.pRoll0 = S.pRoll; S.phase = 'air'; S.airN = (S.airN || 0) + 1; S.pN++; S.air = 0; S.airT = HP2 ? 1.36 + lv * 0.071 : 1.15 + lv * 0.06; S.airH = HP2 ? 4.48 + lv * 0.224 : 3.2 + lv * 0.16; S.trick = S.nextTrick || null; S.nextTrick = null; S.tw0 = S.trick ? 0.1 : null; S.tc = null; E.spray.emit(a.g.position, 14, 0, 3, 0, 1.6); }
    } else if (S.phase === 'air') {
      const T = S.trick, TA = T && T !== OOPS && a.isClip, t0 = S.tw0 ?? 0.42, t1 = T && T.fail ? 0.995 : 0.95, w0 = (S.air / S.airT - t0) / (t1 - t0), sl = TA && w0 >= 0 && w0 < 1 ? slowFor(t1 - t0) : 1;
      S.air += dt * sl; const f = Math.min(1, S.air / S.airT);   // (a trick on: the air in gentle slow motion)
      S.d = S.side * (W() + 0.25 * Math.sin(Math.PI * f));
      y = S.R + S.WALLV + 4 * S.airH * f * (1 - f) * (S.trick === OOPS ? 0.55 : 1);   // (S1: from the lip's top, no drop)
      { const vL = S.pr ? S.pr.vL : 11, r0 = S.pRoll0 ?? S.side * 1.13; S.pHead = S.side * Math.atan2(vL * (1 - 2 * f), Math.max(2, S.v)); roll = r0 * (1 - Math.sin(Math.PI * f)); }   // (S1: up, over the top facing down the pipe, down: one smooth turn; upright at the top)
      // the trick: spins round the vertical, flips; a grab in the middle (the new rider: wind-up, turn + grab, spot the landing)
      const w = (f - t0) / (t1 - t0), TT = TA ? trickAt(T, w, !!T.fail) : null; if (TT) S.tc = [TT.clip, (a.dur && a.dur[TT.clip] || 1) / Math.max(0.12, TT.frac * (t1 - t0) * S.airT / slowFor(t1 - t0))]; else S.tc = null;
      const k = TT ? TT.k : T ? smoothStep(w) : 0;
      S.spin = T ? T[1] * Math.PI * 2 * k : 0; S.flip = T ? (T[2] + (a.isClip ? T[3] : 0)) * Math.PI * 2 * k : 0;   /* (a cork = an off-axis flip with the spin) */ S.cork = T ? Math.min(2, T[3]) * 0.55 * Math.sin(Math.PI * k) : 0;
      if (T && T !== OOPS && !T.fail && k > 0.02 && k < 0.99) act = { T, k };
      P = T && T !== OOPS && k > 0.08 && k < 0.93 ? this.grabPose(t, T[4], Math.min(1, Math.sin(Math.PI * k) * 1.6)) : this.ridePose(t, 0.6 + (f < 0.12 || f > 0.88 ? 0.4 : 0));
      if (f >= 1) { if (HP2) { const r = Math.atan2(Math.sin(S.spin), Math.cos(S.spin)), sg = Math.sign(S.spin); if (Math.abs(r) > 0.3) { S.head = (S.head || 0) + (sg > 0 ? (r > 0 ? r - 2 * Math.PI : r) : (r < 0 ? r + 2 * Math.PI : r)); S.revT = 0.7; } }   /* (Sky Peaks 2: a 1080 lands switch: he pivots back round) */ S.phase = 'cross'; S.u = 0; S.side = -S.side; S.pr = null; if (HP2) hpLand(E, null, false); if (S.trick && S.trick !== OOPS && !S.trick.fail && S.a.smile) S.a.smile(0.9);   /* (F5: a clean trick landing = a smile) */ S.spin = 0; S.flip = 0; S.landT = 0.42; E.shake(0.25); E.spray.emit(a.g.position, 20, 0, 2.5, 0, 2); if (S.trick === OOPS || (S.trick && S.trick.fail)) { S.fallBack = !S.trick[1]; this.wipe(E); } S.tc = null; }
    } else if (S.phase === 'line' || S.phase === 'rail' || S.phase === 'end') {
      // the course down the middle: speed up for the kickers, steady over the rail, slower into the pipe, flat out to the big air
      const z = S.s, late = !S.b1 && z > BIG.s - 32 && z < BIG.s + BIG.len; let tv = late ? 15 : z >= PIPE_A - 4 && S.pN < HITS ? 6.5 : 8.5; if (S.phase === 'end') tv = 0;   /* (R2: flat out on the big air's run-in, slower into the pipe, wherever they are) */
      tv *= (1 + Math.min(6, E.combo) * 0.025) * (S.fall > 0 ? (HP2 && S.done.k4 && roofAt(z) ? 0.25 : 0.4) : 1); if (HP2 && S.fall <= 0 && S.phase === 'line') { const Kr = KICKS.find((K) => K.D && !S.done[K.id] && z > K.s - 26 && z < K.s + K.len); if (Kr) tv = Kr.D / Kr.T; else if (late && BIG.D) tv = BIG.D / BIG.T; }   /* (Sky Peaks 2: onto each lip at the speed of its flight) */   // (the streak: up to 15 % faster; a wipeout: slowed right down)
      S.v = S.v < tv ? Math.min(tv, S.v + (late ? 3.6 : HP2 && S.done.k4 && roofAt(z) ? 7 : 3) * dt) : Math.max(tv, S.v - (S.phase === 'end' ? 6 : S.fall > 0 ? 7 : 3) * dt);
      const cA = S.phase === 'line' && S.fall <= 0 ? carveAmp(z) : 0; S.cT = (S.cT || 0) + dt * 1.9 * S.v / 8.5; const dT = cA * Math.sin(S.cT); S.cAx = -dT * Math.pow(1.9 * S.v / 8.5, 2); S.d = E.damp(S.d, dT, 3, dt); y = pipeY(Math.abs(S.d)); S.wob = Math.max(0, S.wob - dt);   // (N3: carving turns, not a dead straight line)
      let crouch = 0.25;
      if (S.phase === 'rail') {
        const R = S.rail || RAIL, top = R.look === 'box' ? 0.02 : 0.07;
        const RT = S.rt, tg = RT ? RT.T[1] : 0, sg = Math.sign(tg) || 1, zin = RT && RT.z0 != null ? RT.z0 : R.a - 1.4, fin = Math.max(0, Math.min(1, (z - zin) / 2.4)), fout = Math.max(0, Math.min(1, (z - (R.b - 1)) / 3));
        { const base = RT && RT.T[4] === '270' ? -2 * Math.PI * sg : 0, tgE = tg + base, y1 = RT && RT.T[5] === '270' ? tgE + sg * 1.5 * Math.PI : (Math.abs(tg) > 2 ? tg + Math.PI : 0) + base;   // (S2: the trick's turn on the hop, its turn off; 2026-12-08: a 270 on turns from his heading (0) the long way round to the slide (tg − one turn), it used to start from a 180° snap)
          S.railYaw = fout > 0 ? tgE + (y1 - tgE) * ss5(fout) : tgE * ss5(fin); S.railClip = !RT ? 'ride' : RT.T[4] === 'shifty' && fin < 0.85 ? 'shifty' : RT.T[3];
          if (RT && RT.z0 != null && z < RT.z0 + 2.4) y += 0.3 * Math.sin(Math.PI * fin);   // (a trick decided on the rail: a little hop into it)
          if (RT && RT.T[3] === 'press' && !(a.has && a.has.press)) pitch -= 0.22 * Math.min(fin, 1 - fout);   // (no press clip yet: the whole rider tips onto the nose)
          if (S.railWob) S.wob = Math.max(S.wob, 0.6); }
        if (z < R.a + 1) { const f = smoothStep((z - (R.a - 1.4)) / 2.4); y = (railH(R, z) + top) * f + 0.45 * Math.sin(Math.PI * f); }
        else if (z < R.b - 1) { y = railH(R, z) + top; pitch = R.arch ? Math.atan(R.arch * Math.PI / (R.b - R.a) * Math.cos(Math.PI * (z - R.a) / (R.b - R.a))) : 0; if (dt > 0.002 && Math.random() < 0.5) E.spray.emit(a.g.position, 1, 0, 0.6, 0, 0.5, 0.07); }
        else { const f = Math.min(1, (z - (R.b - 1)) / 3); y = (railH(R, R.b - 1) + top) * (1 - f) + 0.5 * Math.sin(Math.PI * f); if (f >= 1) { S.phase = 'line'; S.landT = 0.42; { const ry = S.railYaw || 0; S.head = (S.head ?? ry) - (ry - Math.atan2(Math.sin(ry), Math.cos(ry))); }   /* (2026-12-08: keep the heading where it is (it trails the rail's yaw a little) and only take the whole turns off: the old line jumped it onto the yaw, a 40-80° snap after a 270 out) */ S.rt = null; S.railWob = false; S.railYaw = 0; S.railClip = ''; E.shake(0.2); E.spray.emit(a.g.position, 14, 0, 2, 0, 1.5); if (S.railFall) { S.railFall = false; this.wipe(E); } else if (S.a.smile) S.a.smile(0.9); }   /* (F5: off a rail cleanly = a smile) */ }
        crouch = 0.5; if (S.wob > 0) roll += Math.sin(t * 9) * 0.12 * Math.min(1, S.wob);
      } else if (S.phase === 'line') {
        for (const K of [...KICKS, BIG]) if (z >= K.s && z < K.s + K.len) { y += kickH(K, z); pitch = Math.atan(kickSlope(K, z)); crouch = HP2 ? 0.6 + 0.4 * (z - K.s) / K.len : 0.4 + 0.5 * (z - K.s) / K.len; }
        if (HP2 && S.done.k4) { const B = roofAt(z); if (B) { const a = Math.max(B.z0, z - 0.2), b = Math.min(B.z1, z + 0.2); y += roofH(z); pitch = Math.atan((roofH(b) - roofH(a)) / (b - a)); if (dt > 0.002 && Math.random() < 0.3) E.spray.emit(S.a.g.position, 1, 0, 0.7, 0, 0.7, 0.09); } }   // (along the roof's pressed ridge snow)
        const K = KICKS.find((k) => !S.done[k.id] && z >= k.s + k.len), R = RAILS.find((r) => !S.done[r.id] && z >= r.a - 1.4);
        if (K) { S.done[K.id] = 1; S.kick = K; this.takeoff(E, 'kair', K); }
        else if (R) { S.done[R.id] = 1; S.rail = R; S.phase = 'rail'; }
        else if (!S.p1 && z >= PIPE_A) { S.p1 = 1; S.phase = 'cross'; S.u = 0.5; S.side = 1; S.pT = 0; }
        else if (!S.b1 && z >= BIG.s + BIG.len) { S.b1 = 1; this.takeoff(E, 'bair', BIG); }
        else if (S.fin && z >= STOP_Z - 12) S.phase = 'end';   // (R2: past the last section: slow down to the finish)
        if (S.phase === 'kair' || S.phase === 'bair') y = pipeY(0) + S.lip;
      } else if (S.v < 0.4) { S.phase = 'stop'; S.v = 0; }
      if (S.phase === 'line' || S.phase === 'end') { pitch += Math.atan(Vd(z)); roll = -Math.max(-0.35, Math.min(0.35, Math.atan(S.v * S.v * Xdd(z) / 9.8))) - Math.max(-0.38, Math.min(0.38, 0.9 * Math.atan((S.cAx || 0) / 9.8))); if (Math.abs(S.cAx || 0) > 2.2 && dt > 0.002 && Math.random() < 0.6) E.spray.emit(a.g.position, 2, -Math.sign(S.cAx) * 1.2, 0.9, 0, 0.9, 0.1); }   // (leaning into the route's turns and into each carve; snow off the edge at the hardest part)   // (R3: over the rolls; leaning into the route's turns)
      P = S.fall > 0 ? this.ridePose(t, 1) : S.wob > 0 ? E.SP.wobble(t) : S.phase === 'stop' ? E.SP.cheer(t) : this.ridePose(t, crouch);
      if (S.phase === 'line' && Math.abs(S.d) < 1 && dt > 0.002 && Math.random() < 0.4) E.spray.emit(a.g.position, 1, 0, 0.8, 0, 0.8, 0.09);
    } else if (S.phase === 'kair' || S.phase === 'bair') {
      const f0 = S.air / S.airT, on = a.isClip && S.airTr.find((tr) => f0 > tr.f0 && f0 < tr.f1);
      const ap = S.fK && S.fK.apex ? (S.fK.apex.z - S.fK.s - S.fK.len) / S.fK.D : 0.43, top = S.fK && !S.asking ? 1 - 0.4 * Math.exp(-Math.pow((f0 - ap) / 0.07, 2)) : 1;   // (Sky Peaks 2: a short slow moment at the top of the flight)
      S.air += dt * (on ? slowFor(on.f1 - on.f0) : 1) * top * (S.fK && S.fK.dip && S.bOops && f0 > 0.42 && f0 < 0.9 ? 0.8 : 1); const f = Math.min(1, S.air / S.airT);   // (a trick on: the air in gentle slow motion)
      S.d = E.damp(S.d, 0, 3, dt); S.ok8 = E.damp(S.ok8 ?? 1, S.bOops ? 0.8 : 1, 5, dt);
      if (S.fK) { const D = S.fK.dip, L = S.fLand, m = D ? 1 : 1 - (1 - S.ok8) * ss5((f - 0.5) / 0.3); S.s = S.fz0 + S.fD * f; y = S.lip * (1 - f) + L * f + 4 * S.airH * f * (1 - f) * m; pitch = 0.6 * Math.atan((-S.lip + L + 4 * S.airH * (1 - 2 * f) * m) / Math.max(2, S.fD)) * (1 - ss5((f - 0.62) / 0.33)); hpAirTick(E, f);
        if (D) { S.dipK = E.damp(S.dipK || 0, S.bOops ? 1 : 0, 14, dt); y -= S.dipK * D.d * (f < D.f ? ss5((f - D.f0) / (D.f - D.f0)) : Math.pow(1 - (f - D.f) / (1 - D.f), 2)); if (S.bOops && !S.splash && f >= D.f - 0.01) { S.splash = true; hpSplash(E); } } }   // (the river's wrong answer: down onto the water by the far bank, a big splash, and he skips off it like a stone onto the snow)
        // (Sky Peaks 2: the fixed flight; a wrong answer lowers only its second half: the cabin, the rings and the gap are cleared the same way)
      else { y = S.lip * (1 - f) + 4 * S.airH * f * (1 - f) * S.ok8; pitch = 0.6 * Math.atan((-S.lip + 4 * S.airH * (1 - 2 * f) * S.ok8) / Math.max(2, S.v * S.airT)) * (1 - ss5((f - 0.62) / 0.33)); }   // (N6: nose up off the lip, level over the top, flat to the slope for the landing)
      S.spin = 0; S.flip = 0; S.cork = 0; S.tc = null;
      for (const tr of S.airTr) { const w = (f - tr.f0) / Math.max(0.05, tr.f1 - tr.f0), TT = a.isClip ? trickAt(tr.T, w, !!tr.fail) : null, k = TT ? TT.k : smoothStep(w);
        // (the latest trick that has started decides the clip; a trick done early in the big air goes back to the calm air pose, not spotting a landing)
        if (TT && w > 0) { const early = tr.f1 < 0.8, cl = TT.clip === 'spot_land' && early ? 'air_tuck' : TT.clip;
          S.tc = w >= 1 ? (tr.fail ? S.tc : [early || f <= 0.82 ? 'air_tuck' : 'spot_land', 1]) : [cl, (a.dur && a.dur[cl] || 1) / Math.max(0.12, TT.frac * (tr.f1 - tr.f0) * S.airT / slowFor(tr.f1 - tr.f0))]; }
        if (tr.fail) S.fallBack = !tr.T[1]; S.spin += tr.T[1] * Math.PI * 2 * k; S.flip += (tr.T[2] + (a.isClip ? tr.T[3] : 0)) * Math.PI * 2 * k; S.cork += Math.min(2, tr.T[3]) * 0.55 * Math.sin(Math.PI * k); if (k > 0.02 && k < 0.99) act = { T: tr.T, k }; }
      P = act && act.T[4] && act.k > 0.08 && act.k < 0.93 ? this.grabPose(t, act.T[4], Math.min(1, Math.sin(Math.PI * act.k) * 1.6)) : this.ridePose(t, 0.6 + (f < 0.12 || f > 0.88 ? 0.4 : 0));
      if (f >= 1) { const big = S.phase === 'bair'; if (!S.bOops && S.airTr.length && S.a.smile) S.a.smile(big ? 1.6 : 0.9);
        // (2026-12-08) a half-turn spin (180, 540, 900) lands switch: the heading takes the spin over and he pivots back round the same way (a revert)
        // instead of the old one-frame snap (a crash too: the live check found a failed 540 snapping 180° as he went down)
        { const r = Math.atan2(Math.sin(S.spin), Math.cos(S.spin)), sg = Math.sign(S.spin); if (Math.abs(r) > 0.3) { S.head = (S.head || 0) + (sg > 0 ? (r > 0 ? r - 2 * Math.PI : r) : (r < 0 ? r + 2 * Math.PI : r)); S.revT = 0.7; } } S.phase = big && !HP2 && S.lastF && S.lastF.k === 'big' ? 'end' : 'line'; S.spin = 0; S.flip = 0; S.cork = 0; S.landT = 0.42; S.wob = 0; if (S.bOops) this.wipe(E); E.shake(big ? 0.5 : 0.3); E.spray.emit(a.g.position, big ? 40 : 22, 0, 2.5, 3, 2.4); if (S.fK) { hpLand(E, S.fK, big); S.landS = S.s; S.fK = null; } }
    } else { P = E.SP.cheer(t); y = pipeY(Math.abs(S.d)); }
    // place: on the wall the board stands on the wall (roll), on a kicker it tips up, in the air the trick turns him
    if (S.gap && S.gap.kind === 'rockgap' && dt > 0 && inGap(S.s + 10) && Math.random() < dt * 1.6) { const z = S.s + 6 + Math.random() * 16, k = gapClose(z); if (k > 0.4) { const sd = Math.random() < 0.5 ? -1 : 1, hw = gapHW(z), x = X(z) + sd * (hw + 1.4); E.spray.emit(new THREE.Vector3(x, gY(x, z) + 1.2 + 11 * k * 0.95, z), 10, -sd * 1.1, -0.4, 0, 1.4, 0.18); } }   // (R4: snow drifting off the rock tops)
    if (S.cave) { const cz = E.camera.position.z, C = S.cave, k = Math.max(0, Math.min(1, (cz - (C.m1 - 6)) / 6)) * (1 - Math.max(0, Math.min(1, (cz - (C.m1 + 4)) / 10))); let dv = S.caveDark;
      if (!dv && k > 0) { const cvs = E.renderer.domElement; dv = S.caveDark = document.createElement('div'); dv.style.cssText = 'position:fixed;inset:0;pointer-events:none;background:radial-gradient(ellipse at 50% 55%,rgba(4,10,24,.25) 30%,rgba(2,6,16,.85) 100%);opacity:0'; cvs.parentNode.insertBefore(dv, cvs.nextSibling); }
      if (dv) dv.style.opacity = (k * 0.85).toFixed(3); }   // (W2 rev: the short darker moment as he rides into the rock)
    viewLod(E);
    if (S.cave && S.dd0) { const cz = E.camera.position.z, C = S.cave; E.drawDist = cz > C.m1 - 5 && cz < C.m2 - 2 ? Math.min(S.dd0, Math.max(50, C.m2 - cz + 35)) : cz > C.m1 - CAVE_RAMP - 14 && cz <= C.m1 - 5 ? Math.min(S.dd0, 112) : S.dd0; }   /* (W2 rev: down the ramp the ridge over the cave hides the far course: draw a little less) */   // (W2: inside the cave the walls hide the slope: draw only up to a little past the exit)
    if (S.gap && S.gap.kind === 'igloo' && S.dd0) { const cz = E.camera.position.z, G = S.gap, inIg = cz > G.ent - 1 && cz < G.exit - 1; E.drawDist = inIg && IG.t < 0 ? Math.min(S.dd0, 45) : IG.t >= 0 && IG.t < 1.2 ? Math.min(S.dd0, 45 + (S.dd0 - 45) * IG.t / 1.2) : cz > G.ent - 30 && cz <= G.ent - 1 ? Math.min(S.dd0, 112) : S.dd0; if (IG.inside) for (const o of IG.inside) o.visible = cz > G.ent - 3 && cz < G.exit + 4; }   // (W3: inside, before the wall breaks, the outside can't be seen; the cosy props only once you're in)
    if (S.gap && S.gap.kind === 'igloo' && !IG.warm && !IG.cut && S.a && S.a.g && IG.grp) { IG.warm = true; try { holeShot(E, true); } catch (e) {} }   // (2026-12-01: early in the run, not at the wall)
    if (S.gap && S.gap.kind === 'igloo') { if (!IG.cut && !IG.bonk && S.s >= S.gap.exit - 1.3) { if (S.igMiss) iglooBonk(E); else iglooCut(E); } iglooTick(E, dt); iglooFire(E, dt); bonkTick(E, rdt); }   // (R6, R8: the campfire; 2026-12-01: through the wall as a body-shaped hole, or BONK)
    const wx = X(S.s) + S.d; a.g.position.set(wx, -S.s * S.SL + y + V(S.s), S.s);   // (R3: on the route: its swing sideways, its rolls)
    const dd = dt > 1e-5 ? (wx - (S.dPrev ?? wx)) / dt : 0; S.dPrev = wx;   // (he faces where he goes: down the route's turns too)
    S.pT = (S.pT ?? 9) + rdt; S.head = (S.phase === 'cross' || S.phase === 'air') && S.pHead != null && S.fall <= 0 ? E.damp(S.head || 0, S.pHead, S.revT > 0 ? 5 : S.pT < 0.7 ? 6 : 15, rdt) :   /* (S1: a gentle carve into the first crossing) */ E.damp(S.head || 0, S.phase === 'air' ? S.side * 1.25 : S.phase === 'rail' ? (S.railYaw ?? 0) : Math.atan2(dd, Math.max(2, S.v)), S.revT > 0 ? 5 : 10, rdt);   /* (2026-12-08: a revert after a switch landing turns a little slower) */
    if (S.revT > 0) S.revT -= rdt;
    S.pitch = E.damp(S.pitch || 0, pitch, 12, rdt);
    a.g.rotation.set(0, 0, 0); a.g.rotateX(SLA()); a.g.rotateZ(roll); a.g.rotateY(S.head); a.g.rotateX(-S.pitch); if (S.fr) a.g.rotateZ(S.fr);
    if ((S.phase === 'line' || S.phase === 'end' || S.phase === 'cross') && !S.fall) { a.g.updateMatrixWorld(true); let pen = 0; const BV = S.bv || (S.bv = new THREE.Vector3());   // (N5: the board never in the snow)
      for (const [lx, lz] of [[0, -0.78], [0, 0.78], [-0.14, 0], [0.14, 0]]) { BV.set(lx, 0.02, lz).applyMatrix4(a.g.matrixWorld); const inP = BV.z > PIPE_A && BV.z < PIPE_B && Math.abs(BV.x - (S.pipeX || 0)) < W() + DECK; const gy = inP ? -BV.z * S.SL + V(BV.z) + pipeY(Math.abs(BV.x - (S.pipeX || 0))) : gY(BV.x, BV.z); pen = Math.max(pen, gy - BV.y); }
      if (pen > 0.005) a.g.position.y += Math.min(0.6, pen); }
    if (a.fox) a.fox.root.rotation.x = E.damp(a.fox.root.rotation.x, AIRS[S.phase] || S.phase === 'stop' || S.phase === 'menu' || S.phase === 'drop' ? 0 : LEAN, 6, rdt);   // (riding: his body a little forward over the board, the board stays flush)
    if (AIRS[S.phase]) { a.g.rotateY(S.spin); a.g.rotateZ(S.cork || 0); a.g.rotateX(S.flip); }
    const air = !!AIRS[S.phase], gkk = act ? Math.min(1, Math.sin(Math.PI * act.k) * 1.6) : 0;
    if (a.isClip) { S.landClk = air ? 0.75 : Math.max(0, (S.landClk || 0) - dt);
      if (air) S.wasOops = S.phase === 'air' ? S.trick === OOPS : S.bOops; if (S.fall > 0) S.landClk = 0.4;
      if (a.has) S.noSpot = !a.has.spot_land; if (S.tc && /^grab_/.test(S.tc[0])) S.lastGrab = S.tc[0];
      const pumpOn = S.phase === 'cross' && S.pr && S.u > 0.5 && Math.abs(S.d) > S.FLAT - 0.6, st = { pump: pumpOn ? Math.max(0.7, Math.min(2, ((a.dur && a.dur.pump) || 1) / Math.max(0.2, (1 - S.u) * S.pr.Tc))) : HP2 ? hpPump(a) : 0, has: a.has || (a.has = Object.fromEntries((a.clips || []).map((c) => [c, 1]))), fall: S.fall > 0, rail: S.phase === 'rail', railClip: S.railClip || 'ride', lastGrab: S.lastGrab || '', ph: air ? 'air' : S.phase === 'stop' ? 'stop' : 'cross', u: S.phase === 'cross' ? S.u : 0.5, air: S.air / S.airT, tr: act ? act.T[0] : '', gk: act && act.T[4] ? act.T[4] : '', gkk: act ? act.k : 0, gs: 1.2 / Math.max(0.3, 0.5 * S.airT), landT: !air && S.landClk > 0 && S.landClk < 0.75 ? S.landClk : 0, oops: S.wasOops, roll, tc: S.tc, fallBack: !!S.fallBack };
      const [cl, sp] = clipFor(st); if (cl !== S.clip) { S.clip = cl; a.want(cl, cl.startsWith('grab_') ? 0.1 : 0.18, sp); } a.update(dt); S.clipSt = st; }
    else { a.pose(P, 12, rdt); a.update(); }
    { const st = { ph: S.phase, s: S.s, d: S.d, y: a.g.position.y + S.s * S.SL - V(S.s), roll, head: S.head, pitch: S.pitch, fr: S.fr || 0, spin: S.spin, flip: S.flip, cork: S.cork || 0, tr: act ? act.T[0] : S.phase === 'air' && S.trick === OOPS ? 'OOPS' : '', gk: act && act.T[4] ? act.T[4] : '', gkk, pts: S.pts, n: S.airN || 0, cl: S.clip || '', cs: S.clipSt ? clipFor(S.clipSt)[1] : 1 }; E.mpSend(st); if (CLS) clsSample(st); }
    if (S.ghost && E.MP.on) this.friendGhost(E, t, rdt);
    else if (S.ghost && E.friend && E.friend.p != null) { const gs = E.friend.p * S.L; S.ghost.g.visible = true; S.ghost.g.position.set(X(gs) - S.d * 0.8, -gs * S.SL + V(gs) + pipeY(Math.abs(S.d * 0.8)), gs); S.ghost.g.rotation.set(0, 0, -Math.sign(S.d) * wallAng(Math.abs(S.d * 0.8))); S.ghost.pose(this.ridePose(t + 1, 0.5), 8, rdt); S.ghost.update(); }
    const nx = FEAT.find((f) => (f.k === 'pipe' ? !(S.pN >= HITS && S.phase !== 'cross' && S.phase !== 'air') : f.k === 'big' ? !S.b1 || S.phase === 'bair' : !S.done[f.id] || (S.kick === f && S.phase === 'kair') || (S.rail === f && S.phase === 'rail')));
    const where = !nx ? 'FINISH' : nx.k === 'big' ? (BIG.name || 'BIG AIR') : nx.k === 'pipe' ? `HALFPIPE · AIR ${Math.min(HITS, S.pN + (S.phase === 'air' ? 0 : 1))} OF ${HITS}` : nx.name;
    E.hud(`${Math.round(S.shown ?? S.pts)}`, where); E.progress(Math.min(1, S.s / STOP_Z));
    this.camera(E, rdt);
  },
  // (2026-11-25, the user: "animate the character when he's driving forward so he has knees bent and looking focused with his hands more from
  // his body; look up some snowboard poses") a real riding stance (the guides: knees and ankles flexed, low and centred over the board, head up
  // looking ahead down the hill, shoulders in line with the board, the front hand out over the nose and the back hand out over the tail for
  // balance). Slow, small breathing and arm sway only: lively, never jittery. crouch 0..1 = how low (deeper into a take-off or a landing).
  ridePose(t, crouch) { const p = { y: 0, tail: 0 }; for (const j of ['hips', 'spine', 'neck', 'head', 'armL', 'elbowL', 'armR', 'elbowR', 'legL', 'kneeL', 'ankleL', 'legR', 'kneeR', 'ankleR']) p[j] = [0, 0, 0];
    const c = 0.62 + 0.3 * crouch, br = Math.sin(t * 2.1), sw = Math.sin(t * 1.3 + 0.7);
    p.legL = [-c * 0.72, 0, 0.36]; p.legR = [-c * 0.72, 0, -0.36]; p.kneeL = [c * 1.5, 0, 0]; p.kneeR = [c * 1.5, 0, 0]; p.ankleL = [-c * 0.78, 0, -0.26]; p.ankleR = [-c * 0.78, 0, 0.26];
    p.hips = [0, FRONT * 0.12, 0]; p.spine = [0.3 + crouch * 0.16 + 0.015 * br, FRONT * 0.22, 0]; p.neck = [-0.12, FRONT * 0.2, 0]; p.head = [-0.3, FRONT * 0.62, 0];
    // the arms out from the body: the front one higher, reaching over the nose; the back one lower, out over the tail
    const fa = [-0.75 + 0.04 * sw, 0, 1.25], ba = [0.25 - 0.04 * sw, 0, 1.05];
    if (FRONT > 0) { p.armL = fa; p.armR = [ba[0], 0, -ba[2]]; } else { p.armR = [fa[0], 0, -fa[2]]; p.armL = ba; }
    p.elbowL = [-0.38, 0, 0]; p.elbowR = [-0.38, 0, 0];
    p.y = -0.12 - crouch * 0.08 + 0.006 * br; return p; },
  // (2026-11-25, the user: "when you go with your friend you are going behind each other like when you land the first jump hes already leaving
  // the ground for that same jump like that far from each other") the friend's run is kept by where they were on the course (metres down the
  // pipe), and shown GAP metres behind us: their own airs, tricks and grabs at the same spots. If they are really further back, they are shown
  // where they really are.
  friendGhost(E, t, rdt) {
    const G = S.ghost, F = E.mpFriend, { THREE } = E; if (!F || !E.MP.alive) { G.g.visible = false; return; }
    const B = S.fbuf;
    if (F.at !== S.fAt && F.ph && F.s != null) { S.fAt = F.at; const l = B[B.length - 1], top = F.ph === 'menu' || F.ph === 'drop';
      if (l && (top || F.s < l.s - 80)) { B.length = 0; S.gOn = false; }   // (they are back at the top: a rematch. Their old track goes)
      if (!top && (B.length ? F.s >= B[B.length - 1].s : !FIN(F))) B.push(Object.assign({}, F)); }   // (a finish with no run before it = last round's)
    if (!B.length) {   // (the friend is still at the top: standing there, until they drop in)
      if (S.phase === 'menu' || S.phase === 'drop' || F.ph === 'menu' || F.ph === 'drop') { G.g.visible = true; G.g.position.set(-2.2, -1 * S.SL, 1); G.g.rotation.set(0, 0, 0); G.g.rotateX(SLA()); if (G.isClip) { G.want('stance_idle'); G.update(rdt); } else { G.pose(this.ridePose(t + 0.7, 0), 8, rdt); G.update(); } }
      else G.g.visible = false;
      return; }
    const want = S.s - GAP; let A0, A1, k = 0;
    if (B[B.length - 1].s <= want) A0 = A1 = B[B.length - 1]; else if (B[0].s >= want) A0 = A1 = B[0];
    else { let lo = 0, hi = B.length - 1; while (hi - lo > 1) { const m = (lo + hi) >> 1; if (B[m].s <= want) lo = m; else hi = m; } A0 = B[lo]; A1 = B[hi]; k = (want - A0.s) / Math.max(1e-4, A1.s - A0.s); }
    const same = A0.ph === A1.ph, L = (p) => (A0[p] ?? 0) + ((A1[p] ?? 0) - (A0[p] ?? 0)) * k, Fr = k < 0.5 ? A0 : A1, Ang = (p) => (same ? L(p) : Fr[p] || 0);
    const gs = L('s'), pos = new THREE.Vector3(X(gs) + L('d'), -gs * S.SL + L('y') + V(gs), gs);   // (R3: the same route on both phones)
    if (!S.gOn || G.g.position.distanceTo(pos) > 12) G.g.position.copy(pos); else G.g.position.lerp(pos, 1 - Math.exp(-rdt * 16)); S.gOn = true;
    G.g.visible = G.g.position.distanceTo(E.camera.position) > 5 && !(A1.s - A0.s > 3 && k > 0 && k < 1);   // (never right in front of the camera: it would cover the question; hidden across a jump back onto the slope after the igloo's BONK)
    G.g.rotation.set(0, 0, 0); G.g.rotateX(SLA()); G.g.rotateZ(Ang('roll')); G.g.rotateY(Ang('head')); G.g.rotateX(-Ang('pitch')); if (Ang('fr')) G.g.rotateZ(Ang('fr'));
    const air = !!AIRS[Fr.ph]; if (G.fox) G.fox.root.rotation.x = E.damp(G.fox.root.rotation.x, air || Fr.ph === 'stop' ? 0 : LEAN, 6, rdt);
    if (air) { G.g.rotateY(Ang('spin')); G.g.rotateZ(Ang('cork')); G.g.rotateX(Ang('flip')); }
    if (G.isClip) { if (Fr.cl && Fr.cl !== G.cur) G.want(Fr.cl, Fr.cl.startsWith('grab_') ? 0.1 : 0.18, Fr.cs || 1); G.update(rdt); }
    else { const P = air && Fr.gk && Fr.gkk > 0.05 ? this.grabPose(t + 0.5, Fr.gk, Fr.gkk) : Fr.ph === 'stop' ? E.SP.cheer(t) : this.ridePose(t + 0.7, air ? 0.6 : Fr.ph === 'rail' ? 0.5 : 0.25); G.pose(P, 12, rdt); G.update(); }
    const key = Fr.n + ':' + Fr.tr;
    const sp = G.g.position.clone().setY(G.g.position.y + 1.6).project(E.camera), onScr = sp.z < 1 && Math.abs(sp.x) < 0.6 && Math.abs(sp.y) < 0.8;   // (only over the friend when they are in view)
    if (air && Fr.tr && key !== S.fTrickK && onScr && !document.body.classList.contains('asking')) { S.fTrickK = key; E.pop(Fr.tr === 'OOPS' ? `${E.MP.fname}: OOPS!` : `${E.MP.fname}: ${Fr.tr}`, G.g.position.clone().setY(G.g.position.y + 1.6), Fr.tr === 'OOPS' ? 'bad' : 'good'); }
  },
  // the grabs: one hand on the board, the body tucked; k blends from the riding stance into the grab and back
  grabPose(t, kind = 'indy', k = 1) { const r = this.ridePose(t, 1), p = this.ridePose(t, 1); kind = GRAB_SUB[kind] || kind;   /* (the drawn pose rider: the new grabs as their nearest old one) */
    p.legL = [-1.2, 0, 0.3]; p.legR = [-1.2, 0, -0.3]; p.kneeL = [1.9, 0, 0]; p.kneeR = [1.9, 0, 0]; p.spine = [0.5, 0, 0]; p.y = 0.05;
    if (kind === 'indy') { p.armR = [-1.3, 0, -0.15]; p.elbowR = [-0.3, 0, 0]; p.armL = [-0.2, 0, 1.6]; p.elbowL = [-0.2, 0, 0]; }
    else if (kind === 'melon') { p.armL = [-1.3, 0, 0.15]; p.elbowL = [-0.3, 0, 0]; p.armR = [-0.2, 0, -1.6]; p.elbowR = [-0.2, 0, 0]; p.head = [-0.1, -0.4, 0]; }
    else if (kind === 'tail') { p.armR = [0.9, 0, -0.5]; p.elbowR = [-0.2, 0, 0]; p.armL = [-0.4, 0, 1.5]; p.spine = [0.2, -0.3, 0]; p.legL = [-0.9, 0, 0.3]; p.legR = [-1.5, 0, -0.3]; }
    else if (kind === 'method') { p.spine = [-0.35, 0, 0]; p.legL = [-0.4, 0, 0.3]; p.legR = [-0.4, 0, -0.3]; p.kneeL = [2.2, 0, 0]; p.kneeR = [2.2, 0, 0]; p.armL = [0.6, 0, 0.3]; p.elbowL = [-0.6, 0, 0]; p.armR = [-0.6, 0, -1.9]; p.head = [-0.4, 0.3, 0]; }
    else if (kind === 'stale') { p.armR = [0.4, 0, -0.9]; p.elbowR = [-0.5, 0, 0]; p.armL = [-0.5, 0, 1.7]; p.spine = [0.6, 0.2, 0]; }
    for (const j in p) if (Array.isArray(p[j])) p[j] = p[j].map((v, i) => r[j][i] + (v - r[j][i]) * k); p.y = r.y + (p.y - r.y) * k; return p; },
  camera(E, rdt) {
    const { THREE } = E, P = S.a.g.position; S.shotT += rdt;
    let pos, look, k = 4, fov = 60, roofW = 0;
    // (2026-11-26, Michal: "Make it that its from bhind like always roght now hes too on the left or right but i want him centered":
    // the camera is always behind him; the older side cameras for the air, the kicker and the big air are gone)
    if (S.fall > 0 && (S.phase === 'end' || S.phase === 'line') && !(S.phase === 'line' && KICKS.some((K) => S.s > K.s - 4 && S.s < (K.D ? kEnd(K) : K.s + K.len + K.T * 8.5 + 2)))) {   // (2026-11-26: a crash after the big air or on the run: framed on him, never off the edge)
      pos = new THREE.Vector3(X(P.z - 4.8) + (P.x - X(P.z)) * 0.9 + 1.6, P.y + 2.1, P.z - 4.8); look = P.clone().setY(P.y + 0.5); k = 6; fov = 54;   // (from behind and a little to the side, close)
    } else if (S.phase === 'stop') {
      pos = new THREE.Vector3(P.x - 2.6, P.y + 1.6, P.z - 3.6); look = P.clone().setY(P.y + 0.8); k = 3; fov = 50;   // (behind him on the side he faces: his cheer and face still show)
    } else {
      // following down the course, a little above (higher and further back on the run-in to the huge kicker, so it towers ahead)
      const big = !S.b1 && S.phase === 'line' && S.s > BIG.s - 40;   /* (R2: the big air's run-in, wherever it is) */
      const inPipe = S.phase === 'cross';
      // behind him, following his line across the pipe (a little less than he moves, so the walls still read), and aimed THROUGH him:
      // the look point is on the line from the camera through Foxino, so he sits in the horizontal centre on the walls, in the air,
      // on landings, the run-ins and the big air. (From where the camera is now, so a quick move across the pipe never leaves him off-centre.)
      const wide = S.phase === 'air' || inPipe || Math.abs(P.x) > 2, air = S.phase === 'air', kair = S.phase === 'kair', back = big ? 8.5 : air ? 6.6 : kair ? 5.4 : 6.2, ahead = big ? 8 : 4;   /* (round D: closer in the airs, so the grabs and spins read) */
      const pip = S.phase === 'air' || inPipe, lim = pip ? W() * 0.5 : wide ? W() * 0.7 : 99;   /* (v95: in the U-ramp nearer the middle: wall clearance, so the cloud and the sky stay clear) */   // (never out over the lip among the trees: inside the pipe)
      const rel = P.x - X(S.s); pos = new THREE.Vector3(X(S.s - back) + Math.max(-lim, Math.min(lim, rel * (pip ? 0.62 : wide ? 0.82 : 0.9))),   /* (R3: on the route behind him, so through a turn it follows the path) */ air ? Math.max(S.R * 0.7 - S.s * S.SL, P.y - 0.9) : P.y + (big ? 3.4 : 2.6), S.s - back);   /* (in the air: from behind and a little below, so he flies against the sky, not the trees) */
      if (S.cave && S.phase === 'line' && pos.z > S.cave.m1 - CAVE_RAMP - 8 && pos.z < S.cave.m1 - 1) { const k = ss5((pos.z - (S.cave.m1 - CAVE_RAMP - 8)) / 10); pos.y = Math.max(pos.y, P.y + 2.6 + 1.6 * k, gY(pos.x, pos.z) + 2.4 + 1.2 * k); }   // (W2 rev: down the ramp the camera rides higher, looking down over him into the dark mouth)
      { const cz = pos.z, R = RAILS.find((r) => cz > r.a - 3 && cz < r.b + 4); if (R) { const top = -cz * S.SL + V(cz) + railH(R, Math.max(R.a, Math.min(R.b, cz))) + 0.35; pos.y = Math.max(pos.y, top + 2.4); }
        const K = FEAT.find((f) => f.k === 'kick' && cz > f.s - 2 && cz < f.s + f.len + (f.table || 0) + 3 && Math.abs(pos.x - X(cz)) < (f.w || 3) / 2 + 2.5); if (K) { const top = -cz * S.SL + V(cz) + (K.lip || 1) + (K.table ? 0.4 : 0); pos.y = Math.max(pos.y, top + 3.4); } }   /* (and beside a kicker or table top: over its top, never at the height of its side) (N14 polish: the wider zone covers the box models' end ramps, so the lens never presses into a box's top) */   // (never sitting on a rail (the rainbow arch passed just under the lens): over it)
      look = new THREE.Vector3(P.x, P.y + (big ? 1.6 : 0.7) + (HP2 && !inPipe && !air ? (innerWidth < innerHeight ? 1.5 : 0.9) : 0), P.z + ahead);   /* (Sky Peaks: aimed higher: about half ground, half sky and islands) */ k = wide ? (innerWidth < innerHeight ? 11 : 7) : 5; fov = air && innerWidth > innerHeight ? 50 : 60;   /* (a portrait phone: a narrow screen shows any lag, so it keeps up faster) */
    }
    if (HP2 && S.hpC && S.hpC.version >= 2 && S.phase !== 'stop') {   // (Sky Peaks 2, Michal's "crazier" jumps: low at the ramp, then back and up through the air so the ramp, Foxino and the landing are all in the picture)
      const fl = S.phase === 'kair' || S.phase === 'bair', K = fl ? S.fK : S.phase === 'line' && !(S.fall > 0) ? [...KICKS, BIG].find((F) => F.D && (F === BIG ? !S.b1 : !S.done[F.id]) && S.s > F.s - 14 && S.s < F.s + F.len) : null, pl = (z) => -z * S.SL;
      if (K) { const lipZ = K.s + K.len, big = K === BIG;
        if (!fl) { const u = ss5((S.s - (K.s - 14)) / 12), back = (big ? 8.5 : 6.2) - (big ? 2.5 : 1.4) * u; pos.set(X(S.s - back) + (P.x - X(S.s)) * 0.9, P.y + (big ? 3.4 : 2.6) - (big ? 1.6 : 1.3) * u, S.s - back); look.set(P.x, P.y + 0.9, P.z + 6); }
        else { const f = Math.min(1, S.air / S.airT), hi = (big ? 1.9 : 1.6) + (big ? 0.9 : 0.9) * ss5(f / 0.35), top2 = big ? ss5((f - 0.2) / 0.12) * (1 - ss5((f - 0.43) / 0.16)) : 0, bk = big ? 6 - 0.8 * ss5(f / 0.3) + 2.1 * top2 : 5.4 - 0.5 * ss5(f / 0.35); k = big ? 10 : 8;   /* (top2: 2026-12-22, lead: "he should be seen flying THROUGH the second ring too": a little further back just before the top) */   // (2026-12-22, lead: "he gets very small ... at least a sixth of the screen", "never behind or inside the cabin ... the same for the two houses": close behind and a little over him all the way, never far back; led by its own speed, so the smoothing does not drop back)
          const wet = S.fK && S.fK.dip ? ss5(f / 0.1) * (1 - ss5((f - 0.5) / 0.35)) : 0;   // (over the river: higher and tipped down, so the water runs under him while he answers)
          const V = S.camV || {}, lead = (v, m) => Math.max(-m, Math.min(m, (v || 0) / k)); pos.set(X(S.s - bk) + (P.x - X(P.z)) * 0.9, P.y + hi + 1.3 * wet + lead(V.y, 1.6), S.s - bk + lead(V.z, 1.8)); look.set(P.x, P.y + 0.4 - 0.4 * top2 - (E.camera.aspect > 1 ? 0.5 : 2.1) * wet + 0.8 * ss5((f - 0.55) / 0.3) + lead(V.y, 1.6), P.z + 3); } }
      if (S.hpC.houses && KICKS.some((F) => F.id === 'h3')) {   // (2026-12-22, lead: the village. He stays in the middle of the picture (Michal, 26 Nov) and everything follows his way down the hill, so it slows down with him while he answers)
        const s = S.s, F4 = KICKS.find((F) => F.id === 'k4'), F3 = KICKS.find((F) => F.id === 'h3'), a4 = F4.s + F4.len, a3 = F3.s + F3.len, on = (w, bk, up, ly, sx = 0) => { if (w <= 0) return; pos.x += (P.x * 0.9 + sx - pos.x) * w; pos.y += (P.y + up - pos.y) * w; pos.z += (s - bk - pos.z) * w; look.y += (P.y + ly - look.y) * w; look.z += (P.z + 3 - look.z) * w; };
        if (s > a4 - 26 && s < a3 + 17) {
          if (s > a4 - 24 && s < a4) { const tc = document.getElementById('trickCard'); if (tc && !tc.classList.contains('out')) tc.classList.add('out'); }   // (the last trick's ribbon makes way: on a wide screen it would sit right over the house)
          on(ss5((s - a4 + 25) / 13) * (1 - ss5((s - a4 - 3) / 8.5)), 7 - 1 * ss5((s - F4.s) / F4.len), 5.4 - 1.5 * ss5((s - F4.s) / (F4.len + 2)), 0.9);   // the run-in: high enough to look over the ramp at the whole front of the first house: the balcony, the red flowers, the windows
          roofW = ss5((s - a4 - 5) / 9) * (1 - ss5((s - a3 - 2) / 14));
          { const off = ss5((s - a3 + 3) / 4); on(roofW, 8.2 - 2.4 * off, 4 - 1.3 * off, 1.5 - 1.2 * ss5((s - a3) / 4), 2.2 * ss5((s - a3 + 7) / 10)); roofW *= 1 - off; } } }   // on the roofs: higher and further back (the edges, the logs, the chimney), then out to his left over the end of the second roof
      if (S.phase === 'air') { const w = S.pcam = E.damp(S.pcam || 0, S.asking || QC.g ? 0 : 1, 5, rdt); pos.y += (P.y + 2.8 - pos.y) * w; pos.z -= 0.8 * w; look.y += (P.y + (innerWidth < innerHeight ? -1.2 : 0.3) - look.y) * w; } else if (S.phase !== 'cross') S.pcam = 0;   // (the pipe airs from a little above: the lip, the decks and the pines far under him show how high he is)
      { let h = 0; for (const dz of [-1, 0, 2, 4]) h = Math.max(h, featH(pos.z + dz)); if (h > 0) pos.y = Math.max(pos.y, pl(pos.z) + h + 1.6); }   // (never inside a ramp, the table, the step or the cabin)
      for (const R of HJ.rings) { const c = R.grp.position; if (Math.abs(pos.z - c.z) > 2.2) continue; const dx = pos.x - c.x, dy = pos.y - c.y, r = Math.hypot(dx, dy); if (r > R.R.rIn - 1 && r < R.R.rOut + 1.6) { const t = (R.R.rIn - 1) / r; pos.x = c.x + dx * t; pos.y = c.y + dy * t; } } }   // (through a ring's opening, never into its snow)
    if (HP2 && S.hpW && S.hpW.fire && S.a) { const F = S.hpW.fire, z = S.a.g.position.z, u = ss5((z - (S.hpCave ? S.hpCave.a - 6.2 : 141)) / 7) * (1 - ss5((z - F.z + 1) / 6));   // (2026-12-22, lead: "let the camera swing towards the fire a little": the look slides toward the campfire on the way in, back out past it)
      if (u > 0) { look.x += (F.x * 0.6 - look.x) * 0.75 * u; pos.x -= 0.8 * u; } }
    if (HP2 && S.phase === 'bair' && S.airT > 0) { const u = ss5((S.air / S.airT - 0.4) / 0.3), lz = BIG.s + BIG.len + (BIG.D ? BIG.D + 14 : 92);   // (2026-12-22, lead: "from the top of the flight on, let the camera tip down and forward, so the island, the finish gate and the fox come into view well before landing")
      if (u > 0) { pos.y += (BIG.D ? 0.5 : 3.2) * u; pos.z -= (BIG.D ? 0 : 2) * u; const tgt = new THREE.Vector3(X(lz), -lz * S.SL + 1, lz); look.lerp(tgt, (BIG.D ? 0.3 : 0.5) * u); } }
    if (inGap(pos.z)) { const cx = X(pos.z), lim2 = gapHW(pos.z) - 2; pos.x = cx + Math.max(-lim2, Math.min(lim2, pos.x - cx)); }   // (R4: never inside the rock walls)
    if (PIPE_A < 1e8 && pos.z > PIPE_A - 30 && pos.z < PIPE_A + 1.5) { const px = S.pipeX || 0, l3 = S.FLAT - 0.3; pos.x = px + Math.max(-l3, Math.min(l3, pos.x - px)); }   // (N2 fix: behind the U-ramp's start the camera stays in line with its channel, never behind the solid end of a bank)
    if (inGap(pos.z) && (S.gap.kind === 'tunnel' || S.gap.kind === 'icecave')) pos.y = Math.min(pos.y, gY(X(pos.z), pos.z) + S.gap.h - 1.4);   // (R5: under the tunnel's roof)
    if (HP2 && S.hpCave && pos.z > S.hpCave.a - 3 && pos.z < S.hpCave.b + 2) pos.y = Math.min(pos.y, -pos.z * S.SL + 5.1);   // (Sky Peaks: under the cave's roof, 6.8 m up)
    let hold = false;
    if (S.gap && S.gap.kind === 'igloo' && S.phase !== 'stop') { const G = S.gap;
      if (IG.cine) { IG.cine.t += rdt; if ((IG.cine.t > 0.8 && P.z > G.exit + 8) || IG.cine.t > 2.4) { IG.cine = null; E.snapCam(); } else { const cz = G.exit - 3.6; pos.set(X(cz), gY(X(cz), cz) + 2.5, cz); look = IG.holeC.clone(); k = 7; hold = true; } }   // (2026-12-01: a moment inside, looking at the hole he made)
      if (!hold && !IG.cut && !(IG.bonk && IG.bonk.moved) && P.z > G.ent - 14 && P.z < G.exit + 5) { const cz = P.z - 4.4; pos.set(X(cz) + Math.max(-0.8, Math.min(0.8, (P.x - X(P.z)) * 0.5)), gY(X(cz), cz) + 1.75, cz); look.y = Math.min(look.y, P.y + 0.8); k = Math.max(k, 6); }   // (R6: low and close through the igloo)
      else if (!hold && P.z > G.exit - 2 && P.z < G.exit + 14 && pos.z < G.exit + 1.6) { pos.z = G.exit + 1.6; const d = Math.max(0, P.z - pos.z); pos.y = Math.min(pos.y, P.y + 0.6 + 0.2 * d); look.set(P.x, P.y + 0.5, P.z); } }   // (out: never back inside the wall; while held this close, lower, so he stays in the frame)
    // every shot aims THROUGH him, seen from where the camera is now (so he stays in the horizontal centre even while the camera moves)
    const C = E.camera.position, dx = P.x - C.x, dz = P.z - C.z, dl = Math.hypot(dx, dz);
    // (the aim point is put at his own distance, the height scaled to keep the same tilt: it moves exactly with him, never swings wider)
    if (dl > 0.5 && !hold) { const L = Math.max(0.5, Math.hypot(look.x - C.x, look.z - C.z)), f = dl / L; look.y = C.y + (look.y - C.y) * f; look.x = P.x; look.z = P.z; }
    // (the camera smooths its aim, which trails a fast rider by speed / rate: aim that far ahead along his sideways motion, so he stays centred)
    const CV = S.camV || (S.camV = { x: 0, px: P.x, ok: false }); if (rdt > 0) { const vx = CV.ok ? (P.x - CV.px) / rdt : 0; CV.x = E.damp(CV.x, Math.max(-25, Math.min(25, vx)), 12, rdt); if (HP2) for (const c of ['y', 'z']) { const v = CV['p' + c] != null ? (P[c] - CV['p' + c]) / rdt : 0; CV[c] = E.damp(CV[c] || 0, Math.max(-25, Math.min(25, v)), 12, rdt); CV['p' + c] = P[c]; } CV.px = P.x; CV.ok = true; }
    if (!hold) look.x += CV.x / (k * 1.6);
    if (HP2) { let bx = 0; if (S.bOops && S.fK && (S.phase === 'kair' || S.phase === 'bair')) { const B = hipsOf(); if (B) bx = Math.max(-1, Math.min(1, B.getWorldPosition(QF.h || (QF.h = new THREE.Vector3())).x - P.x)); } S.bodyX = E.damp(S.bodyX || 0, bx, 5, rdt); if (!hold) look.x += S.bodyX; }   // (2026-12-22, lead: "keep him nearer the middle": in a wipeout his body tips far to one side of the board, so the camera aims at his body)
    { const inAir = (S.phase === 'kair' || S.phase === 'bair' || S.phase === 'air') && !QC.g, kz = inAir ? 4 : 5; S.airZ = (S.airZ || 0) + ((inAir ? 1 : 0) - (S.airZ || 0)) * Math.min(1, rdt * kz); if (!/[?&]airzoom=0/.test(location.search)) fov *= 1 - 0.24 * ss5(S.airZ) * (1 - roofW); if (innerWidth < innerHeight) fov *= 1 + 0.08 * roofW; }   // (D1b: in the air, once the cloud has burst, the lens eases in ~24% so the grab or spin fills the frame; it eases back out over the landing)
    if (SIGN.on && QC.g && QC.pos && !QC.chase) { const kin = Math.min(1, (performance.now() - SIGN.t0) / 600), w = (S.qLean ?? 0.32) * kin * (SIGN.res ? 0.6 : 1); look.lerp(QC.pos, w); pos.y += 1.0 * w; }   // (N16: the camera centres on the question's cloud, rising a little so Foxino stays in view below it)   // (N16: the camera turns a little toward the question's cloud, so it sits in the middle of the view with him)
    if (HP2) { S.qfArm = rdt || 0.016; fov *= 1 + (S.qZoom || 0); }
    E.cam(pos, look, k, fov); E.focusAt = hold ? IG.holeC : P; E.focus = E.focusAt.distanceTo(E.camera.position);
    bannerFade(E, rdt); lookTick(E); signPlace(E);   // (H33: the question's 3D sign)
  },
};
// (Sky Peaks, lead: "Foxino reads dark navy from behind") each of his materials glows a little with its own picture: purple and orange stay bright in the shade
function hpLift(root, k) { root.traverse((o) => { if (!o.isMesh || !o.material || o.userData.lift) return; const m = o.material; o.userData.lift = 1; if (m.emissive) { if (m.map) { m.emissiveMap = m.map; m.emissive.setScalar(k); } else m.emissive.copy(m.color).multiplyScalar(k); m.needsUpdate = true; } }); }
// (2026-12-21, lead: "from the moment a question opens until it closes, his whole body incl. the board stays above the clock bar over the buttons
// and below the question sign, in the air and on rails too") Sky Peaks' question framing. Each frame, just before the scene is drawn, his body is
// measured on screen (skinned vertices, so grabs, spins and the board count) and the camera tilts the least that puts him between the sign's bottom
// and the top of whatever button or clock bar is under him; if he does not fit, the lens widens a little. After the answer it eases back.
const QF = { v: new Map(), p: null, q: null };
function hipsOf() { if (QF.hipA === S.a) return QF.hip; QF.hipA = S.a; QF.hip = null; if (S.a) S.a.g.traverse((o) => { if (!QF.hip && o.isBone && /hips/i.test(o.name)) QF.hip = o; }); return QF.hip; }
function hpBodyPx(E, cam, step = 12) {   // his box on screen as angles from the camera's axis (up +) and x in px; null when behind the camera
  const { THREE } = E; const p = QF.p || (QF.p = new THREE.Vector3()); let a0 = 9, a1 = -9, x0 = 1e9, x1 = -1e9, n = 0; const tf = Math.tan(cam.fov * Math.PI / 360), W = innerWidth;
  S.a.g.traverse((o) => { if (!o.isMesh || !o.visible) return; const c = o.geometry.attributes.position.count, st = c < 1000 ? 1 : step;
    for (let i = 0; i < c; i += st) { if (o.isSkinnedMesh) o.getVertexPosition(i, p); else p.fromBufferAttribute(o.geometry.attributes.position, i); p.applyMatrix4(o.matrixWorld).applyMatrix4(cam.matrixWorldInverse);
      if (p.z > -0.05) continue; const a = Math.atan2(p.y, -p.z); a0 = Math.min(a0, a); a1 = Math.max(a1, a); const sx = (p.x / -p.z / (tf * cam.aspect) * 0.5 + 0.5) * W; x0 = Math.min(x0, sx); x1 = Math.max(x1, sx); n++; } });
  return n ? { a0, a1, x0, x1 } : null;
}
// (2026-12-21, lead: "the horizon is a bit turquoise-grey; his is clearer blue. Faint ridge outlines are still visible: remove them completely")
// The mood's sky is drawn without tone mapping, but the fog on the snow goes through ACES, which turns #98ddff grey-turquoise: the far snow
// gets a fog colour that comes out of ACES as the sky's own horizon colour. And the sky shader loses its three ridge bands.
function acesInv(THREE, c, exp) {   // the colour that three's ACESFilmicToneMapping turns into c (all linear)
  const OUTi = new THREE.Matrix3().set(1.60475, -0.53108, -0.07367, -0.10208, 1.10813, -0.00605, -0.00327, -0.07276, 1.07602).invert();
  const INi = new THREE.Matrix3().set(0.59719, 0.35458, 0.04823, 0.07600, 0.90834, 0.01566, 0.02840, 0.13383, 0.83777).invert();
  const y = new THREE.Vector3(Math.min(c.r, 0.985), Math.min(c.g, 0.985), Math.min(c.b, 0.985)).applyMatrix3(OUTi);
  const inv = (yy) => { yy = Math.max(0, Math.min(1.0, yy)); const A = 1 - 0.983729 * yy, B = 0.0245786 - 0.432951 * yy, C = -(0.000090537 + 0.238081 * yy); return (-B + Math.sqrt(B * B - 4 * A * C)) / (2 * A); };
  const v = new THREE.Vector3(inv(y.x), inv(y.y), inv(y.z)).applyMatrix3(INi).multiplyScalar(0.6 / (exp || 1));
  return new THREE.Color(Math.max(0, v.x), Math.max(0, v.y), Math.max(0, v.z));
}
function hpSkyFix(E) {
  if (QF.sky) return; const sky = E.scene.children.find((o) => o.userData && o.userData.moodSky); if (!sky || !E.scene.fog) return; QF.sky = sky;
  const m = sky.material; if (m && m.fragmentShader) { const fsh = m.fragmentShader.replace(/float h0 = [\s\S]*?if \(el < h2\)[^\n]*\n/, ''); if (fsh !== m.fragmentShader) { m.fragmentShader = fsh; m.needsUpdate = true; } else console.warn('[hp] sky: ridge code not found'); }
  const g0 = 'vec3 c = mix(uHor, uTop, pow(smoothstep(-.02, .5, el), .62));'; if (m.fragmentShader.includes(g0)) { m.uniforms.uVh = { value: 1 }; m.fragmentShader = 'uniform float uVh;\n' + m.fragmentShader.replace('if (el < -.015) c = uHor;', '').replace(g0, 'float v = gl_FragCoord.y / uVh; vec3 c = mix(uR0, uHor, smoothstep(.5, .68, v)); c = mix(c, uTop, max(smoothstep(.74, .97, v), smoothstep(.02, .25, el)));'); m.needsUpdate = true; }   // (by the height on the screen: running down a 17-degree hill nearly all the sky in view lies below eye level, so the dome's own up-angle gave one flat colour)
  if (window.HPS === S) S.QF = QF; const T = E.THREE; QF.skyIn = SKY_IN.map((v) => new T.Color().setRGB(...v)); QF.fogC = QF.skyIn[2]; QF.sunV = new T.Vector3(0.5, 0.75, 0.45).normalize().multiplyScalar(90);
}
// (2026-12-22, lead: "lower half still greenish-grey teal ... #59aff5 top, #98ddff middle, #ddefff only at the very bottom" and the snow facets washed out)
// Sky Peaks draws without tone mapping, like Blender's Standard view the lanes model in (ACES pulled the blues to teal-grey, pressed the white and
// pale blue facets together and paled the run-ins; Neutral still paled the orange); lights set to match (sun 2.0, sky light 0.3). The
// shared post pass tone-maps the sky too, so these are the inputs that come out as #59aff5 / #98ddff / #ddefff on screen (measured: lookcal.cjs)
const SKY_IN = [[0.15, 0.429, 0.826], [0.354, 0.695, 1.0], [0.709, 0.824, 1.0]];   // (linear, through the post grade: on screen ~#59aff5 / #98ddff / #ddefff)
// (#98ddff is brighter and bluer than ACES can give back exactly: the exact inverse needs a negative red; a short search finds the nearest one it can: #9bd9f6)
function acesFit(THREE, c, exp = 1) {
  const OUT = new THREE.Matrix3().set(1.60475, -0.53108, -0.07367, -0.10208, 1.10813, -0.00605, -0.00327, -0.07276, 1.07602), IN = new THREE.Matrix3().set(0.59719, 0.35458, 0.04823, 0.07600, 0.90834, 0.01566, 0.02840, 0.13383, 0.83777);
  const rrt = (v) => (v * (v + 0.0245786) - 0.000090537) / (v * (0.983729 * v + 0.4329510) + 0.238081), V = new THREE.Vector3(), q = new THREE.Color();
  const sr = (k) => { V.set(k.r, k.g, k.b).multiplyScalar(exp / 0.6).applyMatrix3(IN); V.set(rrt(V.x), rrt(V.y), rrt(V.z)).applyMatrix3(OUT); q.setRGB(Math.min(1, Math.max(0, V.x)), Math.min(1, Math.max(0, V.y)), Math.min(1, Math.max(0, V.z))).convertLinearToSRGB(); return [q.r, q.g, q.b]; };
  const T0 = (() => { const k = c.clone().convertLinearToSRGB(); return [k.r, k.g, k.b]; })(), err = (k) => { const a = sr(k); return (a[0] - T0[0]) ** 2 + (a[1] - T0[1]) ** 2 + (a[2] - T0[2]) ** 2; };
  let best = acesInv(THREE, c, exp), be = err(best), step = 0.5;
  for (let it = 0; it < 400 && step > 1e-4; it++) { let imp = false; for (const ch of ["r", "g", "b"]) for (const d of [step, -step]) { const k = best.clone(); k[ch] = Math.max(0, k[ch] + d); const e = err(k); if (e < be) { be = e; best = k; imp = true; } } if (!imp) step *= 0.6; }
  return best;
}
function hpQFrame(E) {
  if (HP2) { hpSkyFix(E); if (QF.fogC && E.scene.fog) E.scene.fog.color.copy(QF.fogC); const R = E.renderer; const tmW = QF.tm ?? E.THREE.NoToneMapping; if (R.toneMapping !== tmW) R.toneMapping = tmW;
    if (QF.sky && QF.skyIn) { const U = QF.sky.material.uniforms; if (U.uVh) { E.renderer.getDrawingBufferSize(QF.dbs || (QF.dbs = new E.THREE.Vector2())); U.uVh.value = QF.dbs.y; } U.uTop.value.copy(QF.skyIn[0]); U.uHor.value.copy(QF.skyIn[1]); U.uR0.value.copy(QF.skyIn[2]); }
    if (QF.sunV) { E.sun.position.copy(E.sun.target.position).add(QF.sunV); E.sun.updateMatrixWorld(); E.sun.target.updateMatrixWorld(); } }
  if (!HP2 || !S.qfArm || !S.a) return; const rdt = S.qfArm; S.qfArm = 0; const cam = E.camera, H = innerHeight, tf = Math.tan(cam.fov * Math.PI / 360);
  const open = SIGN.on && SIGN.q && (!SIGN.res || document.body.classList.contains('tabs')) && S.phase !== 'stop' && S.phase !== 'menu';   // (2026-12-22 sheet: after the answer the buttons stay a moment with the right word green: he stays clear of them until they go)
  let want = 0;
  if (open) {
    const B = hpBodyPx(E, cam); if (B) {
      const ang = (px) => Math.atan((1 - 2 * px / H) * tf), pad = 8;   // (a pixel row → its angle from the axis)
      const top = Math.max(14, (SIGN.botPx || 0) + pad * 2.25); let bot = H - 32;   // (the progress line at the very bottom)
      for (const el of document.querySelectorAll('.hpClock, body.tabs .blabel')) { const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) continue; if (r.right > B.x0 - pad && r.left < B.x1 + pad) bot = Math.min(bot, r.top - pad); }
      const lo = B.a1 - ang(top), hi = B.a0 - ang(bot);   // (the tilt must be at least lo (his head under the sign) and at most hi (his board over the buttons))
      const base = 0;   // (measured with the camera as the engine aimed it this frame: the tilt is absolute, never added up)
      if (lo <= hi) { want = Math.max(lo, Math.min(hi, base)); S.qZoom = Math.max(0, (S.qZoom || 0) - rdt * 0.15); }
      else { want = (lo + hi) / 2; S.qZoom = Math.min(0.35, (S.qZoom || 0) + rdt * 0.8); }
    }
    const age = (performance.now() - SIGN.t0) / 1000;   // (eased in over the first 0.3 s, then held exactly: he never slips under a button while the question is open)
    S.qPitch = age < 0.3 ? (S.qPitch || 0) + (want - (S.qPitch || 0)) * Math.min(1, rdt * 20) : want;
  } else if (S.phase !== 'menu' && S.phase !== 'stop' && !(S.pod && S.pod.on)) {   // (2026-12-22, lead: "whole body in the picture in every frame of the run, not only during questions": the tilt eases home but never lets him slip off the top or under the progress line)
    let p = (S.qPitch || 0) * Math.max(0, 1 - rdt * 3.5), z = Math.max(0, (S.qZoom || 0) - rdt * 0.5); const B = hpBodyPx(E, cam);
    if (B) { const ang = (px) => Math.atan((1 - 2 * px / H) * tf), lo = B.a1 - ang(14), hi = B.a0 - ang(H - 32); if (lo <= hi) p = Math.max(lo, Math.min(hi, p)); else { p = (lo + hi) / 2; z = Math.min(0.35, (S.qZoom || 0) + rdt * 0.8); } }
    S.qPitch = p; S.qZoom = z;
  } else { S.qPitch = (S.qPitch || 0) * Math.max(0, 1 - rdt * 3.5); S.qZoom = Math.max(0, (S.qZoom || 0) - rdt * 0.5); }
  if (Math.abs(S.qPitch) > 1e-4) { cam.rotateX(S.qPitch); cam.updateMatrixWorld(true); }
}
function smoothStep(x) { x = Math.max(0, Math.min(1, x)); return x * x * (3 - 2 * x); }
