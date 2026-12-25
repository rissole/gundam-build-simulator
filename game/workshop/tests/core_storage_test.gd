extends "res://tests/parts_hall_test.gd"
## The power core's place (tools/core_storage.py): every piece on its shelf with a
## face worth aiming at, taken from the aisle by real input; then the waiting rack:
## each finished sub-assembly stands in its own place, comes off it by hand and goes back.
const Core = preload("res://scripts/core_parts.gd")
const Rack = preload("res://scripts/waiting_rack.gd")

func run() -> void:
	setup()
	shelves()
	await frames(2)
	aimed()
	for family in ["PC-203","PC-501","PC-420","PC-207","PC-416"]:
		await frames(1)
		collect_from_shelf(family,family+"__001") if game.model.count_at(game.storage.by_family[family],"bin")==1 else take(family)
	await waiting_rack()
	var passed := checks.all(func(c):return c.passed)
	print("CORE_STORAGE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func core_bins() -> Array:
	return game.bins.keys().filter(func(kind):return kind.begins_with("pc-") and game.model.count_at(kind,"bin")>0)

## All 770 pieces are stock with one home a number, and thin plates show their face.
func shelves() -> void:
	var stocked: Array = Core.data().items.filter(func(item):return game.model.items[item.instance_id].location=="bin")
	var homeless: Array = Core.data().parts.keys().filter(func(kind):return not game.bins.has(kind))
	# Each coil, lead and cap starts from its own first piece, which waits on the rack.
	var begun: int = game.config.builds.filter(func(build):return build.id.begins_with("core_")).size()
	expect(begun==9 and stocked.size()==770-begun and homeless==["pc-309"] and hall.same_stock=={"PC-309":"PC-307"},"All 770 pieces are stocked or begin a build, each number in its place; the outer winding is on the inner one's reel: %d %s"%[stocked.size(),str(homeless)])
	var hidden := []
	var loose := []
	for kind in core_bins():
		var bin: Node3D = game.bins[kind]
		if not bin.has_node("ShelfPart"):continue
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var own: Vector3 = prop.mesh.get_aabb().size
		var turned: AABB = Transform3D(prop.basis.orthonormalized(),Vector3.ZERO)*AABB(-own/2,own)
		var sides := [own.x,own.y,own.z];sides.sort()
		# Across and up of the face the aisle sees; the whole broad face, where a part is narrower than 80 mm.
		var seen := [turned.size.x,turned.size.y];seen.sort()
		if seen[0]<.0795 and seen[0]<sides[1]-.001:hidden.append("%s %s"%[kind,str(seen)])
		if bin.has_node("LeanRail")!=(hall.rails.has(game.model.definitions.parts[kind].family)):loose.append(kind)
	expect(hidden.is_empty(),"Every part on an open shelf shows 80 mm of its broad face, or all of it: "+str(hidden))
	expect(loose.is_empty() and hall.rails.size()>10,"What leans has a rail behind it: "+str(loose))

## E takes every core part, looking at its label or its drawer's front from the
## aisle, standing and crouched; small drawers near two corners too.
func aimed() -> void:
	var missed := []
	var looks := 0
	for crouched in [false,true]:
		game.crouched = crouched
		game.camera.position.y = .93 if crouched else 1.63
		for kind in core_bins():
			var bin: Node3D = game.bins[kind]
			var front: Vector2 = bin.get_meta("front",Vector2.ZERO)
			var at: Vector3 = game.storage.aim_point(bin)
			game.automation.place_player(Vector3(at.x,.01,at.z)+bin.global_basis.z*1.25)
			for corner in [Vector2.ZERO] if front==Vector2.ZERO else [Vector2.ZERO,Vector2(.45,.45),Vector2(-.45,-.45)]:
				game.automation.look_at_point(at+bin.global_basis*Vector3(corner.x*front.x,corner.y*front.y,0))
				game._update_target()
				looks += 1
				if game.target.get("kind","")!=kind or game.targeting.offered_key!="E":missed.append("%s %s %s"%[kind,"crouched" if crouched else "standing",str(corner)])
	game.crouched = false
	game.camera.position.y = 1.63
	expect(looks>600 and missed.is_empty(),"E takes every core part from the aisle: %d of %d looks missed %s"%[missed.size(),looks,str(missed.slice(0,6))])

func take(family: String) -> void:
	var bin: Node3D = game.bins[game.storage.by_family[family]]
	var at: Vector3 = game.storage.aim_point(bin)
	game.automation.place_player(Vector3(at.x,.01,at.z)+bin.global_basis.z*1.25)
	game.automation.look_at_point(at)
	game._update_target()
	PlayerDriver.new(game).tap(KEY_E)
	expect(is_instance_valid(game.components.held_body) and game.components.held_body.uid.begins_with(family),"E takes "+family)
	if is_instance_valid(game.components.held_body):game.components.drop(true)

## The core's sub-assemblies aren't builds in the game yet, so they are made here
## from its data, finished.
func waiting_rack() -> void:
	var core: Dictionary = Core.data()
	var parts: Dictionary = core.parts.duplicate()
	for kind in core.shared_kinds:parts[kind] = game.model.definitions.parts[kind]
	var builds: Array = core.builds.duplicate(true)
	for build in builds:
		build.label = core.assemblies[build.definition].title
		build.home = [-6,.9,30]  # Only what the rack has no place for goes there.
	var whole: Dictionary = builds.filter(func(b):return b.id=="power_core").front()
	var model := AssemblyModel.new()
	var errors: Array = model.configure({"version":1,"parts":parts,"assemblies":core.assemblies},{"version":1,"parts":core.items,"parents":[whole],"builds":builds.filter(func(b):return b!=whole)})
	expect(errors.is_empty(),"The core's builds configure "+str(errors.slice(0,3)))
	var places: Dictionary = Rack.places()
	expect(places.size()==23 and builds.filter(func(b):return b.get("parent","")=="power_core").all(func(b):return places.has(b.id)),"Every sub-assembly the rig takes has one of the rack's 23 places")
	# Finished: every piece in its slot and, below, every child on its parent.
	for build in builds:
		for slot in build.seats:
			model.assemblies[build.id].slots[slot] = build.seats[slot]
			model.items[build.seats[slot]].location = "attached"
	game.model = model
	game.runtime = AssemblyRuntime.new(model,game.source)
	game.builds = {}
	game.bodies = {}
	game.config.builds = builds
	# The rack's own solids; the hangar isn't built here.
	var solid := StaticBody3D.new()
	solid.collision_layer = PhysicsLayers.WORLD
	game.add_child(solid)
	for piece in layout.workshop.solids:
		if not piece.id.begins_with("core_rack_") or not piece.get("solid",true):continue
		game.storage._collision(solid,AssemblyRuntime.vec(piece.position),AssemblyRuntime.vec(piece.size))
	for build in builds:
		if build!=whole:game.builds[build.id] = build
	game.runtime.register_node(whole.id,solid)
	var waiting: Array = builds.filter(func(b):return places.has(b.id))
	for build in waiting:game.components.make_build(build.id)
	var children: Array = builds.filter(func(b):return b!=whole and not places.has(b.id))
	for build in children:game.components.make_build(build.id)
	for build in children:
		model.assemblies[build.id].parent = build.parent
		model.assemblies[build.id].parent_slot = build.slot
		model.assemblies[build.id].location = "parent"
		model.assemblies[build.parent].slots[build.slot] = build.id
	children.sort_custom(func(a,b):return places.has(a.parent) and not places.has(b.parent))
	for build in children:game.runtime.mount(build.parent,build.slot,build.id)
	for build in builds:
		if build!=whole:game.components.sync(build.id)
	for build in waiting:
		game.refresh_assembly_collision(build.id)
		game.components.place_at_home(build.id)
	await frames(3)
	var off := []
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	for build in waiting:
		var place: Dictionary = places[build.id]
		var body: WorkshopPart = game.bodies[build.id]
		var box: AABB = body.global_transform*SolidHandling.bounds(body)
		var room := AABB(AssemblyRuntime.vec(place.position)-Vector3(place.size[0]/2,0,place.size[2]/2),AssemblyRuntime.vec(place.size)).grow(.002)
		if absf(box.position.y-place.position[1])>.002 or box.position.z<room.position.z or box.end.z>room.end.z:off.append("%s stands at %s"%[build.id,str(box)])
		if body.global_position.distance_to(AssemblyRuntime.vec(place.home))>.003:off.append("%s is %.3f off its home"%[build.id,body.global_position.distance_to(AssemblyRuntime.vec(place.home))])
		if not Rack.holds(game,build.id):off.append(build.id+" isn't held")
		# Nothing on the rack is inside anything else on it, or in its decks.
		for col in SolidHandling.shapes(body):
			var query := PhysicsShapeQueryParameters3D.new()
			query.shape = col.shape
			query.transform = col.global_transform
			query.margin = -.003
			query.collision_mask = PhysicsLayers.WORLD|PhysicsLayers.LOOSE_PARTS
			query.exclude = [body.get_rid()]
			var hit: Array = space.intersect_shape(query,1)
			if not hit.is_empty():
				off.append("%s meets %s"%[build.id,hit[0].collider.name]);break
	expect(off.is_empty(),"All 23 finished pieces stand in their places, clear of each other and the decks: "+str(off.slice(0,5)))
	# Each comes off by hand from the walkway in front of the rack, and goes back.
	var stuck := []
	for build in waiting:
		await frames(2) # The one put back before is home in the physics too.
		var body: WorkshopPart = game.bodies[build.id]
		var middle: Vector3 = body.global_transform*SolidHandling.bounds(body).get_center()
		var front := Vector3(layout.workshop.core_rack.position[0]+layout.workshop.core_rack.size[0]/2,middle.y,middle.z)
		game.automation.place_player(Vector3(front.x+1.3,.01,middle.z))
		game.automation.look_at_point(Vector3(front.x-.05,middle.y,middle.z))
		game._update_target()
		var seen: String = game.target.get("build",game.model.top_level(game.target.owner) if game.target.has("owner") else "")
		PlayerDriver.new(game).tap(KEY_E)
		if seen!=build.id or game.held_build()!=build.id or Rack.holds(game,build.id):
			stuck.append("%s: aims at %s, holds %s, %s, %s"%[build.id,seen,game.held_build(),game.targeting.access(game.targeting.target_receivers()),str(game.target).left(300)])
			if game.held_build().is_empty():continue
		# A step or two back brings it out over the walkway.
		for step in 60:
			game.player.global_position.x = minf(game.player.global_position.x+.03,front.x+2.4)
			game.apply_carry_intent(body,1.0/60)
			await physics_frame
		var out: AABB = body.global_transform*SolidHandling.bounds(body)
		if out.position.x<front.x-.05:stuck.append("%s stays in the rack at %s, held %s"%[build.id,str(out),body.held])
		var error: String = Rack.put(game,build.id)
		if not error.is_empty() or not Rack.holds(game,build.id) or not game.held_build().is_empty():stuck.append(build.id+" doesn't go back "+error)
	expect(stuck.is_empty(),"E takes each off the rack from the walkway, and it goes back to its own place: %d %s"%[stuck.size(),str(stuck.slice(0,6))])
	expect(Rack.put(game,"core_strut_1")=="Put the snatch strut on a workbench." and not Rack.holds(game,"core_strut_1"),"What has no place on the rack is refused: "+Rack.put(game,"core_strut_1"))
