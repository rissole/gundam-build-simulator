extends "res://tests/kit/rig_input_section.gd"
## The wrong screw at the hole the manual highlights, on the live game (user,
## playtest 2026-12-24): on "Forefoot axle", with the last step's H-24070 bolts
## still selected, the H-24060 holes said "Roll the foot sideways" Aim and
## click say which part to pick, its card is marked, and the cradle's refusals
## name what can be done now and light the control they name.
const Marker = preload("res://scripts/manual_cue_marker.gd")
var jig: Node

func shown() -> String:return prompt_text(game)
func toast() -> String:return game.hud.toast_label.text if game.hud.toast_time>0 else ""
func card(kind: String) -> StyleBoxFlat:
	for slot in game.hud.action_slots:
		if slot.kind==kind:return slot.card.get_theme_stylebox("panel")
	return null
func pointed(kind: String) -> bool:return game.hud.action_slots.any(func(slot):return slot.kind==kind and slot.pointer.visible)
func marked(kind: String) -> bool:return card(kind).border_color.is_equal_approx(Marker.AMBER) and pointed(kind)

## Every clear place around a connection from which it is seen within reach
## (`hidden`: seen or not).
func stands(owner: String, sid: String, hidden: bool=false) -> Array[Vector3]:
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
			if hidden or game.targeting.can_see(point,game.components.receiving_bodies(owner,sid),game.components.service_access(owner,sid),game.components.sight_depth(owner,sid),eye):found.append(feet)
	return found

## Looks all over the work around a connection, up to half a metre off it, from
## every third stand: the prompts it gave, and how many looks.
func look_around(owner: String, sid: String) -> Dictionary:
	var said:={};var looks:=0
	var point: Vector3=game.components.slot_point(owner,sid);var places:=stands(owner,sid)
	for i in range(0,places.size(),3):
		driver.stage_pose(sid,places[i]);await frames(1)
		var away: Vector3=(point-game.camera.global_position).normalized()
		var right:=away.cross(Vector3.UP).normalized();var up:=right.cross(away)
		for x in range(-3,4):
			for y in range(-3,4):
				if Vector2(x,y).length()>3.2:continue
				driver.look(point+(right*x+up*y)*.155);game.targeting.update_target()
				looks+=1;said[shown()]=int(said.get(shown(),0))+1
	return {"said":said,"looks":looks}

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
	expect(game.targeting.refusal=="Pin both ankle drives" and not game.hud.target_panel.visible,"the roll ring, not in use yet, keeps back what can be done now, not the core prop ("+game.targeting.refusal+")")
	for step in [func():return stages._foot_fill("forefoot",["H01","H02"]),func():return stages.jog(jig,"carriage-"),func():return stages._foot_fill("foot",["H04"])]:
		var error: String=step.call();expect(error.is_empty(),"supplied: "+error)
	stages._fill("foot",["FA-210__001","FA-213__001"])
	for kind in ["washer","h-24060","h-24070"]:game.model.stock_pocket(kind)
	await frames(4)
	expect(game.manual_progress.tracked().title=="Forefoot axle","the manual is on Forefoot axle")

	driver.select_kind("h-24070");await frames(4)
	var said: Array=await aim_all("foot","W-24__3001")
	expect(said==["Wrong part"],"with H-24070 selected, the highlighted hole refuses it, from every side ("+str(said)+")")
	expect(marked("washer") and not marked("h-24060") and not marked("h-24070"),"the washer's card is marked: it goes in before the bolt")
	for sid in ["W-24__3001","W-24__3002"]:expect(game.model.install("foot",sid,game.model.find_item("washer","pocket")).ok,"supplied "+sid)
	game.components.sync("foot");await frames(4)
	expect(marked("h-24060") and not marked("washer") and not marked("h-24070"),"with the washers in, the mark moves to the H-24060 card")
	var line: StyleBoxFlat=card("h-24060");var chosen: StyleBoxFlat=card("h-24070")
	expect(chosen.border_width_left>line.border_width_left and not pointed("h-24070"),"without colour the two differ: the selected card has the heavy line, the needed one the arrowhead")

	var seen:=0
	for sid in ["H-24060__3001","H-24060__3002"]:
		said=await aim_all("foot",sid)
		if said.is_empty():continue
		seen+=1
		expect(said==["Wrong part"],sid+" with H-24070 selected refuses it from every side ("+str(said)+")")
	expect(seen>0,"an H-24060 hole can be aimed at")
	# Off the hole the sole's own holes answer; their carrier isn't fitted, so
	# rolling the foot would not help (review 2026-12-24: 559 of 1,573 looks).
	for selected in ["h-24070","h-24060"]:
		driver.select_kind(selected);await frames(2)
		var around: Dictionary=await look_around("foot","H-24060__3002")
		var machine: Array=around.said.keys().filter(func(text):return ["Roll the foot","Pin both","Lower the core"].any(func(reason):return text.contains(reason)))
		expect(around.looks>100 and around.said.size()>1 and machine.is_empty(),"%s selected, %d looks up to half a metre off the hole name parts, not the cradle (%s)"%[selected,around.looks,str(around.said)])
	driver.select_kind("h-24070");await frames(2)
	said=await aim_all("foot","H-24060__3002")
	game.hud.toast_time=0
	driver.click()
	expect(toast()=="Wrong part" and str(game.model.assemblies.foot.slots["H-24060__3002"]).is_empty(),"the click says the same and fits nothing ("+toast()+")")
	var lit: Color=card("h-24060").bg_color
	expect(lit.r>.9 and lit.a>.5,"the click pulses the H-24060 card")
	await frames(60)
	expect(card("h-24060").bg_color.r<.2 and marked("h-24060"),"the pulse goes; the mark stays")
	driver.select_kind("h-24060");await frames(3)
	expect(not ["washer","h-24060","h-24070"].any(marked),"with the right bolt selected no card is marked")
	driver.click();await frames(2)
	expect(["H-24060__3001","H-24060__3002"].any(func(sid):return not str(game.model.assemblies.foot.slots[sid]).is_empty()),"and the click fits it")

	await heel_cover()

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
	expect(game.targeting.refusal=="Lower the core prop","with the drives pinned the roll ring would ask for the core prop ("+game.targeting.refusal+")")
	expect(game.equipment.controls_at(game.targeting.refusal_way).map(func(entry):return entry.kit_id)==["prop"],"and that refusal names the prop's chain")
	await lit_control()
	finish("WRONG_PART_INPUT")

## The heel cover waits on the rear clamps, they on the foot rig, it on the core
## prop and that on the ankle pins: the last is what the player can do.
func heel_cover() -> void:
	game.components.collect("fa-402");await frames(4)
	driver.stage_pose("heel cover",stands("foot","FA-402__001")[0]);await frames(2)
	driver.look(game.components.slot_point("foot","FA-402__001"));await frames(4)
	expect(shown()=="Pin both ankle drives","the heel cover names what can be done now, not the rear clamps ("+shown()+")")
	game.components.drop(true);await frames(2)

## The prop down, a sole carrier in hand waits on the roll ring, which this page
## never cues: the ring glows for a few seconds once a click is refused, never for a look.
func lit_control() -> void:
	var error: String=stages.jog(jig,"prop-");expect(error.is_empty(),"supplied: "+error)
	var guidance: Node=game.manual_control_guidance
	var handle: Dictionary=jig.kit.entry_for("roll")
	game.components.collect("fa-300");await frames(4)
	for feet in stands("foot","FA-300__001",true):
		driver.stage_pose("sole carrier",feet);await frames(1)
		driver.look(game.components.slot_point("foot","FA-300__001"));await frames(2)
		if shown().contains("Roll the foot"):break
	expect(shown()=="Roll the foot sideways","the sole carrier waits on the roll ring ("+shown()+")")
	await frames(40)
	expect(guidance.lit_left<=0 and not game.hud.target_panel.visible,"a look, however long, says and lights nothing")
	driver.click();await frames(2)
	expect(guidance.lit_left>0 and toast()=="Roll the foot sideways","a refused click says it and lights a control: "+toast())
	# Turned toward the ring but not onto it: it glows, then stops by itself.
	driver.look(handle.point+Vector3(0,.9,0));await frames(2)
	expect(guidance.visible_controls.has(handle.node),"the roll ring glows as the player looks round")
	await frames(270)
	expect(guidance.lit_left<=0 and not guidance.visible_controls.has(handle.node),"a few seconds later the glow is gone")
	game.components.drop(true);await frames(2)

func aim_ring() -> void:
	driver.stage_pose("roll ring",jig.kit.stand("roll"));await frames(2)
	driver.look(jig.kit.grip_point("roll"));await frames(4)
	expect(str(game.target.get("action",""))=="kit:roll","the roll ring is aimed at")
