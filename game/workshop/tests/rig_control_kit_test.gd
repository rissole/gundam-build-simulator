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
## break and spring-back; a ring's hauls, hold and stops; and a chain hauled and
## run back, its stop and its one-way lock. Stepping is a staged move (no floor here).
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
	var keys = {}
	func movement_pressed(code):return keys.get(code,false)
	func look(relative):
		game.player.rotate_y(-relative.x*LOOK)
		game.camera.rotation.x = clampf(game.camera.rotation.x-relative.y*LOOK,-1.35,1.35)

class Automation extends RefCounted:
	var game
	func send(event):
		if event is InputEventKey:game.player_controller.keys[event.physical_keycode] = event.pressed
		game.desktop_input.handle(event)
	func refresh_target():game._update_target();return game.target
	func place_player(at: Vector3, yaw: float = NAN):
		game.player.global_position = at
		if not is_nan(yaw):game.player.rotation.y = yaw

## The dummy machine: every value moves only in its own physics, at its own
## speed, toward what the kit asked; `blocked` pauses it (an obstruction).
class Dummy extends WorkshopEquipment:
	var kit
	var moving := false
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
	## The ring's degrees and the chain's load (0..1), their rates, the way each is locked.
	var turned := 0.0
	var turning := 0.0
	var load := 0.0
	var hauling := 0.0
	var way_locked := {"ring":0,"chain":0}
	## The row's latches over, and the ram's work: how far it is in, and why not.
	var row := 0
	var row_locked := -1
	var driven := 0.0
	var ram_locked := ""
	var ram_way := ""
	var blows: Array = []
	func kit_gap(_id: String) -> float:return .04
	func kit_way(_id: String, _from: float, _to: float) -> String:return ram_way
	func kit_strike(_id: String, power: float) -> bool:
		blows.append(power);driven += .1*power;return power>.05
	func kit_error(id: String, d: int) -> String:
		match id:
			"row":return "The row is locked." if row_locked==row else ""
			"ram":return ram_locked
			"ring","chain":return "The %s is locked."%id if d!=0 and way_locked[id]==d else ""
			"jog":
				if d==0:return "" if kit_error(id,1).is_empty() or kit_error(id,-1).is_empty() else kit_error(id,1)
				if d>0 and x>=1.0:return "At the far end."
				if d<0 and x<=0.0:return "At the near end."
				return "Locked." if lock_dir==d or lock_dir==2 else ""
			"sel":return "That notch is locked." if d>0 and d-1==locked_notch else ""
			"slide":return "Line up the bore first." if d>0 and misaligned else ""
			"wheel":return "The wheel is locked." if refuse_wheel and d!=0 else ""
			"clamp","latch":return "The clamp is locked." if refuse_clamp else ""
		return ""
	func kit_at_end(id: String, d: int) -> bool:
		if id=="chain":return load>=1.0 if d>0 else load<=0.0
		return id=="jog" and ((d>0 and x>=1.0) or (d<0 and x<=0.0))
	func kit_rate(id: String, r: float) -> void:
		if id=="ring":turning = r;return
		if id=="chain":hauling = r;return
		if not is_equal_approx(signf(r),signf(rate)) and r!=0:stopped = false
		rate = r
	func kit_status(id: String) -> String:
		if id=="chain":return "stop" if hauling!=0 and kit_at_end(id,int(signf(hauling))) else ""
		return "stop" if stopped and rate!=0 else ""
	func kit_value(id: String) -> float:
		match id:
			"ring":return turned
			"chain":return load
			"sel":return notch
			"row":return row
			"slide":return g
			"wheel":return w
			"clamp","latch":return 1.0 if closed else 0.0
		return 0.0
	func kit_goal(id: String, value: float) -> void:
		if id=="slide":g_goal = clampf(value,0,1)
		elif id=="wheel":w_goal = value
	func kit_set(id: String, close: bool) -> String:
		if id=="row":row += 1;return ""
		if refuse_clamp:return "The clamp is locked."
		closed = close;return ""
	func kit_select(_id: String, n: int) -> String:notch_goal = n;return ""
	func kit_lamp(id: String) -> int:
		if id=="jog" and not blocked_reason.is_empty():return -1
		return 1 if id=="jog" and (x<=0.0 or x>=1.0) else 0
	func action_error(action: String) -> String:return kit_error(action.trim_prefix("kit:"),0)
	func controls() -> Array[Dictionary]:return kit.controls()
	func physics(delta: float) -> void:
		moving = turning!=0 or hauling!=0;blocked_reason = ""
		turned = clampf(turned+turning*20.0*delta,0,90)
		load = clampf(load+hauling*.5*delta,0,1)
		if rate!=0 and not stopped:
			if blocked:blocked_reason = "Step back";moving = true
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

## The two controls carried by the pressure door have no duplicate kit
## handle. The input case uses the actual build. Here check both releases.
func door_stops() -> void:
	var lean = RigControls.WORK.lean.new()
	for stop in 3:
		for i in 14:lean.tick(1.0/60,1)
		for i in 24:lean.tick(1.0/60,0)
		expect(lean.index==stop+1 and lean.gap==lean.REST[stop+1],"Lean catches at coil "+str(stop+1))
	for i in 200:lean.tick(1.0/60,-1)
	expect(lean.index==2,"pulling back releases one coil without a jump")
	var shove = RigControls.WORK.shove.new()
	shove.pull(100)
	shove.tick(.1,true)
	var angle: float = shove.angle
	shove.tick(.1,false)
	expect(shove.angle<angle and shove.speed<0,"the heavy door coasts after release")
	shove.angle = 5.0
	shove.tick(.1,false)
	expect(shove.angle>3.7,"the final ten degrees are damped")
	shove.pull(-50)
	shove.tick(.1,true)
	expect(shove.angle>5,"a reverse shove opens the door")
	var lever = RigControls.WORK.haul.new()
	lever.pull(95)
	for i in 60:lever.tick(1.0/60,true)
	for i in 32:lever.tick(1.0/60,false)
	expect(lever.angle==0 and not lever.home,"released before centre the lever springs up")
	lever.pull(250)
	for i in 100:lever.tick(1.0/60,true)
	for i in 12:lever.tick(1.0/60,false)
	expect(lever.angle==112.5 and lever.home,"the spring finishes a throw past centre")

func run() -> void:
	door_stops()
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
	kit.add({"id":"ring","type":"ring","label":"Ring","mount":machine,"at":Vector3(4,1.15,-1),"radius":.1,"speed":20.0,"range":[0.0,90.0],
		"detent":{"mount":machine,"at":Vector3(3.57,1.62,-1.13)},"keep":func():return [Vector3(4,1.9,-3),Vector3(4,.4,-3)],"stand":Vector3(3.2,.05,-.1)})
	kit.add({"id":"chain","type":"chain","label":"Chain","mount":machine,"at":Vector3(6,2.1,-1),"side":-1.0,"drop":1.44,"hands":[.36,1.26],
		"per_unit":2.6,"hauls":1,"lamp":Vector3(6.4,1.5,-1.3),"lamp_normal":Vector3.BACK,"stand":Vector3(5.8,.05,-.2)})
	# Hung overhead, as under a standing beam: open it hangs down, closed it
	# points back at the player.
	kit.add({"id":"latch","type":"throw","label":"Latch","mount":machine,"at":Vector3(8,2.25,-1),"basis":Basis(Vector3.BACK,Vector3.DOWN,Vector3.RIGHT),
		"radius":.16,"lamp":true,"stand":Vector3(8,.05,-.1)})
	kit.add({"id":"row","type":"clatter","label":"Row","mount":machine,"at":Vector3(11,1.1,-1),"radius":.14,"lamp":true,"stand":Vector3(11,.05,-.1)})
	kit.add({"id":"ram","type":"ram","label":"Ram","mount":machine,"at":Vector3(14,2.4,-1.6),"radius":.16,"lamp":true,"stand":Vector3(14.42,.05,-.45)})
	driver = PlayerDriver.new(game)
	await frames(2)
	await jog_lever()
	await selector()
	await grab_handle()
	await wheel()
	await toggle()
	await throw_handle()
	await ring()
	await chain()
	await clatter()
	await ram()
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

# ------------------------------------------------------------- throw handle
## Mouse motion of `px` down the screen over 12 frames, then `rest` more.
func heave(px: float, rest: int = 30) -> void:
	for step in 12:
		var event := InputEventMouseMotion.new();event.relative = Vector2(0,px/12)
		game.automation.send(event);await frames(1)
	await frames(rest)

func throw_handle() -> void:
	machine.closed = true
	await frames(30)
	var live: Dictionary = kit.live.latch
	expect(live.p==1.0,"throw: at rest it stands where its machine says")
	if not await aim("latch"):return
	expect(game.target.verb=="Open","throw: shut, the prompt offers Open")
	var high: float = knob("latch").y;var view: Basis = game.camera.global_basis
	await press();await heave(120)
	var part: float = live.p
	expect(machine.closed and part<.9 and part>.5 and knob("latch").y<high-.02,"throw: pulled down short of its centre it only strains (%.2f)"%part)
	expect(game.camera.global_basis.is_equal_approx(view),"throw: the view holds while the mouse pulls")
	expect(game.hud.grip.x>0,"throw: the grip shows on the bar")
	await release();await frames(20)
	expect(machine.closed and live.p==1.0 and cue("latch","clunk")>=1 and cue("latch","kick")==0,"throw: let go, the spring takes it back")
	expect(game.hud.grip.x<0,"throw: the grip is gone")
	# Over the centre it goes by itself: snap, then a kick as it lands.
	if not await aim("latch"):return
	await press();await heave(320,60)
	expect(not machine.closed and live.p==0.0 and cue("latch","snap")==1 and cue("latch","kick")==1,"throw: over centre it snaps open and kicks its stop once")
	expect(high-knob("latch").y>.3,"throw: open, the bar hangs down")
	# Still in hand it does nothing more, either way: the mouse looks again.
	view = game.camera.global_basis
	await heave(-320)
	expect(not machine.closed and live.p==0.0,"throw: one throw a press")
	expect(game.camera.global_basis.z.angle_to(view.z)>.3,"throw: from the snap the view is free, E still down")
	await release()
	if not await aim("latch"):return
	expect(game.target.verb=="Close","throw: open, the prompt offers Close")
	# The wrong way: against its stop.
	await press();await heave(200)
	expect(live.p==0.0,"throw: pulled against its stop it stays")
	# From there the other way takes it over again.
	await heave(-320,60)
	expect(machine.closed and live.p==1.0,"throw: pushed up it closes")
	await release()
	# Refused: a few degrees of play, a clack, one reason.
	machine.refuse_clamp = true
	if not await aim("latch",Vector3.INF,true):return
	machine.refuse_clamp = false
	if not await aim("latch"):return
	await press()
	machine.refuse_clamp = true
	var said: int = game.hud.messages.count("The clamp is locked.")
	await heave(320)
	expect(machine.closed and live.p>=.95 and cue("latch","clack")>=1 and game.hud.messages.count("The clamp is locked.")==said+1,"throw: locked while held, it moves a few degrees and clacks, saying why once (%.2f)"%live.p)
	await release()
	machine.refuse_clamp = false;machine.closed = false
	await frames(30)

# ------------------------------------------------------------- clatter bar
func along(px: float, rest: int = 0) -> void:
	for step in 12:
		var event := InputEventMouseMotion.new();event.relative = Vector2(px/12,0)
		game.automation.send(event);await frames(1)
	await frames(rest)

func clatter() -> void:
	var bar = kit.own.row
	var tris := 0;var draws := 0
	for node in kit.parts.row.root.find_children("*","GeometryInstance3D",true,false):
		draws += 1
		tris += node.multimesh.mesh.get_faces().size()/3*node.multimesh.instance_count if node is MultiMeshInstance3D else node.mesh.get_faces().size()/3
	expect(tris<=1500 and draws<=4,"clatter: %d triangles in %d draws"%[tris,draws])
	if not await aim("row"):return
	expect(game.target.verb=="Pull","clatter: the prompt offers Pull")
	for end in [bar.start,bar.start+Vector3(bar.TRAVEL,0,.105)]:
		expect(game.camera.global_position.distance_to(kit.parts.row.root.global_transform*end)<2.35,"clatter: both ends of the bar are in reach from one stand")
	var view: Basis = game.camera.global_basis
	await press();await along(-200,10)
	expect(machine.row==0 and bar.x==0.0,"clatter: pulled the wrong way it stays")
	# Up to the first latch: it strains, and stays up.
	await along(75,6);await frames(8)
	expect(machine.row==0 and bar.x>.1,"clatter: a short pull stops short of the first latch (%.2f m)"%bar.x)
	await along(60,20)
	expect(machine.row==1 and cue("row","snap")==1 and bar.over[0]==1.0,"clatter: past it, that latch alone snaps over (%d, %s)"%[machine.row,bar.over])
	await release();await frames(40)
	expect(is_equal_approx(bar.x,bar.rest(1)) and machine.row==1,"clatter: let go, it rests at the next latch and the first stays over")
	# The rest in one pull, each with its own snap.
	if not await aim("row"):return
	await press()
	var at: Array = [];var ticks := 0
	while machine.row<4 and ticks<240:
		var was: int = machine.row
		await along(60);ticks += 12
		if machine.row!=was:at.append(ticks)
	expect(machine.row==4 and cue("row","snap")==4,"clatter: one pull throws the rest, a snap each (%d snaps, %s)"%[cue("row","snap"),at])
	print("CLATTER three latches in %.2f s"%(ticks/60.0))
	await frames(20)
	expect(is_equal_approx(bar.x,bar.TRAVEL) and game.hud.grip.x<0,"clatter: the grip runs to its stop and the hand is off it")
	view = game.camera.global_basis;await along(200)
	expect(game.camera.global_basis.z.angle_to(view.z)>.2,"clatter: from the last snap the view is free, E still down")
	await release()
	# The machine opens them: up they go, and the grip comes back.
	machine.row = 0;await frames(90)
	expect(bar.x==0.0 and Array(bar.over).all(func(p):return p==0.0),"clatter: opened again, the latches stand up and the grip runs back")
	# Refused at the second latch: one reason, the first stays over.
	machine.row_locked = 1
	if not await aim("row"):return
	await press();var said: int = game.hud.messages.count("The row is locked.")
	for k in 12:await along(60)
	expect(machine.row==1 and game.hud.messages.count("The row is locked.")==said+1,"clatter: held at a latch it says why once")
	await release();machine.row_locked = -1;machine.row = 2
	kit.own.row.pose(0.0)
	expect(is_equal_approx(bar.x,bar.rest(2)) and bar.over[1]==1.0 and bar.over[2]==0.0,"clatter: loaded, it stands as its machine says")
	machine.row = 0;await frames(60)

# -------------------------------------------------------------------- ram
func ram() -> void:
	var bar = kit.own.ram
	if not await aim("ram"):return
	expect(game.target.verb=="Swing","ram: the prompt offers Swing")
	await press();await frames(10)
	expect(bar.x==0.0,"ram: E alone moves nothing")
	driver.key(KEY_S);await frames(24)
	var feet: Vector3 = game.player.global_position
	driver.key(KEY_S,false);await frames(120)
	var weak: float = machine.blows[0] if not machine.blows.is_empty() else -1.0
	expect(machine.blows.size()==1 and weak<.5,"ram: a short draw lands one weak blow (%s)"%[machine.blows])
	expect(game.player.global_position.distance_to(feet)<.01,"ram: S draws, the feet stand")
	driver.key(KEY_S);await frames(110)
	expect(bar.x==-bar.DRAW,"ram: drawn right back it stays there")
	var low: float = kit.grip_point("ram").y
	driver.key(KEY_S,false);await frames(150)
	expect(machine.blows.size()==2 and machine.blows[1]>.95 and low>kit.grip_point("ram").y+.05,"ram: a whole swing lands full, down its arc (%s)"%[machine.blows])
	driver.key(KEY_S);await frames(40);await release();driver.key(KEY_S,false);await frames(150)
	expect(machine.blows.size()==2 and bar.still(),"ram: let go of E while drawn, it eases back without a blow")
	machine.ram_locked = "The ram is locked."
	if not await aim("ram",Vector3.INF,true):return
	machine.ram_locked = "";machine.ram_way = "Step back from the ram."
	if not await aim("ram"):return
	await press();driver.key(KEY_S);await frames(30)
	expect(bar.x>-.05 and game.hud.messages.count("Step back from the ram.")==1,"ram: with something in its way it stops and says why once")
	driver.key(KEY_S,false);await release();machine.ram_way = "";await frames(60)

# -------------------------------------------------------------------- ring
## Mouse motion of `degrees` of the ring's arc over 12 frames, then `settle` more.
func pull(degrees: float, rest: int = 100) -> void:
	for step in 12:
		var event := InputEventMouseMotion.new();event.relative = Vector2(0,degrees/.2/12)
		game.automation.send(event);await frames(1)
	await frames(rest)

## Mouse motion of `px` down the screen in one event, then 20 frames.
func nudge(px: float) -> void:
	var event := InputEventMouseMotion.new();event.relative = Vector2(0,px)
	game.automation.send(event);await frames(20)

func ring() -> void:
	if not await aim("ring"):return
	expect(game.target.verb=="Haul","ring: the prompt offers Haul")
	var pitch: float = game.camera.rotation.x;var yaw: float = game.player.rotation.y
	await press();await pull(30.0)
	expect(absf(machine.turned-30.0)<.2 and cue("ring","tick")>=3,"ring: a pull turns it as far as the hand went (%.2f)"%machine.turned)
	expect(absf(rad_to_deg(pitch-game.camera.rotation.x)-30.0/.2/3*rad_to_deg(LOOK))<.2 and game.player.rotation.y==yaw,"ring: the view follows by a third (%.2f degrees)"%rad_to_deg(pitch-game.camera.rotation.x))
	await pull(60.0)
	expect(absf(machine.turned-34.0)<.2,"ring: one haul is an arm's reach (%.2f)"%machine.turned)
	expect(game.hud.grip!=Vector2(-1,-1),"ring: the hand shows on its pin")
	# Let go while it still turns: it holds there.
	await pull(-20.0,4);await release()
	var held: float = machine.turned
	await frames(20)
	expect(machine.turned==held and held<34 and held>14 and machine.turning==0 and game.hud.grip==Vector2(-1,-1),"ring: let go midway, it holds (%.2f)"%held)
	# To the stop, past it, and back in one hold.
	machine.turned = 80.0;await frames(2)
	if not await aim("ring"):return
	var clunks: int = cue("ring","clunk")
	await press();await pull(20.0)
	expect(machine.turned==90.0 and cue("ring","clunk")==clunks+1,"ring: it lands on its stop with a clunk (%.3f)"%machine.turned)
	var clacks: int = cue("ring","clack")
	await pull(20.0,10)
	expect(cue("ring","clack")==clacks+1,"ring: pulled past the stop it clacks once")
	await pull(-23.0)
	expect(absf(machine.turned-70.0)<.5,"ring: pushed up in the same hold it turns back (%.2f)"%machine.turned)
	await release()
	# Locked one way: a clack and one reason, the other way free.
	machine.way_locked.ring = 1
	if not await aim("ring"):return
	await press();await pull(20.0,20)
	expect(absf(machine.turned-70.0)<.5 and game.hud.messages.count("The ring is locked.")==1,"ring: a locked way moves nothing and says why once")
	await pull(-15.0,60)
	expect(machine.turned<60,"ring: the free way still turns (%.2f)"%machine.turned)
	await release()
	machine.way_locked.ring = 0
	# Both stops: a hand that is not quite still leaves it there, and let go
	# just short of one it runs home, unless it is held up.
	for way in [1,-1]:
		var stop: float = 90.0 if way>0 else 0.0;var tag := "ring, stop at %d: "%stop
		machine.turned = stop-way*10.0;await frames(2)
		if not await aim("ring"):return
		await press();await pull(way*20.0)
		for px in [1.0,3.0,10.0]:
			await nudge(-way*px)
			expect(machine.turned==stop and machine.turning==0,tag+"%d px back, still held, it stays (%.3f)"%[px,machine.turned])
		await release();await frames(20)
		expect(machine.turned==stop and machine.turning==0,tag+"let go after that, it stays (%.3f)"%machine.turned)
		for locked in [false,true]:
			machine.turned = stop-way*10.0;await frames(2)
			if not await aim("ring"):return
			var landed: int = cue("ring","thud")
			await press();await pull(way*20.0,0)
			for k in 60:
				if absf(machine.turned-stop)<2.5:break
				await frames(1)
			if locked:machine.way_locked.ring = way
			await release()
			var short: float = absf(machine.turned-stop)
			await frames(20)
			if locked:expect(short>0 and absf(machine.turned-stop)>0 and machine.turning==0,tag+"let go %.2f short and held up, it rests there (%.2f)"%[short,machine.turned])
			else:expect(short>0 and machine.turned==stop and machine.turning==0 and cue("ring","thud")==landed+1,tag+"let go %.2f short, it runs home (%.3f)"%[short,machine.turned])
			machine.way_locked.ring = 0

# ------------------------------------------------------------------- chain
func haul(code: Key, ticks: int) -> void:
	driver.key(code);await frames(ticks)
	driver.key(code,false);await frames(1)

func chain() -> void:
	if not await aim("chain"):return
	expect(game.target.verb=="Haul","chain: the prompt offers Haul")
	await press()
	expect(game.desktop_input.standing(),"chain: E holds you where you stand")
	await frames(10)
	expect(machine.load==0.0,"chain: held without a key, nothing moves")
	var turned: Basis = kit.own.chain.wheel.basis
	await haul(KEY_S,40)
	var up: float = machine.load
	expect(up>.1 and cue("chain","tick")>=2 and not kit.own.chain.wheel.basis.is_equal_approx(turned),"chain: S hauls the load up and turns the wheel (%.3f)"%up)
	await frames(20);var rest: float = machine.load
	await frames(10)
	expect(machine.load==rest and game.desktop_input.standing(),"chain: the key let go, the load hangs still (%.3f)"%rest)
	await haul(KEY_W,15)
	expect(machine.load<rest,"chain: W runs it back (%.3f)"%machine.load)
	# Let go of the chain with the key still down: it holds at once.
	driver.key(KEY_S);await frames(15);await release()
	var held: float = machine.load
	await frames(20)
	expect(machine.load==held and machine.hauling==0 and not game.desktop_input.standing(),"chain: let go midway, the load holds (%.3f)"%held)
	driver.key(KEY_S,false)
	# Its stop: a thud and a clunk, then a clack for the next press.
	machine.load = .95;await frames(2)
	if not await aim("chain"):return
	var clacks: int = cue("chain","clack");var said: int = game.hud.messages.size()
	await press();await haul(KEY_S,60)
	expect(machine.load==1.0 and machine.hauling==0 and cue("chain","thud")==1 and cue("chain","clack")==clacks,"chain: a hard stop, once")
	await release()
	# Locked one way: one reason a press, the other way free.
	machine.load = .5;machine.way_locked.chain = 1;await frames(2)
	if not await aim("chain"):return
	await press();await haul(KEY_S,20)
	expect(machine.load==.5 and game.hud.messages.size()==said+1 and game.hud.messages[-1]=="The chain is locked.","chain: a locked way moves nothing and says why once")
	await haul(KEY_W,20)
	expect(machine.load<.5,"chain: the free way still runs (%.3f)"%machine.load)
	await release()
	machine.way_locked.chain = 0
	# Walked up to with W down: that press never hauls; S does, and W again once
	# it was let go.
	machine.load = .5;await frames(2)
	if not await aim("chain"):return
	driver.key(KEY_W);await press();await frames(20)
	expect(machine.load==.5 and machine.hauling==0 and game.desktop_input.standing(),"chain: W already down when E takes hold runs nothing (%.3f)"%machine.load)
	await haul(KEY_S,20);await frames(30)
	var lifted: float = machine.load
	await frames(10)
	expect(lifted>.5 and machine.load==lifted and machine.hauling==0,"chain: S hauls past that W, and its release does not wake it (%.3f, %.3f)"%[lifted,machine.load])
	driver.key(KEY_W,false);await frames(2)
	await haul(KEY_W,20)
	expect(machine.load<lifted,"chain: W pressed again runs it back (%.3f)"%machine.load)
	await release()
