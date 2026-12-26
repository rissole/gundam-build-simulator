# Leg models: notes for building them into the game

All briefs (1–6b) are modelled and accepted, in `models/leg-3d03/`. The shin, spar, knee brackets, knee
cylinders, service block, service loop, both manifolds and the thigh's pipes, hoses and harness (LG-501-L, 502-A/-B, 503-L, 510) are in the game, and the left shin's socket, parked harness and clamps (`../SHIN-WIRING-HANDOFF.md`). Delete a note once its part is in the game, and this file when none are left.

- **Pickup points:** engine and knee cylinder pieces have their origins on the assembly's axis, up to
  0.7 m outside the piece. Hold and turn each piece about its bounds' centre.
- **Engines:** built from single pieces by [the engine design](../engine/README.md): LG-451 and LG-452 are split, the rest is used as it is. Until then `thruster-unit.glb` is the upper unit; the lower is the same, turned 180° about its axis.
  The ring LG-441 travels with the engine from B09 until its bolts are in (E02, E05).
- **Bending pieces:** LG-502-A/-B, LG-510's branches, LG-504 and LG-511 are split in the GLBs. Their shape
  over the knee's bend comes from `follow()` in `src/services_geometry.py` and `s_loop()` in
  `src/service_routes.py`; port them or bake shapes.
- **LG-512:** the parked twin shows all three branches in a hank until V12. The lower igniter branch
  has no waiting shape: hide it from V12 until E06.
- **LG-506-A (E03)** needs three moves, one guided motion for the player.
- **Script still to run on its own model:** `src/raise_ring_bolts.py` on `cradle.blend`.
- **Knee cylinders:** `knee-cylinder.glb` holds both, exported with `src/export_cylinders.py` before
  `blender_export.py --collection cylinder_1`.
- **Spar:** its front service arm stands up to 2 cm inside the hip ring PV-130. Lower the arm with its solid.
- **Manifolds and clamps:** test sight with the part itself on. Both manifolds' own bodies hide each side's
  two bolts from the other side, which their brief never checked.
- **Loose ends:** a nut or ferrule to be joined by hand must be a closed shell of its own round its pipe, with the pipe straight for as far as
  it pulls back. LG-502's hoses bend close behind theirs and cross each other and the
  harness 7 mm behind the hose ends, so all of them move only 6 mm, the second nuts down along their hose. Even home, the second hose stands 2.4 mm out
  through its nut's side, and every hose leaves its end fitting through the side: worth 20 to 30 mm of straight hose in the next model round.
- **Not proven:** LG-255 coupled, over the hip's travel.

Test scripts and saved eyes: `~/.cache/gundam-tools/leg-mockups/`.
