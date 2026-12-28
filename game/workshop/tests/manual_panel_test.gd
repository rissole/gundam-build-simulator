extends "res://tests/kit/harness.gd"
const ManualObjectives = preload("res://scripts/manual_objectives.gd")
## Current step panel and manual view at the first robot stage.
func _initialize() -> void:call_deferred("run")

func key(code: Key) -> InputEventKey:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = true
	return event

func run() -> void:
	var game = await boot_workshop("foot")
	var panel = game.hud.step_panel
	expect(panel.step_number.text=="STEP 1 OF 18" and panel.page_title.text=="Outer rear rail" and panel.page_title.get_parent()==panel.step_number.get_parent(),"the step number sits beside the part name")
	expect(panel.goal_label.text=="Lay FA-100-A in the outer rear jaws.","The frame goal names the starting piece and the rig jaws")
	expect(not panel.objective_rows.visible and panel.objective_rows.get_child_count()==0 and not panel.goal_rule.visible,"a single instruction has no duplicate row or extra rule")
	var ahead: Dictionary = game.manual_progress.tracked().chapter.steps[10]
	expect(ahead.title=="Roll upright" and game.manual_progress.status("foot",8)=="done" and not true in panel.strip.shown.done,"on the bar, a cradle that already stands right is no step done")
	expect(panel.diagram.find_children("*","Label",true,false).is_empty(),"the HUD drawing has no repeated caption")
	for surface in [panel.manual,game.hud.target_panel]:
		expect(surface.get_theme_stylebox("panel").bg_color==Color("202d35"),"solid slate behind the panel and prompt")
	var marker = preload("res://scripts/manual_cue_marker.gd")
	var inset := Rect2(40,40,1520,644)
	var box := Rect2(1184,24,392,400)
	var tip: Vector2 = marker.clear_panel(Vector2(1560,362),inset,box)
	expect(tip.x==1560 and tip.y>=box.end.y+15 and tip.y<inset.end.y,"the amber arrow stays outside the panel")
	# Only the refusal banner is bigger, as the user picked it (2026-12-29).
	var off_theme := []
	for control in game.hud.find_children("*","Control",true,false):
		if not (control is Label or control is Button):continue
		var font: Font = control.get_theme_font("font")
		if font not in [preload("res://assets/fonts/B612-Regular.ttf"),preload("res://assets/fonts/B612-Bold.ttf")] or control.get_theme_font_size("font_size") not in ([32] if control==game.hud.refusal_tag.label else [12,15,20,26]):
			off_theme.append(control.get_path())
	expect(off_theme.is_empty(),"HUD, manual and pause controls share four sizes and both B612 weights: "+str(off_theme.slice(0,5)))
	# Every page: whatever number a row or caption has, the panel shows somewhere.
	var figures := RegEx.create_from_string("[A-Z]+-[A-Z0-9-]+|[0-9]+")
	var hidden := [];var cut := []
	for chapter in game.manual_progress.chapters():
		for i in chapter.steps.size():
			var step: Dictionary = chapter.steps[i].duplicate()
			step.index = i+1;step.count = chapter.steps.size()
			panel._fill_step_panel(step)
			var shown := ""
			for label in panel.manual.find_children("*","Label",true,false):shown += " "+label.text
			var wanted := ""
			var objectives: Array = step.definition.get("objectives",[]) if step.get("definition") is Dictionary else []
			if objectives.size()==1:wanted = ManualObjectives.text(game,str(step.owner),objectives[0])
			for view in panel.diagram_entries(str(step.owner),int(step.page))[1]:wanted += " "+str(view.title)
			var known := figures.search_all(shown).map(func(found):return found.get_string())
			for found in figures.search_all(wanted):
				if found.get_string() not in known:hidden.append("%s %d: %s"%[chapter.title,i+1,found.get_string()])
			if game.manual_progress.procedure(str(step.owner),int(step.page)).get("repeat",false):
				panel.manual.show();panel.manual.reset_size();await frames(2,false)
				if panel.step_number.get_global_rect().end.x>root.get_visible_rect().end.x:cut.append("%s %d"%[chapter.title,i+1])
	expect(hidden.is_empty(),"the step panel hides no part number or quantity: "+str(hidden.slice(0,6))+" of %d"%hidden.size())
	expect(cut.is_empty(),"STEP n OF m stays on the screen on pages with a procedure button: "+str(cut))
	var tracked: Dictionary = game.manual_progress.tracked()
	game.hud.browser.open_browser()
	var selected: Dictionary = game.hud.browser.selected_step()
	expect(game.hud.browser.visible and game.paused and str(selected.owner) == str(tracked.owner) and int(selected.page) == int(tracked.page),"manual opens paused on the tracked step")
	game.hud.handle_manual_browser_input(key(KEY_DOWN))
	var picked: Dictionary = game.hud.browser.selected_step()
	game.hud.handle_manual_browser_input(key(KEY_ENTER))
	var after: Dictionary = game.manual_progress.tracked()
	expect((str(after.owner) != str(tracked.owner) or int(after.page) != int(tracked.page)) and str(after.owner) == str(picked.owner) and int(after.page) == int(picked.page) and game.hud.page_title.text == str(after.title),"Enter tracks the newly selected step and the panel title follows")
	game.hud.handle_manual_browser_input(key(KEY_ESCAPE))
	expect(not game.hud.browser.visible and not game.paused,"Esc closes the manual and resumes the workshop")
	expect(game.hud.diagram.visible,"the current step diagram is always shown")
	game.hud.handle_manual_browser_input(key(KEY_M))
	expect(game.hud.browser.visible,"M opens the manual")
	game.hud.handle_manual_browser_input(key(KEY_M))
	expect(not game.hud.browser.visible and not game.paused,"M closes the manual again")
	var guidance_objective: Dictionary = game.manual_control_guidance.objective.duplicate(true)
	var guidance_tracked: Dictionary = game.manual_progress.tracked()
	var panel_shown: bool = game.hud.manual.visible
	game.handle_desktop_input(key(KEY_TAB))
	expect(game.hud.manual.visible != panel_shown,"Tab toggles the current step panel")
	expect(game.manual_progress.tracked()==guidance_tracked and game.manual_control_guidance.objective==guidance_objective,"Hiding the panel preserves manual tracking and its physical-control objective")
	game.manual_progress.unpin()
	game.manual_progress._data={"chapters":[{"id":"blocked","title":"Blocked","after":["unfinished"],"steps":[["pelvis",8]]}]}
	game.manual_progress.refresh();game.hud._refresh_step_panel()
	expect(game.hud.page_title.text == "Assembly work remains" and game.hud.goal_label.visible,"blocked tracking explains unfinished work instead of robot completion")
	var passed: bool = checks.all(func(check):return check.passed)
	print("MANUAL_PANEL ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)
