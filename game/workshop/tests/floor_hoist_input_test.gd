extends "res://tests/kit/floor_hoist_section.gd"
## The floor hoist by real input on the open floor: rolled out of its home, its hook taken
## over a shoulder block, the block hooked, lifted, carried, saved in the air and loaded in
## a second workshop, set down elsewhere and let go. A refusal lights the control it names.
## Supplied: the block on the floor, the hoist before it, and the walks between.
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
const PLACE:=Vector3(-4.2,0,11.2)
var path:="user://floor_hoist_%d.json"%OS.get_process_id()

func run() -> void:
	if not await begin("foot"):finish("FLOOR_HOIST");return
	hoist=game.equipment.get_equipment("floor_hoist");uid="CH-222__001"
	await frames(5)
	expect(hoist._depth(hoist.global_transform)==0.0,"its home is clear: "+str(hoist._met))
	var home: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(home)>.3)
	expect(hoist.global_position.distance_to(home)>.25,"it rolls out of its home")
	game.model.set_item_location(uid,"floor");hoist._reconcile()
	expect(game.model.items[uid].location=="bin" and hoist.laid.is_empty(),"a part with no place on the floor is back on its shelf")
	stand_part(PLACE)
	hoist._stand(Transform3D(Basis.IDENTITY,PLACE+Vector3(0,0,2.4)));await frames(4)
	expect(hoist._depth(hoist.global_transform)==0.0,"the floor behind the block is clear: "+str(hoist._met))
	await roll();await hook_it();await carry();await saved();await set_down()
	DirAccess.remove_absolute(path)
	finish("FLOOR_HOIST")

func roll() -> void:
	var from: float=hoist.height
	expect(await pump(func():return hoist.height>from+.35)==3 and absf(hoist.height-from-.36)<.01,"three strokes lift the hook 0.36 m: %.3f"%(hoist.height-from))
	var stood: Vector3=hoist.global_position
	await push(KEY_S,func():return hoist.global_position.distance_to(stood)>.4)
	expect(hoist.global_position.distance_to(stood)>.35,"S draws it back")
	await asks("hook:",eyes,PLACE+Vector3(.9,0,0),"Roll the hook over the shoulder block.","push")
	await push(KEY_W,func():return hoist._flat(PLACE-hoist.hook()).length()<.09)
	expect(hoist._flat(PLACE-hoist.hook()).length()<hoist.BESIDE,"rolled over the block: %.2f m beside"%hoist._flat(PLACE-hoist.hook()).length())

## Aimed at, a control says why it can't act, and the control the reason names glows. Its eyes are amber.
func asks(action: String, where: Callable, feet: Vector3, why: String, named: String) -> void:
	await aim(action,where,feet)
	expect(shown().contains(why),"it asks: "+shown());await frames(50)
	var lit: Array=game.manual_control_guidance._lit_entries({})
	expect(lit.size()==1 and lit[0].action==named and lit[0].controller==hoist,"and %s glows: %s"%[named,lit.map(func(entry):return entry.action)])
	expect(hoist._eyes[0].visible and hoist._eyes[0].material_override==hoist._glow.far,"the block's eyes are amber")

func beside_block() -> Vector3:return eyes()*Vector3(1,0,1)+Vector3(1.15,0,.1)

func hook_it() -> void:
	var error: String=hoist._hook_error(uid)
	if error.begins_with("Lower"):await let_down(func():return hoist._hook_error(uid).is_empty())
	elif error.begins_with("Pump"):await pump(func():return hoist._hook_error(uid).is_empty())
	await frames(2)
	expect(hoist._eyes[0].material_override==hoist._glow.ready,"the hook in its place, the eyes are green")
	await aim("hook:",eyes,beside_block())
	expect(game.interaction_outline.focused==hoist.bodies[uid],"aimed at, the block is outlined")
	await hook_on(beside_block())
	expect(hoist.action_error("push").begins_with("Pump the"),"standing, it isn't dragged")
	slack_chain()

## The slack chain keeps its length and lies on the block, not in it.
func slack_chain() -> void:
	var height: float=hoist.height;var at: Transform3D=hoist._stands(uid);var tight: float=at.origin.y+hoist._reach(uid)
	for slack in [0.0,.06,.12,hoist.SLACK+.02]:
		hoist.height=tight-slack;hoist._pose()
		for side in [-1.0,1.0]:
			var leg: MeshInstance3D=hoist._sling.get_node("Leg_L" if side<0 else "Leg_R")
			var root: Vector3=at.affine_inverse()*(hoist._sling.global_transform*Vector3(side*hoist.ROOT,-hoist.RING,0))
			var eye:=Vector3(side*hoist._half(uid),hoist.EYE,0)
			var points: Array[Vector3]=[root];var low:=1.0
			if leg.mesh==null:
				var made: Dictionary=hoist._links[leg.name]
				for link in made.links:points.append(at.affine_inverse()*(link[0].global_transform*link[0].mesh.get_aabb().get_center()))
				points.append(at.affine_inverse()*(made.hook.global_transform*(hoist._axis(side)*hoist.HOOK_FROM)))
				for node in leg.get_children():
					var faces: PackedVector3Array=node.mesh.get_faces()
					var bottom:=1.0
					for vertex in faces:bottom=minf(bottom,(at.affine_inverse()*(node.global_transform*vertex)).y)
					if bottom<0:print("UNDER %s %.4f"%[node.name,bottom])
					low=minf(low,bottom)
				var end: Vector3=at.affine_inverse()*(made.hook.global_transform*(hoist._axis(side)*hoist.LEG))
				expect(end.distance_to(eye)<.001,"slack %.2f, the hook stays on its eye"%slack)
			points.append(eye)
			var length: float=0.0
			for i in points.size()-1:length+=points[i].distance_to(points[i+1])
			# Tight, the leg is its whole mesh, unshrunk.
			if leg.mesh!=null:
				expect(leg.transform.basis.get_scale().is_equal_approx(Vector3.ONE),"slack %.2f, the tight leg keeps its size"%slack)
				length=hoist.LEG
			print("CHAIN slack %.2f side %.0f: %.4f long, lowest %.4f, apart %.4f"%[slack,side,length,low,root.distance_to(eye)])
			expect(absf(length-hoist.LEG)<hoist.LEG*.02,"slack %.2f, the leg is %.3f long"%[slack,length])
			expect(low>-.0005,"slack %.2f, no link is under the block's face: %.4f"%[slack,low])
	hoist.height=height;hoist._pose()

func carry() -> void:
	await pump(func():return hoist.laid[uid].origin.y>.38+.2)
	expect(not hoist.seated and hoist.laid[uid].origin.y>.55,"pumped up, the block hangs at %.2f"%hoist.laid[uid].origin.y)
	expect(hoist._mark.visible and hoist._mark.get_child(0).material_override==hoist._glow.ready,"the ground under it is marked green")
	await frames(240)
	expect(hoist._flat(hoist._bob-hoist.hook()).length()<.01,"it comes to rest under the hook")
	await asks_up("unhook:","Lower the shoulder block to the floor first.","lower")
	var stood: Vector3=hoist.global_position;var most:=[0.0]
	await push(KEY_S,func():
		most[0]=maxf(most[0],hoist._flat(hoist._bob-hoist.hook()).length())
		return hoist.global_position.distance_to(stood)>.8)
	expect(hoist.global_position.distance_to(stood)>.7 and most[0]>.02,"it swings %.2f m behind the hook on the way"%most[0])
	await frames(300)

func asks_up(action: String, why: String, named: String) -> void:
	await aim(action,eyes,beside_block())
	expect(shown().contains(why),"it asks: "+shown());await frames(50)
	var lit: Array=game.manual_control_guidance._lit_entries({})
	expect(lit.size()==1 and lit[0].action==named,"and %s glows: %s"%[named,lit.map(func(entry):return entry.action)])

## Saved with the block in the air; a second workshop loads it hanging from the same hook.
func saved() -> void:
	var before: Dictionary=Roundtrip.state(game);var file:=FileAccess.open(path,FileAccess.WRITE)
	file.store_string(JSON.stringify(game.save.snapshot(),"",false,true));file.close()
	var good: Dictionary=JSON.parse_string(JSON.stringify(hoist.capture(),"",false,true))
	expect(hoist.validate(good,game.model).is_empty(),"what it saves it takes back: "+str(hoist.validate(good,game.model)))
	for wrong in [{"load":5},{"load":"CH-107__001"},{"seated":"no"},{"seated":null}]:
		expect(not hoist.validate(good.merged(wrong,true)).is_empty(),"a save with %s is refused"%wrong)
	expect(not hoist.validate(good.merged({"load":"","seated":false},true),game.model).is_empty(),"and one whose hook doesn't hold what the model says")
	var other: Node=await Roundtrip.boot_isolated(self,path)
	var there: Node3D=other.equipment.get_equipment("floor_hoist")
	expect(there.load_uid==uid and not there.seated and there._sling.visible and other.model.items[uid].location=="support:floor_hoist","loaded, the block hangs from the hook")
	expect(there._bob.distance_to(hoist._bob)<.005 and there.bodies[uid].global_position.distance_to(hoist.bodies[uid].global_position)<.01,"where it hung: %s, %s"%[there._bob,hoist._bob])
	var differing: Array=Roundtrip.differences(before,Roundtrip.state(other)).filter(func(line):return not line.begins_with("floor_hoist"))
	expect(differing.is_empty(),"nothing else changed: "+str(differing.slice(0,3)))
	other.get_parent().free()

func set_down() -> void:
	await let_down(func():return hoist.seated)
	expect(hoist.seated and absf(hoist.laid[uid].origin.y-.38)<.01,"let down, it stands on the floor: %.3f"%hoist.laid[uid].origin.y)
	await unhook(beside_block())
	expect(game.model.integrity_errors().is_empty(),"the model holds")
