extends "res://tests/kit/harness.gd"
## Sole parts go in level (tier-2 geometry review, 2026-12-23: P03, P04, P06
## and P08 were refused from every stand, "Heel pad hits the rear clamp."). With
## the foot rolled on its side, a sole seat faces sideways under the rear clamp:
## nothing can come down onto it from above, so the only approach the rule
## knew (lowered in) never existed. Placement now also lines the part up beside
## its seat and pushes it in level (SolidHandling._drops). From the foot_sole
## staged save, the cradle is rolled and the sole carriers supplied as the stage
## runner does; the heel pad is then taken from its shelf with E, walked to a
## stand behind the cradle, aimed at its seat and clicked in.
const Driver=preload("res://tests/kit/player_driver.gd")
const Stages=preload("res://scripts/build_stages.gd")
const SEAT="FA-302__001"
var game: Node
var driver

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var started:=Time.get_ticks_msec()
	game=await boot_workshop("foot_sole")
	driver=Driver.new(game)
	var stages=Stages.new(game)
	var rolled: String=stages.jog(game.equipment.get_equipment("foot_jig"),"roll+")
	expect(rolled.is_empty(),"the foot cradle rolls the foot on its side (supplied): "+rolled)
	var carriers: String=stages._foot_fill("foot",["P02","P03"])
	expect(carriers.is_empty(),"both sole carriers and their bolts are in (supplied): "+carriers)
	await frames(3)
	var bin: Node3D=game.bins[str(game.model.items[SEAT].kind)]
	var front: Vector3=bin.global_transform*Vector3(0,.13,.27)
	var feet: Vector3=front+bin.global_basis.z*1.25;feet.y=.025
	await driver.stage_aim("at the heel pad's shelf",front,feet)
	driver.tap(KEY_E)
	await frames(3)
	expect(game.model.held_item()==SEAT,"E at the shelf takes the heel pad (%s)"%game.model.held_item())
	if game.model.held_item()!=SEAT:return finish(started)
	var point: Vector3=game.components.slot_point("foot",SEAT)
	driver.stage_pose("behind the Foot cradle, the pad in hand",Vector3(14.4,.025,8.6))
	await frames(30)
	var arrived: bool=await driver.walk(Vector3(14.375,.025,7.625),600)
	expect(arrived,"the player walks to the stand behind the cradle")
	driver.look(point);await frames(30);driver.look(point);await frames(2)
	game.automation.refresh_target()
	expect(game.target.get("type","")=="component" and game.target.get("sid","")==SEAT,"aiming at the glow targets the heel pad's seat")
	var error: String=game.components.access()
	expect(error.is_empty(),"the seat accepts the heel pad (got '%s')"%error)
	driver.look(point);await frames(3);game.automation.refresh_target()
	driver.click()
	await frames(3)
	expect(str(game.model.assemblies.foot.slots.get(SEAT,""))==SEAT,"the click fits the heel pad (toast '%s')"%game.hud.toast_label.text)
	finish(started)

func finish(started: int) -> void:
	var failed=checks.filter(func(check):return not check.passed).size()
	print("SOLE_PLACEMENT ","PASS " if failed==0 else "FAIL ",checks.size()," checks, %.1f s"%((Time.get_ticks_msec()-started)/1000.0))
	game.free()
	quit(1 if failed else 0)
