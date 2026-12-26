extends "res://tests/kit/floor_hoist_section.gd"
## The floor hoist by real input at an open-fronted rack with the measures and the place
## of rack B1's hoist bay (design/game/handoff/swarm/W8-handoff.md): two rear feet stacked
## under a deck, a bottom plate on it with nothing over. Rolled in, its arm goes between the
## feet and the deck; the upper foot comes off the shelf, is drawn out and stood on the
## floor, touching nothing on its way. Its stops are met on the way: the arm under the deck
## and the hook against a post, each with its reason. Supplied: the rack, its parts (they
## have no shelf in the game yet) and the hoist before it.
const FEET:=["CH-107__001","CH-107__002"]
const PLATE:="CH-363__001"
const MIDDLE:=Vector3(-5.25,0,25.145)
const WIDE:=1.3
const DEEP:=1.45
const LOW:=.16
const HIGH:=1.11
var rack: StaticBody3D
## The deepest the hanging foot has stood in anything, how far it came, and what the hoist said.
var deepest:=0.0
var said: Array[String]=[]

func run() -> void:
	if not await begin("foot"):finish("FLOOR_HOIST_RACK");return
	hoist=game.equipment.get_equipment("floor_hoist");uid=FEET[0]
	hoist._stand(Transform3D(Basis(Vector3.UP,PI),Vector3(MIDDLE.x,0,22.9)))
	build_rack();await frames(5)
	await offered();await against_post();await in_and_up();await out_and_down()
	expect(game.model.integrity_errors().is_empty(),"the model holds")
	finish("FLOOR_HOIST_RACK")

func watch() -> void:
	if not hoist.load_uid.is_empty() and not hoist.seated:deepest=maxf(deepest,hoist._load_depth(hoist._hang()))
	if not hoist.blocked_reason.is_empty() and not said.has(hoist.blocked_reason):said.append(hoist.blocked_reason)

func solid(at: Vector3, size: Vector3) -> void:
	var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=size;shape.position=at;rack.add_child(shape)

func build_rack() -> void:
	rack=StaticBody3D.new();rack.collision_layer=PhysicsLayers.WORLD;rack.set_meta("player_name","shelf");game.add_child(rack);rack.global_position=MIDDLE
	for x in [-WIDE/2-.025,WIDE/2+.025]:
		for z in [-DEEP/2+.025,DEEP/2-.025]:solid(Vector3(x,.75,z),Vector3(.05,1.5,.05))
	for top in [LOW,HIGH]:solid(Vector3(0,top-.02,0),Vector3(WIDE,.04,DEEP))
	solid(Vector3(0,.75,DEEP/2),Vector3(WIDE+.1,1.5,.01))
	for id in FEET+[PLATE]:
		game.model.items[id]=game.model.items["CH-222__001"].duplicate(true)
		game.model.items[id].merge({"source_id":id,"kind":id.left(6).to_lower(),"location":"bin"},true)
	for bay in [["ch-107",LOW,.04],["ch-363",HIGH,.0125]]:
		# As part_storage.gd makes a bin; the next copy taken is its ShelfPart.
		var bin: StaticBody3D=game.storage._new_bin(rack,bay[0],"chest",Vector3(0,bay[1],0),false);bin.rotation.y=PI
		var count:=2 if bay[0]=="ch-107" else 1
		for i in count:
			var prop: MeshInstance3D=game._mesh({"ch-107":FEET[0],"ch-363":PLATE}[bay[0]]);bin.add_child(prop)
			prop.name="ShelfPart" if i==count-1 else "Under";prop.rotation.y=PI/2;prop.position.y=bay[2]*(2*i+1)
	game.model.expected_ids=game.model.items.keys()
	var lower:=CollisionShape3D.new();lower.shape=BoxShape3D.new();lower.shape.size=Vector3(1.16,.08,.56);lower.position.y=.04;game.bins["ch-107"].add_child(lower)
	game.model.changed.connect(func():
		if game.model.count_at("ch-107","bin")==1:
			game.bins["ch-107"].get_node("ShelfPart").position.y=.04;game.bins["ch-107"].get_node("Under").visible=false)
	game.model.changed.emit()

func over() -> float:return hoist._flat(hoist._stands(uid).origin-hoist.hook()).length()
func beside() -> Vector3:return Vector3(eyes().x+1.0,0,23.85)

func offered() -> void:
	expect(hoist.waiting.has(FEET[0]) and hoist.waiting.has(PLATE),"it can take the upper foot and the plate: "+str(hoist.waiting.keys()))
	driver.stage_pose("before the rack",Vector3(MIDDLE.x+1.2,0,23.3));driver.look(game.bins["ch-363"].global_position+Vector3(0,.13,-.27));await frames(4)
	expect(shown().contains("Lift the bottom plate with the floor hoist."),"the shelf says what takes the plate: "+shown())
	expect(hoist._shelf_part("CH-222__001")!=null and not hoist.waiting.has("CH-222__001") and not game.model.machine_takes("ch-222"),"the shoulder block's shelf has no room over it, and doesn't promise the hoist")

## The hook run against a post stops the hoist, and it says of what to clear it.
func against_post() -> void:
	hoist._stand(Transform3D(Basis(Vector3.UP,PI),Vector3(MIDDLE.x+WIDE/2+.02,0,22.6)));await frames(2)
	await push(KEY_W,func():return not said.is_empty(),200)
	var away: float=MIDDLE.z-DEEP/2-hoist.hook().z-.06
	expect(away>-.01 and away<.05,"the hook stops %.3f m before the post"%away)
	expect(said==["Roll the floor hoist clear of the shelf."] and told(said[0]),"and says why: "+str(said))
	said.clear()

func in_and_up() -> void:
	hoist._stand(Transform3D(Basis(Vector3.UP,PI),Vector3(hoist._stands(uid).origin.x,0,22.6)));await frames(2)
	await pump(func():return hoist.height>.6)
	await push(KEY_W,func():return over()<.06)
	expect(over()<hoist.BESIDE and hoist.global_position.z-.65<24.42,"rolled in, the hook is %.2f m beside the eyes"%over())
	expect(hoist._under()==uid,"of the foot and the plate above it, the hook is at the foot")
	await hook_on(beside())
	expect(game.model.items[uid].location=="support:floor_hoist" and game.model.count_at("ch-107","bin")==1,"the foot is off the shelf's stock")
	await pump(func():return not said.is_empty(),4)
	expect(said==["Roll the floor hoist clear of the shelf."] and told(said[0]),"the arm stops under the deck and says why: "+str(said))
	expect(hoist.height+.30<HIGH-.04 and not hoist.seated and hoist._gap()>.05 and hoist._gap()<.09,"the foot hangs %.3f m over the one below"%hoist._gap())
	said.clear()

func out_and_down() -> void:
	var from: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(from)>1.25)
	expect(hoist.global_position.distance_to(from)>1.2 and said.is_empty(),"drawn back %.2f m out of the bay %s"%[hoist.global_position.distance_to(from),said])
	await ticks(240)
	expect(deepest==0.0,"it touched nothing on its way: %.4f"%deepest)
	await let_down(func():return hoist.seated)
	expect(hoist.seated and absf(hoist.laid[uid].origin.y-.08)<.01,"let down, it stands on the floor: %.3f"%hoist.laid[uid].origin.y)
	await unhook(beside()+Vector3(0,0,-1.1))
	expect(hoist.waiting.has(FEET[1]) and absf(hoist._stands(FEET[1]).origin.y-LOW-.08)<.002,"the shelf offers the next foot, where it lies")
