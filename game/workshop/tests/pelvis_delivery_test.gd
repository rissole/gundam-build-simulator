extends "res://tests/kit/stage_section.gd"
## The built hip's handoff from the heavy module rig to the gantry uses
## machinery/model staging only.
func run() -> void:
	if not await start("pelvis"):finish();return
	expect(rail.can_construct() and is_equal_approx(game.assembly_node("left_leg").global_position.x,rail.spec.station_x),"empty cradle starts at shared layout station")
	expect(not rail.action_error("travel+").is_empty(),"incomplete structural leg cannot depart")
	var fixture=game.equipment.get_equipment("module_supports")
	expect(not fixture.request("template:chest").is_empty(),"occupied pelvis fixture refuses contact exchange")
	# The frame-up hip is built on this rig with its waist locks in (hip_waist).
	expect(fixture.locks.yaw and fixture.locks.lean and fixture.rig_built() and fixture.source_error().is_empty(),"the built hip waits on the rig with both waist locks in, ready to lift: "+fixture.source_error())
	fixture.request("advance");fixture.physics(1);fixture.request("stop")
	expect(game.runtime.node("pelvis").global_position.y>1.25,"fixture height adjustment carries the existing pelvis")
	if not command(fixture,"return"):finish();return
	if not await deliver_pelvis():finish();return
	expect(not fixture.request("jaw:0").is_empty(),"gantry cannot open without four-end reacquisition")
	expect(not fixture.request("lock:yaw").is_empty(),"released crane cannot leave an unlocked waist at the gantry")
	finish()

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/pelvis-delivery.json",{"scope":"mechanical source fixture / four-end crane / gantry retention, no walking or access review","checks":checks})
	print("PELVIS_DELIVERY ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

func deliver_pelvis() -> bool:
	var fixture=game.equipment.get_equipment("module_supports")
	var crane=game.equipment.get_equipment("service_crane")
	expect(game.model.assemblies.pelvis.location=="support:bulky_fixture","the built hip starts on the bulky fixture")
	if not command(crane,"task:pelvis") or not command(crane,"go:source") or not command(crane,"down"):return false
	supply_rig(crane,true)
	if not gantry_front("upper",true):return false
	if not crane.request("up").is_empty():return false
	crane.physics(.1);settle(game.equipment.get_equipment("workshop_access"));crane.physics(.3);crane.request("stop")
	expect(fixture.source_release>0 and fixture.source_release<1 and game.model.assemblies.pelvis.location=="support:bulky_fixture","four ends take weight while source clamps open before ownership changes")
	if not command(crane,"resume") or not command(crane,"go:receiver") or not command(crane,"down"):return false
	var access=game.equipment.get_equipment("workshop_access")
	expect(access.front_open("upper"),"upper leaves stay explicitly open through pelvis seating")
	expect(game.model.assemblies.pelvis.location=="support:pelvis_gantry" and not fixture.support_secured(),"bearing contact seats pelvis without automatic hold-down retention")
	expect(crane.attached_count()==crane.required_ends and crane.ride.release_error().is_empty(),"seated hip stays on the magnets until released, and may go before the jaws close")
	crane.ride._release()
	expect(crane.attached_count()==0,"the magnet release lets the seated hip go")
	for index in range(4):
		if index==0:
			fixture.request("jaw:0");fixture.physics(.4);fixture.request("stop")
			if not command(fixture,"jaw:0"):return false
			continue
		if not command(fixture,"jaw:"+str(index)):return false
	expect(fixture.support_secured(),"four closed jaws and both waist pins secure the pelvis")
	supply_rig(crane,false)
	return command(crane,"up") and command(crane,"go:park") and gantry_front("upper",false)
