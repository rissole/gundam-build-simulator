extends "res://tests/kit/crane_ride_check.gd"
## Fitting on the left leg hanging at the gantry, as the player does it: stand
## somewhere on the decks within reach, aim, click. Shared by
## leg_armour_gantry_test and leg_armour_ride_test.
const LEG="left_leg"
var driver: RefCounted

func filled(sid: String) -> bool:return not str(game.model.assemblies[LEG].slots[sid]).is_empty()

## Where the player can stand round a connection: on a real floor, clear, in reach.
func places(sid: String) -> Array[Vector3]:
	var found: Array[Vector3]=[]
	var point: Vector3=game.components.slot_point(LEG,sid)
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var body:=PhysicsShapeQueryParameters3D.new();var capsule:=CapsuleShape3D.new();capsule.radius=.3;capsule.height=1.7;body.shape=capsule
	body.collision_mask=game.WORLD_MASK;body.exclude=[game.player.get_rid()]
	for radius in [1.1,1.2,.95,1.5,1.8,2.1]:
		for i in 48:
			var over:=Vector3(point.x+cos(TAU*i/48)*radius,point.y+.9,point.z+sin(TAU*i/48)*radius)
			var ray:=PhysicsRayQueryParameters3D.create(over,over+Vector3.DOWN*4,game.WORLD_MASK,[game.player.get_rid()])
			var hit:=space.intersect_ray(ray)
			if hit.is_empty() or hit.normal.y<.9:continue
			var feet: Vector3=hit.position+Vector3.UP*.04
			if (feet+Vector3.UP*1.63).distance_to(point)>float(game.REACH)-.03:continue
			body.transform=Transform3D(Basis.IDENTITY,feet+Vector3(0,.95,0))
			if space.intersect_shape(body,1).is_empty():found.append(feet)
	return found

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
	expect(false,"%s fits from the deck (%d places tried): %s"%[sid,tried,str(said.keys())])
	return false

## A plate's washers and bolts, by real aim and clicks.
func bolt_up(sid: String, holes: Array = range(1,9)) -> bool:
	for n in holes:
		for step in ["washer_","bolt_"]:
			var piece: String=sid+"/"+step+str(n)
			if not game.model.assemblies[LEG].slots.has(piece):return true
			var pocket: String=game.model.slot_definition(LEG,piece).accepts
			if game.model.pocket_for(pocket)<0 or game.model.pocket_size(game.model.pocket_for(pocket))==0:game.model.stock_pocket(pocket)
			driver.select_kind(pocket);await frames(2)
			if not await fit(piece,3):return false
	return true
