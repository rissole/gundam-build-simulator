# SE7 · Seat branch cue fixes
## Done
- 4cc460c1b keeps the arrow on a reachable grip when two grips share a stroke. The walk remembers the distant grip before following the arrow.
- At “Snap it shut” the player can follow the stand turn to a lit grip, swing the handle shut and fit BP-312 on both bands.
- ca54e671a fixes the other failure from run 52698850773. The ring follows its requested target even when reach hides it, avoiding recursive refresh.
- All 23 headless cases passed serially. The band and ring walks each loaded 11 saves.
- Inputs covered six band cases, nine pump cases, swap with occupied hands, seat reel and webbing, and pedal stomp.
- The other walks were cue_cockpit_seat_2 and cue_booster_pumps_1. Logs are in `$SWARM_SCRATCH/SE7/{fixed,input}/`.
## Evidence limits
- No pictures or player review. The walks check live markers, outlines and offered turns headlessly.
- No full rerun. Job 11 reported 56 passes before cancellation. The remote run remains red on the earlier revision.
## Next
1. Integrate the ready commit from swarm/SE1 into main. No push or merge here.
2. After Booster clamp bands, the next page is Booster pumps, STEP 1 OF 28, “Turbine wheel”.
## Questions — none
