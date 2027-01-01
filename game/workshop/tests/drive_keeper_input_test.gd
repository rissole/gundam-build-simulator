extends "res://tests/keeper_rope_input_test.gd"
## Shoulder drive 1's lower keeper, hidden behind the arm as the hinge keepers were behind
## their brackets: lit and fitted from the front rope beside the shoulder by keys and mouse.
## The right arm mirrors the left; its own page is walked by cue_right_arm_1 and _2. Supplied: the
## arm's delivery and the parts fitted before.
const DRIVE_ROPES={"left":"front_l_9.3","right":"front_r_16.7"}

func run() -> void:
	if await start("left_arm"):await drive("left")
	finish_as("DRIVE_KEEPER_INPUT")

## The arm hung on its shoulder with everything before drive 1's lower keeper fitted.
func drive(side: String) -> void:
	hang()
	var sid: String=side+"_arm/drive_1_b_keeper"
	var rail: Node=game.equipment.get_equipment("leg_rail")
	var error: String=stages.index_to(rail,rail.spec.lanes.parking) if side=="left" else ""
	if error.is_empty():error=stages._transfer("cassette" if side=="left" else "right_arm_store")
	if error.is_empty():error=stages._park()
	if error.is_empty():error=stages._transfer(side+"_arm")
	var before: Array=game.equipment.get_equipment(side+"_shoulder").spec.structural_slots
	if error.is_empty():
		stages._fill(OWNER,before.slice(0,before.find(sid)).filter(func(each):return each!=side+"_arm"))
		error=await rider_away()
	if error.is_empty():error=stages.gantry_front("upper",false)
	expect(error.is_empty() and not str(game.model.assemblies[OWNER].slots[side+"_arm/drive_1_b_pin"]).is_empty(),"supplied: the %s arm up to its first drive's lower pin, the upper gantry shut: %s"%[side,error])
	if not error.is_empty():return
	stock([sid])
	await lit(DRIVE_ROPES[side],sid)
	if await clip_in(DRIVE_ROPES[side]) and await fit(sid):await climb_out()
