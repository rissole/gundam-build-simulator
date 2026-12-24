extends "res://tests/kit/knee_ram_section.gd"
## The knee ram interrupted, on the left leg by real input: E let go while it is
## drawn, or once it swings; S already down when the bar is taken; a pause; the
## player standing in its way; the axle taken out again half driven; other
## machines meanwhile. Each time the axle is where the blows left it, nobody is
## stuck, and the ram can be taken up again. Then the save and load of every
## stage, and a real reload with the bar drawn.
const PATH := "user://knee-ram-test.json"
const Save = preload("res://scripts/workshop_save.gd")

func run() -> void:
	if not await begin_ram():quit(1);return
	if not await axle_in("the axle by hand"):finish_ram("KNEE_RAM_STOPS");return
	states("just started, the ram on its way")
	await wait_ram(true)
	# E let go while drawn: eased back, no blow.
	await take(ram,id,"let go while drawn","Swing")
	await draw(45)
	states("drawn and held")
	driver.key(KEY_E,false);driver.key(KEY_S,false)
	var struck: int = _cue("toll");await rest_ram()
	expect(_cue("toll") == struck and rec.driven == 0.0,"let go while drawn, the ram comes back without a blow")
	expect(own.still(),"and hangs still")
	# E let go once it swings: the blow lands.
	await take(ram,id,"let go in the swing","Swing");await draw()
	driver.key(KEY_S,false);await frames(6)
	states("in the swing")
	driver.key(KEY_E,false);await frames(90)
	expect(is_equal_approx(rec.driven,Ram.BLOW),"let go in the swing, the blow still lands (%.3f m)"%rec.driven)
	await rest_ram()
	# S held before E: nothing until it is pressed again.
	driver.key(KEY_S);await frames(2)
	driver.stage_pose("S held first",ram._stand(leg))
	driver.look(own.grip_point());await frames(1);driver.key(KEY_E);await frames(20)
	expect(own.x > -.01 and own.state.is_empty(),"S already down when the bar is taken does nothing")
	driver.key(KEY_S,false);await frames(2);driver.key(KEY_S);await frames(20)
	expect(own.x < -.02,"pressed again, it draws")
	# Pause with it drawn: the hands come off; it holds still, then eases back.
	game.set_paused(true);var at: float = own.x;await frames(20)
	expect(own.x == at and game.desktop_input.held_control().is_empty(),"paused, the ram holds still and the bar is let go")
	driver.key(KEY_E,false);driver.key(KEY_S,false);game.set_paused(false);await rest_ram()
	expect(own.still() and is_equal_approx(rec.driven,Ram.BLOW),"after the pause it eases back without a blow")
	states("a third of the way in")
	await in_the_way()
	await meanwhile()
	await reapplied("a third in")
	await reload()
	await take_out()
	await reapplied("started")
	rec.driven = Ram.PROUD;ram._pose_axle(leg,true);await wait_ram(false);await reapplied("home")
	finish_ram("KNEE_RAM_STOPS")

func rest_ram() -> void:
	for tick in 240:
		if own.still() and rec.blow.is_empty():return
		await frames(1)

## Capture and apply: the axle and ram come back where they stand at rest.
func states(when: String) -> void:
	var saved: Dictionary = JSON.parse_string(JSON.stringify(ram.capture()))
	expect(ram.validate(saved).is_empty() and is_equal_approx(saved.driven[leg],rec.driven) and game.equipment.save_capture().knee_ram.keys() == ram.capture().keys(),when+": saved as the axle's drive alone")

## The same live, and home: applied from its own capture, all stands where it was.
func reapplied(when: String) -> void:
	var out: float = axle_x();ram.apply(ram.capture());await frames(2)
	expect(is_equal_approx(axle_x(),out) and own.still() and ram.standing(leg) == not ram.home(leg),when+": loaded, the axle and its ram are where they were")

## The player behind the bar: it stops short of them, says so once, and pushes
## nobody.
func in_the_way() -> void:
	# The first blow's draw comes nearest the deck's edge.
	rec.driven = 0.0;rec.follow = 0.0;ram._pose_axle(leg,true);ram._pose_arm(rec)
	var feet: Vector3 = ram._stand(leg);feet.x = rail.index_x+rec.side*2.20;feet.z = 14.5
	driver.stage_pose("behind the bar",feet);await frames(4)
	driver.look(own.grip_point());driver.key(KEY_E);await frames(1)
	var before: Vector3 = game.player.global_position
	driver.key(KEY_S);await frames(90)
	var tail: float = own.x
	expect(tail > -own.DRAW+.02,"the draw stops short of the player behind it (%.2f m)"%tail)
	expect(game.hud.toast_label.text == "Step back from the knee ram.","and says why, got "+game.hud.toast_label.text)
	expect(game.player.global_position.distance_to(before) < .02,"the player isn't pushed")
	driver.key(KEY_S,false);driver.key(KEY_E,false);await rest_ram()
	rec.driven = Ram.BLOW;ram._pose_axle(leg,true);rec.follow = Ram.BLOW;ram._pose_arm(rec)

## The rig, the crane and the cap while the axle is part-way in.
func meanwhile() -> void:
	expect(game.equipment.slot_state_error(leg,"cap") == "Drive the knee axle home first.","the cap waits for the axle")
	expect(ram.busy_reason("rail") == "Drive the knee axle home first." and not game.equipment.busy_reason("rail").is_empty(),"the leg rig waits for the axle")
	var crane = game.equipment.get_equipment("service_crane")
	expect(not game.equipment.control_error(crane,"up").is_empty(),"the crane keeps hold of the fork")

## Written to disk with the bar drawn, then launched from it.
func reload() -> void:
	driver.stage_pose("at the bar",ram._stand(leg));await frames(2)
	await take(ram,id,"before the reload","Swing");await draw(40)
	var feet: Vector3 = game.player.global_position
	var error: String = Save.new(game,PATH).write(game.save.snapshot())
	expect(error.is_empty(),"the save writes with the bar drawn: "+error)
	driver.key(KEY_E,false);driver.key(KEY_S,false)
	game.free();await frames(2)
	await launch(PATH)
	expect(game.restored_save,"the save loads")
	expect(is_equal_approx(rec.driven,Ram.BLOW) and is_equal_approx(axle_x(),seat()+Ram.PROUD-Ram.BLOW),"the axle is where the blow left it (%.3f m out)"%(axle_x()-seat()))
	expect(ram.standing(leg) and own.still(),"its ram hangs ready over it")
	expect(game.player.global_position.distance_to(feet) < .1,"the player stands where they saved")
	Save.delete(PATH)

func launch(path: String) -> void:
	game = instantiate_workshop(self,{"save_path":path});await frames(8);game.set_paused(false)
	game.save.path = "";game.save_path = ""
	rail = game.equipment.get_equipment("leg_rail");driver = PlayerDriver.new(game);bind()

## Undo with the axle half in: it comes back to the hands, the ram folds away,
## and the axle starts over from where the hand puts it.
func take_out() -> void:
	rec.driven = Ram.PROUD-Ram.BLOW;ram._pose_axle(leg,true)
	await wait_ram(true)
	driver.stage_pose("taking the axle out",ram._stand(leg));driver.look(ram._axle_mesh(leg).global_position+Vector3(rec.side*.4,0,0));await frames(3)
	driver.tap(KEY_Z);await frames(3)
	expect(not ram.fitted(leg) and not game.model.held_item().is_empty() and rec.driven == 0.0,"Z takes the axle back into the hands ("+game.hud.toast_label.text+")")
	var gone: float = await wait_ram(false)
	expect(gone < 6.0,"the ram folds away (%.1f s)"%gone)
	if await axle_in("the axle in again"):
		await wait_ram(true)
		expect(rec.driven == 0.0 and is_equal_approx(axle_x(),seat()+Ram.PROUD) and ram.standing(leg),"it starts over from the hand's place")
