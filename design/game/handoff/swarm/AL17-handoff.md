# AL17 · Hand through row 434 and arm shading
- e6db81ef2 and 1c7b70a44 slide the left column, chain and raised arm clear of curled fingers and retract past them to open the east walk.
- 5f9757bc9 and 8094d6ec0 move the east board and lamp one bay to 12.0 after the west trial hit the stand. Fire point and mark stay. All hoist hulls check service bounds.
- b650ce4dc keeps both knuckles on bench pads through Curl. The sling swivels after lift-off. 93a5a3cf9 seats the thumb flange and tip clear of the lead.
- 7b8f32d54 gives reachable controls priority over distant stock, keeps Grip on fixed handles and shoes, and raises Slide. 6c6d6b3c9 walks round the rack for the wrist test.
- bfc14de89 changes normals only. Shallow curves cross seams. Steeper joins need a shared index and comparable facet areas. No asset growth.
## Evidence under `$SWARM_SCRATCH/AL17/`
- `post.jpg` compares the second push at 62%. The column obscures more of the tip from this angle but clears the metal. `pads.jpg` shows Curl and both pickups.
- `landing.jpg` shows Unhook and Slide from real input. Unhook crops the finger. In `slide.jpg` the load stays in frame but uprights mask parts of it. Right column is a projected alternative.
- `shading.png` uses game corner normals under identical software lighting. AR-638 loses the diagonals, AR-723 has a harder crease, AR-305 retains its highlight and AR-471 its smooth bore.
- `normals.log` counts each mesh with any corner over 6° on a triangle over 40 cm². This counts more than the brief. Total 39 → 3 meshes and 469 → 190 triangles.
- Before → after by JSON stem. finger-long 8 → 0, finger-short 8 → 0, thumb-and-first-grip 8 → 0, palm 6 → 0, forearm-shells 3 → 0.
- oil-cooler, upper-elbow and wrist each 1 → 0. elbow-rams 2 → 2 (round barrels at 7.50°), roll-ring 1 → 1 (two AR-184 cap triangles at 6.06°).
- elbow-joint, elbow-lines, forearm-frame, shoulder-motor, valve-tray, wrist-ball, wrist-power and wrist-rams each 0 → 0. Bone uses flat normals. elbow-travel, finger-build and finger-parts have no applicable shading.
- Full triangles at 101 poses per segment for five loaded trips and empty reversals, both bench directions including mounted fingers, and the raised lever. No digit strikes. Wheels cross 1.5 mm rail lips.
- `contact-mm` has both pad contacts within .001 mm on all pickups and through three final curls. Reconstructed strap poses. Samples do not prove continuous clearance or force balance.
- Real input delivered the +420 finger and thumb. Resumed a saved push, fitted +420 and walked the empty hoist back for −420. Both slides resumed at .48, pump and thumb push also moved after restart.
- `tests` plus `rechecks` cover 85 serial routine passes including arm_forearm_look_test. Four initial failures passed after fixes. Scratch copies redirected test saves. No single full rerun after fixes.
- Smoke 62 islands / 8 gaps, with inserts 64 / 9. `rulesfinal.log` passed with three existing long errors. No native lighting, unaided player verdict or complete five-trip replay.
## Next
- End of Thumb and first grip, STEP 18 OF 18 “Hand bench”. The completed hand is exposed with the bench 2.30 m out. No next page in this standalone chapter.
- Review the four pictures, then integrate and repeat the affected cases on the combined branch. No new stage or save migration.
## Questions
- Keep Robot finger independent. Picker order and any future physical stock handoff remain with the coordinator.
