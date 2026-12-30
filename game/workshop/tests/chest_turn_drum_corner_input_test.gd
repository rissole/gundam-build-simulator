extends "res://tests/chest_turn_drum_hoist_input_test.gd"
## Back up to the stored pauldron at walking speed. The operator can
## run out of room before the hoist meets anything.
var nearest := INF
var deepest := 0.0

func outcome() -> String:return "the hoist brakes with the operator"

func bring(sid: String, _last: bool) -> bool:
	uid = sid
	await fetch()
	if hoist.load_uid != uid:return false
	if sid.begins_with("CH-816"):
		await push(KEY_S,func():return not said.is_empty(),260)
	else:
		await push(KEY_S,func():return hoist.global_position.x > -1.47 or not said.is_empty(),225)
		expect(said.is_empty(),"the long plate backs clear before the turn")
		await push(KEY_D,func():return not said.is_empty() or hoist.global_rotation.y < 0,240)
	expect(nearest > 0 and nearest < INF,"room behind the handles "+str(nearest))
	expect(deepest == 0.0,"bar and base clear of the corner "+str(deepest))
	# A step back is itself blocked. Name what stops the operator on each path.
	var obstacle := "storage rack" if sid.begins_with("CH-816") else "right pauldron carrier"
	expect(said == ["Blocked by the "+obstacle],"the obstruction behind the handles: "+str(said))
	return hoist.speed == 0.0 and hoist.spin == 0.0 and hoist.load_uid == uid and not hoist.seated

func watch() -> void:
	super()
	if hoist.gripped:
		nearest = minf(nearest,hoist.to_local(game.player.global_position).z-.614-game.player_collision.shape.radius)
		deepest = maxf(deepest,hoist._depth(hoist.global_transform))
