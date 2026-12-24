// TINY TEAM 2 · planet 7 · NEON CANYON: sentences in pieces (Coder 4, 24 Dec 2026), A1 to A2. The sentences with a gap for the rings come from the teacher's packages or from words.js (ring), as in today's level 7.
//   halves(R, used) -> [[beginning, end] × 3]     three beginnings and three ends, and only ONE end fits to each beginning (checked by hand)
//   pieces(R, text) -> { text, L: ['The snail', 'is', …] }     a whole sentence cut into 4 to 6 pieces for the bridge; a sentence they have just heard, if it is long enough
const HALVES = [
  [['I drink', 'some milk.'], ['I read', 'a good book.'], ['I wear', 'a warm hat.']],
  [['I eat', 'a banana.'], ['I ride', 'my bike.'], ['I open', 'the door.']],
  [['He plays', 'the guitar.'], ['He eats', 'an apple.'], ['He drives', 'a red car.']],
  [['It is cold,', 'so I wear a coat.'], ['I am hungry,', 'so I eat a sandwich.'], ['I am tired,', 'so I go to bed.']],
  [['Birds', 'can fly.'], ['Fish', 'live in water.'], ['Books', 'have many pages.']],
  [['What is', 'your name?'], ['How old', 'are you?'], ['Where do', 'you live?']],
  [['Can you', 'swim?'], ['Do you like', 'ice cream?'], ['Are you', 'happy?']],
  [['A dog', 'has got four legs.'], ['A clock', 'tells the time.'], ['A plane', 'flies in the sky.']],
  [['Yesterday I', 'went to the zoo.'], ['Tomorrow I', 'will go to the zoo.'], ['Now I', 'am going home.']],
  [['You cut bread', 'with a knife.'], ['You eat soup', 'with a spoon.'], ['You write words', 'with a pen.']],
  [['When it rains,', 'take an umbrella.'], ['When you are tired,', 'go to bed.'], ['When your hands are dirty,', 'wash them.']],
  [['We swim', 'in the sea.'], ['We sleep', 'in a bed.'], ['We write', 'with a pen.']],
  [['The snail is', 'very slow.'], ['The moth flies', 'to the lamp.'], ['The children play', 'a game.']],
];
const LINES = ['The snail is very slow today.', 'The moth loves the warm light.', 'We fly over the red canyon.', 'I can see two yellow buses.', 'She is wearing a blue hat.', 'My friend likes the big bus.', 'He goes to school by bus.', 'There is a lamp on the wall.'];
export function halves(R, used = []) { let L = HALVES.map((_, i) => i).filter((i) => !used.includes(i)); if (!L.length) { used.length = 0; L = HALVES.map((_, i) => i); } const i = R.pick(L); used.push(i); return R.shuffle(HALVES[i]); }
export function pieces(R, text = '') {
  let W = String(text || '').trim().split(/\s+/).filter(Boolean); if (W.length < 4 || W.length > 10 || /[.?!] \S/.test(text)) { text = R.pick(LINES); W = text.split(' '); }
  while (W.length > 6) { let k = 0; for (let i = 1; i < W.length - 1; i++) if (W[i].length + W[i + 1].length < W[k].length + W[k + 1].length) k = i; W.splice(k, 2, W[k] + ' ' + W[k + 1]); }   // (the two shortest neighbours become one piece)
  return { text, L: W };
}
