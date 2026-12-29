extends WorkshopEquipment
## The two tests on the pedal tray.
const AIR = "pedal_dampers"
const BASE = "pedal_plate"
const FEET = "pedal_pair"
const LABELS = {"push":"Push the rod","turn":"Turn the air screw","slow":"Push the rod again","left":"Push the left pedal","right":"Push the right pedal"}
var made := {}

func setup(workshop: Node) -> void:
	game = workshop
	equipment_id = "pedal_bench"

func manual_commands() -> Array:return LABELS.keys()
func command_label(action: String, _task: String = "") -> String:return LABELS.get(action,"")
func manual_effect(_objective: Dictionary) -> Dictionary:return {"unproven":true}
func manual_state() -> Dictionary:return {"done":",".join(made.keys())}
func manual_proves(condition: Dictionary) -> bool:return made.has(condition.get("turned",""))
func work(_owner: String, command: String) -> void:made[command] = true
