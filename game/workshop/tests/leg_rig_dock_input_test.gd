extends "res://tests/kit/rig_input_section.gd"
## The built left leg from the rig to the hip and the right leg's start, through
## the player's input: leg_rig_input_test's second half, whose notes on what is
## worked and what is supplied hold here. Mechanical evidence only.

## The hip page "Seat the leg" as the player reads it, pinned for the check:
## the step panel's rows and the manual view's numbered rows.
func seat_page_rows() -> Dictionary:
	var manual: Array=game.runtime.definition("pelvis").manual
	var index: int=-1
	for i in manual.size():
		if index<0 and str(manual[i].get("title",""))=="Seat the leg in the hip assembly":index=i
	game.manual_progress.pin("pelvis",index)
	game.manual_progress.refresh();game.hud._refresh_step_panel()
	var panel: Array=[]
	for row in game.hud.objective_rows.get_children():
		if row.has_meta("objective_text"):panel.append(str(row.get_meta("objective_text")))
	game.hud.browser.open_browser()
	var listed: Array=[]
	for row in game.hud.browser.detail_box.get_children():
		if row is PanelContainer:listed.append(row.get_child(0).get_child(0).text+" "+row.get_child(0).get_child(2).text)
	game.hud.browser.close_browser()
	var status: String=game.manual_progress.status("pelvis",index)
	game.manual_progress.unpin()
	return {"status":status,"panel":panel,"browser":listed}

func run() -> void:
	if not await begin("left_leg_dock"):finish("LEG_RIG_DOCK_INPUT");return
	var seat: float=float(carrier.last_phase)
	await supply(rail,{"gallery_l":"stow"})
	# Hip page "Seat the leg": foot clamp back, table to the left hip, left
	# walkway stowed, leg cart to the bay, lower gantry open, tower up. The
	# hip clamp is parked with no control: no row for it.
	var rows: Dictionary=seat_page_rows()
	expect(rows.panel.size()==8 and rows.panel[0]=="Foot clamp: pull it back" and not rows.panel.any(func(r):return str(r).begins_with("Hip clamp")),"the seat page starts at the foot clamp: "+str(rows.panel))
	expect(rows.browser.size()==8 and rows.browser[0]=="1. Foot clamp: pull it back","the manual view lists the same eight rows: "+str(rows.browser))
	if not await slide(rail,"clamp",float(rail.spec.tailstock.quill.hold)/float(rail.spec.tailstock.quill.engaged)-.1,"dock: foot clamp back to HOLD","Pull"):finish("LEG_RIG_DOCK_INPUT");return
	expect(rail.tail_latched and rail.tail_quill>=float(rail.spec.tailstock.quill.hold)-rail.EPS,"pulled back, the fork stops at HOLD with the pallet")
	await step_off()
	await supply(rail,{"tailstock":"hold"})
	if not await select(rail,"table",2,"dock: table lever to LEFT HIP"):finish("LEG_RIG_DOCK_INPUT");return
	expect(rail.table_goal==float(rail.spec.lanes.left),"the table drives to the left hip")
	await step_off()
	await supply(rail,{"index_x":float(rail.spec.lanes.left)})
	await refused(rail,"kit:clamp","Move the table to BUILD","dock: at the left hip, the foot clamp stays back")
	# The walkway rests at STOW (B7). Moved to LOW, it holds the leg cart and
	# its stow row comes back; the lever stows it again.
	expect(rail.gallery_l==0.0 and rail.gallery_r==0.0,"both walkways rest at STOW")
	if not await select(rail,"walkway_l",1,"dock: left walkway lever to LOW"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"gallery_l":"low"})
	await refused(rail,"kit:cart","Stow the left walkway","at the left hip, the walkway at LOW: the leg cart")
	if not await select(rail,"walkway_l",0,"dock: left walkway lever back to STOW"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"gallery_l":"stow"})
	if not await drive_cart(1,"dock: leg cart to the bay"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"travel_z":float(rail.spec.bay_z)})
	await refused(rail,"kit:tower_left","Open the lower gantry","at the bay: the tower with the lower gantry shut")
	# refused() also takes a reason kept back for the press; a rig that the step uses gives it at a glance.
	expect(game.targeting.hushed.is_empty() and game.hud.target_panel.visible and game.hud.target_label.text.contains("Open the lower gantry"),"looked at, it says so unasked: "+game.hud.target_label.text.replace("\n"," | "))
	expect(stages.gantry_front("lower",true).is_empty(),"supplied: the lower gantry opens")
	await refused(rail,"kit:tower_right","Use the left tower","at the bay: the right tower")
	if not await press_and_hold("tower_left","dock: tower up","Raise","tilt_deg"):finish("LEG_RIG_DOCK_INPUT");return
	if not await seat_by_rise("dock"):finish("LEG_RIG_DOCK_INPUT");return
	expect(game.model.assemblies.left_leg.parent=="pelvis","the tower seats the left leg in the hip")
	expect(stages.gantry_front("lower",false).is_empty(),"supplied: the lower gantry closes")
	await refused(rail,"kit:clamps_left","Hip pins first","seated: the clamps before retention")
	# Supplied hip work: cylinders, retention and both lock pins.
	stages._fill("pelvis")
	expect(stages._mount_cylinders("left").is_empty(),"supplied: the left cylinders")
	stages._fill("pelvis")
	var locks=game.equipment.get_equipment("captive_controls")
	for id in locks.specs:
		if id.begins_with("left_"):locks.request(id)
	stages.settle(game.equipment.get_equipment("workshop_access"))

	# Release page: left clamps down, tower down, leg cart back, table to BUILD,
	# then the right clamps lever up: it makes the right leg active and grabs.
	if not await clamps("clamps_left","release: left leg clamps","Open"):finish("LEG_RIG_DOCK_INPUT");return
	expect(rail.release==5 and not rail.engaged,"released, the hip carries the leg")
	if not await press_and_hold("tower_left","release: tower down","Lower","rise_m"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"rise_m":0.0,"tilt_deg":0.0})
	if not await drive_cart(-1,"release: leg cart to the table"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"travel_z":float(rail.spec.home_z)})
	if not await select(rail,"table",1,"release: table lever to BUILD"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"index_x":float(rail.spec.station_x)})
	expect(rail.at_home(),"the empty rig is home")
	if not await clamps("clamps_right","release: right leg clamps","Close"):finish("LEG_RIG_DOCK_INPUT");return
	expect(rail.active_assembly=="right_leg" and rail.lane=="right","the right clamps' grab makes the right leg active")
	expect(rail.release==0 and rail.hand()==1,"the right strongback grips")

	# Foot T06: foot clamp in; raise, drive and tip in low; raise to the pallet
	# and drive onto it; foot clamp open; tip upright, drive home, lower.
	await refused(carrier,"kit:up","Push the foot clamp in","recovery: up before the foot clamp")
	if not await slide(rail,"clamp",1.0,"recovery: foot clamp in","Push"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"tailstock":"engaged"})
	for step in [["lift",1,"path",1.0,"recovery: raise"],["drive",1,"path",2.0,"recovery: drive"],["turn",1,"path",seat,"recovery: tip"],
			["lift",1,"withdrawal",.5,"recovery: raise to the pallet"],["drive",1,"withdrawal",0.0,"recovery: drive onto the pallet"]]:
		if not await foot_rig(step[0],step[1],step[4],step[2]):finish("LEG_RIG_DOCK_INPUT");return
		await step_off()
		await supply(carrier,{step[2]:step[3]})
	expect(carrier.bolted_at_seat(),"the support bolts to the pallet at the seat")
	await refused(carrier,"kit:turn","Open the foot clamp","recovery: turn while the fork holds the pallet")
	if not await slide(rail,"clamp",0.0,"recovery: foot clamp open","Pull"):finish("LEG_RIG_DOCK_INPUT");return
	expect(not rail.tail_latched,"pulled open, the fork lets the pallet go to the foot rig")
	await step_off()
	await supply(rail,{"tailstock":"lowered"})
	if not await chain(rail,"lift","recovery: foot clamp lift up",KEY_W,1.0,"tail_carriage"):finish("LEG_RIG_DOCK_INPUT");return
	await step_off()
	await supply(rail,{"tailstock":"open"})
	for step in [["turn",2.0,"recovery: tip upright"],["drive",1.0,"recovery: drive home"],["lift",0.0,"recovery: lower to HANDOVER"]]:
		if not await foot_rig(step[0],-1,step[2],"path"):finish("LEG_RIG_DOCK_INPUT");return
		await step_off()
		await supply(carrier,{"path":step[1]})
	expect(carrier.at_handover() and carrier.holds_pallet() and rail.tailstock_state()=="open","the foot rig carries pallet #1 home")

	# The right leg's start: the empty right hand, pallet #1 on the foot rig.
	# The towers and the strongback-side walkway follow the new lane.
	expect(rail.action_error("kit:clamp")=="Dock the foot","right leg, empty: the foot clamp, parked high: "+rail.action_error("kit:clamp"))
	await refused(carrier,"kit:up","Put the pallet away","pallet #1 home: up",true)
	await refused(rail,"kit:tower_left","Open the leg clamps","right hand: the left tower")
	await refused(rail,"kit:tower_right","Open the leg clamps","right hand: the right tower at the table")
	await refused(rail,"kit:cart","Open the leg clamps","right hand, walkway resting at STOW: the leg cart with the empty clamps closed")
	finish("LEG_RIG_DOCK_INPUT")
