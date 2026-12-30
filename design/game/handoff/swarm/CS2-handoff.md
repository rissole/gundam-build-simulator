# CS2 · Stand S and cup stock

Stopped at the packet context limit. Last playable shoulder page is Shoulder joint, STEP 17 OF 17, The brake holds.
The player sees the pinned right joint bolted to S with the fork folded clear. Trestles and cup stock are ready.
Power core shell still follows. No left offer. Next is Shoulder cup page 1, Rim.

## Done

- 1c38ac9d7 Blender stand, geared wheel, four jaws releasing and folding after the bolts seat.
- 231aaff5e obstruction guard and resumed strokes. 07bf98753 C1 to S input routes for both loads.
- 2ad5da95c shared trestles and timbers. 07291d07c cup stock through page 12 including C2. ebc68b3d2 H-08020 sharing.
- 009f4fffd one H-08025 source. f2cc69017 moving solids and persistent locked stand.
- 8442df44d signed circles, reversible swing and spring brake. 55e037d19 hoist sweeps and centred, level guided descent.
- b22514708 open fork throat and side reach. 9a073c820 bench lead and outer race wording.
- Joint fixes in order in `$SWARM_SCRATCH/CS2/joint-fix-commit.txt`. See RVS1 for original reproductions.

## Pictures and evidence

- `$SWARM_SCRATCH/CS2/stand.jpg` shows S next to the hoist. Wheel and jaws read well. The stowed bench blends into the pedestal and stays fixed.
- `$SWARM_SCRATCH/CS2/cup.jpg` shows the existing shell on trestles. Silhouette fits. Extra recesses break the approved smooth surface and underside screws are hard to see.
- Blender views only. Sampled fold clearance above floor was 0.708 m before motor fit. Checked arms against web, head and plate and sampled approaches.
- Headless input checks passed for both routes, separate reloads before lowering, wheel, stops, tongue, brakes, race and power.
- Rack and storage checks passed. Booster uniqueness passed. Final chest generation check and 13 parts tests passed.
- Confirmed S and 186 meshes on core_shell reload. Remaining later boundaries unverified.
- Still need the exact pauldron corner and stalled operator reproductions, continuous mesh clearance through guidance and a full loaded flip check.
- Motor 5–6 sustained screw aim remains open. No player verdict or in-game visual review.

## Next in order

1. Recheck those RVS1 cases. Keep one shared pair of trestles with CP6 at x −4.3, z 19.75 ± 0.44 and timbers at x −7, z 19.8.
2. Resume page 1 with `git apply "$SWARM_SCRATCH/CS2/cup-draft.patch"` from the repo root. Checked it applies. Scratch draft covers pages 1–4 only.
   It loaded via prepared saves through core_shell. Regenerate chest_base separately before chest_turn,chest_cup,core_shell within the case limit.
   Check CH-811 partial rack allocation, picker counts, crane to trestles, each hoisted petal, crown and underside screw gesture by input.
   Check cues and mid-action reloads, add five eye views, inventory entries and checklist wording before committing.
3. Pages 5–12 start with the box round the motor on S. Keep the joint there through the whole build.
4. Bearing 13–26 including first grease, test ball and 500 kg trial. Follow the revised page 26 travelling rack note.
5. Bridge 27–37. Leave the assembly on S. Pages 38–41 and the left side wait.

## Questions

Can the source model owner smooth the cup recesses to match the approved picture? Existing shell left intact.
Should the stowed bench move during a later operation? No manual action currently calls for it.
