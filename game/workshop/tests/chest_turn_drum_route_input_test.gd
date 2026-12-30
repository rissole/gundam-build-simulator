extends "res://tests/chest_turn_drum_hoist_input_test.gd"
func run() -> void:await place_load_on_joint(3)
func outcome() -> String:return "load reaches the stand approach on the hook"

# Rack pickup to the lowering aisle. The hoist cases cover the final
# approach, lowering, save, unhook and withdrawal separately.
func bring(sid: String, _last: bool) -> bool:
	uid=sid
	await fetch()
	if hoist.load_uid!=uid:return false
	var home: Transform3D=hoist._home_in(BASE,sid,uid)
	# Split the drum turn around the pauldron rack.
	if sid.begins_with("CH-816"):
		await push(KEY_D,func():return hoist.global_rotation.y<1.01,150)
		await push(KEY_W,func():return hoist.global_position.z<29.82,100)
	else:
		await push(KEY_S,func():return hoist.global_position.x>-2.12,160)
	await push(KEY_D,func():return hoist.global_rotation.y<(-.123 if sid.begins_with("CH-816") else -.084),245)
	driver.key(KEY_SHIFT)
	await push(KEY_W,func():return hoist.global_position.x>home.origin.x-.065 or hoist.global_position.z<12.5 or not hoist.blocked_reason.is_empty(),1000)
	driver.key(KEY_SHIFT,false)
	await push(KEY_A,func():return hoist.global_rotation.y>-.008,60)
	await push(KEY_W,func():return hoist.global_position.z<9.2 or not hoist.blocked_reason.is_empty(),700)
	expect(nearest>0 and nearest<INF,"room behind handles "+str(nearest))
	expect(said.is_empty() and hoist.load_uid==uid and not hoist.seated,"clear route with load suspended "+str(said))
	return absf(hoist.global_position.z-9.15)<.15 and absf(hoist.global_position.x-home.origin.x)<.15

var nearest := INF
func watch() -> void:
	super()
	if hoist.gripped:
		nearest = minf(nearest,hoist.to_local(game.player.global_position).z-.614-game.player_collision.shape.radius)
