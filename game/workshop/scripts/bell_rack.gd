extends CraneParticipant
## Two sets of ring pads. Keep each pad solid until the load is over its own rests.
const PitStand = preload("res://scripts/pit_stand.gd")

func setup(workshop: Node, layout: Node) -> void:
	game = workshop
	equipment_id = "bell_rack"
	if not game.model.assemblies.has("booster_bell_1"):return
	for trip in ["bell_neck_1","bell_upper_1","bell_lower_1","bell_neck_2","bell_upper_2","bell_lower_2"]:
		for pad in layout.layout().crane.tasks[trip].level_contact.rests:
			if layout.blockout.pieces.has(pad):hardware.append(layout.blockout.pieces[pad].body.get_rid())
	settle()

func settle() -> void:
	PitStand.lay(game,"bell_neck_1","source")
	PitStand.lay(game,"bell_neck_2","source")

func apply(_data: Dictionary) -> void:settle()

func reacquire_error(uid: String = "") -> String:
	var second := uid in ["booster_bell_2","BP-256__002","BP-267__002"]
	return game.equipment.get_equipment("bell_table_2" if second else "bell_table").reacquire_error(uid)
