extends "res://tests/leg_armour_input_test.gd"
## The left calf's side stays, shells and hatches on the live game, by
## real aim, clicks and E, in the manual's order: both stays taken from their
## end bays and bolted on, the shell ridden in off the shelving and screwed on
## (with a save and load while only half its screws are in), then the hatch and
## its hinge pin (the outer shell and hatch follow in calf_armour_outer_input_test;
## the rig's own controls by hand: leg_rig_input_test). Each connection from a place that really sees it, on the leg
## rig's table or walkways. What waits for what, and what the fitted shell then
## holds shut. Travel between the hall and the leg is placed.
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
const CALF={"outer_calf_stay":["lg-482-l","washer","h-24090",2],"inner_calf_stay":["lg-483-l","washer","h-24090",2],
	"outer_front_stay":["lg-480","washer","h-24090",2],"inner_front_stay":["lg-480","washer","h-24090",2],
	"inner_shell":["lg-415-l","lg-w36","s-36140",4],"inner_hatch":["lg-460-b"],"inner_hatch_pin":["lg-461","w-12","h-12030",1],
	"outer_shell":["lg-410-l","lg-w36","s-36140",4],"outer_hatch":["lg-460-a"],"outer_hatch_pin":["lg-461","w-12","h-12030",1]}
const HATCH=["inner_hatch","inner_hatch_pin","inner_hatch_pin/washer_1","inner_hatch_pin/bolt_1"]
## Round the lying calf, in the leg's own frame.
const NEAR:=AABB(Vector3(-2.6,.8,-2.6),Vector3(5.2,4.6,5.2))
var PATH:="user://calf-armour-input-test-%d.json"%OS.get_process_id()

func run() -> void:
	await calf()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("CALF_ARMOUR_INPUT")

## The front stays go on earlier, with the leg rear up (rear_up_ride_test).
func on_calf(sid: String) -> bool:return sid.get_slice("/",0) in CALF and not sid.contains("_front_stay")

func calf() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game)
	if not dock(carrier) or not await supplied():return
	var latches=game.equipment.get_equipment("shin_latches")
	expect(CALF.keys().filter(on_calf).all(func(sid):return not filled(sid)) and crane.next_route()=="inner_shell","with the thigh plate on nothing of the calf is, and its shell is the next trip: "+crane.next_route())
	expect(rail_refuses("Fit the outer calf stay first."),"the leg can't leave the rig without its calf")

	# Both stays, then their bolts.
	expect(asks("outer_calf_stay")=="fit","the manual asks for the stays")
	for sid in ["outer_calf_stay","inner_calf_stay"]:
		if not await take_from_bin(CALF[sid][0]) or not await walked_off(sid) or not await fit(sid,30):return
	var scene: Array=await looked(NEAR)
	for sid in ["outer_calf_stay","inner_calf_stay"]:
		expect(side_way(sid,.5).is_empty(),"%s comes in from its side past the rig as drawn: %s"%[sid,str(side_way(sid,.5))])
		if not in_sight(sid,scene) or not await bolt(sid,scene):return
	expect(asks("outer_calf_stay")=="done","and the stays' page is done")
	# The latch the stays hide most still answers behind them, both ways.
	if not await latch("clamp_3",false,24) or not await latch("clamp_3",true,24):return

	# The shell waits for the latches behind it, then holds them shut.
	expect(asks("inner_shell")=="ride_call","the manual asks for the crane: "+asks("inner_shell"))
	var error: String=latches.request("clamp_2")
	expect(error.is_empty() and game.equipment.slot_state_error(LEG,"inner_shell")=="Close every harness clamp latch first.","an open latch keeps the shell off: "+error+game.equipment.slot_state_error(LEG,"inner_shell"))
	error=latches.request("clamp_2")
	expect(error.is_empty() and crane._ready_error("inner_shell").is_empty(),"latched again, the shell may come: "+error+crane._ready_error("inner_shell"))
	if not await ride_route("inner_shell",13.0):return
	expect(filled("inner_shell") and not crane.secured(),"the stay holds the shell before its screws")
	expect(game.equipment.control_error(latches,"clamp_2")=="Leave the inner calf shell in place.","the shell holds the latches behind it shut: "+game.equipment.control_error(latches,"clamp_2"))
	var refused: String=game.model.placement_error(LEG,"inner_hatch","LG-460-B__001")
	expect(refused=="Fit the W-36 washer first.","the hatch waits for the shell's screws: "+refused)
	scene=await looked(NEAR)
	expect(asks("inner_shell/bolt_1")=="fit","the next page asks for the screws")
	if not in_sight("inner_shell",scene) or not await bolt("inner_shell",scene,1,2):return
	await saved_and_loaded("inner_shell")
	if not await bolt("inner_shell",scene,3):return
	expect(crane.secured(),"four washers and four screws secure the shell")

	# The hatch, then its hinge pin and the pin's keeper screw.
	expect(asks("inner_hatch")=="fit","the manual asks for the hatch")
	for sid in ["inner_hatch","inner_hatch_pin"]:
		if not await take_from_bin(CALF[sid][0]) or not await walked_off(sid) or not await fit(sid,30):return
	scene=await looked(NEAR)
	expect(side_way("inner_hatch",.3).is_empty(),"the hatch comes in from its side past the rig as drawn: "+str(side_way("inner_hatch",.3)))
	if not in_sight("inner_hatch_pin",scene) or not await bolt("inner_hatch_pin",scene):return
	expect(asks("inner_hatch")=="done" and rail_refuses("Seat the outer calf shell with the crane."),"the hatch's page is done; the outer shell is next")
	expect(crouched.is_empty(),"everything on the calf goes on standing: "+str(crouched))
	drawn_once(23)

## The outer shell and hatch: the hip and foot clamps hold the leg while the crane
## brings the shell to where a leg clamp's nose stood, and the clamps come back.
func outer() -> bool:
	# Since the engine cradle's trip the leg is on its hip and foot clamps; a leg given back
	# to its leg clamps meanwhile is asked for all of it again.
	expect(asks("outer_shell")=="gallery_l:low","only the walkway is still to set: "+asks("outer_shell"))
	var back: String=stages.back_to_clamps(rail)
	expect(back.is_empty(),"the leg goes back to its clamps: "+back)
	expect(asks("outer_shell")=="headstock:grip" and crane.next_route()=="outer_shell","the manual asks for the hip clamp: "+asks("outer_shell"))
	expect(crane._ready_error("outer_shell")=="Close the hip clamp first.","and so does the crane: "+crane._ready_error("outer_shell"))
	var error: String=stages.head_stroke(rail,"grip")
	expect(error.is_empty() and asks("outer_shell")=="clamps:release" and crane._ready_error("outer_shell")=="Release the leg clamps first.","then for the leg clamps: "+error+asks("outer_shell")+crane._ready_error("outer_shell"))
	var row:={"command":"clamps:release"}
	expect(rail.command_label("clamps:release")=="push the handle up" and rail.manual_hint(row).is_empty(),"whose handle goes up on a lying leg")
	error=stages.command(rail,"clamps")
	expect(error.is_empty() and asks("outer_shell")=="gallery_l:low" and crane._ready_error("outer_shell").is_empty(),"then for the walkway; the crane may come: "+error+asks("outer_shell")+crane._ready_error("outer_shell"))
	error=stages.gallery_to(rail,"gallery_l",1)
	expect(error.is_empty() and asks("outer_shell")=="ride_call","then for the crane: "+error+asks("outer_shell"))
	await bar_saved()
	if not await ride_route("outer_shell"):return false
	expect(filled("outer_shell") and not crane.secured(),"the stay holds the shell before its screws")
	expect(rail.kit_error("clamps_left",1).to_lower()=="secure the outer calf shell before moving the rig.","the leg clamps wait for its screws: "+rail.kit_error("clamps_left",1))
	var scene: Array=await looked(NEAR)
	expect(side_way("outer_shell",.6).is_empty(),"the shell comes in from its side past the rig as drawn: "+str(side_way("outer_shell",.6)))
	if not in_sight("outer_shell",scene) or not await bolt("outer_shell",scene,1,2):return false
	await saved_and_loaded("outer_shell")
	if not await bolt("outer_shell",scene,3):return false
	expect(crane.secured(),"four washers and four screws secure the shell")
	expect(asks("outer_hatch")=="fit","the manual asks for the hatch")
	for sid in ["outer_hatch","outer_hatch_pin"]:
		if not await take_from_bin(CALF[sid][0]) or not await walked_off(sid) or not await fit(sid,30):return false
	scene=await looked(NEAR)
	expect(side_way("outer_hatch",.3).is_empty(),"the hatch comes in from its side past the rig as drawn: "+str(side_way("outer_hatch",.3)))
	if not in_sight("outer_hatch_pin",scene) or not await bolt("outer_hatch_pin",scene):return false
	expect(asks("outer_hatch")=="done" and rail.kit_error("hip",-1)=="Close the leg clamps first.","the leg stays on the heads for the shroud: "+asks("outer_hatch")+rail.kit_error("hip",-1))
	error=stages.command(rail,"clamps")
	expect(error.is_empty() and asks("outer_hatch")=="done","the player can return to clamps early: "+error+asks("outer_hatch"))
	# The noses stand in the shell's window; closed before the hatch, they leave its way in clear too.
	await looked(NEAR)
	expect(side_way("outer_shell",.01).is_empty() and side_way("outer_hatch",.3).is_empty(),"the closed clamps clear the shell and the hatch's way in: %s %s"%[str(side_way("outer_shell",.01)),str(side_way("outer_hatch",.3))])
	error=stages.head_stroke(rail,"park")
	expect(error.is_empty() and asks("outer_hatch")=="done" and rail.can_construct() and rail_refuses("Fit the kneecap bracket first."),"the page is done; kneecap bracket and rear closures remain: "+error)
	expect(crouched.is_empty(),"everything on the outer side goes on standing: "+str(crouched))
	return true

## E at the part's shelf or bay, from the aisle in front of it.
## `sent_for`: the tracked page asks for it now. A page that asks for a machine first lights that instead.
func take_from_bin(kind: String, sent_for: bool = true) -> bool:
	var bin: Node3D=game.bins[kind]
	var point: Vector3=game.storage.aim_point(bin)
	driver.stage_pose(kind,Vector3(point.x,.01,point.z)+bin.global_basis.z*1.25);await frames(2)
	if sent_for:expect(glows(kind),"the shelf with %s glows for its page"%kind)
	driver.look(point);await frames(3)
	var said: String="%s %s"%[game.hud.target_label.text,game.target]
	driver.tap(KEY_E);await frames(4)
	expect(not game.model.held_item().is_empty(),"E takes %s from its place: %s"%[kind,said])
	return not game.model.held_item().is_empty()

func glows(kind: String) -> bool:return shelf_glows(game,kind)

## Turned to the open floor in front of its place, the player walks off with the part.
func walked_off(sid: String) -> bool:
	var bin: Node3D=game.bins[CALF[sid][0]];var from: Vector3=game.player.global_position
	# Out of the parts hall by its aisle, or straight ahead from an end bay.
	var way:=Vector3.BACK
	driver.look(game.camera.global_position+way*5);await frames(30)
	driver.key(KEY_W);await frames(75);driver.key(KEY_W,false);await frames(4)
	var gone: float=(game.player.global_position-from).dot(way)
	expect(gone>2.0 and not game.model.held_item().is_empty(),"%s walks off in the hands: %.1f m"%[sid,gone])
	return gone>2.0

func bolt(sid: String, scene: Array = [], first: int = 1, last: int = 0) -> bool:
	var kinds: Array=CALF[sid]
	for kind in kinds.slice(1,3):game.model.stock_pocket(kind)
	for n in range(first,(last if last>0 else int(kinds[3]))+1):
		for step in [[kinds[1],"/washer_"],[kinds[2],"/bolt_"]]:
			driver.select_kind(step[0]);await frames(2)
			if not await fit(sid+step[1]+str(n),3,scene):return false
	return true

## Every bolt of `sid` shows from plenty of places to stand.
func in_sight(sid: String, scene: Array) -> bool:
	var enough:=true
	for n in range(1,int(CALF[sid][3])+1):
		var id: String="%s/bolt_%d"%[sid,n];var stands:=places(id,48)
		var up: int=stands.filter(func(feet):return open_view(feet,id,scene)).size()
		print("CALF_SIGHT %s %d of %d places"%[id,up,stands.size()])
		expect(up>=10,"%s shows from the table and walkways: %d of %d places standing"%[id,up,stands.size()])
		enough=enough and up>0
	return enough

## What of the drawn rig a fitted part would pass through on its last stretch in from its side.
func side_way(sid: String, reach: float) -> Array:
	var leg: Node3D=game.runtime.node(LEG);var met: Array=[]
	var part: MeshInstance3D=leg.find_children("*","MeshInstance3D",true,false).filter(func(m):return str(m.get_meta("slot_id",""))==sid and m.mesh!=null)[0]
	var out:=leg.global_transform.basis*Vector3(reach if sid.begins_with("inner") else -reach,0,0)
	var moved:=MeshInstance3D.new();moved.mesh=part.mesh;moved.visible=false;game.add_child(moved)
	var box: AABB=part.global_transform*part.mesh.get_aabb()
	var near: AABB=box.merge(Transform3D(Basis.IDENTITY,out)*box).grow(.02)
	var still: Array=game.find_children("*","MeshInstance3D",true,false).filter(func(m):return m.mesh!=null and m!=moved and m.is_visible_in_tree() and m.layers!=0 and m.mesh.get_surface_count()>0 and not leg.is_ancestor_of(m) and not game.player.is_ancestor_of(m) and not ride.is_ancestor_of(m) and not game.manual_placement_guidance.is_ancestor_of(m) and not game.manual_cue_marker.is_ancestor_of(m) and near.intersects(m.global_transform*m.mesh.get_aabb()))
	for step in 11:
		moved.global_transform=Transform3D(part.global_transform.basis,part.global_transform.origin+out*step/10.0)
		for m in still:
			if crosses(moved,m) or crosses(m,moved):met.append("%s %s at %.2f m"%[game.get_path_to(m),m.global_transform*m.mesh.get_aabb(),reach*step/10.0])
	moved.free()
	return met

## The walkway just set stays on the chapter's bar through a save (playtest review,
## 2026-12-29); a save without the bar's rows, or with odd ones, still loads.
func bar_saved() -> void:
	var strip: Control=game.hud.step_panel.strip
	# Past the flash of the step before.
	await frames(100)
	expect(strip.shown.fill>0.0 and strip.shown.fill<1.0,"the walkway counts on the bar: %.2f"%strip.shown.fill)
	for kept in [true,false]:
		var data: Dictionary=game.save.snapshot()
		if not kept:data.given={"left_leg#x":7,"left_leg#0":["one"]}
		var error: String=Roundtrip.Save.new(game,PATH).write(data)
		var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
		var there: Dictionary=loaded.hud.step_panel.strip.shown
		expect(error.is_empty() and loaded.restored_save and there.index==strip.shown.index and there.done==strip.shown.done,"it loads on the same step: "+error)
		if kept:expect(is_equal_approx(there.fill,strip.shown.fill),"the bar stands where it stood: %.2f, then %.2f"%[strip.shown.fill,there.fill])
		loaded.get_parent().free();await frames(2)

## Half screwed on, a shell saves and loads through the game's own save file.
func saved_and_loaded(shell: String) -> void:
	await frames(8)
	game.save.path=PATH
	var error: String=game.save.save_now()
	expect(error.is_empty(),"the half-fastened shell saves: "+error)
	var before: Dictionary=Roundtrip.state(game)
	var loaded: Node=await Roundtrip.boot_isolated(self,PATH)
	before.poses.erase("sole_pallet")
	var differences: Array=Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(loaded.restored_save and differences.is_empty() and loaded.model.integrity_errors().is_empty(),"and loads as it was: "+"; ".join(differences))
	var slots: Dictionary=loaded.model.assemblies[LEG].slots
	expect(not str(slots[shell+"/bolt_2"]).is_empty() and str(slots[shell+"/bolt_3"]).is_empty() and str(slots[shell.replace("shell","hatch")]).is_empty(),"two screws in, two to go")
	var stale: Array=Roundtrip.stale_solids(loaded)
	expect(stale.is_empty(),"with every build's solids there, none left over: "+str(stale))
	loaded.get_parent().free();await frames(2)

## Each calf part fitted so far is drawn once on the leg, by its own part.
func drawn_once(fitted: int) -> void:
	var on:={}
	for m in game.runtime.node(LEG).find_children("*","MeshInstance3D",true,false):
		var sid: String=str(m.get_meta("slot_id",""))
		if on_calf(sid) and m.mesh!=null:on[sid]=int(on.get(sid,0))+1
	var wanted: Array=game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return on_calf(sid) and filled(sid))
	expect(wanted.size()==fitted and wanted.all(func(sid):return on.get(sid,0)==1),"all %d fitted calf connections are drawn once: %s"%[wanted.size(),str(on.values())])

## Supplied: everything on the leg before the calf's pages, the harness latched
## and every brace home, and none of the calf or the kneecap bracket.
func supplied(tasks: Array=["shin","fork","spar","engine_cradle","inner_cheek"]) -> bool:
	var braces=game.equipment.get_equipment("joint_restraints")
	for task in tasks:
		# The engine cradle's trip turns the leg over and back: set in each pose, not moved there.
		if task=="engine_cradle" and not await cradle_trip():return false
		var error: String="" if task=="engine_cradle" else stages._transfer(task)
		if error.is_empty():
			stages._fill(LEG,stages.hand_slots(LEG).filter(func(sid):return not on_calf(sid) and not sid.begins_with("kneecap_bracket")))
			error=stages._shut_latches(LEG)
			for fixture in braces.fixtures:
				if error.is_empty() and fixture.owner==LEG and fixture.spec.milestone==task+"_secured":error=stages.command(braces,"engage:"+fixture.id)
		if error.is_empty() and task!="engine_cradle":error=stages._park()
		# The leg stays on its hip and foot clamps after the trip, as the manual leaves it.
		if error.is_empty():error=stages.turn_front_up(rail)
		if task=="engine_cradle":stages._fill(LEG,stages.hand_slots(LEG).filter(func(sid):return not on_calf(sid) and not sid.begins_with("kneecap_bracket")))
		expect(error.is_empty(),"supplied "+task+": "+error)
		if not error.is_empty():return false
		if task=="shin" and not (tail_stroke("in") and send_home(carrier)):return false
	return true
