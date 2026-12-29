extends WorkshopEquipment
## The two combustion chambers on the low bed. Each piece goes on the chamber whose place is lit, the
## second chamber may be swapped for a finished one, and the cooling jacket is turned home by hand
## under the fuel ring's teeth. A jacket or a liner stands upside down on the bed for its seals, and
## the air swirler is put together there; two crossover pipes stand beside it for theirs. The air
## casing's band closes as its two screws go in.
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const Masks = preload("res://scripts/render_masks.gd")
const RigTarget = preload("res://scripts/rig_target.gd")
const NutWind = preload("res://scripts/nut_wind.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
const FIRST := "booster_chamber_1"
const SECOND := "booster_chamber_2"
const LABELS = {"turn":"Turn the cooling jacket","drive":"Tap in the guide vanes","tighten":"Tighten the union nuts"}
const UNTURNED := "Turn the cooling jacket"
## The flare's neck flange, where the finished copy is offered, and the jacket's top rim, where it is
## gripped: radius and top, each in its own frame.
const NECK := Vector2(.27,.295)
const RIM := Vector2(.305,.115)
## The flare's wide end, where a chamber already built is swapped.
const LIP := Vector2(.478,-.27)
## How far down from its top the neck reaches, and how far off the flare is still looked at.
const NECK_HEIGHT := .06
const LOOK := 4.0
## The jacket goes in this far (radians) short of home, its lugs between the teeth.
const TRAVEL := PI/6
## Arrowheads outside its rim show the way round and how far is left: a turn of a round part shows nothing.
const HEADS := 3
const HEAD_AT := Vector2(.36,.14)
## Where what goes in whole is made ready: the second wedge ring's place on the bed's deck, its middle
## half the jacket's height up. The liner is as high.
const REST := "chamber_bed_rest"
const REST_AT := Vector3(1.82,.4335,2.05)
const WEDGE := "BP-156__002"
## The crossover pipes' two places, on the bed's north edge clear of all that lies or stands there. The
## main valve's body stands on one of them after the pipes.
const PIPE_RESTS := {"chamber_bed_pipe_1":Vector3(2.28,.4118,1.64),"chamber_bed_pipe_2":Vector3(2.50,.4118,1.64)}
const PIPE_KINDS := ["booster_crossover","booster_valve"]
## How far each half of the casing's band stands off for every screw it still wants, and how fast it closes.
const BAND_GAP := .004
const BAND_SPEED := .016
## A guide vane stands this far out of its holes when it is set in, and goes down by a third at each tap.
const PROUD := .015
const TAPS := 3
const DROP_SPEED := .12
## The mallet as it hangs in its clip on the bed's south side (chamber_storage.py), and its grip, which it swings about.
const MALLET_HOME := Transform3D(Basis(Vector3(0,0,-1),Vector3(1,0,0),Vector3(0,-1,0)),Vector3(2.015,.344,2.662))
const MALLET_GRIP := Vector3(0,.055,.21025)
## Seconds: it comes over the vane, strikes, bounces off, waits for another tap and goes back.
const FETCH := .10
const STRIKE := .22
const BOUNCE := .36
const WAIT := 1.1
const BACK := 1.5
const LIFT := .95
## A union nut waits this far out, this many turns loose.
const LOOSE := .007
const TURNS := 2.0
## Where a vane is tapped over its seat, and how far from its middle a nut is held.
const VANE_TOP := .025
const NUT_SIDE := .036
var chambers := {}
var ghost: RigTarget
var head: MeshInstance3D
var guided := ""
var grip: RefCounted
var mallet: MeshInstance3D
## The strike under way, {"vane","t","from"}, and the vanes still to be struck after it, one entry for each tap.
var swing := {}
var taps := []

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "chamber_build"
	grip = NutWind.new(game)
	mallet = RigKit.add(self,"mallet","Mallet",MALLET_HOME)
	ghost = RigTarget.new(game.runtime)
	ghost.name = "JacketTarget"
	# Solid, and over the amber of the jacket itself.
	ghost.material.set_shader_parameter("dim_alpha",.95)
	ghost.material.render_priority = 11
	add_child(ghost)
	head = arrowhead()
	add_child(head)
	for id in [FIRST,SECOND]:
		if not game.model.assemblies.has(id) or not game.runtime.definition(id).has("chamber"):continue
		chambers[id] = {"spec":game.runtime.definition(id).chamber,"turn":0.0,"made":{},"drag":false,"dirty":false,"from":0.0,"gap":2.0*BAND_GAP,"home":{},"drawn":{},"next":""}
		game.runtime.mounted_poses[id+"."+chambers[id].spec.jacket] = _pose.bind(id)
		for sid in chambers[id].spec.band:game.runtime.mounted_poses[id+"."+sid] = _band_pose.bind(id,sid)
		for sid in chambers[id].spec.vanes+chambers[id].spec.nuts.keys():
			chambers[id].home[sid] = 0.0
			chambers[id].drawn[sid] = 0.0
			game.runtime.mounted_poses[id+"."+sid] = _loose_pose.bind(id,sid)
	if chambers.is_empty():return
	var made: Array = chambers[FIRST].spec.inner.map(func(sid):return game.model.slot_definition(FIRST,sid).assembly)
	_rest(self,REST,"ChamberRest",REST_AT,made.filter(func(kind):return game.model.definitions.assemblies[kind].get("only_station","") == REST)).set_meta("station_error",_rest_error)
	# Under a node of their own: what stands on one place is never in the way on the other.
	var pipes := Node3D.new()
	pipes.name = "PipeRests"
	add_child(pipes)
	for station in PIPE_RESTS:_rest(pipes,station,station.to_pascal_case(),PIPE_RESTS[station],PIPE_KINDS).set_meta("same_as",PIPE_RESTS.keys()[0])

## A place on the low bed for the builds made as one of `kinds`.
func _rest(under: Node3D, station: String, title: String, at: Vector3, kinds: Array) -> Node3D:
	var place := Node3D.new()
	place.name = title
	place.set_meta("player_name","low bed")
	under.add_child(place)
	place.global_position = at
	place.set_meta("accepts_builds",game.builds.keys().filter(func(id):return game.model.assemblies[id].definition in kinds))
	place.set_meta("work_volume",Vector3.ONE*3.0)
	place.set_meta("work_radius",1.5)
	game.stations[station] = place
	return place

func _rest_error(_build: String) -> String:
	return Refusal.STAND_TAKEN if str(game.model.items.get(WEDGE,{}).get("location","")).begins_with("support:wedge_stand") else ""

func _filled(id: String, sid: String) -> bool:return not str(game.model.assemblies[id].slots[sid]).is_empty()
func _locked(id: String) -> bool:return chambers[id].spec.locks.any(func(sid):return _filled(id,sid))

## The jacket in its chamber's frame, as far round as it has been turned.
func _pose(id: String, value := -1.0) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,chambers[id].spec.jacket,false)
	return seat.rotated(Vector3.UP,((chambers[id].turn if value < 0.0 else value)-1.0)*TRAVEL)

## A half of the casing's band, standing off its joint until both screws draw it shut.
func _band_pose(id: String, sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	return seat.translated(Vector3(0,0,signf(seat.origin.z)*chambers[id].gap))

func _band_open(id: String) -> float:return BAND_GAP*chambers[id].spec.band_screws.filter(func(sid):return not _filled(id,sid)).size()

func _show_band(id: String) -> void:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") in chambers[id].spec.band:child.transform = _band_pose(id,child.get_meta("slot_id"))

## A guide vane or a union nut as far home as it is drawn: a vane straight down, a nut winding inward.
func _loose_pose(id: String, sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(id,sid,false)
	var left: float = 1.0-chambers[id].drawn[sid]
	if not sid in chambers[id].spec.nuts:return seat.translated(Vector3.UP*PROUD*left)
	var out: Vector3 = _axis(id,sid)
	return Transform3D(Basis(out,left*TURNS*TAU)*seat.basis,seat.origin+out*LOOSE*left)

func _axis(id: String, sid: String) -> Vector3:
	return (game.runtime.local_slot_pose(id,sid,false).origin-game.runtime.local_slot_pose(id,chambers[id].spec.jacket,false).origin).slide(Vector3.UP).normalized()

## The drawn piece in `sid`, or null.
func _piece(id: String, sid: String) -> MeshInstance3D:
	for child in game.runtime.node(id).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == sid:return child
	return null

func _set_home(id: String, sid: String, value: float, at_once := false) -> void:
	chambers[id].home[sid] = value
	if at_once:chambers[id].drawn[sid] = value
	_show_loose(id,sid)

func _show_loose(id: String, sid: String) -> void:
	var piece := _piece(id,sid)
	if piece != null:piece.transform = _loose_pose(id,sid)

## What `command` still has to move home in `id`: vanes in their holes, nuts with their pipe through them.
func _to_move(id: String, command: String) -> Array:
	var state: Dictionary = chambers[id]
	if command == "drive":return state.spec.vanes.filter(func(sid):return _filled(id,sid) and state.drawn[sid] < 1.0)
	return state.spec.nuts.keys().filter(func(sid):return _filled(id,state.spec.nuts[sid]) and (state.drawn[sid] < 1.0 or grip.held == id+":"+sid))

func _all_home(id: String, command: String) -> bool:
	return (chambers[id].spec.vanes if command == "drive" else chambers[id].spec.nuts.keys()).all(func(sid):return _filled(id,sid) and chambers[id].drawn.get(sid,0.0) == 1.0)

## The vane to knock in next: the one last tapped, then one already begun, then round the ring from
## the last. The first is the nearest.
func _next_vane(id: String) -> String:
	var state: Dictionary = chambers[id]
	var vanes: Array = state.spec.vanes
	var open := _to_move(id,"drive")
	if open.is_empty():return ""
	var begun := open.filter(func(sid):return state.drawn[sid] > 0.0 or _struck(id,sid) > 0)
	if not state.next in begun:
		var near: Array = begun
		if begun.is_empty() and (state.next.is_empty() or vanes.all(func(sid):return state.drawn[sid] < 1.0)):near = open.duplicate()
		near.sort_custom(func(a,b):return _spot(id,a).distance_to(game.camera.global_position) < _spot(id,b).distance_to(game.camera.global_position))
		if not near.is_empty():state.next = near[0]
		while not state.next in open:state.next = vanes[(vanes.find(state.next)+1)%vanes.size()]
	return state.next

## The strikes at a vane that are still to land.
func _struck(id: String, sid: String) -> int:
	var due := {"id":id,"sid":sid}
	return taps.count(due)+int(not swing.is_empty() and swing.vane == due and swing.t < STRIKE)

## Where a loose piece is taken hold of: a vane's top, a nut's side towards the player, as its pipe goes through it.
func _spot(id: String, sid: String) -> Vector3:
	var frame: Transform3D = game.runtime.node(id).global_transform
	var middle: Vector3 = frame*_loose_pose(id,sid).origin
	if not sid in chambers[id].spec.nuts:return middle+Vector3.UP*VANE_TOP
	return middle+(game.camera.global_position-middle).slide(frame.basis*_axis(id,sid)).normalized()*NUT_SIDE

func _jacket(id: String) -> Node3D:
	return game.runtime.node(game.model.assemblies[id].slots[chambers[id].spec.jacket]) if _filled(id,chambers[id].spec.jacket) else null

func _shell(id: String) -> MeshInstance3D:
	var jacket := _jacket(id)
	if jacket == null:return null
	var root: String = game.runtime.definition(game.model.assemblies[id].slots[chambers[id].spec.jacket]).root_slot
	for child in jacket.get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == root:return child
	return null

func _show(id: String) -> void:
	var jacket := _jacket(id)
	if jacket != null:jacket.transform = _pose(id)

func _can_turn(id: String) -> bool:
	return chambers.has(id) and _filled(id,chambers[id].spec.jacket) and not chambers[id].made.has("turn") and not _locked(id)

## With one chamber lit, its pieces don't go on the other. An unturned jacket has no thread for its screws.
func placement_error(id: String, sid: String) -> String:
	if not chambers.has(id):return ""
	var lit := str(game.manual_progress.tracked().get("owner",""))
	if lit != id and chambers.has(lit):return Refusal.AIM
	return ask("turn:"+id,UNTURNED) if sid in chambers[id].spec.locks and _can_turn(id) else ""

## A finished copy is offered for the second chamber while it still stands on its flare: bare, or built
## by hand up to its valve. Not in the crane's frame.
func _offer() -> bool:
	return chambers.size() == 2 and game.model.milestone(FIRST,"ready") and (_bare() or _built(SECOND)) \
		and game.model.assemblies[SECOND].location == "support:"+str(_trip().source_support) and not _in_the_frame()

func _bare() -> bool:return game.model.assemblies[SECOND].history.is_empty()
func _built(id: String) -> bool:return game.model.milestone(id,"valved") and _all_home(id,"drive") and _all_home(id,"tighten")
func _trip() -> Dictionary:return game.equipment.get_equipment("service_crane").tasks.chamber_over_2
func _in_the_frame() -> bool:
	var crane: Node = game.equipment.get_equipment("service_crane")
	return crane.uid == SECOND and (crane.attached_count() > 0 or crane.ride.docked())

## The point of a round rim nearest the player, `rim` in the frame of `piece`.
func _near(piece: Node3D, rim: Vector2) -> Vector3:
	var up: Vector3 = piece.global_basis.y.normalized()
	return piece.global_position+(game.camera.global_position-piece.global_position).slide(up).normalized()*rim.x+up*rim.y

## Where on the bare flare the finished copy is offered: wherever it is looked at. With the throat
## ring in the hands only below its neck, which is that ring's place.
func _swap_point(flare: Node3D) -> Vector3:
	var eye: Vector3 = game.camera.global_position
	var seen: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(eye,eye-game.camera.global_basis.z*LOOK,game.WORLD_MASK))
	if seen.get("collider") == flare and (not _ring_in_hand() or flare.to_local(seen.position).y < NECK.y-NECK_HEIGHT):return seen.position
	return _near(flare,NECK if _bare() else LIP)

func _ring_in_hand() -> bool:
	var first: String = game.runtime.definition(SECOND).manual[0].slots[0]
	return game.model.items.get(game.model.held_item(),{}).get("kind","") == game.model.slot_definition(SECOND,first).accepts

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if _offer():
		var flare: Node3D = game.assembly_node(SECOND)
		result.append(control_entry(flare,"swap:"+SECOND,"Finished chamber",.06,{"verb":"Swap","allowed":[flare],
			"on_build":SECOND,"on_work":true,"point":_swap_point(flare)}))
	for id in chambers:
		var shell := _shell(id) if _can_turn(id) else null
		if shell != null:result.append(control_entry(shell,"turn:"+id,"Cooling jacket",.05,{"input":"drag","allowed":[game.assembly_node(id),_jacket(id)],
			"on_build":id,"on_work":true,"point":_near(shell,RIM)}))
		for command in ["drive","tighten"]:
			for sid in _to_move(id,command):
				var piece := _piece(id,sid)
				if piece == null:continue
				var extra := {"verb":"Tap","allowed":[game.assembly_node(id)],"on_build":id,"on_work":true,"point":_spot(id,sid)}
				if command == "tighten":
					extra.merge({"verb":"Tighten","input":"spin","drag_target":self},true)
					if not piece.has_meta("hold_handler"):EquipmentButton.set_hold_handler(piece,_wind.bind(id,sid))
				result.append(control_entry(piece,"%s:%s:%s"%[command,id,sid],"Guide vane" if command == "drive" else "Union nut",.045,extra))
	return result

func action_error(action: String) -> String:
	var id := action.get_slice(":",1)
	if action.begins_with("swap:"):return _shortage() if _offer() else "Finish the first chamber"
	if action.begins_with("turn:"):return _free_hands() if _can_turn(id) else "Cooling jacket first" if _jacket(id) == null else Refusal.FITTED
	if action.begins_with("drive:") or action.begins_with("tighten:"):return _free_hands() if action.get_slice(":",2) in _to_move(id,action.get_slice(":",0)) else Refusal.FITTED
	return super(action)

func _free_hands() -> String:return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty() and action.begins_with("drive:"):
		var id := action.get_slice(":",1);var sid := action.get_slice(":",2)
		chambers[id].next = sid
		# Each tap is a strike of its own; the mallet needs no more than are left.
		if roundi(chambers[id].home[sid]*TAPS)+_struck(id,sid) < TAPS:taps.append({"id":id,"sid":sid})
	if error.is_empty() and action.begins_with("swap:"):error = _swap()
	return error

## What the second chamber still gets whole (jacket, liner, swirler, crossover pipes, valve), by slot: the ones not in the first.
func _inner() -> Dictionary:
	var result := {}
	for sid in chambers[SECOND].spec.inner:
		if _filled(SECOND,sid):continue
		var wanted: String = game.model.slot_definition(SECOND,sid).assembly
		result[sid] = game.builds.keys().filter(func(id):return game.model.assemblies[id].definition == wanted and game.model.assemblies[id].parent.is_empty() and id not in result.values())[0]
	return result

func _shortage() -> String:
	var ring: String = chambers[SECOND].spec.ring
	if not game.model.milestone(ring,"ready"):return Refusal.to("ring_catch","next:"+ring,"Finish the chamber rings")
	return FinishedCopy.new(game).shortage(SECOND,_inner().values(),true)

## The second chamber whole, over on its guide vanes with its rings on, as the crane would leave it.
func _swap() -> String:
	var inner := _inner()
	var ring: String = chambers[SECOND].spec.ring
	var copy: RefCounted = FinishedCopy.new(game)
	var error: String = copy.exchange([SECOND]+inner.values(),func():
		# What the hands hold goes in as well: with something in them no large piece can be fitted.
		copy.empty_hands()
		for id in inner.values():
			if game.model.assemblies[id].location == "held":game.model.assemblies[id].location = "loose"
		for sid in inner:copy.fill(inner[sid])
		# Each goes in as soon as what it needs is on.
		for sid in inner:
			copy.fill(SECOND)
			game.model.assemblies[inner[sid]].location = "held"
			var result: Dictionary = game.model.install(SECOND,sid,inner[sid])
			if not result.ok:return str(result.error)
			if sid == chambers[SECOND].spec.jacket:_turned_home(SECOND)
			if sid == chambers[SECOND].spec.valve:game.equipment.get_equipment("chamber_valve").finish(inner[sid])
		copy.fill(SECOND)
		game.model.assemblies[ring].location = "support:crane_rigging"
		var on: Dictionary = game.model.install_supported(SECOND,"ring",ring,"crane_rigging")
		if not on.ok:return str(on.error)
		game.model.assemblies[SECOND].location = "support:"+str(_trip().receiver_support)
		return copy.fill(SECOND))
	if not error.is_empty():return error
	game.equipment.get_equipment("chamber_frames").stand(SECOND)
	for id in inner.values()+[ring]:game.mount_build(id)
	_show(SECOND)
	game.refresh_assembly_collision(SECOND)
	return ""

func _turned_home(id: String) -> void:
	chambers[id].turn = 1.0
	chambers[id].made = {"turn":true}
	chambers[id].dirty = true

func _home(id: String) -> void:
	_turned_home(id)
	_show(id)

## A union nut while E is held on it.
func _wind(on: bool, delta: float, id: String, sid: String) -> void:
	var nut := id+":"+sid
	if not on:
		if grip.held == nut:grip.let_go()
		return
	if grip.held.is_empty():
		if not action_error("tighten:"+nut).is_empty():return
		grip.take(nut)
	if grip.held != nut or grip.spent:return
	if game.camera.global_position.distance_to(_spot(id,sid)) > float(game.REACH)+.2:grip.finish();return
	var turned: float = grip.turns(delta,game.runtime.node(id).global_transform*_loose_pose(id,sid).origin)
	if turned == 0.0:return
	_set_home(id,sid,clampf(chambers[id].home[sid]+turned/TURNS,0.0,1.0),true)
	if chambers[id].home[sid] == 1.0:grip.finish()

func drag(action: String, motion: Vector2, reset := false) -> void:
	if action.begins_with("tighten:"):
		grip.move(motion)
		return
	if reset or not action.begins_with("turn:") or not action_error(action).is_empty():return
	var id := action.get_slice(":",1)
	var frame: Transform3D = game.runtime.node(id).global_transform
	var view: Basis = game.camera.global_basis
	var tangent := frame.basis.y.cross((game.camera.global_position-frame.origin).slide(frame.basis.y).normalized())
	turn(id,chambers[id].turn+(motion.x*tangent.dot(view.x)-motion.y*tangent.dot(view.y))*.004/TRAVEL)

func turn(id: String, value: float) -> void:
	if not _can_turn(id):return
	var state: Dictionary = chambers[id]
	if not state.drag:state.from = _start(id)
	state.turn = 0.0 if value < .005 else 1.0 if value > .98 else value
	state.drag = true
	state.dirty = true
	_show(id)
	if guided == id:_heads()

func _held(id: String) -> bool:
	var grip: Dictionary = game.desktop_input.dragged() if game.get("desktop_input") != null else {}
	return grip.get("controller") == self and grip.get("action") == "turn:"+id

## The mallet over the vane it strikes, its handle towards the player and its head `lift` radians up.
func _over(lift: float) -> Transform3D:
	var top := _spot(swing.vane.id,swing.vane.sid)
	var back: Vector3 = (game.camera.global_position-top).slide(Vector3.UP).normalized()
	var frame := Transform3D(Basis(Vector3.UP.cross(back),Vector3.UP,back),top)
	return frame*Transform3D(Basis(Vector3.RIGHT,lift),MALLET_GRIP)*Transform3D(Basis.IDENTITY,-MALLET_GRIP)

func _swing(delta: float) -> void:
	if not taps.is_empty() and (swing.is_empty() or swing.t >= BOUNCE):
		swing = {"vane":taps.pop_front(),"t":0.0,"from":mallet.global_transform}
	if swing.is_empty():return
	# A vane goes down by a third as the mallet lands on it.
	if swing.t < STRIKE and swing.t+delta >= STRIKE:
		var struck: Dictionary = swing.vane
		_set_home(struck.id,struck.sid,minf((roundf(chambers[struck.id].home[struck.sid]*TAPS)+1.0)/TAPS,1.0))
	swing.t += delta
	var t: float = swing.t
	if t < FETCH:mallet.global_transform = swing.from.interpolate_with(_over(LIFT),t/FETCH)
	elif t < STRIKE:mallet.global_transform = _over(LIFT*(1.0-pow((t-FETCH)/(STRIKE-FETCH),2.0)))
	elif t < WAIT:mallet.global_transform = _over(LIFT*.6*smoothstep(STRIKE,BOUNCE,t))
	elif t < BACK:mallet.global_transform = _over(LIFT*.6).interpolate_with(MALLET_HOME,smoothstep(WAIT,BACK,t))
	else:
		mallet.global_transform = MALLET_HOME
		swing = {}

func physics(delta: float) -> void:
	if game.paused:return
	_swing(delta)
	for id in chambers:
		var state: Dictionary = chambers[id]
		if state.drag and not _held(id):
			state.drag = false
			if state.turn == 1.0:state.made.turn = true
		if state.dirty and not state.drag:
			state.dirty = false
			game.refresh_assembly_collision(id)
		if state.gap != _band_open(id):
			state.gap = move_toward(state.gap,_band_open(id),BAND_SPEED*delta)
			_show_band(id)
		for sid in state.spec.vanes:
			if state.drawn[sid] >= state.home[sid]:continue
			state.drawn[sid] = move_toward(state.drawn[sid],state.home[sid],DROP_SPEED/PROUD*delta)
			_show_loose(id,sid)
	if not guided.is_empty() and ghost.visible:_heads()

func supplied(id: String, sid: String) -> void:
	if not chambers.has(id):return
	var spec: Dictionary = chambers[id].spec
	if sid in spec.locks:_home(id)
	if sid in spec.vanes:_set_home(id,sid,1.0,true)
	for nut in spec.nuts:
		if spec.nuts[nut] == sid:_set_home(id,nut,1.0,true)

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}

func manual_state() -> Dictionary:
	return {"done":",".join(chambers.keys().filter(func(id):return chambers[id].made.has("turn"))),"home":chambers.values().map(func(state):return state.drawn.values().count(1.0))}

func manual_count(objective: Dictionary) -> Vector2i:
	if not str(objective.get("command","")) in ["drive","tighten"]:return super(objective)
	var id: String = objective.completed_by.owner
	var pieces: Array = chambers[id].spec.vanes if objective.command == "drive" else chambers[id].spec.nuts.keys()
	return Vector2i(pieces.filter(func(sid):return chambers[id].drawn.get(sid,0.0) == 1.0).size(),pieces.size())

func manual_proves(condition: Dictionary) -> bool:
	var id := str(condition.get("owner",""))
	var command := str(condition.get("turned",""))
	return chambers.has(id) and (chambers[id].made.has(command) or command in ["drive","tighten"] and _all_home(id,command))

func _entries(action: String) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action == action)

func way_controls(way: Array) -> Array[Dictionary]:return _entries(str(way[0]))

## The finished chamber is lit, and arrowed to, while its page's first piece isn't in hand: then that piece's place is.
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	if objective.op == "fit":
		if not _bare():return []
		var carried: Array = game.model.pockets+[str(game.model.items.get(game.model.held_item(),{}).get("kind",""))]
		if not _offer() or not _shortage().is_empty() or objective.slots.any(func(sid):return game.model.slot_definition(SECOND,sid).accepts in carried):return []
		# The arrow goes to it, not to that piece's shelf, and stays at the neck while the flare is looked over.
		var offered := _entries("swap:"+SECOND)
		for entry in offered:entry.merge({"leads":true,"point":_near(game.assembly_node(SECOND),NECK)},true)
		return offered
	if not _free_hands().is_empty():return []
	var id := str(game.manual_progress.tracked().get("owner",""))
	if objective.command == "drive":return _entries("drive:%s:%s"%[id,_next_vane(id)])
	if objective.command == "tighten":return controls().filter(func(entry):return entry.action.begins_with("tighten:"+id))
	return _entries(str(objective.command)+":"+id)

## With something in the hands, that goes back first.
func _manual_refusal(objective: Dictionary) -> String:return _free_hands() if objective.op == "operate" else ""

## Built by hand, it is offered beside the crane that is to turn it over, until the player is aboard.
func manual_offers(objective: Dictionary, owner: String) -> Array[Dictionary]:
	if owner != SECOND or objective.get("machine","") != "service_crane" or game.equipment.get_equipment("service_crane").ride.rider() != null:return []
	return _entries("swap:"+SECOND) if _shortage().is_empty() else ([] as Array[Dictionary])

func refresh_ghost() -> void:
	guided = ""
	var guide = game.get("manual_control_guidance")
	var id := str(game.manual_progress.tracked().get("owner",""))
	if not guide is Object or guide.get("machine") != self or not _can_turn(id):ghost.clear();return
	guided = id
	_heads()

## A flat arrowhead pointing along +X, seen from both sides. On no layer: only its copies in the ghost are drawn.
static func arrowhead() -> MeshInstance3D:
	var made := MeshInstance3D.new()
	var sheet := SurfaceTool.new()
	sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
	for up in [1.0,-1.0]:
		sheet.set_normal(Vector3.UP*up)
		for half in [1.0,-1.0]:
			var back := Vector3(-.04,0,.045*half)
			var quad := [back,Vector3.ZERO,Vector3(.03,0,0),back+Vector3(.03,0,0)]
			for i in ([0,1,2,0,2,3] if up*half > 0.0 else [0,2,1,0,3,2]):sheet.add_vertex(quad[i])
	made.name = "TurnArrowhead"
	made.mesh = sheet.commit()
	Masks.set_layers(made,0)
	return made

## Where round the chamber the turn starts, for the side the player is on.
func _start(id: String) -> float:
	var eye: Vector3 = game.runtime.node(id).global_transform.affine_inverse()*game.camera.global_position
	return atan2(eye.x,eye.z)-chambers[id].turn*TRAVEL

func _heads() -> void:
	var state: Dictionary = chambers[guided]
	if not _can_turn(guided):ghost.clear();return
	var from: float = state.from if state.drag else _start(guided)
	var frame: Transform3D = game.runtime.node(guided).global_transform
	var rim: float = game.runtime.local_slot_pose(guided,state.spec.jacket,false).origin.y+HEAD_AT.y
	var parts := []
	for i in range(1,HEADS+1):
		if i < HEADS and float(i)/HEADS <= state.turn:continue
		var way := Basis(Vector3.UP,from+TRAVEL*i/HEADS)
		parts.append({"node":head,"pose":frame*Transform3D(way*Basis(Vector3.RIGHT,PI/4),way*Vector3(0,rim,HEAD_AT.x))})
	ghost.show_parts(parts,guided+"/turn/%d"%parts.size())
	RigTarget.show_ready(ghost.material,state.turn == 1.0)
	ghost.material.set_shader_parameter("bright_alpha",1.0)

func capture() -> Dictionary:
	var saved := {}
	# Home and still in the hand, the jacket is turned home: a load lets go of it.
	for id in chambers:saved[id] = {"turn":chambers[id].turn,"made":{"turn":true} if chambers[id].turn == 1.0 else {},"home":chambers[id].home.duplicate(),"next":chambers[id].next}
	return saved

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid cooling jacket position."]
	if not data is Dictionary or data.size() != chambers.size():return bad
	var model: AssemblyModel = game.model if candidate == null else candidate
	for id in chambers:
		var state: Variant = data.get(id)
		if not state is Dictionary or not state.get("made") is Dictionary or not state.get("turn") is float:return bad
		if not is_finite(state.turn) or state.turn < 0.0 or state.turn > 1.0:return bad
		var slots: Dictionary = model.assemblies[id].slots
		var made: bool = state.made.get("turn",false) == true
		if state.made.size() != int(made) or made and state.turn != 1.0:return bad
		if state.turn > 0.0 and str(slots[chambers[id].spec.jacket]).is_empty():return bad
		if not made and chambers[id].spec.locks.any(func(sid):return not str(slots[sid]).is_empty()):return bad
		var spec: Dictionary = chambers[id].spec
		if not state.get("home") is Dictionary or state.home.size() != chambers[id].home.size():return bad
		for sid in chambers[id].home:
			var value: Variant = state.home.get(sid)
			if not value is float or not is_finite(value) or value < 0.0 or value > 1.0:return ["Invalid guide vane or nut."]
			if value > 0.0 and str(slots[spec.nuts.get(sid,sid)]).is_empty():return ["Invalid guide vane or nut."]
		if not state.get("next","") is String or not state.get("next","") in [""]+spec.vanes:return ["Invalid guide vane or nut."]
	return []

func apply(data: Dictionary) -> void:
	for id in chambers:
		chambers[id].turn = data[id].turn
		chambers[id].made = data[id].made.duplicate()
		chambers[id].drag = false
		chambers[id].dirty = _jacket(id) != null
		chambers[id].gap = _band_open(id)
		grip.let_go()
		swing = {}
		taps.clear()
		mallet.global_transform = MALLET_HOME
		chambers[id].next = data[id].get("next","")
		for sid in chambers[id].home:_set_home(id,sid,data[id].home[sid],true)
		_show(id)
		_show_band(id)
