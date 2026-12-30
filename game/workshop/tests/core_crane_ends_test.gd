extends "res://tests/kit/stage_section.gd"
## The crane's bridge and yoke on the core, from the rig into the
## chest: the yoke comes on from behind the flange and leaves the same way, its
## fingers stand in the flange's upper notches, and the whole trip runs clear.
## The built shell keeps all its parts in transit.
const Save = preload("res://scripts/workshop_save.gd")
var guide: Node
var crane: Node

func run() -> void:
	if not await start("core"):return
	guide=game.equipment.get_equipment("core_guide");crane=game.equipment.get_equipment("service_crane")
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
	var error: String=dock_core()
	expect(error.is_empty(),"the core rides into the chest and is bolted and connected: "+error)
	await frames(80)
	expect(game.model.assemblies.power_core.parent=="chest" and guide.secured(),"docked")
	expect(not guide.panel.visible,"nor once the core is bolted in")
	var hinge := game.equipment.get_equipment("backpack_hinge") as Node
	expect(not hinge.source_cols.is_empty(),"backpack sources available for the closure sweep")
	error=hinge.motion_error(1,[1.0,1.0])
	expect(error.is_empty(),"backpack clears the mounted door and rear hardware: "+error)
	print("CORE_CRANE_ENDS ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	var ok: bool=checks.all(func(c):return c.passed)
	game.free();quit(0 if ok else 1)

## The core's stage from here on (build_stages.gd _core).
func dock_core() -> String:
	var error: String=stages.gantry_front("upper",true)
	if error.is_empty():error=stages._commands(crane,["up","go:receiver","down"])
	if not error.is_empty():return error
	expect(guide.panel.visible and guide.controls().any(func(entry):return entry.action=="advance"),"the guide's buttons are there while they can move the core")
	error=stages.command(guide,"advance")
	if not error.is_empty():return error
	var state: Dictionary=crane.capture()
	state.endpoints[crane.END_IDS[crane.POINT_IDS.find("core_front")]]={"state":"stowed","point":""};crane.apply(state)
	for action in ["advance","bolt:0","bolt:1","bolt:2","bolt:3","connection"]:
		if action!="advance":
			var entries: Array = guide.controls().filter(func(entry):return entry.action==action)
			var prompt := ["Rear plug","Connect"] if action=="connection" else ["Core bolt","Fasten"]
			expect(not entries.is_empty() and [entries[0].label,entries[0].verb]==prompt,"named control "+action)
		error=stages.command(guide,action)
		if not error.is_empty():return error
	return stages._park()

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
