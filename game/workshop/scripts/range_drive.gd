extends "res://scripts/head_drive.gd"
## Angle is measured back from upright. The counter springs return the bare fork,
## but the assembled mast's weight wins as soon as the catch is clear.
const ID = "head_range"
const LABELS = {
	"press":"Press the mast base", "lower":"Lower the mast base", "raise":"Lift the mast base",
	"pull":"Pull the yellow knob", "fold":"Fold the mast base",
	"release":"Pull the yellow knob", "lift":"Lift the mast base",
	"aim":"Turn the yellow screw", "spin":"Spin the prism ring",
	"seat":"Slide the housing onto the mast", "unlock":"Pull the yellow knob",
	"lower_mast":"Lower the mast", "unlatch":"Pull the yellow knob",
	"raise_mast":"Lift the mast", "shelve":"Carry the finder to aisle 6",
}
const PULL = ["pull","release","unlock","unlatch"]
const UP = ["raise","lift","raise_mast"]
const DOWN = ["lower","fold","lower_mast"]
var pivot: Vector3
var swing_parts := {}
var rebound := 0.0
var falling := false
var glint: OmniLight3D

func _init() -> void:
	build_id = ID
	labels = LABELS

func setup(workshop: Node) -> void:
	equipment_id = "range_drive"
	setup_drive(workshop)
	if triggers.is_empty():return
	var joint: Dictionary = Core.data(Core.EYE).motions.finder
	pivot = game.runtime.source_to_local(ID)*AssemblyRuntime.vec(joint.pivot)
	for sid in joint.sources:swing_parts[sid] = true
	for page in Core.data(Core.EYE).order:
		if page.sub=="range" and page.page in ["sender","receiver","aim","prism","house","window"]:
			for sid in page.slots:optics[sid] = true

# Driven by the stand only after the finder has been brought to its pad.
var bridge_fold := 0.0
var bridge_pull := 0.0

func inclination() -> float:
	if game.model.assemblies[ID].parent=="head_frame":return bridge_fold
	var cmd := pending()
	if cmd=="press":return maxf(rebound,amount*.45)
	if cmd in UP:return 1.0-amount
	if cmd in DOWN:return amount
	if cmd in ["release","unlatch"] or (made.has("lower") and not made.has("raise")):return 1
	return rebound

func pose(sid: String) -> Transform3D:
	var frame := super(sid)
	var family: String = Core.data(Core.EYE).sources[sid].family
	if optics.has(sid):frame = _optical_pose(frame,family)
	var cmd := pending()
	var released_bolt := (cmd in UP or cmd in DOWN) and cmd!="lower"
	var fitting := made.has("lower") and not made.has("raise")
	var pull := amount if cmd in PULL else float(released_bolt or fitting)
	if game.model.assemblies[ID].parent=="head_frame":pull = bridge_pull
	if family in ["HD-669","HD-672"]:frame.origin.x += .008*pull
	if family=="HD-670":
		frame = frame.scaled_local(Vector3(1-.54*pull,1,1))
		frame.origin.x += .004*pull
	if swing_parts.has(sid) or family=="HD-663":frame = _rotate(frame,pivot,Vector3.RIGHT,inclination()*PI/2)
	return frame

func show_motion() -> void:
	_flex()
	super()
	# The long spring arm turns with the fork. The short leg stays against the foot.
	for family in ["HD-665-R","HD-665-L"]:
		var spring := _mesh(seats[family][0])
		if spring==null:continue
		if spring.material_override==null:
			var wire := ShaderMaterial.new()
			wire.shader = preload("res://scripts/range_spring.gdshader")
			wire.set_shader_parameter("hinge",pivot-spring.position)
			spring.material_override = wire
			spring.extra_cull_margin = .1
		spring.material_override.set_shader_parameter("angle",inclination()*PI/2)

func direction(cmd: String) -> Vector3:
	if cmd in ["aim","spin"]:return Vector3.ZERO
	if cmd in PULL:return Vector3.RIGHT
	if cmd=="seat":return (OPTICAL_CENTRE-SIDE).normalized()
	var tangent := (Vector3.BACK+Vector3.DOWN).normalized()
	return -tangent if cmd in UP else tangent

func controls() -> Array[Dictionary]:
	var cmd := pending()
	if not _on_stand() or cmd in ["","shelve"] or falling:return []
	var knob := cmd in PULL
	var mast := cmd in ["lower_mast","raise_mast"]
	var family: String = {"aim":"HD-692","spin":"HD-688","seat":"HD-694","lower_mast":"HD-694","raise_mast":"HD-694"}.get(cmd,"HD-672" if knob else "HD-666")
	var node := _mesh(seats[family][0])
	if node==null:return []
	var point := node.global_position
	if not knob and not mast and cmd not in ["aim","spin","seat"]:
		point = game.runtime.node(ID).to_global(pivot+Vector3.UP.rotated(Vector3.RIGHT,inclination()*PI/2)*.08)
	var extra := {"allowed":[game.assembly_node(ID)],"on_build":ID,"on_work":true,
		"point":point,"manual_command":cmd,"input":"drag"}
	var label: String = {"aim":"Yellow screw","spin":"Prism ring","seat":"Housing","lower_mast":"Mast","raise_mast":"Mast"}.get(cmd,"Yellow knob" if knob else "Mast base")
	if knob:extra.drag_verb = "Pull"
	if mast:
		extra.allow_body_hit = true
		extra.drag_verb = "Lift" if cmd in UP else "Lower"
	return [control_entry(node,cmd+":"+ID,label,.05,extra)]

func action_error(action: String) -> String:
	if falling:return Refusal.MOVING
	if not _on_stand() or pending().is_empty() or action!=pending()+":"+ID:return "Fit the finder parts"
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	return ""

func released(cmd: String) -> void:
	if cmd=="press":
		rebound = amount*.45
		if amount<1:amount = 0
	elif cmd in PULL and amount<1:amount = 0
	elif cmd in UP+DOWN and amount<1:
		falling = true
		return
	super(cmd)
	show_motion()

func physics(delta: float) -> void:
	if game.paused or triggers.is_empty():return
	if not _on_stand():
		if is_instance_valid(glint):glint.hide()
		if is_instance_valid(card):card.hide()
		if coated_count<0 and made.has("seat"):_glass()
		return
	if is_instance_valid(glint):glint.visible = pending()=="spin" or can_carry()
	if can_carry():
		phase = fmod(phase+delta*3,TAU)
		for family in ["HD-688","HD-689","R-30","HD-626"]:
			var sid: String = seats[family][0]
			var part := _mesh(sid)
			if part!=null:part.transform = pose(sid)
	var count: int = game.runtime.node(ID).get_child_count()
	if count!=coated_count:_glass()
	if rebound>0:
		rebound = move_toward(rebound,0,delta*2)
		show_motion()
	if falling:
		var down := pending() in DOWN
		amount = move_toward(amount,1 if down else 0,delta*1.65)
		falling = amount>0 and amount<1
		if not falling and down:work(ID,pending())
		else:show_motion()
		return
	handle_grip(delta)
	_sight()

func capture() -> Dictionary:
	return {"made":made.duplicate(),"amount":amount}

func validate(data: Variant, candidate: AssemblyModel=null, _world: Dictionary={}) -> Array[String]:
	var bad: Array[String] = ["Invalid range finder drive"]
	if not data is Dictionary or not data.get("made") is Dictionary or typeof(data.get("amount")) not in [TYPE_FLOAT,TYPE_INT] or not (data.amount>=0 and data.amount<=1):return bad
	if data.made.size()>triggers.size():return bad
	if data.amount>0:
		if data.made.size()==triggers.size():return bad
		var next: String = triggers.keys()[data.made.size()]
		if next=="shelve" or (candidate!=null and candidate.assemblies[ID].slots[triggers[next]]==""):return bad
	for cmd in triggers.keys().slice(0,data.made.size()):
		if data.made.get(cmd)!=true or (candidate!=null and candidate.assemblies[ID].slots[triggers[cmd]]==""):return bad
	return []

func apply(data: Dictionary) -> void:
	coated_count = -1
	_unpack()
	made = data.made.duplicate()
	amount = data.amount
	grip = ""
	phase = 0
	winding.let_go()
	rebound = 0
	falling = amount>0 and pending() in UP+DOWN
	if pending()=="press" or pending() in PULL:amount = 0
	show_motion()

# The tubes stand open end up beside the mast, centred on the lens plate.
const OPTICAL_CENTRE = Vector3(0,.51,-.151)
const SIDE = Vector3(-.16,.12,.35)
const GLASSES = ["HD-677","HD-681","HD-683","HD-689","HD-697"]
var optics := {}
var coated_count := -1
var card: Node3D
var spot: MeshInstance3D
var lamp: MeshInstance3D
var beam: OmniLight3D
var phase := 0.0
const BOARD_SCALE := 2.5

func _optical_pose(frame: Transform3D, family: String) -> Transform3D:
	var cmd := pending()
	var aim := 1.0 if made.has("aim") else (amount if cmd=="aim" else 0.0)
	if family=="HD-692":
		frame = _rotate(frame,frame.origin,Vector3.RIGHT,TAU*aim)
		frame.origin.x -= .001*(1-aim)
	if family in ["HD-676","HD-677","HD-678","HD-679"]:
		frame = _rotate(frame,pivot+OPTICAL_CENTRE+Vector3.LEFT*.048,Vector3.UP,-.016*(1-aim))
	var turn := TAU*amount if cmd=="spin" else phase
	if family in ["HD-688","HD-689","R-30"]:
		frame = _rotate(frame,pivot+OPTICAL_CENTRE+Vector3.LEFT*.048,Vector3.BACK,turn)
	if family=="HD-626":frame = _rotate(frame,frame.origin,Vector3.BACK,-turn*54/14)
	if made.has("seat"):return frame
	var progress := amount if cmd=="seat" else 0.0
	var path := SIDE.lerp(OPTICAL_CENTRE,progress)
	# Pass over the block before dropping into the four bolt holes.
	path.y += .15*sin(PI*progress)
	return frame.translated(-pivot-OPTICAL_CENTRE).rotated(Vector3.RIGHT,-PI/2*(1-progress)).translated(pivot+path)

func _glass() -> void:
	coated_count = game.runtime.node(ID).get_child_count()
	for family in GLASSES:
		for sid in seats[family]:
			var glass := _mesh(sid)
			if glass==null or glass.material_override!=null:continue
			var mat := StandardMaterial3D.new()
			mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			mat.albedo_color = Color("579abd42")
			mat.roughness = .07
			if family=="HD-683":
				mat.blend_mode = BaseMaterial3D.BLEND_MODE_MUL
				mat.albedo_color = Color("ff3030eb")
			if family=="HD-697":mat.albedo_color = Color("112439b0")
			if family=="HD-689":
				# A small test lamp behind the window catches the moving wedge.
				glint = OmniLight3D.new()
				glint.light_color = Color("fff0bc")
				glint.omni_range = .048
				glint.light_energy = .7
				glass.add_child(glint)
				glint.position = Vector3(.008,0,-.017)
				glint.visible = false
			glass.material_override = mat

func _mark(mesh: PrimitiveMesh, color: Color, at: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.position = at
	node.set_meta("visual_only",true)
	var finish := StandardMaterial3D.new()
	finish.albedo_color = color
	node.material_override = finish
	card.add_child(node)
	return node

func _make_card() -> void:
	card = Node3D.new()
	add_child(card)
	var stand: Node3D = game.runtime.node(ID).get_parent()
	card.global_transform = Transform3D(stand.get_parent_node_3d().global_basis,stand.global_position)
	# Stand the target behind the work. The post clamps to the rear
	# corner, beyond the 550 mm sphere swept by the turned assembly.
	card.translate_object_local(Vector3(-.46,.20,-.65))
	card.rotate_object_local(Vector3.RIGHT,PI/2)
	card.scale = Vector3.ONE*BOARD_SCALE
	var post := BoxMesh.new()
	post.size = Vector3(.024,.024,.71)/BOARD_SCALE
	_mark(post,Color("454950"),Vector3(0,.28,.495)/BOARD_SCALE)
	var arm := BoxMesh.new()
	arm.size = Vector3(.024,.28,.024)/BOARD_SCALE
	_mark(arm,Color("454950"),Vector3(0,.14,.139)/BOARD_SCALE)
	var paper := BoxMesh.new()
	paper.size = Vector3(.162,.004,.102)
	_mark(paper,Color("252d34"),Vector3.ZERO)
	var ring := TorusMesh.new()
	ring.inner_radius = .019
	ring.outer_radius = .024
	_mark(ring,Color("e8e7db"),Vector3.UP*.003)
	var dot := SphereMesh.new()
	dot.radius = .012
	dot.height = .024
	spot = _mark(dot,Color.RED,Vector3.ZERO)
	spot.scale.y = .18
	spot.material_override.emission_enabled = true
	spot.material_override.emission = Color.RED
	spot.material_override.emission_energy_multiplier = 3
	beam = OmniLight3D.new()
	card.add_child(beam)
	beam.light_color = Color.RED
	beam.omni_range = .085
	beam.light_energy = .45
	lamp = _mark(dot,Color.WHITE,Vector3(.065,.005,-.035))
	lamp.scale = Vector3.ONE*.58
	lamp.material_override.emission_enabled = true

func _sight() -> void:
	if pending() not in ["aim","spin"] and not (made.has("aim") and not made.has("spin")):
		if is_instance_valid(card):card.hide()
		return
	if not is_instance_valid(card):_make_card()
	card.show()
	var aimed := made.has("aim") or amount>=1
	var color := Color("43ef78") if aimed else Color("ff9b14")
	lamp.material_override.albedo_color = color
	lamp.material_override.emission = color
	lamp.material_override.emission_energy_multiplier = 2.0 if aimed else .6
	var hit := Color("43ef78") if aimed and pending()!="spin" else Color.RED
	spot.material_override.albedo_color = hit
	spot.material_override.emission = hit
	beam.light_color = hit
	var offset := Vector3.LEFT*.064*(1-amount) if not aimed else Vector3.ZERO
	if pending()=="spin":offset = Vector3.RIGHT.rotated(Vector3.UP,amount*TAU)*.02
	spot.position = offset+Vector3.UP*.004
	beam.position = offset+Vector3.UP*.014

# Handles of the 112 mm bow, sampled every nine degrees from range.py bend().
const HANDLES = [.069864,.084771,.093774,.099081,.10159,.101138,.098667,.095615,.092303,.088893,.085463]

func _flex() -> void:
	var lead := _mesh(seats["HD-663"][0])
	if lead==null:return
	if lead.material_override==null:
		var green := ShaderMaterial.new()
		green.shader = preload("res://scripts/range_lead.gdshader")
		green.set_shader_parameter("hinge",pivot-super.pose(seats["HD-663"][0]).origin)
		green.set_shader_parameter("home_handle",HANDLES[0])
		lead.material_override = green
		lead.extra_cull_margin = .15
	var t := inclination()*10
	var i := mini(9,floori(t))
	lead.material_override.set_shader_parameter("swing",t*PI/20)
	lead.material_override.set_shader_parameter("handle",lerpf(HANDLES[i],HANDLES[i+1],t-i))
