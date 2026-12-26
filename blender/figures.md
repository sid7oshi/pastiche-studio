# Figures from a scan

A scanned person can be re-carved as stone and made to work. It is far better than modelling a body from nothing.

1. **Weld and check the parts.** Scans arrive as many loose pieces.
2. **Build your own skeleton.** Blender's automatic weights gave nothing on a scan. Weights smoothed over the surface from the nearest bone did.
3. **Give the clothes bones too.** Two bones in the hem stop a long skirt from tearing when the hips move.
4. **Move the pose, then remesh** into one skin (voxel size about 3 mm), then reduce. Now it is one block of stone, not a person in a suit.
5. **Carve what the scan lacks:** eyes, jewellery, hair. Do faces at a close camera.
6. **Keep the rest position as an attribute** and hang the stone texture on it. Otherwise the texture swims when the figure moves.

## Work looks like work when

- The strike starts in the hips, then spine, shoulder, hand. Arms alone look like a toy.
- Two people working one bowl never strike together. Offset them by half a cycle and check the tools never meet.
- Feet stay planted. Solve the legs, do not slide them.
- Down is fast, up is slow, and there is a short rest on contact.
