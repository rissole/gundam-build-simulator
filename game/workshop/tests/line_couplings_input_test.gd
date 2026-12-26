extends "res://tests/manifold_input_test.gd"
## The inner hoses' ride on the live game, by real input, the last part of the thigh's pipes, hoses and
## harness: from empty hands the light is on the hoses' drawer, then on the lever up the stair (it lit the
## lever first, and the drawer once the player was up: 2026-12-26); up to HIGH with the hoses and clamp in the pocket,
## the pipe nuts and the hose nuts wound on by hand; and down.

func run() -> void:
	await ride_up()
	finish_as("LINE_COUPLINGS_INPUT")

func ride_up() -> void:
	if not await readied():return
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return "inner_hoses" in page.get("slots",[])));await frames(3)
	var lit:=lights()
	expect(asks("inner_hoses")=="gallery_l:high" and lit.shelves==["lg-502-b","lg-520-c","w-12","h-12030"] and lit.levers.is_empty(),"with empty hands the light is on the hoses' drawer, not on the lever up the stair: %s"%lit)
	if not await pocketed("lg-502-b") or not await pocketed("lg-520-c"):return
	for kind in ["w-12","h-12030"]:game.model.stock_pocket(kind)
	await frames(3)
	lit=lights()
	expect(lit.shelves.is_empty() and lit.levers==["leg_rail kit:walkway_l"],"the hoses and clamp in the pocket, it goes to the lever: %s"%lit)
	var lever: Vector3=rail.kit.stand("walkway_l")
	if not await up_stair("l",Vector3(lever.x,0,lever.z)) or not await throw_walkway("l",2,"up over the leg"):return
	lit=lights()
	expect(asks("inner_hoses")=="pipe_nuts" and lit.shelves.is_empty() and lit.levers==["line_couplings pipe_nut_1","line_couplings pipe_nut_2"],"up there it asks for the pipe nuts first, both lit: %s %s"%[asks("inner_hoses"),lit])
	await look_again()
	if not await worked("pipe_nut_1") or not await worked("pipe_nut_2"):return
	driver.select_kind("lg-502-b");await frames(2)
	if not await seated("inner_hoses"):return
	driver.select_kind("lg-520-c");await frames(3)
	if not await seated("rear_pipe_clamp") or not await bolted("rear_pipe_clamp",[1,2],"w-12","h-12030"):return
	expect(asks("inner_hoses")=="inner_nuts","then for the hoses and their nuts: "+asks("inner_hoses"))
	if not await worked("inner_nut_1") or not await worked("inner_nut_2"):return
	expect(couplings().action_error("inner_end_1")=="Lower the walkways from HIGH first.","the hose ends wait for the leg front up: "+couplings().action_error("inner_end_1"))
	if not await down("inner_hoses","l"):return
	expect(asks("inner_hoses")=="done" and asks("thigh_harness")=="done" and rail.kit_error("roll",-1).is_empty(),"all the pages stay done and the leg may turn: %s"%asks("inner_hoses"))

## Supplied: the leg rear up, both knee cylinders in, the pipes and the harness on.
func readied() -> bool:
	if not await start("left_leg_build"):return false
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]) or not knee_done():return false
	stages._fill(LEG,["propellant_pipes","hydraulic_pipes","thigh_harness"])
	var error: String=couplings().request("harness_ring")
	expect(error.is_empty(),"supplied: the pipes and harness on: "+error)
	return error.is_empty()
