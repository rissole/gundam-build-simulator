extends "res://tests/kit/rig_input_section.gd"
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
const Save=preload("res://scripts/workshop_save.gd")
const PATH="user://leg-turnover-input-test.json"
## The left leg turned rear up and brought back by the player's own controls
## (design/legs/turnover.md), from the left_leg_dock boundary: the hip clamp's
## wheel, the leg clamps' handle, the foot clamp lift's chain, the roll ring and
## the walkway levers, each worked by real input from its stand, stop to stop.
## On the way: what each refuses, the leg in view with the hand on the control, a
## player on a walkway holding the roll, and saves with the leg up and rolled.
## Mechanical evidence only.

## Points down the leg's surface that nothing but the leg may hide, and how many
## of them the player sees, in the frame, from where they stand.
func seen() -> float:
	var own: Array[RID]=[game.player.get_rid()]
	for id in ["left_leg"]+game.runtime.descendants("left_leg"):preload("res://scripts/motion_sweep.gd").collect_rids(game.runtime.node(id),own)
	var frame: Transform3D=game.runtime.node("left_leg").global_transform
	var eye: Vector3=game.camera.global_position;var clear:=0;var count:=0
	for y in [1.0,2.5,4.0,5.5,7.0,8.2]:
		for side in [Vector3(.35,0,0),Vector3(-.35,0,0),Vector3(0,0,.35),Vector3(0,0,-.35)]:
			var mark: Vector3=frame*(side+Vector3(0,y,0));count+=1
			if game.camera.is_position_in_frustum(mark) and game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(eye,mark,PhysicsLayers.ALL,own)).is_empty():clear+=1
	return float(clear)/count

## The hip clamp's wheel turned until the clamp stops: +1 closed, -1 open.
func wheel(way: int, label: String) -> bool:
	if not await take(rail,"hip",label,"Turn"):return false
	var before: float=rail.headstock;var least:=1.0
	for k in 12:
		await turn(rail,"hip",way*.5,24);await frames(20)
		if k==1:expect(signf(rail.headstock-before)==way,label+": the clamp follows the wheel (%.2f) %s"%[rail.headstock,rail.blocked_reason])
		if is_equal_approx(rail.headstock,maxf(0,way)):break
	await let_go();await frames(6)
	var there: bool=rail.headstock==maxf(0,way) and not rail.moving and rail.kit.parts.hip.lamp_state==1
	expect(there,label+": it arrives, lamp green (%.3f) %s"%[rail.headstock,rail.blocked_reason])
	return there

## The chain hauled to its stop with one key: W up, S down.
func whole_chain(way: int, label: String) -> bool:
	if not await take(rail,"lift",label,"Haul"):return false
	var goal: float=rail._lift_max() if way>0 else 0.0
	driver.key(KEY_W if way>0 else KEY_S)
	# The mouse is free: the player looks at the leg while the hands haul.
	driver.look(game.runtime.node("left_leg").global_transform*Vector3(0,3.5,0))
	var ticks:=0;var least:=1.0
	while rail.roll_height_m!=goal and ticks<900:
		await frames(1);ticks+=1
		if ticks%30==0:least=minf(least,seen())
	driver.key(KEY_W if way>0 else KEY_S,false);await let_go();await frames(6)
	expect(rail.roll_height_m==goal and not rail.moving and rail.kit.parts.lift.lamp_state==1,label+": the leg reaches its stop, lamp green (%.3f) %s"%[rail.roll_height_m,rail.blocked_reason])
	expect(least>=.6,label+": %d%% of the leg or more stays in sight"%roundi(least*100))
	print("TURNOVER ",label," ",snappedf(ticks/60.0,.1)," s, least in sight ",snappedf(least,.01))
	return rail.roll_height_m==goal

## The ring hauled hand over hand to its stop.
func whole_roll(way: int, label: String) -> bool:
	var goal: float=180.0 if way>0 else 0.0;var hauls:=0;var least:=1.0
	while rail.roll_deg!=goal and hauls<8:
		hauls+=1
		var from: float=rail.roll_deg
		if not await take(rail,"roll","%s, haul %d"%[label,hauls],"Haul"):return false
		await pull(way*34.0,20,100)
		var share:=seen();least=minf(least,share)
		print("TURNOVER ",label," haul ",hauls," at ",snappedf(rail.roll_deg,.1)," in sight ",snappedf(share,.01)," pitch ",snappedf(rad_to_deg(game.camera.rotation.x),1))
		await let_go();await frames(6)
		expect(not rail.moving and (rail.roll_deg==goal or absf(absf(rail.roll_deg-from)-34.0)<1.0),"%s, haul %d: as far as the arm reaches, and it holds (%.1f to %.1f) %s"%[label,hauls,from,rail.roll_deg,rail.blocked_reason])
	expect(rail.roll_deg==goal and hauls==6 and rail.kit.parts.roll.lamp_state==1,label+": six hauls bring it to its stop, lamp green (%d, %.1f)"%[hauls,rail.roll_deg])
	expect(least>=.5,label+": %d%% of the leg or more stays in sight with a hand on the ring"%roundi(least*100))
	return rail.roll_deg==goal

func walkways(notch: int, label: String) -> bool:
	for side in ["l","r"]:
		var field: String="gallery_"+side
		if rail.get(field)==float(notch):continue
		if not await select(rail,"walkway_"+side,notch,label+" "+side):return false
		for tick in 600:
			if not rail.moving:break
			await frames(1)
		expect(rail.get(field)==float(notch),label+" "+side+": the walkway gets there (%.2f) %s"%[rail.get(field),rail.blocked_reason])
	return rail.gallery_l==float(notch) and rail.gallery_r==float(notch)

## The workshop saved to a file and loaded into a new one, where the leg is now.
func reload(what: String) -> void:
	await step_off();await frames(8)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),what+" saves: "+error)
	var saved: Dictionary=Roundtrip.state(game)
	game.free();await frames(2)
	Save.notice=""
	game=await boot_workshop("",8,{"save_path":PATH})
	stages=Stages.new(game);driver=PlayerDriver.new(game)
	rail=game.equipment.get_equipment("leg_rail");carrier=game.equipment.get_equipment("foot_carrier")
	saved.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(saved,Roundtrip.state(game))
	expect(game.restored_save and differences.is_empty() and game.model.integrity_errors().is_empty(),what+" loads as it was: "+Save.notice+" "+"; ".join(differences))
	DirAccess.remove_absolute(ProjectSettings.globalize_path(PATH))

func run() -> void:
	if not await begin("left_leg_dock"):finish("LEG_TURNOVER_INPUT");return
	print("TURNOVER start ",rail.capture())
	# Before the hip clamp holds the leg: what each control asks for.
	await refused(rail,"kit:roll","Close the hip clamp first.","hip clamp parked: the ring")
	await refused(rail,"kit:lift","Open the foot clamp first.","hip clamp parked: the chain keeps to the foot clamp")
	if not await wheel(1,"hip clamp closed"):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:lift","Release the leg clamps first.","leg clamps closed: the chain")
	await refused(rail,"kit:table","Open the hip clamp and pull back the foot clamp first.","hip clamp closed: the table lever")
	# Closed and opened again at once: nothing is locked in.
	if not await wheel(-1,"hip clamp opened"):finish("LEG_TURNOVER_INPUT");return
	if not await wheel(1,"hip clamp closed again"):finish("LEG_TURNOVER_INPUT");return
	if not await clamps("clamps_left","leg clamps open","Release",-1):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:hip","Close the leg clamps first.","leg on both ends: the wheel")
	await refused(rail,"kit:roll","Raise the leg fully with the foot clamp lift first.","leg low: the ring")
	if not await whole_chain(1,"leg raised"):finish("LEG_TURNOVER_INPUT");return
	await reload("leg raised")
	for side in ["l","r"]:expect(rail.kit_error("walkway_"+side,3)=="Raise the leg and roll it rear up first.","front up: walkway "+side+" stays off HIGH: "+rail.kit_error("walkway_"+side,3))
	if not await walkways(1,"walkways low"):finish("LEG_TURNOVER_INPUT");return
	if not await whole_roll(1,"rolled rear up"):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:lift","Roll the leg front up first.","rear up: the chain")
	await refused(rail,"kit:clamps_left","Lower the leg with the foot clamp lift first.","rear up: the leg clamps")
	if not await walkways(2,"walkways high"):finish("LEG_TURNOVER_INPUT");return
	await refused(rail,"kit:roll","Lower the walkways from HIGH first.","walkways high: the ring")
	await reload("walkways high")
	if not await walkways(1,"walkways low again"):finish("LEG_TURNOVER_INPUT");return
	if not await whole_roll(-1,"rolled front up"):finish("LEG_TURNOVER_INPUT");return
	if not await whole_chain(-1,"leg lowered"):finish("LEG_TURNOVER_INPUT");return
	if not await clamps("clamps_left","leg clamps closed","Close"):finish("LEG_TURNOVER_INPUT");return
	if not await wheel(-1,"hip clamp open for the dock"):finish("LEG_TURNOVER_INPUT");return
	# Back where it began: the foot clamp and the table go on to the dock.
	if await slide(rail,"clamp",float(rail.spec.tailstock.quill.hold)/float(rail.spec.tailstock.quill.engaged),"foot clamp back","Pull"):await settle(rail)
	expect(rail.kit_error("table",3).is_empty(),"after the whole cycle the table goes to the hip: "+rail.kit_error("table",3))
	finish("LEG_TURNOVER_INPUT")
