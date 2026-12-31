extends "res://tests/crane_ride_head_test.gd"
## Start with the sides and top retained. Fit the three shelf parts before the crown ride.
func run() -> void:
	if not await start("head_sensors"):finish_as("CRANE_RIDE_CROWN");return
	bind()
	for uid in ["head_sensors","head_faceplate","head_mask"]:
		var receiver=game.equipment.get_equipment(uid+"_receiver")
		done(stages._shelf_item(uid),uid+" goes on")
		for sid in receiver.spec.get("captive_slots",[]):done(receiver.request("fasten:"+sid),sid+" closes")
		stages._fill("chest_base",receiver.spec.retention_slots)
	await piece("head_crown")
	finish_as("CRANE_RIDE_CROWN")
