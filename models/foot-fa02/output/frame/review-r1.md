# FA-02 rear frame and cradle: independent review, round 1

2026-12-21. A fresh reviewer who did not see the brief, notes, source or logs.

**Scope:** the 59 objects of Astra run 07a (commit 33a080b):

- FA-100-A/B rear rails, FA-101 rear crossmember, FA-102 front crossmember with fixed hinge lugs;
- FA-103-L cradle;
- 4 × FA-107-A and 2 × FA-107-B nut plates;
- 12 × H-12030 keepers and 12 × H-36140 joint bolts, with their washers.

It is judged as structure the player builds frame-up from bare rails (build steps F01–F13, C01–C03). The LG-01 forefoot, ankle and actuators are stand-ins and are not scored. The accepted FA-02 armour is context.

**Evidence:** I rendered my own views from `snapshot.blend` (headless EEVEE, square pixels). They are the `r_*.png` files beside this review in `/private/tmp/claude-501/s/291210374913/scratchpad/reviews/foot-07a/`:

- frame alone;
- frame with the stand-ins;
- plate stage;
- full armour;
- close-ups of the joints, nut plates, cheeks and rail heads.

I also measured in Blender: the joint stacks, part envelopes against `dimensions.md`, the rail jaw zones, member sections (by raycast), frame-to-shell clearances and the pitch-clevis seat. I read `round-1/*.png`, `triangles.csv` and the GLB header. I did not re-run the run's 59/59 removal check.

**References:**

- the FA-02 structure sheet (`fa02-structure.jpg`);
- `build-design.md` and `build-steps.csv`;
- `foot-components.csv`;
- the FA-02 tables in `dimensions.md`, including the 2026-12-21 note;
- the kit README.

## Scores

| Part breakup (player) | Frame engineering | Kit finish | Match to structure sheet | Reads armour on/off | Game-asset quality |
| :-: | :-: | :-: | :-: | :-: | :-: |
| **4** | **3** | **3** | **4** | **4** | **4** |

**Verdict: fixes first.** The rails, crossmembers, nut plates and joint stacks are good. They are exact to the tables, they bolt the way the build steps say, and they read like the sheet. Two things hold the frame back:

- **The cradle's secondary members are toy-thin.** These are the guard receiver posts, the backbones and the ties.
- **The fasteners are painted frame colour.** That hides the hardware the player is meant to handle.

There is also one seat conflict at the pitch clevis to resolve or record.

## 1. Part breakup a player can tell apart: 4

- **Count and IDs.** Every part carries its correct part ID in glTF extras (FA-100-A/B, FA-103-L, FA-107-A/B), plus a withdrawal vector. The count matches the components CSV.
- **Distinct silhouettes.**
  - The rails are long box sections with a visible inward ledge and a tall rear head block.
  - FA-101 is a plain box. FA-102 has three lightening bores and two lug eyes.
  - The cradle is two A-braced cheek towers on four feet.
  - FA-107-A (200 long, 110 pitch) and FA-107-B (310 long, 220 pitch) differ at a glance.
  - The M12 keepers are tiny next to the M36 joint bolts.
- **Below 5:**
  - **Rails.** FA-100-A and -B are exact mirrors, told apart only by which side the ledge is on. That is by design, so it is fine.
  - **Hardware colour.** All hardware shares the frame colour (§3), so bolts disappear against the parts they hold.

## 2. Frame engineering: 3

**Credible**

- **Joint stacks are exact.**
  - The rear and front crossmembers and the cradle feet sit on the ledges at X±395.
  - The M36 × 140 axes are on the tabled Y positions: −615/−505, 1065/1175, ±110.
  - Washer on the land top at Z430. The shank passes through land, ledge and the 54 mm nut plate, ending flush with the plate underside at Z296.
  - The nut plates sit under the ledges at (±395, −560 / 1120 / 0), each with two M12 keepers in its ears, visible from below (`r_frame_under.png`, `r_nutplate_under.png`).
- **Rails.** The box section has the inward ledge and the carrier bolt bores at X±560. Both jaw zones (Z240–440 at Y−300 ±100 and Y1000 ±100) are clear of any feature on the outer faces.
- **FA-102.** The fixed lugs are exactly X460–580 and reach Y1420. The forefoot stop seat is on the inner side (`r_joint_front.png`).
- **Cradle cheeks.** Bored, chunky, A-braced down to the four M36 feet, and the pitch stops seat on them (`r_cheek.png`). This is the right load path for the ankle.
- **Crossmember undersides** are relieved to Z225. They clear the carrier by 25 mm, matching the run's claim.

**The difference**

- **Guard receiver posts are flat bars.** The four posts that carry the guards' upper bolts (Z1450) are about **11 × 78 mm** flat bars, around 800 mm tall, with no bracing (`r_cheek.png`, `cradle.jpg`). On an 18 m machine they read as wire. Each one cantilevers a 1.4 m² armour panel.
- **Backbones are bars too.** The backbones at X±650 / Z580 are about **50 × 46 mm** bars, 1.44 m long, and the cross-ties are similar. The rails are 180 × 240. The posts, backbones and ties make the cradle read as scaffolding round two good cheeks. The structure sheet shows a compact cradle with heavy members throughout.
- **Pitch clevis seat.** The spec puts the cradle pitch eye at (−540, 800, 480), which is only 40 mm above the FA-100-A top (Z440) and right over it. The stand-in FA-220-A now sits about 40 mm into the rail. The cradle's outer outrigger stops 23.5 mm short of it and offers no seat. That contradicts build step D01 ("pitch cradle clevis on the outer outrigger") and `dimensions.md` ("integral outer truss reaches the fixed pitch eye"). It needs either:
  - a hanging (inverted) clevis, bolted to an outrigger pad above the eye; or
  - a recorded table change for the actuator run.
- **Rail heads exceed the table.** The rear head blocks reach Y−858 (table −785) and Z534 (rail top 440). I read them as the jaw end stop that F01 mentions, and they clear the heel cover. They are not in the table, though.

## 3. Kit finish: 3

- **Correct:** K.Frame with COLOR_0 and TEXCOORD_0 throughout, plus the kit wear masks.
- **Fasteners in frame colour.** All the fasteners (H-36140, H-12030, W-36, W-12) are K.Frame. The accepted shells put their hardware in K.Steel (S-12050, H-24070, H-24120, W-12, W-24). The frame is the stage where the player handles the most bolts, and here they vanish (`r_joint_rear.png`, `r_frame_top.png`).
- **Heavy edge wear on thin members.** The edge-wear chips on the posts and backbones show as dense dashed white flecks. On new parts that reads as damage (`r_cheek.png`).

## 4. Match to the FA-02 structure sheet: 4

What matches:

- box rails with side bores;
- a plain rear crossmember;
- a front crossmember with lugs and big bores;
- triangular bored cheeks.

These match the sheet's FA-100/101/102/103 (`fa02-structure.jpg` against `r_frame_q_fo.png`). The tall posts and thin backbones are not in the sheet; they come from the guard bolt sites. The outrigger is a thin truss where the sheet shows a solid bracket.

## 5. Reads with the armour on and off: 4

- **Armour off:** clear and legible (`r_frame_q_fo.png`), with the stand-ins in place (`r_ctx_q_fo.png`).
- **Plate stage:** the cheeks and posts rise through the plate's rear notch, which shows the next step (`r_plate_on_q.png`).
- **Full armour:** everything is hidden except one guard post, which shows as a black stick through the guard's open front edge (`r_arm_q_fo.png`). A stiffer, wider post (fix 1) would read as a deliberate bracket instead.
- **Contacts:** mounting faces only. The rails sit on the carrier, the cradle and FA-102 receivers touch the plate, and the guard lands seat about 2 mm into the posts. Other frame-to-shell gaps are at least 25 mm.

## 6. Game-asset quality: 4

- **Budget:** 59 nodes, 11 meshes (nut plates and hardware instanced), 66,998 triangles. The cradle is 19.4k, FA-102 11.2k, each rail 8.1k.
- **Metadata:** clean, with part IDs, finish, merge group, motion group and withdrawal vector.
- **Below 5:** the single-material issue in §3.

## Fix list for round 2, at most 6 lines

1. Guard receiver posts: replace the 11 × 78 mm flat bars with box or channel posts of at least 100 × 150, each braced by a gusset or diagonal to the cheek or backbone. Keep the guard bolt sites and the 16 mm plate clearance.
2. Cradle backbones and ties: upsize the 50 × 46 mm backbones and the cross-ties to frame scale (box of at least 120 × 120, chamfered). They carry the guards and the plate receivers.
3. Pitch clevis seat: the eye at (−540, 800, 480) is 40 mm above the FA-100-A top. Give the outer outrigger a pad above the eye for a hanging clevis that clears the rail, or record the conflict in `dimensions.md` for the actuator run.
4. Fasteners: set H-36140, H-12030, W-36 and W-12 to K.Steel, matching the shells' hardware, so the player can see what they bolt.
5. Edge wear: lower the chip density on the thin cradle members, where the dashed white flecks read as damage.
6. Rails: record the rear head blocks (to Y−858, Z534) as the jaw end stop in `dimensions.md`, or trim them to the table.
