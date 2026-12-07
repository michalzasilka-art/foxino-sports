# p3_fingers.py - Ollie (otter) pass 3: open the curled fingers a little (their rest pose; the fingers are not animated),
# so the fist wraps the grip without the finger pads sinking into it (pass 2: left 3.3-4.0 mm, right up to 3.1 mm).
#   python p3_fingers.py <ot_anim.json in> <out.json> <left deg> <right deg> [<left thumb deg> <right thumb deg>]
# Every joint of the four fingers (1, 2, 3) turns by the given angle about the knuckle line (index -> pinky knuckle, in
# the bind pose), the way that straightens it (the fingertip moves away from the wrist). The thumb's joints 2 and 3 turn
# (if a thumb angle is given) about the normal of the thumb's own plane, the way that moves its tip away from the curled
# index / middle fingers (the thumb tip is what sinks into the left grip).
import json, sys, math
import numpy as np

def q2m(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])

def m2q(m):
    t = m[0, 0] + m[1, 1] + m[2, 2]
    if t > 0:
        s = math.sqrt(t + 1) * 2; q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, 0.25 * s]
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]:
        s = math.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; q = [0.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s]
    elif m[1, 1] > m[2, 2]:
        s = math.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; q = [(m[0, 1] + m[1, 0]) / s, 0.25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s]
    else:
        s = math.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; q = [(m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, 0.25 * s, (m[1, 0] - m[0, 1]) / s]
    q = np.array(q); return q / np.linalg.norm(q)

def axang(ax, ang):
    ax = ax / np.linalg.norm(ax); c, s = math.cos(ang), math.sin(ang); x, y, z = ax
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])

def open_fingers(anim, side, deg):
    """all in the hand's own frame (the fingers' rest locals chained from the Hand joint: that is how they ride in game)"""
    J = anim['joints']; ang = math.radians(deg); out = {}
    if abs(deg) < 1e-6: return out
    def chain(n):                 # rest rotation and position of joint n in the Hand's frame
        if n == side + 'Hand': return np.eye(3), np.zeros(3)
        pn = n[:-1] + str(int(n[-1]) - 1) if n[-1] in '234' else side + 'Hand'
        Rp, Pp = chain(pn)
        return Rp @ q2m(J[n]['r']), Pp + Rp @ np.array(J[n]['t'])
    a = chain(side + 'HandIndex1')[1] - chain(side + 'HandPinky1')[1]; a = a / np.linalg.norm(a)
    for fn in ('Index', 'Middle', 'Ring', 'Pinky'):
        j1, tip = side + 'Hand' + fn + '1', side + 'Hand' + fn + '4'
        p1 = chain(j1)[1]; t = chain(tip)[1] - p1
        sg = 1.0 if np.linalg.norm(p1 + axang(a, 0.1) @ t) > np.linalg.norm(p1 + axang(a, -0.1) @ t) else -1.0
        for k in (1, 2, 3):
            n = side + 'Hand' + fn + str(k)
            Rw = chain(n)[0]
            al = Rw.T @ a
            r = q2m(J[n]['r']) @ axang(al, sg * ang)
            q = m2q(r)
            if q @ np.array(J[n]['r']) < 0: q = -q
            J[n]['r'] = [float(x) for x in q]; out[n] = round(sg * deg, 2)
    return out

def open_thumb(anim, side, deg):
    J = anim['joints']; ang = math.radians(deg); out = {}
    if abs(deg) < 1e-6: return out
    def chain(n):
        if n == side + 'Hand': return np.eye(3), np.zeros(3)
        pn = n[:-1] + str(int(n[-1]) - 1) if n[-1] in '234' else side + 'Hand'
        Rp, Pp = chain(pn)
        return Rp @ q2m(J[n]['r']), Pp + Rp @ np.array(J[n]['t'])
    t1, t2, t4 = (chain(side + 'HandThumb' + k)[1] for k in '124')
    a = np.cross(t2 - t1, t4 - t2); a = a / np.linalg.norm(a)
    goal = (chain(side + 'HandIndex2')[1] + chain(side + 'HandMiddle2')[1]) / 2
    sg = None
    for k in (2, 3):
        n = side + 'HandThumb' + str(k); Rw, Pw = chain(n)
        if sg is None:
            t = t4 - Pw
            sg = 1.0 if np.linalg.norm(Pw + axang(a, 0.1) @ t - goal) > np.linalg.norm(Pw + axang(a, -0.1) @ t - goal) else -1.0
        al = Rw.T @ a
        q = m2q(q2m(J[n]['r']) @ axang(al, sg * ang))
        if q @ np.array(J[n]['r']) < 0: q = -q
        J[n]['r'] = [float(x) for x in q]; out[n] = round(sg * deg, 2)
    return out

if __name__ == '__main__':
    ain, aout, dl, dr = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4])
    anim = json.load(open(ain))
    tl, tr = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (0.0, 0.0)
    res = {'Left': open_fingers(anim, 'Left', dl), 'Right': open_fingers(anim, 'Right', dr),
           'LeftThumb': open_thumb(anim, 'Left', tl), 'RightThumb': open_thumb(anim, 'Right', tr)}
    anim.setdefault('p3_fingers', {}).update({'left_deg': dl, 'right_deg': dr, 'left_thumb_deg': tl, 'right_thumb_deg': tr})
    json.dump(anim, open(aout, 'w'))
    print('FINGERS', res)
