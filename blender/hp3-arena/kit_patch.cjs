// The lines for Coder 4's world that go with the second kit (big air, finish); the lines for the first kit are in the game already. Used by kit_game.cjs (browser) and kit_sim.cjs (Node);
// the same lines are in the hand-over note ARENA-KIT.md. A line that is already in the game is skipped.
const PATCH = {
  '/sports/snow/hp3world.js': [
    // the simple shapes make room
    ["    piece('scaffold',", "    if (!big) piece('scaffold',"], ["; piece('crowd-bridge',", "; if (!big) piece('crowd-bridge',"], ["  piece('finish',", "  if (!big) piece('finish',"],
    ["kit: AR }) : null;", "kit: AR }) : null, big = arena && arena.kit.pieces.finish;"],
    // the podium is made before the first update: the arena must be there from the start; the posts of the finish gate
    ["const W = { root, far,", "if (arena) solids.push(...arena.solids);\n  const W = { arena, root, far,"],
    // no tree in a stand
    ["  const field = makeField(E, kit, items,", "  if (arena) for (let i = items.length - 1; i >= 0; i--) if (!arena.free(items[i].x, items[i].z, 1.6)) items.splice(i, 1);\n  const field = makeField(E, kit, items,"]],
  '/sports/snow/hp3.js': [
    ["yaw: T.heading(s) + Math.PI, FX });", "yaw: T.heading(s) + Math.PI, FX, stump: W.arena && W.arena.podium });"]] };
module.exports = { PATCH };
