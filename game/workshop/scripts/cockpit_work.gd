extends CraneParticipant
## Bench gear trains and the short manual coast on the lift's fixed track.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Sweep = preload("res://scripts/motion_sweep.gd")
const FRAME = "cockpit_frame"
const TRACK = "floor_track"
# Rear beam centre. The wheels touch at design height 12.350.
var ride: RefCounted
var rest: Vector3
var jobs := {}
var made := {}
var gates := {}
var fixtures := {}
var grip := ""
var stroke := 0.0
var coast := {}
var track: Node3D
var distance_rolled := 0.0
var lamps: Array[MeshInstance3D] = []
var blink := 0.0
var rotor_angle := 0.0
var cabin_light: OmniLight3D
var lit_lens: MeshInstance3D
var rotor: MeshInstance3D
var landing := 0.0
var ears := {}

func setup(workshop: Node, lift: Node = null) -> void:
	game = workshop
	equipment_id = "cockpit_work"
	if lift==null or not game.model.assemblies.has(FRAME):return
	for owner in game.model.assemblies:
		var spec: Dictionary = game.runtime.definition(owner)
		if not spec.has("cockpit_actions"):continue
		gates[owner] = spec.cockpit_gates
		for key in spec.cockpit_actions:
			jobs[key] = spec.cockpit_actions[key].duplicate()
			jobs[key].owner = owner
		for sid in spec.slots:
			if spec.slots[sid].has("hand_hold"):ears[sid] = spec.slots[sid].hand_hold
			if spec.slots[sid].has("accepts") or sid.begins_with("stick_") or sid.begins_with("screen_") or sid in ["pilot_door","door_springs"]:
				game.runtime.mounted_poses[owner+"."+sid] = _pose.bind(owner,sid)
	if game.model.assemblies.has("pedal_plate"):
		game.runtime.mounted_poses["pedal_plate.CH-798__001"] = _lead_pose
	resting_place(TRACK,FRAME,Transform3D.IDENTITY,Vector3(2.1,.6,2),_track_error)
	track = game.stations[TRACK]
	lift.dock_track(track)
	ride = preload("res://scripts/cockpit_ride.gd").new(self,lift)
	cabin_light = OmniLight3D.new()
	cabin_light.light_color = Color("fff2cf")
	cabin_light.omni_range = 2.1
	cabin_light.visible = false
	track.add_child(cabin_light)
	rest = track.global_position-Vector3.UP*.02
	for i in 2:
		var z := rest.z-1.3*i
		_fixture("stand"+str(i),Vector3(rest.x,.09,z),Vector3(.94,.18,.18),"slate")
		for j in 2:
			var shape := Shape.new()
			var x := .22*(2*j-1)
			var points := [Vector3(-.09,-.02,-.115),Vector3(-.09,.02,-.115),Vector3(-.09,.02,.115)]
			shape.prism(points,Vector3.RIGHT*.18,"yellow")
			var key := "wedge"+str(i*2+j)
			fixtures[key] = shape.commit(self,key)
			fixtures[key].position = Vector3(rest.x+x,.20,z)
	for sign_x in [1,-1]:
		var lamp := MeshInstance3D.new()
		var lens := SphereMesh.new()
		lens.radius = .007
		lens.height = .014
		lamp.mesh = lens
		lamp.material_override = game.material(Color("71f58f"),0,true)
		track.add_child(lamp)
		lamp.position = Vector3(.2325*sign_x,.016,-.756)
		lamps.append(lamp)
	_update_track()

func _fixture(key: String, at: Vector3, size: Vector3, finish: String) -> void:
	var shape := Shape.new()
	shape.box(Transform3D.IDENTITY,size,finish)
	fixtures[key] = shape.commit(self,key)
	fixtures[key].position = at

func _progress(key: String) -> float:
	return 1.0 if made.has(key) else stroke if key == grip else 0.0

func _roll() -> float:
	if made.has("roll"):return .15
	if grip!="roll":return distance_rolled
	return lerpf(distance_rolled,.15,clampf((stroke-.2)*1.25,0,1))

func _update_track() -> void:
	if track==null:return
	var active: bool = game.model.assemblies[FRAME].location=="station:"+TRACK
	for i in lamps.size():
		var slots: Dictionary = game.model.assemblies[FRAME].slots
		lamps[i].visible = active and blink<.45 and not slots["CH-467__00"+str(i+1)].is_empty() and slots["CH-472__001"].is_empty()
	# The last wedge supports the beam until it clears the stand. A short
	# free fall and tyre rebound make the moment of contact distinct.
	var height := 0.0 if made.has("wedge3") else .02
	if landing>0:
		var elapsed := .19-landing
		height = maxf(0,.02-4.905*elapsed*elapsed)
		if elapsed>.064:height = .004*sin(PI*(elapsed-.064)/.126)
	var at: Vector3 = rest + Vector3.UP*(height-ride.drop()) + Vector3.BACK*(_roll()+ride.distance)
	track.set_meta("crossing",ride.distance>0 and not made.has("ride"))
	track.set_meta("latched",made.has("ride"))
	track.set_meta("shut",made.has("final_shut"))
	if made.has("ride"):at.y += ride.lift.height-ride.lift.data.head[0]
	track.global_position = at
	for key in fixtures:
		var mesh: MeshInstance3D = fixtures[key]
		mesh.visible = active and not made.has(key)
		var wedge: bool = key.begins_with("wedge")
		var index := int(key.right(1))
		mesh.position.z = rest.z-1.3*(index/2 if wedge else index)-_progress(key)*(.32 if wedge else .65)

func _available(cmd: String) -> bool:
	if made.has(cmd):return false
	if cmd=="final_shut" and ride.sitting:return false
	if cmd.begins_with("power_") and ride.sitting:return false
	var job: Dictionary = jobs[cmd]
	var owner: String = job.owner
	var a: Dictionary = game.model.assemblies[owner]
	if a.location!="station:"+game.runtime.definition(owner).only_station:return false
	for key in game.runtime.definition(owner).cockpit_actions:
		if key==cmd:break
		if not made.has(key):return false
	return job.requires.all(func(s):return not a.slots[s].is_empty())

func _mesh(id: String, target: String) -> MeshInstance3D:
	if fixtures.has(target):return fixtures[target]
	for owner in game.runtime.descendants(id):
		for mesh in game.runtime.node(owner).get_children():
			var sid := str(mesh.get_meta("slot_id",""))
			if mesh is MeshInstance3D and (sid==target or sid.get_slice("__",0)==target):return mesh
	return null

func controls() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	for key in jobs:
		if not _available(key):continue
		var job: Dictionary = jobs[key]
		var from: String = "pilot_door" if key.begins_with("eye_") else "chest_base" if key.begins_with("power_") else job.owner
		var mesh := _mesh(from,job.target)
		if key.begins_with("eye_"):
			if game.model.assemblies.pilot_door.location!="station:pilot_door_rack":continue
			_eyes()
			mesh = eyes[key]
		if mesh==null:continue
		var point := mesh.global_transform*mesh.mesh.get_aabb().get_center()
		var allowed := []
		for owner in game.runtime.descendants(job.owner):allowed.append(game.assembly_node(owner))
		if key.begins_with("tight:") or key.begins_with("live_") or key.begins_with("lower_"):
			point.x = rest.x+(.36 if point.x>rest.x else -.36)
		if key.begins_with("eye_"):
			point = mesh.global_transform*Vector3(0,0,-.054)
			allowed = [game.runtime.node("pilot_door")]
		if key.begins_with("power_"):allowed.append(game.runtime.node("chest_base"))
		if key=="plug":point = mesh.global_transform*Vector3(0,0,.078)
		if job.target=="CH-413":point += game.runtime.node(job.owner).global_basis.z*.083
		if job.target=="CH-409":point -= game.runtime.node(job.owner).global_basis.x*.05
		# The mesh centre is in the magnet. Grip the far edge of the ring.
		if job.target=="CH-426":point = mesh.global_transform*Vector3(-.033,0,0)
		if job.target=="CH-468":point.y += .034
		if job.has("axis"):point += game.runtime.node(job.owner).global_basis*AssemblyRuntime.vec(job.axis)*job.grip
		if job.target.begins_with("CH-474"):point.y += .022
		if job.target.begins_with("stand"):point.z -= .09
		if job.target.begins_with("wedge"):point.z -= .11
		var label := str(job.verb).split(" the ")[-1].capitalize()
		if key=="roll":label = "Brake release"
		if key=="ride":
			if not ride.sitting:
				point += Vector3(.185,.09,-.04)
				entries.append(control_entry(mesh,key,"Pilot’s seat",.24,{"input":"use","verb":"Sit","point":point,"allowed":allowed,"outline":true,"success_toast":false}))
			continue
		entries.append(control_entry(mesh,key,label,.045,{"input":"drag","drag_verb":job.verb.get_slice(" ",0),
			"point":point,"on_build":job.owner,"on_work":job.owner!=FRAME,"allowed":allowed,"outline":true}))
	return entries

func _track_error(_id: String) -> String:
	return EquipmentRegistry.gate_error(game,FRAME,game.runtime.definition(FRAME).root_slot)

func request(action: String) -> String:
	var reason := action_error(action)
	if reason=="" and action=="ride":ride.sit()
	return reason

func action_error(action: String) -> String:
	if action.begins_with("wedge"):
		var reason := _track_error(FRAME)
		if not reason.is_empty():return reason
	if game.hands.occupied():return Refusal.HANDS_FULL
	if rise>0:return "Wait for the door"
	if action=="final_shut" and ride.sitting:return "Climb out"
	if action in ["door_shut","final_shut","door_open"]:
		if _crane().uid=="pilot_door" and _crane().attached_count()>0:return Refusal.MAGNETS_OFF
		var at := track.to_local(game.player.global_position)
		if absf(at.x)<.75 and at.z<.2 and at.z> -3.25:return "Step aside"
	if action=="ride" and _available(action):return ride.ready_error()
	return "" if jobs.has(action) and _available(action) else "Already there"

func placement_error(owner: String, sid: String) -> String:
	if owner==FRAME and sid.begins_with("screen_") and rise>0:return "Wait for the door"
	if owner==FRAME and ears.has(sid) and game.model.assemblies[sid].location=="held":return _stock_error(sid)
	var key: String = gates.get(owner,{}).get(sid,"")
	if not key.is_empty() and not made.has(key):return ask(key,jobs[key].verb)
	return ""

# One hand braces the ear, the other uses pocket hardware. Derive the
# hold from the fitted bolts so a reload resumes at the same bite.
func _stock_error(ear: String) -> String:
	var slots: Dictionary = game.model.assemblies[FRAME].slots
	var hold: Dictionary = ears[ear]
	var empty := func(s):return slots[s].is_empty()
	if game.model.count_at("w-16","pocket")<hold.washers.filter(empty).size():return "Pocket M16 washers"
	if game.model.count_at("h-16040","pocket")<hold.bolts.filter(empty).size()-2:return "Pocket M16 bolts"
	return ""

func hand_payload() -> String:
	if ears.is_empty():return ""
	var slots: Dictionary = game.model.assemblies[FRAME].slots
	if not slots["plain_1"].is_empty():return ""
	for ear in ears:
		if slots[ear].is_empty():continue
		if ears[ear].bolts.filter(func(s):return not slots[s].is_empty()).size()>=2:continue
		# Older saves may still need a trip to the drawers.
		if _stock_error(ear).is_empty():return ear
	return ""

func drop() -> Dictionary:
	if hand_payload().is_empty():return super()
	return {"handled":true,"error":"Start two ear bolts"}

func brace_point() -> Vector3:
	return game.runtime.node(hand_payload()).global_position

func busy_reason(subject: String) -> String:
	var owner := subject.trim_prefix("build:")
	if not subject.begins_with("build:") or not gates.has(owner):return ""
	if ears.has(owner) and game.model.milestone(owner,"ready") and game.model.assemblies[owner].location.begins_with("station:"):
		return _stock_error(owner)
	if owner==FRAME and game.model.assemblies[owner].location=="station:"+TRACK:return "On the track"
	for key in game.runtime.definition(owner).cockpit_actions:
		if _available(key):return ask(key,jobs[key].verb)
	return ""

func manual_commands() -> Array:return jobs.keys()
func command_label(action: String, _task: String = "") -> String:return jobs.get(action,{}).get("verb","")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:return made.has(condition.get("turned",""))
func manual_control_entries(objective: Dictionary) -> Array[Dictionary]:
	return controls().filter(func(e):return e.action==objective.command)
func way_controls(way: Array) -> Array[Dictionary]:
	return controls().filter(func(e):return e.action in way)

func _direction(key: String) -> Vector2:
	var job: Dictionary = jobs[key]
	if job.has("linear"):
		var mesh := _mesh(job.owner,job.target)
		var start := mesh.global_transform*mesh.mesh.get_aabb().get_center()
		return stroke_direction(start,game.runtime.node(job.owner).global_basis*(-AssemblyRuntime.vec(job.linear)))
	if key.begins_with("tap") or key.begins_with("press") or key in ["pin","shut"]:return Vector2.DOWN
	if key.begins_with("power_"):return Vector2.UP
	if key=="plug":
		var mesh := _mesh(FRAME,"CH-798")
		return stroke_direction(mesh.global_position,Vector3.BACK*.035)
	if key=="main_drop":return Vector2.DOWN
	if key.begins_with("sill_"):return Vector2.DOWN
	if key.begins_with("tip_") or key.begins_with("feed_"):return Vector2.UP
	if key in ["door_shut","final_shut"]:return Vector2.DOWN
	if key.begins_with("lower_"):return Vector2.DOWN
	if key.begins_with("live_"):return Vector2.UP
	if key=="light":return Vector2.UP
	if key.begins_with("pull"):return Vector2.UP
	if key.begins_with("wedge") or key.begins_with("stand"):
		return stroke_direction(fixtures[key].global_position,Vector3.FORWARD*.05)
	if key=="roll":
		var handle := _mesh(FRAME,"CH-468")
		var point := handle.global_transform*handle.mesh.get_aabb().get_center()
		return stroke_direction(point,Vector3.UP*.026 if stroke<.2 else Vector3.BACK*.15)
	return Vector2.RIGHT

func refresh_ghost() -> void:
	var guide = game.get("manual_control_guidance")
	if guide!=null and guide.machine==self:
		for entry in manual_control_entries(guide.objective):
			show_arrows(entry.point,_direction(entry.action),false,stroke>=1)
			return
	clear_arrows()

func drag(action: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(action).is_empty():return
	if grip!=action:
		stroke = 0
		grip = action
	var distance := 54.0 if action.begins_with("lock") or action.begins_with("tap") else 155.0
	var limit := .2 if action=="roll" and stroke<.2 else 1.0
	stroke = linear_stroke(stroke,motion,_direction(action),85.0 if jobs[action].has("linear") else distance,limit)
	_draw()
	if stroke>=1.0 and action!="roll":
		if action=="wedge3":landing = .19
		work(jobs[action].owner,action)

func work(owner: String, command: String) -> void:
	if not jobs.has(command) or owner!=jobs[command].owner or not _available(command):return
	if command=="final_shut" and game.model.assemblies[FRAME].location=="station:"+TRACK:
		var error: String = game.model.station_to_support(FRAME,TRACK,"cockpit_passed")
		if error.is_empty():
			error = game.model.install_supported("chest_base",FRAME,FRAME,"cockpit_passed").get("error","")
			if not error.is_empty():game.model.support_to_station(FRAME,"cockpit_passed",TRACK)
		if not error.is_empty():
			game.hud.toast(error)
			return
		game.mount_build(FRAME)
	made[command] = true
	if command=="ride":ride.distance = ride.TRAVEL
	if command=="door_open" and grip==command:rise = 1.0
	if command.begins_with("flick"):coast[owner] = 1.0
	grip = ""
	stroke = 0
	_draw()

func physics(delta: float) -> void:
	if game.paused or track==null:return
	ride.physics(delta)
	if rise>0:
		rise = maxf(0,rise-delta/1.25)
		_draw()
	landing = maxf(0,landing-delta)
	if game.model.assemblies[FRAME].location=="station:"+TRACK:blink = fmod(blink+delta,1.0)
	if not grip.is_empty():
		var held: Dictionary = game.desktop_input.dragged()
		if held.get("controller")!=self or held.get("action")!=grip:
			if grip=="roll" and stroke>=1.0:work(FRAME,grip)
			else:
				if grip=="roll":distance_rolled = _roll()
				grip = ""
				stroke = 0
				_draw()
	if made.has("light") and game.model.kept_out(FRAME).is_empty():
		rotor_angle = fmod(rotor_angle+delta*14,TAU)
		_spin_fan()
		if not is_instance_valid(lit_lens):_switch_light()
	elif cabin_light.visible:cabin_light.visible = false
	for owner in coast.keys():
		coast[owner] = maxf(0,coast[owner]-delta*.45)
		if owner==FRAME:
			rotor_angle = fmod(rotor_angle+delta*18*coast[owner],TAU)
			_spin_fan()
		else:_show(owner)
		if coast[owner]<=0:coast.erase(owner)
	_update_track()

func _spin_fan() -> void:
	if not is_instance_valid(rotor):rotor = _mesh(FRAME,"CH-533")
	if rotor!=null:rotor.transform = _pose(FRAME,"CH-533__001")

func _switch_light() -> void:
	if cabin_light==null:return
	cabin_light.visible = made.has("light") and game.model.kept_out(FRAME).is_empty()
	if not cabin_light.visible:
		if is_instance_valid(lit_lens):lit_lens.material_override = null
		lit_lens = null
		return
	lit_lens = _mesh(FRAME,"CH-543")
	if lit_lens!=null:
		lit_lens.material_override = game.material(Color("fff2cf"),0,true)
		cabin_light.global_position = lit_lens.global_position-Vector3.UP*.065

# Keep the two sensor ends in place as the slack runs out at the floor socket.
func _lead_pose() -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose("pedal_plate","CH-798__001",false)
	if game.model.assemblies.pedal_plate.parent==FRAME:
		var slack := .035*(1.0-_progress("plug"))
		pose.origin.z -= slack*.5
		pose.basis = Basis.from_scale(Vector3(1,1,1-slack/.17677))*pose.basis
	return pose

# In the rear beam's axes the hinge runs through (0,1.836,-1.43).
const HINGE = Vector3(0,1.836,-1.43)
const FOOT = Vector3(0,1.316,-1.467)
const FORK = Vector3(0,1.874,-1.456)
var rise := 0.0

func _opening() -> float:
	if made.has("door_open"):return (1-rise)*(1-_progress("final_shut"))
	return 1-_progress("door_shut")

func _hinged() -> Transform3D:
	var turn := Basis(Vector3.RIGHT,PI*.5*_opening())
	return Transform3D(turn,HINGE-turn*HINGE)

func _spring(rod: bool) -> Transform3D:
	var foot := _hinged()*FOOT
	var turn := Basis(Quaternion((FORK-FOOT).normalized(),(FORK-foot).normalized()))
	return Transform3D(turn,FORK-turn*FORK if rod else foot-turn*FOOT)

var eyes := {}
func _eyes() -> void:
	if not game.model.assemblies.has("pilot_door"):return
	var door: Node3D = game.runtime.node("pilot_door")
	for i in [1,2]:
		var key := "eye_"+str(i)
		if not eyes.has(key):
			var shape := Shape.new()
			shape.rod(Vector3(0,0,.015),Vector3(0,0,-.028),.009,"steel")
			var points := []
			for k in 17:points.append(Vector3(.028*sin(k*PI/8),0,-.054+.028*cos(k*PI/8)))
			shape.tube(points,.007,"yellow")
			eyes[key] = shape.commit(door,key)
		var eye: Node3D = eyes[key]
		var t := _progress(key)
		eye.visible = (t>0 or _available(key)) and not game.model.milestone(FRAME,"pinned")
		eye.position = Vector3(.96*(i-1),-.0795,-.055-.025*(1-t))
		eye.rotation.z = TAU*t

# Keep one end at the lintel as the long leg of the lead swings.
var lintel_tail: MeshInstance3D
func _slack() -> void:
	if is_instance_valid(lintel_tail):lintel_tail.queue_free()
	if game.model.assemblies[FRAME].slots.get("CH-688__001","")=="":return
	var socket := Vector3(0,1.856,-1.3452)
	var plug := _hinged()*Vector3(-.34,1.484,-1.296)
	var points := []
	for i in 13:
		var t := i/12.0
		points.append(plug.lerp(socket,t)+Vector3(.02,-.08,.035)*sin(PI*t))
	var shape := Shape.new()
	shape.tube(points,.004,"red")
	lintel_tail = shape.commit(track,"LintelLead")

func _door_parts() -> void:
	_slack()
	_eyes()
	if not game.model.assemblies.has("pilot_door"):return
	for id in ["pilot_door","door_springs","screen_main"]:
		if game.model.assemblies[id].parent!=FRAME:continue
		game.runtime.node(id).global_transform = game.runtime.slot_pose(FRAME,id)
		game.equipment.get_equipment("cockpit_bench")._show(id)

## The door leaves its rack edge first, straight up between the rack's posts.
func source_rests() -> Array[RID]:
	var rests: Array[RID] = hardware.duplicate()
	Sweep.collect_rids(game.equipment.get_equipment("cockpit_bench").door_rack,rests)
	return rests

func source_error(_uid: String = "") -> String:
	return "" if made.has("eye_2") else "Fit both eyes"

func receiving_error(_uid: String = "", _destination: String = "") -> String:
	return source_error()

func support_secured(_uid: String = "", model: AssemblyModel = null, _state: Dictionary = {}) -> bool:
	var candidate: AssemblyModel = model if model!=null else game.model
	return candidate.milestone(FRAME,"pinned")

func detach_error(owner: String, milestone: String = "") -> String:
	if owner==FRAME and milestone=="pinned" and not support_secured():return "Pin both springs"
	return ""

func retention_error(_uid: String = "") -> String:
	return "Pin both springs"

# The coiled run already belongs to the base. Free just the last metre
# and carry the assembled three-piece plug to the outside of CH-522.
var tails := {}
func _power() -> void:
	for i in [1,2]:
		var key := "power_"+str(i)
		var amount := _progress(key)
		if tails.has(i):tails[i].visible = amount>0
		var side := 1 if i==1 else -1
		var root: Node3D = game.runtime.node("chest_base")
		var turn := Basis(Vector3.UP,side*PI*.5*smoothstep(.55,1,amount))
		var start := Vector3(side*1.03,12.70,.534)
		var end := Vector3(side*.714,13.10,-.2)
		var via := Vector3(side*.88,13.10,-.2)
		var contact := start.lerp(via,smoothstep(0,.78,amount)).lerp(end,smoothstep(.78,1,amount))
		var pose := Transform3D(turn,contact-turn*start)
		var frame: Transform3D = game.runtime.source_to_local("chest_base")
		for part in ["A","B","C"]:
			var uid: String = "CH-199-"+part+"__00"+str(i+7)
			var mesh := _mesh("chest_base",uid)
			if mesh!=null:mesh.transform = frame*pose*game.runtime.sources[uid].transform
		if amount<=0:continue
		var route := []
		var a := Vector3(side*1.03,12.70,.545)
		var b := pose*a
		for k in 17:
			var t := k/16.0
			route.append(frame*(a.lerp(b,t)+Vector3(.09*side,-.14,.07)*sin(PI*t)*amount))
		var shape := Shape.new()
		shape.tube(route,.011,"red")
		if tails.has(i):tails[i].queue_free()
		tails[i] = shape.commit(root,"CockpitLead"+str(i))

func _draw() -> void:
	if made.has("ride"):_power()
	_door_parts()
	for sid in ["stick_1","stick_2","screen_1","screen_2","screen_3","screen_4"]:
		if game.model.assemblies.has(sid) and game.model.assemblies[sid].parent==FRAME:
			game.runtime.node(sid).global_transform = game.runtime.slot_pose(FRAME,sid)
			if sid.begins_with("screen_"):game.equipment.get_equipment("cockpit_bench")._show(sid)
	if game.model.assemblies.has("pedal_plate") and game.model.assemblies.pedal_plate.parent==FRAME:
		var lead := _mesh("pedal_plate","CH-798")
		if lead!=null:lead.transform = _lead_pose()
	_update_track()
	if made.has("light") or is_instance_valid(lit_lens):_switch_light()
	for owner in gates:_show(owner)

func _show(owner: String) -> void:
	for mesh in game.runtime.node(owner).get_children():
		if mesh is MeshInstance3D and mesh.has_meta("slot_id"):
			mesh.transform = _pose(owner,mesh.get_meta("slot_id"))

func _pose(owner: String, sid: String) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(owner,sid,false)
	var fitting := "fit:"+sid
	if jobs.has(fitting):
		var left := 1.0-_progress(fitting)
		pose.origin += AssemblyRuntime.vec(jobs[fitting].linear)*left
		if sid.begins_with("CH-417"):pose.basis = Basis(Vector3.RIGHT,-TAU*left)*pose.basis
	var family := sid.get_slice("__",0)
	if owner==FRAME:
		if sid in ["screen_1","screen_2"]:
			pose.origin.y += .045*(1-_progress("sill_"+sid.right(1)))
		if sid in ["screen_3","screen_4"]:
			var angle := (.37 if sid=="screen_3" else -.37)*(1-_progress("tip_"+sid.right(1)))
			var pivot := pose.origin-Vector3.UP*.538
			var tilt := Basis(Vector3.BACK,angle)
			return Transform3D(tilt,pivot-tilt*pivot)*pose
		if sid=="screen_main":
			pose.origin.y += .02*(1-_progress("main_drop"))
			return _hinged()*pose
		if family=="CH-688":return _hinged()*pose
		if sid=="pilot_door":return _hinged()*pose
		if sid=="door_springs":return _spring(true)*pose
		if (family in ["CH-641","R-10"] and pose.origin.y<1.7):return _hinged()*pose
		if sid.begins_with("stick_"):pose.origin.y += .024*(1-_progress("lower_"+sid.right(1)))
		if jobs.has("tight:"+sid):
			var left := 1.0-_progress("tight:"+sid)
			pose.origin.x -= signf(pose.origin.x)*.005*left
			pose.basis = Basis(Vector3.RIGHT,TAU*left)*pose.basis
		if family=="CH-778-C":
			var loose := .03*(1-_progress("live_"+sid.right(1)))
			pose.origin.y -= loose*.5
			pose.basis = Basis.from_scale(Vector3(1,1+loose/.1,1))*pose.basis
		if family=="CH-543":
			var left := 1.0-_progress("lens")
			pose.basis = Basis(Vector3.UP,-PI*.5*left)*pose.basis
			pose.origin.y -= .018*left
			if grip=="light":pose.origin.y += stroke*.009
		if family=="CH-533":
			pose.basis = Basis(Vector3.BACK,rotor_angle+(stroke*TAU if grip=="flick_fan" else 0.0))*pose.basis
		if family in ["CH-523","CH-535","CH-561"]:
			var key := "lock:"+sid
			var axis := AssemblyRuntime.vec(jobs[key].axis)
			var left := 1.0-_progress(key)
			pose.basis = Basis(axis,-TAU*jobs[key].turns*left)*pose.basis
			pose.origin += axis*.008*left
		if family=="CH-474":
			var t := _progress("turn:"+sid.right(3))
			pose.basis = Basis(Vector3.UP,(t-1)*PI/2)*pose.basis
			pose.origin.y += .008*(1-t)
		if family=="CH-476":pose.origin.y += .035*(1-_progress("shut"))
		if family=="CH-468" and grip=="roll":pose.origin.y += .026*minf(1,stroke*5)
		if family=="D-20100":pose.origin.y += .025*(1-_progress("pin"))
		return pose
	# Only the running gear shares wheel motion. Rail attachments stay rigid.
	if owner not in ["plain_1","plain_2","drive_1","drive_2","rim_1","rim_2"]:return pose
	var n := owner.right(1)
	var drive := owner.begins_with("drive")
	var rolling: float = (_roll()+ride.distance)/.09 if game.model.top_level(owner)==FRAME else 0.0
	var angle := rolling + TAU*_progress("spin"+n)
	if n=="2":angle -= 2*rolling
	if grip=="rock"+n:angle += .18*sin(stroke*TAU)
	if grip=="pull"+n:angle += TAU*stroke
	if owner.begins_with("plain"):
		angle = rolling+TAU*(_progress("flick"+n)-4*pow(coast.get(owner,0.0),2))
		if n=="2":angle = -angle
		if family not in ["CH-412","CH-413"]:return pose
	if owner.begins_with("rim"):
		if family=="CH-413":pose.origin.x += .02*(1-_progress("tap"+n))
	if drive:
		var release := stroke if grip=="pull"+n or grip=="roll" else 0.0
		if family=="CH-426":pose.origin.x -= release*.015
		if family=="CH-423":pose.origin.x -= release*.0005
		if family=="CH-425":pose.origin.x -= .01*(1-_progress("press"+n))
		if family=="CH-424":
			var extra := .01*(1-_progress("press"+n))
			pose.origin.x -= extra*.5
			pose.basis = Basis.from_scale(Vector3(1+extra/.02,1,1))*pose.basis
		if family in ["CH-407","CH-408"]:angle = -4.4*(angle+(TAU*_progress("mesh")/20 if n=="1" else 0.0))
		elif family in ["CH-409","CH-419","CH-420","CH-422"]:angle = 20*angle+TAU*_progress("mesh")
		elif family not in ["CH-414","CH-415","CH-416","CH-417"]:return pose
	var rotation := Basis(Vector3.RIGHT,angle)
	if drive and family=="CH-414":
		var pivot := Vector3(0,-.086,0)
		pose.origin = pivot+rotation*(pose.origin-pivot)
	if owner.begins_with("rim") and family=="H-06025":pose.origin = rotation*pose.origin
	pose.basis = rotation*pose.basis
	return pose

func capture() -> Dictionary:return {"ride":ride.capture() if ride!=null else {},"made":made.keys(),"grip":grip,"stroke":stroke,"distance":distance_rolled}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid cockpit movement."]
	if not data is Dictionary or not data.get("made") is Array or not data.get("grip") is String:return bad
	if not PoseCodec.number(data.get("stroke")) or data.stroke<0 or data.stroke>1:return bad
	if not PoseCodec.number(data.get("distance")) or data.distance<0 or data.distance>.15:return bad
	if ride!=null and data.has("ride"):
		if not data.ride is Dictionary or not ride.valid(data.ride):return bad
		if (data.ride.distance==ride.TRAVEL)!=data.made.has("ride"):return bad
		if (data.ride.distance>0 or data.ride.sitting) and not data.made.has("door_shut"):return bad
	var model := candidate if candidate!=null else game.model as AssemblyModel
	var seen := {}
	for cmd in data.made+([] if data.grip.is_empty() else [data.grip]):
		if not jobs.has(cmd) or seen.has(cmd):return bad
		var owner: String = jobs[cmd].owner
		for prev in game.runtime.definition(owner).cockpit_actions:
			if prev==cmd:break
			if not seen.has(prev):return bad
		for slot in jobs[cmd].requires:
			if model.assemblies[owner].slots[slot].is_empty():return bad
		seen[cmd] = true
	return []

func apply(data: Dictionary) -> void:
	made.clear()
	if ride!=null:ride.apply(data.get("ride",{"distance":0,"sitting":false,"yaw":0,"pitch":-.28}))
	for cmd in data.made:made[cmd] = true
	grip = data.grip
	stroke = data.stroke
	distance_rolled = data.distance
	rise = 0
	landing = 0
	coast.clear()
	_draw()
