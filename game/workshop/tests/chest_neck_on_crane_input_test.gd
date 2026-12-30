extends "res://tests/chest_foot_crane_input_test.gd"
## The finished neck by crane and real input: off its trestles and down over the lugs of its foot on the chest. The crane holds
## it until its four yellow pins are in, driven from the floor beside the lowered chest; the teleporter takes the player back up
## to let go. The build before it is supplied.
const Finished = preload("res://scripts/build_stages.gd")

func _init() -> void:load_id="chest_neck"
func named() -> String:return "CHEST_NECK_ON_CRANE_INPUT"
func trip() -> String:return "neck_on"
func holds() -> Array:return ["CH-368__001","CH-368__002","CH-368__003","CH-368__004"]
func held_for() -> String:return "Fasten the neck box"

func before() -> void:
	Staging.fill(game,"chest_foot")
	expect(Finished.new(game)._seated("chest_foot").is_empty(),"its foot is on the chest")
	Staging.fill(game,BASE,["W-24__CH009","W-24__CH010","W-24__CH011","W-24__CH012","H-24100__CH005","H-24100__CH006","H-24100__CH007","H-24100__CH008"]);await frames(6)

func aboard() -> void:
	var error: String=await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null,"the teleporter takes them back up: "+error)
	await super()

## The floor on the pin's own side, the nearest first.
func stands_for(point: Vector3) -> Array:
	var found: Array=[];var out:=signf(point.x+7.4)
	for far in [.8,1.0,1.2,1.4]:
		for turn in [0,1,-1,2,-2,3,-3]:
			var feet: Vector3=point*Vector3(1,0,1)+Vector3(out,0,0).rotated(Vector3.UP,turn*TAU/16)*far+Vector3.UP*.05
			if game.equipment.get_equipment("work_stands").stands_free(feet):found.append(feet)
	return found
