extends "res://tests/bell_fittings_test.gd"
## Supply eleven panels. Take the last one, feed its blind screw from outside
## the closed bell, save in the stroke, snap on the wrap seam and turn the wall.
const PANEL := "BP-259__012"
const SCREW := "H-08016__BP012"
const SEAM := "BP-260__001"
var table: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell_wall"))
	await last_panel()
	finish("BELL_DRIVER")

func last_panel() -> void:
	build = BELL
	table = game.equipment.get_equipment("bell_table")
	frame = game.equipment.get_equipment("engine_frame")
	centre = table.global_position
	centre.y = .025
	var stages := Stages.new(game)
	var slots: Dictionary = game.runtime.definition(BELL).slots
	# Start a pair from the second drawing while still on the first one.
	# Its driver must send empty hands for the screw, never another panel.
	var other := "BP-259__010"
	game.manual_progress.pin(BELL,4)
	stages._fill(BELL,[other])
	await frames(4)
	var guide: Node = game.manual_placement_guidance
	var current: Dictionary = game.manual_progress.tracked()
	expect(current.get("page")==4 and guide.objective_slots(current)==[slots[other].driver] and guide.batch_slots(current).front().sid==slots[other].driver,"Out of order, the active driver gets the screw cue")
	var pickups: Array = guide.pickup_sources()
	expect(pickups.any(func(source):return source.get("bin","")=="h-08016"),"The drawer with the missing panel screw lights up")
	expect(not pickups.any(func(source):return source.get("bin","")=="bp-259"),"No second panel while the clamp is occupied")
	game.manual_progress.unpin()
	stages._fill(BELL,slots.keys().filter(func(sid):return sid!=PANEL and sid!=SCREW and slots[sid].accepts!="bp-260"))
	await frames(4)
	expect(not filled(BELL,PANEL) and not filled(BELL,SCREW) and not filled(BELL,SEAM),"The last sector remains empty")
	if not await fit_one(PANEL):return
	var tool: Node = table.driver
	expect(tool.visible and tool.active==SCREW and not tool.feeding,"The driver holds the panel while its screw is missing")
	expect(table.action_error("turn:0")==tool.RELOAD and table.placement_error(BELL,SEAM)==tool.RELOAD,"The panel needs its screw before turning or clipping")
	var point: Vector3 = game.components.slot_point(BELL,SCREW)
	expect(absf(point.y-tool.HEIGHT)<.001 and point.distance_to(tool.to_global(Vector3(tool.FEED,tool.HEIGHT,0)))<.001,"The screw fits at the visible feed socket")
	await aim("at the empty socket",point,centre+(point-centre).slide(Vector3.UP).normalized()*1.5)
	expect(not filled(BELL,SCREW) and not game.automation.access_error().is_empty(),"Empty pockets refuse the screw")
	click()
	await frames(2)
	expect(not filled(BELL,SCREW) and not toast().is_empty(),"The refused click explains what to fetch "+toast())
	if not await fit_one(SCREW):return
	await frames(20)
	expect(tool.feeding and not table.action_error("turn:0").is_empty(),"The loaded driver locks the table")
	await _reload_driver()
	var screw_mesh: MeshInstance3D = frame._mesh(BELL,SCREW)
	expect(not tool.visible and screw_mesh.transform.is_equal_approx(game.runtime.local_slot_pose(BELL,SCREW,false)),"The hidden screw ends flush and the driver comes off")
	if not await fit_one(SEAM):return
	var strip: MeshInstance3D = frame._mesh(BELL,SEAM)
	var seat: Transform3D = game.runtime.local_slot_pose(BELL,SEAM)
	expect(not strip.transform.is_equal_approx(seat),"The strip presses inward over both flanges")
	await frames(25)
	expect(strip.transform.is_equal_approx(seat),"The strip catches across the last and first sectors")
	stages._fill(BELL)
	await frames(3)
	var grip: Vector3 = table.global_position+Vector3.BACK*.58
	await aim("at the table rim under the finished wall",grip,centre+Vector3.BACK*1.4)
	expect(game.target.get("controller")==table,"The finished wall leaves the rim grip accessible "+told())
	var previous := strip.global_position
	await driver.drag(Vector2(150,0))
	await frames(52)
	expect(table.index==1 and not table.moving and strip.global_position.distance_to(previous)>.7,"The finished wall turns with the table "+table.blocked_reason)
	expect(game.model.milestone(BELL,"walled") and game.model.integrity_errors().is_empty(),"The shell holds every fitted piece")

## Stand back far enough to leave a full hand carry outside the flared wall.
func reach(sid: String, tool := false) -> bool:
	if sid not in [PANEL,SEAM]:return await super(sid,tool)
	var point: Vector3 = game.components.slot_point(BELL,sid)
	var side := (point-centre).slide(Vector3.UP).normalized()
	await aim("outside the wall",point,centre+side*2.15)
	expect(aimed("component","sid",sid),"The standing grip reaches "+sid+" "+told())
	return aimed("component","sid",sid)

func _reload_driver() -> void:
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = game.equipment.save_capture().bell_table
	var uid: String = game.model.assemblies[BELL].slots[SCREW]
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var after: Node = loaded.equipment.get_equipment("bell_table").driver
	expect(error.is_empty() and loaded.restored_save and loaded.model.assemblies[BELL].slots[SCREW]==uid and after.feeding and after.active==SCREW and after.elapsed>=before.driver.elapsed,"The same screw resumes its stroke "+error)
	# Both copies must finish independently at the true installed pose.
	await frames(100)
	var restored_frame: Node = loaded.equipment.get_equipment("engine_frame")
	var restored_mesh: MeshInstance3D = restored_frame._mesh(BELL,SCREW)
	var seat: Transform3D = loaded.runtime.local_slot_pose(BELL,SCREW,false)
	expect(not after.feeding and not after.visible and restored_mesh!=null and restored_mesh.transform.is_equal_approx(seat)
		and loaded.model.assemblies[BELL].slots[SCREW]==uid,"The same screw reaches its seat and releases the driver after reload")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
