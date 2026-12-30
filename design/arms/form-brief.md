# Brief: make the arm's armour look like the picture

The user chose `design/arms/images/arm-mix.jpg`, "ARM C+B, great gauntlet, open shoulder". The armour in `design/arms/parts/` fits and works, but the forearm has become an upright box with steps at the bottom, full of slots and hardware. Reshape its outer skin until it is the picture's forearm again. **The picture is judged first, by eye. The checks come second, and all must pass.**

This page is self-contained. Look at `arm-mix.jpg`, then at `design/arms/parts/form-0.jpg`: per view the picture, the arm now, and the arm's outline on the picture. Read `design/arms/parts/shells.py`, `shells.md` and `shells_fit.py`, and from `pauldron.py` only AR-683. Don't open workshop state, AGENTS.md skills or other briefs.

Arm axes in the scripts: x = e, out; y = f, forward; z = −t, t down the arm. Millimetres below. The elbow is at t 3000, the wrist at t 5600.

## What is wrong, in the order the eye sees it

1. **The fold at mid height is the shape.** On the picture the forearm is one big faceted swelling. A level fold runs all round it. Above the fold the faces are upright or open very slightly; below it they close in clearly, in one line, down to the wrist ring. A second fold runs round near the top, and above it all faces lean in to the rim. Today there is neither: they stay upright to t 4910, and then skirt 748 and shutters 750 and 752 step in outside the picture's line, by about 100. Skirt and shutters must disappear into the closing lower half. They still slide, under the leaves.
2. **Calm leaves.** Large flat faces with clean folds, thick edges, about four visible bolts a leaf and one small red mark low on the outer side. Today long slots, latches on the seam bevel, rows of heads and a square window in the spine cut them up. Put these under the skin or behind a flush cover with one bolt.
3. **The ochre ring at the wrist is missing.** It sits at the lower edge of the armour, above the black gaiter: about 50 high.
4. **Guard and brow.** The cheeks sweep up in one line from the intake, past the drums, to the brow, and meet the shield in a broad slanted facet. See ELBOW and SIDE. Today they stop low and meet it at a bare corner. The brow is a thick folded ochre cap over the top edge, with slanted ends. Today it is a strip 20 thick.
5. **Intake.** The ochre frame is about 100 wide, bevelled, and as deep as it looks. Today it is 60 wide and flat. The frame grows inwards: outside it stays ±480, t 3720 to 4700, and the opening becomes about ±380, t 3820 to 4600. The louvres stand close behind it and are wide enough that nobody looks past them into the arm.
6. **Upper arm.** 723 and 724 leave open notches at the four corners, above and below the upright faces. Close them with folded corners. From the side the block is half as deep as the picture's: take the cheeks back beside the rams as far as they allow. The rear stays open.
7. **Pauldron, only if all this is done.** The ochre strips 683 fold over the top and the slope, about 450 wide on the picture's SIDE, instead of standing on edge. Same screws, same seats. Nothing else in `pauldron.py` changes.

## Faces stay plain

**Nothing is pressed in or raised that the picture doesn't show.** The models get their life from folds, thick edges and light. So draw every outward face of these as one flat plane from fold to fold, without fields, pockets, ribs, steps or slots: front shield 723, cheeks 724, spine 729, shield 730, brow 731, guard cheeks 732 and 733, leaves 735 and 736, skirt 748, shutters 750 and 752, brow strip 683, and every lid, cover and ring you add. Intake frame 739 has one slanted facet round the opening and one round the outside, nothing else.

## The picture's outline, measured

The picture was painted over blocks of this size, so the outline can be met, within about 30. Eight-sided sections, corners cut off at 45°:

| t | e inner, outer | f rear, front | corner cut |
| ---: | --- | --- | ---: |
| rim, 3720 in front, 3265 behind | −720, 840 | −780, 640 | 200 |
| 3900 to 4600 | −925, 1075 | −925, 925 | 340 |
| 4750 | −884, 1021 | −889, 894 | 325 |
| 4910 | −840, 964 | −850, 860 | 309 |
| 5060 | −799, 910 | −814, 829 | 294 |
| 5200 | −760, 860 | −780, 800 | 280 |
| 5310 | −664, 723 | −684, 718 | 239 |
| 5360 | −620, 660 | −640, 680 | 220 |

**The folds are at t 4600 and t 3900, level all round.** The rim above is tilted: high behind, where the guard laps it, low in front. Its blocks are `gauntlet` in `images/ar1_guides.py`. Up to 40 outside the table at the lower fold is fine if the bend at 140° still clears.

## Room inside, measured

Nearly everything inside is much slimmer than the armour, so it can move in. Reach of all that is fixed inside, from the middle line:

| t | e− | e+ | f− | f+ | corner e+f+ | corner e−f+ | corners f− (e−, e+) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 3800 to 4200 | 445 | 930 | 418 | 548 | 817 | 532 | 389, 907 |
| 4200 to 4500 | 627 | 930 | 613 | 471 | 793 | 627 | 622, 907 |
| 4500 to 4620 | 180 | 930 | 551 | 195 | 703 | 180 | 424, 907 |
| 4620 to 5300 | 180 | 538 | 538 | 224 | 430 | 180 | 415, 430 |

The hinge feet stand at f −840, e ±513 to 642, t 3880 to 4080 and 4480 to 4680. Oil tank 447 is what reaches e 930, and the shutters pass below it. From its place at rest the skirt sweeps 580 up, shutter 750 390, apron 752 200.

Cuff 746 stays as it is: radius 580 to 610, t 5300 to 5500, with ears to e ±654, |f| 77, t 5318 to 5474, and tie-pin bores at e 0, t 5380 to 5420, front and rear. The skirt's flange, radius 655, sits at t 5314 to 5377. Flange and ears may stand 35 outside the table.

## Ways that should work

Use them, or better ones.

- **Nested cones.** Plates that lean in towards the wrist can slide up into one another freely, because the room grows on the way up. With skirt, shutters, apron and leaves leaning at the same angle, thinner and close together, each step is one plate's edge: a fine lap line. By hand this comes out with covering edges thinned to about 15 and gaps of 3:
  - skirt, outside at t 4910: front 842, rear 832, inner side 822; the rear then clears the hinge feet by 8. Its top edge sweeps t 4910 to 4330, so leaf, tracks and latches stay outside these there;
  - apron 752: e 946 at t 4910, 893 at 5106. Shutter 750: e 875 at 5106, about 727 at 5307.
- **Slots off the face.** The shutters' buttons need a slot parallel to the travel. Put it in a return along the plate's side edge (a face at right angles to f) instead of the leaning outer face.
- **Tracks under the skin.** The skirt's eight shoes run in slots right through 729 and 735. At t 4865 the slope leaves no depth for a covered slot. Move the shoes up to about t 4600 and 4700, on tabs of the skirt at e ±310, so the slots run from t 4020. Then the wide part of a slot can end below an outer skin at least 15 thick, open only where the shoes go in. Shoes, screws, springs, pins and glands may move together.
- **Latches.** Sink them in the seam bevel under one flush lid that the player swings or slides open to run them, held by one bolt. Lid and hinge are real pieces. Case, crosshead and lid need about 148 of depth, and there is less than that below t 4330. So put all four above it, about t 3875 to 4270 at a pitch of 132, or make 742 to 745 flatter. A hook can hold the seam's lower end.
- **The lower hinge** pokes out of the inner rear corner, by 47 to 71. It may move up its own line to t 4480; 734, 737 and 738 keep their drawings. That corner may stand up to 50 outside the table.
- **Rows of heads** that hold things from outside may sit in the folds, under the brow, or under the lap of the next plate. A head that stays is a single clear bolt near a corner.
- **The spine's window** (t 3890 to 4220) lets the heel support out during the build. Close it afterwards with a flush cover.
- **The ochre ring** can be two halves under the skirt's flange, radius about 612 to 640, t 5425 to 5475, below the tie-pin bores, held by tabs to the skirt's six radial screws or by screws of their own. Ochre caps over the cuff's two ears let it read unbroken from SIDE.

## What must not change

- Bone, elbow, rams, wrist, cuff 746, gaiter 747, cooler, tray, hooks and hatches. In `shells.py`: 721, 722, 725 to 728, 734, 737, 738, the hinge line, and, but for what "Ways that should work" allows, every hole, seat and hinge where one of these meets the armour.
- **The order of building.** Same pages, same order, same numbers of the pages: `whole.py` calls them by number. A new piece goes on an existing page, or on a page after 58 with a control unlike its neighbours'. Part numbers stay. New ones from AR-758 on.
- **How it works:** leaves that swing on the rear pins with the 16° mast stop, four sliding latches run in one stroke, the cuff's 580 with pick-ups at 190 and 380, four pins at two stops. With the cuff drawn back nothing hangs below t 4920, and the hand bends 45° each way. The elbow bends 140°.
- Real plates, real walls, real screws with thread to hold in, and the player's hand and driver reach every one. Nothing merged, nothing bundled. Plates 15 to 60 thick.
- **Finished models:** AR-723, 724, 729 to 733, 735, 736, 739, 740, 746, 747, 748, 750, 752 and 683 are modelled already. A number whose drawing you don't touch stays finished, so leave alone what already matches the picture.

## Checks

Run with `python3 -B`, in `design/arms/parts/`:

- `shells.py`, then `armour_fit.py`; `pauldron.py` if 683 changed; `lines_fit.py` and `lines_wrist.py`, which load these shells too; `whole.py --write` at the end for the lists. This Mac is busy: allow 5 to 10 minutes for each. The slow `whole_fit.py` is run for you afterwards. While you work, `shells.py only AR-735 AR-748` is quick, and never a pass.
- Never loosen a check. Where one counts pieces, names a page's parts or has a measure of the old skin in it (`shells_fit.py`, `armour_fit.py`), bring that number up to date and list the change. The same goes for the page range `shells.55-58`, the totals and the last printed line in `whole.py`. Every solid, screw, slide and swing stays checked. New lids and covers get their own movement in `shells_fit.py`.
- If 683 changes, take its row out of `MODEL` in `pauldron.py`: it holds the old model's weight and size. Take `(683,2)` out of `boards` too.

## How

Work by eye, in rounds. `python3 -B design/arms/parts/form_look.py OUT.jpg quick` draws all five views next to the picture without Blender. `view hero,front` draws some of them and `bend 140` bends the elbow. Take the shape first: get hero, front, side and back right with plain solids, and only then fit slides, lids and screws. At least four rounds. You are not finished while a plate's edge steps more than 20 from its neighbour, a face is upright below t 4600 or above t 3900, or a latch, slot or row of heads shows in HERO, FRONT, SIDE or BACK. If a rule on this page keeps the shape from the picture, choose the smallest exception, and list it with its size.

Leave `form-compare.jpg` (`form_look.py` without `quick`), new `shells-apart.jpg` and `shells-together.jpg` (`shells.py draw`), the CSV files, and `shells.md` and the totals in `whole.md` brought up to date where pieces, pages or measures changed.

## Limits

Change only `design/arms/parts/`: `shells.py`, `shells.md`, `shells.csv`, `shells-*.jpg`, `shells_fit.py`, `armour_fit.py`, `pauldron.py`, `pauldron.csv`, `pauldron-*.jpg`, `whole.py`, `whole.md`, `whole.csv`, `whole-stock.csv`, `form-compare*.jpg`, `form-notes.md`. No commit, push or branch, no Godot, no models. No names, home paths or personal details in files.

End with `form-notes.md`, at most 60 lines: what changed, **a table of every part number whose drawing changed and what changed on it,** for every ivory and ochre piece the outward faces that stay plain with the side each one faces (+X, −Y ...), new numbers, every check line you touched, what still differs from the picture and why, and each check's result.
