extends "res://tests/shroud_input_test.gd"
## A28 from the two HIGH walkways, both flanks at LOW for A29, then the
## final turnover. Supply only through the shroud screws (shroud_input_test).

func run() -> void:
	if await closures_ready() and await bolted_shroud():await bridge_and_rails()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("BRIDGE_INPUT")

func bolted_shroud() -> bool:
	var error: String=stages._transfer(SHROUD)
	if error.is_empty():
		stages.supply_rig(crane,false)
		stages._fill(LEG,stages._slots(LEG,[SHROUD]))
		error=stages._park()
	expect(error.is_empty() and game.model.milestone(LEG,"shroud_secured"),"supplied through the shroud screws: "+error)
	return error.is_empty()

func bridge_and_rails() -> void:
	if not await drawers(["washer","s-24090","h-24070"]):return
	if not await pair("bridge","l","washer","s-24090","lg-430"):return
	await saved([1,1],func(loaded):return not loaded.model.assemblies[LEG].slots["bridge/bolt_4"].is_empty() and loaded.model.assemblies[LEG].slots["bridge/washer_1"].is_empty(),"the bridge panel fastened at one end")
	if not await pair("bridge","r","washer","s-24090"):return
	for side in ["r","l"]:
		if not await grab_rail("outer_grab" if side=="r" else "inner_grab",side):return
	expect(asks("inner_grab")=="roll:0" and game.model.milestone(LEG,"structural_ready"),"the completed leg can turn front up")
	if not await whole_roll(-1,"return the armoured leg"):return
	expect(asks("inner_grab")=="lift:down","the chain next")
	if not await whole_chain(-1,"lower the armoured leg"):return
	expect(asks("inner_grab")=="clamps:grab" and rail.kit_error("hip",-1)=="Close the leg clamps first.","the leg stays supported when the hip clamp is tried first")
	if not await clamps("clamps_left","leg back on the clamps","Close"):return
	expect(asks("inner_grab")=="headstock:park","let go at the hip")
	if not await whole_wheel(-1,"park the hip clamp"):return
	expect(asks("inner_grab")=="done" and rail.can_construct(),"clamps hold the fitted leg for docking")
	expect(game.model.integrity_errors().is_empty() and couplings().open_error(LEG).is_empty(),"connections intact after turning over")

func grab_rail(sid: String, side: String) -> bool:
	pin_slot(sid);await frames(3)
	expect(asks(sid)=="fit","the rail fits from LOW")
	if not await take_from_bin("lg-470") or not await onto(side,sid) or not await seated(sid):return false
	for n in [1,2]:
		driver.select_kind("washer");await frames(2)
		if not await walked_fit(sid+"/washer_"+str(n)):return false
		driver.select_kind("h-24070");await frames(2)
		if not await walked_fit(sid+"/bolt_"+str(n)):return false
	return true
