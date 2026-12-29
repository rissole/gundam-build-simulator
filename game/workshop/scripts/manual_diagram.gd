extends TextureRect
## Reusable instruction view: geometry and poses come from authored slots.
## The step's parts keep their own materials so a drawing matches the shelf;
## every other part is faint translucent context. Neutral white light and a grey
## studio sky (reflections only, so the background stays transparent) let paint
## and metal read as in the hangar without tinting or clipping them.
const AMBIENT = 0.45
const KEY = 0.85
const FILL = 0.3
## Rubber is as dark as the panel behind it, so a drawing shows a thin seal or strip this much
## lighter: one no thicker than THIN metres and at least SLENDER times as long. A round seal is
## under a pixel thick there: its cord is drawn at least SEAL_DRAWN of the picture's pixels in radius.
const RUBBER_DRAWN = Color("b4b4bc")
const THIN = .0125
const SLENDER = 5.0
const SEAL_DRAWN = 2.5
var viewport: SubViewport
var stage: Node3D
var camera: Camera3D
var signature: String = ""
var panels: HBoxContainer
static var context_shader: Shader
## One environment for every drawing, so the sky's reflections are filtered once.
static var studio: Environment
var _rubber: StandardMaterial3D
## Unset clip uniforms keep everything: automatic diagrams frame the whole assembly.
const CONTEXT_SHADER = """
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_prepass_alpha;
uniform vec3 clip_min = vec3(-1000.0);
uniform vec3 clip_max = vec3(1000.0);
uniform vec3 clip_axis = vec3(0.0, 1.0, 0.0);
uniform vec2 clip_range = vec2(-1000.0, 1000.0);
varying vec3 world_position;
void vertex() { world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
    if (any(lessThan(world_position, clip_min)) || any(greaterThan(world_position, clip_max))) discard;
    float axial = dot(world_position, clip_axis);
    if (axial < clip_range.x || axial > clip_range.y) discard;
    ALBEDO = vec3(0.48, 0.65, 0.74);
    ROUGHNESS = 0.8;
    ALPHA = 0.32;
}
"""

func _ready() -> void:
	expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	# Translucent context parts land in the transparent viewport premultiplied, and
	# a straight-alpha draw multiplies them by alpha again. Forward+ blends in
	# linear space, so the sRGB encode lifts them back to the intended look;
	# Compatibility (the web build) blends after encoding and they vanish. There,
	# draw the texture as premultiplied, which matches the Forward+ result.
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		var composite = CanvasItemMaterial.new()
		composite.blend_mode = CanvasItemMaterial.BLEND_MODE_PREMULT_ALPHA
		material = composite
	viewport = SubViewport.new()
	viewport.size = Vector2i(600,420)
	viewport.own_world_3d = true
	viewport.transparent_bg = true
	viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
	add_child(viewport)
	texture = viewport.get_texture()
	stage = Node3D.new()
	viewport.add_child(stage)
	var env = WorldEnvironment.new()
	env.environment = studio_environment()
	viewport.add_child(env)
	# White light; a lit face receives about 1.0, so it shows the paint's own colour.
	var light = DirectionalLight3D.new()
	light.rotation_degrees = Vector3(-40,-25,20)
	light.light_energy = KEY
	light.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	viewport.add_child(light)
	var fill = DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(65,20,-10)
	fill.light_energy = FILL
	fill.sky_mode = DirectionalLight3D.SKY_MODE_LIGHT_ONLY
	viewport.add_child(fill)
	camera = Camera3D.new()
	camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	viewport.add_child(camera)
	camera.current = true

static func studio_environment() -> Environment:
	if studio != null:return studio
	studio = Environment.new()
	# Clear colour keeps the transparent viewport, so the HUD shows behind parts.
	studio.background_mode = Environment.BG_CLEAR_COLOR
	studio.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	studio.ambient_light_color = Color.WHITE
	studio.ambient_light_sky_contribution = 0.0
	studio.ambient_light_energy = AMBIENT
	studio.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	# Most part finishes are metallic. With no reflection source metal draws
	# nearly black, while the hangar's probes give it a sheen. A plain grey
	# gradient sky gives that sheen without colouring anything.
	studio.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	var gradient = ProceduralSkyMaterial.new()
	gradient.sky_top_color = Color("bcbcbc")
	gradient.sky_horizon_color = Color("9e9e9e")
	gradient.ground_horizon_color = Color("6e6e6e")
	gradient.ground_bottom_color = Color("4a4a4a")
	gradient.sky_curve = 0.15
	gradient.ground_curve = 0.1
	studio.sky = Sky.new()
	studio.sky.sky_material = gradient
	# Filter the whole radiance map at once: drawings render a single frame.
	studio.sky.process_mode = Sky.PROCESS_MODE_QUALITY
	studio.sky.radiance_size = Sky.RADIANCE_SIZE_64
	return studio

## A thin rubber seal's material in a drawing; null, its own, for anything else.
func _readable(piece: Mesh) -> Material:
	var made: Material = piece.surface_get_material(0) if piece.get_surface_count() == 1 else null
	var size: Vector3 = piece.get_aabb().size
	if made == null or made.resource_name != "K.Rubber" or size[size.min_axis_index()] > THIN or size[size.max_axis_index()] < SLENDER*size[size.min_axis_index()]:return null
	if _rubber == null:
		_rubber = StandardMaterial3D.new()
		_rubber.albedo_color = RUBBER_DRAWN
		_rubber.roughness = .85
	return _rubber

## Whether a flat box is as wide as it is deep, as a ring's is.
func _round(size: Vector3) -> bool:
	var low: float = size[size.min_axis_index()]
	var across: float = size[size.max_axis_index()]
	return absf(size.x+size.y+size.z-low-2.0*across) < across*.02

## The step's round seals (OR-) as rings of the same middle, their cords thick enough to see.
func _thicken(seals: Array[MeshInstance3D]) -> void:
	for drawn in seals:
		var box: AABB = drawn.mesh.get_aabb()
		var axis: int = box.size.min_axis_index()
		var across: float = box.size[box.size.max_axis_index()]
		var cord := box.size[axis]*.5
		var middle := across*.5-cord
		cord = maxf(cord,SEAL_DRAWN*camera.size/viewport.size.y)
		var ring := TorusMesh.new()
		ring.inner_radius = middle-cord
		ring.outer_radius = middle+cord
		ring.rings = 96
		ring.ring_segments = 12
		ring.material = _readable(drawn.mesh)
		drawn.set_surface_override_material(0,null)
		drawn.mesh = ring
		drawn.transform = drawn.transform*Transform3D(Basis(Quaternion(Vector3.UP,[Vector3.RIGHT,Vector3.UP,Vector3.BACK][axis])),box.get_center())

func show_parts(game: Node, entries: Array, views: Array = [], options: Dictionary = {}) -> void:
	# Authored panels show a fixed instructional figure. Installation progress is
	# represented by the HUD; it does not change these panels' sources or poses.
	var captions: bool = options.get("captions",true)
	var key = str([views,captions]) if not views.is_empty() else str([entries,views,options])
	if key == signature:return
	signature = key
	if is_instance_valid(panels):
		remove_child(panels)
		panels.queue_free()
		panels = null
	if not views.is_empty():
		texture = null
		panels = HBoxContainer.new()
		panels.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
		panels.add_theme_constant_override("separation",8)
		add_child(panels)
		for view in views:
			var column = VBoxContainer.new()
			column.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			panels.add_child(column)
			if captions:
				var caption := HBoxContainer.new()
				column.add_child(caption)
				for phrase in view.title.split(" → "):
					if caption.get_child_count():
						caption.add_child(preload("res://scripts/screen_icons.gd").make("right",Color("e0e7e7"),13))
					var label := Label.new()
					label.text = phrase
					label.add_theme_font_size_override("font_size",12)
					label.add_theme_color_override("font_color",Color("e0e7e7"))
					label.add_theme_color_override("font_shadow_color",Color("050b10b3"))
					label.add_theme_constant_override("shadow_offset_y",1)
					label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
					label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
					caption.add_child(label)
			var panel = get_script().new()
			panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
			column.add_child(panel)
			panel.viewport.size = Vector2i(300 if views.size() > 1 else 600,420)
			var selected: Array = []
			for source in view.sources:
				selected.append({"source":source,"highlight":true,"installed":true})
			for source in view.get("context",[]):
				selected.append({"source":source,"highlight":false,"installed":true,"faint":true})
			panel.show_parts(game,selected,[],view)
		return
	texture = viewport.get_texture()
	viewport.render_target_update_mode = SubViewport.UPDATE_ONCE
	for child in stage.get_children():
		stage.remove_child(child)
		child.queue_free()
	if entries.is_empty():return
	var bounds = AABB()
	var first = true
	var detailed := false
	var focus: Array[MeshInstance3D] = []
	var authored = options.has("direction")
	var context_materials: Array[ShaderMaterial] = []
	var seals: Array[MeshInstance3D] = []
	if context_shader == null:
		context_shader = Shader.new()
		context_shader.code = CONTEXT_SHADER
	# Automatic diagrams share one unclipped context material; authored views
	# clip context to each figure, so they need their own.
	var unclipped: ShaderMaterial = null
	for entry in entries:
		var ref: Dictionary = game.source[game.source_uid(entry.source)]
		# The workshop resolves cuts, grouped nodes and mirrors into cached
		# meshes in the part frame. Only the instance belongs to this diagram.
		var mesh: MeshInstance3D = game._mesh(entry.source)
		detailed = detailed or mesh.mesh != ref.mesh
		mesh.transform = ref.transform
		# The step's parts draw in their shelf materials.
		mesh.material_override = null
		var rubber := _readable(mesh.mesh)
		if rubber != null:mesh.set_surface_override_material(0,rubber)
		var highlight: bool = entry.get("highlight",false)
		if highlight and str(entry.source).begins_with("OR-") and rubber != null and _round(mesh.mesh.get_aabb().size):seals.append(mesh)
		if highlight:
			focus.append(mesh)
			if not authored and not entry.get("installed",false):mesh.position.y -= 0.055
			if options.get("offsets",{}).has(entry.source):
				var offset = options.offsets[entry.source]
				mesh.position += Vector3(offset[0],offset[1],offset[2])
		if entry.get("faint",false) or not (highlight or entry.get("own_material",false)):
			if authored:
				var context_material = ShaderMaterial.new()
				context_material.shader = context_shader
				mesh.material_override = context_material
				context_materials.append(context_material)
			else:
				if unclipped == null:
					unclipped = ShaderMaterial.new()
					unclipped.shader = context_shader
				mesh.material_override = unclipped
		stage.add_child(mesh)
		var aabb: AABB = mesh.transform*mesh.mesh.get_aabb()
		if not authored or entry.get("highlight",false):
			bounds = aabb if first else bounds.merge(aabb)
			first = false
	var center = bounds.get_center()
	if authored:
		for context_material in context_materials:
			var padding: float = options.get("context_padding",0.018)
			context_material.set_shader_parameter("clip_min",bounds.position-Vector3.ONE*padding)
			context_material.set_shader_parameter("clip_max",bounds.end+Vector3.ONE*padding)
			var clip_axis = options.get("clip_axis",[0,1,0])
			var clip_range = options.get("clip_range",[-100,100])
			context_material.set_shader_parameter("clip_axis",Vector3(clip_axis[0],clip_axis[1],clip_axis[2]))
			context_material.set_shader_parameter("clip_range",Vector2(clip_range[0],clip_range[1]))
		var look = options.direction
		var up = options.get("up",[0,1,0])
		camera.position = center+Vector3(look[0],look[1],look[2]).normalized()*3.0
		camera.look_at(center,Vector3(up[0],up[1],up[2]))
		camera.near = 0.001
		var projected = camera.transform.affine_inverse()*bounds
		camera.size = maxf(maxf(projected.size.y,projected.size.x/float(viewport.size.x)*viewport.size.y)*1.2,0.085)
		if detailed and not focus.is_empty():_frame_models(focus)
		_thicken(seals)
		return
	camera.position = center+Vector3(0.35,-1.8,0.65)
	camera.look_at(center,Vector3.FORWARD)
	camera.size = maxf(bounds.size.length()*0.95,0.6)
	if detailed and not focus.is_empty():_frame_models(focus)
	_thicken(seals)

## Project each part separately. Rotating one enclosing world box would
## include empty corners between distant parts and shrink the actual figure.
func _frame_models(focus: Array[MeshInstance3D]) -> void:
	var inverse := camera.transform.affine_inverse()
	var box: AABB = (inverse*focus[0].transform)*focus[0].mesh.get_aabb()
	for i in range(1,focus.size()):
		var part := focus[i]
		box = box.merge((inverse*part.transform)*part.mesh.get_aabb())
	camera.translate_object_local(box.get_center()+Vector3.BACK*(box.size.z*.5+1.0))
	camera.size = maxf(box.size.y,box.size.x*viewport.size.y/viewport.size.x)*1.2
