# SK1 · First socket through page 21

Stopping at the packet’s context boundary. Resume with page 22 in design/torso/chest/parts/sockets.md.

## Done

- a2e37dd8b stocks both sides in aisle three and C1/C2. Chest stock is 308 part numbers and 1,514 shelf pieces. Accepted models unchanged. Six known zone violations remain.
- Shoulder bearing, pages 13–17. 4c1585a29 turns the cup mouth up and fits bronze. bec9fbc47 snaps in the spring. 75cd56e3c and 7779e78f1 add the ports and lock nut. b544671a0 pumps grease. 64c860be6 closes the bleed. 2783b067f brings aims to the mouth.
- 955b89200 builds and flies the wooden test ball on page 18. Push its handle with the crane released. 8c8abb3d2 keeps the ball in the completion fixture.
- Retaining ring, pages 19–21. 15c2572ad flies both castings from C2 and fits both liners. ed4df4106 fits the keys and screws. f97f4d803 seats the dust lips. 7be3cf203 clears the rider and liner approaches. Timbers appear automatically after the ball glides.
- Both stages have six steps, named cases in cases_chest.py, look places and open questions in the playtest checklist.
- Second side has stock and source meshes, including the motor, joint and cup. No second playable assemblies, trips or chapters. Two castings still wait in C2.

## Pictures and evidence

Software projections beside design pictures, with illustrative colour and no HUD. No human play or in-game lighting review.
- `$SWARM_SCRATCH/SK1/socket.jpg` shows the assembled design frame and underside. The dome relief looks busy and the spring is hard to distinguish.
- `$SWARM_SCRATCH/SK1/mounted.jpg` shows the mouth and pushed ball from the stand. The deep button is hidden from floor level. The grease effect is absent from the projection.
- `$SWARM_SCRATCH/SK1/halves.jpg` shows bronze from the open ends. Dust lips and screws read poorly from above. The illustrated timber spacing predates the clearance fix.
- Through page 18 the requested named batch passed apart from completion, which passed after 8c8abb3d2. This includes the earlier motor, joint and cup samples, both shelf aims, save and manual order.
- Page 19–21 fixture, five input cases and three cue walks passed across runs. The two flights, keys, lips and closing cue passed before widening the timber spacing. Both liner cues and liner input passed after it.
- All 11 final regressions passed for chest parts, storage, racks, smoke, objectives, contract, picker, runner contracts, completion, core parts and model writes. The routine batch exceeded the 60-second budget. Chest parts and storage were slowest.
- GitHub time limits remain unproven. Some local runs exceeded half the allowance. Repeat the flights on the final layout and check the job split before merging. No limits changed.

## Next in order

1. Leave the ball in the bowl and the two lined halves on their timbers. Page 22 needs seal, crane, bolt and trial. Page 23 needs deliberate removal, bolt return and ball recovery. Preserve support through every transfer and reload.
2. Pages 24–26 close the mouth and test the peg. Put both halves and R-40 on the travelling rack with the saddle and sling interlocks. That rack is still missing.
3. Pages 27–37 add the spine, bridge, pins and plugs. Keep simple fits for cable pages 30 and 35 as on 7 and 8 until the shared coil tool arrives.
4. Implement saved waiting for the finished socket while the lift or back is unavailable, then pages 38–41. The current chest still uses the old completion shortcut. Keep chest and core ahead of the head.
5. Drive the second side from the same definitions including motor, joint and cup. Repeat the named checks and reload at each handoff.

## Questions

Can players see the button and grease at the mouth, and reach both screw sets without losing the ghost? The checklist gives the exact stage and step. Is automatic timber placement clear when walking back from the stand?
