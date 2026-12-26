extends RefCounted
## What stands in the chest lift's ground (tools/workshop_zones.py KEEP_CLEAR
## "chest_lift"), floor to 4.5 m, in the game as it stands, besides the lift
## itself. Empty when clear.
const Sweep = preload("res://scripts/motion_sweep.gd")
const X := Vector2(-11.6,-3.2)
const Z := Vector2(5.3,13.0)
const Y := Vector2(.05,4.5)

static func standing(game: Node) -> Array[String]:
	var box:=BoxShape3D.new();box.size=Vector3(X.y-X.x,Y.y-Y.x,Z.y-Z.x)
	var query:=PhysicsShapeQueryParameters3D.new()
	query.shape=box;query.transform.origin=Vector3((X.x+X.y)/2,(Y.x+Y.y)/2,(Z.x+Z.y)/2)
	var own: Array[RID]=[game.player.get_rid()]
	Sweep.collect_rids(game.equipment.get_equipment("chest_lift"),own)
	query.exclude=own
	var found: Array[String]=[]
	for hit in game.player.get_world_3d().direct_space_state.intersect_shape(query,32):
		found.append(str(hit.collider.get_parent().name)+"/"+str(hit.collider.name))
	return found
