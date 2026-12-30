# JT1 handoff

## Done

- Started from 666407eac on main 62 (b16f35f92). The packet was the only intervening diff. No JT1 checkpoint was present.
- 58598f68b and 4ee9422f3 add `game/workshop/tools/join_branch.py BRANCH` and `--continue`.
  Recipe checks identify whole outputs. Chapter patches remain authored. The join rebuilds, imports, verifies and commits.
- Scratch merge 88208a2d4 with ecf4ef515 left 13 of 17 files for a person. Layout, two lettering files and inventory resolved.
  The 13 are manual_objectives.gd, author_workshop_blockout.py and 11 test files including manual_order_5_test.gd.uid.
  The trial stopped there. Continuing without staged solutions named the same 13.
- Scratch merge of 4376a231f's parents left zero of one. It committed with the correct parents and identical assets to 4376a231f.
  That historical merge also edited manual_control_guidance.gd and thread_wind.gd. The tool retained Git's automatic results.
- 30fb87c89 and 0d3cd80b0 split six case sections and check their staged saves in historical revisions.
  Ordered runner records and all 15 shard assignments matched before and after (654 routine, 36 diagnostics, 143 cue walks).
- d94c67b65 adds 40 routine cases over 28 picker saves. Commands are in [review-process.md](../../review-process.md).
  All 191 setup checks, 23 runner tests, 30 review tests and data and text rules passed. Three existing wording warnings remain.
- No pictures. This packet changed tools, tests and documentation only. No gameplay fixes or pushes.

## Main 62 findings

The headless run reached all 88 crane and 34 floor hoist trips without script errors. **Red, 42 obstacle contacts on 18 trips.**
Depth in mm is the maximum sampled per obstacle. Repeated rig jaws are grouped. No waiting or platform hits.
The following crane loads met obstacles on the last two legs of the landing.

| Picker stage | Manual step | Trip and obstacle | Depth in mm |
| --- | --- | --- | --- |
| left_leg_build | 2, 8 | shin and fork against their cart noses | sweep only |
| left_calf | 17, 20 | inner and outer shells against ankle braces | 56.2 each |
| left_calf | 24 | shroud against left leg | 98.1 |
| right_leg_build | 4, 9 | right shin and fork against cart noses | sweep only |
| right_leg_build | 4 | right shin against right leg | 20 |
| chest | 1 | chest_store against 12 heavy module rig jaws | 70.8–222.7 |
| backpack | 1 | backpack_store against 8 rig jaws | 20–60 |
| head | 1, 5, 8, 11 | baseplate, left, right and top to fixture, two jaws each | 48, 28.7–28.8, 28.7, 30.6 |
| head_sensors | face 5 | crown to fixture against two jaws | 20 each |

Empty hoist exits met stair posts. No loaded way in or stand hits.

| Picker stage | Manual step | Part and obstacle | Depth in mm |
| --- | --- | --- | --- |
| chest_base_legs | 1 | CH-107__002 at StairPost4 | 42 |
| chest_ribs | 1 | CH-201__004 at StairPost4 | 15 |
| chest_ribs | 5 | CH-204-R__002 at StairPost4 and CH-204-L__001 at StairPost2 | 65 and 15 |

## Limits and next steps

1. Review the 13 human resolutions before continuing the first merge. The scratch trials preceded the final automatic-output safeguard.
   An unfamiliar check pattern may leave a generated conflict for a person.
2. Compare jaw and leg contacts with actual mating allowances. Four cart sweeps had no measurable penetration at samples.
   Check stair detours by input. The tests supply progress and probe geometry. Free flight, cross-hall driving and playability remain unproven.
3. Check GitHub's 90 s budget per case. The aggregate ran locally, plus selected separate cases. No GitHub timing or full suite run.

## Questions

Which receiving contacts are intentional beyond the existing ride check's mating allowance?
All contacts still fail. No thresholds or exemptions changed.
