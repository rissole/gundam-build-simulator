extends "res://scripts/equipment.gd"
const Motion = preload("res://scripts/hand_motion.gd")
## What the crane or the hands only stand in its thread, and the hands then wind home like a union nut (nut_wind.gd):
## the chest's lifting posts, the neck's ring nut. Its connection says so: `wind` {rise, turns, at}, how far over its place
## it stands before (under it, for a nut wound up from below), in how many turns it goes home, and `at`, from where to where
## along it a hand gets hold of it. What goes on after it
## waits (`requires_state` on `wound:OWNER.SLOT`). It is drawn by itself (`render`: "separate"). `verb`: what a hand does to it,
## if it isn't screwed in; its page then asks for the command "shut" instead of "wind".
const NutWind = preload("res://scripts/nut_wind.gd")
const EquipmentButton = preload("res://scripts/equipment_button.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
## Arrowheads round it, in degrees from the side towards the player, and how far off its skin.
const HEADS := [-75.0,-45.0,-15.0,15.0]
const OFF := .03
## Heights a hold is looked for at, along `at`.
const HOLDS := 4
## From below, where round it, in degrees from the side towards the player: what stands over it may hide that side.
const ROUND := [0.0,45.0,-45.0,90.0,-90.0,135.0,-135.0,180.0]
const DockLine = preload("res://scripts/dock_line.gd")
var pull := 0.0
var grip: RefCounted
var arrows: Node3D
## "owner.slot" -> {"owner","sid","spec"}, and how far home each is, 0 to 1.
var ends := {}
var jaws := {}
var followers := {}
var draw_nuts: Array = []
var drawn_slots: Array = []
var places := {}
var home := {}

func setup(workshop: Node) -> void:
	game = workshop;equipment_id = "thread_wind";name = "ThreadWind"
	grip = NutWind.new(game)
	arrows = WayArrows.new();add_child(arrows);arrows.setup(game.runtime)
	for owner in game.model.assemblies:
		for sid in game.model.assemblies[owner].slots:
			var slot: Dictionary = game.model.slot_definition(owner,sid)
			if slot.has("work_end"):
				var reference: String = owner+"."+sid
				ends[reference] = slot.work_end
				game.runtime.mounted_poses[reference] = _end_pose.bind(reference)
			if slot.has("draw_nuts"):
				draw_nuts=slot.draw_nuts
				drawn_slots.append(sid)
				game.runtime.mounted_poses[owner+"."+sid]=_drawn_pose.bind(owner+"."+sid)
			if slot.has("jaw"):
				var lead: String = owner+"."+slot.jaw.leader
				if not jaws.has(lead):jaws[lead] = []
				jaws[lead].append(sid)
				game.runtime.mounted_poses[owner+"."+sid] = _jaw_pose.bind(owner,sid,lead)
			if slot.has("key_follower"):
				var key_id: String = owner+"."+slot.key_follower
				followers.get_or_add(key_id,[]).append(sid)
				game.runtime.mounted_poses[owner+"."+sid] = _follower.bind(key_id,sid)
			if slot.has("socket_end"):
				game.runtime.mounted_poses[owner+"."+sid] = _connector.bind(slot.socket_end,sid)
			if slot.get("wind",{}).is_empty():continue
			var key := register_thread(owner,sid,slot)
			game.runtime.mounted_poses[key] = _pose.bind(key)
	game.model.changed.connect(_emptied)

func register_thread(owner: String, sid: String, slot: Dictionary) -> String:
	var key := owner+"."+sid
	places[key] = {"owner":owner,"sid":sid,"spec":slot.wind}
	home[key] = 0.0
	# A hook slides through its bar on the bench, then turns on the leg.
	# Each operation keeps its own progress, including during a partial save.
	if slot.has("mounted_wind"):
		places[key+"@leg"] = {"owner":owner,"sid":sid,"spec":slot.mounted_wind,"bench":key}
		home[key+"@leg"] = 0.0
	return key

func _in(key: String, model: AssemblyModel = null) -> bool:
	var build: Dictionary=(game.model if model == null else model).assemblies[places[key].owner]
	if places[key].has("bench") and build.parent!="chest_base":return false
	return not str(build.slots[places[key].sid]).is_empty()
func _emptied() -> void:
	_state={}
	for key in home:
		if home[key] > 0.0 and not _in(key):home[key] = 0.0
	_sync_ring()

func _jaw_pose(owner: String, sid: String, lead: String) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(owner,sid,false)
	pose.origin.z += float(game.model.slot_definition(owner,sid).jaw.shift)*(1.0-home[lead])
	return pose

func _out(key: String) -> Vector3:
	if not ends.has(key):return Vector3.ZERO
	var spec: Dictionary = ends[key]
	var done: float = home["chest_base."+spec.release]
	# The neck plug drops back only after the collar grips.
	if spec.release == "CH-199-C__001":done = smoothstep(.9,1.0,done)
	var travel:=1.0-done
	# The short end is already through the outlet. Pull out working length
	# from the lower run, then let the tightened collar take it back.
	if key=="chest_base.CH-194__001":
		# The foot covers the first 60 mm. Leave 50 mm to catch above it.
		return Vector3.UP*lerpf(.110,float(spec.shift[1]),home[key])*travel
	return AssemblyRuntime.vec(spec.shift)*travel

# Each nut takes up a quarter of the assembly gap. The saved nut positions
# also define the gap after loading, including a part turn.
func ring_gap() -> float:
	var gap:=0.0
	for sid in draw_nuts:gap+=.002*(1.0-home.get("chest_base."+sid,0.0))
	return gap

func _drawn_pose(key: String) -> Transform3D:
	var pose:=_end_pose(key)
	pose.origin.z+=ring_gap()
	return pose

func _end_pose(key: String) -> Transform3D:
	var pair := key.split(".")
	var pose: Transform3D = game.runtime.local_slot_pose(pair[0],pair[1],false)
	if ends.has(key) and not ends[key].has("length"):pose.origin += _out(key)
	return pose

func _axis(key: String) -> Vector3:
	var axis: Array = places[key].spec.get("axis",[0,1,0])
	return Vector3(axis[0],axis[1],axis[2])

# The cross pin travels with the key. The spring stays on the guide and
# expands from its modelled 6 mm compressed length as the key backs out.
func _follower(key: String, sid: String) -> Transform3D:
	var owner: String = places[key].owner
	var seat: Transform3D = game.runtime.local_slot_pose(owner,sid,false)
	var datum := _end_pose(key)
	var current := _pose(key)
	if not game.model.slot_definition(owner,sid).spring:return current*datum.affine_inverse()*seat
	var extension: float = current.origin.z-datum.origin.z
	seat.origin.z += extension*.5
	seat.basis.z *= 1.0+extension/.006
	return seat

# Swing the plug from the end of the dock cable to just below the tongue,
# then push up. All three meshes share the same pivot and saved stroke.
func _connector(key: String, sid: String) -> Transform3D:
	var t: float = home[key]
	var pivot := Vector3(1.36*places[key].spec.connector-.83,2.75,.54)
	var turn := Basis(Vector3.RIGHT,PI*.5*minf(t/.8,1))
	var travel := Vector3(.255*places[key].spec.connector*minf(t/.8,1),.031*maxf(0,(t-.8)/.2),.01*t)
	return Transform3D(turn,pivot+travel-turn*pivot)*game.runtime.local_slot_pose("chest_base",sid,false)

func _pose(key: String) -> Transform3D:
	if places[key].spec.has("connector"):return _connector(key,places[key].sid)
	key = places[key].get("bench",key)
	var place: Dictionary = places[key];var left: float = 1.0-home[key]
	var seat := _drawn_pose(key) if place.sid in draw_nuts else _end_pose(key)
	# A cable is fed along its line (_feed). It never turns round the chest.
	if place.spec.has("line"):return seat
	if places.has(key+"@leg"):
		var final: Dictionary = places[key+"@leg"].spec
		var remaining: float = 1.0-home[key+"@leg"]
		var pivot:=AssemblyRuntime.vec(final.pivot)
		var rotation:=Basis(_axis(key+"@leg"),remaining*float(final.turns)*TAU)
		seat.origin+=seat.basis*(pivot-rotation*pivot+_axis(key+"@leg")*float(final.rise)*remaining)
		seat.basis=seat.basis*rotation
	if place.spec.has("after_hook"):
		# First compress the spring, then turn the pin behind the lock plate.
		seat.origin += _axis(key)*float(place.spec.rise)*maxf(0,1-home[key]*3)
		seat.basis *= Basis(_axis(key),minf(1,left*1.5)*PI/2)
		return seat
	if place.spec.has("path") and home[key]<.8:
		var path: Array = place.spec.path
		var t := float(home[key])/.8
		var segment := 0 if t<.7 else 1 if t<.9 else 2
		var stops := [0.0,.7,.9,1.0]
		var offset := AssemblyRuntime.vec(path[segment]).lerp(AssemblyRuntime.vec(path[segment+1]),inverse_lerp(stops[segment],stops[segment+1],t))
		seat.origin += seat.basis*offset
		return seat
	if place.spec.has("press_offset"):
		var slide:=minf(1,home[key]/.8)
		var offset:=AssemblyRuntime.vec(place.spec.press_offset)*minf(1,left/.2)
		seat.origin+=seat.basis*(offset+_axis(key)*float(place.spec.rise)*(1-slide))
		return seat
	return Transform3D(seat.basis*Basis(_axis(key),left*float(place.spec.turns)*TAU*_up(key)),seat.origin+seat.basis*_axis(key)*float(place.spec.rise)*left)

## 1 for what goes down into its thread, -1 for what goes up: clockwise is seen from over it, or from under it.
func _up(key: String) -> float:return -1.0 if places[key].spec.rise<0 else 1.0

func _piece(key: String) -> Node3D:
	var place: Dictionary=places[key]
	if game.model.slot_definition(place.owner,place.sid).has("assembly"):
		return game.runtime.node(place.sid) if _in(key) else null
	for child in game.runtime.node(places[key].owner).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","") == places[key].sid:return child
	return null

func _feed(key: String, piece: Node3D) -> void:
	var spec: Dictionary = places[key].spec
	if spec.has("line"):
		var fed:=1.0 if key=="chest_base.CH-194__001" else lerpf(.58,1.0,home[key])
		DockLine.feed(piece,spec.line,fed,_out(key),ends.get(key,{}).get("length",1.0))

func _sync_ring() -> void:
	if draw_nuts.is_empty():return
	var owner: Node3D=game.runtime.node("chest_base")
	var ring: Node3D=game.runtime.node("chest_dock_ring")
	if ring.get_parent()==owner:
		ring.global_transform=game.runtime.mount_pose("chest_base","chest_dock_ring","chest_dock_ring")
		for child in owner.get_children():
			var sid: String=child.get_meta("slot_id","")
			if sid in drawn_slots and child is MeshInstance3D:
				child.transform=game.runtime.local_slot_pose("chest_base",sid)

func _draw(key: String) -> void:
	_state={}
	if places[key].sid in draw_nuts:_sync_ring()
	var piece := _piece(key)
	if piece == null:return
	piece.transform = _pose(key)
	_feed(key,piece)
	var owner: Node3D = game.runtime.node(places[key].owner)
	if places[key].spec.has("connector"):
		for child in owner.get_children():
			var sid: String = child.get_meta("slot_id","")
			if child is MeshInstance3D and sid!="" and game.model.slot_definition("chest_base",sid).get("socket_end","")==key:
				child.transform=_connector(key,sid)
		_slack(key,piece)
	for other in ends:
		if "chest_base."+ends[other].release == key and other != key:
			var sid: String = other.get_slice(".",1)
			for part in owner.get_children():
				if part.get_meta("slot_id","") != sid:continue
				part.transform = _pose(other) if places.has(other) else _end_pose(other)
				if ends[other].has("length"):_feed(other,part)
	if followers.has(key):
		for child in owner.get_children():
			var follower: String = child.get_meta("slot_id","")
			if child is MeshInstance3D and follower in followers[key]:child.transform = _follower(key,follower)
	if jaws.has(key):
		for child in owner.get_children():
			var sid: String = child.get_meta("slot_id","")
			if sid in jaws[key]:child.transform = _jaw_pose(places[key].owner,sid,key)
	owner.set_meta("visual_revision",int(owner.get_meta("visual_revision",0))+1)

## Standing in its thread, the crane's hook off it.
func _open(key: String) -> bool:
	if key == "chest_base.CH-199-C__001" and game.model.assemblies.chest_base.slots["CH-199-A__001"].is_empty():return false
	if places[key].spec.has("after_hook") and home[places[key].spec.after_hook]<1.0:return false
	if home[key] == 1.0 and grip.held != key or not _in(key):return false
	for before in places[key].spec.get("after_wound",[]):
		if home[before]<1.0:return false
	if places[key].spec.has("connector"):
		if not _socket_ready(key):return false
		if game.equipment.get_equipment("service_crane").attached_count()>0:return false
	if places[key].has("bench"):
		if home[places[key].bench]<1.0:return false
		for before in places[key].spec.after:
			if home[before]<1.0:return false
	var crane: Node = game.equipment.get_equipment("service_crane")
	return crane == null or crane.attached_count() == 0 or crane.tasks[crane.task].load_uid != game.model.assemblies[places[key].owner].slots[places[key].sid]

## Where it is taken hold of: on the side towards the player, as low as they see it; from below, as near as they see it.
func _spot(key: String) -> Vector3:
	var eye: Vector3 = game.camera.global_position
	var seen: Variant = _hold_from(eye,key)
	return seen if seen != null else _holds(eye,key)[0]

func _holds(eye: Vector3, key: String) -> Array:
	return range(HOLDS).map(func(n):return _on(key,float(n)/(HOLDS-1),0.0,eye)) if _up(key) > 0.0 else ROUND.map(func(turned):return _on(key,0.0,turned,eye))

## The first hold an eye there sees, or null.
func _hold_from(eye: Vector3, key: String) -> Variant:
	var allowed: Array = [game.assembly_node(game.model.top_level(places[key].owner))]
	for spot in _holds(eye,key):
		if game.targeting.can_see(spot,allowed,false,.065,eye):return spot
	return null
func _shows(eye: Vector3, key: String) -> bool:return _hold_from(eye,key) != null

# Look across the gap from behind the ring. This is a preference for the
# floor arrow only. Any clear sightline still works for a hand.
func _draw_view(eye: Vector3, key: String) -> bool:
	var hold: Variant=_hold_from(eye,key)
	if hold==null:return false
	var offset: Vector3=eye-hold
	return offset.z>.12 and absf(offset.x)>.55 and absf(offset.x)>.5*offset.z and offset.y>-.5

func _on(key: String, along: float, turned := 0.0, eye: Vector3 = game.camera.global_position) -> Vector3:
	var at: Transform3D = game.runtime.node(places[key].owner).global_transform*_pose(key)
	if places[key].spec.has("line"):
		var p: Array = places[key].spec.line.back()
		return at*(Vector3(p[0],p[1],p[2])+_out(key))
	var pivot:=AssemblyRuntime.vec(places[key].spec.get("pivot",[0,0,0]))
	var middle: Vector3 = at*(pivot+_axis(key)*lerpf(places[key].spec.at[0],places[key].spec.at[1],along))
	return middle+(eye-middle).slide((at.basis*_axis(key)).normalized()).normalized().rotated((at.basis*_axis(key)).normalized(),deg_to_rad(turned))*float(places[key].spec.radius)

func pressing(key: String) -> bool:
	return places[key].spec.has("press_offset") and home[key]>=.8

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for key in places:
		if not _open(key):continue
		var piece := _piece(key)
		if piece == null:continue
		_feed(key,piece)
		var spot := _spot(key)
		if piece.get_meta("wind_key","")!=key:
			EquipmentButton.set_hold_handler(piece,_wind.bind(key))
			piece.set_meta("wind_key",key)
		result.append(control_entry(piece,"wind:"+key,game.model.slot_definition(places[key].owner,places[key].sid).label if game.model.slot_definition(places[key].owner,places[key].sid).has("assembly") else game.components.title(game.model.slot_definition(places[key].owner,places[key].sid).accepts),.09,{"verb":places[key].spec.get("verb","Screw in"),"input":"spin","drag_target":self,
			"allowed":[game.assembly_node(game.model.top_level(places[key].owner))],"on_build":places[key].owner,"on_work":true,"outline":true,"point":spot,"seen_from":_shows.bind(key),"grip_segments":[[_on(key,0.0),_on(key,1.0)] if _up(key) > 0.0 else [spot,spot]]}))
		if pressing(key):result.back().verb="Press down"
		if places[key].sid in draw_nuts:result.back()["guide_from"]=_draw_view.bind(key)
	return result

func action_error(action: String) -> String:
	var key := action.trim_prefix("wind:")
	if not places.has(key):return super(action)
	if game.paused:return Refusal.PAUSED
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	return "" if _open(key) else Refusal.FITTED

func _wind(on: bool, delta: float, key: String) -> void:
	if not on:
		if grip.held == key:
			home[key] = Motion.released("thread_wind",Motion.ROWS.fitted_thread,home[key],home[key]>=1.0)
			grip.let_go()
		return
	if grip.held.is_empty():
		if not action_error("wind:"+key).is_empty():return
		grip.take(key)
		pull = 0.0
	if grip.held != key or grip.spent:return
	# A long rod slides through the hand. Use the same grip segment that
	# targeting offers, so the far tip can pass through the second hoop.
	var eye: Vector3=game.camera.global_position
	if places[key].sid in draw_nuts and not _shows(eye,key):grip.finish();return
	var hand:=_on(key,0.0)
	if places[key].spec.get("command","")=="slide":
		hand=Geometry3D.get_closest_point_to_segment(eye,hand,_on(key,1.0))
	if eye.distance_to(hand) > float(game.REACH)+.2:grip.finish();return
	var travel := pull
	if places[key].spec.get("command","") not in ["pull","press","drive","slide","squeeze","across"]:
		travel = Motion.wind(Motion.ROWS.fitted_thread,home[key],grip.turns(delta,_spot(key)),float(places[key].spec.turns))-home[key]
	pull = 0.0
	if travel == 0.0:return
	if places[key].spec.has("press_offset") and not pressing(key):
		home[key]=minf(.8,maxf(0,home[key]+travel*.8))
		if home[key]>=.799999:
			home[key]=.8
			var prompt: Dictionary=game.desktop_input.dragged().get("prompt",{})
			if prompt.get("action")=="wind:"+key:prompt.verb="Press down"
	elif pressing(key):home[key]=clampf(home[key]+travel*.2,.8,1)
	else:home[key] = clampf(home[key]+travel,0.0,1.0)
	_draw(key)
	if home[key] == 1.0:grip.finish();game.refresh_assembly_collision(game.model.top_level(places[key].owner));game.model.changed.emit()

func drag(_action: String, motion: Vector2, _reset := false) -> void:
	if places.has(grip.held) and places[grip.held].spec.get("command","") in ["pull","press","drive","slide","squeeze","across"]:
		var spec: Dictionary = places[grip.held].spec
		match spec.command:
			"across":pull += motion.x*float(spec.side)/150.0
			"squeeze":pull += motion.x/130.0
			"drive":pull += motion.y/85.0
			"press":pull += motion.y/100.0
			"slide":pull += motion.y/100.0 if pressing(grip.held) else -motion.y/(110.0 if spec.rise<1.0 else 220.0)
			_:pull -= motion.y/220.0
	else:grip.move(motion)

## Which way it goes home, from when E is offered at it until it turns.
func physics(_delta: float) -> void:
	var key := str(game.target.get("action","")).trim_prefix("wind:") if game.target.get("controller") == self else ""
	if not places.has(key) or not _open(key) or grip.held == key and grip._shown and not pressing(key):arrows.clear();return
	var at: Transform3D = game.runtime.node(places[key].owner).global_transform*_pose(key)
	if places[key].spec.get("command","") in ["pull","press","drive","slide","squeeze","across"]:
		var way := -(at.basis*_axis(key)) if places[key].spec.command == "slide" else Vector3.DOWN if places[key].spec.command in ["press","drive"] else Vector3.UP
		if pressing(key):way=-(at.basis*AssemblyRuntime.vec(places[key].spec.press_offset)).normalized()
		if places[key].spec.command == "across":way = Vector3.RIGHT*float(places[key].spec.side)
		if places[key].spec.command == "squeeze":way = game.camera.global_basis.x
		arrows.along([_spot(key)-way*.15,_spot(key)],game.camera.global_position,.8)
		return
	var up: Vector3 = (at.basis*_axis(key)).normalized();var middle: Vector3 = at.origin+up*up.dot(_spot(key)-at.origin)
	var out: Vector3 = (_spot(key)-middle).normalized()*(float(places[key].spec.radius)+OFF)
	arrows.along(HEADS.map(func(turned):return middle+out.rotated(up,-deg_to_rad(turned)*_up(key))),game.camera.global_position,.8)

# Fitting a dock cable leaves its plug dangling until the shoulder is bolted on.
func _socket_ready(key: String) -> bool:
	var spec: Dictionary = places[key].spec
	if spec.has("connector"):
		for bolt in spec.after:
			if home["chest_base."+bolt]<1:return false
	return true

func supplied(owner: String, sid: String) -> void:
	# Whatever waits for it is in, or the stage gives it finished.
	var key := owner+"."+sid
	if places.has(key) and _in(key) and _socket_ready(key):home[key] = 1.0;_draw(key)

const MANUAL_COMMANDS = ["collar","wind","coil","shut","pull","press","drive","slide","squeeze","across","quarter"]
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:
	return {"collar":"Screw the collar up","drive":"Drive","coil":"Wind","squeeze":"Squeeze","across":"Pull out","slide":"Slide in","press":"Press on","pull":"Pull up",
		"quarter":"Turn","shut":"Turn the cover"}.get(action,"Screw it in")
func manual_by_hand(_objective: Dictionary) -> bool:return true
# A single progress refresh can ask once for every threaded fastener.
# Share the snapshot until a stroke, a restore or an inventory change.
# Test machines without setup and silent model transactions read live state.
var _state := {}
func manual_state() -> Dictionary:
	var live: bool=grip==null or game.model.is_blocking_signals()
	if not live and not _state.is_empty():return _state
	var state := {}
	for key in places:state["wound:"+key] = home[key] == 1.0 and _in(key)
	if not live:_state=state
	return state
func manual_effect(objective: Dictionary) -> Dictionary:return objective.get("completed_by",{}).get("state",{})
func action_effect(action: String) -> Dictionary:return {"wound:"+action.trim_prefix("wind:"):true} if places.has(action.trim_prefix("wind:")) else {}
func manual_control_actions(objective: Dictionary) -> Array:return manual_effect(objective).keys().map(func(state):return "wind:"+str(state).trim_prefix("wound:"))

func capture() -> Dictionary:return Motion.snapshot("thread_wind",home).merged({"version":1})
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid winding."]
	if not data is Dictionary or data.get("version") != 1 or not data.get("home") is Dictionary or data.home.size() != home.size():return bad
	for key in home:
		var value: Variant = data.home.get(key)
		if not (value is float or value is int) or not is_finite(value) or value < 0.0 or value > 1.0 or value > 0.0 and not _in(key,candidate):return bad
	return []
func apply(data: Dictionary) -> void:
	for key in home:home[key] = float(data.home[key])
	# Older stage saves supplied the plug with the cable, before its socket existed.
	for key in home:
		if not _socket_ready(key):home[key] = 0.0
		_draw(key)

func _slack(key: String, piece: Node3D) -> void:
	var sign_x: float = places[key].spec.connector
	var a := Vector3(1.36*sign_x-.83,2.75,.54)
	var b := _connector(key,places[key].sid)*Vector3(0,-.011,0)
	var mid := (a+b)*.5+Vector3.DOWN*sqrt(maxf(0,.04-a.distance_squared_to(b)*.25))
	for i in 2:
		var name := "Lead"+str(i)
		var link := piece.get_node_or_null(name) as MeshInstance3D
		if link==null:
			link=MeshInstance3D.new()
			link.name=name
			link.mesh=CylinderMesh.new()
			link.mesh.top_radius=.009
			link.mesh.bottom_radius=.009
			link.material_override=game.material(Color("302d29"),.65)
			piece.add_child(link)
		link.visible=home[key]>0
		var start := a if i==0 else mid
		var end := mid if i==0 else b
		link.mesh.height=start.distance_to(end)
		link.transform=piece.transform.affine_inverse()*Transform3D(Basis(Quaternion(Vector3.UP,(end-start).normalized())),(start+end)*.5)
