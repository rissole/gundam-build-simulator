extends "res://scripts/arm_digits.gd"

const END = 86
const VIEW_FEET := Vector3(25.48,0,-.27)
const VIEW_TARGET := Vector3(23.29,1.22,-1.29)
const RUN = 1.0264
var glove: MeshInstance3D
var rods := []
var wheel: MeshInstance3D
var rest: Transform3D
var wear := 0.0
var original_loom: Mesh
var look_start: Vector2
var view := 0.0
var goal_phase := -1
var wind := 0
var release := 0
var return_bench := 0
var close := 0
var transfer := 0
var guides := 0

func book() -> String:return "arm_grip"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	parts("thumb-and-first-grip.json")
	kits()
	glove = mast.rig.gloves.R.hand
	rest = glove.global_transform
	original_loom = mast.rig.gloves.R.loom.mesh
	Hold.set_hold_handler(glove,wear_glove)
	for i in [0,4,8]:
		run_of(i,"Press",3)
		run_of(i+3,"Turn")
	for i in [12,18,24]:
		run_of(i,"Slide",3)
		run_of(i+3,"Snap",3)
		action("thumb.2",i+4,"Spin")
	run_of(30,"Slide",2)
	run_of(32,"Press",2)
	run_of(34,"Slide",2)
	screws(36,2)
	run_of(38,"Press")
	run_of(39,"Slide",2)
	run_of(41,"Press",2)
	screws(43,12)
	run_of(55,"Mesh")
	for i in [56,58]:
		run_of(i,"Slide")
		run_of(i+1,"Press")
	screws(60,4)
	run_of(65,"Press")
	run_of(64,"Fit")
	screws(66,2)
	run_of(68,"Press")
	run_of(69,"Snap")
	for i in [70,72]:run_of(i,"Pin",2)
	run_of(74,"Pull")
	wind = ops.size()
	action("thumb.8",16,"Sweep")
	action("thumb.8",16,"Return")
	for i in [75,79,84,87,90]:
		run_of(i,"Fit")
		screws(i+1,2)
		if i==75:run_of(78,"Press")
		if i==79:run_of(82,"Press",2)
	transfer = ops.size()
	action("thumb.10",56,"Lift")
	action("thumb.10",132+96,"Open")
	action("thumb.10",56,"Push")
	action("thumb.10",56,"Lower")
	run_of(93,"Plug")
	screws(96,2)
	action("thumb.10",56,"Release")
	action("palm.13",56,"Raise")
	action("palm.13",56,"Pull")
	action("palm.13",56,"Turn")
	# The pair belongs to the flange kit, but its holes are occupied until return.
	screws(94,2)
	ops.back().cue = "palm.13"
	for i in range(98,103):
		run_of(i,"Plug")
		rows[i].offset = Vector3.RIGHT*.12
	action("palm.15",56,"Pull")
	close = ops.size()
	action("palm.15",56,"Close")
	action("palm.15",56,"Open")
	for i in [103,108,112,116]:
		if i==116:
			return_bench = ops.size()
			action("palm.17",56,"Push")
		run_of(i,"Clamp" if i==116 else "Slide")
		run_of(i+1,"Torque",4 if i==103 else 6 if i==116 else 3)
	guides = ops.size()
	run_of(123,"Snap",4)
	run_of(127,"Wind")
	var tool_wheel := Shape.new()
	var ring := []
	for i in 25:
		var spoke := Vector3.UP.rotated(Vector3.RIGHT,i*TAU/24)*.105
		ring.append(spoke)
		if i%8==0:tool_wheel.rod(Vector3.ZERO,spoke,.007,"steel")
	tool_wheel.tube(ring,.012,"ochre")
	tool_wheel.rod(Vector3.LEFT*.075,Vector3.ZERO,.018,"steel")
	wheel = tool_wheel.commit(self,"PlateWheel")
	for i in range(128,132):
		run_of(i,"Thread")
		var rod := Shape.new()
		rod.rod(Vector3.ZERO,Vector3.RIGHT*.50,.0055,"steel")
		rods.append(rod.commit(self,"BackGuide"))
	release = ops.size()
	action("clearHand",127,"Pull")
	assert(ops.size()==END)

func transferring() -> bool:return step==transfer

func on_bar() -> bool:return step in [close-1,return_bench,release]

func at_view() -> bool:
	var feet: Vector3 = mast.game.player.global_position
	return Vector2(feet.x-VIEW_FEET.x,feet.z-VIEW_FEET.z).length()<.14

func on_glove() -> bool:return step in [close,close+1]

func seated(r: Dictionary) -> Transform3D:
	if r.has("side"):return links(r.side,Vector3.ZERO)[r.link]
	if r.index>=93:return dock
	if step<transfer:
		var b := RIGHT_ANGLE*dock.basis
		return Transform3D(b,pickup().origin-b*Vector3(-.015,-6.425,-.5725))
	return dock.translated(Vector3(0,lerpf(-.626,.35,progress(transfer))-.35*progress(transfer+3),RUN*(1-progress(transfer+2))))

func landing(r: Dictionary) -> Transform3D:
	if step==transfer:return dock.translated(Vector3(0,.35,RUN))
	if step==transfer+2:return dock.translated(Vector3.UP*.35)
	if step==transfer+3:return dock
	return seated(r)

func stock(r: Dictionary) -> Transform3D:
	if r.index==108:return motion(r,0)
	if r.index in [103,112,116,127]:return dock.translated_local(r.offset)
	return super.stock(r)

func head_control() -> String:
	match step-transfer:
		6,9:return "shoes"
		7:return "up"
		8:return "bridge"
	return ""

func refresh() -> void:
	super.refresh()
	if head_control()!="":
		for node in guide.lit:node.material_overlay = null
		guide.lit.clear()
		guide.active = bench.entry_for(head_control()).node
		guide._colour(guide.active)
		guide.goal.clear()
		if held:
			var h: Dictionary = bench.entry_for(head_control())
			guide.goal.show_node(h.node,verb(),h.node.global_transform)
	if on_bar() or on_glove():
		for node in guide.lit:node.material_overlay = null
		guide.lit.clear()
		guide.active = bench.model.parts.Bail if on_bar() else glove
		guide.goal.clear()
		guide._colour(guide.active)
		goal_phase = -1
		if on_bar():
			var target: Transform3D = bench._at(0.0 if step==return_bench else 2.3)
			guide.goal.show_node(bench.model,"bench"+str(step),target*bench.model.transform)

func entry() -> Dictionary:
	if on_bar():return bench.entry_for("bar")
	var e := super.entry()
	if head_control()!="":
		var h: Dictionary = bench.entry_for(head_control())
		e.point = h.point
		if not held:
			e.node = h.node
			e.input = "pickup"
			e.verb = "Grip"
	if verb()=="Wind":e.point = wheel.global_position
	if transferring() and not held and rigging==FREE:e.verb = "Grip"
	if on_glove():
		e.point = glove.global_position
		e.allowed.append(mast.rig.fixed)
		e.node = glove
		e.verb = "Close" if step==close else "Open"
		e.input = "spin"
		e.drag_target = self
		e.stands = true
	return e

func label() -> String:
	if on_glove():return "Control glove"
	if step==transfer+1:return "Fingers"
	if step in [transfer,transfer+2,transfer+3]:return "Thumb"
	if step in [transfer+6,transfer+9]:return "Thumb shoes"
	if step==transfer+7:return "Lifting head"
	if step==transfer+8:return "Bridge"
	return super.label()

func controls() -> Array[Dictionary]:
	if on_bar():return []
	return super.controls()

func point(marker: Node) -> void:
	if on_bar():marker.mark(bench.entry_for("bar").point)
	elif on_glove() and not at_view():marker.mark(VIEW_FEET+Vector3.UP*.04)
	else:super(marker)

func physics() -> void:
	if wear>0 and not dragging:raise_glove(move_toward(wear,0,get_physics_process_delta_time()/.35))
	if on_bar() and bench.state.away==(0.0 if step==return_bench else 2.3):
		step += 1
		refresh()
	super.physics()

func direction() -> Vector2:
	if step==rows[108].order and stroke>=.9:return Vector2.DOWN
	if on_glove():
		if step==close:return Vector2.DOWN if stroke<.625 else Vector2.RIGHT
		return Vector2.LEFT if stroke<.375 else Vector2.UP
	if step==transfer+7:return Vector2.UP
	if step==transfer+9:return Vector2.LEFT
	if step==transfer+6:return Vector2.RIGHT
	return super.direction()

func stop() -> float:
	if step==rows[108].order and stroke<.9:return .9
	return super.stop()

func path_blocked() -> bool:
	if on_glove():return not at_view()
	if held and verb()=="Thread":
		var r := current()
		var start := dock*Vector3(.44,r.at.y,r.at.z)
		var end := dock*Vector3(1.49,r.at.y,r.at.z)
		var player: Vector3 = mast.game.player.global_position
		player.y = start.y
		return Geometry3D.get_closest_point_to_segment(player,start,end).distance_to(player)<.28
	if verb()=="Wind":
		var box: AABB = (stock(current())*current().box).merge(dock*current().box).grow(.28)
		var player: Vector3 = mast.game.player.global_position
		player.y = box.get_center().y
		return box.has_point(player)
	if not held or step not in [transfer,transfer+1,transfer+2,transfer+3,transfer+7,transfer+8]:return false
	var feet: Vector3 = mast.game.player.global_position
	return feet.x>22.18 and feet.x<24.88 and feet.z> -1.96 and feet.z<.74

func jack_pose() -> void:
	var grip := progress(close)-progress(close+1)
	var sweep := 80*(progress(wind)-progress(wind+1))
	var tip := 0.0
	var fold := 0.0
	if grip>0:
		var thumb := clampf((grip-.625)/.375,0,1)
		var first := minf(1,thumb/.6)
		var last := smoothstep(.6,1,thumb)
		tip = 30*first+44*last
		sweep = 41*first+9*last
		fold = 2.5*last
	var curl := 90*(1-progress(transfer+1))
	for side in 4:
		var order: int = [2,1,3,0][side]
		var u := clampf(minf(1,grip/.625)*1.36-.12*order,0,1)
		var angles := finger_angles(u)+Vector3.RIGHT*curl
		finger_pose(side,links(side,angles))
		for i in 3:
			var joint := glove.find_child("Finger%d_%s"%[order+1,"ABC"[i]],true,false) as Node3D
			joint.rotation.y = deg_to_rad(angles[i] if step>=close else 0.0)
	glove.find_child("Thumb_A",true,false).rotation.y = deg_to_rad(sweep if step>=close else 0.0)
	glove.find_child("Thumb_B",true,false).rotation.y = -deg_to_rad(tip)
	var frames := [seated(rows[0])]
	frames.append(frames.back()*hinge(Vector3(-.04,-6,0),Vector3.FORWARD,sweep))
	frames.append(frames.back()*hinge(Vector3(-.04,-6.24,-.73),Vector3.LEFT,fold))
	frames.append(frames.back()*hinge(Vector3(-.04,-6.70,0),Vector3.BACK,tip))
	for i in 93:
		var r: Dictionary = rows[i]
		if r.order<step:r.mesh.global_transform = frames[r.link]
	if step>rows[74].order:
		flex(rows[74],frames,[[0,Vector3(-.04,-6,-.245)],[1,Vector3(-.04,-6,-.60)],
			[1,Vector3(-.085,-6.055,-.754)],[2,Vector3(-.085,-6.455,-.754)],
			[2,Vector3(-.064,-6.525,-.685)],[3,Vector3(-.064,-6.848,-.685)]])
	if verb()=="Spin" or sweep>0:
		var base: int = current().index-4 if verb()=="Spin" else 12
		var axis: Vector3 = [Vector3.DOWN,Vector3.FORWARD,Vector3.LEFT][(base-12)/6]
		for k in [0,3,4,5]:
			var gear: Dictionary = rows[base+k]
			stock_spin(gear,frames[gear.link],stroke if verb()=="Spin" else sweep*7/90,axis)
	bench.state.front = .68
	bench.state.post = .62
	bench.state.open = progress(transfer+6)-progress(transfer+9)
	bench.state.bridge = RUN*(progress(transfer+2)-progress(transfer+8))
	bench.state.head = .45 if step<transfer else lerpf(-.626,.35,progress(transfer))-.35*progress(transfer+3)+.45*progress(transfer+7)
	if transferring() and rigging in [WAITING,SLUNG]:
		bench.state.open = 1.0
		bench.state.head = .45
	bench._pose()
	wheel.visible = verb()=="Wind"
	if wheel.visible:
		var plate: Dictionary = rows[127]
		wheel.transform = motion(plate,stroke).translated_local(plate.at+Vector3.RIGHT*.092).rotated_local(Vector3.RIGHT,TAU*2*stroke)
	for i in 4:
		var screw: Dictionary = rows[128+i]
		rods[i].visible = step>=guides and progress(screw.order)<.5
		rods[i].transform = dock.translated_local(Vector3(.44+.55*minf(1,2*progress(screw.order)),screw.at.y,screw.at.z))

func motion(r: Dictionary, u: float) -> Transform3D:
	if r.index==108:
		# Cross above the post, then drop square onto its landing face.
		return dock.translated_local(r.offset*(1-minf(1,u/.9))+Vector3.FORWARD*.025*minf(1,(1-u)*10))
	if r.index==127:return dock.translated_local(r.offset*(1-u))
	if r.index>=128 and r.index<132:
		if u<.5:return stock(r)
		u = 2*u-1
	return super.motion(r,u)

func finger_angles(u: float) -> Vector3:
	# Fold the two outer joints before the root to stay inside the bench.
	return Vector3(66*smoothstep(.51,1,u),88*smoothstep(0,.51,u),84*smoothstep(0,.51,u))

func raise_glove(u: float) -> void:
	wear = u
	var t := smoothstep(0,1,u)
	var eye: Vector3 = mast.game.camera.global_position
	var worn := Transform3D(Basis(Vector3.UP,.18)*Basis(Vector3.RIGHT,-.48)*rest.basis,eye+Vector3(-.37,-.23,-.56))
	glove.global_transform = rest.interpolate_with(worn,t).translated(Vector3.UP*.09*sin(t*PI))
	var fixture: Dictionary = mast.rig.gloves.R
	if u==0:
		fixture.loom.mesh = original_loom
		return
	var a: Vector3 = fixture.post
	var b: Vector3 = mast.rig.to_local(glove.find_child("Loom",true,false).global_position)
	var cable := Shape.new()
	cable.tube([a,a+Vector3(0,-.08,.16),b+Vector3(0,-.18,.08),b],.009,"rubber")
	var mesh := cable.commit(self,"Cord")
	fixture.loom.mesh = mesh.mesh
	mesh.free()

func wear_glove(down: bool, delta: float) -> void:
	if not down or not on_glove() or not at_view():
		dragging = false
		guide.goal.clear()
		goal_phase = -1
		return
	var game: Node = mast.game
	if not dragging:
		look_start = Vector2(game.player.rotation.y,game.camera.rotation.x)
		view = 0
		held = true
		dragging = true
	if wear<1:raise_glove(minf(1,wear+delta/.35))
	view = minf(1,view+delta/.35)
	var toward: Vector3 = VIEW_TARGET-game.camera.global_position
	var t := smoothstep(0,1,view)
	game.player.rotation.y = lerp_angle(look_start.x,atan2(-toward.x,-toward.z),t)
	game.camera.rotation.x = lerpf(look_start.y,atan2(toward.y,Vector2(toward.x,toward.z).length()),t)
	show_grip()

func show_grip() -> void:
	var phase := (0 if stroke<.625 else 1) if step==close else (2 if stroke<.375 else 3)
	if goal_phase==phase:return
	goal_phase = phase
	var copies := []
	if phase in [0,3]:
		for side in 4:
			var frames := links(side,finger_angles(1 if phase==0 else 0))
			for i in [96,99,102]:
				var r: Dictionary = fingers[side][i]
				copies.append({"node":r.mesh,"pose":frames[r.link]})
	else:
		var u := float(phase==1)
		var base := dock*hinge(Vector3(-.04,-6,0),Vector3.FORWARD,50*u)*hinge(Vector3(-.04,-6.24,-.73),Vector3.LEFT,2.5*u)
		copies.append({"node":rows[87].mesh,"pose":base})
		copies.append({"node":rows[84].mesh,"pose":base*hinge(Vector3(-.04,-6.70,0),Vector3.BACK,74*u)})
	guide.goal.show_parts(copies,"grip"+str(phase))

func drag(id: String, mouse: Vector2, reset := false) -> void:
	if not on_glove():
		super.drag(id,mouse,reset)
		return
	if reset or not dragging or wear<1:return
	var limit := .625 if step==close else .375
	var along := mouse.dot(direction())/800
	stroke = limited(stroke+along,0 if stroke<limit else limit,limit if stroke<limit else 1)
	if stroke>=1:
		step += 1
		stroke = 0
		tick_start = -MAX_TRAVEL
		if not on_glove():
			mast.game.desktop_input.release_control()
			drop()
			return
	jack_pose()
	show_grip()
