# The chest's four new finishes: which part wears which

[Sheet](../../models/kit/output/finishes-chest.jpg) · values and rules: [the kit's finish contract](../../models/kit/README.md#glass-leather-and-motor-green)

The design's drawings colour every part (`mat` in `design/torso/chest/parts/*.py`). Its other colours have a kit finish already. These three had none:

| Drawn as | Finish | Part numbers |
| --- | --- | --- |
| glass | `K.BlueGlass`, not see-through | CH-669 (panel glass, 4), CH-686 (main glass, 1), CH-665 (display tile, 46: its face; the case is `K.Frame`) |
| glass | `K.Glass`, see-through | CH-543 (lens, 1). The only see-through part in the chest. The design calls it frosted; it is clear, so the light behind it stays in sight |
| glass | `K.Ivory` | CH-542 (the light behind the lens): the game lights it |
| leather | `K.Leather` | Cockpit padding CH-571 to 578, door pad CH-623, seat CH-734 to 737. Also brown in the drawings: CH-433 (felt ring), CH-464 (battery strap), CH-766 (brake lining) |
| leather | `K.Rubber` | CH-774-L and CH-774-R (grip halves): they're hard rubber |
| green | `K.MotorGreen` | CH-532 (fan motor), CH-425 (brake magnet), CH-462 (battery block), CH-771 (angle sensor), CH-776 (button switch), CH-661 (driver board). CH-721 (web strap) too, with `skin(..., chips=False)`: it is woven |
| green | `K.Rubber` | CH-825 (dust cap): it's rubber |
| green | `K.Frame` with a `K.Ivory` lens | Lamps CH-180 and CH-894-B. The green is their light, and the game gives it |

- **Big motors stay as drawn,** gunmetal or steel: CH-421, 863, 872, 877 and 885-A.
- **The milky sheets,** CH-667 and 685, stay `K.Ivory`. The blue glass hides them once it is clipped in.
- **No instruments** in the chest have a glass of their own; a later one with a small window takes `K.Glass`.
- **Lit screens:** the picture goes on the glass, CH-669 and CH-686, not on the tiles behind it.
