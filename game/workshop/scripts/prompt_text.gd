extends VBoxContainer
## The aimed object's prompt: its name, then at most one detail line. With nothing
## to press the last line is the refusal, amber behind the warning sign.
const Style = preload("res://scripts/screen_style.gd")
## The words as targeting gave them, name and detail on their own lines.
var text: String = ""
var name_label: Label
var status_label: Label
var refusal_row: HBoxContainer
var refusal_label: Label

func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_theme_constant_override("separation",3)
	name_label = _line(&"Heading","text")
	add_child(name_label)
	status_label = _line(&"Body","secondary")
	add_child(status_label)
	refusal_row = HBoxContainer.new()
	refusal_row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	refusal_row.add_theme_constant_override("separation",7)
	refusal_row.add_child(Style.warning_sign(&"Body"))
	refusal_label = _line(&"Body","amber")
	refusal_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	refusal_row.add_child(refusal_label)
	add_child(refusal_row)

func _line(role: StringName, tint: String) -> Label:
	var node := Label.new()
	node.theme_type_variation = role
	node.add_theme_color_override("font_color",Style.colour(tint))
	node.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return node

## Shows `value`, at most `room` pixels wide, and returns the width it takes.
func show_text(value: String, offered: bool, room: float) -> float:
	text = value
	var lines: PackedStringArray = value.split("\n",false)
	var refusal := "" if offered or lines.is_empty() else lines[-1]
	if not refusal.is_empty():lines.remove_at(lines.size()-1)
	name_label.text = lines[0] if not lines.is_empty() else ""
	status_label.text = "\n".join(lines.slice(1)) if lines.size() > 1 else ""
	refusal_label.text = refusal
	name_label.visible = not name_label.text.is_empty()
	status_label.visible = not status_label.text.is_empty()
	refusal_row.visible = not refusal.is_empty()
	var sign_room := Style.font_size(&"Body")+8.0
	var wide := maxf(Style.width(name_label.text,&"Heading"),Style.width(status_label.text,&"Body"))
	if not refusal.is_empty():wide = maxf(wide,Style.width(refusal,&"Body")+sign_room)
	return minf(wide,room)

## Fixes the width the wrapped lines break at.
func fit(wide: float) -> void:
	name_label.custom_minimum_size.x = wide
	status_label.custom_minimum_size.x = wide
	refusal_label.custom_minimum_size.x = wide-Style.font_size(&"Body")-8.0
	custom_minimum_size.x = wide
	size = Vector2(wide,0)
