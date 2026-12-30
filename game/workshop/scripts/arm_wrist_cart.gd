extends "res://scripts/arm_oil.gd"
## The short crane runs parallel to the forearm. Its load starts on axis,
## clear of the hand end. Lower before sliding up to the shoulder.
var hoist: MeshInstance3D
var hook: MeshInstance3D
var line: MeshInstance3D
var load_index := -1
var release := -1
var pick := Vector3.ZERO
var supplied := {}

func supply_arm() -> void:
	super.supply_arm()
	for file in ["valve-tray","oil-cooler","wrist","wrist-ball"]:
		if file=="wrist" and book()=="arm_wrist":break
		if file=="wrist-ball" and book()=="arm_ball":break
		read_parts(file+".json")
		for r in rows:
			r.mesh.global_transform = dock
			supplied[r.uid] = r.mesh
		rows.clear()

func screws(first: int, count: int) -> void:
	run_of(first,"Torque",count)
	var order := []
	for i in count>>1:order.append_array([i,i+(count>>1)])
	arrange(order)

func crane(index: int, until: int, ball: bool) -> void:
	load_index = index
	release = until
	pick = dock*rows[index].box.get_center()
	var rail := Shape.new()
	rail.box(Transform3D(Basis.IDENTITY,Vector3(23.29,2.84,-2.02)),Vector3(.10,.12,1.68),"yellow")
	for z in [-2.76,-1.28]:
		rail.rod(Vector3(23.29,2.9,z),Vector3(23.29,3.65,z),.021,"steel")
	rail.commit(self,"CraneRail")
	var winch := Shape.new()
	winch.box(Transform3D.IDENTITY,Vector3(.16,.16,.18),"gunmetal")
	hoist = winch.commit(self,"Winch")
	var rope := Shape.new()
	rope.rod(Vector3.ZERO,Vector3.DOWN,.008,"steel")
	line = rope.commit(self,"CraneFall")
	var straps := Shape.new()
	straps.rod(Vector3.UP*.48,Vector3.UP*.55,.022,"ochre")
	# Rigid spreader keeps both legs outside the flanges. Clamp the
	# ball by its flange rim, leaving the guide key paths open.
	for z in ([dock.origin.z+5.7825-pick.z] if ball else [-.31,.31]):
		straps.rod(Vector3.UP*.49,Vector3(0,.32,z),.011,"rubber")
		straps.rod(Vector3(-.235,.32,z),Vector3(.235,.32,z),.012,"steel")
		for side in [-1,1]:
			straps.rod(Vector3(side*.231,0,z),Vector3(side*.231,.32,z),.009,"rubber")
			var radius := .22 if ball else .18
			straps.rod(Vector3(side*radius,0,z),Vector3(side*.236,0,z),.011,"ochre")
	hook = straps.commit(self,"TwinClamps")

func supported(r: Dictionary) -> bool:return r.index==load_index

func shift(u: float) -> Vector3:
	return Vector3(0,.56*(1-smoothstep(0,.55,u)),.39*(1-smoothstep(.55,1,u)))

func stock(r: Dictionary) -> Transform3D:
	if supported(r):return dock.translated(shift(0))
	# Flat rings and the long cable lie along the rack.
	if r.box.size.x>.35 or r.box.size.y>1:
		var b := Basis(Vector3.RIGHT,PI*.5) if r.box.size.y>1 else Basis.IDENTITY
		return Transform3D(b,Vector3(19.21,1.12,-2.42)-b*r.box.get_center())
	return super.stock(r)

func seated(_r: Dictionary) -> Transform3D:return dock

func motion(r: Dictionary, u: float) -> Transform3D:
	if supported(r):return dock.translated(shift(u))
	return super.motion(r,u)

func jack_pose() -> void:
	super.jack_pose()
	if hook==null:return
	var lift_step: int = rows[load_index].order
	hook.visible = step>=lift_step and step<release
	line.visible = hook.visible
	hoist.visible = hook.visible
	hook.position = pick+shift(progress(lift_step))
	hoist.position = Vector3(hook.position.x,2.70,hook.position.z)
	line.position = hoist.position-Vector3.UP*.08
	line.scale.y = line.position.y-hook.position.y-.55

func path_blocked() -> bool:
	if not held or tool() or not supported(current()):return false
	var feet: Vector3 = mast.game.player.global_position
	var sweep: AABB = dock*current().box
	sweep = sweep.merge(Transform3D(Basis.IDENTITY,pick)*hook.get_aabb())
	sweep = sweep.merge(Transform3D(Basis.IDENTITY,shift(stroke))*sweep)
	return sweep.grow(.28).has_point(Vector3(feet.x,pick.y,feet.z))

func direction() -> Vector2:
	if supported(current()):return Vector2.DOWN if stroke<.55 else Vector2.UP
	return super.direction()

func stop() -> float:
	if supported(current()) and stroke<.55:return .55
	return super.stop()
