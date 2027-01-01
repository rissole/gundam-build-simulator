extends RefCounted
## Head stand, in neck coordinates. Both halves leave the bench upright on
## one hook. The mask stays suspended until the stop rod spans both lugs.
const M = preload("res://scripts/head_motion.gd")
const Core = preload("res://scripts/core_parts.gd")
const HINGE := Vector3(.770,0,-.470)
const OPEN := 94.18
const MASK := Vector3(.96,-.26,-.11)
const PLATE := Vector3(1.58,-.54,-.11)
const STOP := "HD-547__HD_latch_1_001"
const LOCK := "L-06016__HD_face_1_001"
const GAP := .060
const SPAN := 1.54

static func _angle(drive: Node, mask: bool) -> float:
	# Allow the upper catch to spring out through its last 60 mm when
	# released. The mask has no catch pin until after the combined swing.
	var release: float = drive._stroke("free_plate")
	var open: float = drive._stroke("open_pair")
	var first := rad_to_deg(asin(GAP/SPAN))*smoothstep(.35,.85,release)
	var swing := lerpf(first,OPEN,open)
	if not mask and not drive.made.has("clear_mask"):
		swing = OPEN*(1-drive._stroke("clear_mask"))
	return swing*(1-drive._stroke("shut_mask" if mask else "shut_plate"))

static func _swing(degrees: float) -> Transform3D:
	return M.about(HINGE,Vector3.UP,-deg_to_rad(degrees))

static func _travel(mask: bool, t: float) -> Transform3D:
	# Clear the bed and the neighbouring rest before crossing. The plate
	# arrives open. The folded mask comes in straight over the shut plate.
	var bed := MASK if mask else PLATE
	var pick := Vector3(0,0,-.710 if mask else -.623)
	var end := Transform3D.IDENTITY if mask else _swing(OPEN)
	var basis := Basis(Vector3.UP,-PI/2)
	var start := bed+basis*pick
	var finish := end*pick
	var centre := start
	centre.y *= 1-smoothstep(0,.20,t)
	centre.z = lerpf(start.z,-1.86,smoothstep(.15,.45,t))
	basis = basis.slerp(end.basis,smoothstep(.45,.62,t))
	centre.x = lerpf(start.x,finish.x,smoothstep(.46,.78,t))
	centre.z = lerpf(centre.z,finish.z,smoothstep(.78,1,t))
	return Transform3D(basis,centre-basis*pick)

static func _frame(drive: Node, mask: bool) -> Transform3D:
	var hang := "hang_mask" if mask else "hang_plate"
	if drive.made.has(hang):return _swing(_angle(drive,mask))
	var at := _travel(mask,drive._stroke(hang))
	var lower: float = drive._stroke("offer_mask" if mask else "offer_faceplate")
	at.origin.y += .16*(1-lower)
	return at

static func pose(drive: Node, _sid: String, spec: Dictionary, seat: Transform3D, _number: String) -> Transform3D:
	if spec.page=="face_stop":return seat
	return _frame(drive,spec.page=="face_mask")*seat

# latch.py mount_at, hold_at and shut_at. The ball holds the tab down
# after release. The fork trips its horn between 11 and 8.7 degrees.
static func _tab(drive: Node) -> float:
	if not drive.made.has("lower_hook"):return drive._stroke("lower_hook")
	if not drive.made.has("hang_mask"):
		var offset := -_travel(true,drive._stroke("hang_mask")).origin.z
		return clampf((offset-.002)/.010,0,1)
	var angle := _angle(drive,true)
	if not drive.made.has("open_pair"):
		return 0 if angle>=93.5 else (10.6/13)*clampf((angle-22)/32,0,1)
	if not drive.made.has("free_mask"):return drive._stroke("free_mask")
	return 0 if angle<8.7 else 1-(1.9/13)*clampf((11-angle)/2.3,0,1)

static func latch(drive: Node, sid: String, seat: Transform3D, number: String) -> Transform3D:
	if number=="HD-548":return M.hold_hook(_tab(drive))*seat
	var part := number
	var mask: bool = drive.groups[sid]=="second"
	match number:
		"D-04016":part = "jaw_peg" if seat.origin.x<-.728 else "hook_peg"
		"HD-563","HD-564","HD-565","HD-566","HD-567","H-04016":
			# Concentric release shafts. Each lever, knob and screw
			# follows its own hook about the common axis.
			mask = number in ["HD-563","HD-566"] or (number in ["HD-567","H-04016"] and sid.ends_with("_002"))
			part = "HD-556"
		"HD-554","HD-555","HD-556","HD-557":pass
		_:return seat
	var distance := SPAN*sin(deg_to_rad(_angle(drive,mask)))
	if mask and not drive.made.has("open_pair"):distance = GAP
	var push := 1-.45*clampf(distance/GAP,0,1)
	var trip := 0.0
	if not mask and not drive.made.has("free_plate"):
		trip = drive._stroke("free_plate")
		if trip>0:push = 1
	return M.latch_piece(part,1,push,trip)*seat

static func _fixture(drive: Node, name: String, show: bool) -> Node3D:
	var node: Node3D = drive.bench.get_node_or_null(name)
	if not node and show:
		node = Node3D.new()
		node.name = name
		drive.bench.add_child(node)
		var steel := Core.Finish.material("K.Steel")
		var red := Core.Finish.material("K.Red")
		match name:
			"MaskPads","PlatePads":
				var mask := name=="MaskPads"
				var height := .036 if mask else .040
				for side in [-1,1]:
					var at := Vector3(1.74 if mask else 2.23,height/2,-.11+side*(.20 if mask else .30))
					drive.game.primitives.box(node,at,Vector3(.18,height,.10),steel)
			"PlateClip":
				for side in [-1,1]:
					drive.game.primitives.box(node,Vector3(0,.008,side*.055),Vector3(.064,.032,.020),red)
				drive.game.primitives.box(node,Vector3(0,.031,0),Vector3(.068,.014,.13),steel)
				drive.game.primitives.box(node,Vector3(0,.074,0),Vector3(.022,.072,.022),steel)
			"MaskClip":
				# Two fingers take the muzzle through its outer breathing
				# slots. Stand the fall off the brow as the mask closes.
				for side in [-1,1]:
					drive.game.primitives.box(node,Vector3(.076*side,0,.1),Vector3(.021,.03,.254),steel)
					drive.game.primitives.box(node,Vector3(.076*side,.023,.226),Vector3(.021,.072,.018),red)
				drive.game.primitives.box(node,Vector3.ZERO,Vector3(.19,.044,.05),steel)
				drive.game.primitives.box(node,Vector3(0,.125,0),Vector3(.032,.25,.032),steel)
	if node:node.visible = show
	return node

static func _guides(drive: Node) -> void:
	var lit := _angle(drive,false)<.1
	for family in ["HD-306-L","HD-306-R"]:
		var node: MeshInstance3D = drive._mesh(drive.seats[family][0])
		if not node or node.get_meta("lit",not lit)==lit:continue
		for i in node.mesh.get_surface_count():
			var source := node.mesh.surface_get_material(i)
			if source and source.resource_name=="K.CoreGlow":
				node.set_surface_override_material(i,Core.Finish.material("K.CoreGlow" if lit else "K.Gap"))
		node.set_meta("lit",lit)

static func rig(drive: Node) -> Vector3:
	var cmd: String = drive.pending()
	var made: Dictionary = drive.made
	var slots: Dictionary = drive.game.model.assemblies.head_frame.slots
	var mask_offer := cmd=="offer_mask"
	var plate_offer := cmd=="offer_faceplate"
	if not mask_offer and not made.has("offer_mask"):
		# A save made halfway through the mask swing can be the first
		# scene loaded, with just the clip and no bench pads.
		if not drive.bench.has_node("MaskPads") and not drive.bench.has_node("MaskClip"):return Vector3.ZERO
	_fixture(drive,"MaskPads",(mask_offer or made.has("offer_mask")) and not made.has("hang_mask"))
	_fixture(drive,"PlatePads",(plate_offer or made.has("offer_faceplate")) and not made.has("hang_plate"))
	if made.has("offer_faceplate"):_guides(drive)
	var on_plate: bool = plate_offer or cmd=="hang_plate" or (made.has("hang_plate") and slots[LOCK]=="")
	var on_mask: bool = mask_offer or cmd=="hang_mask" or (made.has("hang_mask") and slots[STOP]=="")
	var plate := _fixture(drive,"PlateClip",on_plate)
	var mask := _fixture(drive,"MaskClip",on_mask)
	if on_plate:
		plate.transform = _frame(drive,false)*Transform3D(Basis.IDENTITY,Vector3(0,1.058,-.785))
		return plate.transform*Vector3.UP*.060
	if on_mask:
		mask.transform = _frame(drive,true)*Transform3D(Basis.IDENTITY,Vector3(0,.68,-1.17))
		return mask.transform*Vector3.UP*.20
	return Vector3.ZERO

static func blocked(_drive: Node, cmd: String, at: Vector3) -> bool:
	if at.y>1.35:return false
	var feet := Vector2(at.x,at.z)
	match cmd:
		"hang_mask","hang_plate":
			# Clearance through the forward leg, traverse and straight entry.
			var mask := cmd=="hang_mask"
			var visit := Rect2(1.36 if mask else 1.99,-1.87,.61 if mask else .44,2.59)
			var cross := Rect2(-.82 if mask else .72,-2.70,3.39 if mask else 1.72,2.29)
			return visit.grow(.26).has_point(feet) or cross.grow(.26).has_point(feet)
		"clear_mask","free_plate","open_pair","shut_plate","shut_mask":
			var to_player := feet-Vector2(HINGE.x,HINGE.z)
			return to_player.length()<1.86 and to_player.y<.32 and to_player.x<.90
	return false
