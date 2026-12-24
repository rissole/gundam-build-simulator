# CH2: the chest frame and the cockpit are built, not delivered

**Owner:** Build Sequence lead, as rig designer. **Branch:** `swarm/CH1`, its worktree, after CH1's fixes are committed. Documents, drawings and check scripts only.

**User, 2026-12-25:** "Chest build 1A, 2A. make sure the chest frame and cockpit are constructed though - too boring if those are one piece. wasnt clear from the images if they are prefab
pieces or built."

**Settled:** the lift that sinks into the floor, riding the cockpit in, the pit, the second row of front ropes, and the order from the shoulder sockets on. As drawn, the bare frame starts on the lift as one piece and the
cockpit arrives as a finished box; both change here.

**Goal:** the player builds the frame and the cockpit from big, satisfying parts, and the page shows plainly what is built from what.

1. **The frame,** from an empty lift: which real members the player joins (waist base, spine, ribs, shoulder beam, front rail, neck mount, deck and track, lifting posts, backpack rails: take them from
   `chest-and-cockpit.md`), 6 to 10 steps. The growing skeleton should be a sight in itself. Let the lift do real work in it: raise and lower the frame so each level comes to the player, instead of ladders.
2. **The cockpit,** from its floor pan up: wheels and floor, cage or shell, seat, sticks, pedals, screens, inner door, 5 to 8 steps, standing on its track beside the lift or on the workbench, whichever makes the better
   build. It should feel like making the place you will sit in, and end in the ride.
3. **How parts join.** Not twenty more bolts. Mix it: tongues that drop into sockets, pins, a clamp that snaps, a quarter turn, a weight that settles. No control many times in a row; a change of direction usually needs a new
   input; new controls are welcome; know the tool library (`rig-redesign/controls.md`, "Start here").
4. **One table for the whole chest:** steps, controls, parts, loose bolts, minutes. If it passes about 35 minutes, say what to trim: fewer, bigger parts before fewer kinds of joint. Say where the frame and the cockpit can be built in
   either order, so nobody has to wait.
5. **What stops each mistake,** by the rule used on the core: each step lists what it waits for, a refusal names the first thing the player can do now, and the script walks every reachable state.
6. **Prefab list:** every piece that still arrives ready-made, with its reason. Keep it short and small.
7. **Pictures:** the frame growing, the cockpit growing, each part named, with loose parts drawn apart from what they join. Same style as CH1's.
8. **Limits for others:** Workshop (storage by kind, long members, stands, crane trips), Modelling, Look (nothing the user approved may change on the outside).

At most one real choice for the user. **Finish:** commit, don't push, a fresh `swarm-reviewer`, fix what it finds, report in at most 25 lines. Under 200k tokens.
