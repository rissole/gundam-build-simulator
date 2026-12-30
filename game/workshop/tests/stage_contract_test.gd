extends "res://tests/kit/harness.gd"
const Stages=preload("res://scripts/build_stages.gd")
class Sequence extends "res://scripts/build_stages.gd":
	var visited: Array=[]
	var rejected=""
	var failed=""
	func stage_errors(stage: String) -> Array[String]:return ["blocked"] if stage==rejected else []
	func complete(stage: String) -> String:
		visited.append(stage)
		return "completion failed" if stage==failed else ""
class Prepared extends RefCounted:
	var calls: Array=[]
	func run_to(stage: String, progress: Callable) -> String:
		calls.append(stage);progress.call("Fixture stage")
		return ""
class SettledSave extends RefCounted:
	var settled=0
	func settle() -> void:settled+=1
class Handover extends "res://scripts/workshop.gd":
	var runner=Prepared.new()
	func _init() -> void:save=SettledSave.new()
	func _ready() -> void:pass
	func set_paused(value: bool) -> void:paused=value
	func _teach_again() -> void:pass
	func create_stage_runner() -> RefCounted:return runner
func _initialize() -> void:call_deferred("run")
func run() -> void:
	var host=Node.new();root.add_child(host)
	expect(Stages.stage_flag([])=="" and Stages.stage_flag(["--stage=pelvis"])=="pelvis","stage argument parsing")
	expect(Stages.ALL.has("arm_mast") and Stages.ALL.has("arm_bone") and Stages.ALL.find("arm_bone")+1==Stages.ALL.find("arm_ring") and Stages.ALL.find("arm_ring")+1==Stages.ALL.find("arm_elbow") and Stages.ALL.find("arm_elbow")+1==Stages.ALL.find("arm_frame") and Stages.ALL.find("arm_frame")+1==Stages.ALL.find("arm_joint") and Stages.ALL.find("arm_joint")+1==Stages.ALL.find("arm_rams") and Stages.ALL.find("arm_rams")+1==Stages.ALL.find("arm_lines") and Stages.ALL.find("arm_lines")+1==Stages.ALL.find("arm_shells") and Stages.ALL.find("arm_shells")+1==Stages.ALL.find("arm_tray") and Stages.ALL.find("arm_tray")+1==Stages.ALL.find("arm_cooler") and Stages.ALL.find("arm_cooler")+1==Stages.ALL.find("arm_wrist") and Stages.ALL.find("arm_wrist")+1==Stages.ALL.find("arm_ball") and Stages.ALL.find("arm_ball")+1==Stages.ALL.find("arm_wrist_rams") and Stages.ALL.find("arm_wrist_rams")+1==Stages.ALL.find("arm_wrist_power") and Stages.ALL.find("arm_wrist_power")+1==Stages.ALL.find("arm_palm") and Stages.ALL.find("arm_palm")+1==Stages.ALL.find("arm_fingers") and Stages.ALL.find("arm_fingers")+1==Stages.ALL.find("arm_grip") and Stages.ALL.find("arm_mast")+1==Stages.ALL.find("arm_bone") and Stages.SEQUENCE==Stages.ALL.filter(func(id):return id not in ["arm_mast","arm_bone","arm_ring","arm_elbow","arm_frame","arm_joint","arm_rams","arm_lines","arm_shells","arm_tray","arm_cooler","arm_wrist","arm_ball","arm_wrist_rams","arm_wrist_power","arm_palm","arm_fingers","arm_grip"]),"bone, ring and mast stay outside delivery")
	var sequence=Sequence.new(host)
	expect(not (await sequence.run_to("unknown")).is_empty() and sequence.visited.is_empty(),"unknown boundary does no work")
	sequence.rejected="orientation"
	expect(not (await sequence.run_to("pelvis")).is_empty() and sequence.visited.is_empty(),"invalid starting boundary does no work")
	sequence.rejected=""
	var titles: Array=[]
	expect((await sequence.run_to("pelvis",func(title):titles.append(title))).is_empty(),"sequence reaches requested boundary")
	expect(sequence.visited==["orientation","foot","actuator","foot_drives","foot_sole","hip_frame","hip_waist","hip_armour"] and titles==[Stages.TITLES.orientation,Stages.TITLES.foot,Stages.TITLES.actuator,Stages.TITLES.foot_drives,Stages.TITLES.foot_sole,Stages.TITLES.hip_frame,Stages.TITLES.hip_waist,Stages.TITLES.hip_armour,Stages.TITLES.pelvis],"sequence completes only preceding stages and reports arrival")
	sequence.visited.clear();sequence.failed="actuator"
	expect(not (await sequence.run_to("chest")).is_empty() and sequence.visited==["orientation","foot","actuator"],"failed completion prevents subsequent work")
	sequence.failed="";sequence.rejected="pelvis";sequence.visited.clear()
	expect(not (await sequence.run_to("chest")).is_empty() and sequence.visited==["orientation","foot","actuator","foot_drives","foot_sole","hip_frame","hip_waist","hip_armour"],"intermediate invalid boundary prevents continuation")
	var game=Handover.new();root.add_child(game);game.automated_test=true
	expect(not (await game.run_stage("unknown")).is_empty() and game.runner.calls.is_empty(),"handover rejects unknown stages before runner")
	for automated in [false,true]:
		game.automated_test=automated
		expect((await game.run_stage("pelvis")).is_empty() and not game.paused and not game.staging and game.automated_test==automated,"handover restores input mode and enters play after supplied progress")
	expect(game.save.settled==2,"each prepared stage establishes the session baseline")
	expect(game.runner.calls==["pelvis","pelvis"] and game.stage_notice.contains("supplied"),"handover reports supplied progress honestly")
	var passed=checks.all(func(c):return c.passed)
	print("STAGE_CONTRACT ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();host.free();quit(0 if passed else 1)
