extends "res://tests/kit/stage_section.gd"
## The ways to the chest's racks (tools/chest_racks.py), in the whole hall as it first stands: a player walks from the build
## stand to the front of every number, and the floor hoist rolls up to every piece it lifts. chest_racks_test aims at them.
const Limits = preload("res://tests/kit/layout_limits.gd")
const Hoist = preload("res://scripts/floor_hoist.gd")
const BODY := .26 # half as wide as the player stands
## Before the chest's build lift. And the grid the ways are looked for on.
const BUILD_STAND := Vector2(-7.4,12.4)
const CELL := .06

func run() -> void:
	game = await boot_workshop()
	await frames(4)
	var data: Dictionary = game.storage.racks.data
	var rects: Array = Limits.obstacles(game)
	# The hoist waits before its own bay and rolls out of the way.
	var others: Array = rects.filter(func(r):return not str(r.name).begins_with("floor_hoist"))
	var walks := _walks(others,BODY)
	var turned := func(place: Dictionary) -> Transform3D:return game.storage.racks.get_node(str(place.rack).to_pascal_case()).global_transform
	var cut_off := []
	var walked := 0
	for place in data.places:
		if game.model.definitions.parts[place.kind].get("carry","")=="crane":continue
		var bounds: Array = data.racks.filter(func(r):return r.id==place.rack)[0].bounds
		for at in place.stock:
			walked += 1
			# The places chest_racks_test aims from: straight before it or half a step beside.
			if not [0.0,-.35,.35].any(func(beside):return [.45,.65,1.1].any(func(away):
				var feet: Vector3 = turned.call(place)*Vector3(at[0]+beside,0,bounds[2]-away if place.facing=="front" else bounds[3]+away)
				return walks.has(_cell(Vector2(feet.x,feet.z))))):cut_off.append(place.number)
	expect(walked>120 and cut_off.is_empty(),"From the build stand a player walks before each of the %d pieces hands or the floor hoist take: %s"%[walked,str(cut_off)])
	# The engines' hand rack shares the walkway behind the crane's own racks.
	var hand: Dictionary = preload("res://scripts/hangar_layout.gd").layout().workshop.engine_hand_rack
	var shut: Array = hand.places.filter(func(place):return not walks.has(_cell(Vector2(hand.origin[0]+hand.front+.45,hand.origin[2]-place.seats[0].at[0]))))
	expect(shut.is_empty(),"and before the engines' hand rack: "+str(shut.map(func(place):return place.number)))
	# A crate across the only way in there is found.
	var crate := others+[{"rect":[-5.0,-3.2,37.9,38.85],"body":0,"name":"Crate"}]
	expect(not _walks(crate,BODY).has(_cell(Vector2(hand.origin[0]+hand.front+.45,hand.origin[2]))),"a crate across the way in there shuts it")
	# The machine itself, its hook over each piece it lifts: nothing it meets, a place behind its bar, and a way there from the lift.
	var hoist: Node3D = game.equipment.get_equipment("floor_hoist")
	# From the lift or from its home: the leg members' stands part the two until they sink, long before the armour.
	var rolls := _walks(others,Hoist.ROUND.size.x/2)
	rolls.merge(_walks(others,Hoist.ROUND.size.x/2,Vector2(hoist.global_position.x,hoist.global_position.z)))
	var home := [hoist.global_transform,hoist.height]
	var lifted := 0
	var no_ground := []
	for place in data.places.filter(func(p):return game.model.definitions.parts[p.kind].get("carry","")=="hoist"):
		if not hoist.data.loads.has(place.kind):no_ground.append([place.number,"no eyes"]);continue
		var uids: Array = game.model.items.keys().filter(func(id):return game.model.items[id].kind==place.kind)
		var held: Dictionary = game.storage.racks.stocked[place.kind]
		for k in place.stock.size():
			# The second of a pair may lie turned over: the copy whose eyes are up there.
			var up: Array = uids.filter(func(id):return (held.props[k].global_transform*hoist._slung(id).affine_inverse()).basis.y.y>.999)
			if up.is_empty():no_ground.append([place.number,k,"no eyes up"]);continue
			var uid: String = up[0]
			var at: Transform3D = held.props[k].global_transform*hoist._slung(uid).affine_inverse()
			var way: Vector3 = turned.call(place).basis*Vector3(0,0,1 if place.facing=="front" else -1)
			hoist.height = clampf(at.origin.y+hoist._reach(uid),float(hoist.data.hook[0]),float(hoist.data.hook[1]))
			# What lies on it has gone first.
			var over: Array = data.places.filter(func(p):return p.rack==place.rack and p!=place and p.stock.any(func(one):return one[1]>place.stock[k][1] and absf(one[0]-place.stock[k][0])<.2 and absf(one[2]-place.stock[k][2])<.4))
			var gone: Array = over.map(func(p):return game.storage.racks.stocked[p.kind].bin)+over.filter(func(p):return game.storage.racks.stocked[p.kind].has("spacers")).map(func(p):return game.storage.racks.stocked[p.kind].spacers)
			for j in k:held.solids[j].disabled = true
			for body in gone:body.process_mode = Node.PROCESS_MODE_DISABLED
			await physics_frame
			hoist.height = clampf(at.origin.y+hoist._reach(uid),float(hoist.data.hook[0]),float(hoist.data.hook[1]))
			# Straight before it, the hook over it or as far past it as the hoist still takes.
			var why := ""
			for past in [0.0,.1,.2]:
				var pose := Transform3D(Basis.looking_at(way),Vector3(at.origin.x,0,at.origin.z)-way*(float(hoist.data.reach)-past))
				hoist.global_transform = pose
				var bar: Vector3 = pose*Vector3(0,0,Hoist.BAR.z+Hoist.ELBOW)
				why = ""
				if hoist._depth(pose)>0.0:why = "in the "+hoist._called(hoist._met)
				elif not walks.has(_cell(Vector2(bar.x,bar.z))):why = "no place behind its bar"
				elif not rolls.has(_cell(Vector2(pose.origin.x,pose.origin.z))):why = "no way for the machine"
				if why.is_empty():break
			for j in k:held.solids[j].disabled = false
			for body in gone:body.process_mode = Node.PROCESS_MODE_INHERIT
			lifted += 1
			if not why.is_empty():no_ground.append([place.number,k,why])
	hoist.global_transform = home[0];hoist.height = home[1]
	expect(lifted>30 and no_ground.is_empty(),"The floor hoist rolls up to each of the %d pieces it lifts here: %s"%[lifted,str(no_ground)])
	finish()

func finish() -> void:
	var passed := checks.all(func(c):return c.passed)
	print("CHEST_RACK_WAYS ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)

static func _cell(at: Vector2) -> Vector2i:return Vector2i(roundi(at.x/CELL),roundi(at.y/CELL))

## The floor a body `half` as wide gets to from there between those rectangles.
func _walks(rects: Array, half: float, from := BUILD_STAND) -> Dictionary:
	var shut := {}
	for r in rects:
		var a := _cell(Vector2(r.rect[0]-half,r.rect[2]-half));var b := _cell(Vector2(r.rect[1]+half,r.rect[3]+half))
		for x in range(a.x,b.x+1):
			for z in range(a.y,b.y+1):
				var at := Vector2(x,z)*CELL
				if at.x>r.rect[0]-half and at.x<r.rect[1]+half and at.y>r.rect[2]-half and at.y<r.rect[3]+half:shut[Vector2i(x,z)] = true
	var hall := Rect2(Limits.X0+half,Limits.Z0+half,Limits.X1-Limits.X0-half*2,Limits.Z1-Limits.Z0-half*2)
	var next: Array[Vector2i] = [_cell(from)]
	var got := {next[0]:true}
	while not next.is_empty():
		var at: Vector2i = next.pop_back()
		for step in [Vector2i.LEFT,Vector2i.RIGHT,Vector2i.UP,Vector2i.DOWN]:
			var to: Vector2i = at+step
			if got.has(to) or shut.has(to) or not hall.has_point(Vector2(to)*CELL):continue
			got[to] = true;next.append(to)
	return got
