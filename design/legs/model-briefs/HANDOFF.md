# Leg models: notes for building them into the game

All briefs (1–6b) are modelled and accepted, in `models/leg-3d03/`. The shin and spar are in
the game. Delete a note once its part is in the game, and this file when none are left.

- **Pickup points:** engine and knee cylinder pieces have their origins on the assembly's axis, up to
  0.7 m outside the piece. Hold and turn each piece about its bounds' centre.
- **Engines:** `thruster-unit.glb` is the upper unit; the lower is the same, turned 180° about its axis.
  The ring LG-441 travels with the engine from B09 until its bolts are in (E02, E05).
- **Bending pieces:** LG-502-A/-B, LG-510's branches, LG-504 and LG-511 are split in the GLBs. Their shape
  over the knee's bend comes from `follow()` in `src/services_geometry.py` and `s_loop()` in
  `src/service_routes.py`; port them or bake shapes.
- **LG-512:** the parked twin shows all three branches in a hank until V12. The lower igniter branch
  has no waiting shape: hide it from V12 until E06.
- **LG-506-A (E03)** needs three moves, **LG-255 (H05)** three. Each is one guided motion for the player.
- **Shin socket:** drop the stand-in LG-513 from the shin when `shin-socket.glb` goes in.
- **Clatter bar:** not used on the shin clamps; its spacing doesn't fit. Each clamp has its own latch.
- **Scripts still to run on their own models:** `src/raise_ring_bolts.py` on `cradle.blend`;
  `src/drill_knee_holes.py` on `shin.blend` and `spar.blend`.
- **Spar:** its front service arm stands up to 2 cm inside the hip ring PV-130. Lower the arm with its solid.
- **Not proven:** H04 and H05 sight and reach with eyes from the game; LG-255 coupled, over the hip's travel;
  any of it in Godot.

Test scripts and saved eyes: `~/.cache/gundam-tools/leg-mockups/`.
