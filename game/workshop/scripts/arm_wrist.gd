extends "res://scripts/arm_wrist_cart.gd"

const END = 24
var mandrel: MeshInstance3D
var splice: MeshInstance3D

func book() -> String:return "arm_wrist"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	parts("wrist.json")
	run_of(0,"Plug")
	run_of(1,"Plug")
	run_of(2,"Slide")
	screws(3,12)
	run_of(15,"Fit")
	run_of(16,"Fit")
	run_of(17,"Press")
	run_of(18,"Tap",2)
	run_of(20,"Fit")
	run_of(21,"Tighten",2)
	run_of(23,"Press")
	run_of(24,"Slide")
	run_of(25,"Key")
	action("wrist.10",25,"Turn")
	run_of(26,"Fit")
	run_of(27,"Slide")
	run_of(28,"Tap")
	screws(29,12)
	run_of(41,"Index")
	screws(42,10)
	run_of(52,"Lower")
	screws(53,8)
	run_of(61,"Pull")
	action("splice",61,"Crimp")
	assert(ops.size()==END)
	crane(52,rows[61].order,false)
	var shaft := Shape.new()
	shaft.rod(Vector3(0,-4.24,0),Vector3(0,-4.55,0),.076,"steel",32)
	mandrel = shaft.commit(self,"Mandrel")
	mandrel.transform = dock
	var sleeve := Shape.new()
	sleeve.rod(Vector3(0,-4.22,0),Vector3(0,-4.262,0),.014,"ochre")
	splice = sleeve.commit(self,"LeadSplice")

func jack_pose() -> void:
	super.jack_pose()
	mandrel.visible = step>=rows[24].order and step<rows[52].order
	splice.visible = step>=rows[61].order
	var k := 1.4-.4*progress(places.Crimp)
	splice.transform = dock.scaled_local(Vector3(k,1,k))
	var u := progress(places.Turn)
	var angle := PI*.25*(4*u if u<.25 else (2-4*u if u<.75 else 4*u-4))
	for i in [24,25]:
		if step>rows[i].order:rows[i].mesh.global_transform = dock*Transform3D(Basis(Vector3.UP,angle),Vector3.ZERO)

func entry() -> Dictionary:
	var e := super.entry()
	if verb()=="Crimp":e.point = dock*Vector3(0,-4.25,0)
	return e

func direction() -> Vector2:
	if verb()=="Turn":return Vector2.LEFT if stroke>=.25 and stroke<.75 else Vector2.RIGHT
	if verb()=="Index":return Vector2.RIGHT
	return super.direction()

func stop() -> float:
	if verb()=="Turn" and stroke<.75:return .25 if stroke<.25 else .75
	return super.stop()

func motion(r: Dictionary, u: float) -> Transform3D:
	if r.index==41:return dock*Transform3D(Basis(Vector3.UP,(1-u)*PI/4),r.offset*(1-u))
	return super.motion(r,u)
