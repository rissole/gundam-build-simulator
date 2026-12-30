extends "res://tests/flange_ride_test.gd"
## The first chamber by crane with the rider's own keys, from the low bed onto the service bed. Its
## magnets stay on until the rider has pushed the four shoes in under it with the bar on the platform.
const CHAMBER := "booster_chamber_1"
const PAGE := 13
var bed: Node

func run() -> void:
	if await begin("booster_engine_chamber"):
		bind();ends_clear(["service_1"],"loomed frame")
		head = game.equipment.get_equipment("engine_head")
		bed = game.equipment.get_equipment("engine_bed")
		expect(tracked() == [CHAMBER,PAGE] and bed.way == 1.0 and bed.pushed == 0.0,"the chamber's way to the service bed is next, its shoes out: %s %.2f %.2f"%[tracked(),bed.way,bed.pushed])
		expect(crane.markers.values().any(func(mark):return mark.visible),"it is lit where it stands")
		var seat: Vector3 = AssemblyRuntime.vec(crane.tasks.service_1.receiver_pose.position)
		if await ride_route("service_1",NAN,Vector3.ZERO,HIGH,[Vector2(AssemblyRuntime.vec(crane.tasks.service_1.source_pose.position).x,seat.z)] as Array[Vector2]):
			await travel(240,func():return page_done_of(PAGE))
			expect(game.runtime.node(CHAMBER).global_position.distance_to(seat) < .0005 and bed.pressed == 1.0,"it stands on the shoes where the drawing has it")
			expect(page_done_of(PAGE) and tracked() == [CHAMBER,PAGE+1],"the page is done and the port screws are next: "+str(tracked()))
			expect(game.model.integrity_errors().is_empty(),"every piece is in one place: "+str(game.model.integrity_errors()))
	finish_as("SERVICE_RIDE")

func page_done_of(page: int) -> bool:return game.manual_progress.status(CHAMBER,page) == "done"

func on_magnets() -> void:
	expect(at() == bed.SEAT and not page_done_of(PAGE),"it hangs over the shoes: "+at())
	refused_magnets("with the shoes out")
	await frames(4)
	expect(cued_bar() and bed.arrows.ghost.visible,"the bar is lit and arrowheads show its way")
	await push_bar(.5)
	var half: float = bed.pushed
	expect(half > .2 and half < .8,"let go half way they stay: %.2f"%half)
	refused_magnets("half way in")
	await push_bar(1.4)
	await travel(120,func():return bed.pressed == 1.0)
	expect(bed.pushed == 1.0 and bed.pressed == 1.0,"pushed on, they go home and take it: %.2f %.2f"%[bed.pushed,bed.pressed])

func at() -> String:return str(game.model.assemblies[CHAMBER].location)
func cued_bar() -> bool:return game.manual_control_guidance.visible_controls.has(bed.kit.parts.shoes.grip)

func refused_magnets(when: String) -> void:
	var error: String = ride.request("magnets")
	expect(error == "Push the shoes in" and crane.attached_count() == crane.required_ends,when+" the magnets keep it: '"+error+"'")

## The bar pushed towards `share` of its way, as the rider looks there, and let go.
func push_bar(share: float) -> void:
	if not await take(bed,"shoes","the shoes' bar","Push"):return
	await look_to(handle_frame(bed,"shoes")*(Vector3.LEFT*bed.PUSH*share),20)
	await frames(30)
	await let_go()
