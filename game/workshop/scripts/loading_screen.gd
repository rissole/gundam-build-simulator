extends RefCounted
## One loading bar for startup and stage preparation. Each run times its steps
## and stores them, so the next run weights the bar by real durations and it
## moves at an even pace instead of stalling on the slow steps. In the browser,
## startup reports to the page's own bar (web/shell.html), which already covers
## the download and engine start; elsewhere the bar is drawn here.
## Steps yield one frame each so the bar can redraw: never used by automated runs.

const TIMES_PATH = "user://loading-times.json"
const BACKGROUND = Color(0.10,0.13,0.16)
## The logo without its wedge; the wedge is drawn here as the bar.
const LOGO = "res://assets/branding/mecha-war-corp-base.svg"
const LOGO_SIZE = Vector2(1358,360)
const LOGO_WIDTH = 560.0
## The wedge in logo pixels: tip at the cog's hub, then its slanted right edge.
const WEDGE = [Vector2(125,178),Vector2(386,140),Vector2(367,213)]
const WEDGE_FROM = 125.0
const WEDGE_TO = 386.0
const QUOTE = "“We're a technology company.”"
const STRIPES = """shader_type canvas_item;
uniform vec4 lit : source_color = vec4(0.96,0.56,0.16,1.0);
uniform vec4 dark : source_color = vec4(0.62,0.33,0.08,1.0);
void fragment(){
	float band = fract((FRAGCOORD.x + FRAGCOORD.y - TIME * 40.0) / 14.0);
	COLOR = band < 0.5 ? lit : dark;
}"""

var game: Node
var key: String
var names: Array = []
var defaults: Dictionary = {}
var weights: Dictionary = {}
var measured: Dictionary = {}
var done := 0.0
var shown := 0.0
var current := ""
var started_usec := 0
var step_usec := 0
var web_page := false
var layer: CanvasLayer
var fill: Control

## `names` are the steps in order; `defaults` gives milliseconds for steps with
## no stored time yet. `web_page` reports to the browser page's bar instead of
## drawing one.
func _init(workshop: Node, run_key: String, step_names: Array, default_ms: Dictionary = {}, use_web_page: bool = false) -> void:
	game = workshop
	key = run_key
	names = step_names
	defaults = default_ms
	# The page's bar is gone after the first load; a reload draws in game.
	web_page = use_web_page and OS.has_feature("web") \
		and bool(JavaScriptBridge.eval("Boolean(window.workshopLoading && window.workshopLoading.active)"))
	var stored: Dictionary = _stored().get(key,{})
	for name in names:
		weights[name] = maxf(1.0,float(stored.get(name,defaults.get(name,100.0))))
	if not web_page:_make_layer()
	started_usec = Time.get_ticks_usec()
	step_usec = started_usec
	current = names[0] if not names.is_empty() else ""

## Finishes the current step and starts `next` (or nothing), then yields a frame.
func step(next: String = "") -> void:
	mark(next)
	await game.get_tree().process_frame

## As step(), without yielding, for callers that already yield between steps.
func mark(next: String = "") -> void:
	var now = Time.get_ticks_usec()
	if not current.is_empty():
		measured[current] = (now-step_usec)/1000.0
		done += weights.get(current,0.0)
	current = next
	step_usec = now
	_show(0.0)

## Progress through the current step, 0 to 1, without yielding.
func partial(amount: float) -> void:
	_show(clampf(amount,0.0,1.0))

## Stores this run's step times and removes the bar.
func finish() -> void:
	if not current.is_empty():measured[current] = (Time.get_ticks_usec()-step_usec)/1000.0
	var all = _stored()
	# Merge: a stage run to an early stage times only the stages before it.
	var times: Dictionary = all.get(key,{}) if all.get(key) is Dictionary else {}
	times.merge(measured,true)
	all[key] = times
	var file = FileAccess.open(TIMES_PATH,FileAccess.WRITE)
	if file != null:file.store_string(JSON.stringify(all))
	if web_page:
		JavaScriptBridge.eval("window.workshopLoading && window.workshopLoading.done(%d)" % int((Time.get_ticks_usec()-started_usec)/1000.0))
	if is_instance_valid(layer):layer.queue_free()

func fraction(within: float = 0.0) -> float:
	var total = 0.0
	for name in names:total += weights[name]
	return 0.0 if total <= 0.0 else clampf((done+weights.get(current,0.0)*within)/total,0.0,1.0)

func _show(within: float) -> void:
	# Never backwards: the warm-up's settle count can restart.
	shown = maxf(shown,fraction(within))
	var value = shown
	if web_page:
		JavaScriptBridge.eval("window.workshopLoading && window.workshopLoading.progress(%f)" % value)
	elif is_instance_valid(fill):
		fill.set_meta("value",value)
		fill.queue_redraw()

func _make_layer() -> void:
	layer = CanvasLayer.new()
	layer.layer = 129
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	var cover = ColorRect.new()
	cover.color = BACKGROUND
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cover.mouse_filter = Control.MOUSE_FILTER_STOP
	layer.add_child(cover)
	var column = VBoxContainer.new()
	column.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	column.grow_horizontal = Control.GROW_DIRECTION_BOTH
	column.grow_vertical = Control.GROW_DIRECTION_BOTH
	column.alignment = BoxContainer.ALIGNMENT_CENTER
	column.add_theme_constant_override("separation",28)
	column.mouse_filter = Control.MOUSE_FILTER_IGNORE
	cover.add_child(column)
	var scale := LOGO_WIDTH/LOGO_SIZE.x
	var logo = TextureRect.new()
	logo.texture = load(LOGO)
	logo.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode = TextureRect.STRETCH_SCALE
	logo.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	logo.custom_minimum_size = LOGO_SIZE*scale
	logo.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	column.add_child(logo)
	var wedge := PackedVector2Array()
	for point in WEDGE:wedge.append(point*scale)
	var track = Control.new()
	track.set_anchors_preset(Control.PRESET_FULL_RECT)
	track.mouse_filter = Control.MOUSE_FILTER_IGNORE
	track.draw.connect(func():track.draw_colored_polygon(wedge,Color(0.96,0.56,0.16,0.16)))
	logo.add_child(track)
	fill = Control.new()
	fill.set_anchors_preset(Control.PRESET_FULL_RECT)
	fill.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var material = ShaderMaterial.new()
	material.shader = Shader.new()
	material.shader.code = STRIPES
	fill.material = material
	var bar: Control = fill
	bar.draw.connect(func():
		var reach := (WEDGE_FROM+(WEDGE_TO-WEDGE_FROM)*float(bar.get_meta("value",0.0)))*scale
		var done := PackedVector2Array([Vector2(0,0),Vector2(reach,0),Vector2(reach,LOGO_SIZE.y*scale),Vector2(0,LOGO_SIZE.y*scale)])
		for part in Geometry2D.intersect_polygons(wedge,done):
			# A sliver at some progress values cannot be triangulated; skip it.
			if not Geometry2D.triangulate_polygon(part).is_empty():bar.draw_colored_polygon(part,Color.WHITE))
	logo.add_child(fill)
	var quote = Label.new()
	quote.text = QUOTE
	quote.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	quote.add_theme_font_size_override("font_size",17)
	quote.add_theme_color_override("font_color",Color("8a9a9b"))
	column.add_child(quote)
	game.add_child(layer)

static func _stored() -> Dictionary:
	if not FileAccess.file_exists(TIMES_PATH):return {}
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(TIMES_PATH))
	return parsed if parsed is Dictionary else {}
