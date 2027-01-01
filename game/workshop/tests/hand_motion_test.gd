extends "res://tests/kit/harness.gd"
## One bare bench. Stub the room and the workpiece meshes, keep desktop
## dispatch, the controllers' grip/release logic and their save formats.
const Motion = preload("res://scripts/hand_motion.gd")
const HandInput = preload("res://tests/kit/hand_input.gd")
const Wind = preload("res://scripts/nut_wind.gd")

class Bench extends Node3D:
	const REACH = 2.0
	var camera := Camera3D.new()
	var desktop_input = preload("res://scripts/desktop_input.gd").new(self)
	var hud = self
	var targeting = self
	var automation = self
	var hands = self
	var model := AssemblyModel.new()
	var runtime := AssemblyRuntime.new(model,{})
	var target := {}
	var scripted_controls := {}
	var bodies := {}
	var started := true
	var paused := false
	var hushed := ""
	var automated_test := true
	var jump_requested := false
	var quiet_errors := false
	var offered_key := "E"
	var refusal := ""
	var denied := false
	var running := false
	func _physics_process(delta):
		if not running:return
		desktop_input.physics(delta)
		target.controller.physics(delta)
	func occupied():return denied
	func aim_score(_point,_radius):return 0.0
	func press_error():return target.controller.action_error(target.action)
	func handle_manual_browser_input(_event):return false
	func toast(reason):refusal = reason
	func refresh():pass
	func _update_target():pass
	func send(event):desktop_input.handle(event)
	func latch_control():
		return {"node":target.node,"handler":target.node.get_meta("hold_handler")}
	func interact(_shift):refusal = target.controller.request(target.action)
	func aim(control,action,input):
		target = {"type":"equipment","input":input,"controller":control,"action":action,
			"node":control,"point":Vector3.ZERO,"radius":.05}
	func motion(by):
		var event := InputEventMouseMotion.new()
		event.relative = by
		send(event)

class Seat extends "res://scripts/seat_work.gd":
	func _first() -> String:return "" if done.has("test") else "test"
	func _present(_key: String,_t: float) -> void:pass
	func _travel(_action: String,_t: float,_reset := false) -> void:pass

class Pedal extends "res://scripts/pedal_bench.gd":
	func _next() -> String:return game.target.action
	func _rest(_i: int) -> float:return 0
	func _show(_owner: String) -> void:pass
	func _air(_delta: float) -> void:pass
	func _settle(_delta: float) -> void:pass

class Nut extends "res://scripts/thread_wind.gd":
	func _spot(_key: String) -> Vector3:return Vector3.ZERO
	func _open(_key: String) -> bool:return true

class Frame extends AssemblyRuntime:
	func local_slot_pose(_owner: String,_sid: String,_mounted := true) -> Transform3D:return Transform3D.IDENTITY

var b := Bench.new()
var driver := PlayerDriver.new(b)
func _initialize():call_deferred("run")

func run():
	root.add_child(b)
	b.add_child(b.camera)
	b.camera.position.z = 1
	b.runtime = Frame.new(b.model,{})
	b.runtime.register_node("pedal_dampers",b)
	b.runtime.nodes.pilot_seat = b
	b.model.definitions.assemblies = {"pilot_seat":{"slots":{"part":{}}}}
	b.model.assemblies.pilot_seat = {"definition":"pilot_seat","slots":{"part":"piece"},"location":"station:bench"}
	var seat := Seat.new()
	b.add_child(seat)
	seat.game = b
	seat.grip = Wind.new(b)
	seat.mallet = MeshInstance3D.new()
	seat.add_child(seat.mallet)
	seat.ghost = seat.Target.new(b.runtime)
	seat.add_child(seat.ghost)
	for action in ["lift","lower","stretch","tap","push","slow","jerk","thread","quarter","wind","snap","sit","release"]:
		seat.moves.test = {"action":action,"build":"pilot_seat","sid":"part"}
		seat.apply({"strokes":{}})
		if seat.has_meta("hold_handler"):seat.remove_meta("hold_handler")
		b.aim(seat,"test",Motion.input_for(Motion.ROWS[action]))
		match b.target.input:
			"drag":stroke(seat,action)
			"spin":circle(seat,action)
			"click":
				b.denied = true
				driver.tap(KEY_E)
				expect(not b.refusal.is_empty() and seat.done.is_empty(),action+" refused with full hands")
				b.denied = false
				driver.tap(KEY_E)
		var save := seat.capture()
		seat.done.clear()
		seat.apply(save)
		expect(seat.done.get("test")=="piece" and seat.validate(save).is_empty(),action+" restores the fitted piece")
		seat.apply({"strokes":{}})
		b.running = true
		await HandInput.perform(driver,Motion.ROWS[action])
		b.running = false
		expect(seat.done.has("test"),"manual walk input for "+action)
	await pedals()
	thread()
	var passed := checks.all(func(c):return c.passed)
	print("HAND_MOTION ","PASS " if passed else "FAIL ",checks.size()," checks")
	b.free()
	quit(0 if passed else 1)

func release(control):
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	control.physics(.016)

func stroke(seat,action):
	var full: Vector2 = {"lift":Vector2.UP*65,"lower":Vector2.DOWN*140,"stretch":Vector2.RIGHT*125,
		"tap":Vector2.DOWN*55,"push":Vector2.UP*170,"slow":Vector2.UP*105,"jerk":Vector2.UP*24}[action]
	b.denied = true
	b.refusal = ""
	driver.click()
	expect(not b.desktop_input.dragging() and not b.refusal.is_empty(),action+" refused before capture")
	b.denied = false
	driver.click()
	b.motion(full*.1)
	expect(is_equal_approx(seat.amount,0.0 if action=="jerk" else .1),action+" scales a short stroke")
	b.motion(-full)
	expect(seat.amount==0,action+" reverses")
	for i in 5:b.motion(full*.1)
	release(seat)
	expect(seat.done.is_empty() and seat.held.is_empty() and seat.amount==0,action+" aborts on early release")
	driver.click()
	if action=="slow":
		b.motion(Vector2.UP*24)
		for i in 6:b.motion(full*.2)
		release(seat)
		expect(seat.done.is_empty(),"a jerk invalidates the gentle pull")
		driver.click()
	if action=="jerk":b.motion(full)
	else:
		for i in 6:b.motion(full*.2)
	expect(seat.amount==1 and seat.done.is_empty(),action+" waits for release")
	release(seat)

func arc(count: int,step := 1):
	for i in range(count+1):
		b.motion(Vector2.RIGHT.rotated(i*step*TAU/32)*6)
		b.desktop_input.physics(.05)

func circle(seat,action):
	seat.set_meta("hold_handler",seat._circle.bind("test",seat))
	driver.key(KEY_E)
	b.desktop_input.physics(.05)
	arc(4)
	expect(is_equal_approx(seat.amount,.5 if action=="quarter" else .125),action+" follows angle")
	driver.key(KEY_E,false)
	seat.physics(.016)
	expect(seat.done.is_empty() and seat.amount==0,action+" releases unfinished")
	driver.key(KEY_E)
	b.desktop_input.physics(.05)
	arc(34)
	driver.key(KEY_E,false)
	seat.physics(.016)

func pedals():
	var pedal := Pedal.new()
	b.add_child(pedal)
	pedal.game = b
	pedal.rows.test = true
	pedal.plume = Node3D.new()
	pedal.add_child(pedal.plume)
	pedal.ghost = pedal.Target.new(b.runtime)
	pedal.add_child(pedal.ghost)
	for action in ["push","turn","slow","left","right"]:
		b.aim(pedal,action,"drag")
		var way := Vector2.RIGHT if action=="turn" else Vector2.DOWN
		driver.click()
		b.motion(way*62.5)
		pedal.physics(.05)
		expect(pedal.demand==.5 and is_equal_approx(pedal.travel,.0425 if action=="slow" else .3),action+" resists")
		b.motion(-way*125)
		pedal.physics(.05)
		expect(pedal.travel==0,action+" backs out")
		b.motion(way*62.5)
		pedal.physics(1)
		release(pedal)
		expect(not pedal.made.has(action) and pedal.travel==0,action+" springs back")
		driver.click()
		b.motion(way*125)
		pedal.physics(2)
		release(pedal)
		var save := pedal.capture()
		pedal.apply(save)
		expect(pedal.made.has(action) and pedal.grip.is_empty(),action+" saves complete")
		pedal.made.erase(action)
		b.running = true
		await HandInput.perform(driver,Motion.ROWS[Motion.PEDALS[action]],pedal._direction(action))
		b.running = false
		expect(pedal.made.has(action),"manual walk input for pedal "+action)

func thread():
	var piece := MeshInstance3D.new()
	piece.set_meta("slot_id","part")
	b.add_child(piece)
	var nut := Nut.new()
	b.add_child(nut)
	nut.game = b
	nut.grip = Wind.new(b)
	nut.places["pilot_seat.part"] = {"owner":"pilot_seat","sid":"part","spec":{"rise":.02,"turns":2,"radius":.05,"at":[0,.1]}}
	nut.home["pilot_seat.part"] = 0.0
	nut.set_meta("hold_handler",nut._wind.bind("pilot_seat.part"))
	b.aim(nut,"wind:pilot_seat.part","spin")
	driver.key(KEY_E)
	b.desktop_input.physics(.05)
	expect(nut.home["pilot_seat.part"]==0.0,"E alone never winds a screw")
	arc(32)
	expect(is_equal_approx(nut.home["pilot_seat.part"],.5),"one circle on a two-turn thread")
	arc(8,-1)
	expect(is_equal_approx(nut.home["pilot_seat.part"],.375),"reverse unwinds")
	var pose := piece.transform
	expect(is_equal_approx(pose.origin.y,.0125) and not pose.basis.is_equal_approx(Basis.IDENTITY),"partial thread moves its mesh")
	b.camera.position.z = 4
	arc(8)
	expect(nut.grip.spent and piece.transform.is_equal_approx(pose),"walking out of reach stops winding")
	driver.key(KEY_E,false)
	var save := nut.capture()
	nut.home["pilot_seat.part"] = 0.0
	piece.transform = Transform3D.IDENTITY
	nut.apply(save)
	expect(nut.validate(save).is_empty() and piece.transform.is_equal_approx(pose),"partial thread restores its angle and rise")
