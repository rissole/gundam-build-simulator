extends "res://tests/kit/rig_input_section.gd"
## The left leg's rig work through the player's input (rig_input_section.gd),
## from the left_leg_build boundary: every leg rig and foot rig control is aimed
## from its stand; the fresh rig refuses while the foot rig carries the foot;
## the foot rig console's levers dock the foot (lift, drive, turn: each moves
## while held and stops when let go; the turn's arrival seats the foot); after
## the supplied shin the foot clamp tap pushes in (T05) and the levers back the
## foot rig off, lower it, turn it back, drive it home and lower it; mid-build
## refusals; after the supplied fork, beam and hip cylinders, the rear-work
## turnover cycle (a real walkway ride), the dock page (the hip clamp row hidden
## while the clamp is open), the release page and "Recover the sole pallet"
## (lift, drive, turn, lift, drive; open; turn, drive, lift), ending at the
## right leg's start. Each control must start its motion from the input; its
## end is supplied, apart from the turn that seats the foot and the stops whose
## arrival is checked. Mechanical evidence only.
const UP = Vector3(0,0,.4)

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
	for action in ["tailstock","headstock","lever","clamps","travel+","next_leg","lift+","roll+","rise+_left","gallery_l","gallery_r"]:
		await refused(rail,action,waiting,"fresh rig, foot on the foot rig: "+action,action=="travel+")
	await refused(rail,"rise+_right","Use the left tower.","fresh rig: the right tower")
	# The foot rig console at HANDOVER with the foot: one lever per mechanism.
	await refused(carrier,"kit:drive","Lift the foot to travel height first.","foot rig at dispatch: drive")
	await refused(carrier,"kit:turn","Drive to the leg rig first.","foot rig at dispatch: turn")
	await lever_refused(carrier,"lift","foot rig at dispatch: lift down",-1.0,"The sole support carries the foot.")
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
	await refused(rail,"headstock","Fit the upper-leg beam first.","shin bolted: the hip clamp")
	if not await tap(rail,"tailstock","T05: foot clamp","Push in",true,{"tailstock":"engaged"}):finish("LEG_RIG_INPUT");return
	await refused(carrier,"kit:lift","Back off the pallet first.","T05: lift before backing off")
	# Back off the pallet (drive), lower under the clamp (lift), turn back,
	# drive home and lower at dispatch.
	if not await lever(carrier,"drive","T05: back off",-1.0,"withdrawal"):finish("LEG_RIG_INPUT");return
	expect(not carrier.bolted_at_seat() and game.model.assemblies.foot.parent=="left_leg","backing off draws the bolts; the foot stays on the leg")
	await step_off()
	await supply(carrier,{"withdrawal":.5})
	await refused(rail,"tailstock","Finish the leg first.","T05: the foot clamp holds the leg until it is built")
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
	await refused(rail,"tailstock","Finish the leg first.","mid-build: the foot clamp")
	await refused(rail,"lever","Finish the leg first.","mid-build: the table lever")
	await refused(rail,"clamps","Close the hip clamp first.","mid-build: LEG CLAMPS names only the open hip clamp")
	await refused(rail,"lift+","Close the hip clamp first.","mid-build: RAISE")

	# Supplied: the knee fork, the upper-leg beam and the left hip cylinders.
	for task in ["fork","spar"]:
		if not supply_member("left_leg",task):finish("LEG_RIG_INPUT");return
	var cylinders: String=stages.complete("hip_cylinders_a")
	expect(cylinders.is_empty() and game.model.milestone("left_leg","structural_ready"),"supplied: the leg is built and the left cylinders made: "+cylinders)

	# Rear work: hip clamp on, RELEASE, RAISE, ROLL 180, a walkway HIGH and back.
	await refused(rail,"lift+","Close the hip clamp first.","built leg: RAISE before the hip clamp")
	if not await tap(rail,"headstock","rear work: hip clamp","Close",true,{"headstock":"gripping"}):finish("LEG_RIG_INPUT");return
	await refused(rail,"lift+","RELEASE the clamps first.","hip clamp closed: RAISE before RELEASE")
	if not await tap(rail,"clamps","rear work: LEG CLAMPS release","",true,{"clamps":1.0}):finish("LEG_RIG_INPUT");return
	await refused(rail,"tailstock","GRAB the leg first.","clamps released: the foot clamp")
	await refused(rail,"headstock","GRAB the leg first.","clamps released: the hip clamp")
	if not await hold(rail,"lift+","roll_height_m","rear work: RAISE",{"roll_height_m":rail._lift_max()}):finish("LEG_RIG_INPUT");return
	await drag_refused("gallery_l",UP,"HIGH only with the leg rolled to 180 and raised.","raised, not rolled: walkway lever to HIGH")
	if not await hold(rail,"roll+","roll_deg","rear work: ROLL 180",{"roll_deg":180.0}):finish("LEG_RIG_INPUT");return
	if not await drag("gallery_l",UP,2.0,"rear work: left walkway lever to HIGH",true):finish("LEG_RIG_INPUT");return
	await refused(rail,"roll-","Lower the walkways from HIGH first.","a walkway HIGH: ROLL 0")
	if not await drag("gallery_l",-UP,1.0,"rear work: left walkway lever back to LOW"):finish("LEG_RIG_INPUT");return
	if not await hold(rail,"roll-","roll_deg","rear work: ROLL 0",{"roll_deg":0.0}):finish("LEG_RIG_INPUT");return
	if not await hold(rail,"lift-","roll_height_m","rear work: LOWER",{"roll_height_m":0.0}):finish("LEG_RIG_INPUT");return
	if not await tap(rail,"clamps","rear work: LEG CLAMPS grab","",true,{"clamps":0.0}):finish("LEG_RIG_INPUT");return
	await refused(rail,"lever","Open the hip clamp and pull back the foot clamp first.","clamps closed: the lever waits for the heads")

	# Hip page "Seat the leg": hip clamp open, foot clamp back, lever to the
	# left hip, left walkway stowed, TO BAY, lower gantry open, RISE. Its hip
	# clamp row shows while the clamp is closed and hides once it is open.
	var closed_rows: Dictionary=seat_page_rows()
	expect(closed_rows.panel.size()==8 and closed_rows.panel[0]=="Hip clamp: open it" and closed_rows.browser.size()==8 and closed_rows.browser[0]=="1. Hip clamp: open it","hip clamp closed: the panel and the manual list its row first: "+str(closed_rows))
	if not await tap(rail,"headstock","dock: hip clamp","Open",true,{"headstock":"parked"}):finish("LEG_RIG_INPUT");return
	var open_rows: Dictionary=seat_page_rows()
	expect(open_rows.status=="in_progress" and open_rows.panel.size()==7 and open_rows.panel[0]=="Foot clamp: pull it back" and not open_rows.panel.has("Hip clamp: open it"),"hip clamp open: the step panel drops its row: "+str(open_rows.panel)+" ("+open_rows.status+")")
	expect(open_rows.browser.size()==7 and open_rows.browser[0]=="1. Foot clamp: pull it back","the manual view drops it too and numbers from 1: "+str(open_rows.browser))
	if not await tap(rail,"tailstock","dock: foot clamp","Pull back",true,{"tailstock":"hold"}):finish("LEG_RIG_INPUT");return
	if not await drag("lever",Vector3(-.45,0,0),float(rail.spec.lanes.left),"dock: lever to LEFT HIP"):finish("LEG_RIG_INPUT");return
	await refused(rail,"tailstock","Return the leg to the build station first.","dock: lever to LEFT HIP, the foot clamp stays back")
	await refused(rail,"travel+","Stow the left walkway first.","at the left hip: TO BAY before stowing")
	if not await drag("gallery_l",-UP,0.0,"dock: left walkway lever to STOW"):finish("LEG_RIG_INPUT");return
	if not await hold(rail,"travel+","travel_z","dock: TO BAY",{"travel_z":float(rail.spec.bay_z)}):finish("LEG_RIG_INPUT");return
	await refused(rail,"rise+_left","Open the lower gantry first.","at the bay: RISE with the lower gantry shut")
	expect(stages.gantry_front("lower",true).is_empty(),"supplied: the lower gantry opens")
	await refused(rail,"rise+_right","Use the left tower.","at the bay: the right tower")
	if not await hold(rail,"rise+_left","tilt_deg","dock: tower RISE"):finish("LEG_RIG_INPUT");return
	if not await seat_by_rise("dock"):finish("LEG_RIG_INPUT");return
	expect(game.model.assemblies.left_leg.parent=="pelvis","RISE seats the left leg in the hip")
	expect(stages.gantry_front("lower",false).is_empty(),"supplied: the lower gantry closes")
	await refused(rail,"clamps","Fit the hip retention and lock pins first.","seated: RELEASE before retention")
	# Supplied hip work: cylinders, retention and both lock pins.
	stages._fill("pelvis")
	expect(stages._mount_cylinders("left").is_empty(),"supplied: the left cylinders")
	stages._fill("pelvis")
	var locks=game.equipment.get_equipment("captive_controls")
	for id in locks.specs:
		if id.begins_with("left_"):locks.request(id)
	stages.settle(game.equipment.get_equipment("workshop_access"))

	# Release page: LEG CLAMPS, LOWER, TO TABLE, lever to build, NEXT LEG, GRAB.
	if not await tap(rail,"clamps","release: LEG CLAMPS","",true,{"clamps":1.0,"engaged":false}):finish("LEG_RIG_INPUT");return
	if not await hold(rail,"rise-_left","rise_m","release: tower LOWER",{"rise_m":0.0,"tilt_deg":0.0}):finish("LEG_RIG_INPUT");return
	if not await hold(rail,"travel-","travel_z","release: TO TABLE",{"travel_z":float(rail.spec.home_z)}):finish("LEG_RIG_INPUT");return
	if not await drag("lever",Vector3(.37,0,0),float(rail.spec.station_x),"release: lever to BUILD"):finish("LEG_RIG_INPUT");return
	expect(rail.at_home(),"the empty rig is home")
	if not await tap(rail,"next_leg","release: NEXT LEG","",false):finish("LEG_RIG_INPUT");return
	expect(rail.active_assembly=="right_leg","NEXT LEG brings the right leg's hand")
	if not await tap(rail,"clamps","release: LEG CLAMPS grab","",true,{"clamps":0.0}):finish("LEG_RIG_INPUT");return
	expect(rail.release==0 and rail.hand()==1,"GRAB deploys the right strongback")

	# Foot T06: foot clamp in; lift, drive and turn in low; lift up to the
	# pallet and drive onto it; foot clamp open; turn back, drive home, lift down.
	await refused(carrier,"kit:lift","Push the foot clamp in first.","recovery: lift before the foot clamp")
	if not await tap(rail,"tailstock","recovery: foot clamp","Push in",true,{"tailstock":"engaged"}):finish("LEG_RIG_INPUT");return
	for step in [["lift",1.0,"path",1.0,"recovery: lift"],["drive",1.0,"path",2.0,"recovery: drive"],["turn",1.0,"path",seat,"recovery: turn"],
			["lift",1.0,"withdrawal",.5,"recovery: lift up to the pallet"],["drive",1.0,"withdrawal",0.0,"recovery: drive onto the pallet"]]:
		if not await lever(carrier,step[0],step[4],step[1],step[2]):finish("LEG_RIG_INPUT");return
		await step_off()
		await supply(carrier,{step[2]:step[3]})
	expect(carrier.bolted_at_seat(),"the support bolts to the pallet at the seat")
	await refused(carrier,"kit:turn","Open the foot clamp first.","recovery: turn while the fork holds the pallet")
	if not await tap(rail,"tailstock","recovery: foot clamp","Open",true,{"tailstock":"open"}):finish("LEG_RIG_INPUT");return
	for step in [["turn",2.0,"recovery: turn back"],["drive",1.0,"recovery: drive home"],["lift",0.0,"recovery: lift down to HANDOVER"]]:
		if not await lever(carrier,step[0],step[2],-1.0,"path"):finish("LEG_RIG_INPUT");return
		await step_off()
		await supply(carrier,{"path":step[1]})
	expect(carrier.at_handover() and carrier.holds_pallet() and rail.tailstock_state()=="open","the foot rig carries pallet #1 home")

	# The right leg's start: the empty right hand, pallet #1 on the foot rig.
	# The towers and the strongback-side walkway follow the new lane.
	await refused(rail,"tailstock","Dock the foot first.","right leg, empty: the foot clamp")
	await refused(rail,"headstock","Fit the upper-leg beam first.","right leg, empty: the hip clamp")
	await lever_refused(carrier,"lift","pallet #1 home: lift",1.0,"Crane the prepared foot onto the foot rig first.")
	await refused(rail,"rise+_left","Use the right tower.","right hand: the left tower")
	await refused(rail,"rise+_right","Drive the leg cart to the bay first.","right hand: the right tower at the table")
	await refused(rail,"travel+","Stow the right walkway first.","right hand: TO BAY before stowing")
	if not await drag("gallery_r",-UP,0.0,"right hand: right walkway lever to STOW"):finish("LEG_RIG_INPUT");return
	await refused(rail,"travel+","RELEASE the empty clamps first.","right hand, stowed: TO BAY with the empty clamps closed")
	finish("LEG_RIG_INPUT")
