extends RefCounted
## Only the internally complete right foot is supplied. The player builds the
## left foot; all structural/hip work is real.
var game: Node
func _init(workshop: Node) -> void:
	game = workshop

## Empty drawers and shelves offer nothing; every other target stays.
func filter_candidates(candidates: Array[Dictionary]) -> Array[Dictionary]:
	# Only drawers in discovery range are candidates; away from the shelves there
	# is nothing to filter (the per-frame common case on rigs and rides).
	if not candidates.any(func(entry):return entry.type == "bin"):return candidates
	return candidates.filter(func(entry):return entry.type != "bin" or entry.has("load") or game.model.count_at(entry.kind,"bin") > 0)
