extends "res://tests/bell_fittings_test.gd"
## Bring a bank to a gap between two fitted neighbours, reach its low screw
## from the floor and save it in motion. Other banks and screws are supplied.
const BANK := "BP-262__009"
const SCREW := "H-08025__BP069"
var table: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell_tubes"))
	await bank()
	finish("BELL_TUBES")

func bank() -> void:
	build = BELL
	table = game.equipment.get_equipment("bell_table")
	frame = game.equipment.get_equipment("engine_frame")
	centre = table.global_position
	centre.y = .025
	var stages := Stages.new(game)
	var bell: Dictionary = game.runtime.definition(BELL)
	var bank_page: int = bell.manual.find_custom(func(page):return BANK in page.slots)
	game.manual_progress.pin(BELL,bank_page-1)
	# Leave two holes, one on each page, to swap copies between them.
	var other := "BP-262__002"
	var other_screw: String = bell.manual[bank_page].fasten_first[other]
	stages._fill(BELL,bell.milestones.tubed.filter(func(sid):return sid not in [BANK,SCREW,other,other_screw]))
	await frames(4)
	expect(game.model.milestone(BELL,"walled") and not filled(BELL,BANK),"Both neighbouring banks are in place")
	if not await taken(BANK):return
	var uid: String = game.model.held_item()
	expect(uid!=BANK,"A different bank is available for the empty seat")
	var grip: Vector3 = game.components.slot_point(BELL,BANK)
	var side := (grip-centre).slide(Vector3.UP).normalized()
	await aim("above the brazed bar",grip,centre+side*2.16)
	expect(aimed("component","sid",BANK) and game.player.is_on_floor(),"Two hands reach the bank from the floor "+told())
	if not aimed("component","sid",BANK):return
	click()
	await frames(3)
	var bank_mesh: MeshInstance3D = frame._mesh(BELL,BANK)
	expect(filled(BELL,BANK) and table.fit.active==BANK,"The bank enters diagonally "+toast())
	if bank_mesh==null:return
	var seat: Transform3D = game.runtime.local_slot_pose(BELL,BANK,false)
	expect(bank_mesh.position.y<seat.origin.y and bank_mesh.position.slide(Vector3.UP).length()>seat.origin.slide(Vector3.UP).length(),"The bank approaches from above and outside")
	expect(not table.action_error("turn:0").is_empty() and not table.placement_error(BELL,SCREW).is_empty(),"No turn or screw during the descent")
	await frames(30)
	expect(bank_mesh.transform.is_equal_approx(seat) and table.action_error("turn:0").is_empty(),"The hooked bank can turn")
	var guide: Node = game.manual_placement_guidance
	expect(guide.objective_slots(game.manual_progress.tracked())==[SCREW] and guide.pickup_sources().any(func(source):return source.get("bin","")=="h-08025"),
		"Both drawings send empty hands to the shared M8 screw drawer")
	game.manual_progress.unpin()
	stages._fill(BELL,[other,other_screw])
	await frames(4)
	var point: Vector3 = game.components.slot_point(BELL,SCREW)
	await aim("at the foot between the tubes",point,centre+side*1.23)
	expect(game.player.is_on_floor() and target().get("sid")==SCREW and not game.automation.access_error().is_empty(),"The screw hole is visible before fetching the screw "+told())
	click()
	await frames(2)
	expect(not filled(BELL,SCREW) and game.hud.refusal_tag.visible and toast()=="Get the H-08025 screw","The empty press explains what to fetch "+toast())
	if not await taken(SCREW):return
	await aim("at the foot of the last bank",point,centre+side*1.16)
	expect(game.player.is_on_floor() and aimed("component","sid",SCREW),"The visible head can be driven between all twelve banks "+told())
	if not aimed("component","sid",SCREW):return
	click()
	await frames(3)
	var mesh: MeshInstance3D = frame._mesh(BELL,SCREW)
	var hole: Transform3D = game.runtime.local_slot_pose(BELL,SCREW,false)
	expect(table.fit.active==SCREW and mesh!=null and mesh.position.slide(Vector3.UP).distance_to(hole.origin.slide(Vector3.UP))>.01,"The shared screw enters from outside")
	if mesh==null:return
	await frames(14)
	expect(absf(mesh.position.y-hole.origin.y)<.025 and mesh.position.y<hole.origin.y and mesh.position.slide(Vector3.UP).distance_to(hole.origin.slide(Vector3.UP))<.001,"The screw only turns once aligned")
	await reload_screw(uid)
	expect(mesh.transform.is_equal_approx(hole) and game.model.milestone(BELL,"tubed") and game.model.integrity_errors().is_empty(),"All banks are secured")

func reload_screw(uid: String) -> void:
	game.save.path = path
	var error: String = game.save.save_now()
	var screw: String = game.model.assemblies[BELL].slots[SCREW]
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var restored: Node = loaded.equipment.get_equipment("bell_table")
	var parts: Dictionary = loaded.model.assemblies[BELL].slots
	expect(error.is_empty() and loaded.restored_save and restored.fit.active==SCREW and parts[BANK]==uid and parts[SCREW]==screw,
		"The same bank and fastener reload on the table mid-stroke "+error)
	await frames(56)
	var fitted_mesh: MeshInstance3D = loaded.equipment.get_equipment("engine_frame")._mesh(BELL,SCREW)
	expect(restored.fit.active.is_empty() and fitted_mesh!=null and fitted_mesh.transform.is_equal_approx(loaded.runtime.local_slot_pose(BELL,SCREW,false)),
		"The screw winds down onto the bank after reload")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
