extends "res://tests/kit/core_bench_input.gd"
## Every build whose first piece stands on a shelf of the parts hall, taken from the aisle at walking
## distance with E: it comes out of the shelf's front, never through its back, and is in the hands
## as soon as the player turns to walk off.
const FRONT := .268

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await draw_from_shelves(false)

func draw_from_shelves(boosters: bool) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	await frames(30)
	var builds: Array = game.builds.keys().filter(func(id):return game.components.shelf_of(id) != null)
	expect(builds.size() >= 15,"the hall's shelves hold the first pieces: "+str(builds))
	var group := builds.filter(func(id):return id.begins_with("booster_")==boosters)
	expect(not group.is_empty(),"the selected shelves hold builds")
	# Copies on one shelf come out by the same movement, the nearest first.
	var drawn := {}
	for id in group:
		var shelf: Node3D = game.components.shelf_of(id)
		if drawn.has(shelf):continue
		# Every shelf from close by, where it is tightest; the first from farther off as well.
		await taken_off(id,[1.2,1.7] if drawn.is_empty() else [1.2])
		drawn[shelf] = true
	finish("SHELF_DRAW_BOOSTER" if boosters else "SHELF_DRAW")

func taken_off(id: String, aways: Array) -> void:
	var body: WorkshopPart = game.bodies[id]
	var shelf: Node3D = game.components.shelf_of(id)
	var home := body.global_transform
	var point := shelf.global_transform*Vector3(0,.02,.27) if shelf.get_meta("drawer",false) else middle(id)
	# The one in front of it on a deep shelf is on its bench by then.
	var earlier: Dictionary = game.model.assemblies.get(game.builds[id].get("behind",""),{})
	if not earlier.is_empty():earlier.history.append("test")
	var said: Array = []
	for away in aways:
		var feet: Vector3 = point+shelf.global_basis.z*away
		await aim("in the aisle, %.1f m from %s"%[away,id],point,Vector3(feet.x,.025,feet.z))
		if target().get("build") != id:
			expect(false,id+" aim selected "+str(target().get("build","")))
			return
		driver.tap(KEY_E)
		# Turn as soon as the piece has cleared the front and reached the hands.
		for tick in 45:
			await frames(1)
			if at(id)=="held" and (shelf.global_transform.affine_inverse()*middle(id)).z>FRONT and body.global_position.distance_to(body.carry_target)<.02:break
		if at(id) != "held":
			expect(false,"%s is taken from %.1f m: %s '%s'"%[id,away,at(id),toast()]);return
		var before: float = (shelf.global_transform.affine_inverse()*middle(id)).z-FRONT
		said.append("%.1f m: %.2f"%[away,before])
		# Up or down the aisle: a cabinet's side may stand close by one of them.
		var lag := INF
		for way in [1.0,-1.0]:
			if lag < .05:break
			driver.look_angles(atan2(shelf.global_basis.x.x*way,shelf.global_basis.x.z*way),0.0)
			await caught_up(body)
			lag = body.global_position.distance_to(body.carry_target)
		expect(before > 0.0 and lag < .05,"%s comes out of its shelf's front and follows from %.1f m: its middle %.2f m before the shelf, then %.2f m from the hands"%[id,away,before,lag])
		game.model.assemblies[id].location = "loose"
		body.stand_still(home)
		await frames(4)
	if not earlier.is_empty():earlier.history.erase("test")
	print(id,": ",said)
