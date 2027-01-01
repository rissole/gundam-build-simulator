extends "res://tests/wrong_part_input_test.gd"
## What the game says back to the player, by real input (second playtest,
## 2026-12-29): a refused click raises the red banner and shakes it again (PT8), and
## each fitted bolt moves the chapter's bar until its segment flashes (PT5).
const Tag = preload("res://scripts/refusal_tag.gd")
const HOLES = ["H-24060__3001","H-24060__3002"]

func tag() -> Control:return game.hud.refusal_tag

## Stands and aims so that a click answers from `sid`; whether it does.
func aim_at(sid: String) -> bool:
	for feet in stands("foot",sid):
		driver.stage_pose(sid,feet);await frames(1)
		driver.look(game.components.slot_point("foot",sid));await frames(2)
		if game.target.get("sid","")==sid:return true
	return false

func run() -> void:
	if not await begin("foot_drives"):finish("FEEDBACK_INPUT");return
	jig=game.equipment.get_equipment("foot_jig")
	for step in [func():return stages._foot_fill("forefoot",["H01","H02"]),func():return stages.jog(jig,"carriage-"),func():return stages._foot_fill("foot",["H04"])]:
		var error: String=step.call();expect(error.is_empty(),"supplied: "+error)
	stages._fill("foot",["FA-210__001","FA-213__001","W-24__3001","W-24__3002"])
	for kind in ["h-24060","h-24070"]:game.model.stock_pocket(kind)
	game.hud.toast_time=0.0
	await frames(40)
	expect(game.manual_progress.tracked().title=="Forefoot axle","the manual is on Forefoot axle")
	await refusals()
	await told()
	await same_words()
	await progress()
	finish("FEEDBACK_INPUT")

func refusals() -> void:
	driver.select_kind("h-24070")
	var first: String=HOLES[0] if await aim_at(HOLES[0]) else HOLES[1]
	expect(await aim_at(first),"an H-24060 hole is aimed at")
	await frames(40)
	expect(not tag().visible,"aiming at what will refuse raises no tag")
	expect(not game.hud.target_panel.visible and not shown().is_empty(),"and no prompt, for: "+shown())
	driver.click();await frames(1,false)
	expect(tag().visible and tag().label.text==shown() and not game.hud.quiet_panel.visible,"the refused click raises the tag with the reason: "+tag().label.text)
	expect(tag().shaking(),"it shakes")
	var middle: Vector2=game.hud.root.size*.5
	var box: Rect2=tag().get_rect()
	expect(is_equal_approx(box.end.y,game.hud.root.size.y-Tag.ABOVE_BOTTOM) and box.position.y>middle.y*1.5 and absf(box.get_center().x-middle.x)<=Tag.SHAKE+1,"at the bottom, in the middle: %s of %s"%[box,game.hud.root.size])
	expect(not box.intersects(game.hud.action_bar.get_global_rect()) and not box.intersects(game.hud.target_panel.get_global_rect()),"clear of the pockets and the prompt")
	expect(tag().mouse_filter==Control.MOUSE_FILTER_IGNORE,"it takes no input")
	await frames(30)
	expect(tag().visible and not tag().shaking(),"it stands still after the shake")
	driver.click();await frames(1,false)
	expect(tag().shaking() and game.hud.root.find_children("RefusalTag*","",false,false).size()==1,"clicked again it shakes again, still one tag")
	await frames(110)
	expect(not tag().visible,"it goes by itself")
	# Any press is answered, E too (user, 2027-01-01).
	driver.tap(KEY_E);await frames(2,false)
	expect(tag().visible and tag().label.text==shown(),"E there says it as well: "+tag().label.text)
	# A success after a refused press takes the tag's place.
	driver.click();await frames(1,false)
	game.hud.toast("Done",true);await frames(2,false)
	expect(not tag().visible and game.hud.quiet_panel.visible and game.hud.toast_label.text=="Done","a success keeps the quiet panel")
	game.hud.toast_time=0.0
	var long:="Move the parts trolley away from the crane teleporter before the rig is rolled over."
	game.hud.tell(long);await frames(1,false)
	expect(tag().size.x<=Tag.WIDEST+1 and tag().label.get_line_count()>1 and tag().label.get_minimum_size().y<=tag().size.y,"a long reason wraps inside the tag: %s, %d lines"%[tag().size,tag().label.get_line_count()])
	game.hud.toast_time=0.0

## Reasons nobody pressed for: a machine held by something, a save or a stage that failed,
## a carried part that caught.
func told() -> void:
	var held:="Move the tool cart clear."
	var middle: Vector2=game.hud.root.size*.5
	await frames(2);expect(not tag().visible,"no tag to begin with")
	game.hud.tell(held);await frames(1,false)
	expect(tag().visible and tag().label.text==held and not tag().shaking(),"told, not pressed: the tag comes up still")
	await frames(30);game.hud.tell(held);await frames(1,false)
	expect(tag().visible and not tag().shaking() and game.hud.toast_time>Tag.TOLD,"told again, it stays, still")
	driver.tap(KEY_ESCAPE);await frames(2,false)
	expect(game.paused and not tag().visible,"the menu opens without the hall's tag")
	driver.tap(KEY_ESCAPE);await frames(2,false)
	expect(tag().visible and tag().label.text==held and not tag().shaking() and game.hud.toast_time>Tag.TOLD-.2,"and closing it brings the machine's reason back: %.1f s left"%game.hud.toast_time)
	game.hud.toast("A long line that takes up several rows of the quiet panel. ".repeat(6),true);await frames(3,false)
	var tall: float=game.hud.quiet_panel.size.y
	game.hud.toast("Done",true);await frames(2,false)
	expect(tall>80 and game.hud.quiet_panel.size.y<50 and game.hud.quiet_panel.position.y>middle.y,"after a long text the quiet panel is small again: %.0f, then %s"%[tall,game.hud.quiet_panel.get_rect()])
	expect(tag().visible and tag().label.text==held and game.hud.quiet_panel.visible,"a success leaves it up beside the quiet panel")
	expect(not tag().get_rect().intersects(game.hud.quiet_panel.get_rect()),"neither covers the other: %s, %s"%[tag().get_rect(),game.hud.quiet_panel.get_rect()])
	# A press while it is up: its own reason, then the machine's again.
	driver.click();await frames(1,false)
	var pressed: String=tag().label.text
	expect(pressed==shown() and pressed!=held and tag().shaking(),"a refused click takes the tag: "+pressed)
	await frames(110)
	expect(tag().visible and tag().label.text==held and not tag().shaking(),"and gives it back")
	game.hud.toast_time=0.0;await frames(1,false)
	expect(not tag().visible,"cleared, both are gone")
	driver.click();await frames(1,false);game.hud.tell(pressed);await frames(1,false)
	expect(tag().shaking() and game.hud.toast_time>Tag.TOLD,"told what the click was just refused for, the same tag stays up longer: %.1f s"%game.hud.toast_time)
	game.hud.toast_time=0.0
	# Over the pause menu.
	for failed in [func():game.hud.show_save_error("The disk is full."),func():game.run_stage("no such stage")]:
		game.set_paused(true);failed.call();await frames(2,false)
		expect(game.paused and tag().visible and not tag().shaking() and tag().position.y<middle.y*.5,"it shows over the menu, off its buttons: "+tag().label.text)
		game.set_paused(false);await frames(1,false)
		expect(not tag().visible,"and goes with the menu")

## At its shelf, aimed at the kind's own place; whether the prompt is for it.
func aim_bin(kind: String) -> bool:
	var bin: Node3D=game.bins[kind];var point: Vector3=game.storage.aim_point(bin)
	driver.stage_pose(kind,Vector3(point.x,.05,point.z)+bin.global_basis.z*1.25);await frames(2)
	driver.look(point);await frames(3)
	return game.target.get("type","")=="bin" and game.target.get("kind","")==kind

## A refused press says what the look kept back, whatever the click itself would say.
func same_words() -> void:
	# Too far off a hole to fit its screw.
	driver.select_kind("h-24060")
	var sid: String=HOLES[0] if await aim_at(HOLES[0]) else HOLES[1]
	var near: Vector3=stands("foot",sid)[0];var point: Vector3=game.components.slot_point("foot",sid)
	var away: Vector3=Vector3(near.x-point.x,0,near.z-point.z).normalized()
	for step in 12:
		driver.stage_pose("backing off",near+away*step*.15);await frames(1)
		driver.look(point);await frames(2)
		if game.target.get("sid","")==sid and game.camera.global_position.distance_to(point)>game.REACH:break
	await one_reason("too far from "+sid)
	# Hands full, at the shelves.
	var kinds: Array=game.bins.keys().filter(func(kind):return game.model.pocket_for(kind)<0 and game.model.count_at(kind,"bin")>0 and str(game.model.definitions.parts.get(kind,{}).get("carry_class",""))!="pocket")
	for kind in kinds:
		if not await aim_bin(kind):continue
		driver.tap(KEY_E);await frames(4)
		if not game.model.held_item().is_empty():break
	expect(not game.model.held_item().is_empty(),"E takes a part off its shelf")
	var met:=0
	for kind in kinds:
		if met==3:break
		if not await aim_bin(kind) or game.targeting.refusal!="Hands full":continue
		met+=1;expect(game.hud.target_panel.visible and not game.hud.target_action.visible,"full hands at "+kind+": its name alone")
		await one_reason("hands full at "+kind)
	expect(met==3,"three shelves refuse full hands")
	await caught()
	driver.tap(KEY_Q);await frames(4)
	expect(game.model.held_item().is_empty(),"Q puts it down: "+tag().label.text)
	game.hud.toast_time=0.0

func one_reason(when: String) -> void:
	game.hud.toast_time=0.0;await frames(2)
	var said: String=game.targeting.refusal
	expect(not game.hud.target_refusal.is_visible_in_tree() and not tag().visible and not said.is_empty(),when+", a look says nothing of: "+said)
	driver.click();await frames(1,false)
	expect(tag().visible and tag().shaking() and tag().label.text==said,when+", the click's tag does: "+tag().label.text)
	game.hud.toast_time=0.0;await frames(2)
	driver.tap(KEY_E);await frames(1,false)
	expect(tag().visible and tag().label.text==said,when+", and so does E's: "+tag().label.text)
	game.hud.toast_time=0.0

## The carried part catches (supplied: a wall where it is held), and comes free.
func caught() -> void:
	var build: String=game.held_build()
	var body: WorkshopPart=game.components.held_body if build.is_empty() else game.bodies[build]
	driver.stage_pose("on the open floor",Vector3(8,.05,4));driver.look_angles(0.0);await frames(30)
	expect(not body.recovery_waiting and not tag().visible,"carried over open floor")
	var wall:=StaticBody3D.new();wall.collision_layer=PhysicsLayers.WORLD
	var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(4,4,4);wall.add_child(shape)
	wall.add_collision_exception_with(game.player)
	game.add_child(wall);wall.global_position=body.global_position;await frames(3)
	body.global_position+=Vector3(0,30,0);await frames(6)
	expect(body.recovery_waiting and tag().visible and not tag().shaking() and tag().label.text=="Stuck: step back","a caught part says so without a shake: "+tag().label.text)
	wall.free();await frames(30)
	expect(not body.recovery_waiting and not tag().visible,"free again, its tag goes with the reason")

func progress() -> void:
	var strip: Control=game.hud.step_panel.strip
	await frames(4)
	var steps: int=game.manual_progress.tracked().count
	var at: int=game.manual_progress.tracked().index-1
	expect(strip.visible and strip.shown.done.size()==steps and strip.shown.index==at,"one segment for each of the chapter's %d steps, the bar at step %d"%[steps,at+1])
	expect(strip.shown.done.slice(0,at).all(func(done):return done) and not strip.shown.done[at],"the steps behind are filled")
	var left: Array=HOLES.filter(func(sid):return str(game.model.assemblies.foot.slots[sid]).is_empty())
	driver.select_kind("h-24060")
	for sid in left:
		var before: float=strip.shown.fill
		expect(await aim_at(sid),sid+" is aimed at");await frames(2)
		var drawn: float=strip.fill
		driver.click();await frames(2,false)
		expect(not str(game.model.assemblies.foot.slots[sid]).is_empty(),"the click fits %s: %s"%[sid,game.hud.toast_label.text])
		if sid==left[-1]:break
		expect(strip.shown.fill>before and strip.shown.index==at,"one bolt fills the segment further: %.2f to %.2f"%[before,strip.shown.fill])
		expect(strip.pop>0.0 and strip.fill<strip.shown.fill,"it eases there with a pop")
		await frames(40)
		expect(is_equal_approx(strip.fill,strip.shown.fill) and strip.fill>drawn and strip.pop==0.0 and not strip.is_processing(),"and rests")
	expect(game.manual_progress.tracked().title!="Forefoot axle","the last bolt finishes the step")
	expect(strip.flash>0.0 and strip.shown.index==at and strip.shown.fill==1.0,"its whole segment fills and flashes before the bar goes on")
	await frames(75)
	expect(strip.shown.index==game.manual_progress.tracked().index-1 and strip.shown.done[at] and not strip.is_processing(),"then the next step is the current one, at %d"%strip.shown.index)
	# The chapters with the most steps: every segment can be seen, or the bar is joined.
	for chapter in game.manual_progress.chapters():
		var count: int=chapter.steps.size()
		for index in [0,count/2,count-1]:
			strip._snap({"chapter":chapter.id,"index":index,"done":range(count).map(func(i):return i<index),"fill":.5})
			var row: Array=strip.segments()
			var joined: bool=count>1 and absf(row[(index+2)%count][0]-row[(index+1)%count][0])<58 and count>45
			var narrow: float=row.map(func(entry):return entry[1]).min()
			if row[-1][0]+row[-1][1]>strip.size.x+.5 or row[index][1]<strip.CURRENT_WIDTH-.5 or (narrow<strip.THINNEST and not joined):
				expect(false,"%s's %d segments fit the panel at %d: %s"%[chapter.id,count,index,row])
	expect(true,"every chapter's bar fits")
