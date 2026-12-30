extends "res://tests/core_nose_input_test.gd"
## From the completed bench pages, fetch each finished build from the
## waiting rack and seat it on the shell by hand. Then lock all nine knobs.
const COILS := ["coil_1","coil_2","coil_3","coil_4"]
const PLUGS := ["lead_1","lead_2","lead_3","lead_4","cap"]

func run() -> void:
	await begin_rig()
	await enter_rig()
	finish("CORE_COILS_RIG_INPUT")

func begin_rig() -> void:
	await begin()
	saddles = game.equipment.get_equipment("core_saddles")
	var stages := Stages.new(game)
	for sid in COILS+PLUGS:
		var id: String="core_"+sid
		var error := stages._on_stand(id)
		expect(error.is_empty(),"bench for "+sid+" "+error)
		Staging.fill(game,id)
		expect(winder.finished(id) and Rack.put(game,id).is_empty(),id+" waits on the rack")
	await frames(8)

func enter_rig() -> void:
	for sid in COILS+PLUGS.slice(0,4):
		stand = Vector3.ZERO
		await carry_to_rig(sid)
		if not filled(SHELL,sid):return
		if sid in PLUGS:
			for lock in knobs("core_"+sid):open_pose("core_"+sid,lock)
	expect(not winder.placement_error(SHELL,"nose_cover").is_empty(),"lock the plugs before fitting the cover")
	var objective := {"command":"lock_plugs"}
	for sid in PLUGS:
		if sid=="cap":
			expect(winder.plugs_locked(true),"eight knobs shut before the earth cap")
			stand = Vector3.ZERO
			await carry_to_rig(sid)
			if not filled(SHELL,sid):return
			open_pose("core_cap",knobs("core_cap")[0])
			objective.command="lock_cap"
		var id: String="core_"+sid
		for lock in knobs(id):
			var action := "lock:%s/%s"%[id,lock.name]
			var knob: MeshInstance3D=winder._slot_mesh(id,lock.knob)
			var point := func():return knob.global_transform*knob.mesh.get_aabb().get_center()
			var seen := await aim_from_floor(action,point,func():return target().get("action","")==action and game.automation.access_error().is_empty())
			expect(seen and action in winder.manual_control_actions(objective) and knob in game.manual_control_guidance.visible_controls,action+" reachable and cued "+shown())
			if not seen:return
			if sid=="lead_1" and lock==knobs(id)[0]:
				await driver.drag(Vector2(100,0),4)
				var share: float=winder.lock_of(id,lock.name)
				expect(share>0 and share<1,"a partial turn on the rig")
				await saved("lead knob partway")
				expect(is_equal_approx(winder.lock_of(id,lock.name),share),"the knob keeps its angle")
				await aim("at the first knob again",point.call(),stand)
			await driver.drag(Vector2(300,0),6)
			await frames(4)
			expect(winder.lock_of(id,lock.name)==1.0 and as_modelled(id,lock),action+" closes")
			if winder.lock_of(id,lock.name)!=1.0:return
	expect(winder.plugs_locked() and page_done(SHELL,13),"leads and cap locked")
