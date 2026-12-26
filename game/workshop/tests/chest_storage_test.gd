extends "res://tests/core_storage_test.gd"
## The chest's first stage in the parts hall (tools/chest_storage.py): every number in
## its place in aisle 6 or the hardware bank, seen between its neighbours, and taken from
## the aisle by real input; what only a machine lifts shows its name until that machine takes it.
var supply: Dictionary
var chest: Array = []

func run() -> void:
	setup()
	supply = Core.data(Core.CHEST)
	for kind in supply.parts:
		if not supply.floor.has(supply.parts[kind].family):chest.append(kind)
	homes()
	await frames(2)
	slots()
	looked_at()
	long_parts()
	for kind in chest:
		if not kind in ["h-06016","w-16","h-20060"] and game.bins[kind].get_meta("section")!="chest":continue
		taken(kind)
		if chest.find(kind)%20==0:await frames(1)
	var passed := checks.all(func(c):return c.passed)
	print("CHEST_STORAGE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func _carry(kind: String) -> String:return game.model.definitions.parts[kind].carry_class

func homes() -> void:
	var homeless := chest.filter(func(kind):return not game.bins.has(kind))
	var elsewhere := chest.filter(func(kind):return game.bins.has(kind) and game.bins[kind].get_meta("section") not in ["chest","fasteners"])
	expect(chest.size()==139 and homeless.is_empty() and elsewhere.is_empty(),"139 chest numbers each have their one home, in aisle 6 or the bank: %d %s %s"%[chest.size(),str(homeless),str(elsewhere)])
	var pieces := 0
	var absent := []
	for item in supply.items:
		if supply.floor.has(item.part_id):
			if game.model.items.has(item.instance_id):absent.append(item.instance_id)
			continue
		pieces += 1
		if not game.model.items.has(item.instance_id) or game.model.items[item.instance_id].location!="bin":absent.append(item.instance_id)
	expect(pieces==656 and absent.is_empty(),"656 pieces are stock, and none of what stands on the open floor is: %d %s"%[pieces,str(absent.slice(0,5))])

## Every part on an open shelf stands inside its own place, on its floor, clear of the sheets beside it.
func slots() -> void:
	var out := []
	for kind in chest:
		var bin: Node3D = game.bins[kind]
		if not bin.has_node("ShelfPart"):continue
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var box := prop.transform*prop.mesh.get_aabb()
		var room: Vector2 = bin.get_meta("opening")
		if box.position.y<-.002 or box.end.y>room.y or box.position.x<-room.x or box.end.x>room.x or box.position.z<-.29 or box.end.z>.30:
			out.append("%s %s in %s"%[kind,str(box),str(room)])
	expect(out.is_empty(),"Every shelved chest part stands inside its place: "+str(out))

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
				for part in [-.4,0.0,.4]:
					var spot := box.get_center()
					spot[axis] += part*box.size[axis]
					var at := prop.global_transform*spot
					var feet: Vector3 = bin.global_transform*Vector3(bin.to_local(at).x+side,0,.30+far)
					feet.y = .01
					game.automation.place_player(feet)
					game.camera.position.y = 1.63
					game.automation.look_at_point(at)
					if _first_seen(at)!=prop:continue
					game._update_target()
					looks[kind] += 1
					if game.target.get("kind","")!=kind:missed.append("%s at %s m, %s aside, %s along: %s"%[kind,far,side,part,game.target.get("kind","")])
	print("LONG_PARTS ",looks)
	for line in missed:print("  ",line)
	expect(missed.is_empty() and looks.values().all(func(n):return n>0),"A long part looked at is the one offered: %d missed %s"%[missed.size(),str(missed.slice(0,6))])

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
	_look(kind)
	var before: int = game.model.count_at(kind,"bin")
	PlayerDriver.new(game).tap(KEY_E)
	var held = game.components.held_body
	match _carry(kind):
		"equipment":
			var machine: String = {"trolley":"parts trolley","hoist":"floor hoist"}.get(supply.parts[kind].carry,"crane")
			var says: String = game.model.carry_item(game.model.find_item(kind,"bin"))
			expect(not is_instance_valid(held) and game.model.count_at(kind,"bin")==before and says.ends_with(" with the %s."%machine),"Hands leave %s to the %s: %s"%[kind,machine,says])
			# No machine takes it yet: the prompt is its name, and E is silent.
			expect(game.hud.text==game.components.title(kind) and game.hud.said.is_empty(),"Only its name on %s: %s / %s"%[kind,game.hud.text,game.hud.said])
		"pocket":
			expect(game.model.count_at(kind,"bin")<before and game.model.pockets.has(kind),"E pockets "+kind)
			game.model.clear_pocket(game.model.pockets.find(kind))
		_:
			expect(is_instance_valid(held) and game.model.items[held.uid].kind==kind,"E takes "+kind)
			if is_instance_valid(held):game.components.drop(true)
