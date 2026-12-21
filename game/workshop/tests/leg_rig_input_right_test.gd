extends "res://tests/kit/rig_input_section.gd"
## Diagnostic: the right leg through the player's input (rig_input_section.gd),
## from the right_leg_build boundary (staged from scratch; explicit request
## only). After the supplied empty-pallet and right-foot trips, Next taps dock
## the right foot on pallet #2, the foot clamp tap pushes in (T05), Next and
## Back send the foot rig home; after the supplied fork and beam the dock page
## on the right lane (foot clamp back, right walkway stowed, TO BAY, the right
## tower's RISE) seats the leg, and the post-dock controls refuse or offer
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
	for stop in range(3):
		if not await tap(carrier,"advance","right foot dock: Next "+str(stop+1)):finish("LEG_RIG_INPUT_RIGHT");return
	expect(game.model.assemblies.right_foot.parent=="right_leg" and carrier.bolted_at_seat(),"three Next taps seat the right foot, pallet #2 bolted under it")
	if not supply_member("right_leg","right_shin"):finish("LEG_RIG_INPUT_RIGHT");return
	if not await tap(rail,"tailstock","right T05: foot clamp","Push in"):finish("LEG_RIG_INPUT_RIGHT");return
	if not await tap(carrier,"advance","right T05: Next withdraws"):finish("LEG_RIG_INPUT_RIGHT");return
	for stop in range(3):
		if not await tap(carrier,"return","right T05: Back "+str(stop+1)):finish("LEG_RIG_INPUT_RIGHT");return
	expect(carrier.clear_of_leg() and rail.tailstock_state()=="engaged","the foot rig is home; the fork holds pallet #2")
	await refused(rail,"tailstock","Finish the leg first.","right mid-build: the foot clamp")
	await refused(carrier,"advance","The pallet stays on the foot clamp.","right mid-build: foot rig Next")
	for task in ["right_fork","right_spar"]:
		if not supply_member("right_leg",task):finish("LEG_RIG_INPUT_RIGHT");return
	expect(game.model.milestone("right_leg","structural_ready"),"supplied: the right leg is built")
	# Right dock: the right lane is the build notch, so the table stays put.
	if not await tap(rail,"tailstock","right dock: foot clamp","Pull back"):finish("LEG_RIG_INPUT_RIGHT");return
	await refused(rail,"travel+","Stow the right walkway first.","right dock: TO BAY before stowing")
	if not await drag("gallery_r",-UP,0.0,"right dock: right walkway lever to STOW"):finish("LEG_RIG_INPUT_RIGHT");return
	if not await hold(rail,"travel+","travel_z","right dock: TO BAY","travel+"):finish("LEG_RIG_INPUT_RIGHT");return
	expect(stages.gantry_front("lower",true).is_empty(),"supplied: the lower gantry opens")
	await refused(rail,"rise+_left","Use the right tower.","right dock: the left tower")
	if not await hold(rail,"rise+_right","tilt_deg","right dock: tower RISE","rise+"):finish("LEG_RIG_INPUT_RIGHT");return
	expect(rail.supports_seated("right_leg") and game.model.assemblies.right_leg.parent=="pelvis","RISE seats the right leg in the hip")
	expect(stages.gantry_front("lower",false).is_empty(),"supplied: the lower gantry closes")
	await refused(rail,"clamps","Fit the hip retention and lock pins first.","right seated: RELEASE before retention")
	await refused(rail,"headstock","Bring a leg to the build station first.","right seated: the hip clamp")
	await refused(carrier,"advance","The pallet stays on the foot clamp.","right seated: foot rig Next")
	# Pallet #2 waits on the fork at HOLD; its tap would push in, never a dead end.
	if await approach(rail,"tailstock","right seated: the foot clamp"):
		var p: Dictionary=prompt()
		expect(p.key=="E" and p.verb=="Push in","the foot clamp offers its one stroke, got "+_said(p))
	finish("LEG_RIG_INPUT_RIGHT")
