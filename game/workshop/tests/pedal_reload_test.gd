extends "res://tests/kit/stage_section.gd"
## Complement the walk's comparison of sources with a check of the drawn
## mesh for the first action on every page, including the three starts.
const STAGE = "cockpit_pedals"
const Walk = preload("res://tests/kit/manual_walk.gd")

func run() -> void:
	if await start(STAGE):
		var walk := Walk.new(game)
		game.save.path = "user://pedal-reload-%d.json"%OS.get_process_id()
		for index in range(1,16):
			await walk.walk(STAGE,9999,index,0)
			if not game.save.save_now().is_empty() or not game.save.load_saved():
				expect(false,"restore step "+str(index))
				break
			await frames(3)
			walk.sync()
			var at := walk.current()
			expect(walk._number(at)==index and at.index==0,"load at step "+str(index))
			game.automation.key(KEY_Z)
			game.automation.key(KEY_Z,false)
			var place = game.manual_placement_guidance
			place.update()
			if at.objective.op=="operate":
				var machine = game.equipment.get_equipment("pedal_bench")
				var point: Vector3 = machine.controls()[0].point
				game.automation.look_at_point(point)
				walk.guide.update()
				expect(machine.ghost.is_visible_in_tree() and walk.guide.outlines.any(shines),at.step.title+" control and stop glow")
			elif index in [6,10,11]:
				expect(place.assembly_ghost.get_children().any(func(g):return g.is_visible_in_tree() and g.material_override==place.material),at.step.title+" assembly glows")
			else:
				expect(place.source_outlines.any(shines),at.step.title+" stock glows")
		expect(walk.faults.is_empty(),"walk: "+str(walk.faults))
		preload("res://scripts/workshop_save.gd").delete(game.save.path)
		walk.close()
		game.free()
	var passed := checks.all(func(c):return c.passed)
	print("PEDAL_RELOAD ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func shines(outline: Node) -> bool:
	return outline.copies.values().any(func(pair):return pair.outline.is_visible_in_tree() and pair.outline.material_override==outline.outline_material)
