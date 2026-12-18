extends RefCounted
## Only the internally complete right foot is supplied. The player builds the
## left foot; all structural/hip work is real.
const RIGHT_FOOT = ["right_foot","right_pad_1","right_pad_2","right_pitch"]
var game: Node
func _init(workshop: Node) -> void:
	game = workshop

## Empty drawers and shelves offer nothing; every other target stays.
func filter_candidates(candidates: Array[Dictionary]) -> Array[Dictionary]:
	# One inventory pass, not one full recount for every drawer. Build this from
	# current state so collection, return and supplied staging need no cache invalidation.
	var stocked: Dictionary = {}
	for item in game.model.items.values():
		if item.location == "bin":stocked[item.kind] = true
	return candidates.filter(func(entry):return entry.type != "bin" or stocked.has(entry.kind))

func undo_error(owner: String) -> String:
	return "The supplied right foot stays assembled." if owner in RIGHT_FOOT else ""
