extends WorkshopEquipment
## The orientation room behind the hangar's west wall: its shell, the door lock's
## pin and lever, the bulkhead door, the FAB-1 Supervisor Manual on its lectern,
## the balcony and stair down to the hangar, FAB-1's wreck at the stair foot and
## the emergency case holding the backup robot manual. It also holds which manual
## the player owns and the basic movement done since taking the first one.
##
## Collision comes from the layout's `orientation` section, never from a model.
## The models (assets/orientation-*.glb) are visual; until they are imported,
## plain boxes stand in under the same names.
##
## The door opens once the lever is pulled, then shuts and locks for good when
## the player is clear of the doorway on the balcony side. While it has never
## opened, the hangar is hidden (it cannot be seen); once locked, the room is.
const MODELS = {"annex":"res://assets/orientation-annex.glb","door":"res://assets/orientation-door.glb",
	"lock":"res://assets/orientation-lock.glb","props":"res://assets/orientation-props.glb",
	"balcony":"res://assets/orientation-balcony.glb","wreck":"res://assets/orientation-wreck.glb"}
## Per-piece boxes for the wreck; the layout's `wreck` stands in until it exists.
## Only the largest (the main body) is solid: the scatter has no collision.
const WRECK = "res://assets/orientation-wreck.json"
const MANUALS = ["none","orientation","robot"]
const MANUAL_COMMANDS = ["pin","open","take:orientation","take:robot","walk","jump","crouch","zoom"]
## The orientation booklet's name (user-approved, 2026-12-19).
const ORIENTATION_MANUAL = "FAB-1 Supervisor Manual"
## The emergency case door swings this far open when the backup manual is taken.
const CASE_DOOR_DEGREES = 100.0
const CASE_DOOR_SECONDS = .6
const DOORS = ["closed","open","locked"]
## The main manual's name (user-approved, 2026-12-19).
const ROBOT_MANUAL = "Mecha War Corp - Human Manual"
const PIN_TRAVEL = .06
const LEVER_DEGREES = 70.0
## One tooth pitch of rack travel over the full door stroke (models/orientation-room/README.md).
const RACK_TRAVEL = .0816814
const IDLER_PITCH_RADIUS = .182
const COG_PITCH_RADIUS = .156
const SLATE: String = preload("res://scripts/platform_kit.gd").ROLES.frame[0]
const CYAN = Color("3fe4ff")
const RED = Color("ff3b30")
const GREEN = Color("35e07a")
## Owned manual: "none" at a fresh start, then "orientation", then "robot".
var manual := "none"
var pin := false
## The lever has been pulled: the lock is released and stays released.
var released := false
var door := "closed"
## Basic movement done since taking the orientation manual (its first step).
var walked := false
var jumped := false
var crouched := false
var zoomed := false
## The view must change by this many degrees to count: a mouse notch does, a
## finger resting on a trackpad does not.
const ZOOM_DEGREES := 4.0
## The view before any zoom that counts; none until the first tick.
var _view := NAN
## 0 closed .. 1 open.
var lift := 0.0
var moving := false
## The emergency case door: 0 shut .. 1 open; it opens as the backup manual is taken.
var case_open := 0.0
var _case_sign := 1.0
## Seconds of play the wreck's effects have run since the door first opened. They
## stop for good at WRECK_EFFECT_SECONDS (user rule, 2026-12-19: "too distracting
## otherwise"); saved, so a reload never restarts them.
var wreck_effects := 0.0
const WRECK_EFFECT_SECONDS = 120.0
## [{type, node, ...data}] built from orientation-wreck.json "effects".
var _effects: Array[Dictionary] = []
## The red pulse laid over only the eye's surface of the Head mesh; between pulses
## and once the effects are done the eye keeps its authored WreckEye material.
var _eye_material: StandardMaterial3D
var _eye: MeshInstance3D
var _eye_surface := -1
var spec: Dictionary
var annex_root: Node3D
var balcony_root: Node3D
var leaf: AnimatableBody3D
var parts: Dictionary = {}
var _rest: Dictionary = {}
var _lamp_material: StandardMaterial3D
var _hidden: Dictionary = {}
var _hiding := ""
var _flicker := 0.0
var _rng := RandomNumberGenerator.new()

func setup(workshop: Node, definition: Dictionary) -> void:
	game = workshop
	equipment_id = "orientation"
	spec = definition
	name = "OrientationRoom"
	annex_root = Node3D.new();annex_root.name = "Annex";add_child(annex_root)
	balcony_root = Node3D.new();balcony_root.name = "Balcony";add_child(balcony_root)
	_rng.seed = 7
	_build_collision()
	_build_door()
	_build_visuals()
	_build_lights()
	_sync()
	game.model.changed.connect(func():_light_cell.call_deferred())

## The fitted power cell glows cyan (models/orientation-room/README.md).
func _light_cell() -> void:
	var body: Node3D = game.runtime.node("drive_cog") if game.runtime != null else null
	if body == null:return
	for mesh in body.get_children():
		if mesh is MeshInstance3D and mesh.get_meta("component_uid","") == "OR-120__001":
			if not mesh.material_override is StandardMaterial3D or not mesh.material_override.emission_enabled:
				var glow := StandardMaterial3D.new()
				glow.albedo_color = CYAN
				glow.emission_enabled = true
				glow.emission = CYAN
				glow.emission_energy_multiplier = .5
				mesh.material_override = glow

# --- Collision -----------------------------------------------------------------

func _solid(parent: Node3D, center: Vector3, size: Vector3, basis: Basis = Basis.IDENTITY) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.collision_layer = PhysicsLayers.WORLD
	body.transform = Transform3D(basis,center)
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new();box.size = size
	shape.shape = box
	body.add_child(shape)
	parent.add_child(body)
	return body

func _bounds(parent: Node3D, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> StaticBody3D:
	return _solid(parent,Vector3((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),Vector3(x1-x0,y1-y0,z1-z0))

func _build_collision() -> void:
	var a: Dictionary = spec.annex
	var t: float = a.wall
	var floor_y: float = a.floor
	_bounds(annex_root,a.x0-t,a.x1,floor_y-t,floor_y,a.z0-t,a.z1+t).name = "AnnexFloor"
	_bounds(annex_root,a.x0-t,a.x1,a.ceiling,a.ceiling+t,a.z0-t,a.z1+t).name = "AnnexCeiling"
	_bounds(annex_root,a.x0-t,a.x1,floor_y,a.ceiling,a.z0-t,a.z0).name = "AnnexNorthWall"
	_bounds(annex_root,a.x0-t,a.x1,floor_y,a.ceiling,a.z1,a.z1+t).name = "AnnexSouthWall"
	_bounds(annex_root,a.x0-t,a.x0,floor_y,a.ceiling,a.z0,a.z1).name = "AnnexWestWall"
	var lectern: Dictionary = spec.lectern
	_solid(annex_root,Vector3(lectern.x,floor_y+lectern.size[1]/2,lectern.z),_vec(lectern.size)).name = "LecternSolid"
	var h: Array = spec.lock.housing
	_bounds(annex_root,h[0],h[1],h[4],h[5],h[2],h[3]).name = "LockHousingSolid"
	var b: Dictionary = spec.balcony
	var deck_y: float = b.floor
	var deck: Array = b.deck
	_bounds(balcony_root,deck[0],deck[1],deck_y-.2,deck_y,deck[2],deck[3]).name = "DeckSolid"
	for rect in b.guards:_bounds(balcony_root,rect[0],rect[1],deck_y,deck_y+b.guard,rect[2],rect[3]).name = "GuardSolid"
	# The emergency case, its front 3 cm behind the pane so the pickup point stays in view.
	var c: Dictionary = spec.case
	var case_center := _vec(c.center)
	var case_size := _vec(c.size)
	var case_solid := _bounds(balcony_root,case_center.x-case_size.x/2,c.pane[0]-.03,case_center.y-case_size.y/2,case_center.y+case_size.y/2,case_center.z-case_size.z/2,case_center.z+case_size.z/2)
	case_solid.name = "CaseSolid"
	case_solid.set_meta("case",true)
	# FAB-1's wreck: one box round its main body, scenery only (never a target).
	for piece in wreck_boxes():
		var body := _solid(balcony_root,piece.center,piece.size,piece.basis)
		body.name = "WreckSolid"
		body.set_meta("wreck",true)
	var s: Dictionary = spec.stair
	for flight in s.flights:
		var basis := Basis(Vector3.RIGHT,deg_to_rad(flight.pitch))
		var center := _vec(flight.center)
		# The walking surface is a hidden ramp under the treads, flush at both ends.
		_solid(balcony_root,center+basis*Vector3(0,-.05,0),Vector3(flight.width,.1,flight.length),basis).name = "StairRamp"
		for side in [-1,1]:
			var offset := Vector3(side*(flight.width/2+s.rail/2),b.guard/2,0)
			_solid(balcony_root,center+basis*offset,Vector3(s.rail,b.guard,flight.length),basis).name = "StairGuard"
	var landing: Array = s.landing
	_bounds(balcony_root,s.x0,s.x1,landing[2]-.2,landing[2],landing[0],landing[1]).name = "LandingSolid"
	_bounds(balcony_root,s.x1,s.x1+s.rail,landing[2],landing[2]+b.guard,landing[0],landing[1]).name = "LandingGuard"
	for post in s.posts:_bounds(balcony_root,post[0]-.07,post[0]+.07,0,landing[2]-.2,post[1]-.07,post[1]+.07).name = "StairPost"

## The wreck's collision box as [{center, size, basis}]: the largest piece box from
## orientation-wreck.json ({"pieces": [{"node", "boxes": [{"center", "size",
## "yaw_degrees"}]}]}, world space) when present, else from the layout's stand-in
## pieces ("bounds"). The smaller pieces stay visual only.
func wreck_boxes() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var entries: Array = []
	if FileAccess.file_exists(WRECK):
		var data = JSON.parse_string(FileAccess.get_file_as_string(WRECK))
		var listed = data.get("pieces",data.get("boxes",[])) if data is Dictionary else data
		if listed is Array:entries = listed
		else:push_error("orientation-wreck.json: expected a list of pieces")
	if entries.is_empty():
		for bounds in spec.get("wreck",[]):entries.append({"bounds":bounds})
	for entry in entries:_wreck_box(entry,result)
	var main: Array[Dictionary] = []
	for box in result:
		if main.is_empty() or box.size.x*box.size.y*box.size.z > main[0].size.x*main[0].size.y*main[0].size.z:main = [box]
	return main

func _wreck_box(entry: Variant, into: Array[Dictionary]) -> void:
	if not entry is Dictionary:return
	if entry.get("boxes") is Array:
		for box in entry.boxes:_wreck_box(box,into)
		return
	if entry.get("bounds") is Array and entry.bounds.size() == 6:
		var b: Array = entry.bounds
		into.append({"center":Vector3((b[0]+b[1])/2,(b[2]+b[3])/2,(b[4]+b[5])/2),"size":Vector3(b[1]-b[0],b[3]-b[2],b[5]-b[4]),"basis":Basis.IDENTITY})
	elif entry.get("center") is Array and entry.get("size") is Array:
		into.append({"center":_vec(entry.center),"size":_vec(entry.size),"basis":Basis(Vector3.UP,deg_to_rad(float(entry.get("yaw_degrees",0.0))))})
	else:push_error("orientation-wreck.json: a piece without a box")

func _build_door() -> void:
	var d: Dictionary = spec.door
	leaf = AnimatableBody3D.new()
	leaf.name = "DoorLeaf"
	leaf.collision_layer = PhysicsLayers.WORLD
	leaf.collision_mask = 0
	leaf.sync_to_physics = false
	add_child(leaf)
	leaf.global_position = _closed_leaf()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new();box.size = Vector3(d.leaf,d.y1-d.y0,d.z1-d.z0)
	shape.shape = box
	leaf.add_child(shape)

func _closed_leaf() -> Vector3:
	var d: Dictionary = spec.door
	return Vector3((d.x0+d.x1)/2,(d.y0+d.y1)/2,(d.z0+d.z1)/2)

# --- Visuals -------------------------------------------------------------------

func _vec(values: Array) -> Vector3:return Vector3(values[0],values[1],values[2])

## The imported model, or null when it has not been imported yet.
func _model(key: String) -> Node3D:
	var path: String = MODELS[key]
	if not ResourceLoader.exists(path):return null
	var scene = load(path)
	return scene.instantiate() if scene is PackedScene else null

func _take(scene: Node3D, node_name: String, parent: Node3D) -> Node3D:
	var node: Node3D = scene.find_child(node_name,true,false) if scene != null else null
	if node != null:node.reparent(parent)
	return node

## A placeholder box standing in for a model node.
func _stand_in(parent: Node3D, node_name: String, center: Vector3, size: Vector3, color: Color) -> Node3D:
	var box: MeshInstance3D = game.box(parent,center,size,game.material(color,.2))
	box.name = node_name
	return box

func _build_visuals() -> void:
	var a: Dictionary = spec.annex
	var floor_y: float = a.floor
	var annex := _model("annex")
	if annex != null:annex_root.add_child(annex)
	else:
		var wall := Color("d6d8d2")
		var t: float = a.wall
		_stand_in(annex_root,"Shell",Vector3((a.x0+a.x1)/2,floor_y-t/2,(a.z0+a.z1)/2),Vector3(a.x1-a.x0,t,a.z1-a.z0),Color("9ea6a4"))
		_stand_in(annex_root,"ShellCeiling",Vector3((a.x0+a.x1)/2,a.ceiling+t/2,(a.z0+a.z1)/2),Vector3(a.x1-a.x0,t,a.z1-a.z0),Color(SLATE))
		for z in [a.z0-t/2,a.z1+t/2]:_stand_in(annex_root,"ShellWall",Vector3((a.x0+a.x1)/2,(floor_y+a.ceiling)/2,z),Vector3(a.x1-a.x0,a.ceiling-floor_y,t),wall)
		_stand_in(annex_root,"ShellWall",Vector3(a.x0-t/2,(floor_y+a.ceiling)/2,(a.z0+a.z1)/2),Vector3(t,a.ceiling-floor_y,a.z1-a.z0),wall)
	parts.flicker = annex.find_child("FlickerStrip",true,false) if annex != null else null
	var door_scene := _model("door")
	if door_scene != null:add_child(door_scene)
	var d: Dictionary = spec.door
	parts.leaf = _take(door_scene,"Leaf",leaf)
	if parts.leaf == null:parts.leaf = _stand_in(leaf,"Leaf",_closed_leaf(),Vector3(d.leaf,d.y1-d.y0,d.z1-d.z0),Color(SLATE))
	parts.lamp = door_scene.find_child("Lamp",true,false) if door_scene != null else null
	if parts.lamp == null:parts.lamp = _stand_in(self,"Lamp",Vector3(d.x0-.05,d.y1+.19,(d.z0+d.z1)/2),Vector3(.1,.1,.1),RED)
	_lamp_material = StandardMaterial3D.new()
	# Shows its colour as it is: on black, at full strength.
	_lamp_material.albedo_color = Color.BLACK
	_lamp_material.emission_enabled = true
	(parts.lamp as GeometryInstance3D).material_override = _lamp_material
	var lock := _model("lock")
	if lock != null:annex_root.add_child(lock)
	var h: Array = spec.lock.housing
	if lock == null:
		_stand_in(annex_root,"Housing",Vector3((h[0]+h[1])/2,(h[4]+h[5])/2,(h[2]+h[3])/2),Vector3(h[1]-h[0],h[5]-h[4],h[3]-h[2]),Color(SLATE))
	parts.pin = lock.find_child("Pin",true,false) if lock != null else _stand_in(annex_root,"Pin",Vector3(-14.64,6.14,5.10),Vector3(.12,.04,.04),Color("c8322a"))
	parts.lever = lock.find_child("Lever",true,false) if lock != null else _stand_in(annex_root,"Lever",Vector3(-14.67,5.92,5.65),Vector3(.22,.05,.05),Color("c8322a"))
	parts.pin_axis = lock.find_child("PinAxis",true,false) if lock != null else null
	for id in ["Rack","Idler1","Idler2","Shaft"]:
		parts[id] = lock.find_child(id,true,false) if lock != null else null
	var props := _model("props")
	if props != null:annex_root.add_child(props)
	var lectern: Dictionary = spec.lectern
	if props == null:
		_stand_in(annex_root,"Lectern",Vector3(lectern.x,floor_y+lectern.size[1]/2,lectern.z),_vec(lectern.size),Color(SLATE))
	parts.orientation_manual = _take(props,"OrientationManual",annex_root)
	if parts.orientation_manual == null:parts.orientation_manual = _stand_in(annex_root,"OrientationManual",Vector3(lectern.x,floor_y+lectern.size[1]+.01,lectern.z),Vector3(.21,.01,.3),Color("e8e6df"))
	var balcony := _model("balcony")
	if balcony != null:balcony_root.add_child(balcony)
	var wreck := _model("wreck")
	if wreck != null:balcony_root.add_child(wreck)
	_build_effects(wreck)
	_build_case([balcony_root,props])
	for body in balcony_root.get_children():
		if not body is StaticBody3D or body.has_meta("case"):continue
		var is_wreck: bool = body.has_meta("wreck")
		if (is_wreck and wreck != null) or (not is_wreck and balcony != null):continue
		var shape: BoxShape3D = body.get_child(0).shape
		var colour := Color("4b4f52") if is_wreck else (Color("e8b46b") if "Guard" in body.name else Color("657b80"))
		var stand_in: MeshInstance3D = game.box(body,Vector3.ZERO,shape.size,game.material(colour,.2))
		stand_in.name = "StandIn"
	# Rest poses the motion starts from.
	for id in ["pin","lever","Rack","Idler1","Idler2","Shaft"]:
		if parts.get(id) != null:_rest[id] = parts[id].transform

## The emergency case: Case, CaseDoor (its hinge), CaseGlass and BackupManual from
## the models, or stand-ins at the layout's case. The backup manual is the robot
## manual's pickup; the door swings outward (+X) when it is taken.
func _build_case(roots: Array) -> void:
	var c: Dictionary = spec.case
	for id in ["Case","CaseDoor","CaseGlass","BackupManual"]:
		var node: Node3D = null
		for root in roots:
			if node == null and root != null:node = root.find_child(id,true,false)
		if node != null and not balcony_root.is_ancestor_of(node):node.reparent(balcony_root)
		parts[id] = node
	var center := _vec(c.center)
	var size := _vec(c.size)
	if parts.Case == null:parts.Case = _stand_in(balcony_root,"Case",center,size-Vector3(.02,0,0),Color("b3262b"))
	if parts.CaseDoor == null:
		# The hinge is on the case's south edge, as in the model.
		var stand_in := Node3D.new()
		stand_in.name = "CaseDoor"
		balcony_root.add_child(stand_in)
		stand_in.position = Vector3(c.pane[0],center.y,center.z+size.z/2)
		parts.CaseGlass = _stand_in(stand_in,"CaseGlass",Vector3(0,0,-size.z/2),Vector3(.02,size.y-.04,size.z-.04),Color("a9c7cf"))
		parts.CaseDoor = stand_in
	if parts.BackupManual == null:parts.BackupManual = _stand_in(balcony_root,"BackupManual",_vec(c.book),Vector3(.12,.45,.35),Color("3a4a55"))
	parts.robot_manual = parts.BackupManual
	# Open outward: whichever turn about the hinge moves the door toward +X.
	var hinge: Node3D = parts.CaseDoor
	_rest.case_door = hinge.global_transform
	var at := _visual_center(hinge)
	var best := -INF
	for turn_sign in [1.0,-1.0]:
		var x: float = (_swing(turn_sign)*at).x
		if x > best:
			best = x
			_case_sign = turn_sign

## The door's turn about its hinge's vertical line, `amount` of the way open.
func _swing(turn_sign: float, amount: float = 1.0) -> Transform3D:
	var origin: Vector3 = _rest.case_door.origin
	var turn := Basis(Vector3.UP,turn_sign*deg_to_rad(CASE_DOOR_DEGREES)*amount)
	return Transform3D(turn,origin-turn*origin)

func _visual_center(node: Node3D) -> Vector3:
	var visuals: Array = [node] if node is VisualInstance3D else []
	visuals.append_array(node.find_children("*","VisualInstance3D",true,false))
	if visuals.is_empty():return node.global_position
	var visual: VisualInstance3D = visuals[0]
	return visual.global_transform*visual.get_aabb().get_center()

## Where the backup manual is taken: on the case's pane, in front of its solid.
func _case_point() -> Vector3:return _vec(spec.case.pane)

## The room's lights as data (models/orientation-room), when present:
## {"lights": [...]} or a bare list of {id, type "omni"|"spot", position,
## direction (spot), color ("#rrggbb" or [r, g, b]), energy, range, spot_angle
## (degrees), shadow, group "annex"|"balcony"}. Annex lights hide with the annex.
## They add to the layout's ceiling fill lights (workshop.orientation.lights).
const LIGHTS = "res://assets/orientation-lights.json"

func _build_lights() -> void:
	var authored: Array = _authored_lights()
	for entry in authored:
		var light: Light3D
		if str(entry.get("type","omni")) == "spot":
			var spot := SpotLight3D.new()
			spot.spot_range = float(entry.get("range",8.0))
			spot.spot_angle = float(entry.get("spot_angle",45.0))
			light = spot
		else:
			var omni := OmniLight3D.new()
			omni.omni_range = float(entry.get("range",8.0))
			light = omni
		light.name = str(entry.get("id","Light"))
		light.light_energy = float(entry.get("energy",1.0))
		light.light_color = _colour(entry.get("color","#ffffff"))
		light.shadow_enabled = bool(entry.get("shadow",false))
		var group: Node3D = balcony_root if str(entry.get("group","annex")) == "balcony" else annex_root
		group.add_child(light)
		# The room and its roots sit at the origin: local is world.
		light.position = _vec(entry.position)
		var direction := _vec(entry.get("direction",[0,-1,0])).normalized()
		if light is SpotLight3D and not direction.is_zero_approx():
			var up := Vector3.BACK if absf(direction.dot(Vector3.UP)) > .99 else Vector3.UP
			light.basis = Basis.looking_at(direction,up)
	# The layout's three ceiling fills stay: the authored set adds accent lights.
	for at in spec.lights:
		var light := OmniLight3D.new()
		light.position = _vec(at)
		light.omni_range = 8.0
		light.light_energy = .8
		light.light_color = Color("e9f2f7")
		light.shadow_enabled = false
		annex_root.add_child(light)

func _authored_lights() -> Array:
	if not FileAccess.file_exists(LIGHTS):return []
	var data = JSON.parse_string(FileAccess.get_file_as_string(LIGHTS))
	var list = data.get("lights",[]) if data is Dictionary else data
	if not list is Array:
		push_error("orientation-lights.json: expected a list of lights")
		return []
	return list.filter(func(entry):return entry is Dictionary and entry.get("position") is Array)

func _colour(value: Variant) -> Color:
	if value is Array and value.size() >= 3:return Color(float(value[0]),float(value[1]),float(value[2]))
	return Color(str(value))

# --- State and motion ----------------------------------------------------------

func cog_seated(model: AssemblyModel = null) -> bool:
	var m: AssemblyModel = game.model if model == null else model
	return m.assemblies.has("door_lock") and not str(m.assemblies.door_lock.slots.get("cog","")).is_empty()

## The book the manual cue points at when no manual step is tracked, or {}.
func pickup_objective() -> Dictionary:
	if released and manual != "robot":return {"op":"operate","machine":equipment_id,"command":"take:robot"}
	if manual == "none":return {"op":"operate","machine":equipment_id,"command":"take:orientation"}
	return {}

func _sync() -> void:
	parts.orientation_manual.visible = manual == "none"
	parts.robot_manual.visible = manual != "robot"
	if parts.pin != null and _rest.has("pin"):
		var axis: Vector3 = (parts.pin_axis.global_basis.x if parts.pin_axis != null else Vector3.RIGHT).normalized()
		parts.pin.transform = _rest.pin
		if pin:parts.pin.global_position -= axis*PIN_TRAVEL
	if parts.lever != null and _rest.has("lever"):
		parts.lever.transform = _rest.lever*Transform3D(Basis(Vector3.BACK,deg_to_rad(LEVER_DEGREES) if released else 0.0),Vector3.ZERO)
	leaf.global_position = _closed_leaf()+Vector3.UP*spec.door.lift*lift
	# The cog turns the idlers, which drive the rack on the door edge: one tooth
	# pitch over the door's full stroke, each part about its own local X.
	var travel := RACK_TRAVEL*lift
	var turn := travel/COG_PITCH_RADIUS
	if parts.get("Rack") != null:parts.Rack.transform = _rest.Rack.translated(Vector3.DOWN*travel)
	if parts.get("Idler1") != null:parts.Idler1.transform = _rest.Idler1*Transform3D(Basis(Vector3.RIGHT,travel/IDLER_PITCH_RADIUS),Vector3.ZERO)
	if parts.get("Idler2") != null:parts.Idler2.transform = _rest.Idler2*Transform3D(Basis(Vector3.RIGHT,-travel/IDLER_PITCH_RADIUS),Vector3.ZERO)
	if parts.get("Shaft") != null:parts.Shaft.transform = _rest.Shaft*Transform3D(Basis(Vector3.RIGHT,turn),Vector3.ZERO)
	var lock_body: Node3D = game.runtime.node("door_lock") if game.runtime != null else null
	if lock_body != null:
		var seat: Vector3 = _vec(spec.lock.cog_seat)
		lock_body.global_transform = Transform3D(Basis(Vector3.UP,PI)*Basis(Vector3.RIGHT,turn),seat)
	var colour := GREEN if released and door == "open" else RED
	_lamp_material.albedo_color = colour
	_lamp_material.emission = colour
	if parts.get("CaseDoor") != null and _rest.has("case_door"):
		parts.CaseDoor.global_transform = _swing(_case_sign,case_open)*_rest.case_door

func _player_in_doorway() -> bool:
	var p: Vector3 = game.player.global_position
	var d: Dictionary = spec.door
	return p.x > d.sensor[0] and p.x < d.sensor[1] and p.z > d.z0-.3 and p.z < d.z1+.3 and p.y > d.y0-.5 and p.y < d.y1

func _player_clear() -> bool:
	return game.player.global_position.x > spec.door.clear_x and not _player_in_doorway()

func physics(delta: float) -> void:
	_update_hiding()
	_update_flicker(delta)
	_update_effects(delta)
	if not is_instance_valid(game.player):return
	_note_movement()
	if manual == "robot" and case_open < 1.0:
		case_open = move_toward(case_open,1.0,delta/CASE_DOOR_SECONDS)
		_sync()
	if door == "open" and not moving and _player_clear():
		door = "locked";moving = true
	elif door == "locked" and moving and _player_in_doorway():
		# Somebody stepped back under the closing leaf: open again.
		door = "open"
	if not moving:return
	var target := 1.0 if door == "open" else 0.0
	lift = move_toward(lift,target,delta/float(spec.door.seconds))
	if is_equal_approx(lift,target):
		lift = target;moving = false
	_sync()

## The movement step's rows tick from play once the orientation manual is held:
## walking on the floor, leaving it upward, crouching and zooming.
func _note_movement() -> void:
	if manual != "orientation" or is_nan(_view):_view = game.camera.fov
	if manual != "orientation" or (walked and jumped and crouched and zoomed):return
	var velocity: Vector3 = game.player.velocity
	if not walked and game.player.is_on_floor() and Vector2(velocity.x,velocity.z).length() > 1.0:walked = true
	# Airborne and rising: a ramp's slide along its slope does not count.
	if not jumped and not game.player.is_on_floor() and velocity.y > 1.5:jumped = true
	if not crouched and bool(game.get("crouched")):crouched = true
	if not zoomed and absf(game.camera.fov-_view) >= ZOOM_DEGREES:zoomed = true

# --- Wreck effects -------------------------------------------------------------

## FAB-1's dying eye, neck sparks and smoke wisp, as orientation-wreck.json
## "effects" describes them. CPU particles: the web build's Compatibility
## renderer runs them, and they are few.
func _build_effects(wreck: Node3D) -> void:
	if not FileAccess.file_exists(WRECK):return
	var data = JSON.parse_string(FileAccess.get_file_as_string(WRECK))
	var list = data.get("effects",[]) if data is Dictionary else []
	if not list is Array:return
	for entry in list:
		if not entry is Dictionary or not entry.get("position") is Array:continue
		var effect: Dictionary = entry.duplicate()
		match str(entry.get("type","")):
			"flicker":
				var found: Array = _eye_surface_of(wreck,str(entry.get("material","WreckEye")))
				if found.is_empty():continue
				_eye = found[0]
				_eye_surface = found[1]
				# The pulse is the authored eye, lit red.
				var authored: Material = _eye.mesh.surface_get_material(_eye_surface)
				_eye_material = authored.duplicate() if authored is StandardMaterial3D else StandardMaterial3D.new()
				_eye_material.emission_enabled = true
				_eye_material.emission = _colour(entry.get("color","#ff2036"))
				_eye_material.emission_energy_multiplier = 1.0
				effect.wait = 0.0
			"sparks":
				var sparks := _particles(entry,int(entry.get("count",3)),float(entry.get("lifetime_s",.14)),float(entry.get("speed_m_s",1.4)),.012)
				sparks.one_shot = true
				sparks.explosiveness = 1.0
				sparks.spread = 70.0
				sparks.gravity = Vector3(0,-9.8,0)
				var colours: Array = entry.get("colors",["#ffffff"])
				var ramp := Gradient.new()
				ramp.set_color(0,_colour(colours[0]))
				ramp.set_color(1,_colour(colours[-1]))
				sparks.color_ramp = ramp
				effect.node = sparks
				effect.wait = 0.0
			"smoke":
				var rate := float(entry.get("rate_hz",4.0))
				var life := float(entry.get("lifetime_s",1.7))
				var smoke := _particles(entry,maxi(1,int(ceil(rate*life))),life,float(entry.get("speed_m_s",.3)),float(entry.get("radius_m",.04))*2.0)
				smoke.spread = 12.0
				smoke.gravity = Vector3.ZERO
				smoke.scale_amount_max = 2.5
				var colour := _colour(entry.get("color","#86939c"))
				var fade := Gradient.new()
				fade.set_color(0,Color(colour,float(entry.get("opacity",.13))))
				fade.set_color(1,Color(colour,0.0))
				smoke.color_ramp = fade
				effect.node = smoke
			_:continue
		effect.type = str(entry.type)
		_effects.append(effect)
	_stop_effects()

## [mesh, surface index] of the surface whose material is `material_name`, or [].
func _eye_surface_of(root: Node3D, material_name: String) -> Array:
	if root == null:return []
	for node in root.find_children("*","MeshInstance3D",true,false):
		var mesh: Mesh = node.mesh
		if mesh == null:continue
		for surface in mesh.get_surface_count():
			var material := mesh.surface_get_material(surface)
			if material != null and material.resource_name == material_name:return [node,surface]
	return []

## Whether the eye shows its red pulse now.
func eye_lit() -> bool:
	return _eye != null and _eye.get_surface_override_material(_eye_surface) != null

func _light_eye(on: bool) -> void:
	if _eye != null:_eye.set_surface_override_material(_eye_surface,_eye_material if on else null)

func _particles(entry: Dictionary, amount: int, lifetime: float, speed: float, size: float) -> CPUParticles3D:
	var particles := CPUParticles3D.new()
	particles.name = "Wreck"+str(entry.get("type","")).capitalize()
	particles.amount = amount
	particles.lifetime = lifetime
	particles.direction = Vector3.UP
	particles.initial_velocity_min = speed*.6
	particles.initial_velocity_max = speed
	particles.emitting = false
	var quad := QuadMesh.new()
	quad.size = Vector2(size,size)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.vertex_color_use_as_albedo = true
	material.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	quad.material = material
	particles.mesh = quad
	balcony_root.add_child(particles)
	particles.position = _vec(entry.position)
	return particles

## Whether the wreck's effects run now: from the door's first opening, for
## WRECK_EFFECT_SECONDS of play.
func wreck_effects_on() -> bool:
	return released and wreck_effects < WRECK_EFFECT_SECONDS

func _update_effects(delta: float) -> void:
	if not wreck_effects_on():
		if wreck_effects > 0.0:_stop_effects()
		return
	wreck_effects = minf(wreck_effects+delta,WRECK_EFFECT_SECONDS)
	for effect in _effects:
		match effect.type:
			"flicker":
				# Dark, with short red pulses at about rate_hz, a little irregular.
				effect.wait -= delta
				if effect.wait <= 0.0:
					var lit := eye_lit()
					_light_eye(not lit)
					var period := 1.0/maxf(float(effect.get("rate_hz",1.6)),.01)
					effect.wait = _rng.randf_range(.6,1.4)*period if lit else float(effect.get("duration_s",.085))
			"sparks":
				effect.wait -= delta
				if effect.wait <= 0.0:
					effect.node.restart()
					effect.node.emitting = true
					effect.wait = _rng.randf_range(.5,1.5)/maxf(float(effect.get("rate_hz",.46)),.01)
			"smoke":
				effect.node.emitting = true
	if not wreck_effects_on():_stop_effects()

func _stop_effects() -> void:
	_light_eye(false)
	for effect in _effects:
		if effect.has("node") and effect.node is CPUParticles3D:effect.node.emitting = false

## Each running effect: {type, on}. Tests read this.
func effects_state() -> Array:
	return _effects.map(func(effect):
		# Sparks are short one-shot bursts: count them on while they keep firing.
		var on: bool = wreck_effects_on() if effect.type != "smoke" else effect.node.emitting
		return {"type":effect.type,"on":on})

func _update_flicker(delta: float) -> void:
	if parts.get("flicker") == null:return
	_flicker -= delta
	if _flicker > 0:return
	var on: bool = not parts.flicker.visible
	parts.flicker.visible = on
	_flicker = _rng.randf_range(2.0,6.0) if on else _rng.randf_range(.04,.18)

# --- Hiding --------------------------------------------------------------------

func _wanted_hiding() -> String:
	if not released:return "hangar"
	if door == "locked" and not moving:return "annex"
	return ""

func _hangar_nodes() -> Array:
	var result: Array = [game.leg_layout,game.get_node_or_null("HangarDressing"),game.get("storage"),game.get("foot")]
	for bench in preload("res://scripts/hangar_layout.gd").layout().workshop.parts_hall.benches:result.append(game.get_node_or_null(str(bench.id)))
	for equipment in game.equipment.all():
		if equipment != self and equipment.equipment_id != "work_stands":result.append(equipment)
	for id in game.runtime.nodes:
		if id in ["drive_cog","door_lock"]:continue
		var body: Node = game.runtime.node(id)
		if is_instance_valid(body) and body.get_parent() == game:result.append(body)
	return result

func _annex_nodes() -> Array:
	return [annex_root,game.get_node_or_null("OrientationRack"),game.get_node_or_null(str(spec.bench.id)),game.runtime.node("door_lock")]

func _update_hiding() -> void:
	var wanted := _wanted_hiding()
	if wanted == _hiding:return
	# Restore exactly what was hidden, then hide the new set.
	for node in _hidden:
		if is_instance_valid(node):node.visible = _hidden[node]
	_hidden.clear()
	_hiding = wanted
	var nodes: Array = _hangar_nodes() if wanted == "hangar" else _annex_nodes() if wanted == "annex" else []
	for node in nodes:
		if not is_instance_valid(node) or not node is Node3D or _hidden.has(node):continue
		_hidden[node] = node.visible
		node.visible = false

## Which part of the workshop is hidden now: "hangar", "annex" or "".
func hidden_part() -> String:return _hiding

# --- Controls ------------------------------------------------------------------

func _point(node: Node3D) -> Vector3:
	if node is VisualInstance3D:return node.global_transform*(node as VisualInstance3D).get_aabb().get_center()
	return node.global_position

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if manual == "none":
		result.append(control_entry(parts.orientation_manual,"take:orientation",ORIENTATION_MANUAL,.25,{"point":_point(parts.orientation_manual),"verb":"Pick up"}))
	if manual != "robot":
		result.append(control_entry(parts.robot_manual,"take:robot",ROBOT_MANUAL,.3,{"point":_case_point(),"verb":"Pick up"}))
	if not released:
		result.append(control_entry(parts.pin,"pin","Lock pin",.08,{"point":_point(parts.pin),"verb":"Pull" if pin else "Insert"}))
		result.append(control_entry(parts.lever,"lever","Door lever",.12,{"point":_point(parts.lever),"verb":"Pull"}))
	return result

func action_error(action: String) -> String:
	match action:
		"take:orientation":return "" if manual == "none" else "Unknown equipment control."
		"take:robot":return "" if manual != "robot" else "Unknown equipment control."
		"pin":
			if released:return "Unknown equipment control."
			return "" if cog_seated() else "Drive cog missing"
		"lever":
			if released:return "Unknown equipment control."
			if not cog_seated():return "Drive cog missing"
			return "" if pin else ask("pin","Insert the lock pin")
	return "Unknown equipment control."

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	match action:
		# Taking either book opens it at its first page (its story pages).
		"take:orientation":
			manual = "orientation"
			_open_book()
		"take:robot":
			manual = "robot"
			_open_book()
		"pin":pin = not pin
		"lever":
			released = true
			door = "open"
			moving = true
	_sync()
	return ""

func _open_book() -> void:
	var hud = game.get("hud")
	if hud != null and hud.get("browser") != null:hud.browser.open_story()

func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:
	return {"pin":"Insert lock pin","open":"Pull door lever","take:orientation":"Pick up the FAB-1 Supervisor Manual",
		"take:robot":"Pick up the Human Manual","walk":"Walk (W A S D)","jump":"Jump (Space)","crouch":"Crouch (C)","zoom":"Zoom (Scroll)"}.get(action,"")
func manual_state() -> Dictionary:return {"manual":manual,"pin":pin,"released":released,"walked":walked,"jumped":jumped,"crouched":crouched,"zoomed":zoomed}
func manual_effect(objective: Dictionary) -> Dictionary:
	match str(objective.get("command","")):
		"pin":return {"pin":true}
		"open":return {"released":true}
		"walk":return {"walked":true}
		"jump":return {"jumped":true}
		"crouch":return {"crouched":true}
		"zoom":return {"zoomed":true}
	return {}
func manual_control_actions(objective: Dictionary) -> Array:
	var command := str(objective.get("command",""))
	match command:
		"pin":return [] if pin else ["pin"]
		"open":return ["lever"]
		# The book lies past the wall and under the floor: until the player is through the
		# doorway, that is what is cued (manual_target()).
		"take:robot":return [command] if is_instance_valid(game.player) and game.player.global_position.x > spec.door.x1 else []
		# Movement has no control to cue: the keys are on the rows.
		"walk","jump","crouch","zoom":return []
	return [command]

## The way out, from the lever on, while the player is still in the room.
func manual_target(objective: Dictionary) -> Variant:
	if objective.get("command","") != "take:robot" or not released or not manual_control_actions(objective).is_empty():return null
	var d: Dictionary = spec.door
	return AABB(Vector3(d.x0,d.y0,d.z0),Vector3(d.x1-d.x0,d.y1-d.y0,d.z1-d.z0))

const SNAPSHOT_KEYS = ["version","manual","pin","released","door","walked","jumped","crouched","zoomed","wreck_effects"]

func capture() -> Dictionary:
	return {"version":1,"manual":manual,"pin":pin,"released":released,"door":door,"walked":walked,"jumped":jumped,"crouched":crouched,"zoomed":zoomed,"wreck_effects":wreck_effects}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not data is Dictionary or not data.has_all(SNAPSHOT_KEYS) or data.size() != SNAPSHOT_KEYS.size() or data.version != 1:return ["Invalid orientation room snapshot."]
	if data.manual not in MANUALS or data.door not in DOORS or not [data.pin,data.released,data.walked,data.jumped,data.crouched,data.zoomed].all(func(flag):return flag is bool):return ["Invalid orientation room state."]
	if data.manual == "none" and (data.walked or data.jumped or data.crouched or data.zoomed):return ["Movement counts only once the orientation manual is held."]
	if not (data.wreck_effects is float or data.wreck_effects is int) or data.wreck_effects < 0 or data.wreck_effects > WRECK_EFFECT_SECONDS or (not data.released and data.wreck_effects > 0):return ["Invalid orientation room state."]
	if data.pin and not cog_seated(candidate):return ["The lock pin has no seated drive cog."]
	if data.released != (data.door != "closed") or (data.released and not data.pin):return ["The door and its lock disagree."]
	return []

func apply(data: Dictionary) -> void:
	manual = data.manual
	pin = data.pin
	released = data.released
	door = data.door
	walked = data.walked
	jumped = data.jumped
	crouched = data.crouched
	zoomed = data.zoomed
	wreck_effects = float(data.wreck_effects)
	if not wreck_effects_on():_stop_effects()
	lift = 1.0 if door == "open" else 0.0
	moving = false
	case_open = 1.0 if manual == "robot" else 0.0
	_sync()
	_update_hiding()

## Stage supply: the room as the player leaves it, door locked behind them.
func supply_complete() -> void:
	apply({"version":1,"manual":"robot","pin":true,"released":true,"door":"locked","walked":true,"jumped":true,"crouched":true,"zoomed":true,"wreck_effects":WRECK_EFFECT_SECONDS})

## Where a player starts in a fresh workshop: [x, y, z, yaw radians].
func start_pose() -> Array:
	var at: Array = spec.start
	return [at[0],at[1],at[2],deg_to_rad(at[3])]
