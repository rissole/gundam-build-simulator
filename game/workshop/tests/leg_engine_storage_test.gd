extends "res://tests/chest_storage_test.gd"
## The calf engines' parts in the parts hall (tools/leg_engine_storage.py): every number in its
## one place in aisle 1, aisle 5 or the hardware bank, seen from the aisle standing and crouched,
## and taken there by real input.

const BEGIN = ["lg-601","lg-621","lg-628","lg-642"]

func run() -> void:
	setup()
	supply = Core.data(Core.ENGINE)
	chest = supply.parts.keys()+supply.shared_kinds.values()
	homes()
	await frames(2)
	slots()
	# These begin a build: the first engine has these on the shelves (tests/kit/leg_engine_bench.gd).
	for kind in BEGIN:chest.erase(kind)
	looked_at()
	long_parts()
	rings_from_aside()
	for kind in chest:
		taken(kind)
		if chest.find(kind)%20==0:await frames(1)
	var passed := checks.all(func(c):return c.passed)
	print("LEG_ENGINE_STORAGE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

## The thin rings stand edge on between framed sheets: a look through one's middle, from well aside
## too, is at that ring, not at the next one seen through it.
func rings_from_aside() -> void:
	var missed := []
	var looks := 0
	for kind in ["or-412","or-470","or-536","lg-622","lg-645","or-374"]:
		var bin: Node3D = game.bins[kind]
		var at: Vector3 = bin.get_node("ShelfPart").global_transform*bin.get_node("ShelfPart").mesh.get_aabb().get_center()
		for side in [-.5,-.25,.25,.5]:
			for up in [-.06,.06]:
				var feet: Vector3 = bin.global_transform*Vector3(side,0,1.45);feet.y = .01
				game.automation.place_player(feet)
				game.camera.position.y = 1.63
				game.automation.look_at_point(at+Vector3.UP*up)
				game._update_target()
				looks += 1
				if game.target.get("kind","")!=kind:missed.append("%s %s aside: %s"%[kind,side,game.target.get("kind","")])
	expect(missed.is_empty(),"A thin ring looked at from aside is the one offered: %d of %d looks missed %s"%[missed.size(),looks,str(missed)])

func homes() -> void:
	# The M36 nut has its drawer among the chest's, in aisle 6.
	var elsewhere := chest.filter(func(kind):return not game.bins.has(kind) or game.bins[kind].get_meta("section") not in (["chest"] if kind=="n-36" else ["leg_drives","legs","fasteners"]))
	expect(chest.size()==75 and elsewhere.is_empty(),"75 engine numbers each have their one home, in aisle 1, aisle 5 or the bank: %d %s"%[chest.size(),str(elsewhere)])
	var absent: Array = supply.items.filter(func(item):return not game.model.items.has(item.instance_id) or game.model.items[item.instance_id].location!="bin").map(func(item):return item.instance_id)
	var loose: Array = absent.filter(func(uid):return "__EA" in uid)
	var installed: Array = absent.filter(func(uid):return "__EB" in uid)
	expect(supply.items.size()==406 and loose.size()==4 and loose.all(func(uid):return game.model.items[uid].kind in BEGIN),"The first engine's 203 pieces include four starters.")
	expect(installed.size()==203 and installed.all(func(uid):return game.model.items[uid].location=="installed" and game.model.top_level(game.model.items[uid].owner)=="leg_engine_2"),"The second engine owns its own 203 pieces including every shared fastener.")
