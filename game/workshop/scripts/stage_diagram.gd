extends Control
## Stage picker preview: a schematic front view of the robot. Modules finished by
## earlier stages are filled, this stage's are highlighted and later ones are outlines.
const Stages = preload("res://scripts/build_stages.gd")
const Style = preload("res://scripts/screen_style.gd")
## Robot's own sides: its left is on the viewer's right. Rects in a 100 × 140 frame
## (L/R labels sit under the feet), drawn in this order: the backpack first, so it
## peeks out behind the shoulders.
const SHAPES = [
	["backpack",Rect2(36,13,28,10)],
	["head",Rect2(43,1,14,15)],
	["chest",Rect2(33,19,34,25)],
	["core",Rect2(41,44,18,9)],
	["hip",Rect2(37,53,26,8)],
	["right_pauldron",Rect2(17,17,17,13)],
	["left_pauldron",Rect2(66,17,17,13)],
	["right_arm",Rect2(20,31,11,32)],
	["left_arm",Rect2(69,31,11,32)],
	["right_leg",Rect2(37,62,12,54)],
	["left_leg",Rect2(51,62,12,54)],
	["right_foot",Rect2(33,117,16,10)],
	["left_foot",Rect2(51,117,16,10)],
]
const FRAME = Vector2(100,140)
## Done (green), this stage (amber: the thing to do) and later (outlines).
static var DONE: Color = Style.colour("ready")
static var ACTIVE: Color = Style.colour("amber")
static var LATER: Color = Style.colour("dim")
## Module id → "done", "active" or "later".
var states: Dictionary = {}

## Colours the diagram for the start of `stage`; "" shows every module as later.
func show_stage(stage: String) -> void:
	states = module_states(stage)
	queue_redraw()

## Modules an earlier stage worked on are done; this stage's are active.
static func module_states(stage: String) -> Dictionary:
	var result: Dictionary = {}
	for shape in SHAPES:result[shape[0]] = "later"
	for s in Stages.DATA.stages:
		var here: bool = s.id == stage
		for module in s.modules:result[module] = "active" if here else "done"
		if here:break
	if stage.is_empty():
		for module in result:result[module] = "later"
	elif stage == Stages.ALL.back():
		for module in result:result[module] = "done"
	return result

func _draw() -> void:
	var scale_by: float = minf(size.x/FRAME.x,size.y/FRAME.y)
	var origin: Vector2 = (size-FRAME*scale_by)*0.5
	for shape in SHAPES:
		var rect: Rect2 = shape[1]
		var area := Rect2(origin+rect.position*scale_by,rect.size*scale_by)
		draw_style_box(_box(str(states.get(shape[0],"later"))),area)
	var font: Font = Style.font(&"Small")
	var px: int = Style.font_size(&"Small")
	for side in [["R",Rect2(33,117,16,10)],["L",Rect2(51,117,16,10)]]:
		var under: Rect2 = side[1]
		var width: float = font.get_string_size(side[0],HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
		var at: Vector2 = origin+Vector2(under.get_center().x,under.end.y)*scale_by+Vector2(-width*0.5,15)
		draw_string(font,at,side[0],HORIZONTAL_ALIGNMENT_LEFT,-1,px,Style.colour("secondary"))

func _box(state: String) -> StyleBoxFlat:
	var box := StyleBoxFlat.new()
	box.set_corner_radius_all(2)
	box.set_border_width_all(1)
	match state:
		"done":
			box.bg_color = Color(DONE,0.45)
			box.border_color = Color(DONE,0.8)
		"active":
			box.bg_color = Color(ACTIVE,0.7)
			box.border_color = ACTIVE
			box.set_border_width_all(2)
		_:
			box.bg_color = Color(LATER,0.06)
			box.border_color = Color(LATER,0.4)
	return box
