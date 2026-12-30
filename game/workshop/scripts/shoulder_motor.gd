extends Node3D
## One work tray at a time on the vacated bone rack. Local Y runs from
## fixed eye to rod. All meshes are already in that shared frame.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const PAINT = {"yellow":"f3bb35","steel":"a7b4c1","dark":"323945","brass":"ca963b","ochre":"c77e2c",
	"rubber":"181e23","leather":"783f20","green":"47ad68","copper":"d76e2b","red":"ac353c","ivory":"ede7da"}
const VISE = Vector3(18.89,1.15,-2.56)
const HOME = {"count":0,"held":false,"stroke":0.0,"trial":false,"run":0.0,"powered":false,"copy":0,"step":0}
const LIMIT = 112
const CYCLE = .58
var run := 0.0
var powered := false
var copy := 0
var step := 0
var hang := preload("res://scripts/shoulder_hang.gd").new()
var plug: MeshInstance3D
const TRIALS = {8:4,20:14,44:36,61:36}
var mast: Node
var guide: Node
var rows: Array
var count := 0
var held := false
var stroke := 0.0
var trial := false
var dragging := false

static func valid(s: Variant) -> bool:
	if not s is Dictionary or s.size()!=HOME.size() or not s.has_all(HOME.keys()):return false
	if not s.powered is bool or not s.run is float or not is_finite(s.run) or s.run<0 or s.run>CYCLE:return false
	if not s.held is bool or not s.trial is bool:return false
	for key in ["stroke","count","copy","step"]:
		if not s[key] is float or not is_finite(s[key]):return false
	if s.count!=floor(s.count) or s.count<0 or s.count>LIMIT or s.stroke<0 or s.stroke>=1:return false
	if s.trial and (s.held or not TRIALS.has(int(s.count))):return false
	if s.copy!=floor(s.copy) or s.copy<0 or s.copy>2 or s.step!=floor(s.step) or s.step<0 or s.step>8:return false
	if s.step>0 and (s.run!=CYCLE or s.held):return false
	if s.held and s.count==LIMIT and s.run!=CYCLE:return false
	if s.step==8 and (s.copy!=2 or s.stroke!=0):return false
	if s.copy>0 and s.count==LIMIT and s.run!=CYCLE:return false
	if s.count<LIMIT and (s.run!=0 or s.powered):return false
	if s.run==CYCLE and s.powered:return false
	return s.stroke==0 or s.held or s.trial or s.step>0

func capture() -> Dictionary:
	return {"count":count,"held":held,"stroke":minf(.999999,roundf(stroke*1e6)/1e6),"trial":trial,"run":roundf(run*1e6)/1e6,"powered":powered,"copy":copy,"step":step}

func restore(s: Dictionary) -> void:
	count = int(s.count)
	held = s.held
	stroke = s.stroke
	trial = s.trial
	run = s.run
	powered = s.powered
	copy = int(s.copy)
	step = int(s.step)
	hang.select()
	dragging = false
	refresh()

func vec(a: Array) -> Vector3:return Vector3(a[0],a[1],a[2])

func setup(owner_mast: Node) -> void:
	mast = owner_mast
	guide = mast.guide
	top_level = true
	global_transform = Transform3D.IDENTITY
	var clamp := Shape.new()
	for sign_z in [-1,1]:
		var p := VISE+Vector3(0,0,sign_z*.078)
		clamp.box(Transform3D(Basis.IDENTITY,p),Vector3(.055,.032,.02),"rubber")
		clamp.rod(p,Vector3(19.23,1.03,p.z),.018,"steel")
		clamp.box(Transform3D(Basis.IDENTITY,Vector3(19.23,1.01,p.z)),Vector3(.09,.04,.09),"slate")
	clamp.commit(self,"BlockVise")
	var socket := Shape.new()
	socket.rod(Vector3.ZERO,Vector3.DOWN*.057,.024,"yellow")
	socket.rod(Vector3.DOWN*.057,Vector3.DOWN*.12,.012,"rubber")
	plug = socket.commit(self,"BenchPlug")
	var supply := Shape.new()
	supply.rod(Vector3(18.79,.77,-2.56),Vector3(18.79,.93,-2.56),.028,"gunmetal")
	supply.rod(Vector3(18.79,.79,-2.56),Vector3(19.25,.97,-2.56),.02,"slate")
	supply.commit(self,"Supply")
	var data = JSON.parse_string(FileAccess.get_file_as_string("res://assets/arms/shoulder-motor.json"))
	rows = data.rows
	var slot := 0
	for i in rows.size():
		var r: Dictionary = rows[i]
		r.at = vec(r.centre)
		r.part = r.ids[0].get_slice("__",0)
		var shape := Shape.new()
		shape.tool.set_color(Color(Color(PAINT[r.finish]),.8))
		var points := PackedVector3Array()
		for p in r.points:points.append(vec(p))
		var around := neighbours(points,r.faces)
		for f in r.faces:
			var a := points[f[0]]
			var b := points[f[1]]
			var c := points[f[2]]
			var normal := (c-a).cross(b-a).normalized()
			for j in f:
				shape.tool.set_normal(rounded(normal,around[points[j]],j))
				shape.tool.add_vertex(points[j])
		r.erase("faces")
		r.erase("points")
		r.mesh = shape.commit(self,r.ids[0])
		if i==0 or r.page!=rows[i-1].page:slot = 0
		var bounds: AABB = r.mesh.get_aabb()
		r.home = Vector3(19.11+.16*(slot%4),1.33+bounds.size.y*.5,-1.14-.18*floori(slot/4.0))
		r.stock = Transform3D(Basis.IDENTITY,r.home-bounds.get_center())
		slot += 1

	hang.setup(self,data.mounts)

func offer() -> bool:return copy>0 and count==1 and not held

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if done():return result
	result.append(entry())
	if offer():
		result.append(mast.control_entry(rows[0].mesh,"swap:motor","Finished motor",.075,
			{"point":VISE,"verb":"Swap","outline":true,"allowed":[mast.build.rack],"allow_body_hit":true}))
	return result

func swap() -> void:
	if not offer():return
	count = LIMIT
	run = CYCLE
	refresh()

func done() -> bool:return step==8
func hanging() -> bool:return run==CYCLE
func testing() -> bool:return count==LIMIT and not hanging()
func current() -> Dictionary:return rows[81] if hanging() else rows[98 if testing() else (TRIALS[count] if trial else count)]
func page() -> int:return int(rows[count-1 if trial or testing() else count].page)

func frame_at() -> Transform3D:
	var basis := Basis(Vector3.RIGHT,PI) if count<72 else Basis(Vector3.UP,PI/2)
	return Transform3D(basis,VISE-basis*Vector3.UP*.33225)

func verb() -> String:
	if testing():return "Pull" if powered else "Connect"
	if trial:return "Flick"
	match current().part:
		"AR-103","AR-106","AR-126","AR-127","AR-128","AR-130","AR-146","G-01":return "Wind"
		"AR-129":return "Slide" if stroke<.5 else "Turn"
		"AR-135","AR-136","AR-134","AR-131":return "Slide"
		"AR-137","AR-138","AR-139","AR-140","AR-141","AR-132":return "Snap"
		"AR-116","R-52","R-12":return "Snap"
		"AR-113","AR-114":return "Slide"
		"AR-125","AR-121","AR-122","AR-124","AR-123":return "Stack"
	if current().part.begins_with("H-") or current().part.begins_with("L-"):return "Tighten"
	return "Press"

func direction() -> Vector2:
	if hanging():return hang.direction()
	if verb()=="Press":
		var motion := frame_at().basis * -vec(current().way[0])
		var view: Vector3 = mast.game.camera.global_basis.inverse()*motion.normalized()
		var screen := Vector2(view.x,-view.y)
		if screen.length()>.12:return screen.normalized()
	match verb():
		"Turn","Flick","Wind","Tighten":return Vector2.RIGHT
		"Slide":return Vector2.LEFT
		"Snap":return Vector2.UP
	return Vector2.DOWN

func refresh() -> void:
	for item in guide.lit:item.material_overlay = null
	guide.lit.clear()
	guide.active = null
	guide.operating = false
	guide.goal.clear()
	guide.arrows.clear()
	guide.stand_here = null
	var angle := str(100+80*copy)
	guide.cue = "done" if done() else ("seat"+angle if hanging() else "motor"+angle+"."+str(page()))
	if mast.game.manual_progress!=null:mast.game.manual_progress.mark_dirty()
	plug.visible = testing()
	if hanging():
		if not done():hang.refresh()
		else:hang.stays[copy].visible = true
		return
	for i in rows.size():
		var r: Dictionary = rows[i]
		r.mesh.visible = i<count or (not trial and not done() and r.page==page())
		r.mesh.transform = frame_at() if i<count else r.stock

	if testing():
		drive()
		guide.active = plug
		guide._colour(plug)
		return
	var r := current()
	guide.active = r.mesh
	guide._colour(r.mesh)
	if offer():guide._colour(rows[0].mesh)
	if held:guide.goal.show_node(r.mesh,r.ids[copy],frame_at())
	if held or trial:Hold.set_hold_handler(guide.goal if held else r.mesh,_hold)
	follow()

func spin(angle: float) -> void:
	for i in count:
		var r: Dictionary = rows[i]
		var centre := Vector3.ZERO
		var ratio := 1.0
		match r.part:
			"AR-103","AR-104","AR-105","AR-106":pass
			"AR-108","AR-107":
				centre = r.at
				ratio = -7.0/3
			"AR-115","AR-116","AR-117","AR-120","AR-121","R-12":ratio = 7
			_:continue
		var rot := Basis(Vector3.UP,angle*ratio)
		r.mesh.transform = frame_at()*Transform3D(rot,centre-rot*centre)

func drive() -> void:
	var out := minf(run,CYCLE-run)
	for r in rows:
		if r.moving:r.mesh.transform = frame_at().translated_local(Vector3.UP*out)
	spin(out*TAU/.01)
	plug.position = frame_at()*rows[98].at+Vector3.DOWN*(.025 if powered else .075)

func physics(delta: float) -> void:
	if powered:
		run = minf(run+delta*.0725,CYCLE)
		if CYCLE-run<.0000005:
			run = CYCLE
			powered = false
			refresh()
		else:drive()
	else:follow()

func follow() -> void:
	if hanging():
		if not done():hang.follow()
		return
	if trial:
		if count!=61:spin(stroke*TAU*3)
		return
	if not held:return
	var r := current()
	if stroke==0:
		var eye: Transform3D = mast.game.camera.global_transform
		r.mesh.transform = Transform3D(eye.basis,eye*Vector3(.2,-.16,-.56)-eye.basis*r.at)
		return
	var offset := vec(r.way[0])
	if offset.is_zero_approx():offset = Vector3.FORWARD*.08
	var shift := offset*(1-stroke)
	if r.way.size()>2:
		var elbow := vec(r.way[1])
		shift = offset.lerp(elbow,stroke*2) if stroke<.5 else elbow*(2-2*stroke)
	var rot := Basis.IDENTITY
	if verb() in ["Wind","Tighten"]:rot = Basis(offset.normalized(),TAU*(stroke-1)*2)
	if r.part=="AR-130":rot = Basis(Vector3.UP,TAU*(stroke-1)*36)
	if r.part=="AR-129":
		shift = offset*maxf(0,1-2*stroke)
		rot = Basis(Vector3.BACK,PI*minf(.5,1-stroke))
	if r.part=="AR-116":shift = offset*(1-stroke*.8)
	r.mesh.transform = frame_at()*Transform3D(rot,shift+r.at-rot*r.at)

func entry() -> Dictionary:
	if hanging():return hang.entry()
	if testing():
		return mast.control_entry(plug,"motor","Bench plug",.09,{"point":plug.global_position+Vector3.DOWN*.03,
			"verb":verb(),"outline":true,"allowed":[mast.build.rack],"allow_body_hit":true})
	var r := current()
	var p: Vector3 = frame_at()*r.at if held or trial else r.home
	var extra := {"point":p,"verb":verb() if held or trial else "Take","outline":true,
		"allowed":[mast.build.rack],"allow_body_hit":true}
	if held or trial:extra.merge({"input":"spin","drag_target":self})
	return mast.control_entry(guide.goal if held else r.mesh,"motor",r.name,.075,extra)

func point(marker: Node) -> void:
	if done():return
	if offer() and mast.game.target.get("action")=="swap:motor":
		marker.mark(VISE,AABB(),Transform3D.IDENTITY,"swap:motor",AABB(),mast.game.targeting.press_error()=="")
		return
	var p: Vector3 = entry().point
	var ready: bool = mast.game.target.get("action")=="motor" and (held or trial or step>0) and mast.game.targeting.press_error()==""
	if ready or dragging:
		var eye: Basis = mast.game.camera.global_basis
		var axis := direction()
		var along := eye.x*axis.x-eye.y*axis.y
		var way := Basis(along,eye.z,along.cross(eye.z))
		var arrows := []
		for i in [1,2,3]:
			arrows.append({"node":guide.head,"pose":Transform3D(way,p+along*i*.075+eye.z*.08)})
		guide.arrows.show_parts(arrows,"motor")
	else:guide.arrows.clear()
	guide.Target.show_ready(guide.goal.material,ready)
	marker.mark(p,AABB(),Transform3D.IDENTITY,current().ids[copy],AABB(),ready)

func take() -> void:
	if testing():powered = not powered
	else:held = true
	refresh()

func drop() -> void:
	dragging = false
	held = false
	stroke = 0
	refresh()

func _hold(down: bool, _delta: float) -> void:
	dragging = down and (held or trial or step>0)

func drag(_action: String, mouse: Vector2, reset := false) -> void:
	if not dragging or reset:return
	if hanging():
		stroke = clampf(stroke+mouse.dot(direction())/(300 if step in [0,4] else 150),0,1)
		hang.follow()
		if stroke==1:
			stroke = 0
			held = false
			dragging = false
			step += 1
			if step==8 and copy<2:
				var next := HOME.duplicate()
				next.copy = copy+1
				restore(next)
			else:refresh()
		return
	var distance: float = {"Wind":360,"Snap":100,"Flick":140}.get(verb(),160)
	var end := .5 if not trial and current().part=="AR-129" and stroke<.5 else 1.0
	stroke = clampf(stroke+mouse.dot(direction())/distance,0,end)
	if stroke<1:
		follow()
		return
	dragging = false
	held = false
	stroke = 0
	if trial:trial = false
	else:
		count += 1
		trial = TRIALS.has(count)
		if count==LIMIT and copy>0:run = CYCLE
	refresh()

# Keep the source corner and twice the triangle area alongside the unit
# direction. A point on a machined edge can have multiple source corners.
static func neighbours(points: PackedVector3Array, faces: Array) -> Dictionary:
	var around := {}
	for f in faces:
		var a := points[f[0]]
		var cross := (points[f[2]]-a).cross(points[f[1]]-a)
		var area := cross.length()
		var n := cross.normalized()
		for j in f:
			var p := points[j]
			if not around.has(p):around[p] = []
			around[p].append([n,area,j])
	return around

# Fine round sections (32 or more facets) can cross an export seam.
# Coarser 24-sided barrels share indices and have comparable facet areas.
# A narrow bevel beside a panel should never pull the panel towards it.
const FINE := .9799 # cos 11.5 degrees
const COARSE := .9659 # cos 15 degrees, allowing for rounded coordinates

static func rounded(normal: Vector3, adjacent: Array, index: int) -> Vector3:
	var largest := 0.0
	for face in adjacent:
		if face[2]==index and normal.dot(face[0])>=COARSE:
			largest = maxf(largest,face[1])
	var sum := normal
	var directions := [normal]
	for face in adjacent:
		var n: Vector3 = face[0]
		var alignment := normal.dot(n)
		if alignment<COARSE:continue
		if alignment<FINE and (face[2]!=index or face[1]*2<largest):continue
		# Count each direction once, regardless of the quad diagonal.
		var seen := false
		for old: Vector3 in directions:
			if n.dot(old)>.9999:
				seen = true
				break
		if not seen:
			directions.append(n)
			sum += n
	return sum.normalized()
