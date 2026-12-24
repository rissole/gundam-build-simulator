extends "res://tests/calf_armour_input_test.gd"
## The engine cradle's crane trip on the live game, with the left leg raised and rolled rear
## up (design/legs/turnover.md): what the crane and the bolt holes say before the leg is
## turned, the ride flown on held keys from the shelf top down onto the leg, saves with the
## cradle on the hook and half bolted, its bolts by real aim and clicks from the HIGH
## walkways, what holds the rig still meanwhile, and the leg turned back with the bolts in.
## The turns themselves are supplied (leg_rig_input_test works the controls). Slice L3b
## extends this to the whole trip by hand, with the heat shield and the front stays.
const CRADLE="engine_cradle"
const HOLES=["engine_cradle/washer_1","engine_cradle/bolt_1","engine_cradle/washer_4","engine_cradle/bolt_4"]
var flown_saves:=0
var scene: Array

func run() -> void:
	await trip()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("REAR_UP_RIDE")

func trip() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game)
	if not dock(carrier) or not supplied(["shin","fork","spar","inner_cheek"]):return
	expect(crane.next_route()==CRADLE and asks(CRADLE)=="headstock:grip","the cradle is the next trip, and its page starts at the leg rig: "+crane.next_route()+", "+asks(CRADLE))

	# Lying front up: the crane and the bolt holes ask for the leg rig, the shells for the cradle.
	expect(crane._ready_error(CRADLE)=="Close the hip clamp first.","the crane asks for the hip clamp first: "+crane._ready_error(CRADLE))
	expect(HOLES.all(func(sid):return game.equipment.slot_state_error(LEG,sid)=="Close the hip clamp first."),"and so do the cradle's holes: "+game.equipment.slot_state_error(LEG,HOLES[0]))
	expect(crane._ready_error("inner_shell").begins_with("Fit the LG-440 · Engine cradle before"),"the calf shell waits for the cradle: "+crane._ready_error("inner_shell"))
	# The page's rows in turn; the crane names the same control, or the next that goes.
	var error: String=""
	for step in [["headstock:grip",func():return stages.head_stroke(rail,"grip"),"Release the leg clamps first."],["clamps:release",func():return stages.command(rail,"clamps"),"Raise the leg and roll it rear up first."],
			["lift:up",func():return stages.jog(rail,"lift+"),"Roll the leg rear up first."],["roll:180",func():return stages.jog(rail,"roll+"),"Raise the walkways to HIGH first."],
			["gallery_l:high",func():return stages.gallery_to(rail,"gallery_l",2),"Raise the walkways to HIGH first."],["gallery_r:high",func():return stages.gallery_to(rail,"gallery_r",2),""]]:
		expect(asks(CRADLE)==step[0],"the page asks for %s: %s"%[step[0],asks(CRADLE)])
		error=step[1].call()
		expect(error.is_empty() and crane._ready_error(CRADLE)==step[2],"after %s the crane says \"%s\": %s%s"%[step[0],step[2],error,crane._ready_error(CRADLE)])
		var hole: String=game.equipment.slot_state_error(LEG,HOLES[0]);var turned: bool=step[0].begins_with("roll") or step[0].begins_with("gallery")
		expect(hole==("" if turned else step[2]),"and the holes \"%s\""%hole)
	expect(asks(CRADLE)=="ride_call","then for the crane: "+asks(CRADLE))
	error=stages.gallery_to(rail,"gallery_r",1)
	expect(error.is_empty() and crane._ready_error(CRADLE)=="Raise the walkways to HIGH first.","one walkway left LOW holds it: "+error+crane._ready_error(CRADLE))
	stages.gallery_to(rail,"gallery_r",2)
	var seat: Transform3D=game.components.slot_pose(LEG,CRADLE);var lands: Transform3D=preload("res://scripts/hangar_layout.gd").authored_pose(crane.tasks[CRADLE].receiver_pose)
	expect(seat.origin.distance_to(lands.origin)<.001 and seat.basis.is_equal_approx(lands.basis),"it lands exactly on its seat on the turned leg: "+str(seat.origin-lands.origin))

	# The ride, straight from the console (along the lane first, the crane meets the stairs);
	# the cradle hangs over the hall in the first save.
	if not await ride_route(CRADLE):return
	expect(flown_saves==1,"a save with the cradle on the hook")
	expect(filled(CRADLE) and not crane.secured(),"the leg holds the cradle before its bolts")
	for control in [["roll",-1],["lift",-1],["walkway_l",2],["walkway_r",2]]:
		expect(rail.kit_error(control[0],control[1])=="Secure the Engine cradle before moving the rig.","unbolted, it holds %s: %s"%[control[0],rail.kit_error(control[0],control[1])])
	expect(HOLES.all(func(sid):return game.equipment.slot_state_error(LEG,sid).is_empty()),"its holes are open")
	scene=await looked(NEAR)
	if not await cradle_bolt(1) or not await cradle_bolt(2):return
	await saved(func(slots):return not str(slots["engine_cradle/bolt_2"]).is_empty() and str(slots["engine_cradle/washer_3"]).is_empty(),"half bolted")
	if not await cradle_bolt(3) or not await cradle_bolt(4):return
	expect(crane.secured(),"four washers and four bolts secure the cradle")
	refuses_undo("rear up")
	var latches=game.equipment.get_equipment("shin_latches")
	expect(latches.action_error("clamp_2")=="Lower the walkways from HIGH first.","a harness latch waits for the leg to come down: "+latches.action_error("clamp_2"))

	# The filled holes let the leg turn back, and stay filled.
	for step in [["gallery_l:low",func():return stages.gallery_to(rail,"gallery_l",1)],["gallery_r:low",func():return stages.gallery_to(rail,"gallery_r",1)],
			["roll:0",func():return stages.jog(rail,"roll-")],["lift:down",func():return stages.jog(rail,"lift-")]]:
		expect(asks(HOLES[1])==step[0],"the page asks for %s: %s"%[step[0],asks(HOLES[1])])
		error=step[1].call()
		expect(error.is_empty(),"the leg goes back front up with the cradle on, %s: %s"%[step[0],error])
	expect(asks(HOLES[1])=="done" and rail.roll_deg==0 and rail.roll_height_m==0,"and the page is done: "+asks(HOLES[1]))
	stages.gallery_to(rail,"gallery_r",0)
	expect(asks(HOLES[1])=="done","a walkway stowed later doesn't ask for it again: "+asks(HOLES[1]))
	expect(game.equipment.state_gate_errors().is_empty() and crane.secured(),"and the bolts are no contradiction there")
	refuses_undo("front up")
	expect(crane.next_route()=="inner_shell" and asks("outer_calf_stay")=="fit","the calf is next: "+crane.next_route())
	expect(latches.action_error("clamp_2").is_empty(),"and works again with the leg on its hip and foot clamps: "+latches.action_error("clamp_2"))
	drawn_cradle()

## A ridden load stays where it landed, so its bolts do: neither undo sends the player to the crane.
func refuses_undo(at: String) -> void:
	var said: Dictionary=game.equipment.undo(LEG)
	expect(said.handled and said.error=="Leave the engine cradle in place. The crane cannot take it back.",at+", undo says the cradle stays: "+str(said))

## One washer and its bolt, clicked in from a place on a walkway that really sees it.
func cradle_bolt(n: int) -> bool:
	for sid in [["engine_cradle/washer_%d"%n,"lg-w36"],["engine_cradle/bolt_%d"%n,"h-36140"]]:
		game.model.stock_pocket(sid[1]);driver.select_kind(sid[1]);await frames(2)
		if not await fit(sid[0],3,scene):return false
	return true

func fly_legs(legs: Array, label: String) -> bool:
	if not await super(legs,label):return false
	if ride.carrying() and flown_saves==0 and str(legs[0][1])=="the loaded rise":
		flown_saves+=1
		await saved(func(slots):return str(slots[CRADLE]).is_empty(),"on the hook")
	return true

func saved(holds: Callable, at: String) -> void:
	await frames(8)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),"the cradle %s saves: %s"%[at,error])
	var before: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	before.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(loaded.restored_save and differences.is_empty() and loaded.model.integrity_errors().is_empty(),"and loads as it was: "+"; ".join(differences))
	var rig=loaded.equipment.get_equipment("leg_rail")
	expect(rig.roll_deg==180 and rig.gallery_l==2 and rig.gallery_r==2 and holds.call(loaded.model.assemblies[LEG].slots),"rear up with the walkways HIGH")
	loaded.get_parent().free();await frames(2)

## The cradle and its fixed bolts are one part; each fitted washer and bolt is one more.
func drawn_cradle() -> void:
	var on:={}
	for m in game.runtime.node(LEG).find_children("*","MeshInstance3D",true,false):
		var sid: String=str(m.get_meta("slot_id",""))
		if sid.get_slice("/",0)==CRADLE and m.mesh!=null:on[sid]=int(on.get(sid,0))+1
	expect(on.size()==9 and on.values().all(func(n):return n==1),"the cradle and its hardware are drawn once each: "+str(on))
