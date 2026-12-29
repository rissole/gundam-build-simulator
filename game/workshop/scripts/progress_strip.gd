extends Control
## The bar under the step panel's title row: one segment for each step of the
## chapter (playtest 2026-12-29, PT5). Done steps are green, the current one
## fills with amber a little further at every action, each with a small bright
## pop, and flashes when it is done. The current segment is wider than the rest,
## so one bolt of twenty still shows. Where a chapter has so many steps that the
## others would be slivers, they join into one plain bar on either side of it.
const BAR := 8.0
## Room above and below the bar for the pop.
const HEADROOM := 3.0
const GAP := 2.0
const CURRENT_WIDTH := 96.0
## Segments thinner than this join.
const THINNEST := 4.0
const EMPTY = Color("3c4d57")
const DONE = Color("4fb286")
const NOW = Color("ffba32")
## The current segment's empty part: a little of the amber, so an untouched step
## shows where the player is.
const NOW_EMPTY = Color("6b5a35")
const BRIGHT = Color("fffbe9")
const FILL_SECONDS := .28
const POP_SECONDS := .4
const POP_WIDTH := 7.0
const FLASH_SECONDS := .5
const MOVE_SECONDS := .35
## {"chapter", "index" from 0, "done": a bool for each step, "fill" 0 to 1}.
var shown: Dictionary = {}
## What to show once the step that was just finished has flashed.
var next: Dictionary = {}
## The current segment's fill as drawn; it eases to shown.fill.
var fill := 0.0
var pop := 0.0
var flash := 0.0
## The step the wide segment stands at; between two steps while it moves on.
var focus := 0.0
var _from := 0.0
var _filling := 0.0
var _moving := 0.0
var _focus_from := 0.0

func _init() -> void:
	name = "ProgressStrip"
	custom_minimum_size.y = BAR+HEADROOM*2
	size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mouse_filter = Control.MOUSE_FILTER_IGNORE

func _ready() -> void:set_process(false)

## `finished`: the step shown until now is done, so it fills up and flashes
## before the bar goes on to `state`.
func show_step(state: Dictionary, finished: bool) -> void:
	if state == shown and next.is_empty():return
	var same: bool = not shown.is_empty() and state.chapter == shown.chapter and state.index == shown.index
	if shown.is_empty() or not is_visible_in_tree():_snap(state)
	elif not next.is_empty() and not same:next = state
	elif same:
		next = {}
		if state.fill > shown.fill:pop = 1.0
		_fill_to(state)
	elif finished:
		next = state
		pop = 1.0
		flash = 1.0
		var full := shown.duplicate()
		full.fill = 1.0
		_fill_to(full)
	else:_go_to(state)
	set_process(true)
	queue_redraw()

func _fill_to(state: Dictionary) -> void:
	shown = state
	_from = fill
	_filling = 1.0

func _go_to(state: Dictionary) -> void:
	var near: bool = state.chapter == shown.chapter and absi(state.index-shown.index) == 1
	shown = state
	next = {}
	fill = state.fill
	_filling = 0.0
	if near:
		_focus_from = focus
		_moving = 1.0
	else:focus = state.index

func _snap(state: Dictionary) -> void:
	shown = state
	next = {}
	fill = state.fill
	focus = state.index
	pop = 0.0;flash = 0.0;_filling = 0.0;_moving = 0.0

func busy() -> bool:return pop > 0.0 or flash > 0.0 or _filling > 0.0 or _moving > 0.0

func _process(delta: float) -> void:
	pop = maxf(0.0,pop-delta/POP_SECONDS)
	flash = maxf(0.0,flash-delta/FLASH_SECONDS)
	_filling = maxf(0.0,_filling-delta/FILL_SECONDS)
	fill = lerpf(shown.fill,_from,pow(_filling,3.0))
	if _moving > 0.0:
		_moving = maxf(0.0,_moving-delta/MOVE_SECONDS)
		focus = lerpf(shown.index,_focus_from,smoothstep(0.0,1.0,_moving))
	if flash <= 0.0 and not next.is_empty():_go_to(next)
	queue_redraw()
	if not busy():set_process(false)

## Where each segment stands across the bar: [left, width] for every step.
func segments() -> Array:
	var count: int = shown.done.size()
	var wide := maxf(CURRENT_WIDTH,(size.x-GAP*(count-1))/count) if count > 1 else size.x
	var others := (size.x-wide-GAP*(count-1))/maxi(1,count-1)
	var gap := GAP if others >= THINNEST else 0.0
	if gap == 0.0:others = (size.x-wide-GAP*2)/(count-1)
	var result := []
	var x := 0.0
	for i in count:
		var near := maxf(0.0,1.0-absf(i-focus))
		var width := lerpf(others,wide,near)
		# The wide segment stands clear of its neighbours in a joined bar too.
		if gap == 0.0 and i > 0:x += GAP*maxf(near,maxf(0.0,1.0-absf(i-1-focus)))
		result.append([x,width])
		x += width+gap
	return result

func _draw() -> void:
	if shown.is_empty():return
	var row := segments()
	for i in row.size():
		var box := Rect2(row[i][0],HEADROOM,row[i][1],BAR)
		var current: bool = i == shown.index
		draw_rect(box,NOW_EMPTY if current else DONE if shown.done[i] else EMPTY)
		if not current:continue
		var finished: bool = not next.is_empty()
		var full := Rect2(box.position,Vector2(box.size.x*fill,BAR))
		if finished:draw_rect(full.grow_individual(0,HEADROOM*flash,0,HEADROOM*flash),DONE.lerp(BRIGHT,flash))
		else:draw_rect(full,NOW)
		if pop > 0.0 and not finished:
			var tip := Rect2(maxf(box.position.x,full.end.x-POP_WIDTH),HEADROOM,minf(POP_WIDTH,full.size.x),BAR)
			draw_rect(tip.grow_individual(0,HEADROOM*pop,0,HEADROOM*pop),Color(BRIGHT,pop))
