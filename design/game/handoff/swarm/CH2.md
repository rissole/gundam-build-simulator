# CH2: the chest frame and the cockpit are built, not delivered

**Owner:** Build Sequence lead, as rig designer. **Branch:** `swarm/CH1`, its worktree, after CH1's fixes are committed. Documents, drawings and check scripts only.

**User, 2026-12-25:** "Chest build 1A, 2A. make sure the chest frame and cockpit are constructed though - too boring if those are one piece. wasnt clear from the images if they are prefab
pieces or built."

**Settled:** the lift that sinks into the floor, riding the cockpit in, the pit, the second row of front ropes, and the order from the shoulder sockets on. As drawn, the bare frame starts on the lift as one piece and the
cockpit arrives as a finished box; both change here.

**User, later the same day:** "remember the whole point of this game is building a mecha from a single nut and bolt where possible. engines and jets should be subassemblies. [...] the pitch actuator is a good example. we need
high high detail in the build sequence. update it and authorise it to create more builders for subassemblies." The standard is [build detail](../../build-detail.md); it replaces every wish for few parts or a short build.

**Goal:** the chest from single pieces up, and a page that shows plainly what is built from what.

1. **Split it first.** Name every sub-assembly in the chest and fix its interfaces, then give each to a `swarm-subassembly-builder` (up to four at once). At least: the frame's members and joints; the cockpit's floor and running gear; its
   cage, inner door and door latch; the pilot's seat; the two sticks with their linkages; pedals; the screens and their mounts; the sternum hatch with hinge and catch; the shoulder sockets with whatever turns or locks in them; the intakes with
   what sits behind the grilles; the neck mount; the sliding belly plates' rails. Add what is missing, and drop none silently.
2. **The frame** grows from an empty lift: take its members from `chest-and-cockpit.md`. The skeleton should be a sight in itself, and the lift does real work, raising and lowering it so each level comes to the player.
3. **The cockpit** is built from its floor up, beside the lift or on the workbench, whichever makes the better build. It should feel like making the place you will sit in, and end in the ride.
4. **One table for the whole chest:** pages, pieces, part numbers, controls, joints, where it is built, minutes as a fact. Say what can be done in any order, and where carries, tests and lifts break up long bench work.
5. **What stops each mistake,** by the rule used on the core: each step lists what it waits for, a refusal names the first thing the player can do now, and the script walks every reachable state.
6. **Prefab list:** every piece that still arrives ready-made, with its reason: nothing larger than a fist.
7. **Pictures:** the frame growing, the cockpit growing, each part named, with loose parts drawn apart from what they join. Same style as CH1's.
8. **Limits for others:** Workshop (storage by kind, long members, stands, crane trips), Modelling, Look (nothing the user approved may change on the outside).

If it is too much for one agent, do the split, the frame and the cockpit first and hand off the rest. At most one real choice for the user. **Finish:** commit, don't push, a fresh `swarm-reviewer`, fix what it finds, report in at most 25 lines. Under 200k tokens.
