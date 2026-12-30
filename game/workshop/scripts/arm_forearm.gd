extends Node3D
## The isolated machine sequence. Each stop is a witness for the next
## interlock. The stage supplies the manual's hardware at those stops.
const Kit = preload("res://scripts/rig_kit.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const ORDER = ["raise","in","pump","catch_top","screw_top","press_top","catch_low","screw_low","press_low",
	"draw","close_R","close_L","release","bend","level","out","straight",
	"pin_R","open_R","pin_L","open_L","home","done"]
const TOP = Vector3(0,1.75,-.20)
const RUN = .353553390593
const TRIAL = RUN-.286788218176
const DIAG = .042426407
const STOP = -.446447
const HOME = {"step":"raise","progress":0.0}
var mast: Node
var cart: Node
var step := "raise"
var progress := 0.0
var held := ""
var initial := 0.0
var feet := Vector3.ZERO
var start := Vector3.ZERO
var reason := ""
var fixed := Node3D.new()
var frame := Node3D.new()
var links := Node3D.new()
var mounts := []
var caps := []
var holds := {}
var table: Node3D
var screw: Node3D
var screw_rest: Transform3D
var paths := {}
var catcher: Node3D
var valve: Node3D
var guard := AnimatableBody3D.new()
var frame_boxes := []
var handles := {}
var lights := {}
var hand := RigControls.new()
var rods := []
var shoe_boxes := []
var sinking := false

func capture() -> Dictionary:
	return {"step":step,"progress":minf(.999999999,roundf(progress*1e9)/1e9)}

static func valid(state: Dictionary, end: float) -> bool:
	var data = state.trip
	if not data is Dictionary or data.size()!=2 or not data.has_all(HOME.keys()):return false
	if not data.step is String or not data.step in ORDER:return false
	if not data.progress is float or not is_finite(data.progress) or data.progress<0 or data.progress>=1:return false
	if data.step in ["raise","in","out","done"] and data.progress!=0:return false
	if data.step=="raise":return state.height>=3 and state.height<=4.5 and state.travel==0
	if state.height!=4.5:return false
	if data.step in ["in","out"]:return true
	return state.travel==(end if ORDER.find(data.step)<ORDER.find("out") else 0.0)

func restore(data: Dictionary) -> void:
	step = data.step
	progress = data.progress
	held = ""
	reason = ""
	sinking = false
	if not active():
		table.position = Vector3.ZERO
		cart.bar.rotation.x = 0
		valve.position.x = .436
		screw.global_transform = screw_rest
		screw.find_child("Nut_Plate",true,false).position.x = 1.2
		catcher.find_child("Draw_Rod",true,false).position.x = 0
		for key in ["V_Post","Heel_Front","Heel_Rear"]:
			mast.guide.find_child(key,true,false).rotation.x = 0
		mast.guide.find_child("Heel_Pad",true,false).position = Vector3(0,.7848,-1.8108)
		for pair in rods:
			for i in 2:pair[i].rotation.x = 0
		_hold_pose(0,PI/4)

func assembled() -> bool:return mast.job!=null and (mast.BENCHES.has(mast.job.book()) or mast.job.book() in ["arm_joint","arm_rams","arm_lines","arm_shells"])
func powered() -> bool:return assembled() and (mast.BENCHES.has(mast.job.book()) or mast.job.book() in ["arm_lines","arm_shells"])
func hand_trial() -> bool:return assembled() and mast.job.book()=="arm_rams" and mast.job.step==mast.job.LAST
func active() -> bool:return mast!=null and (mast.swap==5 or assembled())
func after(id: String) -> bool:return ORDER.find(step)>ORDER.find(id)
func amount(id: String) -> float:return progress if step==id else float(after(id))
func wheel() -> String:
	if hand_trial() or step in ["bend","level","straight"]:return "elbow"
	if step.begins_with("press"):return "press"
	return ""

func build(owner_mast: Node) -> void:
	mast = owner_mast
	cart = mast.cart
	add_child(hand)
	hand.setup(mast.game,mast)
	for group in [fixed,frame,links,guard]:add_child(group)
	guard.sync_to_physics = false
	guard.collision_mask = 0
	for id in ["arms_frame","arms_elbow_simple","arms_elbow_forged"]:
		var source: Node3D = load(Kit.DIR+"arm-mast/"+id+".glb").instantiate()
		preload("res://scripts/robot_kit_finish.gd").apply(source)
		for mesh in source.get_children():
			var number := int(str(mesh.name).substr(3,3))
			if number==262:
				continue # No rams in the committed export.
			var parent := fixed
			if number>=331 or (number==254 and mesh.position.y < -3):parent = frame
			if number in [255,256,258,259,260,261]:parent = links
			if number in [258,259,260]:mounts.append(mesh)
			if number==261:caps.append(mesh)
			mesh.owner = null
			source.remove_child(mesh)
			parent.add_child(mesh)
		source.free()
	fixed.position.y = 4.5
	_box(frame,Vector3(0,-3.43,-.045),Vector3(.35,.82,.69))
	_box(frame,Vector3(0,-4.025,.04),Vector3(.5,.37,.54))
	_box(frame,Vector3(0,-4.23,0),Vector3(.87,.04,.87))
	_box(frame,Vector3(.445,-4,.063),Vector3(.39,.36,.316))
	for x in [-.14,.14]:_box(frame,Vector3(x,-3.25,-.2),Vector3(.06,.526,.526))
	_box(fixed,Vector3(0,-2.35,.058),Vector3(.79,1.18,.895))
	for y in [-2.75,-3.25]:_box(links,Vector3(0,y,-.2),Vector3(1.22,.50,.50))
	table = cart.bed.find_child("Table",true,false)
	valve = cart.bar.find_child("Button_Cap",true,false)
	catcher = mast.guide.pieces[4]
	screw = mast.rig.find_child("Draw_Screw",true,false)
	screw_rest = screw.global_transform
	_wheel("press",screw,"Axle press")
	for side in ["L","R"]:
		var root: Node3D = mast.rig.holds[side]
		holds[side] = {}
		for key in ["Stage1","Stage2","Carrier","Shoe","Pin","Pull","Hand","Hose","Reel","Spring","Mount_Lamp"]:
			holds[side][key] = root.find_child(key,true,false)
		var h: Dictionary = holds[side]
		var shoe := CollisionShape3D.new()
		shoe.shape = BoxShape3D.new()
		shoe.shape.size = Vector3(.34,.41,.74)
		guard.add_child(shoe)
		shoe_boxes.append([shoe,side])
		lights[side] = h.Mount_Lamp.find_child("Lens",true,false)
		if side=="R":_wheel("elbow",root,"Elbow wheel")
		_handle("close_"+side,h.Hand,h.Shoe,"Shoe","Push",Vector3.LEFT if side=="R" else Vector3.RIGHT,.17)
		_handle("pin_"+side,h.Pin,h.Pin,"Shoe pin","Lift",Vector3.UP,.02,Vector3.UP*.08)
		_handle("open_"+side,h.Pull,h.Shoe,"Shoe","Pull",Vector3.RIGHT if side=="R" else Vector3.LEFT,.17)
	for id in ["screw_top","screw_low"]:
		_handle(id,screw,screw,"Draw screw","Lift",Vector3.UP,.45,Vector3.RIGHT*.65)
	_handle("draw",holds.R.Pull,holds.R.Shoe,"Elbow hold","Pull",Vector3.FORWARD,1.40)
	_handle("home",holds.R.Pull,holds.R.Shoe,"Elbow hold","Push",Vector3.BACK,1.046)
	for id in ["catch_top","catch_low"]:
		_handle(id,catcher.find_child("Catcher",true,false),catcher,"Axle catcher","Lift",Vector3.UP,.45,Vector3.LEFT*.38)
	_handle("pump",cart.bar,cart.bar,"Arm cart","Pump",Vector3.DOWN,1,Vector3(0,.76,-.13))
	for pair in [[cart.bed,"Lift_Ram","Lift_Ram_Rod"],[cart.bed,"Pump","Pump_Rod"],
			[mast.guide.pieces[2],"V_Ram","V_Ram_Rod"],[mast.guide.pieces[3],"Heel_Ram","Heel_Ram_Rod"]]:
		var a: Node3D = pair[0].find_child(pair[1],true,false)
		var b: Node3D = pair[0].find_child(pair[2],true,false)
		rods.append([a,b,a.global_basis.inverse()*(b.global_position-a.global_position),
			b.global_basis.inverse()*(a.global_position-b.global_position)])
	pose()

func _wheel(id: String, root: Node3D, label: String) -> void:
	var hub := root.find_child("Mount_Wheel",true,false)
	mast.kit.add({"id":id,"type":"wheel","mount":hub,"label":label,"at":Vector3.BACK*.155,
		"radius":.18,"units_per_turn":.06 if id=="elbow" else .25,"range":[0.0,RUN if id=="elbow" else 1.0],
		"allowed":[mast.rig.fixed,guard],"allow_body_hit":true})

func _box(parent: Node3D, centre: Vector3, size: Vector3) -> void:
	var col := CollisionShape3D.new()
	col.shape = BoxShape3D.new()
	col.shape.size = size
	guard.add_child(col)
	frame_boxes.append([col,parent,Transform3D(Basis.IDENTITY,centre)])

func _handle(id: String, node: Node3D, mesh: Node3D, label: String, verb: String, axis: Vector3, span: float, offset := Vector3.ZERO) -> void:
	handles[id] = {"node":node,"mesh":mesh,"label":label,"verb":verb,"axis":axis,"span":span,"offset":offset}
	if id!="pump":Hold.set_hold_handler(node,_hold)

func entry_for(_id: String) -> Dictionary:return entry()

func button_entry() -> Dictionary:
	return mast.control_entry(valve,"release","Cart posts",.078,{"verb":"Lower","point":valve.global_position,
			"allowed":[cart.body],"allow_body_hit":true,"outline":true})

func entry() -> Dictionary:
	if step=="release":return button_entry()
	var h: Dictionary = handles[step]
	var extra := {"point":h.node.to_global(h.offset),"verb":h.verb,"kit":self,"kit_id":step,"outline":true,
		"allowed":[cart.body,guard,mast.rig.fixed],"allow_body_hit":true}
	if held in ["draw","home"]:extra.held_key = "S" if held=="draw" else "W"
	if step=="pump":extra.merge({"input":"spin","drag_target":self})
	return mast.control_entry(h.node,"kit:"+step,h.label,.14,extra)

func _hold(down: bool, _delta: float) -> void:
	if not down:
		held = ""
		reason = ""
		return
	if held!="" or not handles.has(step):return
	held = step
	initial = progress
	var eye: Transform3D = mast.game.camera.global_transform
	var point: Vector3 = entry().point
	var depth := clampf(eye.origin.distance_to(point),.95,1.2)
	hand.grab = {"distance":depth,"offset":point-eye.origin+eye.basis.z*depth}
	start = hand.hand()
	feet = mast.game.player.global_position

func half_stroke() -> int:return floori(progress*12+.000001)

func drag(_action: String, mouse: Vector2, _reset := false) -> void:
	if held!="pump" or step!="pump":return
	# One downstroke and one return. A long flick cannot skip the ratchet.
	var half := half_stroke()
	var direction := 1 if half%2==0 else -1
	if mouse.y*direction>0:
		_move(minf((half+1)/12.0,progress+absf(mouse.y)/2160.0))

func physics(delta: float) -> void:
	if reason!="" and held=="" and mast.kit.held_id()=="" and not blocked():reason = ""
	if assembled() and not mast.job.machine():return
	if step=="raise" and mast.height==4.5:_next()
	elif step=="in" and cart.docked():_next()
	elif step=="out" and cart.parked():_next()
	elif step=="release" and sinking:_move(minf(1,progress+delta*.65))
	elif held!="" and held==step:
		if mast.game.camera.global_position.distance_to(entry().point)>mast.game.REACH+RigControls.SLIP:
			mast.game.desktop_input.release_control()
			return
		if step=="pump":return
		var spec: Dictionary = handles[step]
		var stroke: float = (mast.global_basis.inverse()*(hand.hand()-start)).dot(spec.axis)
		if step in ["draw","home"]:
			stroke = (mast.global_basis.inverse()*(mast.game.player.global_position-feet)).dot(spec.axis)
		var target := clampf(initial+stroke/spec.span,0,1)
		_move(move_toward(progress,target,delta*minf(4,1.55/spec.span)))

func release_table() -> void:
	if step=="release":
		reason = ""
		sinking = true

func _next() -> void:
	sinking = false
	var spinning := wheel()!=""
	if held!="" or cart.grip!=0:mast.game.desktop_input.release_control()
	step = ORDER[ORDER.find(step)+1]
	progress = 0
	if spinning:mast.game.desktop_input.release_control()
	reason = ""
	cart.locked = step not in ["in","out"]
	cart.away = step=="out"
	pose()
	if assembled():mast.job.advance()
	else:mast.guide.refresh()

func value(id: String) -> float:
	if id=="press":return progress if wheel()=="press" else 0.0
	if powered():return RUN-.5*sin(deg_to_rad(mast.job.degrees()*.5))
	if hand_trial():return RUN-mast.job.bend
	return TRIAL*(amount("bend")-amount("level"))+RUN*amount("straight")

func goal(id: String, target: float) -> void:
	if not active() or wheel()!=id or target==value(id):return
	if hand_trial():
		mast.job.crank(RUN-target)
		return
	if assembled() and id=="elbow":
		# Discard any turn beyond the screw travel allowed on this tick.
		var rate := .085 if step=="straight" else .019
		target = move_toward(value(id),target,rate*get_physics_process_delta_time())
		mast.kit.live[id].target = target
	match step:
		"press_top","press_low":_move(target)
		"bend":_move(target/TRIAL)
		"level":_move(1-target/TRIAL)
		"straight":_move(target/RUN)

func _move(target: float) -> void:
	target = clampf(target,0,1)
	if target==progress:return
	if tool_blocked(step):
		reason = "Path blocked"
		return
	# An input event can span a whole detent. Sample the outermost
	# wrist edge through the arc even on a fast spin.
	var arc: float = {"straight":2.5,"bend":.56,"level":.56,"draw":1.40,"home":1.046}.get(step,0.0)
	var count := maxi(1,ceili(arc*absf(target-progress)/.025))
	var before := progress
	for i in count:
		progress = target if i+1==count else lerpf(before,target,float(i+1)/count)
		pose()
		if blocked():
			progress = before
			pose()
			sinking = false
			reason = "Path blocked"
			return
	reason = ""
	if progress>=1.0:_next()

func excluded() -> Array[RID]:
	return [guard.get_rid(),mast.rig.fixed.get_rid(),mast.rig.mobile.get_rid(),cart.body.get_rid(),cart.load_body.get_rid()]

func blocked() -> bool:
	for item in shoe_boxes:
		if not Motion.overlap(mast,item[0].shape,item[0].global_transform,excluded()).is_empty():return true
	for item in frame_boxes:
		if item[0].disabled:continue
		if not Motion.overlap(mast,item[0].shape,item[0].global_transform,excluded()).is_empty():return true
	return false

func clear_cart(at: Transform3D) -> bool:
	if step!="in":return true
	var future: Transform3D = cart.bed_at(at)*_bed_frame(0)
	for item in frame_boxes:
		if item[1]==frame and not Motion.overlap(mast,item[0].shape,future*item[2],excluded()).is_empty():return false
	return true

static func lower(travel: float) -> Transform3D:
	var half := asin(2*(RUN-travel))
	var axle := TOP+Basis(Vector3.RIGHT,half)*Vector3.DOWN*.5
	var turn := Basis(Vector3.RIGHT,2*half)
	return Transform3D(turn,axle-turn*Vector3(0,-3.25,-.20))

static func _bed_frame(lift: float) -> Transform3D:
	return lower(0).translated(Vector3(0,-.02-DIAG*(1-lift),STOP-DIAG*(1-lift)))

func pose() -> void:
	visible = active()
	guard.collision_layer = 1 if active() else 0
	if not active():return
	for group in [fixed,frame,links]:
		for part in group.get_children():part.visible = not assembled()
	fixed.visible = after("raise")
	frame.visible = fixed.visible
	links.visible = after("pump")
	for part in mounts:part.visible = not assembled() and after("press_low")
	for part in caps:part.visible = not assembled() and after("level")
	var travel := value("elbow")
	var half := asin(2*(RUN-travel))
	var turn := Basis(Vector3.RIGHT,half)
	links.transform = Transform3D(turn,TOP-turn*Vector3(0,-2.75,-.20))
	# The table follows the pressure stroke and stays put on the return.
	var strokes := amount("pump")*6
	var pumped := (floorf(strokes)+minf(1,2*fposmod(strokes,1)))/6
	var lift := clampf(pumped-minf(1,amount("release")*3),0,1)
	frame.global_transform = cart.bed.global_transform*_bed_frame(lift) if not after("pump") else mast.global_transform*lower(travel)
	for item in frame_boxes:
		item[0].disabled = not item[1].visible
		item[0].transform = item[1].transform*item[2]
	_cart_pose(lift)
	_press_pose()
	_hold_pose(travel,half)

func _cart_pose(lift: float) -> void:
	var heel: float = mast.job.advance_of(mast.job.END-1) if powered() else 0.0
	if powered():lift = smoothstep(.60,.87,heel)
	table.position = Vector3(0,DIAG,DIAG)*lift
	var fold := clampf((amount("release")*3-1)*.5,0,1)
	var angle := deg_to_rad(lerpf(-3,90,fold))
	for i in [2,3]:
		var post: Node3D = mast.guide.pieces[i]
		post.global_transform = table.global_transform
		if powered() and i==3:angle = lerpf(PI/2,deg_to_rad(-3),smoothstep(0,.6,heel))
		for key in (["V_Post"] if i==2 else ["Heel_Front","Heel_Rear"]):
			post.find_child(key,true,false).rotation.x = angle
		if i==3:
			var pad := post.find_child("Heel_Pad",true,false)
			pad.position = Vector3(0,.1808,-1.8108)+Basis(Vector3.RIGHT,angle)*Vector3.UP*.604
		cart.tool_solids[i-2].disabled = fold==1 and (i==2 or heel==0)
	valve.position.x = .426 if step=="release" and progress>0 else .436
	cart.bar.rotation.x = -deg_to_rad(35)*(1-absf(fposmod(amount("pump")*12,2)-1))
	if powered():cart.bar.rotation.x = -deg_to_rad(77.3)*smoothstep(.87,1,heel)
	for pair in rods:
		for i in 2:
			var eye: Node3D = pair[i]
			var r: Vector3 = eye.get_parent().global_basis.inverse()*(pair[1-i].global_position-eye.global_position)
			eye.rotation.x = (pair[i+2] as Vector3).signed_angle_to(r,Vector3.RIGHT)

# Turn the tail upwards beside the bed, not out through the operator.
# Keep the screw upright until the wheel has passed the hook-side stance.
func _path(id: String) -> Array:
	if paths.has(id):return paths[id]
	var axle := TOP if id.ends_with("top") else TOP+Vector3(0,-RUN,-RUN)
	var target := Transform3D(Basis.IDENTITY,axle)
	var local: Transform3D = mast.global_transform.affine_inverse()
	var path: Array
	if id.begins_with("catch"):
		var rest: Transform3D = local*cart.bed.find_child("Mount_Catcher",true,false).global_transform
		var outside := rest.translated(Vector3.LEFT*.43)
		var upright := Transform3D(Basis(Vector3.FORWARD,PI/2),Vector3(-.72,.39,axle.z))
		path = [rest,outside,upright,target.translated(Vector3.LEFT*.12),target]
	else:
		var rest := local*screw_rest
		var up := rest.translated(Vector3.UP*.09)
		var clear := up.translated(Vector3.RIGHT*.29)
		var level := Transform3D(up.basis,Vector3(1.24,.64,axle.z))
		path = [rest,up,clear,level,target.translated(Vector3.RIGHT*.49),target.translated(Vector3.RIGHT*.41)]
	paths[id] = path
	return path

func _along(path: Array, fraction: float) -> Transform3D:
	var part := fraction*(path.size()-1)
	var i := mini(floori(part),path.size()-2)
	return mast.global_transform*path[i].interpolate_with(path[i+1],part-i)

# Bound the cage, shaft, nut and spinner by capsules along the tool axis.
# Include the entire stroke on re-grip (both directions are possible).
# At most 2.6 m translation + pi * 1.65 m rotation per span. With
# 128 intervals the nearest sample misses by at most 31 mm.
func tool_blocked(id: String) -> bool:
	var cage := id.begins_with("catch")
	if not cage and not id.begins_with("screw"):return false
	var body: CollisionShape3D = mast.game.player_collision
	var capsule: CapsuleShape3D = body.shape
	var half := Vector3.UP*(capsule.height*.5-capsule.radius)
	var mid: Vector3 = mast.to_local(body.global_position)
	var path := _path(id)
	var radius := capsule.radius+.031+(.136 if cage else .235)
	for i in path.size()-1:
		for j in 129:
			var at: Transform3D = path[i].interpolate_with(path[i+1],j/128.0)
			var near := Geometry3D.get_closest_points_between_segments(mid-half,mid+half,
				at*Vector3.RIGHT*(-1.45 if cage else -.056),at*Vector3.RIGHT*(-.23 if cage else 1.65))
			if near[0].distance_to(near[1])<radius:return true
	return false

func _press_pose() -> void:
	var end := "low" if step.ends_with("low") else "top"
	var seating := step.begins_with("screw")
	var t := progress if step.begins_with("catch") else float(seating or wheel()=="press")
	var u := progress if seating else float(wheel()=="press")
	var rest: Node3D = cart.bed.find_child("Mount_Catcher",true,false)
	catcher.global_transform = rest.global_transform if t==0 else _along(_path("catch_"+end),t)
	cart.tool_solids[2].disabled = t!=0
	screw.global_transform = screw_rest if u==0 else _along(_path("screw_"+end),u)
	screw.find_child("Nut_Plate",true,false).position.x = 1.2-1.01*value("press")
	catcher.find_child("Draw_Rod",true,false).position.x = .68*value("press")

func _hold_pose(travel: float, half: float) -> void:
	var distance := 1.046+RUN-travel
	var extension := distance*amount("draw")*(1-amount("home"))
	var parked := amount("home")
	var retracted := 0.0
	if powered():
		parked = mast.job.advance_of(51)-mast.job.advance_of(54)
		retracted = mast.job.advance_of(50)-mast.job.advance_of(55)
		extension = (1-parked)*(1.046+minf(RUN,RUN-travel))
	for side in holds:
		var h: Dictionary = holds[side]
		var shut := amount("close_"+side)-amount("open_"+side)
		var unlocked := amount("pin_"+side)-amount("open_"+side)
		if powered():
			shut = 1-retracted
			unlocked = mast.job.advance_of(50)-mast.job.advance_of(56)
		h.Stage1.position.z = 1.30-extension*.74/(1.046+RUN)
		h.Stage2.position.z = -.034-extension*(.306+RUN)/(1.046+RUN)
		var drop := (.5*cos(half)-RUN)*(1-smoothstep(0,.2,parked))
		h.Carrier.position.y = .43-RUN-drop
		h.Spring.scale.y = 1+drop/.0996
		h.Shoe.position.x = (1 if side=="R" else -1)*(.134 if powered() else .17)*(1-shut)
		h.Pin.position.y = -.006+.02*maxf(unlocked,float(shut>0 and shut<1))
		h.Reel.rotation.x = -extension/.062
		h.Hose.scale.z = 1+extension/.149
		lights[side].material_override = mast.kit.mat(Color("42ef76") if shut==1 else Color("303a3f"),shut==1)

	for item in shoe_boxes:
		var sign_x := 1 if item[1]=="R" else -1
		item[0].global_transform = holds[item[1]].Shoe.global_transform.translated_local(Vector3(.70*sign_x,-.13,0))

func point() -> Vector3:
	return mast.kit.grip_point(wheel()) if wheel()!="" else entry().point

func light(g: Node) -> void:
	if step=="done":return
	if step=="raise":
		g._light(mast.kit.parts.chain.grip,mast.rig.head,mast.global_transform*Transform3D(Basis.IDENTITY,Vector3.UP*4.5))
		return
	if step in ["in","out"]:
		g._light(cart.bar,cart.bed,cart.bed_at(cart.route(cart.END if step=="in" else 0,true)))
		return
	var node: Node3D = mast.kit.parts[wheel()].grip if wheel()!="" else entry().node
	var destination := node
	var at := node.global_transform
	match step:
		"pump":
			destination = mast.job.moving_frame if assembled() else frame
			at = mast.global_transform*lower(0)
		"catch_top","catch_low":
			at = mast.global_transform*Transform3D(Basis.IDENTITY,TOP if step=="catch_top" else TOP+Vector3(0,-RUN,-RUN))
		"screw_top","screw_low":
			var axle := TOP if step=="screw_top" else TOP+Vector3(0,-RUN,-RUN)
			at = mast.global_transform*Transform3D(Basis.IDENTITY,axle+Vector3.RIGHT*.41)
		"press_top","press_low":
			destination = screw.find_child("Nut_Plate",true,false)
			at = destination.global_transform.translated(mast.global_basis*Vector3.LEFT*1.01*(1-progress))
		"release":
			destination = table
			at = cart.bed.global_transform
		"bend","level","straight":
			destination = mast.job.moving_frame if assembled() else frame
			at = mast.global_transform*lower(TRIAL if step=="bend" else (RUN if step=="straight" else 0.0))
		_:
			var h: Dictionary = handles[step]
			destination = h.mesh
			at = destination.global_transform.translated(mast.global_basis*h.axis*h.span*(1-progress))
			if step=="home":at.origin.y = mast.global_position.y+1.75-RUN
	g._light(node,destination,at,handles[step].mesh if handles.has(step) else null)
