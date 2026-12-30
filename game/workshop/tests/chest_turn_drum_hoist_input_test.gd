extends "res://tests/chest_beam_hoist_input_test.gd"
## Supply up to the load. Use the shared rack pickup, turn and lowering checks.
func run() -> void:await place_load_on_joint(3)

func place_load_on_joint(page: int) -> void:
	if not await begin("chest_turn"):finish(named());return
	BASE="chest_turn"
	hoist=game.equipment.get_equipment("floor_hoist")
	trolley=game.equipment.get_equipment("parts_trolley")
	var fork: Node = game.equipment.get_equipment("socket_fork")
	var manual: Array=game.runtime.definition(BASE).manual
	for n in page+1:
		game.manual_progress.pin(BASE,n)
		for row in manual[n].objectives:
			if row.op=="operate":fork.work(BASE,row.command)
			elif n==page and game.components.mover(BASE,row.slots[0])==hoist:
				await frames(5)
				first=false
				part="drum" if page==3 else "long plate"
				page_title=manual[page].title
				too_low=""
				off=.84
				expect(await bring(row.slots[0],true),outcome())
				finish(named())
				return
			else:Staging.fill(game,BASE,row.slots)
	expect(false,"no load")
	finish(named())

func named() -> String:return "CHEST_TURN_HOIST_INPUT"

func outcome() -> String:return "load seated and unhooked"
