"""Polished toy kit (Blender C): the shapes, colours and export of the "Polished toy" look (TOY-RULES.md).

Shapes are built as plain numbers, so every vertex carries ONE exact normal: flat faces keep their own normal right up to
the bevel and the bevel bends between them (the guide's "harden normals + weighted normals", without split vertices).
Author in Blender space: x right, y away, z up, front = -y (glTF +z), origin at the bottom centre, 1 unit = 1 m.

  Geo         triangles with a normal, a ramp, a height and a shade amount per vertex
  rpoly       any convex solid from planes, rounded (rbox = a rounded, tapered box)
  extrude     a rounded outline with thickness (doors, windows, side beams)
  lathe, tube, balls   round things
  paint       the soft vertical gradient (light and warm above, violet below) and the Deep colour in creases (ray-cast)
"""
import math
import random

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import tessellate_polygon

V3 = Vector

# ------------------------------------------------------------------ colours
# light / base / shade / deep; the first six are the guide's (page 5), the others follow its rule: light turns toward
# yellow and gets brighter, shade turns toward blue-violet and loses about a quarter
RAMPS = {
    "lime":   ("#D2F277", "#8EDB4B", "#3FA66B", "#1F6A70"),
    "orange": ("#FFC45C", "#FF9130", "#D9554A", "#8C2F63"),
    "blue":   ("#62A8FF", "#2F6BFF", "#3B3FCB", "#2F2585"),
    "coral":  ("#FFA07A", "#FF6B5E", "#CC3F6E", "#7D2A6B"),
    "sand":   ("#FFEBB8", "#F2CE8B", "#C98F78", "#80587F"),
    "yellow": ("#FFF08A", "#FFC928", "#DE8339", "#8C4A5E"),      # the boot, the kite
    "slate":  ("#A3B0CC", "#6B7394", "#4C4F80", "#332F62"),
    # Sunny meadow, close variants
    "grass2": ("#AEE36A", "#7CCB4A", "#3A9A68", "#1F6A70"),      # the second stripe, about 9% darker than lime
    "leaf":   ("#97D858", "#42A858", "#1D7D6A", "#14515F"),      # treetops (second colour 5FC46A, leaf 3DB66B)
    "leaf2":  ("#7FCE54", "#319D58", "#1A7264", "#124A58"),      # bushes, a step darker
    "wood":   ("#FFC98A", "#E39A5C", "#B0605F", "#6B3A60"),      # painted wood (clay A8623A, lighter)
    "bark":   ("#C98A5C", "#A8623A", "#7E4353", "#4E2A50"),
    "cream":  ("#FFFBEA", "#FFEFCF", "#EBC3A2", "#A87F92"),
    "path":   ("#FFF1CE", "#F7D89B", "#DBA384", "#8F6687"),      # the trail: sand F2CE8B, a step lighter, so every rider stands out
    "sky":    ("#A6E6FF", "#4FB9EC", "#3E7FC9", "#2F4A8C"),      # doors, shutters (sky 7FD6FF, stronger)
    "pine":   ("#74C97F", "#2B9463", "#176C63", "#0F4B59"),      # pines: plants 3DB66B, one step cooler than the leafy trees
    "young":  ("#CAE670", "#8CC74C", "#3E985A", "#1B6067"),      # birch leaves, the lightest green
    "white":  ("#FFFFFF", "#F6F1E8", "#CFC5DB", "#8C82B4"),      # birch bark
    "slate2": ("#A9B6DA", "#7985B3", "#535A94", "#393A72"),      # roofs (stone 6B7394, a little lighter)
    "cap":    ("#E3A878", "#B8703F", "#84474F", "#4E2A50"),      # small forest mushrooms
    "moss":   ("#CBEE6C", "#8CCB48", "#3F9360", "#1F5F66"),
    "log":    ("#FFD6A0", "#B8754A", "#824650", "#4E2A50"),      # the border logs: light on top, so the trail keeps a clear edge
    "wall1":  ("#93D597", "#58AE88", "#3B8F8A", "#2F7480"),      # the forest wall behind the trees: pine, leaf, birch and trunks, 20 % paler
    "wall2":  ("#AEDD85", "#6BBE80", "#439689", "#2F7480"),
    "wall3":  ("#D3E79B", "#A2D07C", "#62AC82", "#3B8286"),
    "wallt":  ("#B98F78", "#97706A", "#75606F", "#51526E"),
    "stone":  ("#E6E4EC", "#AEB5CE", "#7B80AC", "#565585"),
    "glass":  ("#C9F2FF", "#6CC6EE", "#3C78BE", "#2A4488"),
    # the wild forest (22 Dec 2026, "extreme, not childish"): dark earth, deep greens, rough bark, sharp stone
    "earth":  ("#C9A478", "#8E6B47", "#5F4A44", "#342941"),      # the trail: the riding line is dusty and lighter, the ruts darker
    "dust":   ("#DABF9A", "#AE8B69", "#75594F", "#3B2F46"),      # the dry line the wheels ride on
    "dirt":   ("#8E6A49", "#5E4735", "#3E3039", "#231B31"),      # banks, root plates, ruts
    "clay":   ("#C78A60", "#96593E", "#673D3B", "#3A2438"),      # the red layer in a cut bank
    "litter": ("#B08C54", "#7C6440", "#4C4348", "#2A2A42"),      # old leaves and needles on the ground
    "floor":  ("#86C24A", "#4E9A45", "#24705A", "#134650"),      # moss and grass on the forest floor
    "deep":   ("#8FD65A", "#38A257", "#176A5C", "#0E4552"),      # ferns, bushes
    "fir":    ("#5FB973", "#22865F", "#125F60", "#0C4252"),      # the giants' branches
    "rough":  ("#BA9670", "#806148", "#55434A", "#32283F"),      # the giants' bark
    "dead":   ("#D8C2A6", "#A08A7E", "#6B5C70", "#3E3558"),      # dead wood, bleached by the weather
    "raw":    ("#FFE6B0", "#F2B668", "#C47C50", "#7C4454"),      # fresh broken wood
    "crag":   ("#BDBFC4", "#80848F", "#53546F", "#312E52"),      # sharp rock
    "cane":   ("#B0607A", "#7C3E5C", "#51305A", "#301F46"),      # thorny canes
    "tapec":  ("#FF8A78", "#FF5A4F", "#D23A5E", "#8A2A66"),      # race tape, the coral stripe
    "tapew":  ("#FFFFFF", "#FBF6EC", "#D6CCE2", "#9A90C0"),      # race tape, the white stripe
}


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def s2l(c):
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def l2s(c):
    return tuple(12.92 * max(x, 0) if x <= 0.0031308 else 1.055 * x ** (1 / 2.4) - 0.055 for x in c)


def oklab(c):                                             # (linear RGB -> OKLab: mixes stay clean, never grey)
    r, g, b = c
    a = [max(0.0, v) ** (1 / 3) for v in (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b,
                                          0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b,
                                          0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b)]
    return (0.2104542553 * a[0] + 0.7936177850 * a[1] - 0.0040720468 * a[2],
            1.9779984951 * a[0] - 2.4285922050 * a[1] + 0.4505937099 * a[2],
            0.0259040371 * a[0] + 0.7827717662 * a[1] - 0.8086757660 * a[2])


def unlab(q):
    L, a, b = q
    l_, m, s = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3, (L - 0.1055613458 * a - 0.0638541728 * b) ** 3, \
        (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    return tuple(min(1.0, max(0.0, v)) for v in (4.0767416621 * l_ - 3.3077115913 * m + 0.2309699292 * s,
                                                 -1.2684380046 * l_ + 2.6097574011 * m - 0.3413193965 * s,
                                                 -0.0041960863 * l_ - 0.7034186147 * m + 1.7076147010 * s))


LAB = {k: [oklab(s2l(hexrgb(h))) for h in v] for k, v in RAMPS.items()}


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def sstep(a, b, x):
    t = min(1.0, max(0.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


def shade_of(ramp, h, dark, gain=1.0):
    """h 0..1 = bottom..top of the object (0.5 = the base colour), dark 0..1 = crease (toward Deep). -> linear RGB"""
    li, ba, sh, de = LAB[ramp]
    c = mix(ba, li, 0.66 * sstep(0.45, 1.05, h)) if h > 0.45 else mix(ba, sh, 0.50 * sstep(0.45, -0.1, h))
    if dark > 0:
        c = mix(c, sh, min(1.0, dark * 1.5))
        c = mix(c, de, 0.75 * sstep(0.45, 1.0, dark))
    r = unlab(c)
    return tuple(min(1.0, x * gain) for x in r)


# ------------------------------------------------------------------ geometry
class Geo:
    def __init__(self, seed=1):
        self.V, self.N, self.F, self.M = [], [], [], []       # position, normal, triangle, paint info per vertex
        self.rnd = random.Random(seed)
        self.mat = []                                         # material name per triangle

    def __len__(self):
        return len(self.F)

    def v(self, p, n):
        self.V.append(V3(p))
        n = V3(n)
        self.N.append(n.normalized() if n.length > 1e-9 else V3((0, 0, 1)))
        self.M.append(None)
        return len(self.V) - 1

    def tri(self, a, b, c):
        if len({a, b, c}) < 3:
            return
        p, q, r = self.V[a], self.V[b], self.V[c]
        g = (q - p).cross(r - p)
        if g.length < 1e-9:
            return
        if g.dot(self.N[a] + self.N[b] + self.N[c]) < 0:      # (wind it with its normals)
            b, c = c, b
        self.F.append((a, b, c))
        self.mat.append("M_Toy")

    def quad(self, a, b, c, d):
        # the shorter diagonal
        if (self.V[a] - self.V[c]).length <= (self.V[b] - self.V[d]).length:
            self.tri(a, b, c), self.tri(a, c, d)
        else:
            self.tri(a, b, d), self.tri(b, c, d)

    def poly(self, idx):
        if len(idx) == 3:
            return self.tri(*idx)
        if len(idx) == 4:
            return self.quad(*idx)
        for t in tessellate_polygon([[self.V[i] for i in idx]]):
            self.tri(*(idx[k] for k in t))

    def fan(self, c, ring, closed=True):
        for i in range(len(ring) if closed else len(ring) - 1):
            self.tri(c, ring[i], ring[(i + 1) % len(ring)])

    def strip(self, A, B, closed=True):
        for i in range(len(A) if closed else len(A) - 1):
            j = (i + 1) % len(A)
            self.quad(A[i], A[j], B[j], B[i])

    # -- moving parts
    def move(self, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0):
        s = V3(scale) if hasattr(scale, "__len__") else V3((scale,) * 3)
        R = (Matrix.Rotation(math.radians(rot[2]), 3, 'Z') @ Matrix.Rotation(math.radians(rot[1]), 3, 'Y')
             @ Matrix.Rotation(math.radians(rot[0]), 3, 'X'))
        for i, p in enumerate(self.V):
            self.V[i] = R @ V3((p.x * s.x, p.y * s.y, p.z * s.z)) + V3(loc)
            n = self.N[i]
            self.N[i] = (R @ V3((n.x / s.x, n.y / s.y, n.z / s.z))).normalized()
        return self

    def deform(self, f):
        """bend by a function of the point; normals follow (inverse transpose of its slope)"""
        e = 1e-4
        for i, p in enumerate(self.V):
            q = V3(f(p))
            c = [(V3(f(p + V3(d))) - q) / e for d in ((e, 0, 0), (0, e, 0), (0, 0, e))]
            n = self.N[i]
            m = c[1].cross(c[2]) * n.x + c[2].cross(c[0]) * n.y + c[0].cross(c[1]) * n.z
            self.V[i], self.N[i] = q, m.normalized()
        return self

    def lean(self, deg, axis='x', z0=0.0):
        k = math.tan(math.radians(deg))
        return self.deform((lambda p: (p.x + k * (p.z - z0), p.y, p.z)) if axis == 'x' else
                           (lambda p: (p.x, p.y + k * (p.z - z0), p.z)))

    def cull(self, keep):
        """drop triangles nobody sees: keep(centre, normal)"""
        F, M = [], []
        for f, m in zip(self.F, self.mat):
            c = (self.V[f[0]] + self.V[f[1]] + self.V[f[2]]) / 3
            n = (self.V[f[1]] - self.V[f[0]]).cross(self.V[f[2]] - self.V[f[0]]).normalized()
            if keep(c, n):
                F.append(f), M.append(m)
        self.F, self.mat = F, M
        return self

    def look(self, ramp, z0=None, z1=None, ao=1.0, gain=1.0, h=None, mat=None, fn=None):
        """how the part is painted: its ramp, the heights of its gradient (z0 bottom, z1 top; None = the whole piece),
        ao = how strongly creases darken it, h = one fixed height value, fn(point, normal) -> (ramp, h, dark) overrides"""
        for i in range(len(self.V)):
            if self.M[i] is None:
                self.M[i] = (ramp, z0, z1, ao, gain, h, fn)
        if mat:
            self.mat = [mat] * len(self.mat)
        return self

    def add(self, g):
        k = len(self.V)
        self.V += g.V
        self.N += g.N
        self.M += g.M
        self.F += [(a + k, b + k, c + k) for a, b, c in g.F]
        self.mat += g.mat
        return self


# -- rounded convex solids
def rpoly(planes, r, seg=1, skip=(), tilt=0.10, swell=0.0):
    """convex solid = the points with n.p <= d for every (n, d); every edge rounded with radius r (seg 1 or 2 segments).
    skip = planes whose flat face is left out; tilt = how much the flat faces' normals lean outward (soft, swollen look);
    swell = the flat faces' middle pushed out by this many metres"""
    P = [(V3(n).normalized(), d / V3(n).length) for n, d in planes]
    core = [(n, d - r) for n, d in P]
    pts = []                                                  # (point, faces through it)
    m = len(core)
    for i in range(m):
        for j in range(i + 1, m):
            for k in range(j + 1, m):
                A = Matrix((core[i][0], core[j][0], core[k][0]))
                if abs(A.determinant()) < 1e-5:
                    continue
                p = A.inverted() @ V3((core[i][1], core[j][1], core[k][1]))
                if all(n.dot(p) <= d + 1e-6 for n, d in core):
                    fs = frozenset(q for q, (n, d) in enumerate(core) if abs(n.dot(p) - d) < 1e-5)
                    if not any((p - o).length < 1e-5 for o, _ in pts):
                        pts.append((p, fs))
    g = Geo()
    vid, face = {}, {}
    for f in range(m):
        on = [i for i, (p, fs) in enumerate(pts) if f in fs]
        if len(on) < 3:
            continue
        n = core[f][0]
        c = sum((pts[i][0] for i in on), V3()) / len(on)
        u = (pts[on[0]][0] - c).normalized()
        w = n.cross(u)
        on.sort(key=lambda i: math.atan2((pts[i][0] - c).dot(w), (pts[i][0] - c).dot(u)))
        R = max((pts[i][0] - c).length for i in on)
        for i in on:
            q = pts[i][0]
            vid[f, i] = g.v(q + n * r, n + (q - c) / R * tilt)
        face[f] = on
        if f in skip:
            continue
        ring = [vid[f, i] for i in on]
        if swell:
            g.fan(g.v(c + n * (r + swell), n), ring)
        else:
            g.poly(ring)
    mid = {}
    edges = {}
    for f, on in face.items():
        for a, b in zip(on, on[1:] + on[:1]):
            edges.setdefault(frozenset((a, b)), []).append(f)

    def midv(i, f, h):
        k = (i, frozenset((f, h)))
        if k not in mid:
            n = (core[f][0] + core[h][0]).normalized()
            mid[k] = g.v(pts[i][0] + n * r, n)
        return mid[k]
    for e, fs in edges.items():
        if len(fs) != 2:
            continue
        a, b = tuple(e)
        f, h = fs
        if seg == 1:
            g.quad(vid[f, a], vid[f, b], vid[h, b], vid[h, a])
        else:
            ma, mb = midv(a, f, h), midv(b, f, h)
            g.quad(vid[f, a], vid[f, b], mb, ma)
            g.quad(ma, mb, vid[h, b], vid[h, a])
    for i, (p, _) in enumerate(pts):
        fs = [f for f in face if i in face[f]]
        if len(fs) < 3:
            continue
        s = sum((core[f][0] for f in fs), V3()).normalized()
        u = (core[fs[0]][0] - s * s.dot(core[fs[0]][0])).normalized()
        w = s.cross(u)
        fs.sort(key=lambda f: math.atan2(core[f][0].dot(w), core[f][0].dot(u)))
        if seg == 1:
            g.poly([vid[f, i] for f in fs])
        else:
            c = g.v(p + s * r, s)
            ring = []
            for f, h in zip(fs, fs[1:] + fs[:1]):
                ring += [vid[f, i], midv(i, f, h)]
            g.fan(c, ring)
    return g


def rbox(sx, sy, sz, r, seg=1, taper=1.0, skip="", tilt=0.10, swell=0.0, z0=0.0):
    """a rounded box standing on z0; taper = width of the top against the bottom; skip = letters of faces to leave out
    (b bottom, t top, l -x, r +x, f -y front, k +y back)"""
    kx, ky = (taper - 1) * sx / 2 / sz, (taper - 1) * sy / 2 / sz
    pl = [((1, 0, -kx), sx / 2 - kx * z0), ((-1, 0, -kx), sx / 2 - kx * z0), ((0, 1, -ky), sy / 2 - ky * z0),
          ((0, -1, -ky), sy / 2 - ky * z0), ((0, 0, 1), z0 + sz), ((0, 0, -1), -z0)]
    return rpoly(pl, r, seg, [{"r": 0, "l": 1, "k": 2, "f": 3, "t": 4, "b": 5}[c] for c in skip], tilt, swell)


# -- outlines with thickness
def round_outline(pts, r, seg=2):
    """a closed outline (u, v), counter-clockwise, its corners rounded; -> [(u, v, nu, nv)]. r may be a list per corner"""
    out, n = [], len(pts)
    for i in range(n):
        a, p, b = (V3((*pts[(i + k) % n][:2], 0)) for k in (-1, 0, 1))
        rr = r[i] if hasattr(r, "__len__") else r
        d0, d1 = (p - a).normalized(), (b - p).normalized()
        n0, n1 = V3((d0.y, -d0.x, 0)), V3((d1.y, -d1.x, 0))
        ang = math.atan2(d0.cross(d1).z, d0.dot(d1))
        if rr <= 1e-6 or abs(ang) < math.radians(3):
            q = (n0 + n1).normalized()
            out.append((p.x, p.y, q.x, q.y))
            continue
        t = min(rr * math.tan(abs(ang) / 2), 0.49 * (p - a).length, 0.49 * (b - p).length)
        rr = t / math.tan(abs(ang) / 2)
        sgn = 1 if ang > 0 else -1
        c = p - d0 * t - n0 * rr * sgn
        for k in range(seg + 1):
            q = Matrix.Rotation(ang * k / seg, 3, 'Z') @ n0
            e = c + q * rr * sgn
            out.append((e.x, e.y, q.x, q.y))
    return out


def extrude(outline, depth, bevel, back=False, tilt=0.06, hard=False):
    """the outline [(u, v, nu, nv)] in the x-z plane, `depth` thick (y 0 .. depth), front (-y) edge rounded; back = the
    back face too (rounded)"""
    g = Geo()
    cu = sum(p[0] for p in outline) / len(outline)
    cv = sum(p[1] for p in outline) / len(outline)
    R = max(math.hypot(p[0] - cu, p[1] - cv) for p in outline)

    def ring(y, inset, ny):
        ids = []
        for u, v, nu, nv in outline:
            q = (u - nu * inset, y, v - nv * inset)
            ids.append(g.v(q, (nu, 0, nv) if ny == 0 else ((q[0] - cu) / R * tilt, ny, (q[2] - cv) / R * tilt)))
        return ids
    f0, f1 = ring(0.0, bevel, -1), ring(bevel, 0.0, 0)
    g.poly(f0)
    g.strip(f0, f1)
    if back:
        b1, b0 = ring(depth - bevel, 0.0, 0), ring(depth, bevel, 1)
        g.strip(f1, b1), g.strip(b1, b0), g.poly(b0)
    else:
        g.strip(f1, ring(depth, 0.0, 0))
    return g


# -- round things
def lathe(profile, sides, phase=0.0, squash=(1, 1)):
    """turn the profile [(radius, z)] (bottom to top) round z; radius 0 = a closed end"""
    g = Geo()
    n = len(profile)
    nor = []
    for i in range(n):
        s = [0.0, 0.0]
        for a, b in ((i - 1, i), (i, i + 1)):
            if a < 0 or b >= n:
                continue
            dr, dz = profile[b][0] - profile[a][0], profile[b][1] - profile[a][1]
            s[0] += dz                                        # (long pieces weigh more: weighted normals)
            s[1] += -dr
        nor.append(s)
    rings = []
    for (r, z), (a, b) in zip(profile, nor):
        if r < 1e-6:
            rings.append([g.v((0, 0, z), (0, 0, 1 if b >= 0 else -1))])
            continue
        ids = []
        for k in range(sides):
            t = phase + math.tau * k / sides
            c, s = math.cos(t), math.sin(t)
            ids.append(g.v((r * c * squash[0], r * s * squash[1], z), (a * c / squash[0], a * s / squash[1], b)))
        rings.append(ids)
    for A, B in zip(rings, rings[1:]):
        if len(A) == 1 and len(B) > 1:
            g.fan(A[0], B)
        elif len(B) == 1 and len(A) > 1:
            g.fan(B[0], A)
        elif len(A) > 1:
            g.strip(A, B)
    return g


def tube(path, radii, sides, dome=True):
    """a round bar along the points; ends closed with a low dome"""
    g = Geo()
    P = [V3(p) for p in path]
    rad = radii if hasattr(radii, "__len__") else [radii] * len(P)
    T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
    u = T[0].orthogonal().normalized()
    rings = []
    for p, t, r in zip(P, T, rad):
        u = (u - t * t.dot(u)).normalized()
        w = t.cross(u)
        rings.append([g.v(p + (u * math.cos(k * math.tau / sides) + w * math.sin(k * math.tau / sides)) * r,
                          u * math.cos(k * math.tau / sides) + w * math.sin(k * math.tau / sides)) for k in range(sides)])
    for A, B in zip(rings, rings[1:]):
        g.strip(A, B)
    if dome:
        g.fan(g.v(P[0] - T[0] * rad[0] * 0.55, -T[0]), rings[0])
        g.fan(g.v(P[-1] + T[-1] * rad[-1] * 0.55, T[-1]), rings[-1])
    return g


_ICO = None


def geodesic(freq):
    """a ball of 20 * freq^2 even triangles: unit points and faces"""
    global _ICO
    if _ICO is None:
        t = (1 + 5 ** 0.5) / 2
        v = [V3(p).normalized() for p in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t),
                                          (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
        f = ((0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
             (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7),
             (9, 8, 1))
        R = Matrix.Rotation(math.radians(31.72), 3, 'X') @ Matrix.Rotation(math.radians(17), 3, 'Z')
        _ICO = [R @ p for p in v], f
    pts, key, faces = [], {}, []

    def at(p):
        k = tuple(round(x, 5) for x in p)
        if k not in key:
            key[k] = len(pts)
            pts.append(p)
        return key[k]
    for a, b, c in _ICO[1]:
        A, B, C = _ICO[0][a], _ICO[0][b], _ICO[0][c]
        row = [[at((A + (B - A) * (i / freq) + (C - A) * (j / freq)).normalized()) for j in range(freq + 1 - i)]
               for i in range(freq + 1)]
        for i in range(freq):
            for j in range(freq - i):
                faces.append((row[i][j], row[i + 1][j], row[i][j + 1]))
                if j < freq - i - 1:
                    faces.append((row[i + 1][j], row[i + 1][j + 1], row[i][j + 1]))
    return pts, faces


def geodesic2(f):
    """a ball of 60 * f^2 even triangles (the sizes between the first family's): its edges turned by 30 degrees"""
    P, F = geodesic(f)
    P = list(P)
    mid, edge = [], {}
    for t in F:
        P.append(((P[t[0]] + P[t[1]] + P[t[2]]) / 3).normalized())
        mid.append(len(P) - 1)
        for a, b in ((0, 1), (1, 2), (2, 0)):
            edge.setdefault(frozenset((t[a], t[b])), []).append(mid[-1])
    out = []
    for e, (m, n) in edge.items():
        out += [(v, m, n) for v in e]
    return P, out


def balls(spheres, freq, k=0.18, centre=None, one=0.62, squash=1.0, floor=None, relax=14):
    """soft balls [(x, y, z, r)] grown into ONE closed skin (seen from a common centre), blend width k. one = how much the
    normals follow a single big ball (the guide: a treetop shades as one volume). floor = cut off below this height"""
    S = [(V3(s[:3]), s[3]) for s in spheres]
    C = V3(centre) if centre else sum((c * r ** 3 for c, r in S), V3()) / sum(r ** 3 for _, r in S)

    def dist(p):
        d = None
        for c, r in S:
            e = (p - c).length - r
            if d is None:
                d = e
            else:
                h = max(k - abs(d - e), 0.0) / k
                d = min(d, e) - h * h * k * 0.25
        return d

    def grad(p):
        e = 1e-3
        return V3(tuple(dist(p + V3(a)) - dist(p - V3(a)) for a in ((e, 0, 0), (0, e, 0), (0, 0, e)))).normalized()
    pts, faces = geodesic(freq) if isinstance(freq, int) else geodesic2(int(freq))    # (2.5 = 240, 3.5 = 540 triangles)
    g = Geo()
    far = max((c - C).length + r for c, r in S) + k
    ids, hit = [], []

    def skin(d):
        lo, hi = 0.0, far                                     # (seen from C the skin is one sheet: walk in from outside)
        t = far
        while t > 0 and dist(C + d * t) > 0:
            hi = t
            t -= far / 60
        lo = max(t, 0.0)
        for _ in range(24):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if dist(C + d * m) < 0 else (lo, m)
        return C + d * lo
    hit = [skin(d) for d in pts]
    nb = [set() for _ in pts]                                 # even the net out over the skin: a round outline from few triangles
    for f in faces:
        for a in f:
            nb[a].update(b for b in f if b != a)
    for _ in range(relax if floor is None else 0):
        new = []
        for i, p in enumerate(hit):
            m = V3()
            w = 0.0
            for j in nb[i]:
                e = (hit[j] - p).length                       # (long edges pull harder)
                m += hit[j] * e
                w += e
            new.append(p.lerp(m / w, 0.5))
        pts = [(p - C).normalized() for p in new]
        hit = [skin(d) for d in pts]
    # the frequency's few vertices sit a little inside a round skin: push them out so the outline keeps its size
    grow = 1 + 2.6 / len(faces)
    for d, p in zip(pts, hit):
        p = C + (p - C) * grow
        n = grad(p) * (1 - one) + ((p - C) * 1.0).normalized() * one
        if floor is not None and p.z < floor:
            p = V3((p.x, p.y, floor))
        ids.append(g.v(p, n))
    for f in faces:
        q = [g.V[ids[i]] for i in f]
        if floor is not None and max(v.z for v in q) <= floor + 1e-4:
            continue
        g.tri(*(ids[i] for i in f))
    return g


# ------------------------------------------------------------------ paint
_DIRS = [d for d in geodesic(3)[0]]


def paint(g, ground=True, reach=0.5, contact=0.35, bias=0.015):
    """-> linear RGB per vertex. Creases: rays over each vertex's half-ball, up to `reach` metres; the ground counts too"""
    zs = [p.z for p in g.V]
    lo, hi = min(zs), max(zs)
    V = [tuple(p) for p in g.V]
    F = list(g.F)
    if ground:
        k = len(V)
        V += [(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)]
        F += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
    tree = BVHTree.FromPolygons(V, F)
    out = []
    for p, n, m in zip(g.V, g.N, g.M):
        if m[0] == '#':                                       # (a colour of its own, linear RGB: water)
            out.append(m[1])
            continue
        ramp, z0, z1, ao, gain, h, fn = m
        if h is None:
            a, b = lo if z0 is None else z0, hi if z1 is None else z1
            h = (p.z - a) / max(1e-6, b - a)
            h = 0.86 * h + 0.07 + 0.14 * n.z                  # (faces that look up are lighter, faces that look down darker)
        dark = 0.0
        if ao > 0:
            s = w = 0.0
            o = p + n * bias
            for d in _DIRS:
                c = d.dot(n)
                if c < 0.12:
                    continue
                w += c
                hit = tree.ray_cast(o, d, reach)
                if hit[0] is not None:
                    s += c * (1 - hit[3] / reach) ** 0.8
            dark = min(1.0, ao * max(0.0, s / w - 0.06) * 1.35)
        if fn:
            ramp, h, dark = fn(p, n, h, dark)
        out.append(shade_of(ramp, h, dark, gain))
    return out


# ------------------------------------------------------------------ Blender
def material(name):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.use_backface_culling = True                             # (without it the GLB says "two-sided": three.js then draws the backs too, lit from the wrong side)
    nt = m.node_tree
    b = nt.nodes.get("Principled BSDF")
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Color"
    nt.links.new(ca.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = {"M_ToyShiny": 0.25, "M_ToyGlass": 0.1, "M_ToyCloth": 0.9}.get(name, 0.55)
    return m


def to_object(g, name, col, paint_kw=None, parent=None, stands=False):
    """weld, colour, link. stands = it stands on the ground: triangles that lie in or under it are dropped"""
    if stands:
        keep = [i for i, f in enumerate(g.F) if max(g.V[k].z for k in f) > 0.004]
        g.F, g.mat = [g.F[i] for i in keep], [g.mat[i] for i in keep]
    used = sorted({i for f in g.F for i in f})
    C = paint(g, **(paint_kw or {}))
    new = {o: i for i, o in enumerate(used)}
    me = bpy.data.meshes.new(name)
    me.from_pydata([g.V[i] for i in used], [], [tuple(new[i] for i in f) for f in g.F])
    names = sorted(set(g.mat))
    for m in names:
        me.materials.append(material(m))
    me.polygons.foreach_set("material_index", [names.index(m) for m in g.mat])
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    at = me.color_attributes.new("Color", 'FLOAT_COLOR', 'POINT')
    at.data.foreach_set("color", [x for i in used for x in (*C[i], 1.0)])
    me.color_attributes.active_color = at
    me.update()
    me.normals_split_custom_set_from_vertices([g.N[i] for i in used])
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    if parent:
        ob.parent = parent
    return ob


def tris(ob):
    return len(ob.data.polygons)


def export(objs, path):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True, export_extras=True,
                              export_vertex_color='MATERIAL', export_normals=True, export_apply=True, export_animations=False, export_image_format='JPEG', export_jpeg_quality=80)
