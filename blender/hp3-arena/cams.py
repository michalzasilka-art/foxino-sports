"""where a thing must stand to be seen at a place of the picture (scratch): python cams.py ex ey fx fy"""
import re, sys
import numpy as np
src = open('shot.py').read(); a = src.index('def basis'); b = src.index('def rot'); unit = lambda v: np.asarray(v, float) / np.linalg.norm(v)
exec(src[a:b])
FX = np.array([6.7, 13.4, 12.0 - .3 * 13.4]); W, H = 780, 1688
for ex, ey in ((1.2, .6), (1.6, 0.), (.8, .4), (1.8, 1.0)):
    eye = np.array([ex, ey, 1.1 - .3 * ey]); gate = np.array([0, 50, -7.])
    q = solve(eye, 65, W / H, FX, (.55, .195), gate, .215); B = basis(*q); t = np.tan(np.radians(32.5))
    print((ex, ey), np.degrees(q).round(1), 'gate', screen(gate, eye, B, 65, W / H).round(3), 'dist', np.linalg.norm(FX - eye).round(1))
    for x, y in ((.72, .135),):
        d = unit(B[2] + B[0] * (x - .5) * 2 * t * W / H + B[1] * (.5 - y) * 2 * t)
        for D in (42, 48): p = eye + d * D; print('   lamp', p.round(1), 'over its deck', (p[2] - 7.1 + .3 * p[1]).round(1))
    for r in range(8):
        p = np.array([13.05 + .86 * r, 25, 7.1 + 2.1 + 1.15 * r + 1.6 - 7.5]); l = np.array([8.7, 25, 7.15 - 7.5]); k = (l[0] - ex) / (p[0] - ex); print('   row', r, 'seen over the lip by', round(p[2] - (eye[2] + (l[2] + 7.5 - 1.1) / (l[0] - ex) * (p[0] - ex) - .3 * (25 - ey)), 2), end='')
    print()
