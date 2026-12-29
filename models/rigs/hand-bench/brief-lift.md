# Hand bench lifting head

Work in `models/rigs/hand-bench`. Compare `look.jpg` and `output/spider-sheet.jpg` with `output/hand_bench_lifting_head.jpg` first. Match the spider's amber castings, radiused shoulders, steel posts and functional bolt heads. Leave the broad faces plain.

The head carries the thumb to the palm. At rest the bridge is at its rear stop, head at seating height, handle locked, shoes inward. White nylon bears on AR-595. Bronze jaws fill the two AR-592 holes on the working side. Mirror the load for the other hand. The right leg always carries the grip.

- Use `spec_lift.py` for the design solids and `spec_lift.json` for node centres, parentage, rooms, pad witnesses and budgets. Metres in bench axes (right, away from mast, up). Kit coordinates are (x,z,-s). Only Head_Base rides the bridge. Leg_Clamp stays on the bench.
- Squeeze before turning. For opening fraction u, the legs rotate oppositely through 90°, the trip follows the right leg, and the slide advances 46 × (1 + tan(90°u − 45°)) mm. From 45% to 95% draw the pilots up 18 mm and blend their `drawn` keys from zero to one. The coil's `drawn` follows bridge travel instead.
- Keep the trip sections, fork slots, wedge clearance, pin sockets and pilot pads exact. Shape the arms into their bearings. The two black cord grips have amber cones pointing in their directions of travel.

From here, regenerate the JSON after design changes with `python3 -B spec_lift.py`. Use `python3 -B spec_lift.py prove` for both hand routes. Run each Blender job separately.

```sh
blender -b --factory-startup --python-exit-code 1 -P build_lift.py -P check_lift.py -- --blocks --out work/lift --faults
blender -b --factory-startup --python-exit-code 1 -P build_lift.py
blender -b --factory-startup --python-exit-code 1 -P work/lift/render.py
blender -b --factory-startup --python-exit-code 1 -P check_lift.py
```

Inspect the sheet before the last check. Both checks must print `ALL PASS`, including seven specific refusals in the block run.
