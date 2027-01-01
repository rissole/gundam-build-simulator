extends RefCounted
## The shopping list a stretch of a chapter opens with (user, 2027-01-01: "so much back and forth"): every
## part its steps take that hands can fetch, one load at a time (design/game/manual-plan.md). It is read from
## the build and the stock, so nothing of it is saved, and the first piece of work done ends it.
## Hand parts on one list: what fits round a bench.
const HANDS := 6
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
	var need := {};var takers := 0
	for other in _load(step):
		if _begun(other):return []
		var takes := _takes(other)
		takers += 0 if takes.is_empty() else 1
		for kind in takes:need[kind] = int(need.get(kind,0))+int(takes[kind])
	# One step that takes parts lights them itself.
	if takers < 2:return []
	var have := {}
	for item in game.model.items.values():
		if need.has(item.kind) and item.location not in ["bin","floor","installed"]:have[item.kind] = int(have.get(item.kind,0))+1
	var result: Array = need.keys().map(func(kind):return {"kind":kind,"have":mini(int(have.get(kind,0)),need[kind]),"need":need[kind]})
	return result if result.any(func(row):return row.have < row.need) else []

## The steps of the load that `step` is in: whole steps, as many as the pockets and the floor by the bench take.
func _load(step: Dictionary) -> Array:
	var load: Array = [];var pockets := {};var hands := 0;var reached := false
	for other in step.chapter.get("steps",[]):
		var need := _takes(other)
		var sum := pockets.duplicate();var bulky := hands
		for kind in need:
			if _pocket(kind):sum[kind] = int(sum.get(kind,0))+int(need[kind])
			else:bulky += int(need[kind])
		if not load.is_empty() and (sum.size() > game.model.pockets.size() or bulky > HANDS or sum.values().any(func(n):return n > AssemblyModel.STACK_LIMIT)):
			if reached:return load
			load = [];pockets = {};hands = 0
			for kind in need:
				if _pocket(kind):pockets[kind] = need[kind]
				else:hands += int(need[kind])
		else:
			pockets = sum;hands = bulky
		load.append(other)
		reached = reached or other.owner == step.owner and int(other.page) == int(step.page)
	return load if reached else []

func _pocket(kind: String) -> bool:return game.model.definitions.parts[kind].get("carry_class","hand") == "pocket"

func _begun(step: Dictionary) -> bool:
	return _slots(step).any(func(sid):return not str(game.model.assemblies.get(step.owner,{}).get("slots",{}).get(sid,"")).is_empty())

## What `step` takes that hands can fetch from a drawer or a shelf: kind -> pieces.
func _takes(step: Dictionary) -> Dictionary:
	var need := {}
	if not game.model.assemblies.has(step.owner):return need
	for sid in _slots(step):
		if not game.model.assemblies[step.owner].slots.has(sid):continue
		var slot: Dictionary = game.model.slot_definition(step.owner,sid)
		var kind := str(slot.get("accepts",""))
		if slot.has("assembly") or kind.is_empty() or not ComponentInteraction.mover_id(slot).is_empty():continue
		var part: Dictionary = game.model.definitions.parts[kind]
		if part.get("carry_class","hand") == "equipment" or part.get("carry","hand") not in ["pocket","hand","two_hand"] or not game.bins.has(kind):continue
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
