extends SceneTree
## Real-time mouse-look benchmark. Do not use --fixed-fps or --disable-render-loop.
## ./play.command --script tools/benchmark_mouse_look.gd
## --headless measures CPU only. Optional user args: --seconds=4 --tag=baseline
## --variant=no-shadows|four-split-shadows|no-msaa|no-context|no-feedback
## --input-events=8 dispatches a burst through Godot; default 1. 0 calls the adapter directly.
## --benchmark-windowed requests a 1440x900 window; actual size is recorded.
## --force-draw measures explicit render throughput, not normal presentation pacing.
## --feet aims at the current left/right foot mesh bounds instead of generic bay views.
## --stage=<id> waits for the workshop's own stage preparation before measuring.
## --gantry adds fixed views of the robot position in the gantry (far floor, near wing).
## --breakdown (with --gantry) counts draws at the far gantry view with categories hidden.
## --uncapped lifts max_fps/vsync so frame times show cost, not the 60 FPS cap.
## --tick-cpu adds a phase timing one scripted physics tick (game._physics_process).
## --mesh-stats prints robot mesh, triangle and shadow-caster counts once the
##   stage is prepared, then exits without timing phases. Works with --headless.
## --variant=no-fog|no-ssr|no-ssao|no-glow|no-post isolate Forward+ environment effects.
## --variant=small-shadows|small-range act on small generated hardware (longest side
##   under 0.2 m), which casts no shadow by default: small-shadows restores its
##   shadows to measure that saving; small-range also hides it beyond 15 m. Benchmark only.
var game: Node
var seconds := 4.0
var tag := "baseline"
var variant := "normal"
var yaw_radius := 0.70
var pitch_radius := 0.38
var period := 2.0
var input_events := 1
var force_draw := false
var windowed := false
var feet := false
var gantry := false
var breakdown := false
var uncapped := false
var tick_cpu := false
var mesh_stats := false
var stage := ""
var initial_pitch := 0.0
var phase_target := Vector3.ZERO
var targeting_foot := false
var rendered_frames := 0
var max_look_error := 0.0
var reports: Array[Dictionary] = []
var output_dir: String

func _initialize() -> void:
	run.call_deferred()

func frame_rendered() -> void:
	rendered_frames += 1

func stats(values: Array[float]) -> Dictionary:
	if values.is_empty():return {}
	var ordered := values.duplicate()
	ordered.sort()
	var total := 0.0
	for value in values:total += value
	return {"mean":total / values.size(),"p50":ordered[int((ordered.size()-1)*0.50)],
		"p95":ordered[int((ordered.size()-1)*0.95)],"p99":ordered[int((ordered.size()-1)*0.99)],"max":ordered.back()}

func feedback() -> Dictionary:
	var start := Time.get_ticks_usec()
	game._update_target()
	var targeted := Time.get_ticks_usec()
	game._update_markers()
	# Targeting refreshes both prompt and preview using one access result.
	return {"target_ms":(targeted-start)/1000.0,
		"markers_ms":(Time.get_ticks_usec()-targeted)/1000.0}

func drive_look(elapsed: float, moving: bool, initial_yaw: float) -> float:
	var angle := elapsed*TAU/period
	var yaw := initial_yaw + (yaw_radius*sin(angle) if moving else 0.0)
	var pitch := initial_pitch + (pitch_radius*(cos(angle)-1.0) if moving else 0.0)
	var motion := InputEventMouseMotion.new()
	motion.relative = Vector2(angle_difference(yaw,game.player.rotation.y)/0.0022,(game.camera.rotation.x-pitch)/0.0022)
	motion.screen_relative = motion.relative
	motion.position = root.get_visible_rect().size/2.0
	var start := Time.get_ticks_usec()
	if input_events == 0:
		game.handle_desktop_input(motion)
	else:
		motion.relative /= input_events
		motion.screen_relative /= input_events
		# Only these synchronous synthetic events enter live desktop dispatch.
		# Real desktop events remain isolated by the automated_test guard.
		game.automated_test = false
		for event in range(input_events):root.push_input(motion.duplicate(),true)
		game.automated_test = true
	max_look_error = maxf(max_look_error,absf(angle_difference(game.player.rotation.y,yaw))+absf(game.camera.rotation.x-pitch))
	return (Time.get_ticks_usec()-start)/1000.0

func phase(label: String, eye: Vector3, initial_yaw: float, moving: bool) -> void:
	game.player.global_position = eye-Vector3.UP*1.63
	game.player.rotation = Vector3(0,initial_yaw,0)
	game.camera.rotation = Vector3.ZERO
	game.camera.rotation.x = initial_pitch
	game.player.velocity = Vector3.ZERO
	var start := Time.get_ticks_usec()
	while (Time.get_ticks_usec()-start)/1000000.0 < 2.0:
		drive_look((Time.get_ticks_usec()-start)/1000000.0,moving,initial_yaw)
		if variant != "no-feedback":feedback()
		if force_draw:RenderingServer.force_draw(true)
		await process_frame
	var samples: Array[Dictionary] = []
	var look_error_before := max_look_error
	max_look_error = 0.0
	start = Time.get_ticks_usec()
	var previous := start
	var drawn := rendered_frames
	while (Time.get_ticks_usec()-start)/1000000.0 < seconds:
		var sample := {"input_ms":drive_look((Time.get_ticks_usec()-start)/1000000.0,moving,initial_yaw)}
		if variant != "no-feedback":sample.merge(feedback())
		if force_draw:RenderingServer.force_draw(true)
		await process_frame
		var now := Time.get_ticks_usec()
		sample.merge({"frame_ms":(now-previous)/1000.0,
			"rendered_frames":rendered_frames-drawn,"window_has_focus":float(root.has_focus()),
			"process_ms":Performance.get_monitor(Performance.TIME_PROCESS)*1000.0,
			"physics_ms":Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)*1000.0,
			"draw_calls":Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME),
			"objects":Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME),
			"primitives":Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)})
		if targeting_foot:sample["foot_center_in_frustum"] = float(game.camera.is_position_in_frustum(phase_target))
		samples.append(sample)
		previous = now
		drawn = rendered_frames
	var metrics := {}
	for metric in samples[0]:
		var values: Array[float] = []
		for sample in samples:values.append(float(sample[metric]))
		metrics[metric] = stats(values)
	var slow_frames := 0
	for sample in samples:
		if sample.frame_ms > 25.0:slow_frames += 1
	var report := {"phase":label,"moving":moving,"samples":samples.size(),
		"camera_eye":str(game.camera.global_position),"initial_yaw":initial_yaw,"initial_pitch":initial_pitch,
		"fps":1000.0/metrics.frame_ms.mean,"frames_over_25ms":slow_frames,"metrics":metrics,"raw":samples,
		"max_look_error_radians":max_look_error}
	if max_look_error >= 0.001:print("LOOK_ERROR ",label," ",max_look_error," yaw=",game.player.rotation.y," pitch=",game.camera.rotation.x)
	max_look_error = maxf(max_look_error,look_error_before)
	reports.append(report)
	print("LOOK_PHASE ",label," fps=",snappedf(report.fps,0.1)," frame_p95_ms=",metrics.frame_ms.p95,
		" frame_p50_ms=",snappedf(metrics.frame_ms.p50,0.01),
		" target_p95_ms=",metrics.get("target_ms",{}).get("p95",0)," draws=",metrics.draw_calls.mean,
		" objects=",metrics.objects.mean," primitives=",metrics.primitives.mean," physics_p50_ms=",metrics.physics_ms.p50)

## Fixed views of the robot station in the gantry, independent of build progress,
## so every stage is measured from the same cameras. The player body is frozen.
func gantry_phases() -> void:
	var robot: Dictionary = game.leg_layout.layout().workshop.robot
	var origin := AssemblyRuntime.vec(robot.origin)
	var head := AssemblyRuntime.vec(robot.head_base)
	game.player.set_physics_process(false)
	for view in [["gantry-far",Vector3(5.5,1.66,13.5),true],["gantry-near",Vector3(8.5,10.1,24.0),false]]:
		var eye: Vector3 = view[1]
		var aim: Vector3 = (origin+head)/2.0 if view[2] else Vector3(origin.x,eye.y-0.4,origin.z)
		var direction := (aim-eye).normalized()
		initial_pitch = asin(direction.y)
		var yaw := atan2(-direction.x,-direction.z)
		await phase(view[0]+"-still",eye,yaw,false)
		if view[2]:
			if breakdown:await draw_breakdown()
			await phase(view[0]+"-circle",eye,yaw,true)
	initial_pitch = 0.0
	game.player.set_physics_process(true)

func _mean_draws(frames: int) -> Dictionary:
	for frame in range(8):await process_frame
	var draws := 0.0;var objects := 0.0
	for frame in range(frames):
		await process_frame
		draws += Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)
		objects += Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
	return {"draw_calls":draws/frames,"objects":objects/frames}

## Draw calls attributable to each category at the current fixed view: the
## difference when only that category's geometry instances are withdrawn.
## Render instances are hidden directly so node visibility and gameplay stay intact.
func draw_breakdown() -> void:
	var robot: Array = []
	for owner in game.runtime.nodes:
		var node = game.runtime.nodes[owner]
		if node is Node3D:robot.append_array(node.find_children("*","GeometryInstance3D",true,false))
	var robot_ids := {}
	for item in robot:robot_ids[item.get_instance_id()] = true
	var layout: Array = game.leg_layout.find_children("*","GeometryInstance3D",true,false).filter(func(item):return not robot_ids.has(item.get_instance_id()))
	var labels: Array = game.find_children("*","Label3D",true,false)
	var layout_ids := {}
	for item in layout:layout_ids[item.get_instance_id()] = true
	for item in labels:layout_ids[item.get_instance_id()] = true
	var rest: Array = game.find_children("*","GeometryInstance3D",true,false).filter(func(item):return not robot_ids.has(item.get_instance_id()) and not layout_ids.has(item.get_instance_id()))
	var categories := {"robot_assemblies":robot,"layout":layout.filter(func(item):return not item is Label3D),"labels":labels,"other":rest}
	var result := {"all":await _mean_draws(30),"counts":{}}
	for category in categories:
		var items: Array = categories[category].filter(func(item):return item.is_visible_in_tree())
		result.counts[category] = items.size()
		for item in items:RenderingServer.instance_set_visible(item.get_instance(),false)
		var without: Dictionary = await _mean_draws(30)
		for item in items:
			if is_instance_valid(item):RenderingServer.instance_set_visible(item.get_instance(),item.is_visible_in_tree())
		result[category] = {"draw_calls":result.all.draw_calls-without.draw_calls,"objects":result.all.objects-without.objects}
	reports.append({"phase":"gantry-far-breakdown","metrics":{},"breakdown":result})
	print("LOOK_BREAKDOWN ",JSON.stringify(result))

static func triangles(mesh: Mesh) -> int:
	if not mesh is ArrayMesh:return mesh.get_faces().size()/3
	var total := 0
	for surface in mesh.get_surface_count():
		var indices: int = mesh.surface_get_array_index_len(surface)
		total += (indices if indices > 0 else mesh.surface_get_array_len(surface))/3
	return total

## Geometry the robot submits for drawing: visible instances on a render layer
## (batched originals sit on layer 0 behind their proxies), outlines excluded.
## Small means the mesh's longest local side is under 0.2 m. Generated means a
## procedural source (LegSourceGeometry), as opposed to the imported foot.
func robot_mesh_stats() -> Dictionary:
	var result := {}
	for key in ["meshes","triangles","shadow_casters","shadow_triangles","small_meshes","small_triangles","small_shadow_casters","generated_meshes","generated_triangles"]:result[key] = 0
	for owner in game.runtime.nodes:
		var node = game.runtime.nodes[owner]
		if not node is Node3D:continue
		for mesh in node.find_children("*","MeshInstance3D",true,false):
			if mesh.mesh == null or not mesh.is_visible_in_tree() or mesh.layers == 0 or mesh.has_meta("pickup_outline"):continue
			var count := triangles(mesh.mesh)
			var casts: bool = mesh.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var small: bool = not mesh.has_meta(preload("res://scripts/assembly_render_group.gd").PROXY_META) and mesh.mesh.get_aabb().size[mesh.mesh.get_aabb().get_longest_axis_index()] < 0.2
			result.meshes += 1
			result.triangles += count
			if game.source.get(mesh.get_meta("source_uid",""),{}).has("small"):
				result.generated_meshes += 1
				result.generated_triangles += count
			if casts:
				result.shadow_casters += 1
				result.shadow_triangles += count
			if small:
				result.small_meshes += 1
				result.small_triangles += count
				if casts:result.small_shadow_casters += 1
	return result

## Times one scripted physics tick on the main thread, outside the engine's own
## physics step. Engine physics processing of the workshop pauses so each tick runs once.
func tick_phase() -> void:
	game.player.global_position = Vector3(0,0.03,6.4)
	game.set_physics_process(false)
	for frame in range(30):await physics_frame
	var values: Array[float] = []
	for frame in range(240):
		var start := Time.get_ticks_usec()
		game._physics_process(1.0/60.0)
		values.append((Time.get_ticks_usec()-start)/1000.0)
		await physics_frame
	game.set_physics_process(true)
	var report := {"phase":"tick-cpu","samples":values.size(),"metrics":{"tick_ms":stats(values)}}
	reports.append(report)
	print("LOOK_PHASE tick-cpu tick_p50_ms=",snappedf(report.metrics.tick_ms.p50,0.001)," tick_p95_ms=",snappedf(report.metrics.tick_ms.p95,0.001)," tick_mean_ms=",snappedf(report.metrics.tick_ms.mean,0.001))

func foot_phases(owner: String) -> void:
	var body: Node3D = game.runtime.nodes[owner]
	var bounds := AABB()
	var found := false
	for mesh in body.find_children("*", "MeshInstance3D", true, false):
		if not mesh.is_visible_in_tree() or mesh.mesh == null:continue
		var box: AABB = mesh.global_transform * mesh.mesh.get_aabb()
		bounds = bounds.merge(box) if found else box
		found = true
	assert(found, "Foot benchmark needs visible meshes: " + owner)
	phase_target = bounds.get_center()
	targeting_foot = true
	# Approach from the side: the feet are parked in a row along Z, so a
	# front-facing camera for the left foot would sit inside the right foot.
	var eye := phase_target + Vector3(4.0, 0.6, 0)
	var direction := (phase_target - eye).normalized()
	initial_pitch = asin(direction.y)
	var yaw := atan2(-direction.x, -direction.z)
	print("LOOK_FOOT ",owner," target=",phase_target," bounds=",bounds)
	await phase(owner+"-still", eye, yaw, false)
	await phase(owner+"-circle", eye, yaw, true)

func run() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--seconds="):seconds = maxf(1.0,float(arg.trim_prefix("--seconds=")))
		elif arg.begins_with("--tag="):tag = arg.trim_prefix("--tag=").validate_filename()
		elif arg.begins_with("--variant="):variant = arg.trim_prefix("--variant=")
		elif arg.begins_with("--yaw="):yaw_radius = float(arg.trim_prefix("--yaw="))
		elif arg.begins_with("--pitch="):pitch_radius = clampf(float(arg.trim_prefix("--pitch=")),0.0,0.65)
		elif arg.begins_with("--period="):period = maxf(0.1,float(arg.trim_prefix("--period=")))
		elif arg.begins_with("--input-events="):input_events = clampi(int(arg.trim_prefix("--input-events=")),0,64)
		elif arg == "--force-draw":force_draw = true
		elif arg == "--benchmark-windowed":windowed = true
		elif arg == "--feet":feet = true
		elif arg == "--gantry":gantry = true
		elif arg == "--breakdown":breakdown = true
		elif arg == "--uncapped":uncapped = true
		elif arg == "--tick-cpu":tick_cpu = true
		elif arg == "--mesh-stats":mesh_stats = true
		elif arg.begins_with("--stage="):stage = arg.trim_prefix("--stage=")
	if not variant in ["normal","no-shadows","four-split-shadows","no-msaa","no-context","no-feedback","no-fog","no-ssr","no-ssao","no-glow","no-post","small-shadows","small-range"]:
		push_error("Unknown benchmark variant: "+variant)
		quit(2)
		return
	game = load("res://scenes/workshop.tscn").instantiate()
	RenderingServer.frame_post_draw.connect(frame_rendered)
	if windowed:
		root.mode = Window.MODE_WINDOWED
		root.size = Vector2i(1440,900)
		root.always_on_top = true
		root.move_to_foreground()
	root.add_child(game)
	game.automated_test = true
	if uncapped:
		Engine.max_fps = 0
		DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	# The workshop itself reads --stage and prepares it on a deferred call.
	if not stage.is_empty():
		var stage_start := Time.get_ticks_msec()
		await process_frame
		while game.staging and Time.get_ticks_msec()-stage_start < 600000:await process_frame
		if game.staging or game.paused:
			push_error("Stage "+stage+" did not finish preparing; reject this benchmark.")
			quit(1);return
		print("LOOK_STAGE ",stage," prepared_seconds=",(Time.get_ticks_msec()-stage_start)/1000.0)
	game.set_paused(false)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED if input_events > 0 else Input.MOUSE_MODE_VISIBLE
	# Same work as the live _process, timed separately; physics and rendering stay live.
	game.set_process(false)
	if feet:
		# Fixed inspection cameras must not fall or be displaced by foot collisions.
		game.player.set_physics_process(false)
		yaw_radius = 0.15
		pitch_radius = 0.08
	if force_draw:RenderingServer.render_loop_enabled = false
	if variant == "no-shadows":
		for light in game.find_children("*","Light3D",true,false):light.shadow_enabled = false
	elif variant == "four-split-shadows":
		for light in game.find_children("*","DirectionalLight3D",true,false):
			light.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS
			light.directional_shadow_split_1 = 0.1
	elif variant == "no-msaa":root.msaa_3d = Viewport.MSAA_DISABLED
	elif variant in ["no-fog","no-ssr","no-ssao","no-glow","no-post"]:
		for world_environment in game.find_children("*","WorldEnvironment",true,false):
			var env: Environment = world_environment.environment
			if variant in ["no-fog","no-post"]:
				env.fog_enabled = false
				env.volumetric_fog_enabled = false
			if variant in ["no-ssr","no-post"]:env.ssr_enabled = false
			if variant in ["no-ssao","no-post"]:env.ssao_enabled = false
			if variant in ["no-glow","no-post"]:env.glow_enabled = false
	elif variant.begins_with("small-"):
		var changed := 0
		for owner in game.runtime.nodes:
			for mesh in game.runtime.nodes[owner].find_children("*","MeshInstance3D",true,false):
				if mesh.mesh == null or mesh.has_meta("pickup_outline") or not game.source.get(mesh.get_meta("source_uid",""),{}).get("small",false):continue
				if variant == "small-shadows":mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
				else:
					mesh.visibility_range_end = 15.0
					mesh.visibility_range_end_margin = 1.0
				changed += 1
		print("LOOK_VARIANT ",variant," meshes=",changed)
	elif variant == "no-context":
		for mesh in game.foot.find_children("*","MeshInstance3D",true,false):mesh.visible = false
	# macOS applies its initial fullscreen/window resize asynchronously.
	for frame in range(10):await process_frame
	# Measure steady rendering after asynchronous derived geometry is ready.
	var render_groups: Array = game.find_children("AssemblyRenderGroup","",true,false)
	var ready_deadline := Time.get_ticks_msec()+10000
	while render_groups.any(func(group):return group.busy()) and Time.get_ticks_msec()<ready_deadline:
		await process_frame
	if render_groups.any(func(group):return group.busy()):
		push_error("Render groups did not settle; reject this benchmark.")
		quit(1);return
	output_dir = "res://verification/mouse-look-%s-%s" % [tag,Time.get_ticks_usec()]
	DirAccess.make_dir_recursive_absolute(output_dir)
	var metadata := {"engine":Engine.get_version_info().string,"display":DisplayServer.get_name(),
		"renderer":RenderingServer.get_current_rendering_method(),"adapter":RenderingServer.get_video_adapter_name(),
		"window_size":str(DisplayServer.window_get_size()),"viewport_size":str(root.get_visible_rect().size),
		"viewport_texture_reported_size":str(root.get_texture().get_size()),"window_mode":DisplayServer.window_get_mode(),
		"window_has_focus":root.has_focus(),
		"scaling_3d_scale":root.scaling_3d_scale,"feet":feet,"stage":stage,"gantry":gantry,"uncapped":uncapped,
		"screen_refresh_hz":DisplayServer.screen_get_refresh_rate(),"msaa_3d":root.msaa_3d,
		"max_fps":Engine.max_fps,"vsync":DisplayServer.window_get_vsync_mode(),"variant":variant,
		"yaw_radius":yaw_radius,"pitch_radius":pitch_radius,"circle_period_seconds":period,
		"input_events_per_frame":input_events,
		"force_draw":force_draw,
		"seconds_per_phase":seconds,"headless_cpu_only":DisplayServer.get_name() == "headless",
		"project_sha256":FileAccess.get_sha256("res://project.godot"),
		"workshop_sha256":FileAccess.get_sha256("res://scripts/workshop.gd")}
	print("LOOK_ENV ",JSON.stringify(metadata))
	if mesh_stats:
		var counts := robot_mesh_stats()
		print("LOOK_MESH_STATS ",JSON.stringify(counts))
		FileAccess.open(output_dir.path_join("audit.json"),FileAccess.WRITE).store_string(JSON.stringify({"environment":metadata,"mesh_stats":counts},"  "))
		game.queue_free()
		await process_frame
		quit(0)
		return
	if feet:
		await foot_phases("foot")
		await foot_phases("right_foot")
	else:
		await phase("arrival-still",Vector3(0,1.66,6.4),0.0,false)
		await phase("arrival-circle",Vector3(0,1.66,6.4),0.0,true)
		await phase("bay-still",Vector3(0,1.66,1.5),-0.60,false)
		await phase("bay-circle",Vector3(0,1.66,1.5),-0.60,true)
		await phase("arrival-circle-repeat",Vector3(0,1.66,6.4),0.0,true)
	if gantry:await gantry_phases()
	if tick_cpu:await tick_phase()
	metadata["max_look_error_radians"] = max_look_error
	metadata["valid_camera_path"] = max_look_error < 0.001
	var rendered_reports := reports.filter(func(report):return report.metrics.has("rendered_frames"))
	metadata["valid_rendering"] = not metadata.headless_cpu_only and rendered_reports.all(func(report):return report.metrics.rendered_frames.mean >= 0.99)
	metadata["valid_foot_framing"] = not feet or rendered_reports.all(func(report):return report.metrics.foot_center_in_frustum.mean == 1.0)
	FileAccess.open(output_dir.path_join("audit.json"),FileAccess.WRITE).store_string(JSON.stringify({"environment":metadata,"phases":reports},"  "))
	print("LOOK_BENCHMARK_OUTPUT ",ProjectSettings.globalize_path(output_dir))
	if not metadata.valid_camera_path:push_error("Camera input was blocked; reject this benchmark.")
	if not metadata.headless_cpu_only and not metadata.valid_rendering:push_error("Frames were skipped, possibly by an occluded window; reject this benchmark.")
	game.queue_free()
	await process_frame
	quit(0 if metadata.valid_camera_path and metadata.valid_foot_framing and (metadata.headless_cpu_only or metadata.valid_rendering) else 1)
