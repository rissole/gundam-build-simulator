# Image run: the power core's PRESSURE DOOR

Make one sheet with the built-in `image_gen` tool, then stop. This file is the whole brief: read no other project documents or skills except
the imagegen skill. No CLI or API-key fallback, no network, no git, no other agents. Run from the repository root. Write only in `design/torso/core/images/`.

**Output:** `design/torso/core/images/door.jpg`, 1536×1024.

**Input images, attached in this order:** 1. `design/torso/core/guide-door.jpg`: the page itself, to exact scale; you repaint it. 2. `design/torso/core/images/door.jpg`: the version before this one, for style,
light and finish only. Two things in it are out of date: never copy its ochre pad or its thin lever. 3. `design/torso/core/images/heart.jpg`: the approved core, for materials.
Its rear end is out of date: never copy its pins, lock ring or curved light slots. 4. `design/torso/core/images/power-core.jpg`: the approved shell and coils.

The output replaces `door.jpg`: attach the old one before you overwrite it.

## Steps

1. Send PROMPT, word for word, as one `image_gen` call with all four images, the guide first.
2. Compare the result with the guide at full size, going through **Check**. Correct it with an edit of that image, attaching the guide again: **at most two correction rounds**, worst fault first
   (door outline and hinge, then counts, then the lever's thickness, then surface). Say what to change and what to keep. Stop early if it passes.
3. If the service refuses a prompt, retry once unchanged, then once in plainer words. Refusals don't count as corrections.
4. Choose the best version. Generated files land in Codex's own `generated_images/<this session>/` folder: only read there. Convert the choice to JPEG, quality 92, same pixel size.
5. Save every prompt sent as `prompt-door-v1.txt`, `-v2.txt`, `-v3.txt`, and `notes-door.md`, at most 15 lines: version chosen, each Check item pass or fail, faults left. No home-folder
   paths or personal details, no PNGs, no unchosen drafts. Change no other file. Reply with the file list and faults left. Stop.

## PROMPT

Repaint the first image, a plain block drawing of a page, as a finished industrial-design concept sheet, 1536×1024. The first image fixes the page: keep the position, size, angle, outline and number
of every solid, every panel, label and leader. The blocks are placeholders for surface only. Never move an outline, add a piece or remove one.

The object is the rear end of the sealed power unit of an 18-metre industrial robot, our own design: a drum about as long as a person is tall, closed by a round hinged pressure door like those on autoclaves,
vacuum chambers and submarines. It must look enormously strong: a thick machined slab of a door, seated in a deep well in a heavy ring, locked by one massive lever in its middle that drives eight steel bolts
outwards at once, like a vault. Nothing else stands on the door's face.

The lever is a heavy forged hatch handle, like those on autoclaves and submarine hatches, never a flat bar or a thin rod: a big round boss with a large hex nut, a thick tapering arm hollowed along its back like a girder,
and a fat round ribbed grip with a collar at its end. Rounded forged edges, a rough cast skin under worn paint, bright metal where hands have polished it.

Materials, matching the second, third and fourth images: door, ring, hinges and bolt guides in machined gunmetal #4C4C4B with fine turning marks, broad chamfers and crisp edges; the eight sliding bolts in bright bare steel; black rubber
seal rings on the door's inner face; shell in thick satin warm off-white #D2C8BC; coils of dull heavy copper; safety ochre #D4861D only on the lever's arm and grip, the grab bars and the two small pads on the shell; the lever's boss is dark steel and its nut bare steel. Light edge wear, a little grease near the
bolts. No screens, wires, extra bolts, warning text or symbols.

Light: soft, low, cool studio light on dark charcoal panels, so every part reads clearly. The amber glass of the heart is the only bright thing: warm, steady, deep, like hot metal behind a furnace window. It spills a little onto the bore
and the door's edge. No rays, halo, flare, smoke or sparks.

OPEN: the door stands swung open on its two hinge barrels at the left of the ring, its inner face towards us with two seal rings and eight dark window openings in a circle. The ring's deep empty well shows, and in its centre the heart's
hollow back end: amber glass with one ochre bar across it. Copper coils and the open off-white shell run away to the right.

SHUT: the door sits flush in its well. In its middle the lever's dark boss on a steel disc, the ends of eight curved slots showing round it; eight steel bolts run out from the disc through square guides into the ring, evenly spaced; the heavy lever points to four o'clock. Eight amber windows, all alike, glow dimly round the disc.
The top of the door is bare. The closed off-white drum runs away behind.

DOCKED: the same shut door seen straight on, home in a dark square opening in the robot's back among plain dark plates, one big dark hex bolt at the ring's top, bottom, left and right.

Print only the words in the first image, only where they stand there, spelled exactly. White page, thin navy frames. No people, logo, emblem, scenery or known robot.

## Check

- Eight sliding bolts, eight guides, one lever at four o'clock, two hinge barrels on the left, four dock bolts, in both SHUT and DOCKED.
- No pad, plate or lug anywhere on the door: only bolts and their guides, disc, windows, lever, hinges and grab bar. All eight windows are alike; only the lever covers any of them.
- The lever is as thick as in the guide: big boss and hex nut, tapering hollowed arm, fat ribbed grip. It looks forged and heavy.
- OPEN: the door hangs on the ring's left, inner face towards us; the well is round and deep; one ochre bar crosses amber glass. No pins, no curved light slots in the ring.
- The heart glows; nothing else does. Off-white, copper and gunmetal match the approved sheets.
- Labels unchanged: DOOR, HEART, GRAB BAR, REAR RING, HINGE, BOLTS ×8, LEVER, WINDOWS ×8, DOCK BOLTS ×4, OPEN, SHUT, DOCKED.
