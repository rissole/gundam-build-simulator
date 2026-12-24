extends "res://tests/kit/rig_input_section.gd"
## The wrong screw at the hole the manual highlights, on the live game (user,
## playtest 2026-12-24): on "Forefoot axle", with the last step's H-24070 bolts
## still selected, the H-24060 holes said "Roll the foot onto its side." Aim and
## click say which part to pick, its card is marked, and the cradle's refusals
## name what can be done now and light the control they name.
const Marker = preload("res://scripts/manual_cue_marker.gd")
var jig: Node

func shown() -> String:return game.hud.target_label.text if game.hud.target_panel.visible else ""
func toast() -> String:return game.hud.toast_label.text if game.hud.toast_time>0 else ""
func card(kind: String) -> StyleBoxFlat:
	for slot in game.hud.action_slots:
		if slot.kind==kind:return slot.card.get_theme_stylebox("panel")
	return null
func marked(kind: String) -> bool:return card(kind).border_color.is_equal_approx(Marker.AMBER)

## Every clear place around a connection from which it is seen within reach.
func stands(owner: String, sid: String) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var point: Vector3=game.components.slot_point(owner,sid)
	var body:=PhysicsShapeQueryParameters3D.new();var capsule:=CapsuleShape3D.new();capsule.radius=.3;capsule.height=1.7;body.shape=capsule
	body.collision_mask=game.WORLD_MASK;body.exclude=[game.player.get_rid()]
	for radius in [.9,1.2,1.5,1.8]:
		for i in 16:
			var feet:=Vector3(point.x+cos(TAU*i/16)*radius,.05,point.z+sin(TAU*i/16)*radius)
			var eye:=feet+Vector3(0,1.63,0)
			if eye.distance_to(point)>float(game.REACH)-.1:continue
			body.transform=Transform3D(Basis.IDENTITY,feet+Vector3(0,.95,0))
			if not game.get_world_3d().direct_space_state.intersect_shape(body,1).is_empty():continue
			if game.targeting.can_see(point,game.components.receiving_bodies(owner,sid),game.components.service_access(owner,sid),game.components.sight_depth(owner,sid),eye):found.append(feet)
	return found

## Aims at a connection from every stand; the prompts it gave, and the last stand.
func aim_all(owner: String, sid: String) -> Array:
	var said:={}
	for feet in stands(owner,sid):
		driver.stage_pose(sid,feet);await frames(1)
		driver.look(game.components.slot_point(owner,sid));await frames(1)
		said[shown()]=true
	return said.keys()

func run() -> void:
	if not await begin("foot_drives"):finish("WRONG_PART_INPUT");return
	jig=game.equipment.get_equipment("foot_jig")
	# The roll ring waits on the core prop, which waits on the ankle pins.
	await aim_ring()
	expect(shown().ends_with("\nPin both ankle drives first."),"the roll ring names what can be done now, not the core prop ("+shown()+")")
	for step in [func():return stages._foot_fill("forefoot",["H01","H02"]),func():return stages.jog(jig,"carriage-"),func():return stages._foot_fill("foot",["H04"])]:
		var error: String=step.call();expect(error.is_empty(),"supplied: "+error)
	stages._fill("foot",["FA-210__001","FA-213__001"])
	for kind in ["washer","h-24060","h-24070"]:game.model.stock_pocket(kind)
	await frames(4)
	expect(game.manual_progress.tracked().title=="Forefoot axle","the manual is on Forefoot axle")

	driver.select_kind("h-24070");await frames(4)
	var said: Array=await aim_all("foot","W-24__3001")
	expect(said==["Select the W-24 washer."],"with H-24070 selected, the highlighted hole asks for its washer first, from every side ("+str(said)+")")
	expect(marked("washer") and not marked("h-24060") and not marked("h-24070"),"the washer's card is marked: it goes in before the bolt")
	for sid in ["W-24__3001","W-24__3002"]:expect(game.model.install("foot",sid,game.model.find_item("washer","pocket")).ok,"supplied "+sid)
	game.components.sync("foot");await frames(4)
	expect(marked("h-24060") and not marked("washer") and not marked("h-24070"),"with the washers in, the mark moves to the H-24060 card")
	var line: StyleBoxFlat=card("h-24060");var chosen: StyleBoxFlat=card("h-24070")
	expect(not line.border_color.is_equal_approx(chosen.border_color) and line.border_width_left>chosen.border_width_left,"the mark is not the selected card's outline")

	var seen:=0
	for sid in ["H-24060__3001","H-24060__3002"]:
		said=await aim_all("foot",sid)
		if said.is_empty():continue
		seen+=1
		expect(said==["Select the H-24060 bolt."],sid+" with H-24070 selected names the right bolt from every side ("+str(said)+")")
	expect(seen>0,"an H-24060 hole can be aimed at")
	game.hud.toast_time=0
	driver.click()
	expect(toast()=="Select the H-24060 bolt." and str(game.model.assemblies.foot.slots["H-24060__3002"]).is_empty(),"the click says the same and fits nothing ("+toast()+")")
	var lit: Color=card("h-24060").bg_color
	expect(lit.r>.9 and lit.a>.5,"the click pulses the H-24060 card")
	await frames(60)
	expect(card("h-24060").bg_color.r<.2 and marked("h-24060"),"the pulse goes; the mark stays")
	driver.select_kind("h-24060");await frames(3)
	expect(not ["washer","h-24060","h-24070"].any(marked),"with the right bolt selected no card is marked")
	driver.click();await frames(2)
	expect(["H-24060__3001","H-24060__3002"].any(func(sid):return not str(game.model.assemblies.foot.slots[sid]).is_empty()),"and the click fits it")

	await lit_control()

	# Free order: a later page's part, aimed at its own ready connection, still goes in.
	game.components.collect("fa-220-e");await frames(4)
	for feet in stands("foot","toe_drive/FA-220__005"):
		driver.stage_pose("free order",feet);await frames(1)
		driver.look(game.components.slot_point("foot","toe_drive/FA-220__005"));await frames(30)
		driver.click();await frames(1)
		if not str(game.model.assemblies.foot.slots["toe_drive/FA-220__005"]).is_empty():break
	expect(not str(game.model.assemblies.foot.slots["toe_drive/FA-220__005"]).is_empty(),"off the current page, a part aimed at its own ready connection goes in ("+toast()+")")

	# The ankle drives pinned, the core prop can go down: now the ring asks for that.
	for step in [func():return stages._foot_fill("foot",["H05","H06"]),func():return stages._foot_bench("roll_drive","prep7","roll_drive"),func():return stages._foot_fill("foot",["D03"])]:
		var error: String=step.call();expect(error.is_empty(),"supplied: "+error)
	await frames(4)
	await aim_ring()
	expect(shown().ends_with("\nRetract the core prop first."),"with the drives pinned the roll ring asks for the core prop ("+shown()+")")
	expect(game.equipment.refusal_controls("Retract the core prop first.").map(func(entry):return entry.kit_id)==["prop"],"and that refusal names the prop's chain")
	finish("WRONG_PART_INPUT")

## The heel cover waits on the rear clamps, which this page never cues: their
## handle glows for a few seconds once the refusal is read.
func lit_control() -> void:
	var guidance: Node=game.manual_control_guidance
	var handle: Dictionary=jig.kit.entry_for("clamps")
	game.components.collect("fa-402");await frames(4)
	driver.stage_pose("heel cover",stands("foot","FA-402__001")[0]);await frames(2)
	driver.look(game.components.slot_point("foot","FA-402__001"));await frames(4)
	expect(shown().ends_with("\nOpen the rear clamps first.") and guidance.lit_left<=0,"the heel cover waits on the rear clamps; a glance lights nothing ("+shown()+")")
	await frames(40)
	expect(guidance.lit_left>0,"once read, it lights a control")
	# Turned toward the handle but not onto it: it glows, then stops by itself.
	driver.look(handle.point+Vector3(0,.9,0));await frames(2)
	expect(guidance.visible_controls.has(handle.node),"the rear clamps' handle glows as the player looks round")
	await frames(270)
	expect(guidance.lit_left<=0 and not guidance.visible_controls.has(handle.node),"a few seconds later the glow is gone")
	game.components.drop(true);await frames(2)

func aim_ring() -> void:
	driver.stage_pose("roll ring",jig.kit.stand("roll"));await frames(2)
	driver.look(jig.kit.grip_point("roll"));await frames(4)
	expect(str(game.target.get("action",""))=="kit:roll","the roll ring is aimed at")
