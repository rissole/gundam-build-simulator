extends RefCounted
## The plate stays on the stand. The crest never leaves the bench. Keep every
## blade, screw and the unbolted yoke in the frame of the same tilting bed.
const Core = preload("res://scripts/core_parts.gd")
const AXLE := Vector3(1.85,.605,0)
const DATUM := Vector3(0,2.05,-.74808)
const DECK := Vector3(0,.110,0)

static func _roll(drive: Node) -> Basis:
	return Basis(Vector3.BACK,deg_to_rad(80)*drive._stroke("tilt_yoke"))

static func pose(drive: Node, _sid: String, spec: Dictionary, seat: Transform3D, number: String) -> Transform3D:
	var remaining: float = 1-drive._stroke(spec.stroke) if spec.has("stroke") else 0.0
	if spec.page=="crest_roof":
		if number=="HD-206":
			# A low pickup keeps the hook below the trolley at the top stop.
			seat.origin.y += .028*remaining
		elif number=="HD-208":
			seat.basis = Basis(Vector3.UP,PI*.5*remaining)*seat.basis
		return seat
	# Lie the front face down, cancelling the .28 rake from crest.py.
	# Bosses enter the open cores on the blade axis. The yoke runs straight
	# down the bed's locating pin, square to the face of the crest.
	var flat := Basis(Vector3.UP,PI/2)*Basis(Vector3.RIGHT,-PI/2-atan(.28))
	var local := Transform3D(flat,DECK-flat*DATUM)*seat
	var approach := Vector3.UP if number=="HD-412" else flat.z
	local.origin += approach*(.14*remaining)
	return Transform3D(_roll(drive),AXLE)*local

static func _make_bed(drive: Node) -> Node3D:
	var bed := Node3D.new()
	bed.name = "CrestBed"
	drive.bench.add_child(bed)
	bed.position = AXLE
	var tray := Node3D.new()
	tray.name = "Tray"
	bed.add_child(tray)
	var steel := Core.Finish.material("K.Steel")
	var red := Core.Finish.material("K.Red")
	var parts: RefCounted = drive.game.primitives
	parts.box(tray,Vector3.ZERO,Vector3(.065,.065,1.40),steel)
	# The pilot takes the yoke's bore while the bed is tipped up. Leave
	# the front clear of both pairs of screw heads at the blade roots.
	parts.box(tray,Vector3(.248,0,0),Vector3(.54,.06,.07),steel)
	var pilot := MeshInstance3D.new()
	var pin := CylinderMesh.new()
	pin.height = .15
	pin.top_radius = .023
	pin.bottom_radius = .023
	pin.material = steel
	pilot.mesh = pin
	pilot.position = Vector3(.482,.105,0)
	tray.add_child(pilot)
	for side in [-1,1]:
		parts.box(bed,Vector3(0,-.3025,side*.43),Vector3(.075,.605,.075),steel)
		parts.box(bed,Vector3(0,-.581,side*.43),Vector3(.40,.048,.12),steel)
		# Two diagonal bearers follow the ribs of the front skins. Stops
		# at the tips take their weight when the deck swings upright.
		var root := Vector3(.304,.035,-side*.32)
		var tip := Vector3(-.568,.035,-side*1.245)
		var rail: MeshInstance3D = parts.box(tray,(root+tip)/2,Vector3(.072,.030,root.distance_to(tip)),steel)
		rail.basis = Basis.looking_at(tip-root)
		parts.box(tray,tip+Vector3(-.023,.050,0),Vector3(.020,.130,.084),red)
	return bed

static func _pickup(drive: Node, cmd: String) -> Vector3:
	var shoe: Node3D = drive.bench.get_node_or_null("CrestPickup")
	var job: Dictionary = drive.strokes.get(cmd,{})
	var uid: String = job.get("load","")
	var active: bool = uid!="" and drive.groups[uid].begins_with("crest_")
	if shoe:shoe.visible = active
	if not active:return Vector3.ZERO
	if not shoe:
		shoe = Node3D.new()
		shoe.name = "CrestPickup"
		drive.bench.add_child(shoe)
		var steel := Core.Finish.material("K.Steel")
		drive.game.primitives.box(shoe,Vector3(0,.008,0),Vector3(.068,.016,.1),Core.Finish.material("K.Red"))
		for side in [-1,1]:
			drive.game.primitives.box(shoe,Vector3(0,.031,.043*side),Vector3(.016,.046,.014),steel)
		drive.game.primitives.box(shoe,Vector3(0,.05,0),Vector3(.012,.012,.086),steel)
	var carried: Transform3D = drive.pose(uid)*Core.seat(uid).inverse()
	shoe.position = carried*AssemblyRuntime.vec(job.pick)
	return shoe.position

static func rig(drive: Node) -> Vector3:
	var bed: Node3D = drive.bench.get_node_or_null("CrestBed")
	var active: bool = drive.made.has("lid_004")
	if active and not bed:bed = _make_bed(drive)
	if bed:
		bed.visible = active
		bed.get_node("Tray").basis = _roll(drive)
	return _pickup(drive,drive.pending())

static func blocked(_drive: Node, cmd: String, at: Vector3) -> bool:
	var feet := Vector2(at.x,at.z)
	if cmd=="offer_roof":
		return at.y<2.2 and Rect2(-.36,-.25,.72,.78).grow(.26).has_point(feet)
	if at.y>1.35:return false
	if cmd=="tilt_yoke":return Rect2(1.22,-1.30,1.24,2.60).grow(.26).has_point(feet)
	if cmd=="offer_yoke":return Rect2(2.09,-.39,.42,.78).grow(.26).has_point(feet)
	if cmd.begins_with("offer_") and ("_skin_" in cmd or "_blade_core_" in cmd):
		var start := -1.30 if cmd.ends_with("_r") else .075
		return Rect2(1.22,start,1.24,1.225).grow(.26).has_point(feet)
	return false
