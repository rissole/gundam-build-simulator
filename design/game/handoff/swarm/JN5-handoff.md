# JN5 joined chest

## Done

- e2e6648c2 gives all eight W-16 gates the existing “Slide the hooks in” refusal.
- 38e87d5b9 checks armour commands against their trials. All 85 commands have recipes.
- 85a92c50d shares thread registration with the completion fixture, including the second stroke on the leg.
- fecf37d70 retains armour trials like cockpit trials. c26d7b03f seats build IDs ahead of pose sources.
- f76880273 shares OR-026 and uses chest hardware for W-10 and H-10030.
- 65db18df6 measures CH-688, CH-904 and CH-906-E at the rubber strip on the actual mesh.
- 5c2ad7cb3 checks the six cockpit families in their assigned aisles.
- 3986e9920 counts 137 loose H-06016 and 99 H-08025. The supplied lower calf carries two and five respectively.
- 4a317482e checks chest and cockpit locations in the existing ride and head range cases.
- ab6d4a99b, 79bfb055a and 8e5187b26 refresh the engine build, booster washer reference and finished calf export.
- No new pages or source model changes. The finished calf bounds are unchanged.

## Picture

`$SWARM_SCRATCH/JN5/rails.jpg` compares the approved screen and front sheets with the loose main cable,
side post and intake lead, left to right. The bottom views show the rubber meeting each sloped surface
at one edge. The diagnostic colours hide the finishes and the rail obscures part of the thin cable.
This view cannot establish pickup access or the assembled appearance.

## Evidence and limits

- Headless import and smoke passed, 110 smoke checks. All five edited Godot suites parsed.
- The single hall run passed the six homes and all 120 rail contacts. Only the two screw counts failed.
  The corrected sums match the observed stock and the prepared lower engine inventory. Rerun pending.
- Chest parts and build, engine parts, build and fit, workshop blockout and booster generator checks passed.
  The zone audit still reports six known violations. Booster inventory still lists 298 missing pieces.
- Screen completion returns the chest to the lowered lift. After the window pages both builds leave.
  This is a source trace. No staged run, input pass or player approval is claimed.

## Next in order

1. Run the two manual fixtures, hall and engine parts cases from `$SWARM_SCRATCH/JN5/ask.txt` on GitHub.
2. Run `python3 game/workshop/tools/run_regressions.py --make-saves` once through `complete`.
3. Check cockpit ride input and cues, then range_foot_test for actual hoist clearance.
4. Run the remaining queued cases once. Only a forecast failure in runner_contracts may remain.
   Keep all limits. The commit list is in `$SWARM_SCRATCH/JN5/ready.txt`.

## Questions

The packet requests the full save run and also reserves saves and broader cases for GitHub.
I followed the local restriction. Reaching complete and the later case results remain open.
