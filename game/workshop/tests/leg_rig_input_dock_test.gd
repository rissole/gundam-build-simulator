extends "res://tests/kit/rig_input_section.gd"
## The built left leg through the player's input (rig_input_section.gd), from
## the left_leg_dock boundary: the rear-work turnover cycle ("Structural leg
## ready"), the dock page (hip clamp, foot clamp, table lever, walkway lever,
## TO BAY, tower RISE), the release page (LEG CLAMPS, LOWER, TO TABLE, lever,
## NEXT LEG, GRAB) and "Recover the sole pallet" (foot clamp in, foot rig Next
## until it bolts on, foot clamp open, Back home), ending where the right leg
## starts, with the towers and walkway refusals of the right lane. Gantry
## fronts, hip cylinders, retention and lock pins are supplied. Mechanical
## evidence only.
const UP = Vector3(0,0,.4)

func run() -> void:
	if not await begin("left_leg_dock"):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.at_home() and rail.tailstock_state()=="engaged" and game.model.milestone("left_leg","structural_ready"),"the built left leg lies at the station on the foot clamp")
	# Rear work: hip clamp on, RELEASE, RAISE, ROLL 180, walkways HIGH and back.
	await refused(rail,"lift+","Close the hip and foot clamps first.","built leg: RAISE before the hip clamp")
	if not await tap(rail,"headstock","rear work: hip clamp","Close"):finish("LEG_RIG_INPUT_DOCK");return
	await refused(rail,"lift+","RELEASE the clamps first.","hip clamp closed: RAISE before RELEASE")
	if not await tap(rail,"clamps","rear work: LEG CLAMPS release","",true,{"clamps":1.0}):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.release==5 and rail._heads_gripping(),"the struts fold; the heads hold the leg")
	await refused(rail,"tailstock","GRAB the leg first.","clamps released: the foot clamp")
	await refused(rail,"headstock","GRAB the leg first.","clamps released: the hip clamp")
	if not await hold(rail,"lift+","roll_height_m","rear work: RAISE",{"roll_height_m":rail._lift_max()}):finish("LEG_RIG_INPUT_DOCK");return
	await drag_refused("gallery_l",UP,"HIGH only with the leg rolled to 180 and raised.","raised, not rolled: walkway lever to HIGH")
	if not await hold(rail,"roll+","roll_deg","rear work: ROLL 180"):finish("LEG_RIG_INPUT_DOCK");return
	await supply_rail({"roll_deg":180.0})
	# The left walkway with the player riding it; the right one is the same lever.
	if not await drag("gallery_l",UP,2.0,"rear work: left walkway lever to HIGH",true):finish("LEG_RIG_INPUT_DOCK");return
	await refused(rail,"roll-","Lower the walkways from HIGH first.","a walkway HIGH: ROLL 0")
	if not await drag("gallery_l",-UP,1.0,"rear work: left walkway lever back to LOW"):finish("LEG_RIG_INPUT_DOCK");return
	if not await hold(rail,"roll-","roll_deg","rear work: ROLL 0"):finish("LEG_RIG_INPUT_DOCK");return
	await supply_rail({"roll_deg":0.0})
	if not await hold(rail,"lift-","roll_height_m","rear work: LOWER",{"roll_height_m":0.0}):finish("LEG_RIG_INPUT_DOCK");return
	if not await tap(rail,"clamps","rear work: LEG CLAMPS grab","",true,{"clamps":0.0}):finish("LEG_RIG_INPUT_DOCK");return
	await refused(rail,"lever","Open the hip clamp and pull back the foot clamp first.","clamps closed: the lever waits for the heads")
	# Hip page "Seat the leg": hip clamp open, foot clamp back, lever to the
	# left hip, left walkway stowed, TO BAY, lower gantry open, RISE.
	if not await tap(rail,"headstock","dock: hip clamp","Open"):finish("LEG_RIG_INPUT_DOCK");return
	if not await tap(rail,"tailstock","dock: foot clamp","Pull back"):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.tailstock_state()=="hold","the foot clamp tap pulls back to HOLD with the pallet")
	if not await drag("lever",Vector3(-.45,0,0),float(rail.spec.lanes.left),"dock: lever to LEFT HIP"):finish("LEG_RIG_INPUT_DOCK");return
	await refused(rail,"travel+","Stow the left walkway first.","at the left hip: TO BAY before stowing")
	if not await drag("gallery_l",-UP,0.0,"dock: left walkway lever to STOW"):finish("LEG_RIG_INPUT_DOCK");return
	if not await hold(rail,"travel+","travel_z","dock: TO BAY",{"travel_z":float(rail.spec.bay_z)}):finish("LEG_RIG_INPUT_DOCK");return
	await refused(rail,"rise+_left","Open the lower gantry first.","at the bay: RISE with the lower gantry shut")
	expect(stages.gantry_front("lower",true).is_empty(),"supplied: the lower gantry opens")
	await refused(rail,"rise+_right","Use the left tower.","at the bay: the right tower")
	if not await hold(rail,"rise+_left","tilt_deg","dock: tower RISE"):finish("LEG_RIG_INPUT_DOCK");return
	if not await seat_by_rise("dock"):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.supports_seated("left_leg") and game.model.assemblies.left_leg.parent=="pelvis","RISE seats the left leg in the hip")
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
	if not await tap(rail,"clamps","release: LEG CLAMPS","",true,{"clamps":1.0,"engaged":false}):finish("LEG_RIG_INPUT_DOCK");return
	expect(not rail.engaged and rail.release==5,"the hip carries the leg; the strongback is empty")
	if not await hold(rail,"rise-_left","rise_m","release: tower LOWER",{"rise_m":0.0,"tilt_deg":0.0}):finish("LEG_RIG_INPUT_DOCK");return
	if not await hold(rail,"travel-","travel_z","release: TO TABLE",{"travel_z":float(rail.spec.home_z)}):finish("LEG_RIG_INPUT_DOCK");return
	if not await drag("lever",Vector3(.37,0,0),float(rail.spec.station_x),"release: lever to BUILD"):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.at_home(),"the empty rig is home")
	if not await tap(rail,"next_leg","release: NEXT LEG","",false):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.active_assembly=="right_leg","NEXT LEG brings the right leg's hand")
	if not await tap(rail,"clamps","release: LEG CLAMPS grab","",true,{"clamps":0.0}):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.release==0 and rail.hand()==1,"GRAB deploys the right strongback")
	# Foot T06: foot clamp in, Next until it bolts on, foot clamp open, Back home.
	await refused(carrier,"advance","Push the foot clamp in first.","recovery: Next before the foot clamp")
	if not await tap(rail,"tailstock","recovery: foot clamp","Push in"):finish("LEG_RIG_INPUT_DOCK");return
	var taps: int=0
	while not carrier.bolted_at_seat() and taps<6:
		taps+=1
		if not await tap(carrier,"advance","recovery: Next "+str(taps)):finish("LEG_RIG_INPUT_DOCK");return
	expect(carrier.bolted_at_seat(),"Next taps run the empty support in low and bolt it to the pallet ("+str(taps)+" taps)")
	await refused(carrier,"return","Open the foot clamp first.","recovery: Back while the fork holds the pallet")
	if not await tap(rail,"tailstock","recovery: foot clamp","Open"):finish("LEG_RIG_INPUT_DOCK");return
	expect(rail.tailstock_state()=="open" and carrier.holds_pallet(),"the foot clamp tap opens; the pallet stays on the foot rig")
	for stop in range(3):
		if not await tap(carrier,"return","recovery: Back "+str(stop+1)):finish("LEG_RIG_INPUT_DOCK");return
	expect(carrier.clear_of_leg() and carrier.at_handover(),"the foot rig carries pallet #1 home")
	# The right leg's start: the empty right hand, pallet #1 on the foot rig.
	# The towers and the strongback-side walkway follow the new lane.
	await refused(rail,"tailstock","Dock the foot first.","right leg, empty: the foot clamp")
	await refused(rail,"headstock","Fit the upper-leg beam first.","right leg, empty: the hip clamp")
	await refused(carrier,"advance","Crane the prepared foot onto the foot rig first.","pallet #1 home: foot rig Next")
	await refused(rail,"rise+_left","Use the right tower.","right hand: the left tower")
	await refused(rail,"rise+_right","Drive the bogie to the bay stop first.","right hand: the right tower at the table")
	await refused(rail,"travel+","Stow the right walkway first.","right hand: TO BAY before stowing")
	if not await drag("gallery_r",-UP,0.0,"right hand: right walkway lever to STOW"):finish("LEG_RIG_INPUT_DOCK");return
	await refused(rail,"travel+","RELEASE the empty clamps first.","right hand, stowed: TO BAY with the empty clamps closed")
	finish("LEG_RIG_INPUT_DOCK")
