extends "res://tests/kit/harness.gd"
## The rig control kit (rig_controls.gd): one handle of each type on a dummy
## machine in a small real scene, worked only through desktop input, as a
## player does: stand, aim with mouse look, hold E, move the aim (or circle the
## mouse for the wheel), let go. No check calls kit_* or stroke_* to make a
## control move; the dummy machine moves itself through its own state, the way
## real rigs answer the kit, and checks read that state, the handle's pose and
## the sounds it played. Covers grabs from either side and along the path,
## creeping and the full-throw latch, a stop's kick-back, end stops and
## interlocks (clack, one reason), an obstruction pausing and resuming, letting
## go mid-way, slipping out of reach, a selector's locked notch, a pin that is
## not lined up, a wheel's detent, end and fast spin, and a toggle's snap,
## break and spring-back. Stepping is a staged move (no floor here).
const RigControls = preload("res://scripts/rig_controls.gd")
const LOOK = .0022

class Hud extends RefCounted:
	var messages: Array[String] = []
	var quiet_errors = false
	var grip := Vector2(-1,-1)
	func handle_manual_browser_input(_event):return false
	func refresh():pass
	func toast(message):
		if not quiet_errors:messages.append(message)
	func show_grip(point):grip = point

class Look extends RefCounted:
	var game
	var crouch_on = false
	func look(relative):
		game.player.rotate_y(-relative.x*LOOK)
		game.camera.rotation.x = clampf(game.camera.rotation.x-relative.y*LOOK,-1.35,1.35)

class Automation extends RefCounted:
	var game
	func send(event):game.desktop_input.handle(event)
	func refresh_target():game._update_target();return game.target
	func place_player(at: Vector3, yaw: float = NAN):
		game.player.global_position = at
		if not is_nan(yaw):game.player.rotation.y = yaw

## The dummy machine: every value moves only in its own physics, at its own
## speed, toward what the kit asked; `blocked` pauses it (an obstruction).
class Dummy extends WorkshopEquipment:
	var kit
	var moving := false
	var blocked_reason := ""
	var blocked := false
	var lock_dir := 0
	var x := .5
	var rate := 0.0
	var stopped := false
	var notch := 1.0
	var notch_goal := -1
	var locked_notch := -1
	var g := 0.0
	var g_goal := -1.0
	var misaligned := false
	var w := 0.0
	var w_goal := -1.0
	var refuse_wheel := false
	var closed := false
	var refuse_clamp := false
	func kit_error(id: String, d: int) -> String:
		match id:
			"jog":
				if d==0:return "" if kit_error(id,1).is_empty() or kit_error(id,-1).is_empty() else kit_error(id,1)
				if d>0 and x>=1.0:return "At the far end."
				if d<0 and x<=0.0:return "At the near end."
				return "Locked." if lock_dir==d or lock_dir==2 else ""
			"sel":return "That notch is locked." if d>0 and d-1==locked_notch else ""
			"slide":return "Line up the bore first." if d>0 and misaligned else ""
			"wheel":return "The wheel is locked." if refuse_wheel and d!=0 else ""
			"clamp":return "The clamp is locked." if refuse_clamp else ""
		return ""
	func kit_at_end(id: String, d: int) -> bool:return id=="jog" and ((d>0 and x>=1.0) or (d<0 and x<=0.0))
	func kit_rate(_id: String, r: float) -> void:
		if not is_equal_approx(signf(r),signf(rate)) and r!=0:stopped = false
		rate = r
	func kit_status(_id: String) -> String:return "stop" if stopped and rate!=0 else ""
	func kit_value(id: String) -> float:
		match id:
			"sel":return notch
			"slide":return g
			"wheel":return w
			"clamp":return 1.0 if closed else 0.0
		return 0.0
	func kit_goal(id: String, value: float) -> void:
		if id=="slide":g_goal = clampf(value,0,1)
		elif id=="wheel":w_goal = value
	func kit_set(_id: String, close: bool) -> String:
		if refuse_clamp:return "The clamp is locked."
		closed = close;return ""
	func kit_select(_id: String, n: int) -> String:notch_goal = n;return ""
	func kit_lamp(id: String) -> int:
		if id=="jog" and not blocked_reason.is_empty():return -1
		return 1 if id=="jog" and (x<=0.0 or x>=1.0) else 0
	func action_error(action: String) -> String:return kit_error(action.trim_prefix("kit:"),0)
	func controls() -> Array[Dictionary]:return kit.controls()
	func physics(delta: float) -> void:
		moving = false;blocked_reason = ""
		if rate!=0 and not stopped:
			if blocked:blocked_reason = "Step out of the travel area.";moving = true
			else:
				var before := x
				x = clampf(x+rate*.5*delta,0,1);moving = not is_equal_approx(before,x)
				if (rate>0 and x>=1.0) or (rate<0 and x<=0.0):stopped = true
		if notch_goal>=0:
			notch = move_toward(notch,notch_goal,2.0*delta);moving = true
			if is_equal_approx(notch,notch_goal):notch_goal = -1
		if g_goal>=0 and not is_equal_approx(g,g_goal):g = move_toward(g,g_goal,3.0*delta);moving = true
		if w_goal>=0 and not is_equal_approx(w,w_goal):w = move_toward(w,clampf(w_goal,0,.3),1.0*delta);moving = not is_equal_approx(w,w_goal)
	func capture() -> Dictionary:return {"x":x,"notch":notch,"g":g,"w":w,"closed":closed}
	func apply(data: Dictionary) -> void:x = data.x;notch = data.notch;g = data.g;w = data.w;closed = data.closed

class Fixture extends Node3D:
	const REACH = 2.35
	const WORLD_MASK = 1
	var started = true
	var paused = false
	var automated_test = true
	var scripted_controls = {}
	var target = {}
	var hud = Hud.new()
	var player_controller = Look.new()
	var automation = Automation.new()
	var jump_requested = false
	var jump_held = false
	var camera = Camera3D.new()
	var player = CharacterBody3D.new()
	var bodies = {}
	var components = {"held_body":null}
	var targeting
	var desktop_input
	var machine
	var primitives = preload("res://scripts/primitives.gd").new()
	func material(color: Color, metal: float = 0.0, emissive: bool = false) -> Material:return primitives.material(color,metal,emissive)
	func box(parent: Node3D, at: Vector3, size: Vector3, mat: Material, solid: bool = false) -> MeshInstance3D:return primitives.box(parent,at,size,mat,solid)
	func interact(_shift):pass
	func set_paused(value):paused = value
	## The equipment part of targeting.update_target: a kit handle in hand keeps
	## the aim; otherwise the best-aimed control within its radius.
	func _update_target() -> void:
		var held: Dictionary = desktop_input.held_control()
		if held.has("kit"):target = held.kit.entry_for(str(held.kit_id));return
		target = {}
		var best := INF
		for entry in machine.controls():
			var score: float = targeting.aim_score(entry.point,entry.radius)
			if score<best:best = score;target = entry
		targeting.offered_key = "Hold E" if not target.is_empty() and machine.action_error(target.action).is_empty() else ""
	func _physics_process(delta: float) -> void:
		desktop_input.physics(delta)
		machine.physics(delta)

var game: Fixture
var machine: Dummy
var kit
var driver

func _initialize() -> void:call_deferred("run")

func run() -> void:
	# Nothing here collides: the physics server stays idle (under heavy machine
	# load its job system once stalled this fixture), frames still tick.
	PhysicsServer3D.set_active(false)
	game = Fixture.new();root.add_child(game)
	game.player_controller.game = game;game.automation.game = game
	game.add_child(game.player);game.player.add_child(game.camera);game.camera.position.y = 1.63;game.camera.current = true
	game.targeting = preload("res://scripts/targeting.gd").new(game)
	game.desktop_input = preload("res://scripts/desktop_input.gd").new(game)
	machine = Dummy.new();machine.equipment_id = "dummy";game.add_child(machine);machine.game = game;game.machine = machine
	kit = RigControls.new();machine.add_child(kit);kit.setup(game,machine);machine.kit = kit
	var toward := Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT)
	kit.add({"id":"jog","type":"jog","label":"Jog","mount":machine,"at":Vector3(-1.6,.62,-1),"lamp":Vector3(-1.6,1.2,-1),"stand":Vector3(-1.6,.05,-.2)})
	kit.add({"id":"sel","type":"selector","label":"Selector","mount":machine,"at":Vector3(-.8,.62,-1),"notches":[{"angle":-20.0},{"angle":0.0},{"angle":20.0}],"stand":Vector3(-.8,.05,-.2)})
	kit.add({"id":"slide","type":"grab","label":"Slide","mount":machine,"at":Vector3(0,1.0,-1),"path":[Vector3(-.15,0,0),Vector3(.15,0,0)],"weight":"light","lock":1.0,"stand":Vector3(0,.05,-.25)})
	kit.add({"id":"wheel","type":"wheel","label":"Wheel","mount":machine,"at":Vector3(.8,1.05,-1),"radius":.2,"units_per_turn":.1,"clockwise":1.0,
		"range":[0.0,.3],"detents":[.1],"settle":[0.0,.1,.3],"stand":Vector3(.8,.05,-.25)})
	kit.add({"id":"clamp","type":"toggle","label":"Clamp","mount":machine,"at":Vector3(1.6,1.1,-1),"basis":toward,"open":0.0,"closed":110.0,"length":.3,"stand":Vector3(1.6,.05,-.4)})
	driver = PlayerDriver.new(game)
	await frames(2)
	await jog_lever()
	await selector()
	await grab_handle()
	await wheel()
	await toggle()
	var before: Dictionary = machine.capture();machine.apply(before)
	expect(machine.capture()==before and not machine.moving,"the dummy's state round-trips and nothing moves at rest")
	var failed := checks.filter(func(c):return not c.passed).size()
	print("RIG_CONTROL_KIT ","PASS " if failed==0 else "FAIL ",checks.size()," checks")
	quit(1 if failed else 0)

# ------------------------------------------------------------------ helpers
## Stands at the handle's stand, aims at its grip; true when it is the aimed
## target with Hold E offered (or, `refused`, with no key).
func aim(id: String, at: Vector3 = Vector3.INF, refused: bool = false) -> bool:
	driver.stage_pose("stand for "+id,kit.stand(id) if at==Vector3.INF else at)
	await frames(1)
	driver.look(kit.grip_point(id))
	var ok: bool = game.target.get("kit_id","")==id and (game.targeting.offered_key=="" if refused else game.targeting.offered_key=="Hold E")
	expect(ok,id+": aimed from its stand ("+str(game.target.get("kit_id",""))+", "+game.targeting.offered_key+")")
	return ok

func press() -> void:
	driver.key(KEY_E);await frames(1)

func release() -> void:
	driver.key(KEY_E,false);await frames(1)

## Moves the aim to `point` over `steps` frames, as a player looks there.
func sweep_to(point: Vector3, steps: int = 6) -> void:
	var start: Vector3 = game.camera.global_position-game.camera.global_basis.z*game.camera.global_position.distance_to(point)
	for step in range(1,steps+1):
		driver.look(start.lerp(point,float(step)/steps))
		await frames(1)

func knob(id: String) -> Vector3:return kit.grip_point(id)
func frame(id: String) -> Basis:return kit.parts[id].root.global_basis
func cue(id: String, sound: String) -> int:return int(kit.cues(id).get(sound,0))
func settle(limit: int = 90) -> void:
	for tick in limit:
		await frames(1)
		if not machine.moving and kit.held_id().is_empty():return

# ------------------------------------------------------------------ jog lever
func jog_lever() -> void:
	if not await aim("jog"):return
	expect(game.target.verb=="Move" and game.target.label=="Jog","jog: the prompt names it with the verb Move")
	var right: Vector3 = frame("jog").x
	# A partial throw creeps.
	machine.x = .5
	await press()
	expect(not game.desktop_input.held_control().is_empty(),"jog: E takes the lever")
	await sweep_to(knob("jog")+right*.1,4)
	await frames(20)
	var creep: float = machine.x-.5
	var partial: float = absf(kit.live.jog.theta)/25.0
	expect(creep>0 and partial>.15 and partial<.9,"jog: a partial throw (%.2f) creeps the machine forward %.3f"%[partial,creep])
	# Full throw latches: look away and the machine runs on.
	await sweep_to(knob("jog")+right*.6,6)
	await frames(4)
	expect(kit.grab.latched==1,"jog: at full throw the lever latches")
	var latched_x: float = machine.x
	driver.look(knob("jog")+Vector3(0,2.5,-1.5))
	await frames(15)
	expect(machine.x>latched_x+.05,"jog: latched, the machine runs on while you look away (%.3f -> %.3f)"%[latched_x,machine.x])
	expect(creep/20.0<(machine.x-latched_x)/15.0,"jog: full throw runs faster than the creep")
	# The stop: the machine halts and the lever kicks back.
	for tick in 90:
		await frames(1)
		if kit.grab.get("spent",false):break
	expect(machine.x>=1.0 and kit.grab.get("spent",false) and cue("jog","clunk")>=2 and machine.rate==0,"jog: at its stop the machine halts, the lever kicks back with a clunk")
	await release()
	await frames(12)
	expect(absf(kit.live.jog.theta)<.01 and not machine.moving,"jog: let go, the lever stands at centre and nothing moves")
	expect(kit.parts.jog.lamp_state==1,"jog: its lamp is green at the stop")
	# An end stop clacks without a reason.
	var toasts: int = game.hud.messages.size()
	if not await aim("jog"):return
	await press();await sweep_to(knob("jog")+right*.5,5);await frames(3)
	expect(machine.x>=1.0 and absf(kit.live.jog.theta)<=3.01 and cue("jog","clack")>=1 and game.hud.messages.size()==toasts,"jog: at the end the lever clacks 3° and shows no reason")
	await release();await frames(10)
	# The other side: from behind the lever, pull it back the same world way.
	if not await aim("jog",Vector3(-1.6,.05,-1.8)):return
	await press();await sweep_to(knob("jog")-right*.6,6);await frames(20)
	expect(machine.x<.95 and machine.rate<0,"jog: grabbed from behind, it runs back (x %.2f)"%machine.x)
	# Let go mid-way: it springs back and the machine ramps down and stops where it is.
	await release()
	var after_release: float = machine.x
	await frames(30)
	expect(machine.rate==0 and absf(kit.live.jog.theta)<.01 and machine.x<after_release and machine.x>after_release-.1 and not machine.moving,"jog: let go mid-way, the lever springs back; the machine ramps down and stays (%.3f)"%machine.x)
	expect(game.hud.messages.size()==toasts,"jog: nothing toasted on the way")
	# Along the path: from the lever's side, looking along its throw; a step moves the hand.
	if not await aim("jog",Vector3(-2.35,.05,-1.0)):return
	var held_at: float = machine.x
	await press();await frames(2)
	driver.stage_pose("a step toward the lever along its throw",Vector3(-2.0,.05,-1.0));await frames(25)
	expect(machine.x>held_at,"jog: looking along its throw, a step forward pushes it (%.3f -> %.3f)"%[held_at,machine.x])
	await release();await frames(25)
	# An interlock: one way locked clacks and gives its reason once.
	machine.x = .5;machine.stopped = false
	machine.lock_dir = 1
	if not await aim("jog"):return
	await press();await sweep_to(knob("jog")+right*.6,6);await frames(10)
	var x_locked: float = machine.x
	expect(game.hud.messages.count("Locked.")==1 and cue("jog","clack")>=2 and absf(kit.live.jog.theta)<=3.01,"jog: a locked way clacks and says why once")
	await release();await frames(10)
	expect(machine.x==x_locked,"jog: locked, nothing moved")
	# Both ways locked: the prompt refuses and E takes nothing.
	machine.lock_dir = 2
	if not await aim("jog",Vector3.INF,true):return
	await press()
	expect(game.desktop_input.held_control().is_empty(),"jog: refused both ways, E takes nothing")
	await release()
	machine.lock_dir = 0
	# An obstruction pauses it (red lamp) and it resumes while still held.
	machine.blocked = true
	if not await aim("jog"):return
	await press();await sweep_to(knob("jog")-right*.6,6);await frames(12)
	var paused_at: float = machine.x
	await frames(10)
	expect(machine.x==paused_at and kit.parts.jog.lamp_state==-1,"jog: obstructed, the machine pauses with the lever thrown and the lamp red")
	machine.blocked = false
	await frames(10)
	expect(machine.x<paused_at,"jog: cleared, it resumes while still held")
	# Walking out of reach lets go.
	driver.stage_pose("walked away from the lever",Vector3(-1.6,.05,3.0));await frames(25)
	var slipped_at: float = machine.x
	await frames(10)
	expect(kit.grab.get("spent",false) and machine.rate==0 and machine.x==slipped_at,"jog: out of reach the hand slips off and the machine stops")
	await release();await frames(5)

# ------------------------------------------------------------------ selector
func selector() -> void:
	if not await aim("sel"):return
	var right: Vector3 = frame("sel").x
	await press();await sweep_to(knob("sel")+right*.4,6);await frames(8)
	await release()
	expect(machine.notch_goal==2 or is_equal_approx(machine.notch,2.0),"selector: let go in the right notch, the machine drives there")
	await settle()
	expect(is_equal_approx(machine.notch,2.0) and not machine.moving,"selector: it arrives and stops")
	# A locked notch blocks the lever at its gate edge; it seats in the nearest allowed notch.
	machine.locked_notch = 0
	var toasts: int = game.hud.messages.size()
	if not await aim("sel"):return
	await press();await sweep_to(knob("sel")-right*.6,8);await frames(20)
	var held_theta: float = kit.live.sel.theta
	expect(held_theta>-20.0*.6-.5 and cue("sel","clack")>=1 and game.hud.messages.size()==toasts+1,"selector: the locked notch stops the lever at the gate edge (%.1f°) and says why"%held_theta)
	await release();await settle()
	expect(is_equal_approx(machine.notch,1.0),"selector: let go, it seats in the nearest allowed notch")
	machine.locked_notch = -1

# ------------------------------------------------------------------ grab handle
func grab_handle() -> void:
	if not await aim("slide"):return
	var along: Vector3 = frame("slide").x
	await press();await sweep_to(knob("slide")+along*.4,8);await frames(20)
	expect(machine.g>=.99 and cue("slide","clunk")>=1,"grab: the part follows the hand and clicks into its lock (%.2f)"%machine.g)
	await release();await frames(5)
	expect(machine.g>=.99 and not machine.moving,"grab: let go, it stays")
	if not await aim("slide"):return
	await press();await sweep_to(knob("slide")-along*.4,8);await frames(20);await release()
	expect(machine.g<=.01,"grab: pulled back to its other end")
	# Not lined up: the pin stops on the bore's face with a clack and one reason.
	machine.misaligned = true
	if not await aim("slide"):return
	await press();await sweep_to(knob("slide")+along*.4,8);await frames(10)
	expect(machine.g<=.011 and cue("slide","clack")>=1 and game.hud.messages.count("Line up the bore first.")==1,"grab: misaligned, it stops at the bore's face (%.3f) and says why"%machine.g)
	await release()
	machine.misaligned = false

# ------------------------------------------------------------------ wheel
## The wheel's on-screen radius, for circling the mouse along its rim.
func rim_px() -> float:
	var root: Transform3D = kit.parts.wheel.root.global_transform
	return game.camera.unproject_position(root.origin).distance_to(game.camera.unproject_position(root*Vector3(0,.17,0)))

## Circles the mouse from where the hand is on the rim now.
func spin(turns: float, steps_per_turn: int) -> void:
	var hub: Vector2 = game.camera.unproject_position(kit.parts.wheel.root.global_position)
	var at: Vector2 = kit.grab.get("cursor",hub+Vector2(0,-1))-hub
	await driver.circle(turns,maxf(at.length(),rim_px()*.6),steps_per_turn,at.angle())

func wheel() -> void:
	if not await aim("wheel"):return
	expect(game.target.verb=="Turn" and game.target.get("input","")=="spin","wheel: the prompt offers Turn, a spin")
	var view: Basis = game.camera.global_basis
	await press()
	expect(game.desktop_input.dragging() and game.hud.grip.x>=0,"wheel: E holds the view and shows the grip ring")
	await spin(1.03,80)
	await frames(10)
	expect(game.camera.global_basis.is_equal_approx(view),"wheel: circling the mouse does not turn your view")
	expect(is_equal_approx(machine.w,.1) and cue("wheel","clunk")>=1,"wheel: one turn clockwise winds it 0.1 into its detent (%.3f)"%machine.w)
	var ticks_before: int = cue("wheel","tick")
	await spin(1.0,80);await frames(10)
	expect(machine.w>.1 and machine.w<.2 and cue("wheel","tick")>ticks_before+4,"wheel: pushed on, it breaks out of the detent and ratchets on (%.3f)"%machine.w)
	var at_turn: float = machine.w
	await spin(-.5,80);await frames(10)
	expect(machine.w<at_turn-.02,"wheel: anticlockwise turns it back (%.3f)"%machine.w)
	# A small circle anywhere on screen, away from the hub, is one turn too.
	var before_small: float = machine.w
	await driver.circle(1.0,25.0,80,0.0);await frames(10)
	expect(absf(machine.w-before_small-.1)<.01,"wheel: one small mouse circle off the hub winds it one turn (%.3f)"%(machine.w-before_small))
	# A back-and-forth wiggle turns nothing.
	var before_wiggle: float = machine.w
	for k in 12:
		for dx in [30.0,-30.0]:
			var e := InputEventMouseMotion.new();e.relative = Vector2(dx,0);game.automation.send(e);await frames(1)
	await frames(6)
	expect(absf(machine.w-before_wiggle)<.002,"wheel: a side-to-side wiggle does not turn it (%.4f)"%(machine.w-before_wiggle))
	await release()
	expect(not game.desktop_input.dragging() and game.hud.grip.x<0,"wheel: let go of E, the view is yours again")
	await settle()
	var resting: float = machine.w
	await frames(10)
	expect(machine.w==resting and not machine.moving,"wheel: let go, it stays put (%.3f)"%machine.w)
	# Fast spin covers more per turn than a slow one.
	if not await aim("wheel"):return
	await press()
	var slow_from: float = machine.w
	await spin(-.5,80);await frames(6)
	var slow: float = slow_from-machine.w
	var fast_from: float = machine.w
	await spin(-.5,12);await frames(6)
	var fast: float = fast_from-machine.w
	expect(fast>slow*1.3,"wheel: spun fast it travels further per turn (%.3f vs %.3f)"%[fast,slow])
	# At its end it stops hard.
	await spin(3.0,16);await frames(20)
	expect(is_equal_approx(machine.w,.3),"wheel: it stops hard at the end of its travel (%.3f)"%machine.w)
	await release();await settle()
	# Refused: ten degrees of free play, a clack and one reason.
	machine.refuse_wheel = true
	if not await aim("wheel"):return
	var locked_at: float = machine.w
	await press();await spin(-.5,40);await frames(10)
	expect(absf(machine.w-locked_at)<=.0031 and cue("wheel","clack")>=1 and game.hud.messages.count("The wheel is locked.")==1,"wheel: locked, it gives a little and clacks, saying why once (%.4f)"%(machine.w-locked_at))
	await release();await settle()
	machine.refuse_wheel = false
	# Let go near a stop, it settles exactly onto it.
	if not await aim("wheel"):return
	await press();await spin(-.03,100);await frames(6);await release();await settle()
	expect(is_equal_approx(machine.w,.3),"wheel: let go within 8 mm of a stop, it settles onto it (%.4f)"%machine.w)

# ------------------------------------------------------------------ toggle
func toggle() -> void:
	if not await aim("clamp"):return
	expect(game.target.verb=="Close","toggle: open, the prompt offers Close")
	var down: Vector3 = kit.parts.clamp.root.global_position+frame("clamp").x*.32+Vector3(0,-.12,0)
	await press();await sweep_to(down,10);await frames(30)
	expect(machine.closed and cue("clamp","snap")>=1,"toggle: pulled down, it snaps shut over centre")
	await release();await frames(15)
	expect(machine.closed and kit.live.clamp.p>=.99,"toggle: let go, it stays shut")
	# Let go before it breaks: it springs back shut.
	if not await aim("clamp"):return
	expect(game.target.verb=="Open","toggle: shut, the prompt offers Open")
	var grip: Vector3 = knob("clamp")
	await press();await sweep_to(grip+Vector3(0,.025,0),4);await frames(8)
	var part: float = kit.live.clamp.p
	await release();await frames(15)
	expect(machine.closed and part<1.0 and part>.8 and kit.live.clamp.p>=.99,"toggle: lifted a little (%.2f) and let go, it springs back shut"%part)
	# Lifted hard it breaks over centre and opens.
	if not await aim("clamp"):return
	var up: Vector3 = kit.parts.clamp.root.global_position+Vector3(0,.32,0)+frame("clamp").x*.05
	await press();await sweep_to(up,10);await frames(40)
	expect(not machine.closed and cue("clamp","snap")>=2,"toggle: lifted hard, it breaks over centre and opens")
	await release();await frames(15)
	expect(kit.live.clamp.p<=.01,"toggle: open, the handle stands up")
	# Refused: 3 degrees of play, a clack, one reason.
	machine.refuse_clamp = true
	if not await aim("clamp",Vector3.INF,true):return
	machine.refuse_clamp = false
	if not await aim("clamp"):return
	await press()
	machine.refuse_clamp = true
	await sweep_to(down,10);await frames(10)
	expect(not machine.closed and kit.live.clamp.p<=.036 and cue("clamp","clack")>=1 and game.hud.messages.count("The clamp is locked.")==1,"toggle: locked while held, it moves 3° and clacks, saying why once")
	await release()
	machine.refuse_clamp = false

