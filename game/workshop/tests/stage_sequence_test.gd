extends "res://tests/kit/harness.gd"
## Shared forward sequence in one session; this is supplied mechanical progress.
## kit/stage_fixtures.gd completes every stage, with the same checks, whenever the staged saves are made.
const Stages=preload("res://scripts/build_stages.gd")

## Up to the power core: everything on the robot's legs and the chest, without a reload.
const HALF:="core_shell"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game=await boot_workshop();var stages=Stages.new(game)
	await refused(game,stages)
	var all: Array=Stages.STAGES
	await sequence(game,stages,all.slice(0,all.find(HALF)))

func refused(game: Node, stages: Stages) -> void:
	expect(not stages.stage_errors("unknown").is_empty(),"unknown boundary returns an error")
	expect(not (await stages.run_to("unknown")).is_empty(),"unknown launch stage returns an error")
	expect(game.model.transfer("ch-w36","bin","pocket","CH-W36__001")=="CH-W36__001","collect stock before checking fresh-workshop rejection")
	expect(not (await stages.run_to("pelvis")).is_empty(),"pocketed stock makes the workshop non-fresh before any stage")
	game.model.clear_pocket(game.model.pocket_for("ch-w36"))
	var titles: Array[String]=[]
	# The robot stages begin with the frame-up hip on its rig (hip_frame).
	expect((await stages.run_to("hip_frame",func(title):titles.append(title))).is_empty() and titles==[Stages.TITLES.orientation,Stages.TITLES.foot,Stages.TITLES.actuator,Stages.TITLES.foot_drives,Stages.TITLES.foot_sole,Stages.TITLES.hip_frame],"fresh workshop supplies the foot and reports each stage up to the hip frame boundary: "+str(titles))

func sequence(game: Node, stages: Stages, part: Array) -> void:
	# A landing lamp hides when nothing solid is under it (crane_ride.gd _stands).
	var crane: Node=game.equipment.get_equipment("service_crane")
	var landed: Dictionary={};var floating: Dictionary={}
	crane.changed.connect(func():
		if crane.ride.lamp_state!="green":return
		landed[crane.task]=true
		if crane.ride.lamps.any(func(lamp):return not lamp.visible):floating[crane.task]=true)
	for stage in part:
		var errors: Array[String]=stages.stage_errors(stage)
		expect(errors.is_empty(),stage+" starts at its boundary: "+str(errors))
		if not errors.is_empty():break
		var standing: Array=preload("res://tests/kit/lift_ground.gd").standing(game)
		expect(standing.is_empty(),stage+": nothing stands in the chest lift's ground: "+", ".join(standing))
		if stage=="complete":
			expect(not stages.complete(stage).is_empty(),"last stage has no completion yet")
			break
		var error: String=stages.complete(stage)
		expect(error.is_empty(),stage+" completes: "+error)
		if not error.is_empty():break
		if stage=="left_leg_dock":
			# The dock mounts batch A off the workbenches, which batch B then uses.
			expect(["cyl_1","cyl_2","cyl_3"].all(func(b):return game.model.assemblies[b].parent=="pelvis") and game.model.milestone("pelvis","left_leg_secured"),"the dock mounts batch A and secures the left leg")
			expect(Stages.CYLINDER_BENCHES.all(func(span):return game.model.assemblies.values().all(func(a):return str(a.location)!="station:"+span)),"batch A has left the workbenches free for batch B")
		if stage==Stages.STAGES.front():expect(not (await stages.run_to("chest")).is_empty(),"stage runner rejects a non-fresh workshop")
		await process_frame
	expect(landed.size()>20 and floating.is_empty(),"on every one of %d trips the landing lamps stand on something as the load is down: %s"%[landed.size(),floating.keys()])
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/stage-sequence.json",{"scope":"shared supplied happy path through the complete retained/connected head and parked crane; no walking/access/rendered review","checks":checks})
	print("STAGE_SEQUENCE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
