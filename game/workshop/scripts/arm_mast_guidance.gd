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

func build(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	goal = Target.new(mast.game.runtime)
	add_child(goal)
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

func refresh() -> void:
	var next := "empty"
	if not mast.empty:
		if mast.swap==5:next = mast.trip.step
		elif cart.locked:next = "insert"+str(mast.swap)+str(held)
		elif mast.height==3:next = "return"
		elif not cart.docked():next = "dock"
		elif mast.phase<1 or not mast.closed:next = "jaws"
		else:next = "lift"
	var moving: bool = held or (next in ["dock","return","in","out"] and cart.grip!=0) or mast.trip.held==next or mast.trip.sinking
	var grip: String = mast.kit.held_id()
	if grip!="":
		moving = moving or (grip=="chain" and next in ["raise","lift"]) or (grip=="jaws" and next=="jaws") or (mast.trip.active() and grip==mast.trip.wheel())
	if cue==next and operating==moving and goal.visible==moving:return
	operating = moving
	if cue!=next and mast.game.manual_progress!=null:mast.game.manual_progress.mark_dirty()
	cue = next
	for mesh in lit:mesh.material_overlay = null
	lit.clear()
	active = null
	goal.clear()
	Target.show_ready(goal.material,false)
	if next=="empty":return
	if mast.swap==5:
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
	else:
		held = true
		if mast.swap<2:cart.fixtures(mast.swap+1)
		refresh()
		follow()

func follow() -> void:
	if not held:return
	var eye: Transform3D = mast.game.camera.global_transform
	var grip := Transform3D(mast.game.player.global_basis,eye*Vector3(.29,-.34,-.94))
	pieces[mast.swap].global_transform = grip.translated_local(-CENTRES[mast.swap])

func point(marker: Node) -> void:
	refresh()
	if active==null:return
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
		_:target = mast.trip.point() if mast.swap==5 else entry().point
	marker.mark(target,AABB(),Transform3D.IDENTITY,cue,AABB(),ready)
