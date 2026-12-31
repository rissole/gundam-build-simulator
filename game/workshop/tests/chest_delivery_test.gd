extends "res://tests/kit/stage_section.gd"
## Mechanical/model fixture only. The user owns walking and connection access.
func run() -> void:
	if not await start("chest"):finish();return
	if not gantry_front("upper",true):finish();return
	expect(await deliver_chest(),"detailed section completes")
	finish()

func deliver_chest() -> bool:
	var crane=game.equipment.get_equipment("service_crane")
	stages.supply_chest_height(game.equipment.get_equipment("chest_lift"),"up")
	expect(game.model.assemblies.chest_base.location=="support:chest_lift_bed","the lift carries the full chest")
	if not command(crane,"task:chest") or not command(crane,"go:source") or not command(crane,"down"):return false
	supply_rig(crane,true)
	if not command(crane,"up"):return false
	var traverse_error: String=crane.request("go:receiver")
	expect(traverse_error.is_empty(),"loaded chest traverse accepted: "+traverse_error)
	if not traverse_error.is_empty():return false
	crane.physics(2);crane.request("stop")
	if not command(crane,"resume") or not command(crane,"down"):return false
	expect(game.model.assemblies.chest_base.parent=="pelvis","waist seat mounts the existing chest hierarchy")
	expect(not crane.secured() and crane.action_error("detach:"+crane.END_IDS[0]).contains("retaining"),"seating alone cannot release the four lifting shoes")
	if not command(crane,"up"):return false
	expect(game.model.assemblies.chest_base.location=="support:crane_rigging" and game.model.assemblies.chest_base.parent.is_empty(),"An unfastened chest can lift off")
	if not command(crane,"down"):return false
	if not gantry_front("upper",false):return false
	var washers: Array=game.runtime.definition("pelvis").milestones.chest_secured.filter(func(sid):return sid!="chest")
	game.model.transfer("ch-w36","bin","pocket","CH-W36__004")
	expect(game.model.install("pelvis","chest/washer_1","CH-W36__004").ok,"interchangeable fourth washer fits first waist corner")
	expect(not game.model.placement_error("pelvis","chest/washer_2","CH-H36160__001").is_empty(),"bolt cannot replace washer")
	Staging.fill(game,"pelvis",washers)
	expect(crane.secured(),"four separate washer and bolt pairs secure the chest")
	expect(not game.components.placement_error("pelvis","chest/service_1","CH-SERVICE__001").is_empty(),"rigging remains an explicit service-connection interlock")
	supply_rig(crane,false)
	if not command(crane,"up") or not command(crane,"go:park"):return false
	Staging.fill(game,"pelvis",["chest/service_1","chest/service_2"])
	expect(game.model.milestone("pelvis","chest_connected") and game.model.integrity_errors().is_empty(),"retained and serviced chest preserves unique ownership")
	return true

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/chest-delivery.json",{"scope":"mechanical source exchange / crane / waist hardware and services; no walking or access review","checks":checks})
	print("CHEST_DELIVERY ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
