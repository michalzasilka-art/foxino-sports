// The lines that put the arena into Coder 4's world (hp3world.js) and game (hp3.js); used by kit_game.cjs (browser) and kit_sim.cjs (Node). The same lines are in the hand-over note ARENA-KIT.md.
const PATCH = {
  '/sports/snow/hp3world.js': [
    ["import { sstep } from './hp3track.js?v=1';", "import { sstep } from './hp3track.js?v=1';\nimport { makeArena } from './hp3arena.js?v=1';"],
    // the arena takes the place of addKit(AR, ...)
    [/if \(AR\) \{ const P = AR\.info\.pieces, al = .*\}\n/, "const arena = AR ? await makeArena(E, T, { low, toyMaterial, parent: root, kit: AR }) : null;\n"],
    // the beams start at the real lamps
    [/beams\.push\((\{ at: a\.toArray\(\)[^}]*\})\)/, "if (!arena) beams.push({ at: a.toArray(), dir: b.sub(a).toArray(), len: 34, r0: 0.9, r1: 5.5, glare: 1.2 })"],
    [/const FL = makeFloods\(/, "if (arena) beams.push(...arena.lamps); const FL = makeFloods("],
    [/update\(rdt, s\) \{/, "update(rdt, s, him = null) { if (arena) arena.update(rdt, him); W.arena = arena;"],
    [/draw\(s, cam\) \{/, "draw(s, cam) { if (arena) arena.draw(s, cam);"]],
  '/sports/snow/hp3.js': [
    [/W\.update\(rdt, st\.s\)/, "W.update(rdt, st.s, S.me && S.me.root.position)"],
    [/info: \{ pieces \}/, "info: { ...i, pieces }"]] };
module.exports = { PATCH };
