# Task: cables from a coil

**One trial, 2 January 2027.** [LG-511](Cables1-handoff.md) is ready for [play](../../robot-workshop-playtest-checklist.md#knee-crossover-trial-2027-01-02). Hold further conversions until the user has tried it.

Original request. User, 31 December 2026, in their words: "I don't think you should do this right now. It might just have to be a task in the swarm."

## What the user wants

- Every cable is picked up **as a coil**, never as a rigid cable "that you have to put down somewhere".
- To install it, the player **left-clicks the two places it connects to**.
- Between the clicks a **physical cable drapes** from the first place to where the player points. It "trails, extends out as you walk or as you move".
- Why: "the very rigid cables don't really feel very realistic to use".

## Original proposal for the wider rollout

1. **One shared tool, not one per page.** Coil in the hand; click one: that end plugs in; a simulated rope pays out of the coil, lies on floor and parts and follows the aim; click two: the other end plugs in.
2. **At the end the rope settles into the modelled route.** Accepted cable models, clips and clearance checks stay; only the way there is new.
3. The rope is for show: it never blocks the player, crane or hoist, and is never saved piece by piece. A save in between keeps "first end in".
4. The arm's hoses (`scripts/arm_lines.gd`) already swap a coil for the full run when held: the nearest thing to start from.

**Three kinds, in this order:** two plain ends (most leads and looms); two ends with clips between, where each clip is a click on the way; pulled through a bore (neck cable, head cable, finger lead), where the pull stays the movement and only the loose length becomes a coil and rope.

**Where:** hip cylinder hoses, shin disconnects, head loom, booster looms and leads, calf ignition, core leads, seat and pedal leads, eye, range finder and head cables, finger lead, the arm's lines, the core dock's cables. Make the full list first. Lead screws aren't cables.

**Start with one cable as a trial** and let the user play it before the rest is changed. New cable pages (dock pages 32 to 34, cockpit floor and cage) should wait for the tool rather than be built rigid and changed later.

**Check:** long runs, a player who walks out of reach or drops the coil, clicking the ends in either order, two alike cables, the web build, frame rate (the user's own measurement).
