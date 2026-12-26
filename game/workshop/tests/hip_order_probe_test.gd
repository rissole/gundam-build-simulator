extends "res://tests/kit/stage_section.gd"
## The hip and the first leg go in either order (user decision), with real
## crane trips: the stage runners are driven out of stage order, so the hip's
## rig trips interleave with the foot's and the leg's instead of being faked as
## done (crane_policy_test and hip_order_freedom_test check the order rules
## with stubs). Supplied mechanical progress only. Diagnostic: two full runs.

func left_leg() -> String:
	var error = stages._leg_build("left")
	if error.is_empty():error=stages._bench_engine()
	if error.is_empty():error=stages._leg_build("left",true)
	return error

func run() -> void:
	# Left leg first, from the hip frame boundary.
	if not await start("hip_frame"):finish();return
	expect(left_leg().is_empty(),"the left leg builds before the hip")
	for step in ["_hip_frame","_hip_waist","_hip_armour","_pelvis"]:
		var error: String=stages.call(step)
		expect(error.is_empty(),"then "+step+" completes with real rig trips: "+error)
		if not error.is_empty():finish();return
	expect(game.model.assemblies.pelvis.location=="support:pelvis_gantry" and game.model.assemblies.left_leg.parent!="pelvis","the hip reaches the gantry with the built leg still on its rig")
	game.free();await frames(2)
	# Hip first, from a fresh hangar, before any foot work.
	game=await boot_workshop();stages=Stages.new(game)
	expect(stages.complete("orientation").is_empty(),"the orientation room opens the hangar")
	for step in ["_hip_frame","_hip_waist","_hip_armour","_pelvis","_foot_frame","_foot_core","_foot_drives","_foot_sole"]:
		var error: String=stages.call(step)
		expect(error.is_empty(),step+" completes in hip-first order: "+error)
		if not error.is_empty():finish();return
	expect(left_leg().is_empty(),"the left leg builds after the hip is on the gantry")
	expect(game.model.integrity_errors().is_empty(),"ownership stays valid")
	finish()

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	print("HIP_ORDER_PROBE ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
