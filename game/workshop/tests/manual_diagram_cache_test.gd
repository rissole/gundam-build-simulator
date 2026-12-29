extends "res://tests/kit/harness.gd"
## A placement updates progress without rebuilding an unchanged authored figure.
## Automatic diagrams draw the step's parts in their own (shelf) materials and
## every other part as faint context, under neutral studio light.
const Diagram = preload("res://scripts/manual_diagram.gd")

class DiagramSource extends Node:
	var source: Dictionary = {}
	var painted = 0
	func source_uid(uid: String) -> String:return uid
	func _mesh(uid: String) -> MeshInstance3D:
		var instance := MeshInstance3D.new()
		instance.mesh = source[uid].mesh
		return instance
	func material(color: Color, metal: float = 0.0) -> StandardMaterial3D:
		painted += 1
		var result = StandardMaterial3D.new()
		result.albedo_color = color
		result.metallic = metal
		return result

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var game = DiagramSource.new()
	root.add_child(game)
	for uid in ["part","context","fitted"]:
		var box = BoxMesh.new()
		var paint = StandardMaterial3D.new()
		paint.albedo_color = Color("2d3a44")
		paint.metallic = 0.7
		box.material = paint
		game.source[uid] = {"mesh":box,"transform":Transform3D.IDENTITY}
	var diagram = Diagram.new()
	root.add_child(diagram)
	var entries: Array = [{"source":"part","highlight":true,"installed":false}]
	var views: Array = [
		{"title":"Front","sources":["part"],"context":["context"],"direction":[1,1,2],"clip_range":[-1,1]},
		{"title":"Rear","sources":["part"],"context":["context"],"direction":[-1,1,-2],"clip_range":[-2,2]}
	]
	diagram.show_parts(game,entries,views)
	var panels: Array = []
	var meshes: Array = []
	for column in diagram.panels.get_children():
		var panel = column.get_child(1)
		panels.append(panel)
		meshes.append_array(panel.stage.get_children())
		panel.viewport.render_target_update_mode = SubViewport.UPDATE_DISABLED
	var panel_id = diagram.panels.get_instance_id()
	var authored_environment: Environment = _environment(panels[0])
	var first_material: ShaderMaterial = panels[0].stage.get_child(1).material_override
	var second_material: ShaderMaterial = panels[1].stage.get_child(1).material_override
	expect(first_material.shader == second_material.shader,"Authored panels share the same context shader")
	expect(first_material != second_material,"Each panel keeps independent context clipping parameters")
	expect(first_material.get_shader_parameter("clip_range") != second_material.get_shader_parameter("clip_range"),"Shared shader preserves each view's clipping range")
	for placement in range(10):
		entries[0].installed = placement % 2 == 0
		diagram.show_parts(game,entries,views)
	expect(diagram.panels.get_instance_id() == panel_id,"Ten progress changes retain the authored panel container")
	var retained_panels = 0
	var retained_meshes = 0
	for index in range(panels.size()):
		var current = diagram.panels.get_child(index).get_child(1)
		if current == panels[index]:retained_panels += 1
		for mesh in current.stage.get_children():
			if meshes.has(mesh):retained_meshes += 1
	expect(retained_panels == 2 and retained_meshes == 4,"Ten placements reuse both viewports and all four mesh instances")
	expect(diagram.panels.get_child(0).get_child(1).viewport.render_target_update_mode == SubViewport.UPDATE_DISABLED,"Progress-only changes do not request another diagram render")
	views[0].direction = [2,1,1]
	diagram.show_parts(game,entries,views)
	expect(diagram.panels.get_instance_id() != panel_id,"Changing an authored camera rebuilds the figure")
	var updated_material: ShaderMaterial = diagram.panels.get_child(0).get_child(1).stage.get_child(1).material_override
	expect(updated_material.shader == first_material.shader,"New figures reuse the existing context shader")
	entries[0].installed = false
	diagram.show_parts(game,entries)
	var preview_mesh: MeshInstance3D = diagram.stage.get_child(0)
	expect(is_equal_approx(preview_mesh.position.y,-0.055),"Automatic diagrams retain the pending-part offset")
	entries[0].installed = true
	diagram.show_parts(game,entries)
	expect(diagram.stage.get_child(0) != preview_mesh and is_zero_approx(diagram.stage.get_child(0).position.y),"Automatic diagrams still refresh after installation")
	entries = [{"source":"part","highlight":true,"installed":false},{"source":"fitted","highlight":false,"installed":true},{"source":"context","highlight":false,"installed":true,"faint":true}]
	diagram.show_parts(game,entries)
	var drawn: Array = diagram.stage.get_children()
	expect(drawn[0].material_override == null and drawn[0].get_active_material(0) == game.source.part.mesh.material,"The step's part draws in its own shelf material, not a tint")
	var fitted_material = drawn[1].material_override
	expect(fitted_material is ShaderMaterial and fitted_material.shader == first_material.shader,"Other parts draw as the same faint context as authored figures")
	expect(drawn[2].material_override == fitted_material,"Fitted and context parts share one context material")
	expect(fitted_material.get_shader_parameter("clip_min") == null,"Automatic context is not clipped to the step's part")
	expect(game.painted == 0,"No diagram part is painted with a workshop tint")
	diagram.show_parts(game,[{"source":"fitted","highlight":false,"installed":true,"own_material":true},{"source":"part","highlight":true,"installed":false}])
	expect(diagram.stage.get_child(0).material_override == null,"The build being prepared draws in its shelf material, since the player fetches it")
	game.source.part.mesh.material = preload("res://scripts/robot_kit_finish.gd").material("K.Rubber")
	diagram.show_parts(game,[{"source":"part","highlight":true,"installed":true}])
	expect(diagram.stage.get_child(0).get_active_material(0) == game.source.part.mesh.material,"A thick rubber pad keeps its own black")
	var strip := BoxMesh.new()
	strip.size = Vector3(.78,.012,.03)
	strip.material = game.source.part.mesh.material
	game.source["strip"] = {"mesh":strip,"transform":Transform3D.IDENTITY}
	diagram.show_parts(game,[{"source":"strip","highlight":true,"installed":true}])
	expect(diagram.stage.get_child(0).mesh == strip,"A gap strip keeps its own shape")
	var rubber: Material = diagram.stage.get_child(0).get_active_material(0)
	expect(rubber.albedo_color.get_luminance() > .4 and game.source.part.mesh.material.get_shader_parameter("base").get_luminance() < .2,"A thin strip draws light enough for the dark panel, and stays dark in the hangar")
	var seal := TorusMesh.new()
	seal.inner_radius = .201
	seal.outer_radius = .205
	seal.material = game.source.part.mesh.material
	game.source["OR-410__1"] = {"mesh":seal,"transform":Transform3D(Basis.IDENTITY,Vector3(0,.4,0))}
	diagram.show_parts(game,[{"source":"OR-410__1","highlight":true,"installed":true},{"source":"context","highlight":true,"installed":true}])
	var ring: MeshInstance3D = diagram.stage.get_child(0)
	var pixel: float = diagram.camera.size/diagram.viewport.size.y
	expect(ring.mesh is TorusMesh and ring.mesh.outer_radius-ring.mesh.inner_radius > 4.9*pixel and absf((ring.mesh.outer_radius+ring.mesh.inner_radius)*.5-.203) < .0005,"A thin round seal is drawn as thick as the picture needs, on its own circle: %.4f"%(ring.mesh.outer_radius-ring.mesh.inner_radius))
	expect(ring.get_active_material(0) == rubber and ring.global_position.distance_to(Vector3(0,.4,0)) < .001 and ring.global_basis.y.is_equal_approx(Vector3.UP),"It keeps its place and its rubber")
	var hoop := BoxMesh.new()
	hoop.size = Vector3(.4,.004,.25)
	hoop.material = seal.material
	game.source["OR-410__2"] = {"mesh":hoop,"transform":Transform3D.IDENTITY}
	diagram.show_parts(game,[{"source":"OR-410__2","highlight":true,"installed":true}])
	expect(diagram.stage.get_child(0).mesh == hoop,"A seal that is not round is not drawn as a ring")
	var environment: Environment = _environment(diagram)
	var ambient: Color = environment.ambient_light_color
	expect(is_equal_approx(ambient.r,ambient.g) and is_equal_approx(ambient.g,ambient.b),"Diagram ambient light is neutral white")
	expect(environment.tonemap_mode == Environment.TONE_MAPPER_LINEAR and environment.background_mode == Environment.BG_CLEAR_COLOR,"Linear tonemap and a transparent background")
	expect(environment.reflected_light_source == Environment.REFLECTION_SOURCE_SKY and environment.sky != null,"Metal finishes reflect a studio sky")
	var lit := 0.0
	var lights := 0
	for node in diagram.viewport.get_children():
		if node is DirectionalLight3D:
			lights += 1
			expect(node.light_color == Color.WHITE and node.sky_mode == DirectionalLight3D.SKY_MODE_LIGHT_ONLY,"Diagram lights are white and stay out of the reflected sky")
			lit = maxf(lit,node.light_energy)
	expect(lights == 2,"Diagram keeps its key and fill lights")
	expect(environment.ambient_light_energy+lit <= 1.35,"A face toward the key light is not driven far past its paint colour")
	expect(authored_environment == environment,"Authored and automatic drawings share one studio environment")
	var passed: bool = checks.all(func(check):return check.passed)
	print("MANUAL_DIAGRAM_CACHE ","PASS" if passed else "FAIL"," ",checks.size()," checks; reused ",retained_panels,"/2 panels and ",retained_meshes,"/4 meshes across 10 progress changes")
	diagram.queue_free()
	game.queue_free()
	await process_frame
	quit(0 if passed else 1)

func _environment(figure: Node) -> Environment:
	for node in figure.viewport.get_children():
		if node is WorldEnvironment:return node.environment
	return null
