extends "res://tests/kit/harness.gd"
## The orientation room from a fresh start: no manual, the FAB-1 Supervisor
## Manual within reach of the spawn opening at its story pages, the movement step
## ticking from real input, the drive cog (supplied at the bench, not player
## evidence), the door lock's pin and lever, the door locking behind the player,
## FAB-1's wreck and the backup manual's case at the stair foot, saved state, the
## stair down to the hangar, and later stages starting past the room.
const Stages = preload("res://scripts/build_stages.gd")
var CRANE_KEYS := "user://crane-keys-orientation-test-%d.json"%OS.get_process_id()
func _initialize() -> void:call_deferred("run")

func step_title(game: Node) -> String:
	return str(game.manual_progress.tracked().get("title",""))

func settle(game: Node, count: int = 2) -> void:
	await frames(count)
	game.manual_progress.refresh()
	game.manual_control_guidance.refresh()
	game.hud.refresh()

## Stands the player at `feet`, aims at the control and returns the prompt's
## access error, or "not targeted" when the aim lands on something else.
func aim(game: Node, action: String, feet: Vector3) -> String:
	var room=game.equipment.get_equipment("orientation")
	var entry: Dictionary=room.controls().filter(func(e):return e.action==action).front()
	var driver=preload("res://tests/kit/player_driver.gd").new(game)
	await driver.stage_aim(action,entry.point,feet)
	if game.target.get("type","")!="equipment" or game.target.get("action","")!=action:return "not targeted: "+str(game.target.get("action",game.target.get("type","")))
	return game.automation.access_error()

func key(game: Node, code: Key, pressed: bool = true) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = pressed
	game.handle_desktop_input(event)

## The Zoom row by every way there is to scroll (playtest 2026-12-29: a new
## player, trackpad, browser). The events are what the engine makes of each:
## measured in Chrome for the browser, godot_content_view.mm for the Mac desktop.
func zoom(game: Node, room: Node) -> void:
	var driver := PlayerDriver.new(game)
	var camera: Camera3D=game.camera
	var wide: float=camera.fov
	game.desktop_input.sized_wheel=true
	# Two fingers resting on the trackpad: a pixel or two.
	for i in 3:driver.wheel(false,.03)
	await frames(2)
	expect(wide-camera.fov<room.ZOOM_DEGREES and not room.zoomed,"a finger resting on the trackpad is no zoom: "+str(wide-camera.fov))
	# A short swipe: 60 pixels in 3 pixel events. Each once counted as a whole notch, 100 degrees.
	var before: float=camera.fov
	for i in 20:driver.wheel(false,.09)
	expect(before-camera.fov>6.0 and before-camera.fov<13.0,"in the browser a short two-finger swipe zooms in a little, not to the end: "+str(before-camera.fov))
	await frames(2)
	expect(room.zoomed and ticks(game)==[false,false,true,true],"zooming ticks Zoom on its own")
	for i in 200:driver.wheel(true,.09)
	expect(is_equal_approx(camera.fov,85.0),"a long swipe reaches the widest view and stops: "+str(camera.fov))
	# A mouse in the browser: a whole notch as on the desktop, a slow Mac one (4 pixels) still felt.
	before=camera.fov;driver.wheel(false,3.0)
	expect(is_equal_approx(before-camera.fov,5.0),"a mouse notch in the browser zooms one step: "+str(before-camera.fov))
	OS.delay_msec(game.desktop_input.SCROLL_REST_MSEC+10)
	before=camera.fov;driver.wheel(false,.12)
	expect(is_equal_approx(before-camera.fov,2.0),"a slow mouse notch in Chrome on a Mac is still felt: "+str(before-camera.fov))
	# The Mac desktop: its trackpad pans, its mouse sends wheel presses of any size.
	game.desktop_input.sized_wheel=false
	before=camera.fov
	for i in 20:driver.pan(-.09)
	expect(before-camera.fov>6.0 and before-camera.fov<13.0,"on the Mac desktop the same swipe zooms in as much: "+str(before-camera.fov))
	before=camera.fov;driver.pan(0.0,.5)
	expect(camera.fov==before,"a swipe sideways does not zoom")
	before=camera.fov
	for i in 5:driver.pinch(1.03)
	expect(before-camera.fov>6.0 and before-camera.fov<13.0,"and two fingers moving apart zoom in: "+str(before-camera.fov))
	for i in 5:driver.pinch(1/1.03)
	expect(is_equal_approx(camera.fov,before),"and back again when they close: "+str(camera.fov))
	before=camera.fov;driver.wheel(true,.03)
	expect(is_equal_approx(camera.fov-before,5.0),"a mouse notch on the desktop zooms one step, as before: "+str(camera.fov-before))
	# As the engine delivers it: through the viewport, past the HUD.
	var event := InputEventPanGesture.new();event.delta=Vector2(0,-1)
	game.automated_test=false
	before=camera.fov;root.push_input(event)
	game.automated_test=true
	expect(is_equal_approx(before-camera.fov,5.0),"a two-finger scroll gets past the HUD to the view: "+str(before-camera.fov))
	camera.fov=wide

func ticks(game: Node) -> Array:
	game.manual_progress.refresh()
	return game.manual_progress.evaluation("door_lock",0).get("ticked",[]).map(func(t):return bool(t))

## Holds one `kind` from the pockets, aims at the cog's `sid` from the aisle and
## returns [turn station, arc shown, stand E's dial cued] once the cue settles.
func turn_cue(game: Node, kind: String, sid: String) -> Array:
	# The whole stack, as E at its drawer takes it.
	if game.model.pocket_for(kind) < 0:game.model.stock_pocket(kind)
	game.selected_kind = kind
	var feet := Vector3(-21.65,game.equipment.get_equipment("orientation").spec.annex.floor+.03,2.3)
	await preload("res://tests/kit/player_driver.gd").new(game).stage_aim(sid,game.components.slot_point("drive_cog",sid),feet,20)
	var dial: Node3D = game.equipment.get_equipment("work_stands").stands.prep5.dial
	return [game.manual_placement_guidance.turn_station,game.manual_cue_marker.arc.visible,game.manual_control_guidance.visible_controls.has(dial)]

## Clicks the aimed seat; true when the refusal left stand E where it was.
func refused_click_holds(game: Node) -> bool:
	var stands = game.equipment.get_equipment("work_stands")
	var turn: float = stands.stands.prep5.turn
	var pose: Basis = game.stations.prep5.basis
	var driver = preload("res://tests/kit/player_driver.gd").new(game)
	driver.click()
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(2)
	return stands.stands.prep5.turn == turn and game.stations.prep5.basis.is_equal_approx(pose)

## True when every wreck effect (eye flicker, sparks, smoke) is `on`.
func effects_all(room: Node, on: bool) -> bool:
	var state: Array = room.effects_state()
	return state.size() == 3 and state.all(func(effect):return effect.on == on)

func used_crane_keys() -> void:
	var file := FileAccess.open(CRANE_KEYS,FileAccess.WRITE);file.store_string('["W"]');file.close()

func ray_hits(game: Node, from: Vector3, to: Vector3, body: Node) -> bool:
	var hit: Dictionary = game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(from,to,PhysicsLayers.WORLD))
	return not hit.is_empty() and hit.collider == body

func run() -> void:
	# Somebody rode the crane on this computer before: a new workshop forgets it.
	used_crane_keys()
	var game=instantiate_workshop(self,{"crane_keys_path":CRANE_KEYS})
	await settle(game)
	expect(not FileAccess.file_exists(CRANE_KEYS),"a new workshop teaches the crane's keys again")
	var room=game.equipment.get_equipment("orientation")
	var spec: Dictionary=room.spec
	expect(room!=null and room.manual=="none" and room.door=="closed" and not room.released,"a fresh workshop has no manual and a closed door")
	expect(game.player.global_position.distance_to(Vector3(spec.start[0],spec.start[1],spec.start[2]))<.3,"a fresh workshop starts at the far end of the orientation room")
	expect(Stages.new(game).stage_errors("orientation").is_empty(),"actual startup satisfies the orientation boundary: "+str(Stages.new(game).stage_errors("orientation")))
	expect(Stages.ALL.front()=="orientation" and "orientation" not in Stages.STAGES,"the orientation stage comes first and is not a robot stage")
	expect(room.hidden_part()=="hangar" and not game.leg_layout.visible and not game.equipment.get_equipment("service_crane").visible,"the hangar is hidden behind the closed door")
	expect(not game.hud.manual.visible and game.manual_progress.chapters().is_empty(),"without a manual there is no step panel and no chapter")
	var key=InputEventKey.new();key.physical_keycode=KEY_M;key.pressed=true
	game.handle_desktop_input(key)
	expect(not game.hud.browser.visible,"M opens nothing without a manual")
	expect(game.manual_control_guidance.objective.get("command","")=="take:orientation","the orientation manual is cued")
	# Delayed hints: the booklet glows at once; the cone and edge arrow wait for
	# hint_delay_seconds of play without progress (20 s, tunable data).
	var marker=game.manual_cue_marker
	var far:=AABB(Vector3(-15.0,spec.annex.floor+1.0,3.2),Vector3(.2,.2,.2))
	expect(game.manual_progress.hint_delay()==20.0 and not marker.hint_ready(),"the booklet's cone waits: delay "+str(game.manual_progress.hint_delay()))
	marker.point_at(far)
	expect(not marker.marker.visible and not marker.edge_arrow.visible,"no cone or edge arrow before the delay")
	marker._hint_idle=20.5
	marker.point_at(far)
	expect(marker.hint_ready() and (marker.marker.visible or marker.edge_arrow.visible),"after 20 s without progress the cone shows")
	var idle_key: String=game.manual_progress.hint_key()
	marker.clear()
	for kind in ["or-110","or-120","h-12025"]:
		expect(game.bins.has(kind) and game.bins[kind].global_position.x < spec.annex.x1 and game.bins[kind].global_position.y > spec.annex.floor,kind+" is stocked in the orientation room's rack")
	expect(game.stations.has("prep5") and game.stations.has("prep6") and game.stations.prep5.global_position.y > spec.annex.floor,"the room's bench has two stands")
	var labels: Array=room.controls().map(func(entry):return [entry.label,entry.verb])
	expect(["FAB-1 Supervisor Manual","Pick up"] in labels and [room.ROBOT_MANUAL,"Pick up"] in labels and room.ROBOT_MANUAL=="Mecha War Corp - Human Manual","the books are named and offer one action: "+str(labels))
	# The booklet is taken from the spawn without a step.
	var floor_y: float=spec.annex.floor+.03
	var start_feet:=Vector3(spec.start[0],spec.start[1],spec.start[2])
	var lectern_error: String=await aim(game,"take:orientation",start_feet)
	var booklet_distance: float=game.camera.global_position.distance_to(game.target.get("point",Vector3(INF,INF,INF)))
	expect(lectern_error=="" and booklet_distance<=game.REACH,"the booklet is in reach and in view from the spawn: "+lectern_error+" "+str(booklet_distance))
	expect(room.request("take:orientation").is_empty() and room.manual=="orientation","picking up the orientation manual holds it")
	expect(game.manual_progress.hint_key()!=idle_key,"taking the booklet is progress: the wait restarts")
	var browser=game.hud.browser
	expect(browser.visible and game.paused and browser.selected_step().story and browser.selected_step().title=="Welcome","taking the booklet opens the full-screen manual on its Welcome page")
	expect(browser.detail_box.get_children().size()==3 and browser.detail_box.get_child(0).text.begins_with("Mecha War Corp congratulates you") and browser.detail_box.get_theme_constant("separation")==browser.STORY_GAP,"the Welcome page shows its three paragraphs, a line apart")
	expect(game.manual_progress.contents().map(func(chapter):return chapter.id)==["welcome","orientation"] and game.manual_progress.contents()[0].story.size()==2,"the FAB-1 Supervisor Manual: Welcome, Supervisor! (Welcome, The FAB-1), then Orientation")
	expect(game.manual_progress.chapters().size()==1 and game.manual_progress.chapters()[0].id=="orientation","only the orientation chapter is tracked")
	browser.move_selection(1)
	expect(browser.selected_step().title=="The FAB-1" and browser.detail_box.get_child(1).text.ends_with("$33.71 an hour."),"the next page is The FAB-1")
	browser.track_selected()
	expect(game.manual_progress.pinned.is_empty(),"a story page cannot be tracked")
	key(game,KEY_ESCAPE)
	await settle(game)
	expect(not browser.visible and not game.paused,"Esc closes the manual and returns to play")
	expect(step_title(game)=="Basic movement" and game.hud.manual.visible and game.hud.step_number.text=="STEP 1 OF 3" and not game.hud.diagram.visible,"the panel shows the movement step, with no figure")
	expect(game.hud.objective_rows.get_child_count()==4,"the four distinct movement instructions stay in the panel")
	expect(ticks(game)==[false,false,false,false],"no movement has counted yet")
	# Each row ticks from real input, in any order.
	key(game,KEY_C);key(game,KEY_C,false)
	await frames(20)
	expect(room.crouched and ticks(game)==[false,false,true,false],"crouching ticks Crouch on its own")
	key(game,KEY_C);key(game,KEY_C,false)
	await zoom(game,room)
	game.player.rotation.y=deg_to_rad(spec.start[3])
	key(game,KEY_W)
	await frames(30)
	key(game,KEY_W,false)
	key(game,KEY_SPACE)
	await frames(4)
	key(game,KEY_SPACE,false)
	await frames(60)
	await settle(game)
	expect(room.walked and room.jumped and room.crouched and room.zoomed,"walking and jumping count too")
	expect(step_title(game)=="Build the drive cog","the movement step is done and the cog build is next")
	expect(room.action_error("lever")=="Drive cog missing" and room.action_error("pin")=="Drive cog missing","the lock refuses without the cog")
	# Supplied construction at the room's bench (not player evidence).
	expect(game.automation.suspend_at_station("drive_cog","prep5").is_empty(),"the hub hangs on the room's stand")
	expect(game.stations.prep5.global_position.distance_to(game.bodies.drive_cog.global_position)<.01,"the stand holds the hub")
	# The cog's axis (build frame -Y) runs from its back face to the cell.
	expect((-game.bodies.drive_cog.global_basis.y).dot(Vector3.BACK)>.999,"on the stand the cell faces the player and the screw face the wall: turn the stand to reach it")
	# The ring first; then the screw seats face the wall until the stand turns.
	await frames(2)
	var eye=Vector3(-21.65,spec.annex.floor+1.6,2.3)
	var seen=func(sid):return game.targeting.can_see(game.components.slot_point("drive_cog",sid),game.components.receiving_bodies("drive_cog",sid),game.components.service_access("drive_cog",sid),game.components.sight_depth("drive_cog",sid),eye)
	# The ring's centre is inside the hub; its aim point is on its exposed face.
	expect(seen.call("OR-110__001"),"from the aisle the ring seat is in view")
	expect(game.automation.fill("drive_cog",1)==1 and not game.model.assemblies.drive_cog.slots["OR-110__001"].is_empty(),"the gear ring fits first")
	await frames(2)
	expect(seen.call("OR-120__001") and not seen.call("H-12025__001") and not seen.call("H-12025__002"),"from the aisle the cell bore faces the player and the screw seats face the wall: "+str([seen.call("OR-120__001"),seen.call("H-12025__001"),seen.call("H-12025__002")]))
	# The turn cue (game-wide): with the screws in hand every screw seat faces away,
	# so an arc shows under the work and stand E's TURN dial is cued; clicking the
	# hidden seat fits nothing and leaves the stand still. The cell comes on the
	# same trip (the cue shows destinations once the trip is carried).
	game.model.stock_pocket("or-120")
	var screw_cue: Array=await turn_cue(game,"h-12025","H-12025__001")
	expect(screw_cue==["prep5",true,true],"a screw in hand, every seat facing away: turn arc and the TURN dial cued: "+str(screw_cue))
	expect(await refused_click_holds(game) and game.model.assemblies.drive_cog.slots["H-12025__001"].is_empty(),"clicking the hidden screw seat fits nothing and leaves the stand still")
	# Both seats are still physically hidden off to the side. A partial turn
	# exposes the nearer one. The two seats are closer than the aim radius,
	# so the exposed, ready one wins even when looking at its hidden twin.
	var stands=game.equipment.get_equipment("work_stands")
	var side_feet:=Vector3(-22.65,spec.annex.floor+.03,1.65)
	var side_driver:=PlayerDriver.new(game)
	var side_seen:=func():return ["H-12025__001","H-12025__002"].map(func(sid):return game.targeting.can_see(game.components.slot_point("drive_cog",sid),game.components.receiving_bodies("drive_cog",sid),false,game.components.sight_depth("drive_cog",sid)))
	await side_driver.stage_aim("hidden screw seat",game.components.slot_point("drive_cog","H-12025__001"),side_feet,20)
	expect(side_seen.call()==[false,false] and game.target.get("sid","")=="H-12025__001" and game.manual_placement_guidance.turn_station=="prep5" and game.manual_cue_marker.arc.visible,"from the side the hidden seats still show the turn arc")
	var part_turn:=.5
	stands.drag("turn:prep5",Vector2(part_turn/stands.SENSITIVITY,0))
	await physics_frame
	await side_driver.stage_aim("partly turned cog",game.components.slot_point("drive_cog","H-12025__001"),side_feet,22)
	expect(side_seen.call()==[false,true] and game.target.get("sid","")=="H-12025__002" and not game.manual_cue_marker.arc.visible,"the first seat in view takes the screw without a further turn")
	game.model.transfer("h-12025","pocket","bin")
	stands.drag("turn:prep5",Vector2((PI-part_turn)/stands.SENSITIVITY,0))
	await physics_frame
	expect(seen.call("H-12025__001") and seen.call("H-12025__002"),"turning the stand brings both screw seats round")
	game.automation.fill("drive_cog",-1,["H-12025__001","H-12025__002"])
	# Turned round for the screws, the cell bore now faces away: the same cue.
	var cell_cue: Array=await turn_cue(game,"or-120","OR-120__001")
	expect(cell_cue==["prep5",true,true],"the cell in hand after the screws, its bore facing away: turn arc and the TURN dial cued: "+str(cell_cue))
	expect(await refused_click_holds(game) and game.model.assemblies.drive_cog.slots["OR-120__001"].is_empty(),"clicking the hidden cell bore fits nothing and leaves the stand still")
	game.model.transfer("or-120","pocket","bin")
	stands.drag("turn:prep5",Vector2.ZERO,true)
	await physics_frame
	game.automation.fill("drive_cog")
	var cog_bounds: AABB=SolidHandling.bounds(game.bodies.drive_cog)
	expect(game.model.milestone("drive_cog","prepared") and cog_bounds.size.length()/2 <= .55,"the cog builds from five pieces and fits the stand's sphere: "+str(cog_bounds.size))
	await settle(game)
	var cell: MeshInstance3D=game.bodies.drive_cog.get_children().filter(func(node):return node.get_meta("component_uid","")=="OR-120__001").front()
	expect(cell.material_override is StandardMaterial3D and cell.material_override.emission_enabled,"the fitted power cell glows")
	expect(step_title(game)=="Fit the drive cog","the next step fits the cog to the lock")
	# The player carries the cog from the stand and mounts it on the lock.
	var driver=preload("res://tests/kit/player_driver.gd").new(game)
	await driver.stage_aim("cog on its stand",game.bodies.drive_cog.global_position,Vector3(-21.65,floor_y,2.1))
	driver.tap(KEY_E)
	await frames(20)
	expect(game.held_build()=="drive_cog","the player carries the prepared cog from the stand")
	var seat_point: Vector3=game.mount_point("cog","door_lock","drive_cog")
	expect(await driver.walk(Vector3(-16.0,floor_y,5.7)),"the player walks the cog across the room to the lock")
	driver.look(seat_point)
	await frames(30)
	game.automation.refresh_target()
	var mount_error: String=game.automation.access_error()
	expect(game.target.get("mount","")=="cog" and game.target.get("build","")=="drive_cog" and mount_error.is_empty(),"the lock's seat is a mount target in reach: "+str(game.target.get("type",""))+" "+mount_error)
	driver.click()
	await frames(2)
	expect(game.model.assemblies.drive_cog.parent=="door_lock","the cog mounts on the door lock")
	if game.model.assemblies.drive_cog.parent!="door_lock":
		game.model.move_assembly("drive_cog","held");game.model.install("door_lock","cog","drive_cog");game.mount_build("drive_cog")
	var seat=Vector3(spec.lock.cog_seat[0],spec.lock.cog_seat[1],spec.lock.cog_seat[2])
	expect(game.bodies.drive_cog.global_position.distance_to(seat)<.005 and (-game.bodies.drive_cog.global_basis.y).dot(Vector3.LEFT)>.999,"the cog sits on the shaft, facing into the room")
	expect(room.action_error("lever")=="Insert the lock pin","the lever refuses with the pin out")
	var at_lock=Vector3(-15.3,floor_y,5.4)
	expect(await aim(game,"pin",at_lock)=="","the lock pin is in reach and unobstructed from the room")
	expect(await aim(game,"lever",at_lock)=="Insert the lock pin","the lever is aimed at from the room and refuses with one reason")
	var pin_out: Vector3=room.parts.pin.global_position
	expect(room.request("pin").is_empty() and room.pin and is_equal_approx(room.parts.pin.global_position.x-pin_out.x,room.PIN_TRAVEL),"the pin goes in, toward the wall")
	await settle(game)
	expect(game.manual_control_guidance.objective.get("command","")=="open","the lever is cued next")
	var grip=func():return (room.parts.lever.global_transform*room.parts.lever.get_aabb().get_center()) if room.parts.lever is VisualInstance3D else room.parts.lever.global_position
	var lever_rest: Transform3D=room.parts.lever.global_transform
	var grip_rest: Vector3=grip.call()
	await frames(2)
	expect(effects_all(room,false),"FAB-1's wreck is still before the door opens: "+str(room.effects_state()))
	expect(room.request("lever").is_empty() and room.released and room.door=="open" and room.moving,"pulling the lever releases the lock and opens the door")
	expect(not room.parts.lever.global_transform.is_equal_approx(lever_rest) and grip.call().y<grip_rest.y-.05,"the lever is pulled down: "+str(grip_rest)+" -> "+str(grip.call()))
	expect(room.parts.values().all(func(node):return node==null or not str(node.name).is_empty()) and room.parts.get("Rack")!=null and room.parts.get("Shaft")!=null,"the imported lock model provides its moving parts")
	await settle(game)
	expect(game.manual_progress.tracked().is_empty() and not game.hud.manual.visible,"the finished orientation manual folds away")
	expect(effects_all(room,true),"the door opening starts the wreck's eye flicker, sparks and smoke: "+str(room.effects_state()))
	expect(game.manual_control_guidance.objective.get("command","")=="take:robot","the robot manual is cued")
	expect(room.hidden_part()=="" and game.leg_layout.visible,"opening the door shows the hangar")
	expect(room.controls().all(func(entry):return entry.action not in ["pin","lever"]),"a released lock offers no controls")
	var mid: Vector3=room._closed_leaf()
	var annex_side: Vector3=mid+Vector3(-1.5,0,0)
	var hangar_side: Vector3=mid+Vector3(1.5,0,0)
	for tick in range(300):
		if not room.moving:break
		await physics_frame
	expect(room.lift==1.0 and room.door=="open" and not room.moving,"the door rises in about four seconds and stays open while the player is inside")
	await physics_frame
	expect(not ray_hits(game,annex_side,hangar_side,room.leaf),"the open doorway is clear")
	# Out onto the balcony: the door shuts behind.
	game.player.global_position=Vector3(-12.3,spec.annex.floor+.05,3.2)
	await frames(2)
	expect(room.door=="locked" and room.moving,"stepping clear onto the balcony shuts the door")
	game.player.global_position=Vector3(-14.0,spec.annex.floor+.05,3.2)
	await frames(2)
	expect(room.door=="open","stepping back under the closing leaf opens it again")
	game.player.global_position=Vector3(-12.3,spec.annex.floor+.05,3.2)
	for tick in range(400):
		await physics_frame
		if room.door=="locked" and not room.moving:break
	await physics_frame
	expect(room.door=="locked" and room.lift==0.0 and ray_hits(game,annex_side,hangar_side,room.leaf),"the door locks shut behind the player")
	expect(room.hidden_part()=="annex" and not room.annex_root.visible and game.leg_layout.visible,"the room is hidden once locked")
	expect(room.controls().size()==1 and room.controls()[0].action=="take:robot","only the robot manual remains to pick up")
	# FAB-1's wreck at the stair foot: solid scenery, never a target.
	var wreck: Array=room.balcony_root.get_children().filter(func(node):return node.has_meta("wreck"))
	expect(wreck.size()==1 and wreck[0].collision_layer==PhysicsLayers.WORLD and wreck[0].global_position.distance_to(Vector3(-11.94,.6,17.415))<.01,"only the wreck's main body is solid, as one box: "+str(wreck.map(func(body):return body.global_position)))
	var pickup_feet:=Vector3(-12.75,.03,15.65)
	expect(await aim(game,"take:robot",pickup_feet)=="","the backup manual is in reach and unobstructed from the stair foot")
	expect(room.door=="locked","walking down to the case keeps the door locked")
	var torso: Vector3=wreck[0].global_position
	var looker=preload("res://tests/kit/player_driver.gd").new(game)
	looker.look(torso)
	await frames(3)
	game.automation.refresh_target()
	game.hud.refresh()
	expect(ray_hits(game,game.camera.global_position,torso,wreck[0]) and game.target.get("type","")!="equipment" and not game.hud.target_panel.visible,"aiming at the wreck shows no prompt: "+str(game.target.get("type","")))
	await aim(game,"take:robot",pickup_feet)
	var door_rest: Transform3D=room.parts.CaseDoor.global_transform
	await frames(3)
	expect(game.manual_progress.hint_delay()==20.0,"the Human Manual's pickup cue is delayed too")
	expect(room.request("take:robot").is_empty() and room.manual=="robot","picking up the robot manual holds it")
	expect(browser.visible and browser.selected_step().story and browser.selected_step().title=="Do Not Panic" and browser.detail_box.get_child(0).text.contains("catastrophic failure") and browser.detail_box.get_child(0).text.contains(" steps detailing ") and not browser.detail_box.get_child(0).text.contains("{"),"taking the Human Manual opens it on FAB-1 Failure Protocol, with live step and part counts: "+browser.detail_box.get_child(0).text)
	key(game,KEY_ESCAPE)
	await frames(2)
	expect(not browser.visible and not game.paused,"Esc closes it")
	for tick in range(60):await physics_frame
	expect(not room.parts.BackupManual.visible and room.case_open==1.0 and not room.parts.CaseDoor.global_transform.is_equal_approx(door_rest),"the case door swings open and the backup manual is gone")
	await settle(game)
	expect(step_title(game)=="Outer rear rail" and game.hud.manual.visible,"the robot manual tracks the first robot step")
	expect(game.manual_progress.hint_delay()==0.0,"robot-manual cues are not delayed")
	expect(game.manual_progress.chapters().all(func(chapter):return chapter.id!="orientation"),"the robot manual has no orientation chapter")
	# Saved state round-trips; inconsistent snapshots are refused.
	var saved: Dictionary=room.capture()
	expect(room.validate(saved).is_empty(),"the locked room's snapshot validates")
	expect(saved.walked and saved.jumped and saved.crouched and saved.zoomed,"the movement rows are saved")
	for bad in [{"door":"closed"},{"pin":false},{"manual":"other"},{"released":false},{"walked":"yes"},{"zoomed":"yes"},{"manual":"none","pin":false,"released":false,"door":"closed"}]:
		var broken: Dictionary=saved.duplicate();broken.merge(bad,true)
		expect(not room.validate(broken).is_empty(),"an inconsistent snapshot is refused: "+str(bad))
	room.apply(saved)
	# The wreck's effects stop for good after 120 s of play (user rule), saved.
	for second in range(121):room._update_effects(1.0)
	await frames(2)
	expect(room.wreck_effects==room.WRECK_EFFECT_SECONDS and effects_all(room,false) and not room.eye_lit() and room._eye.get_surface_override_material(room._eye_surface)==null and room._eye.material_override==null,"after two minutes the eye goes dark and the sparks and smoke stop: "+str(room.effects_state()))
	var spent: Dictionary=room.capture()
	room.apply(saved)
	room.apply(spent)
	await frames(10)
	expect(room.validate(spent).is_empty() and effects_all(room,false),"a reload after the two minutes keeps the wreck still")
	room.apply(saved)
	expect(room.capture()==saved and room.hidden_part()=="annex","apply restores the locked room")
	expect(Stages.new(game).stage_errors("foot").is_empty(),"leaving the room satisfies the first robot stage: "+str(Stages.new(game).stage_errors("foot")))
	# The stair (from the deck's south edge) carries the player to the hangar floor.
	game.player.global_position=Vector3(-12.75,spec.annex.floor+.05,4.4)
	game.player.rotation.y=PI
	game.player.velocity=Vector3.ZERO
	game.scripted_controls={KEY_W:true,KEY_SHIFT:true}
	for tick in range(360):
		await physics_frame
		if game.player.global_position.z > 15.6:break
	game.scripted_controls={}
	var down: Vector3=game.player.global_position
	expect(down.z > 15.0 and down.y < .2 and game.player.is_on_floor(),"walking down the stair reaches the hangar floor: "+str(down))
	game.player.rotation.y=0.0
	game.scripted_controls={KEY_W:true,KEY_SHIFT:true}
	for tick in range(360):
		await physics_frame
		if game.player.global_position.z < 4.6:break
	game.scripted_controls={}
	var up: Vector3=game.player.global_position
	expect(up.z < 5.0 and absf(up.y-spec.annex.floor) < .2,"walking up the stair returns to the balcony: "+str(up))
	game.free()
	await frames(2)
	# A stage launch supplies the room and starts in the hangar.
	var staged=instantiate_workshop(self,{"crane_keys_path":CRANE_KEYS})
	await frames(2)
	used_crane_keys()
	expect((await staged.run_stage("orientation")).is_empty() and not FileAccess.file_exists(CRANE_KEYS),"and so does the orientation room picked as a stage")
	staged.set_paused(false)
	var error: String=await Stages.new(staged).run_to("foot")
	await frames(2)
	var supplied=staged.equipment.get_equipment("orientation")
	expect(error.is_empty() and supplied.manual=="robot" and supplied.door=="locked" and staged.model.assemblies.drive_cog.parent=="door_lock","stage preparation supplies the orientation room: "+error)
	expect(staged.player.global_position.distance_to(Vector3(staged.SPAWN[0],staged.SPAWN[1],staged.SPAWN[2]))<.3 and supplied.hidden_part()=="annex","a staged start stands at the hangar spawn with the room hidden")
	expect(supplied.wreck_effects==supplied.WRECK_EFFECT_SECONDS and effects_all(supplied,false),"stages past the room start with the wreck's effects done")
	var passed=checks.all(func(c):return c.passed)
	print("ORIENTATION ","PASS " if passed else "FAIL ",checks.size()," checks")
	staged.free();quit(0 if passed else 1)
