extends "res://tests/parts_hall_test.gd"
## Every stocked shelf in the parts hall from its aisle: a first look at its card takes it, and 28
## looks at its middle from near, far and aside mostly do.

func run() -> void:
	setup()
	card_aim()
	shelf_aim()
	var passed := checks.all(func(c):return c.passed)
	print("SHELF_AIM_TEST ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func card_aim() -> void:
	var missed := []
	var totals := {}
	for kind in game.bins:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section in ["orientation","chest_racks"] or game.model.count_at(kind,"bin")==0:continue
		var family: String = game.model.definitions.parts[kind].family
		var centre: Vector3 = game.storage.cards[section][family].origin
		var feet := centre+bin.global_basis.z*1.15
		feet.y = .01
		game.automation.place_player(feet)
		game.camera.position.y = 1.63
		game.automation.look_at_point(centre)
		game._update_target()
		totals[section] = totals.get(section,0)+1
		# What only a machine lifts offers no key.
		var key := "" if game.model.definitions.parts[kind].carry_class=="equipment" else "E"
		if game.target.get("kind","")!=kind or game.targeting.offered_key!=key:
			missed.append([kind,game.target.get("kind","")])
	var stocked := {"foot_1":52,"foot_2":112,"hip_1":39,"hip_2":17,"limbs_torso":39,"head":25,
		"leg_drives":83,"core_works":54,"core_shell":47,"legs":10,"chest":128,"fasteners":33}
	expect(totals==stocked and missed.is_empty(),"First aim at each stocked card: %s missed %s"%[totals,missed.slice(0,10)])

func shelf_aim() -> void:
	# Foot stage on main (4da5fc16), same 28 looks per stocked shelf; the core shell's
	# without the narrow keel rail's, a build since then (core_shell_input_test aims at it).
	const MAIN = {"foot_1":[244,0,448],"foot_2":[416,4,532],"hip_1":[530,19,756],"hip_2":[291,56,476],
		"limbs_torso":[475,8,588],"head":[235,11,308],"leg_drives":[117,8,168],"core_works":[380,21,448],
		"core_shell":[343,18,364],"legs":[129,7,196],
		# As stocked (EN3), without what begins a build; the wrong ones are looks from aside across its narrow ring slots.
		"leg_engine":[551,35,644]}
	var totals := {}
	for kind in game.storage.shelf_kinds:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section=="orientation" or game.model.count_at(kind,"bin")==0:continue
		# The calf engine's stand between the leg's: counted by themselves.
		if Core.data(Core.ENGINE).parts.has(kind):section = "leg_engine"
		var count: Array = totals.get_or_add(section,[0,0,0])
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var centre := (prop.global_transform*prop.mesh.get_aabb()).get_center()
		var card: Vector3 = game.storage.aim_point(bin)
		for distance in [.8,1.2,1.6,2.0]:
			for side in [-1.2,-.8,-.4,0,.4,.8,1.2]:
				var feet: Vector3 = card+bin.global_basis*Vector3(side,0,distance)
				feet.y = .01
				game.automation.place_player(feet)
				game.camera.position.y = 1.63
				game.automation.look_at_point(centre)
				game._update_target()
				count[2] += 1
				if game.targeting.offered_key=="E":
					count[0 if game.target.get("kind","")==kind else 1] += 1
	print("SHELF_AIM ",totals)
	for section in MAIN:
		var result: Array = totals[section]
		var before: Array = MAIN[section]
		expect(result[2]==before[2] and result[0]>=before[0] and result[1]<=before[1],
			"Aim at shelf centres %s: %s vs %s on main"%[section,result,before])
	var right: int = totals.foot_2[0]+totals.core_works[0]
	var wrong: int = totals.foot_2[1]+totals.core_works[1]
	expect(right>=919 and wrong<=13,"Aisle 2 shelf centres: %d/980 right, %d wrong"%[right,wrong])
	expect(totals.hip_2[0]>=445 and totals.hip_2[1]==0,"Both pairs of hip panels have a clear opening")
	expect(totals.hip_1[0]>=711 and totals.hip_1[1]<=3,"Keep the aisle 3 pickups on the merge")
	# Halfway between the regular grid's sample rays at the shared wall.
	for kind in ["pv-101","pv-102-l","pv-102-r","pv-314"]:
		var bin: Node3D = game.bins[kind]
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		for dz in [-.7,.7]:
			var feet := Vector3(2.3,.01,bin.global_position.z+dz)
			game.automation.place_player(feet)
			game.camera.position.y = 1.63
			game.automation.look_at_point((prop.global_transform*prop.mesh.get_aabb()).get_center())
			game._update_target()
			expect(game.targeting.offered_key=="E" and game.target.get("kind","")==kind,
				"Take %s at %s, clear of the next aisle"%[kind,feet])
