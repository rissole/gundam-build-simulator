# FG1 • Robot finger
## Done on swarm/finger
- f51f9c81b imported design/arms and models/arms unchanged from c608db431. No checkpoint existed.
- 028fe33e2 and d33bfaf0a author and audit 2,431 seats across 496 pages in design unit coordinates. Web exports exclude the unused ledger. Only 105 seats (30 numbers) enter play.
- Robot finger (arm_finger) follows the range finder. Aisle five holds stock and a dedicated finished deck. Existing stock stays put. Use any free stand.
- ed8f54883 covers pages 1–4, counted rows, motor quarter turns and gear spin. b32f159f3 covers 5–8, rolling to fit both cheeks, pins and the first crank test.
- 897d9356f covers 9–11, pulling the lead through three visual stops, pads, plates, last curl, hand carry, shelf return and retrieval. Palm fitting stays outside this stage.
- Merged HP3 through fd2e0d74a including shared drive support and deck lettering. 30dd2c59a and a67e98db7 cover ownership and manual checks.
- 3994578d8 gives each clip a pause and requires level winding. b27619dba exposes the foot target and restores direction arrows as the stand rolls flat.
- One crank drives the first hinge through 90° over seven worm turns. The other joints stay straight. Release holds the pose. The stand rolls around the long axis.
- Saved GLBs supply 16 seats. Design solids supply 89. See finger-parts.json and author_arm_parts.py --check. The stricter --complete still needs saved models for 20 numbers.
- Those numbers are AR-541–549, AR-554, AR-556–560, AR-567, H-10030, H-08050, H-10040 and R-32.
## Pictures
All paths below start at $SWARM_SCRATCH/FG1/.
- ref.jpg shows the references. compare.jpg puts the approved assembled view beside Blender renders using headless game mesh positions.
- drives.jpg and straight.jpg show the gear train and black boxes. Brass looks duller and small rings and grooves are harder to see.
- half.jpg and closed.jpg show the quadrant swing. Dark cheeks merge into the background more than in the reference.
- finished.jpg shows the ivory plates clearly. The pads read less well. The revised lead follows the root without sticking past the crank.
- Studio shading approximates the materials. Native lighting, hand prompts and HUD still need inspection.
## Checks
- All eleven classified page cases passed individually under 60 seconds with keyboard and mouse input and reloads. Sectional tests supply preceding work.
- A separate continuous run from the stage boundary passed 305 checks after the final fix, including mid-curl reload and restoration on the deck. It exceeds 60 seconds and is outside routine tests. The harness relocates between stances.
- Author check, ledger tests, inventory, stage coverage, review rules, lettering, blockout, parts, content, picker and manual checks passed. Content and objective checks wrote their reports via scratch copies.
- Cue walks passed with 19 reloads. See $SWARM_SCRATCH/FG1/table.md for all 45 rows and cue1:4, cue5:8, cue9:9999 for logs. Some page and cue runs precede the final interaction fixes.
- At 900p and 75° vertical field of view, projected bounds were about 17×16 px for AR-567, 29×29 for R-32, 8×16 for H-08050 and 10×12 for the smallest H-10040 view. Pages 3 and 6 teach zoom.
## Cue walk by manual page
| Page | Objectives | What to follow |
|---|---:|---|
| 1 Drive plates | 3 | Lit seats |
| 2 Motors | 4 | Lit seats and quarter turns |
| 3 Worms and gears | 7 | Lit seats and gear spin |
| 4 Quadrants | 4 | Lit seats |
| 5 Side cheeks | 4 | Roll for opposite faces |
| 6 Side screws | 1 | Counted screws |
| 7 Foot and hinge pins | 6 | Foot, pins and rings |
| 8 First curl | 2 | Close and reopen |
| 9 Lead | 2 | Fit and pull |
| 10 Shoes and grip pads | 5 | Lit seats |
| 11 Back plates | 7 | Fit, close and shelve |
## Next steps
1. Coordinator runs full GitHub checks and captures the 14 finger places in tools/look_places.json. Web export and effects on other stage loading remain unverified here.
2. Independent review checks native visibility, refusal cues and clearance. The roughly 1.4 m build exceeds the 1.10 m free-turn envelope in length. No limit changed. Check the sweep beside occupied benches and the carry route. Exhaustive clearance is unproven.
3. Use the Robot finger entries in design/game/robot-workshop-playtest-checklist.md for exact stage, step, text and player questions. Automated passes leave player acceptance open.
## Questions
- Does the gearing give the first hinge enough travel per hand movement while keeping the worm easy to follow?
- Are all three lead stops distinct by sight alone, and does zoom make the smallest screws easy to place?
