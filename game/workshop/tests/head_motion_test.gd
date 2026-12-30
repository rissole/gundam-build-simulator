extends "res://tests/kit/harness.gd"
const M = preload("res://scripts/head_motion.gd")
const C = preload("res://scripts/core_parts.gd")

func _initialize() -> void:
	var floor_gap := INF
	var pilot_gap := INF
	var gate_gap := INF
	var box_gap := INF
	var drift := 0.0
	var centred := true
	var guarded := true
	var plate := AABB(Vector3(-.72,0,-.50),Vector3(1.44,.03,1.12))
	var tub := AABB(Vector3(-.29,.74,-.035),Vector3(.58,.28,.68))
	for tick in 201:
		var t := tick/200.0
		var pose := M.base(t)
		var centre := pose*M.BASE_CENTRE
		if t<=.50:drift = maxf(drift,absf(centre.z-M.BASE_CENTRE.z))
		var pick := M.pick(t,1,true)
		centred = centred and (pick-centre).is_equal_approx(Vector3.UP*M.DROP)
		for left in [true,false]:
			var rail := M.BENCH+M.lintel(left,t)*(M.RAIL_CENTRE*Vector3(-1 if left else 1,1,1))
			var offset := M.rail_pick(left,t)-rail
			centred = centred and offset.is_equal_approx(Vector3.UP*(1.46+M.GATE_DROP-M.RAIL_CENTRE.y))
			guarded = guarded and M.blocked("lift_left" if left else "lift_right",rail)
			var mass := M.gate(t)*M.gate_centre(left)
			var hook := M.gate_pick(left,t)
			centred = centred and hook.y>mass.y and absf(hook.x-mass.x)<.00001 and absf(hook.z-mass.z)<.00001
			guarded = guarded and M.blocked("lower_left" if left else "lower_right",mass)
		var bounds := pose*plate
		for corner in 8:
			guarded = guarded and M.blocked("turn_base",bounds.get_endpoint(corner))
		floor_gap = minf(floor_gap,bounds.position.y)
		if t>=.5 and t<=.8:pilot_gap = minf(pilot_gap,bounds.position.y-.18)
		if t>=.25 and t<=.75:gate_gap = minf(gate_gap,M.gate(t).origin.y+.015-.220)
		var enclosure := M.box(t)*tub
		if enclosure.end.x>.55 and enclosure.position.x<.81:
			box_gap = minf(box_gap,-.42-enclosure.end.z)
	expect(centred,"Hook follows each centre through roll, traverse and descent")
	expect(guarded and M.blocked("lower_left",Vector3(-1.07,-.75,0)) and not M.blocked("turn_base",Vector3(0,-.75,-1.0)),"The guard covers the load and a standing capsule, leaving the front aisle free")
	expect(drift<.00001 and floor_gap>-.00001,"The plate rolls about its centre above the bench")
	expect(pilot_gap>.119 and gate_gap>.094,"The pilot clears the plate and the hub clears both pins")
	expect(box_gap>.35,"The box crosses in front of the right gate")
	for side in [-1,1]:
		var a := M.LOWER_EYE*Vector3(side,1,1)
		var b := M.UPPER_EYE*Vector3(side,1,1)
		expect((M.brace("HD-520",side,0,0)*a).is_equal_approx(a),"Swing about the lower pin")
		expect(is_equal_approx((M.brace("HD-521",side,1,0)*b).distance_to(b),.024),"Upper eye starts 24 mm short")
		expect((M.brace("HD-521",side,1,1)*b).is_equal_approx(b),"Upper eye reaches the pin")
		var quarter := M.brace("HD-519",side,1,.0625)
		expect(absf(quarter.basis.x.dot(Vector3.RIGHT))<.00001,"A sixteenth of the stroke turns a quarter")
	for left in [true,false]:
		expect(is_equal_approx((M.lintel(left,0)*Vector3(0,1.338,0)).y,.03) and M.lintel(left,1).is_equal_approx(Transform3D.IDENTITY),"Caps start on deck pads and end in posts")
	var blade := C.seat("HD-792__HD_wiring_1_001").origin
	var swept := M.fan(true,.25,1)*blade
	expect(blade.distance_to(swept)>.10 and is_equal_approx(blade.z,swept.z),"Blade travels round the shaft")
	expect(M.fan(false,.25,1).is_equal_approx(Transform3D.IDENTITY),"Coils stay still")
	for pose in [M.base(1),M.gate(1),M.box(1),M.fan(true,1,1)]:
		expect(pose.is_equal_approx(Transform3D.IDENTITY),"Returns to the exported seat")
	for upper in [true,false]:
		var pad := Vector3(-.745,.842 if upper else .635,-.41)
		expect(is_equal_approx((M.hinge(upper,0,true)*pad).y,.03),"Seat rests on the pad")
		for tick in 101:
			var t := tick*.01
			guarded = guarded and M.blocked("seat_upper" if upper else "seat_lower",M.hinge(upper,t,true)*pad)
		expect(M.hinge(upper,.9,true).is_equal_approx(Transform3D.IDENTITY) and M.first_screw(.9).origin.z<-.032 and M.first_screw(1).is_equal_approx(Transform3D.IDENTITY),"Seat lands before the first screw drives home")
		var foot := Vector3(.7375,.866 if upper else .56,-.41)
		expect(is_equal_approx((M.hinge(upper,0)*foot).y,.003),"Lug rests on the bench")
		expect(M.hinge(upper,1).is_equal_approx(Transform3D.IDENTITY),"Lug returns to the front post")
		for tick in 51:
			var pose := M.hinge(upper,tick/50.0)
			guarded = guarded and M.blocked("hang_upper" if upper else "hang_lower",pose*foot)
	expect(guarded,"Keep the player out of both lug approaches")
	expect((M.hold_hook(1)*M.HOOK_PIVOT).is_equal_approx(M.HOOK_PIVOT) and (M.hold_hook(1)*M.TAB).y<M.TAB.y,"The tab presses down around its pin")
	expect(M.cable(.94).is_zero_approx() and M.slack(.94)>.059,"Seat the bracket before pushing the plug into the inlet")
	var snap_clear := true
	for tick in 101:
		var t := .86+.06*tick/100.0
		var jacket := Vector3(-.48,.048,.09)+M.cable(t)
		for side in [-1,1]:
			var lip := M.clip_lip(Vector3(-.48+side*.0088,.0615,.09),t)
			snap_clear = snap_clear and lip.distance_to(jacket)>=.012
	expect(snap_clear,"First clip opens round the jacket during the last drop")
	var clear_lead := true
	var corner := Vector3(-.028,.7626,.438)
	for i in 101:
		var t := i*.01
		var plug := M.fan(false,0,t)*M.fan_lead(corner,t)
		if plug.z>=.495 and plug.z-.012<=.5:
			clear_lead = clear_lead and Vector2(plug.x,plug.y-M.FAN_AXIS.y).length()<.104
	expect(clear_lead and M.fan_lead(corner,1).is_equal_approx(corner),"Plug corner passes inside the fan opening")
	expect(M.fan(false,0,.8).is_equal_approx(Transform3D.IDENTITY) and M.fan_lead(corner,.8).y>corner.y+.03,"Seat the housing before lowering the plug")
	_check_catches()
	_check_top()
	var passed := checks.all(func(row):return row.passed)
	print("HEAD_MOTION ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func _check_catches() -> void:
	for upper in [true,false]:
		var pivot := M.JAW+Vector3.UP*(.807 if upper else .6175)
		expect(is_zero_approx((M.catch_frame(upper,0)*pivot).y),"Lower side plate rests on the deck")
		expect((M.catch_frame(upper,.8)*pivot).is_equal_approx(pivot+Vector3.RIGHT*.13),"Approach the groove from inboard")
		expect(M.catch_frame(upper,1).is_equal_approx(Transform3D.IDENTITY),"Dovetail returns to its drawing seat")
	var pin := M.trial_pin(1,0,0)
	expect(pin.origin.is_equal_approx(M.catch_frame(true,0)*M.PIN_HOME),"Borrowed faceplate pin inside the closed jaw")
	expect(M.trial_pin(1,1,1).is_equal_approx(M.trial_pin(0,0,0)),"Return the same pin to the tray")
	var joined := true
	var clear := true
	for i in 201:
		var push := minf(i*.01,1)
		var trip := maxf(i*.01-1,0)
		var jaw := M.latch_piece("HD-554",1,push,trip)
		var hook := M.latch_piece("HD-556",1,push,trip)
		var spring := M.latch_piece("HD-557",1,push,trip)
		joined = joined and (spring*M.JAW_PEG).is_equal_approx(jaw*M.JAW_PEG) and (spring*M.HOOK_PEG).is_equal_approx(hook*M.HOOK_PEG)
		var point := M.trial_pin(push,trip,0).origin
		clear = clear and (point.y>=.081 or point.z+.0125<-.60)
	expect(joined,"Spring follows both moving pegs through snap and release")
	expect(clear,"The 25 mm pin clears the deck edge")

func _check_top() -> void:
	var clear := true
	for i in 100:
		var pose := M.top(minf(i/33.0,1),clampf((i-33)/33.0,0,1),maxf(0,(i-66)/33.0))
		# At the hoop noses the sill web lies 710 mm inboard of the hook.
		var foot := pose*Vector3(-.710,1.4602,-.27)
		if foot.y+.08>.701 and foot.y<1.299:clear = clear and foot.x>1.0442
		if i in range(34,66):clear = clear and foot.y>1.48
		if i==99:expect(pose.is_equal_approx(Transform3D.IDENTITY),"Top seats at the export datum")
	expect(clear,"Clear the hoop seats and both locating pins")
	for cmd in ["raise_top","cross_top","lower_top"]:
		expect(M.blocked(cmd,Vector3(1.75,0,-.32)),"Keep the load path clear during "+cmd)
