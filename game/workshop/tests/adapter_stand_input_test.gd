extends "res://tests/service_block_input_test.gd"
## The roll adapter from its kit table onto a workbench stand by real input, the light leading
## there and back: every stand said "Roll adapter is too big for that stand." and none was lit,
## so nobody got past BA01 (2026-12-25, one of its boxes reached 2 mm past what a stand turns).
const ID:="adapter"

func run() -> void:
	await hung()
	finish_as("ADAPTER_STAND_INPUT")

func hung() -> void:
	if not await start("actuator"):return
	driver=PlayerDriver.new(game)
	game.manual_progress.pin(ID,0);await frames(4)
	var body: Node3D=game.bodies[ID]
	expect(cue().placements()==[{"pickup":ID,"build":ID}],"with empty hands the adapter is lit where it lies: %s"%[cue().placements()])
	driver.stage_pose("at the kit table",Vector3(body.global_position.x,.02,body.global_position.z+1.3));await frames(3)
	driver.look(body.global_position);await frames(3);driver.tap(KEY_E);await frames(6)
	var goals: Array=cue().placements()
	expect(game.held_build()==ID and goals.size()==1 and goals[0].has("station"),"in hand, a stand is lit: %s"%[goals])
	if goals.is_empty():return
	var id: String=goals[0].station;var at: Vector3=game.stations[id].global_position
	driver.stage_pose("at the lit stand",Vector3(at.x,.02,at.z+1.3));await frames(4);driver.look(at);await frames(6)
	expect(game.target.get("type","")=="prep" and game.targeting.access().is_empty(),"the lit stand takes it: %s"%game.hud.target_label.text)
	driver.click();await frames(6)
	expect(game.model.assemblies[ID].location=="station:"+id,"a click hangs it there: "+game.model.assemblies[ID].location)
	stages._fill(ID);await frames(2)
	expect(game.model.milestone(ID,"prepared") and SolidHandling.fits_station(body,game.stations[id],game.station_hold(ID)),"with both bushings in it still turns there")

func cue() -> Node:return game.manual_placement_guidance
