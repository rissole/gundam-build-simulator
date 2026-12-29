# HP3 · Range finder

## Done

- accf86af9 took design/head and models/head from cb0b2a168, including 37 changed GLBs. The delivery measures HD-645 before adding its lamp branch. The game author now measures the complete drawing. Largest difference 12 mm, limit 13 mm. HD10's own red model reviews remain.
- 0d5e8fe6a stocked 43 new numbers in existing aisle six banks, kept eight shared, regenerated pictures and cards and added head_range after head_eye. The chapter has 85 pieces on 11 pages. Export weights total 4.73 kg, about 5 kg.
- eb741040b shared the eye's drawer, drags, arrows and shelf logic. The player tries the springs and both catch positions before clamping the ladder.
- 6adc190e5 stands both tubes beside the mast. Turn the screw to centre the spot, then spin the wedge. The card stays on the bench when the stand turns. It shows the calibration from the default position, without optical ray tracing.
- 66b8c0405 adds wiring, window, seating, loaded swing, powered prism and carry to the deck across from the eye. New wording and play questions are in the playtest checklist.
- a63e33d88 recentres the work. The front frame initially swept to 550.3 mm. Mesh box corners through the rigid swing now stay within 492 mm of the stand centre at every stand turn, inside 550 mm. No limits changed.

## Evidence

- Nine named headless input cases, all under 60 seconds on their passing runs. Each starts at the real eye boundary, with earlier finder pages supplied for sections. The continuous follow-up passed 300 checks without supplying finder parts or pinning pages, including reloads after Receiver and shelving, then retrieval.
- All 12 eye cases passed after import. Nine shared cases passed including head and core sizes, stage picker, ownership, manual walk, completion, objectives, layout and runner contracts. That batch warned at 65 seconds.
- The stage runner passed through complete. The staged setup and continuous follow-up exceeded 60 seconds. Regression logs and isolated saves were redirected to `$SWARM_SCRATCH/HP3/`.
- Cues through 9999 passed with 23 reloads. Counts below are objective rows. Every sampled placement gave 1 of 1 or 2 of 2. Full table in `$SWARM_SCRATCH/HP3/table.md`. These walks preceded final centring and light adjustments.

| Page | Rows | Cue |
|---|---:|---|
| 1 Foot | 3 | lit |
| 2 Hinge | 7 | lit, press |
| 3 Catch | 8 | lower, lit, raise, pull, fold |
| 4 Mast | 6 | release, lift, lit |
| 5 Sender | 6 | lit |
| 6 Receiver | 6 | lit |
| 7 Lens plate | 7 | lit, aim |
| 8 Prism | 8 | lit, spin |
| 9 Housing | 5 | lit |
| 10 Window | 4 | lit |
| 11 First swing | 11 | seat, lit, unlock, lower, unlatch, raise, lit shelf |

## Pictures and limits

Software views of live headless geometry under `$SWARM_SCRATCH/HP3/`. They omit the HUD and printed labels and approximate shaders, transparent glass, lighting and outlines.

- finder.jpg compares range-together.jpg with the upright, folded and separate head, aiming before and after, receiver and prism. The silhouette holds. The window shows more of the bores, the legs are darker and the screws less distinct. The spot clears the bench pad and sits inside the ring.
- catch.jpg shows the drawer and both catch trials. The small knob is easy to lose behind the glow. The arrows over the housing are hard to see in this depth-tested approximation.
- parts.jpg shows all 43 new catalogue pictures. The individual glasses look much alike.
- eye.jpg compares camera-together.jpg with the shelf and two iris openings after import. The blades close visibly. The unpowered glass looks darker and the bright rim dominates.

## Next in order

1. Coordinator to capture the 18 range look places and the eye in Godot. Check the filter tint, wedge glint, cable bend, arrows over the housing and tiny screw readability at scroll zoom.
2. Run the full checks on GitHub and get independent review. No full run or push here.
3. Play the checklist with continuous walking. Tests pose the player between floor locations. They do not establish walking clearance with a load or player judgement.

## Questions

- Keep mast, sender and receiver in that order? The existing chapter follows one sequence. The tubes stay separate from the mast until the housing is seated.
- Does the bench card remain easy to read when turning the work to reach the prism? The default view shows the yellow screw and ring together.
