extends "res://tests/kit/stage_section.gd"
## The crane's bridge and yoke on the core, from its stand over the rig into the
## chest: the yoke comes on from behind the flange and leaves the same way, its
## fingers stand in the flange's upper notches, and the whole trip runs clear.
## The finished shell gives up the rig to it and stands on its stand meanwhile.
const Save = preload("res://scripts/workshop_save.gd")
var guide: Node
var crane: Node

func run() -> void:
	if not await start("core"):return
	guide=game.equipment.get_equipment("core_guide");crane=game.equipment.get_equipment("service_crane")
	model_fit()
	expect(game.equipment.get_equipment("module_supports").template=="core","the shell left the core's inserts on the rig")
	await shell_trip()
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
	expect(not guide.panel.visible and not guide.controls().any(func(entry):return entry.action=="advance"),"no button box hangs behind the chest before the core comes")
	var error: String=dock_core()
	expect(error.is_empty(),"the core rides into the chest and is bolted and connected: "+error)
	await frames(80)
	expect(game.model.assemblies.core.parent=="chest" and guide.secured(),"docked")
	expect(not guide.panel.visible,"nor once the core is bolted in")
	print("CORE_CRANE_ENDS ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	var ok: bool=checks.all(func(c):return c.passed)
	game.free();quit(0 if ok else 1)

## The prepared core comes to the rig and goes back to its stand: the shell is always
## on the other of the two, whole, in the pose it was built in or the same on the stand.
func shell_trip() -> void:
	var saddles: Node=game.equipment.get_equipment("core_saddles")
	var shell: Node3D=game.runtime.node("power_core");var core: Node3D=game.runtime.node("core")
	var pieces: Dictionary=game.model.assemblies.power_core.slots.duplicate()
	expect(game.model.milestone("power_core","ready") and shell.global_transform.is_equal_approx(saddles.places[saddles.RIG]),"the finished shell stands on the rig")
	for action in ["task:core_store","go:source","down"]:expect(command(crane,action),"the empty crane: "+action)
	supply_rig(crane,true)
	# Simulate an older incomplete shell at pickup without changing installed identities.
	var last: String = game.model.assemblies.power_core.history.back().slot
	game.model.assemblies.power_core.slots[last] = ""
	expect(crane.action_error("up")==game.equipment.get_equipment("module_supports").SHELL_FIRST,"the shell is checked again after engaging the magnets")
	game.model.assemblies.power_core.slots[last] = pieces[last]
	var seen: Array=[];var nearest:=INF
	for leg in [["up","go:receiver","down"],["up","go:source","down"]]:
		for action in leg:
			var error: String=crane.request(action)
			expect(error.is_empty(),"with the core on, the crane takes "+action+": "+error)
			for tick in 1600:
				if not crane.moving:break
				stages._access_physics();crane.physics(.1)
				nearest=minf(nearest,shell.global_position.distance_to(core.global_position))
				if seen.is_empty() or seen.back()!=saddles._location():seen.append(saddles._location())
			expect(not crane.moving and crane.blocked_reason.is_empty(),action+" runs through: "+crane.blocked_reason)
		var there: bool=leg.has("go:receiver")
		await frames(3)
		var place: String=saddles.STAND if there else saddles.RIG
		expect(game.model.assemblies.core.location==("support:bulky_fixture" if there else "support:core_store"),"the core is down: "+game.model.assemblies.core.location)
		expect(saddles._location()=="support:"+place and shell.global_transform.is_equal_approx(saddles.places[place]),"and the shell stands at "+place+": "+saddles._location())
		if there:
			await on_the_stand(shell,saddles)
			var partial: Dictionary = game.model.capture().duplicate(true)
			var piece: Dictionary = partial.assemblies.power_core.history.pop_back()
			partial.assemblies.power_core.slots[last] = ""
			expect(last=="nose_cover" and piece.uid=="core_nose_cover","the last piece is the fitted nose cover")
			partial.assemblies[piece.uid].merge({"parent":"","parent_slot":"","location":"loose"},true)
			expect(game.model.restore(partial).is_empty(),"load a valid earlier shell for the return")
		else:
			expect(not game.model.milestone("power_core","ready"),"the return still works with an unfinished shell")
			expect(stages._mount_cylinder("core_nose_cover","power_core",last).is_empty(),"refit the completed nose cover")
	expect(seen==["support:"+saddles.RIG,"support:"+saddles.STAND,"support:"+saddles.RIG],"it changes places once each way: "+str(seen))
	expect(nearest>5.0,"and the core never comes within 5 m of it: %.2f"%nearest)
	expect(game.model.assemblies.power_core.slots==pieces and game.model.integrity_errors().is_empty(),"with every piece it had")
	supply_rig(crane,false)
	expect(stages._park().is_empty(),"the crane lets go of the core and parks")

func on_the_stand(shell: Node3D, saddles: Node) -> void:
	var path:="user://core_crane_ends_test.json"
	game.save=Save.new(game,path)
	expect(game.save.save_now().is_empty() and game.save.load_saved(),"it saves and loads with the core on the rig "+str(Save.notice))
	Save.delete(path)
	await frames(6)
	expect(saddles._location()=="support:"+saddles.STAND and shell.global_transform.is_equal_approx(saddles.places[saddles.STAND]),"and the shell stands there after: "+saddles._location())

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
