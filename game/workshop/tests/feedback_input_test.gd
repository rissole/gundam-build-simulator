extends "res://tests/wrong_part_input_test.gd"
## What the game says back to the player, by real input (second playtest,
## 2026-12-29): a refused click raises the red tag and shakes it again (PT8).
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
	finish("FEEDBACK_INPUT")

func refusals() -> void:
	driver.select_kind("h-24070")
	var first: String=HOLES[0] if await aim_at(HOLES[0]) else HOLES[1]
	expect(await aim_at(first),"an H-24060 hole is aimed at")
	await frames(40)
	expect(not tag().visible,"aiming at what will refuse raises no tag")
	expect(game.hud.target_refusal.visible and game.hud.target_refusal_label.text==shown() and not game.hud.target_label.visible and not game.hud.target_action.visible,"the prompt gives the reason beside the icon, in place of the action: "+game.hud.target_refusal_label.text)
	driver.click();await frames(1,false)
	expect(tag().visible and tag().label.text==shown() and not game.hud.quiet_panel.visible,"the refused click raises the tag with the reason: "+tag().label.text)
	expect(tag().shaking(),"it shakes")
	var middle: Vector2=game.hud.root.size*.5
	var box: Rect2=tag().get_rect()
	expect(box.end.y<=middle.y-Tag.GAP and box.end.y>=middle.y-Tag.LIFT and absf(box.get_center().x-middle.x)<=Tag.SHAKE+1,"just above the crosshair: %s of %s"%[box,game.hud.root.size])
	expect(tag().mouse_filter==Control.MOUSE_FILTER_IGNORE,"it takes no input")
	await frames(30)
	expect(tag().visible and not tag().shaking(),"it stands still after the shake")
	driver.click();await frames(1,false)
	expect(tag().shaking() and game.hud.root.find_children("RefusalTag*","",false,false).size()==1,"clicked again it shakes again, still one tag")
	await frames(110)
	expect(not tag().visible,"it goes by itself")
	# E where the prompt offers no E stays silent.
	driver.tap(KEY_E);await frames(2,false)
	expect(not tag().visible,"E that the prompt doesn't offer is silent")
	# A machine held by something, with nobody pressing: up long enough to read, one shake.
	game.hud.tell("Move the tool cart clear.");await frames(30)
	game.hud.tell("Move the tool cart clear.");await frames(1,false)
	expect(tag().visible and not tag().shaking() and game.hud.toast_time>Tag.STAY,"told the same again it stays without another shake")
	game.hud.toast("Done",true);await frames(2,false)
	expect(not tag().visible and game.hud.quiet_panel.visible and game.hud.toast_label.text=="Done","a success keeps the quiet panel")
	game.hud.toast_time=0.0
	# Over the pause menu, for a save that failed.
	game.set_paused(true);game.hud.show_save_error("The disk is full.");await frames(2,false)
	expect(tag().visible and tag().position.y<middle.y*.5 and tag().label.text.contains("The disk is full."),"a failed save shows over the menu, off its buttons")
	game.set_paused(false);await frames(1,false)
	expect(not tag().visible,"and goes with the menu")
	var long:="Move the parts trolley away from the crane teleporter before the rig is rolled over."
	game.hud.tell(long);await frames(1,false)
	expect(tag().size.x<=Tag.WIDEST+1 and tag().label.get_line_count()>1 and tag().label.get_minimum_size().y<=tag().size.y,"a long reason wraps inside the tag: %s, %d lines"%[tag().size,tag().label.get_line_count()])
	game.hud.toast_time=0.0
