extends Node3D
## Guided winch. A load leaves a rest only after the sling takes it.
const Layout = preload("res://scripts/hangar_layout.gd")
const BALL = "socket_ball"
const A = "socket_half_1"
const B = "socket_half_2"
const HOOK = "trial_hook"
const ROUTES = {
	"lift_second":[B,B+"_rim",B+"_bed"],
	"lift_first":[A,A+"_rim",A+"_bed"],
	"recover":[BALL,"ball_bowl","ball_cradle"],
	"lower_first":[A,A+"_bed",A+"_rim"],
	"lower_second":[B,B+"_bed",B+"_rim"],
}
const CENTRE = Vector3(-.238482,1.29735,6.03)
const AXIS = Vector3(.258819,-.965926,0)
var stand: Node
var game: Node
var handle: MeshInstance3D
var needle: MeshInstance3D
var cable: Array[MeshInstance3D] = []
var dial: Label3D

func box(at: Vector3, size: Vector3, colour := Color("596672")) -> MeshInstance3D:
	var piece := MeshInstance3D.new()
	var shape := BoxMesh.new()
	shape.size = size
	piece.mesh = shape
	var paint := StandardMaterial3D.new()
	paint.albedo_color = colour
	piece.material_override = paint
	add_child(piece)
	piece.position = at
	return piece

func setup(fork: Node) -> void:
	stand = fork
	game = fork.game
	top_level = true
	global_transform = Transform3D.IDENTITY
	var at := Vector3(.29,1.31,6.55)
	box(at-Vector3.UP*.66,Vector3(.06,1.32,.06))
	box(at,Vector3(.29,.29,.08))
	handle = box(at+Vector3(0,-.19,.08),Vector3(.19,.045,.045),Color.ORANGE)
	needle = box(at,Vector3(.012,.108,.01),Color.ORANGE_RED)
	dial = Label3D.new()
	add_child(dial)
	dial.position = at+Vector3(0,-.074,.048)
	dial.pixel_size = .00135
	dial.font_size = 31
	# Four holes in a parking plate beside the rim, in their original pattern.
	box(Vector3(-.2385,1.505,6.97),Vector3(.68,.018,.68))
	box(Vector3(-.2385,.75,6.97),Vector3(.06,1.5,.06))
	for i in 5:cable.append(box(Vector3.ZERO,Vector3(.008,1,.008),Color("43464a")))
	visible = false

func pose(id: String, place: String) -> Transform3D:
	var route: Dictionary = Layout.layout().crane.tasks[id]
	if place.ends_with("_rim"):
		var flat := Layout.authored_pose(route.receiver_pose)
		flat.origin = CENTRE-flat.basis*Vector3(.174204,.008984,.17)
		return flat
	return Layout.authored_pose(route.receiver_pose if place.ends_with("_bed") or place=="ball_bowl" else route.source_pose)

func travel(id: String, start: String, end: String, p: float) -> Transform3D:
	var a := pose(id,start)
	var b := pose(id,end)
	if start.ends_with("_rim"):return travel(id,end,start,1-p)
	if id==BALL:
		a.basis = Basis(Vector3.BACK,-.17)
	var offset := Vector3.BACK*(.57 if id==A else -.57) if end.ends_with("_rim") else Vector3.ZERO
	var high := a
	high.origin.y = 3.65
	var over := b
	over.origin += offset
	over.origin.y = 3.65
	var near := b.translated(offset+Vector3.UP*.012)
	var points := [a,high,over,near,b.translated(Vector3.UP*.012),b]
	var stops := [0.0,.16,.69,.85,.96,1.0]
	for i in 5:
		if p<=stops[i+1]:return points[i].interpolate_with(points[i+1],smoothstep(stops[i],stops[i+1],p))
	return b

func line(i: int, a: Vector3, b: Vector3) -> void:
	var length := a.distance_to(b)
	if length<.0001:return
	var piece := cable[i]
	piece.visible = true
	piece.position = (a+b)*.5
	piece.basis = Basis(Quaternion(Vector3.UP,(b-a)/length)).scaled_local(Vector3(1,length,1))

func load_path(key: String, progress: float) -> bool:
	if not ROUTES.has(key):return true
	var trip: Array = ROUTES[key]
	var id: String = trip[0]
	if game.model.assemblies[id].location=="support:"+trip[1]:
		if not game.model.transfer_supported_assembly(id,trip[1],HOOK).is_empty():return false
	if progress>=1:return game.model.transfer_supported_assembly(id,HOOK,trip[2]).is_empty()
	return true

func update(key: String, p: float) -> void:
	visible = stand._done("glide") and game.model.milestone(B,"ready")
	if not visible:return
	for piece in cable:piece.visible = false
	for id in [A,B]:
		var place: String = game.model.assemblies[id].location.trim_prefix("support:")
		if place.ends_with("_rim"):game.runtime.node(id).global_transform = pose(id,place)
	var tension := p if key=="pull" else (1-p if key=="slack" else 0.0)
	var angle := lerpf(-1.1,1.1,tension)
	needle.rotation.z = -angle
	needle.position = Vector3(.29,1.31,6.60)+Vector3.UP.rotated(Vector3.BACK,-angle)*.055
	dial.text = "%d kg"%roundi(500*tension)
	handle.rotation.x = tension
	if ROUTES.has(key):
		var trip: Array = ROUTES[key]
		var at := travel(trip[0],trip[1],trip[2],p)
		var load: Node3D = game.runtime.node(trip[0])
		if p>0:load.global_transform = at
		if trip[0]==BALL:
			var eye := at*Vector3(0,.723,0)
			line(0,eye,eye+Vector3.UP*10)
			return
		var hook := at.origin+Vector3.UP*.72
		for i in 3:
			var eye: Vector3 = at*AssemblyRuntime.vec(Layout.layout().crane.tasks[trip[0]].magnetic_points.values()[i])
			line(i,eye,hook)
		line(3,hook,hook+Vector3.UP*10)
	elif key in ["hook_ball","pull","slack"]:
		var globe: Node3D = game.runtime.node(BALL)
		globe.global_position = CENTRE+Vector3.UP*lerpf(-.002,.005,tension)
		globe.rotation.z = -.17*(1-tension)
		var eye := globe.global_transform*Vector3(0,.723,0)
		if key=="hook_ball":eye.y += (1-p)*.36
		var top := CENTRE+Vector3.UP*10
		var kink := eye+Vector3((1-tension)*.17,.35,0)
		line(0,eye,kink)
		line(1,kink,top)

func hardware(sid: String, at: Transform3D) -> Transform3D:
	var screw := sid.begins_with("H-")
	if stand._done("park_pairs"):return at
	if stand._next() in ["undo_ring","park_pairs"] or stand._done("undo_ring"):
		var out: float = stand.stroke if stand._next()=="undo_ring" else 1.0
		if stand._next()=="park_pairs":out = 1-stand.stroke
		var rise := smoothstep(0,.5,out)
		var away := smoothstep(.5,1,out)
		var seat := 0.0 if stand._done("recover") else .006
		at.origin += AXIS*(seat+(.22 if screw else .012)*rise)+Vector3.BACK*.94*away
		if screw:at.basis = Basis(AXIS,TAU*rise)*at.basis
		return at
	var advance: float = 1.0 if stand._done("drive_ring") else (stand.stroke if stand._next()=="drive_ring" else 0.0)
	at.origin += AXIS*(.006+(.068*(1-advance) if screw else 0.0))
	if screw:at.basis = Basis(AXIS,TAU*(1-advance))*at.basis
	return at

func direction(key: String) -> Vector2:
	if key in ["slack","press_cap"]:return Vector2.DOWN
	if key=="undo_ring":return Vector2.LEFT
	if key in ["drive_ring","park_pairs"]:return Vector2.RIGHT
	return Vector2.UP

func fastener(sid: String, at: Transform3D, command: String) -> Transform3D:
	var left: float = 0.0 if stand._done(command) else (1.0-stand.stroke if stand._next()==command else 1.0)
	var axis := AssemblyRuntime.vec(game.model.slot_definition(stand.ID,sid).way).normalized()
	at.origin += axis*.024*left
	at.basis = Basis(axis,TAU*left)*at.basis
	return at
