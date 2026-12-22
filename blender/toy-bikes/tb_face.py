"""One more face key for Foxino: 'Surprise' (open mouth, wide eyes, high brows), made from his own keys, so it fits his face.
It is made for the state in which the game's face code holds him in a fall (MouthClosed = 1, eyelids at rest .15) and it is played by the clips 'wipeout_air' and 'wipeout_fall' themselves: no code needed.
delta(P, tg) -> the shift of every point; P = rest places, tg = {key name: shift}. normal(tn) -> the change of the normals the same way"""
import numpy as np
MIX = {'MouthClosed': -1.0, 'MouthSmile': -1.5, 'EyesClosed': -.40}; BROW, JAW = .014, .007


def soft(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def delta(P, tg):
    d = sum(v * tg[n] for n, v in MIX.items()); eye = np.zeros(len(P))
    for k in ('EyeClosedL', 'EyeClosedR'):                                                      # (brows: the skin above each eye goes up, softly out to all sides)
        q = np.abs(tg[k]).max(1) > 1e-3; lo, hi = P[q].min(0), P[q].max(0); c = np.array([(lo[0] + hi[0]) / 2, hi[1] + .012, hi[2]]); s = np.array([(hi[0] - lo[0]) * .62, .020, .05]); eye = np.maximum(eye, np.exp(-(((P - c) / s) ** 2).sum(1)))
    m = np.abs(tg['MouthClosed']).max(1) > 1e-3; y = np.median(P[m, 1]) - .004; jaw = soft(-P[:, 1], -y - .006, -y + .006) * soft(P[:, 1], y - .055, y - .038) * soft(P[:, 2], .03, .08) * soft(-abs(P[:, 0]), -.085, -.045)      # (the lower jaw drops a little)
    d = d + eye[:, None] * [0, BROW, .002] + jaw[:, None] * [0, -JAW, -.25 * JAW]; d[np.linalg.norm(d, axis=1) < 5e-5] = 0; return d


def normal(tn): return sum(v * tn[n] for n, v in MIX.items())
