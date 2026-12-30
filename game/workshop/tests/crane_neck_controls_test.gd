extends "res://tests/crane_controls_test.gd"
## The view from the crane's platform over its controls to what is built on the neck's trestles, as crane_controls_test has it
## for every other load: the nest, the finished neck and its foot, each once it lies there.
const Stages := preload("res://scripts/build_stages.gd")

func run() -> void:
	summary_label="CRANE_NECK_CONTROLS"
	evidence="res://verification/crane-neck-controls.json"
	evidence_scope="measured: the platform controls from the arrival spot on the trips of the neck's own builds"
	if not await start("chest_neck"):finish();return
	bind();driver=PlayerDriver.new(game)
	in_front()
	for id in ["chest_gear"]+TRESTLED:
		for page in game.runtime.definition(id).manual:
			for sid in page.slots:
				if sid=="chest_nest":expect(Stages.new(game).nest_over().is_empty(),"the nest lies on the bottom plate")
				else:Staging.fill(game,id,[sid])
				game.equipment.get_equipment("thread_wind").supplied(id,sid)
		await frames(6)
		for key in crane.tasks.keys():
			if ride.ridden(key) and crane.tasks[key].load_uid==id:clear_view(key)
	finish()
