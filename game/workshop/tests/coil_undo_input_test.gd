extends "res://tests/kit/core_bench_input.gd"
## Z with a coil's winding dial, its stand's TURN or TILT or a lead's lock knob
## aimed at undoes that build's last step, not the manual's: by real aim and keys, with coil 2's
## terminals half fitted (the manual's step), coil 3 part wound, and a lead with
## one lock open.
const STEP = "core_coil_2"
const WOUND = "core_coil_3"
const LEAD = "core_lead_1"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await frames(4)
	await half_a_page()
	await clip_strip(WOUND)
	await at_dial("prep")
	await wind(WOUND,"inner",2.3)
	await at_the_dial()
	await at_twelve()
	await at_the_tilt()
	await at_a_knob()
	finish("COIL_UNDO_INPUT")

## Setup: coil 2 on stand C, further on than coil 3 will be, or the manual would
## move to coil 3: wound, with the first part of its terminals page.
func half_a_page() -> void:
	expect(game.automation.suspend_at_station(STEP,"prep3").is_empty(),"setup: coil 2 hangs on stand C")
	var fitted: Array = []
	for page in 5:fitted.append_array(page_slots(STEP,page))
	Staging.fill(game,STEP,fitted+page_slots(STEP,5).slice(0,1))
	game.refresh_assembly_collision(STEP)
	await frames(4)
	expect(filled(STEP,page_slots(STEP,5)[0]) and not filled(STEP,page_slots(STEP,5)[1]),"setup: coil 2's terminals page is half fitted")

func manual_step() -> String:return str(game.manual_progress.tracked().get("owner",""))

func at_the_dial() -> void:
	var strip: String = page_slots(WOUND,2)[0]
	var item: String = game.model.assemblies[WOUND].slots[strip]
	await at_dial("prep")
	expect(target().get("action","") == "wind:prep" and manual_step() == STEP,"setup: coil 3's dial is aimed at with the manual on coil 2: "+str(target().get("action",""))+" "+manual_step())
	var other: Dictionary = game.model.assemblies[STEP].duplicate(true)
	driver.tap(KEY_Z)
	await frames(4)
	expect(not filled(WOUND,strip) and game.model.items[item].location == "bin" and winder.turns_of(WOUND,"inner") == 0.0,"Z at coil 3's dial takes coil 3's layer off: %.2f turns left"%winder.turns_of(WOUND,"inner"))
	expect(game.model.assemblies[STEP] == other,"and leaves coil 2 alone")

## Wound to twelve, the same dial is a drag again; Z still means the coil on it.
func at_twelve() -> void:
	var strip: String = page_slots(WOUND,2)[0]
	Staging.fill(game,WOUND,[strip])
	winder._set_turns(WOUND,"inner",11.0)
	await frames(4)
	await at_dial("prep")
	await wind(WOUND,"inner",12.0)
	await frames(4)
	expect(winder.turns_of(WOUND,"inner") == 12.0 and target().get("action","") == "turn:prep" and manual_step() == STEP,"setup: coil 3's layer reaches twelve and its dial drags, the manual on coil 2: "+str(target().get("action",""))+" "+manual_step())
	var other: Dictionary = game.model.assemblies[STEP].duplicate(true)
	driver.tap(KEY_Z)
	await frames(4)
	expect(not filled(WOUND,strip) and winder.turns_of(WOUND,"inner") == 0.0,"Z at the same dial takes coil 3's layer off")
	expect(game.model.assemblies[STEP] == other,"and leaves coil 2 alone")
	# The reel's stand is that coil's too.
	Staging.fill(game,WOUND,[strip])
	await frames(4)
	await at_dial("prep2")
	expect(winder.reel_stand(WOUND) == "prep2" and target().get("action","") == "turn:prep2" and manual_step() == STEP,"setup: the TURN under coil 3's reel is aimed at with the manual on coil 2: "+str(target().get("action",""))+" "+manual_step())
	driver.tap(KEY_Z)
	await frames(4)
	expect(not filled(WOUND,strip) and game.model.assemblies[STEP] == other,"Z there takes coil 3's layer off and leaves coil 2 alone")

func at_the_tilt() -> void:
	var last: String = game.model.assemblies[WOUND].history.back().slot
	await aim("at the front of the bench, at the stand's TILT",work.stands.prep.wheel.global_position,front("prep"))
	expect(target().get("action","") == "tilt:prep" and manual_step() == STEP,"setup: coil 3's TILT is aimed at with the manual on coil 2: "+str(target().get("action",""))+" "+manual_step())
	var other: Dictionary = game.model.assemblies[STEP].duplicate(true)
	driver.tap(KEY_Z)
	await frames(4)
	expect(not filled(WOUND,last),"Z at its TILT takes coil 3's last part off: "+last)
	expect(game.model.assemblies[STEP] == other,"and leaves coil 2 alone")

func at_a_knob() -> void:
	await supply(LEAD,"prep2",2)
	var lock: Dictionary = knobs(LEAD)[0]
	winder._set_lock(LEAD,lock.name,0.0)
	await frames(2)
	await aim_knob(LEAD,lock)
	expect(manual_step() == STEP,"setup: the manual is still on coil 2: "+manual_step())
	var last: String = game.model.assemblies[LEAD].history.back().slot
	var steps: int = game.model.assemblies[LEAD].history.size()
	var other: Dictionary = game.model.assemblies[STEP].duplicate(true)
	driver.tap(KEY_Z)
	await frames(4)
	expect(not filled(LEAD,last) and game.model.assemblies[LEAD].history.size() == steps-1,"Z at the lead's knob takes the lead's last part off: "+last)
	expect(game.model.assemblies[STEP] == other,"and leaves coil 2 alone")
