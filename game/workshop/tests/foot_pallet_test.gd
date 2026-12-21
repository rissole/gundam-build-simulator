extends "res://tests/kit/harness.gd"
## Sole pallet #1 between the real foot rig and the leg rig's tailstock (leg
## holder Revision 3.1, foot T06): the pallet is never nowhere, the foot rig runs
## in low under the portal carriage, bolts on at the seat, and carries the pallet
## home once the tailstock opens; the right foot lands only on the pallet. One
## fresh workshop with supplied rig states; the T05 withdrawal with a seated
## foot runs in the stage sequence. Mechanical evidence only.
var game: Node
var rail
var carrier

func _initialize() -> void:run.call_deferred()

func settle(machine, limit: int = 600) -> bool:
	for step in range(limit):
		if not machine.moving:break
		machine.physics(.1)
	return not machine.moving

func command(machine, action: String) -> bool:
	var error: String=machine.request(action)
	expect(error.is_empty(),machine.equipment_id+" accepts "+action+": "+error)
	var done: bool=error.is_empty() and settle(machine)
	expect(done,machine.equipment_id+" finishes "+action+": "+str(machine.blocked_reason))
	return done

func run() -> void:
	game=await boot_workshop()
	rail=game.equipment.get_equipment("leg_rail");carrier=game.equipment.get_equipment("foot_carrier")
	# Fresh: the pallet rides the parked sole support; the tailstock is open.
	expect(rail.tailstock_state()=="open" and carrier.holds_pallet(),"the fresh foot rig carries sole pallet #1")
	var toe: MeshInstance3D=rail.layout.cradle.pieces.Pallet_toe.visual
	expect(toe.visible,"the pallet is shown")
	var sole: Transform3D=carrier.pallet_frame()
	expect(sole.origin.y<carrier.pose_at(0).origin.y,"the pallet sits under the foot's sole datum")
	var record=rail.layout.cradle.geometry(rail.snapshot_pose(rail._state())).filter(func(r):return r.id=="Pallet_toe")[0]
	expect(toe.global_position.distance_to(record.pose.origin)<.005,"the shown pallet follows the foot rig")
	# Supplied: the left foot has gone to its leg and the jig is folded, as
	# after the left leg build (the foot's node leaves the dispatch area).
	var jig=game.equipment.get_equipment("foot_jig")
	jig.rear_clamps_closed=false;jig.fold=1.0;jig._pose()
	var foot: Node3D=game.runtime.node("foot");foot.global_position+=Vector3(0,0,-40)
	for id in ["foot"]+game.runtime.descendants("foot"):
		var body=game.runtime.node(id)
		if body is CollisionObject3D:
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	carrier.park=0.0;carrier._pose()
	# After the left leg left the station the fork holds the pallet at HOLD.
	rail.tail_latched=true;rail.tail_carriage=0.0;rail.tail_quill=float(rail.spec.tailstock.quill.hold);rail._pose()
	expect(not carrier.holds_pallet() and rail.tailstock_state()=="hold","the tailstock holds the pallet away from the foot rig")
	expect(carrier.receiving_error("right_foot")=="Recover the sole pallet first.","the right foot cannot land on a bare sole support: "+carrier.receiving_error("right_foot"))
	expect(carrier.action_error("advance")=="Push the tailstock in first.","T06 waits for the tailstock to bring the pallet back: "+carrier.action_error("advance"))
	expect(carrier.manual_state().bolted==false,"the bare sole support is not bolted to a pallet")
	if not command(rail,"tailstock:in"):finish();return
	expect(rail.tailstock_state()=="engaged","IN returns the pallet to the seat")
	expect(rail.stroke_tailstock("open").contains("Bolt the foot rig"),"OPEN waits for the foot rig to bolt on")
	# T06: Next drops the empty support low, then runs it in under the carriage.
	if not command(carrier,"advance"):finish();return
	expect(carrier.path==0 and is_equal_approx(carrier.withdrawal,1.0),"the empty support drops low at dispatch first")
	for stop in range(3):
		if not command(carrier,"advance"):finish();return
	settle(carrier)
	expect(carrier.path==carrier.last_phase and carrier.withdrawal==0 and carrier.bolted_at_seat(),"at the seat the support rises to the pallet's back and bolts on")
	expect(carrier.manual_state().bolted,"the recover objective's state is reached")
	expect(carrier.action_error("return")=="Pull the tailstock open first.","the foot rig cannot leave with the fork still on the pins: "+carrier.action_error("return"))
	if not command(rail,"tailstock:open"):finish();return
	expect(rail.tailstock_state()=="open" and not rail.tail_latched and carrier.holds_pallet(),"OPEN leaves the pallet on the foot rig")
	var at_seat: Transform3D=carrier.pallet_frame()
	expect(rail.layout.cradle.pieces.Pallet_toe.visual.global_position.distance_to(rail.layout.cradle.geometry(rail.snapshot_pose(rail._state())).filter(func(r):return r.id=="Pallet_toe")[0].pose.origin)<.005,"the shown pallet is on the foot rig at the seat")
	for stop in range(3):
		if not command(carrier,"return"):finish();return
	expect(carrier.path==0 and carrier.holds_pallet() and carrier.pallet_frame().origin.distance_to(at_seat.origin)>1.0,"the foot rig carries the pallet home: path %.2f holds %s moved %.2f %s %s"%[carrier.path,str(carrier.holds_pallet()),carrier.pallet_frame().origin.distance_to(at_seat.origin),carrier.blocked_reason,str(carrier.motion_obstruction)])
	expect(carrier.receiving_error("right_foot")!="Recover the sole pallet first.","with the pallet home the right foot may land once the right leg is selected")
	var saved: Dictionary=carrier.capture()
	expect(carrier.validate(saved).is_empty(),"the at-rest foot rig validates: "+str(carrier.validate(saved)))
	finish()

func finish() -> void:
	var passed=checks.all(func(c):return c.passed)
	print("FOOT_PALLET ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
