extends RefCounted
## The leg rig's physical controls, each beside its mechanism (layout
## `rail.controls`): the turnover box at the foot end, the bogie box on the
## table's hip-end edge, a RISE/LOWER box on each bay tower, the transfer stick,
## a lever on each gallery deck, the clamps switch on the bogie and grips on the
## tailstock portal and the headstock column. Builds onto the rail node and fills
## its `buttons`, `labels` and moving control nodes; the rail owns all state.
const EquipmentButton = preload("res://scripts/equipment_button.gd")

static func build(rail) -> void:
	var at: Dictionary=rail.spec.controls
	var game=rail.game
	var turnover=_box(rail,AssemblyRuntime.vec(at.turnover_box),deg_to_rad(float(at.turnover_yaw)),"TURNOVER")
	_key(rail,turnover,"lift+","RAISE",Vector3(-.09,1.15,.15))
	_key(rail,turnover,"lift-","LOWER",Vector3(-.09,.92,.15))
	_key(rail,turnover,"roll+","ROLL 180",Vector3(-.09,1.15,-.25))
	_key(rail,turnover,"roll-","ROLL 0",Vector3(-.09,.92,-.25))
	# A slim post between the strongback's trunnion (lane ± 2.60) and the
	# table edge, so neither hand's beam meets it in travel.
	rail.bogie_box=_box(rail,Vector3.ZERO,deg_to_rad(float(at.bogie_yaw)),"BOGIE",.36)
	_key(rail,rail.bogie_box,"travel+","TO BAY",Vector3(-.09,1.25,0))
	_key(rail,rail.bogie_box,"travel-","TO TABLE",Vector3(-.09,1.05,0))
	_key(rail,rail.bogie_box,"next_leg","NEXT LEG",Vector3(-.09,.8,0))
	var towers: Dictionary=rail.spec.towers
	for lane in ["left","right"]:
		var side: float=-1.0 if lane=="left" else 1.0
		var x: float=float(rail.spec.lanes[lane])+side*(float(towers.x[0])+float(towers.x[1]))/2
		# On the column's face toward the table, facing down the lane.
		var box=_box(rail,Vector3(x,0,float(towers.z[0])-.07),-PI/2,"",.8)
		rail.tower_boxes[lane]=box
		_key(rail,box,"rise+_"+lane,"RISE",Vector3(-.09,1.15,0),true)
		_key(rail,box,"rise-_"+lane,"LOWER",Vector3(-.09,.9,0))
	_lever(rail,AssemblyRuntime.vec(at.lever))
	for side in ["gallery_l","gallery_r"]:_gallery_lever(rail,side)
	var dark=game.material(Color("263a43"),.4)
	rail.clamp_switch=Node3D.new()
	rail.clamp_switch.name="ClampSwitch"
	rail.add_child(rail.clamp_switch)
	game.box(rail.clamp_switch,Vector3(0,.45,0),Vector3(.1,.9,.1),dark)
	var key=EquipmentButton.make(game,rail.clamp_switch,Vector3(-.07,.95,0),"LEG CLAMPS",-PI/2,true)
	rail.buttons.append(rail.control_entry(key,"clamps","clamps",.14))
	# Tailstock grip on the portal's left leg, at hand height: push it toward
	# the leg for IN, pull it back for AWAY or OPEN.
	var legs: Array=rail.spec.tailstock.legs
	var tail_grip=_grip(rail,Vector3(float(rail.spec.station_x)-float(legs[1])-.09,1.1,(float(rail.spec.tailstock.z[0])+float(rail.spec.tailstock.z[1]))/2),Vector3(.10,.10,.5),"tailstock")
	tail_grip.get_parent().name="TailstockGrip"
	var head_grip=_grip(rail,Vector3.ZERO,Vector3(.5,.10,.10),"headstock")
	rail.set_meta("head_grip",head_grip.get_parent())
	head_grip.get_parent().name="HeadstockGrip"

## A control box whose face points along local −X; `yaw` turns the whole box.
static func _box(rail, at: Vector3, yaw: float, title: String, width: float = 1.2) -> Node3D:
	var game=rail.game
	var panel=Node3D.new()
	rail.add_child(panel)
	panel.position=at
	panel.rotation.y=yaw
	game.box(panel,Vector3(0,.7,0),Vector3(.12,1.4,width),game.material(Color("263a43"),.4),true)
	if not title.is_empty():rail.labels.append(game.sign_panel(panel,title,Vector3(-.08,1.62,0),Vector2(width,.26),26,.0015,-PI/2))
	return panel

static func _key(rail, panel: Node3D, action: String, caption: String, at: Vector3, primary: bool = false) -> void:
	var key=EquipmentButton.make(rail.game,panel,at,caption,-PI/2,primary)
	if action.trim_suffix("_left").trim_suffix("_right") in rail.HOLDS:EquipmentButton.set_hold_handler(key,rail._hold.bind(action))
	rail.buttons.append(rail.control_entry(key,action,action,.11))

## A yellow hand grip on its mechanism; hold E and push or pull it.
static func _grip(rail, at: Vector3, size: Vector3, action: String) -> MeshInstance3D:
	var game=rail.game
	var root=Node3D.new();rail.add_child(root);root.position=at
	var grip=game.box(root,Vector3.ZERO,size,game.material(Color("e8b46b"),.3))
	EquipmentButton.set_hold_handler(grip,rail._hold.bind(action))
	rail.buttons.append(rail.control_entry(grip,action,action,.25))
	return grip

## A stick in an open gate. From the sole (+Z view), +X is screen-left:
## PARK, a long gap, BUILD, a short gap, LEFT HIP. No text: the E prompt explains a lock.
static func _lever(rail, at: Vector3) -> void:
	var game=rail.game
	var base=Node3D.new()
	base.name="TransferStick"
	rail.add_child(base)
	base.position=at
	base.rotation.y=deg_to_rad(float(rail.spec.controls.lever_yaw))
	var dark=game.material(Color("263a43"),.4)
	var steel=game.material(Color("8a9aa1"),.6)
	game.box(base,Vector3(0,.08,0),Vector3(1.24,.16,.44),dark,true)
	for side in [-1,1]:
		game.box(base,Vector3(side*.58,.46,0),Vector3(.08,.60,.36),dark,true)
	# A real opening between plate strips; the front edge has three detent
	# pockets. Their positions come from the same data as input and table travel.
	var gate=Node3D.new()
	gate.name="Gate"
	base.add_child(gate)
	gate.position.y=.16+rail.LEVER_GATE_HEIGHT
	game.box(gate,Vector3(0,0,.135),Vector3(1.24,.05,.17),steel,true)
	game.box(gate,Vector3(0,0,-.20),Vector3(1.24,.05,.04),steel,true)
	var edge=-.62
	for notch in rail.notches():
		var end: float=notch.offset-.055
		game.box(gate,Vector3((edge+end)/2,0,rail.LEVER_DETENT_DEPTH),Vector3(end-edge,.05,.13),steel,true)
		edge=notch.offset+.055
	game.box(gate,Vector3((edge+.62)/2,0,rail.LEVER_DETENT_DEPTH),Vector3(.62-edge,.05,.13),steel,true)
	for side in [-1,1]:
		game.box(gate,Vector3(side*.60,0,0),Vector3(.04,.05,.10),steel,true)
	rail.lever_pivot=Node3D.new()
	base.add_child(rail.lever_pivot)
	rail.lever_pivot.position=Vector3(0,.16,0)
	game.box(rail.lever_pivot,Vector3(0,.5,0),Vector3(.06,1.0,.06),steel)
	var knob=game.box(rail.lever_pivot,Vector3(0,1.02,0),Vector3(.14,.14,.14),game.material(Color("e8b46b"),.3))
	EquipmentButton.set_hold_handler(knob,rail._hold.bind("lever"))
	rail.buttons.append(rail.control_entry(knob,"lever","lever",.2))

## A short stick on the deck it moves: back STOW, upright LOW, forward HIGH.
static func _gallery_lever(rail, side: String) -> void:
	var game=rail.game
	var base=Node3D.new();base.name="GalleryLever_"+side;rail.add_child(base)
	var steel=game.material(Color("8a9aa1"),.6)
	game.box(base,Vector3(0,.04,0),Vector3(.24,.08,.5),game.material(Color("263a43"),.4))
	var pivot=Node3D.new();base.add_child(pivot);pivot.position=Vector3(0,.08,0)
	game.box(pivot,Vector3(0,.4,0),Vector3(.05,.8,.05),steel)
	var knob=game.box(pivot,Vector3(0,.82,0),Vector3(.12,.12,.12),game.material(Color("e8b46b"),.3))
	EquipmentButton.set_hold_handler(knob,rail._hold.bind(side))
	rail.buttons.append(rail.control_entry(knob,side,side,.2))
	rail.gallery_levers[side]=pivot

## Moves the controls that ride their mechanism and sets the sticks' angles.
static func sync(rail) -> void:
	var spec: Dictionary=rail.spec
	var at: Dictionary=spec.controls
	if is_instance_valid(rail.lever_pivot):
		var angle: float=rail.lever_angle if rail.drag.get("kind","")=="lever" else (rail._notch_for(rail.table_goal).angle if rail.table_goal>=0 else rail._notch_for(rail.index_x).angle)
		if rail.drag.get("kind","")!="lever":rail.lever_angle=angle
		# Held stick runs along the slot; release seats it in the front pocket.
		rail.lever_pivot.position.z=0.0 if rail.drag.get("kind","")=="lever" else rail.LEVER_DETENT_DEPTH
		rail.lever_pivot.rotation.z=-deg_to_rad(angle)
	if is_instance_valid(rail.bogie_box):
		var offset: Vector3=AssemblyRuntime.vec(at.bogie_box_offset)
		rail.bogie_box.position=Vector3(rail.index_x+offset.x,offset.y,offset.z)
	if is_instance_valid(rail.clamp_switch):
		var c: Vector3=AssemblyRuntime.vec(at.clamp_switch)
		rail.clamp_switch.position=Vector3(rail.index_x+rail.hand()*c.x,c.y,rail.travel_z+c.z)
	var g: Dictionary=spec.galleries
	for side in rail.gallery_levers:
		var pivot: Node3D=rail.gallery_levers[side]
		if not is_instance_valid(pivot):continue
		var value: float=rail.get(side)
		var deck: float=lerpf(g.heights[1],g.heights[2],clampf(value-1,0,1))
		var sign: float=-1.0 if side=="gallery_l" else 1.0
		pivot.get_parent().position=Vector3(rail.index_x+sign*float(g.lever[0]),deck,float(g.lever[2]))
		var angle: float=(value-1)*30.0
		if rail.drag.get("kind","")==side:angle=rail.gallery_angles[side]
		elif rail.gallery_goal.get("side","")==side:angle=(float(rail.gallery_goal.goal)-1)*30.0
		pivot.rotation.x=deg_to_rad(angle)
	var grip=rail.get_meta("head_grip") if rail.has_meta("head_grip") else null
	if grip is Node3D and is_instance_valid(grip):
		var hs: Dictionary=spec.headstock
		var x: float=lerpf(hs.parked_x,spec.station_x,clampf(rail.headstock/.7,0,1))
		grip.position=Vector3(x,1.1,float(hs.track_z[1])-.05)
