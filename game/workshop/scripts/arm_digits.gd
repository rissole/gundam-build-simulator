extends "res://scripts/arm_hand_bench.gd"
## Each hinge is in the straight design frame. Compose from foot to tip.
const HEIGHTS = [.14,-.14,.42,-.42]
var fingers := []
var wire_pose := {}

static func hinge(at: Vector3, axis: Vector3, degrees: float) -> Transform3D:
	var b := Basis(axis,deg_to_rad(degrees))
	return Transform3D(b,at-b*at)

func links(side: int, bends: Vector3) -> Array:
	var length := .52 if side<2 else .4888
	var joint := Vector3(.06,-6.6,-.14)
	var frame := dock.translated_local(Vector3.FORWARD*(HEIGHTS[side]-.14))
	var frames := [frame]
	for i in 3:
		frame *= hinge(joint+Vector3.DOWN*[0,length,length+.40][i],Vector3.FORWARD,bends[i])
		frames.append(frame)
	return frames

func kits() -> void:
	for side in 4:
		var first := rows.size()
		if side%2==0:read_parts("finger-long.json" if side==0 else "finger-short.json")
		else:
			# The opposite row uses the same meshes, with the following
			# consecutive lot of ledger seats for each part number.
			var counts := {}
			for old in fingers[side-1]:
				var family := str(old.uid).get_slice("__",0)
				counts[family] = counts.get(family,0)+1
			for old in fingers[side-1]:
				var r: Dictionary = old.duplicate()
				var family := str(old.uid).get_slice("__",0)
				r.uid = family+"__AR%03d"%(int(str(old.uid).right(3))+counts[family])
				r.mesh = old.mesh.duplicate()
				r.mesh.name = r.uid
				add_child(r.mesh)
				r.page = r.page.replace("+","-")
				rows.append(r)
		var kit := rows.slice(first)
		fingers.append(kit)
		for i in kit.size():
			var r: Dictionary = kit[i]
			r.index = first+i
			r.side = side
			r.box = r.mesh.get_aabb()
			r.order = -1
			r.slot = 0

func flex(lead: Dictionary, frames: Array, guides: Array) -> void:
	if wire_pose.get(lead.index)==frames:return
	wire_pose[lead.index] = frames
	var cable := Shape.new()
	var last: Vector3
	for i in guides.size():
		var p: Vector3 = frames[0].affine_inverse()*frames[guides[i][0]]*guides[i][1]
		if i>0:cable.rod(last,p,.006,"ochre")
		last = p
	var mesh := cable.commit(self,"Lead")
	lead.mesh.mesh = mesh.mesh
	mesh.free()

func finger_pose(side: int, frames: Array) -> void:
	var kit: Array = fingers[side]
	for r in kit:
		if r.mesh.visible and (not r.has("order") or r.order<step):r.mesh.global_transform = frames[r.link]
	if kit[79].mesh.visible and kit[79].order<step:
		var length := .52 if side<2 else .4888
		var guides := [[0,Vector3(.084,-6.40,-.185)]]
		for i in 3:
			var pivot: Vector3 = Vector3(.084,-6.6,-.185)+Vector3.DOWN*[0,length,length+.40][i]
			guides.append([i,pivot+Vector3.UP*.045])
			guides.append([i+1,pivot+Vector3.DOWN*.045])
			guides.append([i+1,pivot+Vector3.DOWN*.148])
		flex(kit[79],frames,guides)

# Arrange successive pieces edge to edge on the supply shelf. All pieces
# in a driver run stay individually visible until the driver reaches them.
func stock(r: Dictionary) -> Transform3D:
	if r.order<0 or ops[r.order].has("tool"):return seated(r)
	var members: Array = ops[r.order].members
	var span := 0.0
	var start := 0.0
	var b := Basis.IDENTITY
	for n in members:
		var box: AABB = rows[n].box
		var rot := Basis.IDENTITY
		if box.size.x>box.size.z:rot = Basis(Vector3.UP,PI/2)
		var width: float = (Transform3D(rot,Vector3.ZERO)*box).size.x
		if n==r.index:
			b = rot
			start = span+width*.5
		span += width+.012
	var p := Vector3(19.21,.99+r.box.size.y*.5,-2.64)
	if (r.has("side") and r.index%110<105) or (not r.has("side") and r.index<93):
		p = Vector3(20.34,.85+r.box.size.y*.5,1.75)
	p.x += start-(span-.012)*.5
	return Transform3D(b,p-b*r.box.get_center())

func direction() -> Vector2:
	if verb() in ["Open","Return"]:return Vector2.LEFT
	if verb() in ["Curl","Close","Sweep"]:return Vector2.RIGHT
	if verb()=="Push":return Vector2.UP
	return super.direction()

func motion(r: Dictionary, u: float) -> Transform3D:
	if verb()=="Turn":
		var axis := Vector3.RIGHT
		if book()=="arm_grip":axis = [Vector3.DOWN,Vector3.FORWARD,Vector3.LEFT][r.index/4]
		return seated(r)*hinge(r.at,axis,90*(u-1)).translated(r.offset*(1-u))
	return super.motion(r,u)

func stock_spin(r: Dictionary, frame: Transform3D, u: float, axis: Vector3) -> void:
	var ratio := 44.0/18 if r.uid.begins_with("AR-546") else -1.0
	r.mesh.global_transform = frame*hinge(r.at,axis,360*u*ratio)

# One sling on the hall hoist. The job owns the assembled meshes, including
# their articulation. Only the attachment changes hands at the fixture.
const Straps = preload("res://scripts/load_straps.gd")
const PICK = Vector3(21.77,0,2.04)
const RIGHT_ANGLE = Basis(Vector3.UP,PI/2)
const BAY = Vector3(25.11,0,2.22)
var saddle: MeshInstance3D
var rail: MeshInstance3D
var stem: MeshInstance3D
var slide_handle: MeshInstance3D
var pickup_rest: MeshInstance3D
var landed := Vector3.ZERO # x, z, yaw when the hook comes off
var seat := 0.0
enum { WAITING, SLUNG, LOADED, FREE }
var rigging := WAITING
var hoist: Node
var strap := Straps.new()
var lit_control: Node
var receive := Transform3D.IDENTITY
var lift_frames := []

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	hoist = mast.game.equipment.get_equipment("floor_hoist")
	hoist.fixture = self
	add_child(strap)
	strap.setup(mast.game,1)
	strap.hide()
	build_holder()

func build_holder() -> void:
	var pads := Shape.new()
	# The folded thumb bears on its root and the underside of its tip.
	# Leave the middle free so the webbing can come off under the load.
	var rests := [Vector3(-.37,0,0),Vector3(.37,0,0)]
	if thumb_load():rests = [Vector3(0,0,-.413),Vector3(0,.353,.29)]
	for offset in rests:
		var size := Vector3(.29,.032,.092) if thumb_load() else Vector3(.14,.032,.21)
		pads.box(Transform3D(Basis.IDENTITY,offset+Vector3.DOWN*.016),size,"ochre")
		var knee: Vector3 = Vector3(0,-.045,offset.z)
		if offset.y>0:
			pads.rod(knee,offset+Vector3.DOWN*.032,.024,"steel")
		else:knee = offset+Vector3.DOWN*.045
		pads.rod(Vector3.DOWN*.075,knee,.024,"steel")
	saddle = pads.commit(self,"ReceivingPads")
	var beam := Shape.new()
	beam.box(Transform3D.IDENTITY,Vector3(1,.07,.09),"slate")
	rail = beam.commit(self,"CrossSlide")
	var post := Shape.new()
	post.rod(Vector3.ZERO,Vector3.UP,.033,"steel")
	stem = post.commit(self,"SlideJack")
	var lever := Shape.new()
	lever.rod(Vector3.DOWN*.97,Vector3.ZERO,.018,"steel")
	lever.rod(Vector3.UP*-.07,Vector3.UP*.07,.03,"ochre")
	lever.rod(Vector3.DOWN*.97,Vector3(-.22,-.97,-.51),.024,"slate")
	lever.rod(Vector3(-.22,-.97,-.51),Vector3(-.22,-1.095,-.51),.035,"slate")
	slide_handle = lever.commit(self,"SlideLever")
	Hold.set_hold_handler(slide_handle,_seat_hold)
	if thumb_load():
		# Rest on the root flange behind its projecting lead and the tip
		# housing beyond the cover lip. Leave the sling lane open.
		bench_pads([Vector3(-.445,.918,.063),Vector3(.29,1.2055,-.025)])
	else:
		# Support the first and last knuckle along the bench. The strap
		# passes through the gap between the pads.
		bench_pads([Vector3(-.50,1.0135,-.025),Vector3(.41,1.0135,-.025)])

func bench_pads(tops: Array) -> void:
	var rest := Shape.new()
	for top: Vector3 in tops:
		var height := top.y-.8
		var depth := .13 if thumb_load() else .18
		rest.box(Transform3D(Basis.IDENTITY,top-Vector3.UP*(height+.024)*.5),Vector3(.16,height-.024,depth),"slate")
		rest.box(Transform3D(Basis.IDENTITY,top-Vector3.UP*.012),Vector3(.16,.024,depth),"ochre")
	pickup_rest = rest.commit(self,"PickupPads")
	pickup_rest.global_position = PICK

func transferring() -> bool:return false
func thumb_load() -> bool:return book()=="arm_grip"
func attached() -> bool:return rigging==SLUNG and transferring()
func mass() -> float:return 138.0 if thumb_load() else 149.0
func depth() -> float:return .47 if thumb_load() else .70
func pickup() -> Transform3D:
	return Transform3D(RIGHT_ANGLE if thumb_load() else Basis.IDENTITY,PICK+Vector3.UP*(1.18 if thumb_load() else 1.15))

func capture() -> Dictionary:
	var saved := super.capture()
	if transferring():
		saved.rigging = rigging
		saved.seat = seat
		if rigging==LOADED:saved.landed = [landed.x,landed.y,landed.z]
	return saved

static func valid_transfer(state: Dictionary, last: int) -> bool:
	var prior := state.duplicate()
	prior.job = state.job.duplicate()
	var s: Dictionary = prior.job
	if s.has("rigging"):
		if not s.rigging is float or s.rigging not in [0.0,1.0,2.0,3.0]:return false
		if s.step not in ([51.0] if s.oil=="arm_grip" else [0.0,53.0,106.0,159.0]):return false
		if s.held and s.rigging!=FREE:return false
		if not s.get("seat") is float or not is_finite(s.seat) or s.seat<0 or s.seat>=1:return false
		if s.rigging!=LOADED and s.seat!=0:return false
		if s.rigging==LOADED:
			var v = s.get("landed")
			if not v is Array or v.size()!=3:return false
			for a in v:
				if not a is float or not is_finite(a):return false
			if absf(v[0]-BAY.x)>.065 or absf(v[1]-BAY.z)>.065 or absf(v[2])>.065:return false
			s.erase("landed")
		s.erase("seat")
		s.erase("rigging")
	return oil_valid(prior,last)

func restore(data: Dictionary) -> void:
	landed = vec(data.get("landed",[0,0,0]))
	seat = data.get("seat",0.0)
	rigging = int(data.get("rigging",WAITING))
	super.restore(data)

func hook_target() -> Vector3:
	return BAY+Vector3.UP*((.98 if thumb_load() else 1.34)+depth())

func aligned(pose: Transform3D) -> bool:
	var diff := pose*Vector3(0,0,-hoist.data.reach)-hook_target()
	return absf(diff.x)<.065 and absf(diff.z)<.065 and absf(pose.basis.get_euler().y)<.065

func carry_height() -> float:return 2.40 if thumb_load() else 2.63

func load_at(pose: Transform3D, rise := 0.0) -> Transform3D:
	var height: float = hoist.height+rise
	var at := pose.translated_local(Vector3(0,height-depth(),-hoist.data.reach))
	# The swivel turns the long axis across the hoist only after lift-off.
	# Finish before the lowest hook position on the receiving side.
	if not thumb_load():
		at.basis *= Basis(Vector3.UP,-PI/2*(1-smoothstep(1.86,2.03,height)))
	return at

func pulling() -> bool:
	return rigging==SLUNG and aligned(hoist.global_transform) and hoist.height>=carry_height() and bench.state.away<2.3

func rolling() -> bool:
	return transferring() and (pulling() or (rigging==FREE and bench.state.away>0))

func clear_hook() -> bool:
	return hoist.hook().z>BAY.z+.85 or hoist.hook().x<22.5

func drop_room() -> float:
	if aligned(hoist.global_transform) and bench.state.away==2.3:return hoist.height-hook_target().y
	if bench.state.away>0:return hoist.height-carry_height()
	return hoist.height-(pickup().origin.y+depth())

func lower_error() -> String:
	if not aligned(hoist.global_transform):return "Align the hook"
	return "" if bench.state.away==2.3 else "Pull the bench"

func hoist_error(action: String) -> String:
	if action=="push":
		if bench.state.away>0:return "Unhook the strap"
		if hoist.height<carry_height():return "Raise the hook"
	if action=="lower" and aligned(hoist.global_transform):return lower_error()
	return ""

func transfer_error() -> String:
	if rigging==WAITING:
		if hoist.load_uid!="":return "Hook occupied"
		var diff: Vector3 = hoist.hook()-pickup().origin
		if Vector2(diff.x,diff.z).length()>.06 or absf(hoist.global_rotation.y-PI/2)>.06:return "Align the hook"
		if diff.y>depth()+.01:return "Lower the hook"
		if diff.y<depth()-.07:return "Raise the hook"
	if rigging==SLUNG:
		var reason := lower_error()
		if reason!="":return reason
		if drop_room()>.002:return "Lower the hook"
	if rigging==LOADED:
		if not clear_hook():return "Back the hoist away"
		var feet: Vector3 = mast.game.player.global_position
		var limit := 3.11 if thumb_load() else 2.78
		if feet.x>24.15 and feet.z<limit and feet.z>1.12:return "Step back"
	return ""

func add_load_hulls(hulls: Array, pose: Transform3D, rise: float) -> void:
	if not attached():return
	var at := load_at(pose,rise)
	var size := Vector3(.43,.655,1.11) if thumb_load() else Vector3(1.39,.273,.46)
	hulls.append([size,at,at])
	# Include the full webbing up to the hook even where it tapers.
	var low := .009 if thumb_load() else -.14
	var span := Vector3(.45,depth()-low+.008,.05) if thumb_load() else Vector3(.05,depth()-low+.008,.29)
	var centre := at.translated_local(Vector3.UP*(depth()+low)*.5)
	hulls.append([span,centre,centre])

# Slide under the side arm before indexing to the selected row. The thumb
# comes up between the pilots before the lifting head closes over it.
func slide_pose(u: float) -> Transform3D:
	var start := hook_target()-Vector3.UP*depth()
	var end := receive.origin+Vector3.BACK*2.3
	var p := start
	p.x = lerpf(landed.x,end.x,smoothstep(.07,.55,u))
	p.z = lerpf(landed.y,1.96,smoothstep(0,.07,u))
	p.y = lerpf(start.y,end.y,smoothstep(.55,.71,u))
	if thumb_load():
		p.z = lerpf(p.z,end.z,smoothstep(.61,.76,u))
	else:p.z = lerpf(p.z,end.z,smoothstep(.71,.9,u))
	return Transform3D(Basis(Vector3.UP,landed.z*(1-smoothstep(0,.07,u))),p)

func position_slide(at: Transform3D, lower: float) -> void:
	var top := at.origin-Vector3.UP*((.3275 if thumb_load() else .1365)+lower)
	saddle.global_transform = Transform3D(at.basis,top)
	# The 70 mm rail bears on the bench deck at 365 mm.
	var root := Vector3(23.2,.400,top.z)
	var foot := Vector3(top.x,root.y,top.z)
	rail.global_transform = Transform3D(Basis.from_scale(Vector3(foot.x-root.x,1,1)),(foot+root)*.5)
	stem.global_transform = Transform3D(Basis.from_scale(Vector3(1,maxf(.01,top.y-.07-root.y),1)),foot)

func pose_load() -> void:
	if lift_frames.is_empty():return
	var at := load_at(hoist.global_transform) if attached() else pickup()
	if rigging==LOADED:
		at = slide_pose(seat)
		if thumb_load():
			bench.state.open = 1-smoothstep(.91,1,seat)
			bench.state.head = lerpf(.45,-.626,smoothstep(.76,.91,seat))
			bench._pose()
	elif rigging==FREE:at = receive.translated(Vector3.BACK*bench.state.away)
	for piece in lift_frames:piece.node.global_transform = at*piece.pose
	slide_handle.global_position = Vector3(24.29,1.46,.44+bench.state.away)
	slide_handle.rotation.y = -.14*seat
	var out: bool = bench.state.away>1.9 and rigging!=FREE
	for part in [saddle,rail,stem,slide_handle]:part.visible = out
	if rigging==LOADED:position_slide(at,.085*smoothstep(.94,1,seat))
	elif out:
		var p := hook_target()-Vector3.UP*depth()
		p.x = lerpf(23.6,p.x,smoothstep(1.9,2.3,bench.state.away))
		p.z += bench.state.away-2.3
		position_slide(Transform3D(Basis.IDENTITY,p),0)
	if not strap.visible:return
	var across := Vector3.BACK if thumb_load() else Vector3.RIGHT
	var width := .22 if thumb_load() else .14
	var high := .334 if thumb_load() else .14
	var low := .009 if thumb_load() else -.14
	var way := PackedVector3Array()
	for corner in [Vector2(0,depth()),Vector2(-width,high),Vector2(-width,low),Vector2(width,low),Vector2(width,high),Vector2(0,depth())]:
		way.append(at*(across.cross(Vector3.UP)*corner.x+Vector3.UP*corner.y))
	if attached():
		way[0] = hoist.hook()
		way[5] = hoist.hook()
	strap.lay(0,way,at.basis*across)

func refresh() -> void:
	if not transferring():
		rigging = WAITING
		seat = 0.0
	lift_frames.clear()
	lit_control = null
	super.refresh()
	strap.visible = transferring() and rigging in [WAITING,SLUNG]
	for part in [saddle,rail,stem,slide_handle]:part.hide()
	if not transferring() or (rigging==FREE and bench.state.away==0):return
	var kit: Array = rows.slice(0,93) if thumb_load() else fingers[current().side].slice(0,105)
	var box: AABB = kit[0].mesh.global_transform*kit[0].mesh.get_aabb()
	for r in kit:box = box.merge(r.mesh.global_transform*r.mesh.get_aabb())
	receive = Transform3D(Basis.IDENTITY,box.get_center())
	for r in kit:lift_frames.append({"node":r.mesh,"pose":receive.affine_inverse()*r.mesh.global_transform})
	pose_load()
	if rigging==SLUNG:
		var copies := []
		for piece in lift_frames:copies.append({"node":piece.node,"pose":Transform3D(Basis.IDENTITY,hook_target()-Vector3.UP*depth())*piece.pose})
		guide.goal.show_parts(copies,book()+str(step)+"sling")
	update_control()

func update_control() -> void:
	var active: Node = strap
	if rolling():active = bench.model.parts.Bail
	elif rigging==LOADED:active = slide_handle if clear_hook() else hoist.parts.Bar
	elif rigging==SLUNG:
		if bench.state.away==2.3:active = hoist.parts.Knob if drop_room()>.002 else strap
		elif hoist.height<carry_height():active = hoist.parts.Handle
		else:active = hoist.parts.Bar
	elif rigging==WAITING:
		match transfer_error():
			"Align the hook":active = hoist.parts.Bar
			"Lower the hook":active = hoist.parts.Knob
			"Raise the hook":active = hoist.parts.Handle
	if active==lit_control:return
	for node in guide.lit:node.material_overlay = null
	guide.lit.clear()
	lit_control = active
	guide.active = active
	guide._colour(active)
	if active==strap:guide._colour(current().mesh)

func physics() -> void:
	super.physics()
	if not transferring():return
	if rigging==FREE and bench.state.away==0:
		if not lift_frames.is_empty():refresh()
		return
	if lift_frames.is_empty():refresh()
	if not attached():pose_load()
	update_control()

func point(marker: Node) -> void:
	if rolling():
		marker.mark(bench.entry_for("bar").point)
		return
	if not transferring() or rigging==FREE:
		super(marker)
		return
	if lit_control==hoist.parts.Bar:
		var goal := pickup().origin if rigging==WAITING else hook_target()
		if rigging==LOADED:goal += Vector3.BACK*1.0
		if hoist.gripped:
			var axle: Vector3 = hoist.to_global(Vector3(0,0,hoist.AXLE))
			if rigging==SLUNG:
				if axle.x<23.79:goal = Vector3(23.87,.04,PICK.z)
				elif axle.x<24.31:goal = Vector3(24.38,.04,2.48)
				elif axle.x<25.03:goal = Vector3(BAY.x,.04,5.4)
			elif rigging==WAITING:
				if axle.x>24.44:goal = Vector3(24.38,.04,2.48)
				elif axle.z>2.12:goal = Vector3(23.87,.04,PICK.z)
			marker.mark(goal)
			return
		marker.mark(hoist.to_global(hoist.BAR))
	elif lit_control==hoist.parts.Handle:marker.mark(lit_control.to_global(Vector3.UP*.47))
	elif lit_control==hoist.parts.Knob:marker.mark(lit_control.global_position)
	else:
		var p: Vector3 = entry().point
		marker.mark(p)
		if rigging==LOADED and transfer_error()=="":
			var d := direction_for_seat()
			var eye: Basis = mast.game.camera.global_basis
			var along := eye.x*d.x-eye.y*d.y
			var way := Basis(along,eye.z,along.cross(eye.z))
			var arrows := []
			for i in [1,2,3]:arrows.append({"node":guide.head,"pose":Transform3D(way,p+along*i*.075+eye.z*.08)})
			guide.arrows.show_parts(arrows,book())

func controls() -> Array[Dictionary]:
	if rolling():return []
	return super.controls()

func entry() -> Dictionary:
	if rolling():return bench.entry_for("bar")
	if not transferring() or rigging==FREE:return super.entry()
	var point: Vector3 = hoist.hook() if attached() else pickup().origin+Vector3.UP*(depth()-.035)
	var extra := {"point":point,"verb":["Hook on","Unhook","Slide"][rigging],
		"outline":true,"allowed":[bench.body,hoist.body],"allow_body_hit":true}
	if rigging==LOADED:
		extra.point = slide_handle.global_position
		extra.merge({"input":"spin","drag_target":self})
		return mast.control_entry(slide_handle,"fit",label(),.14,extra)
	return mast.control_entry(current().mesh,"fit",label(),.14,extra)

func _seat_hold(down: bool, _delta: float) -> void:
	dragging = down and rigging==LOADED

func direction_for_seat() -> Vector2:return Vector2.LEFT

func drag(action_id: String, mouse: Vector2, reset := false) -> void:
	if rigging!=LOADED:
		super(action_id,mouse,reset)
		return
	if reset or not dragging or transfer_error()!="":return
	if begin_tick():tick_start = seat
	seat = clampf(seat+mouse.dot(direction_for_seat())/370,seat,minf(1,tick_start+MAX_TRAVEL))
	if seat==1:
		seat = 0
		rigging = FREE
		dragging = false
		refresh()
	else:pose_load()

func take() -> void:
	if transferring() and rigging!=FREE:
		if rigging==LOADED:return
		if attached():
			var p: Vector3 = hoist.hook()
			landed = Vector3(p.x,p.z,hoist.global_rotation.y)
		rigging += 1
		refresh()
	else:super.take()
