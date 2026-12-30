extends "res://scripts/arm_oil.gd"
## The bench is already docked in row 356. All hand work uses the level
## wrist frame, including the two heights either side of the centreline.
var bench: Node

func supply_arm() -> void:
	# Integration point for the missing rim clips, feeds, power and boot.
	arm = preload("res://scripts/arm_wrist_rams.gd").new()
	add_child(arm)
	arm.setup(mast)
	arm.step = arm.END
	arm.refresh()
	dock = arm.dock
	if book()!="arm_palm":
		read_parts("palm.json")
		for r in rows:r.mesh.global_transform = dock
		rows.clear()

func setup(owner_mast: Node) -> void:
	# The supplied wrist already owns the jib and its column.
	mast = owner_mast
	cart = mast.cart
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	supply_arm()
	bench = mast.get_node("HandBench")
	var initial: Dictionary = bench.HOME.duplicate()
	initial.away = 0.0
	bench.apply(initial)

func entry() -> Dictionary:
	var e := super.entry()
	e.allowed.append(bench.body)
	return e

func seated(_r: Dictionary) -> Transform3D:return dock
func supported(_r: Dictionary) -> bool:return false

func screws(first: int, count: int) -> void:
	run_of(first,"Torque",count)
	var order := []
	for i in count>>1:order.append_array([i,i+(count>>1)])
	arrange(order)

func stock(r: Dictionary) -> Transform3D:
	if supported(r):return seated(r).translated_local(r.offset)
	if r.order>=0 and not ops[r.order].has("tool"):
		var slot: int = r.slot
		var p := Vector3(19.21,.99+r.box.size.y*.5,-2.64)
		p.x += maxf(.072,r.box.size.x+.012)*((slot%4)-minf(3,ops[r.order].members.size()-1)*.5)
		p.z += .14*floorf(slot/4.0)
		return Transform3D(Basis.IDENTITY,p-r.box.get_center())
	return seated(r)

func motion(r: Dictionary, u: float) -> Transform3D:
	if supported(r):return seated(r).translated_local(r.offset*(1-u))
	return super.motion(r,u)

func path_blocked() -> bool:
	if not held or tool() or not supported(current()):return false
	var feet: Vector3 = mast.game.player.global_position
	var r := current()
	var sweep: AABB = (stock(r)*r.box).merge(seated(r)*r.box).grow(.27)
	return sweep.has_point(Vector3(feet.x,sweep.get_center().y,feet.z))
