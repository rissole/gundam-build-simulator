extends "res://tests/axle_build_test.gd"
## The service bed comes up out of the floor by itself: not under a player who stands on its lids, nor
## under a part that lies there, and nobody falls in while it is open. Then the second axle: stood on
## the block by hand and swapped for a finished one, which is there again after a load.
const SECOND := "booster_axle_2"
var bed: Node3D

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_axles"))
	machine = game.equipment.get_equipment("axle_nut")
	bed = game.equipment.get_equipment("engine_bed")
	await comes_up()
	# Setup only: the first axle stands finished.
	var stages := Stages.new(game)
	expect(machine.controls().is_empty(),"no swap before the first axle is built")
	stages._on_stand(AXLE);stages._fill(AXLE)
	await frames(6)
	expect(machine.finished(AXLE) and tracked() == [SECOND,0],"setup: the first axle, and the manual asks for the second: "+str(tracked()))
	work_on(SECOND)
	if await hung(SECOND) and await stocked():await swapped()
	expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish("AXLE_SWAP")

func on_floor() -> bool:return absf(game.player.global_position.y) < .06

func comes_up() -> void:
	var hole: Array = bed.data.holes[0]
	var middle := Vector3((hole[0]+hole[1])/2,.025,(hole[2]+hole[3])/2)
	bed._move(0.0)
	await frames(2)
	await aim("on the bed's lids",middle+Vector3(0,.6,1.2),middle)
	var shut: float = bed.way
	await frames(30)
	expect(shut < .02 and bed.way == shut and bed.blocked_reason == "Step back" and on_floor(),"it waits for the player on its lids: %.2f '%s' %.3f"%[bed.way,bed.blocked_reason,game.player.global_position.y])
	expect(game.station_error("axle_1",AXLE) == "Still moving","and its places wait for it: "+game.station_error("axle_1",AXLE))
	var off := Vector3(hole[1]+.8,.025,middle.z)
	await aim("beside the lids",middle+Vector3(0,.3,0),off)
	await frames(30)
	expect(bed.way > 0.0 and bed.blocked_reason.is_empty(),"clear of them, they open: %.2f '%s'"%[bed.way,bed.blocked_reason])
	# Back over the open well: it stops, and the floor still carries.
	await aim("over the open well",middle+Vector3(0,.6,1.2),middle)
	await frames(30)
	var stopped: float = bed.way
	expect(bed.blocked_reason == "Step back" and on_floor(),"over the open well it stops again, and nobody falls in: '%s' %.3f"%[bed.blocked_reason,game.player.global_position.y])
	await frames(20)
	expect(bed.way == stopped,"it stays as it is")
	await aim("beside the well",middle+Vector3(0,.3,0),off)
	await frames(560)
	expect(bed.way == 1.0 and not bed.moving and is_zero_approx(bed.plate.position.y),"and it comes all the way up: %.2f"%bed.way)
	expect(game.station_error("axle_1",AXLE).is_empty(),"the block takes an axle: "+game.station_error("axle_1",AXLE))

func lit() -> bool:return game.manual_control_guidance.visible_controls == [game.assembly_node(SECOND)]

func at_axle() -> void:
	var middle: Vector3 = game.assembly_node(SECOND).global_position
	await aim("by the axle block, at the bare second axle",middle,Vector3(middle.x,.025,FRONT+.6))
	await frames(6)

## The page's first piece lies in a pocket already: with it picked its place is lit, with another pocket the finished axle.
func stocked() -> bool:
	await at_axle()
	expect(lit(),"with empty pockets the finished axle is lit")
	var key: String = game.runtime.definition(SECOND).manual[0].slots[0]
	if not await taken(key):return false
	await at_axle()
	expect(game.selected_kind == "bp-204" and not lit(),"the key picked, the finished axle is dark: "+str(game.selected_kind))
	driver.tap(KEY_0);await frames(6)
	expect(str(game.selected_kind).is_empty() and game.model.pockets.has("bp-204") and lit(),"another pocket picked, it is lit again: "+str(game.selected_kind))
	return true

func swapped() -> void:
	await frames(6)
	var offers: Array = machine.controls()
	expect(offers.size() == 1 and offers[0].action == "swap:"+SECOND and game.manual_control_guidance.visible_controls == [game.assembly_node(SECOND)],"a finished one is offered and lit: "+str(offers.map(func(entry):return entry.action)))
	if offers.is_empty():return
	await aim("by the axle block, at the bare second axle",offers[0].point,Vector3(offers[0].point.x,.025,FRONT+.6))
	expect(aimed("equipment","action","swap:"+SECOND) and key_line() == "E Swap" and "Finished axle" in shown(),"E swaps it: "+told()+" '"+key_line()+"' "+shown().replace("\n"," | "))
	driver.tap(KEY_E);await frames(6)
	expect(machine.finished(SECOND) and tracked() == ["booster_fuel_plug_1",0] and toast().is_empty(),"it is finished, and the manual goes on: "+str(tracked())+toast())
	expect(at(SECOND) == "station:axle_2","it stands on the block: "+at(SECOND))
	path = "user://axle-swap-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty() and loaded.equipment.get_equipment("engine_bed").way == 1.0,"both axles are the same after a load: "+error+" "+"; ".join(differences))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(2)
