extends Node3D
## Each hoop half hangs from two panel tongues while the player closes the
## joints. The arm folds down to travel outside the cooling banks. The whole
## fixture rides the platen, with its local +X pointing out from the bell.
const Refusal = preload("res://scripts/refusal.gd")
const Shape = preload("res://scripts/rig_kit_shape.gd")
# Heights from the floor, in metres. The platen is 75 mm above the floor.
const SILL := 1.740
const EDGES := [.842,1.071,1.299]
const INNER := [.595,.664,.716]
const OUTER := [.616,.703,.762]
const PIVOT := .827
const PIN := .10
const LOWER := .40
const UNFOLD := .58
const LIFT := .66

class Half extends Node3D:
	var slot: String
	var first_nut: String
	var second_nut: String
	var edge: float
	var inner: float
	var solids: Array[CollisionShape3D] = []
	var elapsed := 0.0
	var goal := 0.0

# Local centres shared by the swept boxes and live colliders.
class Stroke:
	var reach: float
	var length: float
	var angle: float
	var hinge: Vector3
	var shoe: Transform3D

	func _init(pair: Half, t: float) -> void:
		# Pin, extend, unfold below the flange, lift 12 mm. Reverse to withdraw.
		reach = .016*(1.0-smoothstep(0.0,PIN,t))
		var level := lerpf(SILL-.060,pair.edge-.012,smoothstep(PIN,LOWER,t))
		level += .012*smoothstep(UNFOLD,LIFT,t)
		length = SILL-level
		angle = PI*.5*(1.0-smoothstep(LOWER,UNFOLD,t))
		hinge = Vector3(PIVOT,level-.004,0)
		shoe = Transform3D(Basis(Vector3.BACK,angle),hinge).translated_local(Vector3((pair.inner+.83)*.5-PIVOT,.004,0))

	func poses(pair: Half, hanger: Node3D) -> Array[Transform3D]:
		var at := pair.transform*Transform3D(hanger.basis,Vector3(reach,0,0))
		return [at.translated_local(Vector3(.825,SILL-length*.5,0)),
			at.translated_local(Vector3(.7895,SILL+.005,0)),at*shoe]

var halves: Array[Half] = []
var moving := false
var _probe := BoxShape3D.new()

func setup(unit := 1) -> void:
	for size in EDGES.size():
		# Reuse one set of meshes at all four tongues for this hoop.
		var template := _hanger(INNER[size],OUTER[size])
		for side in 2:
			var pair := Half.new()
			pair.slot = "BP-%d__%03d"%[263+size,side+1+(unit-1)*2]
			pair.name = pair.slot
			pair.edge = EDGES[size]
			pair.inner = INNER[size]
			pair.first_nut = "N-10__BP%03d"%(2*size+1+(unit-1)*6)
			pair.second_nut = "N-10__BP%03d"%(2*size+2+(unit-1)*6)
			pair.position.y = -.075
			pair.rotation.y = -deg_to_rad(105+size*60+side*180)
			pair.visible = false
			add_child(pair)
			halves.append(pair)
			for angle in [-30,30]:
				var hanger: Node3D = template if side==0 and angle==-30 else template.duplicate()
				hanger.name = "Left" if angle==-30 else "Right"
				hanger.rotation.y = deg_to_rad(angle)
				pair.add_child(hanger)
				# One post, slipper and top bar on each tongue. Their transforms
				# are local to the deck, so the turntable sweeps them as cargo.
				_box(pair,Vector3(.010,.060,.016))
				_box(pair,Vector3(.081,.010,.016))
				_box(pair,Vector3(.83-pair.inner,.016,.016))

func _box(pair: Half, size: Vector3) -> void:
	var shape := BoxShape3D.new()
	shape.size = size
	var body := CollisionShape3D.new()
	body.shape = shape
	body.disabled = true
	get_parent().add_child(body)
	pair.solids.append(body)

func capture() -> Dictionary:
	var strokes := {}
	for pair in halves:
		if pair.elapsed!=pair.goal:strokes[pair.slot] = pair.elapsed
	return strokes

func valid(strokes: Variant, assembly: Dictionary) -> bool:
	if not strokes is Dictionary or assembly.history.is_empty():return false
	var last: String = assembly.history.back().slot
	var wanted := []
	for pair in halves:
		if last==pair.slot:wanted.append(pair.slot)
		if last in [pair.first_nut,pair.second_nut] and assembly.slots[pair.first_nut]!="" and assembly.slots[pair.second_nut]!="":
			wanted.append(pair.slot)
	if wanted.size()!=strokes.size():return false
	for slot in wanted:
		var t: Variant = strokes.get(slot)
		if not (t is int or t is float) or not (t>=0.0 and t<=LIFT) or t!=strokes[wanted.front()]:return false
	return true

func apply(slots: Dictionary, pending: String, strokes: Dictionary) -> void:
	# An arriving half is still in the player's stroke. A last nut
	# cannot release its two supports until the thread is home.
	if not pending.is_empty():
		slots = slots.duplicate()
		slots[pending] = ""
	sync(slots,true)
	for pair in halves:
		if not strokes.has(pair.slot):continue
		pair.elapsed = strokes[pair.slot]
		_pose(pair)
		moving = true

func sweep(shapes: Array[Dictionary]) -> void:
	for pair in halves:
		for solid in pair.solids:
			if not solid.disabled:shapes.append({"shape":solid.shape,"transform":solid.transform})

## Called after a piece seats. Supplied or restored progress skips the
## stroke, reconstructing the supports from the actual occupied slots.
func sync(slots: Dictionary, immediate := false) -> void:
	moving = false
	for pair in halves:
		var loose: bool = slots.get(pair.first_nut,"")=="" or slots.get(pair.second_nut,"")==""
		pair.goal = LIFT if loose and slots.get(pair.slot,"")!="" else 0.0
		if immediate:
			pair.elapsed = pair.goal
			_pose(pair)
		if pair.elapsed!=pair.goal:moving = true

func physics(delta: float, bell: Node3D, player: Node3D) -> String:
	var ignored: Array[RID] = [get_parent().get_rid()]
	MotionSweep.collect_rids(bell,ignored)
	# Advance both pairs together. The post tip travels at most 4.3 m/s
	# and the swinging toe at most 3.1 m/s. Sample below 4 mm of travel.
	for pair in halves:
		if pair.elapsed==pair.goal:continue
		var next := move_toward(pair.elapsed,pair.goal,delta)
		var steps := maxi(1,ceili(absf(next-pair.elapsed)*4.3/.004))
		for n in range(1,steps+1):
			var t := lerpf(pair.elapsed,next,float(n)/steps)
			var hit := _blocked(pair,Stroke.new(pair,t),ignored)
			if not hit.is_empty():return Refusal.STEP_BACK if hit.collider==player else Refusal.IN_THE_WAY
	moving = false
	for pair in halves:
		if pair.elapsed==pair.goal:continue
		pair.elapsed = move_toward(pair.elapsed,pair.goal,delta)
		_pose(pair)
		if pair.elapsed!=pair.goal:moving = true
	return ""

func _blocked(pair: Half, stroke: Stroke, ignored: Array[RID]) -> Dictionary:
	# Resize a probe only. A blocked descent must leave the post solid at
	# its previous length, so a player cannot step into the held mechanism.
	var space := get_world_3d().direct_space_state
	_probe.size = Vector3(.010,stroke.length,.016)
	for hanger: Node3D in pair.get_children():
		var poses := stroke.poses(pair,hanger)
		for i in poses.size():
			var shape := _probe if i==0 else pair.solids[3*hanger.get_index()+i].shape
			var hit := MotionSweep.overlap(space,shape,global_transform*poses[i],PhysicsLayers.ALL,ignored,0.0)
			if not hit.is_empty():return hit
	return {}

func _pose(pair: Half) -> void:
	pair.visible = pair.elapsed>0.0
	for solid in pair.solids:solid.disabled = not pair.visible
	if not pair.visible:return
	var stroke := Stroke.new(pair,pair.elapsed)
	for hanger: Node3D in pair.get_children():
		hanger.position.x = stroke.reach
		var post: Node3D = hanger.get_node("Post")
		post.scale.y = stroke.length
		var hinge: Node3D = hanger.get_node("Hinge")
		hinge.position = stroke.hinge
		var shoe: Node3D = hinge.get_node("Shoe")
		shoe.rotation.z = stroke.angle
		var poses := stroke.poses(pair,hanger)
		for i in poses.size():
			var body := pair.solids[3*hanger.get_index()+i]
			if i==0:body.shape.size = Vector3(.010,stroke.length,.016)
			body.transform = poses[i]

func _hanger(inner: float, outer: float) -> Node3D:
	var hanger := Node3D.new()
	# The 16 × 10 mm hook bears on the tongue's slot sill.
	var hook := Shape.new()
	hook.box(Transform3D(Basis.IDENTITY,Vector3(.7895,SILL+.005,0)),Vector3(.081,.010,.016),"yellow")
	hook.commit(hanger,"Hook")
	var post := Shape.new()
	post.box(Transform3D(Basis.IDENTITY,Vector3(.825,-.5,0)),Vector3(.010,1,.016),"slate")
	post.commit(hanger,"Post").position.y = SILL
	var clevis := Shape.new()
	for side in [-1,1]:
		clevis.box(Transform3D(Basis.IDENTITY,Vector3(-.002,0,.007*side)),Vector3(.010,.008,.002),"yellow")
	clevis.rod(Vector3(0,0,-.008),Vector3(0,0,.008),.002,"steel")
	var hinge := clevis.commit(hanger,"Hinge")
	var shoe := Shape.new()
	var centre := Vector3((inner-PIVOT+.003)/2,-.001,0)
	var length := PIVOT+.003-inner
	shoe.box(Transform3D(Basis.IDENTITY,centre),Vector3(length,.006,.012),"yellow")
	shoe.box(Transform3D(Basis.IDENTITY,Vector3((inner+outer+.006)/2-PIVOT,.003,0)),Vector3(outer+.006-inner,.002,.016),"rubber")
	for lip in [inner,outer]:
		shoe.box(Transform3D(Basis.IDENTITY,Vector3(lip+.003-PIVOT,.008,0)),Vector3(.006,.008,.016),"steel")
	shoe.commit(hinge,"Shoe")
	return hanger
