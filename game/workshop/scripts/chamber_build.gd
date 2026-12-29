extends WorkshopEquipment
## The two combustion chambers on the low bed: each piece goes on the chamber whose place is lit, and
## the second may be swapped for a finished one.
const FinishedCopy = preload("res://scripts/finished_copy.gd")
const FIRST := "booster_chamber_1"
const SECOND := "booster_chamber_2"
## The flare's neck flange, where the finished copy is offered: its radius and top in the flare's frame.
const NECK := Vector2(.27,.295)
var chambers: Array[String] = []

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "chamber_build"
	for id in [FIRST,SECOND]:
		if game.model.assemblies.has(id):chambers.append(id)

## With one chamber lit, its pieces don't go on the other.
func placement_error(id: String, _sid: String) -> String:
	if not id in chambers:return ""
	var lit := str(game.manual_progress.tracked().get("owner",""))
	return Refusal.AIM if lit != id and lit in chambers else ""

func _offer() -> bool:
	return chambers.size() == 2 and game.model.assemblies[SECOND].history.is_empty() and game.model.milestone(FIRST,"ready")

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if not _offer():return result
	var flare: Node3D = game.assembly_node(SECOND)
	var toward: Vector3 = (game.camera.global_position-flare.global_position).slide(Vector3.UP).normalized()
	result.append(control_entry(flare,"swap:"+SECOND,"Finished chamber",.06,{"verb":"Swap","allowed":[flare],
		"on_build":SECOND,"on_work":true,"point":flare.global_position+toward*NECK.x+Vector3.UP*NECK.y}))
	return result

func action_error(action: String) -> String:
	if not action.begins_with("swap:"):return super(action)
	return FinishedCopy.new(game).shortage(SECOND) if _offer() else "Finish the first chamber"

func request(action: String) -> String:
	var error := action_error(action)
	if error.is_empty():FinishedCopy.new(game).complete(SECOND)
	return error
