extends RefCounted
## AR-557, design/arms/parts/finger.py. Sweep the drawn ten-sided lead through
## the three motor sockets. Only the last bend crosses the moving foot.
const SOCKETS = [-.554,-.154,.366]
const START = -.568
const END = .700
const CENTRE = Vector3(.024,.066,-.045)
const HINGE = Vector3.UP*.5
const Finish = preload("res://scripts/robot_kit_finish.gd")
var last := Vector2.INF
var shown: WeakRef

static func nose(progress: float) -> float:
	# Hold each sleeve for a short detent before the next stretch of lead.
	return lerpf(-.51,END,progress)

static func path(y: float, angle: float) -> Vector3:
	var point := Vector3(.024,y,-.045)
	var moving := point.rotated(Vector3.FORWARD,angle)
	var fixed := point+HINGE.rotated(Vector3.FORWARD,angle)-HINGE
	return moving.lerp(fixed,smoothstep(.455,.545,y))

func update(node: MeshInstance3D, progress: float, angle: float) -> void:
	if node==null:return
	if shown!=null and shown.get_ref()==node and last==Vector2(progress,angle):return
	shown = weakref(node)
	last = Vector2(progress,angle)
	var end := nose(progress)
	var rings := [Vector2(START,.0095)]
	for socket in SOCKETS:
		if socket-.014>end:break
		if socket!=SOCKETS[0]:
			rings.append(Vector2(socket-.014,.006))
			rings.append(Vector2(socket-.014,.0095))
		if socket+.014<end:
			rings.append(Vector2(socket+.014,.0095))
			rings.append(Vector2(socket+.014,.006))
	for i in 19:
		var y := .455+.005*i
		if y<end:rings.append(Vector2(y,.006))
	rings.append(Vector2(end,rings.back().y))
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in rings.size():
		var y: float = rings[i].x
		var centre := path(y,angle)-CENTRE
		var tangent := (path(y+.001,angle)-path(y-.001,angle)).normalized()
		for j in 10:
			var normal := tangent.cross(Vector3.BACK).rotated(tangent,TAU*j/10)
			surface.set_normal(normal)
			surface.add_vertex(centre+normal*rings[i].y)
			if i>0:
				var a := (i-1)*10+j
				var b := (i-1)*10+(j+1)%10
				for k in [a,a+10,b,b,a+10,b+10]:surface.add_index(k)
	surface.set_material(Finish.material("K.Ochre"))
	node.mesh = surface.commit()
	# The straight stock box would project through the deck after winding.
	var boxes := []
	var a := path(START,angle)
	for stop in [.455,.48,.5,.52,.545,END]:
		var b := path(minf(end,stop),angle)
		var mid := (a+b)/2-CENTRE
		if a.distance_to(b)>.001:
			boxes.append({"type":"box","position":[mid.x,mid.y,mid.z],"size":[.019,a.distance_to(b),.019],
				"rotation_degrees":[0,0,rad_to_deg(atan2(a.x-b.x,b.y-a.y))]})
		if stop>=end:break
		a = b
	node.set_meta("moving_solids",boxes)
