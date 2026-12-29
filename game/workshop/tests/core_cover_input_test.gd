extends "res://tests/core_coils_rig_input_test.gd"

func run() -> void:
	await begin_rig()
	await cover()
	finish("CORE_COVER_INPUT")

func cover() -> void:
	var stages := Stages.new(game)
	for sid in COILS+PLUGS:
		var id: String="core_"+sid
		expect(stages._mount_cylinder(id,SHELL,sid).is_empty(),"seat "+sid)
		winder.seat_locks(id,1.0)
	await frames(6)
	var id := "core_nose_cover"
	await take_from_rack(id)
	await hang(id,"prep")
	for sid in page_slots(id,0):
		await fit(id,sid)
		if not filled(id,sid):return
	await carry_to_rig("nose_cover")
	expect(game.model.milestone(SHELL,"ready"),"the nose cover completes the coil chapter")
	await saved("the covered nose")
