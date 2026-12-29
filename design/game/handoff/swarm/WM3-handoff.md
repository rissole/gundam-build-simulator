# WM3 · Crane turning frames

## Done on swarm/WM2

- 31a2ccce, 4a2b64ed and 7cb23a4b finish the checks, including full winding rays, swept cylinders, tooth mass and fault replay.
- 83817ad9 specifies 1.5 mm relief behind each lining. 4f8fde6a builds all five GLBs. 799e7ffd adds the sheet.
- Work in `models/rigs/chamber-frames/`. Run `python3 -B check.py` for the exports. Use `blender -b --factory-startup --python-exit-code 1 --python build.py` to rebuild, then substitute `sheet.py` for the picture.
- Clean blocks and production each PASS in under two minutes with the optional local C++17 helper. Python fallback speed is unknown.
- The checkpoint's `rough.py` fixtures passed `python3 -B faults.py FOLDER` with 44/44 refused on the expected node and message. Generate with `rough.py -- FOLDER all` through Blender, then run `check.py FOLDER` for the clean case.

## Picture and limits

- `models/rigs/chamber-frames/output/chamber_frames.jpg` shows the actual chamber and rings gripped, halfway over from 2.4 m and released. The bottom row shows shut/open stripes, both bites in section, hook, pad, pulled lock and marks.
- Beside `models/workshop/output/ring_stand.jpg` the slate plate, yellow grips and bolted bearings read as related hardware. Paint is cleaner than the concept. The stand's big arm reads faster.
- At one metre the black stripe breaks clearly on opening. From the rider the yellow jaws and changed pose read best. The arrows and lock bands are small and the chamber disc is nearly edge-on. The ring tooth is hidden in use.
- The second sheet precedes the final 1.4 mm inset of the gland's inner face to eliminate a paint overlap. The final GLBs passed the checks.
- Checks cover sizes, solids, sampled motion and balance. No in-game input, complete crane route, pickup clearance, load rating or player readability test.

## Game Integration

All GLBs are under `models/rigs/chamber-frames/output/`. Independent identity nodes, metres, +Y up, angles below in degrees. Use `spec.json` game and models for transforms and boxes. Build each transform from rest.
Approximate kg use signed mesh volume at steel density including overlapping joints. Triangle counts below are per node.

- `frame_hanger.glb` weighs 155.8 kg. Bridge 1156 tris / 33.95 kg, Yoke 4464 / 121.14, Index ×2 340 / 0.36 each. Origin at X trunnion axis. Top magnet plane +0.900, lands at x ±0.220 z ±0.090.
- Keep Bridge with magnets. Yoke yaw 0 for body, 90 for pair pickup then 90 plus WB4 slew. Set stand arm to −45 before lowering. Index follows Yoke, second rotated 180 about Y. Pull both +0.030 local X before turning, seat at either end.
- `frame_rim.glb` weighs 126.6 kg. Collar 4756 / 117.06, Upper ×4 544 / 0.63, Lower ×4 640 / 1.75. Body coordinates (P, A+1.360, −Q). Turn collar and load −180 about X.
- At b = 56.25, 146.25, 236.25, 326.25 apply Y(b) then translate (0.545, −0.340 upper or −0.440 lower, 0). Open locally about Z by −95 upper and +120 lower. Zero grips.
- `frame_ring.glb` weighs 100.6 kg. Collar 5080 / 89.68, Hook ×4 780 / 2.56, Tooth ×4 20 / 0.17. Level pair coordinates (V, W−0.215, U+0.040). Turn collar and load +171.15 about X.
- At b = 85, 175, 265, 355 place both at (0.542 sin b, −0.155, 0.040 + 0.542 cos b), yaw b−90. Start 0.160 lower, folded −90 local Y (+90 at 355), tooth retracted 0.020 local −X. Unfold, raise, extend tooth. Reverse to release.
- `guide_pad.glb` Pad ×6 per flare 488 / 0.90 each. Bed y 0.300, Y(b) then translate +0.326 X for b = 30 through 330 every 60. Foot 0.062 × 0.064, rubber top 0.140 above bed.
- `flare_marks.glb` Mark_1 32 and Mark_2 64, about 2 g each by the same estimate. Use one per matching engine at A −1.935, X=P and Z=−Q. Bearings −11.25 and 191.25 already baked in.
- Rotating totals with loads are 443 kg and 224 kg, offsets 30 and 24 mm. Add hanger for crane totals of about 599 and 380 kg.

## WS7 storage

- Park shut on four feet with pins seated. Axis heights 0.460 chamber and 0.215 rings. Tops 1.360 and 1.115 above floor. Width 1.320 straight, 1.380 unlocked. Depth 1.113 and 1.160 straight.
- Straight storage exceeds x 6.22–7.52 by 20 mm. Checked vertices with +25° Y yaw for one frame at a time. Chamber pivot (x,z) (6.870,4.400) gives x 6.2606–7.4794 and z 3.8389–4.9611.
- Ring pivot (6.870,4.374) gives the same x span and z 3.8103–4.9897. Only 10 mm spare each end. Lift clear before slewing or pulling pins.

## Next steps in order

1. WS7 and Integration confirm parking yaw, pickup alignment and the route above adjacent stock.
2. Instance and animate the nodes in the order above, then check both index seats, folded hooks, pad landing and release in game.
3. Check grip and turn cues from the moving player camera before deciding on any change.

## Questions

Can the crane pick up at +25° yaw in the reserved bay, and is the narrow ring clearance usable? If square pickup is required, allow extra width. Can players tell turn direction from the ride position?
