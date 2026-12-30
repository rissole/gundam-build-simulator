extends RefCounted
## Both sides of the same grip follow the forward socket. The player's feet
## follow the arc, while the mouse stays free to look at the peg.
const Motion = preload("res://scripts/equipment_motion.gd")
var ring: Node
var mast: Node
var bar: Node3D
var hook: Transform3D
var angle := -20.0
var speed := 0.0
var side := 0
var reason := ""
var guard := BoxShape3D.new()
var shaft := StaticBody3D.new()

func setup(owner: Node) -> void:
	ring = owner
	mast = ring.mast
	bar = mast.rig.find_child("Rest_Bar",true,false).get_child(0)
	hook = bar.global_transform
	guard.size = Vector3(.94,.09,.09)
	ring.add_child(shaft)
	shaft.collision_mask = 0
	shaft.collision_layer = 0
	var col := CollisionShape3D.new()
	col.shape = guard
	shaft.add_child(col)
	ring.rows.append({"mesh":bar,"name":"Capstan bar","uid":"capstan_bar"})

func socket(a: float) -> Transform3D:
	var b := Basis(Vector3.UP,deg_to_rad(70+a))
	return mast.global_transform*Transform3D(b,b*Vector3(.40,1.34,0))

func destination() -> Transform3D:return hook if ring.step==73 else socket(angle)

func pose() -> void:
	if bar.has_meta("hold_handler"):bar.remove_meta("hold_handler")
	bar.global_transform = hook if ring.step<70 or ring.step>73 else socket(angle)
	shaft.collision_layer = PhysicsLayers.WORLD if ring.step in [70,71,72] or (ring.step==73 and not ring.held) else 0
	shaft.global_transform = socket(angle).translated_local(Vector3.RIGHT*.64)
	if not ring.held or not ring.bar_step():return
	if ring.stroke==0:
		var eye: Transform3D = mast.game.camera.global_transform
		bar.global_transform = eye*Transform3D(Basis(Vector3.UP,-PI/2),Vector3(.29,-.27,-1.46))
	elif ring.step==69:bar.global_transform = destination().translated_local(Vector3.RIGHT*.18*(1-ring.stroke))
	else:bar.global_transform = destination().translated_local(Vector3.UP*.15*(1-ring.stroke))

func transfer() -> Dictionary:
	var t: Transform3D = destination() if ring.held else bar.global_transform
	return mast.control_entry(ring.guide.goal if ring.held else bar,"ring","Capstan bar",.12,
		{"point":t*Vector3(.90,0,0),"verb":ring.ops[ring.step].verb if ring.held else "Take",
		"input":"spin" if ring.held else "","drag_target":ring,"outline":true,
		"allowed":[mast.rig.fixed,shaft],"allow_body_hit":true})

func feet(a: float, flank: int) -> Vector3:
	return socket(a)*Vector3(.95,-1.34,.45*flank)

func flank() -> int:
	if side!=0:return side
	return 1 if (socket(angle).affine_inverse()*mast.game.player.global_position).z>=0 else -1

func forward() -> bool:return (ring.step==70)==(flank()==1)

func entry_for(_id: String) -> Dictionary:
	var extra := {"point":socket(angle)*Vector3(.90,0,0),"verb":"Push" if forward() else "Pull",
		"outline":true,"allowed":[shaft],"allow_body_hit":false,"stands":true,"kit":self,"kit_id":"walk"}
	if side!=0:extra.held_key = "W" if forward() else "S"
	return mast.control_entry(bar,"kit:walk","Capstan bar",.16,extra)

func error() -> String:
	if not ring.walking():return "At stop"
	if side!=0:return reason
	return mast.game.hands.error()

func hold(down: bool, delta: float) -> void:
	if not down or not ring.walking():
		side = 0
		speed = 0
		reason = ""
		return
	var game = mast.game
	var player: CharacterBody3D = game.player
	var here := player.global_position
	if side==0:side = flank()
	var keys = game.player_controller
	var push := int(keys.movement_pressed(KEY_W))-int(keys.movement_pressed(KEY_S))
	var back: bool = ring.step==72
	var dir := 1 if forward() else -1
	reason = ""
	if push*dir<0:
		reason = "Other way"
		speed = 0
		return
	var step_in := feet(angle,side)
	step_in.y = here.y
	if here.distance_to(step_in)>.005:
		var move := here.move_toward(step_in,delta*1.5)-here
		if player.test_move(player.global_transform.translated(Vector3.UP*.02),move):
			reason = "Path blocked"
			return
		player.global_position += move
		return
	if push==0:
		speed = 0
		return
	speed = move_toward(speed,.9,delta*.7)
	var stop := 0.0 if back else 60.0
	var next := move_toward(angle,stop,rad_to_deg(speed*delta/1.42))
	var target := feet(next,side)
	target.y = here.y
	var hit := Motion.overlap(mast,guard,socket(next).translated_local(Vector3.RIGHT*.64),[shaft.get_rid()])
	if not hit.is_empty() or player.test_move(player.global_transform.translated(Vector3.UP*.02),target-here):
		speed = 0
		reason = "Path blocked"
		return
	player.global_position = target
	player.rotate_y(deg_to_rad(next-angle))
	angle = next
	bar.global_transform = socket(angle)
	shaft.global_transform = bar.global_transform.translated_local(Vector3.RIGHT*.64)
	for i in 65:
		if ring.rows[i].moving:ring.rows[i].mesh.transform = ring.base(i)
	if angle==stop:
		keys.ignore_until_up(KEY_W if forward() else KEY_S)
		game.desktop_input.release_control()
		ring.step += 1
		ring.refresh()
