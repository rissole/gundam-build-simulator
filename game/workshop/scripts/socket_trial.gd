extends Node3D
## Proof dial and transfer fixtures. A load leaves a rest only after the sling takes it.
const Layout = preload("res://scripts/hangar_layout.gd")
const BALL = "socket_ball"
const A = "socket_half_1"
const B = "socket_half_2"
const CRANE = {"lower_first":"trial_lower_first","lower_second":"trial_lower_second",
	"hook_ball":"trial_pull","pull":"trial_pull","slack":"trial_pull"}
const HOOK = "trial_hook"
const ROUTES = {
	"hang_inner":[A,A+"_bed",A+"_peg"],
	"hang_outer":[B,B+"_bed",B+"_peg"],
	"sling_outer":[B,B+"_peg",HOOK],
	"lock_deep":[B,HOOK,B+"_saddle"],
	"sling_inner":[A,A+"_peg",HOOK],
	"lock_near":[A,HOOK,A+"_saddle"],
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
var rack_clamp: MeshInstance3D
var drum: MeshInstance3D
var cable: Array[MeshInstance3D] = []
var dial: Label3D
var rack := StaticBody3D.new()
var saddles := []
var stop: MeshInstance3D
var lamp: MeshInstance3D
var clamps := []
var tray := []
var peg: MeshInstance3D
const PARK = Vector3(-1.52,0,1.05)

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
	# The lever pivots below the dial. The hand and the scale stay
	# in the same view during the proof pull.
	box(at+Vector3(0,-.17,.04),Vector3(.045,.085,.10),Color("30363c"))
	handle = box(at+Vector3(0,-.19,.08),Vector3(.19,.045,.045),Color.ORANGE)
	for i in 11:
		var theta := lerpf(-1.1,1.1,i*.1)
		var tick := box(at+Vector3.UP.rotated(Vector3.BACK,-theta)*.122+Vector3.BACK*.045,
			Vector3(.006,.016,.006),Color.ORANGE if i==10 else Color.WHITE)
		tick.rotation.z = -theta
	drum = box(Vector3.ZERO,Vector3(.32,.18,.19),Color("485664"))
	needle = box(at,Vector3(.012,.108,.01),Color.ORANGE_RED)
	dial = Label3D.new()
	add_child(dial)
	dial.position = at+Vector3(0,-.074,.048)
	dial.pixel_size = .00135
	dial.font_size = 31
	# Four holes in a parking plate beside the rim, in their original pattern.
	tray.append(box(Vector3(-.2385,1.505,6.97),Vector3(.68,.018,.68)))
	tray.append(box(Vector3(-.2385,.75,6.97),Vector3(.06,1.5,.06)))
	build_rack()
	for side in [-1,1]:
		clamps.append(box(Vector3(-1.65,.39,5.77+side*.052),Vector3(.22,.16,.023),Color.ORANGE))
	for i in 5:cable.append(box(Vector3.ZERO,Vector3(.008,1,.008),Color("43464a")))
	visible = false

func pose(id: String, place: String) -> Transform3D:
	var route: Dictionary = Layout.layout().crane.tasks[id]
	if place.ends_with("_peg") or place.ends_with("_saddle"):
		var outer := (id==B) != place.ends_with("_saddle")
		var seat: Transform3D = stand.body.global_transform*Transform3D(Basis.IDENTITY,Vector3(.2103,-.4574,-.632 if outer else -.442))
		if place.ends_with("_saddle"):seat.origin += rack.position
		return seat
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
	if end.ends_with("_peg"):
		var ahead := b.translated(Vector3.BACK*.62)
		over.origin.z = ahead.origin.z
		if p<.16:return a.interpolate_with(high,p/.16)
		if p<.68:return high.interpolate_with(over,(p-.16)/.52)
		if p<.86:return over.interpolate_with(ahead,(p-.68)/.18)
		return ahead.interpolate_with(b,(p-.86)/.14)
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
	if length>5:
		drum.visible = true
		drum.position = b
	piece.basis = Basis(Quaternion(Vector3.UP,(b-a)/length)).scaled_local(Vector3(1,length,1))

func load_path(key: String, progress: float) -> bool:
	if not ROUTES.has(key):return true
	var trip: Array = ROUTES[key]
	if CRANE.has(key):
		# Stage supply, or the real crane after release.
		if game.model.assemblies[trip[0]].location=="support:"+trip[2]:return true
		return progress==1 and game.model.transfer_supported_assembly(trip[0],trip[1],trip[2]).is_empty()
	var id: String = trip[0]
	if trip[1]!=HOOK and game.model.assemblies[id].location=="support:"+trip[1]:
		if not game.model.transfer_supported_assembly(id,trip[1],HOOK).is_empty():return false
	if progress>=1 and trip[2]!=HOOK:return game.model.transfer_supported_assembly(id,HOOK,trip[2]).is_empty()
	return true

func update(key: String, p: float) -> void:
	visible = stand._done("glide") and game.model.milestone(B,"ready")
	if not visible:
		rack.collision_layer = 0
		return
	for piece in cable:piece.visible = false
	drum.visible = false
	for t in tray:t.visible = stand._done("slack") and not stand._done("park_pairs")
	show_rack(key)
	if stand._done("stow"):
		if lamp==null:lamp = box(Vector3.ZERO,Vector3.ONE*.024,Color.LIME_GREEN)
		lamp.global_position = game.runtime.slot_pose(stand.ID,"CH-823__001").origin+Vector3.FORWARD*.058
		lamp.visible = stand._on(["CH-824__001"],game.model)
	for clamp in clamps:
		clamp.visible = fraction("clamp_bridge")>0 and not stand._done("bridge_screws")
		clamp.position.y = .39+.1*(1-fraction("clamp_bridge"))
	for id in [A,B]:
		var place: String = game.model.assemblies[id].location.trim_prefix("support:")
		if place.ends_with("_rim"):game.runtime.node(id).global_transform = pose(id,place)
	var tension := p if key=="pull" else (1-p if key=="slack" else 0.0)
	var angle := lerpf(-1.1,1.1,tension)
	needle.rotation.z = -angle
	needle.position = Vector3(.29,1.31,6.60)+Vector3.UP.rotated(Vector3.BACK,-angle)*.055
	dial.text = "%d kg"%roundi(500*tension)
	handle.rotation.x = tension
	if key in CRANE:
		if selected(key)==BALL:
			var globe: Node3D = game.runtime.node(BALL)
			globe.global_position = CENTRE+Vector3.UP*lerpf(-.002,.005,tension)
			globe.rotation.z = -.17*(1-tension)
		return
	if ROUTES.has(key) and not key.begins_with("sling") and not key.begins_with("lock_"):
		var trip: Array = ROUTES[key]
		var at := travel(trip[0],trip[1],trip[2],p)
		var load: Node3D = game.runtime.node(trip[0])
		if p>0:load.global_transform = at
		if trip[0]==BALL:
			var eye := at*Vector3(0,.723,0)
			line(0,eye,eye+Vector3.UP*10)
			return
		if key.begins_with("hang"):
			bridle(at)
			return
		var hook := at.origin+Vector3.UP*.72
		for i in 3:
			var eye: Vector3 = at*AssemblyRuntime.vec(Layout.layout().crane.tasks[trip[0]].magnetic_points.values()[i])
			line(i,eye,hook)
		line(3,hook,hook+Vector3.UP*10)

func crane_ready(task: String) -> bool:
	return CRANE.get(stand._next(),"")==task and (stand._can_work() or game.equipment.get_equipment("service_crane").attached_count()>0)

func crane_cues() -> Array[Dictionary]:
	var crane: Node = game.equipment.get_equipment("service_crane")
	if crane.task!=CRANE[stand._next()] or crane.station=="park":return crane.console_entries()
	var ride: Node = crane.ride
	if ride.docked():return ride.manual_control_entries("ride_engage")
	if crane.attached_count()>0 and (crane._installed() or stand._done("slack")):
		return ride.manual_control_entries("ride_release")
	return ride.manual_control_entries("ride_carry")

func proof_drive(direction: float, dt: float) -> String:
	var key: String = stand._next()
	if key=="pull" and direction<0:return "Pull to 500 kg"
	if key=="slack" and direction>0:return "Ease the rope"
	if direction==0:return ""
	if key not in ["pull","slack"]:return "Release the magnets"
	stand.stroke = minf(1,stand.stroke+dt*.5)
	if stand.stroke>=1:stand.work(stand.ID,key)
	else:update(key,stand.stroke)
	return ""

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
	match key:
		"drive_ring","park_pairs","retract","draw_outer","draw_inner","clear_slide":return Vector2.RIGHT
		"undo_ring","foot_pin","tray_ring","stow":return Vector2.LEFT
		"mallet","press_bush","slack","press_cap","lock_deep","lock_near","clamp_rack":return Vector2.DOWN
	return Vector2.RIGHT if key.ends_with("_screws") else Vector2.UP

func fastener(sid: String, at: Transform3D, command: String) -> Transform3D:
	var left: float = 0.0 if stand._done(command) else (1.0-stand.stroke if stand._next()==command else 1.0)
	var axis := AssemblyRuntime.vec(game.model.slot_definition(stand.ID,sid).way).normalized()
	if sid.begins_with("CH-83") or sid.begins_with("CH-840") or sid.begins_with("R-40"):
		at.origin += axis*.014*left
		return at
	if command=="collar":
		at.basis = Basis(axis,PI*.5*left)*at.basis
		return at
	if sid.begins_with("D-"):
		at.origin += axis*.065*left
		return at
	at.origin += axis*.024*left
	at.basis = Basis(axis,TAU*left)*at.basis
	return at

func build_rack() -> void:
	add_child(rack)
	stop = box(Vector3(-1.11,1.04,6.565),Vector3(.04,.14,.009),Color.ORANGE)
	rack_clamp = box(Vector3(-1.75,.19,6.57),Vector3(.055,.096,.14),Color.ORANGE)
	var parts := [rack_clamp,box(Vector3(-1.29,.11,6.57),Vector3(1.04,.095,.67)),
		box(Vector3(-1.108,.57,6.335),Vector3(.085,.9,.065))]
	for x in [-1.7,-.88]:
		for z in [6.33,6.81]:
			parts.append(box(Vector3(x,.045,z),Vector3(.1,.09,.12),Color("31363e")))
	peg = box(Vector3(-1.1075,1,6.55),Vector3(.04,.04,.427),Color.ORANGE)
	var shaft := CylinderMesh.new()
	shaft.top_radius = .02
	shaft.bottom_radius = .02
	shaft.height = .427
	peg.mesh = shaft
	peg.rotation.x = PI/2
	parts.append(peg)
	for z in [6.472,6.662]:
		parts.append(box(Vector3(-1.367,.164,z),Vector3(.36,.016,.155)))
		# Lock against the casting's flat end, leaving the rounded side clear.
		var jaw := box(Vector3(-1.512,.215,z),Vector3(.042,.113,.168),Color.ORANGE)
		saddles.append(jaw)
		parts.append(jaw)
	for piece in parts:piece.reparent(rack)
	var solid := CollisionShape3D.new()
	solid.shape = BoxShape3D.new()
	solid.shape.size = Vector3(1.04,1.04,.67)
	solid.position = Vector3(-1.29,.52,6.57)
	rack.add_child(solid)
	rack.visible = false
	rack.collision_layer = 0

func fraction(key: String) -> float:
	return 1.0 if stand._done(key) else (stand.stroke if stand._next()==key else 0.0)

func bridle(at: Transform3D) -> void:
	var top := at*Vector3(-.1795,.206,0)
	var apex := top+Vector3.UP*.52
	line(0,top-at.basis.z*.1,top+at.basis.z*.1)
	for i in 2:
		var offset := at.basis.z*(.094 if i else -.094)
		line(i+1,top+offset,apex+offset)
	line(3,apex-at.basis.z*.094,apex+at.basis.z*.094)
	line(4,apex,apex+Vector3.UP*10)

func show_rack(key: String) -> void:
	rack.visible = stand._done("upright")
	rack.collision_layer = PhysicsLayers.WORLD if rack.visible else 0
	stop.visible = fraction("stop_half")>fraction("retract")
	rack_clamp.rotation.z = -1.25*(1-fraction("clamp_rack"))
	stop.position.y = 1.12-.08*(fraction("stop_half")-fraction("retract"))
	if not rack.visible:return
	peg.material_override.albedo_color = Color.LIME_GREEN if stand._done("draw_inner") or stand._done("draw_outer") and not stand._done("clear_slide") else Color.ORANGE
	var pull := fraction("draw_outer")+fraction("draw_inner")
	var slide := smoothstep(.32,.64,pull)-fraction("clear_slide")+smoothstep(1.32,1.64,pull)-fraction("stow")
	rack.position = PARK+Vector3.RIGHT*1.52*slide
	for i in 2:
		var id := B if i==0 else A
		var lock := "lock_deep" if i==0 else "lock_near"
		var draw := "draw_outer" if i==0 else "draw_inner"
		var jaw: MeshInstance3D = saddles[i]
		var open := 1.0-fraction(lock)
		jaw.rotation.z = 1.05*open
		jaw.position.x = -1.512-.065*open
		jaw.material_override.albedo_color = Color.LIME_GREEN if stand._done(draw) else Color.ORANGE
		var place: String = game.model.assemblies[id].location.trim_prefix("support:")
		var load: Node3D = game.runtime.node(id)
		if place.ends_with("_peg") or place.ends_with("_saddle"):load.global_transform = pose(id,place)
		if place!=HOOK or key.begins_with("hang"):continue
		var t := fraction(draw)
		var at := pose(id,id+"_peg")
		var dest := pose(id,id+"_saddle")
		at.origin.z = lerpf(at.origin.z,7.98,smoothstep(0,.32,t))
		at.origin.z = lerpf(at.origin.z,dest.origin.z,smoothstep(.64,1,t))
		load.global_transform = at
		bridle(at)

func keeper(at: Transform3D) -> Transform3D:
	if not stand._done("sling_outer"):return at
	var here: Transform3D = stand.body.global_transform*at
	var tool := here
	tool.origin = Vector3(.29,1.47,6.55)
	var end := here.translated(rack.position)
	var held := here.interpolate_with(tool,fraction("tray_ring"))
	return stand.body.global_transform.affine_inverse()*held.interpolate_with(end,fraction("rack_ring"))

# One control moves the winch. The selected load and its destination
# remain distinct from the control, including on a resumed stroke.
func selected(key: String) -> String:
	if ROUTES.has(key):return ROUTES[key][0]
	match key:
		"hook_ball","pull","slack":return BALL
		"draw_outer","tray_ring":return B
		"draw_inner","retract":return A
	return ""

func destination(key: String) -> String:
	if key in ["sling_outer","draw_outer"]:return B+"_saddle"
	if key in ["sling_inner","draw_inner"]:return A+"_saddle"
	if ROUTES.has(key) and not key.begins_with("lock_"):return ROUTES[key][2]
	return ""

func target_pose(key: String) -> Transform3D:
	var rest := destination(key)
	var target := pose(selected(key),rest)
	if rest.ends_with("_saddle"):target.origin.x -= rack.position.x
	return target
