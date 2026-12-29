extends "res://scripts/equipment.gd"
## Manual-API double of chamber_frames for isolated manual tests, with no crane: each chamber's loads
## are as far over as its pages have been followed, and the crane as far away.
const LABELS = preload("res://scripts/chamber_frames.gd").LABELS
var loads := {}
var pairs := {}

func setup(workshop: Node, made: Array = []) -> void:
	pairs = preload("res://scripts/chamber_frames.gd").pairs_in(workshop.model)
	for owner in pairs.keys()+pairs.values():
		loads[owner] = {"made":{}}
		for step in made:loads[owner].made[step] = true

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"over":str(loads)}
func manual_proves(condition: Dictionary) -> bool:
	return loads.get(str(condition.get("owner","")),{}).get("made",{}).has(str(condition.get("turned","")))
