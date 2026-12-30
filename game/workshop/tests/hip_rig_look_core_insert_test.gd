extends "res://tests/hip_rig_look_inserts_test.gd"
## The core's insert on the hip rig, with the core lying on it as the player built it.

func run() -> void:
	game=await boot_workshop("core_close")
	await _ready_rig()
	expect(supports.template=="core" and game.model.assemblies.power_core.location=="support:core_saddles","the built core lies on its own insert")
	_insert("core")
	_end("HIP_RIG_LOOK_CORE_INSERT")
