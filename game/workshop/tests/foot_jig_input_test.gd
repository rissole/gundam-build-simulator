extends "res://tests/kit/rig_input_section.gd"
## The foot jig's hand controls (tactile controls pilot) through the player's
## input, from the foot_drives boundary to the hand-off: every handle is aimed
## from its stand with its name and verb on the prompt, refusals name one
## reason, and each handle is worked by holding E and moving the aim (levers,
## toggles), circling the mouse (the toe carriage wheel), pulling it (the roll
## ring) or hauling with S and W (the core prop's chain). The wheel winds the
## forefoot onto its hinge (H03) with the view held; the chain lowers the
## prop, holds it part way, hauls it back up and stops at RETRACTED (D04; its
## pin-line stop is foot_prop_input_test's); the toe clamp
## opens and closes (D07); the wheel stows the carriage (D08); the roll ring
## rolls the foot over and back pin by pin, the foot in the frame throughout
## (P01, P10); the foot rig console's lift lever raises the sole support (R01); the rear
## clamps open and hand the foot over (R02). Long travel starts from the input,
## then its middle is supplied (the machine's at-rest state) and the last
## stretch is finished by hand again. Bench and part work is supplied. No check
## calls a machine's kit_* interface. Mechanical evidence only.
var jig: Node

## Rolls the foot all the way over (`way` +1: pins pulled down) or upright (-1:
## pushed up) from the ring's stand, one haul after another. The foot follows
## the hand, holds where it is let go, and what of it was in the frame when the
## pin was caught stays there; the view turns with a part of the pull only.
func roll_by_hand(way: float, label: String, stop: String) -> void:
	var camera: Camera3D=game.camera;var size: Vector2=game.get_viewport().get_visible_rect().size
	var framed:=func() -> Array:return range(6).filter(func(k):
		var mark: Vector3=jig.foot_marks()[k]
		return not camera.is_position_behind(mark) and Rect2(Vector2.ZERO,size).has_point(camera.unproject_position(mark)))
	var hauls:=0;var least:=6;var quickest:=0.0
	while jig.roll_stop()!=stop and hauls<6:
		hauls+=1
		var tag: String="%s, haul %d"%[label,hauls]
		if not await take(jig,"roll",tag,"Haul"):return
		var from: float=jig.roll_deg;var view: Vector3=camera.global_rotation
		var kept: Array=framed.call();var lost: Dictionary={};var pace: Array=[from,0.0]
		var watch:=func() -> void:
			var now: Array=framed.call()
			for k in kept:
				if not k in now:lost[k]=jig.roll_deg
			pace[1]=maxf(pace[1],absf(jig.roll_deg-pace[0])*Engine.physics_ticks_per_second);pace[0]=jig.roll_deg
		var ticks: int=int(jig.kit.cues("roll").get("tick",0));var clacks: int=int(jig.kit.cues("roll").get("clack",0))
		await pull(way*(34.0 if hauls!=2 else 20.0),24,90,watch)
		var turned: float=(jig.roll_deg-from)*way
		var tilt: float=rad_to_deg(camera.global_rotation.x-view.x)*-way
		expect(lost.is_empty(),tag+": the foot stays in the frame, %d of 6 marks (lost %s)"%[kept.size(),lost])
		expect((turned>15 or jig.roll_stop()==stop) and absf(camera.global_rotation.y-view.y)<.001 and tilt>=-.01 and tilt<=(turned+3)*.4,tag+": the foot rolls with the hand (%.1f degrees) and the view tips %.1f"%[turned,tilt])
		least=mini(least,kept.size());quickest=maxf(quickest,pace[1])
		if jig.roll_stop()!=stop:
			expect(absf(turned-(34.0 if hauls!=2 else 20.0))<1.0 and int(jig.kit.cues("roll").get("tick",0))>=ticks+2,tag+": one haul carries it as far as the arm reaches, ticking")
			# Let go in the middle of a pull: the ring holds it there.
			await pull(way*-6.0,4,0);await let_go()
			var held: float=jig.roll_deg
			await frames(20)
			expect(not jig.moving and jig.roll_deg==held and jig.roll_stop()=="between",tag+": let go, the foot holds at %.1f degrees"%held)
		else:
			expect(int(jig.kit.cues("roll").get("clunk",0))>=1 or int(jig.kit.cues("roll").get("thud",0))>=1,tag+": it lands on its stop")
			for px in [1.0,3.0]:
				await nudge(-way*px)
				expect(jig.roll_stop()==stop and not jig.moving and jig.kit.parts.roll.lamp_state==1,tag+": %d px of mouse back, still held, leaves it on its stop, lamp green (%.2f)"%[px,jig.roll_deg])
			await pull(way*10.0,6,4)
			expect(jig.roll_stop()==stop and int(jig.kit.cues("roll").get("clack",0))==clacks+1,tag+": pulled on past the stop, it clacks once")
			await nudge(-way*20.0);await let_go();await frames(20)
			expect(jig.roll_stop()==stop and not jig.moving and jig.kit.parts.roll.lamp_state==1,tag+": let go with the hand a little back, it stays, lamp green (%.2f)"%jig.roll_deg)
			for work in ([jig.placement_error("foot","FA-107__001")] if stop=="90" else [jig.kit_error("prop",1),jig.kit_error("toe",0),jig.kit_error("clamps",0)]):
				expect(not str(work).begins_with("Roll the foot"),tag+": the work there does not ask for the roll again (%s)"%work)
	expect(jig.roll_stop()==stop and hauls<=5 and quickest<=20.5,label+": %d hauls reach %s degrees at up to %.1f a second, %d marks or more in the frame"%[hauls,stop,quickest,least])

func run() -> void:
	if not await begin("foot_drives"):finish("FOOT_JIG_INPUT");return
	jig=game.equipment.get_equipment("foot_jig")
	var c: Dictionary=jig.spec.carriage
	expect(jig.ring_seated() and jig.prop_stop()=="pin_line" and jig.carriage_stop()=="build" and jig.forefoot_on_carriage() and jig.toe_clamp_closed and jig.rear_clamps_closed,"foot_drives: the ring is pinned, the forefoot waits on the carriage at BUILD, both clamps shut")
	expect(jig.controls().size()==5 and jig.controls().all(func(e):return str(e.action).begins_with("kit:")),"the jig offers its five hand controls and no panel keys")

	# The roll ring's stand sees what it turns past the roll head (1.2 x 1.5 m):
	# the east clamp beam along its length and the foot on it.
	var eye: Vector3=jig.kit.stand("roll")+Vector3(0,1.63,0)
	var beam_x: float=float(jig.axis.x)+.7525
	# Points just off the beam's outer (east) face and its top.
	var marks: Array=[Vector3(beam_x+.06,.68,2.6),Vector3(beam_x+.06,.68,4.0),Vector3(beam_x+.06,.68,5.6),Vector3(beam_x,.78,3.0),Vector3(beam_x,.78,5.0),game.runtime.node("foot").global_position+Vector3(0,.3,0)]
	var seen: Array=marks.filter(func(m):return game.targeting.can_see(m,[],false,.065,eye))
	expect(seen.size()==marks.size(),"from the roll ring's stand the east beam and the foot are in sight past the roll head (%d of %d)"%[seen.size(),marks.size()])
	# The prop's chain keeps the ankle ring it raises in sight.
	var from: Vector3=jig.kit.stand("prop")+Vector3(0,1.63,0)
	var near:=Vector3(float(jig.axis.x)+.45,float(jig.spec.prop.stops.prep)+.1,float(jig.spec.prop.z))
	expect(game.targeting.can_see(near,[],false,.065,from),"from the core prop chain's stand the ankle ring's near side at PREP is in sight")

	# Refusals name one reason on the prompt.
	await refused(jig,"kit:roll","Retract the core prop first.","roll with the prop up",true)
	await refused(jig,"kit:prop","Pin both ankle drives first.","prop holding the pinned ring",true)
	await refused(jig,"kit:clamps","Raise the sole support first.","rear clamps before the sole support")
	# One way allowed, the other locked: the wheel clacks and says why once.
	if await take(jig,"carriage","wheel before the bushings","Turn"):
		var toasts: int=game.hud.toast_label.text.count("Fit the forefoot bushings first.")
		await turn(jig,"carriage",.5);await frames(4)
		expect(is_equal_approx(jig.carriage,float(c.offsets.build)) and int(jig.kit.cues("carriage").get("clack",0))>=1 and game.hud.toast_panel.visible and game.hud.toast_label.text=="Fit the forefoot bushings first.","wheel before the bushings: winding in clacks with one reason; the carriage stays (%s)"%game.hud.toast_label.text)
		await let_go()

	# F05 by hand (state supplied open): the rear clamps snap shut, both jaw bars (two jaws each) close.
	await supply(jig,{"rear_clamps_closed":false})
	await frames(15)
	var open_at: Vector3=jig.rear_jaws[0].node.position
	if await take(jig,"clamps","F05 rear clamps","Close"):
		await snap(jig,"clamps",true)
		expect(jig.rear_clamps_closed and int(jig.kit.cues("clamps").get("snap",0))>=1,"F05: pulled down, the rear clamps snap shut")
		await let_go();await frames(14)
		expect(jig.rear_jaws.size()==2 and jig.rear_jaws.all(func(j):return j.node.position.is_equal_approx(j.closed)) and not open_at.is_equal_approx(jig.rear_jaws[0].closed) and jig.kit.parts.clamps.lamp_state==1,"F05: both jaw bars close all four jaws on the rails, the lamp shows green")

	# H03: the wheel winds the forefoot onto its hinge, the view held.
	expect(stages._foot_fill("forefoot",["H01","H02"]).is_empty(),"supplied forefoot bushings and lever clevis")
	await frames(3)
	if await take(jig,"carriage","H03 toe carriage","Turn"):
		await frames(2)
		var cued: bool=game.manual_control_guidance.visible_controls.has(jig.kit.parts.carriage.grip) or game.desktop_input.held_control().get("kit_id","")=="carriage"
		var view: Basis=game.camera.global_basis
		expect(game.desktop_input.dragging(),"H03: E holds the view on the wheel")
		await turn(jig,"carriage",1.0)
		expect(jig.carriage<float(c.offsets.build)-.05 and jig.carriage>0,"H03: one turn clockwise winds the carriage toward JOINED (%.3f m)"%jig.carriage)
		await turn(jig,"carriage",2.4);await frames(12)
		expect(game.camera.global_basis.is_equal_approx(view),"H03: circling the mouse never turned the view")
		expect(jig.carriage_stop()=="joined" and jig.forefoot_joined() and int(jig.kit.cues("carriage").get("clunk",0))>=1,"H03: about three turns seat the forefoot on its hinge with a clunk (%.3f m)"%jig.carriage)
		await let_go();await frames(4)
		expect(not game.desktop_input.dragging() and not jig.moving and jig.kit.parts.carriage.lamp_state==1,"H03: let go, the view is yours, nothing moves, the lamp is green")
		expect(cued,"H03: the manual cues the wheel")

	# D04: the chain runs the prop down (W), hauls it back up (S) and stops at
	# RETRACTED.
	for step in [func():return stages._foot_fill("foot",["H04","H05","H06"]),func():return stages._foot_bench("roll_drive","prep7","roll_drive"),func():return stages._foot_fill("foot",["D03"])]:
		var error: String=step.call()
		expect(error.is_empty(),"supplied hinge and roll drive work: "+error)
	if not await chain(jig,"prop","D04 core prop",KEY_W,-1.0,"prop_y",30):finish("FOOT_JIG_INPUT");return
	expect(jig.prop_stop()=="between","D04: let go midway, the prop stays between its stops (%.3f m)"%jig.prop_y)
	if await take(jig,"prop","D04 core prop back up","Haul"):
		var from_y: float=jig.prop_y
		await haul(KEY_S,14)
		expect(jig.prop_y>from_y+.02,"D04: hauled with S, the prop comes back up (%.3f -> %.3f m)"%[from_y,jig.prop_y])
		await let_go();await frames(4)
	await step_off()
	await supply(jig,{"prop_y":.12})
	if await take(jig,"prop","D04 core prop, last stretch","Haul"):
		await haul(KEY_W,60)
		expect(jig.prop_stop()=="retracted" and not jig.moving and int(jig.kit.cues("prop").get("clunk",0))>=1,"D04: at RETRACTED the prop stops with a clunk")
		var clacks: int=int(jig.kit.cues("prop").get("clack",0))
		await haul(KEY_W,6)
		expect(jig.prop_stop()=="retracted" and int(jig.kit.cues("prop").get("clack",0))==clacks+1,"D04: run on past the end, the chain clacks once")
		await let_go();await frames(4)
		expect(not jig.moving and jig.kit.parts.prop.lamp_state==1,"D04: the prop lamp is green at its stop")

	# D07: the toe clamp opens, closes again and opens.
	for step in [func():return stages._foot_bench("junction_box","prep8","junction_box"),func():return stages._foot_fill("foot",["E01","E02","E03","E04","D05"]),
			func():return stages._foot_bench("toe_drive","prep9","toe_drive"),func():return stages._foot_fill("foot",["D06"])]:
		var error: String=step.call()
		expect(error.is_empty(),"supplied junction box and toe drive work: "+error)
	for close in [false,true,false]:
		if not await take(jig,"toe","D07 toe clamp","Close" if close else "Open"):break
		await snap(jig,"toe",close)
		expect(jig.toe_clamp_closed==close,"D07: the toe clamp "+("snaps shut" if close else "breaks open"))
		await let_go();await frames(14)
		expect(jig.toe_jaws.all(func(j):return j.node.position.is_equal_approx(j.closed+(Vector3.ZERO if close else j.out))),"D07: the toe jaws follow the handle")

	# D08: the wheel winds the carriage out; let go near STOW and it settles there.
	if await take(jig,"carriage","D08 toe carriage","Turn"):
		await turn(jig,"carriage",-2.0,12);await frames(10)
		expect(jig.carriage>.15,"D08: spun anticlockwise, the carriage runs out toward STOW (%.3f m)"%jig.carriage)
		await let_go();await frames(10)
		expect(not jig.moving,"D08: let go, it stays put")
	await step_off()
	await supply(jig,{"carriage":float(c.offsets.stow)-.03})
	if await take(jig,"carriage","D08 toe carriage, last stretch","Turn"):
		await turn(jig,"carriage",-.6,40);await frames(10)
		await let_go();await frames(20)
		expect(jig.carriage_stop()=="stow" and not jig.moving,"D08: wound up to STOW (let go within 8 mm, it settles there): %.4f m"%jig.carriage)
	expect(stages._foot_fill("foot",["E05"]).is_empty(),"supplied E05")

	# P01, P10: the roll ring rolls the foot onto its side, pin by pin, and back.
	expect(stages.stage_errors("foot_sole").is_empty(),"the sole stage starts "+str(stages.stage_errors("foot_sole")))
	await roll_by_hand(1.0,"P01 roll ring","90")
	# On its side, every handle riding the frame refuses with one reason (never a blank prompt).
	for id in ["toe","clamps","carriage"]:
		expect(jig.kit_error(id,0)=="Roll the foot upright first." and jig.action_error("kit:"+id)=="Roll the foot upright first.","at 90° the "+id+" handle says \"Roll the foot upright first.\" (got \""+jig.action_error("kit:"+id)+"\")")
	expect(stages._foot_fill("foot",["P"]).is_empty(),"supplied sole pads")
	await roll_by_hand(-1.0,"P10 roll ring","0")

	# R01: the foot rig lift lever raises the sole support to the pads.
	# Every handle glows when cued, the console's levers included (A6).
	var cue: Array=carrier.manual_control_entries({"command":"lift:sole"})
	expect(carrier.kit_error("lift",-1)=="Move the foot rig lift up.","R01: parked, the lift lever down says to move it up (got \""+carrier.kit_error("lift",-1)+"\")")
	expect(cue.size()==1 and cue[0].get("kit_id","")=="lift" and carrier.manual_control_entries({"command":"lift:handover"}).is_empty(),"R01: the manual cues the console's lift lever, only the way it can go")
	if await take(carrier,"lift","R01 foot rig lift","Move"):
		await throw(carrier,"lift",1.0,16)
		expect(carrier.park<1.0 and carrier.moving,"R01: lifted, the sole support rises (%.3f)"%carrier.park)
		await let_go();await frames(24)
		expect(not carrier.moving,"R01: let go, it stops")
	await step_off()
	await supply(carrier,{"park":.03})
	if await take(carrier,"lift","R01 foot rig lift, last stretch","Move"):
		await throw(carrier,"lift",1.0,30)
		expect(carrier.at_handover() or (carrier.park<=.0001 and carrier.kit.grab.get("spent",false)),"R01: it reaches the pads and the lever kicks back")
		await let_go();await frames(4)

	# R02: the rear clamps open and the foot goes to the sole support.
	if await take(jig,"clamps","R02 rear clamps","Open"):
		await snap(jig,"clamps",false)
		expect(not jig.rear_clamps_closed and game.model.assemblies.foot.location=="support:foot_carrier","R02: lifted, the rear clamps break open and hand the foot to the sole support")
		await let_go()
	await step_off()
	expect(stages.settle(jig).is_empty() and jig.fold==1.0,"R02: the empty beams fold into the base")
	var saved: Dictionary=jig.capture()
	expect(jig.validate(saved).is_empty(),"the jig's at-rest state validates")
	jig.apply(saved)
	expect(jig.capture()==saved,"the jig's state round-trips")
	finish("FOOT_JIG_INPUT")
