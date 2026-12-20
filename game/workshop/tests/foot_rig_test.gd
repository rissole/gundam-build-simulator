extends "res://tests/kit/harness.gd"
## The frame-up left foot on the real foot rig: interlocks refuse with a reason,
## the jig rolls and returns, the prop seats the ring, the carriage joins the
## forefoot, the cradle rides the crane, a bench interlude mounts, the sole
## support takes the foot when the rear clamps open, and the left leg build and
## hip delivery still start. Supplied progress only; never playtest evidence.
const Stages=preload("res://scripts/build_stages.gd")
func _initialize() -> void:call_deferred("run")

func run() -> void:
	var game=await boot_workshop("foot")
	var stages=Stages.new(game)
	var jig=game.equipment.get_equipment("foot_jig")
	var carrier=game.equipment.get_equipment("foot_carrier")
	expect(stages.stage_errors("foot").is_empty(),"the foot stage starts from bare stock "+str(stages.stage_errors("foot")))
	expect(game.model.assemblies.foot.location=="support:foot_jig" and carrier.park==1.0,"the jig holds the empty foot over the parked sole support")
	# Interlocks name one reason on the control.
	expect(jig.action_error("clamps")=="Lay both rear rails first.","rear clamps refuse without rails")
	expect(jig.action_error("prop-")=="The prop is retracted.","the prop refuses below its lowest stop")
	expect(carrier.action_error("advance")=="Raise the sole support first.","the carrier refuses to travel while parked")
	expect(game.equipment.placement_error("foot","FA-107__001")=="Roll the foot onto its side.","underside nut plates wait for the roll")
	# The sole support's rise is machine motion and pauses for whoever stands over its pit.
	game.automation.place_player(Vector3(14.1,0.05,7.4))
	await frames(2)
	carrier.set_jog("sole+")
	for tick in 200:
		carrier.physics(.1)
		if not carrier.blocked_reason.is_empty():break
	expect(carrier.moving and carrier.park>0.0 and carrier.blocked_reason=="Step out of the travel area.","the rising sole support waits for the player over its pit: "+carrier.blocked_reason+" park %.3f moving %s jog %s"%[carrier.park,carrier.moving,carrier.sole_jog])
	game.automation.place_player(Vector3(jig.axis.x-3.5,0.05,6.0))
	await frames(2)
	for tick in 200:
		carrier.physics(.1)
		if carrier.jog_settled():break
	carrier.set_jog("")
	expect(carrier.park==0.0 and not carrier.moving,"it resumes once clear and reaches handover")
	expect(stages.jog(carrier,"sole-").is_empty() and carrier.park==1.0,"and parks again in its pit")
	# Rig stations take their subassembly only in the right rig state.
	expect(game.station_error("foot_prop","ring")=="Raise the core prop to PREP." and game.station_error("foot_carriage","forefoot").is_empty(),"the prop refuses the ring below PREP; the carriage takes the forefoot at BUILD")
	# Hand placement of the forefoot rail onto the toe carriage (a rig station).
	expect(game.station_accepts("foot_carriage","forefoot") and not game.station_accepts("foot_carriage","pitch"),"the toe carriage takes only the forefoot frame")
	var error: String=game.automation.suspend_at_station("forefoot","foot_carriage")
	expect(error.is_empty() and game.model.assemblies.forefoot.location=="support:foot_carriage","a forefoot set on the carriage is held by the rig "+error)
	# Roll guard: the sweep waits for the player, then resumes.
	game.automation.fill("foot",-1,["FA-100__001","FA-100__002"])
	expect(stages.command(jig,"clamps").is_empty() and jig.rear_clamps_closed,"rear clamps close on both rails")
	expect(jig.action_error("roll+")=="Close the toe clamp first.","roll refuses with the forefoot unclamped")
	expect(stages.command(jig,"toe").is_empty(),"toe clamp closes")
	game.automation.place_player(Vector3(jig.axis.x,0.05,6.0))
	await frames(2)
	jig.set_jog("roll+")
	for tick in 5:jig.physics(.1)
	expect(jig.roll_deg==0.0 and jig.blocked_reason=="Step out of the travel area.","the roll waits while the player stands in its sweep: "+jig.blocked_reason)
	game.automation.place_player(Vector3(jig.axis.x-3.5,0.05,6.0))
	await frames(2)
	for tick in 200:
		jig.physics(.1)
		if jig.jog_settled():break
	jig.set_jog("")
	expect(jig.roll_stop()=="90","the roll resumes and reaches 90° once clear: "+jig.blocked_reason+" roll %.2f jog %s done %s"%[jig.roll_deg,jig.jog,jig.jog_done])
	var foot_body: Node3D=game.runtime.node("foot")
	expect(foot_body.global_transform.basis.y.dot(Vector3.RIGHT)>.99,"the rolled foot's sole faces the outer aisle")
	expect(game.equipment.placement_error("foot","FA-107__001").is_empty() and game.equipment.placement_error("foot","FA-101__001")=="Roll the foot upright.","rolled, the underside opens and the top waits: "+game.equipment.placement_error("foot","FA-107__001"))
	var rolled_back: String=stages.jog(jig,"roll-")
	expect(rolled_back.is_empty() and jig.roll_stop()=="0","the jig rolls back upright: "+rolled_back)
	# Undo the partial setup and let the stage runner do the whole frame.
	game.queue_free();await frames(2)
	game=await boot_workshop("actuator")
	stages=Stages.new(game);jig=game.equipment.get_equipment("foot_jig");carrier=game.equipment.get_equipment("foot_carrier")
	expect(stages.stage_errors("actuator").is_empty(),"the frame stage completes through the real rig "+str(stages.stage_errors("actuator")))
	expect(game.model.milestone("foot","cradle_secured") and game.model.assemblies.foot.slots["FA-103__001"]=="FA-103__001","the cradle rode the crane and is bolted down")
	var crane=game.equipment.get_equipment("service_crane")
	expect(crane.station=="park" and crane.attached_count()==0,"the crane parked after the cradle trip")
	expect(crane.next_route()=="pelvis","the hip delivery is the crane's next load")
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
	expect(stages.complete("foot_sole").is_empty(),"sole and armour complete")
	expect(game.model.assemblies.foot.location=="support:foot_carrier" and carrier.park==0.0 and not jig.rear_clamps_closed,"opening the rear clamps over the raised sole support handed the foot over")
	expect(jig.action_error("clamps")=="The foot is on the sole support.","the empty jig stays open")
	expect(game.equipment.hold_error(jig,"clamps")!="" or jig.action_error("clamps")!="","the armour holds the clamps open")
	expect(game.model.milestone("foot","complete") and game.model.integrity_errors().is_empty(),"the finished foot is complete with valid ownership")
	expect(game.runtime.node("foot").global_transform.is_equal_approx(carrier.pose_at(0)),"the sole support holds the foot exactly where the jig left it")
	# The later stage contracts still start from here.
	expect(stages.stage_errors("pelvis").is_empty(),"the hip delivery stage starts "+str(stages.stage_errors("pelvis")))
	expect(stages.complete("pelvis").is_empty(),"the hip delivery runs")
	expect(stages.stage_errors("left_leg_build").is_empty(),"the left leg build starts "+str(stages.stage_errors("left_leg_build")))
	var leg_error: String=stages.complete("left_leg_build")
	expect(leg_error.is_empty(),"the foot rides the sole support onto the current leg rig and the leg is built "+leg_error)
	expect(game.model.assemblies.foot.parent=="left_leg","the foot is seated on the left leg")
	expect(stages.stage_errors("left_leg_dock").is_empty(),"left leg docking starts "+str(stages.stage_errors("left_leg_dock")))
	var docked: String=stages.complete("left_leg_dock")
	expect(docked.is_empty(),"the left leg docks and the empty foot carrier returns through its pit to dispatch "+docked)
	expect(carrier.path==0.0 and not carrier.moving and jig.fold==1.0,"the carrier is back at dispatch beside the folded jig")
	expect(stages.stage_errors("right_leg_build").is_empty(),"the right leg build starts "+str(stages.stage_errors("right_leg_build")))
	var failed=checks.filter(func(check):return not check.passed).size()
	print("FOOT_RIG ","PASS " if failed==0 else "FAIL ",checks.size()," checks")
	quit(1 if failed else 0)
