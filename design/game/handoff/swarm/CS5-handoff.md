# CS5 · Shoulder cup and mounted neck

## Done
- 3299d7f9d stops the rim wrench at screw eight and clears old completed travel on restore. The ring nut spends its grip, the booster’s last spin latches, and the wheels clamp or advance their action. Those paths already stop.
- 2c7177b9e checks the space behind the pusher and leads all four petals east of the trestles. The shelf test puts a solid behind the player at the bar.
- 23dd59880 and 0511c35be give “One more screw” after three on both loads. The cup also checks its source before its receiver.
- 0e422026c reads the opening, height and reach from the tracked page. The last screw ends the low view before release. The normal capsule stays in use.
- 4c99d2cc7 merged NW3 39d2a074c. Moved HD-787 to an unused east drawer of the same type to leave H-20100 in place. Rebuilt the layout and lettering.
- a9533445c exposes the wrench command to the manual audit and checks the two cup gates separately from motion.
- b4ab7374b merged NW4 7580b54b4. The shared loader recovers turns from the saved pose. Neither shoulder trip turns on the hook.
- cef8aac59 exercises both airborne saves with stale turn progress, checks the free flight pose after loading and checks the release cue before riding back.
- The older checkpoint 23d846cf3 changes chamber frames only.

## Evidence
- `$SWARM_SCRATCH/CS5/sight.jpg` compares the approved complete socket with projections of the mounted game meshes at 93 and 45 cm. The rim hides all four heads at ordinary crouch. All four show low down but look small. The accepted dome recesses are busier. Illustrative colours and selected geometry.
- Restoring the original handlers in scratch made all four new regression checks fail for the reported reasons.
- On NW3 the hip turn failed, and injected stale lift progress failed on both shoulder trips. All three passed after NW4. The saddle and cup kept the hanging pose, pointed to the teleporter after screw four and released on return.
- Final scratch run passed 50 named cases plus four fixture jobs with unchanged inputs. See `$SWARM_SCRATCH/CS5/final.log`. The routine budget warned. No limits changed.
- Includes all 14 cup and seven neck input cases, all five cue walks, foot flight, neck controls, brake, both shelf aims, core parts, picker, objectives, completion, six manual order cases, both guidance cases, save roundtrip, player place, three teleport cases, runner contracts and smoke.
- Storage, racks and the 19 chest and five head source checks also passed. The layout audit reported six known zone violations.

## Limits
- Staged headless input and software projections. No human comfort verdict, rendered HUD, continuous unaided journey or exhaustive clearance sweep. The shelf test isolates the obstruction and the petal tests supply travel between rack and trestles.
- No new pages or model changes.

## Next steps
1. Integrate the commit in `$SWARM_SCRATCH/CS5/ready.txt` with the named neck history.
2. Use the [Shoulder cup checklist](../../robot-workshop-playtest-checklist.md#shoulder-cup-pages-112) for player feedback on the east approach, screw visibility and return to ordinary crouch.
3. Continue beyond page 12 only under the next socket brief.

## Questions
- Load **Shoulder cup** (`./play.command -- --stage=chest_cup`). Go to **Shoulder cup**, **STEP 12 OF 12**, **Four big screws inside**. Is the return to ordinary crouch comfortable as the fourth screw seats?
