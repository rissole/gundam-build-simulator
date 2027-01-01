# Bell contacts and shared fasteners

2 January 2027 · `swarm/BPmodels` from local main `7ef5a2e68` · [Current shift](../../design/game/handoff/swarm/board.md#current-shift) · [Dispatch and recovery](../../design/game/christmas-swarm-plan.md#dispatch-and-recovery) · [Bell drawing](../../design/torso/backpack/parts/bell.md)

**Build together with BP5.** The upper seal extends to Z −236 mm. BP5 owns the matching drawing revision and the 26 mm bank screw lift. The former 25 mm lift scraped the bar during the last 10 mm of inward travel. Include these changes before rebuilding from source. All model origins, rotations and IDs are unchanged.

- BP-261 now meets the bar of each BP-262. Each half hoop has twelve internal lands at the outer two hot tubes of each bank. Both BP-264 lug pairs have bearing faces at ±18 mm.
- BP-267 has eighteen 1.5 mm high lands at the lip screws. Each BP-274 foot bears on the ring. The compressed BP-276 rests on the groove floor at 214.5 mm.
- Rebuild using headless Blender and `src/batch.py -- small_bell --no-sheet` and `src/bell_models.py -- bell` from this folder's sources. Run scripts from the repository root. Both generators clean the Blender files with `models/tools/blend_clean.py` before export. The kit texture is relative, with no packed images. The old small-parts illustration predates these contact changes.

**Verification.** Run `blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/bell_check.py`. The two 200-slot registries agree on local poses and use separate identities. The export has 120 BP meshes with 159,670 placed triangles. The check compares 125 meshes with editable sources including the bell hardware, traces 72 passages, checks sampled insertions, turns all twelve studs and tests the climb into each engine. The 516 pairs of bearing probes differ by at most 0.00049 mm. Shared hardware checks use leg-engine H-08025 and chest W-10, H-10050, N-10 in the bell's poses. They sample axial travel with the thread polygons aligned. They omit helical engagement and tool envelopes.

**Integration.** Regenerate `author_booster_parts.py`, then `author_bell.py` and downstream assets after combining the sources. Keep 26 mm above the final screw height during its 100 mm traverse. Use the 1 mm radial relief on rib approach from `bell_check.py`. Verify actual hanger clearance, swapped hardware, platform and tool access, indexed table, saves and supported transfers in play. The test covers the compressed neck seal only. No rendering or player assessment in this packet.
