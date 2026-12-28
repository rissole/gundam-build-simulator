extends "res://tests/kit/rig_input_section.gd"
## A machine objective that is really "set this on the machine" guides the player
## as a part does (playtest 2026-12-25, foot STEP 3 "doesnt even have a yellow
## glow"): the build glows where it lies, in hand its place on the machine glows
## amber in the pose it is held in, the aimed place turns green and a click sets it
## there. While the place would refuse it, the control that readies the machine
## glows instead with the arrow on it, and the machine's own stop shown. The Foot cradle's two: the
## outer forefoot rail in the toe jaws (F03) and, in
## manual_load_cue_ring_test, the ankle ring on the core prop (K02).
## Pickups and placing are desktop input; the pages between are supplied.
const Marker=preload("res://scripts/manual_cue_marker.gd")
var cue: Node
var guide: Node
var jig: Node

func run() -> void:
	if not await opened("foot"):return done()
	expect(stages._foot_fill("foot",["F01","F02"]).is_empty(),"supplied: both rear rails")
	await frames(3)
	await unready("F03","carriage",{"carriage":float(jig.spec.carriage.offsets.stow)},{"carriage":float(jig.spec.carriage.offsets.build)})
	await set_on("F03","forefoot","foot_carriage",[Vector3(12.6,.025,.7),Vector3(12.5,.025,3.3)],func():return jig.forefoot_pose(),func():return jig.forefoot_on_carriage())
	done()

func opened(stage: String) -> bool:
	if not await begin(stage):return false
	cue=game.manual_placement_guidance;guide=game.manual_control_guidance
	jig=game.equipment.get_equipment("foot_jig")
	return true

func done() -> void:finish("MANUAL_LOAD_CUE")

func page() -> String:return str(game.manual_progress.tracked().get("definition",{}).get("step",""))

## Whether the arrow is on something in `box`: the cone there, or off-screen the edge arrow to it.
func arrow_on(box: Variant) -> bool:
	var marker: Node3D=cue.cue_marker
	return box is AABB and marker.pointed is Vector3 and (box as AABB).grow(.05).has_point(marker.pointed) and (marker.marker.visible or marker.edge_arrow.visible)

## The place refuses: its control glows with the stop it goes to, and nothing sends the player for the part.
func unready(step: String, id: String, off: Dictionary, ready: Dictionary, shown: String = "") -> void:
	await supply(jig,off)
	await driver.stage_aim(step+": before the cradle",Vector3(jig.axis.x,.7,4.2),Vector3(jig.axis.x-3.4,.05,4.2))
	expect(page()==(step if shown.is_empty() else shown),step+", not ready: the page is "+page())
	expect(cue.sources.is_empty() and guide.visible_controls.has(jig.kit.entry_for(id).node),step+": with the "+id+" away from its stop, the "+id+" control glows, not the part")
	expect(jig.ghost.visible and Marker.bounds_of(jig.ghost) is AABB and cue.cue_marker.pointed is Vector3 and cue.cue_marker.pointed.is_equal_approx(jig.kit.grip_point(id)),step+": and the machine's stop is shown, the arrow on the control that brings it there: %s"%cue.cue_marker.pointed)
	await supply(jig,ready)

## From a stand where the foot hides the place, the prompt says to step aside.
func hidden(_step: String, _station: String) -> void:pass

func set_on(step: String, build: String, station: String, route: Array, pose: Callable, taken: Callable) -> void:
	expect(page()==step,step+" is the page ("+page()+")")
	var body: Node3D=game.bodies[build]
	await driver.stage_aim(step+": across the bay",body.global_position+Vector3(0,3,0),body.global_position+Vector3(-3.5,0,0)*Vector3(1,0,1)+Vector3(0,.05-body.global_position.y,0))
	expect(cue.source.get("pickup","")==build and cue.assembly_ghost.visible and cue.assembly_ghost.global_transform.is_equal_approx(body.global_transform),step+": with empty hands the "+build+" glows where it lies")
	expect(arrow_on(Marker.bounds_of(body)),step+": the arrow is on it")
	var stood:=false
	for side in [Vector3(1.1,0,0),Vector3(0,0,-1.1)]:
		var feet: Vector3=body.global_position+side;feet.y=.05
		await driver.stage_aim(step+": at the "+build,body.global_position,feet)
		if game.target.get("build","")==build and game.hud.target_panel.visible:stood=true;break
	expect(stood,step+": the "+build+" is aimed at from the floor beside it")
	driver.tap(KEY_E);await frames(4)
	expect(game.held_build()==build,step+": E picks it up")
	if game.held_build()!=build:return
	# From where the place is out of reach, looking past it.
	await driver.walk(route[0],600,.12)
	driver.look(pose.call().origin+Vector3(3,0,0));await frames(20)
	expect(cue.sources.is_empty() and cue.placements()==[{"build":build,"station":station}],step+": in hand, its place on the cradle is the only cue (%s)"%[cue.placements()])
	expect(cue.assembly_ghost.visible and cue.assembly_ghost.global_transform.is_equal_approx(pose.call()) and arrow_on(Marker.bounds_of(cue.assembly_ghost)),step+": the place glows in the pose the cradle holds it in, the arrow on it from beyond reach: %s"%cue.cue_marker.pointed)
	await hidden(step,station)
	# Walked to the place, as a two-hand part has to be: green, and a click sets it.
	var at: Vector3=game.stations[station].global_position
	var arrived: bool=true
	for point in route.slice(1):arrived=arrived and await driver.walk(point,600,.12)
	driver.look(at);await frames(30);driver.look(at);await frames(2);game.automation.refresh_target()
	var ready: bool=game.target.get("station","")==station and game.ghost.visible and game.ghost_material.albedo_color==game.SNAP_READY_COLOR
	expect(arrived,step+": the player walks there with the "+build)
	if not ready:print(step," refused: ",game.target.get("type",""),"/",game.target.get("station",game.target.get("sid","")),", '",game.targeting.access(game.targeting.target_receivers()) if not game.target.is_empty() else "","' from ",game.player.global_position)
	expect(ready and game.ghost.global_transform.is_equal_approx(pose.call()),step+": aimed at from the floor beside the cradle, the place turns green")
	expect(not cue.assembly_ghost.visible and cue.cue_marker.pointed is Vector3 and cue.cue_marker.pointed.is_equal_approx(at),step+": and the amber gives way to it, the arrow still there")
	driver.click();await frames(4)
	expect(taken.call(),step+": a click sets it on the cradle (%s)"%game.model.assemblies[build].location)
	expect(page()!=step,step+": the page is done, the manual goes on ("+page()+")")
