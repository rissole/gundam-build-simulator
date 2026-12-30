extends Node3D
## Only the standalone build owns these loose parts. Each item has one mesh,
## moved from its stock pose to its authored seat under the mast's load.
const Shape = preload("res://scripts/rig_kit_shape.gd")
const Kit = preload("res://scripts/rig_kit.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const LIMIT = 165
const HOME = {"count":0,"held":false,"stroke":0.0,"turn":0.0}
# Left side, rear, right side, front. Keep each pair on its own face.
const EDGES = [37,38,41,42,39,40,43,44]
const STAND = Vector3(18.42,.04,-2.02)
var mast: Node
var cart: Node
var rows: Array
var count := 0
var held := false
var stroke := 0.0
var turn := 0.0
var dragging := false
var rack := StaticBody3D.new()
var jib := Node3D.new()
var head: MeshInstance3D
var rope: MeshInstance3D
var hub := Node3D.new()
var bridge: MeshInstance3D
var wheel: Node3D
var highlighted: Node3D
var feed: MeshInstance3D
var cable: MeshInstance3D

static func valid(state: Dictionary) -> bool:
	var b = state.bone
	if not b is Dictionary or not b.has_all(HOME.keys()) or b.size()!=HOME.size() or not b.held is bool:return false
	for key in ["count","stroke","turn"]:
		if not b[key] is float or not is_finite(b[key]):return false
	if b.count!=floor(b.count) or b.count<0 or b.count>LIMIT or b.stroke<0 or b.stroke>=1:return false
	if b.stroke>0 and not b.held:return false
	if b.count==LIMIT and b.held:return false
	var stop := detent(int(b.count))
	if b.turn<0 or b.turn>stop or b.turn<stop-1 or (b.turn!=stop and (b.held or int(b.count) not in [37,39,41,43])):return false
	return not state.empty and state.swap<=2 and (b.count==LIMIT or (state.travel==0 and state.height==.99))

func capture() -> Dictionary:
	return {"count":count,"held":held,"stroke":minf(.999999,roundf(stroke*1e6)/1e6),"turn":roundf(turn*1e6)/1e6}

static func detent(n: int) -> int:
	return clampi(floori((n-37)/2.0)+1,0,4)

func winding() -> bool:return turn<detent(count)
func building() -> bool:return count<LIMIT
func current() -> Dictionary:return rows[count]

func vector(a: Array) -> Vector3:return Vector3(a[0],a[1],a[2])

func build(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	top_level = true
	global_transform = Transform3D.IDENTITY
	add_child(rack)
	_fixture()
	rows = JSON.parse_string(FileAccess.get_file_as_string("res://assets/arms/bone.json"))
	var stock := rows.duplicate()
	for i in EDGES.size():rows[37+i] = stock[EDGES[i]]
	var pool: Array = cart.bone.find_children("*","MeshInstance3D",true,false)
	for item in pool:item.visible = false
	var small := 0
	for i in rows.size():
		var row: Dictionary = rows[i]
		row.part = row.uid.get_slice("__",0)
		row.at = vector(row.centre)
		var mesh: MeshInstance3D
		if row.has("points"):
			var shape := Shape.new()
			shape.tool.set_color(Kit.color("rubber" if row.part=="AR-351" else ("steel" if row.part.begins_with("D-") else "ochre")))
			for face in row.faces:
				var a := vector(row.points[face[0]])
				var b := vector(row.points[face[1]])
				var c := vector(row.points[face[2]])
				shape.tool.set_normal((c-a).cross(b-a).normalized())
				for v in [a,b,c]:shape.tool.add_vertex(v)
			mesh = shape.commit(cart.bone,row.uid)
		else:
			var best := INF
			for candidate in pool:
				if not candidate.name.begins_with(row.part):continue
				var d: float = row.at.distance_to(cart.bone.to_local(candidate.to_global(candidate.get_aabb().get_center())))
				if d<best:
					best = d
					mesh = candidate
			assert(mesh!=null,row.uid)
			pool.erase(mesh)
		row.mesh = mesh
		if row.part=="AR-179":cable = mesh
		row.seat = cart.bone.global_transform.affine_inverse()*mesh.global_transform
		row.slot = _home(i,small)
		row.home = row.slot
		if row.home.x<0:small += 1
		mesh.visible = i<LIMIT
		if i in [1,86,91]:row.heavy = true
	# The bar, foot support and jaws carry the same load after the last seat.
	mast.kit.add({"id":"cradle","type":"wheel","mount":hub,"label":"Cradle wheel","at":Vector3.BACK*.155,
		"radius":.18,"units_per_turn":.5,"range":[0.0,4.0],"allowed":[cart.body,cart.load_body],"allow_body_hit":true})
	wheel = mast.kit.parts.cradle.grip

func _home(i: int, small: int) -> Vector3:
	if i==106:return Vector3(19.08,.60,-1.52)
	if i in [115,116]:return Vector3(19.10,.16,-1.24 if i==115 else -1.81)
	if i==139:return Vector3(19.21,.69,-3.094)
	if i==157:return Vector3(19.55,.52,-1.53)
	if i==144:return Vector3(19.16,.15,-2.91)
	if i in [86,91]:return Vector3(19.35,1.67,-1.22 if i==86 else -1.79)
	if i==45:return Vector3(19.35,.38,-2.52)
	if i in [56,57,58]:return Vector3(19.30,.69,-2.24-(i-56)*.155)
	if i in [96,97]:return Vector3(19.30,.69,-2.73-(i-96)*.18)
	if i in [87,92,93,95]:return Vector3(19.12 if i in [92,93] else 19.35,.16,-2.28-.235*[87,92,93,95].find(i))
	if i==1:return Vector3(19.37,1.12,-2.75)
	if i in [8,13,14,24]:return Vector3(19.38 if i==24 else 19.26,.35+.18*[8,13,14,24].find(i),-1.55)
	if i in [0,9,10,11,12]:return Vector3(19.26,1.08,-1.1-.19*[0,9,10,11,12].find(i))
	return Vector3(-7.44,.27+.102*floori(small/18.0),-19.57-.079*(small%18))

func _fixture() -> void:
	var frame := Shape.new()
	for x in [19.03,19.67]:
		for z in [-3.22,-.91]:frame.rod(Vector3(x,0,z),Vector3(x,1.25,z),.035,"slate")
	for y in [.01,.31,.49,.67,.85,.91]:
		frame.box(Transform3D(Basis.IDENTITY,Vector3(19.26,y,-1.55)),Vector3(.33,.04,1.27),"slate")
	frame.box(Transform3D(Basis.IDENTITY,Vector3(19.35,.97,-2.75)),Vector3(.68,.04,1.02),"slate")
	for y in [.04,.32,.53]:
		frame.box(Transform3D(Basis.IDENTITY,Vector3(19.35,y,-2.68)),Vector3(.68,.04,1.12),"slate")
	for z in [-.94,-2.07]:
		for x in [19.03,19.67]:frame.rod(Vector3(x,0,z),Vector3(x,1.32,z),.025,"slate")
	frame.box(Transform3D(Basis.IDENTITY,Vector3(19.35,1.31,-1.51)),Vector3(.72,.04,1.16),"slate")
	for n in 8:
		frame.box(Transform3D(Basis.IDENTITY,Vector3(-7.565,.235+n*.102,-20.25)),Vector3(.29,.012,1.46),"slate")
	frame.rod(Vector3(19.6,0,-2.75),Vector3(19.6,2.55,-2.75),.075,"slate")
	for x in [19.08,19.55]:
		frame.box(Transform3D(Basis.IDENTITY,Vector3(x,.31,-1.55)),Vector3(.055 if x<19.2 else .19,.04,1.12),"slate")
	frame.commit(self,"Stock")
	var solid := CollisionShape3D.new()
	solid.shape = BoxShape3D.new()
	solid.shape.size = Vector3(.73,1.26,2.38)
	rack.add_child(solid)
	solid.position = Vector3(19.35,.63,-2.07)
	add_child(jib)
	var boom := Shape.new()
	boom.box(Transform3D(Basis.IDENTITY,Vector3(1.25,0,0)),Vector3(2.66,.14,.11),"yellow")
	boom.commit(jib,"Jib")
	var block := Shape.new()
	block.box(Transform3D.IDENTITY,Vector3(.19,.23,.19),"gunmetal")
	head = block.commit(jib,"Hoist")
	var line := Shape.new()
	line.rod(Vector3.ZERO,Vector3.DOWN,.012,"steel")
	rope = line.commit(jib,"Fall")
	add_child(hub)
	hub.transform = Transform3D(Basis(Vector3.UP,PI/2),Vector3(17.99,.73,-1.91))
	var drive := Shape.new()
	drive.box(Transform3D(Basis.IDENTITY,Vector3(0,0,-.08)),Vector3(.23,.29,.16),"slate")
	drive.rod(Vector3(0,0,-.08),Vector3(0,0,-.26),.046,"steel")
	drive.commit(hub,"Gearbox")
	var saddle := Shape.new()
	for z in [-2.19,-1.18]:
		saddle.box(Transform3D(Basis.IDENTITY,Vector3(17.74,.805,z)),Vector3(.34,.03,.06),"rubber")
		saddle.box(Transform3D(Basis.IDENTITY,Vector3(17.74,.75,z)),Vector3(.095,.08,.06),"steel")
	saddle.box(Transform3D(Basis.IDENTITY,Vector3(17.74,.73,-1.68)),Vector3(.11,.07,1.10),"slate")
	bridge = saddle.commit(self,"Cradle")

func restore(data: Dictionary) -> void:
	count = int(data.count)
	stroke = data.stroke
	turn = data.turn
	held = data.held
	dragging = false
	for i in rows.size():
		var r: Dictionary = rows[i]
		r.mesh.visible = true
		if i<count:r.mesh.global_transform = cart.bone.global_transform*r.seat
		else:_stock(r)
	update()

func _stock(r: Dictionary) -> void:
	r.home = r.slot
	var basis := Basis(Vector3.RIGHT,PI/2)
	if r.part in ["AR-159","AR-165","AR-166","AR-167","AR-168"]:basis = Basis.IDENTITY
	if r.part=="AR-165":basis = Basis(Vector3.BACK,PI/2)
	if r.part=="AR-163":
		var axis: Vector3 = basis*vector(r.way[0])
		basis = Basis(Vector3.BACK,-atan2(axis.y,axis.x))*basis
	if r.part=="AR-179":basis = Basis(Vector3.FORWARD,PI/2)*basis
	if r.part in ["AR-156","AR-157"]:basis = Basis(Vector3.FORWARD,PI/2)*basis
	var floor_y: float
	if r.home.x<0:floor_y = r.home.y-.029
	elif r.part in ["AR-151","AR-154","AR-155"]:floor_y = .93
	elif r.part in ["AR-153","AR-156","AR-157","AR-158"]:floor_y = r.home.y-.02
	elif r.part in ["AR-159","AR-170","AR-179"]:floor_y = .33 if r.part!="AR-159" else .34
	elif r.part in ["AR-160","AR-161","AR-169","AR-174"]:floor_y = .55
	elif r.part=="AR-171":floor_y = .03
	elif r.part=="AR-164":floor_y = 1.33
	elif r.part=="AR-152":floor_y = .99
	else:floor_y = .06
	var bounds: AABB = Transform3D(basis,Vector3.ZERO)*r.seat*r.mesh.get_aabb()
	if r.part=="AR-163":
		# A rotated diagonal pin has a much smaller profile than the box
		# around its original orientation.
		var points: PackedVector3Array = Transform3D(basis,Vector3.ZERO)*r.seat*r.mesh.mesh.get_faces()
		bounds = AABB(points[0],Vector3.ZERO)
		for p in points:bounds = bounds.expand(p)
	r.home.y = floor_y+bounds.size.y*.5
	r.mesh.global_transform = Transform3D(basis,r.home-bounds.get_center())*r.seat

func _seat() -> Transform3D:
	# A cam takes the square section off the fixed pad as each corner
	# passes. At every detent the next flat bears on the pad again.
	var angle := -fmod(turn,4.0)*PI/2
	var rise := .15*(absf(cos(angle))+absf(sin(angle))-1)
	return cart.bone.global_transform*Transform3D(Basis(Vector3.UP,angle),Vector3.FORWARD*rise)

func _jog(p: Vector3) -> void:
	jib.position = Vector3(19.6,2.55,-2.75)
	var d := p-jib.position
	jib.rotation.y = atan2(-d.z,d.x)
	head.position.x = Vector2(d.x,d.z).length()
	rope.position.x = head.position.x
	rope.scale.y = -d.y

# One pickup for the run of identical aisle stock on this face. Its
# remaining length follows from the current seat, including after reload.
func stack_end() -> int:
	var end := count+1
	var r := current()
	if r.home.x>0:return end
	while end<LIMIT and rows[end].part==r.part and rows[end].page==r.page and detent(end)==detent(count):
		end += 1
	return end

func update() -> void:
	var g = mast.guide
	if feed:
		feed.free()
		feed = null
	cable.visible = true
	g.operating = false
	g.goal.clear()
	g.arrows.clear()
	g.stand_here = null
	g.active = null
	for item in g.lit:item.material_overlay = null
	g.lit.clear()
	for i in count:
		var r: Dictionary = rows[i]
		r.mesh.global_transform = _seat()*r.seat
	hub.visible = count<45
	bridge.visible = count<=45
	_jog(Vector3(19.35,2.19,-2.75))
	if not building():
		g.cue = ""
		g.refresh()
		return
	var r := current()
	g.cue = r.page
	if mast.game.manual_progress!=null:mast.game.manual_progress.mark_dirty()
	highlighted = wheel if winding() else r.mesh
	g.active = highlighted
	g._colour(highlighted)
	if winding():return
	r.mesh.visible = true
	for i in range(count+1,stack_end()):
		rows[i].mesh.visible = not held
		if not held:g._colour(rows[i].mesh)
	if r.has("heavy"):
		_jog(r.home)
	if held:
		g.goal.show_node(r.mesh,r.uid,_seat()*r.seat)
		Hold.set_hold_handler(g.goal,_hold)
		follow()

func follow() -> void:
	if not held:return
	var r := current()
	var seat := _seat()
	var offset := vector(r.way[0])
	var tip: Vector3 = seat*r.at
	if r.has("heavy"):
		var a: Vector3 = r.home
		var b := tip+seat.basis*offset
		var p: Vector3
		if stroke<.25:p = a.lerp(Vector3(a.x,2.09,a.z),stroke*4)
		elif stroke<.6:p = Vector3(a.x,2.09,a.z).lerp(Vector3(b.x,2.09,b.z),(stroke-.25)/.35)
		elif stroke<.8:p = Vector3(b.x,2.09,b.z).lerp(b,(stroke-.6)/.2)
		else:p = b.lerp(tip,(stroke-.8)*5)
		_jog(p)
		r.mesh.global_transform = seat.translated(p-tip)*r.seat
	elif r.part=="AR-179" and stroke>0:
		if feed==null:_thread(seat)
	elif stroke==0:
		var eye: Transform3D = mast.game.camera.global_transform
		var basis: Basis = mast.game.player.global_basis*Basis(Vector3.RIGHT,PI/2)
		r.mesh.global_transform = Transform3D(basis,eye*Vector3(.34,-.31,-.85)-basis*r.at)*r.seat
	else:
		var remaining := offset*(1-stroke)
		if r.way.size()>2:
			var middle := vector(r.way[1])
			remaining = offset.lerp(middle,stroke*2) if stroke<.5 else middle.lerp(Vector3.ZERO,stroke*2-1)
		var pose := seat.translated_local(remaining)
		if verb() in ["Tighten","Wind"]:
			var spin := Basis(offset.normalized(),TAU*(stroke-1)*2)
			pose = pose*Transform3D(spin,r.at-spin*r.at)
		r.mesh.global_transform = pose*r.seat

# The kit supplies a formed cable. During the pull, feed its free end
# along bone.py CB from the front grommet to the plug. Keep the run inside
# the box stationary. The remaining length hangs out towards the operator.
func _thread(seat: Transform3D) -> void:
	var route := [Vector3(.18,-.94,-.05),Vector3(.18,-.925,-.05),Vector3(.06,-.925,-.045),
		Vector3(0,-.7,-.03),Vector3(-.05,-.6,-.04),Vector3(-.05,-.6,-.186)]
	var length := stroke*(.56+.055+.36)
	var left := .975-length
	for leg in [Vector3.DOWN*.56,Vector3.LEFT*.055,Vector3.UP*.36]:
		var start: Vector3 = route.back()
		if length>.0001:route.append(start+leg.limit_length(length))
		length -= leg.length()
	if left>.001:
		var start: Vector3 = route.back()
		route.append(start+Vector3(.24,0,-.97)*left*.4)
		route.append(route.back()+Vector3(.93,0,-.36)*left*.6)
	var wire := Shape.new()
	wire.tube(route,.0108,"rubber",12)
	feed = wire.commit(self,"Feed")
	feed.global_transform = seat
	feed.material_overlay = mast.guide.amber
	cable.visible = false

func verb() -> String:
	var r := current()
	if r.has("heavy"):return "Hoist"
	if r.part in ["AR-170","AR-174"]:return "Seat"
	if r.part in ["AR-172","AR-173"]:return "Drive"
	if r.part in ["AR-175","AR-176","AR-177","AR-181"]:return "Clip"
	if r.part=="AR-179":return "Thread"
	if r.part in ["AR-160","AR-161","AR-169","AR-171"]:return "Hook"
	if r.part in ["AR-162","AR-163","R-40"]:return "Press"
	if r.part in ["AR-167","AR-187"]:return "Wind"
	if r.part.begins_with("L-") or r.part.begins_with("C-") or r.part.begins_with("H-"):return "Tighten"
	if r.part.begins_with("D-"):return "Drive"
	if r.page=="bone.2":return "Slot"
	if r.part=="AR-351":return "Press"
	return "Slide"

func entries() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	for i in range(count,count+1 if held else stack_end()):
		result.append(entry(rows[i]))
	return result

func entry(member: Dictionary = {}) -> Dictionary:
	var r := current() if member.is_empty() else member
	var point: Vector3 = _seat()*r.at if held else r.home
	var extra := {"point":point,"verb":verb() if held else ("Hook" if r.has("heavy") else "Take"),
		"outline":true,"allowed":[cart.body,cart.load_body,rack],"allow_body_hit":true}
	if held:extra.merge({"input":"spin","drag_target":self})
	return mast.control_entry(mast.guide.goal if held else r.mesh,"bone",r.name,.12,extra)

func point(marker: Node) -> void:
	var target: Vector3 = mast.kit.grip_point("cradle") if winding() else entry().point
	var ready: bool = mast.game.target.get("action")=="bone" and held and mast.game.targeting.press_error()==""
	var guide = mast.guide
	if ready or dragging:
		var eye: Basis = mast.game.camera.global_basis
		var axis := direction()
		var along := eye.x*axis.x-eye.y*axis.y
		var way := Basis(along,eye.z,along.cross(eye.z))
		var arrows := []
		for i in [1,2,3]:
			arrows.append({"node":guide.head,"pose":Transform3D(way,target+along*i*.075+eye.z*.08)})
		guide.arrows.show_parts(arrows,"stroke")
	elif winding():
		var rim: Transform3D = mast.kit.parts.cradle.root.global_transform
		var arrows := []
		for i in [-1,0,1]:
			var face := Basis(Vector3.FORWARD,i*.49)
			arrows.append({"node":guide.head,"pose":rim*Transform3D(face*Basis(Vector3.RIGHT,Vector3.BACK,Vector3.DOWN),face*Vector3(0,.18,.04))})
		guide.arrows.show_parts(arrows,"cradle")
	else:guide.arrows.clear()
	mast.guide.Target.show_ready(mast.guide.goal.material,ready)
	marker.mark(target,AABB(),Transform3D.IDENTITY,current().uid,AABB(),ready)

func take() -> void:
	held = true
	update()

func drop() -> void:
	dragging = false
	held = false
	stroke = 0
	_stock(current())
	update()

func _hold(down: bool, _delta: float) -> void:
	dragging = down and held

func direction() -> Vector2:
	match verb():
		"Slide","Tighten","Wind":return Vector2.RIGHT
		"Seat","Thread":return Vector2.LEFT
		"Hook":return Vector2.UP
	return Vector2.DOWN

func drag(_action: String, mouse: Vector2, reset := false) -> void:
	if not dragging or reset:return
	var push := mouse.dot(direction())
	var distance := 160.0
	if verb()=="Hoist":distance = 560
	if verb()=="Wind":distance = 360
	if verb()=="Thread":distance = 440
	if verb()=="Clip":distance = 110
	if current().part=="D-08060":
		# One motion event cannot pass both mallet stops.
		if stroke<.5:push = minf(push,(.5-stroke)*distance)
	if feed:
		feed.free()
		feed = null
		cable.visible = true
	stroke = clampf(stroke+push/distance,0,1)
	if stroke==1:
		dragging = false
		held = stack_end()>count+1
		stroke = 0
		count += 1
		update()
	else:follow()

func wind(value: float) -> void:
	if not winding():return
	turn = clampf(value,turn,detent(count))
	update()
