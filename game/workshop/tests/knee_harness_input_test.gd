extends "res://tests/knee_feed_input_test.gd"
## V12 and V09. Carry the harness and guard on successive rides. Keep
## the trunk fitted as the shin crossover replaces the parked hank.
const CABLE := "LG-511__001"
const CROSSOVER := "crossover_harness"

func run() -> void:
	await harness_and_guard()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("KNEE_HARNESS_INPUT")

func deployed(lines: Node) -> bool:
	var trunks: Array=lines.game.runtime.node(LEG).get_children().filter(func(node):return node.get_meta("slot_id","")=="harness")
	if trunks.size()!=1 or not str(trunks[0].get_meta("visual_model","")).ends_with(".trunk"):return false
	return not lines.branches.hank.visible and lines.branches.x.visible and lines.branches.ign_u_wait.visible and lines.branches.size()==3

func seated(sid: String) -> bool:
	if sid != CROSSOVER:return await super(sid)
	if not await click_socket("thigh_collar") or not await lower_parked("thigh_collar"):return false
	await saved([1,1],func(loaded):return lever_first(loaded,"thigh_collar"),"thigh plug on LOW, use the lever first")
	if not await recover_parked("thigh_collar") or not await click_socket("shin_collar"):return false
	await look_again()
	return true

func lever_first(workshop: Node, socket: String) -> bool:
	var page: int=workshop.runtime.definition(LEG).manual.find_custom(func(p):return p.get("step_id")=="V12")
	workshop.manual_progress.unpin()
	workshop.manual_progress.pin(LEG,page)
	var cues: Array=workshop.manual_control_guidance.asked_entries().map(func(entry):return entry.controller.equipment_id+" "+entry.action)
	return workshop.components.cable.first==socket and workshop.loose.has(CABLE) and workshop.manual_placement_guidance.pickup_sources().is_empty() and cues==["leg_rail kit:walkway_l"]

func lower_parked(socket: String) -> bool:
	driver.tap(KEY_Q);await frames(5)
	expect(game.loose.has(CABLE) and game.components.cable.first==socket and not game.model.hands_occupied(),socket+": Q parks the coil")
	var lever: Vector3=rail.kit.stand("walkway_l")
	if not await walked(Vector3(lever.x,0,lever.z),300):
		expect(false,"walk back to the lever while the coil stays on "+socket)
		return false
	if not await throw_walkway("l",1,"lower with "+socket+" attached"):return false
	expect(on_deck("l",1.5) and asks(CROSSOVER)=="gallery_l:high" and lever_first(game,socket),socket+": reopening on LOW lights the lever first, "+str(lights()))
	return true

func recover_parked(socket: String) -> bool:
	if not await throw_walkway("l",2,"ride up to "+socket):return false
	var stands:=places_near(game.components.cable.point(socket),true).filter(func(feet):return feet.x<rail.index_x)
	stands.sort_custom(func(a,b):return a.distance_to(game.loose[CABLE].global_position)<b.distance_to(game.loose[CABLE].global_position))
	if stands.is_empty() or not await walked(stands[0],300):
		expect(false,"walk to the parked coil at "+socket)
		return false
	return await take_coil(socket)

func take_coil(socket: String) -> bool:
	if not game.loose.has(CABLE):
		expect(false,"the loose coil remains at "+socket)
		return false
	var body: WorkshopPart=game.loose[CABLE]
	expect(not filled(CROSSOVER) and game.components.cable.first==socket and game.model.count_at("lg-511","bin")==0 and game.manual_placement_guidance.pickup_sources().any(func(source):return source.get("loose")==CABLE),"the cue finds the same coil on the first plug")
	for side in [Vector3.RIGHT,Vector3.BACK,Vector3.LEFT,Vector3.FORWARD]:
		driver.look(body.global_transform*(side*.094));await frames(3)
		if game.target.get("uid")==CABLE:break
	driver.tap(KEY_E);await frames(10)
	var taken: bool=game.model.held_item()==CABLE and game.components.held_body==body
	expect(taken,"E takes the hanging coil from the walkway: "+prompt_text(game))
	return taken

func click_socket(socket: String) -> bool:
	var cable = game.components.cable
	var first: bool = cable.first.is_empty()
	var here: Vector3 = game.player.global_position
	driver.look(here+Vector3(0,1.63,-3));await frames(3)
	var guide = game.manual_placement_guidance
	var targets: Array = guide.placements().map(func(goal):return goal.get("socket",""))
	var amber: Color = guide.material.get_shader_parameter("glow_color")
	expect(targets == (["thigh_collar","shin_collar"] if first else [socket]) and amber.is_equal_approx(Color(game.SNAP_DISTANT_COLOR,1.0)) and guide.component_ghosts.any(func(g):return g.visible and g.mesh==cable.plug(socket).mesh),"open sockets glow amber: "+str(targets))
	# Compare both sockets on the same 10 cm grid across the walkway cutout.
	var at: Vector3 = cable.point(socket)
	var within := places_near(at,true).filter(func(feet):return feet.x<rail.index_x)
	var allowed: Array = game.components.receiving_bodies(LEG,CROSSOVER)
	var service: bool = game.components.service_access(LEG,CROSSOVER)
	var depth: float = game.components.sight_depth(LEG,CROSSOVER)
	var stands := within.filter(func(feet):return shows(feet,at) and game.targeting.can_see(at,allowed,service,depth,feet+Vector3.UP*STAND))
	print("CABLE_SIGHT %s %d of %d places"%[socket,stands.size(),within.size()])
	expect(stands.size()>=10,"%s visible from at least ten stands, got %d"%[socket,stands.size()])
	stands.sort_custom(func(a,b):return a.distance_to(here)<b.distance_to(here))
	for feet in stands.slice(0,5):
		game.set_process(false);await driver.walk(feet,240,.05,2);game.set_process(true)
		await frames(8);driver.look(at);await frames(10)
		if game.target.get("socket")!=socket or not game.ghost.visible:continue
		if not game.ghost_material.albedo_color.is_equal_approx(game.SNAP_READY_COLOR):continue
		expect(on_deck("l",3.2) and game.ghost.mesh == cable.plug(socket).mesh,socket+" turns green from the inner walkway")
		print("CABLE ",socket," from ",game.player.global_position," to ",at)
		driver.click();await frames(4)
		if first:
			var held: bool = cable.first==socket and game.model.held_item()==CABLE and not filled(CROSSOVER)
			expect(held and couplings().branches.hank.visible and asks(CROSSOVER)=="fit","first plug alone keeps the slot open and the shin hank parked")
			return held
		var fitted: bool = game.model.assemblies[LEG].slots[CROSSOVER]==CABLE and cable.first.is_empty()
		expect(fitted and game.model.held_item().is_empty() and deployed(couplings()),"second click seats the same harness and deploys the shin branch")
		return fitted
	expect(false,"%s: no green target along the inner walkway, %d stands, aim %s, %s"%[socket,stands.size(),game.target.get("socket",game.target.get("sid","")),prompt_text(game)])
	return false

func harness_and_guard() -> void:
	if not await clamps_done():return
	stages._fill(LEG,["crossover_feed"])
	var lines:=couplings()
	expect(lines.branches.hank.visible and not lines.branches.x.visible and not lines.branches.ign_u_wait.visible,"only the hank shows beside the fitted trunk")
	expect(game.equipment.slot_state_error(LEG,"crossover_harness")=="Tighten the thigh feed nut","no harness over a loose feed nut")
	var error: String=stages._join_couplings(LEG)
	expect(error.is_empty() and asks("crossover_feed")=="done","feed nuts all tight before the crossover: "+error)
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="V12"))
	await frames(3)
	var lit:=lights()
	expect(lit.shelves==["lg-511"] and lit.levers.is_empty(),"empty hands light only the harness shelf: %s"%lit)
	if not await ridden("crossover_harness","lg-511","l"):return
	expect(deployed(lines) and filled("harness"),"the trunk stays fitted and the igniter waits beside the connected branch")
	expect(asks("inner_hoses")=="done" and asks("crossover_harness")=="crossover_collars","the inner hoses stay done and the harness needs both collars")
	expect(not lines.request("shin_feed_nut_1").is_empty() and lines.made.shin_feed_nut_1,"no loosening the feed nuts under the harness")
	expect(game.equipment.slot_state_error(LEG,"cable_guard")=="Turn the thigh harness collar","no guard over an open collar")
	lit=lights()
	expect(lit.levers==["line_couplings thigh_collar","line_couplings shin_collar"],"both loose collars light: %s"%lit)
	if not await worked("thigh_collar"):return
	if not await worked("thigh_collar",false) or not await worked("thigh_collar"):return
	await saved([2,1],func(loaded):
		var saved_lines=loaded.equipment.get_equipment("line_couplings")
		return deployed(saved_lines) and saved_lines.made.thigh_collar and not saved_lines.made.shin_collar,"harness deployed with just the thigh collar turned")
	lit=lights()
	expect(lit.levers==["line_couplings shin_collar"],"only the open collar lights: %s"%lit)
	if not await worked("shin_collar"):return
	if not await down("crossover_harness","l"):return
	expect(asks("crossover_harness")=="done","the harness stays done with the walkway down")
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="V09"))
	await frames(3)
	lit=lights()
	expect(lit.shelves==["lg-230","w-12","lg-h12230"] and lit.levers.is_empty(),"the guard and both kinds of fastener light before the lever: %s"%lit)
	if not await pocketed("lg-h12230",6) or not await pocketed("w-12",mini(AssemblyModel.STACK_LIMIT,game.model.count_at("w-12","bin"))):return
	if not await ridden("cable_guard","lg-230","r"):return
	expect(asks("crossover_feed")=="done","the raised walkway leaves the earlier feed page complete")
	expect(not lines.request("thigh_collar").is_empty() and lines.made.thigh_collar,"no undoing a collar under the guard")
	var invalid: Dictionary=lines.capture();invalid.made.thigh_collar=false
	expect(not lines.validate(invalid).is_empty(),"a save with an unreachable loose joint is refused")
	var bolt: String=game.model.find_item("lg-h12230","pocket")
	expect(not game.model.placement_error(LEG,"cable_guard/bolt_1",bolt).is_empty(),"the bolt needs its washer first")
	if not await guard_holes([1,2,3]):return
	await saved([1,2],func(loaded):
		var slots: Dictionary=loaded.model.assemblies[LEG].slots
		return deployed(loaded.equipment.get_equipment("line_couplings")) and not slots["cable_guard/bolt_3"].is_empty() and slots["cable_guard/bolt_4"].is_empty(),"guard fitted, three bolts in")
	if not await guard_holes([4,5,6]):return
	if not await down("cable_guard","r"):return
	expect(asks("cable_guard")=="done" and game.model.milestone(LEG,"cable_guard_secured") and game.model.integrity_errors().is_empty(),"all six bolts in and both walkways down")

## Use only the two stacks actually fetched. The far knee hole has
## seven stands in reach at 10 cm spacing. Every one must show it.
func guard_holes(holes: Array) -> bool:
	for n in holes:
		for part in [["washer","w-12"],["bolt","lg-h12230"]]:
			var sid := "cable_guard/%s_%d"%[part[0],n]
			driver.select_kind(part[1]);await frames(2)
			if not await walked_fit(sid,maxi(7,floor_places(sid).size()) if n==4 else 10):return false
	return true
