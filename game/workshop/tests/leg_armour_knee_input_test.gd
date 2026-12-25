extends "res://tests/leg_armour_input_test.gd"
## leg_armour_input_test's second half: the knee's plates and the kneecap bracket on
## the live game, with the hip end, both stays and the inner plate supplied.

func run() -> void:
	if not await start("left_leg_build"):finish_as("LEG_ARMOUR_KNEE_INPUT");return
	bind();driver=PlayerDriver.new(game)
	if not await beam(false) or not await cradle_trip() or not thigh():finish_as("LEG_ARMOUR_KNEE_INPUT");return
	expect(asks("outer_cover")=="fit" and not game.model.milestone(LEG,"structural_ready"),"the manual asks for the knee's first plate: "+asks("outer_cover"))
	if not await knee():finish_as("LEG_ARMOUR_KNEE_INPUT");return
	expect(not game.model.milestone(LEG,"structural_ready") and rail_refuses("Fit the outer calf stay first."),"with the knee armour on, the calf is next (calf_armour_input_test)")
	driver.stage_pose("floor",Vector3(8,.1,6));await frames(2)
	for side in ["gallery_l","gallery_r"]:expect(stages.gallery_to(game.equipment.get_equipment("leg_rail"),side,0).is_empty(),"the walkways go down past the knee armour")
	# Finished, the nineteen pieces draw as four meshes: each merge group's
	# plates, and its small hardware, which casts no shadow.
	var frame: Node=game.assembly_node(LEG)
	var pieces: Array=frame.find_children("*","MeshInstance3D",true,false).filter(func(mesh):return str(mesh.get_meta("slot_id","")).get_slice("/",0) in ["outer_stay","inner_stay","inner_cheek"])
	var groups: Dictionary=frame.get_meta("assembly_render_group").groups
	var merged:=func() -> int:return groups.keys().filter(func(key):return key.begins_with("merge=thigh_armour") and is_instance_valid(groups[key].proxy)).size()
	for tick in 300:
		if merged.call()==3:break
		await frames(1)
	var single: Array=pieces.filter(func(mesh):return mesh.layers!=0).map(func(mesh):return mesh.get_meta("slot_id"))
	expect(pieces.size()==19 and merged.call()==3 and single==["inner_cheek"],"the finished armour draws as three merged meshes and the inner plate: %d merged, single %s"%[merged.call(),str(single)])
	var stale: Array=preload("res://tests/kit/save_roundtrip.gd").stale_solids(game)
	expect(stale.is_empty(),"after every plate, bolt and undo each build's solids are what its parts make afresh: "+str(stale))
	finish_as("LEG_ARMOUR_KNEE_INPUT")

## Supplied: the hip end, both thigh stays and, by its crane trip, the inner plate.
func thigh() -> bool:
	var on: Array=game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.get_slice("/",0) in HIP.keys()+["outer_stay","inner_stay"])
	stages._fill(LEG,on)
	var error: String=stages._transfer("inner_cheek")
	stages._fill(LEG,game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.begins_with("inner_cheek/")))
	if error.is_empty():error=stages._park()
	expect(error.is_empty() and on.all(filled) and filled("inner_cheek/bolt_4"),"supplied: the hip end, both stays and the inner plate: "+error)
	return error.is_empty()
