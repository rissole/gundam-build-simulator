extends "res://tests/kit/stage_section.gd"
## The parts hall's deep aisles on foot (F6b): in through each opening, a
## two-handed part taken from its new place, carried on to the end wall, turned
## round there and carried back out, with the walls, the shelving and the carried
## part all solid; and nothing leaves the new rooms. The longest part goes all the
## way from and to the hall's front, the others only through the opening.
## The part must stay in the hands the whole way: one that catches on a header
## falls behind its carry target, then jumps back to it. LG-512 is the longest
## hand part, carried upright: deep_aisles_longest_input_test takes it.
const TRIPS := {"hip_2":"CH-702-R","foot_1":"FA-105","foot_2":"PC-406","hip_1":"PV-102-R","limbs_torso":"LG-512","head":"CH-130","booster_engines":"BP-108","booster_bells":"BP-257"}
const LONGEST := "LG-512"
const HOOP := "BP-265"
## Eyes on the sign over the way out, radians up.
const UP := .4
const SLIP := .01
var driver: PlayerDriver

func run() -> void:
	# At the hoop chapter the right foot has already left its stand.
	var hoops := test_part("hoops") and not test_part("wall")
	if not await start("booster_bell_hoops" if hoops else "foot"):finish();return
	driver=PlayerDriver.new(game)
	var hall: Dictionary=game.leg_layout.layout().workshop.parts_hall
	expect(hall.deep.map(func(room):return room.aisle)==TRIPS.keys(),"every deep aisle is walked: "+str(hall.deep.map(func(room):return room.aisle)))
	var selected := walked()
	for room in hall.deep:
		if room.aisle not in selected:continue
		if room.aisle=="booster_bells":
			# The wide plate and the upright panel limit different parts of the turn.
			if test_part("bells"):await trip(hall,room,TRIPS[room.aisle])
			if test_part("wall"):await trip(hall,room,"BP-259")
			if test_part("hoops"):await trip(hall,room,HOOP)
		else:await trip(hall,room,TRIPS[room.aisle])
	if not hoops:hall_checks(hall)
	finish()

## The aisles this case walks; deep_aisles_longest_input_test has the longest part's.
func walked() -> Array:
	var aisles:=TRIPS.keys().filter(func(aisle):return TRIPS[aisle]!=LONGEST and aisle!="booster_bells")
	var selected: Array=[]
	for i in 3:
		if test_part(["west","middle","east"][i]):selected.append_array(aisles.slice(i*aisles.size()/3,(i+1)*aisles.size()/3))
	if test_part("bells") or test_part("wall") or test_part("hoops"):selected.append("booster_bells")
	return selected

func hall_checks(hall: Dictionary) -> void:
	lights(hall)
	var signs: Array = game.storage.find_children("AisleSign","MeshInstance3D",true,false)
	expect(signs.size()==hall.sections.size(),"a sign on every aisle, including the deep openings")
	for sign in signs:
		var front: Node3D = sign.get_child(0)
		var back: Node3D = sign.get_child(1)
		var words := func(face: Node3D):return face.get_children().map(func(l):return l.text)
		expect(front.basis.z.dot(back.basis.z)<-.99 and words.call(front)==words.call(back) and front.get_child_count()==3,"both faces give the same number, name and codes")

func finish() -> void:
	var passed: bool=checks.all(func(check):return check.passed)
	print("DEEP_AISLES_INPUT ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)

## The browser build (Compatibility) draws 32 spots and 32 all-round lamps a
## frame, and on each mesh the 8 of each that are best by distance over range
## times energy, of those whose box meets the mesh's (Godot renderer_scene_cull
## and gles3/light_storage). So everything drawn in a deep aisle must have its
## own aisle's lamps among its best 8.
const FRAME_LIMIT := 32
const MESH_LIMIT := 8
func lights(hall: Dictionary) -> void:
	var lamps: Array=game.find_children("*","OmniLight3D",true,false).filter(func(l):return l.is_visible_in_tree())
	var spots: Array=game.find_children("*","SpotLight3D",true,false).filter(func(l):return l.is_visible_in_tree())
	expect(spots.size()<=FRAME_LIMIT and lamps.size()<=FRAME_LIMIT,"the browser draws every light: %d spots, %d all-round"%[spots.size(),lamps.size()])
	var boxes: Array=lamps.map(func(l):return l.global_transform*l.get_aabb())
	var drawn: Array=game.find_children("*","GeometryInstance3D",true,false).filter(func(m):return m.is_visible_in_tree())
	for room in hall.deep:
		var inside:=AABB(Vector3(room.x0,0,room.z0),Vector3(room.x1-room.x0,room.roof,room.z1-room.z0))
		var own: Array=lamps.filter(func(l):return l.get_meta("aisle","")==room.aisle)
		var seen:=0;var unlit: Array=[]
		for mesh in drawn:
			var box: AABB=mesh.global_transform*mesh.get_aabb()
			if not inside.has_point(box.get_center()):continue
			seen+=1
			var reach: Array=range(lamps.size()).filter(func(i):return lamps[i].light_cull_mask&mesh.layers and boxes[i].intersects(box))
			var score:=func(i) -> float:return box.get_center().distance_to(boxes[i].get_center())/(lamps[i].omni_range*lamps[i].light_energy)
			reach.sort_custom(func(a,b):return score.call(a)<score.call(b))
			for i in reach.slice(MESH_LIMIT):
				if lamps[i] in own:unlit.append(mesh.name)
		expect(own.size()==2 and seen>10 and unlit.is_empty(),"%s: its own two lamps light all %d things in it %s"%[room.aisle,seen,str(unlit.slice(0,5))])

func held(kind: String) -> bool:
	var uid: String=game.model.held_item()
	return not uid.is_empty() and game.model.items[uid].kind==kind

## How far the held part is from where the hands hold it, in metres; a turn that
## is still to come counts at 1 m from the grip.
func slip() -> float:
	var part: WorkshopPart=game.components.held_body
	return INF if not is_instance_valid(part) else part.global_position.distance_to(part.carry_target)+part.global_basis.get_rotation_quaternion().angle_to(part.carry_basis.get_rotation_quaternion())

## Turn to `point`, looking `up` radians, and walk there. The part has swung
## round within a second, then never leaves the hands.
func carry(family: String, way: String, point: Vector3, up: float) -> void:
	var facing:=func() -> Vector3:return (point-game.player.global_position)*Vector3(1,0,1)
	var to: Vector3=facing.call();driver.look_angles(atan2(-to.x,-to.z),up);await frames(60)
	var worst:=slip();var where: Vector3=game.player.global_position;var ticks:=0
	# Hold W through the turn corrections. Repeated key-downs re-run
	# targeting on every physics tick, unlike a continuous press.
	driver.key(KEY_W)
	while to.length()>.09 and ticks<900:
		driver.look_angles(atan2(-to.x,-to.z),up);await frames(1)
		if slip()>worst:worst=slip();where=game.player.global_position
		to=facing.call();ticks+=1
	driver.key(KEY_W,false);await frames(4)
	expect(to.length()<=.09,"carry %s %s: stopped at %s"%[family,way,str(game.player.global_position)])
	expect(worst<SLIP,"%s stays in the hands %s: %.2f off at %s"%[family,way,worst,str(where)])

func trip(hall: Dictionary, room: Dictionary, family: String) -> void:
	var x: float=(room.x0+room.x1)/2
	var front:=Vector3(x,.01,hall.hall.z1+.9 if family==LONGEST else room.z1+2.0);var end:=Vector3(x,.01,room.z0+hall.columns[0].x1-hall.columns[0].x0+1.8)
	# The passage out of the bell aisle runs between the right arm and foot.
	if room.aisle=="booster_bells":front.x=21.84 if family==HOOP else 21.65
	var kind: String=game.storage.by_family[family]
	var bin: Node3D=game.bins[kind];var point: Vector3=game.storage.aim_point(bin)
	expect(point.z<room.z1 and point.z>room.z0,family+" has its place in the new half")
	driver.stage_pose("in front of "+room.aisle,front,0.0);await frames(4)
	expect(await driver.walk(Vector3(x,0,point.z)),"walk in through the opening to "+family)
	driver.look(point);await frames(4)
	var stocked: int=game.model.count_at(kind,"bin")
	driver.tap(KEY_E);await frames(4)
	expect(held(kind) and game.model.count_at(kind,"bin")==stocked-1,"E takes "+family+" from its shelf: "+str(game.target))
	if game.model.held_item().is_empty():return
	await carry(family,"on to the end wall",end,0.0)
	await carry(family,"back out",front,UP)
	if family==HOOP:await turn_hoop()
	if family==LONGEST:
		await carry(family,"in again from the front",Vector3(x,0,room.z1-1.5),UP)
		await carry(family,"out again, looking level",front,0.0)
	expect(held(kind),family+" is still in the hands")
	driver.tap(KEY_Q);await frames(4)
	expect(game.model.held_item().is_empty(),"Q puts "+family+" down outside")
	# Solid all round: walking on at the end wall and at each side leaves the player inside.
	for way in [Vector3.FORWARD,Vector3.LEFT,Vector3.RIGHT]:
		driver.stage_pose("at the end of "+room.aisle,end);driver.look(game.camera.global_position+way*5)
		driver.key(KEY_W);await frames(60);driver.key(KEY_W,false);await frames(4)
		var at: Vector3=game.player.global_position
		expect(at.x>room.x0 and at.x<room.x1 and at.z>room.z0 and absf(at.y)<.05,"the room holds the player going "+str(way)+": "+str(at))

## Swing the upright arc west at the mouth, between the foot and arm stores.
func turn_hoop() -> void:
	var hoop: WorkshopPart = game.components.held_body
	if not is_instance_valid(hoop):return
	var worst := slip()
	for step in range(1,19):
		driver.look_angles(PI-deg_to_rad(5*step),UP)
		await frames(2)
		worst = maxf(worst,slip())
	expect(worst<SLIP and absf(hoop.global_basis.y.dot(game.camera.global_basis.z))>.99,
		"The large hoop stays upright in the hands through the exit turn: %.3f off"%worst)
