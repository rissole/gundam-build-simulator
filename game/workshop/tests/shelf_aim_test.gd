extends "res://tests/parts_hall_test.gd"
## Every stocked shelf in the parts hall from its aisle: a first look at its card takes it, and 28
## looks at its middle from near, far and aside mostly do. shelf_aim_deep_test looks at the other
## sections' middles, beside this one.

## Section -> [the right kind offered, a wrong one, looks]. Foot stage on main (4da5fc16), same 28
## looks per stocked shelf; the core shell's without the narrow keel rail's, a build since then
## (core_shell_input_test aims at it). Include 54 of 56 looks at the two clamp band shelves,
## and 76 of 84 at the flare's three (throat ring, fuel ring, armour ring), none of them a wrong one,
## all 84 at the injector's three (inner ring, plate, cover) and 80 of 84 at the casing's (casing,
## clamp half, mounting ring), 76 of 84 at the thrust frame's three, and all 28 at the loom's.
## Moving the pump brackets above the covers recovered ten side looks at the brackets and
## neighbouring pump shelves. Keep all 33 shelves in the count, with at most 24 wrong picks.
## The window covers' 28 of 28, the armour arcs' 24, the seam pins' 20; the large seals' beside them lost 2 to
## the drawers now stocked there and has 20. Both of these are hidden only from 0.8 m or more to the one side
## where the next cabinet stands.
const MAIN = {"foot_1":[244,0,448],"foot_2":[416,4,532],"hip_1":[530,19,756],"hip_2":[291,56,476],
	"limbs_torso":[475,8,588],"head":[235,11,308],"leg_drives":[117,8,168],"core_works":[434,21,504],
	"core_shell":[343,18,364],"booster_engines":[840,24,924],
	# The rear hip lug, bridge and grab rail use three more leg shelves, and both
	# LG-260 brackets occupy the end bay in Legs.
	"legs":[444,0,476],
	# As stocked (EN3), without what begins a build; the wrong ones are looks from aside across its narrow ring slots.
	"leg_engine":[551,35,644]}
const DEEP = ["hip_1","hip_2","limbs_torso","core_shell","legs","booster_engines"]
## Nothing to compare with: chest_storage_test and chest_racks_test and frame_beams_test take every piece there.
const NO_BASELINE = ["orientation","chest","cockpit","chest_racks","engine_hand_rack"]

func run() -> void:
	setup()
	stock_core_test_bays()
	card_aim()
	var totals := shelf_aim(MAIN.keys().filter(func(section):return section not in DEEP))
	var right: int = totals.foot_2[0]+totals.core_works[0]
	var wrong: int = totals.foot_2[1]+totals.core_works[1]
	expect(right>=973 and wrong<=13,"Aisle 2 shelf centres: %d/1036 right, %d wrong"%[right,wrong])
	finish_as("SHELF_AIM_TEST")

func finish_as(title: String) -> void:
	var passed := checks.all(func(c):return c.passed)
	print(title," PASS " if passed else " FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func card_aim() -> void:
	var missed := []
	var totals := {}
	# Keep the previous aisle counts exact. The frame, signal box and hinges
	# occupy additional cards in the chest banks of aisle six.
	var stand := {}
	var plan: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/head/stand-bays.json"))
	for bay in plan:stand[bay[3]] = true
	expect(stand.size()==136,"136 distinct head stand cards")
	for kind in game.bins:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section in ["orientation","chest_racks","engine_hand_rack"] or game.model.count_at(kind,"bin")==0:continue
		var family: String = game.model.definitions.parts[kind].family
		var centre: Vector3 = game.storage.cards[section][family].origin
		var feet := centre+bin.global_basis.z*1.15
		feet.y = .01
		game.automation.place_player(feet)
		game.camera.position.y = 1.63
		game.automation.look_at_point(centre)
		game._update_target()
		if section=="chest" and stand.erase(family):section = "head_stand"
		totals[section] = totals.get(section,0)+1
		# What only a machine lifts offers no key.
		var key := "" if game.model.definitions.parts[kind].carry_class=="equipment" else "E"
		if game.target.get("kind","")!=kind or game.targeting.offered_key!=key:
			missed.append([kind,game.target.get("kind","")])
	var stocked := {"foot_1":52,"foot_2":112,"hip_1":39,"hip_2":17,"limbs_torso":39,"head":25,
		"leg_drives":83,"core_works":70,"core_shell":47,"legs":0,"cockpit":69,"chest":125+77+42+5,"head_stand":136,"fasteners":43,"booster_engines":76+13+26}
	# Count the planned stock independently of the bins the scene built.
	for column in hall.columns:
		if column.section!="legs":continue
		for family in column.families:
			if family!=null and game.model.count_at(game.storage.by_family[family],"bin")>0:
				stocked.legs += 1
	expect(totals==stocked and missed.is_empty(),"First aim at each stocked card: %s missed %s"%[totals,missed.slice(0,10)])

func shelf_aim(sections: Array) -> Dictionary:
	var totals := {}
	for kind in game.storage.shelf_kinds:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section=="orientation" or game.model.count_at(kind,"bin")==0:continue
		# The calf engine's stand between the leg's: counted by themselves.
		if Core.data(Core.ENGINE).parts.has(kind):section = "leg_engine"
		if section not in sections:
			if not MAIN.has(section) and section not in NO_BASELINE:expect(false,"%s stands in %s, whose shelves no test looks at"%[kind,section])
			continue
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
	for section in sections:
		var result: Array = totals[section]
		var before: Array = MAIN[section]
		expect(result[2]==before[2] and result[0]>=before[0] and result[1]<=before[1],
			"Aim at shelf centres %s: %s vs %s on main"%[section,result,before])
	return totals
