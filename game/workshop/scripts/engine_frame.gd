extends WorkshopEquipment
## The thrust frame on the engine cart: what goes on it by hand and still has a way to go once it is set
## in place. A beam slides down its slots under the hand, a dowel is tapped in, a pipe is pushed home on
## its seal, a socket is screwed in, a loom is pressed into its clips one by one. Each stands off its seat along its own way (`moves` in
## tools/author_thrust.py) and stays where the hand leaves it. The chamber's flange screws are the same,
## pushed up as it lands on the pump (`on`, tools/author_chamber.py).
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const NutWind = preload("res://scripts/nut_wind.gd")
const Mallet = preload("res://scripts/mallet.gd")
const LoomClips = preload("res://scripts/loom_clips.gd")
const LABELS := {"wedges":"Tap the wedges through","eyes":"Press in the catch eyes","plate_pin":"Tap in the dowel","fore":"Slide the front beam down","aft":"Slide the rear beam down","dowels":"Tap in the dowels","pipe":"Push the fuel pipe home","socket":"Screw the rear socket in","elbow":"Push the fuel elbow home","loom":"Press the loom into its clips","screws":"Wind the flange screws","near":"Push the barrel half in","far":"Push the barrel half in","pins":"Slide the seam pins down","leads":"Plug the leads in","ring_pins":"Tap in the dowels","studs":"Turn the studs"}
const VERBS := {"slide":"Slide down","tap":"Tap","push":"Push","spin":"Screw in","snap":"Press in"}
## A slide's metres a pixel, and the share of the way from which it drops home.
const SPEED := .0012
const HOME := .985
const TAPS := 3
## How fast a tapped piece goes in and a pushed one follows the hand, metres a second.
const DROP := .12
const PUSH := .05
## Turns between two arrowheads round a spun piece, and the heads' size on a slide and on a small piece.
const APART := .07
## A small piece that turns has its heads round it, so far out and at most so many degrees apart.
const TIP := .034
const STEP := 50.0
const HEAD := {"slide":1.0,"tap":.4,"push":.5,"spin":.5,"snap":.5,"wind":.3}
var engines := {}
var ghost: RigTarget
var arrows: WayArrows
var grip: NutWind
var mallet: Mallet
## The engine the page works on now, and what it asks for.
var guided := ""
var goal := ""

func setup(workshop: Node, cart: Node) -> void:
	game = workshop
	equipment_id = "engine_frame";name = "EngineFrame"
	grip = NutWind.new(game)
	ghost = RigTarget.new(game.runtime)
	ghost.name = "FrameTarget"
	add_child(ghost)
	arrows = WayArrows.new()
	add_child(arrows)
	arrows.setup(game.runtime)
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		if not d.has("engine"):continue
		var on := str(d.engine.get("on",""))
		# Seated until its build is on the engine.
		var seated := 0.0 if on.is_empty() else 1.0
		engines[id] = {"moves":d.engine.moves,"on":on,"joined":on.is_empty(),"waits":d.engine.get("waits",{}),"home":{},"drawn":{},"clips":{},"held":"","slid":"","dirty":false,"made":{}}
		for command in d.engine.moves:
			for sid in d.engine.moves[command].pieces:
				engines[id].home[sid] = seated;engines[id].drawn[sid] = seated
				if d.engine.moves[command].how == "snap":engines[id].clips[sid] = LoomClips.new(d.engine.moves[command].spots)
				game.runtime.mounted_poses[id+"."+sid] = _pose.bind(id,sid)
	# It lies on the cart, beside the frame.
	mallet = Mallet.new()
	cart.plate.add_child(mallet)
	mallet.setup(game,Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(cart.data.mallet)),_face,_struck)

func _command(id: String, sid: String) -> String:
	for command in engines[id].moves:
		if sid in engines[id].moves[command].pieces:return command
	return ""

func _move_of(id: String, sid: String) -> Dictionary:return engines[id].moves[_command(id,sid)]
## Out of its seat; a dowel's way is its own axis.
func _out(id: String, sid: String) -> Vector3:
	var move := _move_of(id,sid)
	if move.has("outs"):return AssemblyRuntime.vec(move.outs[sid])
	return AssemblyRuntime.vec(move.out) if move.has("out") else game.runtime.local_slot_pose(id,sid,false).basis.y.normalized()
func _filled(id: String, sid: String) -> bool:return not str(game.model.assemblies[id].slots[sid]).is_empty()
func _frame(id: String) -> Transform3D:return game.runtime.node(id).global_transform
## The build it is part of now, whose solids take the player's look.
func _root(id: String) -> String:return game.model.top_level(id)
## Whether it is on the engine its pieces go into.
func _on(id: String) -> bool:return engines[id].on.is_empty() or game.model.assemblies[id].parent == engines[id].on

## Off its seat along its way, as far as it still has to go; a spun piece turned back by as much.
func _pose(id: String, sid: String, home := INF) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var move := _move_of(id,sid)
	var out := _out(id,sid)
	if home == INF and engines[id].clips.has(sid):return engines[id].clips[sid].pose(seat,out,float(move.far))
	var left: float = 1.0-(engines[id].drawn[sid] if home == INF else home)
	return Transform3D(Basis(out,left*float(move.get("turns",0.0))*TAU)*seat.basis,seat.origin+out*float(move.far)*left)

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _show(id: String, sid: String) -> void:
	var mesh := _mesh(id,sid)
	if mesh != null:mesh.transform = _pose(id,sid)

func _set_home(id: String, sid: String, value: float, at_once := false) -> void:
	engines[id].home[sid] = value
	if at_once:engines[id].drawn[sid] = value
	if engines[id].clips.has(sid):engines[id].clips[sid].put(value)
	_show(id,sid)

## What `command` still has to send home, and whether all of it is.
func _open(id: String, command: String) -> Array:
	if not engines[id].joined:return []
	return engines[id].moves[command].pieces.filter(func(sid):return _filled(id,sid) and (engines[id].drawn[sid] < 1.0 or grip.held == id+":"+sid or engines[id].slid == sid))
func _done(id: String, command: String) -> bool:
	return engines[id].joined and engines[id].moves[command].pieces.all(func(sid):return _filled(id,sid) and engines[id].drawn[sid] == 1.0 and engines[id].slid != sid)

func _note(id: String) -> void:
	for command in engines[id].moves:
		if _done(id,command):engines[id].made[command] = true

## Where a piece is taken hold of: its grip point, for a round one its side towards the player, for a
## loom clip `k` or the nearest open one.
func _spot(id: String, sid: String, k := -1) -> Vector3:
	var move := _move_of(id,sid)
	var at: Transform3D = _frame(id)*_pose(id,sid)
	if engines[id].clips.has(sid):return at*engines[id].clips[sid].spots[k if k >= 0 else _clip(id,sid)]
	# A dowel's end stands in a pocket whose lip hides its middle from close by: its lower rim shows there.
	var point: Vector3 = at*AssemblyRuntime.vec(move.grips[sid] if move.has("grips") else move.get("grip",[0,0,0]))+Vector3.DOWN*float(move.get("low",0.0))
	if not move.has("rim"):return point
	return point+(game.camera.global_position-point).slide((_frame(id).basis*_out(id,sid)).normalized()).normalized()*float(move.rim)

## The open clip nearest to the player, or the first with none open.
func _clip(id: String, sid: String) -> int:
	var open: Array = engines[id].clips[sid].open()
	var eye: Vector3 = game.camera.global_position
	return open.reduce(func(best,k):return k if _spot(id,sid,k).distance_squared_to(eye) < _spot(id,sid,best).distance_squared_to(eye) else best,open[0]) if not open.is_empty() else 0

func _action(id: String, sid: String, k := -1) -> String:
	var action := "%s:%s:%s"%[_command(id,sid),id,sid]
	return action+":%d"%(k if k >= 0 else _clip(id,sid)) if engines[id].clips.has(sid) else action

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for id in engines:
		for command in engines[id].moves:
			var move: Dictionary = engines[id].moves[command]
			for sid in _open(id,command):
				var piece := _mesh(id,sid)
				if piece == null:continue
				if move.how == "snap":
					for k in engines[id].clips[sid].open():result.append(control_entry(piece,_action(id,sid,k),move.name,.05,{"verb":VERBS.snap,"allowed":[game.assembly_node(id)],"on_build":id,"on_work":true,"point":_spot(id,sid,k)}))
					continue
				var extra := {"verb":move.get("verb",VERBS[move.how]),"allowed":[game.assembly_node(_root(id))],"on_build":_root(id),"on_work":true,"point":_spot(id,sid)}
				if move.how == "slide":extra.merge({"input":"drag","drag_verb":"Down"})
				if move.how == "spin":extra.merge({"input":"spin","drag_target":self})
				if move.how in ["spin","push"] and not piece.has_meta("hold_handler"):EquipmentButton.set_hold_handler(piece,_hold.bind(id,sid))
				result.append(control_entry(piece,_action(id,sid),move.name,float(move.get("near",.05)),extra))
	return result

func action_error(action: String) -> String:
	var id := action.get_slice(":",1);var sid := action.get_slice(":",2)
	if not engines.has(id) or not engines[id].home.has(sid) or not sid in _open(id,_command(id,sid)):return Refusal.FITTED
	if engines[id].clips.has(sid) and engines[id].clips[sid].home[int(action.get_slice(":",3))] == 1.0:return Refusal.FITTED
	# A released rim still has to reach its detent, even when blocked.
	if id.begins_with("booster_bell_"):
		var table: Node = game.equipment.get_equipment("bell_table_2" if id=="booster_bell_2" else "bell_table")
		if table!=null and table.moving:return Refusal.MOVING
	return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

func request(action: String) -> String:
	var error := action_error(action)
	var id := action.get_slice(":",1);var sid := action.get_slice(":",2)
	if error.is_empty() and _move_of(id,sid).how == "tap":
		var on := {"id":id,"sid":sid}
		# Each tap is a strike of its own; the mallet needs no more than are left.
		if roundi(engines[id].home[sid]*TAPS)+mallet.due(on) < TAPS:mallet.tap(on)
	elif error.is_empty() and engines[id].clips.has(sid):
		engines[id].clips[sid].home[int(action.get_slice(":",3))] = 1.0
		engines[id].home[sid] = LoomClips.share(engines[id].clips[sid].home)
		engines[id].dirty = true
	return error

func striking(id: String) -> bool:
	return mallet != null and (mallet.taps.any(func(tap):return tap.id == id) or
		(not mallet.swing.is_empty() and mallet.swing.on.id == id))

func _struck(on: Dictionary) -> void:_set_home(on.id,on.sid,minf((roundf(engines[on.id].home[on.sid]*TAPS)+1.0)/TAPS,1.0))
func _face(on: Dictionary) -> Array:return [_spot(on.id,on.sid),(_frame(on.id).basis*_out(on.id,on.sid)).normalized()]

## The hand pulls it along its way as the mouse goes on the screen.
func drag(action: String, motion: Vector2, reset := false) -> void:
	var id := action.get_slice(":",1);var sid := action.get_slice(":",2)
	if grip.held == id+":"+sid:grip.move(motion);return
	if reset or not action_error(action).is_empty() or _move_of(id,sid).how != "slide":return
	var home: Vector3 = -(_frame(id).basis*_out(id,sid)).normalized()
	var view: Basis = game.camera.global_basis
	slide(id,sid,engines[id].home[sid]+(motion.x*home.dot(view.x)-motion.y*home.dot(view.y))*SPEED/float(_move_of(id,sid).far))

func slide(id: String, sid: String, value: float) -> void:
	engines[id].slid = sid
	_set_home(id,sid,1.0 if value > HOME else maxf(value,0.0),true)
	engines[id].dirty = true

func _dragged(id: String, sid: String) -> bool:
	var held: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	return held.get("controller") == self and held.get("action") == _action(id,sid)

## A piece pushed or screwed in while E is held on it.
func _hold(on: bool, delta: float, id: String, sid: String) -> void:
	var state: Dictionary = engines[id]
	var move := _move_of(id,sid)
	var near: bool = game.camera.global_position.distance_to(_spot(id,sid)) < float(game.REACH)+.2
	if move.how == "push":
		state.held = sid if on and near and (state.held == sid or action_error(_action(id,sid)).is_empty()) and state.home[sid] < 1.0 else ""
		if state.held == sid:
			var advance := float(move.get("speed",PUSH))/float(move.far)*delta
			if move.get("sweep",false):
				# One hold winds the hanging screws together. Each retains its own depth on release.
				for other in _open(id,_command(id,sid)):_set_home(id,other,minf(1.0,state.home[other]+advance),true)
			else:_set_home(id,sid,minf(1.0,state.home[sid]+advance),true)
			state.dirty = true
		return
	var key := id+":"+sid
	if not on:
		if grip.held == key:grip.let_go()
		return
	if grip.held.is_empty():
		if not action_error(_action(id,sid)).is_empty():return
		grip.take(key)
	if grip.held != key or grip.spent:return
	if not near:grip.finish();return
	var turned: float = grip.turns(delta,(_frame(id)*_pose(id,sid)).origin)
	if turned == 0.0:return
	_set_home(id,sid,clampf(state.home[sid]+turned/float(move.turns),0.0,1.0),true)
	if state.home[sid] == 1.0:grip.finish()

func physics(delta: float) -> void:
	if game.paused:return
	mallet.step(delta)
	for id in engines:
		var state: Dictionary = engines[id]
		if state.joined != _on(id):_join(id)
		if not state.slid.is_empty() and not _dragged(id,state.slid):state.slid = ""
		for sid in state.home:
			# Each clip by itself: the shares of a nearly closed one can round to the same number.
			if state.drawn[sid] >= state.home[sid] and (not state.clips.has(sid) or state.clips[sid].drawn == state.clips[sid].home):continue
			if state.clips.has(sid):
				var clips: LoomClips = state.clips[sid]
				for k in clips.home.size():clips.drawn[k] = move_toward(clips.drawn[k],clips.home[k],DROP/float(_move_of(id,sid).far)*delta)
				state.drawn[sid] = LoomClips.share(clips.drawn)
				_show(id,sid)
				continue
			state.drawn[sid] = move_toward(state.drawn[sid],state.home[sid],DROP/float(_move_of(id,sid).far)*delta)
			_show(id,sid)
			if state.drawn[sid] == state.home[sid] and _move_of(id,sid).get("refresh_contact",false):state.dirty = true
		_note(id)
		if state.dirty and state.slid.is_empty() and state.held.is_empty():
			state.dirty = false
			game.refresh_assembly_collision(id)
	# The player goes round the work.
	if not guided.is_empty():_target()

## Its build has landed on the engine, which pushes its pieces off their seats, or is off it again.
func _join(id: String) -> void:
	engines[id].joined = _on(id)
	engines[id].made = {}
	for sid in engines[id].home:_set_home(id,sid,0.0 if engines[id].joined else 1.0,true)
	engines[id].dirty = true

## The build `command` is worked on: the engine itself, or what hangs on it.
func _build_of(engine: String, command: String) -> String:
	if not engines.has(engine) or engines[engine].moves.has(command):return engine
	for id in engines:
		if engines[id].on == engine and engines[id].moves.has(command):return id
	return engine

## What `command` on the engine still needs, its next piece lit; "" once all of it is home.
func undone(engine: String, command: String) -> String:
	var id := _build_of(engine,command)
	if _done(id,command):return ""
	var next := _next(id,command)
	return ask(_action(id,next),LABELS[command]) if not next.is_empty() else Refusal.use("crane")

## What waits for a piece that isn't home yet says so.
func placement_error(owner: String, sid: String) -> String:
	if not engines.has(owner):return ""
	var first: String = engines[owner].waits.get(sid,"")
	var error := undone(owner,first) if not first.is_empty() else ""
	if not error.is_empty():return error
	for before in game.model.slot_definition(owner,sid).get("requires",[]):
		if engines[owner].home.has(before) and _filled(owner,before) and engines[owner].drawn[before] < 1.0:return ask(_action(owner,before),LABELS[_command(owner,before)])
	return ""

func supplied(id: String, sid: String) -> void:
	if engines.has(id) and engines[id].home.has(sid):
		_set_home(id,sid,1.0,true)
		_note(id)

## The work of `command` as the hand leaves it, for the walks.
func work(id: String, command: String) -> void:
	id = _build_of(id,command)
	engines[id].joined = _on(id)
	for sid in engines[id].moves[command].pieces:_set_home(id,sid,1.0,true)
	_note(id)

# ------------------------------------------------------------------ manual
func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:
	var done := []
	for id in engines:
		for command in engines[id].made:done.append(id+"/"+command)
	return {"done":",".join(done)}
func manual_proves(condition: Dictionary) -> bool:
	var command := str(condition.get("turned",""))
	var id := _build_of(str(condition.get("owner","")),command)
	return engines.has(id) and engines[id].made.has(command)

func manual_count(objective: Dictionary) -> Vector2i:
	var id := _build_of(objective.completed_by.owner,objective.command)
	var pieces: Array = engines[id].moves[objective.command].pieces
	if engines[id].clips.has(pieces[0]):
		var clips: LoomClips = engines[id].clips[pieces[0]]
		return Vector2i(clips.spots.size()-clips.open().size(),clips.spots.size())
	if pieces.size() == 1:return super(objective)
	return Vector2i(pieces.filter(func(sid):return engines[id].drawn[sid] == 1.0).size(),pieces.size())

func _tracked() -> String:return str(game.manual_progress.tracked().get("owner",""))
func _manual_refusal(_objective: Dictionary) -> String:return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

## The one begun, else the nearest.
func _next(id: String, command: String) -> String:
	var open := _open(id,command)
	var eye: Vector3 = game.camera.global_position
	open.sort_custom(func(a,b):
		var begun := [a,b].map(func(sid):return engines[id].home[sid] > 0.0 or mallet.due({"id":id,"sid":sid}) > 0)
		return begun[0] if begun[0] != begun[1] else _spot(id,a).distance_squared_to(eye) < _spot(id,b).distance_squared_to(eye))
	return "" if open.is_empty() else open[0]

func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	var id := _build_of(_tracked(),objective.command)
	if not engines.has(id) or not _manual_refusal(objective).is_empty():return []
	var sid := _next(id,objective.command)
	return controls().filter(func(entry):return entry.action == _action(id,sid)) if not sid.is_empty() else ([] as Array[Dictionary])

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	guided = _tracked() if guide is Object and guide.get("machine") == self and engines.has(_tracked()) else ""
	goal = "" if guided.is_empty() else str(guide.objective.command)
	guided = _build_of(guided,goal)
	_target()

## The next piece home, green once it is there, and the way to it.
func _target() -> void:
	var sid := "" if guided.is_empty() else _next(guided,goal)
	if sid.is_empty():
		ghost.clear();arrows.clear();return
	var state: Dictionary = engines[guided]
	var move := _move_of(guided,sid)
	var frame := _frame(guided)
	ghost.show_parts([{"node":_mesh(guided,sid),"pose":frame*_pose(guided,sid,1.0)}],guided+"/"+sid)
	RigTarget.show_ready(ghost.material,state.home[sid] == 1.0)
	if state.home[sid] == 1.0 or state.slid == sid or state.held == sid or grip.held == guided+":"+sid:arrows.clear();return
	var at: Transform3D = frame*_pose(guided,sid)
	var eye: Vector3 = game.camera.global_position
	var spot: Vector3 = at.affine_inverse()*_spot(guided,sid)
	if move.how == "spin" and float(move.rim) > TIP:
		arrows.along([-2,-1,0,1].map(func(step):return frame*_pose(guided,sid,state.home[sid]+step*APART/float(move.turns))*spot),eye,HEAD.spin)
		return
	# Down to its place, or for a small piece the way to it.
	var out: Vector3 = (frame.basis*_out(guided,sid)).normalized()
	var from: Vector3 = at*spot
	if move.has("turns"):
		var side: Vector3 = (eye-from).slide(out).normalized()*TIP
		var apart := deg_to_rad(minf(STEP,120.0*float(move.turns)))
		arrows.along([-1.5,-.5,.5,1.5].map(func(step):return from+side.rotated(-out,apart*step)),eye,HEAD.wind)
		return
	if move.how == "slide":arrows.along([0.0,.35,.7,1.0].map(func(share):return frame*_pose(guided,sid,lerpf(state.home[sid],1.0,share))*spot),eye,HEAD.slide)
	else:arrows.along([.12,.08,.04].map(func(far):return from+out*far),eye,HEAD[move.how])

# ------------------------------------------------------------------ save
func capture() -> Dictionary:
	var saved := {}
	for id in engines:
		# Just landed, before its first tick there.
		if engines[id].joined != _on(id):_join(id)
		saved[id] = {}
		for sid in engines[id].home:
			if _filled(id,sid):saved[id][sid] = engines[id].clips[sid].home.duplicate() if engines[id].clips.has(sid) else engines[id].home[sid]
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid thrust frame state."]
	if not data is Dictionary or data.size() != engines.size():return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	for id in engines:
		if not data.get(id) is Dictionary:return bad
		for sid in engines[id].home:
			if data[id].has(sid) == str(model.assemblies[id].slots[sid]).is_empty():return bad
		for sid in data[id]:
			if not engines[id].home.has(sid):return bad
			if engines[id].clips.has(sid):
				if not data[id][sid] is Array or data[id][sid].size() != engines[id].clips[sid].spots.size() or not data[id][sid].all(func(pressed):return pressed is float and pressed in [0.0,1.0]):return bad
			elif not data[id][sid] is float or not is_finite(data[id][sid]) or data[id][sid] < 0.0 or data[id][sid] > 1.0:return bad
	return []

func apply(data: Dictionary) -> void:
	mallet.taps.clear();mallet.swing = {}
	for id in engines:
		engines[id].joined = _on(id)
		engines[id].slid = "";engines[id].held = ""
		for sid in engines[id].home:
			if not engines[id].clips.has(sid) or not data[id].has(sid):_set_home(id,sid,float(data[id].get(sid,0.0 if engines[id].joined else 1.0)),true);continue
			var clips: LoomClips = engines[id].clips[sid]
			clips.home = data[id][sid].duplicate();clips.drawn = clips.home.duplicate()
			engines[id].home[sid] = LoomClips.share(clips.home);engines[id].drawn[sid] = engines[id].home[sid]
			_show(id,sid)
		engines[id].made = {}
		_note(id)
