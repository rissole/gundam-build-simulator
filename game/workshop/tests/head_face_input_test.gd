extends "res://tests/kit/head_hands.gd"
## The two leaves close separately. At every grip stroke() lets go midway,
## restores the saved workshop and aims again at the moving control.

const Seats = preload("res://scripts/core_parts.gd")

func shut(family: String) -> bool:
	var sid: String = machine.seats[family][0]
	return machine.pose(sid).is_equal_approx(Seats.seat(sid))

func run() -> void:
	await section(75,75,"head_face_p8")
	expect(not shut("HD-301") and not shut("HD-311"),"Both leaves held open at the stop")
	var clip: Node3D = machine.bench.get_node_or_null("MaskClip")
	expect(not clip or not clip.visible,"The rod takes over from the hoist")
	if await stroke("shut_plate"):
		expect(shut("HD-301") and not shut("HD-311"),"Only the light guides close on the lenses")
		expect(shut("HD-554") and shut("HD-556"),"The upper jaw and hook capture the faceplate pin")
		if await stroke("free_mask"):
			expect(not shut("HD-548") and not shut("HD-311"),"The tab stays pressed without moving the mask")
			if await stroke("shut_mask"):
				expect(shut("HD-311") and shut("HD-313-L") and shut("HD-548"),"The cheek follows the mask and the horn resets the tab")
				for family in ["HD-554","HD-556"]:
					var lower: String = machine.seats[family][1]
					expect(machine.pose(lower).is_equal_approx(Seats.seat(lower)),"The lower catch snaps home "+family)
				expect(page_done(build,75),"Both leaves retained before the roof")
	finish("HEAD_FACE_INPUT")
