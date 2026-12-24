# BP3: the boosters from a single nut and bolt

**Owner:** Build Sequence lead. **Branch:** `swarm/BP1`, its worktree, after BP2's review fixes are committed. Documents, drawings and check scripts only.

**User, 2026-12-25:** "engines and jets should be subassemblies [...] the pitch actuator is a good example. we need high high detail in the build sequence." Standard: [build detail](../../build-detail.md).

**Settled:** look A (tall boosters), the order on the robot, the boosters that wheel shut round the player, the drop beam, and the fit. In BP2 the engines, frame, fans, wheel drive, beam, clamp bands and tops arrive finished: that changes.

**Goal:** split the backpack into sub-assemblies, fix their interfaces, give each to a `swarm-subassembly-builder` (up to four at once), then join them into one build.

- **The main engine** (built twice): the star. A believable rocket or jet engine built inside out: turbopump or fan, shafts and bearings, chamber, injector, fuel lines, igniter, gimbal, actuators, and a bell whose rings or tubes the player assembles.
- **The hinge frame:** spine, cross pieces, posts and bearings, swing arms, and the worm drive behind the hand wheel, as real gears.
- **The drop beam** with its springs, guides and two catches. **The clamp band** with its links and handle.
- **The tops:** intake fan with blades and hub, ducts, frames, noses. **Armour latches,** fins, core covers, the middle back cover, power lines.

The second booster repeats the first: say how it goes faster or differs. Keep an eye on crane loads and the merged weight, and where each is built (workbench, rig, robot). Then one table: pages, pieces, part numbers, joints, controls, minutes as a
fact, and the prefab list. Pictures as BP2's, plus each sub-assembly pulled apart with names. The refusals walk still covers every state on the robot; a sub-assembly's own order may be simpler.

At most one new choice for the user. **Finish:** commit, don't push, one fresh `swarm-reviewer` for the lot, report in at most 25 lines. Under 200k tokens; hand off rather than thin the detail.
