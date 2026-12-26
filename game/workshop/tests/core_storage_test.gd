extends "res://tests/parts_hall_test.gd"
## The power core's place (tools/core_storage.py): every piece on its shelf with a
## face worth aiming at, taken from the aisle by real input; then the waiting rack:
## each finished sub-assembly stands in its own place, comes off it by hand and goes back.
const Rack = preload("res://scripts/waiting_rack.gd")

func run() -> void:
	setup()
	shelves()
	await frames(2)
	drawer_proof()
	distant_colours()
	shelf_lights()
	drawn_stock()
	card_aim()
	shelf_aim()
	shelf_views()
	aimed()
	for family in ["PC-203","PC-501","PC-420","PC-207","PC-416"]:
		await frames(1)
		collect_from_shelf(family,family+"__001") if game.model.count_at(game.storage.by_family[family],"bin")==1 else take(family)
	await waiting_rack()
	var passed := checks.all(func(c):return c.passed)
	print("CORE_STORAGE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func drawer_proof() -> void:
	const Outline = preload("res://scripts/interaction_outline.gd")
	var bin: Node3D = game.bins["pc-503"]
	var at: Vector3 = game.storage.aim_point(bin)
	expect(at.is_equal_approx(Vector3(7.58,1.8375,-4.90)) and game.storage.fittings.foot_2.front_m.any(
		func(pose):return pose.origin.is_equal_approx(Vector3(7.605,1.8375,-4.90))),"PC-503 sits on the upper left of the door cabinet")
	var pickup := Outline.new()
	game.add_child(pickup)
	game.interaction_outline = pickup
	game.automation.place_player(Vector3(at.x,.01,at.z)+bin.global_basis.z*1.5)
	game.automation.look_at_point(at)
	game._update_target()
	expect(game.target.get("kind","")=="pc-503" and game.targeting.offered_key=="E" and pickup.focused==bin,"PC-503 offers E and highlights from 1.5 m")
	var glow := Outline.new()
	glow.outline_material = preload("res://scripts/manual_cue_marker.gd").glow_material()
	game.add_child(glow)
	glow.focus(bin)
	for cue in [pickup,glow]:
		var faces: Array = cue.copies.values()
		expect(faces.size()==1 and faces[0].source.layers==0 and faces[0].outline.layers!=0
			and faces[0].outline.is_visible_in_tree() and faces[0].outline.material_override==cue.outline_material
			and faces[0].outline.mesh.get_aabb().size.is_equal_approx(Vector3(.244,.219,.025)),
			"PC-503 traces one 244 × 219 × 25 mm front for "+("pickup" if cue==pickup else "manual glow"))
	glow.clear()
	pickup.clear()

## Compare layer switches to real mesh sightlines. Filled route colliders
## cannot establish whether a player sees through or around a bay.
var scenery := []
var triangles := {}

func _obstacle(mesh: Mesh, pose: Transform3D, stock: Node = null) -> void:
	scenery.append([pose*mesh.get_aabb(),mesh,pose.affine_inverse(),stock])

func _sees_stock(eye: Vector3, prop: MeshInstance3D) -> bool:
	var faces := prop.mesh.get_faces()
	var corridor := (prop.global_transform*prop.mesh.get_aabb()).expand(eye).grow(.001)
	var nearby := scenery.filter(func(s):return s[3]!=prop and corridor.intersects(s[0]))
	for i in range(0,faces.size(),maxi(1,faces.size()/60)):
		var at := prop.global_transform*faces[i]
		var blocked := false
		for s in nearby:
			if s[0].intersects_segment(eye,at)==null:continue
			if not triangles.has(s[1]):triangles[s[1]] = s[1].generate_triangle_mesh()
			if not triangles[s[1]].intersect_segment(s[2]*eye,s[2]*at).is_empty():
				blocked = true
				break
		if not blocked:return true
	return false

## Walking up to a shelf swaps its plain distant mesh for the full one. Seen
## from the front, both must have the same colours in the same places.
func distant_colours() -> void:
	var off := {}
	var compared := {}
	for item in game.storage.fitting_batches:
		if item.low==null or compared.has(item.model):continue
		compared[item.model] = true
		var box: AABB = item.full.get_aabb()
		var sum := 0.0
		var count := 0
		for i in 24:
			for j in 24:
				var at := Vector3(box.position.x+box.size.x*(i+.5)/24,box.position.y+box.size.y*(j+.5)/24,box.end.z+.1)
				var near: Variant = _paint_at(item.full,at)
				var far: Variant = _paint_at(item.low,at)
				if near==null or far==null:continue
				count += 1
				sum += Vector3(near.r-far.r,near.g-far.g,near.b-far.b).length()
		# Bolt heads and rims are left out in the distance; they reach .074.
		if count==0 or sum/count>.08:off[item.model] = snappedf(sum/maxi(1,count),.001)
	expect(compared.size()>=8 and off.is_empty(),"Distant storage keeps the near colours: %d compared, off %s"%[compared.size(),off])

## A light bar sits under a deck. On the arm racks it once hung in the open.
func shelf_lights() -> void:
	var decks := []
	var lights := []
	for item in game.storage.fitting_batches:
		if item.model.begins_with("deck_"):
			for pose in item.poses:decks.append(pose*item.full.get_aabb())
		elif item.model=="strip":
			for pose in item.poses:lights.append(pose*item.full.get_aabb())
	var loose := lights.filter(func(light): return not decks.any(func(deck): return deck.grow(.01).intersects(light)))
	expect(lights.size()>20 and loose.is_empty(),"Every shelf light is carried by a deck: %d lights, loose %s"%[lights.size(),loose.map(func(box):return box.get_center())])

func _paint_at(mesh: Mesh, from: Vector3) -> Variant:
	if not triangles.has(mesh):triangles[mesh] = mesh.generate_triangle_mesh()
	var hit: Dictionary = triangles[mesh].intersect_ray(from,Vector3.FORWARD)
	if hit.is_empty():return null
	var arrays := mesh.surface_get_arrays(0)
	var corner: int = hit.face_index*3
	if arrays[Mesh.ARRAY_INDEX]!=null and not arrays[Mesh.ARRAY_INDEX].is_empty():corner = arrays[Mesh.ARRAY_INDEX][corner]
	return arrays[Mesh.ARRAY_COLOR][corner]

func drawn_stock() -> void:
	var original := game.camera.transform
	var hall_node = game.storage
	for node in hall_node.find_children("*","MeshInstance3D",true,false):
		if not node.is_visible_in_tree() or node.mesh==null or node.has_meta("pickup_outline"):continue
		if node.name=="ShelfPart":_obstacle(node.mesh,node.global_transform,node)
		elif node.layers!=0:_obstacle(node.mesh,node.global_transform)
	# MultiMesh buffers aren't readable on the dummy renderer.
	for run in hall_node.fitting_batches:
		for pose in run.poses:_obstacle(run.full,pose)
	var missed := []
	var seen := {}
	# Walk across the mouths, around the east end and between adjoining
	# runs. Repeat from elevated equipment and return at floor level.
	var targets := ["lg-483-l","lg-482-l","fa-100-a","fa-100-b","fa-300","fa-401-l","lg-512","pv-103","pv-510-r","fa-101","pc-514","pc-307"]
	for eye in [Vector3(-6,1.64,-1.6),Vector3(-6,1.64,-3),Vector3(-6.2,1.64,-7.5),
			Vector3(-2,1.64,-2),Vector3(-1.6,1.64,-7.5),Vector3(14,1.64,.5),
			Vector3(12.7,1.64,-6.7),Vector3(12.7,1.64,-8.2),Vector3(10.1,1.64,-21.9),
			Vector3(10.1,1.64,-4),Vector3(6.1,1.64,-5),Vector3(6.1,1.64,-10),Vector3(6.1,1.64,-21.8),
			Vector3(-6,2.2,-1.6),Vector3(-6,3,-5),Vector3(4,10,24),Vector3(10,19,-6),Vector3(-6,1.64,-1.6)]:
		game.camera.global_position = eye
		hall_node._cull_stock()
		for kind in targets:
			var prop: MeshInstance3D = game.bins[kind].get_node("ShelfPart")
			if prop.global_position.distance_to(eye)>8:continue
			if _sees_stock(eye,prop):
				seen[kind] = true
				if not prop.is_visible_in_tree() or prop.layers==0:missed.append([kind,eye])
		if eye.y>hall.height:
			for kind in hall_node.shelf_kinds:
				if game.bins[kind].get_node("ShelfPart").layers==0:missed.append([kind,eye])
	# Visit both sides of every stocked run. A layer cut must have a
	# real mesh between the eye and the part. Back-wall and end displays
	# have no closed side sheet and always stay on.
	var visited := {}
	for kind in hall_node.shelf_kinds:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section in ["orientation","chest_racks"] or game.model.count_at(kind,"bin")==0:continue
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		visited[section] = true
		for distance in [1.5,-1.5]:
			var eye := bin.to_global(Vector3(0,1.64-bin.global_position.y,distance))
			game.camera.global_position = eye
			hall_node._cull_stock()
			if prop.layers==0 and (distance>0 or _sees_stock(eye,prop)):missed.append([kind,eye])
	expect(visited.size()==11,"Checked closed backs and open sides throughout the parts hall")
	expect(seen.size()==targets.size() and missed.is_empty(),"Visible stock around closed backs and end bays: seen %s, missing %s"%[seen.keys(),missed])
	# Whoever stands in front of a shelf sees what lies on it, in every aisle.
	var gone := []
	var faced := 0
	for bin in game.bins.values():
		var prop: MeshInstance3D = bin.get_node_or_null("ShelfPart")
		if prop==null:continue
		for distance in [.8,1.2,1.6]:
			for side in [-1.0,0.0,1.0]:
				var eye: Vector3 = bin.global_transform*Vector3(side,0,.3+distance)
				eye.y = 1.64
				game.camera.global_position = eye
				hall_node._cull_stock()
				faced += 1
				if prop.layers==0:gone.append([bin.get_meta("section"),prop.get_parent().name,eye.snappedf(.01)])
	expect(faced>1000 and gone.is_empty(),"Every shelf part is drawn from in front of it: %d of %d looks miss it, first %s"%[gone.size(),faced,gone.slice(0,3)])
	game.camera.transform = original
	scenery.clear()
	triangles.clear()

func card_aim() -> void:
	var missed := []
	var totals := {}
	for kind in game.bins:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section in ["orientation","chest_racks"] or game.model.count_at(kind,"bin")==0:continue
		var family: String = game.model.definitions.parts[kind].family
		var centre: Vector3 = game.storage.cards[section][family].origin
		var feet := centre+bin.global_basis.z*1.15
		feet.y = .01
		game.automation.place_player(feet)
		game.camera.position.y = 1.63
		game.automation.look_at_point(centre)
		game._update_target()
		totals[section] = totals.get(section,0)+1
		# What only a machine lifts offers no key.
		var key := "" if game.model.definitions.parts[kind].carry_class=="equipment" else "E"
		if game.target.get("kind","")!=kind or game.targeting.offered_key!=key:
			missed.append([kind,game.target.get("kind","")])
	var stocked := {"foot_1":52,"foot_2":112,"hip_1":39,"hip_2":17,"limbs_torso":39,"head":25,
		"leg_drives":83,"core_works":54,"core_shell":47,"legs":10,"chest":128,"fasteners":33}
	expect(totals==stocked and missed.is_empty(),"First aim at each stocked card: %s missed %s"%[totals,missed.slice(0,10)])

func shelf_aim() -> void:
	# Foot stage on main (4da5fc16), same 28 looks per stocked shelf; the core shell's
	# without the narrow keel rail's, a build since then (core_shell_input_test aims at it).
	const MAIN = {"foot_1":[244,0,448],"foot_2":[416,4,532],"hip_1":[530,19,756],"hip_2":[291,56,476],
		"limbs_torso":[475,8,588],"head":[235,11,308],"leg_drives":[117,8,168],"core_works":[380,21,448],
		"core_shell":[343,18,364],"legs":[129,7,196],
		# As stocked (EN3), without what begins a build; the wrong ones are looks from aside across its narrow ring slots.
		"leg_engine":[551,35,644]}
	var totals := {}
	for kind in game.storage.shelf_kinds:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section=="orientation" or game.model.count_at(kind,"bin")==0:continue
		# The calf engine's stand between the leg's: counted by themselves.
		if Core.data(Core.ENGINE).parts.has(kind):section = "leg_engine"
		var count: Array = totals.get_or_add(section,[0,0,0])
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var centre := (prop.global_transform*prop.mesh.get_aabb()).get_center()
		var card: Vector3 = game.storage.aim_point(bin)
		for distance in [.8,1.2,1.6,2.0]:
			for side in [-1.2,-.8,-.4,0,.4,.8,1.2]:
				var feet: Vector3 = card+bin.global_basis*Vector3(side,0,distance)
				feet.y = .01
				game.automation.place_player(feet)
				game.camera.position.y = 1.63
				game.automation.look_at_point(centre)
				game._update_target()
				count[2] += 1
				if game.targeting.offered_key=="E":
					count[0 if game.target.get("kind","")==kind else 1] += 1
	print("SHELF_AIM ",totals)
	for section in MAIN:
		var result: Array = totals[section]
		var before: Array = MAIN[section]
		expect(result[2]==before[2] and result[0]>=before[0] and result[1]<=before[1],
			"Aim at shelf centres %s: %s vs %s on main"%[section,result,before])
	var right: int = totals.foot_2[0]+totals.core_works[0]
	var wrong: int = totals.foot_2[1]+totals.core_works[1]
	expect(right>=919 and wrong<=13,"Aisle 2 shelf centres: %d/980 right, %d wrong"%[right,wrong])
	expect(totals.hip_2[0]>=445 and totals.hip_2[1]==0,"Both pairs of hip panels have a clear opening")
	expect(totals.hip_1[0]>=711 and totals.hip_1[1]<=3,"Keep the aisle 3 pickups on the merge")
	# Halfway between the regular grid's sample rays at the shared wall.
	for kind in ["pv-101","pv-102-l","pv-102-r","pv-314"]:
		var bin: Node3D = game.bins[kind]
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		for dz in [-.7,.7]:
			var feet := Vector3(2.3,.01,bin.global_position.z+dz)
			game.automation.place_player(feet)
			game.camera.position.y = 1.63
			game.automation.look_at_point((prop.global_transform*prop.mesh.get_aabb()).get_center())
			game._update_target()
			expect(game.targeting.offered_key=="E" and game.target.get("kind","")==kind,
				"Take %s at %s, clear of the next aisle"%[kind,feet])

func shelf_views() -> void:
	var door: MeshInstance3D = game.bins["pc-514"].get_node("ShelfPart")
	# FA-100-A overhangs the end and must stay drawn. FA-101 sits
	# wholly inside the same run and must still switch off behind it.
	var tip: MeshInstance3D = game.bins["fa-100-a"].get_node("ShelfPart")
	var rail: MeshInstance3D = game.bins["fa-101"].get_node("ShelfPart")
	var coil: MeshInstance3D = game.bins["pc-307"].get_node("ShelfPart")
	for visit in [[6.1,-5,true,false],[10.1,-5,false,true],[6.1,-13,true,false],[6.1,-5,true,false]]:
		game.automation.place_player(Vector3(visit[0],.01,visit[1]))
		game.storage._cull_stock()
		expect(tip.layers==1 and (door.layers==1)==visit[2] and (coil.layers==1)==visit[2] and (rail.layers==1)==visit[3],
			"Stock on both sides renders again on entry to "+str(visit.slice(0,2)))

func core_bins() -> Array:
	return game.bins.keys().filter(func(kind):return kind.begins_with("pc-") and game.model.count_at(kind,"bin")>0)

## All 770 pieces are stock with one home a number, and thin plates show their face.
func shelves() -> void:
	var stocked: Array = Core.data().items.filter(func(item):return game.model.items[item.instance_id].location=="bin")
	var homeless: Array = Core.data().parts.keys().filter(func(kind):return not game.bins.has(kind))
	# Each coil, lead and cap starts from its own first piece, which waits on the rack, and
	# the shell from its narrow keel rail, on its shelf.
	var begun: int = game.config.builds.filter(func(build):return build.id.begins_with("core_") or build.id=="power_core").size()
	expect(begun==10 and stocked.size()==770-begun and homeless==["pc-309"] and hall.same_stock=={"PC-309":"PC-307"},"All 770 pieces are stocked or begin a build, each number in its place; the outer winding is on the inner one's reel: %d %s"%[stocked.size(),str(homeless)])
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
	var stock := core_bins()
	for kind in game.bins:
		if kind not in stock and game.bins[kind].get_meta("section") in ["foot_2","core_works"] and game.model.count_at(kind,"bin")>0:stock.append(kind)
	for crouched in [false,true]:
		game.crouched = crouched
		game.camera.position.y = .93 if crouched else 1.63
		for kind in stock:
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
	expect(looks==1122 and missed.is_empty(),"E takes every core part and the shared foot stock from the aisle: %d of %d looks missed %s"%[missed.size(),looks,str(missed.slice(0,6))])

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
	# Use the same folded decks, load pads and solids as the hall.
	var rack := preload("res://scripts/workshop_blockout.gd").new()
	game.add_child(rack)
	var pieces: Array = layout.workshop.solids.filter(func(piece):return piece.id.begins_with("core_rack_"))
	rack.setup(game,{"groups":{},"plates":{},"solids":pieces})
	var decks := []
	var pads := 0
	for id: String in rack.pieces:
		var piece: Dictionary = rack.pieces[id]
		var visual: MeshInstance3D = piece.visual
		expect(visual.mesh is ArrayMesh and visual.mesh.get_surface_count()==1,id+" uses the rack finish")
		if id.begins_with("core_rack_pad_"):pads += 1
		if id.begins_with("core_rack_deck_"):
			decks.append(visual.mesh)
			var box: AABB = visual.transform*visual.mesh.get_aabb()
			expect(box.get_center().is_equal_approx(piece.body.position) and box.size.is_equal_approx(piece.shape.shape.size),
				id+" mat and rolled lip fit their solid")
	expect(pads==23 and decks.size()==7 and decks.all(func(mesh):return mesh==decks[0]),"Seven repeated decks and all 23 places")
	for build in builds:
		if build!=whole:game.builds[build.id] = build
	game.runtime.register_node(whole.id,rack)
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
