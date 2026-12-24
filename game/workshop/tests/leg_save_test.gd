extends "res://tests/kit/harness.gd"
## The left leg through the game's own save file and loader, in this version:
## part-built with half its armour on, finished on the rig, and docked. Each
## loads as it was, and the build goes on from the loaded game. Its own save
## path, never the player's.
const Save=preload("res://scripts/workshop_save.gd")
const Stages=preload("res://scripts/build_stages.gd")
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
const LEG="left_leg"
## The build stages with one stay's last washer and bolt still to fit.
class PartBuilt extends "res://scripts/build_stages.gd":
	func hand_slots(owner: String, docked: bool = false) -> Array:return super(owner,docked).filter(func(sid):return sid not in ["outer_stay/washer_2","outer_stay/bolt_2"])
var PATH:="user://leg-save-test-%d.json"%OS.get_process_id()
var game: Node

func _initialize() -> void:call_deferred("run")

func run() -> void:
	Save.delete(PATH)
	game=await boot_workshop("left_leg_build")
	var armour: Array=game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with("outer_stay"))
	var error: String=PartBuilt.new(game).complete("left_leg_build")
	expect(error.is_empty(),"the leg is part-built: "+error)
	await reload("a part-built leg")
	expect(armour.any(func(sid):return filled(sid)) and armour.any(func(sid):return not filled(sid)),"it loads with one stay half fitted: "+str(armour.filter(func(sid):return filled(sid))))
	expect(not game.model.milestone(LEG,"structural_ready"),"and still unfinished")
	var stages=Stages.new(game)
	error=finish(stages)
	expect(error.is_empty() and stages.stage_errors("hip_cylinders_a").is_empty(),"the loaded leg is finished: "+error+str(stages.stage_errors("hip_cylinders_a")))
	await reload("a finished leg on the rig")
	stages=Stages.new(game)
	for stage in ["hip_cylinders_a","left_leg_dock"]:
		error=stages.complete(stage)
		expect(error.is_empty(),"the loaded leg goes on through "+stage+": "+error)
	await reload("a docked leg")
	expect(game.model.assemblies[LEG].parent=="pelvis" and Stages.new(game).stage_errors("right_leg_build").is_empty(),"the docked leg loads ready for the right leg")
	game.free();Save.delete(PATH)
	var passed: bool=checks.all(func(c):return c.passed)
	print("LEG_SAVE ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func filled(sid: String) -> bool:return not str(game.model.assemblies[LEG].slots[sid]).is_empty()

func finish(stages) -> String:
	stages._fill(LEG,stages.hand_slots(LEG))
	return ""

func reload(what: String) -> void:
	# The stage runner finishes inside one tick; a player's save comes later.
	await frames(8)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty() and FileAccess.file_exists(PATH),what+" saves: "+error)
	var saved: Dictionary=Roundtrip.state(game)
	game.free();await frames(2)
	Save.notice=""
	game=await boot_workshop("",8,{"save_path":PATH})
	# The pallet on the foot rig is drawn by the rig: its own body is hidden there.
	saved.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(saved,Roundtrip.state(game))
	expect(game.restored_save and differences.is_empty() and game.model.integrity_errors().is_empty(),what+" loads as it was: "+Save.notice+" "+"; ".join(differences))
