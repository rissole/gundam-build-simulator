extends "res://scripts/arm_wrist_cart.gd"

const END = 13
const BALL = Vector3(0,-5.60,0)
const TARGETS = [Vector2.RIGHT,Vector2.LEFT,Vector2.UP,Vector2.DOWN,Vector2.ZERO]
var tilt_start := Vector2.ZERO
var tilt := Vector2.ZERO
var cable := []

func book() -> String:return "arm_ball"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	parts("wrist-ball.json")
	run_of(0,"Lower")
	for i in [1,2]:run_of(i,"Clamp")
	for i in [3,4]:run_of(i,"Wind")
	screws(5,8)
	for i in [13,14]:run_of(i,"Slide")
	for i in [15,19]:screws(i,4)
	for i in [23,24]:run_of(i,"Wind")
	action("wrist.26",0,"Rock")
	assert(ops.size()==END)
	crane(0,6,true)
	for i in 7:
		var segment := Shape.new()
		segment.rod(Vector3.ZERO,Vector3.UP,.008,"ochre")
		cable.append(segment.commit(self,"LeadSpan"))

func capture() -> Dictionary:
	var s := super.capture()
	if held and verb()=="Rock":s.tilt = [tilt.x,tilt.y]
	return s

static func valid_ball(state: Dictionary) -> bool:
	var s: Dictionary = state.job.duplicate()
	if s.get("step")==END-1 and s.get("held")==true:
		if not s.get("stroke") is float or not s.stroke in [0.0,.2,.4,.6,.8]:return false
		if not s.get("tilt") is Array or s.tilt.size()!=2:return false
		for v in s.tilt:
			if not v is float or not is_finite(v) or absf(v)>1:return false
		s.erase("tilt")
	var copy := state.duplicate()
	copy.job = s
	return oil_valid(copy,END)

func restore(data: Dictionary) -> void:
	var a: Array = data.get("tilt",[0,0])
	tilt = Vector2(a[0],a[1])
	super.restore(data)

func drop() -> void:
	tilt = Vector2.ZERO
	super.drop()

func direction() -> Vector2:
	if verb()=="Rock":return (TARGETS[roundi(stroke*5)]-tilt).normalized()
	return super.direction()

# The arrows suggest the next limit. The two axes are independent,
# including at compound bends. Centre snaps only on the final return.
func drag(id: String, mouse: Vector2, reset := false) -> void:
	if verb()!="Rock":
		super(id,mouse,reset)
		return
	if reset or not dragging:return
	var index := roundi(stroke*5)
	var target: Vector2 = TARGETS[index]
	if begin_tick():tilt_start = tilt
	var next := tilt_start+(tilt+mouse/105-tilt_start).limit_length(MAX_TRAVEL)
	if tilt_start.distance_to(target)<=MAX_TRAVEL and Geometry2D.get_closest_point_to_segment(target,tilt,next).distance_to(target)<.075:
		tilt = target
		stroke = (index+1)*.2
		if index==4:
			step += 1
			drop()
			return
	else:tilt = next.clampf(-1,1)
	jack_pose()

func jack_pose() -> void:
	super.jack_pose()
	var b := Basis(Vector3.RIGHT,-tilt.y*PI/4)*Basis(Vector3.FORWARD,-tilt.x*PI/4)
	if step>=places.Rock:
		for r in rows:
			if r.index==0 or r.index>=13:r.mesh.global_transform = dock*Transform3D(b,BALL-b*BALL)
	lead(b)

# Pay the extra 38 mm out of the bow between the two neck guides.
func lead(b: Basis) -> void:
	var straight: bool = step!=places.Rock or tilt==Vector2.ZERO
	supplied["AR-478__AR001"].visible = straight
	for span in cable:span.visible = not straight
	if straight:return
	var guide_at := Vector3.UP*-5.33
	var knee := BALL+(Vector3.UP+b.y).normalized()*.130
	var spare := .678-guide_at.distance_to(knee)
	var bow := sqrt(maxf(0,spare*spare*.25-.0625))
	var path := [Vector3.UP*-4.25,Vector3.UP*-4.60,Vector3(bow,-4.85,0),Vector3.UP*-5.1,
		guide_at,knee,BALL,BALL-b.y*.174]
	for i in cable.size():
		var d: Vector3 = path[i+1]-path[i]
		var rot := Basis(Quaternion(Vector3.UP,d.normalized()))
		cable[i].transform = dock*Transform3D(rot.scaled_local(Vector3(1,d.length(),1)),path[i])

func motion(r: Dictionary, u: float) -> Transform3D:
	if r.page=="wrist.22":
		var start := Vector3.DOWN*.138
		var offset: Vector3 = r.offset.lerp(start,minf(1,u*3))*(1-smoothstep(.333,1,u))
		var turn := Basis(Vector3.UP,TAU*2*smoothstep(.333,1,u))
		return dock*Transform3D(turn,r.at-turn*r.at+offset)
	return super.motion(r,u)
