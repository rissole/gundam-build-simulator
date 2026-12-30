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
const DOOR = Vector3(24.65,1.235,.045)
var seat := 0.0
enum { WAITING, SLUNG, LATCHED, FREE }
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

func transferring() -> bool:return false
func thumb_load() -> bool:return book()=="arm_grip"
func attached() -> bool:return rigging in [SLUNG,LATCHED] and transferring()
func mass() -> float:return 138.0 if thumb_load() else 149.0
func depth() -> float:return .47 if thumb_load() else .70
func pickup() -> Transform3D:
	return Transform3D(RIGHT_ANGLE,PICK+Vector3.UP*(1.18 if thumb_load() else 1.15))

func capture() -> Dictionary:
	var saved := super.capture()
	if transferring():
		saved.rigging = rigging
		saved.seat = seat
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
		if s.rigging!=SLUNG and s.seat!=0:return false
		s.erase("seat")
		s.erase("rigging")
	return oil_valid(prior,last)

func restore(data: Dictionary) -> void:
	seat = data.get("seat",0.0)
	rigging = int(data.get("rigging",WAITING))
	super.restore(data)

func hook_target() -> Vector3:
	if thumb_load():return Vector3(receive.origin.x,receive.origin.y+depth(),.066)
	return Vector3(23.91,DOOR.y+depth(),DOOR.z)

func aligned(pose: Transform3D) -> bool:
	var diff := pose*Vector3(0,0,-hoist.data.reach)-hook_target()
	return absf(diff.x)<.065 and absf(diff.z)<.065 and absf(pose.basis.get_euler().y)<.065

func carry_height() -> float:return 1.90 if thumb_load() else 2.63

# Pass the post end first. Turn outside the trigger, go under the side
# arm, line up with the selected row, then draw back onto the four jaws.
func guide_in(u: float) -> Transform3D:
	var p := receive.origin
	if thumb_load():
		return receive.translated(Vector3.BACK*.091*(1-smoothstep(0,.45,u)))
	var turn := Basis(Vector3.UP,lerpf(-PI/2,0.0,smoothstep(0,.25,u)))
	var from := DOOR.lerp(Vector3(DOOR.x,DOOR.y,-.33),smoothstep(.25,.38,u))
	from.x = lerpf(from.x,p.x,smoothstep(.38,.68,u))
	from.y = lerpf(from.y,p.y,smoothstep(.68,.85,u))
	from.z = lerpf(from.z,p.z,smoothstep(.85,1,u))
	return Transform3D(turn,from)

func load_at(pose: Transform3D, rise := 0.0) -> Transform3D:
	if rigging==LATCHED:return receive
	var pos := pose*Vector3(0,hoist.height+rise-depth(),-hoist.data.reach)
	var at := Transform3D(pose.basis,pos)
	if aligned(pose):
		var target := guide_in(seat)
		if seat>0:return target
		var weight := smoothstep(0,.15,pos.y-target.origin.y)
		at.basis = target.basis.slerp(at.basis,weight)
		at.origin.z = lerpf(target.origin.z,pos.z,weight)
		at.origin.x = lerpf(target.origin.x,pos.x,weight)
		at.origin.y = maxf(pos.y,target.origin.y)
	if not thumb_load() and absf(pos.x-hook_target().x)<.10 and absf(pose.basis.get_euler().y)<.10:
		if seat==0:
			var slip := smoothstep(.0,.08,.99-pos.z)
			var turn := smoothstep(.08,.16,.99-pos.z)
			var along := smoothstep(.16,.24,.99-pos.z)
			at.origin.x = lerpf(lerpf(pos.x,24.30,slip),DOOR.x,along)
			at.basis = Basis(Vector3.UP,lerpf(pose.basis.get_euler().y,-PI/2,turn))
	return at

func drop_room() -> float:
	if aligned(hoist.global_transform):return hoist.height-hook_target().y
	return hoist.height-(pickup().origin.y+depth())

func lower_error() -> String:
	return "" if aligned(hoist.global_transform) else "Align the hook"

func hoist_error(action: String) -> String:
	if rigging==LATCHED:return "Unhook the strap"
	if seat>0:return "Seat the load"
	if action=="push" and hoist.height<pickup().origin.y+depth()+.04 and not aligned(hoist.global_transform):return "Raise the hook"
	return ""

func transfer_error() -> String:
	if rigging==WAITING:
		if hoist.load_uid!="":return "Hook occupied"
		var diff: Vector3 = hoist.hook()-pickup().origin
		if Vector2(diff.x,diff.z).length()>.06 or absf(hoist.global_rotation.y-PI/2)>.06:return "Align the hook"
		if diff.y>depth()+.01:return "Lower the hook"
		if diff.y<depth()-.07:return "Raise the hook"
	if rigging==SLUNG:
		if not aligned(hoist.global_transform):return "Align the hook"
		if drop_room()>.002:return "Lower the hook"
	return ""

func add_load_hulls(hulls: Array, pose: Transform3D, rise: float) -> void:
	var at := load_at(pose,rise)
	var size := Vector3(.43,.655,1.11) if thumb_load() else Vector3(1.39,.273,.46)
	# The bench's broad player guard fills the hollow between its posts.
	# Only the approaching hook and its load can enter the receiving lane.
	var hook := pose*Vector3(0,0,-hoist.data.reach)
	var lane := absf(hook.x-hook_target().x)<.10 and absf(pose.basis.get_euler().y)<.10 and hook.z>hook_target().z-.07 and hook.z<1.12
	var load := [size,at,at]
	if lane:
		for hull in hulls:
			if hull[1].origin.z<.55 or (hull[0].z>.9 and hull[0].x<.11):hull.append_array([at,bench.body.get_rid()])
		load.append(bench.body.get_rid())
	if attached():hulls.append(load)

func pose_load() -> void:
	if lift_frames.is_empty():return
	if thumb_load() and rigging==SLUNG:
		bench.state.head = lerpf(.45,-.626,smoothstep(.45,1,seat))
		bench._pose()
	var at := load_at(hoist.global_transform) if attached() else pickup()
	for piece in lift_frames:piece.node.global_transform = at*piece.pose
	var across := Vector3.BACK if thumb_load() else Vector3.RIGHT
	var width := .18 if thumb_load() else .133
	var high := .31 if thumb_load() else .136
	var way := PackedVector3Array()
	for corner in [Vector2(0,depth()),Vector2(-width,high),Vector2(-width,-high),Vector2(width,-high),Vector2(width,high),Vector2(0,depth())]:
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
	strap.visible = transferring() and rigging!=FREE
	if not strap.visible:return
	var kit: Array = rows.slice(0,93) if thumb_load() else fingers[current().side].slice(0,105)
	var box: AABB = kit[0].mesh.global_transform*kit[0].mesh.get_aabb()
	for r in kit:box = box.merge(r.mesh.global_transform*r.mesh.get_aabb())
	receive = Transform3D(Basis.IDENTITY,box.get_center())
	for r in kit:lift_frames.append({"node":r.mesh,"pose":receive.affine_inverse()*r.mesh.global_transform})
	pose_load()
	if rigging==SLUNG:
		var copies := []
		for piece in lift_frames:copies.append({"node":piece.node,"pose":receive*piece.pose})
		guide.goal.show_parts(copies,book()+str(step)+"sling")
	update_control()

func update_control() -> void:
	var active: Node = strap
	if rigging==SLUNG:
		if aligned(hoist.global_transform):active = hoist.parts.Knob if drop_room()>.002 else current().mesh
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
	if transferring() and rigging!=FREE:update_control()

func point(marker: Node) -> void:
	if not transferring() or rigging==FREE:
		super(marker)
		return
	if lit_control==hoist.parts.Bar:
		var goal := pickup().origin if rigging==WAITING else hook_target()
		if hoist.gripped:
			var axle: Vector3 = hoist.to_global(Vector3(0,0,hoist.AXLE))
			if absf(axle.x-hook_target().x)>.09 and hoist.global_rotation.y>.25:goal = Vector3(hook_target().x,.04,PICK.z)
			marker.mark(goal)
			return
		marker.mark(hoist.to_global(hoist.BAR))
	elif lit_control==hoist.parts.Handle:marker.mark(lit_control.to_global(Vector3.UP*.47))
	elif lit_control==hoist.parts.Knob:marker.mark(lit_control.global_position)
	else:
		var p: Vector3 = entry().point
		marker.mark(p)
		if rigging==SLUNG and transfer_error()=="":
			var d := direction_for_seat()
			var eye: Basis = mast.game.camera.global_basis
			var along := eye.x*d.x-eye.y*d.y
			var way := Basis(along,eye.z,along.cross(eye.z))
			var arrows := []
			for i in [1,2,3]:arrows.append({"node":guide.head,"pose":Transform3D(way,p+along*i*.075+eye.z*.08)})
			guide.arrows.show_parts(arrows,book())

func entry() -> Dictionary:
	if not transferring() or rigging==FREE:return super.entry()
	var at := load_at(hoist.global_transform) if attached() else pickup()
	var point := at.origin+Vector3.UP*(depth()-.035)
	if rigging==SLUNG:point = at.origin
	elif rigging==LATCHED:point = hoist.hook()
	var extra := {"point":point,"verb":["Hook on","Seat","Unhook"][rigging],
		"outline":true,"allowed":[bench.body,hoist.body],"allow_body_hit":true}
	if rigging==SLUNG:
		extra.merge({"input":"spin","drag_target":self})
		Hold.set_hold_handler(current().mesh,_seat_hold)
	elif current().mesh.has_meta("hold_handler"):current().mesh.remove_meta("hold_handler")
	return mast.control_entry(current().mesh,"fit",label(),.14,extra)

func _seat_hold(down: bool, _delta: float) -> void:
	dragging = down and rigging==SLUNG

func direction_for_seat() -> Vector2:
	if thumb_load():return Vector2.UP
	if seat<.25:return Vector2.RIGHT
	if seat<.38:return Vector2.UP
	if seat<.68:return Vector2.LEFT
	if seat<.85:return Vector2.UP if receive.origin.y>DOOR.y else Vector2.DOWN
	return Vector2.DOWN

func drag(action_id: String, mouse: Vector2, reset := false) -> void:
	if not attached():
		super(action_id,mouse,reset)
		return
	if reset or not dragging or transfer_error()!="":return
	if begin_tick():tick_start = seat
	var stop_at := 1.0
	if not thumb_load():
		for edge in [.25,.38,.68,.85]:
			if seat<edge:
				stop_at = edge
				break
	seat = clampf(seat+mouse.dot(direction_for_seat())/370,seat,minf(stop_at,tick_start+MAX_TRAVEL))
	if seat==1:
		seat = 0
		rigging = LATCHED
		dragging = false
		refresh()
	else:pose_load()

func take() -> void:
	if transferring() and rigging!=FREE:
		if rigging==SLUNG:return
		rigging += 1
		refresh()
	else:super.take()
