extends CraneParticipant
## The neck's work places behind the floor stands (tools/chest_neck.py): two pairs of trestles, the west one with shoes for
## its nest of webs. A person sees the nest's underside there, crouched between the two. The player carries all of it there
## from behind the chest racks (the build `chest_gear`, from the workshop's own stock) and it stays for good. The crane
## brings pieces onto either build and takes the finished nest from one to the other. On the emptied pair the neck's foot gets
## its key, upside down; it flies onto the chest in straps (foot_sling.gd), the finished neck after it. `builds` (build -> its
## bed here, where and how turned its frame lies in the hall, its name): workshop-layout.json workshop.chest_trestles.
const Layout = preload("res://scripts/hangar_layout.gd")
const Sling = preload("res://scripts/foot_sling.gd")
const FINISH_FIRST := "Finish the %s"
const GEAR := "chest_gear"

var data: Dictionary
var sling: Node3D

func setup(workshop: Node3D, layout: Node) -> void:
	game = workshop;equipment_id = "chest_trestles";name = "ChestTrestles"
	data = layout.layout().workshop.chest_trestles
	sling = Sling.new();add_child(sling);sling.setup(self)
	game.model.changed.connect(_sync)
	_sync.call_deferred()

func _here(id: String) -> bool:return str(game.model.assemblies.get(id,{}).get("location","")) == "support:"+str(data.builds[id].bed)

## Each build lies in its place, until the crane has it.
func _sync() -> void:
	for id in data.builds:
		var body: AnimatableBody3D = game.runtime.node(id)
		if not is_instance_valid(body) or not _here(id):continue
		if id == GEAR:hardware = [body.get_rid()]
		var pose := Transform3D(Basis.from_euler(AssemblyRuntime.vec(data.builds[id].turn)*PI/180),AssemblyRuntime.vec(data.builds[id].at))
		if body.visible and body.collision_layer == PhysicsLayers.LOOSE_PARTS and body.global_transform.is_equal_approx(pose):continue
		body.visible = true;body.collision_layer = PhysicsLayers.LOOSE_PARTS
		body.global_transform = pose;body.force_update_transform()
		PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pose)

# The crane's trips ----------------------------------------------------------
func receiving_error(uid: String = "", _destination: String = "") -> String:
	return "" if Layout.layout().crane.tasks.values().any(func(task):return task.load_uid == uid and task.get("receiver_equipment","") == equipment_id) else Refusal.WRONG_LOAD
func seat_holds(_uid: String = "") -> bool:return true
func source_error(uid: String = "") -> String:
	return FINISH_FIRST%data.builds[uid].name if data.builds.has(uid) and not game.model.milestone(uid,"ready") else ""

# How the foot hangs: in two straps under the lifting bar.
func beam_for_load(frame: Transform3D) -> Transform3D:return sling.beam_for_load(frame)
func end_transform(frame: Transform3D, index: int) -> Transform3D:return sling.end_transform(frame,index)
func cable_position(frame: Transform3D, index: int) -> Vector3:return sling.end_transform(frame,index).origin+Vector3.UP*.045
func rig_solids(frame: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:return sling.solids(frame)
func refresh_rig() -> void:sling.pose()
func physics(delta: float) -> void:
	if not game.paused:sling.step(delta)
func settle() -> void:sling.settle()
