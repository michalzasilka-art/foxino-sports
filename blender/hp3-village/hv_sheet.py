"""The sizes on the side picture (no render): blender -b --factory-startup -P hv_sheet.py -- side.png out.png"""
import json
import math
import sys

import blf
import bpy
import imbuf
import numpy as np

SRC, OUT = sys.argv[sys.argv.index("--") + 1:][:2]
J = json.load(open(SRC[:-4] + ".json"))
i = bpy.data.images.load(SRC)
w, h = i.size
a = np.empty(w * h * 4, 'f4')
i.pixels.foreach_get(a)
S = a.reshape(h, w, 4)[::-1, :, :3].copy()
P = lambda y, z: (J["o"][0] + y * J["k"], J["o"][1] - z * J["k"])
GOLD, WHITE, CYAN = (1, .82, .42), (1, 1, 1), (.62, .86, 1)


def line(p, q, c, t=1.6, dash=0):
    x0, x1, y0, y1 = max(0, int(min(p[0], q[0]) - t - 2)), min(w, int(max(p[0], q[0]) + t + 3)), max(0, int(min(p[1], q[1]) - t - 2)), min(h, int(max(p[1], q[1]) + t + 3))
    gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
    dx, dy = q[0] - p[0], q[1] - p[1]
    L = math.hypot(dx, dy)
    u = ((gx - p[0]) * dx + (gy - p[1]) * dy) / L
    d = np.hypot(gx - p[0] - dx * np.clip(u / L, 0, 1), gy - p[1] - dy * np.clip(u / L, 0, 1))
    k = np.clip(t + .5 - d, 0, 1)
    if dash:
        k = k * ((u % (2 * dash)) < dash)
    S[y0:y1, x0:x1] = S[y0:y1, x0:x1] * (1 - k[..., None]) + np.array(c) * k[..., None]


def arrow(p, q, c=GOLD):
    line(p, q, c)
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
    for o, s in ((p, 1), (q, -1)):
        for e in (-1, 1):
            line(o, (o[0] + s * ux * 13 - e * uy * 6, o[1] + s * uy * 13 + e * ux * 6), c)


def text(s, x, y, size=24, c=GOLD, mid=False):
    """the lower left corner of the words is at x, y; a dark plate behind them"""
    blf.size(0, size)
    tw = int(blf.dimensions(0, s)[0]) + 16
    H = int(size * 1.5)
    b = imbuf.new((tw, H))
    blf.color(0, 1, 1, 1, 1)
    blf.position(0, 8, size * .42, 0)
    with blf.bind_imbuf(0, b):
        blf.draw_buffer(0, s)
    imbuf.write(b, filepath=OUT + "_t.png")
    t = bpy.data.images.load(OUT + "_t.png")
    q = np.empty(tw * H * 4, 'f4')
    t.pixels.foreach_get(q)
    bpy.data.images.remove(t)
    k = q.reshape(H, tw, 4)[::-1, :, :3].max(2, keepdims=True)
    x, y = int(x - (tw / 2 if mid else 0)), int(y - H)
    x = min(max(x, 4), w - tw - 4)
    A = S[y:y + H, x:x + tw]
    A[:] = A * .45 + np.array((.05, .06, .16)) * .55
    A[:] = A * (1 - k) + np.array(c) * k


ST, LIP, RB, EB = -4.35, 12.45, 8.4, 19.65                          # street, lip, the next ridge, its edge
p, q = P(-.05, 16.7), P(EB, 16.7)
line(P(-.05, 12.7), p, GOLD, 1, 6), line(P(EB, 8.6), q, GOLD, 1, 6)
arrow(p, q), text("gap 19.7 m", (p[0] + q[0]) / 2, p[1] - 6, 30, mid=True)
arrow(P(1.15, LIP), P(1.15, ST)), line(P(.2, LIP), P(3.4, LIP), GOLD, 1, 6), text("lip 17 m above the street", *P(1.4, 5.6), 28)
line(P(.2, LIP), P(21.4, LIP), GOLD, 1, 6), arrow(P(20.7, LIP), P(20.7, RB)), text("4 m lower", *P(21.0, 10.2), 26)
arrow(P(10.6, 13.2), P(10.6, 1.7)), line(P(3.3, 13.2), P(11.0, 13.2), GOLD, 1, 6), line(P(9.9, 1.7), P(14.3, 1.7), GOLD, 1, 6), text("11.5 m from his board", *P(10.9, 7.4), 24), text("to the roof of the train", *P(10.9, 6.5), 24)
arrow(P(11.6, 1.7), P(11.6, -1.9)), text("train 3.6 m high", *P(6.4, -.75), 22)
text("engine 7.4 m long, wagons 7.2 m; the track crosses his line at 60 degrees", *P(8.7, -6.7), 20, CYAN)
text("the roof he left", *P(-6.7, 12.75), 22, WHITE), text("house 8.7 m wide, roof 12 m wide, 24 degrees steep, snow 0.8 m thick", *P(-12.4, -6.7), 20, CYAN)
text("the roof he must hit: 14 m long, level", *P(20.6, 13.9), 22, WHITE), text("riding line 2.7 m wide", *P(22.6, 8.9), 20, CYAN)
text("Foxino", *P(3.2, 14.0), 22, WHITE)
E, pit = P(-2.3, 14.58), math.radians(-19.5)                        # the game camera
for s_ in (-1, 1):
    g = pit + s_ * math.radians(32.5)
    line(E, P(-2.3 + 8.2 * math.cos(g), 14.58 + 8.2 * math.sin(g)), CYAN, 1, 5)
line(P(-2.75, 14.75), P(-2.3, 14.58), CYAN, 5)
text("game camera, 65 degrees:", *P(-12.4, 15.6), 20, CYAN), text("4.5 m behind him, 1.25 m above him", *P(-12.4, 14.8), 20, CYAN)
text("THE SAME MOMENT FROM THE SIDE (the ground is cut open)", 14, 46, 26, WHITE)
im = bpy.data.images.new('sheet', w, h)
im.pixels.foreach_set(np.concatenate([np.clip(S[::-1], 0, 1), np.ones(S.shape[:2] + (1,))], 2).astype('f4').ravel())
im.file_format, im.filepath_raw = 'PNG', OUT
im.save()
import os
os.remove(OUT + "_t.png")
print("SHEET", w, h)
