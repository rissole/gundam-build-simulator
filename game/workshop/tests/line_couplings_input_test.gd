extends "res://tests/manifold_input_test.gd"
## The inner hoses' ride on the live game, by real input, the last part of the thigh's pipes, hoses and
## harness: up to HIGH with the hoses in the pocket, the pipe nuts and the hose nuts wound on by hand; a
## save with one nut half wound; a nut loosened and tightened again; and down.

func run() -> void:
	await ride_up()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("LINE_COUPLINGS_INPUT")

func ride_up() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]) or not knee_done():return
	stages._fill(LEG,["propellant_pipes","hydraulic_pipes","thigh_harness"])
	expect(couplings().request("harness_ring").is_empty() and asks("inner_hoses")=="gallery_l:high","the pipes and harness on, the page asks for the walkway up: "+asks("inner_hoses"))
	var lever: Vector3=rail.kit.stand("walkway_l")
	if not await pocketed("lg-502-b") or not await up_stair("l",Vector3(lever.x,0,lever.z)) or not await throw_walkway("l",2,"up over the leg"):return
	expect(asks("inner_hoses")=="pipe_nuts","up there it asks for the pipe nuts first: "+asks("inner_hoses"))
	await look_again()
	if not await worked("pipe_nut_1") or not await worked("pipe_nut_2"):return
	driver.select_kind("lg-502-b");await frames(2)
	if not await seated("inner_hoses"):return
	expect(asks("inner_hoses")=="inner_nuts","then for the hoses and their nuts: "+asks("inner_hoses"))
	if not await worked("inner_nut_1") or not await worked("inner_nut_2",true,false):return
	await saved([2,1],func(loaded):
		var lines=loaded.equipment.get_equipment("line_couplings")
		return lines.made.inner_nut_1 and lines.made.pipe_nut_2 and lines.made.harness_ring and not lines.made.inner_nut_2 and not lines.made.inner_end_1,"one nut half wound, the player up on the walkway")
	if not await worked("inner_nut_2"):return
	var said: Dictionary=game.equipment.undo(LEG)
	expect(filled("inner_hoses") and said.error=="Loosen the inner hose nut first.","undo names the nut: "+str(said))
	if not await worked("inner_nut_1",false) or not await worked("inner_nut_1"):return
	expect(couplings().action_error("inner_end_1")=="Lower the walkways from HIGH first.","the hose ends wait for the leg front up: "+couplings().action_error("inner_end_1"))
	if not await down("inner_hoses","l"):return
	expect(asks("inner_hoses")=="done" and asks("thigh_harness")=="done" and rail.kit_error("roll",-1).is_empty(),"all the pages stay done and the leg may turn: %s"%asks("inner_hoses"))
