# AL5 · Closed elbow and twin rams

## Done on swarm/arm-elbow2

- 0ab81ace2 adds the five player views for Elbow and Forearm frame. 69477db9a centres two of them on the wrist and moves the bridge view past its bolts. The first hash is in `$SWARM_SCRATCH/AL5/pictures-commit.txt`.
- 3340091e2 is the separate RVE1 fix. Its hash is in `$SWARM_SCRATCH/AL5/elbow-fix-commit.txt`. All six castings left their routes before the fix and stock overlapped. Lifts now pivot around the pickup. The trays separate stock, clamps hold the rails, the jack shows each landing, the lead pair has one name and the return ghost resets. Keep tray order and the high through-metal cue.
- 7ab8eba8a, 5b0bffd50, 5ebd765d3 and 2efc982e5 deliver **Elbow joint** (`./play.command -- --stage=arm_joint`), rows 125–137, 48 parts, 13 pages. Index and bolt, roll and pump, fit links and guides, press both slung axles through hollow pilots, fit washers, drums and nuts. Load both shoes, lower the posts, crank 90° to 70° and back, cap, withdraw the cart and lower to straight.
- 2bfa60d0c and 512258ea4 deliver **Elbow rams** (`./play.command -- --stage=arm_rams`), rows 138–173, 100 parts, 36 pages. Pull and return the piston in the open barrel. Tighten opposite pairs in one run. Build the second ram or swap at the V blocks and fit the two block sockets. Sling both rams and secure all four pins.
- The arm ends straight with both shoes loaded, ports inward and cart parked. The handwheel can exercise both rods dry after the pins. The robot still has its delivery arms. No oil power or hoses yet.
- 29b80aa3d sets the chapter heading, teaches the crank stance and audits the ledger. 9f1a359a5 records [player checks](../../robot-workshop-playtest-checklist.md#al5--elbow-joint). Regenerate from the root with `blender -b -P game/workshop/tools/author_arm_elbow.py`.

## Pictures

- `$SWARM_SCRATCH/AL5/joint.jpg` compares the drawings with the cart, pilots, linked gears, trial and straight arm. Dark links recede against the drums and the supplied castings have deeper recesses than the drawings.
- `$SWARM_SCRATCH/AL5/crank.jpg` follows the turn from beside the wrist. A square view hides the teeth behind the drums. This angle shows both gear rows and the returning flange, though the contact patch is partly hidden.
- `$SWARM_SCRATCH/AL5/rams.jpg` compares the bands, bore, stroke, sling and two pinned poses with the drawings. The piston face is hard to distinguish inside the dark bore. Hoses in the drawing come later.
- Isolated headless game meshes in Blender with flat shading. The crank uses the tested eye and field of view. No native lighting or player judgement.

## Checks and limits

- Headless aimed input passed Elbow 369, Forearm frame 901, joint 270, press 436, bend 246, first ram 439, hand-built repeat 408, swap and pins 272. Included interrupted strokes, cart travel, partial wheel reloads, half-speed links, axle contact and equal rod travel after reload. Most working positions were staged.
- Nine ledger tests, stage contract 13, picker 174, inventory, page, stage and zone rules passed. Design checks passed for 101 tooth phases, 33 elbow poses, 29 ram poses and 30 entry stations.
- **Text review remains red.** The verb list omits “Crimp” in the requested RVE1 goal “Crimp each pair of valve leads.” Kept the wording and checker unchanged. Three existing long error warnings are outside the arm.
- No continuous walk, complete sling or tool clearance proof, engineering certification or web run. Transfers and sling support are approximate. Spanner turns and tapping use gestures. The existing mast shoe wheel stays in place for both strokes. No push.

## Next in order and questions

1. Resolve the RVE1 verb finding. Review the wrist-side view and playtest the weight of the crank and open-bore pull.
2. Resume at whole.csv **174, lines.10, Take-up tracks**. Start straight with both shoes pinned and loaded. Bond both AR-361 track feet. Continue the guides and lines before charging or releasing the shoes.
3. Should the optional dry handwheel remain available after pinning once the next chapter can start? Keep the arm straight for the tracks.
