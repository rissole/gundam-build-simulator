# Image run: backpack B, FOLDING WINGS

Make one sheet with the built-in `image_gen` tool, then stop. This file is the whole brief: read no other project
documents or skills except the imagegen skill. No CLI or API-key fallback, no network, no git, no other
agents. Run from the repository root. Write only in `design/torso/backpack/images/`.

**Output:** `design/torso/backpack/images/backpack-wings.jpg`, 1536×1024.

## Input images, attached in this order

1. `design/torso/backpack/images/guide-wings.jpg`: the page itself, to exact scale. You repaint it; you don't lay it out again.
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
6. Save every prompt sent, in full, as `prompt-wings-v1.txt`, `-v2.txt`, `-v3.txt` (`-refused.txt` for a refusal), and
   `notes-wings.md`, at most 20 lines: version chosen, images used, each Check item as pass or fail, faults left. No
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

## THIS BACKPACK: FOLDING WINGS

Four great armour-slab wings, two a side, sweep up and out over the shoulders, wider than the robot, above a row of four big
engines. At rest they hang behind the arms like a cape; here they are raised. They are machine parts, thick as a vault door, more like the jib
of a crane than a bird: no feathers, no thin blades, no curves.

- Each side has one massive round gunmetal hinge with an ochre cap, lying front to back at the shoulder. Both wings on that side
  grow from it on thick gunmetal arms: a long upper one, and a shorter lower one just behind it.
- Each wing is a broad flat slab in two off-white pieces, a long main plate and a clipped, angled tip, with one dark joint between them, one
  long dark recessed slot on each face, a gunmetal flap along the lower edge and an ochre end cap. Chamfered edges show how thick it is.
- Between the hinges, high behind the neck, a heavy off-white keystone block with one six-sided hatch in a gunmetal frame.
- Below it a wide armoured engine block in two halves, rising slightly outwards in a shallow V, a dark band round each half and a small
  ochre plate at each end.
- FOUR equal bells side by side along that block, about 1.2 m across, pointing back and down. Exactly four.
- Under them one off-white belly plate with one plain dark slot.

## Check

- Outline of the backpack in all four views within a few pixels of the guide: four wings, two a side, the upper ones well above the crest and all clear of the head; four equal bells in a shallow V; one belly plate.
- The robot is still the approved one: V crest, amber eyes, ochre pauldron corners, deep chest in SIDE, same crop.
- REAR reads as the same robot and the same backpack, seen from low behind its right side.
- Off-white matches the robot. Ochre only where the guide has it. No flame, no invented nozzles, weapons or words.
- Labels unchanged: BACKPACK B, FOLDING WINGS, REAR, BACK, SIDE, FRONT, SILHOUETTE.
