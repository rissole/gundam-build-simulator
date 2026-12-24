extends "res://tests/kit/crane_ride_check.gd"
## The left leg's armour on the live game: with the upper-leg beam bolted, the
## inner stay is fitted from the walkway with real aim and clicks, washer before
## bolt (its pickup from the shelf is supplied; parts_hall_test aims at shelves); the inner plate is
## refused until then, ridden in from its stand, and its screws clicked in.
## The part-built armour saves and loads, and nothing of it is on the leg
## before the player fits it. Travel between the hall and the leg is placed.
const LEG="left_leg"
var driver: RefCounted

func filled(sid: String) -> bool:return not str(game.model.assemblies[LEG].slots[sid]).is_empty()

## The armour connections filled on the leg.
func shown() -> Array:
	return game.model.definitions.assemblies[LEG].slots.keys().filter(func(sid):return sid.get_slice("/",0) in ["outer_stay","inner_stay","inner_cheek"] and filled(sid))

## Clear places to stand round a connection, on whatever floor is there.
func places(sid: String) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var point: Vector3=game.components.slot_point(LEG,sid)
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var body:=PhysicsShapeQueryParameters3D.new();var capsule:=CapsuleShape3D.new();capsule.radius=.3;capsule.height=1.7;body.shape=capsule
	body.collision_mask=game.WORLD_MASK;body.exclude=[game.player.get_rid()]
	for radius in [1.2,1.5,1.8,2.1]:
		for i in 16:
			var over:=Vector3(point.x+cos(TAU*i/16)*radius,point.y+.6,point.z+sin(TAU*i/16)*radius)
			var ray:=PhysicsRayQueryParameters3D.create(over,over+Vector3.DOWN*4,game.WORLD_MASK,[game.player.get_rid()])
			var floor_hit:=space.intersect_ray(ray)
			if floor_hit.is_empty() or floor_hit.normal.y<.9:continue
			var feet: Vector3=floor_hit.position+Vector3.UP*.04
			if (feet+Vector3.UP*1.63).distance_to(point)>float(game.REACH)-.1:continue
			body.transform=Transform3D(Basis.IDENTITY,feet+Vector3(0,.95,0))
			if space.intersect_shape(body,1).is_empty():found.append(feet)
	return found

## Aims at the connection from each place and clicks until it is filled.
func fit(sid: String, settle_ticks: int) -> bool:
	var said:={};var tried:=0
	for feet in places(sid):
		tried+=1
		driver.stage_pose(sid,feet);await frames(1)
		driver.look(game.components.slot_point(LEG,sid));await frames(settle_ticks)
		if game.target.get("sid","")!=sid:said["aim: "+str(game.target.get("sid","none"))]=true;continue
		said[str(game.hud.target_label.text)]=true
		driver.click();await frames(2)
		if filled(sid):return true
	expect(false,"%s fits from a place beside it (%d tried): %s"%[sid,tried,str(said.keys())])
	return false

func run() -> void:
	if not await start("left_leg_build"):finish_as("LEG_ARMOUR_INPUT");return
	bind();driver=PlayerDriver.new(game)
	if not await beam():finish_as("LEG_ARMOUR_INPUT");return
	expect(shown().is_empty() and crane.next_route()=="inner_cheek" and not crane._ready_error("inner_cheek").is_empty(),"with the beam bolted no armour is on, and the inner plate waits: "+crane._ready_error("inner_cheek"))

	# One stay by hand, fitted from the walkway.
	var uid: String="LG-266-L__001"
	expect(game.model.items[uid].location=="bin","the inner stay waits in the parts hall")
	game.components.collect("lg-266-l");await frames(4)
	expect(game.model.held_item()==uid,"the inner stay is in the player's hands: "+game.model.held_item())
	expect(await fit("inner_stay",30),"the inner stay goes on the beam by hand")
	for kind in ["washer","h-24090"]:game.model.stock_pocket(kind)
	await frames(2)
	driver.select_kind("h-24090");await frames(2)
	var stands: Array[Vector3]=places("inner_stay/washer_1")
	expect(not stands.is_empty(),"the stay's bolts can be reached from the walkway")
	for n in [1,2]:
		for step in [["washer","washer_"],["h-24090","bolt_"]]:
			driver.select_kind(step[0]);await frames(2)
			if not await fit("inner_stay/"+step[1]+str(n),3):finish_as("LEG_ARMOUR_INPUT");return
	expect(filled("inner_stay/bolt_1") and filled("inner_stay/bolt_2") and not filled("outer_stay"),"both inner stay bolts are in, each after its washer; the outer stay is still off")
	expect(crane._ready_error("inner_cheek").is_empty(),"its stay bolted, the inner plate may come: "+crane._ready_error("inner_cheek"))
	expect(rail_refuses("Finish the leg first."),"the foot clamp keeps hold of the leg while armour is missing")

	# Half-fitted armour survives a save, and nothing more appears with it.
	var before: Array=shown()
	var saved: Dictionary=game.model.capture()
	var loaded: Dictionary=preload("res://scripts/workshop_content.gd").load_workshop()
	var copy:=AssemblyModel.new();copy.configure(loaded.data,loaded.scenario)
	var error: Array=copy.restore(JSON.parse_string(JSON.stringify(saved)))
	expect(error.is_empty(),"the part-built armour loads again: "+str(error))
	expect(before.all(func(sid):return copy.assemblies[LEG].slots[sid]==game.model.assemblies[LEG].slots[sid]) and str(copy.assemblies[LEG].slots.inner_cheek).is_empty(),"with the same armour on, and no more")

	if not await ride_route("inner_cheek",13.0):finish_as("LEG_ARMOUR_INPUT");return
	expect(filled("inner_cheek") and not crane.secured(),"the seat holds the plate before its screws")
	for kind in ["lg-w36","s-36140"]:game.model.stock_pocket(kind)
	await frames(2)
	for n in [1,2,3,4]:
		for step in [["lg-w36","washer_"],["s-36140","bolt_"]]:
			driver.select_kind(step[0]);await frames(2)
			if not await fit("inner_cheek/"+step[1]+str(n),3):finish_as("LEG_ARMOUR_INPUT");return
	expect(crane.secured(),"four washers and four screws secure the inner plate")
	expect(not game.model.milestone(LEG,"structural_ready"),"the leg still waits for its outer stay")
	# The outer stay, on the leg holder's side.
	game.components.collect("lg-265-l");await frames(4)
	if not await fit("outer_stay",30):finish_as("LEG_ARMOUR_INPUT");return
	for kind in ["washer","h-24090"]:game.model.stock_pocket(kind)
	for n in [1,2]:
		for step in [["washer","washer_"],["h-24090","bolt_"]]:
			driver.select_kind(step[0]);await frames(2)
			if not await fit("outer_stay/"+step[1]+str(n),3):finish_as("LEG_ARMOUR_INPUT");return
	expect(game.model.milestone(LEG,"structural_ready"),"with the outer stay on, the leg is ready")
	# Finished, the nineteen pieces draw as four meshes: each merge group's
	# plates, and its small hardware, which casts no shadow.
	var frame: Node=game.assembly_node(LEG)
	var pieces: Array=frame.find_children("*","MeshInstance3D",true,false).filter(func(mesh):return str(mesh.get_meta("slot_id","")).get_slice("/",0) in ["outer_stay","inner_stay","inner_cheek"])
	var groups: Dictionary=frame.get_meta("assembly_render_group").groups
	var merged:=func() -> int:return groups.keys().filter(func(key):return key.begins_with("merge=thigh_armour") and is_instance_valid(groups[key].proxy)).size()
	for tick in 300:
		if merged.call()==3:break
		await frames(1)
	var single: Array=pieces.filter(func(mesh):return mesh.layers!=0).map(func(mesh):return mesh.get_meta("slot_id"))
	expect(pieces.size()==19 and merged.call()==3 and single==["inner_cheek"],"the finished armour draws as three merged meshes and the inner plate: %d merged, single %s"%[merged.call(),str(single)])
	finish_as("LEG_ARMOUR_INPUT")

func rail_refuses(reason: String) -> bool:
	return str(game.equipment.get_equipment("leg_rail").action_error("kit:clamp"))==reason

## Supplied: foot, shin, fork, and the upper-leg beam with its flange bolts and
## braces, and none of the armour.
func beam() -> bool:
	if not dock(carrier):return false
	var braces=game.equipment.get_equipment("joint_restraints")
	for task in ["shin","fork","spar"]:
		var error: String=stages._transfer(task)
		if error.is_empty():
			stages._fill(LEG,stages.hand_slots(LEG).filter(func(sid):return not sid.get_slice("/",0).ends_with("_stay") and not sid.begins_with("inner_cheek")))
			for fixture in braces.fixtures:
				if error.is_empty() and fixture.owner==LEG and fixture.spec.milestone==task+"_secured":error=stages.command(braces,"engage:"+fixture.id)
		if error.is_empty():error=stages._park()
		expect(error.is_empty(),"supplied "+task+": "+error)
		if not error.is_empty():return false
		if task=="shin" and not (tail_stroke("in") and send_home(carrier)):return false
	return true
