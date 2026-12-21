extends "res://tests/kit/rig_input_section.gd"
## The left leg build through the player's input (rig_input_section.gd): at
## the left_leg_build boundary every leg rig control refuses on its prompt
## while the foot rig carries the foot; three foot rig Next taps dock the foot;
## after the supplied shin, the foot clamp tap pushes in (foot T05), Next
## withdraws the foot rig and Back taps bring it home; mid-build the clamps
## refuse with the real reason. Mechanical evidence only.

func run() -> void:
	if not await begin("left_leg_build"):finish("LEG_RIG_INPUT");return
	var waiting: String="Seat the foot on the leg rig first."
	for action in ["tailstock","headstock","lever","clamps","travel+","next_leg","lift+","roll+","rise+_left","gallery_l"]:
		await refused(rail,action,waiting,"fresh rig, foot on the foot rig: "+action)
	await refused(rail,"rise+_right","Use the left tower.","fresh rig: the right tower")
	await refused(carrier,"stop","The foot rig is stopped.","foot rig at dispatch: STOP")
	await refused(carrier,"return","The foot rig is at dispatch.","foot rig at dispatch: BACK")
	await refused(carrier,"sole+","The sole support is at handover.","foot rig at dispatch: SOLE UP")
	await refused(carrier,"sole-","The sole support carries the foot.","foot rig at dispatch: SOLE DOWN")

	# Leg pages 2-3: Next raises the foot, moves it to the leg rig and seats it.
	# STOP halts it between stops; Next carries on.
	if not await press(carrier,"advance","foot dock: Next"):finish("LEG_RIG_INPUT");return
	expect(carrier.moving,"Next starts the foot rig")
	if not await press(carrier,"stop","foot dock: STOP"):finish("LEG_RIG_INPUT");return
	expect(not carrier.moving and carrier.path>0 and carrier.path<1,"STOP halts the foot rig between stops (%.3f)"%carrier.path)
	for stop in range(3):
		if not await tap(carrier,"advance","foot dock: Next "+str(stop+1)):finish("LEG_RIG_INPUT");return
	expect(game.model.assemblies.foot.parent=="left_leg" and carrier.bolted_at_seat(),"three Next taps seat the foot on the left leg, the support still bolted to the pallet")
	await refused(carrier,"advance","Bolt the shin flange first.","foot docked: Next waits for the shin")

	# Leg S03 / foot T05 after the supplied shin and ankle braces.
	if not supply_member("left_leg","shin"):finish("LEG_RIG_INPUT");return
	await refused(carrier,"advance","Push the foot clamp in first.","shin bolted: Next waits for the foot clamp")
	await refused(rail,"headstock","Fit the upper-leg beam first.","shin bolted: the hip clamp")
	if not await tap(rail,"tailstock","T05: foot clamp","Push in"):finish("LEG_RIG_INPUT");return
	expect(rail.tailstock_state()=="engaged","the foot clamp tap runs IN onto the pallet")
	await refused(rail,"tailstock","Finish the leg first.","T05: the foot clamp holds the leg until it is built")
	if not await tap(carrier,"advance","T05: Next withdraws the foot rig"):finish("LEG_RIG_INPUT");return
	expect(carrier.withdrawal==1.0 and rail.tail_latched,"the support backs off the pallet and drops; the fork keeps it")
	for stop in range(3):
		if not await tap(carrier,"return","T05: Back "+str(stop+1)):finish("LEG_RIG_INPUT");return
	expect(carrier.clear_of_leg(),"three Back taps bring the foot rig home")
	await refused(carrier,"return","The foot rig is at dispatch.","foot rig home: BACK")

	# Mid-build: the rig's controls name what is really missing.
	await refused(rail,"tailstock","Finish the leg first.","mid-build: the foot clamp")
	await refused(rail,"lever","Finish the leg first.","mid-build: the table lever")
	await refused(rail,"clamps","Close the hip and foot clamps first.","mid-build: LEG CLAMPS")
	await refused(rail,"lift+","Close the hip and foot clamps first.","mid-build: RAISE")
	finish("LEG_RIG_INPUT")
