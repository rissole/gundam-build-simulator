extends HBoxContainer
## The crane's keys, on screen while the player rides until each one has moved the
## crane: W A S D as they lie on the keyboard, Space up and C down (on foot C
## crouches). A used key's cap goes and stays away; what is left shows on the
## next ride (playtest 2026-12-29). Remembered beside the save, not in it: whoever
## restarts or picks another stage still knows the keys. Forgotten when a game starts
## in the orientation room, where a new player does (workshop.gd _teach_again).
const PATH = "user://crane-keys.json"
const LETTERS = {KEY_W:"W",KEY_A:"A",KEY_S:"S",KEY_D:"D",KEY_SPACE:"Space",KEY_C:"C"}
const TRAVEL = [KEY_W,KEY_A,KEY_S,KEY_D]
const LIFT = [KEY_SPACE,KEY_C]
## A key is used once it has carried the crane this far, in metres: a refused one
## has taught nothing.
const USED = .1
const FADE = .25
const INK = Color("f6f2e7")
## Between the crosshair's prompt and the toasts, which start 180 up.
const ABOVE_BOTTOM = 196.0
var hud: CanvasLayer
## Where the used keys are kept; empty keeps them for this session only.
var path := ""
var used := {}
## What each key shows: its cap, and Space's and C's arrow with it.
var caps := {}
## [panel, its keys]
var groups: Array = []
var _carried := {}

func setup(owner_hud: CanvasLayer, keep: String) -> void:
	hud = owner_hud;path = keep;name = "CraneKeys"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation",10)
	set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	grow_horizontal = Control.GROW_DIRECTION_BOTH;grow_vertical = Control.GROW_DIRECTION_BEGIN
	offset_top = -ABOVE_BOTTOM;offset_bottom = -ABOVE_BOTTOM
	var travel := _grid(TRAVEL,3)
	for code in [0,KEY_W,0,KEY_A,KEY_S,KEY_D]:
		var cell: Control = _cap(code) if code != 0 else Control.new()
		cell.mouse_filter = Control.MOUSE_FILTER_IGNORE
		travel.add_child(cell)
	var lift := _grid(LIFT,1)
	for code in LIFT:
		var row := HBoxContainer.new()
		row.mouse_filter = Control.MOUSE_FILTER_IGNORE;row.alignment = BoxContainer.ALIGNMENT_END
		row.add_theme_constant_override("separation",6)
		row.add_child(_cap(code));row.add_child(hud.Icons.make("up" if code == KEY_SPACE else "down",INK,20))
		caps[code] = row
		lift.add_child(row)
	hide()
	_recall()

func _grid(keys: Array, columns: int) -> GridContainer:
	var panel := PanelContainer.new()
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_theme_stylebox_override("panel",hud.style(hud.SLATE,Color("a6bac322"),10))
	add_child(panel)
	var grid := GridContainer.new()
	grid.columns = columns;grid.mouse_filter = Control.MOUSE_FILTER_IGNORE
	for axis in ["h_separation","v_separation"]:grid.add_theme_constant_override(axis,4)
	panel.add_child(grid)
	groups.append([panel,keys])
	return grid

func _cap(code: Key) -> Control:
	var cap: Control = hud.keycap(LETTERS[code],20)
	cap.custom_minimum_size = Vector2(36,34)
	caps[code] = cap
	return cap

func done(keys: Array = LETTERS.keys()) -> bool:return keys.all(func(code):return used.has(code))

## A ride begins: the keys not used yet, in the middle.
func begin() -> void:
	for code in caps:caps[code].modulate.a = 0.0 if used.has(code) else 1.0
	for group in groups:
		group[0].visible = not done(group[1]);group[0].modulate.a = 1.0
	visible = not done()

## The crane moved by `step` while these keys were held: {key: the way it drives}.
func carried(step: Vector3, held: Dictionary) -> void:
	for code in held:
		if used.has(code):continue
		_carried[code] = float(_carried.get(code,0.0))+maxf(0.0,step.dot(held[code]))
		if _carried[code] < USED:continue
		used[code] = true
		_fade(caps[code])
		for group in groups:
			if code in group[1] and done(group[1]):_fade(group[0])
		_remember()

## Fades out in its place, so the caps still to press stay where they are.
func _fade(what: Control) -> void:
	create_tween().tween_property(what,"modulate:a",0.0,FADE)

func _recall() -> void:
	if path.is_empty() or not FileAccess.file_exists(path):return
	var json := JSON.new()
	if json.parse(FileAccess.get_file_as_string(path)) != OK or not json.data is Array:return
	for code in LETTERS:
		if LETTERS[code] in json.data:used[code] = true

static func forget(kept: String) -> void:
	if not kept.is_empty() and FileAccess.file_exists(kept):DirAccess.remove_absolute(ProjectSettings.globalize_path(kept))

func _remember() -> void:
	if path.is_empty():return
	var file := FileAccess.open(path,FileAccess.WRITE)
	if file != null:file.store_string(JSON.stringify(used.keys().map(func(code):return LETTERS[code])))
