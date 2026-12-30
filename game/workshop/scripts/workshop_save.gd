extends RefCounted
## One local save slot, written only when the player saves (pause menu Save,
## Save & quit, or closing the window). It holds the assembly model, each
## machine's last stop (the crane is halted where it is, as its Stop leaves it)
## and where the player stands and looks, and where a build set down stands still.
## Anything invalid is deleted: older stand saves gain the Head arms stock. Pockets are kept; hands, loose
## parts and the manual are not.
const Mast = preload("res://scripts/arm_mast.gd")
const Bench = preload("res://scripts/hand_bench.gd")
const PATH = "user://workshop-save.json"
## Bump to discard every existing save after an incompatible change.
const FORMAT = 1
## Survives reload_current_scene, so the pause menu can explain a discarded save.
static var notice: String = ""
var game: Node
var path: String = ""
## Build, pocket and machine state as last saved or loaded; position alone is not a change.
var _last: int = 0
## Saved [x, y, z, yaw, pitch], placed once the player exists; empty keeps the spawn.
var _player: Array = []
## Saved {build: pose} of those that stood still, placed with the other loose ones once
## the hall is whole; null when nothing was loaded.
var _standing: Variant = null
## Loaded {"owner#page": [rows]} of the manual that no work of the player's put right
## (manual_panel.gd). It only draws a bar: a save without it, or with it odd, still loads.
var given: Dictionary = {}

func _init(workshop: Node, save_path: String) -> void:
	game = workshop
	path = save_path

func enabled() -> bool:return not path.is_empty()

## Model state with hands and loose parts returned to their sources. Pocket
## stacks are plain model state with no world pose, so they are kept as they are.
func normalised_model() -> Dictionary:
	var data: Dictionary = game.model.capture()
	for uid in data.items:
		var item: Dictionary = data.items[uid]
		if item.owner.is_empty() and item.location in ["held","loose"]:
			item.location = game.part_defs.get(uid,{}).get("location","bin")
			item.pocket = -1
	for id in data.assemblies:
		if data.assemblies[id].location == "held":data.assemblies[id].location = "loose"
	return data

func _equipment_snapshot() -> Dictionary:return game.equipment.save_capture()

func snapshot() -> Dictionary:
	# Mid-ride, the player goes back to the stop the machine reloads at.
	var steady: Variant = game.equipment.steady_player
	var player: Transform3D = steady if steady is Transform3D else game.player.global_transform
	var rope = game.equipment.get_equipment("rope_access")
	# The chest lift and the crane are saved where they are, and so is who rides them.
	var lift = game.equipment.get_equipment("chest_lift")
	var crane = game.equipment.get_equipment("service_crane")
	if (rope!=null and rope.attached()) or (lift!=null and lift.rider()!=null) or (crane!=null and crane.ride!=null and crane.ride.rider()!=null):player = game.player.global_transform
	var input = game.get("desktop_input")
	var pitch: float = input.exit_view().basis.get_euler().x if input != null else game.camera.rotation.x
	return {"format":FORMAT,"model":normalised_model(),"equipment":_equipment_snapshot(),"standing":game.components.standing(),
		"player":[player.origin.x,player.origin.y,player.origin.z,player.basis.get_euler().y,pitch],
		"given":_given_rows()}

func _given_rows() -> Dictionary:
	var panel = game.hud.get("step_panel") if is_instance_valid(game.get("hud")) else null
	return panel.given if panel != null else {}

func _signature() -> int:
	return JSON.stringify([normalised_model(),_equipment_snapshot()]).hash()

## Whether the build, pockets or a machine changed since the last save or load.
func unsaved() -> bool:return enabled() and _signature() != _last

## Treats the current build as saved, e.g. once a --stage launch is prepared.
func settle() -> void:_last = _signature()

## Writes the workshop now. Returns why it could not, or empty.
func save_now() -> String:
	if not enabled():return "This session won't save"
	if game.get("staging") == true:return "Still loading"
	var error: String = write(snapshot())
	if error.is_empty():_last = _signature()
	return error

## Writes beside the slot, then renames over it, so a crash never leaves half a file.
func write(data: Dictionary) -> String:
	var temporary: String = path+".tmp"
	var file = FileAccess.open(temporary,FileAccess.WRITE)
	if file == null:return _failed("no access",temporary,FileAccess.get_open_error())
	var stored: bool = file.store_string(JSON.stringify(data,"",false,true))
	var refused: Error = file.get_error()
	file.close()
	if not stored:return _failed("disk full",temporary,refused)
	var error = DirAccess.rename_absolute(ProjectSettings.globalize_path(temporary),ProjectSettings.globalize_path(path))
	return "" if error == OK else _failed("no access",path,error)

## Why a save failed, for the player; the file and the system's code go to the log.
func _failed(why: String, file: String, code: Error) -> String:
	push_warning("Workshop save: "+why+": "+file+" ("+error_string(code)+")")
	return "Couldn't save: "+why

static func delete(save_path: String) -> void:
	if save_path.is_empty():return
	for file in [save_path,save_path+".tmp"]:
		if FileAccess.file_exists(file):DirAccess.remove_absolute(ProjectSettings.globalize_path(file))

func discard(reason: String) -> void:
	notice = "Old save removed"
	push_warning("Workshop save discarded: "+reason)
	delete(path)

# Player saves ended at Keepers. Accept only a wholly absent chapter,
# leaving partial loss or conflicting stock for normal integrity checks.
func _supply_head_arms(model: Dictionary) -> void:
	if not model.get("assemblies") is Dictionary or not model.get("items") is Dictionary:return
	var frame: Variant = model.assemblies.get("head_frame")
	if not frame is Dictionary or not frame.get("slots") is Dictionary:return
	var extra := {}
	for page in game.runtime.definition("head_frame").manual.slice(22,42):
		for sid in page.slots:
			if frame.slots.has(sid) or model.items.has(sid):return
			extra[sid] = ""
	var core = preload("res://scripts/core_parts.gd")
	for part in core.data(core.EYE).items:
		if extra.has(part.instance_id):
			model.items[part.instance_id] = {"source_id":part.source_id,"kind":part.kind,
				"location":part.get("location","bin"),"owner":"","slot":"","pocket":-1}
	frame.slots.merge(extra)

## Restores the saved workshop before stock and drawers are laid out. All checks
## run before anything live changes. Returns true when a save was restored.
func load_saved() -> bool:
	var restored = false
	if enabled() and FileAccess.file_exists(path):
		# JSON.new().parse reports failure without printing an engine error.
		var json = JSON.new()
		var data: Variant = json.data if json.parse(FileAccess.get_file_as_string(path)) == OK else null
		var error: String = _check(data)
		if error.is_empty():
			_supply_head_arms(data.model)
			error = "; ".join(game.model.restore(data.model))
		if error.is_empty():
			_rebuild(data.equipment)
			# Slot state gates refuse actions; they are not save invariants. A
			# save is never refused or discarded for one (user decisions).
			if game.equipment.has_method("state_gate_errors"):
				for gate in game.equipment.state_gate_errors():push_warning("Restored save: "+gate)
			_player = data.get("player",[])
			_standing = data.get("standing",{})
			var rows: Variant = data.get("given",{})
			for page in rows if rows is Dictionary else {}:
				if rows[page] is Array:given[page] = rows[page].filter(func(row):return row is float).map(func(row):return int(row))
			notice = "Restored your saved workshop."
			restored = true
		else:discard(error)
	_last = _signature()
	return restored

## Once the hall's shelving exists: the loose builds go where they stood, or where there is
## room for them.
func place_builds() -> void:
	if _standing == null:return
	_machines_arrive()
	game.components.place_loose(game.builds.keys(),_standing)
	_standing = null

## After the player is spawned: stand them where they saved, if they did. A
## saved spot that equipment now fills (the workshop was rearranged since)
## leaves them at the spawn.
func place_player() -> void:
	if _player.is_empty():return
	var spawned: Transform3D = game.player.global_transform
	# Walking can settle a centimetre into the workshop floor. Test the
	# saved footprint at floor level before searching the surrounding aisle.
	var height: float = _player[1]
	if height < 0 and height >= -.02:height = 0
	game.player.global_position = Vector3(_player[0],height,_player[2])
	if _player_blocked() and not _nearby_stance():
		game.player.global_transform = spawned
		_player = []
		return
	game.player.rotation.y = _player[3]
	game.camera.rotation.x = _player[4]
	_player = []

# Keep a blocked ground-level equipment save in the same aisle. Require
# a floor at the saved height rather than moving onto a platform edge.
func _nearby_stance() -> bool:
	var origin: Vector3 = game.player.global_position
	if origin.y>.1:return false
	var space := (game.player as Node3D).get_world_3d().direct_space_state
	for ring in range(1,11):
		for j in 16:
			var candidate := origin+Vector3.RIGHT.rotated(Vector3.UP,j*TAU/16)*ring*.1
			game.player.global_position = candidate
			if _player_blocked() or not _straight_exit(origin,candidate):continue
			var ray := PhysicsRayQueryParameters3D.create(candidate+Vector3.UP*.1,candidate-Vector3.UP*.1,game.player.collision_mask,[game.player.get_rid()])
			if not space.intersect_ray(ray).is_empty():return true
	return false

# Sweep out of the initial overlap. Cast motion ignores starting
# penetrations. The centre line also catches a thin wall already touching
# the capsule on its far side.
func _straight_exit(origin: Vector3, candidate: Vector3) -> bool:
	var space := (game.player as Node3D).get_world_3d().direct_space_state
	var shape: CollisionShape3D = game.player_collision
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape.shape
	query.transform = game.player.global_transform*shape.transform
	query.transform.origin += origin-game.player.global_position
	query.motion = candidate-origin
	query.collision_mask = game.player.collision_mask
	query.exclude = [game.player.get_rid()]+game.player.get_collision_exceptions().map(func(body):return body.get_rid())
	if space.cast_motion(query)[0]<1:return false
	var a := query.transform.origin
	var ray := PhysicsRayQueryParameters3D.create(a,a+query.motion,query.collision_mask,query.exclude)
	return space.intersect_ray(ray).is_empty()

func _player_blocked() -> bool:
	var shape: CollisionShape3D = game.get("player_collision")
	if shape == null or not game.player.is_inside_tree():return false
	_machines_arrive()
	return player_blocked_at(game.player.global_position)

func player_blocked_at(feet: Vector3) -> bool:
	var shape: CollisionShape3D = game.player_collision
	var query := PhysicsShapeQueryParameters3D.new()
	query.shape = shape.shape
	query.transform = Transform3D(game.player.global_basis,feet)*shape.transform
	query.collision_mask = game.player.collision_mask
	# The builds the player walks through (one can lie on the floor) don't block either.
	query.exclude = [game.player.get_rid()]+game.player.get_collision_exceptions().filter(is_instance_valid).map(func(body):return body.get_rid())
	return not game.player.get_world_3d().direct_space_state.intersect_shape(query,1).is_empty()

## The load has moved the machines, and a machine that moves reaches the physics server only
## on its next tick: until then it blocks the spot it left (where the parts trolley starts),
## not the one it stands on. The rest wait for the end of the frame they were made in.
func _machines_arrive() -> void:
	for body in game.find_children("*","PhysicsBody3D",true,false):
		var id: RID = body.get_rid()
		body.force_update_transform()
		if body == game.player or PhysicsServer3D.body_get_mode(id) != PhysicsServer3D.BODY_MODE_KINEMATIC:continue
		PhysicsServer3D.body_set_mode(id,PhysicsServer3D.BODY_MODE_STATIC)
		PhysicsServer3D.body_set_state(id,PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
		PhysicsServer3D.body_set_mode(id,PhysicsServer3D.BODY_MODE_KINEMATIC)

func _check(data: Variant) -> String:
	if not data is Dictionary:return "unreadable file"
	if data.get("format") != FORMAT:return "format "+str(data.get("format"))
	if not data.get("model") is Dictionary or not data.get("equipment") is Dictionary:return "missing sections"
	# Saves from before position was kept have no player; they start at the spawn.
	var player: Variant = data.get("player",[])
	if not player is Array or not (player.is_empty() or (player.size() == 5 and player.all(func(value):return value is float))):return "player position"
	# Without it, a build that stood still gets a place found for it.
	var standing: Variant = data.get("standing",{})
	if not standing is Dictionary or not standing.values().all(PoseCodec.valid_pose):return "standing builds"
	var fresh: Dictionary = _equipment_snapshot()
	if data.equipment.has("arm_mast"):
		if not Mast.valid(data.equipment.arm_mast):return "arm mast position"
		fresh.arm_mast = Mast.HOME.duplicate()
		if data.equipment.arm_mast.has("bone"):fresh.arm_mast.bone = Mast.Bone.HOME
		if data.equipment.arm_mast.has("motor"):fresh.arm_mast.motor = Mast.Motor.HOME
		if data.equipment.arm_mast.has("ring"):fresh.arm_mast.ring = Mast.Ring.HOME
		if data.equipment.arm_mast.has("job"):fresh.arm_mast.job = Mast.Frame.FRAME_HOME if data.equipment.arm_mast.job.has("frame") else Mast.Elbow.HOME
		if not data.equipment.has("hand_bench"):data.equipment.hand_bench = Bench.HOME.duplicate()
		if not Bench.valid(data.equipment.hand_bench):return "hand bench position"
		fresh.hand_bench = Bench.HOME
	# Saves from before the crane was saved reload it parked, as they did then.
	if not data.equipment.has("service_crane") and fresh.has("service_crane"):data.equipment.service_crane = fresh.service_crane
	if not data.equipment.has("parts_trolley") and fresh.has("parts_trolley"):data.equipment.parts_trolley = fresh.parts_trolley
	elif data.equipment.get("parts_trolley") is Dictionary and not data.equipment.parts_trolley.has("taken"):data.equipment.parts_trolley.taken = {}
	if data.equipment.get("floor_hoist") is Dictionary and not data.equipment.floor_hoist.has("holds"):data.equipment.floor_hoist.holds = []
	if fresh.has("finger_drive") and not data.equipment.has("finger_drive"):data.equipment.finger_drive = fresh.finger_drive
	if fresh.has("range_drive") and not data.equipment.has("range_drive"):data.equipment.range_drive = fresh.range_drive
	if data.equipment.get("eye_drive") is Dictionary:
		data.equipment.eye_drive.merge({"gaze":0.0,"pitch":0.0})
	if data.equipment.size() != fresh.size() or not fresh.keys().all(func(id):return data.equipment.has(id)):return "equipment changed"
	for id in fresh:
		if not same_shape(data.equipment[id],fresh[id]):return id+" state changed"
		data.equipment[id] = coerce(data.equipment[id],fresh[id])
	# Rope attachment is safety-critical and has variable station identities.
	# Validate it before restoring any live model/equipment, not only in apply().
	var rope = game.equipment.get_equipment("rope_access")
	if rope!=null:
		var errors: Array[String] = rope.validate(data.equipment.rope_access,null,data)
		if not errors.is_empty():return "; ".join(errors)
	return ""

## Places bodies from the restored model, then lets each machine pose its loads.
func _rebuild(equipment: Dictionary) -> void:
	var model: AssemblyModel = game.model
	var order: Array = model.assemblies.keys().filter(func(id):return game.runtime.nodes.has(id))
	# Parents before children, so every mount pose is taken from a placed parent.
	order.sort_custom(func(a,b):return _depth(a) < _depth(b))
	for id in order:
		var a: Dictionary = model.assemblies[id]
		if not a.parent.is_empty():game.runtime.mount(a.parent,a.parent_slot,id)
		elif a.location.begins_with("station:"):game.suspend_build(id,a.location.trim_prefix("station:"))
		elif a.location == "loose" and game.bodies.has(id) and game.bodies[id].get_parent() != game:
			# A supplied build can start mounted. Place it after rebuilding its solids.
			var body: RigidBody3D = game.bodies[id]
			body.reparent(game)
			body.freeze = false
			body.gravity_scale = 1
	game.equipment.apply_saved(equipment)
	var remade: Dictionary = game.components.sync_all(order)
	for id in order:
		if model.assemblies[id].parent.is_empty() and not remade.has(id):game.refresh_assembly_collision(id)
		if model.assemblies[id].location == "loose" and game.bodies.has(id):
			game.components.place_at_home(id)
	# Machines that follow the model resync with their restored state.
	model.changed.emit()
	if equipment.has("arm_mast") and game.equipment.get_equipment("arm_mast")==null:
		Mast.install(game)
		game.equipment.get_equipment("arm_mast").apply(equipment.arm_mast)
		game.equipment.get_equipment("hand_bench").apply(equipment.hand_bench)

func _depth(id: String) -> int:
	var depth = 0
	var parent: String = game.model.assemblies[id].parent
	while not parent.is_empty():
		depth += 1
		parent = game.model.assemblies[parent].parent
	return depth

## Saved machine state must have exactly the fields today's capture has.
static func same_shape(saved: Variant, fresh: Variant) -> bool:
	if not saved is Dictionary or not fresh is Dictionary or saved.size() != fresh.size():return false
	return fresh.keys().all(func(key):return saved.has(key))

## JSON turns every number into a float. Restore ints wherever today's value is
## an int, recursively, so typed fields and comparisons keep working.
static func coerce(saved: Variant, fresh: Variant) -> Variant:
	if fresh is int and saved is float:return int(saved)
	if fresh is Dictionary and saved is Dictionary:
		var result = {}
		for key in saved:result[key] = coerce(saved[key],fresh[key]) if fresh.has(key) else saved[key]
		return result
	if fresh is Array and saved is Array and not fresh.is_empty():
		var result = []
		for index in range(saved.size()):result.append(coerce(saved[index],fresh[mini(index,fresh.size()-1)]))
		return result
	return saved
