extends RefCounted
## An optional second copy after the player has completed the first by hand.
## Consume the real, free components in place, preserving their identities.
const Staging = preload("res://scripts/supplied_progress.gd")
const Names = preload("res://scripts/player_names.gd")
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const Refusal = preload("res://scripts/refusal.gd")
## Definition -> its finished mesh.
static var _looks := {}
## Repeated hardware lots use the first fitted screw as their grip.
static func commands(definition: Dictionary, machine: String, labels: Dictionary) -> Dictionary:
	var order := {}
	for page in definition.manual:
		for row in page.objectives:
			if row.get("machine")!=machine:continue
			if labels.has(row.command):order[row.command] = labels[row.command]
			elif row.command.begins_with("run_") and definition.slots.has(row.command.trim_prefix("run_")):
				order[row.command] = "Tighten the screws"
	return order

var game: Node

## Only the bench steps may be exchanged when a crane trip follows.
var permitted: Array
## Optional limits on a single build within a nested exchange.
var limits := {}
## Individually identified stock taken from a crane rack in this exchange.
var racked: Array = []

func _allowed(build: String) -> Array:return limits.get(build,permitted)

## What the exchange under way has taken off the floor or the parts trolley.
var _taken: Array = []

func _init(workshop: Node, slots: Array = []) -> void:
	game = workshop
	permitted = slots

## Kind -> how many of it `build` still needs.
func _needed(build: String) -> Dictionary:
	var slots: Dictionary = game.model.definitions.assemblies[game.model.assemblies[build].definition].slots
	var result := {}
	for sid in slots:
		if not _allowed(build).is_empty() and sid not in _allowed(build) or slots[sid].has("assembly"):continue
		if sid in racked and game.model.items[sid].location==game.part_defs[sid].location:continue
		if str(game.model.assemblies[build].slots[sid]).is_empty():result[slots[sid].accepts] = result.get(slots[sid].accepts,0)+1
	return result

## The pieces of `kind` the Swap takes from the floor or the parts trolley: only
## as many as the shelves and pockets are short of `count`.
func _lying(kind: String, count: int) -> Array:
	var lying: Array = []
	for location in ["loose","trolley"]:
		lying.append_array(game.model.uids_at(location).filter(func(uid):return game.model.items[uid].kind == kind and game.model.items[uid].owner.is_empty()))
	return lying.slice(0,maxi(0,count-game.model.count_at(kind,"bin")-game.model.count_at(kind,"pocket")))

## A finished one as one mesh in its own frame, every piece in its seat.
func look(build: String) -> Mesh:
	var definition: String = game.model.assemblies[build].definition
	if _looks.has(definition):return _looks[definition]
	var meshes: Array[ImporterMesh] = []
	var poses: Array[Transform3D] = []
	var slots: Dictionary = game.model.definitions.assemblies[definition].slots
	for sid in slots:
		meshes.append(RenderGroup.without_lods(game.source[slots[sid].pose_source].mesh))
		poses.append(game.runtime.local_slot_pose(build,sid,false))
	var merged := RenderGroup.merge_by_material(meshes,poses)
	_looks[definition] = RenderGroup.finished(merged,RenderGroup.detail(merged))
	return _looks[definition]

## Why the bare build, and what goes into it whole (`inner`), can't be filled from what is free, ""
## when they can. What the hands hold of it goes in too; anything else there is in the way of a hand
## piece, or with `empties` of the exchange itself.
func shortage(build: String, inner: Array = [], empties: bool = false) -> String:
	var needed := _needed(build)
	for id in inner:
		var more := _needed(id)
		for kind in more:needed[kind] = needed.get(kind,0)+more[kind]
	var item: String = str(game.model.items.get(game.model.held_item(),{}).get("kind",""))
	var other: String = game.held_build()
	var by_hand: bool = empties or needed.keys().any(func(kind):return game.model.definitions.parts[kind].carry_class != "pocket")
	if by_hand and (not item.is_empty() and not needed.has(item) or not other.is_empty() and other != build and other not in inner):return Refusal.HANDS_FULL
	for kind in needed:
		var free: int = game.model.count_at(kind,"bin")+game.model.count_at(kind,"pocket")+_lying(kind,needed[kind]).size()+int(kind == item)
		if free < needed[kind]:return _missing(kind)
		if game.model.definitions.parts[kind].carry_class == "pocket" and game.model.pocket_for(kind) < 0 and not game.model.pockets.has(""):return "Pockets full"
	return ""

func _missing(kind: String) -> String:return Names.line(Names.inline(Names.part(game.model,kind)))+" missing"

## Exchange a bare build in the hands or on its workbench for a finished one: "" when done.
func complete(build: String) -> String:
	return exchange([build],func():return fill(build))

## `work` makes every one of `builds` whole and answers "" for it. One that falls short is an exchange
## that never happened: the pieces, the pockets, the hands and the machines are as they were, and the
## answer says what is missing. Nobody may call the copy finished before this has answered "".
func exchange(builds: Array, work: Callable) -> String:
	var before: Dictionary = game.model.capture()
	var machines: Dictionary = game.equipment.capture()
	_taken = []
	game.model.set_block_signals(true)
	var error: String = work.call()
	for id in builds:
		var short := _needed(id)
		if error.is_empty() and not short.is_empty():error = _missing(short.keys()[0])
	if error.is_empty():_clear_away()
	else:
		var wrong: Array[String] = game.model.restore(before)
		if not wrong.is_empty():push_error("The exchange could not be undone: "+"; ".join(wrong))
		for machine in game.equipment.all():
			var was: Dictionary = machines[machine.equipment_id]
			if machine.capture() != was:machine.apply(was)
		for id in builds:game.components.sync(id)
	game.model.set_block_signals(false)
	game.model.changed.emit()
	for id in builds:game.refresh_assembly_collision(id)
	return error

## The piece in the hands, one of those the exchange wants, goes back to the stock it is taken from.
func empty_hands() -> void:
	if not game.model.held_item().is_empty():game.model.set_item_location(game.model.held_item(),"bin")

## Only these bodies disappear on exchange. The rest must clear a finished build.
func lying_stock(build: String) -> Array:return _from_floor(_needed(build))

func _from_floor(needed: Dictionary) -> Array:
	var lying: Array = []
	for kind in needed:lying.append_array(_lying(kind,needed[kind]))
	return lying

## Fills `build` within an exchange. Parts come off the shelves and out of the pockets, then off the floor.
func fill(build: String) -> String:
	var needed := _needed(build)
	if needed.has(game.model.items.get(game.model.held_item(),{}).get("kind","")):empty_hands()
	var lying := _from_floor(needed)
	# The fill takes any free piece: nothing else lying about may go.
	var elsewhere: Array = game.model.items.keys().filter(func(uid):return game.model.items[uid].owner.is_empty() and not game.model.items[uid].location in ["bin","pocket"] and not uid in lying and not uid in racked).map(func(uid):return game.model.items[uid])
	for item in elsewhere:item.owner = "elsewhere"
	# The model takes parts onto a coil or lead only on a stand, so it stands on
	# one for the fill; nothing hears of it until it is back in the hands.
	var assembly: Dictionary = game.model.assemblies[build]
	var where: String = assembly.location
	var selected: int = game.model.selected_pocket
	for uid in lying:game.model.set_item_location(uid,"bin")
	_taken.append_array(lying)
	if not where.begins_with("support:"):assembly.location = "station:fill"
	Staging.fill(game,build,_allowed(build))
	assembly.location = where
	game.model.selected_pocket = selected
	for item in elsewhere:item.owner = ""
	return ""

## The bodies of what was used off the floor and out of the hands.
func _clear_away() -> void:
	for uid in _taken:
		if not game.loose.has(uid):continue
		game.loose[uid].queue_free()
		game.loose.erase(uid)
	if not game.model.held_item().is_empty() or not is_instance_valid(game.components.held_body):return
	game.components.held_body.queue_free()
	game.components.held_body = null
