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
			base.rod(Vector3(x-.04,.09,z),Vector3(x+.04,.09,z),.09,"rubber")
	for x in [-.23,.23]:
		base.rod(Vector3(x,.59,.49),Vector3(x,1.08,.49),.018,"steel")
	base.rod(Vector3(-.23,1.08,.49),Vector3(.23,1.08,.49),.024,"ochre")
	deck = base.commit(self,"CoolerCart")
	var cradle_shape := Shape.new()
	for z in [-.355,-.046]:
		cradle_shape.box(Transform3D(Basis.IDENTITY,Vector3(0,.696,z)),Vector3(.59,.112,.058),"slate")
		cradle_shape.box(Transform3D(Basis.IDENTITY,Vector3(.039,.803223,z)),Vector3(.022,.102446,.042),"ochre")
	slide = cradle_shape.commit(self,"SlidingTable")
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
	# Sidestep the mast pedestal before crossing. Square the cart with
	# the sockets again only once the trailing wheel is past the post.
	var approach := Vector3.FORWARD*.21*(smoothstep(0,.10,u)-smoothstep(.48,.58,u))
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
	var p := table()*Vector3(.69, -4.19,0)
	p.y = 0
	slide.position = p
	deck.position = p+Vector3.LEFT*SLIDE*smoothstep(.58,1,progress(places.Push))
	comb.visible = step>=rows[27].order and step<=places.Lift
	comb.position = p+Vector3.FORWARD*.1*progress(places.Lift)
	if step==END:
		slide.position.x -= SLIDE
		slide.position.y -= .015

func spin_about(index: int, pivot: Vector3, angle: float) -> void:
	var turn := Basis(Vector3.RIGHT,angle)
	rows[index].mesh.global_transform = table()*Transform3D(turn,pivot-turn*pivot)

func follow() -> void:
	super.follow()
	if not held:return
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
	if r.index!=44:return super.motion(r,u)
	# Lower clear of the pump, then draw the tank feet in from outside.
	var start := stock(r)
	var end := seated(r)
	var pivot: Vector3 = r.box.get_center()
	var a := start*pivot
	var b := end*pivot
	var outer := b+Vector3.LEFT*.32
	var rot := start.basis.slerp(end.basis,smoothstep(.19,.54,u))
	var p := a.lerp(Vector3(a.x,2.18,a.z),smoothstep(0,.19,u))
	p = p.lerp(Vector3(outer.x,2.18,outer.z),smoothstep(.19,.54,u))
	p = p.lerp(outer,smoothstep(.54,.78,u)).lerp(b,smoothstep(.78,1,u))
	jog(p)
	return Transform3D(rot,p-rot*pivot)

func path_blocked() -> bool:
	if held and current().index==44:
		var feet: Vector3 = mast.game.player.global_position
		if absf(feet.z+3.286)<.72 and absf(feet.x-20.48)<.46:return true
	return super.path_blocked()

func entry() -> Dictionary:
	var e := super.entry()
	if verb()=="Push" and not held:
		e.node = deck
		e.point = deck.to_global(Vector3(0,1.08,.49))
	return e

func refresh() -> void:
	super.refresh()
	if verb()=="Push" and not held:guide._colour(deck)
