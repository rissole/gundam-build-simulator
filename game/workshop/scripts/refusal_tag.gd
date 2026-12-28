extends Control
## The red tag a refused press raises just above the crosshair, where the player
## is looking (playtest 2026-12-29, PT8). It shakes once, stays a moment and
## fades. A second press takes its place and shakes again; a reason nobody pressed
## for doesn't shake. Tags never stack and never take input. All of its look is in the constants below.
const Icons = preload("res://scripts/screen_icons.gd")
const RED = Color("c62828")
const INK = Color.WHITE
const FONT = preload("res://assets/fonts/B612-Bold.ttf")
const TEXT_SIZE := 26
const ICON_SIZE := 26.0
const PADDING := Vector2(14,8)
const SPACE := 10.0
const CORNER := 5
## Longer reasons wrap at this width, below the step panel's edge.
const WIDEST := 440.0
## Clear screen between the crosshair and the tag.
const GAP := 58.0
## How far above the crosshair the tag may go to clear the thing aimed at. A
## bigger thing it can't clear, so it stays close.
const LIFT := 230.0
const MARGIN := 12.0
## Over a menu the tag stands at the top of the screen, off the buttons.
const MENU_TOP := 28.0
const SHAKE := 10.0
const SHAKE_SECONDS := .3
const SHAKES := 3.0
## Seconds up: a press, each word past the fifth, and a reason nobody pressed for.
const STAY := 1.2
const WORD_SECONDS := .25
const TOLD := 4.0
const FADE := .25
var label: Label
var _surface: StyleBoxFlat
var _icon: Texture2D
var _shaken := SHAKE_SECONDS
var _rest := Vector2.ZERO

func _init() -> void:
	name = "RefusalTag"
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_surface = StyleBoxFlat.new()
	_surface.bg_color = RED
	_surface.set_corner_radius_all(CORNER)
	label = Label.new()
	label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	label.add_theme_font_override("font",FONT)
	label.add_theme_font_size_override("font_size",TEXT_SIZE)
	label.add_theme_color_override("font_color",INK)
	label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	add_child(label)
	hide()

func _draw() -> void:
	draw_style_box(_surface,Rect2(Vector2.ZERO,size))
	if _icon != null:draw_texture_rect(_icon,Rect2(Vector2(PADDING.x,(size.y-ICON_SIZE)*.5).round(),Vector2.ONE*ICON_SIZE),false,INK)

## Seconds `text` stays up, its fade included.
static func seconds(text: String, told: bool) -> float:
	if told:return TOLD+FADE
	return STAY+WORD_SECONDS*maxi(0,text.split(" ",false).size()-5)+FADE

## Puts `text` up clear of the `busy` screen boxes.
func say(text: String, screen: Vector2, busy: Array[Rect2], over_menu: bool, shake: bool) -> void:
	if _icon == null:_icon = Icons.texture("no",3)
	label.text = text
	var line: float = FONT.get_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,-1,TEXT_SIZE).x
	var room := WIDEST-ICON_SIZE-SPACE-PADDING.x*2
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART if line > room else TextServer.AUTOWRAP_OFF
	var words := Vector2(minf(ceilf(line)+1.0,room),FONT.get_multiline_string_size(text,HORIZONTAL_ALIGNMENT_LEFT,room if line > room else -1.0,TEXT_SIZE).y)
	label.position = Vector2(PADDING.x+ICON_SIZE+SPACE,PADDING.y)
	label.size = words
	size = Vector2(label.position.x+words.x+PADDING.x,maxf(words.y,ICON_SIZE)+PADDING.y*2)
	_rest = Vector2((screen.x-size.x)*.5,MENU_TOP) if over_menu else _above_crosshair(screen,busy)
	_shaken = 0.0 if shake else SHAKE_SECONDS
	queue_redraw()
	step(0.0,1.0)

## The tag's place: right above the crosshair, or higher where that clears a box.
func _above_crosshair(screen: Vector2, busy: Array[Rect2]) -> Vector2:
	var at := Vector2((screen.x-size.x)*.5,screen.y*.5-GAP-size.y)
	var floor_y := screen.y*.5-GAP
	for pass_number in busy.size():
		for box in busy:
			var over := box.position.y-MARGIN
			if screen.y*.5-over > LIFT or over-size.y < MARGIN:continue
			if box.intersects(Rect2(at.x-SHAKE,floor_y-size.y,size.x+SHAKE*2,size.y)):floor_y = over
	at.y = floor_y-size.y
	return at

## One frame: the shake, and the fade over the last of the `left` seconds.
func step(delta: float, left: float) -> void:
	_shaken = minf(SHAKE_SECONDS,_shaken+delta)
	var spent := _shaken/SHAKE_SECONDS
	position = _rest+Vector2(sin(spent*TAU*SHAKES)*SHAKE*(1.0-spent),0)
	modulate.a = clampf(left/FADE,0.0,1.0)

func shaking() -> bool:return _shaken < SHAKE_SECONDS
