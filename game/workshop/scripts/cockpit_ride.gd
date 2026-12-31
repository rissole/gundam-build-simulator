extends RefCounted
## The rear beam starts 3.60 m from home. The hand brake trial already
## accounts for the first 150 mm. Both driven axles share one demand.
const TRAVEL = 3.45
const DIP = .115
const Names = preload("res://scripts/player_names.gd")
const Refusal = preload("res://scripts/refusal.gd")
var work: Node
var game: Node
var lift: Node
var distance := 0.0
var sitting := false
var yaw := 0.0
var pitch := -.28
var standing: Transform3D
var pull := false
var push := false
var lever := 0.0
var bounce := 0.0
var resume := false
var world_interactive := true
var obstruction := ""

func _init(machine: Node, elevator: Node) -> void:
	work = machine
	game = work.game
	lift = elevator

func drop() -> float:
	return .05*smoothstep(TRAVEL-DIP,TRAVEL,distance)

func ready_error() -> String:
	var base: Dictionary = game.model.assemblies.chest_base
	if base.location!="support:"+lift.BED or not game.model.milestone("chest_base","floored"):return "Finish the floor"
	if not lift.manual_state().lowered or lift.moving:return "Lower the lift"
	# At bottom CH-101 is 1.05 m under the workshop floor. The wheel
	# strips on the built deck, not the cover underneath, must be flush.
	if absf(game.runtime.node("chest_base").global_position.y+1.05)>.003:return "Align the deck"
	for i in range(1,5):
		if base.slots.get("L-16090__CH00"+str(i),"")=="":return "Bolt the side plates"
		if game.equipment.get_equipment("thread_wind").home.get("chest_base.L-16090__CH00"+str(i),0)<1:return "Tighten both bolts"
	if not game.model.milestone("cockpit_frame","interior"):return "Finish the interior"
	if not work.made.has("live_2"):return "Plug in both sticks"
	if not work.made.has("door_shut"):return "Latch the door"
	return ""

func _blocked(next: float) -> String:
	var ignore: Array[RID] = [game.player.get_rid()]
	MotionSweep.collect_rids(lift,ignore)
	MotionSweep.collect_rids(game.runtime.node("chest_base"),ignore)
	MotionSweep.collect_rids(game.runtime.node("cockpit_frame"),ignore)
	# Sweep the full width down to the rails, in either direction.
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.96,2.17,1.61+absf(next-distance))
	var centre: Vector3 = work.rest+Vector3(0,.84,.15+(distance+next)/2-.735)
	var hit := MotionSweep.overlap(game.get_world_3d().direct_space_state,shape,Transform3D(Basis.IDENTITY,centre),game.WORLD_MASK,ignore,0)
	if hit.is_empty():return ""
	var name := Names.obstacle(game.model,hit.collider)
	return Refusal.move(Names.brief(name)) if not name.is_empty() else "Clear the track"

func sit() -> void:
	standing = game.camera.transform
	sitting = true
	game.desktop_input.push_modal(self)
	game.jump_requested = false
	_look()

func accepts_target(_candidate: Dictionary) -> bool:return false
func exit_view() -> Transform3D:return standing

func _look() -> void:
	var eye := Vector3(0,1.122,-.38)
	# A short compression and release as the rubber takes the weight.
	var phase := 1.0-bounce/.31
	eye.y -= .024*sin(phase*TAU)*(1.0-phase)
	game.camera.global_transform = work.track.global_transform*Transform3D(Basis.from_euler(Vector3(pitch,yaw,0)),eye)

func handle_modal_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		yaw = clampf(yaw-event.relative.x*.0022,-1.65,1.65)
		pitch = clampf(pitch-event.relative.y*.0022,-1.5,1.05)
		_look()
	if event is InputEventKey and not event.echo:
		match event.physical_keycode:
			KEY_S:pull = event.pressed
			KEY_W:push = event.pressed
			KEY_ESCAPE:
				if event.pressed:
					pull = false
					push = false
					game.set_paused(true)
			KEY_E:
				if event.pressed:shut()

func shut() -> void:
	if not sitting:return
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	# Climb through an empty side window or down at the threshold.
	for offset in [Vector3(1.14,0,-.6),Vector3(-1.14,0,-.6),Vector3(0,0,-1.92)]:
		var at: Vector3 = work.track.global_position+offset
		var hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(at+Vector3.UP*.4,at-Vector3.UP*.35,game.WORLD_MASK))
		if hit.is_empty() or hit.normal.y<.95:continue
		var feet: Vector3 = hit.position+Vector3.UP*.015
		if game.save.player_blocked_at(feet):continue
		_leave()
		game.player_controller.arrive(feet,work.track.global_position+Vector3(0,.85,-.8))
		return
	game.hud.toast("No clear floor")

func _leave() -> void:
	sitting = false
	pull = false
	push = false
	game.desktop_input.pop_modal(self)
	game.camera.transform = standing

func physics(delta: float) -> void:
	if resume:
		resume = false
		sit()
	if game.paused or not sitting and lever==0:return
	if not game.automated_test:
		pull = pull and Input.is_physical_key_pressed(KEY_S)
		push = push and Input.is_physical_key_pressed(KEY_W)
	var drive: int = int(pull)-int(push) if sitting and distance<TRAVEL else 0
	var next: float = clampf(distance+drive*.82*delta,0,TRAVEL)
	var error := ""
	if next!=distance:
		error = ready_error()
		if error=="":error = _blocked(next)
		if error=="":
			distance = next
			if distance>=TRAVEL:
				bounce = .31
				work.work("cockpit_frame","ride")
			work._update_track()
			for id in ["plain_1","plain_2","drive_1","drive_2","rim_1","rim_2"]:work._show(id)
			if distance>=TRAVEL-DIP:
				var latch = game.equipment.get_equipment("mount_latch")
				for id in latch.mounts:
					latch.mounts[id].cam = sin(PI*drop()/.05)
					latch._show(id)
	if error!="" and error!=obstruction:game.hud.toast(error)
	obstruction = error
	var old := lever
	lever = move_toward(lever,drive,delta*6)
	if old!=lever:
		var bench = game.equipment.get_equipment("cockpit_bench")
		for id in ["stick_1","stick_2"]:bench._show(id)
	bounce = maxf(0,bounce-delta)
	if sitting:_look()

func capture() -> Dictionary:
	return {"distance":distance,"sitting":sitting or resume,"yaw":yaw,"pitch":pitch}

func valid(data: Dictionary) -> bool:
	return PoseCodec.number(data.get("distance")) and data.distance>=0 and data.distance<=TRAVEL and data.get("sitting") is bool and PoseCodec.number(data.get("yaw")) and PoseCodec.number(data.get("pitch"))

func apply(data: Dictionary) -> void:
	if sitting:_leave()
	distance = data.distance
	resume = data.sitting
	yaw = data.yaw
	pitch = data.pitch
	lever = 0
	bounce = 0
