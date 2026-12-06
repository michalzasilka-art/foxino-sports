# MTB `ready` clip (attack position) for Rob, Bruno (bear) and Holly (hare)

A clip-injection step: it adds the clip `ready` to whatever `sports/snow/models/mtb/{rob,bear,hare}-ride.glb` is current
(old bike or new bike) and leaves everything else byte-identical (JSON entries, BIN bytes, the 19 clips, meshes, skin).

```
THREE_LIB=<folder with three.module.min.js, GLTFLoader.js, BufferGeometryUtils.js, meshopt_decoder.module.js> \
  bash blender/mtb-ready/run.sh sports/snow/models/mtb <work_dir> [rob bear hare]
# then copy <work_dir>/out/*-ride.glb over the repo files
```

Per rider, `run.sh`:
1. `decode.mjs`: expands meshopt into a plain GLB for Blender.
2. `rd_build.py` (headless Blender): poses `ready` from `stand` t=0 (`rd_pose.py`, numbers in `params.json`), hands and
   feet pinned to their `stand` world matrices by a two-bone IK, and converts every pose bone back to its glTF node's local
   TRS (`rd_lib.py`). Self-test: it reproduces `stand` t=0 to ~2e-5.
3. `inject.mjs`: appends the clip (stand's channel layout and component types; trick, mtb_bike, crank and pedals copy
   stand's own key bytes, so the cranks are level) as new accessors / bufferViews at the end of the BIN.
4. `verify.mjs`: everything but the new clip is identical (JSON sections, old accessors / views, BIN prefix, decoded data of
   the 19 clips).
5. `rd_qa_run.py`: contacts and body-in-bike probes on every frame of every clip, previews; `rd_assetqa.py`: the
   blender-asset-qa gate on the posed rider + bike (stand@0 baseline, ready@0, ready@30); `loadtest.mjs`: three.js
   GLTFLoader + MeshoptDecoder load and play.

The clip: 2.0 s, 61 keys at 30 fps, loops (key 60 = key 0). Absorb: 0..1..0 over the loop, lowest at 1 s.
`rd_tune.py` renders quick looks for a parameter set. QA output of the pushed files is in `qa/`.
