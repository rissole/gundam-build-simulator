extends "res://tests/line_couplings_input_test.gd"
## V10. Fetch the crossover pair and work both ends after riding up.
func run() -> void:
	await feed()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("KNEE_FEED_INPUT")

func clamps_done() -> bool:
	if not await readied():return false
	stages._fill(LEG,["inner_hoses"]+stages._slots(LEG,stages.PIPE_CLAMPS))
	var error: String=stages._join_couplings(LEG)
	expect(error.is_empty() and asks("upper_pipe_clamp")=="done","supplied through the last pipe clamp: "+error)
	return error.is_empty()

func feed() -> void:
	if not await clamps_done():return
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="V10"))
	await frames(3)
	var lit:=lights()
	expect(lit.shelves==["lg-504"] and lit.levers.is_empty(),"fetch the knee feed hoses before raising the walkway: %s"%lit)
	if not await ridden("crossover_feed","lg-504","r"):return
	expect(asks("feed_manifold")=="done","the old manifold ride stays done with the walkway high")
	expect(asks("crossover_feed")=="feed_nuts","the installed pair needs four nuts")
	var remaining:=["thigh_feed_nut_1","thigh_feed_nut_2","shin_feed_nut_1","shin_feed_nut_2"]
	while not remaining.is_empty():
		lit=lights()
		expect(lit.levers==remaining.map(func(id):return "line_couplings "+id),"only loose nuts light: %s"%lit)
		if not await worked(remaining.pop_front()):return
		if remaining.size()==2:
			await saved([1,2],func(loaded):
				var lines=loaded.equipment.get_equipment("line_couplings")
				return loaded.model.assemblies[LEG].slots.crossover_feed=="LG-504__001" and lines.made.thigh_feed_nut_1 and lines.made.thigh_feed_nut_2 and not lines.made.shin_feed_nut_1 and not lines.made.shin_feed_nut_2,"the feed pair seated with only the thigh nuts tight")
			# Walk along the rail to the other end before lining up on the
			# shin nuts. The player coasts about 20 cm after releasing W.
			var shin: Vector3=couplings().point("shin_feed_nut_1")
			var deck_edge:=shin+Vector3(2.1,0,-.3)
			var arrived: bool=await driver.walk(deck_edge,120,.25)
			expect(arrived and on_deck("r",3.2),"still on the high walkway by the shin: %s"%game.player.global_position)
	expect(await down("crossover_feed","r"),"return with the walkway to LOW")
	expect(asks("crossover_feed")=="done" and game.model.integrity_errors().is_empty(),"both ends tight and back at LOW")
