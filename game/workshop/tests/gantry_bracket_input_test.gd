extends "res://tests/manifold_input_test.gd"
## Both front brackets by hand on the hanging leg. Travel to the front deck is supplied.
## Sample only the closed leaf, including crouched views of the lower holes.
var crouch_cues:=0
const FRONT:=AABB(Vector3(-2,5.5,-3),Vector3(4,3.2,3.5))


func deck(point: Vector3, eye: float) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var body:=PhysicsShapeQueryParameters3D.new();var capsule:=CapsuleShape3D.new();capsule.radius=.3;capsule.height=1.7;body.shape=capsule
	body.collision_mask=game.WORLD_MASK;body.exclude=[game.player.get_rid()]
	for dz in range(0,10):
		for dx in range(-21,22):
			var feet:=Vector3(point.x+dx*.08,8.44,24.42-dz*.09)
			if (feet+Vector3.UP*eye).distance_to(point)>float(game.REACH)-.02:continue
			var ray:=PhysicsRayQueryParameters3D.create(feet+Vector3.UP*.08,feet+Vector3.DOWN*.08,game.WORLD_MASK,[game.player.get_rid()])
			var hit:=space.intersect_ray(ray)
			if hit.is_empty() or hit.normal.y<.9 or absf(hit.position.y-8.4)>.005:continue
			body.transform=Transform3D(Basis.IDENTITY,feet+Vector3(0,.95,0))
			if space.intersect_shape(body,1).is_empty():found.append(feet)
	return found

func run() -> void:
	await brackets()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("GANTRY_BRACKET_INPUT")

func brackets() -> void:
	if not await start("left_leg_hung"):return
	bind();driver=PlayerDriver.new(game)
	expect(rail.at_home() and game.model.milestone("pelvis","left_leg_secured"),"the pins are home and the rig has withdrawn")
	for kind in ["washer","h-24090"]:
		if not await pocketed(kind,mini(AssemblyModel.STACK_LIMIT,game.model.count_at(kind,"bin"))):return
	for side in ["outer","inner"]:
		var sid: String=side+"_front_bracket"
		var kind: String=game.model.slot_definition(LEG,sid).accepts
		game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return sid in page.get("slots",[])))
		await frames(3)
		if side=="outer" and not await shut_again(sid):return
		expect(not filled(sid) and asks(sid)=="fit" and game.model.held_item().is_empty(),"empty hands, fetch "+kind)
		scene=await looked(FRONT)
		if not await take_from_bin(kind):return
		var at: Vector3=game.player.global_position
		expect(await driver.walk(at+Vector3.BACK*2.2,220) and not game.model.held_item().is_empty(),"carry "+kind+" out of the end bay")
		if not await seat_from_deck(sid):return
		var held: String=game.equipment.removal_gate_error("pelvis","cylinder_3/lower_pin")
		expect(held.begins_with("Held by the "),"the fitted bracket keeps the pin home: "+held)
		scene=await looked(FRONT)
		for n in range(1,5):
			var washer: String=sid+"/washer_"+str(n)
			var bolt: String=sid+"/bolt_"+str(n)
			if n==1:
				driver.select_kind("h-24090");await frames(3)
				var wrong: String=game.model.placement_error(LEG,bolt,game.model.slot_definition(LEG,bolt).pose_source)
				expect(wrong=="Washer first" and not filled(bolt),"a bolt waits for its washer: "+wrong)
			driver.select_kind("washer");await frames(3)
			if not await seat_from_deck(washer):return
			driver.select_kind("h-24090");await frames(3)
			if not await seat_from_deck(bolt):return
			if side=="outer" and n==2:await half_saved(sid)
		expect(asks(sid)=="done","four pairs finish "+sid)
	expect(crouch_cues>0,"standing, the lower holes ask to crouch: %d"%crouch_cues)
	expect(game.model.integrity_errors().is_empty(),"both brackets stay on the pinned leg")

func seat_from_deck(sid: String) -> bool:
	var point: Vector3=game.components.slot_point(LEG,sid)
	var feet: Array[Vector3]=[]
	var low:=false
	for height in [STAND,CROUCH]:
		var candidates:=deck(point,height)
		var clear:=candidates.filter(func(at):return open_view(at,sid,scene,height))
		print("BRACKET_SIGHT ",sid," eye ",height," clear ",clear.size()," of ",candidates.size())
		if clear.size()>feet.size():feet=clear;low=height==CROUCH
		if feet.size()>=10:break
	expect(feet.size()>=10,sid+" visible from the front deck")
	if feet.is_empty():return false
	feet.sort_custom(func(a,b):return a.z<b.z if a.z!=b.z else absf(a.x-point.x)<absf(b.x-point.x))
	driver.stage_pose("front leaf",feet[0]);await frames(5)
	if low:await told_to_crouch(sid,feet[0],point)
	if game.crouched!=low:driver.tap(KEY_C);await frames(14)
	driver.look(game.camera.global_position+Vector3.FORWARD*3);await frames(3)
	var guide=game.manual_placement_guidance
	var glow: Color=guide.material.get_shader_parameter("glow_color")
	var targets: Array=guide.placements().map(func(goal):return goal.get("sid",""))
	expect(sid in targets and glow.is_equal_approx(Color(game.SNAP_DISTANT_COLOR,1.0)) and guide.component_ghosts.any(func(ghost):return ghost.visible),sid+" amber before aim: "+str(targets))
	for spot in feet.slice(0,8):
		driver.stage_pose("front leaf",spot);await frames(3)
		driver.look(point);await frames(4)
		if game.target.get("sid","")!=sid:continue
		expect(game.player.is_on_floor() and absf(game.player.global_position.y-8.4)<.03 and game.crouched==low,"on the closed deck at "+sid)
		expect(game.ghost.visible and game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR),sid+" green before click")
		driver.click();await frames(3)
		if filled(sid):
			if low:driver.tap(KEY_C);await frames(13)
			return true
	expect(false,sid+" can be fitted from the front deck: "+str(game.hud.target_label.text))
	return false

## The player opened the lower gantry again: the brackets' own deck hangs down, so the page lights Close first.
func shut_again(sid: String) -> bool:
	expect(stages.gantry_front("lower",true).is_empty(),"the lower gantry is open again");await frames(4)
	var guide=game.manual_control_guidance
	guide.refresh();guide.update()
	var lit: Array=guide.machine.manual_control_entries(guide.objective).map(func(entry):return entry.action) if is_instance_valid(guide.machine) else []
	expect(deck(game.components.slot_point(LEG,sid),STAND).is_empty() and asks(sid)=="lower_close" and lit==["lower_close"],"with no deck to stand on, the gantry's Close glows: %s %s"%[asks(sid),lit])
	return await press_front("lower","close")

## Standing where only a crouched player reaches, the prompt says so and never sends them closer.
func told_to_crouch(sid: String, feet: Vector3, point: Vector3) -> void:
	if game.crouched:driver.tap(KEY_C);await frames(14)
	driver.look(point);await frames(4)
	var said: String=str(game.hud.target_label.text).get_slice("\n",1) if game.target.get("sid","")==sid else ""
	var reached: bool=game.camera.global_position.distance_to(point)<=float(game.REACH)
	print("CROUCH_CUE ",sid," standing at ",feet.snappedf(.01)," in reach ",reached," says '",said,"'")
	expect(said!="Get closer" and (said=="Crouch" or reached or game.target.get("sid","")!=sid),sid+" asks a standing player to crouch: "+said)
	if said=="Crouch":crouch_cues+=1

func half_saved(sid: String) -> void:
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),"save half fastened: "+error)
	var before: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	var differences: Array=Roundtrip.differences(before,Roundtrip.state(loaded))
	var slots: Dictionary=loaded.model.assemblies[LEG].slots
	expect(loaded.restored_save and differences.is_empty() and loaded.model.integrity_errors().is_empty(),"reload on the leaf: "+str(differences))
	expect(not str(slots[sid+"/bolt_2"]).is_empty() and str(slots[sid+"/washer_3"]).is_empty(),"two bolts still to fit")
	loaded.get_parent().free();await frames(2)

## Where the player stands to press a front's button: on the hinge apron, facing it.
func feet_at(front_name: String) -> Vector3:
	var station: Dictionary=game.equipment.get_equipment("workshop_access").stations[front_name]
	return Vector3(station.head.x,8.44,station.head.z)+(station.button as Node3D).global_basis.z.slide(Vector3.UP).normalized()*.85

func press_front(front_name: String, way: String) -> bool:
	var access: Node=game.equipment.get_equipment("workshop_access")
	driver.stage_pose("the %s gantry's button"%front_name,feet_at(front_name));await frames(4)
	driver.look(access.stations[front_name].head);await frames(4)
	expect(game.player.is_on_floor() and game.target.get("action","")==front_name+"_"+way,"the button offers %s: %s"%[way,str(game.target.get("action","none"))])
	driver.tap(KEY_E);await frames(3)
	var error: String=stages.settle(access)
	expect(error.is_empty() and (access.front_opened(front_name) if way=="open" else access.front_closed(front_name)),"E at the button works the %s gantry: %s %s"%[front_name,way,error+str(game.hud.toast_label.text) if game.hud.get("toast_label")!=null else error])
	return checks.back().passed
