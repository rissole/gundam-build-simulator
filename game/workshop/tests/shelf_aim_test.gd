extends "res://tests/parts_hall_test.gd"
## Every stocked shelf in the parts hall from its aisle: a first look at its card takes it, and of
## 28 looks at its middle from near, far and aside, those that see the part take that part.
## shelf_aim_deep_test looks at the other sections' middles, beside this one.

const DEEP = ["hip_1","hip_2","limbs_torso","core_shell","legs","booster_engines","booster_bells"]
## Their own tests take every piece there: chest_storage_test, chest_racks_test, frame_beams_test.
const ELSEWHERE = ["orientation","chest","cockpit","chest_racks","engine_hand_rack","fasteners"]
## Of the looks in reach that see a part, how many take it, and how many looks may take a part
## that isn't the one in sight. The same for every section, whatever stands there.
const TAKEN = .89
const WRONG = .07

func run() -> void:
	setup()
	stock_core_test_bays()
	card_aim()
	shelf_aim(hall_sections().filter(func(section):return section not in DEEP))
	finish_as("SHELF_AIM_TEST")

func finish_as(title: String) -> void:
	var passed := checks.all(func(c):return c.passed)
	print(title," PASS " if passed else " FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func card_aim() -> void:
	var missed := []
	var totals := {}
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
		totals[section] = totals.get(section,0)+1
		# What only a machine lifts offers no key.
		var key := "" if game.model.definitions.parts[kind].carry_class=="equipment" else "E"
		if game.target.get("kind","")!=kind or game.targeting.offered_key!=key:
			missed.append([kind,game.target.get("kind","")])
	# Count the planned stock independently of the bins the scene built.
	var planned := {}
	for column in hall.columns:
		for family in column.families:
			if family!=null and game.storage.by_family.has(family) and game.model.count_at(game.storage.by_family[family],"bin")>0:
				planned.get_or_add(column.section,{})[family] = true
	for section in planned:
		if section in totals:expect(totals[section]>=planned[section].size(),"every planned card of %s is looked at: %d of %d"%[section,totals[section],planned[section].size()])
	expect(totals.size()>=14 and missed.is_empty(),"First aim at each stocked card: %s missed %s"%[totals,missed.slice(0,10)])

## The hall's sections, the calf engine's stand between the leg's by itself.
func hall_sections() -> Array:
	var sections := {"leg_engine":true}
	for column in hall.columns:
		if column.section not in ELSEWHERE:sections[column.section] = true
	return sections.keys()

## What a look at a shelf meets first: a part's kind, "divider", or "" for neither.
func met(near: Array, bin: Node3D, centre: Vector3) -> String:
	var eye: Vector3 = game.camera.global_position
	var way := (centre-eye).normalized()
	var surfaces = game.targeting.pickup_surfaces
	var nearest := INF
	var found := ""
	for kind in near:
		var prop: MeshInstance3D = game.bins[kind].get_node("ShelfPart")
		var at: float = surfaces.mesh_hit(prop.mesh,prop.global_transform,eye,way)
		if at<nearest:
			nearest = at
			found = kind
	for steel in bin.get_meta("steel",[]):
		if surfaces.mesh_hit(steel[0],steel[1],eye,way)<nearest:return "divider"
	return found

## The bell sleeves, plates and seals are hollow. Use the centre of a
## triangle on the upper rim so the sample rays hit material.
func rim_point(prop: MeshInstance3D) -> Vector3:
	var box: AABB = prop.global_transform*prop.mesh.get_aabb()
	var top := box.get_center()+Vector3.UP*box.size.y*.5
	var faces := prop.global_transform*prop.mesh.get_faces()
	var best := INF
	var point := Vector3.ZERO
	for i in range(0,faces.size(),3):
		var middle := (faces[i]+faces[i+1]+faces[i+2])/3.0
		var distance := top.distance_squared_to(middle)
		if distance<best:
			best = distance
			point = middle
	return point

func shelf_aim(sections: Array) -> Dictionary:
	var totals := {}
	var stocked: Array = game.storage.shelf_kinds.filter(func(kind):return game.bins[kind].get_meta("section")!="orientation" and game.model.count_at(kind,"bin")>0)
	for kind in stocked:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if Core.data(Core.ENGINE).parts.has(kind):section = "leg_engine"
		if section not in sections:
			expect(section in ELSEWHERE or section in DEEP or DEEP==sections,"%s stands in %s, whose shelves some test looks at"%[kind,section])
			continue
		var near: Array = stocked.filter(func(other):return game.bins[other].global_position.distance_to(bin.global_position)<3)
		# Looks that see the part, those that take it, those that take a part they don't see.
		var count: Array = totals.get_or_add(section,[0,0,0])
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var centre := rim_point(prop) if section=="booster_bells" else (prop.global_transform*prop.mesh.get_aabb()).get_center()
		var card: Vector3 = game.storage.aim_point(bin)
		for distance in [.8,1.2,1.6,2.0]:
			for side in [-1.2,-.8,-.4,0,.4,.8,1.2]:
				var feet: Vector3 = card+bin.global_basis*Vector3(side,0,distance)
				feet.y = .01
				game.automation.place_player(feet)
				game.camera.position.y = 1.63
				game.automation.look_at_point(centre)
				game._update_target()
				var seen := met(near,bin,centre)
				var offered: String = game.target.get("kind","") if game.targeting.offered_key=="E" else ""
				if seen==kind and centre.distance_to(game.camera.global_position)<=game.REACH:
					count[0] += 1
					if offered==kind:count[1] += 1
				if offered!="" and offered!=kind and seen!="divider" and offered!=seen:count[2] += 1
	print("SHELF_AIM ",totals)
	for section in sections:
		var count: Array = totals.get(section,[0,0,0])
		expect(count[0]>0 and count[1]>=TAKEN*count[0] and count[2]<=WRONG*count[0],"Looks at the shelves of %s take the part in sight: %d of %d, another %d times"%[section,count[1],count[0],count[2]])
	return totals
