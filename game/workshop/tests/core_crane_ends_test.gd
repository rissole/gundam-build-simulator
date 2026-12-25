extends "res://tests/kit/stage_section.gd"
## The crane's bridge and yoke on the core, from its stand over the rig into the
## chest: the yoke comes on from behind the flange and leaves the same way, its
## fingers stand in the flange's upper notches, and the whole trip runs clear.
var guide: Node
var crane: Node

func run() -> void:
	if not await start("core"):return
	guide=game.equipment.get_equipment("core_guide");crane=game.equipment.get_equipment("service_crane")
	model_fit()
	expect(command(game.equipment.get_equipment("module_supports"),"template:core"),"the core's inserts go on")
	expect(stages._transfer("core_store").is_empty() and stages._park().is_empty(),"the crane brings the core to the rig")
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
	expect(crane.end_nodes.magnet_b.global_position.distance_to(game.runtime.node("core").global_transform*Vector3(0,.545,1.245))<.01,"the magnet holds its back")
	var error: String=dock_core()
	expect(error.is_empty(),"the core rides into the chest and is bolted and connected: "+error)
	await frames(80)
	expect(game.model.assemblies.core.parent=="chest" and guide.secured(),"docked")
	print("CORE_CRANE_ENDS ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	var ok: bool=checks.all(func(c):return c.passed)
	game.free();quit(0 if ok else 1)

## The core's stage from here on (build_stages.gd _core).
func dock_core() -> String:
	var error: String=stages.gantry_front("upper",true)
	if error.is_empty():error=stages._commands(crane,["up","go:receiver","down"])
	if not error.is_empty():return error
	error=stages.command(guide,"advance")
	if not error.is_empty():return error
	var state: Dictionary=crane.capture()
	state.endpoints[crane.END_IDS[crane.POINT_IDS.find("core_front")]]={"state":"stowed","point":""};crane.apply(state)
	for action in ["advance","bolt:0","bolt:1","bolt:2","bolt:3","connection"]:
		error=stages.command(guide,action)
		if not error.is_empty():return error
	return stages._park()

func local(at: Vector3) -> Vector3:return game.runtime.node("core").global_transform.affine_inverse()*at

## Drawn sizes: the pads are on top of the drum under the bridge's shoes, and no
## metal of the flange stands where the yoke's fingers go.
func model_fit() -> void:
	var pads: MeshInstance3D=game._mesh("PC-LIFT__001")
	var box: AABB=pads.get_aabb();pads.free()
	expect(box.position.y>.25 and box.end.y<.456,"the pads lie across the top of the drum: %s"%box)
	var body: CollisionObject3D=game.runtime.node("core")
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	for entry in guide.yoke_shapes.slice(1,3):
		var query:=PhysicsShapeQueryParameters3D.new();query.shape=entry.shape;query.transform=body.global_transform*entry.transform
		var hits: Array=space.intersect_shape(query,8).filter(func(hit):return hit.collider==body)
		expect(hits.is_empty(),"a finger stands clear in its notch")
