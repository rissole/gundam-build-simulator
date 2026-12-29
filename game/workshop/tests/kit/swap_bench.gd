extends "res://tests/kit/leg_engine_bench.gd"
## A finished copy taken with E while something is in the hands, from the floor in front of it. A part
## the copy has no use for: refused before anything moves, or left in the hands by a copy of small pieces
## only. A slot that stays shut: the swap never happened. A part it wants: that goes in with the rest.
## After each the game is saved and loads again.
## Only the first build, and the second on its stand, are supplied.
const Finished = preload("res://scripts/finished_copy.gd")
## The slots the copy fills, none for all.
var filled_slots: Array = []

func hung_up(id: String) -> void:
	var error: String = game.automation.suspend_at_station(id,game.runtime.definition(id).only_station)
	expect(error.is_empty(),"setup: "+id+" hangs on its stand: "+error)

func built(id: String) -> void:
	var error: String = Stages.new(game).fill_whole(id)
	expect(error.is_empty() and game.model.milestone(id,"ready"),"setup: "+id+" is built: "+error)

## `machine` offers the copy of `second`, whose `slots` it fills (none: all).
func swaps(machine: String, second: String, feet: Callable, slots: Array = []) -> void:
	build = second
	filled_slots = slots
	var rig: Node = game.equipment.get_equipment(machine)
	await frames(6)
	expect(_offers(rig).size() == 1,second+": a finished one is offered")
	if _offers(rig).is_empty():return
	var wanted := _still()
	expect(not wanted.is_empty(),second+": "+str(wanted.values().reduce(func(a,b):return a+b,0))+" pieces to come")
	var small: bool = wanted.keys().all(func(kind):return game.model.definitions.parts[kind].carry_class == "pocket")
	if not small:await unrelated(rig,feet,wanted)
	await cut_short(rig,feet)
	if small:await beside_it(rig,feet,wanted)
	else:await with_its_own(rig,feet,wanted)

func _offers(rig: Node) -> Array:
	return rig.controls().filter(func(entry):return entry.action == "swap:"+build)

func at_copy(rig: Node, feet: Callable) -> void:
	# The flare's is offered below its neck when something is in the hands, where the player looks at it.
	if build.begins_with("booster_chamber"):await aim("at the flare for "+build,game.runtime.node(build).global_position+Vector3.UP*.29,feet.call(_offers(rig)[0].point))
	await aim("at the finished copy for "+build,_offers(rig)[0].point,feet.call(_offers(rig)[0].point))
	var title: String = _offers(rig)[0].get("title",_offers(rig)[0].get("label",""))
	expect(shown().begins_with(title) and key_line() == "E Swap" or key_line().is_empty() and not shown().is_empty(),"the copy is aimed at: "+shown().replace("\n"," | ")+" '"+key_line()+"'")

## Everything a swap may touch: the pieces, the pockets, the hands and the machines.
func state() -> String:
	return JSON.stringify([game.model.capture(),game.equipment.capture(),is_instance_valid(game.components.held_body),game.loose.keys()])

func press() -> void:
	game.hud.toast_time = 0
	driver.tap(KEY_E)
	await frames(5)

func in_hands(kind: String) -> void:
	game.components.collect(kind)
	await frames(3)
	expect(game.model.items.get(game.model.held_item(),{}).get("kind","") == kind,"setup: a "+kind+" is in the hands")

func hand_kinds() -> Array:
	return game.bins.keys().filter(func(id):return game.model.definitions.parts.get(id,{}).get("carry_class","") in ["hand","two_hand"] and game.model.count_at(id,"bin") > 0)

func unrelated(rig: Node, feet: Callable, wanted: Dictionary) -> void:
	var kinds: Array = hand_kinds().filter(func(id):return not wanted.has(id))
	await in_hands(kinds[0])
	await at_copy(rig,feet)
	# A large part at the flare is told what its neck waits for instead: no Swap either.
	var refused: bool = shown().ends_with("Hands full") or build.begins_with("booster_chamber") and shown() == "Throat ring first"
	expect(refused,"with a "+kinds[0]+" in the hands the prompt says so: "+shown().replace("\n"," | "))
	var before := state()
	await press()
	expect(state() == before and key_line().is_empty() and not shown().is_empty(),"E isn't offered, and pressed all the same it moves nothing")
	await loads("refused with full hands")
	# Back in stock: dropped here it could lie before the copy.
	game.components.drop(true)
	await frames(6)

## One slot stays shut, which nothing asked beforehand knows of.
func cut_short(rig: Node, feet: Callable) -> void:
	var all: Dictionary = game.runtime.definition(build).slots
	var sid: String = all.keys().filter(func(id):return not all[id].has("assembly") and str(game.model.assemblies[build].slots[id]).is_empty() and (filled_slots.is_empty() or id in filled_slots)).back()
	# The last of a kind in a pocket: used up, its pocket must come back too.
	var small: Array = _still().keys().filter(func(kind):return game.model.definitions.parts[kind].carry_class == "pocket" and game.model.count_at(kind,"pocket") == 0)
	expect(game.model.transfer(small[0],"bin","pocket") != "" and game.model.count_at(small[0],"pocket") == 1,"setup: a single "+small[0]+" is in a pocket")
	await at_copy(rig,feet)
	var before := state()
	var drawn: int = game.assembly_node(build).get_child_count()
	all[sid].requires_state = {"owner":build,"slot":sid}
	await press()
	all[sid].erase("requires_state")
	expect((toast().ends_with(" missing") or toast().ends_with(" first")) and toast().split(" ").size() <= 5,"a swap that can't be finished says what is missing: '"+toast()+"'")
	expect(state() == before and game.assembly_node(build).get_child_count() == drawn,"and leaves everything as it was")
	expect(_offers(rig).size() == 1 and game.model.integrity_errors().is_empty(),"the copy is still offered, nothing counts as built")
	await loads("cut short")

func beside_it(rig: Node, feet: Callable, wanted: Dictionary) -> void:
	var kind: String = hand_kinds().filter(func(id):return not wanted.has(id))[0]
	await in_hands(kind)
	await at_copy(rig,feet)
	await press()
	expect(toast().is_empty() and _still().is_empty() and game.model.integrity_errors().is_empty(),"small pieces go in with a "+kind+" in the hands: '"+toast()+"'")
	expect(game.model.items.get(game.model.held_item(),{}).get("kind","") == kind and is_instance_valid(game.components.held_body),"which stays in them")
	await loads("swapped with full hands")
	game.components.drop(true)
	await frames(6)

func with_its_own(rig: Node, feet: Callable, wanted: Dictionary) -> void:
	var own: Array = hand_kinds().filter(func(id):return wanted.has(id))
	if not own.is_empty():await in_hands(own[0])
	await at_copy(rig,feet)
	await press()
	expect(toast().is_empty() and _still().is_empty() and game.model.integrity_errors().is_empty(),"with a %s in the hands E makes it whole: '%s'"%["nothing" if own.is_empty() else own[0],toast()])
	expect(not game.model.hands_occupied() and not is_instance_valid(game.components.held_body),"and the hands are empty")
	await loads("swapped")

## What the copy has yet to fill, by kind.
func _still() -> Dictionary:return Finished.new(game,filled_slots)._needed(build)

## The save the player makes now loads whole.
func loads(when: String) -> void:
	var file := "user://swap-%d.json"%OS.get_process_id()
	game.save.path = file
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,file)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),when+": saved, it loads again: "+error+" "+"; ".join(differences).left(300))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(file)
	game.save.path = ""
	await frames(2)
