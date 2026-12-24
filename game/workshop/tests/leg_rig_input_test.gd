extends "res://tests/kit/rig_input_section.gd"
## The left leg's rig work through the player's input (rig_input_section.gd),
## from the left_leg_build boundary. Every leg rig handle (rig redesign leg.md)
## and foot rig lever is aimed from its stand and worked by hand: the fresh rig
## refuses while the foot rig carries the foot; the foot rig console's levers
## dock the foot (lift, drive, turn: each moves while held and stops when let
## go; the turn's arrival seats the foot); after the supplied shin the foot
## clamp lift's chain lowers the carriage and the fork's handle pushes onto the
## pallet (T05), then the levers back the foot rig off and send it home;
## mid-build refusals; after the supplied fork, beam and hip cylinders, the
## dock page (fork handle back, table selector, walkway selector, leg cart
## lever, tower lever), the release page (left clamps lever, tower, cart, table,
## then the right clamps lever, whose grab makes the right leg active) and
## "Recover the sole pallet" (fork in; lift, drive, turn, lift, drive; fork
## open; lift raised; turn, drive, lift), ending at the right leg's start.
## Each control must start its motion from the input; its end is supplied,
## apart from the turn that seats the foot and the stops whose
## arrival is checked. Mechanical evidence only.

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
	if not await begin("left_leg_build"):finish("LEG_RIG_INPUT");return
	var waiting: String="Seat the foot on the leg rig first."
	for id in ["lift","table","clamps_left","cart","tower_left","walkway_l","walkway_r"]:
		await refused(rail,"kit:"+id,waiting,"fresh rig, foot on the foot rig: "+id,id=="cart")
	# The fork's handle rides the carriage parked 3.25 m up: out of reach, so
	# its machine's refusal is read here.
	expect(rail.action_error("kit:clamp")==waiting,"fresh rig: the foot clamp refuses with \""+waiting+"\", got "+rail.action_error("kit:clamp"))
	await refused(rail,"kit:tower_right","Use the left tower.","fresh rig: the right tower")
	await refused(rail,"kit:clamps_right","Use the left leg clamps.","fresh rig: the right leg clamps")
	# The foot rig console at HANDOVER with the foot: one lever per mechanism.
	await refused(carrier,"kit:drive","Lift the foot to travel height first.","foot rig at dispatch: drive")
	await refused(carrier,"kit:turn","Drive to the leg rig first.","foot rig at dispatch: turn")
	await lever_refused(carrier,"lift","foot rig at dispatch: lift down",-1.0,"Move the foot rig lift up.")
	var seat: float=float(carrier.last_phase)
	# At frame-rate ticks and any throw, the lift lands exactly on TRAVEL and
	# on HANDOVER, kicks back there, and never rolls on into the pit.
	for f in [.4,1.0]:
		await step_off()
		await supply(carrier,{"path":.985})
		if await take(carrier,"lift","lift to TRAVEL, throw %.1f"%f,"Move"):
			await throw(carrier,"lift",f,200)
			expect(carrier.path==1.0 and carrier.kit.grab.get("spent",false),"throw %.1f: the lift lands exactly on TRAVEL and kicks back (path %.9f)"%[f,carrier.path])
			await let_go();await frames(20)
		await step_off()
		await supply(carrier,{"path":.015})
		if await take(carrier,"lift","lift to HANDOVER, throw %.1f"%f,"Move"):
			await throw(carrier,"lift",-f,200)
			expect(carrier.path==0.0 and carrier.park==0.0 and carrier.kit.grab.get("spent",false),"throw %.1f: the lift lands exactly on HANDOVER, not into the pit (path %.9f, park %.3f)"%[f,carrier.path,carrier.park])
			await let_go();await frames(20)

	# Leg pages 2-3: lift to TRAVEL, drive to the leg rig, turn to seat. Each
	# lever moves its mechanism while held; the ends are supplied, but the turn
	# itself arrives and seats the foot.
	if not await lever(carrier,"lift","foot dock: lift",1.0,"path"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(carrier,{"path":1.0})
	if not await lever(carrier,"drive","foot dock: drive",1.0,"path"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(carrier,{"path":2.0})
	if not await lever(carrier,"turn","foot dock: turn",1.0,"path"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(carrier,{"path":seat-.02})
	if await take(carrier,"turn","foot dock: turn, last stretch","Move"):
		await throw(carrier,"turn",1.0,40)
		expect(game.model.assemblies.foot.parent=="left_leg" and carrier.path==seat and carrier.kit.grab.get("spent",false),"arriving turned seats the foot on the left leg; the lever kicks back")
		await let_go();await frames(4)
	expect(carrier.bolted_at_seat(),"the support stays bolted to the pallet at the seat")
	await refused(carrier,"kit:drive","Bolt the shin flange first.","foot docked: drive waits for the shin")

	# Leg S03 / foot T05 after the supplied shin and ankle braces.
	if not supply_member("left_leg","shin"):finish("LEG_RIG_INPUT");return
	await refused(carrier,"kit:drive","Push the foot clamp in first.","shin bolted: drive waits for the foot clamp",true)
	expect(rail.action_error("kit:clamp")=="Lower the foot clamp lift first.","shin bolted: the fork, parked high, waits for the carriage: "+rail.action_error("kit:clamp"))
	if not await chain(rail,"lift","T05: foot clamp lift down",KEY_S,-1.0,"tail_carriage"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"tailstock":"lowered"})
	if not await slide(rail,"clamp",1.0,"T05: foot clamp in","Push"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"tailstock":"engaged"})
	await refused(rail,"kit:lift","Open the foot clamp first.","T05: the carriage stays down while the fork holds the pallet")
	await refused(carrier,"kit:lift","Back off the pallet first.","T05: lift before backing off")
	# Back off the pallet (drive), lower under the clamp (lift), turn back,
	# drive home and lower at dispatch.
	if not await lever(carrier,"drive","T05: back off",-1.0,"withdrawal"):finish("LEG_RIG_INPUT");return
	expect(not carrier.bolted_at_seat() and game.model.assemblies.foot.parent=="left_leg","backing off draws the bolts; the foot stays on the leg")
	await step_off()
	await supply(carrier,{"withdrawal":.5})
	await refused(rail,"kit:clamp","Finish the leg first.","T05: the foot clamp holds the leg until it is built")
	await refused(carrier,"kit:turn","Lower the foot rig first.","T05: turn before lowering")
	if not await lever(carrier,"lift","T05: lower",-1.0,"withdrawal"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(carrier,{"withdrawal":1.0})
	for step in [["turn",2.0,"T05: turn back"],["drive",1.0,"T05: drive home"],["lift",0.0,"T05: lower at dispatch"]]:
		if not await lever(carrier,step[0],step[2],-1.0,"path"):finish("LEG_RIG_INPUT");return
		await step_off()
		await supply(carrier,{"path":step[1]})
	expect(carrier.path==0.0 and carrier.withdrawal==1.0 and carrier.clear_of_leg() and rail.tail_latched and game.model.assemblies.foot.parent=="left_leg","the foot rig is home low; the fork keeps the pallet, the foot stays on the leg")
	await refused(carrier,"kit:drive","Lift the foot to travel height first.","foot rig home: drive")

	# Mid-build: the rig's controls name what is really missing.
	await refused(rail,"kit:clamp","Finish the leg first.","mid-build: the foot clamp")
	await refused(rail,"kit:table","Finish the leg first.","mid-build: the table lever")
	await refused(rail,"kit:clamps_left","Dock the leg in the hip first.","mid-build: the left leg clamps release only at the hip")

	# Supplied: the knee fork, the upper-leg beam and the left hip cylinders.
	for task in ["fork","spar"]:
		if not supply_member("left_leg",task):finish("LEG_RIG_INPUT");return
	var cylinders: String=stages.complete("hip_cylinders_a")
	expect(cylinders.is_empty() and game.model.milestone("left_leg","structural_ready"),"supplied: the leg is built and the left cylinders made: "+cylinders)

	# Hip page "Seat the leg": foot clamp back, table to the left hip, left
	# walkway stowed, leg cart to the bay, lower gantry open, tower up. The
	# hip clamp is parked with no control: no row for it.
	var rows: Dictionary=seat_page_rows()
	expect(rows.panel.size()==7 and rows.panel[0]=="Foot clamp: pull it back" and not rows.panel.any(func(r):return str(r).begins_with("Hip clamp")),"the seat page starts at the foot clamp: "+str(rows.panel))
	expect(rows.browser.size()==7 and rows.browser[0]=="1. Foot clamp: pull it back","the manual view lists the same seven rows: "+str(rows.browser))
	if not await slide(rail,"clamp",float(rail.spec.tailstock.quill.hold)/float(rail.spec.tailstock.quill.engaged)-.1,"dock: foot clamp back to HOLD","Pull"):finish("LEG_RIG_INPUT");return
	expect(rail.tail_latched and rail.tail_quill>=float(rail.spec.tailstock.quill.hold)-rail.EPS,"pulled back, the fork stops at HOLD with the pallet")
	await step_off()
	await supply(rail,{"tailstock":"hold"})
	if not await select(rail,"table",2,"dock: table lever to LEFT HIP"):finish("LEG_RIG_INPUT");return
	expect(rail.table_goal==float(rail.spec.lanes.left),"the table drives to the left hip")
	await step_off()
	await supply(rail,{"index_x":float(rail.spec.lanes.left)})
	await refused(rail,"kit:clamp","Return the leg to the build station first.","dock: at the left hip, the foot clamp stays back")
	# The walkway rests at STOW (B7). Moved to LOW, it holds the leg cart and
	# its stow row comes back; the lever stows it again.
	expect(rail.gallery_l==0.0 and rail.gallery_r==0.0,"both walkways rest at STOW")
	if not await select(rail,"walkway_l",1,"dock: left walkway lever to LOW"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"gallery_l":"low"})
	await refused(rail,"kit:cart","Stow the left walkway first.","at the left hip, the walkway at LOW: the leg cart")
	if not await select(rail,"walkway_l",0,"dock: left walkway lever back to STOW"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"gallery_l":"stow"})
	if not await lever(rail,"cart","dock: leg cart to the bay",1.0,"travel_z"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"travel_z":float(rail.spec.bay_z)})
	await refused(rail,"kit:tower_left","Open the lower gantry first.","at the bay: the tower with the lower gantry shut")
	expect(stages.gantry_front("lower",true).is_empty(),"supplied: the lower gantry opens")
	await refused(rail,"kit:tower_right","Use the left tower.","at the bay: the right tower")
	if not await lever(rail,"tower_left","dock: tower up",1.0,"tilt_deg"):finish("LEG_RIG_INPUT");return
	if not await seat_by_rise("dock"):finish("LEG_RIG_INPUT");return
	expect(game.model.assemblies.left_leg.parent=="pelvis","the tower seats the left leg in the hip")
	expect(stages.gantry_front("lower",false).is_empty(),"supplied: the lower gantry closes")
	await refused(rail,"kit:clamps_left","Fit the hip retention and lock pins first.","seated: the clamps before retention")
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
	if not await lever(rail,"clamps_left","release: left leg clamps down",-1.0,"release"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"clamps":1.0,"engaged":false})
	if not await lever(rail,"tower_left","release: tower down",-1.0,"rise_m"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"rise_m":0.0,"tilt_deg":0.0})
	if not await lever(rail,"cart","release: leg cart to the table",-1.0,"travel_z"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"travel_z":float(rail.spec.home_z)})
	if not await select(rail,"table",1,"release: table lever to BUILD"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"index_x":float(rail.spec.station_x)})
	expect(rail.at_home(),"the empty rig is home")
	if not await lever(rail,"clamps_right","release: right leg clamps up",1.0,"release"):finish("LEG_RIG_INPUT");return
	expect(rail.active_assembly=="right_leg" and rail.lane=="right","the right clamps' grab makes the right leg active")
	await step_off()
	await supply(rail,{"clamps":0.0})
	expect(rail.release==0 and rail.hand()==1,"the right strongback grips")

	# Foot T06: foot clamp in; lift, drive and turn in low; lift up to the
	# pallet and drive onto it; foot clamp open; turn back, drive home, lift down.
	await refused(carrier,"kit:lift","Push the foot clamp in first.","recovery: lift before the foot clamp")
	if not await slide(rail,"clamp",1.0,"recovery: foot clamp in","Push"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"tailstock":"engaged"})
	for step in [["lift",1.0,"path",1.0,"recovery: lift"],["drive",1.0,"path",2.0,"recovery: drive"],["turn",1.0,"path",seat,"recovery: turn"],
			["lift",1.0,"withdrawal",.5,"recovery: lift up to the pallet"],["drive",1.0,"withdrawal",0.0,"recovery: drive onto the pallet"]]:
		if not await lever(carrier,step[0],step[4],step[1],step[2]):finish("LEG_RIG_INPUT");return
		await step_off()
		await supply(carrier,{step[2]:step[3]})
	expect(carrier.bolted_at_seat(),"the support bolts to the pallet at the seat")
	await refused(carrier,"kit:turn","Open the foot clamp first.","recovery: turn while the fork holds the pallet")
	if not await slide(rail,"clamp",0.0,"recovery: foot clamp open","Pull"):finish("LEG_RIG_INPUT");return
	expect(not rail.tail_latched,"pulled open, the fork lets the pallet go to the foot rig")
	await step_off()
	await supply(rail,{"tailstock":"lowered"})
	if not await chain(rail,"lift","recovery: foot clamp lift up",KEY_W,1.0,"tail_carriage"):finish("LEG_RIG_INPUT");return
	await step_off()
	await supply(rail,{"tailstock":"open"})
	for step in [["turn",2.0,"recovery: turn back"],["drive",1.0,"recovery: drive home"],["lift",0.0,"recovery: lift down to HANDOVER"]]:
		if not await lever(carrier,step[0],step[2],-1.0,"path"):finish("LEG_RIG_INPUT");return
		await step_off()
		await supply(carrier,{"path":step[1]})
	expect(carrier.at_handover() and carrier.holds_pallet() and rail.tailstock_state()=="open","the foot rig carries pallet #1 home")

	# The right leg's start: the empty right hand, pallet #1 on the foot rig.
	# The towers and the strongback-side walkway follow the new lane.
	expect(rail.action_error("kit:clamp")=="Dock the foot first.","right leg, empty: the foot clamp, parked high: "+rail.action_error("kit:clamp"))
	await lever_refused(carrier,"lift","pallet #1 home: lift",1.0,"Crane the prepared foot onto the foot rig first.")
	await refused(rail,"kit:tower_left","Use the right tower.","right hand: the left tower")
	await refused(rail,"kit:tower_right","Drive the leg cart to the bay first.","right hand: the right tower at the table")
	await refused(rail,"kit:cart","Release the empty leg clamps first.","right hand, walkway resting at STOW: the leg cart with the empty clamps closed")
	finish("LEG_RIG_INPUT")
