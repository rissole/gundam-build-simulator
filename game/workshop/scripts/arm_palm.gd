extends "res://scripts/arm_hand_bench.gd"

const END = 28
const SHOES = [0,9,14,19,22,32,33,42,43,44,45,62]
const PARK = 21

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
	action("palm.10",45,"Push")
	run_of(62,"Slide")
	screws(63,2)
	run_of(65,"Lower",5)
	run_of(70,"Snap")
	run_of(71,"Press",6)
	run_of(77,"Plug")
	assert(ops.size()==END)
	rows[77].offset = Vector3.RIGHT*.12

func supported(r: Dictionary) -> bool:return r.index in SHOES

func stock(r: Dictionary) -> Transform3D:
	if r.index in range(65,70):
		return Transform3D(Basis.IDENTITY,Vector3(19.12+.045*r.slot,1.01,-2.6)-r.at)
	return super.stock(r)

func direction() -> Vector2:
	if step==PARK:return Vector2.LEFT
	if verb()=="Turn" and stroke>=.35:return Vector2.UP
	return super.direction()

func stop() -> float:
	if verb()=="Turn" and stroke<.35:return .35
	return super.stop()

func motion(r: Dictionary, u: float) -> Transform3D:
	if verb()=="Turn":u = smoothstep(.35,1,u)
	return super.motion(r,u)

func jack_pose() -> void:
	# Imported stems are nested, each travel is relative to the preceding tube.
	var m: Node = bench.model
	# The bench faces the wrist. Its local -Z runs out along the floor rails.
	# The shoe export rounds the wrist datum to 1.1964 m.
	var datum := dock.origin.y-1.1964
	var plate := step<=1
	for side in ["L","R"]:
		m.shift("Slide_621_"+side,Vector3.FORWARD*(.25*(1-progress(0))-datum*float(plate)))
		m.shift("Shoe_621_"+side,Vector3.UP*(.245+datum)*float(plate))
	var heel := step in [2,3]
	for end in ["FL","FR","BL","BR"]:
		m.shift("Pin_622_"+end,Vector3.UP*float(heel)*(.045+.2*progress(2)))
	for key in ["IL","IR","OL","OR"]:
		var up := .045+.2*progress(2)-(.028 if key=="OL" else 0.0)
		m.shift("Block_622_"+key,Vector3.UP*up*float(heel))
	bench.state.lift = 1.17-.24*progress(4) if step in [4,5] else 0.0
	m.shift("Peg_623_R",Vector3.DOWN*.028*float(step in [4,5]))
	var rails := step in [13,14,15]
	for key in ["626","627_R"]:
		m.shift("Slide_"+key,Vector3.FORWARD*.2*(1-progress(13 if key=="626" else 14))*float(rails))
		m.shift("Shoe_"+key,Vector3.UP*.245*float(rails))
	for key in ["TubeA","TubeB","Clamp"]:
		m.shift(key+"_626_L",Vector3.BACK*.17482*float(step in [14,15]))
	m.shift("Jaw_626_L",Vector3.RIGHT*.004*float(step in [14,15]))

	bench.state.L = 2.255
	bench.state.R = 2.255
	side_head("621_R",1.4864,-.131,float(step==1))
	side_head("640_L",1.3004,.156,float(step in [6,7])*(1-.18*(1-progress(6))/.468))
	side_head("624_L",1.1764,.14767,float(step in [8,9])*(1-.15*(1-progress(8))/.44301))
	side_head("627_R",1.0364,-.131,float(step==15))
	side_head("629_R",1.0364,-.179,float(step in [22,23])*(1-.36*(1-progress(22))/.537))
	m.shift("Jaw_621_R",Vector3.BACK*.004*float(step==1))
	for key in ["627_R","629_R"]:
		var active := step==15 if key=="627_R" else step in [22,23]
		m.shift("Boss_"+key,Vector3.BACK*.08*float(active))
		m.shift("Jaw_"+key,Vector3.RIGHT*.004*float(active))
	for end in ["F","B"]:
		m.shift("Jaw_624_"+end+"_L",Vector3.FORWARD*(.035 if end=="F" else -.035)*float(step in [8,9]))

	# All four pockets keep their own plug until the last screw is tight.
	var park := progress(PARK)
	bench.state.front = .06+.62*smoothstep(.45,1,park)
	for i in range(42,46):
		var tag := "_628_"+str(i-41)
		var u := progress(rows[i].order)
		var extend := (1-.19*(1-smoothstep(.35,1,u))/.43444)*float(step>=16)*(1-smoothstep(.16,.45,park))
		for tube in ["TubeA","TubeB","TubeC","TubeD","Plug"]:
			m.shift(tube+tag,Vector3.BACK*extend*(.045 if tube=="TubeA" else .09736))
		m.shift("Nose"+tag+"L",Vector3.FORWARD*.052*float(extend>0))
		# Clear the rear face while the hook swings, take up on the shoulder.
		m.shift("Nose"+tag+"R",Vector3.BACK*.0003*float(extend>0))
		m.parts["Nose"+tag+"R"].rotation.z = PI*minf(1,u/.35)*(1-smoothstep(0,.16,park))
	bench._pose()

func side_head(tag: String, height: float, travel: float, fraction: float) -> void:
	if fraction>0:bench.state[tag.right(1)] = height
	for tube in ["TubeA","TubeB","Head"]:
		bench.model.shift(tube+"_"+tag,Vector3.RIGHT*travel*fraction)

func entry() -> Dictionary:
	var e := super.entry()
	if step==PARK:
		e.point = bench.entry_for("front").point
		if not held:
			e.node = bench.model.parts.Front_Grip
			e.input = "pickup"
			e.verb = "Grip"
		e.label = "Front post"
	return e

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
	if step==PARK:
		for node in guide.lit:node.material_overlay = null
		guide.lit.clear()
		guide.active = bench.model.parts.Front_Grip
		guide._colour(guide.active)
		var post: Node3D = bench.model.parts.Front_Post
		guide.goal.show_node(post,"park",post.global_transform.translated(Vector3.LEFT*(.68-bench.state.front)))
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
