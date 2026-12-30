extends Node3D
## Standalone stage guidance and the five reusable fixtures in the cart bay.
const Target = preload("res://scripts/rig_target.gd")
const NAMES = ["Rear trestle","Foot trestle","V post","Heel post","Axle catcher"]
const CENTRES = [Vector3(0,.53,-.575),Vector3(0,.49,-1.515),Vector3(0,.74,-.993),
	Vector3(0,.66,-1.81),Vector3(-.84,0,0)]
const BAYS = [16.76,17.45,18.00,18.4,18.83]
const HEIGHTS = [.13,.22,.095,.095,-.135]
var mast: Node
var cart: Node
var goal: Node3D
var arrows: Node3D
var head: MeshInstance3D
var last_step := ""
var last_progress := 0.0
var quiet := 0.0
var amber := ShaderMaterial.new()
var operating := false
var pieces := []
var rests := []
var seats := []
var shelf := StaticBody3D.new()
var held := false
var cue := ""
var lit := []
var active: Node3D
var recovery := ""
var stand_here: Variant
const Refusal = preload("res://scripts/refusal.gd")

func build(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	goal = Target.new(mast.game.runtime)
	add_child(goal)
	arrows = Target.new(mast.game.runtime)
	add_child(arrows)
	arrows.material.set_shader_parameter("bright_alpha",1.0)
	arrows.material.set_shader_parameter("dim_alpha",.95)
	arrows.material.render_priority = 11
	head = preload("res://scripts/chamber_build.gd").arrowhead()
	add_child(head)
	add_child(shelf)
	amber.shader = Target.GLOW
	for id in ["Rear_Trestle","Foot_Trestle"]:
		pieces.append(cart.trestles.find_child(id,true,false))
	for id in ["cart_v_post","cart_heel_post","axle_catcher"]:
		pieces.append(mast.rig._part(id,self))
	var bay: Transform3D = cart.bed_at(cart.route(0))
	for i in pieces.size():
		var seat: Transform3D = bay if i<4 else bay*cart.bed.global_transform.affine_inverse()*cart.bed.find_child("Mount_Catcher",true,false).global_transform
		seats.append(seat)
		var centre: Vector3 = seat.basis*CENTRES[i]
		rests.append(Transform3D(seat.basis,Vector3(BAYS[i],.36-HEIGHTS[i],-4.47-centre.z)))
	var shape := preload("res://scripts/rig_kit_shape.gd").new()
	var table := Transform3D(Basis.IDENTITY,Vector3(17.77,.18,-4.47))
	shape.box(global_transform.affine_inverse()*table,Vector3(2.64,.36,1.32),"deep_slate")
	shape.commit(self,"ToolRest")
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = Vector3(2.64,.36,1.32)
	shelf.add_child(col)
	col.global_transform = table
	sync()

func sync() -> void:
	visible = not mast.empty
	shelf.collision_layer = 1 if visible else 0
	held = false
	for i in pieces.size():
		var item: Node3D = pieces[i]
		if i<2 and mast.swap<=i:
			if item.get_parent()!=cart.trestles:item.reparent(cart.trestles)
			item.transform = Transform3D.IDENTITY
		else:
			if item.get_parent()!=self:item.reparent(self)
			item.global_transform = rests[i] if (i<2)==(mast.swap>i) else seats[i]
	cart.fixtures(mast.swap)
	if mast.trip.is_inside_tree():mast.trip.pose()
	cue = ""
	refresh()

# A socket marker can be an empty on a single cast mesh (Hand and Pull).
# Never light the other controls mounted on that casting.
func _colour(node: Node) -> void:
	if operating:return
	if node is GeometryInstance3D:
		node.material_overlay = amber
		lit.append(node)
		return
	for child in node.get_children():_colour(child)

func _light(node: Node3D, destination: Node3D, at: Transform3D, casting: Node3D = null) -> void:
	active = node
	_colour(casting if casting else node)
	goal.show_node(destination,cue,at)

# The page still describes the interrupted job. Ask the same question as E
# before choosing its next light, including immediately after a restore.
func action(next: String) -> String:
	match next:
		"empty","done":return ""
		"dock","return","in","out":return "kit:bar"
		"lift","raise":return "kit:chain"
		"release":return "release"
	if next.begins_with("insert"):return "insert"
	if mast.trip.active() and mast.trip.wheel()!="":return "kit:"+mast.trip.wheel()
	return "kit:"+next

func redirect(next: String) -> String:
	stand_here = null
	var command := action(next)
	if command=="" or not mast.has_node("HandBench"):return ""
	var why: String = mast.action_error(command)
	match why:
		"":return ""
		"Stand behind the bar":
			stand_here = cart.to_global(Vector3(cart.MID+cart.STAND_OFF,.04,0))
			return ""
		"Park the bench":
			var bench = mast.get_node("HandBench")
			var id: String = bench.parking_grip()
			if bench.action_error("kit:"+id)=="Stand behind bar":
				stand_here = bench.to_global(Vector3(bench._half().x+bench.STAND_OFF,.04,0))
			return "bench/"+id
		Refusal.HANDS_FULL:return "hands"
		"Path blocked":
			if next.begins_with("catch"):stand_here = mast.to_global(Vector3(-1.3,.04,-1.28))
			if next.begins_with("screw"):stand_here = mast.to_global(Vector3(1.95,.04,.8))
	# No second grip for an automatic stroke, pause or a physical obstruction.
	# Keep the landing ghost while the posts are coming down.
	return "" if mast.trip.sinking and why==Refusal.MOVING else "wait"

func directions(delta: float) -> void:
	var trip = mast.trip
	var pump := cue=="pump"
	var chain := cue in ["lift","raise"]
	var wheel: String = trip.wheel() if mast.trip.active() else ""
	var p: float = mast.height if chain else trip.progress
	# A fresh half stroke or reversal needs its own cue straight away.
	if cue!=last_step or not operating or (pump and trip.half_stroke()!=floori(last_progress*12+.000001)):
		quiet = 0
	elif p>last_progress:quiet = .16
	else:quiet = maxf(0,quiet-delta)
	last_progress = p
	last_step = cue
	if recovery!="" or quiet>0 or (not pump and not chain and wheel==""):
		arrows.clear()
		return
	var parts := []
	if wheel!="":
		var rim: Transform3D = mast.kit.parts[wheel].root.global_transform
		var sense := -1 if cue=="level" else 1
		for i in [-1,0,1]:
			var turn := Basis(Vector3.FORWARD,i*.49)
			var way := Basis(Vector3.RIGHT*sense,Vector3.BACK,Vector3.DOWN*sense)
			parts.append({"node":head,"pose":rim*Transform3D(turn*way,turn*Vector3(0,.18,.04))})
	else:
		var down: bool = chain or trip.half_stroke()%2==0
		var axis := Vector3.DOWN if down else Vector3.UP
		var at: Vector3 = mast.kit.parts.chain.grip.global_position if chain else trip.entry().point
		var normal: Vector3 = mast.global_basis*(Vector3.RIGHT if chain else Vector3.FORWARD)
		var way := Basis(axis,normal,axis.cross(normal))
		for i in [-1,0,1]:
			parts.append({"node":head,"pose":Transform3D(way,at+axis*i*.085+normal*.035)})
	arrows.show_parts(parts,"direction")

func refresh(delta := 0.0) -> void:
	if mast.motor!=null and not (mast.trip.assembled() and mast.job.machine()):return
	if mast.build!=null and mast.build.building():return
	var next := "empty"
	if not mast.empty:
		if mast.build!=null and mast.swap==2 and not mast.trip.active():next = "done"
		elif mast.trip.active():next = mast.trip.step
		elif cart.locked:next = "insert"+str(mast.swap)+str(held)
		elif mast.height==3:next = "return"
		elif not cart.docked():next = "dock"
		elif mast.phase<1 or not mast.closed:next = "jaws"
		else:next = "lift"
	var moving: bool = held or (next in ["dock","return","in","out"] and cart.grip!=0) or mast.trip.held==next or mast.trip.sinking
	var grip: String = mast.kit.held_id()
	if grip!="":
		moving = moving or (grip=="chain" and next in ["raise","lift"]) or (grip=="jaws" and next=="jaws") or (mast.trip.active() and grip==mast.trip.wheel())
	var fix := redirect(next)
	if fix!="":moving = fix=="bench/bar"
	if cue==next and recovery==fix and operating==moving and goal.visible==moving:
		directions(delta)
		return
	recovery = fix
	operating = moving
	if cue!=next and mast.game.manual_progress!=null:mast.game.manual_progress.mark_dirty()
	cue = next
	directions(delta)
	for mesh in lit:
		if is_instance_valid(mesh):mesh.material_overlay = null
	lit.clear()
	active = null
	goal.clear()
	Target.show_ready(goal.material,false)
	if next in ["empty","done"] or fix=="wait":return
	if fix=="hands":
		active = mast.game.components.held_body
		if is_instance_valid(active):_colour(active)
		return
	if fix.begins_with("bench/"):
		var bench = mast.get_node("HandBench")
		active = bench.entry_for(fix.get_slice("/",1)).node
		# Show the bail AND its parking position even before taking it.
		operating = false
		_colour(active)
		operating = moving
		if moving:
			var parked: Transform3D = bench._at(bench.HOME.away)*bench.global_transform.affine_inverse()
			var rest := active.transform
			rest.basis = Basis.IDENTITY
			goal.show_node(active,fix,parked*active.get_parent().global_transform*rest)
		return
	if mast.trip.active():
		mast.trip.light(self)
	elif next=="dock" or next=="return":
		_light(cart.bar,cart.bed,cart.bed_at(cart.route(cart.END if next=="dock" else 0)))
	elif next=="jaws":
		active = mast.kit.parts.jaws.grip
		_colour(active)
		goal.show_parts([{"node":mast.rig.head.find_child("Jaw_L",true,false),"pose":mast.global_transform*mast.rig.frames(.99,1).left},
			{"node":mast.rig.head.find_child("Jaw_R",true,false),"pose":mast.global_transform*mast.rig.frames(.99,1).right}],"both jaws")
	elif next=="lift":
		_light(mast.kit.parts.chain.grip,mast.rig.head,mast.global_transform*mast.rig.frames(3,1).head)
	else:
		if mast.swap<5:_light(pieces[mast.swap],pieces[mast.swap],destination())
	goal.visible = operating and active!=null

func destination() -> Transform3D:
	return rests[mast.swap] if mast.swap<2 else seats[mast.swap]

func entry() -> Dictionary:
	var i: int = mast.swap
	var item: Node3D = goal if held else pieces[i]
	var at: Vector3 = item.global_transform*CENTRES[i]
	return mast.control_entry(item,"insert",NAMES[i],.19,{"verb":"Fit" if held else "Take",
		"outline":true,"allowed":[cart.body,shelf],"allow_body_hit":true,"point":at})

func use() -> void:
	if held:
		mast.swap += 1
		sync()
		if mast.build!=null and mast.swap==2:mast.start_motor()
	else:
		held = true
		if mast.swap<2:cart.fixtures(mast.swap+1)
		refresh()
		follow()

func follow() -> void:
	if not held:return
	var eye: Transform3D = mast.game.camera.global_transform
	# Keep the long rear foot pointing away from the carrier. Looking
	# down may lower a fixture but must not draw it through the chest.
	var player: Node3D = mast.game.player
	var at := player.to_local(eye*Vector3(.29,-.34,-.94))
	at.z = minf(at.z,-.72)
	var yaw := Basis(Vector3.UP,PI) if mast.swap==0 else Basis.IDENTITY
	var grip := Transform3D(player.global_basis*yaw,player.to_global(at))
	pieces[mast.swap].global_transform = grip.translated_local(-CENTRES[mast.swap])

func point(marker: Node) -> void:
	if mast.trip.assembled() and mast.job.machine():pass
	elif mast.job!=null:
		mast.job.point(marker)
		return
	elif mast.ring!=null:
		mast.ring.point(marker)
		return
	elif mast.motor!=null:
		mast.motor.point(marker)
		return
	if mast.build!=null and mast.build.building():
		mast.build.point(marker)
		return
	refresh()
	if stand_here is Vector3:
		marker.mark(stand_here,AABB(),Transform3D.IDENTITY,"stance")
		return
	if not is_instance_valid(active):return
	if recovery=="hands":
		marker.mark(active.global_position)
		return
	if recovery.begins_with("bench/") and mast.get_node("HandBench").held!="bar":
		marker.mark(mast.get_node("HandBench").entry_for(recovery.get_slice("/",1)).point)
		return
	var target: Vector3
	var ready := false
	if held:
		var aim: Dictionary = mast.game.target
		ready = aim.get("controller")==mast and aim.get("action")=="insert" and mast.action_error("insert")==""
		Target.show_ready(goal.material,ready)
	elif operating:
		var box = goal.bounds()
		if box is AABB:marker.point_at(box,cue)
		return
	match cue:
		"dock","return","in","out":target = cart.entry_for("bar").point
		"lift","raise":target = mast.kit.grip_point("chain")
		"jaws":target = mast.kit.grip_point("jaws")
		_:target = mast.trip.point() if mast.trip.active() else entry().point
	marker.mark(target,AABB(),Transform3D.IDENTITY,cue,AABB(),ready)
