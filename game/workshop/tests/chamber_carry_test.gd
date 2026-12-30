extends "res://tests/kit/leg_engine_bench.gd"
## WB3. Carry both screw rings from the same P rack with the bands and pumps
## in place. Only stage the player at the rack while empty-handed.

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	for chapter in game.manual_progress._data.chapters:
		if chapter.id=="booster_rings":chapter.after=[]
	var stages := Stages.new(game)
	var error := stages._booster_bands()
	if error.is_empty():error = stages._booster_pumps()
	expect(error.is_empty(),"Load both bands and pumps: "+error)
	await frames(8)
	if error.is_empty() and await carry("booster_ring_1"):
		# The first has to be in use before the shared card offers the second.
		error = stages.fill_whole(build,["BP-152__001"])
		expect(error.is_empty(),"Seat the first catch pin: "+error)
		await frames(4)
		await carry("booster_ring_2")
	finish("CHAMBER_CARRY")

func carry(id: String) -> bool:
	build = id
	station = game.runtime.definition(id).only_station
	var shelf: Node3D = game.bins["bp-151"]
	var point: Vector3 = game.storage.aim_point(shelf)
	game.manual_progress.pin(id,0)
	# Guidance updates in _process. Several physics ticks can share one view.
	await frames(2,false)
	var cue: Node = game.manual_placement_guidance
	expect(cue.placements()==[{"pickup":id,"build":id}] and cue.assembly_ghost.visible and cue.assembly_ghost.global_position.distance_to(game.bodies[id].global_position)<.01,"the manual lights "+id+" on its card: "+str([cue.placements(),cue.assembly_ghost.visible]))
	await aim("in aisle 8 at the screw rings",point,Vector3(18.275,.025,point.z))
	expect(game.components.shelf_of(id)==shelf and aimed("assembly","build",id),id+" on the shared card: "+told())
	if not aimed("assembly","build",id):return false
	driver.tap(KEY_E)
	await frames(6)
	expect(game.held_build()==id,"Take "+id+" from the aisle: "+toast())
	if game.held_build()!=id:return false
	var body: WorkshopPart = game.bodies[id]
	# Level the grip and step away from the rack before turning south.
	driver.look_angles(PI/2)
	await caught_up(body)
	await frames(2,false)
	expect(cue.placements()==[{"station":station,"build":id}] and cue.assembly_ghost.visible,"in hand, its stand is the only cue: "+str(cue.placements()))
	if not await stride(body,KEY_S,Vector3.AXIS_X,18.375):return false
	driver.look_angles(PI)
	await caught_up(body)
	if not await stride(body,KEY_D,Vector3.AXIS_X,17.4):return false
	if not await stride(body,KEY_W,Vector3.AXIS_Z,-7.6):return false
	if not await stride(body,KEY_D,Vector3.AXIS_X,15.9):return false
	if not await stride(body,KEY_W,Vector3.AXIS_Z,.35):return false
	driver.look_angles(-PI/2)
	await caught_up(body)
	var dest: Vector3 = game.stations[station].global_position
	if not await stride(body,KEY_D,Vector3.AXIS_Z,.50):return false
	# Turn beside G for either ring. For H, sidestep along the bench
	# with the load facing the bench rather than projecting east.
	var corner: float = game.stations.prep9.global_position.x+.1
	if not await stride(body,KEY_W,Vector3.AXIS_X,corner):return false
	if not await stride(body,KEY_A,Vector3.AXIS_Z,-.20):return false
	driver.look_angles(PI)
	await caught_up(body)
	if dest.x>corner and not await stride(body,KEY_A,Vector3.AXIS_X,dest.x+.1):return false
	if not await stride(body,KEY_W,Vector3.AXIS_Z,-.12):return false
	if id=="booster_ring_1":await wrong_stand(body)
	driver.look(dest)
	await caught_up(body)
	expect(aimed("prep","station",station),"Offer "+station+" from the floor: "+told())
	click()
	await frames(4)
	expect(at(id)=="station:"+station,id+" stays on "+station+": "+toast())
	return at(id)=="station:"+station

## Held up to stand H, the first ring is refused with its own stand named and lit.
func wrong_stand(body: WorkshopPart) -> void:
	var other: String = game.runtime.definition("booster_ring_2").only_station
	driver.look(game.stations[other].global_position)
	await caught_up(body)
	expect(target().get("station","")==other and shown().contains("Use stand G"),"at the wrong stand the prompt sends it to its own: "+str(target().get("station"))+" "+told()+" "+shown())
	expect(not game.ghost.visible,"and no ghost shows there")
	click()
	await frames(4)
	expect(at(build)=="held" and toast()=="Use stand G","a click there changes nothing: "+at(build)+" "+toast())
	await frames(30)
	var pads: Array = work.signs[station].pads
	expect(game.manual_control_guidance.visible_controls==pads or not game.camera.is_position_in_frustum(pads[0].global_position),"stand G is lit: "+str(game.manual_control_guidance.visible_controls))
	driver.look(pads[0].global_position)
	await frames(4)
	expect(game.manual_control_guidance.visible_controls==pads,"stand G glows: "+str(game.manual_control_guidance.visible_controls))
	# Every other build with a place of its own is sent there the same way.
	var words: String = work.send("bench_2_span")
	expect(game.own_place("prep",BUILD)=="bench_2_span" and game.own_place("prep3",BUILD).is_empty() and words=="Use Workbench 2" and game.equipment.answer_controls(words).size()==2,"long work is sent to its workbench, both pads lit: "+words)
	words = work.send(game.own_place("prep","power_core"))
	expect(words=="Use the heavy module rig" and game.equipment.answer_controls(words).size()==1,"and the core's shell to its rig: "+words)

func stride(body: WorkshopPart, code: Key, axis: int, goal: float) -> bool:
	var direction := signf(goal-game.player.global_position[axis])
	var worst := 0.0
	driver.key(code)
	for tick in 480:
		await frames(1)
		worst = maxf(worst,body.global_position.distance_to(body.carry_target))
		var v: float = game.player.velocity[axis]
		if (goal-game.player.global_position[axis])*direction<=v*v/32.0:break
	driver.key(code,false)
	await frames(14)
	var reached: bool = absf(game.player.global_position[axis]-goal)<.06 and game.player.is_on_floor()
	var held: bool = game.held_build()==build and worst<.04
	expect(reached and held,"%s to %.3f, feet %s, worst lag %.3f m"%[build,goal,game.player.global_position,worst])
	return reached and held
