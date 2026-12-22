# Night arena, look pictures (Blender H)
arena.py builds everything from COURSE.json (folder in $HP3 or the shared notes), shot.py puts Foxino and the camera in, night_look.cjs draws it (no graphics card).
1. `blender -b -P fox_dump.py -- ...` (see its head) writes fox.npz; `text_mesh.py` writes text.npz for the side picture.
2. `bash go.sh hero build W=780 H=1688 ss=3 grey=1`, then `bash go.sh side W=3000 H=1500 ss=2`.
views.py = cameras and lights. toy_lib.py is Blender C's, ex_lib.py Blender B's (copies).
