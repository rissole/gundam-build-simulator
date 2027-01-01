extends "res://tests/core_storage_test.gd"
## The chest's first stage in the parts hall (tools/chest_storage.py): every number in
## its place on the existing shelves or in the hardware bank, seen between its neighbours, and taken from
## the aisle by real input; what only a machine lifts shows its name until that machine takes it.
var supply: Dictionary
var chest: Array = []

func run() -> void:
	setup()
	supply = Core.data(Core.CHEST)
	for kind in supply.parts:
		if not supply.floor.has(supply.parts[kind].family):chest.append(kind)
	homes()
	if checks.any(func(c):return not c.passed):
		print("CHEST_STORAGE FAIL ", checks.size(), " checks")
		game.free()
		quit(1)
		return
	await frames(2)
	slots()
	# The four mounts start from their bases, in their drawer: taken as builds (mount_bench_test).
	var bases := chest.filter(func(kind):return game.model.count_at(kind,"bin")==0)
	var roots := {}
	for id in game.model.assemblies:
		var assembly: Dictionary = game.model.assemblies[id]
		var sid: String = game.runtime.definition(id).get("root_slot","")
		var uid: String = assembly.slots.get(sid,"")
		if game.model.items.has(uid):roots[game.model.items[uid].kind] = true
	for kind in bases:expect(roots.has(kind),"out-of-bin kind starts in an assembly root: "+kind)
	for i in 2:
		var id := "chest_hub_motor" if i==0 else "left_chest_hub_motor"
		var root := "CH-480__00"+str(i+1)
		expect(game.model.assemblies[id].slots[root]==root,"each motor starts from its own housing "+root)
	chest = chest.filter(func(kind):return kind not in bases)
	looked_at()
	long_parts()
	from_the_next_aisle()
	straight_looks()
	await past_a_build()
	for kind in chest:
		if not kind in ["h-06016","w-16","h-20060","n-24","ch-601-r","ch-924"] and game.bins[kind].get_meta("section") not in ["chest","core_shell","cockpit","core_works","leg_drives","booster_engines","foot_2"]:continue
		taken(kind)
		if chest.find(kind)%20==0:await frames(1)
	var passed := checks.all(func(c):return c.passed)
	print("CHEST_STORAGE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func _carry(kind: String) -> String:return game.model.definitions.parts[kind].carry_class

func homes() -> void:
	var homeless := chest.filter(func(kind):return not game.bins.has(kind))
	var assigned := {"ch-778-c":"hip_1","ch-628":"hip_1","ch-629":"hip_1","ch-630":"limbs_torso","ch-898":"leg_drives","ch-897":"booster_engines","h-16040":"leg_drives","ch-601-r":"legs","ch-924":"legs"}
	for kind in homeless:
		var family: String = supply.parts[kind].family
		for column in game.storage.hall.columns:
			if family in column.families and column.has("levels"):
				print("MISSING BIN ", family, " in ", column.section, " position ", column.families.find(family)+1, " levels ", column.levels)
	var elsewhere := []
	for kind in chest:
		if not game.bins.has(kind):continue
		var section: String = game.bins[kind].get_meta("section")
		if assigned.has(kind):
			if section!=assigned[kind]:elsewhere.append(kind)
		elif section not in ["chest","core_shell","cockpit","core_works","leg_drives","booster_engines","foot_2","fasteners"]:
			elsewhere.append(kind)
	expect(not chest.is_empty() and homeless.is_empty() and elsewhere.is_empty(),"chest numbers each have their one home, in the planned aisles or bank: %d %s %s"%[chest.size(),str(homeless),str(elsewhere)])
	var pieces := 0
	var absent := []
	# Every piece is in the game once: stock on its shelf or rack, or a piece the base is built from.
	var built: Array = JSON.parse_string(FileAccess.get_file_as_string("res://assets/chest/chest-build.json")).items.map(func(item):return item.instance_id)
	var held := {}
	for item in game.model.items.values():held[item.source_id] = held.get(item.source_id,0)+1
	var included := {}
	for id in built:
		if included.has(id):absent.append(id)
		included[id] = true
	for item in supply.items:
		if not supply.floor.has(item.part_id):pieces += 1
		if held.get(item.instance_id,0)!=1 or not game.model.items.has(item.instance_id):absent.append(item.instance_id)
		elif not included.has(item.instance_id) and game.model.items[item.instance_id].location!="bin":absent.append(item.instance_id)
	expect(pieces>0 and absent.is_empty(),"pieces are stock on the shelves, and so is all on the racks (chest_racks_test) but the base's: %d %s"%[pieces,str(absent.slice(0,5))])

## Every part on an open shelf stands inside its own place, on its floor, clear of the sheets beside it.
func slots() -> void:
	var out := []
	for kind in chest:
		var bin: Node3D = game.bins[kind]
		if not bin.has_node("ShelfPart"):continue
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var box := prop.transform*prop.mesh.get_aabb()
		var room: Vector2 = bin.get_meta("opening")
		if _stands_out(box,room):
			# A leaning round part's own box has corners the part hasn't.
			var points: PackedVector3Array = prop.transform*prop.mesh.get_faces()
			box = AABB(points[0],Vector3.ZERO)
			for point in points:box = box.expand(point)
			if _stands_out(box,room):out.append("%s %s in %s"%[kind,str(box),str(room)])
	expect(out.is_empty(),"Every shelved chest part stands inside its place: "+str(out))

func _stands_out(box: AABB, room: Vector2) -> bool:
	return box.position.y<-.002 or box.end.y>room.y or box.position.x<-room.x or box.end.x>room.x or box.position.z<-.29 or box.end.z>.30

## Aimed at from the middle of the aisle, standing and crouched, each place offers its own part.
func looked_at() -> void:
	var missed := []
	var looks := 0
	for crouched in [false,true]:
		game.crouched = crouched
		game.camera.position.y = .93 if crouched else 1.63
		for kind in chest:
			_look(kind)
			looks += 1
			if game.target.get("kind","")!=kind or game.targeting.offered_key!=("" if _carry(kind)=="equipment" else "E"):
				missed.append("%s %s: %s '%s'"%[kind,"crouched" if crouched else "standing",game.target.get("kind",""),game.targeting.offered_key])
	game.crouched = false
	game.camera.position.y = 1.63
	expect(missed.is_empty(),"Each chest part answers from the aisle: %d of %d looks missed %s"%[missed.size(),looks,str(missed.slice(0,12))])

## Standing 1.2 to 2 m off and looking at a long part, anywhere along it where nothing stands
## before it: the shelf offers that part, not the one the look passes over. The hip panels' rack too.
## Only where the look enters the bay within reach: further off, a neighbour in reach keeps its E.
func long_parts() -> void:
	scenery.clear()
	for node in game.storage.find_children("ShelfPart","MeshInstance3D",true,false):
		if node.visible:_obstacle(node.mesh,node.global_transform,node)
	for batch in game.storage.fitting_batches:
		for pose in batch.poses:_obstacle(batch.full,pose)
	var looks := {}
	var missed := []
	for kind in chest+["pv-540","pv-541","pv-550","pv-551"]:
		var bin: Node3D = game.bins[kind]
		if not bin.has_node("ShelfPart"):continue
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var box := prop.mesh.get_aabb()
		var axis := box.size.max_axis_index()
		if box.size[axis]<.75:continue
		looks[kind] = 0
		for far in [1.2,1.6,2.0]:
			for side in [-.6,0.0,.6]:
				var samples := []
				for part in ([-.4,0.0,.4,-.495,.495] if kind in ["ch-606","ch-895-c"] else [-.4,0.0,.4]):
					var spot := box.get_center()
					spot[axis] += part*box.size[axis]
					if kind=="ch-895-c" and absf(part)>.49:spot.z -= spot.y*tan(deg_to_rad(4))
					samples.append(spot)
				# The original rays can all pass through the hole in a seal.
				# Include actual rubber faces around the perimeter as well.
				if kind in ["ch-606","ch-879-k","ch-895-c"]:
					var faces := prop.mesh.get_faces()
					for i in range(0,faces.size(),3*maxi(1,faces.size()/36)):
						samples.append((faces[i]+faces[i+1]+faces[i+2])/3.0)
				for spot in samples:
					var at: Vector3 = prop.global_transform*spot
					var feet: Vector3 = bin.global_transform*Vector3(bin.to_local(at).x+side,0,.30+far)
					feet.y = .01
					game.automation.place_player(feet)
					game.camera.position.y = 1.63
					game.automation.look_at_point(at)
					var eye := bin.to_local(game.camera.global_position)
					if eye.distance_to(eye.lerp(bin.to_local(at),(eye.z-.30)/(eye.z-bin.to_local(at).z)))>game.REACH or _first_seen(at)!=prop:continue
					game._update_target()
					looks[kind] += 1
					if game.target.get("kind","")!=kind:missed.append("%s at %s m, %s aside, %s along: %s"%[kind,far,side,(spot[axis]-box.get_center()[axis])/box.size[axis],game.target.get("kind","")])
	print("LONG_PARTS ",looks)
	for line in missed:print("  ",line)
	expect(missed.is_empty() and looks.values().all(func(n):return n>0),"A long part looked at is the one offered: %d missed %s"%[missed.size(),str(missed.slice(0,6))])

## The thigh stays by the hip panels' rack, seen from their own aisle: the panels two aisles on,
## behind the closed backs, don't take the look.
func from_the_next_aisle() -> void:
	var missed := []
	for kind in ["lg-266-l","lg-271-l"]:
		var bin: Node3D = game.bins[kind]
		var card: Vector3 = bin.to_global(bin.get_meta("print_centre"))
		for turn in [0.0,.35]:
			game.automation.place_player(Vector3(card.x,.01,card.z)+bin.global_basis.z*1.3)
			game.automation.look_at_point(card+Vector3.UP*turn)
			game._update_target()
			if game.target.get("kind","")!=kind or game.targeting.offered_key!="E":missed.append("%s %s up: %s '%s'"%[kind,turn,game.target.get("kind",""),game.targeting.offered_key])
	expect(missed.is_empty(),"The thigh stays answer from aisle 5, not the panels behind the backs: "+str(missed))

## In the bays seen through, the rule for a look straight ahead changes the answer only to what the
## look meets first: a deck, arm, sheet or bar before the stock leaves it as it was.
func straight_looks() -> void:
	var rule: Array[String] = game.storage.see_through
	var none: Array[String] = []
	var cards := []
	for kind in rule:cards.append([game.bins[kind],game.bins[kind].global_transform.affine_inverse()])
	var looks := 0
	var changed := 0
	var wrong := []
	for kind in ["pv-540","ch-113-l","ch-214","ch-120-l","ch-138","ch-130"]:
		var bin: Node3D = game.bins[kind]
		var card: Vector3 = bin.to_global(bin.get_meta("print_centre"))
		for far in [1.0,1.6]:
			for side in [-.5,0.0,.5]:
				var feet := card+bin.global_basis*Vector3(side,0,far)
				feet.y = .01
				game.automation.place_player(feet)
				game.camera.position.y = 1.63
				for dx in [-.15,0.0,.15]:
					for dy in [-.5,-.3,-.05,0.0,.05,.2,.35,.5]:
						game.automation.look_at_point(card+bin.global_basis*Vector3(dx,dy,0))
						looks += 1
						var ahead: Dictionary = game.targeting._straight_ahead()
						if ahead.is_empty():continue
						game.storage.see_through = none
						game._update_target()
						var before := [game.target.get("kind",""),game.targeting.offered_key]
						game.storage.see_through = rule
						game._update_target()
						if before==[game.target.get("kind",""),game.targeting.offered_key]:continue
						changed += 1
						var eye: Vector3 = game.camera.global_position
						var way: Vector3 = -game.camera.global_basis.z
						var first := _first_seen(eye+way*4.0)
						var seen: String = str(first.get_parent().get_meta("bin_kind")) if first!=null else ""
						for entry in cards:
							var from: Vector3 = entry[1]*eye
							var along: Vector3 = entry[1].basis*way
							var hit: Vector3 = from+along*((entry[0].get_meta("print_centre").z-from.z)/along.z)
							if from.z>.3 and along.z<0 and entry[0].get_meta("card").has_point(Vector2(hit.x,hit.y)):seen = entry[0].get_meta("bin_kind")
						if game.target.get("kind","")!=seen:wrong.append("%s %s m %s aside, %s %s: %s for %s, met %s"%[kind,far,side,dx,dy,game.target.get("kind",""),before[0],seen])
	print("STRAIGHT_LOOKS ",looks," looks, ",changed," changed")
	expect(changed>0 and wrong.is_empty(),"A look at bare steel keeps its answer: %d of %d changed, %d wrongly %s"%[changed,looks,wrong.size(),str(wrong.slice(0,6))])

## A build at waist height before the arm racks is picked from every look that picked it without the rule.
func past_a_build() -> void:
	var rule: Array[String] = game.storage.see_through
	var none: Array[String] = []
	var body: Node3D = game.bodies.junction_box
	var place: Transform3D = body.global_transform
	var location: String = game.model.assemblies.junction_box.location
	game.model.assemblies.junction_box.location = "loose"
	for kind in ["pv-540","ch-130"]:
		var bin: Node3D = game.bins[kind]
		var spot: Vector3 = bin.global_transform*Vector3(0,0,.7)
		body.global_position = Vector3(spot.x,.9,spot.z)
		await frames(2)
		var middle: Vector3 = body.global_transform*preload("res://scripts/solid_handling.gd").bounds(body).get_center()
		var feet: Vector3 = bin.global_transform*Vector3(0,0,1.9)
		feet.y = .01
		game.automation.place_player(feet)
		game.camera.position.y = 1.63
		var picked := [0,0]
		for dx in range(-3,4):
			for dy in range(-3,4):
				game.automation.look_at_point(middle+bin.global_basis*Vector3(dx*.08,dy*.08,0))
				if game.targeting.pickup_surfaces.ray_hit(body,game.camera.global_position,-game.camera.global_basis.z,6.0).is_empty():continue
				for i in 2:
					game.storage.see_through = [none,rule][i]
					game._update_target()
					if game.target.get("build","")=="junction_box" and game.targeting.offered_key=="E":picked[i] += 1
		expect(picked[0]>5 and picked[1]==picked[0],"A build before %s is picked from as many looks: %d of %d"%[kind,picked[1],picked[0]])
	game.model.assemblies.junction_box.location = location
	body.global_transform = place
	await frames(1)

## The shelf part a look at `at` meets first, on the real meshes; null where a deck, arm or sheet does.
func _first_seen(at: Vector3) -> Node:
	var eye: Vector3 = game.camera.global_position
	var beyond := at+(at-eye).normalized()*.3
	var nearest := INF
	var first: Node = null
	for s in scenery:
		if s[0].intersects_segment(eye,beyond)==null:continue
		if not triangles.has(s[1]):triangles[s[1]] = s[1].generate_triangle_mesh()
		var hit: Dictionary = triangles[s[1]].intersect_segment(s[2]*eye,s[2]*beyond)
		if hit.is_empty():continue
		var away: float = (s[2].affine_inverse()*hit.position).distance_to(eye)
		if away<nearest:
			nearest = away
			first = s[3]
	return first

func _look(kind: String) -> void:
	var bin: Node3D = game.bins[kind]
	var at: Vector3 = game.storage.aim_point(bin)
	game.automation.place_player(Vector3(at.x,.01,at.z)+bin.global_basis.z*1.1)
	game.automation.look_at_point(at)
	game._update_target()

func taken(kind: String) -> void:
	game.hud.said = ""
	_look(kind)
	var withheld: String = game.targeting.refusal
	expect(game.hud.said.is_empty(),"Looking at "+kind+" gives no error")
	var before: int = game.model.count_at(kind,"bin")
	PlayerDriver.new(game).tap(KEY_E)
	var held = game.components.held_body
	match _carry(kind):
		"equipment":
			var machine: String = {"trolley":"parts trolley","hoist":"floor hoist"}.get(supply.parts[kind].carry,"crane")
			# What the hoist can't reach in its shelf comes to it on the trolley.
			if supply.parts[kind].carry=="hoist" and game.model.support_definitions.parts_trolley.parts.has(kind):machine = "parts trolley"
			var says: String = game.model.carry_item(game.model.find_item(kind,"bin"))
			var named: bool = says==("Bring the parts trolley" if machine=="parts trolley" else "Use the "+machine)
			expect(not is_instance_valid(held) and game.model.count_at(kind,"bin")==before and named,"Hands leave %s to the %s: %s"%[kind,machine,says])
			# The fixture records the raw caption, before HUD hides the reason.
			var expected := says if game.model.machine_takes(kind) else ""
			var name: String = game.hud.text.trim_suffix(withheld).trim_suffix("\n")
			expect(name==game.components.title(kind) and withheld==expected and game.hud.said==expected,
				"Name on aim and machine on E for %s: %s / %s"%[kind,name,game.hud.said])
		"pocket":
			expect(game.model.count_at(kind,"bin")<before and game.model.pockets.has(kind),"E pockets "+kind)
			game.model.clear_pocket(game.model.pockets.find(kind))
		_:
			expect(is_instance_valid(held) and game.model.items[held.uid].kind==kind,"E takes "+kind)
			if is_instance_valid(held):game.components.drop(true)
