extends "res://tests/kit/stage_section.gd"
## The crane's movement commands, as stage setup drives them: the next load
## comes from crane.order. Mechanical fixture.
func run() -> void:
	if not await start("left_leg_build"):finish();return
	expect(pickup_and_deliver(),"the empty crane serves the next load in build order")
	finish()

func pickup_and_deliver() -> bool:
	var crane=game.equipment.get_equipment("service_crane")
	expect(crane.station=="park" and crane.next_route()=="foot","the parked crane goes to the next pickup: "+crane.next_route())
	if not command(crane,"pickup"):return false
	expect(crane.task=="foot" and crane.station=="source","pickup moves over the foot")
	if not command(crane,"down"):return false
	supply_rig(crane,true)
	if not command(crane,"up"):return false
	if not command(crane,"go:receiver") or not command(crane,"down"):return false
	expect(crane._installed(),"delivery seats the foot on its carrier")
	supply_rig(crane,false)
	if not command(crane,"up"):return false
	expect(crane.next_route()=="shin" and not crane._ready_error(crane.next_route()).is_empty(),"shin waits for the fitted foot: "+crane._ready_error(crane.next_route()))
	expect(not crane.action_error("pickup").is_empty(),"blocked pickup explains itself instead of travelling")
	if not dock(carrier):return false
	expect(crane._ready_error(crane.next_route()).is_empty(),"fitted foot releases the shin pickup")
	var before: Transform3D=crane._beam_pose()
	var error: String=crane.request("pickup")
	expect(error.is_empty() and crane.task=="shin","pickup switches route from the delivery point: "+error)
	expect(crane._beam_pose().origin.distance_to(before.origin)<.001,"route changes without the beam jumping")
	if not settle(crane):return false
	expect(crane.station=="source" and crane.place_of("source")=="left_shin_rack","crane arrives over the shin rack")
	return crane.task=="shin"

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/crane-pickup.json",{"scope":"mechanical crane pickup order; no walking or access","checks":checks})
	print("CRANE_PICKUP ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
