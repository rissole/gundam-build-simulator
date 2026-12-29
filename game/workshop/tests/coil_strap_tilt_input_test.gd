extends "res://tests/kit/core_bench_input.gd"
## The first coil's straps on stand A by real input. The middle one's seat is under the outer
## winding from every place along the bench: from each the click is offered that brings it round,
## never a step aside, and the next click fits it.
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
		if target().get("sid","")!=STRAP:continue
		await frames(8)
		said[key_line() if not work.offer().is_empty() else game.components.access()]=true
	expect(said.keys()==["Click Bring round"],"every place along the bench offers to bring its seat round: "+str(said.keys()))
	for along in [-.6,0.0,.6]:
		await aim("before the stand",game.components.slot_point(COIL,STRAP),front("prep",along))
		expect(await turning.brought("prep"),"a click from %.1f brings it round"%along)
		await aim("before the stand",game.components.slot_point(COIL,STRAP),front("prep",along))
		expect(target().get("sid","")==STRAP and game.components.access().is_empty(),"where it is in sight and in reach: "+game.components.access())
		if along<.5:work.set_pose("prep",Basis.IDENTITY)
	click()
	await frames(3)
	expect(filled(COIL,STRAP),"the next click fits it "+toast())
	finish("COIL_STRAP_TILT_INPUT")
