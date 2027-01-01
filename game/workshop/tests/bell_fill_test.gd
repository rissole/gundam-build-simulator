extends "res://tests/kit/bell_platform.gd"
## Aiming from the north working stop. Start with the valve nearest the
## operator, then index by the rim and use the same tool after a break.
const Flask = preload("res://scripts/bell_flask.gd")
const Target = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
var tool: Flask

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell_fill"))
	await work_at_rim()
	table.apply(table.capture().merged({"index":3},true))
	tool = table.flask
	await frames(4)
	await fill_loop()
	finish("BELL_FILL")

func at_neck() -> bool:
	var feet: Vector3 = platform.deck.global_position+Vector3(.30,.025,.12)
	await aim("at the flask from the mobile deck",tool.neck.to_global(Flask.NECK),feet)
	var reached: bool = target().get("node")==tool.neck and platform.rider()==game.player and game.player.is_on_floor()
	expect(reached,"The flask neck can be aimed at from the deck "+told())
	return reached

func screw_in(sid: String) -> bool:
	if not await fit_one(sid):return false
	expect(table.fit.active==sid,sid+" starts above the ring")
	for tick in 70:
		if table.fit.active.is_empty():break
		await frames(1)
	expect(table.fit.active.is_empty(),sid+" winds home")
	return table.fit.active.is_empty()

func fill_loop() -> void:
	var fetches: Array = game.manual_placement_guidance.pickup_sources()
	expect(fetches.any(func(source):return source.get("bin")=="bp-270"),"Empty hands light the relief valve drawer")
	if not await at_neck():return
	expect(not game.hud.refusal_tag.visible and game.targeting.refusal=="Relief valve first","Looking at the flask keeps the refusal quiet")
	driver.tap(KEY_E)
	await frames(2)
	expect(game.hud.refusal_tag.visible and toast()=="Relief valve first" and not tool.captive,"A press explains the missing valve "+toast())
	if not await taken(Flask.INLET) or not await screw_in(Flask.VALVE):return
	var guide: Node = game.manual_control_guidance
	expect(guide.machine==table and guide.objective.get("command")=="fill" and table.ghost.visible and
		table.ghost.material.get_shader_parameter("glow_color")==Marker.AMBER,"The fill seat stays amber on the far side")
	expect(guide.asked_entries().any(func(entry):return str(entry.action).begins_with("rim:")),"Turn the near rim first")
	if not await turn_rim() or not await turn_rim() or not await at_neck():return
	expect(guide.visible_controls.has(tool.neck) and table.ghost.visible and
		table.ghost.material.get_shader_parameter("glow_color")==Target.GHOST_READY_COLOR,"The flask lights and the reachable seat turns green")
	driver.key(KEY_E)
	await frames(21)
	expect(tool.captive and tool.seconds==0 and not guide.visible_controls.has(tool.neck),"No flow before the bottle tips")
	await frames(143)
	expect(is_equal_approx(tool.neck.rotation.x,Flask.TIP) and absf(tool.seconds-2)<.08 and tool.bubbles.visible,"Two seconds of full flow at sixty degrees")
	driver.key(KEY_E,false)
	var stopped := tool.seconds
	await frames(22)
	expect(tool.tip==0 and tool.seconds==stopped and not tool.filled and tool.captive,"Releasing the neck stops the pour")
	expect(table.action_error("rim:0")==Flask.FINISH and not game.equipment.slot_state_error(BELL,Flask.INLET).is_empty()
		and not game.equipment.slot_state_error(BELL,Flask.VENT).is_empty(),"Both plugs and the rim wait for proof")
	for pair in [[tool.head,Flask.INLET],[tool.vent,Flask.VENT]]:
		var port: Vector3 = game.slot_pose(BELL,pair[1]).origin
		port.y = 1.74
		expect(port.distance_to(pair[0].global_position)<.001,"The head stays on "+pair[1])
	if not await at_neck():return
	await reload_partial()
	driver.key(KEY_E)
	for tick in 168:
		if tool.seconds==Flask.FLOW:break
		await frames(1)
	driver.key(KEY_E,false)
	expect(tool.seconds==Flask.FLOW and tool.captive and tool.pilot.visible and not tool.bubbles.visible and not tool.filled,
		"Clear return and green pilot before the heads lift")
	await frames(56)
	expect(table.manual_state().filled and not tool.captive and tool.head.global_transform.is_equal_approx(tool.holder.global_transform)
		and table.action_error("rim:0").is_empty(),"The flask returns to its clip before the ports open")
	if not await screw_in(Flask.INLET):return
	expect(not tool.visible and not table.action_error("fill").is_empty(),"A plugged loop cannot be filled again")
	if not await turn_rim() or not await turn_rim() or not await screw_in(Flask.VENT):return
	var slots: Dictionary = game.model.assemblies[BELL].slots
	expect(slots[Flask.INLET]!=slots[Flask.VENT] and game.model.integrity_errors().is_empty(),"Two separate plugs close the circuit")

func reload_partial() -> void:
	game.save.path = path
	var error: String = game.save.save_now()
	var loaded := await Roundtrip.boot_isolated(self,path)
	var restored: Node = loaded.equipment.get_equipment("bell_table")
	var copy: Flask = restored.flask
	expect(error.is_empty() and loaded.restored_save and restored.index==table.index and copy.captive and not copy.held
		and is_equal_approx(copy.seconds,tool.seconds) and copy.head.global_transform.is_equal_approx(tool.head.global_transform)
		and copy.vent.global_transform.is_equal_approx(tool.vent.global_transform)
		and loaded.model.assemblies[BELL].slots[Flask.VALVE]==game.model.assemblies[BELL].slots[Flask.VALVE],
		"The stopped flask, vent and valve reload on the same seats "+error)
	var input := PlayerDriver.new(loaded)
	input.look(copy.neck.to_global(Flask.NECK))
	input.key(KEY_E)
	await frames(29)
	input.key(KEY_E,false)
	expect(copy.seconds>tool.seconds and copy.seconds<Flask.FLOW,"The reloaded pour resumes from its previous level")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
