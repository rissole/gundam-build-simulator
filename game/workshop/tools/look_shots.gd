extends SceneTree
## Pictures of the running game from named places (tools/look_places.json), for look reviews.
## Run it through tools/look_shots.py, which sorts the places by stage and writes the sheets.
##   -- --stage=<id> --places=<id,id,...> --out=<folder> [--check]
## The launch, stage preparation, camera, light and quality settings are the player's own.
## A place is where a player's feet stand, so every picture is a view the game can give.
## A place with an eye and a fov instead matches a painted view exactly.
## "first" lists what the player does before the picture (stand, look, press E, or "take" a kind from its drawer or shelf); "holding" is the part it must give.
## "turning" is how far the mouse moves with R held, in pixels: the picture is taken with R down.
## "page" is a manual page's title: the stage's work is done as the manual tracks it up to that page, or to its
## objective "row" (from 0; what is already done is passed), as the cue walk does it. "by" a build: feet and look are measured from the stand it hangs on, "turned" there by degrees round itself, then rolled along the bench. "wound" sets how far a pipe or hose end is on, 0 to 1. "hung" stands the page's own build on its place first.
## "trolley" stands the parts trolley at x, z and turn ("at") with heavy kinds on its deck ("load").
## "lift" is how high the chest lift's frame stands (1.0, parked, without it).
## "ride" stands the player on the crane with its controls taken, the hook that many metres over the next load's lifting points; 0 leaves it where it waits. Without a look, aimed at Operate. "landing" has that load on the hook over where it comes down; feet then stand elsewhere than on the platform.
## "blocked" is a point where something solid, unseen, stands in the way, for a control that shows what it refuses.
## "click" presses the left button as the picture is taken and holds what the press shows. "payoff" runs the light of a
## finished build ("owner", "section") to so many seconds in ("at"); with "timed" it prints what that cost as drawn here.
## --check draws nothing: it says whether the player fits there and what the view meets first.
const PLACES = "res://tools/look_places.json"
const SIZE = Vector2i(1600,900)
## Frames after which a view counts as settled: volumetric fog blends over about ten.
const SETTLE_FRAMES = 14
const MAX_FRAMES = 60

var game: Node
var out := ""
var check := false
var taken := 0
var eye_height := 0.0
var field_of_view := 0.0
var start := Transform3D.IDENTITY
var done_first: Array = []
var stock_settled := false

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
	start = game.player.global_transform
	eye_height = game.camera.position.y
	field_of_view = game.camera.fov
	await settle_stock()
	print("LOOK_READY ",stage," ",int((Time.get_ticks_msec()-started)/1000.0)," s")
	root.disable_3d = false
	# Then those later in the manual, in its order, as the work is never taken back.
	# Places that put a part in the hands go last: nothing puts it back.
	var paged: Array=places.filter(func(at):return at.has("page"))
	paged.sort_custom(func(a,b):return page_number(a,stage)*100+int(a.get("row",0))<page_number(b,stage)*100+int(b.get("row",0)))
	var acts := func(at):return at.has("first") or at.has("ride")
	for place in places.filter(func(at):return not acts.call(at) and not at.has("page"))+paged+places.filter(func(at):return acts.call(at) and not at.has("page")):
		var problem := await work_to(place,stage)
		if not problem.is_empty():fail(problem);return
		await take(place,stage)
	if taken != places.size():fail("Only %d of %d places were done." % [taken,places.size()]);return
	print("LOOK_OK ",taken)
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
		if game.loose.values().all(func(body):return not is_instance_valid(body) or body.freeze or body.sleeping):
			stock_settled = true;return

## The floor hoist at its home, or where a place wants it: "at" x, z and turn, the hook's "height", the part on it
## ("load"), which hangs "turned" so many degrees from the hoist, or "stands" on the floor with its chain slack.
func set_hoist(wanted: Dictionary) -> void:
	var hoist: Node3D = game.equipment.get_equipment("floor_hoist")
	if hoist == null:return
	var at: Array = wanted.get("at",hoist.data.home);var uid: String = wanted.get("load","");var laid := [];var turned: float = deg_to_rad(wanted.get("turned",0))
	if not hoist.load_uid.is_empty():
		var was: String = hoist.load_uid
		hoist.load_uid = "";game.model.set_item_location(was,"bin")
	hoist.height = float(wanted.get("height",hoist.data.hook[0]));hoist._stand(hoist._home(at))
	if not uid.is_empty():
		game.model.set_item_location(uid,"support:floor_hoist")
		var low: float = -hoist._box(uid).position.y if wanted.has("stands") else hoist.height-hoist._reach(uid)
		laid = [{"uid":uid,"at":[hoist.hook().x,low,hoist.hook().z,deg_to_rad(at[2])+turned]}]
	game.model.changed.emit()
	hoist.apply({"version":1,"at":[at[0],at[1],deg_to_rad(at[2])],"height":hoist.height,"load":uid,"seated":wanted.has("stands"),"turned":turned,"laid":laid,"holds":[]})

static func set_mast(workshop: Node, place: Dictionary) -> void:
	var mast = workshop.equipment.get_equipment("arm_mast")
	var state: Dictionary = mast.HOME.duplicate()
	var pose: String = place.get("mast_pose","empty")
	state.empty = pose=="empty"
	if pose in ["docked","upright","chain"]:state.travel = mast.Cart.END
	if pose=="chain":state.merge({"phase":1.0,"closed":true},true)
	if pose in ["held","hanging","crossing","press"]:
		var step: String = {"held":"release","hanging":"done","crossing":"in","press":"press_top"}[pose]
		state.merge({"height":4.5,"phase":1.0,"closed":true,"swap":5,"trip":{"step":step,"progress":0.0},
			"travel":{"held":mast.Cart.END,"hanging":0.0,"crossing":8.75,"press":mast.Cart.END}[pose]},true)
	if pose=="upright":state.merge({"height":3.0,"phase":1.0,"closed":true},true)
	if place.get("stage")=="arm_bone":
		var n := int(place.bone_count)
		state.bone = {"count":n,"turn":mast.Bone.detent(n),"held":false,"stroke":0.0}
		if place.has("motor"):
			state.merge({"height":3.0,"phase":1.0,"closed":true,"travel":0.0,"swap":2},true)
			state.motor = mast.Motor.HOME.duplicate()
			state.motor.merge(place.motor,true)
	if place.get("stage")=="arm_ring":
		mast.start_ring()
		state = mast.capture()
		state.ring.merge(place.ring,true)
		state.height = place.get("height",3.0)
		if state.ring.step<mast.Ring.CLEAR:state.travel = mast.Cart.END
	if place.has("job"):
		if place.stage in ["arm_lines","arm_shells"]:mast.start_lines(place.stage=="arm_shells")
		elif mast.BENCHES.has(place.stage):mast.start_joint(true,place.stage)
		else:mast.start_elbow(place.stage=="arm_frame")
		state = mast.capture()
		state.job.merge(place.job,true)
		if place.stage=="arm_elbow" and state.job.step<=mast.Elbow.RETURN:state.travel = mast.Cart.END
	mast.apply(state)
	var bench = workshop.equipment.get_equipment("hand_bench")
	if place.get("stage","")=="arm_grip" and mast.job.on_glove():
		var parked: Dictionary = bench.capture()
		parked.away = 2.3
		bench.apply(parked)
	if place.get("stage","") in ["arm_palm","arm_fingers","arm_grip"]:return
	var setup: Dictionary = bench.HOME.duplicate()
	setup.away = float(place.get("bench_away",2.3))
	bench.apply(setup)

## A place "by" a build is measured from the workbench stand it hangs on, wherever the work hung it; "turned" turns
## it there: round itself, then rolled along the bench, in degrees.
var _swung := ""
func beside(place: Dictionary) -> Dictionary:
	var stands: Node = game.equipment.get_equipment("work_stands")
	if not _swung.is_empty():_swing(stands,_swung,[0,0]);_swung = ""
	if not place.has("by"):return place
	var station: String = str(game.model.assemblies[place.by].location).trim_prefix("station:")
	var at: Vector3 = game.stations[station].global_position
	var here := place.duplicate()
	here.feet = [at.x+place.feet[0],place.feet[1],at.z+place.feet[2]]
	here.look = [at.x+place.look[0],at.y+place.look[1],at.z+place.look[2]]
	if place.has("turned"):_swing(stands,station,place.turned);_swung = station
	return here

func _swing(stands: Node, station: String, turned: Array) -> void:
	stands.set_pose(station,Basis(Vector3.RIGHT,deg_to_rad(turned[1]))*Basis(Vector3.UP,deg_to_rad(turned[0])))

## The parts trolley where a place wants it, with heavy parts from their shelves on it.
func set_trolley(wanted: Dictionary) -> void:
	if wanted.is_empty():return
	var trolley: Node3D = game.equipment.get_equipment("parts_trolley")
	for uid in game.model.uids_at("trolley"):game.model.set_item_location(uid,"bin")
	for kind in wanted.get("load",[]):game.model.slide_part(game.model.find_item(kind,"bin"),"bin","trolley")
	trolley._reconcile();trolley._stand(Transform3D(Basis(Vector3.UP,deg_to_rad(wanted.at[2])),Vector3(wanted.at[0],0,wanted.at[1])))
	game.storage.refresh()

## The manual's own walk (tests/kit/manual_walk.gd), kept from place to place.
var _walk: RefCounted
func walk_of(stage: String) -> RefCounted:
	if _walk == null:
		_walk = load("res://tests/kit/manual_walk.gd").new(game)
		_walk.chapters = _walk.chapters_of(stage)
		_walk.sync()
	return _walk

func page_number(place: Dictionary, stage: String) -> int:
	return walk_of(stage)._steps().find_custom(func(step):return str(step.title)==place.page and str(step.owner).begins_with(place.get("of","")))+1

## Does the stage's work up to a place's page. Says why it can't.
func work_to(place: Dictionary, stage: String) -> String:
	if not place.has("page"):return ""
	var number := page_number(place,stage)
	if number == 0:return "%s: the stage has no page \"%s\"." % [place.id,place.page]
	var row := int(place.get("row",0))
	game.set_process(true);game.set_physics_process(true)
	root.disable_3d = true
	# Off the walkway the last picture was taken from, which won't move with a player on it.
	game.player.global_position = start.origin
	game.player.velocity = Vector3.ZERO
	PhysicsServer3D.body_set_state(game.player.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,game.player.global_transform)
	# The walkway's own check sees the move only once physics has stepped.
	for tick in 4:await physics_frame
	await walk_of(stage).walk(stage,9999,number,row)
	root.disable_3d = false
	if place.get("finish_page",false):
		var step: Dictionary = _walk._steps()[number-1]
		_walk.work_page(step.owner,step.page,step.definition.slots)
		if game.manual_progress.status(step.owner,step.page) != "done":return place.id+": page unfinished"
		await settle_stock()
		return ""
	var at: Dictionary = _walk.current()
	if at.is_empty() or _walk._number(at) != number or int(at.index) < row:
		return "%s: the work stopped at %s, not at objective %d of \"%s\". %s" % [place.id,_walk.label(at) if not at.is_empty() else "the end",row,place.page,_walk.faults]
	if place.has("magnet"):
		var controls := game.equipment.get_equipment("core_controls") as Node
		controls.lean.restore(int(place.magnet))
		controls._draw()
	if place.has("finger_amount"):
		var finger: Node = game.equipment.get_equipment("finger_drive")
		finger.amount = float(place.finger_amount)
		finger.show_motion()
	if place.get("shelved",false):
		var error: String = _walk._sent_home(at.step.owner)
		if not error.is_empty():return error
		await physics_frame
		if not game.equipment.get_equipment(game.runtime.definition(at.step.owner).drive).stored():return "No build on the shelf"
	if place.get("hung",false):
		var owner := str(at.step.owner)
		var error: String = game.automation.suspend_at_station(owner,game.runtime.definition(owner).only_station)
		if not error.is_empty():return "%s: %s" % [place.id,error]
	var lines: Node = game.equipment.get_equipment("line_couplings")
	for id in place.get("wound",{}):
		lines.drawn[id] = float(place.wound[id]);lines.made[id] = lines.drawn[id] == 1.0;lines.sync()
	await settle_stock()
	return ""

func take(place: Dictionary, stage: String) -> void:
	# A bare build hung where it is worked on, as the player's click does it.
	if place.has("hang"):
		var hung: String = game.automation.suspend_at_station(place.hang,game.runtime.definition(place.hang).only_station)
		if not hung.is_empty():skip(place,hung);return
	if place.has("by") and not game.stations.has(str(game.model.assemblies[place.by].location).trim_prefix("station:")):skip(place,"%s hangs on no workbench stand"%place.by);return
	place = beside(place)
	var began := Time.get_ticks_msec()
	var player: CharacterBody3D = game.player
	var feet := feet_of(place)
	game.set_process(true);game.set_physics_process(true)
	if game.paused:game.set_paused(false)
	if place.has("first"):
		var problem := await prepare(place)
		if not problem.is_empty():skip(place,problem);return
	if place.has("ride"):
		var problem: String = (await carry()) if place.ride is String else (await ride(float(place.ride)))
		if not problem.is_empty():skip(place,problem);return
		if not place.has("feet"):feet = player.global_position
	var lift: Node = game.equipment.get_equipment("chest_lift")
	if lift != null:lift.apply({"version":1,"height":float(place.get("lift",1.0)),"boom":0.0})
	set_hoist(place.get("hoist",{}))
	set_trolley(place.get("trolley",{}))
	if stage in ["arm_mast","arm_bone","arm_ring","arm_elbow","arm_frame","arm_lines","arm_shells","arm_tray","arm_cooler","arm_wrist","arm_ball","arm_wrist_rams","arm_wrist_power","arm_palm","arm_fingers","arm_grip"]:set_mast(game,place)
	player.global_position = feet
	player.velocity = Vector3.ZERO
	PhysicsServer3D.body_set_state(player.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,player.global_transform)
	game.player_controller.crouch_on = place.get("crouch",false)
	game.player_controller.update_crouch(place.get("crouch",false),1.0)
	aim(place)
	var block := blocking(place)
	# A lamp that answers where the player stands looks every 0.1 s (service_crane.gd).
	for tick in 12:await physics_frame
	# Walking sets the eye's height every tick; a painted view has its own.
	if place.has("eye"):game.set_physics_process(false)
	aim(place)
	if stage=="arm_grip":
		var hand = game.equipment.get_equipment("arm_mast").job
		if hand.on_glove():hand.raise_glove(1)
	if place.has("turning"):await turn_work(place.turning)
	var row := {"stage":stage,"standing":standing(place),"meets":meets(),"held":game.hands.occupant(),"prompt":prompt()}
	game.hud.visible = place.has("hud")
	match str(place.get("hud","")):
		"play":game.hud.browser.close_browser()
		"manual":game.hud.browser.open_browser()
		"paused":game.set_paused(true)
		"stages":game.hud.stage_picker.open_picker(false)
	# Compare frames of the same test without advancing the manual between views.
	var drive: Node = game.equipment.get_equipment("second_drive" if stage=="head_second" else "eye_drive") if place.has("camera_cycle") else null
	var saved := {}
	if drive!=null:
		saved = drive.capture()
		var problem: String = drive.request("run:"+drive.build_id)
		if not problem.is_empty():skip(place,problem);return
		game.set_physics_process(false)
		drive.physics(float(place.camera_cycle))
		game._update_target()
		game.hud.refresh()
		row.meets = meets()
		row.prompt = prompt()
	if check:
		if drive!=null:drive.apply(saved)
		if block != null:block.free()
		taken += 1
		print("CHECK\t",place.id,"\t",row.standing,"\t",row.meets,"\t",row.held,"\t",row.prompt)
		let_go()
		close_panels(place)
		return
	var compiled := -1
	var steady := 0
	var frames := 0
	# Pipelines compile while frames are drawn: count only frames that compiled nothing.
	while steady < SETTLE_FRAMES and frames < MAX_FRAMES:
		player.global_position = Vector3(feet.x,player.global_position.y,feet.z)
		aim(place)
		if steady == SETTLE_FRAMES-1 and not place.has("hud"):
			# The aim outline is the crosshair's; the manual's own glows stay.
			game.set_process(false)
			game.interaction_outline.clear()
		await RenderingServer.frame_post_draw
		var now := pipelines()
		steady = steady+1 if now == compiled else 0
		compiled = now;frames += 1
	if place.get("click",false):
		var press := InputEventMouseButton.new()
		press.button_index = MOUSE_BUTTON_LEFT;press.pressed = true
		game.automation.send(press)
		game.hud.toast_time = 60.0
		for tick in 6:await RenderingServer.frame_post_draw
	if place.has("payoff") and game.get("payoff") != null:await light_up(place)
	if block != null:block.free()
	var picture := root.get_texture().get_image()
	if picture == null or picture.is_empty():fail("No picture for "+place.id);return
	if picture.get_size() != SIZE:fail("Picture is "+str(picture.get_size())+", not "+str(SIZE));return
	picture.save_png(out.path_join(place.id+".png"))
	if drive!=null:drive.apply(saved)
	var rid := root.get_viewport_rid()
	for kind in [["view",RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE],["shadow",RenderingServer.VIEWPORT_RENDER_INFO_TYPE_SHADOW]]:
		row[kind[0]] = {
			"objects":RenderingServer.viewport_get_render_info(rid,kind[1],RenderingServer.VIEWPORT_RENDER_INFO_OBJECTS_IN_FRAME),
			"triangles":RenderingServer.viewport_get_render_info(rid,kind[1],RenderingServer.VIEWPORT_RENDER_INFO_PRIMITIVES_IN_FRAME),
			"draws":RenderingServer.viewport_get_render_info(rid,kind[1],RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME)}
	row.frames = frames
	row.settled = stock_settled and steady >= SETTLE_FRAMES
	row.eye = [snappedf(game.camera.global_position.x,.01),snappedf(game.camera.global_position.y,.01),snappedf(game.camera.global_position.z,.01)]
	row.seconds = snappedf((Time.get_ticks_msec()-began)/1000.0,.1)
	row.place = place
	row.drawn_by = "%s, %s (%s) on %s" % [Engine.get_version_info().string,RenderingServer.get_current_rendering_method(),
		RenderingServer.get_current_rendering_driver_name(),RenderingServer.get_video_adapter_name()]
	if place.id=="hall-front":
		row.wall_hsv = await wall_hsv(picture)
	var file := FileAccess.open(out.path_join(place.id+".json"),FileAccess.WRITE)
	if file == null:fail("Cannot write in "+out);return
	file.store_string(JSON.stringify(row,"\t"));file.close()
	if game.get("payoff") != null:game.payoff.cancel()
	taken += 1
	let_go()
	print("SHOT\t",place.id,"\t",row.seconds," s\t",frames," frames\t",row.view.draws," draws\t",row.view.triangles," tris\t",row.standing)
	close_panels(place)

## Holds a payoff where the place wants it. "timed" runs it twice first: a shader compiled at its start would make
## the first run's slowest frame stand out from the second's.
func light_up(place: Dictionary) -> void:
	var payoff: Node = game.payoff
	var wanted: Dictionary = place.payoff
	var said := []
	for run in ["rest","first","second"] if wanted.get("timed",false) else []:
		if run != "rest":payoff.celebrate(wanted.owner,wanted.get("section",false))
		var spent: Array = [];var draws := 0;var compiled := pipelines()
		var last := Time.get_ticks_usec()
		for tick in 8:
			await RenderingServer.frame_post_draw
			var now := Time.get_ticks_usec()
			spent.append((now-last)/1000.0);last = now
			draws = maxi(draws,RenderingServer.viewport_get_render_info(root.get_viewport_rid(),RenderingServer.VIEWPORT_RENDER_INFO_TYPE_VISIBLE,RenderingServer.VIEWPORT_RENDER_INFO_DRAW_CALLS_IN_FRAME))
		var slowest: float = spent.max();spent.sort()
		said.append("%s: %.0f ms, slowest %.0f, %d draws, %d compiled" % [run,spent[spent.size()/2],slowest,draws,pipelines()-compiled])
		payoff.cancel()
	if not said.is_empty():print("PAYOFF\t",place.id,"\t","; ".join(said))
	payoff.celebrate(wanted.owner,wanted.get("section",false))
	payoff.set_process(false)
	for tick in int(float(wanted.at)*20):payoff.step(.05)
	for tick in 4:await RenderingServer.frame_post_draw

func blocking(place: Dictionary) -> StaticBody3D:
	if not place.has("blocked"):return null
	var block := StaticBody3D.new();block.collision_layer = game.WORLD_MASK
	var solid := CollisionShape3D.new();solid.shape = BoxShape3D.new();block.add_child(solid)
	game.add_child(block);block.global_position = point(place.blocked)
	return block

func close_panels(place: Dictionary) -> void:
	match str(place.get("hud","")):
		"manual":game.hud.browser.close_browser()
		"paused":game.set_paused(false)
		"stages":game.hud.stage_picker.close_picker();game.set_paused(false)

## R held at the crosshair and the mouse moved, through the events a player sends.
func turn_work(motion: Array) -> void:
	game.automation.refresh_target()
	await process_frame
	press(KEY_R,true)
	_swung = game.desktop_input.turning()
	for step in 10:
		var event := InputEventMouseMotion.new()
		event.relative = Vector2(motion[0],motion[1])/10
		game.automation.send(event)
		await process_frame

func let_go() -> void:
	press(KEY_R,false)

func press(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code;event.pressed = down
	game.automation.send(event)

## What the prompt at the crosshair says.
func prompt() -> String:
	var hud = game.hud
	if not hud.target_panel.visible:return ""
	var said := [hud.target_label.text.replace("\n"," ")] if hud.target_label.visible else []
	for keys in [hud.target_action,hud.work_row]:
		if keys.visible:said.append(" ".join(keys.find_children("","Label",true,false).map(func(each):return each.text)))
	return " | ".join(said)

## Does a place's "first" acts once, and says why its picture can't be taken.
func prepare(place: Dictionary) -> String:
	if game.hands.occupied():
		return "" if place.first == done_first else "Another place filled the hands first. Photograph this one in its own run."
	for act in place.first:
		if not await perform(act):return "There was nothing to press E on."
	done_first = place.first
	var held: String = game.hands.occupant()
	return "" if held.begins_with(place.get("holding","")) else "The hands took %s, not %s." % [held if not held.is_empty() else "nothing",place.holding]

## Onto the crane by its teleporter and E at Operate, as the player goes, the hook then placed.
func ride(above: float) -> String:
	var crane: Node = game.equipment.get_equipment("service_crane")
	var driver: RefCounted = load("res://tests/kit/player_driver.gd").new(game)
	if crane.ride.rider() == null:
		var error: String = await driver.teleport_to_crane()
		if not error.is_empty():return error
	if above > 0:
		var stood: Vector3 = game.player.global_position-crane.ride._deck_world()
		crane.ride.controls_ui.shut()
		crane.ride.hook = crane.ride._pickup_beam().origin+Vector3.UP*above
		crane.ride.velocity = Vector3.ZERO;crane._refresh();crane.ride._pose()
		game.player.global_position = crane.ride._deck_world()+stood;game.player.velocity = Vector3.ZERO
		for tick in 4:await physics_frame
	if not crane.ride.controls_ui.is_open:
		driver.look(crane.ride.operate_cap.global_position);driver.tap(KEY_E)
		for tick in 4:await physics_frame
	return "" if crane.ride.controls_ui.is_open else "The crane's controls were not taken."

func carry() -> String:
	var crane: Node = game.equipment.get_equipment("service_crane")
	var stages: RefCounted = load("res://scripts/build_stages.gd").new(game)
	var error: String = stages.gantry_front("upper",true)
	if error.is_empty():error = stages._commands(crane,(["pickup"] if crane.station != "source" else [])+["down"])
	if not error.is_empty():return error
	stages.supply_rig(crane,true)
	error = stages._commands(crane,["up","go:receiver"])
	game.player.global_position = crane.ride._deck_world()+Vector3.UP*.05;game.player.velocity = Vector3.ZERO
	for tick in 4:await physics_frame
	return error

## A place this version of the game can't show: a note in the index, not a failed run.
func skip(place: Dictionary, reason: String) -> void:
	taken += 1
	print("SKIPPED\t",place.id,"\t",reason)
	if check:return
	var file := FileAccess.open(out.path_join(place.id+".json"),FileAccess.WRITE)
	if file != null:file.store_string(JSON.stringify({"skipped":reason}));file.close()

## One of a place's "first" acts, through the aim and E the player uses.
func perform(act: Dictionary) -> bool:
	if act.has("take"):return await take_part(act.take)
	game.automation.place_player(point(act.feet)+Vector3.UP*.03)
	aim({})
	for tick in 4:await physics_frame
	game.automation.look_at_point(point(act.look))
	await process_frame
	if game.automation.refresh_target().is_empty() or not game.automation.access_error().is_empty():return false
	game.interact()
	for tick in 40:await physics_frame
	return true

## A kind out of its drawer or off its shelf, from in front.
func take_part(kind: String) -> bool:
	var slot: int = game.model.pocket_for(kind)
	if slot >= 0:
		press([KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7,KEY_8,KEY_9,KEY_0][slot],true)
		return true
	var bin: Node3D = game.bins[kind]
	var at: Vector3 = game.storage.aim_point(bin)
	for away in [1.2,.8,1.6]:
		var feet: Vector3 = at+bin.global_basis.z*away
		if await perform({"feet":[feet.x,0,feet.z],"look":[at.x,at.y,at.z]}) and (game.hands.occupied() or game.model.pocket_for(kind) >= 0):return true
	return false

## Where the player stands for this place: without feet or an eye, where the stage started them.
func feet_of(place: Dictionary) -> Vector3:
	if place.has("feet"):return point(place.feet)
	return Vector3(place.eye[0],0,place.eye[2]) if place.has("eye") else start.origin

func aim(place: Dictionary) -> void:
	if place.has("seated_pitch"):
		var seat: Node = game.equipment.get_equipment("seat_work")
		seat.pitch = deg_to_rad(float(place.seated_pitch))
		seat._look()
		return
	var camera: Camera3D = game.camera
	if not place.get("crouch",false):camera.position = Vector3(0,eye_height,0)
	camera.fov = place.get("fov",field_of_view)
	if place.has("eye"):camera.global_position = point(place.eye)
	if place.has("look"):game.automation.look_at_point(point(place.look))
	elif not place.has("ride"):game.player.global_basis = start.basis;camera.rotation = Vector3.ZERO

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


## Measure the captured PNG, before JPEG compression. The mask uses the
## same shader and depth test so equipment, windows and gaps don't count.
func wall_hsv(picture: Image) -> Dictionary:
	var wall: ShaderMaterial = game.get_node("HangarDressing/CladdingE0").material_override
	wall.set_shader_parameter("wall_mask",true)
	await RenderingServer.frame_post_draw
	var mask := root.get_texture().get_image()
	wall.set_shader_parameter("wall_mask",false)
	var total := 0
	var lit := 0
	var above := 0
	var peak := 0.0
	var sum_s := 0.0
	var sum_v := 0.0
	for y in picture.get_height():
		for x in picture.get_width():
			var tag := mask.get_pixel(x,y)
			var bright := tag.r>.96 and tag.b>.96 and tag.g<.04
			if not bright and not (tag.g>.96 and tag.b<.04 and tag.r<.04):continue
			var c := picture.get_pixel(x,y)
			total+=1
			peak=maxf(peak,c.s)
			if c.s>.45:above+=1
			if bright:
				lit+=1
				sum_s+=c.s
				sum_v+=c.v
	var stats := {"wall_pixels":total,"lit_pixels":lit,"max_s":peak,"above_045":above,
		"lit_mean_s":sum_s/maxi(1,lit),"lit_mean_v":sum_v/maxi(1,lit)}
	print("WALL_HSV ",stats)
	return stats
