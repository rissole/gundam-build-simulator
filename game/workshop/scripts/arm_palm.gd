extends "res://scripts/arm_hand_bench.gd"

const END = 27
const SHOES = [0,9,14,19,22,32,33,42,43,44,45,62]
var holders := {}

func book() -> String:return "arm_palm"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	parts("palm.json")
	run_of(0,"Push")
	screws(1,8)
	run_of(9,"Lift")
	screws(10,4)
	run_of(14,"Lower")
	screws(15,4)
	run_of(19,"Slide")
	screws(20,2)
	run_of(22,"Clamp")
	screws(23,6)
	for i in range(29,32):run_of(i,"Tap")
	for i in [32,33]:run_of(i,"Push")
	screws(34,8)
	for i in range(42,46):run_of(i,"Turn")
	screws(46,16)
	run_of(62,"Slide")
	screws(63,2)
	run_of(65,"Lower",5)
	run_of(70,"Snap")
	run_of(71,"Press",6)
	run_of(77,"Plug")
	assert(ops.size()==END)
	rows[77].offset = Vector3.RIGHT*.12
	for i in SHOES:
		var jaw := Shape.new()
		var box: AABB = dock*rows[i].box
		var p := box.get_center()
		if i in range(42,46):
			p.x = 23.23
			p.z = box.end.z
			jaw.box(Transform3D(Basis.IDENTITY,Vector3.FORWARD*.025),Vector3(.122,.122,.05),"ochre")
			jaw.rod(Vector3.ZERO,Vector3.BACK*.22,.013,"steel")
			jaw.rod(Vector3.BACK*.22+Vector3.LEFT*.08,Vector3.BACK*.22+Vector3.RIGHT*.08,.013,"rubber")
		else:
			p.y = box.position.y
			for side in [-1,1]:
				var x: float = side*box.size.x*.25
				jaw.box(Transform3D(Basis.IDENTITY,Vector3(x,-.009,0)),Vector3(minf(.045,box.size.x*.48),.018,minf(.04,box.size.z)),"ochre")
				jaw.rod(Vector3(x,-.018,0),Vector3(x,-.085,0),.008,"steel")
		holders[i] = [jaw.commit(self,"HandShoe"),p]

func supported(r: Dictionary) -> bool:return r.index in SHOES

func stock(r: Dictionary) -> Transform3D:
	if r.index in range(65,70):
		return Transform3D(Basis.IDENTITY,Vector3(19.12+.045*r.slot,1.01,-2.6)-r.at)
	return super.stock(r)

func direction() -> Vector2:
	if verb()=="Turn" and stroke>=.35:return Vector2.UP
	return super.direction()

func stop() -> float:
	if verb()=="Turn" and stroke<.35:return .35
	return super.stop()

func motion(r: Dictionary, u: float) -> Transform3D:
	if verb()=="Turn":u = smoothstep(.35,1,u)
	return super.motion(r,u)

func jack_pose() -> void:
	bench.state.front = lerpf(.06,.68,progress(22))
	bench._pose()
	for i in holders:
		var r: Dictionary = rows[i]
		var handle: MeshInstance3D = holders[i][0]
		var block: bool = i in range(42,46)
		var last: int = 22 if block else 16 if i in [32,33] else r.order+1
		handle.visible = (step>=r.order or available(r)) and step<=last
		if not handle.visible:continue
		var u := progress(r.order)
		handle.position = holders[i][1]+dock.basis*r.offset*(1-(smoothstep(.35,1,u) if block else u))
		if block:handle.rotation.z = PI*.5*minf(1,u/.35)

# Pocket order is free. Keep the selected seat across an interrupted turn.
func capture() -> Dictionary:
	var data := super.capture()
	data.blocks = []
	for i in range(16,20):data.blocks.append(ops[i].members[0])
	return data

static func valid_palm(state: Dictionary) -> bool:
	var copy := state.duplicate()
	copy.job = state.job.duplicate()
	var blocks = copy.job.get("blocks")
	if not blocks is Array or blocks.size()!=4:return false
	for i in range(42,46):
		if not blocks.has(float(i)):return false
	copy.job.erase("blocks")
	return oil_valid(copy,END)

func restore(data: Dictionary) -> void:
	for i in 4:
		var n := int(data.get("blocks",[42,43,44,45])[i])
		rows[n].order = 16+i
		ops[16+i].members[0] = n
	super.restore(data)

func available(r: Dictionary) -> bool:
	return step>=16 and step<20 and r.index in range(42,46)

func refresh() -> void:
	super.refresh()
	if step in range(16,20) and not held:
		for i in range(step+1,20):guide._colour(rows[ops[i].members[0]].mesh)

func controls() -> Array[Dictionary]:
	var result := super.controls()
	if step in range(16,20) and not held:
		for i in range(step+1,20):
			var r: Dictionary = rows[ops[i].members[0]]
			var e := entry()
			e.node = r.mesh
			e.point = stock(r)*r.at
			e.control_id = "block:"+str(i)
			result.append(e)
	return result

func take() -> void:
	if step in range(16,20):
		for i in range(step+1,20):
			var n: int = ops[i].members[0]
			if mast.game.target.get("node")==rows[n].mesh:
				ops[i].members[0] = current().index
				current().order = i
				ops[step].members[0] = n
				rows[n].order = step
				break
	super.take()
