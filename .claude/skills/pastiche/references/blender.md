# Blender 5.3 via the `blender` MCP

Setup: Blender opens, the "MCP for Blender" addon starts its server automatically (N-panel → MCP for Blender to check).
Telemetry is disabled in our MCP config (`DISABLE_TELEMETRY=true`).

Use it for: set extensions, volumetric fog and god rays, 3D type in-scene, product hero shots, stylised
collage-in-3D (image planes with paper edges arranged in depth, the Vox collage made physical), camera-matched inserts.

Workflow
1. `get_scene_info`, then save as `media/blender/<project>_v01.blend` before changing anything.
2. Build with small, verifiable steps. After each step take a viewport screenshot (the MCP returns images: look at it).
3. Look-dev in Eevee for speed, final in Cycles (Metal GPU on the M2 Pro) only when approved.
4. Render to an EXR or PNG sequence in `media/renders/<project>/blender/` and comp in AE (grain/halation pass so it matches the footage).
5. Match the camera to footage: same focal length and sensor (log it in the brief); for tracked shots use AE's 3D camera tracker and export.
The MCP can also run Python in Blender. Keep the scripts in `projects/<p>/blender/*.py` so shots can be rebuilt.

Craft notes from finished work (scroll films, scanned figures, product sets, traps): `blender/README.md`. Open one file, not all.
