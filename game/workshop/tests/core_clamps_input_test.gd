extends "res://tests/kit/rig_input_section.gd"
## The power core's lid clamps on the heavy module rig by real input, from the
## INSERT button round to the button post: fitted raised and aside, swung over the
## lid by the grip and left part-way, pressed down and raised by the buttons, and
## every refusal between them, the crane's included.
const Clamps = preload("res://scripts/core_clamps.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const Limits = preload("res://tests/kit/layout_limits.gd")
## The stage's floor once INSERT is pressed, measured 2026-12-26: lower only.
const ISLANDS := 66
const GAPS := 10
var supports: Node
var lid: Node
var crane: Node

func run() -> void:
	if not await begin("core_shell"):return
	supports=game.equipment.get_equipment("module_supports")
	lid=game.equipment.get_equipment("core_clamps")
	crane=game.equipment.get_equipment("service_crane")
	await gates()
	await platform_in_the_way()
	await fit_inserts()
	await swing_over()
	await buttons()
	await with_the_core()
	finish_clamps()

func finish_clamps() -> void:
	var failed := checks.filter(func(check):return not check.passed).size()
	print("CORE_CLAMPS_INPUT ","PASS " if failed==0 else "FAIL ",checks.size()," checks")
	game.free();quit(1 if failed else 0)

func insert() -> Dictionary:
	for entry in supports.controls():
		if entry.get("cycle_templates",false):return entry
	return {}

func aim_insert() -> void:
	driver.stage_aim("in front of INSERT",insert().point,Vector3(-1.05,.05,12.0))
	await frames(2)

func gates() -> void:
	expect(supports.template!="core" and not lid.fitted and lid.controls().is_empty() and not lid.rig.is_visible_in_tree(),"no clamps before the core's inserts are on")
	expect(supports.action_error("template:backpack")=="Crane the power core into the chest first.","the backpack's inserts wait for the core: "+supports.action_error("template:backpack"))
	expect(crane._ready_error("backpack_store")=="Crane the power core into the chest first.","the backpack's trip waits for the core: "+crane._ready_error("backpack_store"))
	# Setup: the chest with one waist bolt out.
	var slots: Dictionary=game.model.assemblies.pelvis.slots
	var bolt := ""
	for sid in game.runtime.definition("pelvis").milestones.chest_secured:
		if sid!="chest":bolt=sid
	var held: String=slots[bolt];slots[bolt]=""
	supports.template="chest";supports._pose()
	await aim_insert()
	expect(prompt().detail==supports.CHEST_FIRST and prompt().key.is_empty(),"INSERT names the chest's bolts: "+_said(prompt()))
	slots[bolt]=held
	await aim_insert()
	expect(prompt().key=="E" and prompt().name.contains("core"),"with the chest bolted on INSERT offers the core's inserts: "+_said(prompt()))

## The button post comes up out of the floor: a platform parked there would be shut in.
func platform_in_the_way() -> void:
	var platform: Node=game.equipment.get_equipment("mobile_platform")
	var home: Dictionary=platform.capture()
	var parked: Dictionary=home.duplicate(true)
	parked.position=[Clamps.POST.x,0.0,Clamps.POST.z+.4]
	platform.apply(parked);platform.force_update_transform()
	await aim_insert()
	expect(prompt().detail=="Move the mobile platform away from the heavy module rig first." and prompt().key.is_empty(),"INSERT names the platform in the way: "+_said(prompt()))
	var lit: Array=game.equipment.refusal_controls(prompt().detail)
	expect(lit.size()==1 and lit[0].controller==platform,"and its Operate button is what lights")
	driver.tap(KEY_E);await frames(3)
	expect(supports.template!="core" and not lid.fitted,"E leaves the inserts as they are")
	await every_parking_spot(platform,home)
	platform.apply(home);platform.force_update_transform()
	await aim_insert()
	expect(prompt().key=="E","with the platform away INSERT works: "+_said(prompt()))

## Wherever a platform can stand by the rig, either INSERT is refused or nothing
## of the core's inserts comes up through it.
func every_parking_spot(platform: Node, home: Dictionary) -> void:
	driver.stage_pose("away",Vector3(-6,.05,3.4))
	var spots: Array=[]
	for yaw in [0.0,45.0,90.0,135.0,180.0]:
		for x in range(32,56,2):
			for z in range(106,140,2):
				var at: Dictionary=home.duplicate(true);at.position=[x*.1,0.0,z*.1];at.yaw=deg_to_rad(yaw)
				platform.apply(at);platform.force_update_transform()
				if _crosses(platform):continue
				await frames(1)
				spots.append([at,lid.place_error()])
	supports.template="core";supports._pose();await frames(4)
	var shut := 0
	var missed: Array=[]
	for spot in spots:
		platform.apply(spot[0]);platform.force_update_transform()
		if not _crosses(platform):continue
		shut+=1
		if spot[1].is_empty():missed.append(spot[0].position+[spot[0].yaw])
	expect(shut>0 and missed.is_empty(),"of %d parking spots by the rig INSERT is refused at all %d its inserts would cross; missed %d: %s"%[spots.size(),shut,missed.size(),missed.slice(0,6)])
	platform.apply(home);supports.template="chest";supports._pose();await frames(4)

func _crosses(platform: Node) -> bool:
	var shapes: Array[Dictionary]=[];Sweep.collect_shapes(platform,Transform3D.IDENTITY,shapes)
	var query:=PhysicsShapeQueryParameters3D.new()
	query.collision_mask=PhysicsLayers.ALL;query.margin=0.0
	var skip: Array[RID]=[game.player.get_rid()];Sweep.collect_rids(platform,skip);query.exclude=skip
	for entry in shapes:
		query.shape=entry.shape;query.transform=entry.transform
		for hit in game.get_world_3d().direct_space_state.intersect_shape(query,8):
			if not str(hit.collider.get_path()).to_lower().contains("floor"):return true
	return false

func fit_inserts() -> void:
	driver.tap(KEY_E);await frames(3)
	expect(supports.template=="core" and lid.fitted and lid.rig.is_visible_in_tree() and lid.lift==1 and lid.swing==1,"the clamps come with the inserts, raised and aside")
	# What the core's page puts on the floor, on top of the stage as it starts (layout_limits.gd).
	var layout: Dictionary=Limits.measure(Limits.obstacles(game))
	var most: int=ISLANDS+Limits.machine_islands(game,layout)
	expect(layout.islands<=most and layout.gaps.size()<=GAPS,"with the inserts on: %d islands (at most %d), %d narrow gaps (at most %d) %s"%[layout.islands,most,layout.gaps.size(),GAPS,layout.gaps.map(Limits._line)])
	print("CORE_LAYOUT ",layout.islands," ",layout.gaps.size())
	expect(lid.crane_error().is_empty() and supports.receiving_error("core","bulky_fixture").is_empty(),"the crane may bring the core")
	expect(await driver.walk(Vector3(1.5,.05,10.6)) and await driver.walk(Clamps.ASIDE_STAND),"a person walks from INSERT to the lid, now at "+str(game.player.global_position))
	await refused(lid,"kit:bar",Clamps.CORE_FIRST,"the bar with no core on the rig",true)
	await refused(lid,"kit:down",Clamps.CORE_FIRST,"Down with no core on the rig")
	# Setup: the core stands on the rig, as the crane leaves it.
	game.model.assemblies.core.location="support:bulky_fixture";supports.source_release=0.0;supports._pose()
	await frames(4)
	await refused(lid,"kit:down",Clamps.OVER_FIRST,"Down with the arms aside",true)

## Takes hold of the bar's grip and hauls it round on foot: aside with W and D,
## back over the lid with S and A, the eyes on where the grip is to go.
func haul_bar(over: bool, until: float) -> void:
	if not await approach(lid,"kit:bar","the bar"):return
	expect(prompt().verb=="Swing","the grip offers Swing: "+_said(prompt()))
	driver.key(KEY_E);await frames(2)
	var keys: Array=[KEY_S,KEY_A] if over else [KEY_W,KEY_D]
	var to: Vector3=Clamps.STAND if over else Clamps.ASIDE_STAND
	for code in keys:driver.key(code)
	var walking := true
	for tick in 600:
		var off: Vector3=game.player.global_position-to;off.y=0
		if walking and (off.x>0 if over else off.x<0):
			walking=false
			for code in keys:driver.key(code,false)
		driver.look(lid.riser.to_global(Clamps.RigKit.at("core_clamps","Hand").origin+lid._aside(0.0 if over else 1.0)))
		await frames(1)
		if (lid.swing<=until if over else lid.swing>=until):break
	for code in keys:driver.key(code,false)
	driver.key(KEY_E,false);await frames(2)

func swing_over() -> void:
	await haul_bar(true,.5)
	var left: float=lid.swing
	await frames(20)
	expect(left<.55 and left>.2 and lid.swing==left,"let go part-way the arms stay: %.2f"%lid.swing)
	expect(supports.source_error("core")==Clamps.ASIDE_FIRST,"the crane won't come down past them: "+supports.source_error("core"))
	await refused(lid,"kit:down",Clamps.OVER_FIRST,"Down with the arms part-way")
	await haul_bar(true,0.0)
	expect(lid.swing==0.0,"the arms stand over the lid: %.3f"%lid.swing)

func buttons() -> void:
	if not await press(lid,"kit:down","Down","Press down"):return
	await frames(40)
	var part: float=lid.lift
	driver.tap(KEY_E);await frames(30)
	var stopped: float=lid.lift
	await frames(20)
	expect(part<1 and stopped>0 and lid.lift==stopped,"a second press stops the clamps on the way: %.2f"%stopped)
	await refused(lid,"kit:bar",Clamps.RAISE_FIRST,"the bar with the clamps part-way down")
	await save_part_way()
	if not await press(lid,"kit:down","Down again","Press down"):return
	await travel(300,func():return lid.lift<=0.0)
	expect(lid.lift==0.0 and lid.kit_lamp("up")==1,"the clamps come home on the lid")
	expect(supports.source_error("core")==Clamps.RAISE_FIRST,"the crane names the first thing to do: "+supports.source_error("core"))
	if not await press(lid,"kit:up","Up","Raise"):return
	await travel(300,func():return lid.lift>=1.0)
	expect(lid.lift==1.0,"Up raises them")

func save_part_way() -> void:
	var data: Dictionary=lid.capture()
	expect(lid.validate(data).is_empty(),"part-way down is a valid save")
	lid.apply({"version":1,"lift":1.0,"swing":1.0});lid.apply(data)
	expect(lid.capture()==data,"and comes back as it was")
	expect(not lid.validate({"version":1,"lift":.5,"swing":.5}).is_empty(),"down beside the core is not")

func with_the_core() -> void:
	if not await press(lid,"kit:down","Down on the core","Press down"):return
	await travel(300,func():return lid.lift<=0.0)
	expect(lid.lift==0.0,"the heads come down onto the core: "+lid.blocked_reason)
	expect(supports.source_error("core")==Clamps.RAISE_FIRST,"clamped, the core can't be lifted: "+supports.source_error("core"))
	if not await press(lid,"kit:up","Up off the core","Raise"):return
	await travel(300,func():return lid.lift>=1.0)
	expect(supports.source_error("core")==Clamps.ASIDE_FIRST and crane._ready_error("core")==Clamps.ASIDE_FIRST,"with the clamps over it the crane waits: "+crane._ready_error("core"))
	await haul_bar(false,1.0)
	expect(lid.swing==1.0,"the arms swing aside over the core: %.3f %s"%[lid.swing,lid.blocked_reason])
	expect(supports.source_error("core").is_empty(),"and the core is free to lift: "+supports.source_error("core"))
	# Setup: a core whose build isn't finished.
	var supplied: Array=game.model.definitions.assemblies.core.supplied_milestones
	supplied.erase("built")
	expect(supports.source_error("core")==supports.CORE_UNBUILT and crane._ready_error("core")==supports.CORE_UNBUILT,"an unbuilt core can't be lifted: "+crane._ready_error("core"))
	supplied.append("built")
