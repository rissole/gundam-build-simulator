extends RefCounted
## The shopping list a stretch of a chapter opens with (user, 2027-01-01: "so much back and forth"): every
## part its steps take that goes in a pocket, one load at a time (design/game/manual-plan.md). It is read from
## the build and the stock, so nothing of it is saved. Work begun ends it: a part fitted, or a machine's trip under way.
## What the hands carry is fetched with its step: listed, such parts ended up on the floor (user, 2027-01-01: "undo it").
const ComponentInteraction = preload("res://scripts/component_interaction.gd")
var game: Node
## Off while a test drives the steps one by one (workshop.gd automated_test); manual_list_* tests turn it on.
var on := false
var _rows: Variant = null

func _init(workshop: Node) -> void:
	game = workshop

func changed() -> void:_rows = null

## The list now, {"kind","have","need"} for each kind in the order the steps take them, or [].
func rows() -> Array:
	if _rows == null:_rows = _read()
	return _rows

## The kinds still to fetch.
func missing() -> Array:return rows().filter(func(row):return row.have < row.need).map(func(row):return row.kind)

func _read() -> Array:
	if not on or game.staging or game.manual_progress.standalone() != null:return []
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or not game.model.assemblies.has(step.owner):return []
	var load := _load(step)
	if load.any(_begun):return []
	var need := _need(load)
	# One step that takes parts lights them itself.
	if load.filter(func(other):return not _takes(other).is_empty()).size() < 2:return []
	var result: Array = need.keys().map(func(kind):return {"kind":kind,"have":mini(game.model.count_at(kind,"pocket"),need[kind]),"need":need[kind]})
	return result if result.any(func(row):return row.have < row.need) else []

## What a whole load takes: kind -> pieces.
func _need(load: Array) -> Dictionary:
	var need := {}
	for step in load:
		var takes := _takes(step)
		for kind in takes:need[kind] = int(need.get(kind,0))+int(takes[kind])
	return need

## Whether `kind` is on the open list: its stack isn't the one a full set of pockets puts back.
func keeps(kind: String) -> bool:return rows().any(func(row):return row.kind == kind)

## The steps of the load that `step` is in: whole steps, as many as the pockets take.
func _load(step: Dictionary) -> Array:
	var load: Array = [];var pockets := {};var reached := false
	for other in step.chapter.get("steps",[]):
		var need := _takes(other)
		var sum := pockets.duplicate()
		for kind in need:sum[kind] = int(sum.get(kind,0))+int(need[kind])
		if not load.is_empty() and (sum.size() > game.model.pockets.size() or sum.values().any(func(n):return n > AssemblyModel.STACK_LIMIT)):
			if reached:return load
			load = [];pockets = need
		else:pockets = sum
		load.append(other)
		reached = reached or other.owner == step.owner and int(other.page) == int(step.page)
	return load if reached else []

func _begun(step: Dictionary) -> bool:
	# A trip under way: its control is the next thing to work, and nothing else is lit.
	if game.manual_progress.status(step.owner,int(step.page)) == "in_progress" and game.manual_progress.evaluation(step.owner,int(step.page)).get("started",false):return true
	return _slots(step).any(func(sid):return not str(game.model.assemblies.get(step.owner,{}).get("slots",{}).get(sid,"")).is_empty())

## What `step` takes from the drawers into a pocket: kind -> pieces.
func _takes(step: Dictionary) -> Dictionary:
	var need := {}
	if not game.model.assemblies.has(step.owner):return need
	for sid in _slots(step):
		if not game.model.assemblies[step.owner].slots.has(sid):continue
		var slot: Dictionary = game.model.slot_definition(step.owner,sid)
		var kind := str(slot.get("accepts",""))
		if slot.has("assembly") or kind.is_empty() or not ComponentInteraction.mover_id(slot).is_empty():continue
		if game.model.definitions.parts[kind].get("carry_class","hand") != "pocket" or not game.bins.has(kind):continue
		need[kind] = int(need.get(kind,0))+1
	return need

func _slots(step: Dictionary) -> Array:
	var rows: Variant = step.definition.get("objectives")
	if not rows is Array:return step.definition.get("slots",[])
	var result: Array = []
	for row in rows:
		if row.get("op","") == "fit" and row.get("slots") is Array:
			for sid in row.slots:
				if sid not in result:result.append(sid)
	return result
