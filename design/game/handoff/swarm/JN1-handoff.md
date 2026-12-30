# JN1 · Shoulder cup, finished neck, Head arms and test tools

## Done
- 5acbe312a merged origin/main at 8c0955ed1. The old stopped checkpoint 23d846cf3 only concerned chamber frames.
- 6a2a18a9e merged 475ae9899. Regenerated layout, lettering and images. The split shelf moved HD-787's drawer one column. CH-201 and H-20100 keep their places.
- All 88 stages, 534 look places and eight quick looks survive. The aisle has 425 distinct stocked positions. First aim found all 259 chest and 161 head stand cards.
- 0a39a34f5 squashed JT3 at 49c26bc02. The squash leaves models, assets and runtime unchanged. The private history is absent. The trip observer now covers the foot, neck, rim, petals, saddle and crown.
- f43672b4e raised the top plate and flange bearers and pickups 80 and 70 mm. Kept their deck drops and shortened the neck foot drop 50 mm. No other stock moved. The petal sweep pumps above the previous petal as in the input cases.
- 4d33b6f8c split the long cases, budgeted 20 four-worker jobs and enabled routine and diagnostic log uploads on cancellation. Review uploads already run always.

## Evidence
- $SWARM_SCRATCH/JN1/sight.jpg compares the complete socket reference with the mounted cup. The rim hides the screw heads at 93 cm. At 45 cm four small heads show. The recesses look busier than the reference.
- $SWARM_SCRATCH/JN1/landing.jpg compares the head reference with the near joint raised, halfway and seated. The beam stays visible. The pin and closing gap blend into the dark steel.
- The drawn hanger posts reached 60, 50 and 30 mm into the floor. All six now clear by 20 mm. The 23 neck through cup trips and 16 arm through head trips passed against the unchanged contact file.
- 80 distinct routine cases passed by name across the batches. Includes all neck box inputs, chapter inputs and cues, head and crown rides, both shelf aims, storage, racks, saves, teleport, guidance, targeting, objectives, completion, picker, contract, core parts, model writes and smoke.
- Seven manual order cases covered 3,303 rows. Smoke counted 61 islands and eight gaps. Six known zone violations remain. Runner contracts passed 27 tests, review rules 30. Automated review passed with 14 generator checks, regressions and geometry disabled.
- All 808 original case names remain among 893. JT3 reported 3,358 → 3,706 checks across its splits. The joined manual keeps the existing 2 and 2b halves, covering 356 + 457 rows.
- JN1's ten additional splits total 877 → 1,142 checks across 23 passes. Counts include repeated setup. Baselines come from HS8, NW1, CS5 and the local unsplit runs.
- Arches 109 → 120, roof 91 → 100, ring 111 → 120, brow 93 → 102.
- Walls 116 → 158, window 76 → 116, foot by hand 68 → 77, foot flight 87 → 105, second wall hoist 124 → 240, cup cue 2 → 4. The hoist replays the same push with separate sets of save points.
- Cold forecast 723–750 seconds per job including save dependencies. No case limit or contact tolerance changed. Private scan of origin/main..HEAD flagged 0.

## Limits and next steps
1. Use the final commit in $SWARM_SCRATCH/JN1/ready.txt for the main batch. No push from this lane.
2. Run the full batch once on GitHub. Replace estimates with CI observations, especially where setup repeats. Checkout and imports are outside the forecast. Cancellation uploads and live job times remain unproven.
3. Retain the existing Shoulder cup and Head arms playtest items. These are staged headless checks and selected mesh projections without game lighting, ghost or HUD. No player verdict or full journey.

## Questions
- No blocking decisions. The low crouch transition and visibility of the head pin in play remain open in the checklist.
