extends SceneTree
## Pictures of the running game from named places (tools/look_places.json), for look reviews.
## Run it through tools/look_shots.py, which sorts the places by stage and writes the sheets.
##   -- --stage=<id> --places=<id,id,...> --out=<folder> [--check]
## The launch, stage preparation, camera, light and quality settings are the player's own.
## A place is where a player's feet stand, so every picture is a view the game can give.
## A place with an eye and a fov instead matches a painted view exactly.
## "take" fetches a part from its shelf with E first and keeps it in the hands: the manual's
## cue then shows where it goes. "cue" holds the pulsing glows halfway, so pictures compare.
## --check draws nothing: it says whether the player fits there and what the view meets first.
const PLACES = "res://tools/look_places.json"
const LoadingScreen = preload("res://scripts/loading_screen.gd")
const PlayerDriver = preload("res://tests/kit/player_driver.gd")
const CueMarker = preload("res://scripts/manual_cue_marker.gd")
const SIZE = Vector2i(1600,900)
## Frames after which a view counts as settled: volumetric fog blends over about ten.
const SETTLE_FRAMES = 14
const MAX_FRAMES = 60

var game: Node
var out := ""
var check := false
var rows: Array = []
var eye_height := 0.0
var field_of_view := 0.0
var loading: RefCounted

func _initialize() -> void:
	run.call_deferred()

func argument(flag: String) -> String:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--"+flag+"="):return arg.trim_prefix("--"+flag+"=")
	return ""

func fail(message: String) -> void:
	push_error("LOOK_SHOTS: "+message)
	quit(1)

func run() -> void:
	out = argument("out")
	check = "--check" in OS.get_cmdline_user_args()
	var headless := DisplayServer.get_name() == "headless"
	if headless and not check:fail("Pictures need a renderer. Use --check without one.");return
	var stage := argument("stage")
	var wanted := argument("places").split(",",false)
	var all: Array = JSON.parse_string(FileAccess.get_file_as_string(PLACES)).places
	var places: Array = all.filter(func(place):return place.id in wanted)
	if places.size() != wanted.size():fail("Unknown place in: "+str(wanted));return
	# The game's canvas is 1440x900. Expand it to 16:9 instead of drawing side bars.
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_EXPAND
	if not headless:root.size = SIZE
	# Loading draws its bar over the world; skip the hidden world on a slow renderer.
	root.disable_3d = true
	var started := Time.get_ticks_msec()
	game = load("res://scenes/workshop.tscn").instantiate()
	game.automated_test = headless
	root.add_child(game)
	while not game.started or game.staging or not ready_at(stage):
		if Time.get_ticks_msec()-started > 1500000:fail("The stage never became ready.");return
		await process_frame
		if headless and not ready_at(stage):
			var error: String = await game.run_stage(stage)
			if not error.is_empty():fail(error);return
	if game.save.enabled():fail("Pictures must never touch a save.");return
	# From here only this script moves the player.
	game.automated_test = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	# Only debug builds count frames on screen; the player's picture has none.
	game.hud.fps_label.visible = false
	eye_height = game.camera.position.y
	field_of_view = game.camera.fov
	await settle_stock()
	print("LOOK_READY ",stage," ",int((Time.get_ticks_msec()-started)/1000.0)," s")
	root.disable_3d = false
	RenderingServer.viewport_set_measure_render_time(root.get_viewport_rid(),true)
	for place in places:await take(place,stage)
	var file := FileAccess.open(out.path_join("shots-"+stage+"-"+str(wanted[0])+".json"),FileAccess.WRITE) if not out.is_empty() else null
	if file != null:
		file.store_string(JSON.stringify({"stage":stage,"renderer":RenderingServer.get_current_rendering_method(),
			"driver":RenderingServer.get_current_rendering_driver_name(),"adapter":RenderingServer.get_video_adapter_name(),
			"engine":Engine.get_version_info().string,"shots":rows},"\t"))
		file.close()
	print("LOOK_OK ",rows.size())
	quit(0)

var _stage_done := false
func ready_at(_stage: String) -> bool:
	# run_stage ends by setting its notice; a launch flag runs it one frame after start.
	if not _stage_done:_stage_done = game.started and not game.staging and not str(game.stage_notice).is_empty()
	return _stage_done

## Loose stock asleep and merged part meshes finished, ten seconds at most.
func settle_stock() -> void:
	var groups: Array = game.find_children("AssemblyRenderGroup","",true,false)
	for tick in 600:
		await physics_frame
		if tick < 60:continue
		if groups.any(func(group):return group.busy()):continue
		if game.loose.values().all(func(body):return not is_instance_valid(body) or body.freeze or body.sleeping):return

func take(place: Dictionary, stage: String) -> void:
	var began := Time.get_ticks_msec()
	var player: CharacterBody3D = game.player
	var feet := feet_of(place)
	if game.paused:game.set_paused(false)
	game.set_process(true);game.set_physics_process(true)
	if place.has("take"):await fetch(place.take)
	if feet != Vector3.INF:
		player.global_position = feet
		player.velocity = Vector3.ZERO
		PhysicsServer3D.body_set_state(player.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,player.global_transform)
	game.player_controller.crouch_on = place.get("crouch",false)
	game.player_controller.update_crouch(place.get("crouch",false),1.0)
	aim(place)
	await physics_frame;await physics_frame
	aim(place)
	var row := {"id":place.id,"title":place.title,"stage":stage,"standing":standing(place),"meets":meets()}
	game.hud.visible = place.has("hud")
	match str(place.get("hud","")):
		"manual":game.hud.browser.open_browser()
		"paused":game.set_paused(true)
		"stages":game.hud.stage_picker.open_picker(false)
		"page":show_page(place.page)
		"loading":
			loading = LoadingScreen.new(game,"look-shots",["a","b"],{})
			loading.mark("b")
	if check:
		rows.append(row)
		if place.has("hud"):
			await process_frame;await process_frame
		print("CHECK\t",place.id,"\t",row.standing,"\t",row.meets,"\t",shows() if place.has("hud") else "")
		close_panels(place)
		return
	var compiled := -1
	var steady := 0
	var frames := 0
	# Pipelines compile while frames are drawn: count only frames that compiled nothing.
	while steady < SETTLE_FRAMES and frames < MAX_FRAMES:
		if feet != Vector3.INF:player.global_position = Vector3(feet.x,player.global_position.y,feet.z)
		aim(place)
		if place.has("cue"):hold_pulse()
		if steady == SETTLE_FRAMES-1 and not place.has("hud"):
			# The aim outline is the crosshair's; the manual's own glows stay.
			game.set_process(false)
			game.interaction_outline.clear()
		await RenderingServer.frame_post_draw
		var now := pipelines()
		steady = steady+1 if now == compiled else 0
		compiled = now;frames += 1
	var picture := root.get_texture().get_image()
	if picture == null or picture.is_empty():fail("No picture for "+place.id);return
	if picture.get_size() != SIZE:fail("Picture is "+str(picture.get_size())+", not "+str(SIZE));return
	picture.save_png(out.path_join(place.id+".png"))
	var rid := root.get_viewport_rid()
	for kind in [["view",RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE],["shadow",RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]]:
		row[kind[0]] = {
			"objects":RenderingServer.viewport_get_render_info(rid,kind[1],RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME),
			"triangles":RenderingServer.viewport_get_render_info(rid,kind[1],RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
			"draws":RenderingServer.viewport_get_render_info(rid,kind[1],RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)}
	row.frames = frames
	row.eye = [snappedf(game.camera.global_position.x,.01),snappedf(game.camera.global_position.y,.01),snappedf(game.camera.global_position.z,.01)]
	row.seconds = snappedf((Time.get_ticks_msec()-began)/1000.0,.1)
	rows.append(row)
	print("SHOT\t",place.id,"\t",row.seconds," s\t",frames," frames\t",row.view.draws," draws\t",row.view.triangles," tris\t",row.standing)
	close_panels(place)

func close_panels(place: Dictionary) -> void:
	match str(place.get("hud","")):
		"manual","page":game.hud.browser.close_browser()
		"paused":game.set_paused(false)
		"stages":
			game.hud.stage_picker.close_picker()
			game.set_paused(false)
		"loading":loading.layer.free()

## The manual on one page, with its warning as it reads while that objective is current.
func show_page(at: Array) -> void:
	for chapter in game.manual_progress.contents():
		for step in chapter.get("steps",[]):
			if step.owner != at[0] or step.page != int(at[1]):continue
			step.chapter = {"id":str(chapter.id)}
			game.hud.browser.open_browser()
			game.hud.browser.open_procedure(step)
			game.hud.browser.note_label.text = str(step.definition.note.text)
			game.hud.browser.note_row.show()
			return
	fail("No manual page "+str(at))

## What the screen says, for --check: which menu is up, or the prompt under the crosshair.
func shows() -> String:
	var hud: CanvasLayer = game.hud
	if loading != null and is_instance_valid(loading.layer):return "loading screen"
	if hud.stage_picker.visible:return "stage picker"
	if hud.browser.visible:return "manual: "+hud.browser.detail_title.text+(", warning" if hud.browser.note_row.visible else "")
	if hud.pause_panel.visible:return "pause menu"
	return "prompt: "+hud.target_label.text.replace("\n"," | ") if hud.target_panel.visible else "no prompt"

func fetch(family: String) -> void:
	var driver := PlayerDriver.new(game)
	var bin: Node3D = game.bins[game.storage.by_family[family]]
	var stand: Vector3 = bin.global_transform*Vector3(0,0,1.3)
	game.camera.fov = field_of_view
	driver.stage_pose("at the shelf of "+family,Vector3(stand.x,.01,stand.z));await physics_frame;await physics_frame
	driver.look(bin.global_transform*Vector3(0,.13,.27));await driver.frames(4)
	driver.tap(KEY_E);await driver.frames(20)
	print("FETCH\t",family,"\t",game.model.held_item(),"\t",bin.global_position)

func hold_pulse() -> void:
	for mesh in game.find_children("*","MeshInstance3D",true,false):
		var glow: Material = mesh.material_override
		if not glow is ShaderMaterial or glow.shader != CueMarker.GLOW or glow.has_meta("held"):continue
		glow.set_meta("held",true)
		var levels: Array = ["dim_alpha","bright_alpha"].map(func(name):
			var level = glow.get_shader_parameter(name)
			return level if level != null else RenderingServer.shader_get_parameter_default(CueMarker.GLOW.get_rid(),name))
		for name in ["dim_alpha","bright_alpha"]:glow.set_shader_parameter(name,(levels[0]+levels[1])/2)

## Where the player stands for this place; INF leaves them where the stage put them.
func feet_of(place: Dictionary) -> Vector3:
	if place.has("feet"):return point(place.feet)
	return Vector3(place.eye[0],0,place.eye[2]) if place.has("eye") else Vector3.INF

func aim(place: Dictionary) -> void:
	var camera: Camera3D = game.camera
	if not place.get("crouch",false):camera.position = Vector3(0,eye_height,0)
	camera.fov = place.get("fov",field_of_view)
	if place.has("eye"):camera.global_position = point(place.eye)
	if place.has("look"):game.automation.look_at_point(point(place.look))

func point(at: Array) -> Vector3:
	return Vector3(at[0],at[1],at[2])

func pipelines() -> int:
	var total := 0
	for kind in [RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_CANVAS,RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_MESH,
			RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SURFACE,RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_DRAW,
			RenderingServer.RENDERING_INFO_PIPELINE_COMPILATIONS_SPECIALIZATION]:
		total += RenderingServer.get_rendering_info(kind)
	return total

## "yes", or why no player could stand here: inside something, or nothing underfoot.
func standing(place: Dictionary) -> String:
	var feet := feet_of(place)
	if feet == Vector3.INF:return "yes"
	var space := (game.player as Node3D).get_world_3d().direct_space_state
	var body := PhysicsShapeQueryParameters3D.new()
	var capsule := CapsuleShape3D.new();capsule.radius = .24;capsule.height = 1.0 if place.get("crouch",false) else 1.6
	body.shape = capsule;body.collision_mask = game.WORLD_MASK;body.exclude = [game.player.get_rid()]
	body.transform.origin = feet+Vector3.UP*(capsule.height*.5+.08)
	var inside := space.intersect_shape(body,4).map(func(hit):return str(hit.collider.name))
	if not inside.is_empty():return "no, inside "+", ".join(inside)
	var down := PhysicsRayQueryParameters3D.create(feet+Vector3.UP*.3,feet+Vector3.DOWN*.3,game.WORLD_MASK,[game.player.get_rid()])
	return "no, no floor underfoot" if space.intersect_ray(down).is_empty() else "yes"

## The first thing in the middle of the view, and how far away.
func meets() -> String:
	var camera: Camera3D = game.camera
	var ray := PhysicsRayQueryParameters3D.create(camera.global_position,camera.global_position-camera.global_basis.z*60.0,0xffffffff,[game.player.get_rid()])
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty():return "nothing"
	return "%s at %.1f m" % [hit.collider.name,camera.global_position.distance_to(hit.position)]
