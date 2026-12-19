extends RefCounted
## The browser build stalls the first time each shader draws: the Compatibility
## renderer compiles on first use and browsers keep no shader cache between
## visits, so turning around in the hangar froze for seconds. Before play, behind
## an opaque cover, look along all six axes from the player's eye and draw one
## small quad per workshop material, hidden parts and interaction cues included.
## Forward+ (desktop) precompiles its pipelines and skips this.

const FRAMES_PER_VIEW = 2
const VIEWS = [Vector3.ZERO,Vector3(0,PI/2,0),Vector3(0,PI,0),Vector3(0,-PI/2,0),Vector3(PI/2,0,0),Vector3(-PI/2,0,0)]
## Node properties that hold materials not yet on any mesh (pickup contours, the
## carried-part ghost, the completion flash, manual cues).
const MATERIAL_PROPERTIES = ["material","outline_material","ghost_material","milestone_material","warm_materials"]
const SAMPLE_SIZE = 0.01
const SAMPLE_DISTANCE = 0.6
## Browsers finish some compiles in the background and the first frames after
## boot stay slow, so keep the cover until frames are back under 34 ms.
const SETTLED_FRAMES = 8
const SETTLED_FRAME_USEC = 34000
const SETTLE_LIMIT_USEC = 8000000
## Loading-bar share of the six views; the settle wait takes the rest.
const VIEW_SHARE = 0.7

static func needed(game: Node) -> bool:
	return RenderingServer.get_current_rendering_method() == "gl_compatibility" \
		and DisplayServer.get_name() != "headless" and not game.automated_test

## `loading` (optional) gets progress: the six views, then the settle wait.
static func run(game: Node, loading: RefCounted = null) -> void:
	var camera: Camera3D = game.camera
	var layer = CanvasLayer.new()
	layer.layer = 128
	var cover = ColorRect.new()
	cover.color = ProjectSettings.get_setting("rendering/environment/defaults/default_clear_color")
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cover.mouse_filter = Control.MOUSE_FILTER_STOP
	layer.add_child(cover)
	game.add_child(layer)
	var pose: Transform3D = camera.transform
	var fov: float = camera.fov
	var far: float = camera.far
	var samples = _samples(game)
	camera.add_child(samples)
	# 95 degrees vertical (wider across) leaves no gaps between the six views.
	camera.fov = 95.0
	camera.far = maxf(far,150.0)
	for view_index in VIEWS.size():
		camera.global_basis = Basis.from_euler(VIEWS[view_index])
		for i in FRAMES_PER_VIEW:await RenderingServer.frame_post_draw
		if not is_instance_valid(camera):return
		if loading != null:loading.partial(VIEW_SHARE*(view_index+1)/VIEWS.size())
	camera.transform = pose
	camera.fov = fov
	camera.far = far
	samples.queue_free()
	var start = Time.get_ticks_usec()
	var last = start
	var fast = 0
	while fast < SETTLED_FRAMES and last-start < SETTLE_LIMIT_USEC:
		await RenderingServer.frame_post_draw
		if not is_instance_valid(layer):return
		var now = Time.get_ticks_usec()
		fast = fast+1 if now-last < SETTLED_FRAME_USEC else 0
		last = now
		# Settling ends after SETTLED_FRAMES fast frames in a row or at the time
		# limit, whichever is first; the streak keeps resetting while frames are
		# slow, so time moves the bar too.
		if loading != null:loading.partial(VIEW_SHARE+(1.0-VIEW_SHARE)*maxf(float(fast)/SETTLED_FRAMES,float(now-start)/SETTLE_LIMIT_USEC))
	layer.queue_free()

## One quad per distinct 3D material anywhere under the workshop, visible or not.
static func _samples(game: Node) -> Node3D:
	var materials = {}
	var stack: Array[Node] = [game]
	while not stack.is_empty():
		var node: Node = stack.pop_back()
		stack.append_array(node.get_children())
		if not node is Node3D:continue
		for property in MATERIAL_PROPERTIES:
			var value = node.get(property)
			if value is Array:
				for item in value:_add(materials,item)
			else:_add(materials,value)
		if node is GeometryInstance3D:
			_add(materials,node.material_override)
			_add(materials,node.material_overlay)
		if node is MeshInstance3D and node.mesh != null:
			for surface in node.mesh.get_surface_count():
				_add(materials,node.get_surface_override_material(surface))
				_add(materials,node.mesh.surface_get_material(surface))
	var root = Node3D.new()
	root.position = Vector3(0,0,-SAMPLE_DISTANCE)
	var quad = QuadMesh.new()
	quad.size = Vector2.ONE*SAMPLE_SIZE
	var columns = ceili(sqrt(materials.size()))
	var index = 0
	for material in materials:
		var sample = MeshInstance3D.new()
		sample.mesh = quad
		sample.material_override = material
		sample.position = Vector3(index%columns-columns*0.5,floorf(float(index)/columns)-columns*0.5,0)*SAMPLE_SIZE*1.5
		root.add_child(sample)
		index += 1
	return root

static func _add(materials: Dictionary, material) -> void:
	if material is BaseMaterial3D or (material is ShaderMaterial and material.shader != null and material.shader.get_mode() == Shader.MODE_SPATIAL):
		materials[material] = true
