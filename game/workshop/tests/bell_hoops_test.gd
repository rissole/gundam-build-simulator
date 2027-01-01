extends "res://tests/bell_fittings_test.gd"
## Build a complete pair on the table by hand, opposite lug first. The
## other sizes use the same grip and fastening sequence in the cue walk.
const HALF := "BP-263__002"
const MATE := "BP-263__001"
const WASHER := "W-10__BP002"
const BOLT := "H-10050__BP002"
const NUT := "N-10__BP002"
var table: Node
var supports: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("booster_bell_hoops"))
	await hoops()
	finish("BELL_HOOPS")

func hoops() -> void:
	build = BELL
	table = game.equipment.get_equipment("bell_table")
	supports = table.hangers
	frame = game.equipment.get_equipment("engine_frame")
	centre = table.global_position
	centre.y = .025
	if not await taken("BP-264__001"):return
	await sight(HALF,2.20)
	expect(target().get("sid")==HALF and not game.hud.refusal_tag.visible,"A wrong half reveals no reason on look "+told())
	click()
	await frames(3)
	expect(not filled(BELL,HALF) and not game.model.held_item().is_empty() and game.hud.refusal_tag.visible and toast()=="Hands full","The wrong size stays in hand "+toast())
	# Put the wrong arc down clear of the swept path.
	driver.look_angles(-PI/2,0.0)
	await frames(12)
	driver.tap(KEY_Q)
	await frames(5)
	if not await fit_one(HALF):return
	var half: MeshInstance3D = frame._mesh(BELL,HALF)
	var seat: Transform3D = game.runtime.local_slot_pose(BELL,HALF,false)
	expect(half.position.distance_to(seat.origin)>.18 and not table.action_error("turn:0").is_empty(),"The arc slides inward before turning")
	await frames(34)
	expect(supports.moving and not table.placement_error(BELL,MATE).is_empty(),"The shoes unfold under the first half")
	await frames(36)
	var pair: Node3D = supports.get_node(HALF)
	var uid: String = game.model.assemblies[BELL].slots[HALF]
	expect(uid!=HALF and half.transform.is_equal_approx(seat) and pair.is_visible_in_tree() and not supports.moving,"A swapped half hangs in its seat")
	await turn_under_load(pair)
	await reload_half(uid)
	if not await fit_one(MATE):return
	await frames(71)
	expect(pair.visible and supports.get_node(MATE).visible,"Both halves are supported")
	if not await taken(BOLT):return
	await sight(WASHER,1.37)
	expect(target().get("sid")==WASHER and toast()!="Get the W-10 washer","Looking at the washer seat leaves the reason unsaid")
	click()
	await frames(2)
	expect(not filled(BELL,WASHER) and not filled(BELL,BOLT) and game.hud.refusal_tag.visible and toast()=="Get the W-10 washer","The screw waits for the washer "+toast())
	for sid in [WASHER,BOLT,NUT,"W-10__BP001","H-10050__BP001","N-10__BP001"]:
		if not await fit_one(sid):return
		expect(table.fit.active==sid and pair.visible,"The supports stay as "+sid+" travels")
		for tick in 42:
			if table.fit.active.is_empty():break
			await frames(1)
		expect(table.fit.active.is_empty(),sid+" reaches its seat")
		if sid==NUT:expect(pair.visible and supports.get_node(MATE).visible and not supports.moving,"Either lug can be closed first")
	expect(supports.moving and not table.action_error("turn:0").is_empty(),"The last nut releases both pairs of shoes")
	await frames(42)
	expect(not supports.moving and not pair.visible and not supports.get_node(MATE).visible and table.action_error("turn:0").is_empty(),"Tongues free for the next size")
	expect(not game.hud.refusal_tag.visible,"The corrected sequence leaves no refusal "+toast())
	expect(game.model.assemblies[BELL].slots[HALF]==uid and game.model.integrity_errors().is_empty(),"The retained half keeps its own identity")

func sight(sid: String, distance: float) -> void:
	var point: Vector3 = game.components.slot_point(BELL,sid)
	var outward := (point-centre).slide(Vector3.UP).normalized()
	await aim("facing the hoop from the floor",point,centre+outward*distance)
	expect(game.player.is_on_floor(),"A real floor position for "+sid)

func reach(sid: String, _tool := false) -> bool:
	await sight(sid,2.20 if sid in [HALF,MATE] else 1.37)
	expect(aimed("component","sid",sid),"Reach "+sid+" "+told())
	return aimed("component","sid",sid)

func turn_under_load(pair: Node3D) -> void:
	var grip: Vector3 = table.global_position+Vector3.BACK*.58
	await aim("under the hung half",grip,centre+Vector3.BACK*1.44)
	expect(game.target.get("controller")==table,"The table grip stays accessible "+told())
	var before: Transform3D = table.deck.global_transform.affine_inverse()*pair.global_transform
	# A pin in the path of the first outboard post, outside the banks.
	var stop := StaticBody3D.new()
	var solid := CollisionShape3D.new()
	var pin := SphereShape3D.new()
	pin.radius = .009
	solid.shape = pin
	stop.add_child(solid)
	game.add_child(stop)
	var post: Vector3 = pair.get_node("Left").to_global(Vector3(.825,1.17,0))
	stop.global_position = centre+(post-centre).rotated(Vector3.UP,deg_to_rad(28))
	await frames(2)
	await driver.drag(Vector2(150,0))
	await frames(25)
	expect(table.moving and table.offset>0 and table.index==0 and not table.blocked_reason.is_empty(),"The hanger stops at the obstruction "+table.blocked_reason+" offset "+str(table.offset))
	stop.free()
	await frames(47)
	expect(table.index==1 and not table.moving and pair.global_transform.is_equal_approx(table.deck.global_transform*before),"The loose half rides around with the cleared table")

func reload_half(uid: String) -> void:
	game.save.path = path
	var error: String = game.save.save_now()
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	var restored: Node = loaded.equipment.get_equipment("bell_table")
	expect(error.is_empty() and loaded.restored_save and loaded.model.assemblies[BELL].slots[HALF]==uid and restored.index==1 and restored.hangers.get_node(HALF).visible and not restored.hangers.get_node(MATE).visible,
		"The indexed table and held half reload together "+error)
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
