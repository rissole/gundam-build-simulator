extends "res://tests/chamber_swap_test.gd"
## The second chamber built by hand up to its valve, by real input: on the page that turns it over the
## flare's wide end is lit beside the crane, and E there swaps in the finished one, turned over with its
## rings on. Not while the crane is down on it.

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_valved"))
	await frames(20)
	var crane: Node = game.equipment.get_equipment("service_crane")
	var stages = Stages.new(game)
	expect(lit() == SECOND and game.manual_progress.tracked().page == 11,"the manual turns it over: "+str(game.manual_progress.tracked().get("page")))
	expect(crane.next_route() == "chamber_over_2","the crane may fetch it: "+crane.next_route())
	var error: String = stages._commands(crane,["pickup","down"])
	await frames(4)
	expect(error.is_empty() and game.equipment.get_equipment("chamber_build").controls().is_empty(),"with the crane down on it there is no swap: "+error)
	error = stages._commands(crane,["up"])
	await frames(4)
	var flare: Node3D = game.runtime.node(SECOND)
	for z in [NORTH-.45,SOUTH+.45]:
		var feet := Vector3(flare.global_position.x,.025,z)
		await aim("beside the low bed, facing the second chamber",flare.global_position+Vector3(0,-.2,0),feet)
		var entries: Array = game.equipment.get_equipment("chamber_build").controls()
		expect(entries.size() == 1,"a finished chamber is offered")
		if entries.is_empty():break
		await aim("beside the low bed, at the flare's wide end",entries[0].point,feet)
		expect(aimed("equipment","action","swap:"+SECOND) and key_line() == "E Swap","the swap is offered from z %.2f: %s '%s'"%[z,told(),key_line()])
	# Not looked at, and a step back from the bed.
	await aim("a step back from the low bed",flare.global_position+Vector3(-.9,.2,0),Vector3(flare.global_position.x,.025,SOUTH+1.4))
	await frames(6)
	var guide: Node = game.manual_control_guidance
	expect(game.assembly_node(SECOND) in guide.visible_controls,"it glows: %s, on %s"%[guide.visible_controls,guide.objective.get("command","")])
	expect(guide.marked is Node3D and guide.marked != game.assembly_node(SECOND),"but the arrow shows the way to the crane: "+str(guide.marked))
	await aim("beside the low bed, at the flare's wide end",game.equipment.get_equipment("chamber_build").controls()[0].point,Vector3(flare.global_position.x,.025,SOUTH+.45))
	game.hud.toast_time = 0
	driver.tap(KEY_E);await frames(6)
	expect(game.model.milestone(SECOND,"ready") and game.model.integrity_errors().is_empty() and toast().is_empty(),"E swaps in the finished chamber: "+toast()+str(game.model.integrity_errors()))
	whole()
	expect(lit() == "booster_fuel_plug_1","the manual goes on to the fuel plug: "+lit())
	path = "user://chamber-swap-built-%d.json"%OS.get_process_id()
	game.save.path = path
	error = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),"it is all there after a load: "+error+" "+"; ".join(differences))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	finish("CHAMBER_SWAP_BUILT")
