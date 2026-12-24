"""PARCELS: loose ones, three sizes with grips, blocks to stand on, hills of parcels, and the things for the words IN, ON, UNDER, BEHIND, BETWEEN, NEXT TO"""
from cg_lib import *

def band(w, h, d, tw, m="lemon", b=0.0, sides=(-1, 1), low=0.5, e=0.014):
    """the tape on a parcel: over the top (along z) and a piece down the front and the back"""
    out = [lay(-tw / 2, tw / 2, -d / 2 + b, d / 2 - b, h + e, m)]
    for sg in sides: out.append(look(quad([(-tw / 2, h * low, sg * (d / 2 + e)), (tw / 2, h * low, sg * (d / 2 + e)), (tw / 2, h - b, sg * (d / 2 + e)), (-tw / 2, h - b, sg * (d / 2 + e))], m), (0, 0, sg)))
    return out
def body(w, h, d, b): return rbox(w, h, d, b, "colour").tf(t=(0, h / 2, 0)).paint(lambda p: 0.74 + 0.26 * sm(0, h * 0.7, p[1]))
def arrows(w, h, d): k = min(h, d) * 0.80; return [look(quad([(sg * (w / 2 + 0.014), h / 2 + y * k, x * k) for x, y in SIGN["arrow"]], "core"), (sg, 0, 0)) for sg in (-1, 1)]
def parcel(w, h, d, q=1, b=0.07):
    """near: round edges, tape, an arrow on two sides that says where up is. far: a plain box with tape"""
    return [body(w, h, d, b)] + band(w, h, d, min(0.34, w * 0.24), b=b) + arrows(w, h, d) if q else [slab(w, h, d, "colour")] + band(w, h, d, w * 0.24, sides=(-1,))
def bit(q=1): return [slab(1.0, 0.9, 1.0, "colour", 0.8, True)] + (band(1.0, 0.9, 1.0, 0.26, sides=(-1,)) if q else [])       # the smallest, for thousands: 18 triangles with its underside (it tumbles)

# ---------- three sizes with a grip at both ends: whoever stands before it takes it with both hands. The hands are those of the `tray` in gadgets.json (34 cm apart). face = a place for a picture, uv 0..1
SIZES = {"s": (0.60, 0.50, 0.54, 0.25), "m": (0.95, 0.85, 0.80, 0.45), "l": (1.35, 1.05, 1.00, 0.55)}       # wide, high, deep, height of the grip. l: the grips are exactly as far apart as those of the tray: for two
def held(k, q=1):
    w, h, d, y = SIZES[k]; pre = f"parcel-{k}" if q else f"parcel-{k}-far"; b = 0.05 if k == "s" else 0.07
    P = ([body(w, h, d, b)] if q else [slab(w, h, d, "colour")]) + [lay(-0.09 - w * 0.03, 0.09 + w * 0.03, -d / 2 + b, d / 2 - b, h + 0.014, "lemon")] + [p for sg in ((-1, 1) if q else (-1,)) for p in grips(y, d / 2, q, sg)]
    s = min(h, d) * 0.62; f = [look(quad([(sg * (w / 2 + 0.016), h / 2 + a * s / 2, -sg * c * s / 2) for a, c in ((-1, -1), (-1, 1), (1, 1), (1, -1))], "card", 1.0, [(0.5 + c * 0.5, 0.5 - a * 0.5) for a, c in ((-1, -1), (-1, 1), (1, 1), (1, -1))]), (sg, 0, 0)) for sg in (1, -1)]
    return Node(pre, P, O, [Node(f"{pre}-face", f)])
def hands(k):
    """for the level: where the `tray` of gadgets.json has to lie (in the frame of the parcel) for the one before it and the one behind it, and how high the parcel hangs over the floor then"""
    w, h, d, y = SIZES[k]; z = d / 2 + GRIP["out"]; return {"grips": [[round(sx * GRIP["at"], 3), y, round(sg * z, 3)] for sg in (-1, 1) for sx in (1, -1)], "tray": {"front": [0, y, round(0.66 - z, 3)], "back": [0, y, round(z - 0.66, 3)]}, "lift": round(0.66 - y, 3)}

def block(w, h, d, q=1):
    """a big parcel to stand on: smooth clean sides, soft round edges, one broad band of tape"""
    r = 0.34
    if not q: return [pillow(w, h, d, r, 1, [(0, 0), (h - 0.12, 0), (h, 0.12)], "colour")] + band(w, h, d, 0.62, b=0.12, sides=(-1,), low=0.0)
    out = [pillow(w, h, d, r, 3, [(0.0, 0.05), (0.05, 0.0), (h - 0.20, 0.0), (h - 0.06, 0.05), (h, 0.20)], "colour")]; t, e = 0.31, 0.016
    s = Part(46); P = [(0.05, -d / 2 - e), (h - 0.20, -d / 2 - e), (h - 0.06 + e * 0.7, -d / 2 + 0.05 - e * 0.7), (h + e, -d / 2 + 0.20)]; P += [(y, -z) for y, z in P[::-1]]; I = [s.add([(-t, y, z), (t, y, z)], 0.74 + 0.26 * sm(0, 1.2, y)) for y, z in P]                 # one band that follows the round edges all the way
    for a, b in zip(I, I[1:]): s.face([a[0], b[0], b[1], a[1]], "lemon")
    s = s if sum(np.dot(newell(np.array([s.V[i] for i in F[0]])), np.mean([s.V[i] for i in F[0]], 0) - [0, h / 2, 0]) for F in s.F) > 0 else s.flip(); return out + [s]

def heap(nx, nz, layers, seed, q=1, u=1.25):
    """a hill of parcels at the edge: one tint for all, some lighter, some darker, a few grey-violet and one or two yellow. Only what one can see of them is there"""
    r = np.random.default_rng(seed); out = []; y = 0.0
    if not q: nx, nz, u = nx / 1.55, nz / 1.55, u * 1.55
    for k in range(layers if q else max(1, layers - 1)):
        a, b = nx - k * 1.2, nz - k * 1.2; hh = (0.80 + 0.30 * r.random()) * (1 if q else 1.45)
        if a < 0.7 or b < 0.7: break
        ia, ib = max(1, round(a)), max(1, round(b))
        for i in range(ia):
            for j in range(ib):
                inner = 0 < i < ia - 1 and 0 < j < ib - 1
                if inner and k + 1 < layers: continue                                    # hidden under the next layer
                if k and r.random() < 0.08: continue
                h = hh * (0.80 + 0.36 * r.random()); w, d = u * (0.82 + 0.18 * r.random()), u * (0.82 + 0.18 * r.random()); c = r.random(); m, g = ("colour", 0.72 + 0.34 * r.random()) if c < 0.80 else ("pearl", 0.9) if c < 0.94 else ("lemon", 0.95); dn = 0.12 if k else 0.0
                x, z = (i - (ia - 1) / 2) * u * 1.03 + 0.10 * (r.random() - 0.5), (j - (ib - 1) / 2) * u * 1.03 + 0.10 * (r.random() - 0.5); M = rot("y", (r.random() - 0.5) * 22)
                out += [p.tf(M, (x, y - dn, z)) for p in [slab(w, h + dn, d, m).paint(lambda p: min(1.0, g))] + ([lay(-w * 0.13, w * 0.13, -d / 2, d / 2, h + dn + 0.014, "pearl" if m == "lemon" else "lemon", 0.92)] if q else [])]
        y += hh * 0.90
    return out

# ---------- places: something stands in, on, under, behind, between or next to them. SPOTS = where (measured from the piece, flat); they go into parcels.json
SPOTS = {"open-box": {"in": [0, 0.10, 0], "next to": [2.1, 0, 0], "behind": [0, 0, 2.2], "in front of": [0, 0, -2.2]}, "shelf": {"on": [0, 1.62, 0], "on top": [0, 3.12, 0], "under": [0, 0, 0], "next to": [3.0, 0, 0], "behind": [0, 0, 1.6]}, "table": {"on": [0, 1.72, 0], "under": [0, 0, 0], "between": [0, 0, 0], "next to": [2.8, 0, 0], "behind": [0, 0, 1.9]},
         "buggy": {"on": [0, 1.12, 0.95], "under": [0, 0, 0.1], "behind": [0, 0, 2.9], "in front of": [0, 0, -2.9], "next to": [2.0, 0, 0]}, "block": {"on": [0, 2.40, 0], "behind": [0, 0, 2.9], "next to": [2.9, 0, 0]}, "block-low": {"on": [0, 1.20, 0], "behind": [0, 0, 2.7], "next to": [2.8, 0, 0]}, "carton": {"in": [0, 0.10, 0], "next to": [1.9, 0, 0], "behind": [0, 0, 1.9]}}
def open_box(q=1):
    """IN: an open parcel, one looks into it from the front: the front wall is lower"""
    w, d, t = 2.6, 2.2, 0.09; hf, hb = 1.05, 1.7; out = []; X, Z = w / 2, d / 2; hs = lambda z: hf + (hb - hf) * sm(-Z, Z * 0.2, z)
    for P, v in (([(-X, 0, -Z), (X, 0, -Z), (X, hf, -Z), (-X, hf, -Z)], (0, 0, -1)), ([(-X, 0, Z), (X, 0, Z), (X, hb, Z), (-X, hb, Z)], (0, 0, 1)), ([(X, 0, -Z), (X, 0, Z), (X, hb, Z), (X, hs(0), 0), (X, hf, -Z)], (1, 0, 0)), ([(-X, 0, -Z), (-X, 0, Z), (-X, hb, Z), (-X, hs(0), 0), (-X, hf, -Z)], (-1, 0, 0))): out.append(look(quad(P, "colour", [0.75 if p[1] == 0 else 1 for p in P]), v))
    x, z = X - t, Z - t
    for P, v in (([(-x, 0.08, -z), (x, 0.08, -z), (x, hf, -z), (-x, hf, -z)], (0, 0, 1)), ([(-x, 0.08, z), (x, 0.08, z), (x, hb, z), (-x, hb, z)], (0, 0, -1)), ([(x, 0.08, -z), (x, 0.08, z), (x, hb, z), (x, hs(0), 0), (x, hf, -z)], (-1, 0, 0)), ([(-x, 0.08, -z), (-x, 0.08, z), (-x, hb, z), (-x, hs(0), 0), (-x, hf, -z)], (1, 0, 0)), ([(-x, 0.08, -z), (x, 0.08, -z), (x, 0.08, z), (-x, 0.08, z)], (0, 1, 0))): out.append(look(quad(P, "inside", [0.6 if p[1] < 0.1 else 1 for p in P]), v))
    s = Part(); A = s.add([(-X, hf, -Z), (X, hf, -Z), (X, hs(0), 0), (X, hb, Z), (-X, hb, Z), (-X, hs(0), 0)]); B = s.add([(-x, hf, -z), (x, hf, -z), (x, hs(0), 0), (x, hb, z), (-x, hb, z), (-x, hs(0), 0)]); s.strip(A, B, "card"); out.append(up(s))
    def lid(a, b, v, m="colour"):                      # an open flap: goes from the edge a..b out along v, has two sides
        a, b, v = (np.array(p, float) for p in (a, b, v)); g = 0.06 * (b - a) / np.linalg.norm(b - a); P = [a, b, b + v - g * 2, a + v + g * 2]; n = np.cross(b - a, v); n = n / np.linalg.norm(n) * 0.035; n = n if n[1] > 0 else -n; e = Part(); A = e.add([p + n for p in P]); B = e.add([p - n for p in P], 0.85); e.strip(A, B, "card"); e.face(A, "inside" if q else m); e.face(B[::-1], m); return e.outward()
    return out + [lid((-X, hf, -Z), (X, hf, -Z), (0, -0.62, -0.50)), lid((-X, hb, Z), (X, hb, Z), (0, 0.50, 0.62)), lid((X, hs(0), 0.02), (X, hb, Z), (0.80, 0.10, 0)), lid((-X, hs(0), 0.02), (-X, hb, Z), (-0.80, 0.10, 0))] + ([look(quad([(-0.17, 0.0, -Z - 0.014), (0.17, 0.0, -Z - 0.014), (0.17, hf * 0.55, -Z - 0.014), (-0.17, hf * 0.55, -Z - 0.014)], "lemon"), (0, 0, -1))] if q else [])
def shelf(q=1):
    """ON (two heights) and UNDER: posts and two boards"""
    w, d = 4.4, 1.7; out = []
    for x in (-1, 1):
        for z in (-1, 1): out.append(tube([(x * (w / 2 - 0.16), 0, z * (d / 2 - 0.16)), (x * (w / 2 - 0.16), 3.55, z * (d / 2 - 0.16))], 0.105, 8 if q else 4, "pearl", (None, "pearl"), soft=60))
    for y in (1.5, 3.0): out.append(rbox(w, 0.14, d, 0.045, "colour").tf(t=(0, y + 0.05, 0)) if q else slab(w, 0.14, d, "colour", 1.0, True).tf(t=(0, y - 0.02, 0)))
    for y in (1.5, 3.0): out.append(look(quad([(-w / 2 + 0.3, y + 0.03, -d / 2 - 0.012), (w / 2 - 0.3, y + 0.03, -d / 2 - 0.012), (w / 2 - 0.3, y + 0.07, -d / 2 - 0.012), (-w / 2 + 0.3, y + 0.07, -d / 2 - 0.012)], "glow"), (0, 0, -1)))
    return out
def table(q=1):
    """ON, UNDER and BETWEEN: a board on two parcels"""
    out = []
    for sg in (-1, 1): out += [p.tf(t=(sg * 1.38, 0, 0)) for p in ([rbox(0.95, 1.45, 1.7, 0.07, "card").paint(lambda p: 0.74 + 0.26 * sm(-0.7, 0.4, p[1])).tf(t=(0, 0.725, 0))] + band(0.95, 1.45, 1.7, 0.24, b=0.07)[1:] if q else [slab(0.95, 1.45, 1.7, "card")])]
    return out + [rbox(4.0, 0.24, 2.1, 0.07, "colour").tf(t=(0, 1.58, 0)) if q else slab(4.0, 0.24, 2.1, "colour", 1.0, True).tf(t=(0, 1.46, 0))]
def buggy(q=1):
    """ON, UNDER, BEHIND, NEXT TO: a small delivery buggy, high on its wheels. It looks to -z"""
    out = []; k = 13 if q else 6
    s = Part(50); R = [(rrect(2.0, 4.0, 0.45, 3 if q else 1, i), y) for y, i in (((0.72, 0.10), (0.80, 0.0), (1.02, 0.0), (1.10, 0.08)) if q else ((0.72, 0.0), (1.10, 0.05)))]; s.loft([flat(P, y) for P, y in R], "pearl", [0.7, 0.85, 1, 1] if q else [0.7, 1], ("dark", "pearl")); out.append(s.out())
    c = Part(56); R = [(rrect(1.80, 1.55, 0.42, 3 if q else 1, i) + [0, dz], y) for y, i, dz in (((1.08, 0.0, 0), (1.50, 0.0, 0), (2.05, 0.10, 0.05), (2.25, 0.18, 0.08), (2.34, 0.34, 0.08)) if q else ((1.08, 0.0, 0), (2.32, 0.18, 0.05)))]; c.loft([flat(P, y) for P, y in R], "colour", 1, (None, "colour")); out.append(c.out().tf(t=(0, 0, -1.10)))
    out.append(look(quad([(x, y, z - 1.10) for x, y, z in ((-0.62, 1.46, -0.80), (0.62, 1.46, -0.80), (0.56, 2.02, -0.735), (-0.56, 2.02, -0.735))], "dark"), (0, 0, -1)))           # its window
    out += [look(quad([(sg * 0.50 + x, y, -2.012) for x, y in ((-0.17, 0.86), (0.17, 0.86), (0.17, 0.98), (-0.17, 0.98))], "glow"), (0, 0, -1)) for sg in (-1, 1)]
    for x, z, w, d, h in ((-0.93, 0.95, 0.10, 1.9, 0.34), (0.93, 0.95, 0.10, 1.9, 0.34), (0, 1.88, 1.80, 0.10, 0.33)): out.append(slab(w, h, d, "colour", 1.0).tf(t=(x, 1.06, z)))      # the low walls of its back
    for x in (-1, 1):
        for z in (-1.15, 1.20): out.append(lathe([(0.42, -0.16), (0.50, -0.08), (0.50, 0.08), (0.40, 0.17), (0.18, 0.17), (0, 0.13)] if q else [(0.50, -0.15), (0.50, 0.15), (0, 0.17)], k, ["dark", "dark", "dark", "dark", "pearl"] if q else ["dark", "pearl"], 1, 50).tf(rot("z", -90 * x), (x * 0.98, 0.50, z)))
    return out
def puzzle(q=1):
    """one lost piece, 1.3 m high, stands upright; its front is a little lighter. puzzle-face = a square for a picture"""
    def edge(a, b, s, n):                              # one side from a to b with a round nose (s = 1) or a round hole (-1)
        a, b = np.array(a, float), np.array(b, float); t = (b - a) / np.linalg.norm(b - a); o = np.array([t[1], -t[0]]); m = (a + b) / 2; r = 0.17
        if not s: return [a]
        return [a] + [m + o * s * (0.15) + r * (math.cos(w) * t + math.sin(w) * o * s) for w in np.linspace(PI * 1.30, -PI * 0.30, n)]
    pre = "puzzle" if q else "puzzle-far"; n = 9 if q else 4; k = 0.5; P = [p for a, b, s in (((-k, -k), (k, -k), 0), ((k, -k), (k, k), 1), ((k, k), (-k, k), 1), ((-k, k), (-k, -k), -1)) for p in edge(a, b, s, n)]; P = np.array(P) * 1.05 + [0, 0.55]
    s = Part(40); c = P.mean(0); f = lambda i, z: [(x, y, z) for x, y in (P + (c - P) * i)]; s.loft([f(0.05, -0.16), f(0, -0.11), f(0, 0.11), f(0.05, 0.16)] if q else [f(0, -0.15), f(0, 0.15)], ["colour", "pearl", "colour"] if q else "pearl", 1, ("colour", "colour")); s = s.heal(); k = 0.27
    return Node(pre, [s], O, [Node(f"{pre}-face", [look(quad([(x * k, 0.55 + y * k, sg * (0.172 if q else 0.162)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "card", 1.0, [(0.5 + sg * x * 0.5, 0.5 - y * 0.5) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), (0, 0, sg)) for sg in (-1, 1)])])
