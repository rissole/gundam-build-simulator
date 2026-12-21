extends "res://tests/kit/harness.gd"
## The frame-up left foot on the real foot rig, from one boot at the start of
## the ankle stage (the frame and cradle supplied through the rig): interlocks
## refuse with a reason, guarded moves pause for a person and resume, the prop
## seats the ring, the carriage joins the forefoot, bench interludes mount, the
## sole support takes the foot when the rear clamps open, the foot rides onto
## the current leg rig and the empty carrier returns through its pit.
## Then sole pallet #1 between the foot rig and the leg rig's tailstock (foot
## T06, leg holder Revision 3.2; supplied rig states): the pallet is never
## nowhere, the rig runs in low under the portal carriage, bolts on at the seat
## and carries the pallet home, where only then the right foot may land.
## Supplied progress only; never playtest evidence. Left-leg docking and the
## right leg's start run in robot_workshop_test and `--stage=complete`.
const Stages=preload("res://scripts/build_stages.gd")
func _initialize() -> void:call_deferred("run")

## Holds a jog with physics ticks until it settles, or until it is held by an obstruction.
func hold(machine: Node, action: String, until_blocked: bool) -> void:
	machine.set_jog(action)
	for tick in 300:
		machine.physics(.1)
		if until_blocked and not machine.blocked_reason.is_empty():return
		if machine.jog_settled():break
	machine.set_jog("")

## Requests one action and runs the machine's physics until it stops.
func operate(machine: Node, action: String) -> bool:
	var error: String=machine.request(action)
	expect(error.is_empty(),machine.equipment_id+" accepts "+action+": "+error)
	for step in 600:
		if not machine.moving:break
		machine.physics(.1)
	expect(error.is_empty() and not machine.moving,machine.equipment_id+" finishes "+action+": "+str(machine.blocked_reason))
	return error.is_empty() and not machine.moving

func stand(game: Node, at: Vector3) -> void:
	game.automation.place_player(at)
	await frames(2)

func run() -> void:
	var game=await boot_workshop("actuator")
	var stages=Stages.new(game)
	var jig=game.equipment.get_equipment("foot_jig")
	var carrier=game.equipment.get_equipment("foot_carrier")
	var clear:=Vector3(jig.axis.x-3.5,0.05,6.0)
	expect(stages.stage_errors("actuator").is_empty(),"the frame stage completes through the real rig "+str(stages.stage_errors("actuator")))
	expect(game.model.milestone("foot","cradle_secured") and game.model.assemblies.foot.slots["FA-103__001"]=="FA-103__001","the cradle rode the crane and is bolted down")
	var crane=game.equipment.get_equipment("service_crane")
	expect(crane.station=="park" and crane.attached_count()==0 and crane.next_route()=="socket_l","the crane parked after the cradle trip; the hip rig's left socket is its next load")
	# Interlocks name one reason on the control.
	expect(jig.action_error("prop-")=="The prop is retracted.","the prop refuses below its lowest stop")
	expect(carrier.action_error("advance")=="Raise the sole support first.","the carrier refuses to travel while parked")
	expect(carrier.action_error("sole+")=="Fit all six sole pads first." or carrier.sole_error("sole+")=="Fit all six sole pads first.","the sole support waits for the pads under a framed foot")
	expect(game.equipment.placement_error("foot","FA-300__001")=="Roll the foot onto its side.","underside work waits for the roll")
	expect(game.station_error("foot_prop","ring")=="Raise the core prop to PREP." and game.station_error("foot_carriage","forefoot").is_empty(),"the prop refuses the ring below PREP; the carriage holds the forefoot at BUILD")
	# Roll guard: the sweep waits for the player, then resumes.
	await stand(game,Vector3(jig.axis.x,0.05,jig.home.origin.z-.3))
	hold(jig,"roll+",true)
	expect(jig.roll_deg==0.0 and jig.blocked_reason=="Step out of the travel area.","the roll waits while the player stands in its sweep: "+jig.blocked_reason)
	await stand(game,clear)
	hold(jig,"roll+",false)
	expect(jig.roll_stop()=="90","the roll resumes and reaches 90° once clear: "+jig.blocked_reason)
	expect(game.runtime.node("foot").global_transform.basis.y.dot(Vector3.RIGHT)>.99,"the rolled foot's sole faces the outer aisle")
	expect(game.equipment.placement_error("foot","FA-300__001").is_empty() and game.equipment.placement_error("foot","FA-201__001")!="Roll the foot onto its side.","rolled, the underside opens")
	var rolled_back: String=stages.jog(jig,"roll-")
	expect(rolled_back.is_empty() and jig.roll_stop()=="0","the jig rolls back upright: "+rolled_back)
	# Core: the ring rides the prop to the pin line.
	expect(stages.complete("actuator").is_empty(),"the ankle and pitch drive stage completes")
	expect(game.model.assemblies.ring.parent=="foot" and game.model.assemblies.adapter.parent=="foot" and game.model.assemblies.pitch.parent=="foot","the ring seated on the prop and the bench adapter and pitch actuator mounted")
	expect(jig.action_error("prop-")=="Pin both ankle drives first.","the prop holds the ring until both ankle drives are pinned")
	expect(stages.stage_errors("foot_drives").is_empty(),"the drives stage starts "+str(stages.stage_errors("foot_drives")))
	expect(stages.complete("foot_drives").is_empty(),"hinge, drives and wiring complete")
	expect(game.model.assemblies.forefoot.parent=="foot" and game.model.assemblies.roll_drive.parent=="foot" and game.model.assemblies.toe_drive.parent=="foot" and game.model.assemblies.junction_box.parent=="foot","the carriage joined the forefoot and every bench interlude mounted")
	expect(jig.carriage_stop()=="stow" and not jig.toe_clamp_closed and jig.prop_stop()=="retracted","the carriage stowed open and the prop retracted")
	expect(game.equipment.slot_state_error("foot","FA-402__001")=="Open the rear clamps first.","armour waits for the rear clamps to open")
	expect(stages.stage_errors("foot_sole").is_empty(),"the sole stage starts "+str(stages.stage_errors("foot_sole")))
	# The sole stage, step by step, with the sole support's rise pausing for whoever stands over its pit.
	expect(stages.jog(jig,"roll+").is_empty() and stages._foot_fill("foot",["P"]).is_empty() and stages.jog(jig,"roll-").is_empty(),"the foot rolls for its sole pads and back")
	await stand(game,Vector3(14.1,0.05,float(carrier.spec.source_pose.position[2])+1.1))
	hold(carrier,"sole+",true)
	expect(carrier.park>0.0 and carrier.blocked_reason=="Step out of the travel area.","the rising sole support waits for the player over its pit: "+carrier.blocked_reason)
	await stand(game,clear)
	hold(carrier,"sole+",false)
	expect(carrier.park==0.0 and not carrier.moving,"it resumes once clear and reaches handover")
	expect(stages.command(jig,"clamps").is_empty() and stages._foot_fill("foot",["A"]).is_empty(),"sole and armour complete")
	expect(game.model.assemblies.foot.location=="support:foot_carrier" and carrier.park==0.0 and not jig.rear_clamps_closed,"opening the rear clamps over the raised sole support handed the foot over")
	expect(jig.action_error("clamps")=="The foot is on the sole support.","the empty jig stays open")
	expect(game.model.milestone("foot","complete") and game.model.integrity_errors().is_empty(),"the finished foot is complete with valid ownership")
	expect(game.runtime.node("foot").global_transform.is_equal_approx(carrier.pose_at(0)),"the sole support holds the foot exactly where the jig left it")
	expect(stages.stage_errors("hip_frame").is_empty(),"the hip frame stage starts "+str(stages.stage_errors("hip_frame")))
	# The foot rides the sole support onto the current leg rig, then the empty
	# carrier comes back through its pit, as left-leg docking drives it.
	var mounted: String=stages._commands(carrier,["advance","advance","advance"])
	expect(mounted.is_empty() and game.model.assemblies.foot.parent=="left_leg","the foot rides onto the current leg rig and seats "+mounted)
	var back: String=stages._commands(carrier,["return","return","return"])
	expect(back.is_empty() and carrier.path==0.0 and not carrier.moving and carrier.carrying(),"Back before docking brings the foot to dispatch, through the sole support's pit "+back)
	expect(jig.fold==1.0,"the empty jig has folded into its base")
	pallet_recovery(game,carrier)
	var failed=checks.filter(func(check):return not check.passed).size()
	print("FOOT_RIG ","PASS " if failed==0 else "FAIL ",checks.size()," checks")
	quit(1 if failed else 0)

## Foot T06 with supplied states: the left foot has gone with its leg (its node
## leaves the dispatch area) and the fork holds the pallet at HOLD.
func pallet_recovery(game: Node, carrier: Node) -> void:
	var rail=game.equipment.get_equipment("leg_rail")
	var toe: MeshInstance3D=rail.layout.cradle.pieces.Pallet_toe.visual
	var shown=func() -> bool:
		var record=rail.layout.cradle.geometry(rail.snapshot_pose(rail._state())).filter(func(r):return r.id=="Pallet_toe")[0]
		return toe.visible and toe.global_position.distance_to(record.pose.origin)<.005
	expect(rail.tailstock_state()=="open" and carrier.holds_pallet() and shown.call(),"the foot rig carries sole pallet #1, shown under the foot")
	expect(carrier.pallet_frame().origin.y<carrier.pose_at(0).origin.y,"the pallet sits under the foot's sole datum")
	game.model.assemblies.foot.location="support:foot_jig"
	var foot: Node3D=game.runtime.node("foot");foot.global_position+=Vector3(0,0,-40)
	for id in ["foot"]+game.runtime.descendants("foot"):
		var body=game.runtime.node(id)
		if body is CollisionObject3D:
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	rail.tail_latched=true;rail.tail_carriage=0.0;rail.tail_quill=float(rail.spec.tailstock.quill.hold);rail._pose()
	expect(not carrier.holds_pallet() and rail.tailstock_state()=="hold" and shown.call(),"the tailstock holds the pallet away from the foot rig")
	expect(carrier.receiving_error("right_foot")=="Recover the sole pallet first.","the right foot cannot land on a bare sole support: "+carrier.receiving_error("right_foot"))
	expect(carrier.action_error("advance")=="Push the tailstock in first.","T06 waits for the tailstock to bring the pallet back: "+carrier.action_error("advance"))
	expect(carrier.manual_state().bolted==false,"the bare sole support is not bolted to a pallet")
	if not operate(rail,"tailstock:in"):return
	expect(rail.tailstock_state()=="engaged","IN returns the pallet to the seat")
	expect(rail.stroke_tailstock("open").contains("Bolt the foot rig"),"OPEN waits for the foot rig to bolt on")
	# T06: Next drops the empty support low, then runs it in under the carriage.
	if not operate(carrier,"advance"):return
	expect(carrier.path==0 and is_equal_approx(carrier.withdrawal,1.0),"the empty support drops low at dispatch first")
	for stop in range(3):
		if not operate(carrier,"advance"):return
	for step in 600:
		if not carrier.moving:break
		carrier.physics(.1)
	expect(carrier.path==carrier.last_phase and carrier.withdrawal==0 and carrier.bolted_at_seat() and carrier.manual_state().bolted,"at the seat the support rises to the pallet's back and bolts on")
	expect(carrier.action_error("return")=="Pull the tailstock open first.","the foot rig cannot leave with the fork still on the pins: "+carrier.action_error("return"))
	if not operate(rail,"tailstock:open"):return
	expect(rail.tailstock_state()=="open" and not rail.tail_latched and carrier.holds_pallet() and shown.call(),"OPEN leaves the pallet on the foot rig at the seat")
	var at_seat: Transform3D=carrier.pallet_frame()
	for stop in range(3):
		if not operate(carrier,"return"):return
	expect(carrier.path==0 and carrier.park==0.0 and carrier.holds_pallet() and carrier.pallet_frame().origin.distance_to(at_seat.origin)>1.0,"the foot rig carries the pallet home at HANDOVER: path %.2f holds %s %s"%[carrier.path,str(carrier.holds_pallet()),carrier.blocked_reason])
	expect(carrier.receiving_error("right_foot")!="Recover the sole pallet first.","with the pallet home the right foot may land once the right leg is selected")
	expect(carrier.validate(carrier.capture()).is_empty(),"the at-rest foot rig validates: "+str(carrier.validate(carrier.capture())))
