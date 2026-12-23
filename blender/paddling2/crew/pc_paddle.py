"""The paddles and the drum stick: python pc_paddle.py <paddle.glb>   (LOOK=<png> draws them)
Paddle_<team>: origin = top of the T-grip, shaft straight down (-y), 1.60 long, blade 44 x 20 cm with its flat side to +-z, the grip along x. Stick: origin = its grip end, points up (+y), 0.34 long: the hand sits at y .05."""
import os, sys
sys.dont_write_bytecode = True; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from pc_lib import *
import pc_look as K

WOOD = dict(wood='E0A050', wood2='B8742E', grip='4A2C5E', gold='FFC22E')
PAL = dict(fox=dict(a='FFC22E', b='7A3FE0', c='FFE28A'), bear=dict(a='FF5F57', b='FFD98A', c='B22F4A'), hare=dict(a='3FC463', b='FFE07A', c='1F7D55'), rob=dict(a='9FE4FF', b='FFFFFF', c='3F8FD0'), owl=dict(a='2F3FA8', b='DFE8FA', c='161D56'))
# blade: (y under the shoulder, half width, half thickness) and the colour of each strip
BLADE = dict(
    fox=([(.0, .024, .021), (.075, .084, .017), (.150, .099, .014), (.205, .100, .013), (.320, .098, .012), (.375, .092, .011), (.425, .062, .009)], ['a', 'b', 'a', 'b', 'a', 'a']),
    bear=([(.0, .024, .021), (.060, .078, .017), (.140, .097, .014), (.300, .100, .013), (.345, .100, .012), (.395, .086, .011), (.428, .052, .009)], ['c', 'a', 'a', 'b', 'a', 'a']),
    hare=([(.0, .024, .021), (.095, .072, .017), (.190, .096, .014), (.235, .100, .013), (.320, .090, .012), (.390, .058, .010), (.425, .030, .008)], ['c', 'a', 'b', 'a', 'a', 'c']),
    rob=([(.0, .024, .021), (.045, .090, .017), (.060, .100, .016), (.300, .100, .013), (.330, .100, .012), (.400, .080, .011), (.428, .078, .010)], ['c', 'c', 'a', 'b', 'a', 'c']),
    owl=([(.0, .024, .021), (.080, .080, .017), (.160, .099, .014), (.215, .100, .013), (.330, .096, .012), (.395, .070, .010), (.430, .034, .008)], ['c', 'a', 'b', 'a', 'a', 'b']))


def paddle(team):
    k = dict(WOOD, **PAL[team]); r = .021; o = lambda y, q: ring((0, y, 0), q, 5, (0, -1, 0), (0, 0, 1)); P = [loft('shaft', [o(-.030, r * .9), o(-.300, r), o(-.345, r), o(-1.175, r)], ['wood', 'b', 'wood'], 'Hips', deg=80).out((0, -.6, 0))]
    P.append(loft('grip', [ring((x, -.018, 0), q, 5, (1, 0, 0), (0, 1, 0)) for x, q in ((-.076, .017), (-.030, .0195), (.030, .0195), (.076, .017))], ['b', 'grip', 'b'], 'Hips', deg=70, caps=((-.085, -.018, 0), (.085, -.018, 0))).out())
    rows, col = BLADE[team]; R = [[(w, -1.160 - y, 0), (0, -1.160 - y, t), (-w, -1.160 - y, 0), (0, -1.160 - y, -t)] for y, w, t in rows]; P.append(loft('blade', R, col, 'Hips', deg=75, caps=(None, (0, -1.60, 0))).out((0, -1.38, 0))); return Figure('Paddle_' + team, P, k)


def stick():
    o = lambda y, q: ring((0, y, 0), q, 6); P = [loft('stick', [o(.004, .013), o(.100, .014), o(.105, .0115), o(.285, .0095)], ['grip', 'grip', 'wood'], 'Hips', deg=60, caps=((0, 0, 0), None)).out((0, .15, 0)), loft('tip', [o(.278, .012), o(.300, .024), o(.326, .020)], 'gold', 'Hips', deg=80, caps=((0, .272, 0), (0, .340, 0))).out()]; return Figure('Stick', P, WOOD)


if __name__ == '__main__':
    F = [paddle(t) for t in PAL] + [stick()]
    for f in F: print(f.name, len(f.f), 'corners', len(f.v), f.count, 'size', (f.v.max(0) - f.v.min(0)).round(3).tolist(), 'top', f.v[:, 1].max().round(3))
    print('bytes', write(F, sys.argv[1], bones=False))
    if os.environ.get('LOOK'):
        n = 420; put = lambda f, x, y=0.: (f.v + [x, y, 0], f.n, f.f, f.c); P5 = [put(f, (i - 2) * .30, 1.7) for i, f in enumerate(F[:5])]
        K.sheet(os.environ['LOOK'], [[K.render(P5, (0, 1.0, 5.2), (0, .92, 0), 24, 2 * n, 2 * n, ss=2, shadow=False), K.render(P5, (.5, .75, 1.9), (0, .32, 0), 34, 2 * n, 2 * n, ss=2, shadow=False)], [K.render(P5, (-.6, 2.2, 1.6), (0, 1.62, 0), 32, 2 * n, 2 * n, ss=2, shadow=False), K.render([put(F[5], 0, 1.)], (.25, 1.3, .8), (0, 1.17, 0), 32, 2 * n, 2 * n, ss=2, shadow=False)]])
