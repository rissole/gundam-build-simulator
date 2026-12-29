extends RefCounted
## An optional second copy after the player has completed the first by hand.
## Consume the real, free components in place, preserving their identities.
const Staging = preload("res://scripts/supplied_progress.gd")
const Names = preload("res://scripts/player_names.gd")
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
## Definition -> its finished mesh.
static var _looks := {}
var game: Node

## Only the bench steps may be exchanged when a crane trip follows.
var permitted: Array

func _init(workshop: Node, slots: Array = []) -> void:
	game = workshop
	permitted = slots

## Kind -> how many of it `build` still needs.
func _needed(build: String) -> Dictionary:
	var slots: Dictionary = game.model.definitions.assemblies[game.model.assemblies[build].definition].slots
	var result := {}
	for sid in slots:
		if not permitted.is_empty() and sid not in permitted:continue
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

## Why the bare build can't be filled from what is free, "" when it can.
func shortage(build: String) -> String:
	var needed := _needed(build)
	for kind in needed:
		var part := Names.inline(Names.part(game.model,kind))
		var free: int = game.model.count_at(kind,"bin")+game.model.count_at(kind,"pocket")+_lying(kind,needed[kind]).size()
		if free < needed[kind]:return Names.line(part)+" missing"
		if game.model.definitions.parts[kind].carry_class == "pocket" and game.model.pocket_for(kind) < 0 and not game.model.pockets.has(""):return "Pockets full"
	return ""

## Exchange a bare build in the hands or on its workbench for a finished one. Parts come off the shelves and out of the pockets, then off the floor.
func complete(build: String) -> void:
	var needed := _needed(build)
	var lying: Array = []
	for kind in needed:lying.append_array(_lying(kind,needed[kind]))
	# The fill takes any free piece: nothing else lying about may go.
	var elsewhere: Array = game.model.items.keys().filter(func(uid):return game.model.items[uid].owner.is_empty() and not game.model.items[uid].location in ["bin","pocket"] and not uid in lying).map(func(uid):return game.model.items[uid])
	for item in elsewhere:item.owner = "elsewhere"
	# The model takes parts onto a coil or lead only on a stand, so it stands on
	# one for the fill; nothing hears of it until it is back in the hands.
	var assembly: Dictionary = game.model.assemblies[build]
	var where: String = assembly.location
	var selected: int = game.model.selected_pocket
	game.model.set_block_signals(true)
	for uid in lying:
		game.model.set_item_location(uid,"bin")
		if game.loose.has(uid):
			game.loose[uid].queue_free()
			game.loose.erase(uid)
	assembly.location = "station:fill"
	Staging.fill(game,build,permitted)
	assembly.location = where
	game.model.selected_pocket = selected
	game.model.set_block_signals(false)
	for item in elsewhere:item.owner = ""
	game.model.changed.emit()
	game.refresh_assembly_collision(build)
