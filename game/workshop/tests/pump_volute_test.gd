extends "res://tests/kit/pump_bench.gd"

func run() -> void:
	await begin()
	var first:=7 if test_part("volute") else 8
	await supply_before(first)
	await fit_pages(first,9 if test_part("ring") else 7)
	if test_part("ring"):await ring_out_of_sight()
	finish("PUMP_VOLUTE")

## The second pump with half of its return ring on and the other half in hand, turned about: the
## manual's arrow is on the half's place only in sight, and never
## beside the turn arrow.
func ring_out_of_sight() -> void:
	work_on(SECOND)
	await supply_before(8)
	var page: Array = game.runtime.definition(SECOND).manual[8].slots
	Stages.new(game)._fill(SECOND,page.slice(0,2))
	game.refresh_assembly_collision(SECOND)
	game.manual_progress.pin(SECOND,8)
	for sid in [page[3],page[2]]:if not await taken(sid):return
	var cue: Node = game.manual_cue_marker
	var away := 0
	var offered := 0
	for turn in [Basis.IDENTITY,Basis(Vector3.UP,PI/2),Basis(Vector3.UP,PI),Basis(Vector3.UP,-PI/2),Basis(Vector3.RIGHT,PI/2),Basis(Vector3.RIGHT,PI)]:
		await pose_to(station,turn)
		for x in [0.0,.45]:
			await aim("workbench, at the pump",middle(SECOND),front(station,x))
			await turning.look_at_work(station)
			await frames(30)
			var point: Vector3 = game.components.slot_point(SECOND,page[2])
			var arrow: bool = cue.marker.visible or cue.edge_arrow.visible
			var on_it: bool = arrow and cue.pointed is Vector3 and cue.pointed.distance_to(point)<.002
			var brings: bool = work.offer().get("sid","")==page[2]
			var seen: bool = work.seen(work.place(SECOND,page[2]))
			if not seen:away += 1
			if brings:offered += 1
			expect(on_it==seen and (not brings or cue.arc.visible) and not (arrow and cue.arc.visible),"%s turned %s, from %.2f: in sight %s, holding R brings it %s, arrow on it %s, turn arrow %s: %s"%[page[2],turn.get_euler(),x,seen,brings,on_it,cue.arc.visible,shown()])
			if brings:expect(turning.glows_through(SECOND,page[2]),page[2]+": and it glows through the pump")
	expect(away>0 and offered>0,"the place was out of sight %d times, a turn offered %d"%[away,offered])
