extends "res://tests/kit/rig_input_section.gd"
## Diagnostic: the right leg through the player's input (rig_input_section.gd),
## from the right_leg_build boundary (staged from scratch; explicit request
## only). After the supplied empty-pallet and right-foot trips, the foot rig's
## controls dock the right foot on pallet #2 (raise, drive, tip), the foot
## clamp tap pushes in (T05), and they back the foot rig off, lower it and send
## it home; after the supplied fork and beam the dock page
## on the right lane (foot clamp back, right walkway stowed, the leg cart ridden
## to the bay, the right tower's button) seats the leg, and the post-dock controls refuse or offer
## their one stroke. The routine leg_rig_input tests cover the left leg and the
## right lane's empty start. Mechanical evidence only.
const UP = Vector3(0,0,.4)

func trip(task: String) -> bool:
	var error: String=stages._transfer(task)
	if error.is_empty():error=stages._park()
	expect(error.is_empty(),"supplied crane trip "+task+": "+error)
	return error.is_empty()

func run() -> void:
	if not await begin("right_leg_build"):finish("LEG_RIG_INPUT_RIGHT");return
	expect(rail.active_assembly=="right_leg" and rail.hand()==1 and rail.tailstock_state()=="open","the empty right hand waits at the station; the foot clamp is open")
	for task in ["empty_pallet","right_foot"]:
		if not trip(task):finish("LEG_RIG_INPUT_RIGHT");return
	var seat: float=float(carrier.last_phase)
	for step in [["lift",1.0,"right foot dock: raise"],["drive",2.0,"right foot dock: drive"],["turn",seat-.1,"right foot dock: tip"]]:
		if not await foot_rig(step[0],1,step[2],"path"):finish("LEG_RIG_INPUT_RIGHT");return
		await step_off()
		await supply(carrier,{"path":step[1]})
	if await take(carrier,"turn","right foot dock: tip, last stretch","Tip"):
		await pull(12.0,8,60)
		await let_go();await frames(4)
	expect(game.model.assemblies.right_foot.parent=="right_leg" and carrier.bolted_at_seat(),"arriving turned seats the right foot, pallet #2 bolted under it")
	if not supply_member("right_leg","right_shin"):finish("LEG_RIG_INPUT_RIGHT");return
	if not await tap(rail,"tailstock","right T05: foot clamp","Push in"):finish("LEG_RIG_INPUT_RIGHT");return
	for step in [["drive","withdrawal",.5,"right T05: back off"],["lift","withdrawal",1.0,"right T05: lower"],["turn","path",2.0,"right T05: tip upright"],
			["drive","path",1.0,"right T05: drive home"],["lift","path",0.0,"right T05: lower at dispatch"]]:
		if not await foot_rig(step[0],-1,step[3],step[1]):finish("LEG_RIG_INPUT_RIGHT");return
		await step_off()
		await supply(carrier,{step[1]:step[2]})
	expect(carrier.clear_of_leg() and rail.tailstock_state()=="engaged","the foot rig is home; the fork holds pallet #2")
	# The page's last row: the Clamp beams lever lays the empty beams back down
	# (clamp_beams_test runs the whole 8 s stroke by input).
	var jig=game.equipment.get_equipment("foot_jig")
	if not await lever(jig,"beams","right T05: lower the clamp beams",-1.0,"beams_deg"):finish("LEG_RIG_INPUT_RIGHT");return
	await step_off()
	await supply(jig,{"beams_deg":0.0})
	expect(jig.beams_stop()=="down","the clamp beams lie down again")
	await refused(rail,"tailstock","Finish the leg first.","right mid-build: the foot clamp")
	await refused(carrier,"kit:up","Leave the pallet on the foot clamp.","right mid-build: foot rig lift")
	for task in ["right_fork","right_spar"]:
		if not supply_member("right_leg",task):finish("LEG_RIG_INPUT_RIGHT");return
	expect(game.model.milestone("right_leg","structural_ready"),"supplied: the right leg is built")
	# Right dock: the right lane is the build notch, so the table stays put.
	if not await tap(rail,"tailstock","right dock: foot clamp","Pull back"):finish("LEG_RIG_INPUT_RIGHT");return
	await refused(rail,"kit:cart","Stow the right walkway first.","right dock: the leg cart before stowing")
	if not await drag("gallery_r",-UP,0.0,"right dock: right walkway lever to STOW"):finish("LEG_RIG_INPUT_RIGHT");return
	if not await ride(1,"right dock: leg cart to the bay"):finish("LEG_RIG_INPUT_RIGHT");return
	await step_off()
	await supply(rail,{"travel_z":float(rail.spec.bay_z)})
	expect(stages.gantry_front("lower",true).is_empty(),"supplied: the lower gantry opens")
	await refused(rail,"kit:tower_left","Use the right tower.","right dock: the left tower")
	if not await press_and_hold("tower_right","right dock: tower up","Raise","tilt_deg"):finish("LEG_RIG_INPUT_RIGHT");return
	if not await seat_by_rise("right dock"):finish("LEG_RIG_INPUT_RIGHT");return
	expect(rail.supports_seated("right_leg") and game.model.assemblies.right_leg.parent=="pelvis","the tower seats the right leg in the hip")
	expect(stages.gantry_front("lower",false).is_empty(),"supplied: the lower gantry closes")
	await refused(rail,"clamps","Fit the hip retention and lock pins first.","right seated: RELEASE before retention")
	await refused(rail,"headstock","Bring a leg to the build station first.","right seated: the hip clamp")
	await refused(carrier,"kit:up","Leave the pallet on the foot clamp.","right seated: foot rig lift")
	# Pallet #2 waits on the fork at HOLD; its tap would push in, never a dead end.
	if await approach(rail,"tailstock","right seated: the foot clamp"):
		var p: Dictionary=prompt()
		expect(p.key=="E" and p.verb=="Push in","the foot clamp offers its one stroke, got "+_said(p))
	finish("LEG_RIG_INPUT_RIGHT")
