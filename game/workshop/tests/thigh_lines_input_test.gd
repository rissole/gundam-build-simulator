extends "res://tests/manifold_input_test.gd"
## The left leg's thigh pipes and harness on the live game, by real input, the leg rear up and both
## knee cylinders in: each carried from the parts hall, the page's second pair first, its place
## glowing; up the inner side's stair and pushed into the service block's own pipes from the walkway
## at LOW, the harness's collar turned; then the harness taken off again and put back.

func run() -> void:
	await pipes()
	finish_as("THIGH_LINES_INPUT")

func pipes() -> void:
	if not await start("left_leg_build"):return
	bind();driver=PlayerDriver.new(game);pace=4
	if not dock(carrier) or not await supplied(["shin","fork","spar"]) or not knee_done():return
	expect(asks("propellant_pipes")=="fit","the leg rear up and the walkways in, the page starts with the pipes: "+asks("propellant_pipes"))
	# The nearer shelf glows, so either pair may come first. Taken in the page's own order they always worked;
	# the hydraulic pair first found its place dark and the propellant shelf lit (2026-12-26).
	await frames(4)
	expect(glows("lg-503-l"),"the propellant pair's shelf glows beside the hydraulic pair's")
	if not await carried_in("hydraulic_pipes","lg-501-l"):return
	expect(asks("propellant_pipes")=="fit","one pair in, the page asks for the other: "+asks("propellant_pipes"))
	if not await carried_in("propellant_pipes","lg-503-l"):return
	expect(asks("propellant_pipes")=="done","both pairs in, their page is done: "+asks("propellant_pipes"))
	if not await carried_in("thigh_harness","lg-510"):return
	expect(asks("thigh_harness")=="harness_ring","the harness in, its page asks for the collar: "+asks("thigh_harness"))
	if not await worked("harness_ring"):return
	expect(asks("thigh_harness")=="done","and is done: "+asks("thigh_harness"))
	var said: Dictionary=game.equipment.undo(LEG)
	expect(filled("thigh_harness") and said.error=="Turn back the harness collar first.","undo names the collar: "+str(said))
	if not await worked("harness_ring",false):return
	driver.tap(KEY_Z);await frames(6)
	expect(not filled("thigh_harness") and game.model.held_item()=="LG-510__001","Z takes the harness off into the hands: "+game.model.held_item())
	if not await seated("thigh_harness") or not await worked("harness_ring"):return
	expect(asks("thigh_harness")=="done" and game.model.integrity_errors().is_empty(),"and it goes back: "+str(game.model.integrity_errors()))

## A part taken from its shelf in both hands, walked off, up the inner side's stair and fitted.
func carried_in(sid: String, kind: String) -> bool:
	if not await take_from_bin(kind):return false
	var from: Vector3=game.player.global_position
	driver.look(game.camera.global_position+Vector3.BACK*5);await frames(30)
	driver.key(KEY_W);await frames(75);driver.key(KEY_W,false);await frames(4)
	expect(game.player.global_position.z-from.z>2.0 and not game.model.held_item().is_empty(),"%s walks off in the hands: %.1f m"%[sid,game.player.global_position.z-from.z])
	var cue: Node=game.manual_placement_guidance;var lit: Array=cue.placements().map(func(goal):return goal.get("sid",""))
	expect(lit==[sid] and cue.component_ghosts[0].visible and lights().shelves.is_empty(),"%s in the hands, its place glows and no shelf does: %s %s"%[sid,lit,lights().shelves])
	return await onto("l",sid) and await seated(sid)
