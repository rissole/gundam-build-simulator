extends Node3D
## Authored equipment frames and actual solids; shared by the live workshop and
## its mechanical harness. No inferred geometry or runtime coordinate overrides.
const LowStand = preload("res://scripts/low_stand.gd")
const Codec = preload("res://scripts/pose_codec.gd")
var game: Node3D
var spec: Dictionary
var groups: Dictionary = {}
var pieces: Dictionary = {}
var materials: Dictionary = {}
var rack_meshes := {}
## Authored membership is fixed after setup; collision enablement stays live.
var group_pieces: Dictionary = {}
func setup(workshop: Node3D, definition: Dictionary) -> void:
	game = workshop;spec = definition
	for entry in {"steel":"506971","dark":"263a43","yellow":"e8b46b","deck":"657b80","floor":"7c8886","wall":"abb9b6"}:
		materials[entry] = game.material(Color({"steel":"506971","dark":"263a43","yellow":"e8b46b","deck":"657b80","floor":"7c8886","wall":"abb9b6"}[entry]),.35)
	for id in spec.groups:_group(id)
	for entry in spec.solids:
		var parent: Node3D = self if entry.parent.is_empty() else groups[entry.parent]
		var visual: MeshInstance3D
		if entry.id.begins_with("core_rack_"):
			visual = _rack_piece(parent,entry)
		elif entry.id in ["crane_bridge","crane_trolley"] or entry.id.begins_with("crane_base_"):
			visual = MeshInstance3D.new()
			visual.mesh = preload("res://scripts/crane_finish.gd").mesh("base" if entry.id.begins_with("crane_base_") else entry.id)
			visual.position = AssemblyRuntime.vec(entry.position)
			parent.add_child(visual)
		elif LowStand.matches(entry.id):
			visual = MeshInstance3D.new()
			visual.mesh = LowStand.member(entry.id,AssemblyRuntime.vec(entry.size))
			visual.position = AssemblyRuntime.vec(entry.position)
			parent.add_child(visual)
		else:
			visual = game.box(parent,AssemblyRuntime.vec(entry.position),AssemblyRuntime.vec(entry.size),materials[entry.material])
		visual.name = entry.id;visual.visible = not entry.get("hidden",false)
		if entry.has("visual_offset"):visual.position += AssemblyRuntime.vec(entry.visual_offset)
		if entry.has("visual_size"):visual.mesh.size = AssemblyRuntime.vec(entry.visual_size)
		# The directional key represents the overhead luminaires inside the room.
		if entry.id == "roof" or entry.id.begins_with("truss"):visual.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var piece = {"spec":entry,"visual":visual}
		if entry.solid:
			var body = StaticBody3D.new();body.name = entry.id+"Solid";body.collision_layer = PhysicsLayers.WORLD
			body.position = AssemblyRuntime.vec(entry.position);body.set_meta("blockout_id",entry.id);parent.add_child(body)
			var shape = CollisionShape3D.new();var box = BoxShape3D.new();box.size = AssemblyRuntime.vec(entry.size)
			shape.shape = box;body.add_child(shape);piece.body = body;piece.shape = shape
		pieces[entry.id] = piece
	LowStand.join_feet(pieces)
	for entry in spec.get("models",[]):
		var model: MeshInstance3D = preload("res://scripts/rig_kit.gd").add(self,entry.model,entry.node,Transform3D(Basis(Vector3.UP,deg_to_rad(float(entry.turn))),AssemblyRuntime.vec(entry.position)))
		model.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	_index_pieces()
	# A store's plate inherits its support's pose and visibility, including stowage.
	for id in spec.plates:
		var leg: MeshInstance3D = pieces[id].visual
		var half := leg.get_aabb().size/2
		preload("res://scripts/primitives.gd").plate(leg,spec.plates[id],Vector3(0,half.y-.10,-half.z),.30,PI)
	for id in spec.groups:
		if not spec.groups[id].get("enabled",true):enable_group(id,false)
	publish()

## The waiting rack has its own pitch. Fit the folded section inside the
## existing solid with the mat still exactly 4 mm below each pickup.
func _rack_piece(parent: Node3D, entry: Dictionary) -> MeshInstance3D:
	const Builder = preload("res://scripts/rig_builder.gd")
	const Kit = preload("res://scripts/rig_kit.gd")
	var size := AssemblyRuntime.vec(entry.size)
	var role: String = entry.id.get_slice("_",2)
	var key := [role,size]
	var visual := MeshInstance3D.new()
	parent.add_child(visual)
	visual.position = AssemblyRuntime.vec(entry.position)
	if not rack_meshes.has(key):
		var builder := Builder.new()
		match role:
			"deck":
				var deck := Kit.mesh("deck_160",Kit.parts("deck_160"))
				var bounds := deck.get_aabb()
				var scale := Vector3(size.z,size.y,size.x)/bounds.size
				var cut := Basis(Vector3.UP,PI/2)*Basis.from_scale(scale)
				builder._fold(deck,Transform3D(cut,-(cut*bounds.get_center())))
			"post":
				builder.box("post",Vector3.UP*.009,size-Vector3.UP*.018,"frame","floor")
				builder.block("shoe",Vector3(0,.018-size.y/2,0),Vector3(.06,.036,.06),"foundation","post")
				for dy in [-1,1]:
					builder.bolt(Vector3(.02,dy*(size.y/2-.07),0),Vector3.RIGHT,.82)
			"pad":
				builder.block("mat",Vector3(-.009,0,0),size-Vector3(.018,0,0),"pad","deck")
				builder.block("edge",Vector3(size.x/2-.009,0,0),Vector3(.018,size.y,size.z),"moving","mat")
			"back":builder.box("tie",Vector3.ZERO,size,"frame","post")
			"block":builder.box("stop",Vector3.ZERO,size,"pad","mat")
		rack_meshes[key] = builder.baked_mesh()
	visual.mesh = rack_meshes[key]
	if role=="deck" and visual.position.y>.8:
		var light := MeshInstance3D.new()
		visual.add_child(light)
		if not rack_meshes.has("strip"):
			var strip := BoxMesh.new()
			strip.size = Vector3(.023,.009,.60)
			strip.material = game.material(Color("fff1d9"),0,true)
			rack_meshes.strip = strip
		light.mesh = rack_meshes.strip
		light.position = Vector3(size.x/2-.02,-.0205,0)
		light.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return visual

func _group(id: String) -> Node3D:
	if groups.has(id):return groups[id]
	var entry: Dictionary = spec.groups[id]
	var parent: Node3D = self if entry.parent.is_empty() else _group(entry.parent)
	var node = Node3D.new();node.name = id;parent.add_child(node)
	node.transform = authored_pose(entry);groups[id] = node
	return node

static func authored_pose(entry: Dictionary) -> Transform3D:
	return Transform3D(Basis.from_euler(AssemblyRuntime.vec(entry.rotation_degrees)*PI/180),AssemblyRuntime.vec(entry.position))

func _index_pieces() -> void:
	group_pieces.clear()
	for id in groups:group_pieces[id] = []
	for piece in pieces.values():
		if not piece.has("body"):continue
		var id: String = piece.spec.parent
		while not id.is_empty():
			group_pieces[id].append(piece)
			id = spec.groups[id].parent

func _pieces_for_groups(ids: Array) -> Array:
	var selected: Dictionary = {}
	for id in ids:
		for piece in group_pieces.get(id,[]):selected[piece.spec.id] = piece
	return selected.values()

func publish(ids: Array = []) -> void:
	# Moving static fixtures must be visible to queries in this same physics tick.
	# An empty selection is the explicit full publication used during setup.
	for piece in (pieces.values() if ids.is_empty() else _pieces_for_groups(ids)):
		if piece.has("body"):
			piece.body.force_update_transform()
			PhysicsServer3D.body_set_state(piece.body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,piece.body.global_transform)

func rids_for_groups(ids: Array) -> Array[RID]:
	var result: Array[RID] = []
	for piece in _pieces_for_groups(ids):result.append(piece.body.get_rid())
	return result

func belongs_to(id: String, ancestors: Array) -> bool:
	while not id.is_empty():
		if id in ancestors:return true
		id = spec.groups[id].parent
	return false

func frame_at(id: String, overrides: Dictionary) -> Transform3D:
	if id.is_empty():return global_transform
	var entry: Dictionary = spec.groups[id]
	return frame_at(entry.parent,overrides)*overrides.get(id,groups[id].transform)

func shapes_at(ids: Array, overrides: Dictionary) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for piece in _pieces_for_groups(ids):
		if piece.body.collision_layer==0:continue
		var at = frame_at(piece.spec.parent,overrides)*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(piece.spec.position))
		# Telescoping guard dimensions are baked into the query shape, keeping
		# physics transforms orthonormal even while the render hierarchy scales.
		var shape = BoxShape3D.new();shape.size = AssemblyRuntime.vec(piece.spec.size)*at.basis.get_scale().abs()
		at.basis = at.basis.orthonormalized()
		result.append({"shape":shape,"world":at,"id":piece.spec.id})
	return result

func apply_frames(frames: Dictionary) -> void:
	var changed: Array = []
	for id in frames:
		if groups[id].transform == frames[id]:continue
		groups[id].transform = frames[id]
		changed.append(id)
	if not changed.is_empty():publish(changed)

func enable_group(id: String, enabled: bool) -> void:
	if groups[id].visible == enabled:return
	groups[id].visible=enabled
	for piece in group_pieces[id]:piece.body.collision_layer=PhysicsLayers.WORLD if enabled else 0
