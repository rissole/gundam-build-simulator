extends "res://tests/kit/crane_ride_check.gd"
## The parts hall's deep aisles on foot (F6b): from the hall's front through
## each opening, a two-handed part taken from its new place, carried on to the
## end wall, turned round there and carried back out, with the walls, the
## shelving and the carried part all solid; and nothing leaves the new rooms.
const TRIPS := {"foot_1":"FA-105","limbs_torso":"LG-512"}
var driver: PlayerDriver

func run() -> void:
	if not await start("foot"):finish_as("DEEP_AISLES_INPUT");return
	bind();driver=PlayerDriver.new(game)
	var hall: Dictionary=game.leg_layout.layout().workshop.parts_hall
	expect(hall.deep.map(func(room):return room.aisle)==TRIPS.keys(),"every deep aisle is walked: "+str(hall.deep.map(func(room):return room.aisle)))
	for room in hall.deep:
		if TRIPS.has(room.aisle):await trip(hall,room,TRIPS[room.aisle])
	finish_as("DEEP_AISLES_INPUT")

func held(kind: String) -> bool:
	var uid: String=game.model.held_item()
	return not uid.is_empty() and game.model.items[uid].kind==kind

func trip(hall: Dictionary, room: Dictionary, family: String) -> void:
	var x: float=(room.x0+room.x1)/2
	var front:=Vector3(x,.01,hall.hall.z1+.9);var end:=Vector3(x,.01,room.z0+hall.columns[0].x1-hall.columns[0].x0+1.3)
	var kind: String=game.storage.by_family[family]
	var bin: Node3D=game.bins[kind];var point: Vector3=bin.global_transform*Vector3(0,.13,.27)
	expect(point.z<room.z1 and point.z>room.z0,family+" has its place in the new half")
	driver.stage_pose("in front of "+room.aisle,front,0.0);await frames(4)
	expect(await driver.walk(Vector3(x,0,point.z)),"walk in through the opening to "+family)
	driver.look(point);await frames(4)
	var stocked: int=game.model.count_at(kind,"bin")
	driver.tap(KEY_E);await frames(4)
	expect(held(kind) and game.model.count_at(kind,"bin")==stocked-1,"E takes "+family+" from its shelf: "+str(game.target))
	if game.model.held_item().is_empty():return
	expect(await driver.walk(end),"carry it on to the end wall")
	expect(await driver.walk(front),"turn there and carry it back out to the hall's front")
	expect(held(kind),family+" is still in the hands")
	driver.tap(KEY_Q);await frames(4)
	expect(game.model.held_item().is_empty(),"Q puts "+family+" down in front of the hall")
	# Solid all round: walking on at the end wall and at each side leaves the player inside.
	for way in [Vector3.FORWARD,Vector3.LEFT,Vector3.RIGHT]:
		driver.stage_pose("at the end of "+room.aisle,end);driver.look(game.camera.global_position+way*5)
		driver.key(KEY_W);await frames(60);driver.key(KEY_W,false);await frames(4)
		var at: Vector3=game.player.global_position
		expect(at.x>room.x0 and at.x<room.x1 and at.z>room.z0 and absf(at.y)<.05,"the room holds the player going "+str(way)+": "+str(at))
