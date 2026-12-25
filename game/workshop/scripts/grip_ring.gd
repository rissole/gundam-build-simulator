extends Control
const Style = preload("res://scripts/screen_style.gd")
## The hand on a wheel's rim while E turns it: a small ring that replaces the
## crosshair and circles with the mouse (rig design language A2, spin).
func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	size = Vector2(28,28)
	hide()

func _draw() -> void:
	var tint := Color(Style.colour("text"),.82)
	draw_arc(size/2,9.0,0,TAU,32,tint,2.0,true)
	draw_circle(size/2,2.0,tint)
