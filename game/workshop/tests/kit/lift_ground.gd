extends RefCounted
## What stands in the chest lift's ground (tools/workshop_zones.py KEEP_CLEAR
## "chest_lift"), floor to 4.5 m, in the game as it stands. Empty when clear.
const X := Vector2(-11.6,-3.2)
const Z := Vector2(5.3,13.0)
const Y := Vector2(.05,4.5)

static func standing(game: Node) -> Array[String]:
	var box:=BoxShape3D.new();box.size=Vector3(X.y-X.x,Y.y-Y.x,Z.y-Z.x)
	var query:=PhysicsShapeQueryParameters3D.new()
	query.shape=box;query.transform.origin=Vector3((X.x+X.y)/2,(Y.x+Y.y)/2,(Z.x+Z.y)/2)
	query.exclude=[game.player.get_rid()]
	var found: Array[String]=[]
	for hit in game.player.get_world_3d().direct_space_state.intersect_shape(query,32):
		found.append(str(hit.collider.get_parent().name)+"/"+str(hit.collider.name))
	return found
