extends "res://tests/kit/head_hands.gd"

func run() -> void:
	await section(42,43,"head_skull",3)
	finish("HEAD_SKULL_70")

func stroke(cmd: String) -> bool:
	var load_id: String = machine.strokes[cmd].load
	var next_id: String = machine.shelf_uid
	expect(next_id!=load_id and machine.shelf_load.visible and machine.shelf_load.mesh==machine.Core.mesh(next_id),
		"The stand shelf presents the next support beside "+cmd)
	if not await super(cmd):return false
	expect(machine.strokes[machine.pending()].load==next_id and machine.loose[next_id].visible,
		"The shelf supplies exactly the next hoop or ring")
	return true
