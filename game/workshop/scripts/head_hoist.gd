extends "res://scripts/head_drive.gd"
## Fixed parent at the neck datum. The bench and the stand share the same
## assembly, including during a partial stroke and while restoring a save.
const Stand = preload("res://scripts/head_stand.gd")
const Bridge = preload("res://scripts/bridge_motion.gd")
const Power = preload("res://scripts/head_power.gd")
const Face = preload("res://scripts/head_face.gd")
const Crest = preload("res://scripts/head_crest.gd")
const M = preload("res://scripts/head_motion.gd")
const ID := "head_frame"
var strokes := {}
var loose := {}
var groups := {}
var poses := {}
var stock: Dictionary
var ghost: Node3D
var coast := 0.0
var powered := {}
var bench: StaticBody3D
var trolley: Node3D
var line: MeshInstance3D
var boom: MeshInstance3D
var jib: MeshInstance3D
var clamp: Node3D
var hub_grab: Node3D
var fall: MeshInstance3D
var block: Node3D
var spreader: Node3D
var solids := {}
var wheel: MeshInstance3D
var pickup: Node3D
var rests: Node3D
var seat_pad: Node3D
var packing: Node3D
var fan_rest: Node3D
var cable_rest: Node3D
var rig_shapes := {}
const STUD := "HD-208__HD_bowl_1_001"
var stud: MeshInstance3D
var lifting_link: Node3D
var shell_clamp: Node3D
var brow_clamp: Node3D
var edge_grab: MeshInstance3D
var corner_driver: MeshInstance3D
var extension: MeshInstance3D
var supply_shelf: Node3D
var shelf_load: MeshInstance3D
var shelf_solid: CollisionShape3D
var shelf_uid := ""
var feed_cmd := ""
var feed := 1.0
const FEED_SECONDS := 2.6
var brow_pad: MeshInstance3D
var bridge_bed: Node3D
var caught: StandardMaterial3D
var trestles: Node3D
var pin_tray: Node3D
var loan: MeshInstance3D
const Kit = preload("res://scripts/rig_kit.gd")

func setup(workshop: Node) -> void:
	equipment_id = "head_hoist"
	build_id = ID
	setup_drive(workshop)
	if not game.model.assemblies.has(ID):return
	stock = Core.data(Core.EYE).sources
	strokes = game.runtime.definition(ID).strokes
	for cmd in strokes:labels[cmd] = strokes[cmd].label
	for sid in game.runtime.definition(ID).slots:
		groups[sid] = game.model.slot_definition(ID,sid).page
	ghost = Target.new(game.runtime)
	add_child(ghost)
	_unpack()

func _on_stand() -> bool:
	return not strokes.is_empty() and Stand.available(game.model)

func _unpack() -> void:
	if not _on_stand():return
	if bench==null:
		bench = StaticBody3D.new()
		bench.name = "HeadBench"
		bench.collision_layer = PhysicsLayers.WORLD
		add_child(bench)
		bench.global_transform = game.runtime.node(ID).global_transform
		_build_bench()
	var loads := ["take_501","take_502","take_747"]
	for side in ["left","right"]:
		if strokes.has("push_"+side):loads.append("push_"+side)
	var next := pending()
	if next.begins_with("shell_") and feed_cmd!=next:
		feed_cmd = next
		feed = 1 if amount>0 else 0
		poses.erase(strokes[next].load)
	if not next.is_empty() and not strokes[next].load.is_empty() and next not in loads:
		loads.append(next)
	# A previously presented load may now be fitted or back in its support
	# after restoring an earlier save. Only the active loads have loose meshes.
	var visible_loads := loads.map(func(cmd):return strokes[cmd].load)
	for uid in loose:
		if uid not in visible_loads:
			loose[uid].visible = false
			solids[uid].disabled = true
	for cmd in loads:
		var uid: String = strokes[cmd].load
		var show_piece: bool = not made.has(cmd) and (cmd!="take_747" or made.has("shelf"))
		if cmd.begins_with("push_"):show_piece = pending()==cmd
		if show_piece and not loose.has(uid):
			var node := MeshInstance3D.new()
			node.mesh = Core.mesh(uid)
			bench.add_child(node)
			loose[uid] = node
			if cmd!="take_747":
				var col := CollisionShape3D.new()
				col.shape = node.mesh.create_trimesh_shape()
				bench.add_child(col)
				solids[uid] = col
		if loose.has(uid):
			loose[uid].visible = show_piece
			if show_piece:loose[uid].transform = pose(uid)
			if solids.has(uid):
				solids[uid].disabled = not show_piece
				solids[uid].transform = pose(uid)

	_fan_lead()
	var clip: String = seats["HD-750"][0]
	var spring := _mesh(clip)
	var t := _stroke("draw")
	if spring and (t>.872 and t<.92 or spring.has_meta("snap")):
		if t<=.872 or t>=.92:
			spring.mesh = Core.mesh(clip)
			spring.remove_meta("snap")
		else:
			spring.set_meta("snap",true)
			_deform(spring,clip,M.clip_lip,t)
	if made.has("offer_hd-701_001"):_bridge_motion()
	Power.update(self)
	_bridge_bed(next)
	_shelf(next)
	_driver(next)
	_loan()
	_top_supports()
	_rig()

# Two narrow rests on the head bench keep the middle clear for the pins
# and hanging leads. The locating fingers descend with the plate.
func _bridge_bed(cmd: String) -> void:
	var active := (cmd=="offer_hd-701_001" or made.has("offer_hd-701_001")) and not made.has("bring_bridge")
	if active and not bridge_bed:
		bridge_bed = Node3D.new()
		bench.add_child(bridge_bed)
		var steel := Core.Finish.material("K.Steel")
		for side in [-1,1]:
			game.primitives.box(bridge_bed,Bridge.BED+Vector3(side*.607,.095,.064),Vector3(.058,.19,.50),steel)
		for side in [-1,1]:
			game.primitives.box(bridge_bed,Bridge.BED+Vector3(side*.43,.19,.145),Vector3(.045,.38,.04),steel)
	if bridge_bed:
		bridge_bed.visible = active
		var lift := 1-_stroke("seat_plate")
		for i in [2,3]:
			var post: Node3D = bridge_bed.get_child(i)
			var height := .25+.13*lift
			post.position.y = height*.5
			post.scale.y = height/.38

# Only the exposed shelf of the stand magazine occupies the deck.
# Present the next support in build order, with the long edge upright.
func _shelf(current: String) -> void:
	var waiting := ""
	if made.has("brow_5"):
		for cmd in strokes:
			if cmd.begins_with("shell_") and (cmd!=current or feed<1) and not made.has(cmd):
				waiting = strokes[cmd].load
				break
	# During pickup the loose mesh itself occupies the shelf. Advance
	# the magazine only after the operator can take the new grip.
	var occupied := feed<1 and current==feed_cmd and not current.is_empty()
	if shelf_load:
		shelf_load.visible = not occupied
		shelf_solid.disabled = occupied or waiting.is_empty()
	if waiting==shelf_uid:return
	shelf_uid = waiting
	if waiting.is_empty():
		supply_shelf.visible = false
		shelf_solid.disabled = true
		return
	if not supply_shelf:
		supply_shelf = Node3D.new()
		bench.add_child(supply_shelf)
		supply_shelf.position = M.MAGAZINE-Vector3.UP*.054
		var steel := Core.Finish.material("K.Steel")
		for x in [-.24,.24]:
			game.primitives.box(supply_shelf,Vector3(x,.016,0),Vector3(.04,.032,1.30),steel)
		game.primitives.box(supply_shelf,Vector3(0,.043,0),Vector3(.78,.022,1.60),steel)
		shelf_load = MeshInstance3D.new()
		supply_shelf.add_child(shelf_load)
		shelf_solid = CollisionShape3D.new()
		bench.add_child(shelf_solid)
	supply_shelf.visible = true
	shelf_load.mesh = Core.mesh(waiting)
	var cmd: String = game.model.slot_definition(ID,waiting).stroke
	shelf_load.transform = supply_shelf.transform.inverse()*M.magazine(cmd,shelf_load.mesh.get_aabb())
	shelf_load.visible = not occupied
	shelf_solid.shape = shelf_load.mesh.create_trimesh_shape()
	shelf_solid.transform = supply_shelf.transform*shelf_load.transform
	shelf_solid.disabled = occupied

# The high rear fold hides the screw as it advances. Follow the same
# driver handle all the way down the bore, including after a save.
func _driver(cmd: String) -> void:
	if extension:extension.visible = false
	# A side screw loads through the offset driver after its lower pair.
	if cmd.is_empty() and made.has("shell_203_r") and not made.has("corner_018"):
		var side := "corner_018" if made.has("corner_017") else "corner_017"
		var sid: String = strokes[side].contact
		var lower: String = game.model.slot_definition(ID,sid).requires[0]
		if game.model.assemblies[ID].slots[lower]!="":cmd = side
	if not cmd.begins_with("corner_"):
		if corner_driver:corner_driver.visible = false
		return
	if not corner_driver:
		corner_driver = MeshInstance3D.new()
		bench.add_child(corner_driver)
		var handle := CylinderMesh.new()
		handle.height = .085
		handle.top_radius = .018
		handle.bottom_radius = .015
		handle.material = Core.Finish.material("K.Ochre")
		corner_driver.mesh = handle
		game.primitives.box(corner_driver,Vector3(0,-.065,0),Vector3(.006,.046,.006),Core.Finish.material("K.Steel"))
		extension = game.primitives.box(bench,Vector3.ZERO,Vector3(.38,.018,.018),Core.Finish.material("K.Steel"))
		extension.visible = false
	var axis := -direction(cmd)
	corner_driver.visible = true
	corner_driver.transform = Transform3D(Basis(Quaternion(Vector3.UP,axis)),
		pose(strokes[cmd].contact).origin+axis*.097)
	var offset: float = strokes[cmd].get("extension",0.0)
	corner_driver.get_child(0).visible = offset==0
	if offset!=0:
		extension.visible = true
		extension.position = corner_driver.position+Vector3.RIGHT*offset*.5
		corner_driver.position.x += offset
		if not extension.get_child_count():
			game.primitives.box(extension,Vector3.ZERO,Vector3(.008,.088,.008),Core.Finish.material("K.Steel"))
		extension.get_child(0).transform = Transform3D(corner_driver.basis,Vector3.LEFT*offset*.5-axis*.044)

# The pin belongs to the later faceplate page. Only that mesh travels
# from its tray and back, without creating a second stock item.
func _top_supports() -> void:
	var active := made.has("hang_left_3") and not made.has("lower_top")
	if active and not trestles:
		trestles = Node3D.new()
		bench.add_child(trestles)
		var steel := Core.Finish.material("K.Steel")
		for z in [-.02,.42]:
			for side in [-1,1]:
				game.primitives.box(trestles,M.BENCH+Vector3(.22*side,.1875,z),Vector3(.055,.375,.065),steel)
		# The crest block and arms lie below the arch feet.
		for x in [-.38,0,.38]:
			var h := .012 if x==0 else .020
			game.primitives.box(trestles,M.BENCH+Vector3(x,h*.5,-.54+absf(x)*.23),Vector3(.09,h,.09),steel)
		for side in [-1,1]:
			game.primitives.box(trestles,M.BENCH+Vector3(side*.42,.012,.56),Vector3(.09,.024,.08),steel)
			for z in [-.35,.56]:
				game.primitives.box(trestles,M.BENCH+Vector3(side*(.705 if z<0 else .65),.0101,z),Vector3(.06,.0202,.05),steel)
		brow_pad = game.primitives.box(bench,M.BENCH+Vector3(0,.05,-.22),Vector3(.22,.10,.54),steel)
		stud = MeshInstance3D.new()
		stud.mesh = Core.mesh(STUD)
		bench.add_child(stud)
	if trestles:
		trestles.visible = active
		brow_pad.visible = made.has("post_006") and not made.has("brow_5")
		stud.visible = pending() in ["try_stud","return_stud"]
		if stud.visible:stud.transform = _stud_pose()

func _stud_pose() -> Transform3D:
	var back := _stroke("return_stud")
	var seat := Core.seat(STUD)
	seat.basis = Basis(Vector3.UP,PI*.5*(_stroke("try_stud")-1-minf(1,back*2)))
	seat.origin.y += maxf(0,back-.5)*.24
	return M.top(0)*seat

func _loan() -> void:
	var active := pending() in ["test_pin","trip_hook","return_pin"]
	if active and not pin_tray:
		pin_tray = Node3D.new()
		bench.add_child(pin_tray)
		pin_tray.position = Vector3(1.71,0,-.39)
		var steel := Core.Finish.material("K.Steel")
		game.primitives.box(pin_tray,Vector3(0,.002,0),Vector3(.12,.004,.12),steel)
		for side in [-1,1]:
			game.primitives.box(pin_tray,Vector3(.058*side,.01,0),Vector3(.004,.012,.12),steel)
			game.primitives.box(pin_tray,Vector3(0,.01,.058*side),Vector3(.112,.012,.004),steel)
		loan = MeshInstance3D.new()
		loan.mesh = Core.mesh(M.LOAN)
		bench.add_child(loan)
	if pin_tray:
		pin_tray.visible = active
		loan.visible = active
		if active:loan.transform = _pin_pose()

func _pin_pose() -> Transform3D:
	return M.trial_pin(_stroke("test_pin"),_stroke("trip_hook"),_stroke("return_pin"))

func _piece(part: String) -> MeshInstance3D:
	var node := Kit.add(bench,"head_bench",part)
	# The rail and attachments have open centres. Keep the actual
	# clearance rather than spanning the space between the jaws.
	var col := CollisionShape3D.new()
	col.shape = node.mesh.create_trimesh_shape()
	bench.add_child(col)
	rig_shapes[node] = col
	return node

func _build_bench() -> void:
	_piece("Bed")
	_piece("Rail")
	_block(Vector3(.70,-.683,0),Vector3(.46,.11,1.1))
	_block(Vector3(2.47,.995,.82),Vector3(.13,3.49,.13))
	_block(M.BENCH+Vector3(0,-.43,.05),Vector3(1.78,.64,1.30))
	shell_clamp = Node3D.new()
	bench.add_child(shell_clamp)
	var jaw := Core.Finish.material("K.Steel")
	game.primitives.box(shell_clamp,Vector3(.102,.049,0),Vector3(.014,.018,.112),jaw)
	for z in [-.045,.045]:
		game.primitives.box(shell_clamp,Vector3(.102,-.05,z),Vector3(.018,.205,.018),jaw)
		game.primitives.box(shell_clamp,Vector3(0,-.14,z),Vector3(.22,.024,.018),jaw)
		game.primitives.box(shell_clamp,Vector3(0,-.171,z),Vector3(.032,.05,.026),jaw)
	# HD-221 folds back towards the crown. Follow its two parallel faces
	# (0.08 x + 0.30 y - z constant) and bridge the jaws above the lip.
	edge_grab = game.primitives.box(bench,Vector3.ZERO,Vector3(.105,.014,.015),jaw)
	brow_clamp = Node3D.new()
	bench.add_child(brow_clamp)
	var normal := Vector3(.08,.30,-1).normalized()
	var along := Vector3(1,0,.08).normalized()
	brow_clamp.basis = Basis(along,along.cross(normal),-normal)
	var red := Core.Finish.material("K.Red")
	var half := .007/Vector3(.08,.30,-1).length()
	for side in [-1,1]:
		game.primitives.box(brow_clamp,Vector3(0,.009,side*(half+.006)),Vector3(.068,.042,.012),red)
	game.primitives.box(brow_clamp,Vector3(0,.036,0),Vector3(.068,.012,.04),jaw)
	game.primitives.box(brow_clamp,Vector3(0,.095,0),Vector3(.018,.114,.018),jaw)
	trolley = _piece("Carriage")
	clamp = _piece("Yoke")
	pickup = _piece("Pickup")
	wheel = _piece("Wheel")
	hub_grab = _piece("Mandrel")
	block = _piece("Hook")
	spreader = _piece("Spreader")
	rests = _piece("Rests")
	rests.position = M.BENCH
	seat_pad = Node3D.new()
	bench.add_child(seat_pad)
	for x in [1.39,1.89]:
		game.primitives.box(seat_pad,Vector3(x,.015,0),Vector3(.10,.03,.22),Core.Finish.material("K.Steel"))
	packing = Node3D.new()
	bench.add_child(packing)
	for z in [-.12,.32]:
		game.primitives.box(packing,M.BENCH+Vector3(0,.046,z),Vector3(.65,.092,.06),Core.Finish.material("K.Steel"))
	for side in [-1,1]:
		for cap in [Vector3(.285,.015,-.36),Vector3(.15,.015,.58)]:
			game.primitives.box(packing,M.BENCH+cap*Vector3(side,1,1),Vector3(.09,.03,.09),Core.Finish.material("K.Steel"))
	# The flange runs on two strips up to the rear wall. The formed lead
	# slides across two saddles while the bracket bears on a separate pad.
	fan_rest = Node3D.new()
	cable_rest = Node3D.new()
	for support in [fan_rest,cable_rest]:
		bench.add_child(support)
		support.position = M.BENCH
	var steel := Core.Finish.material("K.Steel")
	for side in [-1,1]:
		game.primitives.box(fan_rest,Vector3(.083*side,.0075,.555),Vector3(.052,.015,.108),steel)
	for z in [.04,.14]:
		game.primitives.box(cable_rest,Vector3(-.12,.018,z),Vector3(.20,.036,.034),steel)
	# A backrest under the long bend and a fence against the upright.
	game.primitives.box(cable_rest,Vector3(-.17,.018,.435),Vector3(.20,.036,.034),steel)
	game.primitives.box(cable_rest,Vector3(-.31,.27,.554),Vector3(.032,.54,.028),steel)
	game.primitives.box(cable_rest,Vector3(-.204,.521,.554),Vector3(.18,.038,.028),steel)
	game.primitives.box(cable_rest,Vector3(-.06,.015,-.21),Vector3(.116,.03,.164),steel)
	var wire := CylinderMesh.new()
	wire.top_radius = .008
	wire.bottom_radius = .008
	wire.height = 1
	wire.material = Core.Finish.material("K.Steel")
	line = MeshInstance3D.new()
	line.mesh = wire
	trolley.add_child(line)
	boom = game.primitives.box(trolley,Vector3.ZERO,Vector3(1,.064,.064),steel)
	jib = game.primitives.box(trolley,Vector3.ZERO,Vector3(.064,.058,1),steel)
	fall = MeshInstance3D.new()
	fall.mesh = wire
	bench.add_child(fall)

func _block(at: Vector3, size: Vector3) -> void:
	var shape := BoxShape3D.new()
	shape.size = size
	var solid := CollisionShape3D.new()
	solid.shape = shape
	solid.position = at
	bench.add_child(solid)

func _top_pose() -> Transform3D:
	return M.top(_stroke("raise_top"),_stroke("cross_top"),_stroke("lower_top"))

# A low link between the M30 lifting holes leaves the hook below the drum
# at the upper stop. The cross pin bears in the throat of the hook.
func _link() -> void:
	lifting_link = Node3D.new()
	bench.add_child(lifting_link)
	var steel := Core.Finish.material("K.Steel")
	for z in [-.02,.42]:
		var shank := CylinderMesh.new()
		shank.top_radius = .014
		shank.bottom_radius = .014
		shank.height = .065
		shank.material = steel
		var node := MeshInstance3D.new()
		node.mesh = shank
		lifting_link.add_child(node)
		node.position = Vector3(0,2.1325,z)
		game.primitives.box(lifting_link,Vector3(0,2.155,z),Vector3(.126,.022,.03),steel)
	for side in [-1,1]:
		game.primitives.box(lifting_link,Vector3(.054*side,2.155,.20),Vector3(.018,.022,.44),steel)
		var z: float = .10+.056*side
		game.primitives.box(lifting_link,Vector3(0,2.155,z),Vector3(.11,.022,.016),steel)
		game.primitives.box(lifting_link,Vector3(0,2.105,z),Vector3(.022,.101,.016),steel)
	game.primitives.box(lifting_link,Vector3(0,2.060,.10),Vector3(.010,.010,.112),steel)

func _rig() -> void:
	var cmd := pending()
	var point := Vector3(2.31,2.07,.045)
	hub_grab.visible = not made.has("take_501")
	fall.visible = hub_grab.visible
	clamp.visible = not made.has("turn_base")
	rests.visible = made.has("turn_base") and not made.has("lower_right")
	pickup.visible = clamp.visible
	wheel.visible = clamp.visible
	fan_rest.visible = made.has("lower_right") and not made.has("shelf")
	cable_rest.visible = made.has("shelf") and not made.has("draw")
	seat_pad.visible = made.has("hang_lower") and not made.has("seat_lower")
	packing.visible = rests.visible and not made.has("lift_right")
	spreader.visible = cmd in ["lower_left","lower_right","lift_left","lift_right","push_left","push_right"]
	var lifting := cmd in ["raise_top","cross_top","lower_top"]
	if lifting and not lifting_link:_link()
	if lifting_link:lifting_link.visible = lifting
	if lifting:
		lifting_link.transform = _top_pose()
		point = _top_pose()*Vector3(0,2.010,.10)
	elif clamp.visible:
		var roll := .35*_stroke("tip")+.65*_stroke("turn_base")
		var plate := _stroke("take_502")
		point = M.pick(roll,plate,made.has("take_501"))
		clamp.position = M.base(roll)*M.BASE_CENTRE+Vector3.UP*(M.DROP+.43*(1-plate))
		pickup.position = point
		wheel.position = clamp.position+Vector3(.825,-M.DROP,0)
		wheel.basis = M.base(roll).basis
		if hub_grab.visible:
			hub_grab.position = pose(strokes.take_501.load).origin
			var end := M.base(0)*M.HUB_CENTRE+Vector3.UP*.16*(1-_stroke("take_501"))
			fall.position = Vector3(end.x,(end.y+point.y)*.5,end.z)
			fall.scale.y = point.y-end.y
	elif cmd in ["push_left","push_right"]:
		point = pose(strokes[cmd].load).origin+Vector3(.005 if cmd=="push_right" else -.005,.2449,-.062)
		spreader.position = point
		spreader.rotation.y = 0
	elif spreader.visible:
		var left := cmd.ends_with("_left")
		point = M.rail_pick(left,amount) if cmd.begins_with("lift_") else M.gate_pick(left,amount)
		spreader.position = point
		spreader.rotation.y = atan2(.135,.85)*(1 if left else -1)
	edge_grab.visible = false
	shell_clamp.visible = false
	brow_clamp.visible = false
	if made.has("brow_5") and not made.has("shell_221"):
		var previous := ""
		for key in strokes:
			if key.begins_with("shell_") and made.has(key):previous = key
		if not previous.is_empty():
			var last: Dictionary = strokes[previous]
			var held: bool = last.has("pick") and (not made.has(last.lock) if last.has("lock") else game.model.assemblies[ID].slots[last.release].is_empty())
			point = _shell_hook(previous,Core.seat(last.load),held)
		if cmd.begins_with("shell_"):
			var hook := _shell_hook(cmd,pose(strokes[cmd].load),feed>=M.TAKE)
			point = M.empty_hook(point,hook,feed)
	elif made.has("shell_221") and game.model.assemblies[ID].slots[strokes.shell_221.release].is_empty():
		point = _shell_hook("shell_221",Core.seat(strokes.shell_221.load),true)
	var finish_hook := Face.rig(self)
	var crest_hook := Crest.rig(self)
	if crest_hook != Vector3.ZERO:finish_hook = crest_hook
	if finish_hook != Vector3.ZERO:point = finish_hook
	block.position = point
	# Keep the wheels on the beam. Extend the fall outboard and forward
	# from the carriage while feeding the opposite side of the stand.
	var feeding := (made.has("brow_5") and not made.has("offer_hd-701_001")) or finish_hook != Vector3.ZERO
	trolley.position = Vector3(clampf(point.x,-.74,2.36) if feeding else point.x,2.385,.045)
	var reach := point-trolley.position
	boom.visible = feeding
	jib.visible = feeding
	boom.position = Vector3(reach.x*.5,0,0)
	boom.scale.x = absf(reach.x)+.064
	jib.position = Vector3(reach.x,0,reach.z*.5)
	jib.scale.z = absf(reach.z)+.064
	line.scale.y = trolley.position.y-point.y-.17
	line.position = Vector3(reach.x,-line.scale.y*.5,reach.z)
	for part in rig_shapes:
		var col: CollisionShape3D = rig_shapes[part]
		if col.disabled==part.visible:col.disabled = not part.visible
		if col.transform!=part.transform:col.transform = part.transform

# Carry the attachment in the same local frame as the load, even as
# the load rolls off the upright shelf. The fall stays vertical.
func _shell_hook(cmd: String, at: Transform3D, attached: bool) -> Vector3:
	var job: Dictionary = strokes[cmd]
	var move := at*Core.seat(job.load).inverse()
	if job.has("edge"):
		var edge := AssemblyRuntime.vec(job.edge)
		var out := Vector3.RIGHT*signf(edge.x)
		if attached:
			edge_grab.visible = true
			edge_grab.transform = move*Transform3D(Basis.IDENTITY,edge+out*.045)
		return move*(edge+out*.085)-Vector3.UP*.05
	var pick := AssemblyRuntime.vec(job.pick)
	if cmd=="shell_221":
		brow_clamp.visible = attached
		brow_clamp.position = move*pick
		return brow_clamp.transform*(Vector3.UP*.145)-Vector3.UP*.05
	shell_clamp.visible = attached
	var turn := Basis(Vector3.UP,0 if pick.x>0 else PI)
	shell_clamp.transform = move*Transform3D(turn,pick+Vector3.UP*.17)
	return shell_clamp.transform*Vector3(.102,.049,0)-Vector3.UP*.05

func pending() -> String:
	for cmd in strokes:
		if made.has(cmd):continue
		if cmd.begins_with("shell_") and not made.has("shell_113_r"):
			var finder = game.equipment.get_equipment("range_drive")
			if finder==null or not finder.stored():return ""
		if cmd=="offer_hd-701_001":
			var second = game.equipment.get_equipment("second_drive")
			if second==null or not second.made.has("shelve"):return ""
		var sid: String = strokes[cmd].after
		return cmd if sid.is_empty() or not game.model.assemblies[ID].slots[sid].is_empty() else ""
	return ""

func _stroke(cmd: String) -> float:
	if made.has(cmd):return 1.0
	# An idle seat never needs to search the full list of stand strokes.
	return amount if amount>0 and cmd==pending() else 0.0

func pose(sid: String) -> Transform3D:
	if not poses.has(sid):poses[sid] = _moving_pose(sid)
	return poses[sid]

func _moving_pose(sid: String) -> Transform3D:
	var seat := Core.seat(sid)
	var number: String = stock[sid].family
	var side := "left" if seat.origin.x<0 else "right"
	var at := Transform3D.IDENTITY
	if groups[sid].begins_with("power"):
		return Power.pose(self,sid,game.model.slot_definition(ID,sid),seat,number)
	if groups[sid].begins_with("face_"):
		return Face.pose(self,sid,game.model.slot_definition(ID,sid),seat,number)
	if groups[sid].begins_with("crest_"):
		return Crest.pose(self,sid,game.model.slot_definition(ID,sid),seat,number)
	if made.has("offer_mask") and stock[sid].sub=="latch":
		return Face.latch(self,sid,seat,number)
	if groups[sid]=="bridge":
		return Bridge.pose(self,sid,game.model.slot_definition(ID,sid),seat,number)
	if stock[sid].sub in ["guards","bowl"]:
		var slot: Dictionary = game.model.slot_definition(ID,sid)
		if slot.has("stroke"):
			var cmd: String = slot.stroke
			var t := _stroke(cmd)
			var travel := AssemblyRuntime.vec(slot.travel)
			if slot.has("turns"):
				seat.basis = Basis(travel.normalized(),TAU*slot.turns*(1-t))*seat.basis
			if groups[sid]=="flank" and cmd.begins_with("shell_"):
				# Bring the lip over the ring before dropping it into the seam.
				travel.x *= 1-smoothstep(0,.45,t)
				travel.y *= 1-smoothstep(.35,1,t)
				seat.origin += travel
			else:seat.origin += travel*(1-t)
			if cmd==feed_cmd and feed<1 and not made.has(cmd):
				return M.supply(cmd,Core.mesh(sid).get_aabb(),seat,feed)
		return seat
	match groups[sid]:
		"brow":
			var spec: Dictionary = game.model.slot_definition(ID,sid)
			if spec.has("brow"):
				var arm := Core.seat(spec.arm).origin
				var height: float = [.072414,.055,.07884][int(spec.brow.right(1))/2]
				var t := _stroke(spec.brow)
				at = M.brow(arm,height,t)
				if number=="L-10020":seat.origin.z -= .005*(1-t)
		"ring":
			if number=="HD-588":
				# The shank axis is 7 mm behind the socket centre.
				var turn := _stroke(game.model.slot_definition(ID,sid).wind_post)
				seat *= M.about(Vector3(0,0,.007),Vector3.UP,TAU*1.25*(turn-1))
				seat.origin.y += .018*(1-turn)
		"beams","arches","crest","sills","roof","ledge":
			at = _top_pose()
			if number=="N-16" and groups[sid]=="roof":
				var turn := _stroke(game.model.slot_definition(ID,sid).nut)
				seat.origin.y -= .008*(1-turn)
				seat.basis = Basis(Vector3.UP,PI*(turn-1))*seat.basis
			if number.begins_with("HD-578"):
				seat.origin.x += signf(seat.origin.x)*.098*(1-_stroke("push_"+side))
			if number in ["HD-580","HD-583"]:
				var cmd: String = game.model.slot_definition(ID,sid).drive_pin
				seat.origin -= direction(cmd)*.026*(1-_stroke(cmd))
		"hub":
			at = M.base(.35*_stroke("tip")+.65*_stroke("turn_base"))
			if number=="HD-501":at.origin.y += .16*(1-_stroke("take_501"))
			if number=="HD-502":at.origin.y += .43*(1-_stroke("take_502"))
		"dress","feet","lintel","slide","brace":
			at = M.gate(_stroke("lower_"+side))
			if groups[sid]=="lintel" and number!="C-12030":
				at *= M.lintel(side=="left",_stroke("lift_"+side))
			if groups[sid]=="brace":
				at *= M.brace(number,signf(seat.origin.x),_stroke("swing_"+side),_stroke("wind_"+side))
		"tub","nose","inlet","boards","coils","rotor","fanon","lid":
			at = M.box(_stroke("shelf"))
			if groups[sid] in ["coils","rotor"]:
				var spin := _stroke("spin")+2*(1-coast)*(1-coast) if made.has("spin") else _stroke("spin")
				at *= M.fan(groups[sid]=="rotor",spin,_stroke("fan"))
			if number=="HD-782":seat.basis = Basis(Vector3.UP,PI*.5*_stroke("lock"))*seat.basis
		"right","left":
			var index := M.hoop_arm(seat.origin)
			at = M.hoop(index,signf(seat.origin.x),_stroke("hang_"+side+"_"+str(index)))
		"jaw","pawl","second":
			var upper: bool = groups[sid]!="second"
			at = M.catch_frame(upper,_stroke("slide_upper" if upper else "slide_lower"))
			if number=="D-04016":number = "jaw_peg" if seat.origin.x<-.728 else "hook_peg"
			at *= M.latch_piece(number,_stroke("open_jaw"),_stroke("test_pin") if upper else 0.0,_stroke("trip_hook") if upper else 0.0)
		"posts":
			var hang: String = game.model.slot_definition(ID,sid).get("hang","")
			if hang!="":
				var t := _stroke(hang)
				at = M.hinge(hang.ends_with("upper"),t,hang.begins_with("seat_"))
				if number=="L-08040":seat *= M.first_screw(t)
		"lugs","hold":
			var upper := seat.origin.y>.75
			at = M.hinge(upper,_stroke("hang_upper" if upper else "hang_lower"))
			if number=="HD-548":at *= M.hold_hook(_stroke("press_tab")-_stroke("reset_hook"))
			if number=="HD-546":
				var wind := _stroke("plug_upper" if upper else "plug_lower")
				seat.origin.y -= .006*(1-wind)
				seat.basis = Basis(Vector3.UP,TAU*wind)*seat.basis
		"ends","socket":
			var t := _stroke("draw")
			at.origin = M.cable(t)+Vector3.LEFT*.12*(1-_stroke("take_747"))
			if seat.origin.y>.70:at.origin.x -= M.slack(t)
	return at*seat

func _fan_lead() -> void:
	if not seats.has("HD-796"):return
	var sid: String = seats["HD-796"][0]
	var node := _mesh(sid)
	if node==null:return
	var t := _stroke("fan")
	if node.get_meta("feed",-1.0)==t:return
	node.set_meta("feed",t)
	var source := Core.mesh(sid)
	if t>=1:
		node.mesh = source
		return
	_deform(node,sid,M.fan_lead,t)

func _deform(node: MeshInstance3D, sid: String, bend: Callable, t: float) -> void:
	var source := Core.mesh(sid)
	var shaped := ArrayMesh.new()
	var frame := Core.seat(sid)
	if stock[sid].sub!="bridge":frame.basis = Basis.IDENTITY
	var inverse := frame.affine_inverse()
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in points.size():points[i] = inverse*bend.call(frame*points[i],t)
		arrays[Mesh.ARRAY_VERTEX] = points
		shaped.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		shaped.surface_set_material(surface,source.surface_get_material(surface))
	node.mesh = shaped

# Bend only the exposed return above the rear post. Each connector and
# the cores inside it move as one. Never modify a shared source mesh.
func _bend() -> void:
	var uid: String = strokes.take_747.load
	var node := _mesh(uid)
	var pull := M.slack(_stroke("draw"))
	if node==null or node.get_meta("pull",0.0)==pull:return
	node.set_meta("pull",pull)
	var source := Core.mesh(uid)
	if pull==0:
		node.mesh = source
		node.remove_meta("moving_solids")
		return
	var shaped := ArrayMesh.new()
	var origin := Core.seat(uid).origin
	for surface in source.get_surface_count():
		var arrays := source.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		for i in points.size():points[i] = M.flex(origin+points[i],pull)-origin
		arrays[Mesh.ARRAY_VERTEX] = points
		shaped.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		shaped.surface_set_material(surface,source.surface_get_material(surface))
	node.mesh = shaped
	var shapes: Array = game.model.slot_definition(ID,uid).collision_shapes.duplicate(true)
	for shape in shapes:
		var p := M.flex(origin+AssemblyRuntime.vec(shape.position),pull)-origin
		shape.position = [p.x,p.y,p.z]
	node.set_meta("moving_solids",shapes)

func _bridge_motion() -> void:
	for owner in ["head_eye","head_second","head_range"]:
		if game.model.assemblies[owner].parent!=ID:continue
		var root: String = game.runtime.definition(owner).root_slot
		game.runtime.node(owner).transform = pose(root)
		var drive = game.equipment.get_equipment(game.runtime.definition(owner).drive)
		if owner=="head_range":
			drive.bridge_fold = _stroke("fold_mast")-_stroke("mast_up")
			drive.bridge_pull = _stroke("pull_mast")*(1-smoothstep(.87,1,_stroke("fold_mast")))
			drive.show_motion()
		else:
			var cmd := "lock_right" if owner=="head_eye" else "lock_left"
			var pin: String = drive.seats["HD-603"][0]
			drive.bridge_pin = 1-smoothstep(.89,1,_stroke(cmd))
			var mesh: MeshInstance3D = drive._mesh(pin)
			if mesh:mesh.transform = drive.pose(pin)
	if not caught:
		caught = StandardMaterial3D.new()
		caught.albedo_color = Target.READY_COLOR
		caught.emission_enabled = true
		caught.emission = Target.READY_COLOR
	for sid in seats["HD-714"]:
		var wing := _mesh(sid)
		if wing:wing.material_override = caught if made.has("bridge_home") else null
	for number in ["HD-723","HD-724"]:
		for sid in seats[number]:
			var cable := _mesh(sid)
			if not cable:continue
			var plug := 0 if number=="HD-724" else int(sid.right(3))
			var drop := 1-_stroke("connect_"+str(plug))
			if cable.get_meta("drop",-1.0)!=drop:
				_deform(cable,sid,Bridge.bend,drop)
				cable.set_meta("drop",drop)

func show_motion() -> void:
	poses.clear()
	_bend()
	_unpack()
	super()

func direction(cmd: String) -> Vector3:
	if cmd.begins_with("shell_") or cmd.begins_with("corner_"):
		var sid: String = strokes[cmd].load if cmd.begins_with("shell_") else strokes[cmd].contact
		return -AssemblyRuntime.vec(game.model.slot_definition(ID,sid).travel).normalized()
	return AssemblyRuntime.vec(strokes[cmd].axis).normalized()

# On the second half the hand knows the stop. Keep the same world travel.
func drag(action: String, motion: Vector2, reset := false) -> void:
	var cmd := pending()
	super(action,motion*1.35 if cmd.begins_with("shell_") and cmd.ends_with("_l") else motion,reset)

func turns_needed(cmd: String) -> float:
	if strokes[cmd].has("turns"):return strokes[cmd].turns
	if cmd in ["lock_left","lock_right"]:return 1.0/12
	if cmd=="crest_stud":return 2
	if cmd.begins_with("post_"):return 1.25
	if cmd.begins_with("nut_"):return .5
	if cmd.begins_with("wind_"):return 4
	if cmd.begins_with("plug_"):return 1
	return .25

func controls() -> Array[Dictionary]:
	if not _on_stand() or coast>0 or feed<1:return []
	var cmd := pending()
	if cmd.is_empty():return []
	var stroke: Dictionary = strokes[cmd]
	if stroke.has("child"):
		var drive = game.equipment.get_equipment(game.runtime.definition(stroke.child).drive)
		var held: MeshInstance3D = drive._mesh(drive.seats[stroke.part][0])
		if not held:return []
		var label := "Camera" if stroke.grip=="HD-601" else "Yellow knob" if cmd=="pull_mast" else "Mast"
		var contact := held.global_position
		# Aim at the crown of the barrel, clear of the lens and rear cap.
		if stroke.part=="HD-648":contact = held.to_global(Vector3.UP*.099)
		if stroke.part=="HD-694":contact = held.to_global(Vector3(-.04,.04,-.04))
		var entry := control_entry(held,cmd+":"+ID,label,.085,{"allowed":[game.assembly_node(ID),game.assembly_node(stroke.child),bench],
			"on_work":true,"point":contact,"input":"drag","manual_command":cmd,"drag_verb":labels[cmd].get_slice(" ",0)})
		entry.guide_grip = false
		return [entry]
	var borrowed: bool = cmd in ["test_pin","trip_hook","return_pin"] and stroke.grip=="HD-303"
	var trial_stud := cmd in ["try_stud","return_stud"]
	var sid: String = STUD if trial_stud else M.LOAN if borrowed else seats[stroke.grip][0]
	if (cmd.ends_with("_left") or cmd in ["plug_lower","slide_lower"]) and seats[stroke.grip].size()>1:sid = seats[stroke.grip][1]
	if cmd.begins_with("hang_left_"):sid = seats[stroke.grip][1]
	if stroke.has("contact"):sid = stroke.contact
	var node: MeshInstance3D = stud if trial_stud else loan if borrowed else loose.get(sid) if not stroke.load.is_empty() else _mesh(sid)
	if cmd.begins_with("corner_"):node = corner_driver
	if node==null:return []
	# The tub origin is inside the closed box. Use the front rim,
	# visible both above the bench and from below during the lift.
	var point := node.global_position
	if stroke.grip=="HD-702":point = node.to_global(Vector3(.55,-.015,0))
	if stroke.grip=="HD-705":point = node.to_global(Vector3.UP*.111)
	if stroke.has("handle"):point = node.to_global(AssemblyRuntime.vec(stroke.handle)-Core.seat(sid).origin)
	# The rear casting has open webs. Grip its post flange.
	if stroke.grip in ["HD-573","HD-574"]:
		var top := .055 if stroke.grip=="HD-573" else .1275
		point = node.to_global(Vector3(-.0194,-top if cmd.begins_with("hang_left_") else top,-.093))
	if borrowed:point = node.to_global(Vector3.UP*.073)
	if cmd=="trip_hook":point = node.to_global(Vector3(.0071,.0255,.010))
	if cmd in ["press_tab","reset_hook"]:
		var contact := M.TAB if cmd=="press_tab" else M.HORN
		point = node.to_global(contact-Core.seat(sid).origin)
	# Guide the last stroke by the beam end beside the front pin.
	if cmd=="lower_top":point = node.to_global(Vector3(.081,-.028,-.515))
	if cmd in ["raise_top","cross_top"]:
		point = node.to_global(Vector3(0,.12,-.044))
	if cmd=="take_501":point = node.to_global(Vector3(0,0,.22))
	if cmd in ["tip","turn_base"]:
		node = wheel
		point = wheel.to_global(Vector3(.028,0,0))
	if cmd=="take_502":point = node.to_global(Vector3(0,0,.56))
	if cmd=="shelf":point = node.to_global(Vector3(.013,.108,-.1975))
	# The formed lead surrounds empty space. Grab the jacket just
	# behind the socket nut, including when regripping in mid-air.
	if cmd in ["take_747","draw"]:point = node.to_global(Vector3(-.0757,.0002,-.2429))
	var extra := {"allowed":[game.assembly_node(ID),bench],"on_work":true,"point":point,
		"input":"drag","manual_command":cmd,"drag_verb":labels[cmd].get_slice(" ",0)}
	var label := "Lid stud" if trial_stud else "Faceplate pin" if borrowed else Names.brief(Names.part(game.model,game.model.slot_definition(ID,sid).accepts))
	if cmd.begins_with("brow_"):label = "Brow arm"
	var entry := control_entry(node,cmd+":"+ID,label,.085,extra)
	# This fixed bench has no turning stand. Mark the actual part from the aisle.
	entry.guide_grip = false
	return [entry]

func action_error(action: String) -> String:
	if not _on_stand() or action!=pending()+":"+ID:return "Fit the head parts"
	if feed<1:return Refusal.MOVING
	if game.model.hands_occupied():return Refusal.HANDS_FULL
	var at := bench.to_local(game.player.global_position)
	var cmd := pending()
	if M.blocked(cmd,at) or Face.blocked(self,cmd,at) or Crest.blocked(self,cmd,at):return Refusal.STEP_BACK
	return ""

func placement_error(owner: String, sid: String) -> String:
	if owner==ID and not _on_stand():return "Fit both pauldrons"
	return super(owner,sid)

func physics(delta: float) -> void:
	if game.paused or not _on_stand():return
	Power.tick(self,delta)
	# The finder settles on its shelf after the restore notification.
	if pending()=="offer_hd-701_001" and not loose.has(strokes[pending()].load):_unpack()
	if made.has("brow_5") and not made.has("shell_113_r"):
		var uid: String = strokes.shell_113_r.load
		if (pending()=="shell_113_r")!=(loose.has(uid) and loose[uid].visible):_unpack()
	if feed<1 and pending()==feed_cmd:
		feed = minf(1,feed+delta/FEED_SECONDS)
		poses.erase(strokes[feed_cmd].load)
		_unpack()
		if feed==1:game.model.changed.emit()
		return
	if coast>0:
		coast = maxf(0,coast-delta/1.25)
		show_motion()
		if coast==0:game.model.changed.emit()
	else:handle_grip(delta)

func released(cmd: String) -> void:
	if cmd=="spin" and amount>=1:coast = 1
	super(cmd)

func work(owner: String, cmd: String) -> void:
	# Supplied stage work may finish a load without stepping physics.
	if cmd==feed_cmd:feed = 1
	var uid: String = strokes[cmd].load
	if not uid.is_empty() and game.model.assemblies[ID].slots[uid].is_empty():
		var support: String = game.model.slot_definition(ID,uid).source_supports[0]
		var result: Dictionary = game.model.install_supported(ID,uid,uid,support)
		if not result.ok:
			push_error(result.error)
			return
		game.components.sync(ID)
	super(owner,cmd)

func refresh_ghost() -> void:
	super()
	if ghost==null:return
	ghost.clear()
	if not arrows.visible:return
	var cmd := pending()
	if cmd.is_empty() or cmd=="spin":return
	var before := amount
	var pieces := []
	for node in game.runtime.node(ID).get_children():
		var sid: String = node.get_meta("slot_id","")
		if sid.is_empty() or not node is MeshInstance3D:continue
		amount = 0
		var start := _moving_pose(sid)
		amount = 1
		var target := _moving_pose(sid)
		if not target.is_equal_approx(start):pieces.append({"node":node,"pose":bench.global_transform*target})
	if made.has("offer_hd-701_001"):
		for owner in ["head_eye","head_second","head_range"]:
			if game.model.assemblies[owner].parent!=ID:continue
			var root: String = game.runtime.definition(owner).root_slot
			amount = 0
			var start := _moving_pose(root)
			amount = 1
			var target := _moving_pose(root)
			if not target.is_equal_approx(start):
				pieces.append({"node":game.runtime.node(owner),"pose":bench.global_transform*target})
			elif owner=="head_range" and cmd in ["fold_mast","mast_up"]:
				var finder = game.equipment.get_equipment("range_drive")
				var at: Transform3D = bench.global_transform*target
				var swing := M.about(finder.pivot,Vector3.RIGHT,PI/2 if cmd=="fold_mast" else 0)
				for sid in finder.swing_parts:
					pieces.append({"node":finder._mesh(sid),"pose":at*swing*game.runtime.local_slot_pose(owner,sid,false)})
	var uid: String = strokes[cmd].load
	amount = 1
	if cmd in ["try_stud","return_stud"]:
		pieces.append({"node":stud,"pose":bench.global_transform*_stud_pose()})
	if cmd in ["test_pin","trip_hook","return_pin"]:
		pieces.append({"node":loan,"pose":bench.global_transform*_pin_pose()})
	if not uid.is_empty():pieces.append({"node":loose[uid],"pose":bench.global_transform*_moving_pose(uid)})
	amount = before
	if not pieces.is_empty():
		ghost.show_parts(pieces,cmd)
		Target.show_ready(ghost.material,amount>=1)

func capture() -> Dictionary:
	return {"made":made.duplicate(),"amount":amount,"coast":coast,"feed_cmd":feed_cmd,"feed":feed}

func validate(data: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	var bad: Array[String] = ["Invalid head hoist"]
	if not data is Dictionary or not data.get("made") is Dictionary:return bad
	for key in ["amount","coast"]:
		if typeof(data.get(key)) not in [TYPE_FLOAT,TYPE_INT] or not (data[key]>=0 and data[key]<=1):return bad
	var flight: Variant = data.get("feed_cmd","")
	var t: Variant = data.get("feed",1.0)
	if not flight is String or (flight!="" and (not strokes.has(flight) or not flight.begins_with("shell_"))):return bad
	if typeof(t) not in [TYPE_FLOAT,TYPE_INT] or not (t>=0 and t<=1):return bad
	if t<1 and (flight=="" or data.amount!=0 or strokes.keys().find(flight)!=data.made.size()):return bad
	if data.made.size()>strokes.size():return bad
	for cmd in strokes.keys().slice(0,data.made.size()):
		if data.made.get(cmd)!=true:return bad
		for sid in [strokes[cmd].after,strokes[cmd].load]:
			if candidate!=null and sid!="" and candidate.assemblies[ID].slots[sid]=="":return bad
	return []

func apply(data: Dictionary) -> void:
	made = data.made.duplicate()
	amount = data.amount
	coast = data.coast
	feed_cmd = data.get("feed_cmd","")
	feed = data.get("feed",1.0)
	grip = ""
	winding.let_go()
	show_motion()
