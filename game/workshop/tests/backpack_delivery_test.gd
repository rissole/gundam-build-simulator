extends "res://tests/kit/stage_section.gd"
## Supplied rigging/fastening fixture. Actual equipment transitions are
## exercised; the user owns walking and connection access.
func run() -> void:
	if not await start("backpack"):finish();return
	expect(await deliver_backpack(),"detailed section completes")
	finish()

func fit_backpack(ids: Array) -> void:
	for sid in ids:
		expect(game.equipment.placement_error("chest",sid).is_empty(),"backpack connection permits current supported state: "+sid+" "+game.equipment.placement_error("chest",sid))
		Staging.fill(game,"chest",[sid])

## Reported 2026-10-31: every pin view was obstructed because its target lay
## inside the backpack eye. Hanging outboard and to the rear of the open pack, as
## from the outer rear ropes, the player aims at the exposed pin head.
func expect_pin_aim(sid: String) -> void:
	var chest: Node3D=game.assembly_node("chest")
	var point: Vector3=game.components.slot_point("chest",sid)
	var side: float=signf((chest.global_transform.affine_inverse()*point).x)
	var kind: String=game.model.slot_definition("chest",sid).accepts
	var uid: String=game.model.find_item(kind,"bin")
	var home: Vector3=game.player.global_position
	game.model.transfer(kind,"bin","pocket",uid)
	game.automation.place_player(point+chest.global_basis*Vector3(side*.97,0,1.1)-Vector3.UP*game.camera.position.y)
	game.automation.look_at_point(point)
	await frames(2)
	var target: Dictionary=game.automation.refresh_target()
	var error: String=game.components.access() if target.get("sid","")==sid else "aimed at "+str(target.get("sid",target.get("type","nothing")))
	expect(error.is_empty() and game.ghost.visible,"hanging outboard of the open backpack aims at and can fit "+sid+": "+error)
	game.model.transfer(kind,"pocket","bin",uid)
	game.automation.place_player(home)
	await frames(2)

## Reported 2026-10-31: the strut Extend handle aimed at the centre of its own
## eye, tucked against the shell, so it read as obstructed. From the same
## outboard hanging position the player can operate it.
func expect_strut_aim(n: int) -> void:
	var pack=game.equipment.get_equipment("backpack_hinge")
	var chest: Node3D=game.assembly_node("chest")
	var point: Vector3=pack.source_nodes["BP-STRUT-A__%03d"%(n+1)].global_position
	var side: float=signf((chest.global_transform.affine_inverse()*point).x)
	var home: Vector3=game.player.global_position
	game.automation.place_player(point+chest.global_basis*Vector3(side*.97,0,1.1)-Vector3.UP*game.camera.position.y)
	game.automation.look_at_point(point)
	await frames(2)
	var target: Dictionary=game.automation.refresh_target()
	var error: String=game.automation.access_error() if target.get("action","")=="strut:"+str(n) else "aimed at "+str(target.get("action",target.get("type","nothing")))
	expect(error.is_empty(),"hanging outboard of the open backpack aims at and can extend strut "+str(n+1)+": "+error)
	game.automation.place_player(home)
	await frames(2)

func deliver_backpack() -> bool:
	var fixture=game.equipment.get_equipment("module_supports")
	var crane=game.equipment.get_equipment("service_crane")
	var pack=game.equipment.get_equipment("backpack_hinge")
	if not command(fixture,"template:backpack"):return false
	if not command(crane,"task:backpack_store") or not command(crane,"go:source") or not command(crane,"down"):return false
	supply_rig(crane,true)
	if not command(crane,"up") or not command(crane,"go:receiver") or not command(crane,"down"):return false
	supply_rig(crane,false)
	if not command(crane,"up") or not command(crane,"go:park"):return false
	if not command(crane,"task:backpack") or not command(crane,"go:source") or not command(crane,"down"):return false
	supply_rig(crane,true)
	if not command(crane,"up"):return false
	crane.request("go:receiver");crane.physics(2.5);crane.request("stop")
	if not command(crane,"resume") or not command(crane,"down"):return false
	expect(pack.active and game.model.assemblies.backpack.parent=="chest" and pack.tension==1,"crane seats the same open backpack while retaining its full weight")
	expect(not pack.rig_error("detach","backpack_left").is_empty(),"unretained hinges cannot release crane support")
	expect(not pack.request("strut:0").is_empty(),"struts cannot deploy before both hinge pin/keeper pairs")
	for sid in pack.spec.hinge_slots.filter(func(sid):return "_pin_" in sid):await expect_pin_aim(sid)
	game.model.transfer("bp-hinge-pin","bin","pocket","BP-P60__002")
	expect(game.model.install("chest","backpack/hinge_pin_1","BP-P60__002").ok,"interchangeable hinge pin keeps its identity at the opposite bracket")
	expect(not game.model.placement_error("chest","backpack/hinge_pin_2","BP-P40__001").is_empty(),"40 mm strut pin cannot replace a 60 mm hinge pin")
	fit_backpack(pack.spec.hinge_slots.filter(func(sid):return sid!="backpack/hinge_pin_1"))
	expect(not game.equipment.placement_error("chest","backpack/strut_pin_1").is_empty(),"strut base pin needs the actual deployed eye")
	for n in range(2):await expect_strut_aim(n)
	pack.request("strut:0");pack.physics(1);pack.request("stop")
	expect(pack.struts[0]>0 and pack.struts[0]<1,"prepared telescope moves continuously from its stowed position")
	if not command(pack,"resume") or not command(pack,"strut:1"):return false
	for sid in pack.spec.strut_slots.filter(func(sid):return "_pin_" in sid):await expect_pin_aim(sid)
	fit_backpack(pack.spec.strut_slots)
	expect(not pack.rig_error("detach","backpack_left").is_empty(),"pins alone do not establish positive open support")
	if not command(pack,"lock:0") or not command(pack,"lock:1"):return false
	expect(pack.retained(),"both positive locks establish independent open support")
	expect(not game.equipment.placement_error("chest","backpack/service_1").is_empty(),"services require the rig released and stowed")
	supply_rig(crane,false)
	if not command(crane,"up") or not command(crane,"go:park"):return false
	fit_backpack(pack.spec.service_slots)
	expect(not pack.request("lock:0").is_empty(),"open lock cannot release before crane reacquisition")
	if not command(crane,"go:receiver") or not command(crane,"down"):return false
	supply_rig(crane,true)
	expect(not pack.request("lock:0").is_empty(),"attached ends must take weight before releasing locks")
	expect(crane.request("guide:take_weight").is_empty(),"existing crane teleporter requests backpack load transfer")
	pack.physics(.5);pack.request("stop")
	expect(pack.tension>0 and pack.tension<1,"weight reacquisition is an interrupted explicit phase")
	if not command(pack,"resume"):return false
	if not command(pack,"lock:0") or not command(pack,"lock:1"):return false
	expect(crane.request("guide:close").is_empty(),"shared crane begins supported closure")
	pack.physics(2);pack.request("stop")
	expect(pack.angle>0 and pack.angle<1,"closure preserves a continuous intermediate hinge angle")
	for uid in pack.source_cols:
		expect(pack.source_nodes[uid].global_transform.is_equal_approx(pack.source_cols[uid].global_transform),"articulated source mesh and collision agree between input and physics ticks: "+uid)
	expect(game.runtime.node("backpack").global_transform.is_equal_approx(pack.load_pose()),"mounted backpack keeps its exact articulated parent pose")
	if not command(pack,"resume"):return false
	expect(not pack.rig_error("detach","backpack_left").is_empty(),"closed locator contact still needs both lower latches")
	if not command(pack,"latch:0") or not command(pack,"latch:1"):return false
	supply_rig(crane,false)
	if not command(crane,"up") or not command(crane,"go:park"):return false
	if not command(pack,"cover:0") or not command(pack,"cover:1"):return false
	expect(not pack.request("latch:0").is_empty(),"latched backpack cannot reopen without the crane")
	# Local supported correction: reopen, isolate both service runs, undo and
	# refit one strut keeper, preserving its physical identity, then close again.
	if not command(pack,"cover:0") or not command(pack,"cover:1"):return false
	if not command(crane,"go:receiver") or not command(crane,"down"):return false
	supply_rig(crane,true)
	if not command(pack,"take_weight") or not command(pack,"latch:0") or not command(pack,"latch:1") or not command(pack,"open"):return false
	if not command(pack,"lock:0") or not command(pack,"lock:1"):return false
	supply_rig(crane,false)
	for i in range(2):
		expect(not game.equipment.undo("chest").handled,"independently locked open backpack permits service removal")
		expect(game.model.undo("chest").ok,"same service identity returns for correction")
	game.components.sync("chest")
	supply_rig(crane,true)
	if not command(pack,"take_weight") or not command(pack,"lock:0") or not command(pack,"lock:1"):return false
	var keeper: String=game.model.assemblies.chest.slots["backpack/strut_keeper_2"]
	expect(not game.equipment.undo("chest").handled,"reacquired crane permits strut keeper correction")
	expect(game.model.undo("chest").ok,"strut keeper returns without detaching the backpack")
	game.components.sync("chest");fit_backpack(["backpack/strut_keeper_2"])
	expect(game.model.assemblies.chest.slots["backpack/strut_keeper_2"]==keeper,"keeper correction reinstalls the same physical identity")
	if not command(pack,"lock:0") or not command(pack,"lock:1"):return false
	supply_rig(crane,false);fit_backpack(pack.spec.service_slots);supply_rig(crane,true)
	if not command(pack,"take_weight") or not command(pack,"lock:0") or not command(pack,"lock:1") or not command(pack,"close"):return false
	if not command(pack,"latch:0") or not command(pack,"latch:1"):return false
	supply_rig(crane,false)
	if not command(crane,"up") or not command(crane,"go:park"):return false
	if not command(pack,"cover:0") or not command(pack,"cover:1"):return false
	expect(game.model.integrity_errors().is_empty(),"backpack mounting and local correction conserve every stock and assembly identity")
	return true

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/backpack-delivery.json",{"scope":"mechanical delivery, retention, services, crane-assisted closure, local correction and interrupted motion; no walking/access review","checks":checks})
	print("BACKPACK_DELIVERY ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
