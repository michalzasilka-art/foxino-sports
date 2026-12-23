# course.py - Michal's river course (his path module / aqua.js, ported as it is: x east, z south, metres) and the longer lap of Aqua Islands 2:
# two cuts at heading TH, 50 m of straight river in each. python course.py prints the check values.
import math
S, C = math.sin, math.cos
CORN = [(-94, -38, 19), (-5, -15, 18), (77, -48, 19), (95, 36, 19), (7, 15, 19), (-77, 50, 19)]
GAPS, LIPS, RUN, HGT = [10.25, 9.3, 9.65, 11.8], [3.15, 2.52, 3.0, 2.8], [9, 7.6, 9, 8.4], [5.4, 3.8, 5.75, 4.2]
TH = math.radians(-4); ADD = 50.0
SHIFT = (ADD * C(TH), ADD * S(TH))      # (x, z) of everything east of the cuts

class Course:
    def __init__(self):
        T = []; n = len(CORN)
        for i, (x, z, r) in enumerate(CORN):
            px, pz = CORN[i - 1][:2]; nx, nz = CORN[(i + 1) % n][:2]
            a, b = math.atan2(z - pz, x - px), math.atan2(nz - z, nx - x); d = math.atan2(S(b - a), C(b - a))
            T.append(dict(x=x, z=z, r=r, d=d, trim=r * math.tan(abs(d) / 2), straight=math.hypot(nx - x, nz - z)))
        h = math.atan2(CORN[0][1] - CORN[-1][1], CORN[0][0] - CORN[-1][0]); tot = 0.0
        for i, v in enumerate(T):
            nx = T[(i + 1) % n]; v['start'] = tot; v['a'] = h; v['end'] = tot + v['r'] * abs(v['d']); v['rad'] = math.copysign(v['r'], v['d'])
            v['cx'] = v['x'] - v['trim'] * C(h) - v['rad'] * S(h); v['cz'] = v['z'] - v['trim'] * S(h) + v['rad'] * C(h)
            h += v['d']; v['line'] = v['straight'] - v['trim'] - nx['trim']; tot = v['end'] + v['line']
        self.T, self.L = T, tot
        self.mid = [T[i]['end'] + T[i]['line'] * .5 - .85 for i in (0, 1, 3, 4)]
        self.cuts = []      # u where the heading is TH (cut A, corner 1) and TH + 180 (cut B, corner 4)
        for i, want in ((1, TH), (4, TH + math.pi)):
            v = T[i]; da = math.atan2(S(want - v['a']), C(want - v['a'])); self.cuts.append(v['start'] + da * v['rad'])
        self.L2 = tot + 2 * ADD
    def lift(self, i): return self.mid[i] - GAPS[i]
    def land(self, i): return self.mid[i] + GAPS[i]
    def _part(self, s):
        k = 0
        while k < len(self.T) - 1 and s >= self.T[k + 1]['start']: k += 1
        return self.T[k]
    def route(self, s, side=0.0):
        """his route: (x, z) at s, side > 0 = the rider's left"""
        s %= self.L; v = self._part(s); a = v['a'] + min(s - v['start'], v['end'] - v['start']) / v['rad']; d = max(0.0, s - v['end'])
        return (v['cx'] + (v['rad'] + side) * S(a) + d * C(a), v['cz'] - (v['rad'] + side) * C(a) + d * S(a))
    def angle(self, s):
        s %= self.L; v = self._part(s); return v['a'] + min(s - v['start'], v['end'] - v['start']) / v['rad']
    # ---- the longer lap: u2 along the new river
    def old(self, u2):
        """u2 -> (old u, metres into a new straight, east side?)"""
        u2 %= self.L2; A, B = self.cuts
        if u2 < A: return u2, 0.0, False
        if u2 < A + ADD: return A, u2 - A, False
        if u2 < B + ADD: return u2 - ADD, 0.0, True
        if u2 < B + 2 * ADD: return B, u2 - B - ADD, True
        return u2 - 2 * ADD, 0.0, False
    def route2(self, u2, side=0.0):
        u, d, east = self.old(u2); x, z = self.route(u, side); a = self.angle(u)
        x += d * C(a); z += d * S(a)
        return (x + SHIFT[0], z + SHIFT[1]) if east else (x, z)
    def new(self, u): A, B = self.cuts; return u + (ADD if u >= A else 0) + (ADD if u >= B else 0)

if __name__ == '__main__':
    c = Course(); print('lap %.3f -> %.3f' % (c.L, c.L2)); print('shift (%.3f, %.3f)' % SHIFT)
    for n, u in zip('AB', c.cuts): print('cut %s u=%.3f at (%.3f, %.3f) heading %.3f' % (n, u, *c.route(u), math.degrees(c.angle(u)) % 360))
    m2 = [c.new(m) for m in c.mid]; print('mid', ['%.2f' % m for m in c.mid], '->', ['%.2f' % m for m in m2])
    lift = [m - g for m, g in zip(m2, GAPS)]; land = [m + g for m, g in zip(m2, GAPS)]
    print('water before each lift-off', ['%.1f' % ((lift[i] - land[i - 1]) % c.L2) for i in range(4)])
    print('steps', max(math.dist(c.route2(u / 10), c.route2((u + 1) / 10)) for u in range(int(c.L2 * 10) - 1)))
