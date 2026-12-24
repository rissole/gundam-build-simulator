extends "res://tests/kit/gantry_plates.gd"
## The outer thigh plate rides in to the left leg hanging at the gantry: the
## platform and hook flown with the ride's own swept moves, the magnets worked
## at the platform's switch, and a washer and screw of each size clicked in
## from the decks. Its stay is supplied. First the player walks, on held keys,
## from the leg rig's floor to the plate stands and all the way round them.
## The way in behind the plates is between the tall bays and the head stores.
const WALK=[Vector3(-7.7,0,12.4),Vector3(-6.0,0,12.4),Vector3(-6.0,0,10.6),Vector3(-6.6,0,8.9),Vector3(-7.2,0,5.9),Vector3(-10.4,0,5.9),Vector3(-10.9,0,9.6),Vector3(-11.1,0,15.3),Vector3(-7.7,0,15.3),Vector3(-7.7,0,12.4)]

func _initialize() -> void:
	create_timer(100).timeout.connect(func():print("LEG_ARMOUR_RIDE FAIL timed out");quit(1))
	call_deferred("run")

func run() -> void:
	if not await start("left_leg_hung"):finish_as("LEG_ARMOUR_RIDE");return
	bind();driver=PlayerDriver.new(game)
	stages._fill(LEG,stages.hand_slots(LEG,true))
	driver.stage_pose("beside the leg rig",Vector3(-6.7,.04,14.0));await frames(4)
	for point in WALK:
		if not await driver.walk(point,600):expect(false,"the player walks round the plate stands: stopped at "+str(game.player.global_position)+" on the way to "+str(point));finish_as("LEG_ARMOUR_RIDE");return
	expect(true,"the player walks from the leg rig to the plate stands and round them")
	# The outer plate on the crane.
	expect(stages.gantry_front("upper",true).is_empty(),"the upper gantry is open for the hook")
	if not await ride_route("outer_cheek",13.0,Vector3.ZERO,crane.route[1].origin.y):finish_as("LEG_ARMOUR_RIDE");return
	expect(filled("outer_cheek") and not crane.secured(),"the seat holds the outer plate before its screws")
	# One hole of each size by hand (1-4 are M36, 5-8 M24), the rest supplied.
	if not await bolt_up("outer_cheek",[1,5]):finish_as("LEG_ARMOUR_RIDE");return
	expect(not crane.secured(),"two screws are not enough")
	stages._fill(LEG,stages.hand_slots(LEG,true))
	expect(crane.secured(),"eight washers and screws secure the outer plate")
	driver.tap(KEY_Z);await frames(2)
	expect(filled("outer_cheek/bolt_8"),"a landed crane plate keeps its screws: the crane cannot take it back")
	finish_as("LEG_ARMOUR_RIDE")
