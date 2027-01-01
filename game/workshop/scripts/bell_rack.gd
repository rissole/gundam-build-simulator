extends CraneParticipant
## Three ring pads. Keep each pad solid until the load is over its own rests.
const PitStand = preload("res://scripts/pit_stand.gd")

func setup(workshop: Node, layout: Node) -> void:
	game = workshop
	equipment_id = "bell_rack"
	if not game.model.assemblies.has("booster_bell_1"):return
	for trip in ["bell_neck_1","bell_upper_1","bell_lower_1"]:
		for pad in layout.layout().crane.tasks[trip].level_contact.rests:
			if layout.blockout.pieces.has(pad):hardware.append(layout.blockout.pieces[pad].body.get_rid())
	settle()

func settle() -> void:
	PitStand.lay(game,"bell_neck_1","source")

func apply(_data: Dictionary) -> void:settle()

func reacquire_error(uid: String = "") -> String:
	return game.equipment.get_equipment("bell_table").reacquire_error(uid)
