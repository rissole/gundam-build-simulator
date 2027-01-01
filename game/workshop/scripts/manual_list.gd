extends RefCounted
## The shopping list a stretch of a chapter opens with (user, 2027-01-01: "so much back and forth"): every
## part its steps take that hands can fetch, one load at a time (design/game/manual-plan.md). It is read from
## the build and the stock, so nothing of it is saved. Work begun ends it: a part fitted, or a machine's trip under way.
## Hand parts on one list: what fits round a bench.
const HANDS := 6
const ComponentInteraction = preload("res://scripts/component_interaction.gd")
var game: Node
## Off while a test drives the steps one by one (workshop.gd automated_test); manual_list_* tests turn it on.
var on := false
var _rows: Variant = null
## Which builds are worked on a stand, read once a change.
var _stands := {}

func _init(workshop: Node) -> void:
	game = workshop

func changed() -> void:
	_rows = null
	_stands.clear()

## The list now, {"kind","have","need","held"} for each kind in the order the steps take them, or []. "held" is the
## one in the hands: it counts, and the list stays until it is put down by the work.
func rows() -> Array:
	if _rows == null:_rows = _read()
	return _rows

## The kinds still to fetch, or to put down.
func missing() -> Array:return rows().filter(func(row):return row.have < row.need or row.held).map(func(row):return row.kind)

func _read() -> Array:
	if not on or game.staging or game.manual_progress.standalone() != null:return []
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty() or not game.model.assemblies.has(step.owner):return []
	var load := _load(step)
	if load.any(_begun):return []
	var need := _need(load)
	# One step that takes parts lights them itself.
	if load.filter(func(other):return not _takes(other).is_empty()).size() < 2:return []
	var have := {}
	for item in game.model.items.values():
		if need.has(item.kind) and _fetched(str(item.location)):have[item.kind] = int(have.get(item.kind,0))+1
	var uid: String = game.model.held_item()
	var held := "" if uid.is_empty() else str(game.model.items[uid].kind)
	var result: Array = need.keys().map(func(kind):return {"kind":kind,"have":mini(int(have.get(kind,0)),need[kind]),"need":need[kind],"held":kind == held})
	if result.any(func(row):return row.have < row.need):return result
	# The last one goes straight in when the open step takes it now.
	return result if need.has(held) and not _wanted(step).has(held) else []

## What a whole load takes: kind -> pieces.
func _need(load: Array) -> Dictionary:
	var need := {};var clear := true
	for step in load:
		var takes := _takes(step,clear)
		clear = clear and not _moves(step)
		for kind in takes:need[kind] = int(need.get(kind,0))+int(takes[kind])
	return need

## Whether a part lying at `place` is the player's to fit: in the pockets or hands, put down, or riding a lift's
## shelf or the parts trolley. What a machine or a captive seat holds belongs to other work.
func _fetched(place: String) -> bool:
	if place.begins_with("support:"):
		var id := place.trim_prefix("support:")
		return id == "parts_trolley" or game.model.support_definitions.get(id,{}).get("hands",false)
	return place in ["pocket","held","loose","trolley"]

## The kinds the open step takes now.
func _wanted(step: Dictionary) -> Array:
	return game.manual_placement_guidance.objective_slots(step).map(func(sid):return str(game.model.slot_definition(step.owner,sid).get("accepts","")))

## Where the load's steps take `kind`, or its first part when they don't: {"owner","sid"}.
func place_of(kind: String) -> Dictionary:
	var first := {}
	for step in _load(game.manual_progress.tracked()):
		for sid in _slots(step):
			if not game.model.assemblies.get(step.owner,{}).get("slots",{}).has(sid):continue
			if first.is_empty():first = {"owner":step.owner,"sid":sid}
			if str(game.model.slot_definition(step.owner,sid).get("accepts","")) == kind:return {"owner":step.owner,"sid":sid}
	return first

## Whether `kind` is on the open list: its stack isn't the one a full set of pockets puts back.
func keeps(kind: String) -> bool:return rows().any(func(row):return row.kind == kind)

## The steps of the load that `step` is in: whole steps, as many as the pockets and the floor by the bench take.
func _load(step: Dictionary) -> Array:
	var load: Array = [];var pockets := {};var hands := 0;var reached := false;var clear := true
	for other in step.chapter.get("steps",[]):
		var need := _takes(other,clear)
		var sum := pockets.duplicate();var bulky := hands
		for kind in need:
			if _pocket(kind):sum[kind] = int(sum.get(kind,0))+int(need[kind])
			else:bulky += int(need[kind])
		if not load.is_empty() and (sum.size() > game.model.pockets.size() or bulky > HANDS or sum.values().any(func(n):return n > AssemblyModel.STACK_LIMIT)):
			if reached:return load
			load = [];pockets = {};hands = 0;clear = true;need = _takes(other)
			for kind in need:
				if _pocket(kind):pockets[kind] = need[kind]
				else:hands += int(need[kind])
		else:
			pockets = sum;hands = bulky
		load.append(other)
		clear = clear and not _moves(other)
		reached = reached or other.owner == step.owner and int(other.page) == int(step.page)
	return load if reached else []

func _pocket(kind: String) -> bool:return game.model.definitions.parts[kind].get("carry_class","hand") == "pocket"

func _begun(step: Dictionary) -> bool:
	# A trip under way: its control is the next thing to work, and nothing else is lit.
	if game.manual_progress.status(step.owner,int(step.page)) == "in_progress" and game.manual_progress.evaluation(step.owner,int(step.page)).get("started",false):return true
	return _slots(step).any(func(sid):return not str(game.model.assemblies.get(step.owner,{}).get("slots",{}).get(sid,"")).is_empty())

## Whether a machine moves in `step` by the work, where parts put down would lie in its way. Work on a stand stays clear.
func _moves(step: Dictionary) -> bool:
	return not _on_stand(step) and _rows_of(step).any(_by_machine)

func _rows_of(step: Dictionary) -> Array:
	var found: Variant = step.definition.get("objectives")
	return found if found is Array else []

func _by_machine(row: Dictionary) -> bool:return row.has("via") or row.has("machine") and row.get("op","") != "fit"

func _on_stand(step: Dictionary) -> bool:
	if not game.model.assemblies.has(step.owner):return false
	var build: String = game.model.top_level(step.owner)
	if not _stands.has(build):_stands[build] = not game.manual_placement_guidance.work_station(build).is_empty()
	return _stands[build]

## What `step` takes that hands can fetch from a drawer or a shelf: kind -> pieces. Hand parts only where they can
## wait by the work: `clear` until a machine has moved there.
func _takes(step: Dictionary, clear := true) -> Dictionary:
	var need := {}
	if not game.model.assemblies.has(step.owner):return need
	var waits := _slots(step)
	if not _on_stand(step):
		var rows := _rows_of(step)
		var moved := rows.find_custom(_by_machine)
		if not clear:waits = []
		elif moved >= 0:
			waits = []
			for row in rows.slice(0,moved):waits.append_array(row.get("slots",[]))
	for sid in _slots(step):
		if not game.model.assemblies[step.owner].slots.has(sid):continue
		var slot: Dictionary = game.model.slot_definition(step.owner,sid)
		var kind := str(slot.get("accepts",""))
		if slot.has("assembly") or kind.is_empty() or not ComponentInteraction.mover_id(slot).is_empty():continue
		if not sid in waits and not _pocket(kind):continue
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
