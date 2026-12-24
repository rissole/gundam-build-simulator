extends "res://tests/kit/rig_input_section.gd"
## The Foot cradle's clamp beams tip up on end about the hinge on the roll
## head's yoke (rig redesign foot.md, B3), from the foot_sole boundary:
## 1. Interlocks, each with its one reason: the beams lever with the foot in
##    the clamps, rolled, the toe clamp shut, the toe carriage out; the
##    cradle's other controls, the crane's landing on the cradle and the
##    armour with the beams off their stops; the foot rig's lift and the
##    crane at the foot rig with them not up; lowering them on the waiting
##    foot.
## 2. The drawn pieces through the tip, every 5 degrees: what tips (beams,
##    cross member, lugs, shelves, jaws, toe carriage, both rams and their
##    hoses) against what stands (roll head, yoke, hinge tube, horns, pit,
##    kit table), the foot rig, sole pallet #1 and the bare foot on it; the
##    rams against the frame they ride; then the armoured foot from HANDOVER
##    to TRAVEL past the raised beams; and the rolled cradle's new pieces
##    against the floor and the fixed frame. Nothing nearer than MIN_GAP but
##    the joints listed in JOINTS. The tightest gaps are printed.
## 3. The manual's R03 row by the player's input (aimed from the lever's
##    stand, held, let go part way, finished), with the lever cued and its
##    ghost; the part-way angle through the cradle's save shape; and the
##    lowering row of the right leg's "Clamp the foot" page by input.
## 4. A player in the arc holds the beams with one reason, is never moved,
##    and the beams go on once they step away.
## 5. Crane routes against the beams' solids: down, no load touches them; up,
##    the hold names the clamp beam.
## Mechanical evidence only.
const Gaps = preload("res://tests/kit/piece_clearance.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const MIN_GAP := .004
## The bare foot stands 3 mm inside each beam's inner face, as it does while
## the jaws hold it: tipping slides that face past it, no nearer.
const FOOT_GAP := .0029
## Pieces that meet by design, as id prefixes (tipping or ram first).
const JOINTS := [["handle_","toe_"],["handle_","clamp_"],["handle_","carriage_"],["handle_","beam_"],["handle_","handle_"],["handle_","rear_"],["handle_","screw_"],["handle_","lead_"],
	["hinge_lug_","hinge_tube"],["ram_swivel_","hinge_tube"],["ram_rod_","horn_"],["beam_","tail_pad_"],
	["ram_barrel_","ram_base_"],["ram_barrel_","ram_rod_"],["ram_barrel_","ram_hose_"],["ram_rod_","ram_base_"]]
const NEW_PIECES := ["hinge_tube","horn_","yoke_wing_","tail_stop_","tail_pad_","hinge_lug_","ram_","beams_union","beams_line"]
var jig: Node
var tightest: Dictionary = {}

func run() -> void:
	if not await begin("foot_sole"):finish("CLAMP_BEAMS");return
	jig=game.equipment.get_equipment("foot_jig")
	var t0:=Time.get_ticks_msec()
	expect(jig.beams_stop()=="down" and jig.foot_on_jig() and jig.kit.parts.has("beams"),"foot_sole: the foot is in the clamps, the beams are down and the roll head carries a Clamp beams lever")
	var armour: String=stages._step_slots("foot",["A01"])[0]
	var said: Callable=func(machine: Node, action: String) -> String:return game.equipment.control_error(machine,action)

	# 1. Down, the foot in the clamps.
	expect(said.call(jig,"beams+")=="Fit all six sole pads first.","the beams stay down under a clamped foot, and name the next step: "+said.call(jig,"beams+"))
	expect(said.call(jig,"beams-")=="Raise the clamp beams instead.","down, the lever's other way says so: "+said.call(jig,"beams-"))
	expect(game.equipment.placement_error("foot",armour)=="Raise the clamp beams first.","armour waits for the beams: "+game.equipment.placement_error("foot",armour))
	await refused(jig,"kit:beams","Fit all six sole pads first.","beams lever, foot in the clamps",true)
	rolled()
	# Backstop: were the beams ever off DOWN round a foot on the cradle
	# (supplied; play cannot get there), nothing goes on it and the lever
	# still lays them down.
	var pad: String=stages._step_slots("foot",["P"])[0]
	await supply(jig,{"beams_deg":30.0})
	expect(game.equipment.placement_error("foot",pad)=="Lower the clamp beams first." and said.call(jig,"beams-").is_empty() and said.call(jig,"beams+")=="Fit all six sole pads first.",
		"supplied beams part way round a foot on the cradle: nothing is fitted, down is free, up is not: "+game.equipment.placement_error("foot",pad)+" / "+said.call(jig,"beams-")+" / "+said.call(jig,"beams+"))
	await supply(jig,{"beams_deg":0.0})

	# The sole goes on and the foot is handed to the sole support (supplied);
	# on the way the lever names each next step.
	for step in [[func():return stages.jog(jig,"roll+"),""],[func():return stages._foot_fill("foot",["P"]),""],[func():return stages.jog(jig,"roll-"),"Raise the sole support first."],
			[func():return stages.jog(carrier,"lift+"),"Open the rear clamps first."],[func():return stages.command(jig,"clamps"),""]]:
		var error: String=step[0].call()
		expect(error.is_empty(),"supplied sole and hand-over: "+error)
		if not step[1].is_empty():expect(said.call(jig,"beams+")==step[1],"the beams lever names the next step ("+step[1]+"): "+said.call(jig,"beams+"))
	await frames(2)
	expect(game.model.assemblies.foot.location=="support:foot_carrier" and not jig.foot_on_jig(),"the foot stands on the sole support")
	expect(carrier.receiving_error("foot")=="Raise the clamp beams first.","the crane at the foot rig waits for the beams: "+carrier.receiving_error("foot"))
	for case in [[{"roll_deg":30.0},"Roll the foot upright first."],[{"toe_clamp_closed":true},"Open the toe clamp first."],[{"carriage":float(jig.spec.carriage.offsets.build)},"Stow the toe carriage first."]]:
		var rest: Dictionary=jig.capture()
		await supply(jig,case[0])
		expect(said.call(jig,"beams+")==case[1],"beams up with "+str(case[0])+": \""+case[1]+"\", got \""+said.call(jig,"beams+")+"\"")
		await supply(jig,rest)
	expect(said.call(jig,"beams+").is_empty(),"handed over, upright, open and stowed, the beams may go up: "+said.call(jig,"beams+"))

	# 4. Standing on a beam holds it; nobody is lifted.
	var on_beam:=Vector3(float(jig.axis.x)-float(jig.spec.beams.x),float(jig.axis.y)+float(jig.spec.beams.y)+float(jig.spec.beams.size[1])/2+.02,4.4)
	driver.stage_pose("standing on the west clamp beam",on_beam)
	await frames(6)
	var stood: Vector3=game.player.global_position
	var held: String=stages.jog(jig,"beams+",30)
	expect(held.ends_with("Step out of the travel area.") and jig.beams_deg==0.0 and game.player.global_position.distance_to(stood)<.01,"a player on the beam holds it with one reason and is not lifted: "+held)
	await step_off()

	# 3. R03 by the player's input.
	var tracked: Dictionary=game.manual_progress.tracked()
	var page: Dictionary=game.runtime.definition("foot").manual[int(tracked.get("page",0))] if tracked.get("owner","")=="foot" else {}
	expect(page.get("step","")=="R03","the manual tracks R03, Raise the clamp beams: "+str(page.get("title",tracked)))
	var cue: Array=jig.manual_control_entries({"command":"beams:up"})
	expect(cue.size()==1 and cue[0].get("kit_id","")=="beams" and jig.manual_control_entries({"command":"beams:down"}).is_empty(),"R03 cues the Clamp beams lever, only the way it can go")
	# Before the lever is found the manual's marker points at it, not at the ghost.
	await frames(3)
	var guide=game.manual_control_guidance
	expect(jig.ghost.visible and jig.manual_target(guide.objective)==null and guide.marked==jig.kit.entry_for("beams").get("node"),"R03: the marker points at the Clamp beams lever until it is found")
	if await take(jig,"beams","R03 clamp beams","Move"):
		await frames(2)
		expect(jig.manual_target(guide.objective) is AABB,"R03: the lever in hand, the marker moves to the beams' ghost")
		var ghost: Array=jig.objective_target()
		expect(ghost.size()==3 and ghost[0]==jig.beams and not ghost[2] and jig.ghost.visible,"R03 shows the beams' ghost standing up")
		# The rams swing and stretch as the beams tip: a rigid copy would stand
		# them 0.78 m out of place at UP, so the ghost leaves them out.
		var ram_meshes: Array=[]
		for ram in jig.rams:
			for part in ram.aim.get_children():
				if part is MeshInstance3D:ram_meshes.append(part.mesh)
		var copied: Array=jig.ghost.get_children().filter(func(copy):return copy is MeshInstance3D)
		expect(ram_meshes.size()==4 and copied.size()>=10 and not copied.any(func(copy):return copy.mesh in ram_meshes),"the beams' ghost (%d meshes) carries no ram"%copied.size())
		expect(game.manual_control_guidance.visible_controls.has(jig.kit.parts.beams.grip) or game.desktop_input.held_control().get("kit_id","")=="beams","R03: the lever glows")
		await throw(jig,"beams",1.0,40)
		expect(jig.beams_deg>1.0 and jig.moving,"R03: knob up, the beams tip up (%.1f°)"%jig.beams_deg)
		await let_go();await frames(24)
		expect(not jig.moving and jig.beams_stop()=="between" and jig.kit.parts.beams.lamp_state!=1,"R03: let go, they stop where they are (%.1f°), lamp not green"%jig.beams_deg)
	await step_off()
	var part_way: float=jig.beams_deg
	var saved: Dictionary=jig.capture()
	expect(jig.validate(saved).is_empty() and float(saved.beams_deg)==part_way,"the part-way angle is a valid save")
	await supply(jig,{"beams_deg":0.0})
	jig.apply(saved)
	expect(jig.beams_deg==part_way and jig.beams.transform.is_equal_approx(jig.tip_transform(part_way)) and jig.capture()==saved,"it reloads at %.1f° with the beams drawn there"%part_way)

	# 1. Between its stops.
	# The wheel rides the beams; the clamps and the roll still point at the foot rig, where the foot waits.
	expect(said.call(jig,"carriage-")=="Lower the clamp beams first." and jig.kit_error("carriage",0)=="Lower the clamp beams first.","part way, the toe carriage wheel waits for the beams: "+said.call(jig,"carriage-"))
	for action in ["roll+","toe","clamps"]:
		expect(said.call(jig,action)=="The foot is on the sole support. Use the foot rig.","part way over the waiting foot, "+action+" points at the foot rig: "+said.call(jig,action))
	for id in ["toe","clamps"]:
		expect(jig.kit_error(id,0)==jig.action_error("kit:"+id) and jig.kit_error(id,0)=="The foot is on the sole support. Use the foot rig.","part way, the "+id+" handle says the same: "+jig.kit_error(id,0))
	expect(said.call(jig,"prop+")!="Lower the clamp beams first.","the core prop stands on its own")
	expect(game.equipment.placement_error("foot",armour)=="Raise the clamp beams first.","part way, the armour still waits")

	# 2. The drawn pieces through the tip.
	swept(true)

	# Up: the last stretch by hand.
	await supply(jig,{"beams_deg":87.0})
	if await take(jig,"beams","R03 clamp beams, last stretch","Move"):
		await throw(jig,"beams",1.0,40)
		expect(jig.beams_stop()=="up" and jig.kit.grab.get("spent",false),"R03: at UP they stop and the lever kicks back")
		await let_go();await frames(4)
		expect(not jig.moving and jig.kit.parts.beams.lamp_state==1,"R03: the lamp is green at UP")
	await step_off()
	tracked=game.manual_progress.tracked()
	page=game.runtime.definition("foot").manual[int(tracked.get("page",0))] if tracked.get("owner","")=="foot" else {}
	expect(page.get("step","")=="A01","R03 done, the manual moves on to the heel cover: "+str(page.get("title",tracked)))
	expect(said.call(jig,"beams+")=="Lower the clamp beams instead.","up, the lever's other way says so: "+said.call(jig,"beams+"))
	expect(said.call(jig,"beams-")=="Take the foot to the leg rig first.","the beams stay up over the waiting foot: "+said.call(jig,"beams-"))
	expect(game.equipment.placement_error("foot",armour).is_empty() and carrier.receiving_error("foot").is_empty(),"up, the armour and the crane at the foot rig are free")
	expect(said.call(jig,"carriage-")=="Lower the clamp beams first.","up, the toe carriage wheel waits: "+said.call(jig,"carriage-"))

	# Armour on, then the foot rises past the raised beams.
	var error: String=stages._foot_fill("foot",["A"])
	expect(error.is_empty() and game.model.milestone("foot","complete"),"supplied armour with the beams up: "+error)
	await frames(2)
	risen()
	expect(said.call(carrier,"lift+").is_empty(),"up, the foot rig may lift the armoured foot")
	error=stages.jog(carrier,"lift+")
	expect(error.is_empty() and carrier.axis_stop("lift")!="handover","the armoured foot lifts to TRAVEL past the beams: "+error)

	# 5. The crane's routes against the beams.
	routes()

	# The foot away at the leg rig, the beams come down: the right leg's last row.
	await supply(carrier,{"path":1.0})
	expect(said.call(jig,"beams-")=="Take the foot to the leg rig first.","at TRAVEL over the cradle the foot still holds the beams up: "+said.call(jig,"beams-"))
	await supply(carrier,{"path":1.5})
	expect(said.call(jig,"beams-")=="Take the foot to the leg rig first.","part way along the drive the foot is still in the beams' arc: "+said.call(jig,"beams-"))
	await supply(carrier,{"path":2.0})
	expect(said.call(jig,"beams-").is_empty() and said.call(carrier,"drive-").is_empty(),"the foot at the leg rig, the beams may come down, and up, it may come back: "+said.call(jig,"beams-")+said.call(carrier,"drive-"))
	expect(game.equipment.placement_error("foot",armour).is_empty(),"at the leg rig the foot's armour no longer asks for the beams")
	var manual: Array=game.runtime.definition("right_leg").manual
	var clamp: Array=manual.filter(func(p):return p.title=="Clamp the foot")
	expect(clamp.size()==1 and clamp[0].objectives[-1].get("command","")=="beams:down" and clamp[0].objectives[-1].get("machine","")=="foot_jig" and str(clamp[0].goal).ends_with("Then lower the clamp beams."),
		"the right leg's Clamp the foot page ends by lowering the clamp beams")
	expect(not game.runtime.definition("left_leg").manual.any(func(p):return p.get("objectives",[]).any(func(o):return str(o.get("command","")).begins_with("beams"))),"the left leg's pages leave the beams up")
	cue=jig.manual_control_entries({"command":"beams:down"})
	expect(cue.size()==1 and cue[0].get("kit_id","")=="beams" and Objectives().proves(game,{"machine":"foot_jig","state":{"beams":"up"}}),"the lowering row cues the same lever")
	# A player under the raised beams holds them.
	var under:=Vector3(float(jig.axis.x)-float(jig.spec.beams.x),.05,4.4)
	driver.stage_pose("standing where the west beam comes down",under)
	await frames(6)
	stood=game.player.global_position
	held=stages.jog(jig,"beams-",400)
	expect(held.ends_with("Step out of the travel area.") and jig.beams_deg>5.0 and jig.beams_deg<90.0 and game.player.global_position.distance_to(stood)<.01,
		"a player under the beams holds them short (%.1f°) with one reason and is not pushed: %s"%[jig.beams_deg,held])
	# The foot gone, everything on the cradle asks for the beams.
	for action in ["roll+","carriage-","toe","clamps"]:
		expect(said.call(jig,action)=="Lower the clamp beams first.","part way, the foot gone, "+action+" waits for the beams: "+said.call(jig,action))
	for id in ["carriage","toe","clamps"]:
		expect(jig.kit_error(id,0)=="Lower the clamp beams first.","part way, the foot gone, the "+id+" handle says so: "+jig.kit_error(id,0))
	await step_off()
	error=stages.jog(jig,"beams+")
	expect(error.is_empty(),"stepped away, the beams move again: "+error)
	if await take(jig,"beams","right leg: lower the clamp beams","Move"):
		await throw(jig,"beams",-1.0,40)
		expect(jig.beams_deg<89.0 and jig.moving,"knob down, the beams come down (%.1f°)"%jig.beams_deg)
		await let_go();await frames(24)
		expect(not jig.moving,"let go, they stop")
	await step_off()
	await supply(jig,{"beams_deg":3.0})
	if await take(jig,"beams","right leg: lower the clamp beams, last stretch","Move"):
		await throw(jig,"beams",-1.0,40)
		expect(jig.beams_stop()=="down" and jig.kit.grab.get("spent",false),"at DOWN they stop and the lever kicks back")
		await let_go();await frames(4)
	await step_off()
	expect(Objectives().proves(game,{"machine":"foot_jig","state":{"beams":"down"}}) and jig.kit.parts.beams.lamp_state==1,"the lowering row is done, lamp green")
	# Down, a pallet or a foot stays away: no coming home, no lift at dispatch.
	expect(said.call(carrier,"drive-")=="Raise the clamp beams first.","beams down, the foot rig will not bring the foot home: "+said.call(carrier,"drive-"))
	await supply(carrier,{"path":0.0})
	expect(said.call(carrier,"lift+")=="Raise the clamp beams first." and carrier.receiving_error("foot")=="Raise the clamp beams first.","beams down, the foot rig will not lift a foot between them, nor the crane take it: "+said.call(carrier,"lift+"))
	await supply(carrier,{"path":2.0})
	swept(false)
	# A whole stroke is 8 s of holding, either way.
	await step_off()
	for stroke in [["beams+","up"],["beams-","down"]]:
		var ticks:=0
		jig.set_jog(stroke[0])
		while jig.beams_stop()!=stroke[1] and ticks<200:
			jig.physics(.1);ticks+=1
		jig.set_jog("")
		expect(ticks>=79 and ticks<=81 and jig.blocked_reason.is_empty(),"the empty beams go %s in 8 s of holding: %.1f s %s"%[stroke[1],ticks*.1,jig.blocked_reason])
	for family in tightest:print("CLAMP_BEAMS_GAP %s: %.1f mm (%s / %s) %s"%[family,tightest[family].gap*1000,tightest[family].a,tightest[family].b,tightest[family].at])
	await fresh_foot()
	print("CLAMP_BEAMS %d ms"%(Time.get_ticks_msec()-t0))
	finish("CLAMP_BEAMS")

## A foot not yet started is on the cradle too: with the toe carriage stowed
## the beams once went up, nothing could be fitted and nothing let them down.
func fresh_foot() -> void:
	game.free();await frames(2)
	if not await begin("foot"):return
	jig=game.equipment.get_equipment("foot_jig")
	var said: Callable=func(action: String) -> String:return game.equipment.control_error(jig,action)
	var first: String=stages._step_slots("foot",["F01"])[0]
	expect(jig.foot_on_jig() and game.model.assemblies.foot.slots.values().all(func(uid):return str(uid).is_empty()) and jig.beams_stop()=="down","foot: the unstarted foot is on the cradle, beams down")
	var error: String=stages.jog(jig,"carriage+")
	expect(error.is_empty() and jig.carriage_stop()=="stow","the empty toe carriage stows: "+error)
	expect(said.call("beams+")=="Fit all six sole pads first.","the beams stay down under an unstarted foot: "+said.call("beams+"))
	await refused(jig,"kit:beams","Fit all six sole pads first.","fresh foot: clamp beams lever",true)
	expect(jig.beams_deg==0.0 and game.equipment.placement_error("foot",first).is_empty() and said.call("carriage-").is_empty(),"the lever thrown, the beams stay down and the build goes on: "+game.equipment.placement_error("foot",first)+said.call("carriage-"))

func Objectives() -> GDScript:return preload("res://scripts/manual_objectives.gd")

# Drawn pieces ---------------------------------------------------------------
func _tips(node: Node) -> bool:return node==jig.beams or jig.beams.is_ancestor_of(node)
func _joint(a: Dictionary, b: Dictionary) -> bool:
	for pair in JOINTS:
		if (str(a.id).begins_with(pair[0]) and str(b.id).begins_with(pair[1])) or (str(b.id).begins_with(pair[0]) and str(a.id).begins_with(pair[1])):return true
	return false
func _family(id: String) -> String:
	if id.begins_with("table_"):return "kit table"
	if id.begins_with("pit_") or id.begins_with("prop_"):return "pit and core prop"
	return "roll head and yoke"

## The slewing ring's piece is one box round its ring and the drive on top:
## measured as the ring's disc and the drive's box (the cradle's solids).
func _cradle_pieces() -> Array:
	var out: Array=Gaps.pieces([jig]).filter(func(p):return p.id!="ring_stator")
	var head: Dictionary=jig.spec.head;var ring: Dictionary=jig.spec.ring
	var face: float=float(head.center[2])+float(head.size[2])/2
	out.append(Gaps.bar("ring_stator",Transform3D(Basis(Vector3.RIGHT,Vector3.BACK,Vector3.DOWN),Vector3(jig.axis.x,jig.axis.y,face+float(ring.depth)/2)),Vector3(2*float(ring.radius),float(ring.depth),2*float(ring.radius)),jig))
	var d: Array=ring.drive
	out.append(Gaps.box("ring_drive",Transform3D(Basis.IDENTITY,Vector3(jig.axis.x,(float(d[1])+float(d[2]))/2,face+(float(d[3])+float(d[4]))/2)),Vector3(2*float(d[0]),float(d[2])-float(d[1]),float(d[4])-float(d[3])),jig))
	return out

## The standing pieces by family, and the foot's own shapes.
func _standing() -> Dictionary:
	var out: Dictionary={}
	for piece in _cradle_pieces():
		if _tips(piece.node):continue
		var family: String=_family(piece.id)
		if not out.has(family):out[family]=[]
		out[family].append(piece)
	out["foot rig"]=Gaps.pieces([carrier])
	# Pallet #1 is the leg rig's boxes, drawn as their solids.
	out["sole pallet"]=[]
	for body in rail.layout.cradle.get_children():
		if body is StaticBody3D and str(body.name).begins_with("Pallet"):out["sole pallet"].append_array(Gaps.shapes(body,str(body.name).trim_suffix("Collision")))
	out["foot"]=Gaps.shapes(game.runtime.node("foot"),"foot")
	return out

## The hand controls that ride the beams (toe clamp handle, rear clamps
## handle, toe carriage wheel): each drawn mesh as its box.
func _handles() -> Array:
	var out: Array=[]
	for id in jig.kit.parts:
		var root: Node3D=jig.kit.parts[id].root
		if not _tips(root):continue
		for mesh in root.find_children("*","MeshInstance3D",true,false):
			if mesh.mesh==null or not mesh.is_visible_in_tree():continue
			var bounds: AABB=mesh.mesh.get_aabb()
			out.append(Gaps.box("handle_"+str(id),mesh.global_transform*Transform3D(Basis.IDENTITY,bounds.get_center()),bounds.size,mesh))
	return out

func _note(family: String, found: Dictionary, at: String) -> void:
	if found.gap==INF:return
	if not tightest.has(family) or found.gap<tightest[family].gap:tightest[family]=found.merged({"at":at})

## Tips the beams through their travel in 5 degree steps (supplied poses) and
## measures every tipping piece against what stands, and each ram against the
## frame it rides. `loaded`: sole pallet #1 and the bare foot wait at HANDOVER.
func swept(loaded: bool) -> void:
	var rest: Dictionary=jig.capture()
	var standing: Dictionary=_standing()
	if not loaded:standing.erase("foot")
	var label: String="bare foot at HANDOVER" if loaded else "no foot"
	var worst: Dictionary={"gap":INF};var foot: Dictionary={"gap":INF}
	for step in 19:
		var degrees: float=step*5.0
		jig.beams_deg=degrees;jig._pose()
		var tipping: Array=Gaps.pieces([jig.beams])
		tipping.append_array(_handles())
		var rams: Array=tipping.filter(func(p):return str(p.id).begins_with("ram_barrel_") or str(p.id).begins_with("ram_rod_"))
		var frame: Array=tipping.filter(func(p):return not (str(p.id).begins_with("ram_barrel_") or str(p.id).begins_with("ram_rod_")))
		for family in standing:
			var found: Dictionary=Gaps.nearest(tipping,standing[family],.3,_joint)
			_note(family+", "+label,found,"%d°"%degrees)
			if family=="foot":
				if found.gap<foot.gap:foot=found.merged({"at":"%d°"%degrees})
			elif found.gap<worst.gap:worst=found.merged({"at":"%d° %s"%[degrees,family]})
		var ridden: Dictionary=Gaps.nearest(rams,frame,.08,_joint)
		_note("rams on the frame they ride",ridden,"%d°"%degrees)
		if ridden.gap<worst.gap:worst=ridden.merged({"at":"%d° frame"%degrees})
		# Each ram runs from its tail pin to the horn's.
		for ram in jig.rams:
			var eye: Vector3=(ram.rod as Node3D).global_position
			var pin: Vector3=jig.roll_pivot.global_transform*(ram.horn as Vector3)
			if eye.distance_to(pin)>.002:worst={"gap":-1.0,"a":"ram rod eye","b":"horn pin","at":"%d°: %.1f mm apart"%[degrees,eye.distance_to(pin)*1000]}
	jig.apply(rest)
	expect(worst.gap>=MIN_GAP,"%s: tipped through 0-90°, no drawn piece comes within %d mm of another but at its joints (tightest %.1f mm, %s / %s at %s)"%[label,int(MIN_GAP*1000),worst.gap*1000,worst.get("a",""),worst.get("b",""),worst.get("at","")])
	if loaded:expect(foot.gap>=FOOT_GAP,"the tipping pieces pass the bare foot no nearer than its 3 mm fit between the beams (tightest %.1f mm, %s at %s)"%[foot.gap*1000,foot.get("a",""),foot.get("at","")])
	var stroke: Array=[]
	for degrees in [0.0,90.0]:
		jig.beams_deg=degrees;jig._pose()
		stroke.append(absf((jig.rams[0].rod as Node3D).position.z))
	jig.apply(rest)
	var scale: float=preload("res://scripts/foot_cradle_look.gd").RAM_SCALE.z
	expect(stroke[0]>=.66*scale-.001 and stroke[1]<=.91*scale+.001 and stroke[1]>stroke[0]+.2,"the rams stay inside the cylinder's stroke: %.3f m down, %.3f m up (%.3f to %.3f)"%[stroke[0],stroke[1],.66*scale,.91*scale])

## The armoured foot on pallet #1 rises from HANDOVER to TRAVEL past the
## raised beams (supplied poses of the foot rig).
func risen() -> void:
	var rest: Dictionary=carrier.capture()
	var tipping: Array=Gaps.pieces([jig.beams])
	var worst: Dictionary={"gap":INF}
	for step in 6:
		carrier.path=step/5.0;carrier._pose()
		for family in ["foot","foot rig","sole pallet"]:
			var found: Dictionary=Gaps.nearest(tipping,_standing()[family],.4)
			_note(family+", armoured foot rising past the raised beams",found,"lift %d%%"%(step*20))
			if found.gap<worst.gap:worst=found.merged({"at":"lift %d%% %s"%[step*20,family]})
	carrier.apply(rest);carrier._pose()
	expect(worst.gap>=.05,"the armoured foot, its pallet and the foot rig rise past the raised beams with 50 mm to spare (tightest %.0f mm, %s / %s at %s)"%[worst.gap*1000,worst.get("a",""),worst.get("b",""),worst.get("at","")])

## The cradle rolled 0-90 degrees with the beams down: what the tip-up added
## (hinge tube, horns, stops, lugs, rams, lines) against the floor and
## everything that does not roll.
func rolled() -> void:
	var rest: Dictionary=jig.capture()
	var fixed: Array=_cradle_pieces().filter(func(p):return p.node!=jig.roll_pivot and not jig.roll_pivot.is_ancestor_of(p.node))
	fixed.append_array(Gaps.pieces([carrier]))
	var worst: Dictionary={"gap":INF};var floor_gap:=INF;var lowest: String=""
	for step in 10:
		jig.roll_deg=step*10.0;jig._pose()
		var added: Array=Gaps.pieces([jig.roll_pivot]).filter(func(p):return NEW_PIECES.any(func(prefix):return str(p.id).begins_with(prefix)))
		var found: Dictionary=Gaps.nearest(added,fixed,.08,_joint)
		if found.gap<worst.gap:worst=found.merged({"at":"%d°"%(step*10)})
		for piece in added:
			if piece.aabb.position.y<floor_gap:floor_gap=piece.aabb.position.y;lowest="%s at %d°"%[piece.id,step*10]
	jig.apply(rest)
	_note("rolled, the added pieces and the fixed frame",worst,worst.get("at",""))
	tightest["rolled, the added pieces over the floor"]={"gap":floor_gap,"a":lowest,"b":"floor","at":""}
	expect(worst.gap>=MIN_GAP and floor_gap>=.03,"rolled through 0-90°, the hinge tube, horns, stops and rams clear the fixed frame (%.1f mm, %s / %s at %s) and the floor (%.0f mm, %s)"%[worst.gap*1000,worst.get("a",""),worst.get("b",""),worst.get("at",""),floor_gap*1000,lowest])

# Crane ------------------------------------------------------------------------
## Every crane route's load, as its own collision shapes placed along the
## route, against the clamp beams' solids.
func routes() -> void:
	var crane=game.equipment.get_equipment("service_crane")
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var beams: Array=jig.solids.filter(func(body):return _tips(body))
	var rids: Dictionary={}
	for body in beams:rids[body.get_rid()]=body
	var rest: Dictionary=jig.capture()
	var hits: Dictionary={"down":[],"up":[]}
	var struck: Node=null
	for state in ["up","down"]:
		jig.beams_deg=90.0 if state=="up" else 0.0;jig._pose()
		for body in beams:
			body.force_update_transform()
			PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
		for task in crane.tasks.keys():
			var contract: Dictionary=game.leg_layout.crane_contract(task)
			var load_uid: String=str(contract.spec.get("load_uid",""))
			if not game.model.assemblies.has(load_uid) or load_uid in ["foot","sole_pallet"]:continue
			var node: Node3D=game.runtime.node(load_uid)
			var solids: Array[Dictionary]=[]
			preload("res://scripts/motion_sweep.gd").collect_shapes(node,node.global_transform.affine_inverse(),solids)
			var route: Array=contract.route
			var hit:=false
			for leg in range(route.size()-1):
				for t in [0.0,.25,.5,.75,1.0]:
					var pose: Transform3D=route[leg].interpolate_with(route[leg+1],t)
					for entry in solids:
						var q:=PhysicsShapeQueryParameters3D.new()
						q.shape=entry.shape;q.transform=pose*entry.transform;q.collision_mask=PhysicsLayers.ALL;q.margin=.001
						for found in space.intersect_shape(q,32):
							if rids.has(found.rid):hit=true;struck=rids[found.rid]
			if hit:hits[state].append(task)
	jig.apply(rest)
	for body in beams:
		body.force_update_transform()
		PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	print("CLAMP_BEAMS_ROUTES up: ",hits.up," down: ",hits.down)
	# Down, only the right foot's landing between the beams meets them: the
	# foot rig refuses that trip until they are up (checked above). Up, only
	# the right arm's trip to the arm rig does: it comes after both feet, when
	# the manual has lowered them, and the crane holds otherwise.
	expect(hits.down==["right_foot"],"beams down, only the right foot's landing between them meets them: "+str(hits.down))
	expect(hits.up==["right_arm_store"],"beams up, only the right arm's trip meets them: "+str(hits.up))
	# That trip names the cradle as a crossing and will not start over raised
	# beams: collecting the arm and both of its runs say so.
	var crossing: Array=crane.tasks.keys().filter(func(task):return str(crane.tasks[task].get("crossing_equipment",""))=="foot_jig")
	expect(crossing==hits.up,"the trips that name the cradle as a crossing are the ones that meet its raised beams: "+str(crossing))
	var crane_rest: Dictionary=crane.capture()
	expect(crane.request("task:right_arm_store").is_empty() and crane.task=="right_arm_store","supplied: the crane's route is the right arm's")
	for state in [[90.0,"Lower the clamp beams first."],[40.0,"Lower the clamp beams first."],[0.0,""]]:
		jig.beams_deg=state[0]
		var answers: Array=[crane._ready_error("right_arm_store"),crane.action_error("go:source"),crane.action_error("go:receiver")]
		if state[1].is_empty():expect(not answers.has("Lower the clamp beams first."),"beams down, the right arm's trip does not ask for them: "+str(answers))
		else:expect(answers.all(func(answer):return answer==state[1]),"beams at %d°, the right arm's trip will not start: %s"%[state[0],str(answers)])
	jig.beams_deg=float(rest.beams_deg)
	crane.apply(crane_rest)
	if struck!=null:
		var hold: Dictionary=Motion.describe(crane,{"collider":struck})
		expect(hold.get("error","")=="The crane hits the clamp beam. Send it back.","the crane's hold names the clamp beam: "+str(hold.get("error","")))
		crane.motion_obstruction={}
