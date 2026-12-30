extends "res://tests/crane_controls_test.gd"
## The view from the crane's platform over its controls to what is built on the neck's trestles, as crane_controls_test has it
## for every other load.

func run() -> void:
	summary_label="CRANE_NECK_CONTROLS"
	evidence="res://verification/crane-neck-controls.json"
	evidence_scope="measured: the platform controls from the arrival spot on the trips of the neck's own builds"
	if not await start("chest_neck"):finish();return
	bind();driver=PlayerDriver.new(game)
	in_front()
	for id in ["chest_gear"]+TRESTLED:Staging.fill(game,id)
	await frames(6)
	for key in crane.tasks.keys():
		if ride.ridden(key) and crane.tasks[key].load_uid in TRESTLED:clear_view(key)
	finish()
