extends "res://scripts/walk_cart.gd"
## Empty left-hand setup. Positive WalkCart x is away from the mast.
const Model = preload("res://scripts/hand_bench_model.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const TURN := Basis(Vector3.UP,-PI/2)
const MID := 4.13
const HOME := {"away":2.3,"lift":0.0,"L":2.255,"R":2.255,"front":.06,
	"post":-.3,"turn":1.0,"row":.95,"feed":0.0,"bridge":0.0,"head":.45,"open":0.0}
const STOPS := {
	"away":[0.0,2.3], "lift":[0.0,.93,1.17],
	"L":[1.1764,1.3004,2.255], "R":[1.0364,1.3464,1.4864,1.8014,2.255],
	"front":[.06,.68], "post":[-.30,.62], "turn":[0.0,1.0],
	"row":[.77645,.95,1.05645,1.33645,1.61645], "feed":[-.346,0.0,.36],
	"bridge":[0.0,Model.RUN], "head":[-.626,.45], "open":[0.0,1.0]}
# Imported grip, local hand point, caption, verb, driven coordinate, axis in mast space.
const HANDLES := {
	"bar":["Bail",Vector3(0,-.07,-.07),"Hand bench","Push","away",Vector3.FORWARD],
	"lift":["Spider",Vector3(0,.04,0),"Thumb post","Slide","lift",Vector3.UP],
	"L":["Arm_L",Vector3(-.04,0,-.42),"Left arm","Slide","L",Vector3.UP],
	"R":["Arm_R",Vector3(.04,0,-.42),"Right arm","Slide","R",Vector3.UP],
	"front":["Front_Grip",Vector3.ZERO,"Front post","Slide","front",Vector3.RIGHT],
	"post":["Post_Lever",Vector3(-.175,.46,0),"Finger post","Slide","post",Vector3.RIGHT],
	"hub":["Hub_Pin",Vector3.ZERO,"Finger bar","Turn","turn",Vector3.UP],
	"row":["Row_Trigger",Vector3.ZERO,"Finger row","Slide","row",Vector3.UP],
	"feed":["Bar",Vector3(.72,0,-.24),"Finger beam","Slide","feed",Vector3.FORWARD],
	"bridge":["Trigger_R",Vector3(0,-.17,-.03),"Bridge","Slide","bridge",Vector3.BACK],
	"far_bridge":["Trigger_L",Vector3(0,-.17,-.03),"Bridge","Slide","bridge",Vector3.BACK],
	"down":["Grip_Down",Vector3(0,.075,0),"Lifting head","Lower","head",Vector3.DOWN],
	"up":["Grip_Up",Vector3(0,.075,0),"Lifting head","Raise","head",Vector3.UP],
	"shoes":["Grip",Vector3(0,-.08,-.30),"Thumb shoes","Turn","open",Vector3.RIGHT]}
var mast: Node3D
var model := Model.new()
var hand := RigControls.new()
var state := HOME.duplicate()
var held := ""
var reason := ""
var moving := false
var start := Vector3.ZERO
var initial := 0.0
var column_guard: CollisionShape3D
var beam_guard: CollisionShape3D
var track_guards := []
var side_guards := {}

static func install(owner_mast: Node3D) -> void:
	var bench := new()
	owner_mast.add_child(bench)
	bench.build(owner_mast)
	owner_mast.game.equipment.register(bench)

func build(owner_mast: Node3D) -> void:
	name = "HandBench"
	equipment_id = "hand_bench"
	mast = owner_mast
	game = mast.game
	add_child(hand)
	hand.setup(game,self)
	body = AnimatableBody3D.new()
	body.name = "HandBenchBody"
	body.sync_to_physics = false
	body.collision_mask = 0
	add_child(body)
	# Last two transit envelopes move with the bridge when working.
	for box in _hulls().slice(0,-2):_solid(box)
	column_guard = _solid(AABB(Vector3(-1.17,.365,-.85-Model.OUTSET),Vector3(.30,2.27,.10)))
	beam_guard = _solid(AABB(Vector3.ZERO,Vector3(.65,.15,.11)))
	for side in ["L","R"]:
		track_guards.append(_solid(AABB(Vector3.ZERO,Vector3(.46,1.43,.09))))
		side_guards[side] = _solid(AABB(Vector3.ZERO,Vector3(.98,.52,.40)))
	add_child(model)
	model.transform = Transform3D(TURN,Vector3(-MID,0,0))
	model.build(mast)
	for id in HANDLES:
		Hold.set_hold_handler(model.parts[HANDLES[id][0]],_handle.bind(id))
	apply(HOME)

func _solid(box: AABB) -> CollisionShape3D:
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = box.size
	body.add_child(col)
	col.position = box.get_center()
	return col

func _half() -> Vector2:return Vector2(1.17,.86)

func _hulls() -> Array[AABB]:
	# Flush floor strips. The low guard fills the space under the castings
	# so a crouched player can't get under a holder.
	return [AABB(Vector3(-1.17,.035,-.85),Vector3(2.16,.33,1.70)),
		AABB(Vector3(-1.17,.365,-.85),Vector3(2.16,2.27,1.70)),
		AABB(Vector3(.99,.90,-.81),Vector3(.18,.17,1.62)),
		AABB(Vector3(-1.17,1.91,-1.114),Vector3(1,.53,2.228)),
		AABB(Vector3(.04,2.16,-.37),Vector3(.94,1.86,.74)),
		AABB(Vector3(.66,1.195,-.993),Vector3(.46,1.43,.09)),
		AABB(Vector3(.66,1.195,.903),Vector3(.46,1.43,.09))]

func _at(away: float) -> Transform3D:
	return mast.global_transform*Transform3D(TURN.inverse(),Vector3.FORWARD*(MID+away))

func _pose() -> void:
	var digits: bool = mast.job!=null and mast.job.book() in ["arm_fingers","arm_grip"]
	var slide := model.clear_fingers(digits,state.away)
	column_guard.disabled = slide==0
	column_guard.position.z = -.80-slide
	model.pose(state,held)
	if mast.job!=null and mast.job.book()=="arm_fingers" and mast.job.pushes.size()==4:
		model.select_length(mast.job.step>=mast.job.pushes[2],state.turn==0)
	else:model.select_length(false,false)
	beam_guard.position = Vector3(4.91-MID+maxf(0,state.feed),state.row+.075,state.post)
	for i in track_guards.size():
		track_guards[i].position = Vector3(5.02-MID-state.bridge,1.91,-.9475 if i==0 else .9475)
	for side in side_guards:
		side_guards[side].position = Vector3(3.45-MID,state[side]-.067,.913 if side=="R" else -.913-slide)
	body.force_update_transform()

func capture() -> Dictionary:
	var saved := {}
	for key in state:saved[key] = roundf(state[key]*1e6)/1e6
	return saved
func saves_in_motion() -> bool:return true

static func valid(data: Variant) -> bool:
	if not data is Dictionary or data.size()!=HOME.size():return false
	for key in STOPS:
		var value = data.get(key)
		if not (value is float or value is int) or not is_finite(value):return false
		if value<STOPS[key].front() or value>STOPS[key].back():return false
	return true

func apply(data: Dictionary) -> void:
	if held!="":game.desktop_input.release_control()
	state = data.duplicate()
	_stand(_at(state.away))
	_pose()

func cart_error() -> String:
	if state.away!=2.3:return "Park the bench"
	return mast.cart.error()

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if mast.job!=null and mast.job.book() in ["arm_palm","arm_fingers","arm_grip"]:
		if _loading() or (mast.job.book()=="arm_grip" and mast.job.on_bar()):result.append(entry_for("bar"))
		return result
	if visible:
		for id in HANDLES:result.append(entry_for(id))
	return result

func _loading() -> bool:
	return mast.job!=null and mast.job.book() in ["arm_fingers","arm_grip"] and mast.job.rolling()

func entry_for(id: String) -> Dictionary:
	var h: Array = HANDLES[id]
	var node: Node3D = model.parts[h[0]]
	var extra := {"point":node.to_global(h[1]),"verb":h[3],"allowed":[body],"allow_body_hit":true,
		"kit":self,"kit_id":id,"stands":id=="bar","outline":true}
	if id=="bar" and mast.job!=null and mast.job.book()=="arm_grip" and mast.job.on_bar() and mast.job.step!=mast.job.return_bench:
		extra.verb = "Pull"
	if id=="bar" and _loading() and mast.job.pulling():extra.verb = "Pull"
	if held=="bar" and id=="bar":extra.held_key = "W / S"
	return control_entry(node,"kit:"+id,h[2],.18 if id=="bar" else .085,extra)

# Unwind the bench in dependency order. A bridge between stops has to
# finish its travel before the head can move.
func parking_grip() -> String:
	if state.open not in STOPS.open:return "shoes"
	if state.bridge!=0:
		if state.head!=_top():return "up" if state.head<_top() else "down"
		return "bridge"
	if state.open==1 and state.head==.45:return "shoes"
	if state.head!=.45:
		if state.head==.35 and state.open==0:return "bridge"
		return "up"
	if state.lift!=0:return "lift"
	for side in ["L","R"]:
		if state[side]!=HOME[side]:return side
	if state.feed!=0:return "feed"
	if state.row!=.95:return "row"
	if state.turn!=1:return "hub"
	if state.post not in STOPS.post:return "post"
	if state.front not in STOPS.front:return "front"
	return "bar"

func _clearance() -> String:
	if state.lift!=0:return "Lower the thumb post"
	if state.L!=2.255 or state.R!=2.255:return "Raise both arms"
	if state.bridge!=0:return "Return the bridge"
	# Only the active carrier may leave its transit detents. The other
	# fixture, the bridge and both arms must still be parked.
	var loading := _loading()
	if not loading or not mast.job.thumb_load():
		if state.head!=.45:return "Raise the head"
		if state.open!=0:return "Close the shoes"
	if not loading or mast.job.thumb_load():
		if state.feed!=0:return "Centre the beam"
		if state.row!=.95:return "Centre the row"
		if state.turn!=1:return "Stand bar upright"
	if state.post not in STOPS.post or state.front not in STOPS.front:return "Lock both posts"
	return ""

func action_error(action: String) -> String:
	var id := action.trim_prefix("kit:")
	if game.paused:return Refusal.PAUSED
	if game.hands.occupied():return Refusal.HANDS_FULL
	if held==id:return reason
	if id=="bar":
		if not mast.empty and (not mast.cart.parked() or (mast.trip.active() and state.away==2.3 and mast.trip.step in ["raise","in"])):return "Park the cart"
		var error := _clearance()
		if error!="":return error
		var feet := to_local(game.player.global_position)
		if feet.x<_half().x+.28 or absf(feet.z)>.96:return "Stand behind bar"
		return ""
	if state.away!=0:return "Roll bench in"
	if id in ["bridge","far_bridge","up","down","shoes"]:
		if state.post!=.62:return "Park finger post"
		if state.open not in STOPS.open and id!="shoes":return "Finish turning shoes"
		if id in ["bridge","far_bridge"]:
			if state.head==.45 and state.open==0:return "Lower the head"
			if state.head!=_top():return "Raise the head"
		elif state.bridge not in STOPS.bridge:return "Lock the bridge"
		elif id=="shoes":
			if state.head!=.45 and not (state.head==0 and state.bridge==Model.RUN):
				if state.open==1:return "Raise the head"
				return "Lower onto palm" if state.bridge==Model.RUN else "Move bridge over"
		elif id=="up" and state.head>=_top():return "At top"
		elif id=="down" and state.head<=_bottom():return "At bottom"
		return ""
	if state.bridge!=0:return "Return the bridge"
	if state.head!=.45:return "Raise the head"
	if state.open!=0:return "Close the shoes"
	if id in ["lift","L","R"]:return ""
	if state.lift!=0:return "Lower the thumb post"
	if state.L!=2.255 or state.R!=2.255:return "Raise both arms"
	if id=="front":return "" if state.turn==1 and state.post==-.3 else "Return finger post"
	if state.front!=.68:return "Move front post"
	if id!="feed" and state.feed!=0:return "Centre the beam"
	if id=="post":return "" if state.turn==1 else "Stand bar upright"
	if state.post!=-.30:return "Return finger post"
	if id=="hub":return "" if state.row==.95 else "Centre the row"
	if state.turn!=0:return "Level finger bar"
	if id=="feed" and (state.row==.95 or state.row not in STOPS.row):return "Select a row"
	return ""

func _top() -> float:return .45 if state.open==1 else .35
func _bottom() -> float:return -.626 if state.bridge==0 and state.open==0 else 0.0

func _handle(down: bool, delta: float, id: String) -> void:
	if id=="bar":_hold(down,delta,1)
	if not down:
		held = ""
		reason = ""
		moving = false
		speed = 0
		hand.grab.clear()
		_pose()
		return
	if held!="":return
	held = id
	var point: Vector3 = entry_for(id).point
	var eye: Transform3D = game.camera.global_transform
	var depth := clampf((eye.origin-point).dot(eye.basis.z),.35,1.4)
	# Side-on at the track the trigger passes within 35 cm of the eye.
	# Keep a full arm of swing even when re-grabbing halfway.
	if HANDLES[id][4]=="bridge":depth = maxf(depth,1.2)
	hand.grab = {"distance":depth,"offset":point-eye.origin+eye.basis.z*depth}
	start = hand.hand()
	initial = state[HANDLES[id][4]]
	_pose()

func physics(delta: float) -> void:
	if held=="" or game.paused:return
	if game.camera.global_position.distance_to(entry_for(held).point)>game.REACH+RigControls.SLIP:
		game.desktop_input.release_control()
		return
	if grip!=0:_push(delta)
	else:
		reason = ""
		_drive(delta)

func _push(delta: float) -> void:
	var walk := _walk_keys(delta)
	if grip==0:return
	if walk.x!=0:reason = ""
	_step_in(delta)
	if _strain(global_transform,game.player.global_position).y>ARM:
		reason = "Stand behind bar"
		return
	_accelerate(walk.x,HEAVIEST,delta)
	var goal := clampf(state.away+speed*delta,0,2.3)
	moving = goal!=state.away
	if not moving and walk.x!=0:
		speed = 0
		reason = "At stop"
	while state.away!=goal:
		var next := move_toward(state.away,goal,.025)
		var to := _at(next)
		if not _clear(global_transform,to,_ignored(),0):
			speed = 0
			moving = false
			reason = "Path blocked"
			return
		state.away = next
		_stand(to)
		game.player.global_position = _feet
		_place_player()
		_pose()
		if next in STOPS.away:
			game.desktop_input.release_control()
			return

func _drive(delta: float) -> void:
	var h: Array = HANDLES[held]
	var key: String = h[4]
	var value: float = state[key]
	var step := RigControls.WEIGHT.medium*delta
	var goal: float
	if key=="head":
		goal = _top() if held=="up" else _bottom()
	else:
		var stroke := (mast.global_basis.inverse()*(hand.hand()-start)).dot(h[5])
		if absf(stroke)<.006:stroke = 0.0
		if key in ["turn","open"]:stroke *= 3.5
		goal = initial+stroke
		# A fresh pull breaks a detent. Finish exactly on the next lock.
		for stop in STOPS[key]:
			if stop>initial:goal = minf(goal,stop)
			elif stop<initial:goal = maxf(goal,stop)
		if key=="bridge":step = .31*delta
		for stop in STOPS[key]:
			if absf(goal-stop)<.015:goal = stop
	var next := move_toward(value,goal,step)
	moving = next!=value
	if not moving:
		if key=="head" or (goal==initial and absf((hand.hand()-start).dot(mast.global_basis*h[5]))>.045):
			reason = "At stop"
		return
	state[key] = next
	_pose()
	var guards := []
	if key=="bridge":guards = track_guards
	elif key=="feed":guards = [beam_guard]
	elif key in side_guards:guards = [side_guards[key]]
	for guard in guards:
		var query := PhysicsShapeQueryParameters3D.new()
		query.shape = guard.shape
		query.transform = guard.global_transform
		query.exclude = _ignored()
		if not get_world_3d().direct_space_state.intersect_shape(query,1).is_empty():
			state[key] = value
			_pose()
			reason = "Path blocked"
			moving = false
			return
	if next==goal and (key=="head" or (next in STOPS[key] and next!=initial)):
		game.desktop_input.release_control()
