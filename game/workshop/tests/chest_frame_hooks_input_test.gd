extends "res://tests/chest_rails_chairs_input_test.gd"
## The same two rods slide on the bench, then turn on the chest. The grip
## must switch to the second stroke without disturbing the saved first one.
func named() -> String:return "CHEST_FRAME_HOOKS_INPUT"
func stage() -> String:return "chest_frame_on"
func pages() -> Array:return ["Lower right clamp"]

func prepare() -> void:
	var wind: Node=game.equipment.get_equipment("thread_wind")
	for sid in ["CH-322-A__001","CH-322-B__001"]:
		var key: String="frame_lower_r."+sid
		expect(wind.home[key]==1 and wind.home[key+"@leg"]==0 and not wind._open(key+"@leg"),sid+" waits upright for the leg")

func seat_child(sid: String) -> void:
	await super(sid)
	if not filled(BASE,sid):return
	var wind: Node=game.equipment.get_equipment("thread_wind")
	for rod in ["CH-322-A__001","CH-322-B__001"]:
		var key: String=sid+"."+rod
		var rest: Transform3D=game.runtime.local_slot_pose(sid,rod,false)
		var start: Transform3D=wind._pose(key)
		var pivot:=AssemblyRuntime.vec(wind.places[key+"@leg"].spec.pivot)
		expect((start*pivot).distance_to(rest*pivot)<.0001 and absf(start.basis.x.dot(rest.basis.x))<.001,rod+" hook upright about its shank")
