"""does a hand go into the pot? python gad_touch.py : the deepest skin point of both hands in the pot, in mm (hands closed as in hands/hold.json)"""
import numpy as np, gad_build as g
from gad_hold import hold
for w, z0 in (('a', .102), ('b', .104)):
    J, inf, rep, P, p = hold(w, z0); X = P - p; Y = (X - g.POD) @ g.PR / g.PK; r = np.hypot(Y[:, 0], Y[:, 1]); d = np.where((Y[:, 2] > -.088) & (Y[:, 2] < .086), r - np.where(Y[:, 2] < -.064, .073, g.prof(Y[:, 2])), 9.) * g.PK * 1000
    i = np.argsort(d)[:5]; print(w, 'nearest skin to the pot (mm, minus = inside):', np.round(d[i], 1), 'at', np.round(X[i[0]], 3), 'collar/grip mm:', min(rep.values()))
