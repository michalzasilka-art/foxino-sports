import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__))))
import s09_anim as S
_k, _r, _pz = S.solve('stand', 0.0, None)
S.NEUT.append(S.C.worlds('stand', 0.0)['mtb_bike'].to_quaternion().inverted() @ _pz.R['Spine2'])
clip = os.environ.get('CLIP', 'takeoff'); f0, f1 = map(int, os.environ.get('FR', '7,13').split(','))
prev = None; pfd = None; phq = None
for f in range(f0, f1 + 1):
    k, r, Pz = S.solve(clip, f / 30.0, None)
    Bi = S.C.worlds(clip, f / 30.0)['mtb_bike'].inverted()
    el = Bi @ Pz.T['LeftForeArm']; wr = Bi @ Pz.T['LeftHand']; sh = Bi @ Pz.T['LeftArm']
    q = Pz.R['LeftForeArm']
    d = math.degrees(prev.rotation_difference(q).angle) if prev else 0; prev = q
    fd = (Pz.T['LeftHand'] - Pz.T['LeftForeArm']).normalized(); dd = math.degrees(pfd.angle(fd)) if prev and pfd is not None else 0; pfd = fd
    hq = Pz.R['LeftHand']; dh = math.degrees(phq.rotation_difference(hq).angle) if phq is not None else 0; phq = hq
    kn = Bi @ Pz.T['LeftLeg']; an = Bi @ Pz.T['LeftFoot']; th = Bi @ Pz.T['LeftUpLeg']
    print('DL', f, 'onF', round(r['onFL'], 2), 'legext', round(r['legL'], 3), 'hip', tuple(round(v, 3) for v in th), 'knee', tuple(round(v, 3) for v in kn), 'ankle', tuple(round(v, 3) for v in an))
    print('DS', f, 'dir', round(dd, 1), 'hand', round(min(dh, 360-dh), 1), 'onH', round(r['onHL'], 2), 'lean', round(r['lean'], 1), 'back', round(r['back'], 1), 'armext', round(r['armL'], 3),
          'sh', tuple(round(v, 3) for v in sh), 'el', tuple(round(v, 3) for v in el), 'wr', tuple(round(v, 3) for v in wr), 'dq', round(min(d, 360 - d), 1))
