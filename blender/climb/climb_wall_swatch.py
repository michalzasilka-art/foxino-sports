"""No-render look check of the wall tiles with their detail maps (B3): a numpy shading of 2 x 2 tiles a section, lit by one
sun, maps laid on wall coordinates as the game lays them (one repeat per 2 m), the ice shell blended over its core like
climb.js does (opacity 0.62, tint 0xbcd9f5). Grain divided by its grainMean, as climb.js is asked to.

  blender -b climb-wall.blend --factory-startup --threads 1 -P climb_wall_swatch.py -- <out.jpg> [px_per_m]
"""
import sys

import bpy
import numpy as np

a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]
PPM = int(a[1]) if len(a) > 1 else 90
TILE = 4.0
L = np.array([-0.45, -0.55, 0.70]); L /= np.linalg.norm(L)          # sun: upper left, from the climber's side (-Y)
SHELL_OP, TINT = 0.62, np.array([0xbc, 0xd9, 0xf5]) / 255.0
TINT = np.where(TINT <= 0.04045, TINT / 12.92, ((TINT + 0.055) / 1.055) ** 2.4)


def grid(ob):
    me = ob.data
    n = len(me.vertices)
    co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    cl = np.empty(n * 4, np.float32); me.color_attributes["Col"].data.foreach_get("color", cl); cl = cl.reshape(-1, 4)[:, :3]
    g = int(round(n ** 0.5)); N1 = g - 1
    D = np.zeros((g, g), np.float32); C = np.zeros((g, g, 3), np.float32)
    ij = np.rint(np.stack([co[:, 2] / TILE * N1, (co[:, 0] + TILE / 2) / TILE * N1], 1)).astype(int)
    D[ij[:, 0], ij[:, 1]] = -co[:, 1]; C[ij[:, 0], ij[:, 1]] = cl
    return D, C


def bilin(A, fy, fx):
    g = A.shape[0] - 1
    y0 = np.clip(np.floor(fy).astype(int), 0, g - 1); x0 = np.clip(np.floor(fx).astype(int), 0, g - 1)
    ty = (fy - y0)[..., None] if A.ndim == 3 else fy - y0; tx = (fx - x0)[..., None] if A.ndim == 3 else fx - x0
    return (A[y0, x0] * (1 - ty) * (1 - tx) + A[y0, x0 + 1] * (1 - ty) * tx + A[y0 + 1, x0] * ty * (1 - tx) + A[y0 + 1, x0 + 1] * ty * tx)


def img(name):
    im = bpy.data.images[name]
    w, h = im.size
    return np.array(im.pixels[:], np.float32).reshape(h, w, 4)[..., :3]


def tex(T, u, v):                       # REPEAT, nearest, rows bottom-up (Blender) = +V up
    h, w = T.shape[:2]
    return T[(np.floor(v * h).astype(int)) % h, (np.floor(u * w).astype(int)) % w]


def shade(D, C, G, Nm, gm, x, z, spec):
    # geometric normal from the depth field (surface y = d, camera at -Y), then the normal map in a T=+x, B=+z frame
    dzdx = np.gradient(D, axis=1) * PPM; dzdz = np.gradient(D, axis=0) * PPM
    n0 = np.stack([dzdx, -np.ones_like(D), dzdz], -1); n0 /= np.linalg.norm(n0, axis=-1, keepdims=True)
    m = tex(Nm, x / 2, z / 2) * 2 - 1
    n = m[..., :1] * np.array([1, 0, 0]) + m[..., 1:2] * np.array([0, 0, 1]) + m[..., 2:3] * n0
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    ndl = np.clip((n * L).sum(-1), 0, None)[..., None]
    grain = tex(G, x / 2, z / 2)[..., :1]
    grain = np.where(grain <= 0.04045, grain / 12.92, ((grain + 0.055) / 1.055) ** 2.4) / gm
    col = C * grain * (0.42 + 0.85 * ndl)
    if spec:
        H = L + np.array([0, -1, 0]); H /= np.linalg.norm(H)
        col = col + spec * np.clip((n * H).sum(-1), 0, None)[..., None] ** 60
    return col


shots = []
for key in ["S1", "S2", "S3", "S4", "S5"]:
    mat = bpy.data.materials[f"M_ClimbWall_{key}"]
    gm = float(mat["grainMean"])
    P = "T_ClimbWall" if bpy.data.images.get(f"T_ClimbWall_{key}_Grain") else "T_Climb2Wall"
    G = img(f"{P}_{key}_Grain"); Nm = img(f"{P}_{key}_Normal")
    W = int(2 * TILE * PPM)
    out = np.zeros((W, W, 3), np.float32)
    for r, c, var in ((0, 0, "A"), (0, 1, "B"), (1, 0, "C"), (1, 1, "D")):
        ys, xs = np.mgrid[0:int(TILE * PPM), 0:int(TILE * PPM)].astype(np.float32) + 0.5
        lz, lx = ys / PPM, xs / PPM - TILE / 2                         # tile-local metres
        x, z = lx + (c - 0.5) * TILE, lz + r * TILE                     # wall metres
        core = bpy.data.objects[f"SM_ClimbWall_{key}_{var}"]
        D, C = grid(core); g1 = D.shape[0] - 1
        fy, fx = lz / TILE * g1, (lx + TILE / 2) / TILE * g1
        Dp, Cp = bilin(D, fy, fx), bilin(C, fy, fx)
        col = shade(Dp, Cp, G, Nm, gm, x, z, 0.0)
        sh = bpy.data.objects.get(f"SM_ClimbWall_{key}_{var}_Ice")
        if sh:
            D2, C2 = grid(sh); g2 = D2.shape[0] - 1
            Ds, Cs = bilin(D2, lz / TILE * g2, (lx + TILE / 2) / TILE * g2), bilin(C2, lz / TILE * g2, (lx + TILE / 2) / TILE * g2)
            col = SHELL_OP * shade(Ds, Cs * TINT, G, Nm, gm, x, z, 0.35) + (1 - SHELL_OP) * col
        out[r * int(TILE * PPM):(r + 1) * int(TILE * PPM), c * int(TILE * PPM):(c + 1) * int(TILE * PPM)] = col
    shots.append(out)
    print("SWATCH", key, "mean", np.round(out.mean((0, 1)), 3))
gap = 8
H = shots[0].shape[0]
sheet = np.full((2 * H + gap, 3 * H + 2 * gap, 3), 0.02, np.float32)
for i, s in enumerate(shots):
    rr, cc = divmod(i, 3)
    y0 = (1 - rr) * (H + gap)
    sheet[y0:y0 + H, cc * (H + gap):cc * (H + gap) + H] = s
sheet = np.clip(sheet, 0, 1)
sheet = np.where(sheet <= 0.0031308, sheet * 12.92, 1.055 * sheet ** (1 / 2.4) - 0.055)
im = bpy.data.images.new("sw", sheet.shape[1], sheet.shape[0])
im.pixels.foreach_set(np.dstack([sheet, np.ones(sheet.shape[:2], np.float32)]).ravel())
im.filepath_raw = OUT; im.file_format = 'JPEG'; im.save(quality=88)
print("SWATCH_OUT", OUT)
