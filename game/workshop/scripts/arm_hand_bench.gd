extends "res://scripts/arm_oil.gd"
## The bench is already docked in row 356. All hand work uses the level
## wrist frame, including the two heights either side of the centreline.
const TABLE = Vector3(23.29,.36,-.65)
var table: MeshInstance3D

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
	super.setup(owner_mast)
	boom.hide()
	var rails := Shape.new()
	var bed := Shape.new()
	bed.box(Transform3D.IDENTITY,Vector3(1.7,.09,1.98),"slate")
	for x in [-.805,.805]:
		rails.box(Transform3D(Basis.IDENTITY,Vector3(TABLE.x+x,.006,.50)),Vector3(.06,.012,4.56),"steel")
		for z in [-.87,.87]:
			var axle := Vector3(x,-.26,z)
			bed.rod(axle-Vector3.RIGHT*.02,axle+Vector3.RIGHT*.02,.10,"rubber")
			bed.rod(axle,Vector3(x,0,z),.034,"steel")
		bed.rod(Vector3(x,0,.91),Vector3(x,.65,1.15),.022,"steel")
	bed.rod(Vector3(-.805,.65,1.15),Vector3(.805,.65,1.15),.024,"ochre")
	rails.commit(self,"HandRails")
	table = bed.commit(self,"HandBench")
	table.position = TABLE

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
