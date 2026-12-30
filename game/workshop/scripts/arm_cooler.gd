extends "res://scripts/arm_oil.gd"
## The bundle sits 100 mm towards the wrist until both long ties seat.
## Roll the locked cradle into line before advancing the slide 600 mm.
const END = 48
const RUN = .97
const SLIDE = .6
const FAN = Vector3(.85,-4.44,-.025)
var deck: MeshInstance3D
var slide: MeshInstance3D
var comb: MeshInstance3D
var pads := []
var wheels := []
var rails: MeshInstance3D
var guards := []
var demand := 0.0

func book() -> String:return "arm_cooler"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	read_parts("valve-tray.json")
	for r in rows:r.mesh.global_transform = dock
	rows.clear()
	parts("oil-cooler.json")
	run_of(0,"Lower")
	run_of(1,"Slide")
	action("cooler.2",1,"Check")
	run_of(2,"Wind")
	run_of(3,"Torque",2)
	run_of(5,"Tap",2)
	run_of(7,"Slide")
	run_of(8,"Mesh")
	action("cooler.7",7,"Turn")
	run_of(9,"Press",2)
	run_of(11,"Lay")
	run_of(12,"Slide")
	run_of(13,"Press")
	run_of(14,"Tighten",6)
	arrange([0,5,1,4,2,3])
	run_of(20,"Press")
	run_of(21,"Centre")
	run_of(22,"Torque",3)
	run_of(25,"Press",2)
	run_of(27,"Clamp")
	run_of(28,"Slide",8)
	run_of(36,"Press")
	run_of(37,"Torque",2)
	action("cooler.21",27,"Lift")
	run_of(39,"Tighten",4)
	run_of(43,"Press")
	run_of(44,"Lower")
	run_of(45,"Torque",4)
	run_of(49,"Feed")
	run_of(50,"Wind")
	run_of(51,"Thread")
	run_of(52,"Fit")
	run_of(53,"Tighten",3)
	run_of(56,"Press")
	run_of(57,"Press")
	run_of(58,"Tap")
	run_of(59,"Press")
	run_of(60,"Centre")
	run_of(61,"Torque",3)
	run_of(64,"Press")
	run_of(65,"Wind")
	run_of(66,"Clip",6)
	run_of(72,"Tighten",12)
	action("cooler.37",64,"Spin")
	run_of(84,"Fit")
	run_of(85,"Torque",2)
	run_of(87,"Clip")
	action("cooler.40",0,"Push")
	run_of(88,"Torque",4)
	assert(ops.size()==END)
	var base := Shape.new()
	base.box(Transform3D(Basis.IDENTITY,Vector3(0,.59,0)),Vector3(.58,.096,1.02),"slate")
	for x in [-.226,.226]:
		for z in [-.42,.42]:
			base.rod(Vector3(x,.09,z),Vector3(x,.55,z),.032,"steel")
			wheels.append(Vector3(x,.09,z))
	for x in [-.23,.23]:
		base.rod(Vector3(x,.59,.49),Vector3(x,1.08,.49),.018,"steel")
	base.rod(Vector3(-.23,1.08,.49),Vector3(.23,1.08,.49),.024,"ochre")
	deck = base.commit(self,"CoolerCart")
	for i in wheels.size():
		var wheel := Shape.new()
		wheel.rod(Vector3.LEFT*.04,Vector3.RIGHT*.04,.09,"rubber",24)
		var tyre := wheel.commit(deck,"Tyre")
		tyre.position = wheels[i]
		wheels[i] = tyre
	var cradle_shape := Shape.new()
	for z in [-.355,-.046]:
		cradle_shape.box(Transform3D(Basis.IDENTITY,Vector3(0,.696,z)),Vector3(.59,.112,.058),"slate")
		var pad := Shape.new()
		pad.box(Transform3D(Basis.IDENTITY,Vector3(.039,.051223,z)),Vector3(.022,.102446,.042),"ochre")
		pads.append(pad)
	slide = cradle_shape.commit(self,"SlidingTable")
	for i in pads.size():
		pads[i] = pads[i].commit(slide,"Pad")
		pads[i].position.y = .752
	var ways := Shape.new()
	for z in [-.355,-.046]:
		ways.box(Transform3D(Basis.IDENTITY,Vector3(0,.661,z+.048)),Vector3(.58,.046,.038),"steel")
		for x in [-.22,.22]:
			cradle_shape = Shape.new()
			cradle_shape.box(Transform3D(Basis.IDENTITY,Vector3(x,.694,z+.048)),Vector3(.065,.02,.038),"ochre")
			cradle_shape.commit(slide,"Shoe")
	rails = ways.commit(self,"TelescopingWays")
	for size in [Vector3(.58,1.10,1.03),Vector3(.59,.265,.41),Vector3(.58,.99,.99)]:
		var body := StaticBody3D.new()
		var collider := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = size
		collider.shape = box
		body.add_child(collider)
		add_child(body)
		guards.append(body)
	var teeth := Shape.new()
	for i in 9:
		teeth.box(Transform3D(Basis.IDENTITY,Vector3(.01,1.194,.17+.04*i)),Vector3(.036,.274,.006),"steel")
	teeth.box(Transform3D(Basis.IDENTITY,Vector3(-.053,.999,.33)),Vector3(.034,.072,.4),"ochre")
	for i in 9:
		teeth.rod(Vector3(-.053,1.035,.17+.04*i),Vector3(.01,1.057,.17+.04*i),.003,"steel")
	for z in [.17,.37]:
		teeth.rod(Vector3(-.053,.638,z),Vector3(-.053,.963,z),.013,"slate")
	comb = teeth.commit(self,"HeaderComb")

func supported(r: Dictionary) -> bool:return r.index in [0,44]

func table() -> Transform3D:
	var u := progress(places.Push)
	# Clear the glove, loom and stand before crossing. Square the cart with
	# the sockets again only once the trailing wheel is past the post.
	var approach := Vector3.FORWARD*.43*(smoothstep(0,.10,u)-smoothstep(.48,.58,u))
	var distance := RUN*(1-smoothstep(.10,.48,u))+SLIDE*(1-smoothstep(.58,1,u))
	return dock.translated(approach+Vector3.LEFT*distance)

func seated(r: Dictionary) -> Transform3D:
	if r.index>=88:return dock
	if r.index in range(27,39):return table().translated_local(Vector3.DOWN*.1*(1-progress(places.Lift)))
	return table()

func landing(r: Dictionary) -> Transform3D:
	if verb()=="Push":return dock
	if verb()=="Lift":return table()
	return seated(r)

func label() -> String:
	if verb()=="Push":return "Cooler cart"
	if verb()=="Lift":return "Headers"
	return super.label()

func jack_pose() -> void:
	super.jack_pose()
	# Fold the idle bench jib over the short shelf before the cooler lift.
	mast.build._jog(Vector3(19.60,2.19,-1.80))
	var p := table()*Vector3(.69, -4.19,0)
	p.y = 0
	slide.position = p
	deck.position = p+Vector3.LEFT*SLIDE*smoothstep(.58,1,progress(places.Push))
	comb.visible = step>=rows[27].order and step<=places.Lift
	comb.position = p+Vector3.FORWARD*.1*progress(places.Lift)
	var retract := smoothstep(.80,1,progress(END-1))
	for pad in pads:pad.scale.y = 1-.94*smoothstep(0,.15,retract)
	# The 20 mm floor plate begins at the mast pedestal.
	for wheel in wheels:
		var w: Vector3 = wheel.global_position
		wheel.position.y = .09+.02*smoothstep(21.23,21.30,w.x)*smoothstep(3.52,3.58,-w.z)
	slide.position.x -= SLIDE*smoothstep(.15,1,retract)
	rails.position = deck.position.lerp(slide.position,.5)
	guards[0].position = deck.position+Vector3.UP*.55
	guards[1].position = slide.position+Vector3(0,.75,-.20)
	guards[2].position = p+Vector3(0,1.23,.005)
	guards[2].collision_layer = 1 if step>=places.Push else 0

func spin_about(index: int, pivot: Vector3, angle: float) -> void:
	var turn := Basis(Vector3.RIGHT,angle)
	rows[index].mesh.global_transform = table()*Transform3D(turn,pivot-turn*pivot)

func follow() -> void:
	super.follow()
	if not held:return
	if current().index==37 or current().index==88:
		for i in ops[step].members:rows[i].mesh.global_transform = motion(rows[i],stroke)
	match verb():
		"Check":rows[1].mesh.global_transform = table().translated_local(Vector3.UP*.028*sin(TAU*stroke))
		"Turn":
			for i in [7,8]:spin_about(i,rows[i].at,(1 if i==7 else -1)*TAU*stroke/16)
		"Lift":
			for i in range(27,39):rows[i].mesh.global_transform = seated(rows[i])
		"Spin":
			var angle := TAU*2*(1-pow(1-stroke,2))
			for i in [58,59]+range(64,84):spin_about(i,FAN,angle)
		"Push":
			for i in 88:rows[i].mesh.global_transform = table()

func direction() -> Vector2:
	if verb()=="Check":return Vector2.LEFT if .25<=stroke and stroke<.75 else Vector2.RIGHT
	if verb()=="Push":return Vector2.UP if stroke<.58 else Vector2.RIGHT
	return super.direction()

func stop() -> float:
	if verb()=="Check" and stroke<.75:return .25 if stroke<.25 else .75
	if verb()=="Push" and stroke<.58:return .58
	return super.stop()

func stock(r: Dictionary) -> Transform3D:
	if r.page=="cooler.35":
		var rot := Basis(Vector3.RIGHT,-TAU*r.slot/6.0)
		var box: AABB = Transform3D(rot,Vector3.ZERO)*r.box
		var centre := Vector3(19.17+.09*(r.slot%3),.99+box.size.y*.5,-2.8+.3*floorf(r.slot/3.0))
		return Transform3D(rot,centre-box.get_center())
	return super.stock(r)

func motion(r: Dictionary, u: float) -> Transform3D:
	if r.index in [37,38]:
		# Alternate half turns, starting both threads before torquing.
		var v := stroke*8
		var turns := floorf(v*.5)+clampf(fposmod(v,2)-r.slot,0,1)
		return super.motion(r,turns*.25)
	if r.index>=88:return super.motion(r,clampf(stroke*5-r.slot,0,1))
	if not supported(r):return super.motion(r,u)
	# Lower clear of the pump, then draw the tank feet in from outside.
	var start := stock(r)
	var end := seated(r)
	var pivot: Vector3 = r.box.get_center()
	var a := start*pivot
	var b := end*pivot
	var outer := b+Vector3.LEFT*.32 if r.index==44 else b
	# Pass behind the stock post with the narrow face towards it. Turn
	# only after both ends have cleared the column and the parked block.
	var rot := start.basis.slerp(end.basis,smoothstep(.51,.70,u))
	var p := a.lerp(Vector3(a.x,2.09,a.z),smoothstep(0,.19,u))
	p = p.lerp(Vector3(a.x,2.09,-3.47),smoothstep(.19,.36,u))
	p = p.lerp(Vector3(outer.x,2.09,-3.47),smoothstep(.36,.64,u))
	p = p.lerp(Vector3(outer.x,2.09,outer.z),smoothstep(.64,.70,u))
	p = p.lerp(outer,smoothstep(.70,.87,u)).lerp(b,smoothstep(.87,1,u))
	jog(p)
	return Transform3D(rot,p-rot*pivot)

func path_blocked() -> bool:
	if held and current().index==44:
		var feet: Vector3 = mast.game.player.global_position
		if absf(feet.z+3.286)<.72 and absf(feet.x-20.48)<.46:return true
	if held and verb()=="Push":
		var feet: Vector3 = mast.game.player.global_position
		var initial := stroke
		var blocked := false
		for i in 41:
			stroke = lerpf(initial,.58 if initial<.58 else 1.0,i/40.0)
			var p := table()*Vector3(.69,-4.19,0)
			p.y = 0
			var deck_at := p+Vector3.LEFT*SLIDE*smoothstep(.58,1,stroke)
			for j in 3:
				var centre: Vector3 = [deck_at,p+Vector3.FORWARD*.2,p+Vector3.BACK*.005][j]
				var size: Vector3 = guards[j].get_child(0).shape.size
				var d := (feet-centre).abs()-size*.5
				if Vector2(maxf(0,d.x),maxf(0,d.z)).length()<.285:blocked = true
			if blocked:break
		stroke = initial
		return blocked
	return super.path_blocked()

func entry() -> Dictionary:
	var e := super.entry()
	e.allowed.append_array(guards)
	if verb()=="Push" and not held:
		e.node = deck
		e.point = deck.to_global(Vector3(0,1.08,.49))
	return e

func refresh() -> void:
	demand = stroke
	super.refresh()
	if verb()=="Push" and not held:guide._colour(deck)

func _hold(down: bool, delta: float) -> void:
	super(down,delta)
	if not down:demand = stroke

func drag(id: String, mouse: Vector2, reset := false) -> void:
	if verb() not in ["Turn","Spin"]:
		super(id,mouse,reset)
		return
	if dragging and not reset:demand = clampf(demand+mouse.dot(direction())/185,0,1)

func physics() -> void:
	if dragging and verb() in ["Turn","Spin"]:
		stroke = move_toward(stroke,demand,get_physics_process_delta_time()*(.65 if verb()=="Spin" else 1.35))
		if stroke==1:
			step += 1
			drop()
	super.physics()
