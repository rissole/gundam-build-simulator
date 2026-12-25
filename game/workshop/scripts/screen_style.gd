extends RefCounted
## The one look of every 2D screen. Colours, the four text sizes and the panel and
## button boxes live in assets/screen-theme.tres (the project theme); the drawn
## icons in assets/icons/. Screens name a role or a colour, never a number.
const THEME: Theme = preload("res://assets/screen-theme.tres")
const ICONS := "res://assets/icons/%s.svg"
## Arrows written in running text are drawn as icons by write().
const ARROWS := {"←":"arrow-left","→":"arrow-right","↑":"arrow-up","↓":"arrow-down"}
static var _icons: Dictionary = {}

## A named colour: text, secondary, dim, amber (the current thing to do and
## warnings), ready, panel, inset, raised, border, edge, ink, shade.
static func colour(name: String) -> Color:
	return THEME.get_color(name,"Screen")

## A copy of a panel variation's box, for a control that changes its own.
static func box(variation: StringName) -> StyleBoxFlat:
	return THEME.get_stylebox("panel",variation).duplicate()

static func font(role: StringName) -> Font:
	return THEME.get_font("font",role)

static func font_size(role: StringName) -> int:
	return THEME.get_font_size("font_size",role)

## The height of one line of a role's text.
static func line(role: StringName) -> float:
	return font(role).get_height(font_size(role))

static func width(text: String, role: StringName) -> float:
	var widest := 0.0
	for part in text.split("\n"):
		widest = maxf(widest,font(role).get_string_size(part,HORIZONTAL_ALIGNMENT_LEFT,-1,font_size(role)).x)
	return ceilf(widest)

## An icon `px` canvas pixels square, drawn from its SVG at that size so it stays
## crisp at every window scale. White: tint it with modulate or a theme colour.
static func icon(name: String, px: int) -> Texture2D:
	var key := "%s/%d"%[name,px]
	if not _icons.has(key):
		var source: String = (load(ICONS%name) as DPITexture).get_source()
		_icons[key] = DPITexture.create_from_string(source,px/24.0)
	return _icons[key]

static func icon_rect(name: String, px: int, tint: String = "text") -> TextureRect:
	var rect := TextureRect.new()
	rect.texture = icon(name,px)
	rect.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	rect.custom_minimum_size = Vector2(px,px)
	rect.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	rect.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.modulate = colour(tint)
	rect.set_meta("icon",name)
	return rect

## An icon beside text that may wrap: centred on the first line, not the block.
static func beside(mark: Control, role: StringName, wide: float = 0.0) -> Control:
	var holder := CenterContainer.new()
	holder.custom_minimum_size = Vector2(maxf(wide,mark.custom_minimum_size.x),line(role))
	holder.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(mark)
	return holder

## A small round mark: filled with `fill`, ringed with `ring` ("" for neither).
static func dot(px: int, fill: String, ring: String = "") -> Control:
	var node := Panel.new()
	node.custom_minimum_size = Vector2(px,px)
	node.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
	node.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var surface := StyleBoxFlat.new()
	surface.set_corner_radius_all(ceili(px/2.0))
	surface.draw_center = not fill.is_empty()
	if not fill.is_empty():surface.bg_color = colour(fill)
	if not ring.is_empty():
		surface.set_border_width_all(1 if px < 12 else 2)
		surface.border_color = colour(ring)
	node.add_theme_stylebox_override("panel",surface)
	return node

## The warning sign beside an amber line of `role` text.
static func warning_sign(role: StringName) -> Control:
	return beside(icon_rect("warning",font_size(role)+1,"amber"),role)

## A RichTextLabel showing `text` with its typed arrows drawn. The words are kept
## as given in the "plain" meta.
static func write(rich: RichTextLabel, text: String) -> void:
	if rich.get_meta("plain","") == text:return
	rich.set_meta("plain",text)
	rich.clear()
	var px := rich.get_theme_font_size("normal_font_size")
	var run := ""
	for letter in text:
		if ARROWS.has(letter):
			rich.add_text(run);run = ""
			rich.add_image(icon(ARROWS[letter],px),px,px,rich.get_theme_color("default_color"),INLINE_ALIGNMENT_CENTER)
		else:run += letter
	rich.add_text(run)

static func rich(variation: StringName = &"") -> RichTextLabel:
	var node := RichTextLabel.new()
	node.theme_type_variation = variation
	node.fit_content = true
	node.scroll_active = false
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return node
