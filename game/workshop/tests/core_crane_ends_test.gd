extends "res://tests/backpack_struts_input_test.gd"
## The core from the rig into the chest and home: the crane's yoke comes on from behind
## the flange and leaves the same way, its fingers in the flange's upper notches; held C on
## the platform drives the core in and held Space back, the whole way; the bolts and the
## plug are worked from the rear rope. The flight to the chest is supplied.
const Save = preload("res://scripts/workshop_save.gd")
const Roundtrip = preload("res://tests/kit/save_roundtrip.gd")
const PATH := "user://core-half-in.json"
## Where the way is blocked: the platform's front edge, past the guide's first stop.
const POST := .30
var guide: Node

func run() -> void:
	if not await start("core"):return
	hang();guide=game.equipment.get_equipment("core_guide")
	var old: Dictionary = game.save.snapshot()
	old.model.assemblies.core = {"location":"support:core_store"}
	old.equipment.service_crane.task = "core_store"
	var slot := Save.new(game,"user://old-core-%s.json"%OS.get_process_id())
	expect(slot.write(old).is_empty() and not slot.load_saved() and not FileAccess.file_exists(slot.path),"retired core stock is refused without conversion")
	Save.delete(slot.path)
	var controls: Node = game.equipment.get_equipment("core_controls")
	for owner in ["core_lever","core_heart"]:
		for page in game.runtime.definition(owner).manual:
			for row in page.objectives:
				var stroke: String = row.get("completed_by",{}).get("turned","")
				if not stroke.begins_with("spin.H-"):continue
				var entries: Array[Dictionary] = []
				controls._offer(entries,owner+":"+stroke)
				var kind: String = game.model.slot_definition(owner,stroke.get_slice(".",1)).accepts
				expect(entries.size()==1 and entries[0].label==game.components.title(kind),"stock title for "+stroke)
	controls.made.erase(controls.LOCKED)
	controls.made.erase(controls.CLOSED)
	expect(crane._ready_error("core")=="Shut the door","shut before locking")
	controls.finish(controls.CLOSED)
	expect(crane._ready_error("core")=="Throw the door lever","lock before pickup")
	controls.finish(controls.LOCKED)
	model_fit()
	var pieces: Array=solids(game.runtime.node("power_core")).map(func(col):return col.get_meta("physical_uid"))
	expect(game.equipment.get_equipment("module_supports").template=="core","the shell left the core's inserts on the rig")
	expect(stages.command(crane,"pickup").is_empty() and settle(crane) and stages.command(crane,"down").is_empty() and settle(crane),"the crane comes back down over the core")
	await frames(3)
	var hanging: Vector3=local(guide.yoke.global_position)
	expect(hanging.y>.4,"the yoke hangs over the core: %s"%hanging)
	supply_rig(crane,true)
	var behind:=INF;var low:=false
	for tick in 90:
		await frames(1)
		var at:=local(guide.yoke.global_position)
		# Below its own finger tips' height it must still be clear behind the flange.
		if at.y<.05 and not low:low=true;behind=at.z
	expect(low and behind>.12,"it comes down %.2f m behind the flange"%behind)
	expect(local(guide.yoke.global_position).length()<.001,"then slides home: %s"%local(guide.yoke.global_position))
	expect(crane.end_nodes.magnet_b.global_position.distance_to(game.runtime.node("power_core").global_transform*Vector3(0,.545,1.245))<.01,"the magnet holds its back")
	expect(not guide.panel.visible and not guide.controls().any(func(entry):return entry.action=="advance"),"no button box hangs behind the chest before the core comes")
	var error: String=stages.gantry_front("upper",true)
	if error.is_empty():error=stages._commands(crane,["up","go:receiver","down"])
	expect(error.is_empty() and guide.active and guide.travel==0,"the crane sets the core down on its guide: "+error)
	if guide.active and await drive_in():
		expect(ride.request("magnets").is_empty() and crane.attached_count()==0,"the platform's switch lets the core go: "+ride.release_error())
		await hold_key(KEY_SPACE,func():return ride.phase=="fly",400)
		expect(ride.phase=="fly","and the empty hook lifts away: "+ride.blocked_reason)
		ride.controls_ui.shut()
		ride.end_flight()
		error=stages.command(crane,"go:park")
		expect(error.is_empty(),"the crane goes home: "+error)
		await fasten()
	expect(game.model.assemblies.power_core.parent=="chest_base" and guide.secured(),"docked")
	expect(not guide.panel.visible,"nor once the core is bolted in")
	backpack_closes(pieces)
	finish_as("CORE_CRANE_ENDS")

## All the way in on the platform's keys, with a stop, a way back, something in the way and a reload.
func drive_in() -> bool:
	expect(guide_faults().is_empty(),"the hanger, the rider and the platform go in clear: "+str(guide_faults()))
	await board()
	await hold_key(KEY_C,func():return guide.travel>.3,300)
	var at: float=guide.travel
	await frames(20)
	expect(at>.3 and guide.travel==at,"held C drives it in and letting go stops it: %.2f"%at)
	expect(lit(),"its place in the chest stays lit and the lamps amber")
	switch_refused("Keep the front magnet on")
	# The first stop: the front magnet lets go and the rig folds, C still held.
	await hold_key(KEY_C,func():return guide.travel>.95,900)
	expect(guide.travel>.95 and is_equal_approx(guide.rig,1) and not guide.has_point("core_front"),"one hold takes it past the first stop: %.2f %s"%[guide.travel,panel_said])
	switch_refused("Keep the rear magnet on")
	await hold_key(KEY_SPACE,func():return guide.travel<.75,900)
	expect(guide.travel<.75 and guide.rig==0 and guide.has_point("core_front") and game.model.assemblies.power_core.location=="support:crane_rigging","held Space brings it back past that stop, onto both magnets: %.2f %s"%[guide.travel,panel_said])
	var post := StaticBody3D.new();var box := CollisionShape3D.new();box.shape=BoxShape3D.new();box.shape.size=Vector3.ONE*.2
	post.add_child(box);game.add_child(post)
	var seat: Vector3=ride._deck_transform(guide.beam_pose(guide.load_pose(guide.spec.travel),1))*ride.platform.position
	post.global_position=seat+Vector3(0,.15,POST-ride.DECK_HALF);await frames(3)
	var faults := guide_faults()
	expect(not faults.is_empty() and faults[-1].begins_with("the platform") and faults.all(func(text):return "on the guide's way in to the seat" in text),"the check finds what stands in the platform's and its rider's way past the first stop: "+str(faults))
	await hold_key(KEY_C,func():return not panel_said.is_empty(),900)
	expect(guide.travel>guide.spec.capture and guide.travel<guide.spec.travel and not panel_said.is_empty(),"and the core stops short of it, saying so: %.2f %s"%[guide.travel,panel_said])
	post.free();await frames(3)
	if not await reload():return false
	await board()
	await hold_key(KEY_C,func():return crane._installed(),900)
	expect(crane._installed() and is_equal_approx(guide.travel,guide.spec.travel),"held C seats it, %.2f of %.2f m: %s"%[guide.travel,guide.spec.travel,panel_said])
	expect(guide.controls().filter(func(entry):return entry.action.begins_with("bolt:")).all(func(entry):return [entry.label,entry.verb]==["Core bolt","Fasten"]),"its four bolts are offered")
	return crane._installed()

func lit() -> bool:return ride.ghost.visible and ride.load_ghost.global_position.distance_to(guide.load_pose(guide.spec.travel).origin)<.01 and ride.lamp_state=="amber"

func switch_refused(reason: String) -> void:
	expect(ride.request("magnets")==reason and ride.release_error()==reason,"the magnets stay on, saying: "+ride.release_error())

## Saved part-way in and loaded into a fresh workshop: the core, its rig and the rider are where they were.
func reload() -> bool:
	var at: float=guide.travel;var stood: Vector3=game.player.global_position
	var before: Dictionary=Roundtrip.state(game)
	var error: String=Save.new(game,PATH).write(game.save.snapshot())
	game.free()
	game=await boot_workshop("",8,{"save_path":PATH});Save.delete(PATH)
	stages=Stages.new(game);hang();guide=game.equipment.get_equipment("core_guide")
	var changed: Array[String]=Roundtrip.differences(before,Roundtrip.state(game))
	expect(error.is_empty() and game.restored_save and changed.is_empty(),"saved %.2f m in, it loads as it was: %s%s"%[at,error,"; ".join(changed).left(300)])
	expect(ride.rider()!=null and game.player.global_position.distance_to(stood)<.1 and lit(),"the rider is still aboard and the core's place still lit: "+str(game.player.global_position))
	return guide.travel==at

## The bolts and the plug, each with E from the rear rope that reaches it.
func fasten() -> void:
	if await clip_in("rear_12.4") and await work(["bolt:0"]) and await climb_out() and await clip_in("rear_13.6"):
		await work(["bolt:1","bolt:2","bolt:3","connection"])

func work(actions: Array) -> bool:
	for action in actions:
		var entries: Array=guide.controls().filter(func(entry):return entry.action==action)
		var cue: Node=game.manual_control_guidance
		expect(not entries.is_empty() and cue.machine==guide and action in guide.manual_control_actions(cue.objective) and not cue.visible_controls.is_empty(),action+" is offered and glows: "+str(cue.objective))
		if entries.is_empty():return false
		var missed: String=await aim(entries[0].point,func():return game.target.get("controller")==guide and game.target.get("action","")==action)
		expect(missed.is_empty(),action+" is in reach and sight on the rope: "+missed)
		if not missed.is_empty():return false
		driver.tap(KEY_E);driver.key(KEY_W,false);await frames(3)
		expect(guide.connected if action=="connection" else guide.bolts[int(action.get_slice(":",1))],"E works "+action)
	return true

func solids(body: Node) -> Array:return body.get_children().filter(func(col):return col is CollisionShape3D and not col.disabled and col.has_meta("physical_uid"))

## The backpack swings shut past the docked core's door and flange. What it meets of the chest is its own stage's.
func backpack_closes(pieces: Array) -> void:
	var body: CollisionObject3D=game.runtime.node(game.model.top_level("chest_base"))
	var docked: Array=solids(body).filter(func(col):return col.get_meta("physical_uid") in pieces)
	expect(pieces.size()>50 and docked.size()==pieces.size(),"every solid of the core is on the robot: %d of %d"%[docked.size(),pieces.size()])
	var bounds: Array=docked.map(func(col):return col.global_transform*MotionSweep.local_bounds(col.shape))
	var shapes: Array[Dictionary]=[];var home: Transform3D=game.runtime.node(pack.spec.uid).global_transform.affine_inverse()
	for col in pack.source_cols.values():MotionSweep.collect_shapes(col,home,shapes)
	var met := {}
	for step in 41:
		var pose: Transform3D=pack.load_pose(step/40.0)
		for entry in shapes:
			var box: AABB=pose*entry.transform*MotionSweep.local_bounds(entry.shape)
			for i in docked.size():
				if box.intersects(bounds[i]):met[docked[i].get_meta("physical_uid")]=true
	expect(not shapes.is_empty() and met.is_empty(),"the backpack closes past the core's door and flange: "+str(met.keys()))

func local(at: Vector3) -> Vector3:return game.runtime.node("power_core").global_transform.affine_inverse()*at

## Drawn sizes: the pads are on top of the drum under the bridge's shoes, and no
## metal of the flange stands where the yoke's fingers go.
func model_fit() -> void:
	var pad := game.runtime.node("core_pad_near") as Node3D
	var box: AABB=game.runtime.node("power_core").global_transform.affine_inverse()*pad.global_transform*SolidHandling.bounds(pad)
	expect(box.position.y>.25 and box.end.y<.456,"the pads lie across the top of the drum: %s"%box)
	var body: CollisionObject3D=game.runtime.node("power_core")
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	for entry in guide.yoke_shapes.slice(1,3):
		var query:=PhysicsShapeQueryParameters3D.new();query.shape=entry.shape;query.transform=body.global_transform*entry.transform
		var hits: Array=space.intersect_shape(query,8).filter(func(hit):return hit.collider==body)
		expect(hits.is_empty(),"a finger stands clear in its notch")
