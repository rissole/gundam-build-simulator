extends "res://tests/core_storage_test.gd"
## The chest's largest pieces on the open floor (tools/chest_racks.py): every piece on its
## rack with its number on it, offered from a walkway, with room in front for the machine that
## takes it, and leaving one by one from where it stands.
const Limits = preload("res://tests/kit/layout_limits.gd")
const Hoist = preload("res://scripts/floor_hoist.gd")
## The floor hoist: from its hook to its back wheels and a walkway behind, and its width.
const HOIST_GROUND := 2.01
const HOIST_WIDE := .90
const BODY := .26 # half as wide as the player stands
## Known fault, handed over in RD4-handoff.md: the engines' hand rack stands 240 mm before these web plates, and the
## backs' rack against the roof's. Their racks have to move. A number leaves this list when a player can stand before it.
const SHUT_IN := ["CH-919-B","CH-902-B","CH-906-H","CH-909-R","CH-909-L","CH-910-R","CH-910-L","CH-911-R","CH-911-L","CH-912-R","CH-912-L"]
const HOISTED := ["CH-812","CH-813","CH-802-R","CH-802-L","CH-816","CH-107","CH-363","CH-367-L","CH-367-R","CH-231"]

func run() -> void:
	setup()
	await frames(2)
	var data: Dictionary = game.storage.racks.data
	var supply: Dictionary = Core.data(Core.CHEST)
	# Each rack lies in its own axes, turned.
	var frame := func(rack: String) -> Transform3D:return game.storage.racks.get_node(rack.to_pascal_case()).global_transform
	# What a build takes from its rack isn't stock: the crane's own beams lie there (chest_base_input_test), the rack draws no second copy.
	var build: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/chest/chest-build.json"))
	# A load that is a build of its own lies there as its first piece, if a rack holds it at all.
	var firsts := {}
	for parent in build.parents:firsts[parent.id] = parent.get("base","")
	# The front rail has none: its halves come from a shelf.
	var base: Array = build.cranes.map(func(trip):return game.model.items.get(firsts.get(trip.load_uid,trip.load_uid),{}).get("kind",""))
	var pieces := 0
	var wrong := []
	for place in data.places:
		pieces += place.stock.size()
		var bin: Node3D = game.bins.get(place.kind)
		var held: Dictionary = game.storage.racks.stocked[place.kind]
		var stock: int = place.stock.size()-place.get("trips",[]).size()
		if bin==null or game.model.count_at(place.kind,"bin")!=stock or not place.number in supply.floor:wrong.append(place.number);continue
		var bounds: Array = data.racks.filter(func(r):return r.id==place.rack)[0].bounds
		for k in place.stock.size():
			var box: AABB = frame.call(place.rack).affine_inverse()*held.props[k].global_transform*held.props[k].mesh.get_aabb()
			if place.get("mesh_bounds",false):
				var pose: Transform3D = frame.call(place.rack).affine_inverse()*held.props[k].global_transform
				var vertices: PackedVector3Array = held.props[k].mesh.get_faces()
				box = AABB(pose*vertices[0],Vector3.ZERO)
				for v in vertices:box = box.expand(pose*v)
				if (box.size-AssemblyRuntime.vec(place.size)).length()>.002:wrong.append([place.number,k,box.size])
			var on: bool = absf(box.position.y-place.stock[k][1])<.003 and box.position.x>bounds[0]-.01 and box.end.x<bounds[1]+.01 and box.position.z>bounds[2]-.01 and box.end.z<bounds[3]+.01
			if k>=stock:on = not held.props[k].visible and held.solids[k].disabled
			elif stock<place.stock.size():on = on and held.props[k].visible and not held.solids[k].disabled and absf(box.get_center().x-place.stock[place.stock.size()-stock+k][0])<.002
			elif not held.props[k].visible:on = false
			if not on:wrong.append([place.number,k,box])
	expect(data.places.size()==127 and pieces==185 and wrong.is_empty(),"127 numbers, 185 pieces, each lying on its own rack: %d, %d %s"%[data.places.size(),pieces,str(wrong.slice(0,4))])
	# What it lies on is solid right under it: the floor hoist asks that of a part on its hook (floor_hoist.gd _carried).
	await physics_frame
	var afloat := [];var caught := []
	var space: PhysicsDirectSpaceState3D = game.get_world_3d().direct_space_state;var stock: Array[RID] = []
	for bin in game.bins.values():
		if bin is CollisionObject3D:stock.append(bin.get_rid())
	# What hangs in its bearers by a shoulder is the crane's, never the floor hoist's.
	for place in data.places.filter(func(p):return not p.has("hangs")):
		# The upper one of a pile lies on the one below it.
		for at in place.stock.filter(func(one):return not place.stock.any(func(low):return low[1]<one[1]-.01 and absf(low[0]-one[0])<.01 and absf(low[2]-one[2])<.01)):
			var stands: Transform3D = frame.call(place.rack)*Transform3D(Basis.IDENTITY,Vector3(at[0],at[1],at[2]))
			var size := AssemblyRuntime.vec(place.size);var box := AABB(Vector3(-size.x/2,0,-size.z/2),size)
			if not Hoist.rests(space,stands,box,stock):afloat.append(place.number)
			# Lifted off by more than the hoist looks for, nothing does: the question is a real one.
			if place.bed != "deck" and place.stock.size()==1 and Hoist.rests(space,stands.translated(Vector3.UP*.20),box,stock):caught.append(place.number)
	expect(afloat.is_empty(),"Something solid carries each of them: "+str(afloat))
	expect(caught.is_empty(),"and nothing does once it is lifted: "+str(caught))
	var cards := 0
	for node in game.storage.racks.find_children("Cards","MultiMeshInstance3D",true,false):cards += node.multimesh.instance_count
	expect(cards==127,"One card a number: %d"%cards)
	var missed := []
	var rects: Array = Limits.obstacles(game)
	for place in data.places.filter(func(p):return not base.has(p.kind)):
		var bin: Node3D = game.bins[place.kind]
		var offered: String = "" if game.model.definitions.parts[place.kind].carry_class=="equipment" else "E"
		var seen := 0
		var shut_by := {}
		for beside in [0.0,-.35,.35]:
			for away in [.45,.65,1.1,1.5]:
				var feet: Vector3 = bin.global_transform*Vector3(beside,0,.27+away);feet.y = .01
				# Another rack before it leaves nowhere to stand.
				var inside: Array = rects.filter(func(r):return feet.x>r.rect[0]-BODY and feet.x<r.rect[1]+BODY and feet.z>r.rect[2]-BODY and feet.z<r.rect[3]+BODY)
				if not inside.is_empty():
					shut_by[inside[0].name] = true
					continue
				for high in [.13,clampf(place.size[1]*.6,.13,1.2)]:
					game.automation.place_player(feet)
					game.camera.position.y = 1.63
					game.automation.look_at_point(bin.global_transform*Vector3(0,high,.27))
					game._update_target()
					if game.target.get("kind","")==place.kind and game.targeting.offered_key==offered:seen += 1
			if seen>0:break
		if (seen==0)!=(place.number in SHUT_IN):missed.append("%s: %s '%s', before it %s"%[place.number,game.target.get("kind",""),game.targeting.offered_key,", ".join(shut_by.keys())])
	expect(missed.is_empty(),"Every number but the %d shut in is offered from clear floor before it: %s"%[SHUT_IN.size(),str(missed)])
	var shut := []
	for place in data.places.filter(func(p):return p.number in HOISTED):
		var bounds: Array = data.racks.filter(func(r):return r.id==place.rack)[0].bounds
		for at in place.stock:
			var z0: float = bounds[2]-HOIST_GROUND if place.facing=="front" else bounds[3]+.005
			var room: AABB = frame.call(place.rack)*AABB(Vector3(at[0]-HOIST_WIDE/2,0,z0),Vector3(HOIST_WIDE,1,HOIST_GROUND-.005))
			var ground := Rect2(room.position.x,room.position.z,room.size.x,room.size.z)
			for r in rects:
				if ground.intersects(Rect2(r.rect[0],r.rect[2],r.rect[1]-r.rect[0],r.rect[3]-r.rect[2])):shut.append([place.number,r.name]);break
	expect(shut.is_empty(),"The floor hoist has its ground before all it takes: "+str(shut))
	# Two that lie side by side and are no crane load go one by one: the next is always the bin's own, the other stays where it stood.
	var racks: Node3D = game.storage.racks
	var steps := []
	var pair: Dictionary = data.places.filter(func(p):return p.stock.size()==2 and p.get("trips",[]).is_empty() and absf(p.stock[0][0]-p.stock[1][0])>.1)[0]
	for left in [2,1,0,2]:
		racks.restock(pair.kind,left)
		var held: Dictionary = racks.stocked[pair.kind]
		var stand: Array = held.props.filter(func(p):return p.visible).map(func(p):return snappedf((frame.call(pair.rack).affine_inverse()*p.global_transform*p.mesh.get_aabb()).get_center().x,.01))
		var want: Array = held.stock.slice(2-left).map(func(p):return snappedf(p.x,.01))
		if stand!=want or held.solids.filter(func(s):return not s.disabled).size()!=left:steps.append([left,stand,want])
	expect(steps.is_empty(),"Pieces leave one by one, the rest stay put: "+str(steps))
	var passed := checks.all(func(c):return c.passed)
	print("CHEST_RACKS ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)
