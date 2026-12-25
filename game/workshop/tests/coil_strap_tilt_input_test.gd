extends "res://tests/kit/core_bench_input.gd"
## The first coil's straps on stand A by real input. The middle one's seat is under the outer
## winding from every place along the bench: its refusal asks for the stand to be tilted and
## lights the TILT wheel, never for a step aside, and tilting by that wheel lets it be fitted.
const COIL = "core_coil_1"
const STRAP = "PC-313__002"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	await begin()
	await supply(COIL,"prep",game.runtime.definition(COIL).manual.size()-1)
	var kind: String=game.model.slot_definition(COIL,STRAP).accepts
	game.components.collect(kind);game.selected_kind=kind
	var said:={}
	for along in [-1.2,-.9,-.6,-.3,0.0,.3,.6,.9,1.2]:
		await aim("along the bench",game.components.slot_point(COIL,STRAP),front("prep",along))
		if target().get("sid","")==STRAP:said[game.components.access()]=true
	expect(said.keys()==["Tilt the stand"],"every place along the bench says how to see its seat: "+str(said.keys()))
	await aim("before the stand",game.components.slot_point(COIL,STRAP),front("prep"))
	expect("Tilt the stand" in shown(),"the prompt: "+shown().replace("\n"," | "))
	for tick in 90:await process_frame
	var wheel: Node3D=game.equipment.get_equipment("work_stands").tilt_control("prep").node
	var guide: Node=game.manual_control_guidance
	expect(wheel in guide.visible_controls or guide.marked==wheel,"read for a moment, it lights the TILT wheel: "+str(guide.visible_controls)+str(guide.marked))
	await turn_to("prep","tilt",PI)
	await fit(COIL,STRAP)
	finish("COIL_STRAP_TILT_INPUT")
