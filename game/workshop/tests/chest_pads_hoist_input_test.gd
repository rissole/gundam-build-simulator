extends "res://tests/chest_beam_hoist_input_test.gd"
## Both upper pads by the floor hoist: off the parts trolley and pushed onto their keys from behind, by real input. The
## rest is supplied.

func named() -> String:return "CHEST_PADS_HOIST_INPUT"
## Behind the chest, beside the rails' own way in.
func parking() -> Vector3:return Vector3(-4.2,0,13.6)

func run() -> void:
	if not await begin("chest_covers"):finish(named());return
	hoist=game.equipment.get_equipment("floor_hoist");trolley=game.equipment.get_equipment("parts_trolley");stands=game.equipment.get_equipment("chest_stands")
	too_low="";off=.6;BASE="chest_base";page_title="Upper pads";part="upper pad";brought={"ch-236":2};first=true
	var manual: Array=game.runtime.definition(BASE).manual
	var page: int=manual.find_custom(func(row):return row.title==page_title)
	for before in range(manual.find_custom(func(row):return row.title=="Rib covers"),page):await supplied(BASE,manual[before].slots)
	await supplied(BASE,manual[page].objectives[0].slots)
	var track: Dictionary=game.manual_progress.tracked()
	expect(track.owner==BASE and track.title==page_title,"the manual is at %s: %s %s"%[page_title,track.owner,track.title])
	var heavy: Array=manual[page].slots.filter(func(sid):return game.components.mover(BASE,sid)==hoist)
	expect(heavy.size()==2,"the hoist brings both pads")
	for sid in heavy:
		if not await bring(sid,sid==heavy.back()):finish(named());return
	await supplied(BASE,manual[page].slots)
	expect(game.manual_progress.status(BASE,page)=="done",page_title+" is done")
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish(named())
