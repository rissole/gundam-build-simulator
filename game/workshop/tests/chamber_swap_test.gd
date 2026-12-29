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
	var error: String = Stages.new(game).fill_whole(FIRST)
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
	game.hud.toast_time = 0
	driver.tap(KEY_E)
	await frames(6)
	expect(game.model.milestone(SECOND,"ready") and game.model.integrity_errors().is_empty() and toast().is_empty(),"E swaps in the finished chamber: "+toast()+str(game.model.integrity_errors()))
	expect(game.model.assemblies[SECOND].location == "support:chamber_bed_2" and game.equipment.get_equipment("chamber_build").controls().is_empty(),"it stands on its pads and isn't offered again")
	for sid in ["jacket","liner"]:
		var inner: String = game.model.assemblies[SECOND].slots[sid]
		var same: Transform3D = game.runtime.node(game.model.assemblies[FIRST].slots[sid]).transform
		expect(game.model.milestone(inner,"ready") and game.runtime.node(inner).transform.is_equal_approx(same),"its "+sid+" is in, as in the first chamber")
	expect(lit() == "chest","the manual goes on to the backpack: "+lit())
	path = "user://chamber-swap-%d.json"%OS.get_process_id()
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = Roundtrip.state(game)
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var differences: Array = Roundtrip.differences(before,Roundtrip.state(loaded))
	expect(error.is_empty() and loaded.restored_save and differences.is_empty(),"it is all there after a load: "+error+" "+"; ".join(differences))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
