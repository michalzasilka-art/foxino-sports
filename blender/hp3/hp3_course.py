# hp3_course.py: the course of HALFPIPE EXTREME for the Blender lanes. The twin of sports/snow/hp3track.js, no bpy needed.
#   from hp3_course import Course
#   C = Course('.../halfpipe3/COURSE.json')        # raises if it does not hit the check points in the file
#   C.place(s, d, up=0)      -> Blender (x, y, z), standing on the hill (up = metres over it)      C.on_run(s, d=0, up=0) -> Blender point on the surface he rides
#   C.on_line(s, d=0, up=0)  -> Blender point over the LINE (cliffs counted, no ramps, no roofs, no bank): what "over the line" means in sizes and keep-outs
#   C.turn(s)                -> z rotation of a piece that stands ON the course (modelled with the ride towards Blender -Y, his right = -X)
#   C.turn(s, d)             -> z rotation of a piece BESIDE the course: its front (Blender -Y) looks at the course
#   C.flight('q9')           -> dict(T, D, s0, s1, y=function u -> height, mode=function u -> 'air' | 'rail'); u = 0 at the lip .. 1 at the landing
#   C.wall(a)                -> (d, height, tilt) of the pipe, a = metres along its wall from the middle (+ = his right); C.pipe_h(d) the height of the wall at d
#   C.blocked(s, d, r, top, bottom=0) -> None when a piece may stand there, else the reason     C.check_layout([{ 'piece':.., 's':.., 'd':.. }, ..], sizes)  -> the pieces in the way
#       sizes: 'rock': (radius, height); a tree: 'pine': {'trunk': 0.3, 'crown': 1.5, 'from': 1.8, 'top': 8} (its trunk and its crown are asked separately)
#   C.hw(s) half the ridden width · C.half_all(s) with its borders · C.set('trunk') the entry of a set piece · C.jump('q4') the entry of a jump
# s = metres along the middle line seen from above, d = metres to his RIGHT (left is negative). Game (x, y, z) = Blender (x, -z, y).
import json, math, sys


def _cl(v, a, b): return max(a, min(b, v))
def _ss(a, b, x):
    t = _cl((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def _pl(P, x):
    if x <= P[0][0]: return P[0][1]
    for i in range(1, len(P)):
        if x <= P[i][0]:
            a, u = P[i - 1]; b, v = P[i]; return u + (v - u) * (x - a) / ((b - a) or 1)
    return P[-1][1]
G = 9.8; D90 = math.pi / 2


class Course:
    def __init__(self, path, check=True):
        self.C = C = json.load(open(path, encoding='utf8')); L = C['line']; self.R = L['rows']; self.S0 = L['s0']; self.ST = L['step']; self.S1 = self.S0 + (len(self.R) - 1) * self.ST
        self.BO = C['trail']['border']; P = self.pipe = C['pipe']; self.PX = P['flat'] + P['R']; self.PA = P['flat'] + P['R'] * D90 + P['vert']
        if check:
            for Q in C['check']:
                x, z = self.pos(Q['s'], Q['d']); got = (x, z, self.ride(Q['s'], Q['d']), self.ground(Q['s'], Q['d'])); want = (Q['x'], Q['z'], Q['ride'], Q['ground'])
                if any(abs(a - b) > 0.012 for a, b in zip(got, want)): raise AssertionError('course maths differ at s %s d %s: %s, should be %s' % (Q['s'], Q['d'], got, want))

    def _col(self, c, s):
        f = _cl((s - self.S0) / self.ST, 0, len(self.R) - 1.0001); i = int(math.floor(f)); t = f - i; return self.R[i][c] + (self.R[i + 1][c] - self.R[i][c]) * t
    def set(self, id): return next(S for S in self.C['sets'] if S['id'] == id)
    def jump(self, id): return next(E for E in self.C['jumps'] if E['id'] == id)
    def heading(self, s): return math.radians(self._col(3, s))
    def bank(self, s): return self._col(4, s)
    def grow(self, s):   # 0 .. 1 = how far the walls of the pipe have come out of the snow
        P = self.pipe; return 0 if s <= P['s0'] or s >= P['s1'] else _ss(P['s0'], P['full'], s)
    def hw(self, s):
        w = self._col(5, s); return w + (self.PX - w) * min(1, self.grow(s) * 3)
    def half_all(self, s): return self.hw(s) + self.BO['width']
    def step(self, s): return sum(K['h'] * _cl((s - K['s']) / K['run'], 0, 1) for K in self.C['cliffs'])
    def y(self, s): return self._col(1, s) - self.step(s)
    def pos(self, s, d=0):
        h = self.heading(s); return self._col(0, s) - math.cos(h) * d, self._col(2, s) + math.sin(h) * d
    def feat(self, s, d=0, no_ramps=False): return sum(_pl(F['profile'], s - F['s0']) for F in self.C['features'] if F['s0'] < s <= F['s1'] and abs(d) <= F['halfWidth'] + 0.001 and not (no_ramps and F['kind'] == 'ramp'))
    def pipe_h(self, d):
        P = self.pipe; x = abs(d) - P['flat']; return 0 if x <= 0 else P['H'] if x >= P['R'] else P['R'] - math.sqrt(P['R'] ** 2 - x * x)
    def wall(self, a):
        P = self.pipe; m = abs(a); sd = -1 if a < 0 else 1
        if m <= P['flat']: return a, 0, 0
        t = (m - P['flat']) / P['R']
        if t < D90: return sd * (P['flat'] + P['R'] * math.sin(t)), P['R'] * (1 - math.cos(t)), sd * t
        return sd * self.PX, P['R'] + (m - P['flat'] - P['R'] * D90), sd * D90
    def ride(self, s, d=0, no_ramps=False):
        g = self.grow(s)
        if g > 0: return self.y(s) + g * self.pipe_h(d)
        H = self._col(5, s); return self.y(s) + self.bank(s) * _cl(d, -H, H) + self.feat(s, d, no_ramps)
    def in_void(self, s): return next((V for V in self.C['voids'] if V['s0'] < s < V['s1']), None)
    def ground(self, s, d):
        Q = self.C['ground']; K = Q['keys']; st = Q['stations']; side = 'left' if d < 0 else 'right'; e = abs(d) - self.half_all(s); i = 0
        while i < len(K) - 2 and s > K[i + 1]['s']: i += 1
        t = _ss(K[i]['s'], K[i + 1]['s'], s); at = lambda k: 0 if e <= 0 else _pl(list(zip(st, k[side])), e); g = self.grow(s)
        y = self.y(s) + g * self.pipe['H'] + at(K[i]) * (1 - t) + at(K[i + 1]) * t; H = self._col(5, s)
        if e < 3: y += self.bank(s) * (1 - g) * _cl(d, -H, H) * (1 if e <= 0 else 1 - _ss(0, 3, e))
        if g > 0 and e <= 0 and abs(d) < self.PX: y = self.y(s) + g * self.pipe_h(d) - 0.05
        for V in Q['cuts']:
            b = V['bank']; o = V.get('over', 0)
            if V['s0'] - b - o < s < V['s1'] + b + o:
                f = _ss(V['s0'] - b, V['s0'], s) * (1 - _ss(V['s1'], V['s1'] + b, s)) * ((1 - _ss(V['half'], V['half'] + b * 2, abs(d))) if V.get('half') else 1)
                want = V['y'] - V['fall'] * (s - V['s0']) if V.get('fall') is not None else V['y']; y += (min(y, want) - y) * f
        return y
    def flight(self, id):
        J = self.jump(id) if isinstance(id, str) else id; D = J['landS'] - J['lip']; T = J['right']['T']; H = J['right'].get('H', G * T * T / 8); base = dict(T=T, D=D, H=H, s0=J['lip'], s1=J['landS'], mode=lambda u: 'air')
        if J['kind'] == 'pipe':
            y0 = self.y(J['lip']) + self.pipe['H']; y1 = self.y(J['landS']) + self.pipe['H'] - 0.7; base.update(y=lambda u: self.y(J['lip'] + D * u) + self.pipe['H'] + 4 * H * u * (1 - u) - 0.7 * u, y0=y0, y1=y1); return base
        y0 = self.ride(J['lip'] - 0.001); y1 = self.ride(J['landS']); base.update(y0=y0, y1=y1)
        if J['kind'] == 'rail':
            Z = J['rail']; a = (Z['s0'] - J['lip']) / D; b = (Z['s1'] - J['lip']) / D; h1 = G * (a * T) ** 2 / 8; h2 = G * ((1 - b) * T) ** 2 / 8
            def y(u):
                if u < a: w = u / a; return y0 + (Z['y0'] - y0) * w + 4 * h1 * w * (1 - w)
                if u > b: w = (u - b) / (1 - b); return Z['y1'] + (y1 - Z['y1']) * w + 4 * h2 * w * (1 - w)
                return Z['y0'] + (Z['y1'] - Z['y0']) * (J['lip'] + D * u - Z['s0']) / (Z['s1'] - Z['s0'])
            base.update(y=y, a=a, b=b, mode=lambda u: 'rail' if a <= u <= b else 'air'); return base
        base['y'] = lambda u: y0 + (y1 - y0) * u + 4 * H * u * (1 - u); return base

    def _b(self, s, d, y):
        x, z = self.pos(s, d); return x, -z, y
    def place(self, s, d, up=0): return self._b(s, d, self.ground(s, d) + up)
    def on_run(self, s, d=0, up=0): return self._b(s, d, self.ride(s, d) + up)
    def on_line(self, s, d=0, up=0): return self._b(s, d, self.y(s) + up)
    def turn(self, s, d=None):
        h = self.heading(s); return h if d is None else h + (math.pi / 2 if d >= 0 else -math.pi / 2)

    def blocked(self, s, d, r=0, top=1, bottom=0):
        K = self.C['keepOut']; st = max(0.5, (r / 2) or 0.5); e = 1e9; q = s - r
        while q <= s + r + 1e-6: e = min(e, abs(d) - self.half_all(q)); q += st
        e -= r
        if bottom < K['height']:
            if e < K['small']: return 'on the course'
            if top > 1 and bottom < 1.6 and e < K['trunk']: return 'too close to the course'
            if top > 1.6 and e < K['crown']: return 'in the camera corridor'
        for B in K['boxes']:
            if s + r > B['s0'] and s - r < B['s1'] and d + r > -B.get('left', B.get('half', 0)) and d - r < B.get('right', B.get('half', 0)) and bottom < B['top'] and top > B.get('bottom', 0): return 'in ' + B['id']
        for B in K['bends']:
            if s + r > B['s0'] and s - r < B['s1'] and top > K['sightTop'] and bottom < K['height'] and (d > 0) - (d < 0) == B['side'] and e < K['inside']: return 'on the inside of a bend (hides the way ahead)'
        return None
    def check_layout(self, items, sizes):
        bad = []
        for I in items:
            z = sizes[I['piece']]; k = I.get('scale', 1); up = I.get('up', 0)
            if isinstance(z, dict): why = self.blocked(I['s'], I['d'], z['trunk'] * k, up + z['from'] * k, up) or self.blocked(I['s'], I['d'], z['crown'] * k, up + z['top'] * k, up + z['from'] * k)
            else: why = self.blocked(I['s'], I['d'], z[0] * k, up + z[1] * k, up)
            if why: bad.append((I['piece'], I['s'], I['d'], why))
        return bad


if __name__ == '__main__':
    c = Course(sys.argv[1]); f = [c.flight(E['id']) for E in c.C['jumps']]; print('course v%s fine: %d check points hit, %d m, %d flights, highest over the line %.1f m' % (c.C['version'], len(c.C['check']), c.S1 - c.S0, len(f), max(F['y'](u / 20) - c.y(F['s0'] + F['D'] * u / 20) for F in f for u in range(21))))
