"""plain meshes for the picture maker: 'HP3M', vertices, indices, has uv; then positions, normals, colours (linear), [uv] as float32, indices as uint32"""
import numpy as np


def write_bin(path, P, N, C, I, U=None):
    with open(path, "wb") as f:
        f.write(b"HP3M" + np.array([len(P), len(I), 0 if U is None else 1], np.uint32).tobytes())
        for a in (P, N, C) + (() if U is None else (U,)):
            f.write(np.asarray(a, np.float32).tobytes())
        f.write(np.asarray(I, np.uint32).tobytes())
