extends "res://tests/kit/harness.gd"
## Scripted playthrough of the orientation room (diagnostic; explicit request
## only). A fresh workshop is played to the hangar floor through real desktop
## input alone: W and mouse look to walk, E, clicks, number keys and drags. No
## teleports, equipment requests, model calls or supplied parts. The script reads
## where things are (control, bin, stand and slot points) the way a player sees
## them, and reads state only for its log. Each beat logs PASS or STUCK and the
## run carries on where it can; the HUD, step panel and cue are logged at every
## aim, so the transcript doubles as a player-text audit (AGENTS.md).
##
## Headless by default. Rendered (explicit request only; opens a window):
##   ./play.command --fixed-fps 60 --resolution 1280x720 --script tests/orientation_playthrough_test.gd -- --render
## also saves the player's view at each beat and key moment to
## verification/orientation-playthrough/<timestamp>/NN-name.png with an index.md.
const EVIDENCE = "res://verification/orientation-playthrough.json"
const ManualObjectives = preload("res://scripts/manual_objectives.gd")
const STALL_TICKS = 60

var game: Node
var driver
var room
var spec: Dictionary
var floor_y := 0.0
var beats: Array[Dictionary] = []
var current: Dictionary = {}
var lines: Array[String] = []
var halted := false
# Measures.
var ticks := 0
var walked := 0.0
var last_position := Vector3.ZERO
var inputs := {"E":0,"clicks":0,"drags":0,"number keys":0,"other keys":0,"look motions":0}
var refusals: Array[Dictionary] = []
var stalls: Array[Dictionary] = []
var falls: Array[Dictionary] = []
var step_us: Array[int] = []
var last_us := 0
var pressing_w := false
var expect_block := false
var window: Array[Vector3] = []
var stalled := false
var airborne := 0
var airborne_from := 0.0
var last_toast_time := 0.0
var start_frame := 0
# Rendered mode.
var render := false
var shots_dir := ""
var shots: Array[Dictionary] = []

func _initialize() -> void:call_deferred("run")

func say(text: String) -> void:
	lines.append(text)
	print(text)

func sim() -> float:
	return (Engine.get_physics_frames()-start_frame)/60.0

# --- Measured time ---------------------------------------------------------

func tick(count: int = 1) -> void:
	for i in range(count):
		await physics_frame
		_sample()

## Every physics frame is timed on its own, so waits inside the input driver
## (a drag, a walk) don't fold several frames into one "step".
func _frame_time() -> void:
	var now := Time.get_ticks_usec()
	if last_us > 0:
		step_us.append(now-last_us)
		if now-last_us > 50000:say("    HITCH %.0f ms during '%s' at %s" % [(now-last_us)/1000.0,current.get("name",""),_v(game.player.global_position)])
	last_us = now

func _sample() -> void:
	ticks += 1
	var at: Vector3 = game.player.global_position
	walked += Vector2(at.x-last_position.x,at.z-last_position.z).length()
	last_position = at
	if pressing_w:
		window.append(at)
		if window.size() > STALL_TICKS:window.pop_front()
		if window.size() == STALL_TICKS:
			var moved := Vector2(at.x-window[0].x,at.z-window[0].z).length()
			if moved < .1 and not stalled:
				stalled = true
				stalls.append({"t":snappedf(sim(),.1),"at":_v(at),"beat":current.get("name",""),"expected":expect_block})
				say("    %s no progress for 1 s while pressing W at %s" % ["EXPECTED BLOCK:" if expect_block else "STUCK ON GEOMETRY:",_v(at)])
			elif moved >= .1:stalled = false
	else:
		window.clear()
		stalled = false
	if not game.player.is_on_floor():
		if airborne == 0:airborne_from = at.y
		airborne += 1
	else:
		if airborne > 12 and airborne_from-at.y > .5:
			falls.append({"t":snappedf(sim(),.1),"from":snappedf(airborne_from,.01),"to":snappedf(at.y,.01),"seconds":snappedf(airborne/60.0,.01),"beat":current.get("name","")})
			say("    FALL from y %.2f to %.2f over %.2f s" % [airborne_from,at.y,airborne/60.0])
		airborne = 0
	# A new toast resets its timer to five seconds.
	var toast_time: float = game.hud.toast_time
	if toast_time > last_toast_time+.01:
		refusals.append({"t":snappedf(sim(),.1),"text":game.hud.toast_label.text,"where":"toast","beat":current.get("name","")})
		say("    TOAST: \"%s\"" % game.hud.toast_label.text)
	last_toast_time = toast_time

static func _v(at: Vector3) -> String:
	return "(%.2f, %.2f, %.2f)" % [at.x,at.y,at.z]

# --- Real input ------------------------------------------------------------

func press_e() -> void:
	inputs.E += 1
	driver.tap(KEY_E)
	await tick(3)

func click() -> void:
	inputs.clicks += 1
	driver.click()
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await tick(3)

func tap(code: Key) -> void:
	inputs["other keys"] += 1
	driver.tap(code)
	await tick(3)

func select(kind: String) -> bool:
	var index: int = game.model.pocket_for(kind)
	if index < 0:return false
	inputs["number keys"] += 1
	driver.tap([KEY_1,KEY_2,KEY_3,KEY_4,KEY_5,KEY_6,KEY_7,KEY_8,KEY_9,KEY_0][index])
	await tick(3)
	return true

func drag(motion: Vector2, button: MouseButton = MOUSE_BUTTON_LEFT) -> void:
	inputs.drags += 1
	inputs["look motions"] += 12
	await driver.drag(motion,12,button)
	await tick(1)

## Turn toward `point` with the mouse, as a player looks at something.
func look(point: Vector3) -> void:
	inputs["look motions"] += 1
	driver.look(point)
	await tick(4)

## Hold W and steer at `point` with the mouse. False when it stops making
## progress for three seconds or runs out of time.
func walk_to(point: Vector3, seconds: float = 30.0, tolerance: float = .15) -> bool:
	var arrived := false
	var best := INF
	var idle := 0
	inputs["other keys"] += 1
	driver.key(KEY_W)
	pressing_w = true
	for i in range(int(seconds*60)):
		var offset: Vector3 = point-game.player.global_position
		offset.y = 0
		if offset.length() < tolerance:
			arrived = true
			break
		inputs["look motions"] += 1
		driver.look_angles(atan2(-offset.x,-offset.z))
		await tick()
		if offset.length() < best-.02:
			best = offset.length()
			idle = 0
		else:
			idle += 1
			if idle > 180:break
	driver.key(KEY_W,false)
	pressing_w = false
	await tick(12)
	return arrived

func walk_route(points: Array) -> bool:
	for point in points:
		if not await walk_to(Vector3(point.x,0,point.y)):
			say("    stopped short of (%.2f, %.2f) at %s" % [point.x,point.y,_v(game.player.global_position)])
			return false
	return true

# --- What the player sees --------------------------------------------------

func prompt() -> String:
	var hud = game.hud
	if not hud.target_panel.visible:return "(none)"
	var text: String = hud.target_label.text.replace("\n"," | ") if hud.target_label.visible else ""
	if hud.target_action.visible:
		var key: String = hud.target_key.get_child(0).text if hud.target_key.visible else ""
		text += "  [%s] %s" % [key,hud.target_action_label.text]
	return text

func panel() -> String:
	var hud = game.hud
	if not hud.manual.visible:return "hidden"
	var step: Dictionary = game.manual_progress.tracked()
	var text := "%s — %s" % [hud.step_number.text,hud.page_title.text]
	if step.is_empty():return text
	var definition: Dictionary = step.definition
	var state: Dictionary = game.manual_progress.evaluation(str(step.owner),int(step.page))
	var rows: Array[String] = []
	var objectives: Array = definition.get("objectives",[])
	for i in range(objectives.size()):
		var ticked: bool = state.get("ticked") is Array and i < state.ticked.size() and bool(state.ticked[i])
		var mark := "x" if ticked else (">" if i == int(state.get("current",-1)) else " ")
		var count := ""
		if state.get("counts") is Array and i < state.counts.size():count = " "+str(state.counts[i])
		rows.append("[%s] %s%s" % [mark,ManualObjectives.text(game,str(step.owner),objectives[i]),count])
	if hud.goal_label.visible:text += " | goal: "+hud.goal_label.text
	if hud.step_panel.note_row.visible:text += " | note: "+hud.step_panel.note_label.text
	return text+" | "+" ; ".join(rows)

func cue() -> String:
	var parts: Array[String] = []
	var control: Dictionary = game.manual_control_guidance.objective
	if not control.is_empty() and game.manual_control_guidance.machine != null:
		parts.append("control %s on %s" % [control.get("command",control.get("op","")),game.manual_control_guidance.machine.equipment_id if game.manual_control_guidance.machine != null else "?"])
	for placement in game.manual_placement_guidance.placements():
		if placement.has("pickup"):parts.append("build "+str(placement.pickup)+" where it lies")
		elif placement.has("station"):parts.append("stand "+str(placement.station))
		elif placement.has("build"):parts.append("mount %s.%s" % [placement.owner,placement.sid])
		else:parts.append("slot "+str(placement.sid))
	if not game.manual_placement_guidance.turn_way.is_empty():parts.append("the way round on "+game.manual_placement_guidance.turn_way.station)
	var marker = game.manual_cue_marker
	var shown: Array[String] = []
	if is_instance_valid(marker.marker) and marker.marker.visible:shown.append("cone")
	if is_instance_valid(marker.edge_arrow) and marker.edge_arrow.visible:shown.append("edge arrow")
	if is_instance_valid(marker.arc) and marker.arc.visible:shown.append("turn arc")
	if parts.is_empty() and shown.is_empty():return "none"
	return ", ".join(parts)+(" ("+"+".join(shown)+")" if not shown.is_empty() else "")

## Whether the one arrow on screen marks `point`.
func cued_at(point: Vector3) -> bool:
	var marker = game.manual_cue_marker
	return marker.marker.visible != marker.edge_arrow.visible and marker.pointed is Vector3 and marker.pointed.distance_to(point) < .01

## The full-screen manual as the player reads it: the page title and its text.
func book() -> String:
	var browser = game.hud.browser
	if not browser.visible:return "closed"
	var selected: Dictionary = browser.selected_step()
	var text: Array[String] = []
	for child in browser.detail_box.get_children():
		if child is Label:text.append(child.text)
	return "%s%s | picture %s | %s" % ["story page " if selected.story else "step ",selected.title,"shown" if browser.story_image.visible else "none"," / ".join(text)]

func movement() -> String:
	var ticked: Array = game.manual_progress.evaluation("door_lock",0).get("ticked",[])
	return "walk %s, jump %s, crouch %s, zoom %s (rows %s)" % [room.walked,room.jumped,room.crouched,room.zoomed,str(ticked)]

func observe(what: String) -> void:
	# A detail line with no action offered is a refusal; with an action it is information.
	var refusal: String = game.hud.target_label.text.get_slice("\n",1) if game.hud.target_panel.visible and game.hud.target_label.text.contains("\n") and not game.hud.target_action.visible else ""
	if not refusal.is_empty():refusals.append({"t":snappedf(sim(),.1),"text":refusal,"where":"prompt","beat":current.get("name","")})
	say("  %s\n    target: %s\n    prompt: %s\n    panel:  %s\n    cue:    %s" % [what,_target(),prompt(),panel(),cue()])
	if game.hud.browser.visible:say("    book:   "+book())
	current.hud.append({"at":what,"prompt":prompt(),"panel":panel(),"cue":cue()})

func _target() -> String:
	var t: Dictionary = game.target
	if t.is_empty():return "nothing"
	return "%s %s" % [t.type,t.get("action",t.get("kind",t.get("sid",t.get("station",t.get("build","")))))]

func aim(point: Vector3, what: String) -> void:
	await look(point)
	observe("aim "+what)

func control_point(controller: Node, action: String) -> Variant:
	for entry in controller.controls():
		if entry.action == action:return entry.point
	return null

## Saves the player's view (HUD included) in rendered mode; headless, nothing.
func shot(what: String) -> void:
	if not render:return
	await tick(2)
	await RenderingServer.frame_post_draw
	var image: Image = root.get_texture().get_image()
	if image.get_width() != 1280:image.resize(1280,int(1280.0*image.get_height()/image.get_width()),Image.INTERPOLATE_BILINEAR)
	var file := "%02d-%s.png" % [shots.size()+1,what.to_lower().replace(" ","-").replace(",","").replace("'","")]
	image.save_png(shots_dir.path_join(file))
	# Saving a PNG blocks the frame: don't count that interval as a game hitch.
	last_us = 0
	var toast: String = game.hud.toast_label.text if game.hud.toast_time > 0 else ""
	shots.append({"file":file,"what":what,"beat":current.get("name",""),"at":_v(game.player.global_position),"prompt":prompt(),"panel":panel(),"cue":cue(),"toast":toast})
	say("    SHOT %s" % file)

func write_index() -> void:
	if not render:return
	var text := "# Orientation playthrough, rendered\n\nReal-input playthrough of a fresh workshop (tests/orientation_playthrough_test.gd --render). The player's view at 1280×720, HUD included. Positions are the player's feet (x, y, z).\n"
	for entry in shots:
		text += "\n## %s — %s\n\n![%s](%s)\n\n- Beat: %s\n- Position: %s\n- Prompt: %s\n- Step panel: %s\n- Cue: %s\n" % [entry.file.get_slice("-",0),entry.what,entry.what,entry.file,entry.beat,entry.at,entry.prompt,entry.panel,entry.cue]
		if not entry.toast.is_empty():text += "- Toast: %s\n" % entry.toast
	var file := FileAccess.open(shots_dir.path_join("index.md"),FileAccess.WRITE)
	file.store_string(text)
	file.close()

# --- Beats -----------------------------------------------------------------

func beat(name: String) -> void:
	current = {"name":name,"status":"PASS","reason":"","hud":[],"t":snappedf(sim(),.1)}
	beats.append(current)
	say("\n== BEAT %d: %s  (t=%.1f s, at %s)" % [beats.size(),name,sim(),_v(game.player.global_position)])

func passed(reason: String) -> void:
	if current.status == "PASS" and current.reason.is_empty():current.reason = reason
	say("  -> PASS: "+reason)

func stuck(reason: String, halt: bool = false) -> void:
	current.status = "STUCK"
	current.reason = reason
	say("  -> STUCK: "+reason)
	if halt:halted = true

func floor_point(x: float, z: float) -> Vector3:
	return Vector3(x,floor_y,z)

func run() -> void:
	render = OS.get_cmdline_user_args().has("--render") and DisplayServer.get_name() != "headless"
	if render:
		DisplayServer.window_set_size(Vector2i(1280,720))
		var stamp := Time.get_datetime_string_from_system(true).replace(":","").replace("-","")
		shots_dir = ProjectSettings.globalize_path("res://verification/orientation-playthrough/"+stamp)
		DirAccess.make_dir_recursive_absolute(shots_dir)
	game = instantiate_workshop(self)
	await frames(8)
	game.set_paused(false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	driver = PlayerDriver.new(game)
	physics_frame.connect(_frame_time)
	room = game.equipment.get_equipment("orientation")
	spec = room.spec
	floor_y = spec.annex.floor
	last_position = game.player.global_position
	start_frame = Engine.get_physics_frames()
	await tick(90 if render else 10)
	await play()
	summarise()
	write_index()
	game.free()
	quit(0)

func play() -> void:
	beat("Spawn")
	var start := Vector3(spec.start[0],spec.start[1],spec.start[2])
	observe("standing at spawn, looking ahead")
	await shot("first view on spawn")
	await look(control_point(room,"take:orientation"))
	if game.manual_cue_marker.marker.visible or game.manual_cue_marker.edge_arrow.visible:passed("the booklet cue shows at once")
	else:stuck("missing booklet cue")
	await shot("the booklet cue glowing")
	await look(game.player.global_position+Vector3(4,1.6,0))
	if game.player.global_position.distance_to(start) < .3 and game.player.is_on_floor():passed("starts at the far end of the room, on the floor")
	else:stuck("spawned at %s" % _v(game.player.global_position))

	beat("M with no manual")
	await tap(KEY_M)
	observe("after M")
	if game.hud.browser.visible:stuck("M opened the manual browser without a manual")
	else:passed("M does nothing and says nothing")

	beat("FAB-1 Supervisor Manual")
	# Within reach of the spawn: no step is taken before the booklet.
	await aim(control_point(room,"take:orientation"),"the booklet from the spawn")
	var reach: float = game.camera.global_position.distance_to(control_point(room,"take:orientation"))
	say("    eye to booklet: %.2f m (reach %.2f)" % [reach,game.REACH])
	await shot("aiming at the booklet from the spawn")
	await press_e()
	await tick(4)
	observe("after E: the manual opens")
	await shot("the manual open on Welcome")
	var welcome: bool = game.hud.browser.visible and game.hud.browser.selected_step().title == "Welcome"
	await tap(KEY_DOWN)
	observe("after Down")
	await shot("the FAB-1 page")
	var fab: bool = game.hud.browser.selected_step().title == "The FAB-1"
	await tap(KEY_ESCAPE)
	await tick(4)
	observe("after Esc: back to play")
	await shot("the movement step")
	if room.manual == "orientation" and welcome and fab and not game.hud.browser.visible and not game.paused and game.hud.page_title.text == "Basic movement":passed("picked up from the spawn (%.2f m); read Welcome and The FAB-1; the panel shows Basic movement" % reach)
	else:stuck("manual %s, opened on Welcome %s, FAB-1 next %s, browser %s, panel '%s'" % [room.manual,welcome,fab,game.hud.browser.visible,game.hud.page_title.text],room.manual != "orientation")
	if halted:return

	beat("Basic movement")
	await tap(KEY_C)
	await tick(30)
	observe("crouched: "+movement())
	await tap(KEY_C)
	await tick(30)
	await tap(KEY_SPACE)
	await tick(10)
	observe("jumping: "+movement())
	await tick(50)
	driver.wheel(false)
	await tick(10)
	observe("zoomed: "+movement())
	driver.wheel(true)
	# East along the room's axis, south of the lectern.
	await walk_to(floor_point(-31.0,3.2),6.0)
	await tick(4)
	observe("walked: "+movement())
	await shot("movement rows ticked")
	if room.walked and room.jumped and room.crouched and room.zoomed and game.hud.page_title.text == "Build the drive cog":passed("C, Space, the wheel and W ticked their rows; the panel moved on to '%s'" % game.hud.page_title.text)
	else:stuck(movement()+"; panel '%s'" % game.hud.page_title.text)

	beat("Walk up to the closed door")
	if not await walk_route([Vector2(-15.2,3.2)]):stuck("could not reach the door")
	expect_block = true
	await walk_to(floor_point(-13.0,3.2),2.5)
	expect_block = false
	var reached: float = game.player.global_position.x
	await aim(room._closed_leaf(),"the door")
	await shot("the closed door")
	await press_e()
	observe("after E at the door")
	if reached < -14.08:passed("the closed door stops the player at x %.2f" % reached)
	else:stuck("walked into or through the door to x %.2f" % reached)

	beat("Lock before the cog")
	if not await walk_route([Vector2(-15.3,5.4)]):stuck("could not reach the lock")
	await aim(control_point(room,"pin"),"lock pin")
	await press_e()
	observe("after E on the pin")
	await aim(control_point(room,"lever"),"door lever")
	await shot("lever refuses without the cog")
	await press_e()
	observe("after E on the lever")
	if not room.pin and not room.released:passed("pin and lever both refuse without the cog")
	else:stuck("the lock moved without a cog")

	beat("Hub onto a stand")
	if not await walk_route([Vector2(-18.0,3.4),Vector2(-21.0,2.25)]):stuck("could not reach the bench")
	var hub: Node3D = game.bodies.drive_cog
	say("    hub location: "+str(game.model.assemblies.drive_cog.location))
	await aim(hub.global_transform*SolidHandling.bounds(hub).get_center(),"hub on the bench")
	await press_e()
	await tick(20)
	observe("carrying the hub")
	if game.held_build() != "drive_cog":stuck("E did not pick up the hub",true);return
	await aim(game.stations.prep5.global_position,"stand E")
	await shot("hub carried to the stand")
	await click()
	await tick(10)
	observe("after clicking the stand")
	if game.model.assemblies.drive_cog.location == "station:prep5":passed("the hub hangs on stand E")
	else:stuck("hub location %s" % game.model.assemblies.drive_cog.location,true);return

	beat("Stock from the rack")
	if not await walk_route([Vector2(-22.4,4.7)]):stuck("could not reach the rack")
	for kind in ["h-12025","h-12025","or-120"]:
		await aim(game.bins[kind].global_transform*Vector3(0,.13,.27),kind+" drawer")
		await press_e()
		observe("after E: %d × %s pocketed" % [game.model.count_at(kind,"pocket"),kind])
	await aim(game.bins["or-110"].global_transform*Vector3(0,.13,.27),"or-110 shelf")
	await shot("the rack")
	await press_e()
	await tick(10)
	observe("carrying the ring")
	var screws: int = game.model.count_at("h-12025","pocket")
	say("    pocketed: %d × H-12025, %d × OR-120; hands: %s" % [screws,game.model.count_at("or-120","pocket"),game.model.held_item()])
	if screws == 2 and game.model.count_at("or-120","pocket") == 1 and game.model.held_item() == "OR-110__001":passed("two screws and the cell pocketed, the ring in hand")
	else:stuck("pockets %s, hands '%s'" % [str(game.model.pockets),game.model.held_item()])

	beat("Fit the ring")
	if not await walk_route([Vector2(-21.65,2.25)]):stuck("could not get back to stand E")
	await aim(game.components.slot_point("drive_cog","OR-110__001"),"ring seat")
	await shot("ring seat preview")
	await click()
	await tick(6)
	observe("after clicking the ring seat")
	if not game.model.assemblies.drive_cog.slots["OR-110__001"].is_empty():passed("the ring is on the hub")
	else:stuck("the ring did not fit",true);return

	beat("Hold R to turn the screw seats round")
	await select("h-12025")
	await aim(game.components.slot_point("drive_cog","H-12025__001"),"screw seat from the front")
	await shot("screw seat hidden from the front")
	await click()
	observe("after clicking the hidden screw seat")
	var fitted_early: bool = not game.model.assemblies.drive_cog.slots["H-12025__001"].is_empty()
	var turning = preload("res://tests/kit/work_turning.gd").new(game,driver)
	if not await turning.brought("prep5"):stuck("could not turn to the screws",true);return
	say("    the cog is turned: %s" % game.equipment.get_equipment("work_stands").stands.prep5.pose.get_euler())
	await look(game.bodies.drive_cog.global_position)
	await shot("cog brought round")
	for sid in ["H-12025__001","H-12025__002"]:
		if not game.model.assemblies.drive_cog.slots[sid].is_empty():continue
		await select("h-12025")
		await aim(game.components.slot_point("drive_cog",sid),"screw seat "+sid+" after turning")
		if not game.equipment.get_equipment("work_stands").offer().is_empty():
			if not await turning.brought("prep5"):stuck("could not turn to "+sid,true);return
			await aim(game.components.slot_point("drive_cog",sid),"exposed screw seat "+sid)
		await click()
	await tick(4)
	observe("after both screw clicks")
	await shot("screws fitted")
	var screws_in: bool = ["H-12025__001","H-12025__002"].all(func(sid):return not game.model.assemblies.drive_cog.slots[sid].is_empty())
	if fitted_early:stuck("a screw fitted from the front, through the ring")
	elif screws_in:passed("the screws needed the turn, then both fitted")
	else:stuck("screws not fitted after turning",true);return

	beat("Fit the cell")
	await select("or-120")
	await tick(3)
	say("    MARK after selecting the cell")
	await aim(game.components.slot_point("drive_cog","OR-120__001"),"the cell bore's place")
	if game.model.assemblies.drive_cog.slots["OR-120__001"].is_empty() and not game.equipment.get_equipment("work_stands").offer().is_empty():
		if not await turning.brought("prep5"):stuck("could not turn to the bore",true);return
		say("    MARK after bringing the bore round")
	await aim(game.components.slot_point("drive_cog","OR-120__001"),"cell bore")
	await click()
	await tick(6)
	observe("after clicking the cell bore")
	await shot("cog finished, panel on the lock step")
	if game.model.milestone("drive_cog","prepared"):passed("the cog is complete; panel moved to '%s'" % game.hud.page_title.text)
	else:stuck("the cog is not prepared",true);return

	beat("Carry the cog to the lock")
	await aim(game.bodies.drive_cog.global_position,"finished cog on stand E")
	await press_e()
	await tick(20)
	if game.held_build() != "drive_cog":stuck("E did not take the cog off the stand",true);return
	if not await walk_route([Vector2(-16.0,5.7)]):stuck("could not carry the cog to the lock")
	await aim(game.mount_point("cog","door_lock","drive_cog"),"cog seat on the lock")
	await shot("cog carried to the lock")
	await click()
	await tick(10)
	observe("after clicking the seat")
	await shot("the cog at the lock")
	if game.model.assemblies.drive_cog.parent == "door_lock":passed("the cog is on the lock's shaft")
	else:stuck("the cog did not mount",true);return

	beat("Lever before the pin, then pin and lever")
	await aim(control_point(room,"lever"),"door lever, pin out")
	await press_e()
	observe("after E on the lever")
	await aim(control_point(room,"pin"),"lock pin")
	await press_e()
	observe("after E on the pin")
	await aim(control_point(room,"lever"),"door lever, pin in")
	await press_e()
	observe("after E on the lever")
	await tick(2)
	if not cued_at(room._closed_leaf()):stuck("the doorway is not cued from the lever on")
	while room.lift < .5 and room.moving:await tick()
	await look(room._closed_leaf()+Vector3(0,-.6,0))
	await shot("door half open")
	if room.released and room.door == "open":passed("the lock released; the door is opening")
	else:stuck("door %s, pin %s" % [room.door,room.pin],true);return

	beat("Through the door onto the balcony")
	var opened_at := sim()
	while room.moving and sim()-opened_at < 8.0:await tick()
	say("    door fully open after %.1f s (lift %.2f)" % [sim()-opened_at,room.lift])
	observe("door open, the doorway cued?")
	var led_out := cued_at(room._closed_leaf())
	if not await walk_route([Vector2(-15.0,3.2),Vector2(-13.2,3.2),Vector2(-12.3,3.2)]):stuck("could not walk through the doorway")
	if led_out and cued_at(room._case_point()):passed("the doorway is cued until the player is out, then the Human Manual")
	else:stuck("doorway cued %s, then the Human Manual %s" % [led_out,cued_at(room._case_point())])
	var left_at := sim()
	await look(Vector3(2.0,1.0,14.0))
	await shot("first view from the balcony")
	while not (room.door == "locked" and not room.moving) and sim()-left_at < 8.0:await tick()
	observe("on the balcony")
	await look(room._closed_leaf())
	await shot("the door locked behind")
	if room.door == "locked" and room.lift == 0.0:passed("the door shut and locked %.1f s after stepping out" % (sim()-left_at))
	else:stuck("door %s lift %.2f" % [room.door,room.lift])

	beat("Back to the locked door")
	expect_block = true
	await walk_to(floor_point(-15.0,3.2),2.5)
	expect_block = false
	await aim(room._closed_leaf(),"the locked door")
	await shot("the locked door up close")
	await press_e()
	observe("after E at the locked door")
	if game.player.global_position.x > -13.85 and room.door == "locked":passed("the locked door stops the player at x %.2f" % game.player.global_position.x)
	else:stuck("door %s; player at %s" % [room.door,_v(game.player.global_position)])

	await look(Vector3(2.0,1.0,14.0))
	await tick(4)
	if not cued_at(room._case_point()):stuck("lost the Human Manual cue")

	beat("Down both flights")
	# The stair starts at the deck's south edge and runs south.
	var down := await walk_route([Vector2(-12.75,4.4),Vector2(-12.75,9.8)])
	await look(Vector3(-12.0,0.0,17.4))
	await shot("the wreck from the landing")
	down = down and await walk_route([Vector2(-12.75,14.56),Vector2(-12.75,15.65)])
	if down and game.player.global_position.y < .2:passed("on the hangar floor at %s" % _v(game.player.global_position))
	else:stuck("ended at %s" % _v(game.player.global_position))

	beat("FAB-1's wreck")
	await aim(Vector3(-11.94,.6,17.415),"the wreck")
	await shot("the wreck at the stair foot")
	if prompt() == "(none)":passed("the wreck is scenery: no prompt")
	else:stuck("the wreck offers '%s'" % prompt())

	beat("Backup robot manual")
	await aim(control_point(room,"take:robot"),"the emergency case")
	await shot("the emergency case")
	await press_e()
	await tick(4)
	observe("after E: the Human Manual opens")
	await shot("the Human Manual open on FAB-1 Failure Protocol")
	var read_first: bool = game.hud.browser.visible and game.hud.browser.selected_step().title == "Do Not Panic"
	await tap(KEY_DOWN)
	observe("after Down")
	await tap(KEY_ESCAPE)
	await tick(45)
	observe("after Esc: back to play")
	await shot("the case open, the robot manual's panel")
	if not read_first:stuck("the Human Manual did not open on its first story page")
	if room.manual == "robot" and game.hud.manual.visible and room.case_open == 1.0 and not room.parts.BackupManual.visible:passed("holding the robot manual; the case door swung open; panel shows '%s'" % game.hud.page_title.text)
	else:stuck("manual %s, case open %.2f" % [room.manual,room.case_open])
	await look(Vector3(-13.0,7.5,3.2))
	await shot("the floor looking back up")

	beat("Back up the stair and down again")
	var up := await walk_route([Vector2(-12.75,14.2),Vector2(-12.75,9.8),Vector2(-12.75,4.6)])
	var top_y: float = game.player.global_position.y
	await aim(room._closed_leaf(),"the door from the stair head")
	await shot("back at the stair head")
	var again := await walk_route([Vector2(-12.75,9.8),Vector2(-12.75,14.56),Vector2(-12.75,15.65)])
	if up and absf(top_y-floor_y) < .2 and again and game.player.global_position.y < .2:passed("up to the balcony (y %.2f) and down again" % top_y)
	else:stuck("up %s (y %.2f), down %s, at %s" % [up,top_y,again,_v(game.player.global_position)])

	beat("Walk to the hangar spawn")
	var spawn := Vector3(game.SPAWN[0],game.SPAWN[1],game.SPAWN[2])
	# East past the wreck's scatter, then north up the hangar.
	var there := await walk_route([Vector2(-10.0,15.65),Vector2(-10.0,6.8),Vector2(spawn.x,6.8),Vector2(spawn.x,spawn.z)])
	await look(spawn+Vector3(0,1.0,-3.0))
	observe("at the hangar spawn")
	await shot("the hangar spawn")
	if there:passed("reached the hangar spawn area")
	else:stuck("stopped at %s" % _v(game.player.global_position))

func summarise() -> void:
	say("\n== BEATS")
	for i in range(beats.size()):
		say("%2d  %-6s %-42s %s" % [i+1,beats[i].status,beats[i].name,beats[i].reason])
	if halted:say("(halted: a later beat could not run)")
	var sorted := step_us.duplicate()
	sorted.sort()
	var p95: float = sorted[int(sorted.size()*.95)]/1000.0 if not sorted.is_empty() else 0.0
	var worst: float = sorted.back()/1000.0 if not sorted.is_empty() else 0.0
	var hitches: int = sorted.filter(func(us):return us > 50000).size()
	var unexpected: Array = stalls.filter(func(s):return not s.expected)
	say("\n== SUMMARY")
	say("simulated: %.1f s (%d physics ticks)" % [sim(),Engine.get_physics_frames()-start_frame])
	say("walked: %.1f m (horizontal)" % walked)
	say("inputs: E %d, clicks %d, drags %d, number keys %d, other keys %d, look motions %d" % [inputs.E,inputs.clicks,inputs.drags,inputs["number keys"],inputs["other keys"],inputs["look motions"]])
	say("refusals seen: %d" % refusals.size())
	for refusal in refusals:say("  t=%.1f [%s] %s: \"%s\"" % [refusal.t,refusal.where,refusal.beat,refusal.text])
	say("stalls while pressing W: %d unexpected, %d expected (closed or locked door)" % [unexpected.size(),stalls.size()-unexpected.size()])
	for stall in stalls:say("  t=%.1f %s at %s%s" % [stall.t,stall.beat,stall.at," (expected)" if stall.expected else ""])
	say("falls: %d" % falls.size())
	for fall in falls:say("  t=%.1f %s: y %.2f -> %.2f in %.2f s" % [fall.t,fall.beat,fall.from,fall.to,fall.seconds])
	say("physics step wall time (%s): p95 %.1f ms, worst %.1f ms, %d steps over 50 ms" % ["rendered window" if render else "headless, no rendering",p95,worst,hitches])
	if render:say("screenshots: %d in %s" % [shots.size(),shots_dir])
	write_evidence(EVIDENCE if not render else "res://verification/orientation-playthrough-rendered.json",{"beats":beats,"shots":shots,"halted":halted,"simulated_seconds":snappedf(sim(),.1),"walked_metres":snappedf(walked,.1),
		"inputs":inputs,"refusals":refusals,"stalls":stalls,"falls":falls,
		"step_ms":{"p95":snappedf(p95,.1),"worst":snappedf(worst,.1),"over_50ms":hitches},"transcript":lines})
	var stuck_beats: int = beats.filter(func(b):return b.status!="PASS").size()
	# The runner's summary: one check per beat; a STUCK beat or a halt fails the run.
	print("ORIENTATION_PLAYTHROUGH ","PASS " if stuck_beats == 0 and not halted else "FAIL ",beats.size()," checks (",beats.size()-stuck_beats," beats passed)")
