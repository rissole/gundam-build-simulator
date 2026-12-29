# LK2 handoff

## Done

- `6e533b7e` enables mipmaps on the shared kit surface. Godot 4.7.2 read back 10 levels below 1024² on the bound texture. The shader already repeats with linear anisotropic mip filtering. Other imports without mipmaps are lettering, manual art and part images. No other tiled map needed changing.
- `66743dad` softens both shared steels. BP-151 binds K.Machined on the shelf and bench. Roughness rises from .30 to .46 and its base goes from dcdad3 to bcbab4. K.Steel goes from .29 to .48 roughness and .89 to .56 metallic to retain diffuse colour in dark reflections. Chrome, lights, sky, wall and floor settings stay unchanged.
- All five requested cases passed serially after refreshing stale imports. These were workshop_paint_test, workshop_surfaces_test, test_visual_model_rules, visual_models_test and workshop_smoke_test.

## Headless evidence

- In Forward Plus, HangarReflection spans z −9.2 to 39.2. Shelf BP-151 spans −15.25 to −14.05, entirely outside. On prep9 at Screw ring row 5 it spans 1.17 to 2.33, fully enclosed on all axes.
- This interior probe captures the shell once with ambient disabled. Screen-space reflections are enabled. Outside the probe the sky supplies fallback reflections.
- With gl_compatibility selected headlessly, the workshop created zero probes and disabled screen-space reflections. Both locations rely on the sky. Both methods reported sky ambient share 1, energy .52 and sky reflections. The 256 × 128 panorama includes near-white windows and a grey floor.

## Pictures and limits

No pixels were drawn locally. These are expected paths in the coordinator's GitHub pictures artifact. Use the filename stem as the place ID and compare with the same file under `main/`.

- `ring-shelf.png` and `ring-bench.png` show BP-151 across the probe boundary.
- `ring-knob.png` shows close detail and contrast against the catch.
- `shelf-engine-bulkhead.png` and `shelf-waist-rings.png` target stock with plain steel outside and inside the probe respectively.
- `hall-front.png` checks the accepted slate walls and dark floor.

## Next steps

1. Draw the six views in Forward Plus and Compatibility. Compare ring brightness, highlight width and small hardware against main. Headless settings cannot prove mid-grey steel or the browser result.
2. If the ring is too dull or plain steel looks painted, draw the same views with `BALANCE_STEEL = false` in robot_kit_finish.gd for roughness alone.
3. Check motion past the shelves. Mipmaps should soften distant and grazing-angle pits, grain relief, dust and fine chips. Still pictures cannot prove flicker is gone.

## Questions

Does the darker machined base keep enough separation from the bench supports? The default favours less glare on the shelf.
