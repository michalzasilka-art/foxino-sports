"""planet 7 NEON CANYON: colours and shapes (numpy only; the soft shapes come from ../ocean/ocean_lib.py, the ground work from Blender C's kit_lib)
Axes as in the kit: y up, metres, players go to +z, +x is on their LEFT. Things one meets look to -z (to the players), what flies (moth, traffic) looks to +z.
q = how fine: 2 = near, 1 = far, 0 = low (scenery only)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "ocean"))
import ocean_lib as B
from ocean_lib import *
# name here -> name in the file, colour as built. F_Colour = THE TINT of a piece, F_Matt = the ground of the planet, numbers keep their colour (things: colours: { 2: … })
TABLE = [("tint", "F_Colour", 0xa9efc6), ("tint2", "F_Colour-2", 0xffb06a), ("deep", "F_Colour-3", 0x5a1f52), ("belly", "F_Colour-4", 0xffd9c2), ("berry", "F_Colour-5", 0xc42a68), ("cap", "F_Colour-6", 0xe0a6c8), ("eye", "F_Colour-8", 0xf6a62c), ("eye2", "F_Colour-9", 0xc4741a),
         ("ground", "F_Matt", 0xb8407c), ("road", "F_Matt-5", 0x9fe6c0), ("cream", "F_Shell", 0xffefe2), ("dark", "F_Dark", 0x2a1c44), ("metal", "F_Metal", 0xd9dbe6),
         ("lamp", "F_Glow", 0xffe0a8), ("rose", "F_Glow-1", 0xff9ac6), ("mint", "F_Glow-2", 0xb6ffce), ("lilac", "F_Glow-3", 0xcdb0ff), ("tone", "F_Glow-7", 0xfff0c0), ("use", "F_Use", 0x19f0dc), ("glass", "F_Glass", 0xcfe8ff)]
L.MATS[:] = [t[0] for t in TABLE]; L.FILE.clear(); L.LOOK.clear(); L.LIT = ("lamp", "rose", "mint", "lilac", "tone", "use")
for n, f, h in TABLE: L.FILE[n] = f; L.LOOK[n] = (lin(h), 0.4, 0.0)
N = B.N; N.clear()
def low(name, f): N.append(Node(name + "-low", flatten(f())))      # the light form of a thing: one body without parts, only for Low, far away

def poly(s, k, c=None): c = s.mean(0) if c is None else np.asarray(c, float); return c + (s - c) * k
def plate(P, t, top, edge, under=None, line=None, bev=0.035, y=0.0, inset=None, ao=1.0):
    """flat piece out of an outline (x, z): rim, line of light on the rim, top. inset = how far the line lies inside. P runs so that the outline may be a little hollow"""
    under = under or edge; c = P.mean(0); r = np.linalg.norm(P - c, axis=1).mean(); s = Part(40); f = lambda d, h: flat(ins(P, d) if d else P, y + h)
    if line: a, b = inset or 0.10, (inset or 0.10) + 0.06; R = [(f(bev, -t), under, .75), (f(0, -t + bev), edge, .85), (f(0, t - bev), edge, 1), (f(bev, t), edge, 1), (f(a, t), line, 1), (f(b, t), top, 1)]
    else: R = [(f(bev, -t), under, .75), (f(0, -t * 0.2), edge, 1), (f(bev, t), top, 1)]
    s.loft([x for x, _, _ in R], [m for _, m, _ in R[:-1]], [g * ao for _, _, g in R], (under, R[-1][1])); return s.out()
def tuft(at, d, l, w, mat, up=(0, 1, 0), ao=(0.72, 1.05)):
    """one pointed lock of fur: three sides, fat below, bent a little"""
    d = np.asarray(d, float); d = d / np.linalg.norm(d); x = np.cross(up, d); x = x / (np.linalg.norm(x) + 1e-9); u = np.cross(d, x); at = np.asarray(at, float); s = Part(75)
    a = s.add([at + x * w / 2, at - x * w / 2, at + u * w * 0.42], ao[0]); m = at + d * l * 0.45 + u * w * 0.12; b = s.add([m + x * w * 0.44, m - x * w * 0.44, m + u * w * 0.34], (ao[0] + ao[1]) / 2); t = s.add([at + d * l - u * w * 0.10], ao[1])
    s.strip(a, b, mat)
    for i in range(3): s.face([b[i], b[(i + 1) % 3], t[0]], mat)
    return s.heal()
def torus(R, r, mat, n=32, m=8, plane="z", ao=1):
    """a ring that stands (plane z: one goes through it along z) or lies (plane y)"""
    P = [(R * C(a), R * S(a), 0) if plane == "z" else (R * C(a), 0, R * S(a)) for a in np.linspace(0, 2 * PI, n, endpoint=False)]; return tube(P, r, m, mat, closed=True, ao=ao, up=(0, 0, 1) if plane == "z" else (0, 1, 0))
def card(w, h, z, back=False):
    """a place for a word, uv 0..1, looks to -z (back: to +z)"""
    s = Part(20); sg = 1 if back else -1; P = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]; I = s.add([(x, y, z) for x, y in P]); uv = [(0.5 + sg * x / w, 0.5 - y / h) for x, y in P]
    s.face(I if back else I[::-1], "cream", uv if back else uv[::-1]); return s

# ---------- a turn in rest for single nodes: B.TURN[name] = degrees about y, or ("x", degrees)
def turn_of(name): t = B.TURN.get(name, 0); return rot("y", t) if np.isscalar(t) else rot(*t)
def turns(path):
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); rest = b[20 + n:]
    for q in J["nodes"]:
        if q["name"] in B.TURN: t = B.TURN[q["name"]]; ax, d = ("y", t) if np.isscalar(t) else t; a = rad(d) / 2; q["rotation"] = [math.sin(a) if ax == k else 0 for k in "xyz"] + [math.cos(a)]
    j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 20 + len(j) + len(rest)) + struct.pack("<I4s", len(j), b"JSON") + j + rest)
