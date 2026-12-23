"""How fast do the arms turn? python hr_jerk.py <new.glb> <old.glb> [all|clip,clip] [legs]   per clip the biggest turn of a joint from one picture to the next (60 a second), and the biggest CHANGE of that turn (a jerk): new against old"""
from hr_draft import *
def fast(path, clips=None):
    r = Rider(path); ix = [(k.split(':')[-1], i) for k, i in r.ix.items() if k.split(':')[-1] in [a + b for a in ('Left', 'Right') for b in (('UpLeg', 'Leg') if 'legs' in sys.argv else ('Shoulder', 'Arm', 'ForeArm', 'Hand'))]]; out = {}
    for c in clips or r.clips:
        n = int(round(r.dur(c) * 60)); R = [r.sample(c, r.dur(c) * i / n)[1] for i in range(n + 1)]; best = (0, '', 0); jerk = (0, '', 0)
        for k, i in ix:
            q = np.array([x[i] for x in R]); q = q / np.linalg.norm(q, axis=1, keepdims=True); v = np.array([qlog(qmul(q[j + 1], qinv(q[j])) * (1 if (q[j + 1] @ q[j]) >= 0 else -1)) for j in range(n)]); v = np.degrees(v); a = np.linalg.norm(v, axis=1); g = np.linalg.norm(np.diff(v, axis=0), axis=1); j = int(a.argmax()); best = max(best, (round(float(a[j]), 1), k, round(j / 60, 2))); j = int(g.argmax()); jerk = max(jerk, (round(float(g[j]), 1), k, round(j / 60, 2)))
        out[c] = best, jerk
    return out
if __name__ == '__main__':
    cl = sys.argv[3].split(',') if len(sys.argv) > 3 and sys.argv[3] != 'all' else None; a, b = fast(sys.argv[1], cl), fast(sys.argv[2], cl or None)
    for c in a: print('%-17s turn %5.1f %-13s %.2f (before %5.1f %-13s)   jerk %5.1f %-13s %.2f (before %5.1f %-13s)' % (c, *a[c][0], *b[c][0][:2], *a[c][1], *b[c][1][:2]))
