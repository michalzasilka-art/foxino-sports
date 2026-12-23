"""blender -b --factory-startup -P ravine.py -- <out folder> [tunnel icefall river1 river2 walls gorge]     builds the pieces of THE RAVINE (plain GLB; pack.sh packs them)"""
import importlib
import os
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
a = sys.argv[sys.argv.index("--") + 1:]
os.makedirs(a[0], exist_ok=True)
for job in a[1:]:
    importlib.import_module(job).make(a[0])
