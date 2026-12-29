extends WorkshopEquipment
## The latch of a cockpit mount, tried on its workbench stand before the mount goes to the chest
## (tools/chest_mounts.py). The yellow ring draws the slide out, the slide's slots draw both jaws
## apart and a ball holds them open. Pushed in, the springs shut them. The test stud, which stands
## beside the mount, has the mushroom head the cockpit has: pressed in it is caught, the whole mount
## comes up with it, and only the ring lets it go again. A finished mount stands there too, to swap
## a bare base for.
const RigTarget = preload("res://scripts/rig_target.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const LABELS = {"pull":"Pull the yellow ring","push":"Push the yellow ring in","test":"Press in the test stud and lift the mount",
	"free":"Pull the yellow ring","shut":"Push the yellow ring in"}
## A manual command -> what the hand does for it.
const HANDS = {"pull":["pull"],"push":["push"],"test":["press","lift"],"free":["pull"],"shut":["push"]}
const NAMES = {"swap":"Finished mount","pull":"Pull ring","push":"Pull ring","press":"Test stud","lift":"Test stud"}
const UNPULLED = "Pull the ring"
const UNPUSHED = "Push the ring in"
const UNFINISHED = "Finish the mount"
const UNLIFTED = "Lift the mount"
## Metres: the ring's way out, and where on it the jaws let the stud go and the ball lets the slide go.
const OUT := .014
const FREE_AT := .72
const LET_GO := .7
const SPRING := .026
## The stud's head is home this far over the mount base's middle, and waits this far over that.
const SEAT := .055
const OVER := .09
const LIFT := .05
## Pixels of the mouse for the whole way of the ring, the stud and the lift.
const PIXELS = {"ring":70.0,"stud":190.0,"lift":110.0}
const SOCKET := Vector3(.17,.05,.05)
const SHOWN := Vector3(-.16,.065,.03)
## The ring's 14 mm hardly show from in front of the bench: arrowheads before it show which way it goes,
## so far out from its seat, so far apart and so large.
const HEADS := {"from":.055,"apart":.022,"count":3,"size":.42}
const FACING := Basis(Vector3(0,0,1),Vector3(0,1,0),Vector3(-1,0,0))
var mounts := {}
var pieces := {}
var stand := ""
var ghost: RigTarget
## The arrowheads by themselves: bright, where the ghost is a faint shape.
var arrows: RigTarget
var guided := ""
var goal := ""
var _shape := ""
var socket: Node3D
var stud: MeshInstance3D
var copy: MeshInstance3D
var head: MeshInstance3D
var _bench := Vector3.ZERO

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "mount_latch"
	ghost = RigTarget.new(game.runtime)
	ghost.name = "LatchTarget"
	add_child(ghost)
	arrows = RigTarget.new(game.runtime)
	arrows.name = "RingArrows"
	arrows.material.set_shader_parameter("dim_alpha",.95)
	arrows.material.render_priority = 11
	add_child(arrows)
	head = WayArrows.arrowhead()
	add_child(head)
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		if not d.has("latch"):continue
		pieces = d.latch.seats
		stand = d.only_station
		mounts[id] = {"made":{},"open":false,"caught":false,"pull":0.0,"cam":0.0,"free":1.0,"over":0.0,"high":OVER,"lift":0.0,"hand":"","spent":false,"top":false}
		for sid in d.latch.moving:game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)
	if not stand.is_empty():_furnish()

## The stud in its socket and the finished mount, on the pad of the mounts' own stand.
func _furnish() -> void:
	for bench in preload("res://scripts/workshop_world.gd").benches():
		for spec in bench.stations:
			if spec.id == stand:_bench = Vector3(spec.x,bench.top,spec.z)
	socket = Node3D.new()
	socket.name = "TestStud"
	socket.position = _bench+SOCKET
	add_child(socket)
	RigKit.add(socket,"test_stud","Socket")
	stud = RigKit.add(socket,"test_stud","Stud")
	copy = MeshInstance3D.new()
	copy.name = "FinishedMount"
	copy.transform = Transform3D(FACING,_bench+SHOWN)
	add_child(copy)
	socket.visible = false
	copy.visible = false

# ------------------------------------------------------------------ the mount
func _filled(id: String, seat: String) -> bool:
	return pieces[seat].all(func(sid):return not str(game.model.assemblies[id].slots[sid]).is_empty())

func _station(id: String) -> bool:return game.model.assemblies[id].location == "station:"+stand

## The mount on the stand, or "".
func _here() -> String:
	for id in mounts:
		if _station(id):return id
	return ""

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

## How far out the slide is: open before the end cap presses the springs, drawn by the ring, or
## pushed by the stud's head as it goes past the jaws.
func _out(id: String) -> float:
	var state: Dictionary = mounts[id]
	return maxf(state.free,maxf(state.pull,state.cam))

func _pose(id: String, sid: String, out: float = -1.0) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var free: float = mounts[id].free if out < 0.0 else 0.0
	var far := OUT*(_out(id) if out < 0.0 else out)
	if sid in pieces.cap:return seat.translated(Vector3.RIGHT*OUT*free)
	if sid in pieces.springs:
		# Between the slide and the cap, which keeps the spring's outer end still.
		var squeeze := Basis.from_scale(Vector3(1.0-(far-OUT*free)/SPRING,1,1))
		var end := seat.origin.x+SPRING/2
		return Transform3D(squeeze*seat.basis,Vector3(end+OUT*free-SPRING/2*squeeze.x.x,seat.origin.y,seat.origin.z))
	if sid in pieces.jaws or sid in pieces.jaw_pins:return seat.translated(Vector3.BACK*signf(seat.origin.z)*far/2)
	return seat.translated(Vector3.RIGHT*far)

func _show(id: String) -> void:
	for sid in game.runtime.definition(id).latch.moving:
		var piece := _mesh(id,sid)
		if piece != null:piece.transform = _pose(id,sid)
	if _station(id):game.runtime.node(id).transform = _held_at(id)

func _held_at(id: String) -> Transform3D:return game.station_hold(id).translated_local(Vector3.UP*LIFT*mounts[id].lift)

## Half a jaw's way for the head `high` over its seat (mounts.py latch()), as a share of the ring's.
static func _pushed(high: float) -> float:
	return 0.0 if high <= .0006 or high >= .0195 else 2*minf(.005,maxf(0.0,.018-high))/OUT

## The stud where it stands, in the hand over the mount, or down in it.
func _stud_pose(id: String) -> Transform3D:
	var rest := Transform3D(FACING,socket.global_position+Vector3.UP*.004)
	if id.is_empty() or mounts[id].over == 0.0:return rest
	var state: Dictionary = mounts[id]
	var way := smoothstep(0.0,1.0,state.over)
	var there: Transform3D = game.runtime.node(id).global_transform*Transform3D(Basis.IDENTITY,Vector3.UP*(SEAT+state.high))
	return rest.interpolate_with(there,way).translated(Vector3.UP*.06*sin(PI*way))

func _tried(id: String) -> bool:return mounts[id].made.has("shut")

# ------------------------------------------------------------------ the hand
func _can(id: String, hand: String) -> bool:
	if not mounts.has(id) or not _station(id):return false
	var state: Dictionary = mounts[id]
	match hand:
		"swap":return game.model.bare_piece(id) and mounts.keys().any(func(other):return other != id and _tried(other) and game.model.milestone(other,"ready"))
		"pull":return _filled(id,"ring_pin") and not state.open and (not state.made.has("pull") or state.caught and state.made.has("test"))
		"push":return state.open
		"press":return _filled(id,"cone_screws") and state.made.has("push") and not state.open and not state.caught and not state.made.has("test")
		"lift":return state.caught and not state.made.has("test")
	return false

## The ring once the stud is caught: let go now, the stud would never have been tried. It stays a
## control and says what comes first.
func _waits(id: String, hand: String) -> bool:
	return hand == "pull" and mounts.has(id) and mounts[id].caught and not mounts[id].made.has("test")

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var id := _here()
	if id.is_empty():return result
	for hand in ["swap","pull","push","press","lift"]:
		if not _can(id,hand) and not _waits(id,hand):continue
		var node: MeshInstance3D = copy if hand == "swap" else stud if hand in ["press","lift"] else _mesh(id,pieces.ring[0])
		if node == null:continue
		var extra := {"allowed":[game.assembly_node(id)]}
		match hand:
			"swap":extra.merge({"verb":"Swap","outline":true,"point":copy.global_transform*copy.mesh.get_aabb().get_center()})
			"pull","push":extra.merge({"input":"drag","on_build":id,"on_work":true,"point":node.global_transform*Vector3(.026,0,0)})
			_:extra.merge({"input":"drag","point":node.global_transform*Vector3(0,.108,0)})
		result.append(control_entry(node,hand+":"+id,NAMES[hand],.05,extra))
	return result

func action_error(action: String) -> String:
	var hand := action.get_slice(":",0)
	var id := action.get_slice(":",1)
	if not mounts.has(id):return super(action)
	if _can(id,hand):return FinishedCopy.new(game).shortage(id) if hand == "swap" else ""
	return ask("lift:"+id,UNLIFTED) if _waits(id,hand) else ask("next",UNFINISHED)

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("swap:"):
		var id := action.get_slice(":",1)
		error = FinishedCopy.new(game).complete(id)
		if error.is_empty():_finish(id)
	return error

func drag(action: String, motion: Vector2, reset := false) -> void:
	var hand := action.get_slice(":",0)
	var id := action.get_slice(":",1)
	if reset or not mounts.has(id) or not _station(id):return
	var state: Dictionary = mounts[id]
	if state.spent or not (_can(id,hand) or state.hand == hand):return
	state.hand = hand
	var frame: Basis = game.runtime.node(id).global_basis
	if hand in ["pull","push"]:
		_pull(id,_along(frame.x,motion)/PIXELS.ring)
	elif state.over == 1.0:_press(id,_along(frame.y,motion))
	_show(id)
	_colour()

## The pixels of `motion` that go along `axis` as the player sees it; seen end on, down pulls.
func _along(axis: Vector3, motion: Vector2) -> float:
	var view: Basis = game.camera.global_basis
	var toward := Vector2(axis.dot(view.x),-axis.dot(view.y))
	return motion.dot(toward.normalized()) if toward.length() > .2 else motion.y

func _pull(id: String, by: float) -> void:
	var state: Dictionary = mounts[id]
	state.pull = clampf(state.pull+by,0.0,1.0)
	if state.pull >= .98:
		state.pull = 1.0
		state.open = true
		state.top = true
	elif state.open and state.pull < LET_GO:
		# Past the ball the springs take it in, whatever the hand does.
		state.open = false
		state.spent = true
	if state.caught and state.pull >= FREE_AT:state.caught = false

func _press(id: String, up: float) -> void:
	var state: Dictionary = mounts[id]
	if state.caught:
		state.lift = clampf(state.lift+up/PIXELS.lift,0.0,1.0)
		state.top = state.lift == 1.0
		return
	state.high = clampf(state.high+up*OVER/PIXELS.stud,0.0,OVER)
	state.cam = maxf(state.cam,_pushed(state.high))
	if state.high <= .0006:
		state.high = 0.0
		state.caught = true

## What the player's hand has hold of on the mount, "" for nothing.
func _grip(id: String) -> String:
	var held: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	var action := str(held.get("action",""))
	return action.get_slice(":",0) if held.get("controller") == self and action.ends_with(":"+id) else ""

func physics(delta: float) -> void:
	if game.paused or stand.is_empty():return
	var id := _here()
	_present(id)
	if not id.is_empty():
		var state: Dictionary = mounts[id]
		var before := [state.pull,state.cam,state.free,state.lift]
		var grip := _grip(id)
		if state.hand.is_empty() and _can(id,grip):state.hand = grip
		elif not state.hand.is_empty() and grip != state.hand:_release(id)
		var in_hand: bool = state.hand in ["press","lift"]
		if not state.open and (state.hand.is_empty() or state.spent):state.pull = maxf(0.0,state.pull-delta*9)
		if _filled(id,"cap"):state.free = maxf(0.0,state.free-delta*4)
		else:state.free = 1.0
		state.cam = maxf(_pushed(state.high) if in_hand and not state.caught else 0.0,state.cam-delta*9)
		if not in_hand:state.lift = maxf(0.0,state.lift-delta*6)
		if in_hand or state.caught:state.over = minf(1.0,state.over+delta*5)
		elif state.high < OVER:state.high = minf(OVER,state.high+delta*.5)
		else:state.over = maxf(0.0,state.over-delta*4)
		if before != [state.pull,state.cam,state.free,state.lift]:_show(id)
		_settle(id)
	stud.global_transform = _stud_pose(id)
	_follow()

func _release(id: String) -> void:
	var state: Dictionary = mounts[id]
	state.made = _let_go(id)
	state.hand = ""
	state.spent = false
	state.top = false

## What is tried once the hand lets go here; a save made with the hand still on it keeps this.
func _let_go(id: String) -> Dictionary:
	var state: Dictionary = mounts[id]
	var made: Dictionary = state.made.duplicate()
	if state.hand in ["pull","push"]:
		if state.open or state.top:made.pull = true
		if made.has("test") and not state.caught:made.free = true
	elif state.top:made.test = true
	return made

## Shut again by itself, or by the hand that let go.
func _settle(id: String) -> void:
	var state: Dictionary = mounts[id]
	if state.pull > 0.0 or state.open or not state.hand.is_empty():return
	if state.made.has("pull"):state.made.push = true
	if state.made.has("free"):state.made.shut = true

## The stud and the finished mount stand by while a mount is on the stand.
func _present(id: String) -> void:
	socket.visible = not id.is_empty()
	var offered := not id.is_empty() and _can(id,"swap")
	if offered and copy.mesh == null:
		copy.mesh = FinishedCopy.new(game).look(id)
		copy.material_overlay = Marker.glow_material()
	copy.visible = offered

## A trial as the hand leaves it: supplied work (build_stages.gd) and the cue walk, never play.
func work(id: String, command: String) -> void:
	var state: Dictionary = mounts[id]
	state.open = command in ["pull","free"]
	state.pull = 1.0 if state.open else 0.0
	state.caught = command == "test"
	state.over = 1.0 if state.caught else 0.0
	state.high = 0.0 if state.caught else OVER
	state.made[command] = true
	_show(id)

func _finish(id: String) -> void:
	mounts[id].merge({"made":{"pull":true,"push":true,"test":true,"free":true,"shut":true},"open":false,"caught":false,"pull":0.0,"cam":0.0,"free":0.0,"over":0.0,"high":OVER,"lift":0.0,"hand":"","spent":false,"top":false},true)
	_show(id)

# ------------------------------------------------------------------ rules
func placement_error(id: String, sid: String) -> String:
	if not mounts.has(id) or not (sid in pieces.cone or sid in pieces.cone_screws) or not _filled(id,"ring_pin"):return ""
	var made: Dictionary = mounts[id].made
	if not made.has("pull"):return ask("pull:"+id,UNPULLED)
	return "" if made.has("push") else ask("push:"+id,UNPUSHED)

func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	return ask("next",UNFINISHED) if mounts.has(id) and _station(id) and not game.model.assemblies[id].history.is_empty() and not _tried(id) else ""

## The work still to do on the mount, whatever refuses until it is done.
func way_controls(way: Array) -> Array[Dictionary]:
	return controls().filter(func(entry):return not entry.action.begins_with("swap:") and _can(entry.action.get_slice(":",1),entry.action.get_slice(":",0)) and (way.has("next") or way.has(entry.action)))

func supplied(id: String, sid: String) -> void:
	if mounts.has(id):
		var state: Dictionary = mounts[id]
		if sid in pieces.cap:state.free = 0.0
		if sid in pieces.cone:state.made.merge({"pull":true,"push":true})
		_show(id)

# ------------------------------------------------------------------ manual
func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

func manual_state() -> Dictionary:
	var done: Array = []
	for id in mounts:
		for step in mounts[id].made:done.append(id+"/"+step)
	return {"done":",".join(done)}

func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	return mounts.has(id) and mounts[id].made.has(str(condition.get("turned","")))

## The finished mount is lit, and arrowed to, while its page's first piece isn't in hand: then that piece's place is.
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := str(game.manual_progress.tracked().get("owner",""))
	if objective.op == "fit":
		var carried: Array = game.model.pockets+[str(game.model.items.get(game.model.held_item(),{}).get("kind",""))]
		if not _can(id,"swap") or objective.slots.any(func(sid):return game.model.slot_definition(id,sid).accepts in carried) or not action_error("swap:"+id).is_empty():return []
		var offered := controls().filter(func(entry):return entry.action == "swap:"+id)
		for entry in offered:entry.leads = true
		return offered
	return controls().filter(func(entry):return entry.action.get_slice(":",0) in HANDS[objective.command] and entry.action.ends_with(":"+id))

func refresh_ghost() -> void:
	guided = ""
	_shape = ""
	var guide = game.get("manual_control_guidance")
	if not guide is Object or guide.get("machine") != self:_hide();return
	var id := str(game.manual_progress.tracked().get("owner",""))
	# The Swap the first page offers is lit by itself.
	if not mounts.has(id) or not _station(id) or guide.objective.op != "operate":_hide();return
	guided = id
	goal = guide.objective.command
	_follow()

## The ring, the stud or the whole mount where the hand is to bring it.
func _follow() -> void:
	if guided.is_empty():return
	if not _station(guided):_hide();return
	var state: Dictionary = mounts[guided]
	var shape: String = "lift" if goal == "test" and state.caught else goal
	if not HANDS[goal].any(func(hand):return _can(guided,hand) or state.hand == hand):
		_hide()
		_shape = ""
		return
	if shape != _shape or not ghost.visible:
		_shape = shape
		var parts := []
		if shape == "test":parts.append({"node":stud,"pose":Transform3D(Basis.IDENTITY,Vector3.UP*SEAT)})
		elif shape == "lift":parts.append({"node":game.runtime.node(guided),"pose":Transform3D(Basis.IDENTITY,Vector3.UP*LIFT)})
		else:
			for seat in ["slide","flag","ring"]:
				var piece := _mesh(guided,pieces[seat][0])
				if piece != null:parts.append({"node":piece,"pose":_pose(guided,pieces[seat][0],1.0 if shape in ["pull","free"] else 0.0)})
		ghost.show_parts(parts,guided+"/"+shape)
		if shape in ["test","lift"]:arrows.clear()
		else:arrows.show_parts(_heads(shape in ["pull","free"]),guided+"/"+shape)
	_colour()
	ghost.global_transform = game.stations[stand].global_transform*game.station_hold(guided)
	arrows.global_transform = ghost.global_transform

func _hide() -> void:
	ghost.clear()
	arrows.clear()

## In front of the ring, one after the other, along the way it is pulled or pushed.
func _heads(outward: bool) -> Array:
	var seat: Vector3 = game.runtime.local_slot_pose(guided,pieces.ring[0],false).origin
	var way := Basis.from_scale(Vector3.ONE*HEADS.size) if outward else Basis(Vector3.UP,PI)*Basis.from_scale(Vector3.ONE*HEADS.size)
	return range(HEADS.count).map(func(i):return {"node":head,"pose":Transform3D(way,seat+Vector3.RIGHT*(HEADS.from+HEADS.apart*i))})

## Green as soon as letting go will do.
func _colour() -> void:
	if guided.is_empty():return
	var state: Dictionary = mounts[guided]
	for target in [ghost,arrows]:RigTarget.show_ready(target.material,state.lift == 1.0 if goal == "test" else state.open if goal == "pull" else not state.caught if goal == "free" else not state.open)
	arrows.material.set_shader_parameter("bright_alpha",1.0)

# ------------------------------------------------------------------ save
func capture() -> Dictionary:
	var saved := {}
	for id in mounts:saved[id] = {"made":_let_go(id),"open":mounts[id].open,"caught":mounts[id].caught}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid cockpit mount state."]
	if not data is Dictionary or data.size() != mounts.size():return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	for id in mounts:
		var saved: Variant = data.get(id)
		if not saved is Dictionary or not saved.get("made") is Dictionary or not saved.get("open") is bool or not saved.get("caught") is bool:return bad
		var slots: Dictionary = model.assemblies[id].slots
		var on := func(seat):return pieces[seat].all(func(sid):return not str(slots[sid]).is_empty())
		for step in saved.made:
			if not LABELS.has(step) or saved.made[step] != true:return bad
		# Each trial comes after the one before it.
		var steps: Array = LABELS.keys()
		for i in range(1,steps.size()):
			if saved.made.has(steps[i]) and not saved.made.has(steps[i-1]):return bad
		if (saved.open or not saved.made.is_empty()) and not on.call("ring_pin"):return bad
		if (saved.caught or saved.made.has("test")) and not (on.call("cone_screws") and saved.made.has("push")):return bad
		if saved.open and saved.caught or on.call("cone") and not saved.made.has("push"):return bad
		if model.assemblies[id].location != "station:"+stand and (saved.open or saved.caught or not saved.made.is_empty() and not saved.made.has("shut")):return bad
	return []

func apply(data: Dictionary) -> void:
	for id in mounts:
		var saved: Dictionary = data[id]
		var made: Dictionary = saved.made.duplicate()
		# Saved in mid-pull before 30 December, what the ring had done was left out, and no control was left.
		if saved.open:made.pull = true
		if made.has("test") and not saved.caught:made.free = true
		mounts[id].merge({"made":made,"open":saved.open,"caught":saved.caught,"pull":1.0 if saved.open else 0.0,"cam":0.0,"free":0.0 if _filled(id,"cap") else 1.0,
			"over":1.0 if saved.caught else 0.0,"high":0.0 if saved.caught else OVER,"lift":0.0,"hand":"","spent":false,"top":false},true)
		_show(id)
