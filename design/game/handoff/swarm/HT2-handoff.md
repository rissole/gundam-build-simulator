# HT2 · Chest hatch

## Done

- The branch had the HT2 packet over the intake fix, with no hatch checkpoint. I reviewed the older scratch drafts and left the intakes alone.
- 860f5b636 and 0f04928c2 moved the accepted stock through Seal and red knob into play. The new cards use the existing bays in aisles 3 and 4.
- One commit per page. Catch 0f04928c2–9f8f4c6f3, opener 2867d4b2b–056f5718f, frame 8db9b9267–33d4021be, mechanisms 04dfba2f7–7e43808ce.
- 674f04126 sets the crane stops from the measured faces. 2bea1f512 exercises the last page from the sill end.
- e5c44b2f4 gives the first wedge its own tap. The seal's four narrow solids and closer grip cleared a snag warning in the repeated input case.
- 6dcc143b4 records the views and checklist. a2d9a1c52 adds the after-completion reload assertions for GitHub.
- Four stages, 25 pages, 162 pieces. The finished hatch lies face down on the cleared neck trestles at support:hatch_back. Both bench builds stay mounted.
- The four-degree rake in the draft ran the wrong way. Two temporary bearers bridge the trestles for the loose ribs. The plate bands stay through the roll until the rear bolts hold.
- The two springs use 1115 mm free and 924 mm wound. Both compress in one drag. One loom fits as a pocket item. The motor test uses a direct drag with no separate test lead.
- The [playtest checklist](../../robot-workshop-playtest-checklist.md) has the new text and open questions by stage. Camera positions are in game/workshop/tools/look_places.json.

## Pictures and checks

- $SWARM_SCRATCH/HT2/look.jpg compares both design pictures with Blender views of the exported parts, wound springs and trestles. Kit colours approximate the game shader.
- The bar recesses, dark roller and hooks read clearly. The accepted raised patches on the face and back compete with the seams. The reference has much cleaner broad planes. I kept the accepted meshes.
- Passed the chest stock placement case and startup smoke. Input passed for the first shaft page, motor and ring, and the final knob. The motor test caught the reversed bench orientation before it passed.
- Pinion and Seal and red knob cue walks passed including two objective reloads each. The first pinion command stopped before five minutes and the retry reused its setup. The runner warned above the routine budget.
- These checks do not cover a full player route, the crane roll under live input, all shelf approaches, every intermediate control, the save after the last pull, or actual in-game appearance.
- No player feedback yet. No changes to limits, the accepted models or the user's save.

## Next

1. Run the single line in $SWARM_SCRATCH/HT2/ask.txt on GitHub. Keep the sequence check with the merge batch. Check the first wedge, landing clearance and the bars from below in play.
2. Keep chest and power core ahead of the head. Wait for an upright chest, the sloping rim, four lug plates with both pin bores, right inner lug threads, two sill strikers, left socket and clear roller sweep. See [hatch interfaces](../../../torso/chest/parts/hatch.md).
3. The fixed gear uses four M8 screws. Hang the hatch by the upper bar, turn it level and keep the hook loaded through both hinge pins, rings and plug.
4. Pin both pairs of swan necks and fit the rings. Lower the hook a hand's width with the strap still attached. Release only after the links hold. Pull it shut through both teeth with the opening clear. The lamp needs chest power.
5. Those four pages and 14 pieces remain in reserve. Use the design linkage through 94 degrees and shorten the springs to 870 mm shut.

## Questions

- Should the raised faces in the accepted meshes stay at the next appearance review?
- Is one pull for both spring stacks enough, or should each side take its own winding action?
