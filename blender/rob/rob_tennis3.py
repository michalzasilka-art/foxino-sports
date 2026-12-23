"""Rob's tennis moves, second version (Blender E, 23 Dec 2026). The old file rob_tennis.py stays; what is not here still comes from rob-tennis.glb.
He holds the racket in front of him and not on his belly, waits from foot to foot with the racket back, swings out of that, and after the hit his back foot comes through: he never stands on one leg."""
from rob_tennis import *
from rob_tennis import rk, neck, sym
import rob_tennis as OLD

RR = rk("b", (-.225, 1.05, .44), (.56, .70, .44), (.56, -.08, -.82), False)
RDY = {**OLD.RDY, "RH": RR, "LH": neck(RR, .150, (-.66, .64, .38), (-.58, -.16, -.79)), "hips": (0, .555, -.03), "turn": (0, 14, 0), "LE": (.5, -.2, 0), "RE": (.5, -.2, 0)}
END = dict(RDY)
FR, FL = (-.255, 0, .02), (.255, 0, .02)


def ready():
    k = []
    for t, x, y, h in ((0, .034, .540, 10), (.225, 0, .580, 20), (.45, -.034, .540, 10), (.675, 0, .580, 20)):
        s = x / .034
        k.append((t, dict(hips=(x, y, -.03), turn=(4 * s, 15, -3 * s), back=(3 * s, 8 - (y - .54) * 80, 3 * s), LF=("w", FL, (18, h - 6 * s, 0)), RF=("w", FR, (-18, h + 6 * s, 0)))))
    return Clip("tn_ready", .9, k, True, start=RDY, lag=dict(head=.03))


# the racket is back before the ball comes: k = 0 he waits, 1 = the ball is on its way
def fore_back(k=0., x=0., y=0.):
    g = lambda a, b: tuple(p + (q - p) * k for p, q in zip(a, b))
    return dict(hips=(-.035 + x, .565 + y - .02 * k, -.03), turn=g((-34, 13, 0), (-50, 12, 2)), back=g((-20, 6, 0), (-32, 4, 0)), head=(-4 * k, 3, 0), LE=(0, 0, 0), RE=(0, 0, 0), LG=OPEN,
                RH=rk("b", g((-.64, 1.04, .24), (-.82, 1.12, .04)), g((.02, .95, .16), (-.26, .92, -.24)), g((.35, -.1, .9), (-.15, .15, .95)), False), LH=("b", g((.52, 1.06, .38), (.74, 1.12, .28)), g((.2, .45, .85), (.75, .25, .45)), g((-.7, -.25, .4), (.0, -.4, .9))),
                RF=("w", (-.27, 0, -.06), (-50, 6 + 60 * max(0., x), 0)), LF=("w", (.21, 0, .12), (6, 6 + 60 * max(0., -x), 0)), LK=(.42, 0, 1), RK=(-.42, 0, 1))


def back_back(k=0., x=0., y=0.):
    g = lambda a, b: tuple(p + (q - p) * k for p, q in zip(a, b)); B = rk("b", g((-.05, 1.00, .49), (.03, 1.03, .50)), g((.34, .88, .06), (.50, .80, -.30)), g((-.40, .14, -.90), (-.70, .10, -.70)), False)
    return dict(hips=(.035 + x, .565 + y - .02 * k, -.03), turn=g((34, 13, 0), (52, 12, -2)), back=g((20, 6, 0), (32, 4, 0)), head=(4 * k, 3, 0), RH=B, LH=neck(B, .17, g((-.52, .38, .76), (-.40, .45, .80)), g((.30, -.10, -.94), (.60, -.10, -.80))), LG=CARRY, LE=g((.2, 0, .1), (.8, .3, .3)), RE=(-.2, .1, .3),
                LF=("w", (.27, 0, -.06), (50, 6 + 60 * max(0., -x), 0)), RF=("w", (-.19, 0, .12), (-6, 6 + 60 * max(0., x), 0)), LK=(.42, 0, 1), RK=(-.42, 0, 1))


def wait(pose, name, k, T):
    """from foot to foot, the racket goes along a little"""
    P = [(0, .035, -.012), (.25, 0, .012), (.5, -.035, -.012), (.75, 0, .012)]
    return Clip(name, T, [(f * T, pose(k + .10 * (x > 0) - .06 * (x < 0), x, y)) for f, x, y in P], True, start=RDY, lag=dict(head=.04))


def through(q, z):
    """after the hit: the back foot comes beside the front one, hips square, then two short steps back into the stand. q = the side of the back foot"""
    b, a = ("R", "L") if q < 0 else ("L", "R"); F = lambda x, y, z_, yaw, p: ("w", (x, y, z_), (yaw * q, p, 0))
    return [(.56, {b + "F": F(.265 * q, 0, -.04, 30, 58)}), (.66, {b + "F": F(.25 * q, .06, .10, 20, 40)}), (.77, {b + "F": F(.25 * q, 0, z, 14, 2)}), (.90, {b + "F": F(.25 * q, 0, z, 14, 0), a + "F": ("w", (-.20 * q, 0, z), (-14 * q, 10, 0))}), (.97, {a + "F": ("w", (-.23 * q, .045, z * .5), (-16 * q, 16, 0))}), (1.04, {a + "F": ("w", (-.255 * q, 0, .02), (-18 * q, 4, 0)), b + "F": F(.25 * q, 0, z, 14, 12)}), (1.11, {b + "F": F(.255 * q, .045, z * .5, 16, 18)})]


def fore():
    k = [(0, fore_back(0)), (.14, fore_back(.9)), (.22, dict(fore_back(1), hips=(-.06, .540, -.045), LF=("w", (.20, .05, .20), (0, 14, 0)))),
        (.32, dict(hips=(-.01, .520, .02), turn=(-36, 14, -3), back=(-26, 4, -2), head=(-10, 5, 0), LF=("w", (.20, 0, .25), (8, -4, 0)), RF=("w", (-.27, 0, -.07), (-50, 20, 0)), RH=rk("w", (-1.12, .70, -.24), (-.70, -.14, -.66), (-.66, -.05, .74)), LH=("b", (.70, 1.12, .26), (.7, .5, .4), (-.3, -.5, .8)))),
        (HIT, dict(hips=(.04, .560, .10), turn=(-2, 12, -5), back=(-8, 4, -4), head=(-20, 6, 0), LF=("w", (.20, 0, .25), (10, 0, 0)), RF=("w", (-.265, 0, -.06), (-38, 44, 0)), RH=rk("w", (-1.10, .95, .54), (-.95, .12, .24), (.10, .04, 1)), LH=("b", (.62, 1.12, .20), (.5, .7, .3), (-.6, -.2, .7)))),
        (.52, dict(hips=(.05, .590, .15), turn=(18, 8, -4), back=(12, 3, -2), RH=rk("w", (-.50, 1.34, 1.06), (-.30, .56, .76), (.86, .10, .42)), RE=(-.1, .35, .3))),
        (.66, dict(hips=(.03, .600, .18), turn=(36, 6, -1), back=(30, 3, 0), head=(-4, 2, 0), LH=("b", (.58, .98, .14), (.4, -.1, .8), (-.75, -.5, .1)))),
        (.74, dict(RH=rk("b", (-.08, 1.24, .47), (.80, .56, .02), (.40, .05, .90), False), RE=(-.1, .4, .4))),
        (.80, dict(hips=(.0, .560, .17), turn=(22, 12, 0), back=(18, 6, 0), LH=("b", (.46, .98, .32), (-.1, .5, .8), (-.85, -.2, 0)))),
        (.98, dict(hips=(.02, .565, .08), turn=(6, 14, 0), back=(5, 8, 0), RH=rk("b", (-.20, 1.03, .46), (.60, .70, .36), (.72, -.05, -.60), False), RE=(.3, .1, .1))), (1.22, END)]
    return Clip("tn_fore", 1.2333, sorted(k + through(-1, .24), key=lambda x: x[0]), start={**RDY, **fore_back(0)}, ext=True, marks=dict(hit=HIT), arc=True)


def back():
    """with one hand, big and open"""
    k = [(0, back_back(0)), (.14, back_back(.9)), (.22, dict(back_back(1), hips=(.06, .540, -.045), RF=("w", (-.17, .05, .22), (0, 14, 0)))),
        (.32, dict(hips=(.03, .520, .03), turn=(44, 14, 3), back=(24, 4, 2), head=(10, 5, 0), RF=("w", (-.16, 0, .28), (0, -4, 0)), LF=("w", (.27, 0, -.07), (52, 20, 0)), RE=(-.2, .2, .7), LE=(0, 0, 0), RH=rk("w", (.92, .69, -.10), (.70, -.16, -.68), (-.66, .10, -.75)))), (.36, dict(LH=("b", (.58, 1.02, .34), (.1, .5, .85), (-.4, -.4, -.5)), LG=SOFT)),
        (HIT, dict(hips=(.0, .572, .12), turn=(30, 12, 4), back=(12, 2, 3), head=(20, 6, 0), LF=("w", (.265, 0, -.06), (44, 42, 0)), RF=("w", (-.16, 0, .28), (0, 0, 0)), RH=rk("w", (.94, .96, .60), (.92, .13, .34), (-.36, .02, -.93)), RE=(-.1, .1, .3), LG=OPEN)), (.50, dict(LH=("b", (.80, 1.02, .02), (.90, -.1, -.1), (-.1, -.6, .6)))),
        (.52, dict(hips=(-.02, .595, .16), turn=(12, 9, 3), back=(-2, -1, 2), RH=rk("w", (.30, 1.50, 1.02), (.36, .70, .62), (-.80, .12, -.55)))),
        (.66, dict(hips=(-.03, .605, .18), turn=(-8, 6, 1), back=(-12, -4, 1), head=(4, -2, 0), RH=rk("b", (-.72, 1.40, .26), (-.36, .92, .10), (-.30, -.10, -.95), False), LH=("b", (.74, 1.00, .10), (.7, .0, .4), (-.3, -.6, .7)))),
        (.80, dict(hips=(.0, .560, .17), turn=(-10, 12, 0), back=(-8, 6, 0), head=(0, 3, 0), RH=rk("b", (-.56, 1.18, .34), (-.10, .94, .30), (.20, .05, -.95), False), LH=("b", (.52, .98, .30), (.0, .5, .8), (-.9, -.1, 0)))),
        (.98, dict(hips=(-.02, .565, .08), turn=(-3, 14, 0), back=(-2, 8, 0), RH=rk("b", (-.32, 1.02, .42), (.30, .80, .50), (.58, -.05, -.80), False), RE=(.3, 0, 0))), (1.22, END)]
    return Clip("tn_back", 1.2333, sorted(k + through(1, .26), key=lambda x: x[0]), start={**RDY, **back_back(0)}, ext=True, marks=dict(hit=HIT), arc=True)


def run():
    """short quick steps: the heel comes up behind him, but never to the hip (there the thigh would whip round)"""
    T, st = 8 * 2 / 30, .27; foot = [(0, (.115, 0, .21), -10), (.135, (.115, 0, .0), 4), (.27, (.115, 0, -.21), 42), (.40, (.12, .09, -.27), 64), (.58, (.125, .165, -.14), 48), (.76, (.12, .125, .10), 12), (.90, (.115, .05, .225), -8)]; k = []
    for f, q, a in foot:
        k.append((f * T, dict(LF=("w", q, (4, a, 0))))); k.append((((f + .5) % 1) * T, dict(RF=("w", (-q[0], q[1], q[2]), (-4, a, 0)))))
    for f, y in ((0, .575), (.12, .555), (.30, .590), (.42, .600)):
        for q in (0, .5): k.append(((f + q) * T, dict(hips=(0, y, 0))))
    a, b = rk("b", (-.36, 1.08, .42), (-.05, .84, .54), (.90, .0, -.10), False), rk("b", (-.52, .90, .10), (-.12, .40, .90), (.95, .05, .0), False); fwd, bck = ("b", (.34, 1.10, .40), (-.2, .75, .6), (-1, 0, .1)), ("b", (.50, .86, .02), (0, -.25, 1), (-1, 0, 0))
    k += [(0, dict(turn=(-10, 14, -2), back=(20, 6, 2), head=(0, 2, 0), LH=bck, RH=a)), (.5 * T, dict(turn=(10, 14, 2), back=(-20, 6, -2), head=(0, 2, 0), LH=fwd, RH=b))]
    return Clip("tn_run", T, k, True, start={**RDY, "LG": FIST, "RG": GRIP, "LK": (.15, 0, 1), "RK": (-.15, 0, 1)}, marks=dict(speed=round(.42 / (st * T), 2)), lag=dict(back=.02))


def renew(c, keys=()):
    """an old move with the new stand at both ends, and other keys (channel, second, value) where it was too quick"""
    for k, K in c.ch.items():
        if abs(K[0][0]) < 1e-6: K[0] = (0, RDY.get(k, K[0][1]))
        if abs(K[-1][0] - c.length) < 1e-6 and K[-1][1] == OLD.END.get(k): K[-1] = (c.length, RDY[k])
    for k, t, v in keys:
        c.ch[k] = sorted([x for x in c.ch[k] if abs(x[0] - t) > 1e-3] + ([] if v is None else [(t, v)]), key=lambda x: x[0])
    return c


def reach(q):
    c = OLD.reach(q)
    for h in ("RH", "LH"): c.ch[h] = [({.12: .18, .78: .86}.get(t, t), v) for t, v in c.ch[h]]
    return renew(c)


def clips():
    return [run(), reach(1), reach(-1), ready(), wait(fore_back, "tn_wait_fore", 0., 1.5), wait(back_back, "tn_wait_back", 0., 1.5), wait(fore_back, "tn_load_fore", .8, 1.2), wait(back_back, "tn_load_back", .8, 1.2), fore(), back()]
