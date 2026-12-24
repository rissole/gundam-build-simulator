extends "res://tests/kit/rig_input_section.gd"
## The core prop's hand chain over its whole travel by real input, as the ankle
## pages use it (K01-K04): one long haul with S lifts the empty prop past the
## pin line to PREP; the ring is supplied onto it; W runs it down to a hard stop
## at the pin line, where the ring seats and a held key goes no further.
func run() -> void:
	if not await begin("actuator"):finish("FOOT_PROP_INPUT");return
	var jig: Node=game.equipment.get_equipment("foot_jig")
	var stops: Dictionary=jig.spec.prop.stops
	var feet: Vector3=Vector3.ZERO
	if await take(jig,"prop","K01 core prop","Haul"):
		feet=game.player.global_position
		var ticks:=0
		driver.key(KEY_S)
		while jig.prop_stop()!="prep" and ticks<900:
			await frames(1);ticks+=1
		await frames(20)
		expect(jig.prop_stop()=="prep" and not jig.moving,"K01: one haul lifts the empty prop past the pin line and stops at PREP (%.3f m in %.1f s)"%[jig.prop_y,ticks/60.0])
		expect(ticks/60.0<7.0 and game.player.global_position.distance_to(feet)<.01,"K01: it takes under 7 s and you stand still")
		driver.key(KEY_S,false);await let_go()
		expect(jig.kit.parts.prop.lamp_state==1,"K01: the lamp is green at PREP")
	await step_off()
	for step in [func():return game.automation.suspend_at_station("ring","foot_prop"),func():return stages._foot_fill("ring",["K03"])]:
		var error: String=step.call()
		expect(error.is_empty(),"supplied ankle ring and bushings: "+error)
	await frames(3)
	if await take(jig,"prop","K04 core prop","Haul"):
		var clunks: int=int(jig.kit.cues("prop").get("clunk",0));var thuds: int=int(jig.kit.cues("prop").get("thud",0))
		driver.key(KEY_W);await frames(8)
		var part_way: float=jig.prop_y
		await let_go();await frames(20)
		expect(part_way<float(stops.prep) and jig.prop_stop()=="between" and game.model.assemblies.ring.parent!="foot" and absf(jig.prop_y-part_way)<.02,"K04: let go part way, the ring hangs where it is (%.3f m)"%jig.prop_y)
		driver.key(KEY_W,false);await step_off()
		# Walked up to with W still down, the chain waits for a fresh press.
		var hung: float=jig.prop_y
		driver.key(KEY_W)
		if await take(jig,"prop","K04 core prop, on down","Haul"):
			await frames(20)
			expect(jig.prop_y==hung and not jig.moving,"K04: W already down when E takes hold runs nothing (%.3f m)"%jig.prop_y)
			driver.key(KEY_W,false);await frames(2)
			await haul(KEY_W,150)
			expect(jig.prop_stop()=="pin_line" and is_equal_approx(jig.prop_y,float(stops.pin_line)) and not jig.moving,"K04: W still down, the prop stops hard at the pin line (%.4f m)"%jig.prop_y)
			expect(game.model.assemblies.ring.parent=="foot" and int(jig.kit.cues("prop").get("clunk",0))>clunks and int(jig.kit.cues("prop").get("thud",0))==thuds+1,"K04: the ring seats in the cheeks with one thud and a clunk (parent %s, clunks %d to %d, thuds %d to %d)"%[game.model.assemblies.ring.parent,clunks,int(jig.kit.cues("prop").get("clunk",0)),thuds,int(jig.kit.cues("prop").get("thud",0))])
			expect(game.hud.toast_label.text!="Pin both ankle drives first.","K04: landing shows no refusal (%s)"%game.hud.toast_label.text)
			await haul(KEY_W,20)
			expect(jig.prop_stop()=="pin_line" and game.hud.toast_label.text=="Pin both ankle drives first.","K04: another pull is refused by name, and the prop holds the ring (%s)"%game.hud.toast_label.text)
			await let_go()
	finish("FOOT_PROP_INPUT")
