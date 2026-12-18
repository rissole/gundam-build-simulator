extends RefCounted
## One loading bar for startup and stage preparation. Each run times its steps
## and stores them, so the next run weights the bar by real durations and it
## moves at an even pace instead of stalling on the slow steps. In the browser,
## startup reports to the page's own bar (web/shell.html), which already covers
## the download and engine start; elsewhere the bar is drawn here.
## Steps yield one frame each so the bar can redraw: never used by automated runs.

const TIMES_PATH = "user://loading-times.json"
const BACKGROUND = Color(0.10,0.13,0.16)
const BAR_SIZE = Vector2(360,6)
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
var fill: ColorRect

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
		fill.size.x = BAR_SIZE.x*value

func _make_layer() -> void:
	layer = CanvasLayer.new()
	layer.layer = 129
	layer.process_mode = Node.PROCESS_MODE_ALWAYS
	var cover = ColorRect.new()
	cover.color = BACKGROUND
	cover.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	cover.mouse_filter = Control.MOUSE_FILTER_STOP
	layer.add_child(cover)
	var track = ColorRect.new()
	track.color = Color(1,1,1,0.08)
	track.set_anchors_preset(Control.PRESET_CENTER)
	track.size = BAR_SIZE
	track.position = -BAR_SIZE/2
	cover.add_child(track)
	fill = ColorRect.new()
	fill.size = Vector2(0,BAR_SIZE.y)
	var material = ShaderMaterial.new()
	material.shader = Shader.new()
	material.shader.code = STRIPES
	fill.material = material
	track.add_child(fill)
	game.add_child(layer)

static func _stored() -> Dictionary:
	if not FileAccess.file_exists(TIMES_PATH):return {}
	var parsed = JSON.parse_string(FileAccess.get_file_as_string(TIMES_PATH))
	return parsed if parsed is Dictionary else {}
