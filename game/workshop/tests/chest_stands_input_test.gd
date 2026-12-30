extends "res://tests/kit/crane_ride_check.gd"
## The two floor stands behind the chest lift by real input: flush in the floor they are walked over; the pedal raises both
## at once; they refuse with the player or the floor hoist on a pad and sink again under whoever steps on in mid-rise; a
## save keeps them where they are; up, they are solid. Nothing is supplied.
const PAD_L := Vector3(-7.887,.05,15.4)
var stands: Node3D
var chest_lift: Node3D

func run() -> void:
	if not await begin("chest_beam"):finish_as("CHEST_STANDS_INPUT");return
	bind();stands=game.equipment.get_equipment("chest_stands")
	var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
	expect(game.manual_progress.tracked().owner=="chest_beam" and game.manual_progress.tracked().page==0,"the stage starts at the beam's first page: "+str(game.manual_progress.tracked()))
	expect(row.get("machine","")=="chest_stands" and row.get("command","")=="up","which has the stands raised: "+str(row).left(160))
	expect(crane._ready_error("beam_channel")=="Raise the floor stands","the crane asks for them too: "+crane._ready_error("beam_channel"))
	await walk_over()
	await step_off()
	await hoist_on_a_pad()
	await rise()
	await blocked_on_the_way()
	await saved()
	finish_as("CHEST_STANDS_INPUT")

func at_pedal() -> void:
	# From the lift's side, the way the pedal's toe end points.
	driver.stage_pose("before the pedal",Vector3(-7.1,.05,13.55));await frames(2)
	driver.look(stands.controls()[0].point);await frames(2);game.automation.refresh_target()

func shown() -> String:return game.hud.target_label.text+" / "+game.hud.target_action_label.text+" "+str(game.target.get("detail",""))

func pedal() -> void:
	driver.tap(KEY_E);await frames(3)

## Down, nothing of them is in the way, and the pads are floor.
func walk_over() -> void:
	expect(stands.stands.collision_layer==0,"flush, they have no body")
	driver.stage_pose("beside the left pad",Vector3(-9.2,.05,15.4),0);await frames(10)
	expect(await driver.walk(Vector3(-5.0,0,15.4)),"the player walks over both pads and the plate between")
	expect(absf(game.player.global_position.y)<.03,"and stays on the floor: "+str(game.player.global_position))

func step_off() -> void:
	driver.stage_pose("on the left pad",PAD_L);await frames(4)
	driver.look(stands.controls()[0].point);await frames(2);game.automation.refresh_target()
	expect(game.target.get("action","")=="up" and game.target.get("controller")==stands,"the pedal is within reach from the pad: "+str(game.target.get("action"))+" "+shown())
	expect(shown().contains("Step off the pads"),"and says to step off: "+shown())
	await pedal()
	expect(stands.way==0 and stands.height==0,"with the player on a pad they stay down")

func hoist_on_a_pad() -> void:
	var hoist: Node3D=game.equipment.get_equipment("floor_hoist");var was: Transform3D=hoist.global_transform
	hoist._stand(Transform3D(Basis.IDENTITY,Vector3(-6.3,0,15.4)));await frames(4)
	await at_pedal();await pedal()
	expect(stands.way==0 and game.target.get("action","")=="up" and shown().contains("hoist"),"nor under the floor hoist, which it names: "+shown())
	hoist._stand(was);await frames(4)

func rise() -> void:
	await at_pedal()
	expect(game.target.get("action","")=="up" and shown().contains("Raise"),"the pedal offers to raise them: "+shown())
	await pedal()
	expect(stands.way==1,"one press sends them up")
	expect(await travel(600,func():return stands.way==0),"they get there")
	expect(absf(stands.height-stands.data.rise)<.001 and stands.stands.collision_layer!=0,"up, both are solid: "+str(stands.height))
	expect(crane._ready_error("beam_channel").is_empty(),"and the crane may bring the channel: "+crane._ready_error("beam_channel"))
	var row: Dictionary=game.manual_placement_guidance.current_objective(game.manual_progress.tracked())
	expect(row.get("command","")=="ride_call","the page goes on with the crane: "+str(row).left(120))
	expect(shown().contains("Lower"),"the pedal offers to lower them: "+shown())
	driver.stage_pose("west of the left stand",Vector3(-9.0,.05,15.4),0);await frames(4)
	await driver.walk(Vector3(-6.2,0,15.4),120)
	expect(game.player.global_position.x<-8.1,"nobody walks through a raised stand: "+str(game.player.global_position))
	await at_pedal();await pedal()
	expect(await travel(600,func():return stands.way==0) and stands.height==0,"a second press sends them down")

## The player steps onto a pad while they come up.
func blocked_on_the_way() -> void:
	await at_pedal();await pedal();await frames(6)
	expect(stands.height>0,"on their way up")
	driver.stage_pose("on the left pad",PAD_L+Vector3(0,stands.height,0));await frames(8)
	expect(stands.way==-1 or stands.height==0,"they sink again under the player: %s %.3f"%[stands.way,stands.height])
	expect(await travel(600,func():return stands.way==0) and stands.height==0,"all the way")
	expect(absf(game.player.global_position.y)<.05,"and leave them on the floor: "+str(game.player.global_position))

func saved() -> void:
	await at_pedal();await pedal()
	await travel(600,func():return stands.way==0)
	var kept: Dictionary=stands.capture()
	expect(stands.validate(kept,game.model).is_empty(),"a save of them is sound: "+str(kept))
	stands.apply({"version":1,"height":0.0});stands.apply(kept)
	expect(stands.manual_state().raised,"and brings them back up")
	expect(not stands.validate({"version":1,"height":2.0}).is_empty(),"one off their travel isn't")
