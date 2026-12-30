extends RefCounted
const Refusal = preload("res://scripts/refusal.gd")
## The power core's waiting rack, between the benches and the rig: 53 named places
## (workshop-layout.json core_rack, from tools/core_storage.py), one for each
## finished sub-assembly. The rack itself is layout solids; this puts builds on it.
##
## A build with a place has its home there: `home()` stands it in its place whenever
## components.place_at_home() would, so a new build, a loaded one and one that
## fell out of the world are all found on the rack. `put()` sets a carried or finished
## build down there. It stands still until the player takes it (E, as any build).
const Layout = preload("res://scripts/hangar_layout.gd")
const PlayerNames = preload("res://scripts/player_names.gd")

## {build id: {name, build, position (the middle of the place's floor), size, home_rotation_degrees}}.
static func places() -> Dictionary:
	var out := {}
	for place in Layout.layout().workshop.core_rack.places:out[place.build] = place
	return out

static func has(build: String) -> bool:
	return Layout.layout().workshop.core_rack.places.any(func(place):return place.build == build)

## Where a build stands in its place: middle of the pad, resting on it, whatever is fitted so far.
static func pose(game: Node, build: String) -> Transform3D:
	return stand(build,SolidHandling.bounds(game.bodies[build]))

## The same for something of `bounds` (in the build's frame) standing in that place.
static func stand(build: String, bounds: AABB) -> Transform3D:
	var place: Dictionary = places()[build]
	var basis := Basis.from_euler(AssemblyRuntime.vec(place.home_rotation_degrees)*PI/180.0)
	var box: AABB = Transform3D(basis,Vector3.ZERO)*bounds
	var centre := AssemblyRuntime.vec(place.position)
	# The small pieces on the upper decks sit at the lip, visible from below.
	if centre.y > 1.8:centre.x += .27-box.size.x/2
	return Transform3D(basis,centre-Vector3(box.get_center().x,box.position.y,box.get_center().z))

## Whether a build stands in its place now. A piece fitted where it stands (a stage jump)
## can change its lowest point: home() it again after.
static func holds(game: Node, build: String) -> bool:
	if not has(build) or not game.bodies.has(build):return false
	var assembly: Dictionary = game.model.assemblies[build]
	return assembly.parent.is_empty() and assembly.location == "loose" and game.bodies[build].freeze and game.bodies[build].global_position.distance_to(pose(game,build).origin) < .01

## Stands a loose build in its place. False when the rack has none for it.
static func home(game: Node, build: String) -> bool:
	if not has(build):return false
	game.bodies[build].stand_still(pose(game,build))
	return true

## Sets a build down in its place from the player's hands, a bench or the floor.
## Returns the refusal, or "" when it stands there.
static func put(game: Node, build: String) -> String:
	if not has(build):return Refusal.use("workbench")
	if game.model.assemblies[build].location != "loose":
		var error: String = game.model.move_assembly(build,"loose")
		if not error.is_empty():return error
	var body: WorkshopPart = game.bodies[build]
	if body.get_parent() != game:body.reparent(game)
	home(game,build)
	game.refresh_assembly_collision(build)
	return ""

## The winder registers these offers with the equipment registry. Every build
## with a pad can return to it, including a quarter waiting for the ring.
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const Storage = preload("res://scripts/part_storage.gd")
## Definitions with more than one build, and what the rack calls a finished one
## offered for a bare one.
const SPARE = {"core_coil":"Finished coil","core_lead":"Finished lead"}
## How far off a piece on the rack the aim still takes it: under half the gap
## between two places.
const AIM_MARGIN = .012
const SHELF_FRONT = .27

## Definition, or definition and the pieces on it -> its look on the rack.
var _looks: Dictionary = {}
var game: Node
var machine: Node
var rack_piece: MeshInstance3D
var _ghost: StandardMaterial3D

func setup(controller: Node, piece: MeshInstance3D) -> void:
	machine = controller
	game = controller.game
	rack_piece = piece

func _going_on_rig(build: String) -> bool:
	var guide = game.manual_placement_guidance
	return is_instance_valid(guide) and guide.placements().any(func(row):return row.get("build","") == build and row.has("sid"))

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var shown := _on_rack()
	if shown.is_empty():return result
	var hit: Variant = _aimed_at(shown)
	if hit == null:return result
	var build: String = shown.build
	var part := shown.has("mesh")
	var extra := {"point":hit,"on_aim":true,"allowed":[game.components.held_body if part else game.bodies[build]],"allow_body_hit":true}
	# From below the top deck the aiming margin reaches into the
	# shelf. Keep discovery on the ghost, but test sight to its front.
	if has(build):
		var eye: Vector3 = game.camera.global_position
		var bounds: AABB = shown.at*shown.box
		if eye.y<bounds.position.y and eye.x>bounds.end.x:
			extra.point = Vector3(bounds.end.x,bounds.get_center().y,bounds.get_center().z)
			extra.grip_segments = [[hit,extra.point]]
	var kind := _shelf_kind(build)
	if not kind.is_empty():
		# It goes before the stock beside it.
		extra.on_stock = kind
		extra.allowed.append(game.bins[kind])
	if shown.swap:
		extra.verb = "Swap"
		result.append(machine.control_entry(rack_piece,"swap:"+build,SPARE[game.model.assemblies[build].definition],.05,extra))
	else:
		extra.input = "place"
		result.append(machine.control_entry(rack_piece,"put:"+build,game.components.title(kind) if part else game.build_label(build),.05,extra))
	return result

## The bare coil or lead in the hands that a finished one is offered for, "" when
## none: nothing fitted to it yet, and another of its kind is built.
func offered() -> String:
	var build: String = game.held_build()
	if not has(build):return ""
	var assembly: Dictionary = game.model.assemblies[build]
	if not SPARE.has(assembly.definition) or not assembly.history.is_empty():return ""
	var built: bool = game.config.builds.any(func(record):return record.id != build and record.definition == assembly.definition and machine.finished(record.id))
	return build if built else ""

## What is in the hands and goes back to its place by a click, "" when none: a coil,
## lead or earth cap (one a finished copy is offered for takes the Swap), or whatever
## the manual has moved out of the step's way, a build where it first lay and a part on its shelf.
func carried() -> String:
	var build: String = game.held_build()
	if build.is_empty():return game.model.held_item() if _moved(game.model.held_item()) else ""
	if game.components.finished_rest(build)!=null or (_moved(build) and not has(build)):return build
	return build if has(build) and offered().is_empty() else ""

## What the carried build's own place takes or offers, {} when nothing:
## {"build", "swap", "box", "at"}, the box in the build's own frame.
func _on_rack() -> Dictionary:
	var build := offered()
	var swap := not build.is_empty()
	if not swap:build = carried()
	if build.is_empty():return {}
	if game.model.items.has(build):
		var place: Dictionary = game.components.shelf_place(build)
		return {} if place.is_empty() else {"build":build,"swap":false,"box":place.mesh.get_aabb(),"at":place.at,"mesh":place.mesh}
	# A bare piece's place is measured for the finished one it doesn't yet fill.
	var box: AABB = _look(build).get_aabb() if swap else SolidHandling.bounds(game.bodies[build])
	var at: Variant = stand(build,box) if has(build) else game.components.set_down_pose(build)
	return {} if at == null else {"build":build,"swap":swap,"box":box,"at":at}

## Where the crosshair meets what `_on_rack` returned, or null: its neighbours
## keep their own aim.
func _aimed_at(shown: Dictionary) -> Variant:
	var eye: Vector3 = game.camera.global_position
	var hit: Variant = (shown.at*shown.box).grow(AIM_MARGIN).intersects_ray(eye,-game.camera.global_basis.z)
	var kind := _shelf_kind(shown.build)
	if hit == null or kind.is_empty():return hit
	# A place inside its shelf's solid is met at the shelf's front, as the stock there is.
	var shelf: Node3D = game.bins[kind]
	if shelf.has_meta("bay"):return Storage.aim_point(shelf)
	var from := shelf.to_local(eye)
	var into := shelf.to_local(hit)
	return hit if into.z >= SHELF_FRONT or from.z <= SHELF_FRONT else shelf.to_global(from.lerp(into,(from.z-SHELF_FRONT)/(from.z-into.z)))

## The kind whose shelf `what` (a build, or a part's item) goes back to, or "".
func _shelf_kind(what: String) -> String:
	return str(game.model.items[what].kind) if game.model.items.has(what) else game.components.shelf_kind(what)

func _moved(build: String) -> bool:
	var guidance = game.get("manual_placement_guidance")
	return is_instance_valid(guidance) and guidance.moves(build)

## A finished one's place calls it from afar, and one the manual has moved out of the
## way. One still to build belongs on a bench, so its ghost waits for the aim; so does
## the ghost off the rack, where the manual's own glow calls.
func _calls(shown: Dictionary) -> bool:
	if has(shown.build) and (shown.swap or (machine.finished(shown.build) and not _going_on_rig(shown.build)) or _moved(shown.build)):return true
	var hit: Variant = _aimed_at(shown)
	return hit != null and game.camera.global_position.distance_to(hit) <= game.REACH

func draw() -> void:
	var shown := _on_rack()
	rack_piece.visible = not shown.is_empty() and _calls(shown)
	if not rack_piece.visible:return
	if _ghost == null:
		_ghost = game.ghost_material.duplicate()
		_ghost.albedo_color = game.SNAP_READY_COLOR
		_ghost.no_depth_test = false
	rack_piece.mesh = shown.mesh if shown.has("mesh") else _look(shown.build,shown.swap)
	rack_piece.global_transform = shown.at
	rack_piece.material_override = null if shown.swap else _ghost
	rack_piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shown.swap else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF



## `build` as one mesh in its own frame: what is on it, or with `whole` every
## piece in its seat.
func _look(build: String, whole := true) -> Mesh:
	var definition: String = game.model.assemblies[build].definition
	var slots: Dictionary = game.model.definitions.assemblies[definition].slots
	var fitted: Array = slots.keys().filter(func(sid):return whole or not game.model.assemblies[build].slots[sid].is_empty())
	var key := definition if fitted.size() == slots.size() else definition+"/"+",".join(fitted)
	if _looks.has(key):return _looks[key]
	var meshes: Array[ImporterMesh] = []
	var poses: Array[Transform3D] = []
	for sid in fitted:
		if slots[sid].has("assembly"):
			var child: String = game.model.assemblies[build].slots[sid]
			if child.is_empty():continue
			meshes.append(RenderGroup.without_lods(_look(child,false)))
		else:meshes.append(RenderGroup.without_lods(game.source[slots[sid].pose_source].mesh))
		poses.append(game.runtime.local_slot_pose(build,sid))
	var merged := RenderGroup.merge_by_material(meshes,poses)
	_looks[key] = RenderGroup.finished(merged,RenderGroup.detail(merged))
	return _looks[key]
