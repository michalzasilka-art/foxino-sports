# darts-venue.glb / darts-venue-low.glb (B4, 20 Dec): the DARTS garden-fair range

Built by `scripts/dv_venue.py`: `blender -b --factory-startup --threads 4 -P dv_venue.py -- <out.glb> <high|low> [preview_dir]`.
Then `dv_sheet.py -- preview_dir` for the sheets and `dv_qa.py -- out.glb` for blender-asset-qa.

## Layout (game coords, +Y up, ground y 0)
- 4 lanes, 2.2 m wide, centres x = 0, 2.2, 4.4, 6.6 (toward +X).
- Throw lines at z = 0; the boards toward -Z, board face z = -2.4.
- Empties: `Lane1`..`Lane4` sit on the throw lines; `Board1`..`Board4` sit at x = lane, y 0, z = -2.4.
- Lane A's boards, stands and question signs: the space x ±1.0 round each lane centre, z -1.9 .. -3.0, y 0 .. 3.4, is left clear.

## Contents
- **SM_Lawn:** mown stripes along the lanes, rising gently into the hills past ~26 m.
- **SM_Decks:** a wooden throw deck per lane (z 0 .. 1.5, top y 0.08) with a white throw line on its front edge.
- **SM_Planters:** between and outside the lanes, flower troughs from the decks toward the boards.
- **SM_Hedge:** a clipped hedge behind the boards (z ≈ -4), with topiary at its ends.
- **SM_Fence:** white picket fences down both sides.
- **SM_Poles, SM_Bunting:** poles at the lane edges (z -3.25, 4.15 m tall) carry bunting with plain colours, no text and no real flags. Two long runs go out to the tents (High only).
- **SM_Fair:** a red and a blue striped tent with counters, a long yellow marquee behind the range, hay bales.
- **SM_Trees:** round trees in a fan in front.
- **SM_Hills:** two rings of soft faceted hills.

## Look
- FoxSports lit low-poly: one palette colour a face (COLOR_0, corner domain), no normals in the GLB (GLTFLoader sets flatShading).
- One material, `Venue`, with `extras.lowpoly = true`. Lit; it has no sky, so the game's mood sky goes behind.

## Tris
- High: 5,839, 156 KB.
- Low: 3,320, 96 KB. Low has fewer trees and flowers, no long bunting runs, a coarser lawn and coarser hills.
- blender-asset-qa: 0 errors in both. Warnings only: duplicate verts at colour seams, and 5 hidden back-to-back faces between the marquee's stripe panels.

## Previews
- `previews/venue-sheet.png`: landscape views of lanes 1 and 2, plus a wide view.
- `previews/venue-sheet-portrait.png`: portrait views of lanes 1 and 2, plus a top view.
- `previews/venue-low-sheet-portrait.png`: the same portrait sheet for Low.
- The boards, signs and orange Foxino figures in the previews are stand-ins, not exported.
- Preview camera: behind Foxino's right shoulder at (lane + 0.45, 2.05, 2.7), looking at (lane, 1.75, -2.4). fov 62 portrait, 50 landscape.
