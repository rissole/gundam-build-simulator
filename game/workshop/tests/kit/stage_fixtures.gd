extends "res://tests/kit/harness.gd"
## Routine-runner setup, not a suite. One fresh workshop runs the shared stage
## sequence once and saves the workshop at each requested boundary, so tests
## that start there load the save instead of each staging from scratch
## (boot_fixture in harness.gd). The runner names the folder and stages in
## FIXTURE_ENV and FIXTURE_STAGES_ENV and releases each waiting test as soon as
## its stage's file exists. Supplied progress only, never player evidence.
const Stages = preload("res://scripts/build_stages.gd")
const Save = preload("res://scripts/workshop_save.gd")
const FIXTURE_STAGES_ENV = "GUNDAM_STAGE_FIXTURE_STAGES"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var folder: String = OS.get_environment(FIXTURE_ENV)
	var wanted: Array = Array(OS.get_environment(FIXTURE_STAGES_ENV).split(",",false))
	expect(not folder.is_empty() and not wanted.is_empty() and wanted.all(func(s):return s in Stages.ALL),"the runner names a folder and known stages: "+folder+" "+str(wanted))
	var game: Node = null
	if checks.all(func(check):return check.passed):
		DirAccess.make_dir_recursive_absolute(folder)
		game = await boot_workshop()
		var stages = Stages.new(game)
		for stage in stages.stages():
			var errors: Array[String] = stages.stage_errors(stage)
			expect(errors.is_empty(),stage+" starts at its boundary: "+"; ".join(errors))
			if not errors.is_empty():break
			if stage in wanted:
				# Written beside the file, then renamed: a waiting test never reads half a save.
				var error: String = Save.new(game,folder.path_join(stage+".json")).write(game.save.snapshot())
				expect(error.is_empty(),"the "+stage+" fixture is written: "+error)
				print("STAGE_FIXTURE ",stage)
				wanted.erase(stage)
				if wanted.is_empty() or not error.is_empty():break
			var error: String = stages.complete(stage)
			expect(error.is_empty(),stage+" completes: "+error)
			if not error.is_empty():break
			await process_frame
	expect(wanted.is_empty(),"every requested fixture is written; missing "+str(wanted))
	var passed: bool = checks.all(func(check):return check.passed)
	print("STAGE_FIXTURES ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game != null:game.free()
	quit(0 if passed else 1)
