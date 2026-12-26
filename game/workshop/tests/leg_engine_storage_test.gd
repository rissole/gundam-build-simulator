extends "res://tests/chest_storage_test.gd"
## The calf engines' parts in the parts hall (tools/leg_engine_storage.py): every number in its
## one place in aisle 1, aisle 5 or the hardware bank, seen from the aisle standing and crouched,
## and taken there by real input; what only the parts trolley carries shows its name.

func run() -> void:
	setup()
	supply = Core.data(Core.ENGINE)
	chest = supply.parts.keys()+supply.shared_kinds.values()
	homes()
	await frames(2)
	slots()
	looked_at()
	long_parts()
	for kind in chest:
		taken(kind)
		if chest.find(kind)%20==0:await frames(1)
	var passed := checks.all(func(c):return c.passed)
	print("LEG_ENGINE_STORAGE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)

func homes() -> void:
	# The M36 nut has its drawer among the chest's, in aisle 6.
	var elsewhere := chest.filter(func(kind):return not game.bins.has(kind) or game.bins[kind].get_meta("section") not in (["chest"] if kind=="n-36" else ["leg_drives","legs","fasteners"]))
	expect(chest.size()==75 and elsewhere.is_empty(),"75 engine numbers each have their one home, in aisle 1, aisle 5 or the bank: %d %s"%[chest.size(),str(elsewhere)])
	var absent: Array = supply.items.filter(func(item):return not game.model.items.has(item.instance_id) or game.model.items[item.instance_id].location!="bin").map(func(item):return item.instance_id)
	expect(supply.items.size()==406 and absent.is_empty(),"Both engines' 406 pieces are stock: %d %s"%[supply.items.size(),str(absent.slice(0,5))])
