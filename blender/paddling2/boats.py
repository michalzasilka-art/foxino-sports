"""boats.glb of PADDLING, the new one (Blender D).   blender -b --factory-startup -P boats.py -- <out folder> [fox bear hare rob owl]
Nodes: Boat_<team> > Drum_<team>, Head_<team> > Jaw_<team>, Tail_<team>; Boat_<team>_far = one simple mesh from 22 m on. Sizes: PLAN-FOR-D.md (shared notes), hull.py."""
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import hull as HU
import heads as HD
from pdl import hexl, join, both, write_glb, ntri, move, mirror

TEAMS = {
    "fox": dict(scale="round", seg=4, deckscales=True, plate=hexl("#7A3FE0"), bright=hexl("#A06BFF"), shade=hexl("#3B1E92"), deep=hexl("#4A2A9C"), inner=hexl("#6A3BC8"), trim=hexl("#FFC22E"), trim2=hexl("#D9771A"), drum=hexl("#E8452F")),
    "bear": dict(scale="tile", w=0.68, h=0.235, plate=hexl("#FF5F57"), bright=hexl("#FF9A7E"), shade=hexl("#A32543"), deep=hexl("#B22F4A"), inner=hexl("#D9434B"), trim=hexl("#FFE0A6"), trim2=hexl("#D0884A"), drum=hexl("#1FA8A0")),
    "hare": dict(scale="leaf", w=0.52, h=0.25, plate=hexl("#3FC463"), bright=hexl("#97EE74"), shade=hexl("#12694F"), deep=hexl("#1F7D55"), inner=hexl("#2FA45C"), trim=hexl("#FFE07A"), trim2=hexl("#C9A02E"), drum=hexl("#FF8A2A")),
    "rob": dict(scale="gem", w=0.50, h=0.205, deckscales=True, ice=hexl("#9FE4FF"), plate=hexl("#7CD0F8"), bright=hexl("#C2F0FF"), shade=hexl("#2C78C4"), deep=hexl("#3F8FD0"), inner=hexl("#5FB4E6"), trim=hexl("#FFFFFF"), trim2=hexl("#9DC3EA"), drum=hexl("#2E4FB8")),
    "owl": dict(scale="feather", w=0.50, h=0.235, plate=hexl("#2F3FA8"), bright=hexl("#6F86E8"), shade=hexl("#161D56"), deep=hexl("#161D56"), inner=hexl("#3A4CB8"), trim=hexl("#DFE8FA"), trim2=hexl("#8FA3D0"), drum=hexl("#FFB52E")),
}
MATS = {"M_ToyShiny": {}, "M_ToyWood": {}}


def keep(a, j, h, hero=True):
    """which scales there are: those over the water, and at both ends (they rise out of it) also those below"""
    z = float(HU.AL.z0(a))
    y = float(HU.rail(z)) - (j + 1) * h
    return y > ((-0.20 if z > 2.2 else -0.10) if hero else (-0.14 if z > 2.8 else 0.01))


def boat(name):
    T = TEAMS[name]
    head, tail = getattr(HD, name)(T), getattr(HD, "tail_" + name)(T)
    sc = both(HU.scales(T, keep=lambda a, j: keep(a, j, T.get("h", 0.205), name == "fox"), h=T.get("h", 0.205), w=T.get("w", 0.56)))
    body = [("M_ToyShiny", sc), ("M_ToyShiny", both(HU.below(T))), ("M_ToyShiny", both(HU.rails(T))), ("M_ToyShiny", HU.deck(T, True)), ("M_ToyShiny", HU.deck(T, False)), ("M_ToyShiny", HU.seat_drummer(T)),
            ("M_ToyWood", HU.inside(T)), ("M_ToyWood", HU.ribs(T)), ("M_ToyWood", HU.benches(T)),
            ("M_ToyShiny", HU.belly([(0, -0.300, 3.0), (0, -0.305, 3.6), (0, -0.305, 4.2), (0, -0.290, 4.62), (0, -0.20, 4.88), (0, 0.02, 4.93), (0, 0.26, 4.95), (0, 0.50, 5.00), (0, 0.72, 5.07), (0, 0.92, 5.13)], [0.22, 0.21, 0.18, 0.13, 0.085, 0.075, 0.085, 0.105, 0.130, 0.150], [0.035, 0.035, 0.04, 0.045, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05], T, over=(0, -1, 0.6))),
            ("M_ToyShiny", HU.belly([(0, -0.28, -4.70), (0, -0.05, -4.90), (0, 0.25, -4.915), (0, 0.55, -4.985), (0, 0.80, -5.055), (0, 1.0, -5.12)], [0.06, 0.055, 0.062, 0.070, 0.078, 0.085], [0.04] * 6, T, over=(0, -0.2, -1)))]
    if name == "rob":                                                                               # (his stem ends under the breast plate)
        body[-2] = ("M_ToyShiny", HU.belly([(0, -0.300, 3.0), (0, -0.305, 3.6), (0, -0.305, 4.2), (0, -0.290, 4.62), (0, -0.20, 4.88), (0, 0.02, 4.93), (0, 0.26, 4.95), (0, 0.50, 4.99), (0, 0.72, 5.04)], [0.22, 0.21, 0.18, 0.13, 0.085, 0.075, 0.085, 0.098, 0.105], [0.035, 0.035, 0.04, 0.045, 0.05, 0.05, 0.05, 0.045, 0.03], T, over=(0, -1, 0.6)))
    for a, m in body:
        print("  ", name, a, ntri(m))
    pack = lambda L, at=(0, 0, 0): [(k, move(join([m for a, m in L if a == k]), -np.asarray(at, float))) for k in MATS if any(a == k for a, _ in L)]
    at, hi = np.array(head["at"]), np.array(head["hinge"])
    ks = [dict(name="Head_" + name, at=at, mesh=pack(head["head"], at), children=[dict(name="Jaw_" + name, at=hi - at, mesh=pack(head["jaw"], hi))]), dict(name="Tail_" + name, at=tail["at"], mesh=pack(tail["mesh"], tail["at"])), dict(name="Drum_" + name, at=(0, 0.12, 2.60), mesh=[("M_ToyShiny", HU.drum(T))])]
    for k in ks:
        print("  ", k["name"], ntri(k["mesh"]), *(ntri(c["mesh"]) for c in k.get("children", [])))
    HD.FAR = True
    head, tail = getattr(HD, name)(T), getattr(HD, "tail_" + name)(T)
    HD.FAR = False
    w, h = T.get("w", 0.56), T.get("h", 0.205)

    def low(z):                                                                                      # how far down the scales go there
        y, c = float(HU.rail(z)), 0
        while y - (c + 1) * h > ((-0.20 if z > 2.2 else -0.10) if name == "fox" else (-0.14 if z > 2.8 else 0.01)):
            c += 1
        return max(-0.29, y - c * h + (0.0 if name == "fox" else 0.25 * h))
    far = join([HU.far_hull(T, lambda a, j: keep(a, j, h, name == "fox"), w, h, low), HU.far_rest(T)] + [m for _, m in head["head"] + head["jaw"] + tail["mesh"]])
    print("  ", name, "far", ntri(far), "of it head", sum(ntri(m) for _, m in head["head"] + head["jaw"]), "tail", ntri(tail["mesh"]))
    return [dict(name="Boat_" + name, mesh=pack(body), children=ks), dict(name="Boat_" + name + "_far", mesh=[("M_ToyShiny", far)])]


if __name__ == "__main__":
    A = sys.argv[sys.argv.index("--") + 1:]
    L = []
    for n in A[1:] or list(TEAMS):
        L += boat(n)
        write_glb(os.path.join(A[0], "boat-" + n + ".glb"), L[-2:], MATS)
    if not A[1:]:
        write_glb(os.path.join(A[0], "boats.glb"), L, MATS)
