extends "res://tests/manual_load_cue_test.gd"
## The ankle ring set on the core prop (K02), from the ankle stage's staged save.

func run() -> void:
	if not await opened("actuator"):return done()
	expect(stages.jog(jig,"prop+").is_empty(),"supplied: the core prop raised to PREP")
	await frames(3)
	# Lowered again, the manual itself goes back to raising it (K01).
	await unready("K02","prop",{"prop_y":float(jig.spec.prop.stops.retracted)},{"prop_y":float(jig.spec.prop.stops.prep)},"K01")
	await set_on("K02","ring","foot_prop",[Vector3(12.6,.025,2.4),Vector3(12.75,.025,4.5)],func():return jig.ring_pose(),func():return jig.ring_on_prop())
	done()

func hidden(step: String, station: String) -> void:
	var at: Vector3=game.stations[station].global_position
	var back: Vector3=game.player.global_position
	await driver.stage_aim(step+": square on, the foot in between",at,Vector3(at.x+1.8,.05,at.z))
	expect(game.target.get("station","")==station and not game.ghost.visible,step+": with the foot in between, the place stays amber")
	expect(game.hud.target_panel.visible and game.hud.target_label.text=="Foot cradle\nStep to one side: the fixed ankle cradle is in the way.",step+": the prompt says to step aside ('%s')"%game.hud.target_label.text)
	driver.click();await frames(4)
	expect(game.hud.toast_label.text=="Step to one side: the fixed ankle cradle is in the way." and not game.held_build().is_empty(),step+": and so does a click ('%s')"%game.hud.toast_label.text)
	driver.stage_pose(step+": back on the route",back);await frames(8)
