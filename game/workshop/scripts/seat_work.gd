extends WorkshopEquipment
## Hand work on the seat. Commands belong to a specific fitted piece. Removing
## that piece also removes its test or stroke, even when a copy replaces it.
const Target = preload("res://scripts/rig_target.gd")
const Kit = preload("res://scripts/rig_kit.gd")
const SEAT = "pilot_seat"
const CLICKS = ["sit","snap","release"]
var world_interactive := true
var sitting := false
var releasing := 0.0
var standing_view: Transform3D
var entry_feet: Vector3
var yaw := 0.0
var pitch := -.22
var snaps := [0.0,0.0,0.0,0.0]
const Shutter=preload("res://scripts/dock_shutter.gd")
var moves := {}
var done := {}
var ghost: Target
var mallet: MeshInstance3D
var held := ""
var amount := 0.0
const Chamber = preload("res://scripts/chamber_build.gd")
const Wind = preload("res://scripts/nut_wind.gd")
var grip: Wind
var refused := false

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "seat_work"
	click_operates = false
	ghost = Target.new(game.runtime)
	add_child(ghost)
	for id in game.model.assemblies:
		var d: Dictionary = game.runtime.definition(id)
		for key in d.get("hand_moves",{}):
			moves[key] = d.hand_moves[key].duplicate()
			moves[key].build = id
	if not moves.is_empty():
		grip = Wind.new(game)
		mallet = Kit.add(self,"mallet","Mallet")
		mallet.hide()
		# The rail centre is 200 mm to the right of the seat centre in its frame.
		resting_place("seat_floor",SEAT,Transform3D(Basis(Vector3.UP,PI),Vector3(17.48,.016,4.4)),Vector3(.8,1.5,1),_floor_error)
		game.model.changed.connect(_prune)

func _floor_error(id: String) -> String:
	return "" if game.model.milestone(id,"ready") and busy_reason("build:"+id).is_empty() else "Finish the seat"

func manual_load(objective: Dictionary) -> Dictionary:
	return {"build":SEAT,"station":"seat_floor"} if objective.command=="floor" else {}

## The portable build ignores walking while carried or on a bench. Once
## parked, its fitted collision shapes form the floor obstacle.
func _solid(parked: bool) -> void:
	var body: PhysicsBody3D = game.bodies.get(SEAT)
	if body == null or body.get_meta("parked",false)==parked:return
	body.set_meta("parked",parked)
	if parked:
		body.remove_collision_exception_with(game.player)
		game.player.remove_collision_exception_with(body)
	else:
		body.add_collision_exception_with(game.player)
		game.player.add_collision_exception_with(body)

func _prune() -> void:
	_solid(game.model.assemblies[SEAT].location=="station:seat_floor")
	if game.model.assemblies[SEAT].location=="station:seat_floor":work(SEAT,"floor")
	# The floor trial remains complete on the way into the cockpit.
	for key in done.keys():
		if _piece(key)!=done[key]:done.erase(key)

func _piece(key: String) -> String:
	var move: Dictionary = moves[key]
	return game.model.assemblies[move.build].slots[move.sid]

func _first() -> String:
	var guide = game.get("manual_control_guidance")
	if guide == null or guide.machine != self:return ""
	var key := str(guide.objective.get("command",""))
	if not moves.has(key) or done.has(key) or _piece(key).is_empty():return ""
	if key=="floor" or (key.begins_with("sit_") and not done.has("floor")):return ""
	if not game.model.assemblies[moves[key].build].location.begins_with("station:"):return ""
	return key

func _available(key: String) -> bool:
	var first := _first()
	if first.is_empty() or not moves.has(key) or done.has(key):return false
	return first==key or (moves[first].has("group") and moves[first].group==moves[key].get("group","") and not _piece(key).is_empty())

func _active() -> String:
	if _available(held):return held
	var aimed := str(game.target.get("action",""))
	if game.target.get("controller")==self and _available(aimed):return aimed
	return _first()

func _mesh(id: String, sid: String) -> MeshInstance3D:
	for node in game.runtime.node(id).get_children():
		if node is MeshInstance3D and node.get_meta("slot_id","")==sid:return node
	return null

func controls() -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var first := _first()
	if first.is_empty():return out
	_offer(first,out)
	if moves[first].has("group"):
		for other in moves:
			if other!=first and _available(other):_offer(other,out)
	return out

func _offer(key: String, out: Array[Dictionary]) -> void:
	var move: Dictionary = moves[key]
	var node := _mesh(move.build,move.sid)
	if node == null:return
	var at := node.global_transform*node.mesh.get_aabb().get_center()
	# Grip the loose half, clear of the frame behind the middle.
	if move.action=="stretch":at += node.global_basis.x*.09
	if move.action=="tap":at += node.global_basis.y*.014
	if move.action=="thread":at += game.runtime.node(move.build).global_basis.y*.006
	if move.action in ["slow","jerk"]:at += node.global_basis.y*.13
	var label: String = game.model.definitions.parts[game.model.items[_piece(key)].kind].short_title
	if move.action=="sit":at += node.global_basis.y*.04
	if move.action in CLICKS:
		var verb: String = {"sit":"Sit","snap":"Click in","release":"Press"}[move.action]
		out.append(control_entry(node,key,label,.055,{"point":at,"on_work":true,"on_build":move.build,
			"allowed":[game.assembly_node(move.build)],"verb":verb}))
		return
	var spin: bool = move.action in ["wind","thread","quarter"]
	if spin:preload("res://scripts/equipment_button.gd").set_hold_handler(node,_circle.bind(key,node))
	elif node.has_meta("hold_handler"):node.remove_meta("hold_handler")
	var verb: String = {"slow":"Pull","quarter":"Circle","thread":"Circle","wind":"Circle"}.get(move.action,str(move.action).capitalize())
	out.append(control_entry(node,key,label,.055,{"point":at,"on_work":true,"on_build":move.build,
		"input":"spin" if spin else "drag","allowed":[game.assembly_node(move.build)],"verb":verb,"drag_verb":verb}))

func _circle(pressed: bool, delta: float, key: String, node: Node3D) -> void:
	if not pressed:
		if grip.held==key:grip.let_go()
		return
	if not action_error(key).is_empty():return
	if grip.held.is_empty():grip.take(key)
	if grip.held!=key or grip.spent:return
	var turns := grip.turns(delta,node.global_position)
	amount = clampf(amount+turns*(4 if moves[key].action=="quarter" else 1),0,1)
	if amount>=1:grip.finish()

## Once mounted, a child has no stand of its own to work from. Keep a
## physically complete child here until its last stroke has been made.
func busy_reason(subject: String) -> String:
	var id := subject.trim_prefix("build:")
	if id not in ["dock_nose","seat_reel","seat_back","seat_struts","pilot_seat"]:return ""
	if not game.model.assemblies[id].location.begins_with("station:") or not game.model.milestone(id,"ready"):return ""
	for key in moves:
		if moves[key].build==id and not done.has(key) and key!="floor" and not key.begins_with("sit_"):
			return ask(key,{"dock_nose":"Push the shutter","seat_reel":"Test the reel","seat_back":"Finish the frame","seat_struts":"Tighten the caps","pilot_seat":"Try the seat"}[id])
	return ""

func way_controls(way: Array) -> Array[Dictionary]:
	return controls().filter(func(entry):return entry.action in way)

func action_error(action: String) -> String:
	if game.hands.occupied():return Refusal.HANDS_FULL
	if action=="sit_0":
		var local: Vector3 = game.runtime.node(SEAT).to_local(game.player.global_position)
		if -local.z <= absf(local.x+.2):return Refusal.WRONG_SIDE
	return "" if _available(action) else "Finish the step"

func drag(key: String, motion: Vector2, reset := false) -> void:
	if reset or not action_error(key).is_empty():return
	held = key
	var move: Dictionary = moves[key]
	match move.action:
		"wind","quarter","thread":
			grip.move(motion)
		"lower":amount += motion.y/140
		"lift":amount -= motion.y/65
		"push":amount -= motion.y/170
		"press":amount -= motion.y/140
		"stretch":amount += motion.x/125.0
		"tap":amount += motion.y/55.0
		"slow","jerk":
			var fast := -motion.y>=24
			if fast and move.action=="slow":refused = true
			if move.action=="jerk":
				if fast:amount = 1.0
			elif not refused:amount -= motion.y/105.0
	amount = clampf(amount,0,1)
	_present(key,amount)

func _pose(move: Dictionary, t: float) -> Transform3D:
	var pose: Transform3D = game.runtime.local_slot_pose(move.build,move.sid,false)
	match move.action:
		"press":return Shutter.pose(game,move.sid,t)
		"stretch":
			var scale_x := lerpf(.55,1,t)
			pose.basis.x *= scale_x
			pose.origin.x -= (1-scale_x)*.225
		"tap":pose.origin.x += signf(pose.origin.x)*.027*(1-t)
		"slow","jerk":
			var length := (.115 if move.action=="slow" else .008)*t
			pose.basis.y *= 1+length/.31
			pose.origin.y += length/2
		"lower":pose.origin.y += .04*roundf(10*(1-t))
		"snap":pose.origin += _inset(int(move.sid.right(3))-1)*t
		"release":pose.origin.z += .009*t
		"thread":
			pose.basis = Basis(Vector3.UP,t*TAU)*pose.basis
			pose.origin.y += (1-t)*.014
		"lift","push":
			pose.origin += _slide(move.action,t,true)
		"wind":
			# The loose length shortens onto the turning spool.
			pose.basis.y *= 1+.55*(1-t)
			pose.origin.y += .085*(1-t)
		"quarter":
			pose.basis = Basis(Vector3.RIGHT,(t-1)*PI/2)*pose.basis
	return pose

## The five holes are 20 mm apart. Lift the pin clear between holes and
## let the spring drop it at each detent. Return to the middle for assembly.
func _slide(action: String, t: float, raised: bool) -> Vector3:
	var travel := t*4 if action=="push" else 0.0
	var high := t if action=="lift" else smoothstep(.03,.18,absf(travel-roundf(travel)))
	if action=="push" and travel<.5:high = 1.0
	return Vector3(0,.018*high if raised else 0,(floorf(travel)+smoothstep(.15,.85,fmod(travel,1))-2)*.02)

func _travel(action: String, t: float, reset := false) -> void:
	for sid in game.runtime.definition("pilot_seat").travelling:
		var part := _mesh("pilot_seat",sid)
		if part==null:continue
		var pose: Transform3D = game.runtime.local_slot_pose("pilot_seat",sid,false)
		if not reset:
			var raised: bool = sid.begins_with("CH-704") or sid.begins_with("CH-707") or sid.begins_with("P-")
			pose.origin += _slide(action,t,raised)
		part.transform = pose

func _present(key: String, t: float) -> void:
	var move: Dictionary = moves[key]
	var node := _mesh(move.build,move.sid)
	if node==null:return
	# All the other unfinished fasteners stand proud as well. Looking from
	# one to another must not change either control's height.
	if move.has("group") and move.action!="snap":
		for other in moves:
			if other==key or done.has(other) or moves[other].get("group","")!=move.group:continue
			var waiting := _mesh(move.build,moves[other].sid)
			if waiting!=null:waiting.transform = _pose(moves[other],0)
	if move.action!="snap":node.transform = _pose(move,t)
	if move.action=="press":Shutter.press(game,t)
	if move.action=="lower":
		for sid in ["CH-731__001","CH-731__002","CH-732__001"]:
			var piece := _mesh(move.build,sid)
			if piece!=null:
				piece.transform = game.runtime.local_slot_pose(move.build,sid,false)
				piece.position.y += .04*roundf(10*(1-t))
	if move.action in ["lift","push"]:_travel(move.action,t)
	if move.action=="tap":
		mallet.visible = true
		var lift := Chamber.strike_lift(lerpf(Chamber.FETCH,Chamber.STRIKE,t))
		mallet.global_transform = Chamber.strike_pose(node.global_position,game.camera.global_position,lift)
	if move.action in ["slow","jerk","wind"]:
		for sid in ["CH-723__001","CH-725__001","CH-726__001"]:
			var other := _mesh(move.build,sid)
			if other==null:continue
			var rest: Transform3D = game.runtime.local_slot_pose(move.build,sid,false)
			var spin := (.34*t if move.action=="jerk" else 0.0) if sid=="CH-726__001" else (0.0 if move.action=="jerk" else t*TAU)
			rest.basis = Basis(Vector3.RIGHT,spin)*rest.basis
			other.transform = rest
	ghost.show_parts([{"node":node,"pose":_pose(move,1)}],key)
	ghost.global_transform = game.runtime.node(move.build).global_transform
	var ready: bool = move.action in CLICKS and game.target.get("controller")==self and game.target.get("action")==key and game.targeting.access(game.targeting.target_receivers()).is_empty()
	Target.show_ready(ghost.material,t>=1 or ready)
	if move.action in CLICKS:
		clear_arrows()
		return
	var way: Vector2 = {"stretch":Vector2.RIGHT,"tap":Vector2.DOWN,"lower":Vector2.DOWN}.get(move.action,Vector2.UP)
	var point := node.global_transform*node.mesh.get_aabb().get_center()
	if move.action=="stretch":point += node.global_basis.x*.09
	if move.action in ["slow","jerk"]:point += node.global_basis.y*.13
	show_arrows(point,way,move.action in ["thread","wind","quarter"],t>=1)

func physics(delta: float) -> void:
	if moves.is_empty() or game.paused:return
	if releasing>0:
		releasing = maxf(0,releasing-delta)
		var button := _mesh(SEAT,"CH-747__001")
		if button!=null:button.transform = _pose(moves.sit_5,sin(PI*releasing/.32))
		_belts(delta)
		if releasing<=0:shut()
	elif done.has("sit_0") and not done.has("sit_5"):
		if not sitting:_sit()
		_belts(delta)
	elif sitting:shut()
	var key := _active()
	if not held.is_empty() and (key!=held or game.desktop_input.dragged().get("controller")!=self):
		var move: Dictionary = moves[held]
		var success := key==held and amount>=1
		if move.action=="press":Shutter.press(game,0)
		if key==held:
			_present(held,0 if not success or move.action in ["press","slow","jerk"] else 1)
			if success:
				work(move.build,held)
			elif move.action in ["slow","jerk"]:game.hud.toast("Pull slowly" if move.action=="slow" else "Jerk the belt")
		held = ""
		if grip!=null:grip.let_go()
		amount = 0
		refused = false
		key = _active()
	mallet.hide()
	if key.is_empty() or game.hands.occupied():ghost.clear();clear_arrows()
	else:_present(key,amount)

func request(action: String) -> String:
	var refusal := action_error(action)
	if not refusal.is_empty():return refusal
	if moves[action].action not in CLICKS:return "Hold the control"
	work(SEAT,action)
	if action=="sit_0":_sit()
	if action=="sit_5":releasing = .32
	return ""

func work(_id: String, key: String) -> void:
	done[key] = _piece(key)
	if moves[key].action=="push":_travel("push",0,true)

func manual_commands() -> Array:return moves.keys()
func command_label(key: String, _task: String = "") -> String:return moves[key].label
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(done.keys())}
func manual_proves(condition: Dictionary) -> bool:return done.has(condition.get("turned",""))
func manual_control_entries(_objective: Dictionary) -> Array[Dictionary]:return [] if game.hands.occupied() else controls()
func manual_target(_objective: Dictionary) -> Variant:return ghost.bounds() if ghost.visible else null
func refresh_ghost() -> void:
	var key := _active()
	if key.is_empty() or game.hands.occupied():ghost.clear();clear_arrows()
	else:_present(key,amount)

func capture() -> Dictionary:return {"strokes":done.duplicate()}
func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid seat progress"]
	if not data is Dictionary or not data.get("strokes") is Dictionary:return bad
	var model: AssemblyModel = game.model if candidate==null else candidate
	for key in data.strokes:
		if not moves.has(key) or data.strokes[key]=="" or model.assemblies[moves[key].build].slots[moves[key].sid]!=data.strokes[key]:return bad
	return []
func apply(data: Dictionary) -> void:
	if sitting:shut()
	done = data.strokes.duplicate()
	_solid(game.model.assemblies[SEAT].location=="station:seat_floor")
	releasing = 0.0
	amount = 0
	held = ""
	if grip!=null:grip.let_go()
	refused = false

## As on a driven platform the player keeps the spot where they got on.
## The seat carries their eye while its rails rest on the floor.
func accepts_target(candidate: Dictionary) -> bool:return candidate.get("controller")==self
func exit_view() -> Transform3D:return standing_view

## Feet stay where the player entered. If a load has moved into that
## space, search outwards on the same floor, starting towards the hall.
func _exit() -> void:
	var start := entry_feet
	if not game.save.player_blocked_at(start):
		game.player.global_position = start
		return
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state
	for ring in range(1,81):
		for i in 6*ring:
			var spot := start+Vector3.BACK.rotated(Vector3.UP,i*TAU/(6*ring))*.05*ring
			if game.save.player_blocked_at(spot):continue
			var floor_hit := space.intersect_ray(PhysicsRayQueryParameters3D.create(spot+Vector3.UP*.05,spot-Vector3.UP*.1,game.WORLD_MASK))
			if floor_hit.is_empty() or floor_hit.normal.y < .9:continue
			game.player.global_position = spot
			return

func _sit() -> void:
	if sitting:return
	sitting = true
	standing_view = game.camera.transform
	entry_feet = game.player.global_position
	game.desktop_input.push_modal(self)
	game.jump_requested = false
	yaw = 0.0
	pitch = -.22
	_look()

func _look() -> void:
	var frame: Transform3D = game.runtime.node(SEAT).global_transform
	game.camera.global_transform = frame*Transform3D(Basis.from_euler(Vector3(pitch,yaw,0)),Vector3(-.2,1.04,.018))

func handle_modal_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		yaw = clampf(yaw-event.relative.x*.0022,-1.48,1.48)
		pitch = clampf(pitch-event.relative.y*.0022,-1.5,.8)
		_look()
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.physical_keycode==KEY_ESCAPE:game.set_paused(true)

func shut() -> void:
	if not sitting:return
	sitting = false
	game.desktop_input.pop_modal(self)
	_exit()
	game.camera.transform = standing_view
	_belts(1.0)

func _inset(i: int) -> Vector3:
	return Vector3(-.039 if i==0 else .039,0,0) if i<2 else Vector3(0,-.038,0)

## Bend only the free front run. The guide and the return to the reel stay fixed.
## Work in the strap frame, preserving the stitched edges and the metal end.
func _shoulder(belt: MeshInstance3D, side: float) -> void:
	if not sitting:
		if belt.has_meta("flat_strap"):
			belt.mesh = belt.get_meta("flat_strap")
			belt.remove_meta("flat_strap")
		return
	if belt.has_meta("flat_strap"):return
	var source := belt.mesh
	belt.set_meta("flat_strap",source)
	var curved := ArrayMesh.new()
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		if indices.is_empty():indices = PackedInt32Array(range(points.size()))
		var sheet := SurfaceTool.new()
		sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
		for j in range(0,indices.size(),3):
			_weave(sheet,side,points[indices[j]],points[indices[j+1]],points[indices[j+2]])
		sheet.generate_normals()
		sheet.commit(curved)
		curved.surface_set_material(surface,source.surface_get_material(surface))
	belt.mesh = curved

## The supplied mesh spans each straight run with a single long face.
## Split long edges before bending so the webbing follows the chest.
func _weave(sheet: SurfaceTool, side: float, a: Vector3, b: Vector3, c: Vector3) -> void:
	var ab := a.distance_squared_to(b)
	var bc := b.distance_squared_to(c)
	var ca := c.distance_squared_to(a)
	if minf(a.z,minf(b.z,c.z))<.075 and maxf(ab,maxf(bc,ca))>.04*.04:
		if bc>ab and bc>=ca:
			_weave(sheet,side,b,c,a)
		elif ca>ab:
			_weave(sheet,side,c,a,b)
		else:
			var mid := (a+b)*.5
			_weave(sheet,side,a,mid,c)
			_weave(sheet,side,mid,b,c)
		return
	for point in [a,b,c]:
		var p: Vector3 = point
		var rise := smoothstep(-.25,.15,p.y)
		var front := 1.0-smoothstep(-.12,.075,p.z)
		p.x += side*.12*front*rise
		var bend := maxf(0,.10-absf(p.y-.026))
		p.z += front*(.006*rise+2.5*bend*bend)
		p.y -= front*.062*rise
		sheet.add_vertex(p)

func _belts(delta: float) -> void:
	for i in 4:
		var target := 1.0 if sitting and (releasing==0 or releasing>.22) and done.has("sit_"+str(i+1)) else 0.0
		snaps[i] = move_toward(snaps[i],target,delta*8)
		var pull := _inset(i)*smoothstep(0,1,snaps[i])
		for sid in ["CH-742__00"+str(i+1),"CH-743__00"+str(i+3)]:
			var node := _mesh(SEAT,sid)
			if node!=null:node.transform = game.runtime.local_slot_pose(SEAT,sid,false).translated(pull)
		var strap := ("CH-738__00" if i<2 else "CH-739__00")+str(i%2+1)
		var belt := _mesh(SEAT,strap)
		if belt!=null:
			if i>=2:_shoulder(belt,1.0 if i==2 else -1.0)
			var rest: Transform3D = game.runtime.local_slot_pose(SEAT,strap,false)
			var axis := 0 if i<2 else 1
			var anchor := rest.origin[axis]+(.1*signf(rest.origin.x+.2) if i<2 else .25)
			var edge: float = game.runtime.local_slot_pose(SEAT,"CH-742__00"+str(i+1),false).origin[axis]
			var stretch := Vector3.ONE
			stretch[axis] += pull[axis]/(edge-anchor)
			rest.basis = Basis.from_scale(stretch)*rest.basis
			rest.origin[axis] = anchor+(rest.origin[axis]-anchor)*stretch[axis]
			belt.transform = rest
