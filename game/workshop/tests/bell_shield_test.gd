extends "res://tests/kit/bell_platform.gd"
## The copper overlaps the 11/0 seam. Pull the quarter grip with five
## other pairs still available, save with the ears halfway and resume.
const Stud = preload("res://scripts/bell_stud_driver.gd")
const Target = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
const OUTER := "BP-271__001"
const INNER := "BP-272__006"
const STUD := "BP-273__001"
const LAST := "BP-273__012"
var tool: Stud

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell_shield"))
	await work_at_rim(.75)
	tool = table.stud
	if await turn_rim() and await first_pair():
		await last_pair()
	finish("BELL_SHIELD")

func at_handle() -> bool:
	var point: Vector3 = tool.grip.to_global(Stud.HANDLE)
	var feet: Vector3 = platform.deck.global_position+Vector3(point.x-centre.x,.025,.12)
	await aim("at the black grip",point,feet)
	var reached: bool = game.target.get("node")==tool.grip and platform.rider()==game.player and game.player.is_on_floor()
	expect(reached,"Grip from the standing deck "+told())
	return reached

func stroke(amount: float) -> Vector2:
	return table.stroke_direction(tool.grip.to_global(Stud.HANDLE),-tool.global_basis.z*.1)*amount

func first_pair() -> bool:
	var guide: Node = game.manual_placement_guidance
	expect(guide.pickup_sources().any(func(source):return source.get("bin")=="bp-271"),"Fetch an outer petal")
	expect(not game.model.placement_error(BELL,INNER,INNER).is_empty() and game.model.placement_error(BELL,OUTER,INNER)==game.model.get_part("bp-271"),
		"Inner copper cannot start the shield or fit an outer seat")
	if not await petal(OUTER):return false
	await frames(34)
	var sources: Array = guide.pickup_sources()
	expect(tool.active==STUD and not tool.fed and table.action_error("rim:0")==Stud.FEED and
		sources.any(func(source):return source.get("bin")=="bp-273") and not sources.any(func(source):return source.get("bin")=="bp-271"),
		"The jaws hold only this petal until a stud arrives")
	if not await at_handle():return false
	expect(not game.hud.refusal_tag.visible and game.targeting.refusal==Stud.FEED,"Looking at the empty grip stays quiet")
	click()
	await frames(3)
	expect(game.hud.refusal_tag.visible and toast()==Stud.FEED and tool.turn==0,"Refuse turning the empty driver "+toast())
	if not await fit_one(STUD):return false
	var controls: Node = game.manual_control_guidance
	expect(tool.fed and tool.elapsed<Stud.DROP and not table.action_error("lock").is_empty(),"No turn on the way in")
	await frames(70)
	expect(controls.machine==table and controls.objective.get("command")=="lock_outer" and guide.pickup_sources().is_empty() and
		table.ghost.visible and table.ghost.material.get_shader_parameter("glow_color")==Marker.AMBER,
		"The loaded grip takes priority over fetching more copper")
	if not await at_handle():return false
	await frames(4)
	expect(controls.visible_controls.has(tool.grip) and table.ghost.visible and
		table.ghost.material.get_shader_parameter("glow_color")==Target.GHOST_READY_COLOR,"Ready at the grip")
	var seat: Transform3D = game.runtime.local_slot_pose(BELL,STUD,false)
	var loose: Transform3D = game.runtime.local_slot_pose(BELL,STUD)
	expect(absf(loose.basis.get_rotation_quaternion().angle_to(seat.basis.get_rotation_quaternion())-PI/2)<.001,"Ears upright until through the boss")
	await driver.drag(stroke(58))
	var fraction := tool.turn
	expect(fraction>.35 and fraction<.65 and table.action_error("rim:0")==Stud.TURN and not table.manual_state().lock_outer,
		"Half a turn of the grip retains the tool "+str(fraction))
	if fraction<=0 or fraction>=1:return false
	await reload_partial()
	if not await at_handle():return false
	await driver.drag(stroke(110))
	await frames(26)
	expect(not tool.visible and game.runtime.local_slot_pose(BELL,STUD).is_equal_approx(seat) and
		table.action_error("rim:0").is_empty(),"Driver withdraws and the stud remains seated")
	expect(not game.model.placement_error(BELL,INNER,INNER).is_empty(),"One neighbour is insufficient")
	return tool.active.is_empty()

func reload_partial() -> void:
	game.save.path = path
	var error: String = game.save.save_now()
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var restored: Node = loaded.equipment.get_equipment("bell_table")
	var copy: Stud = restored.stud
	expect(error.is_empty() and loaded.restored_save and copy.active==STUD and copy.fed and is_equal_approx(copy.turn,tool.turn)
		and loaded.model.assemblies[BELL].slots[STUD]==game.model.assemblies[BELL].slots[STUD]
		and loaded.runtime.local_slot_pose(BELL,STUD).is_equal_approx(game.runtime.local_slot_pose(BELL,STUD)),
		"Reload the captive stud and partial ear angle "+error)
	var input := PlayerDriver.new(loaded)
	input.look(copy.grip.to_global(Stud.HANDLE))
	await frames(3)
	await input.drag(stroke(110))
	await frames(26)
	expect(copy.active.is_empty() and not restored.manual_state().stud,"The same grip on the saved deck finishes the turn")
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)

func last_pair() -> void:
	var remaining: Array = game.runtime.definition(BELL).milestones.shielded.filter(func(sid):return sid not in [INNER,LAST])
	Stages.new(game)._fill(BELL,remaining)
	await frames(5)
	expect(table.manual_state().lock_outer and not table.manual_state().lock_inner,"Finish the outer row first")
	if not await petal(INNER):return
	await frames(36)
	if not await fit_one(LAST):return
	await frames(72)
	expect(game.manual_control_guidance.objective.get("command")=="lock_inner" and not table.manual_state().lock_inner
		and table.placement_error(BELL,"BP-274__001")==Stud.TURN,"Last stud still blocks the first rib")
	if not await at_handle():return
	await driver.drag(stroke(165))
	await frames(30)
	expect(table.manual_state().lock_inner and table.placement_error(BELL,"BP-274__001").is_empty() and game.model.integrity_errors().is_empty(),
		"Stud 12 closes the 11/0 seam before the ribs")

func petal(sid: String) -> bool:
	if not await taken(sid):return false
	var here: Vector3 = game.components.slot_point(BELL,sid)
	var feet: Vector3 = platform.deck.global_position+Vector3(here.x-centre.x,.025,.24)
	await aim("with copper above the rail",feet+Vector3(0,2,1),feet)
	await frames(12)
	driver.look(here)
	await frames(16)
	var reached := aimed("component","sid",sid)
	expect(reached and platform.rider()==game.player and game.player.is_on_floor(),"Reach "+sid+" "+told()+" "+toast())
	if not reached:return false
	click()
	await frames(3)
	expect(filled(BELL,sid),"Fit "+sid+" "+toast())
	return filled(BELL,sid)
