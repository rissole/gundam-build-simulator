extends RefCounted
## The way round what stands between the player and a place hidden from them ("Can't see from here"):
## over the floor to the nearest spot that shows it within reach, standing or crouched. For any place:
##
##   var spot = floor_way.to(key, point, func(eye):return targeting.can_see(…, eye))    # every frame it stays hidden
##   if spot != null:cue_marker.step_to(spot)
##   floor_way.forget()                                                                 # once it shows
##
## A flood over the floor from the player's feet, some cells a frame. Cells lie closer together than a
## player is wide, so where two neighbours have room for them, the step between has too.
const Controller = preload("res://scripts/player_controller.gd")
const CELL := .35
const CELLS_PER_FRAME := 24
## No further than this, in metres of way.
const FURTHEST := 12.0
## So far off the way, or with none found so far from where it was looked for, it is looked for again.
const STRAY := .8
## Well within reach, so that they needn't stand on the spot to the centimetre.
const SPARE := .12
const ROUND := [Vector2i(1,0),Vector2i(-1,0),Vector2i(0,1),Vector2i(0,-1),Vector2i(1,1),Vector2i(1,-1),Vector2i(-1,1),Vector2i(-1,-1)]
var game: Node
var _key := ""
var _start := Vector3.ZERO
## Cell -> the cell it was come to from, of those looked at; [cost, cell] of those still to do, cheapest last.
var _from := {}
var _cost := {}
var _next := []
var _found := false
## Where it leads, from the first step to the last, and how far along it they are.
var way: Array[Vector3] = []
var _at := 0

func _init(workshop: Node) -> void:game = workshop

func forget() -> void:
	_key = ""
	way = []
	_next = []

func _feet() -> Vector3:return game.camera.global_position-Vector3.UP*game.camera.position.y

## Where to step next for the place `key` at `point`; null while it is looked for, or with no way there.
func to(key: String, point: Vector3, sees: Callable) -> Variant:
	var stands = game.equipment.get_equipment("work_stands")
	if stands == null:return null
	var feet := _feet()
	if key != _key or _next.is_empty() and _strayed(feet):_begin(key,feet)
	if not _found:
		_search(point,sees,stands)
		if not _found:return null
		_at = 0
	if way.is_empty():return null
	# On to the furthest spot they can walk to straight, a few looks a frame.
	for n in 3:
		if _at < way.size()-1 and stands.walks_to(feet,way[_at+1]):_at += 1
	return way[_at]

func _strayed(feet: Vector3) -> bool:
	if way.is_empty():return feet.distance_to(_start) > STRAY
	# Between the spot behind them and the one ahead they are on it.
	var behind: Vector3 = way[_at-1] if _at > 0 else _start
	return Geometry3D.get_closest_point_to_segment(feet,behind,way[_at]).distance_to(feet) > STRAY and not game.equipment.get_equipment("work_stands").walks_to(feet,way[_at])

func _begin(key: String, feet: Vector3) -> void:
	_key = key;_start = feet
	_from = {Vector2i.ZERO:Vector2i.ZERO};_cost = {Vector2i.ZERO:0.0};_next = [[0.0,Vector2i.ZERO]]
	_found = false
	way = [];_at = 0

func _spot(cell: Vector2i) -> Vector3:return _start+Vector3(cell.x,0,cell.y)*CELL

func _search(point: Vector3, sees: Callable, stands: Node) -> void:
	for n in CELLS_PER_FRAME:
		if _next.is_empty():
			_found = true
			return
		var entry: Array = _next.pop_back()
		var cell: Vector2i = entry[1]
		if entry[0] > _cost[cell]:continue
		if cell != Vector2i.ZERO:
			# Room for them is only asked for once it is the nearest left to look at.
			if not stands.stands_free(_spot(cell)):continue
			if _shows(_spot(cell),point,sees):
				_lead(cell)
				return
		for step in ROUND:
			var beside: Vector2i = cell+step
			var cost: float = entry[0]+CELL*Vector2(step).length()
			if cost > FURTHEST or cost >= _cost.get(beside,INF):continue
			_cost[beside] = cost;_from[beside] = cell
			_next.insert(_next.bsearch_custom([cost],func(a,b):return a[0] > b[0]),[cost,beside])

## From the spot and from all round it: at the edge of what hides the place, a hand's breadth would lose it again.
func _shows(spot: Vector3, point: Vector3, sees: Callable) -> bool:
	return [Controller.EYE,Controller.CROUCHED_EYE].any(func(height):
		var eye: Vector3 = spot+Vector3.UP*height
		return eye.distance_to(point) <= game.REACH-SPARE and [Vector3.ZERO,Vector3.RIGHT,Vector3.LEFT,Vector3.BACK,Vector3.FORWARD].all(func(off):return sees.call(eye+off*SPARE)))

func _lead(cell: Vector2i) -> void:
	_found = true
	_next = []
	while cell != Vector2i.ZERO:
		way.push_front(_spot(cell))
		cell = _from[cell]
