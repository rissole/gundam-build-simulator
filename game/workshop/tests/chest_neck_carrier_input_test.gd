extends "res://tests/chest_neck_hoist_input_test.gd"
## The spoke carrier by the floor hoist, off the parts trolley, down between the webs and held there until it is screwed
## on; the bottom plate from its rack onto the other pair of trestles. By real input; the rest is supplied.

func named() -> String:return "CHEST_NECK_CARRIER_INPUT"
func pages() -> Array:return ["Spoke carrier","Bottom plate"]

## The unloaded hook has to rise clear of the webs before the hoist backs away.
func released(sid: String) -> void:
	await super(sid)
	if BASE=="chest_nest":
		await pump(func():return hoist.hook().y>1.8,10)
		expect(hoist.hook().y>1.8,"empty hook above the nest")
