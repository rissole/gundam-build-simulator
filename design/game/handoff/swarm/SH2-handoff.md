# SH2 · Neck and shoulders
## Done
- 98ebf30bf merged 731d2474f, resolved 23 conflicts and regenerated shared assets. Six manual-order ranges use direct preparation. Test balancing counts staged saves. Geometry keeps five CI parts.
- Covers and posts → Neck box → Pilot's seat → Pilot's pedals → Shoulder motor → Shoulder joint → Power core shell. No new stages.
- At Shoulder joint, STEP 17 OF 17, “The brake holds”, the right joint is pinned on stand S, fork folded clear. The neck box remains on the east pair. All four trestles and shoes stay put.
- BP-214 moved to the next empty east bay in aisle 8. No equipment moved. Booster shelf centres gave 742 correct and 24 wrong picks in 812 looks.
- e37bf4099 checked both retained shoulder controls and removed the obsolete head baseplate landing exception.
- ccf187663 put the spoke rider between B and C1 and tested raising the empty hook over the webs before withdrawal. ab041e0d7 kept the ring nut marked from below.
## Picture and evidence
- Existing comparison at `$SWARM_SCRATCH/CS3/shoulders.jpg` shows the hollow shaft and gear clearly. The plate has more recesses and the release button is harder to spot than in the reference.
- Startup gave 61 islands and 8 gaps. Inserts gave 63 and 9 in smoke, 64 and 8 during clamp work. Six known layout zone violations remain.
- All 83 selected cases passed across serial runs, including neck and shoulder input, cues, saves, crane rides and manual order. Six initial failures passed on targeted rerun. Batches exceeded the 60 s warning budget.
- Data and text review against 731d2474f passed with 14 generator checks. Logs in `$SWARM_SCRATCH/SH2/` include `all`, `retry` and `review`.
- No new render, continuous player run, full CI or geometry run. Player findings remain in the [checklist](../../robot-workshop-playtest-checklist.md).
## Next
1. Integrate the commit in `$SWARM_SCRATCH/SH2/ready.txt` and check CI. No push here.
2. Power core shell (`./play.command -- --stage=core_shell`), STEP 1 OF 30, “Keel rails”.
## Questions
- None blocking. Before the later socket cup, settle where its rim rests while the neck occupies the former setup area.
