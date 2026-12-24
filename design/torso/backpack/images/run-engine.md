# Image run: backpack C, ONE BIG ENGINE

Make one sheet with the built-in `image_gen` tool, then stop. This file is the whole brief: read no other project
documents or skills except the imagegen skill. No CLI or API-key fallback, no network, no git, no other
agents. Run from the repository root. Write only in `design/torso/backpack/images/`.

**Output:** `design/torso/backpack/images/backpack-engine.jpg`, 1536×1024.

## Input images, attached in this order

1. `design/torso/backpack/images/guide-engine.jpg`: the page itself, to exact scale. You repaint it; you don't lay it out again.
2. `design/visual-design/turnaround/turnaround-v3.jpg`: the approved robot, front, side and back. Its small
   backpack is the one being replaced: never copy it.
3. `design/visual-design/turnaround/three-quarter-v3.jpg`: the approved robot's feel from low down.
4. `design/visual-design/turnaround/style-sheet-v3.jpg`: plates, bolts, hatches, stencils, nozzles, wear.

## Steps

1. Send COMMON + THIS BACKPACK, word for word, as one `image_gen` call with all four images, the guide first.
2. Put the result beside the guide at full size and go through **Check**. Correct it with an edit of that image,
   attaching the guide again: **at most two correction rounds**, worst fault first (outline and place of the backpack, then
   counts, then the robot, then surface). Say what to change and what to keep. Stop early if it passes.
3. If the service refuses a prompt, retry it once unchanged, then once in plainer words. Refusals don't count as
   corrections.
4. Choose the best version; it need not be the last. Generated files land in Codex's own `generated_images/<this session>/`
   folder: only read there. Convert the choice to JPEG, quality 92, same pixel size.
5. Copy the guide's SILHOUETTE panel, pixels (1228, 552) to (1512, 1000), over the same place on the chosen sheet with
   Pillow, scaling the box if the sheet isn't 1536×1024. That panel must be exact. Change nothing else by hand.
6. Save every prompt sent, in full, as `prompt-engine-v1.txt`, `-v2.txt`, `-v3.txt` (`-refused.txt` for a refusal), and
   `notes-engine.md`, at most 20 lines: version chosen, images used, each Check item as pass or fail, faults left. No
   home-folder paths or personal details, no PNGs, no unchosen drafts. Don't touch the guides or `bp1_guides.py`.
7. Reply with the file list and faults left. Stop.

## COMMON

Repaint the first image as a finished industrial-design concept sheet, 1536×1024, of an 18-metre robot and its new
flight backpack. The first image fixes the page: keep every panel, view, crop, label and outline exactly where it is
and the size it is. Print only the words already there.

The robot in BACK, SIDE and FRONT is finished approved art: keep it as it is. In REAR the robot is grey-white
placeholder blocks seen from low behind its right side: paint it as the same approved robot from images 2 and 3, standing
square, with its real head, crest, pauldrons, arms, dark waist, rear hip armour and thighs, in the pose and place of
the blocks. The backpack is placeholder blocks in every view: give it the robot's own finished surface without moving its
outline or changing how many big pieces it has. The flat patches on the lower back are where the old backpack was: paint them
as the chest's own plates and dark waist frame. All views show the same backpack.

The backpack is the hero: huge, heavy, tall, built for brute thrust, as if it could lift the whole machine off the hangar
floor. Power comes from its size, its big clean planes and its deep engines, not from small detail. It is made of a few very large
modules a crew bolts on by hand, with clear dark joints between them. Crisp angular facets, wide chamfers, deep dark gaps
that show gunmetal frame, a few recessed hatches and hex bolts in small groups at corners. No greebles, pipes, cables,
antennas, weapons, sword handles, feathers or extra nozzles.

Materials, as in image 4: thick satin warm off-white #D2C8BC plate, matching the robot exactly and not tanner or greyer; gunmetal #4C4C4B
frame, hinges and engine bells; safety ochre #D4861D only where the blocks are ochre, about a tenth of the surface;
one or two tiny plain red #C2332A bars. Engine bells: thick, ribbed, dark outside, bronze inside and at the lip, with
one low amber ember deep in the throat, the same amber as the robot's eyes. No flame, exhaust, smoke, beams, lens flare or halo.

Light edge wear. Crisp render, soft studio light, white background in every panel, thin navy frames. REAR is
the dramatic one: low camera, strong form shadows, rim light along the backpack's edges, soft contact shadow where it meets the
chest. SILHOUETTE stays a flat solid black figure. An original design: no known robot, no logo, emblem, people or scenery.

## THIS BACKPACK: ONE BIG ENGINE

One colossal engine, its bell more than 3 m across and a third wider than the robot's head, sits high in the middle of the back, held in two
great armour shells that flare up into a second pair of shoulders behind the head. Raw power: a rocket's main engine bolted
to a giant's back. The eye goes straight down the bell.

- The bell is the whole point: thick, ribbed, deep, with a heavy ochre-bronze lip, a stepped bronze and dark inside, and the
  ember far down the throat. It stands proud of the armour, pointing back and very slightly down. One only.
- Behind the bell a thick round gunmetal collar with four short stout rams at the diagonals, half hidden, that swing it.
- Round it, on each side, one armour shell of three huge off-white blocks with dark joints between: a raised shoulder at the
  top, a flank, and a lower block tucking in towards the waist. Together they make a broad shape, wide at the top and narrow at the waist.
- The raised shoulders are the front view: big slanted blocks above and behind the pauldrons, raked back, each with an ochre outer top corner like the
  pauldrons' and three upright dark slots, front and back.
- One dark slanting slot on each flank. A short off-white bridge joins the two shells above the bell.
- Under the bell, one separate eight-sided off-white cover on the dark lower back, a bolt at each corner.

## Check

- Outline of the backpack in all four views within a few pixels of the guide: one bell only, round and centred; two raised shoulders with an ochre corner and three slots each; three blocks a side; one cover under the bell.
- The robot is still the approved one: V crest, amber eyes, ochre pauldron corners, deep chest in SIDE, same crop.
- REAR reads as the same robot and the same backpack, seen from low behind its right side.
- Off-white matches the robot. Ochre only where the guide has it. No flame, no invented nozzles, weapons or words.
- Labels unchanged: BACKPACK C, ONE BIG ENGINE, REAR, BACK, SIDE, FRONT, SILHOUETTE.
