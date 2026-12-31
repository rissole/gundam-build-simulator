extends "res://tests/kit/harness.gd"
## Resolve the production chapter rows in one fresh world. No stage supply,
## manual advance, save files or simulated completion.
const Motion = preload("res://scripts/hand_motion.gd")
const Access = preload("res://tests/kit/page_access.gd")
const CHAPTERS = ["chest_neck","chest_neck_walls","cockpit_seat","cockpit_pedals"]
var game: Node
var access: Access
var stock := {}
var used := {}
var fitted := {}
var prior_loads := []
var wound := {}
var pending := {}
var faults: Array[String] = []
var label := ""
var pages := 0

func _initialize():call_deferred("run")

func run():
	game = instantiate_workshop(self)
	await frames(2)
	var room = game.equipment.get_equipment("orientation")
	for node in room._hidden:node.visible = room._hidden[node]
	room._hidden.clear()
	# Project the six leg loads and their retracting stands as gone.
	# Their model ownership stays untouched. Query in this physics frame.
	var crane = game.equipment.get_equipment("service_crane")
	var stands = crane.layout.stands
	var supports: Array = game.model.slot_definition("chest_gear","WG-11__001").requires_state.all
	for uid in crane.stock_bodies:
		var record: Dictionary = game.leg_content.equipment.parts.get(uid,{})
		if record.get("owner") not in ["left_leg","right_leg"] or record.slot not in ["shin","fork","spar"]:continue
		var prior := {"owner":record.owner,"slot":record.slot}
		prior_loads.append(prior)
		if record.slot!="shin":expect(prior in supports,"trestles wait for "+uid)
		var load: Node = crane.stock_bodies[uid]
		load.collision_layer = 0
		for child in load.find_children("*","CollisionObject3D",true,false):child.collision_layer = 0
		if stands.stands.has(record.support):stands._set_solid(stands.stands[record.support],false,true)
	expect(prior_loads.size()==6,"both legs have taken shin, fork and spar")
	access = Access.new(game)
	for action in Motion.ROWS:
		var row: Dictionary = Motion.ROWS[action]
		match Motion.input_for(row):
			"spin":
				if row.turns is String:
					if row.turns!="slot":fault(action,"missing turns")
				elif not is_finite(row.turns) or row.turns<=0:fault(action,"invalid turns")
			"drag":
				if not row.get("axis") is Vector2 or not row.axis.is_finite():fault(action,"invalid direction")
				if row.get("pixels",row.get("trigger",0))<=0 or row.get("rate",1)<=0:fault(action,"invalid travel or resistance")
			"click","carry":pass
			_:fault(action,"unknown input")
	for cmd in Motion.PEDALS:
		if not Motion.ROWS.has(Motion.PEDALS[cmd]):fault(cmd,"unknown pedal motion")
	var chapters: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/manual-chapters.json")).chapters
	for id in CHAPTERS:
		var before := pages
		for chapter in chapters:
			if chapter.id!=id:continue
			for step in chapter.steps:
				pages += 1
				label = "%s %d · %s"%[id,pages-before,step[0]]
				check_page(step[0],int(step[1]))
		expect(pages>before,"%s · %d pages"%[id,pages-before])
	for owner in fitted:
		for sid in game.runtime.definition(owner).slots:
			if not fitted[owner].has(sid):faults.append(owner+" · "+sid+" · no page")
	for owner in pending:faults.append(owner+" · "+pending[owner]+" · never unhooked")
	for problem in faults:expect(false,problem)
	expect(faults.is_empty(),"%d pages · %d shelf kinds"%[pages,stock.size()])
	var passed := checks.all(func(c):return c.passed)
	print("CHEST_PAGES ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func fault(part: String,reason: String):
	faults.append("%s · %s · %s"%[label,part,reason])

func frame(owner: String) -> Transform3D:
	var d: Dictionary = game.runtime.definition(owner)
	if d.has("only_station") and game.stations.has(d.only_station):
		return game.stations[d.only_station].global_transform*game.station_hold(owner)
	var beds: Dictionary = game.equipment.get_equipment("chest_trestles").data.builds
	if beds.has(owner) and game.model.assemblies[owner].location=="support:"+beds[owner].bed:
		return game.runtime.node(owner).global_transform
	fault(owner,"no named support")
	return Transform3D.IDENTITY

func shelf(kind: String, sid: String, root_piece: bool):
	var rack: Dictionary = game.leg_content.equipment.parts.get(sid,{})
	if not rack.is_empty():
		if game.model.items[sid].location!="support:"+rack.support or game.model.items[sid].kind!=kind:fault(sid,"wrong crane rack")
	elif not root_piece:
		used[kind] = used.get(kind,0)+1
		if game.model.count_at(kind,"bin")<used[kind]:fault(sid,"short of "+kind)
	if stock.has(kind):return
	stock[kind] = true
	var bin: Node3D = game.bins.get(kind)
	if bin==null or bin.get_meta("bin_kind","")!=kind:
		fault(sid,"wrong shelf for "+kind)
		return
	var point: Vector3 = game.storage.aim_point(bin)
	if not access.reaches(point,bin):fault(sid,"no shelf aim for "+kind+" at "+str(point))

func instruction(words: String) -> bool:
	var first := words.get_slice(" ",0).to_lower()
	return first in ["carry","lower","hold","crane","screw","lay","slide","push","set","close",
		"hang","bolt","turn","stretch","clip","hook","pull","stack","drop","lift","snap","slip",
		"mesh","plug","press","wind","tap","fit","tighten","raise","place","thread","jerk","sit",
		"release","attach","fasten","open","insert","drive","squeeze","pump"] and words.contains(" ") and not words.contains("+Z") and not words.contains("positive-X")

func check_page(owner: String,index: int):
	if not game.model.assemblies.has(owner):fault(owner,"unknown build");return
	var d: Dictionary = game.runtime.definition(owner)
	if index<0 or index>=d.manual.size():fault(owner,"missing page");return
	var page: Dictionary = d.manual[index]
	label += " · "+page.title
	if not instruction(page.get("goal","")):fault(owner,"check goal verb and object")
	var at := frame(owner)
	var seen: Dictionary = fitted.get_or_add(owner,{})
	if index==0 and d.has("root_slot"):
		seen[d.root_slot] = true
		shelf(d.slots[d.root_slot].accepts,d.root_slot,true)
	var cued := []
	for obj in page.get("objectives",[]):
		if obj.get("op") not in ["fit","seat","operate"]:fault(owner,"unknown objective");continue
		if obj.op=="operate":
			control(owner,obj,at,seen)
			continue
		var group: Array = [obj.get("slot","")] if obj.op=="seat" else obj.get("slots",[])
		if group.is_empty():fault(owner,"no cue for "+obj.op)
		for sid in group:
			if not d.slots.has(sid):fault(sid,"unknown slot");continue
			var slot: Dictionary = d.slots[sid]
			for prior in slot.requires:
				if not seen.has(prior):fault(sid,"requires "+prior+" before its cue")
			if seen.has(sid):fault(sid,"already fitted")
			part(owner,sid,slot,at)
		for sid in group:
			seen[sid] = true
			cued.append(sid)
	if cued!=page.slots or page.get("objectives",[]).is_empty():fault(str(page.slots),"missing or out-of-order cue")

func part(owner: String,sid: String,slot: Dictionary,at: Transform3D):
	if slot.has("accepts"):shelf(slot.accepts,sid,false)
	elif not fitted.has(slot.get("assembly","")):fault(sid,"missing child")
	var gate: Dictionary = slot.get("requires_state",{})
	for prior in gate.get("all",[]):
		if prior in prior_loads:continue
		if not fitted.get(prior.owner,{}).has(prior.slot):fault(sid,"unmet support "+prior.slot)
	for key in gate.get("state",{}):
		if not wound.has(key):fault(sid,"unmet gate "+key)
	if not game.source.has(slot.get("pose_source","")):fault(sid,"no mesh to light");return
	var pose: Transform3D = at*game.runtime.local_slot_pose(owner,sid)
	var bounds: AABB = game.components._seat_bounds(slot.pose_source)
	if (pose*bounds).position.y<0:
		for vertex in game.source[slot.pose_source].mesh.get_faces():
			if (pose*vertex).y<-.00001:
				fault(sid,"part through floor")
				break
	var centre := bounds.get_center()
	var point: Vector3 = pose*(AssemblyRuntime.vec(slot.target_offset) if slot.has("target_offset") else centre)
	if not access.reaches(point):
		fault(sid,"no clear seat approach at "+str(point))
	if slot.get("support_required",false) and slot.get("source_supports",[]).is_empty():fault(sid,"no load holder")
	if slot.has("way"):
		var offset: Vector3 = at.basis*AssemblyRuntime.vec(slot.way)
		var shapes := SolidHandling.authored_shapes(game.model.definitions.parts[slot.accepts].get("collision_shapes",[]),game.components._seat_bounds(slot.pose_source))
		if not access.load_clear(pose,offset,shapes):fault(sid,"blocked load approach")
	if slot.has("hold"):
		if pending.has(owner):fault(sid,"hoist still holding "+pending[owner])
		pending[owner] = sid
		var hold: Dictionary = slot.hold
		if hold.count<=0 or hold.count>hold.screws.size() or not hold.screws.all(func(s):return game.runtime.definition(owner).slots.has(s)):
			fault(sid,"invalid hold screws")
	if slot.has("wind"):
		var w: Dictionary = slot.wind
		if w.get("turns",0)<=0 or w.get("rise",0)==0 or w.get("radius",0)<=0 or w.get("at",[]).size()!=2 or slot.get("render")!="separate":fault(sid,"incomplete winding")

func control(owner: String,obj: Dictionary,at: Transform3D,seen: Dictionary):
	if not obj.has("machine") or not obj.has("command"):fault(owner,"missing machine or command");return
	var m = game.equipment.get_equipment(obj.machine)
	var cmd: String = obj.command
	if m==null or cmd not in m.manual_commands() or obj.get("completed_by",{}).is_empty():
		fault(cmd,"unknown command or missing proof")
		return
	var point: Vector3
	if obj.machine in ["seat_work","pedal_bench"] and obj.completed_by.get("turned")!=cmd:fault(cmd,"wrong completion key")
	match obj.machine:
		"seat_work":
			var move: Dictionary = m.moves[cmd]
			if move.get("label","").is_empty() or not Motion.ROWS.has(move.get("action","")) or not seen.has(move.get("sid","")) or move.build!=owner:
				fault(cmd,"unknown gesture or missing grip "+move.get("sid",""))
				return
			if move.action=="place":return
			var pose: Transform3D = at*m._pose(move,0)
			point = m.grip_point(move,pose,game.components._seat_bounds(move.sid).get_center(),at.basis)
		"pedal_bench":
			if not Motion.PEDALS.has(cmd):fault(cmd,"missing gesture");return
			if cmd=="rack":return
			if cmd in m.STOMP:
				# The side brackets support the axle and never turn with a pedal.
				var leg: int = m._leg(cmd)
				var rest: float = m.down[leg]
				m.down[leg] = 1.0
				for sid in m.rows.brackets:
					var fixed: Transform3D = game.runtime.local_slot_pose(owner,sid,false)
					if not game.runtime.local_slot_pose(owner,sid).is_equal_approx(fixed):fault(sid,"bracket moves with "+cmd)
				m.down[leg] = rest
			var grip: Array = m._part(cmd)
			var base := at
			if grip[0]!=owner:base *= game.runtime.local_slot_pose(owner,grip[0])
			point = base*game.runtime.local_slot_pose(grip[0],grip[1])*grip[2]
		"thread_wind":
			var keys: Array = m.manual_control_actions(obj)
			if keys.is_empty():fault(cmd,"no thread cue")
			for key in keys:
				var id: String = key.trim_prefix("wind:")
				if not m.places.has(id) or not seen.has(m.places[id].sid):fault(id,"no fitted thread");continue
				wound["wound:"+id] = true
				var good := false
				for side in 8:
					var eye := at.origin+Vector3.RIGHT.rotated(Vector3.UP,TAU*side/8)*2
					for grip in m._holds(eye,id):
						if access.reaches(grip):good = true;break
					if good:break
				if not good:fault(id,"no winding grip")
			return
		"service_crane":
			if not m.tasks.has(obj.get("task","")):fault(cmd,"no crane task")
			return
		"floor_hoist":
			if not pending.has(owner):fault(cmd,"nothing held");return
			var sid: String = pending[owner]
			var hold: Dictionary = game.model.slot_definition(owner,sid).hold
			if hold.screws.filter(func(s):return seen.has(s)).size()<hold.count:fault(sid,"early unhook")
			pending.erase(owner)
			point = at*game.runtime.local_slot_pose(owner,sid)*Vector3(0,.03,0)
		_:fault(cmd,"unregistered machine");return
	if not access.reaches(point,null,.025):fault(cmd,"no control approach at "+str(point))
