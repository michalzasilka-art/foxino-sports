# mtb_course.py: Toy Trail's course for the Blender lanes. The twin of sports/snow/mtb2track.js, no bpy needed.
#   from mtb_course import Course
#   C = Course('.../toy/mtb/COURSE.json')          # raises if it does not hit the check points in the file
#   C.place(s, d, up=0)  -> Blender (x, y, z), standing on the ground (up = metres over it)     C.turn(s, d) -> z rotation so that the piece's front (-Y) looks at the trail
#   C.on_trail(s, d=0, up=0) -> Blender point on the ridden surface                              C.blocked(s, d, r, top) -> None when a piece may stand there, else the reason
#   C.check_layout([{ 'piece':.., 's':.., 'd':.. }, ..], sizes={'piece': (radius, height)})      -> the list of pieces in the way (must be empty before you deliver)
#       a tree: sizes={'pine': {'trunk': 0.3, 'crown': 1.5, 'from': 1.8, 'top': 8}} (its trunk and its crown are asked separately)
#   C.hw(s) half the ridden width · C.half_all(s) half of everything that belongs to the trail, borders too · C.brook_at(s, d) -> (metres from the brook's middle, water y, half width) or None
# s = metres along the centre line (0 = start gate), d = metres to the RIGHT of it (left is negative). Game (x, y, z) = Blender (x, -z, y).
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


class Course:
    def __init__(self, path, check=True):
        self.C = C = json.load(open(path, encoding='utf8')); L = C['line']; self.R = L['rows']; self.S0 = L['s0']; self.ST = L['step']; self.S1 = self.S0 + (len(self.R) - 1) * self.ST
        self.PW = C['trail']['pathHalfWidth']; self.BO = C['trail']['border']['width']; self.OFF = C['fork']['offset']
        for S in C['sets']: setattr(self, 'set_' + S['id'].replace('-', '_'), S)
        if check:
            for P in C['check']:
                x, z = self.pos(P['s'], P['d']); got = (x, z, self.ride(P['s'], P['d']), self.ground(P['s'], P['d'])); want = (P['x'], P['z'], P['ride'], P['ground'])
                if any(abs(a - b) > 0.012 for a, b in zip(got, want)): raise AssertionError('course maths differ at s %s d %s: %s, should be %s' % (P['s'], P['d'], got, want))

    def _col(self, c, s):
        f = _cl((s - self.S0) / self.ST, 0, len(self.R) - 1.0001); i = int(math.floor(f)); t = f - i; return self.R[i][c] + (self.R[i + 1][c] - self.R[i][c]) * t
    def y(self, s): return self._col(1, s)
    def heading(self, s): return math.radians(self._col(3, s))
    def bank(self, s): return self._col(4, s)
    def hw(self, s): return self._col(5, s)
    def pos(self, s, d=0):
        h = self.heading(s); return self._col(0, s) - math.cos(h) * d, self._col(2, s) + math.sin(h) * d
    def fork(self, s):
        for F in self.C['forks']:
            if F['s0'] <= s <= F['s1']: return F
    def spread(self, s):
        F = self.fork(s)
        if not F: return 0
        return _ss(F['s0'], F['sOut'], s) if s < F['sOut'] else 1 - _ss(F['sIn'], F['s1'], s) if s > F['sIn'] else 1
    def path_d(self, s, k): return (k - 1) * self.OFF * self.spread(s)
    def half_all(self, s):
        w = self.spread(s); H = self.hw(s); return H + self.BO + self.OFF * w + (self.PW - H) * _ss(0, 0.6, w)
    def feat(self, s): return sum(_pl(F['profile'], s - F['s0']) for F in self.C['features'] if F['s0'] < s < F['s1'])
    def ford_dip(self, s, d):
        F = self.fork(s); O = self.C['ford']
        if not F or F['id'] != O['id'] or d < self.OFF * 0.5: return 0
        x = s - F['s0']; return O['depth'] * _ss(O['x0'], O['x0'] + 5, x) * (1 - _ss(O['x1'] - 5, O['x1'], x))
    def bridge_up(self, s, d):   # the wooden bridge of the brook fork has a round back
        F = self.fork(s); B = self.C.get('bridge')
        if not B or not F or F['id'] != B['id'] or abs(d) > self.OFF * 0.5: return 0
        x = (s - F['s0'] - B['x0']) / (B['x1'] - B['x0']); return B['rise'] * math.sin(math.pi * x) ** 2 if 0 < x < 1 else 0
    def ride(self, s, d=0):
        H = self.hw(s); return self.y(s) + self.bank(s) * _cl(d, -H, H) + self.feat(s) - self.ford_dip(s, d) + self.bridge_up(s, d) + self.kick(s)
    def kick(self, s):   # the one small jump on every path of a fork
        F = self.fork(s); K = self.C['fork']['kick']
        if not F: return 0
        x = s - F['s0'] - K['x']; return K['lip'] * (x / K['len']) ** K['pow'] if 0 < x < K['len'] else 0
    def brook_at(self, s, d, reach=9):
        B = self.C['brook']['rows']
        if s < B[0][0] - reach or s > B[-1][0] + reach: return None
        best = (1e9, 0, 1)
        for a, b in zip(B, B[1:]):
            if min(a[0], b[0]) > s + reach or max(a[0], b[0]) < s - reach: continue
            x = b[0] - a[0]; z = b[1] - a[1]; t = _cl(((s - a[0]) * x + (d - a[1]) * z) / ((x * x + z * z) or 1), 0, 1); e = math.hypot(a[0] + x * t - s, a[1] + z * t - d)
            if e < best[0]: best = (e, a[2] + (b[2] - a[2]) * t, a[3] + (b[3] - a[3]) * t)
        return None if best[0] > 1e8 else best
    def ground(self, s, d):
        G = self.C['ground']; K = G['keys']; e = abs(d) - self.half_all(s); side = 'left' if d < 0 else 'right'; i = 0
        while i < len(K) - 2 and s > K[i + 1]['s']: i += 1
        t = _ss(K[i]['s'], K[i + 1]['s'], s); at = lambda k: 0 if e <= 0 else _pl(list(zip(G['stations'], k[side])), e)
        y = self.y(s) + at(K[i]) * (1 - t) + at(K[i + 1]) * t; H = self.hw(s)
        W = self.C.get('wall'); u = _ss(W['s0'], W['s0'] + 3, s) * (1 - _ss(W['s1'] - 3, W['s1'], s)) if W else 0; bk = self.bank(s)
        if e < 3: y += bk * _cl(d, -H, H) * (1 if e <= 0 else 1 - _ss(0, 3, e)) * (1 - u)
        if u > 0: y -= u * abs(bk) * H * (1 - _ss(5, 14, e))   # under the wall ride the ground stays at the height of its foot
        w = self.spread(s)
        if w > 0.2:
            m = self.OFF * w / 2; y += G['island'] * _ss(0.45, 1, w) * max(0, 1 - ((abs(d) - m) / max(0.5, m - self.PW - self.BO)) ** 2) ** 1.5
        dug = 0
        for V in G['cuts']:
            b = V['bank']
            if V['s0'] - b < s < V['s1'] + b:
                f = _ss(V['s0'] - b, V['s0'], s) * (1 - _ss(V['s1'], V['s1'] + b, s)) * ((1 - _ss(V['half'], V['half'] + b, abs(d))) if V.get('half') else 1); y += (V['y'] - y) * f; dug = max(dug, f)
        b = self.brook_at(s, d); O = self.C['brook']
        if b and b[0] < b[2] + O['bank'] + 2.5:
            e, wy, h = b; lev = wy + 0.12
            if lev > y: y += (lev - y) * (1 - dug) * (1 - _ss(h + O['bank'], h + O['bank'] + 2.5, e))
            q = wy - O['depth'] - y; y += (q * (1 - dug) if q > 0 else q) * (1 - _ss(h * 0.75, h + O['bank'], e))
        return y

    def place(self, s, d, up=0):
        x, z = self.pos(s, d); return x, -z, self.ground(s, d) + up
    def on_trail(self, s, d=0, up=0):
        x, z = self.pos(s, d); return x, -z, self.ride(s, d) + up
    def turn(self, s, d):
        # a piece modelled with its front towards Blender -Y (game +Z), turned so that the front looks at the trail; the layout's "turn" is added to this
        h = self.heading(s); return h + (math.pi / 2 if d >= 0 else -math.pi / 2)

    def blocked(self, s, d, r=0, top=1, bottom=0):
        # e = metres from the outer edge of the border (in a fork: of the nearest path) to the piece. Ask twice for a tree: its trunk, and its crown (own r, bottom)
        K = self.C['keepOut']
        if s + r < self.C['start']['from']: return None   # behind the start of the trail
        st = max(0.5, (r / 2) or 0.5); e = 1e9; q = s - r
        while q <= s + r + 1e-6:
            w = self.spread(q); H = self.hw(q); h = H + (self.PW - H) * _ss(0, 0.6, w) + self.BO; e = min(e, (min(abs(d - (k - 1) * self.OFF * w) for k in range(3)) if w > 0 else abs(d)) - h); q += st
        e -= r
        if bottom < K['height']:
            if e < K['small']: return 'on the trail'
            if top > 1 and bottom < 1.6 and e < K['trunk']: return 'too close to the trail'
            if top > 1.6 and e < K['crown']: return 'in the camera corridor'
        G = self.C['log']
        if s + r > G['s0'] and s - r < G['s1'] and abs(d) - r < G['outer'] + 0.2 and bottom < G['axis'] + G['outer']: return 'in the hollow tree'
        for B in K['boxes']:
            if s + r > B['s0'] and s - r < B['s1'] and abs(d) - r < B['half'] and bottom < B['top'] and top > B.get('bottom', 0): return 'in ' + B['id']
        for B in K['bends']:
            if s + r > B['s0'] and s - r < B['s1'] and top > K['sightTop'] and bottom < K['height']:
                inner = (d > 0) - (d < 0) == B['side']
                if inner and e < K['inside']: return 'on the inside of a bend (hides the way ahead)'
                if not inner and top > 1.6 and e < K['outer']: return 'on the outside of a bend (the camera swings out there)'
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
    c = Course(sys.argv[1]); print('course v%s fine: %d check points hit, %d m, %d questions' % (c.C['version'], len(c.C['check']), c.S1 - c.S0, len(c.C['jumps']) + len(c.C['forks'])))
