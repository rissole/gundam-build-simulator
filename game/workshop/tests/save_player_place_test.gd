extends "res://tests/kit/rig_input_section.gd"
## The next launch puts the player back where they saved (F10, 2026-12-26: saved
## where the parts trolley had stood before it was pushed away, they were put at the
## entrance: the load asked about machines where they had been).
## Each save is loaded by a workshop of its own, as a launch does, and the last one again
## by a workshop that is already running. Supplied: the walk to each spot and the push.
const Roundtrip=preload("res://tests/kit/save_roundtrip.gd")
var path:="user://save_player_place_%d.json"%OS.get_process_id()

func run() -> void:
	if await begin("pelvis"):await places()
	DirAccess.remove_absolute(path)
	finish("SAVE_PLAYER_PLACE")

func places() -> void:
	var trolley: Node=game.equipment.get_equipment("parts_trolley")
	var stood: Vector3=trolley.global_position
	await saved("in the middle of the hall",Vector3.ZERO)
	trolley._stand(trolley.global_transform.translated(Vector3(0,0,3)))
	await frames(4)
	var other: Node=await saved("where the parts trolley stood before it was pushed away",stood,true)
	# Pushed on to that spot in the running workshop, the trolley is what a load has to move off it.
	if other==null:return
	other.equipment.get_equipment("parts_trolley")._stand(Transform3D(Basis.IDENTITY,stood))
	other.player.global_position=Vector3(0,.02,0)
	await frames(4)
	expect(other.save.load_saved(),"the same save loads in the running workshop: "+str(other.save.notice))
	other.save.place_player()
	await frames(4)
	expect(other.player.global_position.distance_to(game.player.global_position)<.05,"and the player is back there: "+str(other.player.global_position))
	# A spot something really fills now is still refused: the player is not put inside it.
	other.player.global_position=Vector3(0,.02,0)
	other.equipment.get_equipment("parts_trolley")._stand(Transform3D(Basis.IDENTITY,stood))
	other.save._player=[stood.x,.02,stood.z,0,0]
	other.save.place_player()
	await frames(4)
	var clear: Vector3=other.player.global_position-stood
	expect(maxf(absf(clear.x),absf(clear.z))>.3,"the player is never left inside a machine: "+str(other.player.global_position))
	other.get_parent().free()

func saved(place: String, at: Vector3, keep: bool = false) -> Node:
	game.player.global_position=at+Vector3.UP*.03;game.player.velocity=Vector3.ZERO
	await frames(10)
	var feet: Vector3=game.player.global_position
	expect(game.player.is_on_floor() and Vector2(feet.x-at.x,feet.z-at.z).length()<.05,"the player stands "+place+": "+str(feet))
	var file:=FileAccess.open(path,FileAccess.WRITE);file.store_string(JSON.stringify(game.save.snapshot()));file.close()
	var other: Node=await Roundtrip.boot_isolated(game.get_tree(),path)
	expect(other.player.global_position.distance_to(feet)<.05,"the next launch finds them there: "+str(other.player.global_position))
	if keep:return other
	other.get_parent().free()
	return null
