extends "res://tests/kit/harness.gd"
## Actual carriage/cargo movement against the whole blockout. No walking,
## targetability, connection access or visibility acceptance is automated.
const Fixture = preload("res://tests/kit/equipment_fixture.gd")
const Blockout = preload("res://scripts/workshop_blockout.gd")
const Lift = preload("res://scripts/work_access_lift.gd")
const Shelf = preload("res://scripts/lift_shelf.gd")
func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game = Fixture.new();root.add_child(game)
	var layout: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/workshop-layout.json"))
	var world = Blockout.new();game.add_child(world);world.setup(game,layout.workshop)
	var model_data = {"version":1,"parts":{"panel":{"family":"TEST","carry_class":"two_hand"}},"assemblies":{}}
	var supports = {};var stock = []
	for side in layout.workshop.elevators:
		for id in layout.workshop.elevators[side].shelf.supports:supports[id] = {"parts":["panel"]}
		var uid: String = side+"_panel"
		stock.append({"instance_id":uid,"kind":"panel","location":"bin"})
		var mesh = BoxMesh.new();mesh.size=Vector3(1.45,1.20,.35);game.source[uid] = {"mesh":mesh}
	expect(game.model.configure(model_data,{"version":1,"parts":stock,"parents":[],"builds":[],"supports":supports}).is_empty(),"independent shelf supports configure")
	var lifts = {};var shelves = {}
	for side in layout.workshop.elevators:
		var spec: Dictionary = layout.workshop.elevators[side]
		var lift = Lift.new();game.add_child(lift)
		var stops: Array[float] = [];stops.assign(spec.levels)
		lift.setup(game,spec.name,AssemblyRuntime.vec(spec.origin),Vector2(spec.size[0],spec.size[1]),stops,spec)
		game.equipment.register(lift);lifts[side] = lift
		var shelf = Shelf.new();game.add_child(shelf);shelf.setup(game,lift,spec.shelf)
		game.equipment.register(shelf);shelves[side] = shelf
		_check_shelf_art(shelf)
		expect(game.model.carry_item(side+"_panel").is_empty(),side+" supplied test panel held")
		expect(shelf.capacity_error(side+"_panel").is_empty(),side+" accepts the full enlarged panel envelope")
		var mesh: BoxMesh=game.source[side+"_panel"].mesh
		for too_large in [Vector3(1.46,1.20,.35),Vector3(1.45,1.21,.35),Vector3(1.45,1.20,.36)]:
			mesh.size=too_large
			expect(not shelf.capacity_error(side+"_panel").is_empty(),side+" rejects oversized panel "+str(too_large))
		mesh.size=Vector3(1.45,1.20,.35)
		expect(game.model.store_carried_item(side+"_panel",spec.shelf.supports[0]).is_empty(),side+" supplied test panel takes declared support")
		shelf.sync()
		var surface: AABB=shelf.global_transform*AABB(-AssemblyRuntime.vec(spec.shelf.size)/2,AssemblyRuntime.vec(spec.shelf.size))
		var limits: Array=[.9,2.4] if side=="left" else [19.1,20.6]
		expect(is_equal_approx(surface.position.x,limits[0]) and is_equal_approx(surface.end.x,limits[1]) and is_equal_approx(surface.position.z,spec.origin[2]-1.2) and is_equal_approx(surface.end.z,spec.origin[2]-.8),side+" shelf occupies the selected wall band")
		var cargo: AABB=shelf.cargo[side+"_panel"].global_transform*mesh.get_aabb()
		expect(is_equal_approx(cargo.end.y-lift.height,1.85) and cargo.end.y-lift.height<2.10,side+" panel stays below the crane bridge")
		expect(cargo.position.x>spec.origin[0]-1.26 and cargo.end.x<spec.origin[0]+1.26 and cargo.position.z>spec.origin[2]-1.26 and cargo.end.z<spec.origin[2]-.8,side+" loaded shelf clears car walls and leaves the rear turning area")
		expect(surface.end.z<spec.origin[2]-.75 and mesh.size.x<1.5,side+" shelf clears both 1.5 m side doors; upright panel width fits their opening")
	await frames(3)
	for side in lifts:
		var lift: Node3D = lifts[side]
		var other: Node3D = lifts["right" if side=="left" else "left"]
		var other_state: Dictionary = other.capture()
		for stop in [1,2,0]:
			var error: String = lift.request("stop"+str(stop))
			expect(error.is_empty(),side+" lift route to stop "+str(stop)+": "+error)
			if not error.is_empty():continue
			var previous_step = INF
			var decelerating = true
			var elapsed = 0.0
			for tick in range(3):
				var before: float = lift.height
				lift.physics(.1);elapsed += .1
				var step = absf(lift.height-before)
				decelerating = decelerating and step > 0.0 and step < previous_step
				previous_step = step
			var snapshot: Dictionary = JSON.parse_string(JSON.stringify(game.equipment.capture()))
			expect(game.equipment.validate(snapshot,game.model,{}).is_empty(),side+" interrupted carriage and cargo snapshot validates")
			game.equipment.apply(snapshot)
			for tick in range(7):
				if not lift.moving:break
				var before: float = lift.height
				lift.physics(.1);elapsed += .1
				var step = absf(lift.height-before)
				decelerating = decelerating and step <= previous_step+.00001
				previous_step = step
			expect(not lift.moving and is_equal_approx(lift.height,lift.stops[stop]),side+" restored lift reaches stop "+str(stop)+": "+lift.blocked_reason)
			expect(elapsed <= 1.0 and not lift.moving,side+" landing call arrives within one second")
			expect(decelerating and previous_step < .03,side+" landing call decelerates smoothly into its stop")
			expect(other.capture()==other_state,side+" movement leaves other elevator independent")
			expect(lift.side_gates.all(func(gate):return gate.disabled==(int(gate.get_meta("side"))==int(lift.layout_options.door_sides[stop]))),side+" only the authored landing door opens")
			var shelf: Node3D = shelves[side]
			_check_shelf_art(shelf)
			var body: Node3D = shelf.cargo[side+"_panel"]
			expect(absf(body.global_position.y-(lift.height+.65+.60))<.0001,side+" cargo remains seated on shelf")
			var query=PhysicsShapeQueryParameters3D.new();var full=BoxShape3D.new();full.size=Vector3(1.45,1.20,.35)
			query.shape=full;query.transform=body.global_transform;query.collision_mask=15;query.margin=.001
			var excluded: Array[RID]=[body.get_rid(),lift.deck.get_rid()]
			preload("res://scripts/motion_sweep.gd").collect_rids(shelf,excluded);query.exclude=excluded
			expect(game.get_world_3d().direct_space_state.intersect_shape(query).is_empty(),side+" full panel clears shaft guides and landings at stop "+str(stop))
		for action in ["up","down"]:
			var start: float = lift.stops[0] if action == "up" else lift.stops[-1]
			lift.apply({"height":start,"destination":start,"moving":false})
			expect(lift.request(action).is_empty(),side+" accepts onboard "+action)
			lift.physics(.2)
			expect(lift.moving and is_equal_approx(absf(lift.height-start),.15),side+" onboard "+action+" retains 0.75 m/s travel")
			var interrupted_height: float = lift.height
			expect(not lift.request("down" if action == "up" else "up").is_empty(),side+" onboard controls still wait during an active trip")
			var call = "ground" if action == "up" else "stop"+str(lift.stops.size()-1)
			expect(lift.action_error(call).is_empty() and lift.request(call).is_empty(),side+" CALL interrupts active "+action+" travel")
			expect(is_equal_approx(lift.height,interrupted_height) and is_equal_approx(lift.destination,start),side+" CALL replaces the destination without jumping the deck")
			lift.physics(.3)
			expect(lift.height < interrupted_height if action == "up" else lift.height > interrupted_height,side+" interrupted trip immediately reverses toward the call landing")
			lift.physics(.6)
			expect(not lift.moving and is_equal_approx(lift.height,start),side+" interrupting CALL arrives in 0.9 seconds")
		lift.apply({"height":lift.stops[0],"destination":lift.stops[0],"moving":false})
		expect(lift.request("stop"+str(lift.stops.size()-1)).is_empty(),side+" starts a full-height landing call")
		lift.physics(.2)
		var interrupted_height: float = lift.height
		expect(lift.request("stop0").is_empty() and is_equal_approx(lift.height,interrupted_height),side+" another landing CALL interrupts a fast call without jumping")
		lift.physics(.9)
		expect(not lift.moving and is_equal_approx(lift.height,lift.stops[0]),side+" newest landing CALL replaces the previous fast destination")
	var bad: Dictionary = game.equipment.capture();bad.left_shelf.occupants=["right_panel",""]
	expect(not game.equipment.validate(bad,game.model,{}).is_empty(),"cross-elevator cargo substitution rejected")
	expect(game.model.integrity_errors().is_empty(),"all physical cargo identities conserved")
	var passed = checks.all(func(check):return check.passed)
	write_evidence("res://verification/wide-elevators.json",{"scope":"equipment-only; supplied test cargo","checks":checks})
	print("WIDE_ELEVATORS ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

# The shelf GLB includes both folded legs. The adjustable pads and shanks
# use the collision poses computed from the current cargo's contacts.
func _check_shelf_art(shelf: Node3D) -> void:
	var spaces: Array[AABB] = []
	for child in shelf.get_children():
		# Cargo standing on the shelf is a body too; its first child is its mesh.
		if child is StaticBody3D and child.get_child(0) is CollisionShape3D:
			var shape: CollisionShape3D = child.get_child(0)
			spaces.append((child.transform*shape.transform*AABB(-shape.shape.size/2,shape.shape.size)).grow(.0001))
	var fitted := spaces.size()==3 and shelf.surface.mesh is ArrayMesh
	for point in shelf.surface.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		if not spaces.any(func(space):return space.has_point(point)):
			fitted=false
			break
	for jaw in shelf._clamps:
		for i in [0,2]:
			var part: MeshInstance3D = jaw.get_child(i)
			var solid: CollisionShape3D = jaw.get_child(i+1).get_child(0)
			var box: AABB = solid.global_transform*AABB(-solid.shape.size/2,solid.shape.size)
			if not part.mesh is ArrayMesh or not box.grow(.0001).encloses(part.global_transform*part.mesh.get_aabb()):
				fitted=false
	expect(fitted,shelf.equipment_id+" shelf, both legs and all jaw parts inside their moving solids")
