extends "res://tests/kit/head_hands.gd"
## The bed tips with the yoke on its pilot. Both blades and their rear
## screws must stay together while the player lets go and reloads.
const Seats = preload("res://scripts/core_parts.gd")

func _yoke() -> Transform3D:
	return machine.pose(machine.strokes.offer_yoke.load)

func _check_bed() -> void:
	var relative := _yoke()*Seats.seat(machine.strokes.offer_yoke.load).inverse()
	for sid in machine.groups:
		if machine.groups[sid]!="crest_blades" or not filled(build,sid):continue
		var part: MeshInstance3D = machine._mesh(sid)
		expect(part and part.transform.is_equal_approx(relative*Seats.seat(sid)),"Crest moves together "+sid)
	var plate: String = machine.strokes.offer_roof.load
	expect(machine._mesh(plate).transform.is_equal_approx(Seats.seat(plate)),"Roof stays on the stand")

func regrip(cmd: String, action: String) -> bool:
	var before := _yoke()
	if cmd=="tilt_yoke":_check_bed()
	if not await super.regrip(cmd,action):return false
	expect(before.is_equal_approx(_yoke()),"Restore yoke during "+cmd)
	if cmd=="tilt_yoke":_check_bed()
	return true

func stroke(cmd: String) -> bool:
	if cmd!="tilt_yoke":return await super.stroke(cmd)
	var before := _yoke()
	var target: Dictionary = machine.controls()[0]
	if not await sight(target.point,"action",target.action):
		expect(false,"Reach yoke on flat bed")
		return false
	driver.click()
	await frames(1)
	var motion := InputEventMouseMotion.new()
	motion.relative = -machine.screen_axis(cmd)*32
	game.automation.send(motion)
	await frames(1)
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(2)
	expect(machine.pending()==cmd and before.is_equal_approx(_yoke()),"Downward drag stops at the flat bed")
	if not await super.stroke(cmd):return false
	expect(_yoke().origin.y>before.origin.y+.25,"Bed lifts the blade roots to expose the front")
	return true

func run() -> void:
	await section(79,80,"head_crest_p4")
	if machine.made.has("tilt_yoke"):
		_check_bed()
		expect(machine.pending().is_empty(),"Crest stays on the bench after the yoke screws")
	finish("HEAD_CREST_INPUT")
