extends "res://tests/kit/head_hands.gd"

func run() -> void:
	await section(39,40,"head_arms_p18")
	finish("HEAD_DOWN_INPUT")

func stroke(cmd: String) -> bool:
	if cmd=="lower_top":
		var grip: Dictionary = machine.controls()[0]
		var pin: Node3D = machine._mesh(machine.seats["D-1040"][0])
		expect(grip.point.distance_to(pin.global_position)<.2,"Lower beside the front locating pin")
		for offset in [0.,1.]:
			var eye := Vector3(-5.728+offset,1.62,2.49)
			expect(eye.distance_to(grip.point)<=game.REACH and game.targeting.can_see(grip.point,grip.allowed,false,.065,eye),"Reach the lowering grip from the front at offset "+str(offset))
	return await super(cmd)
