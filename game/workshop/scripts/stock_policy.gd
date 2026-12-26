extends RefCounted
## Only the internally complete right foot is supplied. The player builds the
## left foot; all structural/hip work is real.
const RIGHT_FOOT = ["right_foot","right_pad_1","right_pad_2","right_pitch"]
var game: Node
func _init(workshop: Node) -> void:
	game = workshop

## Empty drawers and shelves offer nothing; every other target stays.
func filter_candidates(candidates: Array[Dictionary]) -> Array[Dictionary]:
	# Only drawers in discovery range are candidates; away from the shelves there
	# is nothing to filter (the per-frame common case on rigs and rides).
	if not candidates.any(func(entry):return entry.type == "bin"):return candidates
	# One inventory pass, not one full recount for every drawer. Build this from
	# current state so collection, return and supplied staging need no cache invalidation.
	var stocked: Dictionary = game.model.kinds_at("bin")
	return candidates.filter(func(entry):return entry.type != "bin" or stocked.has(entry.kind) or not game.storage.racks.loads(entry.kind).is_empty())

## The supplied right foot came built: nothing undoes it, so Z there is silent.
func undo_locked(owner: String) -> bool:
	return owner in RIGHT_FOOT
