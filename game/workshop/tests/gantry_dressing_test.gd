extends "res://tests/kit/harness.gd"
## Isolated actual blockout/art integration, no robot stages or renderer.
const Fixture = preload("res://tests/kit/equipment_fixture.gd")
const Dressing = preload("res://scripts/gantry_dressing.gd")
const Access = preload("res://scripts/workshop_access.gd")
const Lift = preload("res://scripts/work_access_lift.gd")

class TrackedBlockout extends "res://scripts/workshop_blockout.gd":
	var publications: Array = []
	func publish(ids: Array = []) -> void:
		publications.append(ids.duplicate())
		super.publish(ids)

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game = Fixture.new();root.add_child(game)
	var spec: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/workshop-layout.json")).workshop
	var world = TrackedBlockout.new();game.add_child(world);world.setup(game,spec)
	var access = Access.new();game.add_child(access);access.setup(game,world)
	var lifts: Array = []
	for side in spec.elevators:
		var data: Dictionary=spec.elevators[side]
		var lift=Lift.new();game.add_child(lift)
		var stops: Array[float]=[];stops.assign(data.levels)
		lift.setup(game,side,AssemblyRuntime.vec(data.origin),Vector2(data.size[0],data.size[1]),stops,data)
		lifts.append(lift)
	_check_landing_fills(world,lifts,access)
	_check_mirrored_access(world,access)
	_bench_profiles()
	_check_low_stands(world)
	var before = _collision_state(game)
	var original: Dictionary = {}
	for id in world.pieces:
		var visual: MeshInstance3D=world.pieces[id].visual
		original[id]={"mesh":visual.mesh,"transform":visual.transform,"parent":visual.get_parent(),"visible":visual.visible,"material":visual.material_override}
	var states: Array=[]
	for lift in lifts:states.append(lift.capture())
	var dressing = Dressing.new();dressing.build(world,lifts)
	_check_fittings(world,lifts)
	expect(_collision_state(game)==before,"visual detailing changes no collision nodes, shapes, transforms, layers or masks")
	expect(world.spec==spec,"authored layout data remains identical")
	var changed: Array=[];var untouched: Array=[]
	for id in world.pieces:
		var visual: MeshInstance3D=world.pieces[id].visual
		var prior: Dictionary=original[id]
		if Dressing.selected(id):
			if visual.mesh==prior.mesh or visual.transform!=prior.transform or visual.get_parent()!=prior.parent or visual.visible!=prior.visible:changed.append(id)
		else:
			if visual.mesh!=prior.mesh or visual.material_override!=prior.material or visual.transform!=prior.transform:untouched.append(id)
	expect(changed.is_empty(),"all selected members receive detail while retaining their nodes, poses and visibility: "+str(changed))
	expect(untouched.is_empty(),"unselected room, stock, rigs and crane remain untouched: "+str(untouched))
	var outline = preload("res://scripts/interaction_outline.gd").new();game.add_child(outline)
	for id in world.pieces:
		if not id.begins_with("gantry_jaw_") or not id.ends_with("_handle"):continue
		var handle: MeshInstance3D=world.pieces[id].visual
		outline.focus(handle)
		var copy: Dictionary=outline.copies.get(handle.get_instance_id(),{})
		expect(not copy.is_empty() and copy.outline.mesh==handle.mesh and copy.outline.get_parent()==handle and handle.material_override is ShaderMaterial,"jaw control retains its outline on the detailed opaque mesh: "+id)
	outline.free()
	var outside: Array=[];var bad_faces: Array=[];var triangles=0
	var grip_count := 0
	var grip_faces := 0
	var runs := 0
	var decks := 0
	var repeats := {}
	for record in dressing.records:
		var mesh: ArrayMesh=record.visual.mesh
		if record.has("guard_floor"):
			runs += 1
			_check_run(record)
		if record.role=="deck":
			decks += 1
			var size: Vector3 = record.original_bounds.size
			if repeats.has(size) and repeats[size]!=mesh:outside.append(record.id+" duplicate mesh")
			repeats[size] = mesh
			var h := size.y/2
			var lip: Vector3 = Vector3(size.x/2,h-.40*size.y+.001,0)
			var web := Vector3(size.x/2,lip.y-.002,0)
			var rim_hit: Variant = _hit(mesh,lip+Vector3.RIGHT*.05,lip-Vector3.RIGHT*.05)
			var web_hit: Variant = _hit(mesh,web+Vector3.RIGHT*.05,web-Vector3.RIGHT*.05)
			if not rim_hit is Vector3 or not web_hit is Vector3 or not is_equal_approx(rim_hit.x,lip.x) or web_hit.x>lip.x-.007:
				outside.append(record.id+" missing nosing or recessed web")
		if not _within(mesh,_envelope(record)):outside.append(record.id)
		if not record.has("guard_floor") and not mesh.get_aabb().is_equal_approx(record.original_bounds):outside.append(record.id+" changed extents")
		if not _outward(mesh):bad_faces.append(record.id)
		if record.has("grip"):
			grip_count+=1
			grip_faces+=_triangles(mesh)
		else:triangles+=_triangles(mesh)
	for node in dressing.additions:
		if not _within(node.mesh,node.get_parent().mesh.get_aabb()):outside.append(String(node.name))
		triangles+=_triangles(node.mesh)
	expect(runs==53 and decks==28,"49 runs, four folding guards and 28 generated slabs, plus four kit thresholds and two cars checked separately: %d %d"%[runs,decks])
	expect(outside.is_empty(),"every replacement respects its slab or rail envelope, including recessed fasteners: "+str(outside))
	expect(bad_faces.is_empty(),"all generated faces have clockwise front winding, nonzero area and outward normals: "+str(bad_faces))
	# The 39 retired sections used 11 x 28 and 28 x 44 triangles.
	# Reserve their former share even when costing the imported kit separately.
	expect(grip_count==39 and grip_faces<=16600,"complete hip grip kit, one drawing per solid: %d / %d"%[grip_count,grip_faces])
	expect(triangles+1540<30000,"generated gantry/access steel stays below 30000 triangles: "+str(triangles))
	expect(dressing.materials.size()==6 and dressing.additions.size()==4 and dressing.labels.size()==4,"six shared finishes, four combined fastener meshes and four level stencils; no per-fastener nodes")
	for node in dressing.labels:
		var h: Vector3=node.get_parent().mesh.get_aabb().size/2
		var face: Variant = _hit(node.get_parent().mesh,Vector3(0,0,-h.z-.05),Vector3.ZERO)
		var ink: AABB = node.transform*node.mesh.get_aabb()
		expect(ink.position.y>-.1+.022 and ink.end.y<.1-.080,"full stencil fits between the lower flange and 80 mm nosing")
		expect(face is Vector3 and is_equal_approx(node.position.z,face.z-.001) and node.basis.z.dot(Vector3.FORWARD)>.99 and not node.mesh.material.no_depth_test and node.mesh.material.shading_mode==BaseMaterial3D.SHADING_MODE_PER_PIXEL,"stencil faces out 1 mm off the deck and receives lighting")
		expect(node.mesh.material.albedo_texture == preload("res://assets/lettering/signs.png") and node.get_meta("legend") in ["8.4 m HIP","20.6 m ROPE ACCESS"],"the stops named by the manual remain stencilled")
	for x in ["8.8","17.2"]:
		var base: MeshInstance3D=world.pieces["gantry_foot_"+x].visual
		var pattern: Vector4 = base.material_override.get_shader_parameter("anchor_centres")
		expect(pattern.is_equal_approx(Vector4(.5,.12,.575,-.025)),"distant anchor relief uses all four pocket centres")
		for px in [-.5,.5]:
			for pz in [-.6,.55]:
				var hit: Variant=_hit(base.mesh,Vector3(px,1,pz),Vector3(px,-1,pz))
				expect(hit is Vector3 and is_equal_approx(hit.y,.12),"foundation pocket has a real 30 mm recess at "+x+" / "+str(Vector2(px,pz)))
		var top: Variant=_hit(base.mesh,Vector3(.4,1,0),Vector3(.4,-1,0))
		expect(top is Vector3 and is_equal_approx(top.y,.15),"foundation walking face keeps its original height")
		var column: MeshInstance3D=world.pieces["gantry_column_"+x].visual
		var cover: Variant=_hit(column.mesh,Vector3(0,1.90-column.position.y,-1),Vector3(0,1.90-column.position.y,1))
		expect(cover is Vector3 and is_equal_approx(cover.z,-.297),"inspection cover is a real 3 mm inset, not a coplanar overlay")
	# Verify the actual dressed vertices against the original moving envelope at
	# multiple continuous poses, including finger retraction and folded guards.
	for phase in [0.0,.07,.22,.37,.63,.89,1.0]:
		var values: Dictionary={}
		for key in access.channels:values[key]=phase
		world.apply_frames(access.frames_at(values))
		var escaped: Array=[]
		for record in dressing.records:
			var visual: MeshInstance3D=record.visual
			if visual.get_parent()!=record.parent or visual.transform!=record.transform:escaped.append(record.id)
			var prior: AABB=visual.global_transform*_envelope(record)
			var now: AABB=visual.global_transform*visual.mesh.get_aabb()
			if not prior.grow(.00001).encloses(now):escaped.append(record.id+" world envelope")
		expect(escaped.is_empty(),"detail remains inside moving wings/fingers/bridges/guards at phase "+str(phase)+": "+str(escaped))
	for i in lifts.size():
		var lift: Node3D=lifts[i]
		expect(lift.capture()==states[i],"art pass leaves lift state and stops unchanged")
		_check_lift_meshes(world,lift)
		for level in lift.stops:
			lift.height=level;lift._pose()
			var escaped: Array=[]
			_check_key_sight(lift)
			var car: MeshInstance3D = lift.deck.get_node("lift_"+lift.lift_name+"_car")
			if car.global_position!=lift.global_position+Vector3.UP*level:escaped.append(car.name)
			for j in 2:
				var frame: Node3D = lift._guide_carriages[j]
				var shoe: Node3D = frame.get_node("lift_"+lift.lift_name+"_carriage_"+str(j))
				var carrier: MultiMeshInstance3D = lift.finish.chains[j]
				var cable_end: Vector3 = carrier.transform*Lift.Finish.link_pose(carrier.multimesh.instance_count-1,frame.position.y).origin
				var guide: Array = lift.layout_options.guide_positions[j]
				var terminal := Vector3(guide[0]+signf(guide[0])*.018,minf(level+.2,20)+.038,guide[1]+.059)
				if not cable_end.is_equal_approx(terminal):escaped.append(carrier.name)
				if not shoe.global_position.is_equal_approx(lift.global_position+Vector3.UP*minf(level+.2,20)):escaped.append(shoe.name)
			for door in lift.side_gates:
				if door.disabled==door.get_meta("visual").visible:escaped.append("gate")
			expect(escaped.is_empty(),"lift detailing follows original carriage and guides at "+str(level))
	_check_selective_motion(world)
	_check_walkway_lights(game,world,access)
	_check_fixed_deck_faces(world)
	_check_distance(game,dressing,lifts)
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/gantry-dressing.json",{"scope":"actual authored blockout; visual envelopes, recess geometry, collision identity and supplied intermediate equipment poses; no rendered or player acceptance","records":dressing.records.size(),"triangles":triangles+grip_faces,"grip":grip_faces,"unique_meshes":dressing.meshes.size(),"materials":dressing.materials.size(),"checks":checks})
	print("GANTRY_DRESSING ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## A bound in the parent frame holds for the whole stroke. Test each
## actual drawing, including the profiles used across the room.
func _check_fittings(world, lifts: Array) -> void:
	const Controls = preload("res://scripts/control_finish.gd")
	const Crane = preload("res://scripts/crane_finish.gd")
	var failures := []
	for lift in lifts:
		for entry in lift._buttons:
			var node: MeshInstance3D = entry.node
			expect(node.mesh is ArrayMesh and node.mesh.get_surface_count()==1 and entry.radius==.11,
				lift.lift_name+" "+entry.action+" retains its own working face")
			for mesh in [node.mesh,node.mesh.get_meta("far_profile")]:
				if not _within(mesh,AABB(Vector3(-.12,-.09,-.0275),Vector3(.24,.18,.055))):failures.append(entry.action)
	var limits := {"clip":Vector3(.12,.18,.12),"end":Vector3(.10,.16,.10),
		"gate":Vector3(1,.09,.06),"line":Vector3(.018,1,.018)}
	for kind in limits:
		var part := Controls.mesh(kind)
		for mesh in [part,part.get_meta("far_profile",part)]:
			if not _within(mesh,AABB(-limits[kind]/2,limits[kind])):failures.append(kind)
	for mesh in [Controls.mesh("crank"),Controls.mesh("crank").get_meta("far_profile")]:
		for point in mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
			if Vector2(point.x,point.z).length()>Controls.CRANK_RIM or point.y<-.0501 or point.y>.0601:
				failures.append("crank")
				break
	var gear := {"magnet":Vector3(.12,.09,.12),"shoulder":Vector3(.08,.10,.10),
		"mast":Vector3(.035,1,.035),"cable":Vector3(.025,1,.025),"long":Vector3.ONE,"across":Vector3.ONE}
	for kind in gear:
		if not _within(Crane.mesh(kind),AABB(-gear[kind]/2,gear[kind])):failures.append(kind)
	var projections := {"crane_bridge":{},"crane_trolley":{}}
	for id in projections:
		var piece: Dictionary = world.pieces[id]
		var size := AssemblyRuntime.vec(piece.spec.size)
		var full: Mesh = piece.visual.mesh
		for mesh in [full,full.get_meta("far_profile")]:
			if not _within(mesh,AABB(-size/2,size)):failures.append(id)
			# The bridge and trolley move together in Z. Project every
			# triangle along trolley travel into the same YZ plane.
			var faces: PackedVector3Array = mesh.get_faces()
			for i in range(0,faces.size(),3):
				var bounds := AABB(faces[i],Vector3.ZERO).expand(faces[i+1]).expand(faces[i+2])
				var at: Vector3 = piece.visual.global_position+bounds.position
				projections[id][Rect2(at.z,at.y,bounds.size.z,bounds.size.y)] = true
	# Include both mixed detail pairs. Surface contact on the tracks is
	# intended. Reject any penetration above ten micrometres.
	for a: Rect2 in projections.crane_bridge:
		for b: Rect2 in projections.crane_trolley:
			if a.end.x>b.position.x+.00001 and b.end.x>a.position.x+.00001 and a.end.y>b.position.y+.00001 and b.end.y>a.position.y+.00001:
				failures.append([a,b])
	expect(failures.is_empty(),"Control sweeps, wires, retracting frame and full trolley travel: "+str(failures.slice(0,4)))

## The hand tube retains its exact original bounds. The mid tube and toe
## board must be directly below it, between the same cut ends. Rear guards
## already have full-height moving envelopes and keep those unchanged.
func _envelope(record: Dictionary) -> AABB:
	var bounds: AABB = record.original_bounds
	if record.has("guard_floor") and bounds.size.y<.1:
		var deck := 0.0
		if record.parent is TrackedBlockout:deck = 20.6 if record.transform.origin.y>20 else 8.4
		return bounds.expand(Vector3(0,deck-record.transform.origin.y,0))
	return bounds

func _check_run(record: Dictionary) -> void:
	var bounds := _envelope(record)
	var size := bounds.size
	var across := 2 if size.x>size.z else 0
	var along := 2-across
	var top := bounds.end.y-size[across]/2
	var middle := bounds.position.y+.55
	var mesh: ArrayMesh = record.visual.mesh
	var crown := AABB(Vector3(0,top,0),Vector3.ZERO)
	var knee := AABB(Vector3(0,middle,0),Vector3.ZERO)
	var toe := Vector3.UP*(bounds.position.y+.08)
	var board := AABB(toe,Vector3.ZERO)
	for v in mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		if v.y>=top-size[across]/2-.00001:crown = crown.expand(v)
		if absf(v.y-middle)<.025:knee = knee.expand(v)
		if is_equal_approx(v.y,bounds.position.y+.152):board = board.expand(v)
	var hand: AABB = record.original_bounds
	if hand.size.y>.1:
		hand.position.y = top-size[across]/2
		hand.size.y = size[across]
	var axis := Vector3.RIGHT if across==0 else Vector3.BACK
	var start := bounds.position[along]
	if record.id in ["wing_left_8.4_front_rail_0","wing_left_20.6_front_rail_0"]:
		start = .80-record.transform.origin.x
	expect(crown.is_equal_approx(hand) and is_equal_approx(knee.position[along],start)
		and is_equal_approx(knee.end[along],bounds.end[along])
		and is_equal_approx(board.position[along],start+.006) and is_equal_approx(board.end[along],bounds.end[along]-.006)
		and knee.size[across]>.04 and knee.size.y>.04 and is_equal_approx(knee.get_center().y,middle)
		and _hit(mesh,toe-axis*.1,toe+axis*.1) is Vector3,record.id+" has the original top, double tubes and toe board")

func _check_fixed_deck_faces(world: Node3D) -> void:
	var decks: Array=[]
	for piece in world.pieces.values():
		if piece.spec.material=="deck" and piece.spec.parent.is_empty() and Dressing.selected(piece.spec.id):decks.append(piece)
	var overlaps: Array=[]
	for i in decks.size():
		var a: AABB=decks[i].visual.global_transform*decks[i].visual.mesh.get_aabb()
		for j in range(i+1,decks.size()):
			var b: AABB=decks[j].visual.global_transform*decks[j].visual.mesh.get_aabb()
			if not is_equal_approx(a.end.y,b.end.y):continue
			var width=minf(a.end.x,b.end.x)-maxf(a.position.x,b.position.x)
			var depth=minf(a.end.z,b.end.z)-maxf(a.position.z,b.position.z)
			if width>.00001 and depth>.00001:overlaps.append(decks[i].spec.id+" / "+decks[j].spec.id)
	expect(overlaps.is_empty(),"fixed walkway top faces have no coplanar overlap at any corner: "+str(overlaps))

func _check_walkway_lights(game: Node3D, world: Node3D, access: Node3D) -> void:
	var before: Dictionary=_collision_state(game)
	var lighting=preload("res://scripts/hangar_dressing.gd").new(game)
	lighting._materials()
	lighting._walkway_strips(world)
	expect(_collision_state(game)==before,"under-deck fixtures add no collision or equipment bodies")
	var fixtures: Array=[]
	for id in world.pieces:
		var deck: MeshInstance3D=world.pieces[id].visual
		var housing=deck.get_node_or_null("WalkwayStripHousing")
		if housing==null:continue
		fixtures.append([deck,housing])
		var lens: MeshInstance3D=housing.get_node("WalkwayStripLens")
		var deck_box: AABB=deck.mesh.get_aabb()
		var housing_box: AABB=housing.transform*housing.mesh.get_aabb()
		var lens_box: AABB=housing.transform*lens.transform*lens.mesh.get_aabb()
		expect(is_equal_approx(housing_box.end.y,deck_box.position.y) and housing_box.position.x>deck_box.position.x and housing_box.end.x<deck_box.end.x and housing_box.position.z>deck_box.position.z and housing_box.end.z<deck_box.end.z,"strip is physically mounted within the underside of "+id)
		expect(is_equal_approx(lens_box.end.y,housing_box.position.y) and lens.material_override.emission_enabled,"luminous strip meets the bottom of its housing: "+id)
		expect(housing.find_children("*","Light3D",true,false).is_empty(),"the strip only glows: "+id)
	expect(fixtures.size()==10,"upper perimeter additions carry mounted strips")
	for phase in [0.0,.5,1.0]:
		world.apply_frames(access.frames_at({"8.4":0.0,"20.6":phase,"rear":0.0}))
		var detached: Array=[]
		for pair in fixtures:
			var deck: MeshInstance3D=pair[0];var housing: MeshInstance3D=pair[1]
			var relative: Transform3D=deck.global_transform.affine_inverse()*housing.global_transform
			if not relative.is_equal_approx(housing.transform):detached.append(String(deck.name))
			var deck_box: AABB=deck.global_transform*deck.mesh.get_aabb()
			var housing_box: AABB=housing.global_transform*housing.mesh.get_aabb()
			if not is_equal_approx(housing_box.end.y,deck_box.position.y):detached.append(String(deck.name))
		expect(detached.is_empty(),"under-deck fixtures stay attached through upper-leaf swing at "+str(phase)+": "+str(detached))
	world.apply_frames(access.frames_at(access.values()))

func _check_selective_motion(world) -> void:
	# Compare the index with the original ancestry walk for every authored group.
	var mismatches: Array = []
	for id in world.groups:
		var expected: Array[RID] = []
		for piece in world.pieces.values():
			if piece.has("body") and world.belongs_to(piece.spec.parent,[id]):expected.append(piece.body.get_rid())
		if world.rids_for_groups([id]) != expected:mismatches.append(id)
	expect(mismatches.is_empty(),"indexed collision membership matches authored ancestry for every group: "+str(mismatches))
	var jaw = "gantry_jaw_l_fore"
	var at: Transform3D = world.groups[jaw].transform
	at.origin.y += .125
	world.publications.clear()
	world.apply_frames({jaw:at})
	expect(world.publications == [[jaw]] and world.rids_for_groups([jaw]).size()==3,"one hook publishes only its three colliders (boss, finger, pin)")
	for piece in world.group_pieces[jaw]:
		var actual: Transform3D = PhysicsServer3D.body_get_state(piece.body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM)
		expect(actual.is_equal_approx(piece.body.global_transform),"jaw physics transform is current before the next physics tick: "+piece.spec.id)
	world.publications.clear()
	world.apply_frames({jaw:at})
	expect(world.publications.is_empty(),"unchanged jaw poses do not publish any colliders")
	# A parent move must include its descendants, even with an unchanged child override.
	var parent_pose: Transform3D = world.groups.crane_bridge.transform
	parent_pose.origin.z += .25
	world.apply_frames({"crane_bridge":parent_pose,"crane_trolley":world.groups.crane_trolley.transform})
	var parent_rids: Array = world.rids_for_groups(["crane_bridge"])
	var union_rids: Array = world.rids_for_groups(["crane_bridge","crane_trolley"])
	expect(parent_rids == union_rids,"overlapping parent and child selections do not duplicate colliders")
	var stale: Array = []
	for piece in world.group_pieces.crane_bridge:
		var actual: Transform3D = PhysicsServer3D.body_get_state(piece.body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM)
		if not actual.is_equal_approx(piece.body.global_transform):stale.append(piece.spec.id)
	expect(stale.is_empty(),"moving a parent publishes all descendant colliders in the same tick: "+str(stale))
	var insert = "bulky_insert_backpack"
	world.enable_group(insert,false)
	expect(world.shapes_at([insert],{}).is_empty(),"indexed sweeps omit disabled inserts")
	world.enable_group(insert,true)
	var enabled: Array = world.shapes_at([insert],{})
	expect(not enabled.is_empty() and enabled.size()==world.group_pieces[insert].size(),"indexed sweeps see re-enabled inserts without rebuilding membership")
	world.enable_group(insert,true)
	expect(world.shapes_at([insert],{}).size()==enabled.size(),"repeated insert selection preserves enabled collision shapes")

func _piece_bounds(piece: Dictionary) -> AABB:
	var shape: CollisionShape3D = piece.shape
	return shape.global_transform*AABB(-shape.shape.size/2,shape.shape.size)

func _check_landing_fills(world, lifts: Array, access) -> void:
	var expected: Dictionary = {}
	for entry in [["left",8.4,3.22,3.5,23.30],["left",20.6,3.22,3.5,23.30],["right",8.4,20.92,21.0,30.25],["right",20.6,18.0,18.28,30.25]]:
		var id = "lift_"+entry[0]+"_"+str(entry[1])+"_landing_floor"
		expected[id]=AABB(Vector3(entry[2],entry[1]-.2,entry[4]),Vector3(entry[3]-entry[2],.2,1.5))
	var actual: Array = world.pieces.keys().filter(func(id):return id.begins_with("lift_") and id.ends_with("_landing_floor"))
	expect(actual.size()==4,"four fixed thresholds connect only the new raised landings")
	for id in expected:
		expect(world.pieces.has(id),"landing plate exists: "+id)
		if not world.pieces.has(id):continue
		var piece: Dictionary = world.pieces[id]
		var bounds: AABB = _piece_bounds(piece)
		expect(piece.body.get_parent()==world and bounds.is_equal_approx(expected[id]),"plate has fixed parent, flush top and doorway bounds: "+id)
		var left: bool = "_left_" in id
		var lift = lifts[0] if left else lifts[1]
		var deck_shape: CollisionShape3D = null
		for child in lift.deck.get_children():
			if child is CollisionShape3D and child.shape is BoxShape3D and child.shape.size.is_equal_approx(Vector3(2.6,.12,2.6)):deck_shape=child
		expect(deck_shape!=null,"real lift deck collision is available: "+id)
		if deck_shape==null:continue
		var car: AABB = deck_shape.global_transform*AABB(-deck_shape.shape.size/2,deck_shape.shape.size)
		var gap: float = maxf(car.position.x-bounds.end.x,bounds.position.x-car.end.x)
		expect(absf(gap-.02)<.00002,"plate reduces landing slot to 20 mm without touching car: "+id)
		# Include closed doors and guide shoes; test their complete vertical
		# travel envelopes, not just a parked empty car or JSON dimensions.
		var collisions: Array = []
		for child in lift.deck.get_children():
			if not child is CollisionShape3D or not child.shape is BoxShape3D:continue
			var swept: AABB = child.global_transform*AABB(-child.shape.size/2,child.shape.size)
			swept.position.y += lift.stops[0]-lift.height
			swept.size.y += lift.stops[-1]-lift.stops[0]
			if bounds.grow(.001).intersects(swept):collisions.append(str(child.name))
		expect(collisions.is_empty(),"plate clears all car hardware for full lift travel: "+id+" "+str(collisions))
	for state in [{},{"20.6":1.0},{"8.4":1.0,"rear":1.0},{"8.4":1.0,"rear":1.0,"20.6":1.0}]:
		world.apply_frames(access.frames_at(state))
		var moved: Array = []
		for id in expected:
			if world.pieces.has(id) and not _piece_bounds(world.pieces[id]).is_equal_approx(expected[id]):moved.append(id)
		expect(moved.is_empty(),"landing plates stay fixed with front channels "+str(state)+": "+str(moved))
	world.apply_frames(access.frames_at(access.values()))

# Compare actual box corners, not just AABBs: intermediate rotated leaves must
# be reflections too. Names of local front/rear rails swap on the 180-degree copy.
func _mirrored_box(left_at: Transform3D, left_box: AABB, right_at: Transform3D, right_box: AABB) -> bool:
	for i in 8:
		var point: Vector3 = left_at*left_box.get_endpoint(i)
		point.x = 26-point.x
		var matched = false
		for j in 8:
			if point.distance_to(right_at*right_box.get_endpoint(j))<.00002:matched = true;break
		if not matched:return false
	return true

func _check_mirrored_access(world, access) -> void:
	var pairs: Dictionary = {}
	for id in world.pieces:
		if not "left" in id or ("right" in id and id.find("right")<id.find("left")):continue
		if not ["wing_left_","finger_","rear_outer_","rear_inner_","hip_apron_","access_gate_"].any(func(prefix):return id.begins_with(prefix)):continue
		var other: String = id.replace("left","SIDE").replace("right","left").replace("SIDE","right")
		if id.begins_with("wing_left_"):
			other = other.replace("_front_","_rear_") if "_front_" in other else other.replace("_rear_","_front_")
		# Fixed fore/aft posts are numbered by increasing world X.
		if world.pieces[id].spec.parent.is_empty() and ("_front_post" in id or "_rear_post" in id):
			other = other.left(-1)+("1" if id.ends_with("0") else "0")
		pairs[id] = other
	var states: Dictionary = {}
	for state in [{},{"20.6":1.0},{"8.4":1.0,"rear":1.0},{"8.4":1.0,"rear":1.0,"20.6":1.0}]:states[str(state)] = state
	# Boundaries and partial poses cover guard collapse, inner fold, outer rise,
	# finger retraction and wing swing, independently and together.
	for phase in [.0,.07,.15,.22,.25,.37,.6,.63,.89,1.0]:
		for channel in ["8.4","rear","all"]:
			var values: Dictionary = {"8.4":0.0,"rear":0.0,"20.6":0.0}
			for key in values:
				if channel=="all" or key==channel:values[key] = phase
			states[channel+"/"+str(phase)] = values
	for label in states:
		world.apply_frames(access.frames_at(states[label]))
		var bad: Array = []
		for id in pairs:
			if not world.pieces.has(pairs[id]):bad.append(id+" missing partner");continue
			var a: Dictionary = world.pieces[id]
			var b: Dictionary = world.pieces[pairs[id]]
			if a.has("shape")!=b.has("shape") or a.visual.visible!=b.visual.visible:
				bad.append(id+" collision/visibility");continue
			if not _mirrored_box(a.visual.global_transform,a.visual.mesh.get_aabb(),b.visual.global_transform,b.visual.mesh.get_aabb()):bad.append(id+" visual")
			if not a.has("shape"):continue
			var at: Transform3D = PhysicsServer3D.body_get_state(a.body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM)
			var bt: Transform3D = PhysicsServer3D.body_get_state(b.body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM)
			if a.shape.disabled!=b.shape.disabled or a.body.collision_layer!=b.body.collision_layer or not _mirrored_box(at*a.shape.transform,AABB(-a.shape.shape.size/2,a.shape.shape.size),bt*b.shape.transform,AABB(-b.shape.shape.size/2,b.shape.shape.size)):bad.append(id+" physics")
		expect(bad.is_empty(),"access decks and guards mirror about X13 at "+label+": "+str(bad))
	world.apply_frames(access.frames_at({"8.4":0.0,"rear":0.0,"20.6":0.0}))
	for side in ["left","right"]:
		# Hip work patch stays 1.2 m long and flush to the shortened wing edge,
		# 0.5 m outboard of the look-demo thighs (2026-12-20). The standing-height
		# entrance band must have no rail across it on either side.
		var x: float = 9.05 if side=="left" else 15.75
		var finger: AABB = _piece_bounds(world.pieces["finger_"+side+"_8.4_floor"])
		expect(finger.is_equal_approx(AABB(Vector3(x,8.2,24.5),Vector3(1.2,.2,1.2))),"hip finger keeps its existing work patch: "+side)
		var entrance = AABB(Vector3(x,8.41,24.25),Vector3(1.2,1.7,.5))
		var blockers: Array = []
		for id in world.pieces:
			var piece: Dictionary = world.pieces[id]
			if piece.has("shape") and not piece.shape.disabled and piece.body.collision_layer!=0 and _piece_bounds(piece).intersects(entrance):blockers.append(id)
		expect(blockers.is_empty(),"hip finger entrance is open from the wing: "+side+" "+str(blockers))
		for leaf in ["outer","inner"]:
			var guard: AABB = _piece_bounds(world.pieces["rear_"+leaf+"_"+side+"_guard"])
			expect(absf(guard.position.z-28.55)<.00002 and absf(guard.end.z-28.63)<.00002,"rear leaf guard faces away from hip work: "+leaf+" "+side)
	world.apply_frames(access.frames_at(access.values()))

func _collision_state(root_node: Node) -> Dictionary:
	var result={};var pending: Array[Node]=[root_node]
	while not pending.is_empty():
		var node: Node=pending.pop_back()
		for child in node.get_children():pending.append(child)
		if node is CollisionObject3D:result[str(node.get_instance_id())]=[node.transform,node.collision_layer,node.collision_mask,node.get_parent().get_instance_id()]
		if node is CollisionShape3D:result[str(node.get_instance_id())]=[node.transform,node.shape.get_rid(),node.shape.get_debug_mesh().get_aabb(),node.disabled,node.get_parent().get_instance_id()]
	return result

func _within(mesh: Mesh, bounds: AABB) -> bool:
	for surface in mesh.get_surface_count():
		for vertex in mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
			if not bounds.grow(.00001).has_point(vertex):return false
	return true

func _triangles(mesh: Mesh) -> int:
	var count=0
	for surface in mesh.get_surface_count():
		var arrays: Array=mesh.surface_get_arrays(surface)
		count+=(arrays[Mesh.ARRAY_INDEX].size() if arrays[Mesh.ARRAY_INDEX]!=null else arrays[Mesh.ARRAY_VERTEX].size())/3
	return count

func _outward(mesh: Mesh) -> bool:
	for surface in mesh.get_surface_count():
		var a: Array=mesh.surface_get_arrays(surface);var vertices: PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array=a[Mesh.ARRAY_INDEX];var normals: PackedVector3Array=a[Mesh.ARRAY_NORMAL]
		for i in range(0,indices.size(),3):
			var x=indices[i];var y=indices[i+1];var z=indices[i+2]
			var cross=(vertices[y]-vertices[x]).cross(vertices[z]-vertices[x])
			if cross.length()<.00000001 or cross.dot(normals[x])>=0:return false
	return true

func _hit(mesh: Mesh, from: Vector3, to: Vector3) -> Variant:
	var result: Variant=null
	for surface in mesh.get_surface_count():
		var a: Array=mesh.surface_get_arrays(surface);var v: PackedVector3Array=a[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array=a[Mesh.ARRAY_INDEX]
		for i in range(0,indices.size(),3):
			var hit: Variant=Geometry3D.segment_intersects_triangle(from,to,v[indices[i]],v[indices[i+1]],v[indices[i+2]])
			if hit is Vector3 and (result==null or from.distance_squared_to(hit)<from.distance_squared_to(result)):result=hit
	return result

## In the carrier frame the vertex envelope is invariant for the whole
## stroke. gantry_layout sweeps the solids against scenery. Here include
## the cage below its rail, the corner connections and the open drive bay.
func _check_lift_meshes(world, lift: WorkAccessLift) -> void:
	const Kit = preload("res://scripts/rig_kit.gd")
	const Finish = preload("res://scripts/lift_finish.gd")
	var side: String = lift.lift_name
	var fixed: MeshInstance3D = lift.get_node("lift_"+side+"_fixed")
	var triangles := _triangles(fixed.mesh)
	var car: MeshInstance3D = lift.deck.get_node("lift_"+side+"_car")
	var spaces := [AABB(Vector3(-1.30,-.12,-1.30),Vector3(2.60,.12,2.60)),
		AABB(Vector3(-1.30,0,-1.30),Vector3(2.60,1.10,.08))]
	for sign_x in [-1,1]:
		for sign_z in [-1,1]:
			spaces.append(AABB(Vector3(1.26*sign_x,.55,1.025*sign_z)-Vector3(.04,.55,.275),Vector3(.08,1.10,.55)))
	var panel := AssemblyRuntime.vec(lift.layout_options.panel_position)
	spaces.append(AABB(panel-Vector3(.18,1.10,.08),Vector3(.36,.84,.16)))
	var stationary := [AABB(Vector3(1.30,0,-.75),Vector3(1.20,.152,1.50))]
	for i in lift.stops.size():
		var post = lift.layout_options.call_posts[i]
		if post!=null:
			var y: float = 0 if i==0 else lift.stops[i]
			stationary.append(AABB(Vector3(post[0]-.04,y,post[1]-.04),Vector3(.08,lift.stops[i]+.85-y,.08)))
	var errors := []
	for i in 2:
		var guide: Array = lift.layout_options.guide_positions[i]
		var at := Vector3(guide[0],0,guide[1])
		spaces.append(AABB(at+Vector3(-.115,0,-.19),Vector3(.23,.8,.22)))
		spaces.append(AABB(at*.92-Vector3(.15,0,.15),Vector3(.30,.24,.30)))
		stationary.append(AABB(at-Vector3(.05,0,.10),Vector3(.1,20.2,.18)))
		stationary.append(AABB(at-Vector3(.07,0,.275),Vector3(.14,.25,.55)))
		if side=="right":stationary.append(AABB(at+Vector3(-.15,20,-.04),Vector3(.10,.2,.12)))
		var frame: Node3D = lift._guide_carriages[i]
		var shoe: MeshInstance3D = frame.get_node("lift_"+side+"_carriage_"+str(i))
		_check_envelope(shoe,[AABB(at+Vector3(-.105,-.2,-.30),Vector3(.21,.4,.39)),
			AABB(at+Vector3(-.07,0,-.14),Vector3(.14,.70,.06))],errors)
		triangles += _triangles(shoe.mesh)
		var chain: MultiMeshInstance3D = lift.finish.chains[i]
		triangles += _triangles(chain.multimesh.mesh)*chain.multimesh.instance_count
		if chain.multimesh!=lift.finish.fine[0]:errors.append("duplicate cable poses")
		if chain.multimesh.instance_count!=Finish.LINKS:errors.append("missing links")
		for height in [.15,8.4,19.8,20.6]:
			for j in Finish.LINKS:
				var pose := Finish.link_pose(j,minf(height+.2,20))
				var h := minf(height+.2,20)
				var fast := Finish._straight_or_bend(j,h,Finish._return_start(h))
				if pose.origin.distance_to(fast.origin)>.00001 or pose.basis.y.distance_to(fast.basis.y)>.00005:errors.append("chain shortcut")
				var bounds: AABB = chain.transform*pose*chain.multimesh.mesh.get_aabb()
				if not AABB(at+Vector3(-.03,0,.048),Vector3(.06,20.2,.020)).encloses(bounds):errors.append("link")
		var id := "lift_"+side+"_"+str(lift.stops[i+1])+"_landing_floor"
		var pad: Dictionary = world.pieces[id]
		triangles += _triangles(pad.visual.mesh)
		if not _piece_bounds(pad).grow(.001).encloses(pad.visual.global_transform*pad.visual.mesh.get_aabb()):errors.append(id)
	for door in lift.side_gates+[lift.gate]:
		var visual: MeshInstance3D = door.get_meta("visual")
		triangles += _triangles(visual.mesh)
		var bounds: AABB = AABB(door.position-door.shape.size/2,door.shape.size)
		bounds.size.y=bounds.end.y
		bounds.position.y=0
		if not bounds.grow(.001).encloses(visual.transform*visual.mesh.get_aabb()):errors.append(visual.name)
	triangles += _triangles(car.mesh)
	expect(triangles<39000,side+" complete lift kit including gates, both landing plates and articulated links: "+str(triangles))
	_check_envelope(car,spaces,errors)
	_check_envelope(fixed,stationary,errors)
	expect(errors.is_empty(),side+" lift kit fits the car, gates, drives, chains, guides and landing solids "+str(errors.slice(0,5)))
	expect(car.mesh==Kit.mesh(car.name,car.name) and lift.get_node("FloorAnchoredLiftGuides").get_child_count()==4,
		side+" single kit car and two bare pairs of guide solids")

func _check_envelope(node: MeshInstance3D, spaces: Array, errors: Array) -> void:
	for vertex in node.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]:
		var point: Vector3 = node.transform*vertex
		var fits := false
		for box: AABB in spaces:
			if box.grow(.0006).has_point(point):
				fits=true
				break
		if not fits:
			errors.append([node.name,point])
			return

# Check the triangle surface, not the collision box spanning an open cage.
func _check_key_sight(lift: WorkAccessLift) -> void:
	var missed := []
	for entry in lift._buttons:
		var key: MeshInstance3D = entry.node
		var target := key.global_position
		var eye := target+key.global_basis.z*.75+Vector3.UP*.55
		if key.get_parent()==lift.deck:
			eye = lift.deck.global_position+Vector3.UP*1.63
		for mesh: MeshInstance3D in lift.find_children("lift_*","MeshInstance3D",true,false):
			if not mesh.is_visible_in_tree():continue
			var a := mesh.to_local(eye)
			var b := mesh.to_local(target)
			if mesh.mesh.get_aabb().intersects_segment(a,b)==null:continue
			if _hit(mesh.mesh,a,b) is Vector3:missed.append([entry.action,mesh.name])
	expect(missed.is_empty(),lift.lift_name+" key sight lines at "+str(lift.height)+" "+str(missed))

# Compare the paint actually visible from both the aisle and the landing.
# The wire stays open: count coverage as well as colour on common hits.
func _check_distance(game: Node, dressing, lifts: Array) -> void:
	var seen := {}
	var bad := []
	dressing.collect_detail(game)
	for item in dressing.detail:
		var full: Mesh = item[1]
		if not full.has_meta("detail_range") or seen.has(full):continue
		seen[full]=true
		_compare_profiles(item[0].name,full,item[2],bad)
	var clip := preload("res://scripts/control_finish.gd").mesh("clip")
	_compare_profiles("clip",clip,clip.get_meta("far_profile"),bad)
	for lift in lifts:
		for level in lift.stops:
			lift.height=level
			lift._pose()
			var rig = lift.finish
			rig.detail(Vector3.ONE*100)
			for i in rig.chains.size():
				var chain: MultiMeshInstance3D = rig.chains[i]
				if chain.multimesh!=rig.plain[i] or chain.multimesh.mesh!=rig.fine[i].mesh:bad.append("carrier paint")
			rig.detail(lift.global_position+Vector3.UP*level)
			for i in rig.chains.size():
				if rig.chains[i].multimesh!=rig.fine[i]:bad.append("carrier return")
	# Both gate meshes and the pauldron post and pad are shared. Each lift
	# has its own fixed frame, car and one shoe per carriage.
	var expected := 4
	for lift in lifts:expected += 2 + lift._guide_carriages.size()
	expect(seen.size()>=expected and bad.is_empty(),"Low stands, lift profiles and rope controls keep their outline, openings and colours: %d %s"%[seen.size(),bad])

func _compare_profiles(id: String, near_mesh: Mesh, far_mesh: Mesh, bad: Array) -> void:
	var box := near_mesh.get_aabb()
	var other := far_mesh.get_aabb()
	if not box.grow(.002).encloses(other) or not other.grow(.002).encloses(box):
		bad.append([id,box,other])
	var profiles := []
	for mesh in [near_mesh,far_mesh]:
		profiles.append([mesh.generate_triangle_mesh(),mesh.surface_get_arrays(0)])
	for axis in [0,2]:
		var u: int = 2-axis
		var count := 0
		var missing := 0
		var error := 0.0
		var worst := []
		for i in 24:
			for j in 24:
				var start := box.position
				start[u]+=box.size[u]*(i+.5)/24
				start.y+=box.size.y*(j+.5)/24
				start[axis]=box.end[axis]+.1
				var dir := Vector3.ZERO
				dir[axis]=-1
				var paints := []
				for profile in profiles:
					var hit: Dictionary=profile[0].intersect_ray(start,dir)
					if hit.is_empty():continue
					var arrays: Array=profile[1]
					var index: int=arrays[Mesh.ARRAY_INDEX][hit.face_index*3]
					var tint: Color=arrays[Mesh.ARRAY_COLOR][index]
					paints.append(Vector3(tint.r,tint.g,tint.b))
				if paints.size()==1:missing+=1
				if paints.size()!=2:continue
				count+=1
				var delta: float=paints[0].distance_to(paints[1])
				error+=delta
				if worst.is_empty() or delta>worst[0]:worst=[delta,start,paints]
		if count==0 or error/maxi(count,1)>.08 or missing>58:
			bad.append([id,axis,count,missing,snappedf(error/maxi(count,1),.001),worst])

## Inspect indexed faces. The two profiles share vertices, so the resource
## AABB alone would still pass if the distant indices omitted a whole foot.
func _bench_profiles() -> void:
	const World = preload("res://scripts/workshop_world.gd")
	var model := World.BENCH.instantiate()
	for node: MeshInstance3D in model.find_children("*","MeshInstance3D"):
		var full: ArrayMesh=node.mesh
		World._bench_detail(full)
		var far: ArrayMesh=full.get_meta("far_profile")
		var bad := []
		var total := 0
		for i in full.get_surface_count():
			var arrays := far.surface_get_arrays(i)
			total+=arrays[Mesh.ARRAY_INDEX].size()/3
			if full.surface_get_material(i)!=far.surface_get_material(i):bad.append(i)
			var a := _indexed_bounds(full.surface_get_arrays(i))
			var b := _indexed_bounds(arrays)
			if not a.grow(.002).encloses(b) or not b.grow(.002).encloses(a):bad.append([i,a,b])
		expect(bad.is_empty() and total<11000,"Across the hall every workbench material keeps its bounds and paint: "+str(total)+" "+str(bad))
	model.free()

func _indexed_bounds(arrays: Array) -> AABB:
	var vertices: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var indices: PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
	var result := AABB(vertices[indices[0]],Vector3.ZERO)
	for index in indices:result=result.expand(vertices[index])
	return result

func _check_low_stands(world: Node3D) -> void:
	var stores := 0
	var groups := {}
	var skids := 0
	var ties := 0
	var bad_stands := []
	for id: String in world.pieces:
		if "_pauldron_store_" not in id:continue
		var piece: Dictionary=world.pieces[id]
		stores+=1
		groups.get_or_add(id.get_slice("_store_",0),[]).append(piece)
		var skid: MeshInstance3D=piece.visual.get_node_or_null("WeldedSkid")
		if skid!=null:
			skids+=1
			ties+=_triangles(skid.mesh)/12
			var bound: AABB=skid.global_transform*skid.get_aabb()
			if absf(bound.position.y)>.0001 or absf(bound.end.y-.004)>.0001:bad_stands.append([id,bound])
		var solid := AABB(-piece.shape.shape.size/2,piece.shape.shape.size)
		if not piece.visual.global_transform.is_equal_approx(piece.shape.global_transform) or not piece.visual.mesh.has_meta("far_profile"):
			bad_stands.append(id)
			continue
		for mesh in [piece.visual.mesh,piece.visual.mesh.get_meta("far_profile")]:
			if not mesh.get_aabb().is_equal_approx(solid):bad_stands.append([id,mesh.get_aabb(),solid])
	expect(skids==2 and ties==2,"Each pauldron stand has a single skid at floor level: %d / %d"%[skids,ties])
	expect(groups.size()==2 and groups.values().all(func(parts):return parts.size()==4) and bad_stands.is_empty(),"Both pauldron stores keep post and pad extents: "+str(stores)+" "+str(bad_stands.slice(0,2)))

	var motion=preload("res://scripts/empty_stands.gd").new()
	for members in groups.values():
		var store: Dictionary=motion._stand("",members)
		for depth in [.5,1.0,0.0]:
			store.depth=depth
			motion._draw(store)
			for part in members:
				var skid: MeshInstance3D=part.visual.get_node_or_null("WeldedSkid")
				if skid==null:continue
				var bound: AABB=skid.global_transform*skid.get_aabb()
				expect(skid.is_visible_in_tree()==(depth<1) and (depth==1 or absf(bound.end.y-.004*(1-depth))<.0001),
					"Frame follows the store during stow and return at "+str(depth))
	motion.free()
