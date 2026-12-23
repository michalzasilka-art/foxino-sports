"""poses of fox.npz as the game camera sees them (turned by yaw, tipped by pitch and roll):  python hv_foxsheet.py fox.npz out.png"""
import os
import sys

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ex_look as L


def rot(ax, deg):
    a = np.radians(deg)
    c, s = np.cos(a), np.sin(a)
    return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])


def fox(d, p, yaw=90, pitch=0, roll=0, scale=1.4, at=(0, 0, 0)):
    """yaw 90 = nose ahead (+y), then pitch (nose up +) and roll about the line of flight; turned about his middle"""
    R = rot('y', roll) @ rot('x', pitch) @ rot('z', yaw)
    c = np.array([0, 0, .35])
    u = d[p + "|U"].astype('f8')
    uv = np.stack([u[:, 0] * 15.9644403 + .00122540817, 1 - ((1 - u[:, 1]) * 15.8579159 + .00788170099)], 1)
    return dict(V=((d[p + "|V"] - c) @ R.T + c) * scale + np.array(at), N=d[p + "|N"] @ R.T, F=d[p + "|F"], U=uv, T=d["T"], two=1)


if __name__ == "__main__":
    d = np.load(sys.argv[1])
    P = ['grab_method:0.7', 'grab_melon:0.7', 'grab_stalefish:0.7', 'grab_japan:0.7', 'grab_indy:0.7', 'grab_mute:0.7', 'shifty:0.3', 'grab_tail:0.7']
    rows = []
    for yaw, pitch, roll in ((90, 0, 0), (140, 12, -12), (40, 12, 12), (-90, 10, 0), (-40, 0, 20), (0, 10, 10), (180, 10, -10)):
        r = []
        for p in P:
            r.append(L.render([fox(d, p, yaw, pitch, roll)], (0, -3.6, 1.6), (0, 0, .5), 32, 200, 220, ss=1, focus=(0, 0, 0), reach=3, sun=(-.6, -.3, .7)))
        rows.append(L.row(r, 4))
    L.png(sys.argv[2], L.col(rows, 4))
