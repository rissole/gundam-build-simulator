# Image run: the power core's two sheets

Make two sheets with the built-in `image_gen` tool, then stop. This file is the whole brief: read no
other project documents or skills except the imagegen skill. No CLI or API-key fallback, no network,
no git, no other agents. Write only in `design/torso/core/images/`.

Each sheet has a **guide page** drawn to exact scale with its labels in place. You repaint that page;
you don't lay it out again.

## Attached references, in order

1. `guide-power-core`: page and geometry for the POWER CORE sheet.
2. `guide-heart`: page, geometry and light for the HEART sheet.
3. `style-sheet-v3`: surfaces, colours, bolts and wear.
4. `three-quarter-v3`: the approved robot this core goes into. Copy its feel and the amber of its
   eyes. Never draw the robot.
5. `lg01-structure-v3`: how bare dark metal is rendered on a sheet.

## Steps

1. Make **HEART first**, then POWER CORE. Send COMMON + that sheet's prompt as one `image_gen` call
   with its images, the guide first. POWER CORE also gets your chosen HEART, for its materials.
2. Put the result beside its guide at full size and go through the sheet's **Check** line. Correct it
   with an edit of that image, attaching the guide again: **at most two corrections per sheet**, worst
   fault first (shape and place, then counts, then light, then labels). Say what to change and what to
   keep. Stop early if it passes.
3. If the service refuses a prompt, retry it once unchanged, then once in plainer words. Refusals
   don't count as corrections.
4. Choose the best version of each sheet; it need not be the last.
5. Generated files land in Codex's own `generated_images/<this session>/` folder. Only read there.
   When both are chosen, convert each to JPEG, quality 92, same pixel size (Pillow, or
   `sips -s format jpeg -s formatOptions 92 IN --out OUT`), as `heart.jpg` and `power-core.jpg`. No
   PNGs or unchosen drafts in the project. Don't touch the guides or `p01_guides.py`.
6. Save every prompt sent, word for word and in full, as `prompt-heart-v1.txt`, `-v2.txt`, `-v3.txt`
   and `prompt-power-core-v1.txt` and so on (`-refused.txt` for a refusal).
7. Write `notes.md`, at most 30 lines: per sheet, the chosen version, the images used, each Check item
   as pass or fail, and faults left. No home-folder paths or personal details.
8. Reply with the file list and faults left. Stop.

## COMMON

Repaint the first image, a plain block drawing of a page, as a finished industrial-design concept
sheet, 1536×1024. The first image fixes the page: keep the position, size, angle, outline and number
of every solid, every view, panel, label, leader and dimension. The blocks are placeholders for
surface only. Never move an outline, add a view, add a piece or close an open side.

The object is the sealed power unit of an 18-metre industrial robot, our own design: a heavy plain
drum about as long as a person is tall. It should look like a machine a crew maintains: thick,
dense, precisely made. All detail is CUT IN, never raised: deep straight grooves, chamfered edges,
hex bolts sunk flush in wells. The drum stays a true smooth cylinder in outline.

Materials. Shell: thick satin warm off-white #D2C8BC plate, a few deep panel grooves, light edge
wear. Ring, rails and the heart's ends: machined gunmetal #4C4C4B. Coils: solid rings of dull
heavy copper, flat windings running round the ring in tight even turns, held by three thin dark straps.
Safety ochre #D4861D only on the pins and the small lifting pads. One or two tiny plain red #C2332A
bars at most. The heart's cell: a thick amber glass tube sitting deep behind six straight dark metal
bars and three hoops, flush with the metal ends, lit from inside like hot metal seen through a furnace
window.

White page, thin navy frame with small registration crosses, bold dark title over a small tracked
subtitle, technical capitals, thin blue leaders ending in a dot on the named part. Crisp render, soft
studio light. No known robot or character design, no logo, emblem or symbol, no people, no workshop,
no scenery, no extra pipes or cables. Print only the text in the first image, only where it stands
there, spelled exactly.

## Sheet: HEART (images 2, 3, 4, 5)

Two dark charcoal picture panels on the white page. The user has never seen this machine: this
picture is the moment they push its glowing heart home.

LIGHT, the point of the sheet. The amber cell is the only bright thing in either panel. Soft, low, cool
studio light shows everything else clearly but quietly, so off-white reads as shaded off-white and
the dark ring still stands clear of the background. The glow is warm, steady and contained: brightest
in the middle of the glass, deeper amber at the bars. It spills only onto what is close: the inner
faces of the nearest coils, the inside of the shell, the bore of the ring. It fades before the far
end. No rays, halo, flare, sparks, smoke, lightning, plasma or white-hot centre. Heavy, not magic.

LEFT PANEL, "HALF IN": the drum lies on a low dark cradle of two rails and four short posts with
dark rubber pads, on a plain dark floor. The whole near side and the top are OPEN: no panel, no lid. You look
straight in at four copper coils standing upright in slots in the off-white bottom shell, with the
off-white far panel behind them and a flat off-white disc closing the right end. One line of four
square dark leads runs along the coils' near shoulder to the right end. At the left end is the heavy dark
ring. The heart, a dark-ended cylinder with the caged amber cell in its middle, is part way through
the ring from the left. The glow shows in two places: a wide band just outside the ring and a clear
window between the first and second coils. The heart's plain dark front end shows between the second and
third coils; the last two coils are empty. Six ochre pins fan out like spokes from the heart's dished
back, leaning slightly back, each a thick sleeve with a thinner rod out of its end.

RIGHT PANEL, "DOCKED": the same core seen from behind, home in a dark square opening in the robot's back,
among plain dark plates. The ring sits flush: four equal quarters, a notch at each diagonal joint, one big
dark hex bolt at top, bottom, left and right. Eight short curved slots round the middle let a DIM amber
light out from deep inside, much weaker than the left panel. In the centre is the heart's dark dished
back with its six short ochre pins folded flat inside it. One small ochre pad with two bolts bridges
the top of the ring and the heart.

**Check:** near side and top open; 4 coils, all upright and separate; 6 pins out; glow in both places,
amber, behind bars, brightest thing in the panel, no halo; last two coils empty; 4 leads; 4 posts;
docked view has 4 big bolts, 8 slots, 6 folded pins, 1 pad and a dimmer glow; labels PINS ×6, HEART,
COILS ×4, REAR RING, BOLTS ×4, HEART, HALF IN, DOCKED.

## Sheet: POWER CORE (image 1, your HEART sheet, images 3, 5)

The same machine taken apart in white space, every part once, with two small closed views at the right. Take
materials from the second image; take every shape and place from the first. Bright, even studio
light here; the cell is a warm deep amber, not a lamp.
- Three curved shell panels are the SAME part: LID above, FAR PANEL behind showing its inside with four
  short ribs, NEAR PANEL in front showing its outside. Give all three the same grooves.
- BOTTOM SHELL: a shallow trough with four walled coil slots, a dark rail along the outside, and at
  the right end an upright disc with a wedge missing at the top and a short dark round nose plug outside.
  NOSE COVER is the missing wedge.
- Four copper COILS in a row. Four separate dark LEADS in a line above them.
- The rear ring as four separate, equal dark quarters pulled slightly apart, two short slots and one
  big bolt in each.
- The heart in three pieces on one axis: LOCK RING with six ochre pins out, caged amber cell, plain dark front end.
- Ochre pads: two small front ones above the lid, one flat rear one at the left.
- FRONT and REAR: the closed drum, smooth and plain. Only the two low rails and the two front pads
  stand out from it. FRONT shows the flat nose end and plug; REAR shows the ring with its slots, folded pins and pad.
**Check:** 23 loose pieces: 3 panels, 1 bottom shell, 1 nose cover, 4 coils, 4 leads, 4 ring quarters,
3 heart pieces, 3 pads; none touching except the front pad in front of the lid; ring only slightly
wider than the drum; drum about twice as long as it is wide; closed drum has no raised boxes or
handles; every label and the numbers 1600, Ø840, Ø940 present.
