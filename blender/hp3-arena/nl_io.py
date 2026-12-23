"""Scene file for night_look.cjs: pieces as plain numbers (positions, normals, linear colours, triangles)."""
import json
import struct

import numpy as np


class Scene:
    def __init__(self):
        self.items, self.tex, self.puffs, self.blob, self.size = [], [], [], [], 0

    def _put(self, a):
        b = a.tobytes()
        b += b'\0' * (-len(b) % 4)
        o = self.size
        self.blob.append(b)
        self.size += len(b)
        return o

    def picture(self, a):
        """h x w x 3, 0..255, first row on top"""
        self.tex.append(dict(w=a.shape[1], h=a.shape[0], off=self._put(np.ascontiguousarray(a, 'u1'))))
        return len(self.tex) - 1

    def add(self, name, V, N, F, C=None, U=None, **kw):
        V, N, F = np.asarray(V, 'f4').reshape(-1, 3), np.asarray(N, 'f4').reshape(-1, 3), np.asarray(F, 'u4').reshape(-1, 3)
        it = dict(name=name, nv=len(V), nf=len(F), P=self._put(V), N=self._put(N), F=self._put(F), **kw)
        if C is not None:
            it['C'] = self._put(np.asarray(C, 'f4').reshape(-1, 3))
        if U is not None:
            it['U'] = self._put(np.asarray(U, 'f4').reshape(-1, 2))
        self.items.append(it)
        return it

    def save(self, path):
        h = json.dumps(dict(items=self.items, tex=self.tex, puffs=self.puffs)).encode()
        with open(path, 'wb') as f:
            f.write(struct.pack('<I', len(h)) + h + b'\0' * (-(4 + len(h)) % 4))
            for b in self.blob:
                f.write(b)
        print('SCENE', path, 'pieces', len(self.items), 'tris', sum(i['nf'] for i in self.items))
