extends "res://tests/kit/knee_ram_section.gd"
## The knee axle driven home by real input (knee_ram_input_right_test: the right
## leg). The axle goes in by hand and stands proud; its ram swings over and comes
## down by itself. A short draw barely moves the axle, a whole one a third of the
## way, and no draw takes it past its seat; each blow rings higher. From the
## stand the player reaches the bar all through its swing and sees the axle go in.
## The cap waits for the axle; once it is home the ram folds away and lets go of
## the player's hands. The drawn ram hits nothing on the way.

func run() -> void:
	if not await begin_ram():quit(1);return
	expect(not rec.out and ram.controls().is_empty(),"before the axle the ram is folded and offers nothing")
	if not await axle_in("the axle by hand"):finish_ram(tag());return
	expect(is_equal_approx(axle_x(),seat()+Ram.PROUD),"the axle stands %.2f m out of its seat"%(axle_x()-seat()))
	var came: float = await wait_ram(true)
	expect(came < 4.0,"the ram swings over and down by itself in %.1f s"%came)
	gate(false)
	# A short draw first: weak, and it moves the axle less.
	var row: Dictionary = await tracked()
	expect(str(row.get("machine","")) == "knee_ram","with the axle in, the manual asks for the ram, got "+str(row))
	if not await take(ram,id,"a short draw","Swing"):finish_ram(tag());return
	expect(prompt().is_empty() or not prompt().detail.contains("Hold"),"the held bar's prompt keeps to its key")
	await draw(22)
	var weak: Dictionary = await swing()
	expect(weak.struck and weak.drove > .002 and weak.drove < Ram.BLOW*.5,"a short draw moves the axle %.3f m"%weak.drove)
	var seen: Array = []
	var pitches: Array = []
	for blow in 4:
		var held: bool = game.desktop_input.held_control().get("kit_id","") == id
		expect(held,"the bar stays in hand for the next swing")
		if not held:break
		seen.append(axle_seen())
		var eye: Vector3 = game.camera.global_position
		var drawn: float = await draw()
		expect(drawn > .8 and drawn < 1.6,"a whole draw takes %.2f s"%drawn)
		expect(eye.distance_to(own.grip_point()) < 2.35,"the drawn bar stays in reach (%.2f m)"%eye.distance_to(own.grip_point()))
		seen.append(axle_seen())
		var left: float = Ram.PROUD-rec.driven
		var last: bool = left <= Ram.BLOW+Ram.LAST
		# On the last swing S is down again before it lands, for one swing too many.
		if last:late_s()
		var hit: Dictionary = await swing()
		pitches.append(hit.pitch)
		print("BLOW %d drove %.3f after %.2f s at %.2f m/s, still after %.2f s"%[blow,hit.drove,hit.landed,hit.speed,hit.still])
		expect(is_equal_approx(hit.drove,minf(Ram.BLOW,left)) or left-hit.drove < Ram.LAST and hit.drove >= left-.0001,"a whole swing drives it %.3f m of %.3f"%[hit.drove,left])
		expect(hit.landed > .35 and hit.landed < .9,"the ram swings for %.2f s"%hit.landed)
		if ram.home(leg):break
		seen.append(axle_seen())
	print("SEEN ",seen," PITCH ",pitches)
	for k in range(1,pitches.size()):expect(pitches[k] > pitches[k-1]+.05,"blow %d rings higher than the one before (%.2f, %.2f)"%[k+1,pitches[k],pitches[k-1]])
	for look in seen:expect(look.seen >= .3 and look.frame >= .9,"the axle is in view past the bar: %.0f%% of its free end, %.0f%% in frame"%[look.seen*100,look.frame*100])
	expect(ram.home(leg) and is_equal_approx(axle_x(),seat()),"the axle ends on its seat and no further (%.4f m)"%(axle_x()-seat()))
	expect(game.desktop_input.held_control().is_empty(),"home, the bar lets go of the player's hands")
	var feet: Vector3 = game.player.global_position
	await frames(40)
	expect(game.player.global_position.distance_to(feet) < .02,"S held on after the last swing walks nobody (%.2f m)"%game.player.global_position.distance_to(feet))
	driver.key(KEY_E,false);await frames(30)
	expect(game.player.global_position.distance_to(feet) < .02,"nor with E let go, S still down")
	driver.key(KEY_S,false);await frames(2);driver.key(KEY_S);await frames(12);driver.key(KEY_S,false);await frames(10)
	expect(game.player.global_position.distance_to(feet) > .15,"pressed afresh, S walks")
	row = await tracked()
	expect(str(row.get("op","")) == "fit" and "cap" in row.get("slots",[]),"the manual goes on to the cap, got "+str(row))
	var gone: float = await wait_ram(false)
	expect(gone < 6.0 and ram.controls().is_empty(),"the ram folds away by itself in %.1f s"%gone)
	gate(true)
	finish_ram(tag())

## S pressed again while the ram is on its way.
func late_s() -> void:
	await frames(20);driver.key(KEY_S)

func tag() -> String:return "KNEE_RAM_INPUT"

## The cap: refused, naming the axle, until the axle is home.
func gate(open: bool) -> void:
	var said: String = game.equipment.slot_state_error(leg,"cap")
	expect(said.is_empty() == open,"the axle cap "+("goes on" if open else "waits for the axle")+": "+said)

func tracked() -> Dictionary:
	await frames(1)
	game.manual_progress.refresh()
	var step: Dictionary = game.manual_progress.tracked()
	if step.is_empty():return {}
	var index: int = int(game.manual_progress.evaluation(str(step.owner),int(step.page)).get("current",-1))
	var rows: Array = step.definition.get("objectives",[])
	return rows[index] if index >= 0 and index < rows.size() else {}
