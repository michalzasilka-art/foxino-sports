// TINY TEAM · the magical music and sounds, worked out as plain numbers (23 Dec 2026, Coder 3). No files, nothing borrowed: celesta, small bells, harp, a soft choir, singing glasses and the wind, all made here.
// Runs in a worker (sound.js starts it), in Node (tests/magic.test.mjs) and on the page itself when there are no module workers.
//   renderMagic('l3') -> { id, rate, len, base: [left, right], beat, tune }   base = harp, choir, wind (16 bars) · beat = the little clockwork that grows in the last thirty seconds (8 bars) · tune = the melody (32 bars, with rests: the children talk)
//   renderMagicSounds() -> { rate, name: Float32Array, … }                    the short sounds and the hums (LOOPS)
export const RATE = 24000;

// ================ THE NUMBERS FOR ALL ROOMS AT ONCE: one wish, one number. After a change: node tinyteam/tests/magic.test.mjs, and new ?v= numbers ================
export const ALL = {
  music: -31,        // how loud the music is (LUFS, the measure of television; talking in a usual video is about -16). -3 = clearly quieter, +3 = clearly louder
  sounds: 0,         // all short sounds louder or quieter, in decibels (at 0 the small ones are about -27, the big ones -22 at their loudest moment)
  hums: 0,           // the same for what sounds as long as a power is held (lantern, magnet, fire, wind …)
  speed: 1,          // all tunes faster or slower: 1.1 = ten in a hundred faster
  high: 0,           // everything higher or lower, in half tones
  // how much of each instrument, in decibels: 0 = as written, -6 = half, -60 = gone
  melody: 0, harp: 0, choir: 0, bells: 0, wind: 0, clockwork: 0,
  echo: 1,           // the size of the house: 0 = dry, 1.4 = a church
  talk: 0.3,         // what is left of the melody while the words of a gate are there and the two children talk
  talkFor: 15, talkLong: 0.6,   // words that stay longer than so many seconds (the boat): the melody comes back half way
  calm: 0.28,        // what is heard of the clockwork before the last thirty seconds
};
// what the instruments sound like
export const TONE = {
  celesta: { fall: 2.2, glow: 0.13, strike: 0.2 },     // fall = how fast a note dies away · glow = the octave above · strike = the little hammer
  harp: { bright: 0.3, fall: 1.5, body: 0.5 },         // bright = 0.1 dull .. 0.8 like a guitar
  bell: { fall: 2.4, glass: 0.16 },
  choir: { vowel: 390, spread: 0.0036, wave: 0.0035 }, // vowel = 390 "oo", 700 "ah" · spread = how far the three singers are apart · wave = their vibrato
  glass: { swell: 0.12, glow: 0.1 },
};
// ================ THE ROOMS. chords: 16 bars. tune: 32 bars, a note = name:eighths (none = 1), r = rest; the last eight bars are nearly empty.
// n8 eighths in a bar, beat8 eighths in a beat, bpm beats in a minute · key = the whole tune higher or lower (half tones) · home = the short sounds, half tones from G, so that they fit · lead / second = who plays the melody (second: bars 9 to 16 together with lead)
// harp = the pattern (HARP below) · choir, wind = how much (1 = as in the children's room) · air = the pitch of the wind · far = what glitters far away: bell, drop, spark, firefly · tick = an old clock
export const ROOMS = {
  // the van in the big house: broad and quiet, the three notes "come with me" that open many of the tunes
  map: { bpm: 96, n8: 8, beat8: 2, key: 3, home: 3, lead: 'celesta', second: 'harp', harp: 'walk8', choir: 1.1, wind: 1, air: 380, far: 'bell', chords: 'Cadd9 Em7 Fmaj7 Fm6 C/E Am7 Dm7 Gsus Abmaj7 Eb Fmaj7 C/E Am7 D7 Dm7 G7', tune: [
    'g4:2 c5:2 e5:4', 'd5 e5 b4:6', 'a4:2 c5:2 f5:3 e5', 'd5 c5 ab4:6', 'g4:2 c5:2 g5:4', 'e5 d5 c5:2 a4:4', 'd5 e5 f5:2 a5:2 f5:2', 'd5:4 r:4',
    'c5:3 eb5 g5:4', 'g5 f5 eb5:2 bb4:4', 'a4:2 c5:2 e5:4', 'e5 d5 c5:2 g4:4', 'c5:2 e5:2 a5:4', 'a5 g5 f#5:2 d5:4', 'f5:2 e5 d5 c5:2 a4:2', 'b4:2 d5:2 f5:2 d5:2',
    'g4:2 c5:2 e5:4', 'g5:2 e5 d5 b4:4', 'c5 a4 c5 f5 a5:4', 'ab5:2 f5:2 d5:4', 'g5:2 e5:2 c5:4', 'a4 c5 e5:2 g5:2 e5:2', 'f5:2 d5 f5 a5:4', 'g5:6 r:2',
    'r:4 eb5:4', 'r:8', 'r:4 e5:2 c5:2', 'r:8', 'r:4 e5:4', 'r:8', 'r:4 a4:2 d5:2', 'r:8'] },
  // BREAKFAST RUSH, the kitchen worktop: light feet, the harp plucks, the celesta hops
  l1: { bpm: 112, n8: 8, beat8: 2, key: 0, home: -2, lead: 'celesta', second: 'harp', harp: 'pluck8', choir: 0.7, wind: 0.5, air: 480, far: 'bell', chords: 'F C/E Dm7 Bbmaj7 F/A Gm7 Csus C7 Db Ab Bbmaj7 F Gm7 Am7 Bb C7', tune: [
    'c5:2 f5:2 a5 g5 f5:2', 'g5 e5 c5:2 e5:4', 'd5:2 f5:2 a5 g5 f5:2', 'd5 f5 bb5:2 a5:4', 'c6:2 a5 f5 c5:2 f5:2', 'bb5:2 g5 f5 d5:4', 'c5 d5 f5:2 g5:2 bb5:2', 'g5:4 r:4',
    'f5:2 ab5:2 db6 c6 ab5:2', 'c6 ab5 eb5:2 ab5:4', 'd5:2 f5:2 bb5 a5 f5:2', 'a5 f5 c5:2 f5:4', 'g5 a5 bb5:2 d6:2 bb5:2', 'c6:2 a5 g5 e5:4', 'd5 f5 bb5:2 d6 c6 bb5:2', 'c6:2 bb5 g5 e5:4',
    'c5:2 f5:2 a5 c6 a5:2', 'g5:2 e5 g5 c6:4', 'a5:2 f5:2 d5 e5 f5:2', 'bb5:2 a5 f5 d5:4', 'f5:2 a5:2 c6 d6 c6:2', 'bb5 g5 d5:2 f5:4', 'g5:2 f5:2 bb5 g5 f5 d5', 'e5:4 r:4',
    'r:4 ab5:2 f5:2', 'r:8', 'r:4 f5:2 d5:2', 'r:8', 'r:4 d5:2 g5:2', 'r:8', 'r:4 f5:2 bb5:2', 'r:8'] },
  // HOT AND COLD, the kitchen sink: singing glasses over running water
  l2: { bpm: 100, n8: 8, beat8: 2, key: 0, home: -5, lead: 'glass', second: 'celesta', harp: 'flow8', choir: 0.9, wind: 0.9, air: 560, far: 'drop', chords: 'D Bm7 Gmaj7 A7 F#m Bm7 Em7 Asus Bbmaj7 F Gmaj7 D/F# Em7 F#m7 Gmaj7 A7', tune: [
    'f#5:4 a5:4', 'b5:3 a5 f#5:4', 'd5:4 g5:4', 'a5:3 g5 e5:4', 'f#5:2 a5:2 c#6:4', 'b5:2 a5:2 f#5:4', 'g5:3 f#5 e5:2 d5:2', 'e5:6 r:2',
    'd5:4 f5:4', 'a5:3 g5 f5:2 c5:2', 'b4:2 d5:2 f#5:4', 'a5:2 f#5:2 d5:4', 'g5:4 b5:4', 'a5:4 c#6:4', 'b5:2 d6:2 b5:2 g5:2', 'a5:4 e5:2 c#5:2',
    'd5:2 f#5:2 a5:4', 'd6:3 b5 a5:2 f#5:2', 'g5:2 b5:2 d6:4', 'c#6:3 a5 g5:2 e5:2', 'f#5:4 a5:2 c#6:2', 'b5:4 f#5:4', 'e5:2 g5:2 b5:2 g5:2', 'a5:6 r:2',
    'r:4 a5:4', 'r:8', 'r:4 f#5:4', 'r:8', 'r:4 b5:4', 'r:8', 'r:4 d6:4', 'r:8'] },
  // WHERE IS IT? the children's room at night: a waltz that asks (three notes up) and answers
  l3: { bpm: 84, n8: 6, beat8: 2, key: 0, home: 0, lead: 'celesta', second: 'harp', harp: 'walk6', choir: 1, wind: 1, air: 420, far: 'bell', chords: 'G Em7 Cmaj7 Cm6 G/B Am7 Dsus G Ebmaj7 Bb Fmaj7 C Am7 Bm7 C D7', tune: [
    'd5:2 g5:2 b5:2', 'a5 b5 g5:4', 'e5:2 g5:2 c6:2', 'a5 g5 eb5:4', 'd5:2 g5:2 d6:2', 'c6 b5 a5:2 e5:2', 'a5:2 g5 a5 c6:2', 'b5 a5 g5:4',
    'g5:3 bb5 d6:2', 'd6 c6 bb5:2 f5:2', 'a5:2 c6:2 e6:2', 'e6 d6 c6:2 g5:2', 'e5:2 a5:2 c6:2', 'd6:2 b5:2 f#5:2', 'g5 a5 c6:2 e6:2', 'd6:2 c6 a5 f#5:2',
    'd5:2 g5:2 b5:2', 'b5 d6 b5:2 g5:2', 'e5 g5 c6:2 e6:2', 'eb6:2 c6:2 a5:2', 'd6:2 b5:2 g5:2', 'c6 b5 a5:2 e5:2', 'g5 a5 c6:2 a5:2', 'g5:4 r:2',
    'r:4 bb5:2', 'r:6', 'r:4 c6:2', 'r:6', 'r:4 e5:2', 'r:6', 'r:2 g5:2 c6:2', 'r:6'] },
  // TOY TRAIN, under the blanket sky: the harp rolls along like wheels
  l4: { bpm: 116, n8: 8, beat8: 2, key: -2, home: 0, lead: 'celesta', second: 'bell', harp: 'roll8', choir: 0.8, wind: 0.8, air: 440, far: 'bell', chords: 'A F#m7 Dmaj7 E7 A/C# Dmaj7 Bm7 Esus F C Dmaj7 A/C# Bm7 C#m7 Dmaj7 E7', tune: [
    'e5 e5 a5:2 c#6:2 a5:2', 'c#6 b5 a5:2 f#5:4', 'f#5 f#5 a5:2 d6:2 a5:2', 'b5 a5 g#5:2 e5:4', 'e5 e5 a5:2 c#6:2 e6:2', 'd6 c#6 a5:2 f#5:4', 'b5:2 d6 b5 a5:2 f#5:2', 'b5:4 r:4',
    'a5 a5 c6:2 f6:2 c6:2', 'e6 d6 c6:2 g5:4', 'f#5 f#5 a5:2 c#6:2 a5:2', 'c#6 b5 a5:2 e5:4', 'd5:2 f#5:2 b5:4', 'e5:2 g#5:2 b5:4', 'a5 b5 c#6:2 d6:2 a5:2', 'b5:2 g#5 b5 e6:4',
    'c#6 c#6 a5:2 e5:2 a5:2', 'a5 b5 c#6:2 f#5:4', 'a5 a5 f#5:2 d5:2 f#5:2', 'g#5 a5 b5:2 e5:4', 'e6:2 c#6:2 a5:2 c#6:2', 'd6 c#6 a5:2 f#5:4', 'b5 d6 b5:2 f#5:2 d5:2', 'e5:4 r:4',
    'r:4 c6:4', 'r:8', 'r:4 a5:4', 'r:8', 'r:4 f#5:4', 'r:8', 'r:4 a5:2 d6:2', 'r:8'] },
  // DUCK BOAT, the bath: a boat song that rocks in six
  l5: { bpm: 50, n8: 6, beat8: 3, key: -3, home: 0, lead: 'celesta', second: 'glass', harp: 'rock6', choir: 0.9, wind: 0.6, air: 360, far: 'drop', chords: 'Bb Gm7 Ebmaj7 F7 Bb/D Ebmaj7 Cm7 Fsus Gb Db Ebmaj7 Bb/D Cm7 Dm7 Ebmaj7 F7', tune: [
    'f5:2 bb5 d6:2 bb5', 'd6:2 bb5 g5:3', 'g5:2 bb5 eb6:2 d6', 'c6:3 a5:3', 'f5:2 bb5 d6:2 f6', 'eb6:2 d6 bb5:3', 'g5:2 bb5 c6:2 eb6', 'c6:3 r:3',
    'bb5:2 db6 gb6:3', 'f6:2 eb6 db6:3', 'd6:2 bb5 g5:2 bb5', 'd6:3 bb5:3', 'c6:2 bb5 g5:2 eb5', 'a5:2 c6 f6:3', 'eb6:2 d6 bb5:2 g5', 'a5:2 c6 eb6:3',
    'd6:2 bb5 f5:2 bb5', 'bb5:2 d6 g5:3', 'eb6:2 bb5 g5:2 bb5', 'c6:2 a5 f5:3', 'bb5:2 d6 f6:3', 'eb6:2 g5 bb5:3', 'eb6:2 c6 g5:2 bb5', 'f5:3 r:3',
    'r:3 db6:3', 'r:6', 'r:3 d6:3', 'r:6', 'r:3 g5:3', 'r:6', 'r:3 bb5:3', 'r:6'] },
  // GLUE AND WIND, the garage: the harp itself sings, darker and warm, much wind
  l6: { bpm: 104, n8: 8, beat8: 2, key: 0, home: 0, lead: 'harp', second: 'celesta', harp: 'step8', choir: 0.8, wind: 1.9, air: 460, far: 'spark', chords: 'Em7 A Em7 A7 C Am7 D7 G Cmaj7 G/B Am7 Em7 F Cmaj7 D B7', tune: [
    'e5:2 g5:2 b5 a5 g5:2', 'a5 g5 e5:2 c#5:4', 'e5:2 g5:2 b5 d6 b5:2', 'a5:6 r:2', 'g5:2 e5:2 c6 b5 g5:2', 'a5 g5 e5:2 c5:4', 'd5:2 f#5:2 a5 c6 a5:2', 'b5:4 r:4',
    'b5:2 g5:2 e5 g5 b5:2', 'd6 b5 g5:2 d5:4', 'c6:2 a5:2 e5 g5 a5:2', 'b5:2 g5:2 e5:4', 'a5:2 c6:2 f5 g5 a5:2', 'g5:2 b5:2 e5:4', 'f#5:2 a5:2 d6 a5 f#5:2', 'b5:2 a5 f#5 d#5:4',
    'g5:2 e5:2 b4 d5 e5:2', 'c#5 e5 a5:2 e5:4', 'g5 a5 b5:2 d6:2 b5:2', 'c#6 b5 a5:2 g5:4', 'e6:2 c6:2 g5 a5 c6:2', 'c6 b5 a5:2 e5:4', 'a5:2 f#5:2 c6 a5 f#5:2', 'g5:4 r:4',
    'r:4 e5:2 b5:2', 'r:8', 'r:4 e5:2 a5:2', 'r:8', 'r:4 c6:4', 'r:8', 'r:4 a5:4', 'r:8'] },
  // PAPER PLANE, the garden under the northern lights: one voice sings long notes, the harp runs far up and down
  l7: { bpm: 100, n8: 8, beat8: 2, key: 1, home: 1, lead: 'voice', second: 'bell', harp: 'soar8', choir: 1.2, wind: 1.7, air: 400, far: 'firefly', chords: 'C G/B Am7 Fmaj7 C/E Dm7 Fmaj7 Gsus Ab Bb C Em7 Fmaj7 Em7 Dm7 G7', tune: [
    'g4:2 c5:2 g5:4', 'b4:2 d5:2 g5:4', 'c5:2 e5:2 a5:4', 'a5:2 g5:2 e5:4', 'g5:4 e5:2 c5:2', 'd5:2 f5:2 a5:4', 'c6:4 a5:2 f5:2', 'g5:6 r:2',
    'c5:2 eb5:2 ab5:4', 'bb5:3 ab5 f5:4', 'g5:2 c6:2 e6:4', 'd6:3 b5 g5:4', 'a5:4 c6:4', 'b5:4 g5:4', 'a5:2 f5:2 d5:2 f5:2', 'g5:4 d5:4',
    'g4:2 c5:2 e5:4', 'g5:2 d5:2 b4:4', 'c5:2 e5:2 a5:2 c6:2', 'e6:4 c6:2 a5:2', 'g5:4 c6:4', 'a5:2 f5:2 d5:4', 'f5:2 a5:2 c6:4', 'd6:3 c6 g5:2 r:2',
    'r:4 eb5:4', 'r:8', 'r:4 g5:4', 'r:8', 'r:4 a5:4', 'r:8', 'r:4 d5:4', 'r:8'] },
  // THE GRUMPY CLOCK, the attic: on tiptoe with an old tick and tock; the second half is warm, for he is only tired
  l8: { bpm: 108, n8: 8, beat8: 2, key: 0, home: -2, lead: 'celesta', second: 'voice', harp: 'tiptoe8', choir: 0.9, wind: 1.2, air: 340, far: 'bell', tick: 1, chords: 'Dm C/E F Gm7 Dm/F Bb Gm7 A7 Bbmaj7 F/A Gm7 Dm7 Bbmaj7 C F A7', tune: [
    'd5 r a5 r f5:2 d5:2', 'e5 r g5 r c5:4', 'f5 r c6 r a5:2 f5:2', 'g5 a5 bb5:2 d5:4', 'd5 r a5 r d6:2 a5:2', 'bb5 a5 f5:2 d5:4', 'g5 r bb5 r d6:2 bb5:2', 'a5:4 r:4',
    'f5:2 a5:2 d6:4', 'c6 bb5 a5:2 f5:4', 'g5:2 bb5:2 d6:2 f6:2', 'd6 c6 a5:2 f5:4', 'bb5:2 d6:2 f6:4', 'e6 d6 c6:2 g5:4', 'a5:2 c6:2 f5:2 a5:2', 'g5:2 e5:2 c#5:4',
    'd5 r f5 r a5:2 d6:2', 'c6 r g5 r e5:4', 'a5 r f5 r c5:2 f5:2', 'bb5 a5 g5:2 d5:4', 'f5 r a5 r d6:4', 'd6 bb5 f5:2 bb5:4', 'bb5:2 g5 a5 bb5 g5 d5:2', 'e5:4 r:4',
    'r:4 d5:2 a5:2', 'r:8', 'r:4 d5:2 g5:2', 'r:8', 'r:4 f5:4', 'r:8', 'r:4 c6:4', 'r:8'] },
};
// what the harp plays in two bars: steps of the chord, one for every eighth (0 = the lowest); a list = together; null = rest
const HARP = {
  walk6: [[0, 2, 3, 4, 3, 2], [0, 1, 3, 5, 4, 3]], walk8: [[0, 2, 3, 4, 5, 4, 3, 2], [0, 1, 3, 4, 5, 4, 3, 1]], rock6: [[0, 2, 4, 1, 3, 4], [0, 2, 4, 5, 4, 2]],
  pluck8: [[0, null, [2, 3, 4], null, 1, null, [2, 3, 4], 3], [0, null, [2, 3, 4], 4, 1, null, [3, 4, 5], null]], flow8: [[0, 1, 2, 4, 3, 5, 4, 2], [0, 2, 1, 3, 5, 4, 3, 1]], roll8: [[0, 3, 1, 3, 2, 4, 1, 3], [0, 3, 2, 4, 1, 3, 2, 3]],
  step8: [[0, null, 2, 3, 1, null, 3, 2], [0, 2, null, 3, 1, 3, null, 4]], soar8: [[0, 2, 4, 6, 5, 4, 3, 2], [0, 1, 3, 5, 6, 5, 3, 1]], tiptoe8: [[0, null, 3, null, 1, null, 3, 4], [0, null, 3, null, 2, null, [3, 4], null]],
};
// the choir grows into the second half
const GROW = [0.5, 0.55, 0.65, 0.75, 0.6, 0.55, 0.6, 0.65, 1, 1, 1, 0.95, 0.85, 0.85, 0.9, 0.8];
// ================ the short sounds: which one a room uses instead of the usual one · how the number that comes with some of them makes them higher · which ones change by themselves
export const OWN = { l1: { whistle: 'rope', drop: 'spring' }, l3: { click: 'lantern' }, l8: { click: 'lantern', whistle: 'rope', horn: 'cough' } };
const UP = [0, 2, 7, 12, 14, 19]; export const PITCH = { star: [0, 5, 12], piece: UP, pop: UP, tock: UP, letter: UP, key: [0, 2, 4, 7, 9, 12, 14, 16, 19, 21] }, VARY = { glow: [0, 5, 7, 12], hop: [0, 5, 7], tap: [0, 5], bubble: [0, 2, 5], paddle: [0, 1, -1] };
export const POWERS = ['hot', 'cold', 'glue', 'wind', 'slow'], LOOPS = ['magnet', 'torch', 'chug', 'drain', ...POWERS];   // (a power that is held: "on-hot" when it begins, the hum "hot" as long as it lasts)

const TAU = Math.PI * 2, HZ = (m) => 440 * 2 ** ((m - 69) / 12), cl = (v, a = 0, b = 1) => (v < a ? a : v > b ? b : v), db = (v) => 10 ** (v / 20);
const PC = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 }, pc = (n) => (PC[n[0].toLowerCase()] + (n[1] === '#' ? 1 : n[1] === 'b' ? -1 : 0) + 12) % 12, rng = (s) => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
export const midi = (n) => { const m = /^([a-g][#b]?)(\d)$/.exec(n); if (!m) throw new Error('note ' + n); return 12 * (+m[2] + 1) + pc(m[1]); };
const KIND = { '': [0, 4, 7], m: [0, 3, 7], maj7: [0, 4, 7, 11], m7: [0, 3, 7, 10], m6: [0, 3, 7, 9], 7: [0, 4, 7, 10], sus: [0, 5, 7, 10], 6: [0, 4, 7, 9], add9: [0, 2, 4, 7] };
export const chord = (s) => { const m = /^([A-G][#b]?)(maj7|m7|m6|add9|sus|m|7|6)?(?:\/([A-G][#b]?))?$/.exec(s); if (!m) throw new Error('chord ' + s); const r = pc(m[1]); return { bass: m[3] ? pc(m[3]) : r, tones: KIND[m[2] || ''].map((t) => (r + t) % 12) }; };
export const parseBar = (s) => s.trim().split(/\s+/).map((x) => { const [n, l] = x.split(':'); return { n: n === 'r' ? null : midi(n), len: +(l || 1) }; });
export const homeOf = (id) => ((ROOMS[id] || {}).home || 0) + ALL.high;

// ---------- how loud is it? (the measure of television, for two speakers): the whole piece, or with sec = 0.4 the loudest moment of that length
export function loudness(chs, sec = 0) {
  const f1 = 1681.974, q1 = 0.70718, f2 = 38.1355, q2 = 0.50033, K = Math.tan(Math.PI * f1 / RATE), Vh = 10 ** (3.99984 / 20), Vb = Vh ** 0.49967, a0 = 1 + K / q1 + K * K, B = [(Vh + Vb * K / q1 + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / q1 + K * K) / a0], A1 = [2 * (K * K - 1) / a0, (1 - K / q1 + K * K) / a0], J = Math.tan(Math.PI * f2 / RATE), j0 = 1 + J / q2 + J * J, A2 = [2 * (J * J - 1) / j0, (1 - J / q2 + J * J) / j0];
  const list = Array.isArray(chs) ? chs : [chs, chs], n = list[0].length, w = Math.max(1, Math.round((sec || 0.4) * RATE)), hop = Math.round(w / 4), P = new Float64Array(Math.ceil(n / hop) + 1), [b0, b1, b2] = B, [c1, c2] = A1, [d1, d2] = A2;
  for (const d of new Set(list)) { const g = list.filter((x) => x === d).length; let x1 = 0, x2 = 0, y1 = 0, y2 = 0, z1 = 0, z2 = 0; for (let i = 0; i < n; i++) { const x = d[i], y = b0 * x + b1 * x1 + b2 * x2 - c1 * y1 - c2 * y2, z = y - 2 * y1 + y2 - d1 * z1 - d2 * z2; x2 = x1; x1 = x; y2 = y1; y1 = y; z2 = z1; z1 = z; P[(i / hop) | 0] += g * z * z; } }
  const L = (v) => -0.691 + 10 * Math.log10(v + 1e-12), M = []; for (let i = 0; i < Math.max(1, Math.ceil(n / hop) - 3); i++) M.push((P[i] + (P[i + 1] || 0) + (P[i + 2] || 0) + (P[i + 3] || 0)) / w); if (sec) return L(Math.max(...M)); const ok = M.filter((v) => L(v) > -70), mean = (a) => a.reduce((s, v) => s + v, 0) / (a.length || 1), r = L(mean(ok)) - 10; return L(mean(ok.filter((v) => L(v) > r)));
}
const scale = (chs, d) => { const g = db(d); for (const x of Array.isArray(chs) ? chs : [chs]) for (let i = 0; i < x.length; i++) x[i] *= g; return chs; };

// ---------- the instruments: every note once, kept for the next time
export function makeBand(seed = 7) {
  const rnd = rng(seed), N = () => rnd() * 2 - 1, kept = new Map(), once = (k, f) => { let a = kept.get(k); if (!a) kept.set(k, (a = f())); return a; }, TC = TONE.celesta, TH = TONE.harp, TB = TONE.bell, TV = TONE.choir, TG = TONE.glass;
  const make = (sec, f, a = 0.004) => { const n = Math.floor(sec * RATE), d = new Float32Array(n), e = Math.min(n >> 1, Math.floor(0.05 * RATE)); for (let i = 0; i < n; i++) { const t = i / RATE; d[i] = f(t, i) * cl(t / a) * cl((n - i) / e); } return d; };
  const sin = (f, t) => Math.sin(TAU * f * t), ph = (f) => Math.sin(TAU * f), slide = (f0, f1, k) => (t) => f1 * t + (f0 - f1) * (1 - Math.exp(-k * t)) / k;
  // a plucked string (a delay line that loses its high notes), soft like a harp: plucked in the middle, with a round body
  const harp = (m) => once('ha' + m, () => { const f = HZ(m), n = Math.floor(2 * RATE), P = RATE / f - 0.5, k = Math.floor(P), fr = P - k, o = k + 2, y = new Float32Array(n + o); let l = 0, q = 0, mean = 0; for (let i = 0; i < o; i++) { l += TH.bright * (N() - l); q += 0.55 * (l - q); y[i] = q; mean += q / o; } for (let i = 0; i < o; i++) y[i] -= mean; const g = Math.exp(-TH.fall / f); for (let i = 0; i < n; i++) { const a = i + o, u = y[a - k] * (1 - fr) + y[a - k - 1] * fr, v = y[a - k - 1] * (1 - fr) + y[a - k - 2] * fr; y[a] = g * 0.5 * (u + v); } let p = 0; for (let i = 0; i < 3000; i++) p = Math.max(p, Math.abs(y[i + o])); return make(2, (t, i) => 0.62 * y[i + o] / p + TH.body * sin(f, t) * Math.exp(-t * 3.2) + 0.1 * sin(2 * f, t) * Math.exp(-t * 6), 0.005); });
  const celesta = (m) => once('ce' + m, () => { const f = HZ(m), s = TC.fall + (m - 60) * 0.04; return make(1.9, (t) => 0.8 * sin(f, t) * Math.exp(-t * s) + TC.glow * sin(2.002 * f, t) * Math.exp(-t * s * 1.8) + TC.strike * sin(4.01 * f, t) * Math.exp(-t * 9) + TC.strike / 4 * sin(6.8 * f, t) * Math.exp(-t * 26)); });
  const bell = (m) => once('be' + m, () => { const f = HZ(m), hi = f * 2.76 < 11000 ? 1 : 0; return make(2.4, (t) => 0.5 * (sin(f, t) + sin(f * 1.0035, t)) * Math.exp(-t * TB.fall) + hi * TB.glass * sin(2.76 * f, t) * Math.exp(-t * 6) + 0.12 * sin(2 * f, t) * Math.exp(-t * 4), 0.005); });
  // wet fingers on the edge of a glass: pure and slow
  const glass = (m, L) => once(`gl${m}/${L}`, () => { const f = HZ(m), o = rnd() * TAU; return make(L + 0.7, (t) => { const a = cl(t / TG.swell), z = cl((L + 0.7 - t) / 0.7); return (0.45 * sin(f, t) + 0.35 * Math.sin(TAU * f * 1.002 * t + o) + TG.glow * sin(2.001 * f, t) + 0.03 * sin(3.003 * f, t)) * a * a * (3 - 2 * a) * z * z * (0.86 + 0.14 * Math.sin(TAU * 3.4 * t + o)); }); });
  // three singers: one wave of the voice as a table, each singer a little higher or lower, slow vibrato
  const SIZE = 1024, table = (f) => { const a = new Float32Array(SIZE + 1), H = Math.min(12, Math.floor(9000 / f)), F = TV.vowel; for (let k = 1; k <= H; k++) { const x = f * k, g = (1 / (1 + ((x - F) / 130) ** 2) + 0.2 / (1 + ((x - F - 430) / 190) ** 2) + 0.03 / (1 + ((x - 2500) / 350) ** 2) + 0.05) / k ** 0.35 * (k === 1 ? 1.25 : 1); for (let i = 0; i <= SIZE; i++) a[i] += g * Math.sin(TAU * k * i / SIZE + k * k); } let p = 0; for (const v of a) p = Math.max(p, Math.abs(v)); for (let i = 0; i <= SIZE; i++) a[i] /= p; return a; };
  const choir = (m, L, up = 0.55, down = 0.7) => once(`ch${m}/${L}/${up}/${down}`, () => { const f = HZ(m), T = table(f), S = [-TV.spread + 0.0004, 0.0004, TV.spread].map((c, i) => ({ c: 1 + c, p: rnd(), v: 4.6 + i * 0.35, o: rnd() * TAU })); return make(L + down, (t) => { let s = 0; for (const x of S) { x.p += f * x.c * (1 + TV.wave * cl(t * 1.5) * Math.sin(TAU * x.v * t + x.o)) / RATE; x.p -= x.p | 0; const q = x.p * SIZE, i = q | 0; s += T[i] + (T[i + 1] - T[i]) * (q - i); } const a = cl(t / up), z = cl((L + down - t) / down); return s / 3 * a * a * (3 - 2 * a) * z * z * (3 - 2 * z); }); });
  const voice = (m, L) => choir(m, L, 0.13, 0.4);
  const drop = (m) => once('dr' + m, () => { const f = HZ(m); return make(0.4, (t) => ph(slide(f * 0.62, f, 34)(t)) * Math.exp(-t * 15), 0.005); });   // (a drop falls into water)
  const wind = (sec, mid, swell) => { let a = 0, b = 0, c = 0; return make(sec, (t) => { const s = swell(t), f = mid * (0.75 + 0.6 * s), k = TAU * f / RATE, q = 0.32; c = N(); a += k * b; const h = c - a - q * b; b += k * h; return b * 0.3 * (0.25 + 0.75 * s); }, 0.05); };   // (a filter that wanders up and down)
  // an echo of the house: eight delay lines and two that blur, another set for the right ear. round = the sound goes round (music), ring = it rings out (short sounds)
  const echo = (d, { wet = 0.3, size = 1, damp = 0.4, side = 0, round = false, ring = 0 }) => {
    wet *= ALL.echo; const pre = round ? Math.min(d.length, 3 * RATE) : 0, n = d.length + Math.floor(ring * RATE), X = new Float32Array(pre + n), Y = new Float32Array(pre + n), out = new Float32Array(n), keep = 1 - damp; if (pre) X.set(d.subarray(d.length - pre)); X.set(d, pre);
    for (const x of [606, 647, 695, 738, 774, 811, 847, 880]) { const b = new Float32Array(Math.round((x + side * 13) * size)), m = b.length; let i = 0, l = 0; for (let k = 0; k < X.length; k++) { const y = b[i]; l = y * keep + l * damp; b[i] = X[k] + l * 0.8; if (++i === m) i = 0; Y[k] += y * 0.125; } }
    for (const x of [303, 186]) { const b = new Float32Array(x + side * 7), m = b.length; let i = 0; for (let k = 0; k < Y.length; k++) { const y = b[i], v = Y[k] + y * 0.5; b[i] = v; if (++i === m) i = 0; Y[k] = y - v * 0.5; } }
    for (let i = 0; i < n; i++) out[i] = (i < d.length ? d[i] : 0) * (1 - Math.min(1, wet) * 0.35) + Y[pre + i] * wet * 2.2; return out; };
  const mix = (sec, L) => { const d = new Float32Array(Math.floor(sec * RATE)); for (const [a, t, g] of L) { let k = Math.round(t * RATE); for (let i = 0; i < a.length && k < d.length; i++, k++) d[k] += a[i] * g; } return d; };
  return { harp, celesta, bell, glass, choir, voice, drop, wind, echo, mix, make, sin, ph, slide, N, rnd };
}

// ---------- a tune
export function renderMagic(id) {
  const S = ROOMS[id] || ROOMS.map, B = makeBand(11), key = S.key + ALL.high, e8 = 60 / (S.bpm * ALL.speed) / S.beat8, bar = e8 * S.n8, CH = S.chords.split(' ').map(chord).map((c) => ({ bass: (c.bass + key + 24) % 12, tones: c.tones.map((t) => (t + key + 24) % 12) })), n = Math.round(bar * RATE) * 16, out = (k = 1) => new Float32Array(Math.round(n * k)), T0 = (b) => b * n / 16 / RATE;
  const put = (d, a, sec, g) => { const m = d.length; let at = ((Math.round(sec * RATE) % m) + m) % m; for (let i = 0; i < a.length; i++) { d[at] += a[i] * g; if (++at === m) at = 0; } }, near = (p, lo) => lo + (((p - lo) % 12) + 12) % 12;
  const harp = [out(), out()], sing = [out(), out()], air = [out(), out()], clock = out(0.5), lead = out(2), pan = (P, a, t, g, x) => { put(P[0], a, t, g * Math.cos((x + 1) * Math.PI / 4)); put(P[1], a, t, g * Math.sin((x + 1) * Math.PI / 4)); };
  const gH = db(ALL.harp), gB = db(ALL.bells), WALK = HARP[S.harp]; let V = [62, 67, 71];
  CH.forEach((c, b) => { const t = T0(b), low = near(c.bass, 38), up = []; for (let m = 50; up.length < 7; m++) if (c.tones.includes(m % 12)) up.push(m); pan(harp, B.harp(low), t, 0.8 * gH, -0.1);
    WALK[b % 2].forEach((k, e) => { if (k == null || (!e && b % 4)) return; const a = Array.isArray(k) ? null : B.harp(up[k]), at = t + e * e8 + (B.rnd() - 0.5) * 0.014, g = (e % 2 ? 0.34 : 0.46) * (0.85 + 0.3 * B.rnd()) * gH; if (!a) k.forEach((q, i) => pan(harp, B.harp(up[q]), at + i * 0.016, g * 0.62, -0.45 + 0.1 * q)); else pan(harp, a, at, g, -0.45 + 0.1 * k); });
    if (b === 15) up.concat(up.map((m) => m + 12)).slice(1, 9).forEach((m, k) => pan(harp, B.harp(m), t + bar - (8 - k) * 0.075, (0.12 + 0.012 * k) * gH, -0.4 + 0.1 * k));   // (a small run up into the first bar)
    // three voices, each goes to the nearest note of the new chord that nobody has yet
    const used = new Set(); V = V.map((v) => { let best = 0, bd = 99; for (let m = 57; m < 75; m++) if (c.tones.includes(m % 12) && !used.has(m)) { const d = Math.abs(m - v) + (m < 60 ? 0.6 : 0); if (d < bd) { bd = d; best = m; } } used.add(best); return best; }); V.forEach((m, i) => pan(sing, B.choir(m, Math.round(bar * 50) / 50, 0.6, 0.8), t - 0.25, 0.34 * GROW[b], (i - 1) * 0.75));
    // far away something glitters, one or two in a bar, always notes of the chord
    for (const e of S.far === 'drop' ? [1, 4, 5] : b % 2 ? [3] : [1, 4]) { const m = near(c.tones[Math.floor(B.rnd() * c.tones.length)], 86), at = t + (e + (B.rnd() < 0.5 ? 0 : 0.5)) * e8, g = (0.055 + 0.03 * B.rnd()) * gB, x = B.rnd() < 0.5 ? -0.8 : 0.8; if (S.far === 'drop') pan(harp, B.drop(m - 12), at, g * 1.5, x); else if (S.far === 'spark') pan(harp, B.celesta(m), at, g * 0.9, x); else if (S.far === 'firefly') { pan(harp, B.bell(m), at, g * 0.8, x); pan(harp, B.bell(m), at + 0.16, g * 0.55, x * 0.8); } else pan(harp, B.bell(m), at, g, x); }
    if (S.tick) for (let e = 0; e < S.n8; e += 2) pan(harp, tick(B, e % 4), t + e * e8, 0.15 * S.tick, e % 4 ? 0.35 : 0.2); });
  // the wind at the window: slow breaths, its end melts into its beginning
  const len = n / RATE, over = Math.floor(1.5 * RATE); [0, 1].forEach((s) => { const w = B.wind(len + 1.6, S.air, (t) => 0.5 - 0.5 * Math.cos(TAU * (4 * t / len + 0.12 * s)) * (0.75 + 0.25 * Math.sin(TAU * t / len))); for (let i = 0; i < n; i++) air[s][i] = i < over ? w[i] * Math.sqrt(i / over) + w[n + i] * Math.sqrt(1 - i / over) : w[i]; });
  // the little clockwork: a tiny bell on every beat and soft plucked eighths on two notes, a soft low string like a heart
  const low = near((CH[0].bass + 0) % 12, 41); for (let b = 0; b < 8; b++) { const t = T0(b), c = CH[b], d = CH[b + 8].tones.filter((x) => c.tones.includes(x)), p = near(d.length ? d[0] : CH[0].tones[0], 74); for (let e = 0; e < S.n8; e++) put(clock, B.celesta(p + (e % 2 ? 5 : 0)), t + e * e8, e % 2 ? 0.13 : 0.22); put(clock, B.harp(low), t, 0.4); put(clock, B.harp(low), t + e8 * (S.n8 - 1), 0.22); }
  const play = (ins, m, t, L, g) => put(lead, ins === 'glass' || ins === 'voice' ? B[ins](m, Math.max(0.2, Math.round(L * 50) / 50)) : B[ins](m), t, g * (ins === 'glass' ? 0.8 : ins === 'voice' ? 0.75 : 1));
  S.tune.forEach((row, b) => { let e = 0; const P = parseBar(row); if (P.reduce((s, x) => s + x.len, 0) !== S.n8) throw new Error(`${id} bar ${b + 1}: ${row}`); for (const x of P) { if (x.n != null) { const t = T0(b) + e * e8 + (B.rnd() - 0.5) * 0.01, g = (e === 0 ? 0.5 : e % 2 ? 0.36 : 0.43) * (b > 23 ? 0.55 : 1), L = x.len * e8 * 0.92; play(S.lead, x.n + key, t, L, g); if (b > 7 && b < 16 && e % (S.beat8 === 3 ? 3 : 4) === 0 && (S.n8 === 8 || e === 0)) play(S.second, x.n + key - (S.second === 'bell' ? 0 : 12), t + 0.012, L, g * 0.5); } e += x.len; } });
  const E = (d, side, o) => B.echo(d, { side, round: true, ...o }), gC = 0.9 * S.choir * db(ALL.choir), gW = 0.16 * S.wind * db(ALL.wind), base = [0, 1].map((s) => { const h = E(harp[s], s, { wet: 0.34, size: 1.1 }), c = E(sing[s], s, { wet: 0.5, size: 1.25, damp: 0.55 }), w = air[s]; for (let i = 0; i < n; i++) h[i] += gC * c[i] + gW * w[i]; return h; });
  // harp, choir and wind 2.5 below the whole, the melody 3.5; the clockwork is far below them until the last half minute
  const beat = E(clock, 0, { wet: 0.25 }), tune = E(lead, 1, { wet: 0.42, size: 1.15 }), to = (d, l) => scale(d, l - loudness(d)); to(base, ALL.music - 2.5); to(tune, ALL.music - 3.5 + ALL.melody); to(beat, ALL.music - 5.5 + ALL.clockwork); return { id, rate: RATE, len, bar, base, beat, tune };
}
const tick = (B, b) => { const k = 'tick' + (b ? 1 : 0); return (B[k] = B[k] || B.make(0.12, (t) => (0.8 * B.sin(b ? 740 : 980, t) + 0.35 * B.sin(b ? 1490 : 1960, t)) * Math.exp(-t * 55), 0.004)); };

// ---------- the short sounds. They use the notes G, A and D nearly everywhere: these fit to nearly every chord, and home moves them into the room
export function renderMagicSounds() {
  const B = makeBand(5), { harp, celesta, bell, glass, choir, drop, make, mix, sin, ph, slide, N } = B, n = midi, lo = (c) => { let l = 0; return () => (l += c * (N() - l)); }, S = {};
  const run = (I, notes, gap, g = 0.5, t0 = 0) => notes.split(' ').map((x, i) => [I(n(x)), t0 + i * gap, g]), oo = (notes, L, up, down, t, g) => notes.split(' ').map((x) => [choir(n(x), L, up, down), t, g]);
  // name, how loud at its loudest moment, the sound, its echo
  const put = (name, lufs, d, o = {}) => { const e = B.echo(d, { wet: o.wet ?? 0.3, size: o.size ?? 0.8, ring: o.ring ?? 0.7 }), f = Math.floor(0.25 * RATE); for (let i = 0; i < f; i++) e[e.length - 1 - i] *= i / f; scale(e, lufs + ALL.sounds - loudness(e, 0.4)); let p = 0; for (const v of e) p = Math.max(p, Math.abs(v)); if (p > 0.3) scale(e, 20 * Math.log10(0.3 / p)); S[name] = e; };
  const w1 = lo(0.06), w2 = lo(0.2), w3 = lo(0.1), w4 = lo(0.03), breath = (sec, w, g, a = 0.5) => make(sec, (t) => { const u = cl(t / sec) ** (Math.log(0.5) / Math.log(a)); return g * w() * Math.sin(Math.PI * u) ** 2; }, 0.02), cushion = (f0, f1, k, g = 1.2) => make(0.3, (t) => 0.9 * ph(slide(f0, f1, 16)(t)) * Math.exp(-t * k) + g * w3() * Math.exp(-t * (k + 10)), 0.007);
  const wood = (f, g = 1) => make(0.12, (t) => g * (0.7 * sin(f, t) + 0.25 * sin(f * 2.6, t)) * Math.exp(-t * 60), 0.004), hum = (f0, f1, sec) => make(sec, (t) => { const f = slide(f0, f1, 5)(t); return (0.55 * ph(f) + 0.25 * ph(2 * f) + 0.12 * ph(3 * f)) * Math.sin(Math.PI * cl(t / sec)) ** 0.8 * (0.85 + 0.15 * sin(9, t)); }, 0.04);
  // right and wrong, soft and kind
  put('star', -25, mix(1.6, [[bell(n('a5')), 0, 0.5], [bell(n('d6')), 0.09, 0.45], [harp(n('d5')), 0, 0.35]]));
  put('found', -23, mix(2, [...run(harp, 'g4 a4 d5 g5', 0.07, 0.4), ...run(bell, 'd6 g6', 0.12, 0.42, 0.26), [choir(n('d5'), 0.7, 0.2, 0.6), 0.2, 0.18]]));
  put('wrong', -27, mix(1.5, [[choir(n('a4'), 0.22, 0.09, 0.25), 0, 0.4], [choir(n('g4'), 0.4, 0.09, 0.45), 0.3, 0.42], [harp(n('d4')), 0.3, 0.35]]), { wet: 0.25 });   // (two hummed notes, one step down: "oh-oh", never a buzzer)
  put('no', -28, mix(0.7, [[harp(n('d4')), 0, 0.5], [harp(n('c4')), 0.13, 0.45]]), { wet: 0.2, ring: 0.4 });
  put('piece', -24, mix(1.6, [[bell(n('g4')), 0, 0.45], [bell(n('g5')), 0.02, 0.2], [celesta(n('d5')), 0.08, 0.38], [breath(0.9, w1, 1.6), 0, 0.3]]), { wet: 0.4 });
  // the gate: words appear like paper that unfolds; a way opens; the start; the end
  put('open', -26, mix(1.5, [...run(harp, 'd5 g5 a5', 0.09, 0.42), [breath(0.45, w2, 1.2), 0, 0.35]]));
  put('fold', -25, mix(1.8, [...run(harp, 'd4 g4 a4 d5 g5', 0.11, 0.4), ...run(celesta, 'g5 d6', 0.14, 0.24, 0.5), [breath(0.8, w1, 1.8), 0, 0.4]]), { wet: 0.38 });   // (boards fold up, a road rolls out)
  put('start', -24, mix(2.2, [...run(bell, 'g5 d6', 0.22, 0.42), [bell(n('g6')), 0.48, 0.34], ...run(harp, 'g3 d4 g4', 0.22, 0.5), [choir(n('g4'), 0.9, 0.35, 0.7), 0.1, 0.26], [choir(n('d5'), 0.9, 0.35, 0.7), 0.1, 0.2]]), { wet: 0.42 });
  put('cheer', -23, mix(3.4, [...run(harp, 'g3 a3 d4 g4 a4 d5 g5 a5 d6 g6', 0.055, 0.36), ...oo('g4 b4 d5 g5', 1.5, 0.5, 1.1, 0.35, 0.2), ...[[0.7, 'd7'], [0.95, 'a6'], [1.15, 'g7'], [1.5, 'd7'], [1.9, 'g6'], [2.2, 'a6']].map(([t, x]) => [bell(n(x)), t, 0.13])]), { wet: 0.45, ring: 1.2 });
  put('win', -22, mix(4.2, [...run(celesta, 'd5 g5 b5', 0.24, 0.5), [celesta(n('d6')), 0.78, 0.5], [bell(n('g6')), 1.2, 0.42], [celesta(n('b5')), 1.2, 0.4], ...run(harp, 'g3 b3 d4 g4', 0.18, 0.4), ...run(harp, 'g3 d4 g4 b4 d5 g5', 0.06, 0.36, 1.2), ...oo('g4 b4 d5', 1.6, 0.5, 1.2, 1.05, 0.22)]), { wet: 0.42, ring: 1.2 });
  put('bravo', -24, mix(1.9, [...run(harp, 'g4 a4 d5 g5', 0.05, 0.38), ...run(celesta, 'd5 g5 a5 d6', 0.09, 0.36, 0.12), [bell(n('g6')), 0.5, 0.24]]), { wet: 0.38 });   // (a small win in the middle of a level: a guest is fed, the clock shows the right time)
  put('down', -27, mix(1.7, [...['a5', 'g5', 'd5', 'a4', 'g4'].map((x, i) => [drop(n(x)), 0.1 * i + 0.012 * i * i, 0.36]), ...run(harp, 'd5 a4 g4 d4', 0.14, 0.32), [breath(0.8, w1, 1.8, 0.3), 0, 0.5]]), { wet: 0.38 });   // (down the plughole, round and round: a slide, not a fright)
  put('lose', -25, mix(3.6, [[celesta(n('e5')), 0, 0.45], [celesta(n('d5')), 0.36, 0.42], [celesta(n('c5')), 0.72, 0.42], [celesta(n('b4')), 1.15, 0.46], [harp(n('c3')), 0, 0.5], [harp(n('g3')), 0.36, 0.3], [harp(n('g2')), 1.15, 0.5], [harp(n('d4')), 1.33, 0.28], [harp(n('g4')), 1.5, 0.28], ...oo('g4 b4', 1.2, 0.4, 1, 1, 0.18)]), { wet: 0.4, ring: 1 });   // (it ends friendly, on the home chord: "again?")
  // hands and feet, and what many rooms have
  put('tap', -30, mix(0.5, [[celesta(n('d6')), 0, 0.4]]), { wet: 0.2, ring: 0.3 }); put('grab', -28, mix(0.7, run(harp, 'g4 d5', 0.07, 0.5)), { wet: 0.2, ring: 0.4 }); put('drop', -27, mix(0.8, [[make(0.3, (t) => 0.8 * ph(slide(120, 62, 14)(t)) * Math.exp(-t * 13) + 1.4 * w3() * Math.exp(-t * 24), 0.006), 0, 0.9], [harp(n('g3')), 0.01, 0.4]]), { wet: 0.2, ring: 0.4 });
  put('hop', -33, mix(0.45, [[breath(0.3, w2, 1.3), 0, 0.6], [harp(n('d5')), 0.01, 0.12]]), { wet: 0.15, ring: 0.2 }); put('land', -31, cushion(105, 60, 16), { wet: 0.12, ring: 0.2 }); put('away', -27, mix(1, [...run(harp, 'd5 a4 g4', 0.08, 0.4), [breath(0.6, w1, 1.8), 0, 0.5]]));
  put('pop', -27, mix(0.6, [[make(0.12, (t) => ph(slide(300, 700, 18)(t)) * Math.exp(-t * 26), 0.005), 0, 0.5], [bell(n('g4')), 0.02, 0.3]]), { wet: 0.25, ring: 0.4 }); put('tock', -28, mix(0.4, [[harp(n('g4')), 0, 0.4], [celesta(n('g5')), 0, 0.2], [wood(880, 0.4), 0, 0.4]]), { wet: 0.2, ring: 0.3 }); put('letter', -26, mix(0.9, [[celesta(n('g4')), 0, 0.5]]), { wet: 0.3 }); put('bell', -24, mix(1.8, [[bell(n('g5')), 0, 0.5], [bell(n('g5')), 0.24, 0.4], [bell(n('d6')), 0, 0.2]]));
  put('splash', -27, mix(1.1, [[breath(0.5, w2, 1.4), 0, 0.7], ...[[0.06, 'c6'], [0.17, 'd6'], [0.31, 'a5'], [0.44, 'g6']].map(([t, x]) => [drop(n(x)), t, 0.3])]), { wet: 0.35 }); put('glow', -29, mix(1.4, [[bell(n('d6')), 0, 0.3], [bell(n('d7')), 0.05, 0.1]]), { wet: 0.5 }); put('wake', -30, mix(1.6, [[bell(n('g6')), 0, 0.2], [bell(n('d7')), 0.12, 0.13], [breath(0.9, w4, 3), 0, 0.3]]), { wet: 0.5 });
  put('boing', -26, mix(1, [[make(0.55, (t) => ph(slide(150, 330, 13)(t) + 0.16 * Math.sin(TAU * 9 * t) * Math.exp(-t * 6)) * Math.exp(-t * 6.5), 0.006), 0, 0.5], [harp(n('g4')), 0.02, 0.3], [bell(n('d6')), 0.16, 0.16]]), { wet: 0.3 }); put('click', -30, mix(0.5, [[wood(1200, 0.7), 0, 0.5], [celesta(n('d6')), 0.01, 0.2]]), { wet: 0.2, ring: 0.3 }); put('slap', -26, mix(0.5, [[make(0.16, (t) => 1.7 * w2() * Math.exp(-t * 28), 0.01), 0, 0.8], [harp(n('g4')), 0.01, 0.35]]), { wet: 0.25, ring: 0.4 });   // (slap: two hands meet)
  // the van and its roads: the button, off we go, the horn, a wall, the piano road
  put('press', -26, mix(1.1, run(celesta, 'd5 g5', 0.08, 0.45))); put('go', -24, mix(2, [...run(harp, 'g3 d4 g4 a4 d5 g5', 0.07, 0.42), ...run(bell, 'g5 d6', 0.14, 0.38, 0.42), [breath(1.3, w1, 2, 0.35), 0.2, 0.5]]), { wet: 0.4 }); put('horn', -26, mix(1.1, [...oo('g4 d5', 0.13, 0.05, 0.12, 0, 0.42), ...oo('g4 d5', 0.34, 0.05, 0.3, 0.27, 0.42)]), { wet: 0.25 }); put('bump', -28, mix(0.6, [[cushion(130, 66, 13), 0, 0.8], [harp(n('d3')), 0.01, 0.35]]), { wet: 0.2, ring: 0.3 }); put('key', -28, mix(1.3, [[celesta(n('g4')), 0, 0.45], [harp(n('g3')), 0.004, 0.25]]), { wet: 0.3 });
  // the kitchen: Foxino's rope flies, Rob puts down a spring
  put('rope', -26, mix(1.3, [[breath(0.5, w2, 1.6, 0.6), 0, 0.6], ...run(harp, 'd4 g4 a4 d5 g5', 0.035, 0.34, 0.04), [bell(n('d6')), 0.26, 0.14]])); put('spring', -27, mix(0.9, [[cushion(115, 64, 16, 0.8), 0, 0.5], ...run(harp, 'g3 g4', 0.09, 0.42), [make(0.4, (t) => ph(slide(196, 294, 9)(t) + 0.12 * Math.sin(TAU * 11 * t)) * Math.exp(-t * 9), 0.006), 0.09, 0.28]]), { wet: 0.25 });
  // the children's room: the lantern (a small brass latch, then its light glimmers up), the magnet (a hum that lifts)
  put('lantern', -27, mix(1.5, [[make(0.05, (t) => (0.4 * sin(1450, t) + 0.3 * sin(2310, t)) * Math.exp(-t * 110)), 0, 0.35], ...run(celesta, 'g5 a5 d6 g6', 0.045, 0.26, 0.05), [breath(0.7, w1, 1.5), 0.02, 0.35]]), { wet: 0.42 });
  put('lift', -26, mix(1.4, [[hum(196, 294, 0.75), 0, 0.5], [harp(n('g4')), 0.03, 0.3], [harp(n('d5')), 0.17, 0.3], [bell(n('d6')), 0.32, 0.14]]));
  // the train: the points, the brake lets off steam, two wagons meet, the engine sings
  put('switch', -26, mix(0.9, [[wood(620), 0, 0.5], [wood(930), 0.1, 0.5], ...run(harp, 'd5 g5', 0.1, 0.4, 0.02)]), { wet: 0.25 }); put('brake', -28, mix(1.2, [[breath(0.9, w2, 1.3, 0.25), 0, 0.8], [hum(294, 196, 0.8), 0, 0.2], [harp(n('d4')), 0.02, 0.25]]), { wet: 0.25 }); put('couple', -26, mix(0.9, [[cushion(150, 80, 18), 0, 0.6], [cushion(130, 70, 18), 0.12, 0.5], [bell(n('g5')), 0.13, 0.22]]), { wet: 0.25 });
  put('whistle', -26, mix(1.6, [...oo('g4 d5 a5', 0.16, 0.06, 0.12, 0, 0.3), ...oo('g4 d5 a5', 0.6, 0.06, 0.4, 0.3, 0.3), [breath(1, w2, 0.7, 0.4), 0, 0.3]]), { wet: 0.45 });
  // the bath: the net, three bubbles, the paddle, a polite duck
  put('net', -28, mix(1, [[breath(0.42, w2, 1.6, 0.45), 0, 0.8], [harp(n('a4')), 0, 0.2], [drop(n('d6')), 0.34, 0.24], [drop(n('g5')), 0.45, 0.2]])); put('bubble', -28, mix(1, [[drop(n('g5')), 0, 0.35], [drop(n('a5')), 0.09, 0.35], [drop(n('d6')), 0.2, 0.35], [bell(n('g6')), 0.24, 0.07]]), { wet: 0.35 }); put('paddle', -33, mix(0.6, [[breath(0.42, w1, 2.6), 0, 0.8], [drop(n('d5')), 0.24, 0.07]]), { wet: 0.2, ring: 0.3 });
  put('quack', -28, mix(0.7, [0, 0.2].map((t0) => [make(0.17, (t) => { const f = 300 * t - 190 * t * t; let s = 0; for (let k = 1; k < 7; k++) s += Math.sin(TAU * f * k) / k * (k > 2 && k < 5 ? 1.2 : 0.6); return 0.3 * s * Math.sin(Math.PI * cl(t / 0.17)); }, 0.012), t0, t0 ? 0.4 : 0.55])), { wet: 0.25, ring: 0.4 });
  // the old clock coughs: a small "hmpf" and a puff of dust
  put('cough', -28, mix(0.7, [[choir(n('g3'), 0.07, 0.04, 0.12), 0, 0.5], [choir(n('d3'), 0.1, 0.04, 0.16), 0.13, 0.5], [breath(0.4, w2, 1.2, 0.3), 0.1, 0.5]]), { wet: 0.25, ring: 0.4 });
  // the powers that are held begin with: a warm breath · falling ice flowers · a drop of honey · a gust · everything takes a deep breath
  put('on-hot', -28, mix(1.2, [[breath(0.8, w1, 2.6, 0.35), 0, 0.7], ...run(harp, 'g3 d4 g4', 0.05, 0.36, 0.04), [choir(n('g4'), 0.3, 0.12, 0.4), 0.05, 0.16]])); put('on-cold', -28, mix(1.4, run(celesta, 'g6 d6 a5 g5', 0.06, 0.32)), { wet: 0.45 }); put('on-glue', -28, mix(1, [[make(0.3, (t) => ph(slide(120, 260, 9)(t)) * Math.exp(-t * 9), 0.012), 0, 0.5], [harp(n('g3')), 0.02, 0.4], [harp(n('d4')), 0.12, 0.3]]), { wet: 0.25 }); put('on-wind', -28, mix(1.3, [[breath(1, w1, 3, 0.35), 0, 0.8], ...run(harp, 'd5 g5 a5', 0.05, 0.16, 0.06)]), { wet: 0.4 }); put('on-slow', -29, mix(1.6, [...run(celesta, 'd6 a5 g5', 0.17, 0.28), ...oo('g4 d5', 0.6, 0.3, 0.6, 0.1, 0.14)]), { wet: 0.45 });
  // hums without a seam: whole waves in 2 or 4 seconds; noise melts into its own beginning
  const loop = (name, lufs, sec, f, soft = false) => { const m = Math.round(sec * RATE), e = soft ? Math.floor(0.4 * RATE) : 0, a = new Float32Array(m + e); for (let i = 0; i < a.length; i++) a[i] = f(i / RATE); const d = a.slice(0, m); for (let i = 0; i < e; i++) d[i] = a[i] * Math.sqrt(i / e) + a[m + i] * Math.sqrt(1 - i / e); S[name] = scale(d, lufs + ALL.hums - loudness(d)); }, up = (f, t) => 0.5 + 0.5 * sin(f, t);
  loop('magnet', -33, 2, (t) => (0.6 * sin(196, t) + 0.25 * sin(294, t) + 0.12 * sin(392.5, t) + 0.05 * sin(588, t)) * (0.8 + 0.2 * sin(3, t))); loop('torch', -41, 2, (t) => 0.4 * sin(1175, t) * up(1.5, t) + 0.3 * sin(1568, t) * up(2, t + 0.1) + 0.2 * sin(1760, t) * up(2.5, t + 0.3));
  loop('hot', -35, 4, (t) => 1.6 * w1() * (0.6 + 0.25 * sin(2.5, t) + 0.15 * sin(6.25, t + 0.2)) + (0.05 * sin(196, t) + 0.03 * sin(294, t)) * (0.8 + 0.2 * sin(0.5, t)), true); loop('cold', -37, 4, (t) => 0.3 * sin(1175, t) * up(0.75, t) + 0.25 * sin(1760, t) * up(1, t + 0.2) + 0.16 * sin(2349, t) * up(1.25, t + 0.5) + 0.4 * w2() * (0.3 + 0.2 * sin(0.5, t)), true);
  loop('glue', -35, 4, (t) => { let s = 0; for (const [a, f0, f1] of [[0.15, 110, 196], [0.95, 98, 147], [1.6, 123, 220], [2.55, 98, 196], [3.2, 110, 165]]) { const u = t - a; if (u > 0 && u < 0.6) s += ph(slide(f0, f1, 10)(u)) * Math.min(1, u * 60) * Math.exp(-u * 9); } return 0.5 * s + 0.1 * sin(196, t) * (0.7 + 0.3 * sin(0.5, t)); }); let a = 0, b = 0; loop('wind', -36, 4, (t) => { const f = 420 + 150 * sin(0.5, t) + 60 * sin(1.25, t), k = TAU * f / RATE; a += k * b; const h = N() - a - 0.22 * b; b += k * h; return 0.3 * b * (0.7 + 0.3 * sin(0.75, t)); }, true);
  loop('slow', -38, 4, (t) => (0.4 * sin(392, t) + 0.3 * sin(392.5, t) + 0.25 * sin(587.25, t) + 0.12 * sin(196, t)) * (0.55 + 0.45 * sin(0.75, t)) + 0.5 * w4() * up(0.75, t), true); loop('chug', -34, 2, (t) => { const u = (t * 2) % 0.5 * 2, k = Math.floor(t * 4) % 4; return (k === 0 ? 1.5 : 0.95) * w2() * Math.sin(Math.PI * cl(u * 1.15)) ** 2 * (1 - 0.6 * u) + 0.08 * ph(80 * t) * Math.exp(-u * 5) * Math.min(1, u * 20); }, false); loop('drain', -35, 4, (t) => 1.6 * w1() * (0.7 + 0.3 * sin(1.25, t)) + 0.16 * ph(150 * t + 1.6 * sin(1.5, t)) * up(2.5, t), true);
  S.rate = RATE; return S;
}

// ---------- as a worker: { id } or { sounds: 1 } in, the numbers out
if (typeof WorkerGlobalScope !== 'undefined' && typeof self !== 'undefined' && self instanceof WorkerGlobalScope) self.onmessage = (e) => { const d = e.data; try { if (d.sounds) { const S = renderMagicSounds(); self.postMessage({ sounds: S }, Object.values(S).filter((x) => x.buffer).map((x) => x.buffer)); } else { const T = renderMagic(d.id); self.postMessage({ tune: T }, [T.base[0].buffer, T.base[1].buffer, T.beat.buffer, T.tune.buffer]); } } catch (x) { self.postMessage({ error: String(x), of: d }); } };
