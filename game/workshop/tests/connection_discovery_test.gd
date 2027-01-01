extends "res://tests/pickup_surfaces_test.gd"
## Isolated actual aim/prompt/click cases. No player walking or access sweep.
class ConnectionEquipment extends Equipment:
	func placement_error(_owner,_sid):return ""
	func get_equipment(_id):return null
class ConnectionFixture extends Fixture:
	var foot: Node3D
	var prepared_flags = {}
	var crouched := false
	var completed_flags = {}
	func equipment_access_error(_owner):return ""
	func interactable_assembly(_owner):return true
	func assembly_node(owner):return runtime.node(owner)
	func slot_pose(owner,sid):return runtime.slot_pose(owner,sid)
	func _visible(point,allowed = [],assisted = false,depth = .065):return targeting.can_see(point,allowed,assisted,depth)
	func _snap_guidance_message():return targeting.snap_guidance_message()
	func attach():components.attach_target()
	func _mesh(uid):
		var visual = MeshInstance3D.new();visual.mesh = source[uid].mesh;return visual
	func refresh_assembly_collision(_owner):pass
	func _carry_placement_error(destination,carried,receiver):
		var excluded: Array[RID] = [carried.get_rid(),player.get_rid(),receiver.get_rid()]
		return preload("res://scripts/player_names.gd").blocked(model,carried,SolidHandling.sweep_contact(carried,carried.global_transform,destination,excluded,WORLD_MASK))
class ReadyControl extends RefCounted:
	func action_error(_action):return ""
	func status_text():return ""
func _initialize():run.call_deferred()
## The crouched player with the eye at `eye`.
func stand(game: ConnectionFixture, eye: Vector3) -> void:
	game.camera.global_position = eye
	game.player.global_position = Vector3(eye.x,eye.y-.93,eye.z)
func click(game: ConnectionFixture):
	var event = InputEventMouseButton.new();event.button_index = MOUSE_BUTTON_LEFT;event.pressed = true;game.input.handle(event)
## This fixture records present_target verbatim. Blocked component slots
## keep the reason for a press and leave the prompt empty.
func quiet_refusal(fixture: ConnectionFixture, reason: String) -> bool:
	return fixture.hud.caption.is_empty() and fixture.targeting.refusal == reason

func run():
	var game = ConnectionFixture.new();root.add_child(game);game.equipment = ConnectionEquipment.new()
	var slots = {"first":{"accepts":"bolt","pose_source":"bolt","target":[-.25,0,0],"snap_position":[-.25,0,0]},"next":{"accepts":"bolt","pose_source":"bolt","requires":["first"],"target":[.25,0,0],"snap_position":[.25,0,0]}}
	slots.bar = {"accepts":"bar","pose_source":"bar","target":[0,0,0],"snap_position":[0,0,0]}
	var definitions = {"version":1,"parts":{"bar":{"family":"bar","title":"Bar","carry_class":"hand"},"bolt":{"family":"bolt","title":"Bolt","carry_class":"pocket"},"wrong":{"family":"wrong","title":"Wrong bolt","carry_class":"pocket"}},"assemblies":{"frame":{"slots":slots}}}
	var scenario = {"version":1,"parts":[{"instance_id":"bar","kind":"bar"},{"instance_id":"b0","kind":"bolt"},{"instance_id":"b1","kind":"bolt"},{"instance_id":"w0","kind":"wrong"}],"parents":[{"id":"frame","definition":"frame"}],"builds":[]}
	expect(game.model.configure(definitions,scenario).is_empty(),"Connection fixture configures real prerequisites and part compatibility")
	var frame = WorkshopPart.new();frame.freeze = true;frame.collision_layer = 2;game.add_child(frame);game.bodies.frame = frame;game.foot = frame
	var receiver_mesh = BoxMesh.new();receiver_mesh.size = Vector3(.9,.25,.10)
	var visual = MeshInstance3D.new();visual.mesh = receiver_mesh;frame.add_child(visual)
	var proxy = CollisionShape3D.new();var proxy_box = BoxShape3D.new();proxy_box.size = Vector3(.9,.25,.16);proxy.shape = proxy_box;frame.add_child(proxy)
	var bolt_mesh = BoxMesh.new();bolt_mesh.size = Vector3(.025,.025,.025);game.source.bolt = {"mesh":bolt_mesh,"transform":Transform3D.IDENTITY}
	game.runtime = AssemblyRuntime.new(game.model,game.source);game.runtime.register_node("frame",frame)
	game.components.setup()
	# A small authored hotspot makes its slight-offset assistance explicit.
	game.components.presentation = {"frame":{"slots":{"first":{"target_radius":.04},"next":{"target_radius":.04},"bar":{"target_radius":.04}}}}
	game.components.invalidate_candidate_geometry()
	game.model.stock_pocket("bolt");game.selected_kind = "bolt"
	await frames(2)
	aim(game,Vector3(.25,0,1),Vector3(.25,0,0))
	expect(game.target.get("sid","") == "first" and not game.targeting.refusal.containsn("bolt first"),"A hole that waits on the bolt in hand gives way to where that bolt goes first: "+game.targeting.refusal)
	click(game)
	expect(game.model.assemblies.frame.slots.next.is_empty() and game.model.assemblies.frame.slots.first.is_empty() and not game.hud.message.is_empty() and not game.hud.message.containsn("bolt first"),"A real click at the later hole fits nothing and does not ask for the bolt either: "+game.hud.message)
	# A ready control on the work, 5 cm off that hole and big enough for either aim: it takes
	# the aim that is nearer to it, never the one on the hole, whose bolt's own place answers.
	var pin := Node3D.new();frame.add_child(pin);pin.position = Vector3(.3,0,.09)
	var ready := ReadyControl.new()
	game.equipment.entries.append({"type":"equipment","control_id":"pin","controller":ready,"action":"pin","label":"Pin: Close","node":pin,"point":pin.position,"radius":.1,"on_work":true,"allowed":[frame]})
	for at in [[Vector3(.25,0,0),"first"],[Vector3(.27,0,.045),"first"],[Vector3(.29,0,.09),""],[Vector3(.3,0,.09),""]]:
		aim(game,Vector3(at[0].x,0,1),at[0])
		expect(game.target.get("sid","") == at[1] and (game.target.get("action","") == "pin") == at[1].is_empty(),"Aimed at %s beside a ready control on the work, a hole that can't take its bolt yet is %s: %s"%[at[0],"kept" if not at[1].is_empty() else "passed over",game.target.get("sid",game.target.get("action","none"))])
	game.equipment.entries.clear();pin.free()
	game.model.stock_pocket("wrong");game.selected_kind = "wrong"
	aim(game,Vector3(-.25,0,1),Vector3(-.25,0,0))
	expect(game.target.get("sid","") == "first" and quiet_refusal(game,"Wrong part") and not game.ghost.visible,"Wrong part keeps the exposed connection without preview or prompt")
	click(game)
	expect(game.model.assemblies.frame.slots.first.is_empty() and game.hud.message == "Wrong part","Wrong-part click preserves the real model's compatibility gate")
	# Aim at workpiece material beyond the small point radius. This used to be
	# discarded because the selected part did not have placement permission.
	aim(game,Vector3(-.37,0,1),Vector3(-.37,0,0))
	expect(game.target.get("discovery_only",false) and quiet_refusal(game,"Wrong part") and not game.ghost.visible,"Discovery keeps the wrong-part refusal for a press beyond the precise hotspot")
	game.selected_kind = "bolt";game.model.stock_pocket("bolt")
	aim(game,Vector3(-.299,0,1),Vector3(-.299,0,0))
	expect(game.target.get("sid","") == "first" and not game.target.get("discovery_only",false) and game.ghost.visible,"A 9 mm aim offset beyond the small hotspot is assisted at an exposed connection")
	expect(game.targeting.access(game.targeting.target_receivers()).is_empty(),"A 15 mm shallow proxy excess is accepted only after checking actual receiver material")
	# Move the same fixture beyond reach; the normal point remains discoverable.
	aim(game,Vector3(-.25,0,2.5),Vector3(-.25,0,0))
	expect(game.target.get("sid","") == "first" and quiet_refusal(game,"Get closer"),"Out-of-reach connection stays quiet until clicked")
	click(game)
	expect(game.model.assemblies.frame.slots.first.is_empty() and game.hud.message == "Get closer","Out-of-reach click cannot fit the component")
	# Out of a standing player's reach, in reach of a crouched one on the same spot.
	frame.position.y = .93
	await frames(2)
	for at in [[1.63,1.92,"Crouch"],[1.63,2.4,"Get closer"],[.93,2.4,"Get closer"]]:
		aim(game,Vector3(-.25,at[0],at[1]),Vector3(-.25,.93,0))
		expect(game.target.get("sid","") == "first" and quiet_refusal(game,at[2]),"The aimed hole keeps %s for a press"%at[2])
		game.hud.message = ""
		click(game)
		expect(game.hud.message == at[2],"From %.2f m up and %.2f m off the click says %s: %s"%[at[0],at[1],at[2],game.hud.message])
	aim(game,Vector3(-.25,.93,1.92),Vector3(-.25,.93,0))
	expect(game.ghost.visible,"Crouched on that spot, the place is ready")
	# In reach either way, but hidden from a standing eye.
	var ledge = StaticBody3D.new();ledge.collision_layer = 1;game.add_child(ledge)
	var ledge_shape = CollisionShape3D.new();var ledge_box = BoxShape3D.new();ledge_box.size = Vector3(2,.1,.1);ledge_shape.shape = ledge_box;ledge.add_child(ledge_shape);ledge.position = Vector3(0,1.28,.8)
	await frames(2)
	for at in [[1.63,"Crouch"],[2.0,"Can't see from here"]]:
		game.target = {"type":"component","owner":"frame","sid":"first","point":Vector3(-.25,.93,0),"radius":.04}
		game.camera.global_position = Vector3(-.25,at[0],1.6)
		if at[0] == 2.0:ledge_box.size.y = 2.0;await frames(2)
		expect(game.targeting.press_error() == at[1],"Hidden from an eye %.2f m up, a press says %s: %s"%[at[0],at[1],game.targeting.press_error()])
	# The other way round: crouched, too low for a place that standing up reaches and shows.
	game.crouched = true;frame.position.y = 1.63;ledge.position.y = 1.28;ledge_box.size.y = .1
	await frames(2)
	for at in [[1.6,"Stand up"],[1.92,"Stand up"],[2.4,"Get closer"]]:
		game.target.point = Vector3(-.25,1.63,0);stand(game,Vector3(-.25,.93,at[0]));await frames(1)
		expect(game.targeting.press_error() == at[1],"Crouched %.2f m off, a press says %s: %s"%[at[0],at[1],game.targeting.press_error()])
	stand(game,Vector3(-.25,.93,1.92))
	# Straight over the eye, then beside it: the shoulders don't pass either.
	for at in [[Vector3(0,1.28,1.92),Vector3(2,.1,.4)],[Vector3(-.02,1.37,1.92),Vector3(.14,.15,.5)]]:
		ledge.position = at[0];ledge_box.size = at[1]
		await frames(2)
		expect(game.targeting.press_error() == "Get closer","With no room to stand up under %s it doesn't say so: %s"%[at,game.targeting.press_error()])
	game.crouched = false
	ledge.free();frame.position.y = 0
	await frames(2)
	# Proxy leniency cannot look through actual thick receiver material.
	receiver_mesh.size.z = .16
	aim(game,Vector3(-.25,0,1),Vector3(-.25,0,0))
	expect(game.target.get("discovery_only",false) and quiet_refusal(game,"Can't see from here") and not game.ghost.visible,"Actual receiver material blocks the same shallow route and leaves only surface context")
	click(game)
	expect(game.model.assemblies.frame.slots.first.is_empty() and game.hud.message.begins_with("Can't see from here"),"Click agrees that the actual receiver obstruction still prevents fitting")
	receiver_mesh.size.z = .10
	var wall = StaticBody3D.new();wall.collision_layer = 1;game.add_child(wall)
	var wall_shape = CollisionShape3D.new();var wall_box = BoxShape3D.new();wall_box.size = Vector3(2,2,.1);wall_shape.shape = wall_box;wall.add_child(wall_shape);wall.position.z = .5
	await frames(2)
	aim(game,Vector3(-.25,0,1),Vector3(-.25,0,0))
	expect(game.target.is_empty() and game.hud.caption.is_empty() and not game.ghost.visible,"True scenery occlusion hides connection context and every preview")
	click(game)
	expect(game.model.assemblies.frame.slots.first.is_empty(),"Click cannot install through a wall")
	wall.free()
	await frames(2)
	# The normal input finally succeeds at the very same exposed physical site.
	aim(game,Vector3(-.25,0,1),Vector3(-.25,0,0));click(game)
	expect(not game.model.assemblies.frame.slots.first.is_empty(),"Exposed in-reach assisted connection installs through actual mouse input")
	frame.rotation = Vector3(.1,.6,.2)
	var next = game.components.slot_point("frame","next")
	await frames(2)
	aim(game,next+frame.global_basis.z,next)
	expect(game.target.get("sid","") == "next" and game.ghost.visible,"Prerequisite completion and rotated receiver targets update without stale discovery geometry")
	var stable = true
	for offset in [-.006,-.003,0.0,.003,.006]:
		var at: Vector3 = next+frame.global_basis.x*offset
		aim(game,at+frame.global_basis.z,at)
		stable = stable and game.target.get("sid","") == "next"
	expect(stable,"Small aim jitter keeps the exposed compatible neighbour selected on the rotated workpiece")
	# A visible point does not bypass the hand load's real insertion sweep.
	game.model.carry_item("bar");game.selected_kind = "bar"
	var bar_mesh = BoxMesh.new();bar_mesh.size = Vector3(.12,.12,.12);game.source.bar = {"mesh":bar_mesh,"transform":Transform3D.IDENTITY}
	game._spawn_loose("bar");var carried: WorkshopPart = game.loose.bar;game.loose.erase("bar")
	carried.held = true;carried.position = Vector3(.6,0,1)
	var carried_shape = CollisionShape3D.new();var carried_box = BoxShape3D.new();carried_box.size = bar_mesh.size;carried_shape.shape = carried_box;carried.add_child(carried_shape)
	game.components.held_body = carried
	var obstruction = StaticBody3D.new();obstruction.collision_layer = 1;game.add_child(obstruction);obstruction.position = Vector3(.3,0,.5)
	var obstacle_shape = CollisionShape3D.new();var obstacle_box = BoxShape3D.new();obstacle_box.size = Vector3(.16,.3,.16);obstacle_shape.shape = obstacle_box;obstruction.add_child(obstacle_shape)
	# Reset the receiver rotation to keep the clear view and obstructed load
	# approach separate in this small, independently understandable fixture.
	frame.rotation = Vector3.ZERO
	await frames(2)
	aim(game,Vector3(0,0,1),Vector3.ZERO)
	expect(game.target.get("sid","") == "bar" and quiet_refusal(game,"Wrong side") and not game.ghost.visible,"Blocked insertion keeps its refusal without showing a prompt or preview")
	click(game)
	expect(game.model.assemblies.frame.slots.bar.is_empty() and game.hud.message.contains("Wrong side"),"Click preserves insertion-path collision after forgiving connection discovery")
	obstruction.free()
	var passed = checks.all(func(c):return c.passed)
	print("CONNECTION_DISCOVERY ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
