# cl_cap.py - keeps a climber's hands within the arm's real length (cl_moves.ARMCAP): the game stretches the arm by the clip's "armL"/"armR".
# cl_build applies it to every key; the picture tools wrap a clip with wrap().
import math
from mathutils import Vector


def windows(M, name, key):
    return [w for k, w in {**M.CONTACTS.get(name, {}), **getattr(M, "MARKS", {}).get(name, {})}.items()
            if (k == key or k.startswith(key) and k[len(key):].isdigit()) and isinstance(w, (list, tuple)) and len(w) == 2]


def capped(r, M, name, t, p, rise, cap):
    """cap = (free, held): the most a free hand / a hand on a hold may stretch, in the game's units (the "arm" extras).
    A free hand is pulled straight back towards its shoulder; a hand on the rope slides up or down the rope; a hand on a hold stays."""
    up = Vector((0, 0, rise))
    for _ in range(4):
        info = r.solve(p, rise)[5]
        done = True
        for s in "LR":
            on = lambda key: any(a - 1e-6 <= t <= b + 1e-6 for a, b in windows(M, name, key))
            if on("hand" + s):
                continue
            R = cap[0] * 0.985 * info["len" + s]
            A, T = info["sh" + s], Vector((p["ax" + s], p["ay" + s], p["az" + s])) - up
            v = T - A
            if v.length <= R * 1.0005:
                continue
            done = False
            if on("rope" + s) and (v.x * v.x + v.y * v.y) < R * R:             # on the rope: the same rope, the hand a little lower or higher on it
                z = math.sqrt(R * R - v.x * v.x - v.y * v.y)
                T = Vector((T.x, T.y, A.z + (z if v.z > 0 else -z)))
            else:
                T = A + v * (R / v.length)
            p = dict(p)
            p["ax" + s], p["ay" + s], p["az" + s] = T + up
        if done:
            break
    return p


def wrap(r, M, name):
    """the clip's pose function, with the cap"""
    fn = M.CLIPS[name][2]
    cap = M.ARMCAP(name) if hasattr(M, "ARMCAP") else None
    if not cap:
        return fn

    def f(t):
        p, rise = fn(t)
        return capped(r, M, name, t, p, rise, cap), rise
    return f
