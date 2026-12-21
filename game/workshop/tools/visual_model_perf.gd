extends "res://tests/kit/harness.gd"
## Headless geometry and CPU frame cost at stage boundaries, for the visual
## model registry (assets/robot-look). Not a suite; run on request:
## GUNDAM_STAGE_FIXTURES=<folder of stage saves> ./play.command --headless --fixed-fps 60 \
##   --script tools/visual_model_perf.gd -- --stages=hip_frame,pelvis --frames=300 --tag=after
## Saves come from tests/kit/stage_fixtures.gd (GUNDAM_STAGE_FIXTURE_STAGES names
## them); without one a stage is supplied from scratch. Headless has no GPU, so
## "surfaces" (visible mesh surfaces, before culling; each also costs a draw per
## shadow pass when it casts) stands in for draw calls. With --fixed-fps 60 and
## no GPU every frame runs one physics tick unthrottled, so frame_ms is the CPU
## cost of a frame (process + physics, no rendering).
const Models = preload("res://scripts/visual_models.gd")

func _initialize() -> void:call_deferred("run")

static func triangles(mesh: Mesh) -> int:
	if not mesh is ArrayMesh:return mesh.get_faces().size()/3
	var total := 0
	for surface in mesh.get_surface_count():
		var indices: int = mesh.surface_get_array_index_len(surface)
		total += (indices if indices > 0 else mesh.surface_get_array_len(surface))/3
	return total

func geometry(game: Node, nodes: Array) -> Dictionary:
	var result := {"meshes":0,"surfaces":0,"triangles":0,"shadow_surfaces":0,"models":0}
	var seen: Dictionary = {}
	for root_node in nodes:
		for mesh in root_node.find_children("*","MeshInstance3D",true,false):
			# Mounted assemblies are nested; count each instance once.
			if seen.has(mesh):continue
			seen[mesh] = true
			if mesh.mesh == null or not mesh.is_visible_in_tree() or mesh.layers == 0 or mesh.has_meta("pickup_outline"):continue
			result.meshes += 1
			result.surfaces += mesh.mesh.get_surface_count()
			result.triangles += triangles(mesh.mesh)
			if mesh.cast_shadow != GeometryInstance3D.SHADOW_CASTING_SETTING_OFF:result.shadow_surfaces += mesh.mesh.get_surface_count()
			if mesh.has_meta("visual_model") or mesh.get_parent().has_meta(Models.ATTACHMENT_META):result.models += 1
	return result

func stats(values: Array) -> Dictionary:
	var ordered := values.duplicate()
	ordered.sort()
	var total := 0.0
	for value in values:total += value
	return {"mean":snappedf(total/maxf(1,values.size()),0.001),"p50":snappedf(ordered[int((ordered.size()-1)*0.5)],0.001),
		"p95":snappedf(ordered[int((ordered.size()-1)*0.95)],0.001),"max":snappedf(ordered.back(),0.001)}

func run() -> void:
	var args := {"stages":"hip_frame","frames":"300","tag":"run"}
	for arg in OS.get_cmdline_user_args():
		var parts := arg.trim_prefix("--").split("=",true,1)
		if parts.size() == 2:args[parts[0]] = parts[1]
	var report := {"tag":args.tag,"stages":{}}
	for stage in args.stages.split(",",false):
		var started := Time.get_ticks_msec()
		var game: Node = await boot_workshop(stage)
		var booted := Time.get_ticks_msec()-started
		# Steady state: every render batch and model merge has landed.
		var deadline := Time.get_ticks_msec()+60000
		while Time.get_ticks_msec() < deadline:
			var groups: Array = game.find_children("AssemblyRenderGroup","",true,false)
			if not Models.merging() and not groups.any(func(group):return group.busy()):break
			await process_frame
		await frames(10)
		var robot: Array = []
		for owner in game.runtime.nodes:
			if game.runtime.nodes[owner] is Node3D:robot.append(game.runtime.nodes[owner])
		var frame_ms: Array = []
		var last := Time.get_ticks_usec()
		for frame in int(args.frames):
			await process_frame
			var now := Time.get_ticks_usec()
			frame_ms.append((now-last)/1000.0)
			last = now
		report.stages[stage] = {"boot_ms":booted,"robot":geometry(game,robot),"scene":geometry(game,[game]),
			"frame_ms":stats(frame_ms)}
		print("MODEL_PERF ",args.tag," ",stage," ",JSON.stringify(report.stages[stage]))
		game.queue_free()
		await frames(4)
	print("MODEL_PERF_DONE ",JSON.stringify(report))
	quit(0)
