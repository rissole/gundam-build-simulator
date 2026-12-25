# Parts trolley

The finished model is in `output/parts_trolley.glb`. See `output/sheet.jpg` for
three loaded views, the empty decks from above and the arm and caster details.

## Construction

- The deck skin folds down and back under in one loft. The lower deck has
  four cross stiffeners between its two long sections.
- The corner foot plates and their bolts sit under the skin to clear loads.
- Each rack face has 52 square openings with a 9 mm recess to a shared web.
  The pin passes into the web. The ring and four links move with the arm.
- The dark lamp seat stays on the bar when the game hides the ribbed lens.
- The fixed caster plates stay on the body. Swivels 0 and 3 carry pedals.
  Each wheel has five spokes and a crowned tyre.

## Verification

`check.py` passed on the final export at 13,952 triangles. All 208 recesses,
deck heights, load spaces, arm limits, node origins, solid checks and caster
clearances passed. The game's sizes and node hierarchy are unchanged.

Both render sheets were inspected. The second shows clearer hole rows from
the end and more open wheels. At the caster angle the forks still cover some
spokes. Individual chain links are hard to pick out even in the arm close-up.
