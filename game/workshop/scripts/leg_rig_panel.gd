extends RefCounted
## The leg rig's physical controls, each beside its mechanism (layout
## `rail.controls`). Builds onto the rail node and fills its `buttons`,
## `labels`, `lamps`, `lever_pivot` and `clamp_switch`; the rail owns all state.
const EquipmentButton = preload("res://scripts/equipment_button.gd")

static func build(rail) -> void:
	var at: Dictionary=rail.spec.controls
	var bogie=_box(rail,AssemblyRuntime.vec(at.bogie_box),0.0,"BOGIE · LEG LIFT","bogie")
	_key(rail,bogie,"travel-","TO TABLE",Vector3(-.09,1.2,.12))
	_key(rail,bogie,"travel+","TO BAY",Vector3(-.09,1.2,.42))
	_key(rail,bogie,"rise+","RISE",Vector3(-.09,.95,.27))
	_key(rail,bogie,"rise-","LOWER",Vector3(-.09,.72,.27))
	_key(rail,bogie,"next_leg","NEXT LEG",Vector3(-.09,.45,.27))
	var turnover=_box(rail,AssemblyRuntime.vec(at.turnover_box),PI,"TURNOVER","turnover")
	_key(rail,turnover,"lift+","RAISE",Vector3(-.09,1.15,.15))
	_key(rail,turnover,"lift-","LOWER",Vector3(-.09,.92,.15))
	_key(rail,turnover,"roll+","ROLL ↻",Vector3(-.09,1.15,.45))
	_key(rail,turnover,"roll-","ROLL ↺",Vector3(-.09,.92,.45))
	_lever(rail,AssemblyRuntime.vec(at.lever))
	rail.clamp_switch=Node3D.new()
	rail.add_child(rail.clamp_switch)
	var game=rail.game
	var dark=game.material(Color("263a43"),.4)
	game.box(rail.clamp_switch,Vector3(0,.45,0),Vector3(.1,.9,.1),dark)
	var key=EquipmentButton.make(game,rail.clamp_switch,Vector3(-.07,.95,0),"LEG CLAMPS",-PI/2,true)
	rail.buttons.append(rail.control_entry(key,"clamps","clamps",.14))
	for side in [-1,1]:
		var piece: Dictionary=rail.layout.cradle.pieces["BolsterPad_"+str(side)]
		EquipmentButton.set_hold_handler(piece.visual,rail._hold.bind("support"))
		# The pad and its link are the control's own solids: a sightline that
		# reaches either sees the foot support.
		var own: Array=[piece.body,rail.layout.cradle.pieces["BolsterLink_"+str(side)].body]
		rail.buttons.append(rail.control_entry(piece.visual,"support","support",.3,{"side":side,"allowed":own,"allow_body_hit":true}))

## A control box whose face points along local −X; `yaw` turns the whole box.
static func _box(rail, at: Vector3, yaw: float, title: String, id: String) -> Node3D:
	var game=rail.game
	var panel=Node3D.new()
	rail.add_child(panel)
	panel.position=at
	panel.rotation.y=yaw
	game.box(panel,Vector3(0,.7,0),Vector3(.12,1.4,1.2),game.material(Color("263a43"),.4),true)
	rail.labels.append(game.sign_panel(panel,title,Vector3(-.08,1.62,0),Vector2(1.2,.26),26,.0015,-PI/2))
	rail.lamps[id]=[]
	for row in range(10):
		var lamp=Label3D.new()
		panel.add_child(lamp)
		lamp.position=Vector3(-.08,1.28-row*.085,-.55)
		lamp.rotation.y=-PI/2
		lamp.font_size=20
		lamp.pixel_size=.0013
		lamp.outline_size=0
		lamp.horizontal_alignment=HORIZONTAL_ALIGNMENT_LEFT
		rail.lamps[id].append(lamp)
	return panel

static func _key(rail, panel: Node3D, action: String, caption: String, at: Vector3) -> void:
	var key=EquipmentButton.make(rail.game,panel,at,caption,-PI/2,action=="rise+")
	if action in rail.HOLDS:EquipmentButton.set_hold_handler(key,rail._hold.bind(action))
	rail.buttons.append(rail.control_entry(key,action,action,.11))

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
