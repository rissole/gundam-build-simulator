extends "res://tests/line_couplings_input_test.gd"
## The inner hoses' nuts taken back, on the live game by real input, up on the inner side's walkway: a
## save with one nut half wound, what undo names, and a nut loosened and tightened again.

func run() -> void:
	await taken_back()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("COUPLING_UNDO_INPUT")

func taken_back() -> void:
	if not await readied():return
	stages._fill(LEG,["inner_hoses"])
	var error: String=stages.gallery_to(rail,"gallery_l",2)
	for id in ["pipe_nut_1","pipe_nut_2","inner_nut_1"]:
		if error.is_empty():error=couplings().request(id)
	var lever: Vector3=rail.kit.stand("walkway_l")
	driver.stage_pose("up on the inner side's walkway",Vector3(lever.x,3.25,lever.z));await frames(8)
	expect(error.is_empty() and on_deck("l",3.2) and asks("inner_hoses")=="inner_nuts","supplied: the hoses on up there, one nut to go: %s %s"%[error,asks("inner_hoses")])
	await look_again()
	if not await worked("inner_nut_2",true,false):return
	await saved([2,1],func(loaded):
		var lines=loaded.equipment.get_equipment("line_couplings")
		return lines.made.inner_nut_1 and lines.made.pipe_nut_2 and lines.made.harness_ring and not lines.made.inner_nut_2 and not lines.made.inner_end_1,"one nut half wound, the player up on the walkway")
	if not await worked("inner_nut_2"):return
	var said: Dictionary=game.equipment.undo(LEG)
	expect(filled("inner_hoses") and said.error=="Loosen the inner hose nut first.","undo names the nut: "+str(said))
	if not await worked("inner_nut_1",false) or not await worked("inner_nut_1"):return
	expect(asks("inner_hoses")=="gallery_l:low","tight again, the page goes on: "+asks("inner_hoses"))
