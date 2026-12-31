extends "res://tests/kit/leg_engine_bench.gd"
## The two flares side by side on the low bed, by real input: a piece for the lit one is refused on
## the other, and once the first is built the second is swapped for a finished one, from either long
## side of the bed. After a load it is all there.
const FIRST := "booster_chamber_1"
const SECOND := "booster_chamber_2"
const RING := "BP-158__00%d"
const NORTH := 1.49
const SOUTH := 2.61

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_chambers"))
	build = FIRST
	if await taken(RING%1):
		expect(lit() == FIRST,"the first flare is lit: "+lit())
		await other_flare()
		await at_groove(FIRST)
		click();await frames(3)
		expect(filled(FIRST,RING%1) and lit() == FIRST,"the lit flare takes the throat ring: "+told()+" "+toast())
		game.manual_progress.pin(SECOND,0)
		expect(game.equipment.placement_error(SECOND,RING%2).is_empty(),"with its page picked in the manual, the second flare takes its own")
		game.manual_progress.unpin()
	expect(game.equipment.get_equipment("chamber_build").controls().is_empty(),"no swap before the first chamber is built")
	var error: String = Stages.new(game)._booster_whole(0)
	game.refresh_assembly_collision(FIRST)
	await frames(6)
	expect(error.is_empty() and game.model.milestone(FIRST,"ready") and lit() == SECOND,"setup: the first chamber is built: "+error+" "+lit())
	await swapped()
	finish("CHAMBER_SWAP")

func lit() -> String:return str(game.manual_progress.tracked().get("owner",""))

func at_groove(id: String) -> void:
	var sid: String = RING%(1 if id == FIRST else 2)
	var point: Vector3 = game.components.slot_point(id,sid)
	await aim("beside the low bed, at the neck of "+id,point,Vector3(point.x,.025,SOUTH+.45))
	expect(target().get("owner","") == id and target().get("sid","") == sid,"the neck of "+id+" is aimed at: "+told())

func other_flare() -> void:
	await at_groove(SECOND)
	var said := shown()
	click();await frames(3)
	expect(not filled(SECOND,RING%2) and toast() == "Aim at the glow" and "Aim at the glow" in said and not game.ghost.visible,"the flare that isn't lit refuses the ring: '%s' '%s'"%[said.replace("\n"," | "),toast()])
	expect(lit() == FIRST and (game.model.pocket_for("bp-158") >= 0 or game.model.items.get(game.model.held_item(),{}).get("kind","") == "bp-158"),"the ring stays in hand and the first flare lit: "+lit())

## The swap answers wherever the flare is looked at, at these heights over its middle: not in one small spot.
func found_all_over(heights: Array, how: String) -> void:
	var middle: Vector3 = game.runtime.node(SECOND).global_position
	var side: Vector3 = (game.camera.global_position-middle).slide(Vector3.UP).normalized().cross(Vector3.UP)
	var missed: Array = []
	for up in heights:
		for across in [-.12,0.0,.12]:
			driver.look(middle+Vector3.UP*up+side*across)
			game.automation.refresh_target()
			game.hud.refresh()
			if key_line() != "E Swap":missed.append("%.2f, %.2f: %s"%[up,across,told()])
	expect(missed.is_empty(),"the swap answers all over the flare "+how+": "+"; ".join(missed))

## It stands turned over on its guide vanes, its rings on, as the crane leaves the first, and the crane
## has no more to do for it.
func whole() -> void:
	var there: Dictionary = game.model.assemblies[SECOND]
	expect(there.location == "support:chamber_bed_over_2" and there.slots.ring == "booster_ring_2" and game.assembly_node(SECOND).global_basis.y.y < -.999,"it stands on its guide vanes, its rings on: "+there.location)
	var seat: Transform3D = preload("res://scripts/hangar_layout.gd").authored_pose(game.equipment.get_equipment("service_crane").tasks.rings_over_2.receiver_pose)
	expect(game.runtime.node("booster_ring_2").global_transform.is_equal_approx(seat),"and they lie where the crane lays them: %s %s"%[game.runtime.node("booster_ring_2").global_transform,seat])
	expect(game.equipment.get_equipment("chamber_build").controls().is_empty(),"it isn't offered again")
	var crane: Node = game.equipment.get_equipment("service_crane")
	expect(crane.next_route() not in ["chamber_over_2","rings_over_2"],"the crane has no trip left for it: "+crane.next_route())
	var errors: Array = crane.validate(crane.capture())
	expect(errors.is_empty(),"crane save after the swap: "+str(errors))

## The point aimed at is the neck's nearest to the player, so walk there first.
func at_swap() -> void:
	var flare: Node3D = game.runtime.node(SECOND)
	var feet := Vector3(flare.global_position.x,.025,SOUTH+.45)
	await aim("beside the low bed, facing the second flare",flare.global_position+Vector3.UP*.29,feet)
	await aim("beside the low bed, at the second flare's neck",game.equipment.get_equipment("chamber_build").controls()[0].point,feet)

## Anything else in the hands is in the way, and the prompt says so.
func hands_full() -> void:
	var wanted: Dictionary = preload("res://scripts/finished_copy.gd").new(game)._needed(SECOND)
	var kind: String = game.bins.keys().filter(func(id):return game.model.definitions.parts[id].carry_class == "hand" and not wanted.has(id) and game.model.count_at(id,"bin") > 0)[0]
	game.components.collect(kind)
	await frames(3)
	await at_swap()
	expect(shown().ends_with("Hands full"),"with a "+kind+" in the hands the swap says so: "+shown().replace("\n"," | "))
	driver.tap(KEY_E);await frames(4)
	expect(not filled(SECOND,RING%2) and game.model.hands_occupied(),"and nothing is swapped")
	driver.tap(KEY_Q);await frames(6)

func swapped() -> void:
	var flare: Node3D = game.runtime.node(SECOND)
	for z in [NORTH-.45,SOUTH+.45]:
		var feet := Vector3(flare.global_position.x,.025,z)
		await aim("beside the low bed, facing the second flare",flare.global_position+Vector3.UP*.29,feet)
		var entries: Array = game.equipment.get_equipment("chamber_build").controls()
		expect(entries.size() == 1,"one finished chamber is offered")
		if entries.is_empty():return
		await aim("beside the low bed, at the second flare's neck",entries[0].point,feet)
		expect(aimed("equipment","action","swap:"+SECOND) and key_line() == "E Swap","the swap is offered from z %.2f: %s '%s'"%[z,told(),key_line()])
		found_all_over([-.15,-.05,.05,.14,.24],"with empty hands, from z %.2f"%z)
	await hands_full()
	build = SECOND
	# Only the throat ring has its place in the neck: with another of its rings the neck answers as well.
	if await taken("BP-159__002"):
		await at_swap()
		found_all_over([-.05,.05,.14,.24],"with its lower fuel ring in the hands")
		# Put down out of the way, not over the neck.
		await aim("away from the low bed",Vector3(4.23,0,SOUTH+2.4),Vector3(4.23,.025,SOUTH+1.6))
		driver.tap(KEY_Q);await frames(6)
	# The throat ring the second flare wants first, in the hands already, goes in with the rest.
	if not await taken(RING%2):return
	expect(game.model.items.get(game.model.held_item(),{}).get("kind","") == "bp-158","setup: the second flare's throat ring is in the hands")
	await at_groove(SECOND)
	found_all_over([-.15,-.05,.05],"below its neck, with its throat ring in the hands")
	await at_swap()
	expect(aimed("equipment","action","swap:"+SECOND) and key_line() == "E Swap","with its throat ring in the hands the swap is offered: %s '%s'"%[told(),shown().replace("\n"," | ")])
	game.hud.toast_time = 0
	driver.tap(KEY_E)
	await frames(6)
	expect(not game.model.hands_occupied() and not is_instance_valid(game.components.held_body),"the ring in the hands is used")
	expect(game.model.milestone(SECOND,"ready") and game.model.integrity_errors().is_empty() and toast().is_empty(),"E swaps in the finished chamber: "+toast()+str(game.model.integrity_errors()))
	whole()
	for sid in ["jacket","liner"]:
		var inner: String = game.model.assemblies[SECOND].slots[sid]
		var same: Transform3D = game.runtime.node(game.model.assemblies[FIRST].slots[sid]).transform
		expect(game.model.milestone(inner,"ready") and game.runtime.node(inner).transform.is_equal_approx(same),"its "+sid+" is in, as in the first chamber")
	expect(lit() == "booster_axle_1","the manual goes on to the first axle: "+lit())
	path = "user://chamber-swap-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),"it is all there after a load: "+error+" "+"; ".join(differences))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
