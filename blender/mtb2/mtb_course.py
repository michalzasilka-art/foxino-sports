# mtb_course.py: Toy Trail's course for the Blender lanes. The twin of sports/snow/mtb2track.js, no bpy needed.
#   from mtb_course import Course
#   C = Course('.../toy/mtb/COURSE.json')          # raises if it does not hit the check points in the file
#   C.place(s, d, up=0)  -> Blender (x, y, z), standing on the ground (up = metres over it)     C.turn(s, d) -> z rotation so that the piece's front (-Y) looks at the trail
#   C.on_trail(s, d=0, up=0) -> Blender point on the ridden surface                              C.blocked(s, d, r, top) -> None when a piece may stand there, else the reason
#   C.check_layout([{ 'piece':.., 's':.., 'd':.. }, ..], sizes={'piece': (radius, height)})      -> the list of pieces in the way (must be empty before you deliver)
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
        self.HW = C['trail']['halfWidth']; self.PW = C['trail']['pathHalfWidth']; self.BO = C['trail']['border']['width']; self.OFF = C['fork']['offset']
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
        w = self.spread(s); return self.HW + self.BO + self.OFF * w + (self.PW - self.HW) * _ss(0, 0.6, w)
    def feat(self, s): return sum(_pl(F['profile'], s - F['s0']) for F in self.C['features'] if F['s0'] < s < F['s1'])
    def ride(self, s, d=0): return self.y(s) + self.bank(s) * _cl(d, -self.HW, self.HW) + self.feat(s)
    def ground(self, s, d):
        G = self.C['ground']; K = G['keys']; e = abs(d) - self.half_all(s); side = 'left' if d < 0 else 'right'; i = 0
        while i < len(K) - 2 and s > K[i + 1]['s']: i += 1
        t = _ss(K[i]['s'], K[i + 1]['s'], s); at = lambda k: 0 if e <= 0 else _pl(list(zip(G['stations'], k[side])), e)
        y = self.y(s) + at(K[i]) * (1 - t) + at(K[i + 1]) * t + (self.bank(s) * _cl(d, -self.HW, self.HW) if e <= 0 else 0)
        w = self.spread(s)
        if w > 0.2:
            m = self.OFF * w / 2; y += G['island'] * _ss(0.45, 1, w) * max(0, 1 - ((abs(d) - m) / max(0.5, m - self.PW - self.BO)) ** 2) ** 1.5
        for V in G['cuts']:
            b = V['bank']
            if V['s0'] - b < s < V['s1'] + b:
                f = _ss(V['s0'] - b, V['s0'], s) * (1 - _ss(V['s1'], V['s1'] + b, s)) * ((1 - _ss(V['half'], V['half'] + b, abs(d))) if V.get('half') else 1); y += (V['y'] - y) * f
        return y

    def place(self, s, d, up=0):
        x, z = self.pos(s, d); return x, -z, self.ground(s, d) + up
    def on_trail(self, s, d=0, up=0):
        x, z = self.pos(s, d); return x, -z, self.ride(s, d) + up
    def turn(self, s, d):
        # a piece modelled with its front towards Blender -Y (game +Z), turned so that the front looks at the trail; the layout's "turn" is added to this
        h = self.heading(s); return h + (math.pi / 2 if d >= 0 else -math.pi / 2)

    def blocked(self, s, d, r=0, top=1, bottom=0):
        K = self.C['keepOut']
        if s + r < self.C['start']['from']: return None   # behind the start of the trail
        st = max(0.5, (r / 2) or 0.5); near = []; q = s - r
        while q <= s + r + 1e-6:
            w = self.spread(q); near.append(min(abs(d - (k - 1) * self.OFF * w) for k in range(3)) if w > 0 else abs(d)); q += st
        m = min(near) - r; F = self.spread(s) > 0.5
        if m < (K['path'] if F else K['trail']) and bottom < K['height']: return 'on the trail'
        if top > 1 and m < (K['pathCamera'] if F else K['camera']) and bottom < K['height']: return 'in the camera corridor'
        for B in K['boxes']:
            if s + r > B['s0'] and s - r < B['s1'] and abs(d) - r < B['half'] and bottom < B['top'] and top > B.get('bottom', 0): return 'in ' + B['id']
        for B in K['bends']:
            if top > K['sightTop'] and s + r > B['s0'] and s - r < B['s1'] and (d > 0) - (d < 0) == B['side'] and abs(d) - r < K['inside']: return 'on the inside of a bend (hides the way ahead)'
        return None
    def check_layout(self, items, sizes):
        bad = []
        for I in items:
            r, h = sizes[I['piece']]; k = I.get('scale', 1); up = I.get('up', 0); why = self.blocked(I['s'], I['d'], r * k, up + h * k, up)
            if why: bad.append((I['piece'], I['s'], I['d'], why))
        return bad


if __name__ == '__main__':
    c = Course(sys.argv[1]); print('course v%s fine: %d check points hit, %d m, %d questions' % (c.C['version'], len(c.C['check']), c.S1 - c.S0, len(c.C['jumps']) + len(c.C['forks'])))
