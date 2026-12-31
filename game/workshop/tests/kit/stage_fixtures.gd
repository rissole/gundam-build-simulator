extends "res://tests/kit/harness.gd"
## Routine-runner setup, not a suite. A workshop runs the shared stage sequence,
## from the start or from the latest save already made, and saves itself at
## each requested boundary, so tests
## that start there load the save instead of each staging from scratch
## (boot_fixture in harness.gd). Requested mid-stage states (stage_recipes.gd)
## are made afterwards from their boundary's save. The runner names the folder
## and states in FIXTURE_ENV and FIXTURE_STAGES_ENV and releases each waiting
## test as soon as its file exists. Supplied progress only, never player evidence.
const Stages = preload("res://scripts/build_stages.gd")
const Save = preload("res://scripts/workshop_save.gd")
const Recipes = preload("res://tests/kit/stage_recipes.gd")
const FIXTURE_STAGES_ENV = "GUNDAM_STAGE_FIXTURE_STAGES"

func _initialize() -> void:call_deferred("run")

func run() -> void:
	var folder: String = OS.get_environment(FIXTURE_ENV)
	var wanted: Array = Array(OS.get_environment(FIXTURE_STAGES_ENV).split(",",false))
	expect(not folder.is_empty() and not wanted.is_empty() and wanted.all(func(s):return Recipes.known(s)),"the runner names a folder and known states: "+folder+" "+str(wanted))
	var recipes: Array = wanted.filter(func(s):return Recipes.is_recipe(s))
	# Boundaries to save: the stages asked for, plus any recipe base not saved yet.
	var boundaries: Array = wanted.filter(func(s):return not Recipes.is_recipe(s))
	for recipe in recipes:
		var base: String = Recipes.base(recipe)
		if base not in boundaries and not FileAccess.file_exists(folder.path_join(base+".json")):boundaries.append(base)
	var game: Node = null
	if checks.all(func(check):return check.passed):
		DirAccess.make_dir_recursive_absolute(folder)
		if not boundaries.is_empty():
			# Carry on from the latest save already made before the first one wanted.
			var first: int = Stages.SEQUENCE.size()
			for boundary in boundaries:first = mini(first,Stages.SEQUENCE.find(boundary))
			while first >= 0 and not FileAccess.file_exists(folder.path_join(Stages.SEQUENCE[first]+".json")):first -= 1
			if first >= 0:game = await boot_save(folder.path_join(Stages.SEQUENCE[first]+".json"),Stages.SEQUENCE[first])
			if first >= 0 and game == null:
				expect(false,"Cannot restore "+Stages.SEQUENCE[first])
				quit(1)
				return
			if game == null:
				first = 0
				game = await boot_workshop()
			var stages = Stages.new(game)
			for stage in stages.stages().slice(first):
				print("STAGE_START ", stage)
				var errors: Array[String] = stages.stage_errors(stage)
				expect(errors.is_empty(),stage+" starts at its boundary: "+"; ".join(errors))
				if not errors.is_empty():break
				var missing := preload("res://tests/kit/save_roundtrip.gd").missing_solids(game)
				expect(missing.is_empty(),stage+" builds have their solids: "+str(missing))
				if checks.any(func(c):return not c.passed):break
				if stage in boundaries:
					# Written beside the file, then renamed: a waiting test never reads half a save.
					var error: String = Save.new(game,folder.path_join(stage+".json")).write(game.save.snapshot())
					expect(error.is_empty(),"the "+stage+" fixture is written: "+error)
					if not error.is_empty():break
					print("STAGE_FIXTURE ",stage)
					boundaries.erase(stage)
					if boundaries.is_empty():break
				var error: String = stages.complete(stage)
				expect(error.is_empty(),stage+" completes: "+error)
				if checks.any(func(c):return not c.passed):break
				await process_frame
			game.free();game = null
			await frames(2)
		if checks.all(func(c):return c.passed):expect(boundaries.is_empty(),"every requested boundary is written; missing "+str(boundaries))
		# A head batch shares its stand and only advances to the next requested page.
		var previous := ""
		for recipe in recipes:
			if checks.any(func(c):return not c.passed):break
			if game == null:
				game = await boot_save(folder.path_join(Recipes.base(recipe)+".json"),Recipes.base(recipe))
			expect(game != null,"the "+Recipes.base(recipe)+" save restores for "+recipe)
			if game == null:continue
			var error: String
			if previous.is_empty():
				error = await Recipes.make(game,recipe)
			else:
				error = Recipes.advance_head(game,previous,recipe)
			var problems: Array[String] = []
			if error.is_empty():problems = Recipes.errors(game,recipe)
			expect(error.is_empty() and problems.is_empty(),recipe+" is reached: "+error+"; ".join(problems))
			if error.is_empty() and problems.is_empty():
				error = Save.new(game,folder.path_join(recipe+".json")).write(game.save.snapshot())
				expect(error.is_empty(),"the "+recipe+" fixture is written: "+error)
				if error.is_empty():print("STAGE_FIXTURE ",recipe)
			if recipe.begins_with("head_"):
				previous = recipe
				continue
			game.free();game = null
			await frames(2)
	var passed: bool = checks.all(func(check):return check.passed)
	print("STAGE_FIXTURES ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game != null:game.free()
	quit(0 if passed else 1)
