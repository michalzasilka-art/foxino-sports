// TINY TEAM 2 · lost Bips (lost.js): the one who sees the thing stays on a plate himself, the partner steps on the right one. It must count after about 0.3 s, for red and for blue (tests). Coder 4, 24 Dec 2026
//   ?split=1&level=l5&fast=1&hold=1   ->   await (await import('/tinyteam2/tests/lost-plates.js?' + Date.now())).run(TT)
export function run(T) {
  const G = T.G, LO = G.data.lost, out = [], says = [], say = G.say; G.say = (w, t, ms) => { if (/You see the thing/.test(t)) says.push(G.T); return say.call(G, w, t, ms); }; T.step(7);
  LO.list.forEach((q, i) => {
    const seer = i % 2 ? 'b' : 'a', other = i % 2 ? 'a' : 'b', f = q.front, put = (w, x, z, y = q.p.y) => G.put(w, { x, y: y + 0.1, z }, 0), away = (w) => put(w, f.x + (f.x - q.p.x) * 2, f.z + (f.z - q.p.z) * 2); put(seer, f.x, f.z); away(other); let n = 0; while (!(LO.at && LO.at.i === i && !LO.at.away && LO.at.wait <= 0) && n++ < 80) T.step(0.1);
    const A = LO.at; if (!A || A.i !== i) { out.push({ i, state: q.state, asks: false }); return; } const right = A.plates.find((p) => p.n === A.right), wrong = A.plates.find((p) => p !== right); put(A.r, wrong.x, wrong.z, wrong.y); T.step(1.3); put(G.other(A.r), right.x, right.z, right.y); const t0 = G.T; n = 0; while (q.state !== 'free' && n++ < 360) T.step(1 / 60); out.push({ i, seer: A.r, free: q.state === 'free', secs: +(G.T - t0).toFixed(2) }); T.step(2); });
  G.say = say; return { out, hints: says.length, pause: says.length > 1 ? +Math.min(...says.slice(1).map((t, i) => t - says[i])).toFixed(2) : null, err: T.S.err };
}
