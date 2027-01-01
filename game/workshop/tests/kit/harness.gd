extends SceneTree
## Shared headless suite lifecycle and evidence. Scene fixtures still own their
## assertions; booting and supplied construction are never gameplay evidence.
const PlayerDriver = preload("res://tests/kit/player_driver.gd")
const Staging = preload("res://scripts/supplied_progress.gd")
var checks: Array[Dictionary] = []

static func record(into: Array, ok: bool, label: String) -> void:
	into.append({"check":label,"passed":ok})
	print("CHECK ","PASS " if ok else "FAIL ",label)
	if not ok:push_error(label)

## A direct script run still exercises all sections in order.
func test_part(name: String) -> bool:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--part="):return arg.trim_prefix("--part=")==name
	return true

func expect(ok: bool, label: String) -> void:
	record(checks,ok,label)

func frames(count: int = 3, physics: bool = true) -> void:
	await wait_frames(self,count,physics)

static func wait_frames(tree: SceneTree, count: int, physics: bool = true) -> void:
	for tick in range(count):
		if physics:await tree.physics_frame
		else:await tree.process_frame

## The prompt on screen, with the reason a press on the aimed target would get: a look never draws that
## (feedback_input_test).
static func prompt_text(game: Node) -> String:
	return game.hud.target_label.text if game.hud.target_panel.visible and not game.hud.target_label.text.is_empty() else game.targeting.refusal

static func write_evidence(path: String, report: Dictionary) -> void:
	var directory = path.get_base_dir()
	var error = DirAccess.make_dir_recursive_absolute(directory)
	if error != OK:
		push_error("Cannot create evidence directory: "+directory+" ("+str(error)+")")
		return
	var file = FileAccess.open(path,FileAccess.WRITE)
	if file == null:
		push_error("Cannot write evidence: "+path+" ("+str(FileAccess.get_open_error())+")")
		return
	file.store_string(JSON.stringify(report,"  ")+"\n")
	file.close()

## Model ownership snapshot for atomic-rejection checks.
static func snapshot(model: AssemblyModel) -> Dictionary:
	return {"items":model.items.duplicate(true),"assemblies":model.assemblies.duplicate(true),"pockets":model.pockets.duplicate(),"selected_pocket":model.selected_pocket}

## Moves a crane load (an assembly or a loose part) without the crane, through
## the model's location index for parts.
static func place_load(model: AssemblyModel, uid: String, location: String) -> void:
	if model.items.has(uid):model.set_item_location(uid,location)
	else:model.assemblies[uid].location = location

static func instantiate_workshop(tree: SceneTree, options: Dictionary = {}) -> Node:
	print("TEST_PHASE boot")
	var workshop = load("res://scenes/workshop.tscn").instantiate()
	workshop.automated_test = true
	for property in options:workshop.set(property,options[property])
	tree.root.add_child(workshop)
	print("TEST_PHASE ", "restore" if options.has("save_path") else "play")
	return workshop

## Boots the robot workshop, then supplies earlier work up to `stage` as the
## --stage launch flag does. "" keeps a fresh workshop in the orientation room;
## "foot" starts in the hangar with the robot manual.
func boot_workshop(stage: String = "", settle_frames: int = 8, options: Dictionary = {}) -> Node:
	if not stage.is_empty():
		var loaded: Node = await boot_fixture(stage,settle_frames,options)
		if loaded != null:
			await frames(2)
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
			return loaded
	var workshop = instantiate_workshop(self,options)
	await frames(settle_frames)
	workshop.set_paused(false)
	if not stage.is_empty():
		var error: String = await preload("res://scripts/build_stages.gd").new(workshop).run_to(stage)
		if not error.is_empty():push_error("Stage "+stage+": "+error)
		await frames(2)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return workshop

## The routine runner's staged-save fixtures (tests/kit/stage_fixtures.gd):
## the folder holding one save per stage boundary, made once per run.
const FIXTURE_ENV = "GUNDAM_STAGE_FIXTURES"

## A workshop restored from the runner's save at `stage`, or null when this run
## has none (diagnostics, a direct launch, options that name their own save).
## Each test loads its own copy and drops the save slot afterwards, so nothing
## it does writes back. A fixture that does not restore to a valid boundary is
## a save bug. The runner stops the process on a failed restore.
## `stage` may also name a mid-stage state (tests/kit/stage_recipes.gd).
func boot_fixture(stage: String, settle_frames: int = 8, options: Dictionary = {}) -> Node:
	var folder: String = OS.get_environment(FIXTURE_ENV)
	if folder.is_empty() or options.has("save_path"):return null
	return await boot_save(folder.path_join(stage+".json"),stage,settle_frames,options)

## The same as a player's launch: the loading bar builds the world a step a
## frame, where boot_fixture builds it in one call. Whatever a machine connects
## while it is built must hold in both (playtest 2026-12-24: no machine's ghost
## followed the manual in a real launch, and every test passed). Starts as the
## stage picker's Continue does, so the picker stays shut.
func launch_fixture(stage: String) -> Node:
	var Workshop = load("res://scripts/workshop.gd")
	Workshop.menu_start = ""
	var launched: Node = await boot_fixture(stage,8,{"automated_test":false})
	if launched == null:
		launched = instantiate_workshop(self,{"automated_test":false})
		await _until_started(launched);await frames(8)
		launched.set_paused(false)
		var error: String = await preload("res://scripts/build_stages.gd").new(launched).run_to(stage)
		if not error.is_empty():push_error("Stage "+stage+": "+error)
	Workshop.menu_start = null
	launched.automated_test = true
	# The chapter's parts to fetch come before its steps (manual_list_test): a case here starts at the step.
	launched.manual_progress.list.on = false
	launched.manual_progress.refresh();launched.manual_progress.updated.emit()
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	return launched

## A launch behind the loading bar takes frames; an automated boot none.
func _until_started(workshop: Node) -> void:
	for tick in 600:
		if workshop.started:return
		await process_frame
	push_error("The workshop never started.")

## A workshop restored from the save at `source`, checked to be in state `stage`.
func boot_save(source: String, stage: String, settle_frames: int = 8, options: Dictionary = {}) -> Node:
	if not FileAccess.file_exists(source):return null
	var copy: String = "user://stage-fixture-%d-%s.json"%[OS.get_process_id(),stage]
	var Save = load("res://scripts/workshop_save.gd")
	Save.delete(copy)
	if DirAccess.copy_absolute(source,ProjectSettings.globalize_path(copy)) != OK:return null
	var with_save: Dictionary = options.duplicate()
	with_save["save_path"] = copy
	var workshop = instantiate_workshop(self,with_save)
	await _until_started(workshop)
	await frames(settle_frames)
	workshop.set_paused(false)
	Save.delete(copy)
	workshop.save.path = "";workshop.save_path = "";Save.notice = ""
	var errors: Array[String] = load("res://tests/kit/stage_recipes.gd").errors(workshop,stage)
	if workshop.restored_save and errors.is_empty():
		print("TEST_PHASE play")
		print("STAGE_FIXTURE_LOADED ",stage)
		return workshop
	push_error("Stage fixture "+stage+" did not restore to its boundary: "+("; ".join(errors) if workshop.restored_save else "save discarded"))
	workshop.free()
	await frames(2)
	return null

static func build_state(workshop: Node, owner: String) -> HeelAssemblyState:
	# Explicitly bound compatibility view for historical pad assertions only.
	# Runtime targeting/installation uses generic model/component owners.
	var view = HeelAssemblyState.new()
	view.bind(workshop.model,owner)
	return view

## Whether the manual's cue lights this kind's shelf; the aim's own outline takes over once the player aims at it.
func shelf_glows(workshop: Node, kind: String) -> bool:
	var cue: Node3D=workshop.manual_placement_guidance
	var bin: Node3D=workshop.bins[kind]
	var shown: Node3D=bin.get_node("ShelfPart") if bin.has_node("ShelfPart") else bin
	cue.update()
	for i in mini(cue.sources.size(),cue.source_outlines.size()):
		if cue.sources[i].get("bin","")==kind:return shown in [cue.source_outlines[i].focused,workshop.interaction_outline.focused]
	return false
