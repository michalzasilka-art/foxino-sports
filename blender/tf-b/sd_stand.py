# sd_stand.py <out folder>: stand-ins only for the pictures of trace.cjs (NOT part of the kit): floors on the numbers of levels/diner.js, two figures 1.5 m high, small guests.
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sd_lib as K
from sd_lib import *
SKIN, FUR, VIOLET, TEAL, TEAL2, SAND = '#FFD9A8', '#F08030', '#6B35D8', '#23B7C9', '#12788C', '#E9DED6'
def deck(name, w, d, h, tint=SAND, side='shell'):
    """a floor, its top at y 0"""
    P = [slab(rect(w, d, 0.35, 3), h, 0.08, 2, 0.08).lay().at(0, -h / 2, 0).look(side, '#F1ECE6', lambda p, n: 1 if n[1] > 0.5 else 0.9), slab(rect(w - 0.3, d - 0.3, 0.25, 3), 0.02, 0, 1, 0, caps=(1, 0)).lay().at(0, 0.012, 0).look('shell', tint)]
    P.append(sweep(arc(0, 0, 0.045, 0, 270, 3), [(x, 0.0, z) for x, z, _, _ in rect(w - 0.14, d - 0.14, 0.3, 3)], True, (0, 1, 0)).look('glow', WAY))
    if h < 1.5 and w > 2.9 and d > 2.9: P.append(slab(rect(w * 0.7, d * 0.7, 0.5, 3), 1.1, 0.3, 2, 0).lay().at(0, -h - 0.5, 0).look('dark', '#4A5270'))
    return Node(name, P)
def fox():
    P = [ball(0.16, 0.12, 0.2, 10).at(s * 0.13, 0.1, 0.04).look('dark', '#3A2A66') for s in (-1, 1)] + [tube([(s * 0.12, 0.15, 0), (s * 0.12, 0.45, 0)], 0.09, 8).look('colour', FUR) for s in (-1, 1)]
    P += [ball(0.27, 0.32, 0.22, 14).at(0, 0.66, 0).look('colour', VIOLET), ball(0.31, 0.29, 0.28, 16).at(0, 1.08, 0.02).look('colour', FUR), ball(0.16, 0.13, 0.14, 10).at(0, 1.0, 0.24).look('shell', '#FFF0DC'), ball(0.05, n=8).at(0, 1.05, 0.38).look('dark')]
    for s in (-1, 1): P += [tube([(s * 0.24, 0.82, 0), (s * 0.4, 0.62, 0.1), (s * 0.42, 0.5, 0.2)], 0.075, 8).look('colour', FUR), Part([(s * 0.08, 1.3, 0.05), (s * 0.3, 1.22, 0.05), (s * 0.26, 1.55, 0.02), (s * 0.2, 1.25, -0.1)], [(0, 0, 1), (0, 0, 1), (0, 0, 1), (0, 0, -1)], [(0, 1, 2), (1, 3, 2), (3, 0, 2)]).look('colour', FUR), ball(0.06, 0.08, 0.03, 8).at(s * 0.12, 1.13, 0.27).look('shell', '#FFFFFF'), ball(0.035, 0.05, 0.02, 8).at(s * 0.12, 1.13, 0.3).look('dark')]
    return Node('X_Fox', P)
def rob():
    P = [ball(0.15, 0.11, 0.2, 10).at(s * 0.14, 0.1, 0.03).look('dark', TEAL2) for s in (-1, 1)] + [tube([(s * 0.14, 0.15, 0), (s * 0.14, 0.45, 0)], 0.08, 8).look('metal') for s in (-1, 1)] + [slab(rect(0.56, 0.5, 0.16, 3, 0.7), 0.4, 0.12, 2).look('colour', TEAL), slab(rect(0.62, 0.46, 0.19, 3, 1.18), 0.48, 0.16, 2).look('colour', TEAL), slab(rect(0.46, 0.26, 0.12, 3, 1.18), 0.04, 0.01, 1, 0, caps=(1, 0)).at(0, 0, 0.25).look('dark'), tube([(0, 1.4, 0), (0, 1.52, 0)], 0.02, 6).look('metal'), ball(0.05, n=8).at(0, 1.55, 0).look('colour', RED)]
    P += [ball(0.05, 0.06, 0.02, 8).at(s * 0.11, 1.19, 0.275).look('glow', WAY) for s in (-1, 1)] + [tube([(s * 0.3, 0.84, 0), (s * 0.45, 0.62, 0.1), (s * 0.45, 0.5, 0.2)], 0.08, 8).look('colour', TEAL) for s in (-1, 1)]; return Node('X_Rob', P)
def guest(c, name):
    return Node(name, [ball(0.17, 0.23, 0.16, 12).at(0, 0.27, 0).look('colour', c), ball(0.085, n=10).at(0, 0.33, 0.1).look('shell', '#FFFFFF'), ball(0.045, 0.045, 0.02, 8).at(0, 0.33, 0.18).look('dark')])
N = [deck('X_Dock', 7, 6, 0.5), deck('X_Tile', 2.7, 2, 0.5), deck('X_BridgeSide', 3, 6.4, 0.5), deck('X_BridgeBack', 6.4, 2.5, 0.5), deck('X_Shelf0', 11, 14, 0.5), deck('X_Shelf1', 5.5, 13.2, 2.6), deck('X_Shelf2', 2.8, 7.8, 2.6), deck('X_Bank', 3, 14, 0.5), deck('X_Far', 3.9, 12.4, 0.5), deck('X_Top', 15.1, 3.8, 0.6), deck('X_Plate', 2.2, 2.2, 0.4), fox(), rob(), guest('#F07A5A', 'X_Guest1'), guest('#7AC86A', 'X_Guest2'), guest('#F4B83A', 'X_Guest3')]
N.append(Node('X_Slide', [sweep(rnd([(-1.1, -0.3), (1.1, -0.3), (1.1, 0.35), (0.85, 0.35), (0.7, 0), (-0.7, 0), (-0.85, 0.35), (-1.1, 0.35)], [.1, .1, .08, .08, .15, .15, .08, .08], 2, True), [(0, 5.2 * 0.5 * (1 + math.cos(math.pi * t)), 17 * (1 - t)) for t in (i / 12 for i in range(13))], up=(0, 1, 0)).look('shell', '#BFE6F2')]))
K.write(os.path.join(sys.argv[1], 'stand-raw.glb'), N); print('STAND-INS', sum(n.tris() for n in N))
