# Look review of the chest models, 2026-12-26

Independent, of `8d4f2d8c`, from the sheets in `models/chest/output/`. Must-fix: 104, with 101, 102, 212 and 227 in one Astra run in place of `chest_flat_beams`, which doesn't land. The rest is for the next run that touches the part. Deleted when the list is worked off.

# Chest models: independent look check, 2026-12-26

Commit `8d4f2d8c`, worktree M3. 26 sheets in `models/chest/output/`, each looked at once at 1500 px; the pictures are about 264 px a part.
Measured against `design/torso/images/ch01-armour.jpg`, `design/torso/chest/parts/finished-back.jpg`, `models/leg-3d03/output/cradle.jpg` and the form rules in `model-briefs/README.md`.

**Verdict: land after fixes.** One must-fix, in one scripted group that has to be run again anyway. The other 25 sheets can land.

## Must-fix

| Part | Sheet | Wrong | Cure |
| --- | --- | --- | --- |
| 104 Keel | chest_flat_beams, row 1 third | A 940 mm bar with ten equal windows in a row down each side and a waffle of equal cells below. It is the same fault that sends 227 back, and brief 23 forbids it: "never a row of equal little frames" | Two or three long windows a side of unlike length, solid metal at the dovetails and the crossing; below, one rib down the middle with a few cross ribs where the deck lands |

This is a judgement on the user's stated dislike, not on a broken mesh.

## Sheet by sheet

| Sheet | Verdict | Should-fix, by part |
| --- | --- | --- |
| chest_base_mounts | good | 310 Flag sleeve is a bare red box tube: a finger recess or a lip at its mouth. 118 Track arm: four upright pockets side by side; join two |
| chest_beams | should-fix | 221 Beam channel: seven shallow fields in a row along 3 m, reads as a box with drawn frames; three long fields and real stiffeners standing out. 202 Header half, 206 Front rib post, 111 Leg post, 231 Rail channel: fields read as scribed outlines and the welds and doublers of the brief can't be seen; stand the doublers and beads proud, deepen the largest field. 251 Front rail half is good |
| chest_belly | good | 951-A, B, C Belly skins: three alike, very faint pressings, thin edge; the approved picture has a thick plate with a heavy broken edge. Turn the edge over deeper, drop the short dashes. 977-A Panel skin: nine small dashes in three equal bays; fewer, longer beads |
| chest_belly_catch | good | 970-B Spring drum: its bronze looks like wood grain. 978-B Upper cover skin: rows of short dashes, as 977-A |
| chest_brackets | good | 834 C-bridge: four equal square pockets on the back of its middle block; one pocket with a cross rib instead |
| chest_cockpit | should-fix | 511 Hinge seat: a plain bar with 3 mm grooves on three sides of each screw, decoration with no reason; step the lands up or cut the middle back. 477 Hatch latch: smooth lever without a grip face. 579 Door step pad: reads as a blank dark strip; a clear tread. 571, 575, 577 pads: flat fronts beside the well padded seat |
| chest_core_frame | good | 335 Side skin and 333 Sill skin: hairlines that read as pencil marks, the same cure as the known back armour. 345 Sill corner is good |
| chest_dock | good | 199-C Plug collar: its flats end in a zigzag, which the README names as sent back before; end each flat in a straight shoulder or a groove |
| chest_door_screens | good | 623 Pad: four flat squares, no stitch or bulge; use the seat's cushion. 621 Latch cover: bare inside. 653 Corner key: thin scribed slots |
| chest_fan | good | Coils and stator are what the user means by real machine parts. 879-A Fan arm: the wear in its slot is a white smear |
| chest_flat_beams | **must-fix (104)** | 101: a row of about 17 equal small windows along its rear edge; group them. 102: grid of equal cells below. 203 Lower rib channel is good. 212 and 227 known |
| chest_flat_lift | should-fix | All five are blocks with one round-cornered pocket a side, the plainest sheet beside chest_base_mounts. 114 Rib tenon and 119 Front spacer most: a waist or cut-back corners. Small, few, soon covered |
| chest_front | good | 914 Upper face plate and 913 Lower face plate: the arm round the intake is bare outside while the main field is framed; carry the field round. Edges are thin for "heavy facets with strong broken edges": 8 to 10 mm on the outer edges |
| chest_front_fittings | good | 918-A Cam: a plain round shank; a flat or a groove for its keeper, if the design has one |
| chest_hatch | good | 895-A Back plate: fourteen equal little pressings in two columns; three long beads. 893-B Handle bar, 881-A and the 892 skins are good |
| chest_intake | good | 981 to 984 Ochre frame: a thin double line on the broad face; one bevelled step would match the approved frame better. 859 Catch nose: plain turned plug, acceptable |
| chest_neck_box | should-fix | 351 Long web, 352 Cross web, 367 Side plate, 364 Front plate, 365 Rear plate: the truss reads as scratched lines on sheet, not ribs. Deeper pockets, or ribs standing out, with bosses at the bolts. 363 and 354: a few stray lines at one end only. 361 Foot is good. 374 Earth strap: a flat bar; a woven strap with pressed ends |
| chest_plates_01 | good | 105 Flange floor, 136 and 137 strips: plain but right for a deck. 129, 134 planks: the same three grooves; fine as treads. 125 and 116 are plain outside, soon hidden |
| chest_sealed_a | good | 465 Drive box: bare on three sides, a plain box with fins; a seam, feet or a cover plate. 198-B and 542: blank bright discs. 584 Window socket: blank back |
| chest_sealed_b | good | 885-A Opener motor and 638 Gas valve carry the family. 776 Button switch is the plainest: a green box |
| chest_seat | good | 735 Back pad and 736 Headrest pad: flat backs, hidden. 744 and 748 are good |
| chest_shoulder | good | 841 Ring half: hooked line grooves on its face, as 511. 822 Crown button: large bare copper disc |
| chest_skeleton_neck | good | none worth a run |
| chest_sticks_pedals | good | 751 and 752 cheeks: scattered L-shaped pocket edges; one pocket round the bearing instead |
| chest_top_backs | good | 943 Catch: a bare bronze block. 932 to 994 collar is very good. Back armour grooves known |
| chest_wheels | good | 420 Rubber star: a blank red lump on both faces. 423 Brake plate and 436 Wheel cap: the outline shows its corners; the README asks for 24 sides or more |

## Across the sheets

1. **The beams don't match their joints.** 202, 206, 221 and 231 bolt onto 204 to 214, which have deep pockets, bosses and diagonal ribs. The beams have shallow outlines. One skeleton, two levels of detail.
2. **Two languages for a pocket.** Good sheets have pockets with a floor you can see. Neck box, core-frame skins, belly skins and 511 have lines. Lines read as decoration.
3. **Bronze grain** runs like wood on wide flat faces (970-B, 943, 478, 585). One change in the material cures all.
4. **Ochre** is for what a hand works, but 533 Fan rotor, 535 Air grille and 864 Link bar wear it too, and 876 Magnet drum is red like a release handle. That is the design's finish, not the modeller's; settle it once in the kit.
5. Steel, ivory, leather, motor green and the wear are one family throughout, and match the leg cradle.

## Patterns for later runs

1. `chest_skeleton_neck`: castings and machined blocks.
2. `chest_wheels`: turned and cast hand-size parts.
3. `chest_dock`: curved frames and rings.
4. `chest_sealed_a` / `chest_sealed_b`: sealed things; `chest_sticks_pedals` for cockpit parts.

## Not looked at

- The models themselves: no Blender or Godot, so no closer look than about 264 px a part, no mesh, scale or fit check, nothing seen assembled, lit or in the game.
- Mirrored left parts, and `chest_filter`, `chest_opener`, `chest_plates_02` and later, which have no finished sheet at this commit.
- Known items were not judged again: 212, 227, 978-B's taper, back armour grooves, 888, 896, 920.
- The sheets carry no numbers: names come from the design's part order, and in the two flat sheets from the listed sizes.
