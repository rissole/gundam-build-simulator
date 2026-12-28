extends RefCounted
## White line art shared by the HUD and menus. Rasterize once per shape, then
## tint for each surface. Keep the paths in the same 16 px square as the lock.
const PATHS = {
	"lock": "M3.2 7.2H12.8V13.6H3.2Z M5.4 7.2V5.1a2.6 2.6 0 0 1 5.2 0v2.1",
	"tick": "M2.5 8L6.5 12L13.5 3.5",
	"warning": "M8 1.5L15 14H1Z M8 6V9 M8 11.5V11.6",
	"no": "M8 1.6A6.4 6.4 0 1 1 8 14.4A6.4 6.4 0 1 1 8 1.6 M3.5 3.5L12.5 12.5",
	"right": "M2 8H14 M10 4L14 8L10 12",
	"up": "M8 14V2 M4 6L8 2L12 6",
	"down": "M8 2V14 M4 10L8 14L12 10",
	"open": "M3 6L8 11L13 6",
	"closed": "M6 3L11 8L6 13",
	"refresh": "M2.5 6A5.8 5.8 0 1 1 2.5 10 M2.5 1.5V6H7"
}
static var _textures := {}

## `detail` draws the shape that many times finer, for one shown larger than 16 px.
static func texture(kind: String, detail: int = 1) -> Texture2D:
	var key := "%s:%d" % [kind,detail]
	if not _textures.has(key):
		var svg := '<svg xmlns="http://www.w3.org/2000/svg" width="16" height="16"><path d="%s" fill="none" stroke="white" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"/></svg>' % PATHS[kind]
		var image := Image.new()
		if image.load_svg_from_string(svg,detail) != OK:return null
		_textures[key] = ImageTexture.create_from_image(image)
	return _textures[key]

static func make(kind: String, ink: Color, span: int = 16) -> TextureRect:
	var icon := TextureRect.new()
	icon.texture = texture(kind)
	icon.modulate = ink
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	icon.custom_minimum_size = Vector2(span,span)
	icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	icon.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return icon

## The rope and platform captions are centred Labels. Reserve a non-breaking
## gap after each height key, including when the key ends the line.
const GAP = "\u00a0\u00a0\u00a0"
static func height_keys(text: String) -> String:
	return text.replace("Space up","Space "+GAP).replace("C down","C "+GAP)

static func draw_height_keys(label: Label) -> void:
	var font := label.get_theme_font("font")
	var px := label.get_theme_font_size("font_size")
	var ink := label.get_theme_color("font_color")
	var y := label.get_line_height() * .5
	for line in label.text.split("\n"):
		if line.contains(GAP):
			var x := (label.size.x - font.get_string_size(line,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x) * .5
			var half_gap := font.get_string_size(GAP,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x * .5
			for key in ["Space ","C "]:
				var pos: int = line.find(key+GAP)
				if pos < 0:continue
				var prefix: String = line.left(pos+key.length())
				var mid := x + font.get_string_size(prefix,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x + half_gap
				label.draw_texture(texture("up" if key == "Space " else "down"),Vector2(mid-8,y-8).round(),ink)
		y += label.get_line_height() + label.get_theme_constant("line_spacing")
