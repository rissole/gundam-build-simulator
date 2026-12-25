extends "res://tests/calf_armour_input_test.gd"
## The second half of calf_armour_input_test: the outer shell and hatch on the
## live game, with the stays, the inner shell and the inner hatch supplied.

func run() -> void:
	if await start("left_leg_build"):
		bind();driver=PlayerDriver.new(game)
		if dock(carrier) and await supplied() and inner_supplied():
			await supply(rail,{"gallery_l":"stow","gallery_r":"stow"})
			if await outer():drawn_once(36)
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("CALF_ARMOUR_OUTER_INPUT")

## The inner shell on by its crane trip, then everything else of the calf's inner side.
func inner_supplied() -> bool:
	stages._fill(LEG,stages.hand_slots(LEG).filter(func(sid):return "_calf_stay" in sid))
	var error: String=stages._transfer("inner_shell")
	if error.is_empty():
		stages._fill(LEG,stages.hand_slots(LEG).filter(func(sid):return on_calf(sid) and not _outer(sid)))
		error=stages._park()
	# The leg is left as the hand fitting leaves it, front up on its clamps.
	if error.is_empty():error=stages.turn_front_up(rail)
	var off: Array=game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return on_calf(sid) and filled(sid)==_outer(sid))
	expect(error.is_empty() and off.is_empty(),"supplied: the calf's stays and inner side: "+error+str(off))
	return error.is_empty() and off.is_empty()

## What outer() fits: the outer shell, its hatch and the hatch's pin.
func _outer(sid: String) -> bool:return sid.begins_with("outer_shell") or sid.begins_with("outer_hatch")
