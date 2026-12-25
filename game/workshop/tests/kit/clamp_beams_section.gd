extends "res://tests/kit/rig_input_section.gd"
## Shared by the clamp beams tests (clamp_beams_test, clamp_beams_return_test):
## the Rear clamps handle taken from any spot, the beams' swing watched frame
## by frame, saves written on the way and reloaded at the end, and the drawn
## pieces measured through the tip.
const Gaps = preload("res://tests/kit/piece_clearance.gd")
const Motion = preload("res://scripts/equipment_motion.gd")
const Save = preload("res://scripts/workshop_save.gd")
const Names = preload("res://scripts/player_names.gd")
const MIN_GAP := .004
## The bare foot stands 3 mm inside each beam's inner face, as it does while
## the jaws hold it: tipping slides that face past it, no nearer.
const FOOT_GAP := .0029
## Pieces that meet by design, as id prefixes (tipping or strut first).
const JOINTS := [["handle_","toe_"],["handle_","clamp_"],["handle_","carriage_"],["handle_","beam_"],["handle_","handle_"],["handle_","rear_"],["handle_","screw_"],["handle_","lead_"],
	["hinge_lug_","hinge_tube"],["ram_swivel_","hinge_tube"],["strut_rod_eye_","horn_"],["beam_","tail_pad_"],
	["strut_eye_","ram_base_"],["strut_body_","ram_base_"],["strut_body_","ram_swivel_"],["strut_body_","ram_hose_"],["strut_seat_","ram_swivel_"],["strut_seat_","ram_hose_"]]
## What the tip-up added to the frame that rolls.
const ADDED := ["hinge_tube","horn_","yoke_wing_","tail_stop_","tail_pad_","hinge_lug_","ram_","strut_","beams_union","beams_line"]
## What the cradle saves: the beams' place is worked out from it and the feet.
const SAVED := ["version","rear_clamps_closed","toe_clamp_closed","roll_deg","prop_y","carriage"]
var jig: Node
var tightest: Dictionary = {}
var kept: Array = []

func said(machine: Node, action: String) -> String:return game.equipment.control_error(machine,action)
func toast() -> String:return str(game.hud.toast_label.text) if game.hud.toast_panel.visible else ""
func lamp() -> int:return int(jig.kit.parts.clamps.lamp_state)

## The top of a clamp beam where it lies down (`side` -1 west), `z` along it,
## and the floor straight under it.
func on_beam(side: float, z: float) -> Vector3:
	return Vector3(float(jig.axis.x)+side*float(jig.spec.beams.x),float(jig.axis.y)+float(jig.spec.beams.y)+float(jig.spec.beams.size[1])/2+.02,z)
func under_beam(side: float, z: float) -> Vector3:return Vector3(on_beam(side,z).x,.05,z)

## Stood at `feet`, aims at handle `id` and takes it with E: its prompt must
## offer Hold E with `verb`.
func take_from(feet: Vector3, id: String, label: String, verb: String) -> bool:
	driver.stage_pose(label,feet)
	await frames(6)
	driver.look(control(jig,"kit:"+id).point)
	var p: Dictionary=prompt()
	var offered: bool=game.target.get("controller")==jig and game.target.get("action","")=="kit:"+id and p.key=="Hold E" and p.detail.is_empty() and p.verb==verb
	expect(offered,label+": the handle is aimed and offers Hold E "+verb+", got "+str(game.target.get("action",""))+" "+_said(p))
	if not offered:return false
	driver.key(KEY_E);await frames(1)
	var held: bool=game.desktop_input.held_control().get("kit_id","")==id
	expect(held,label+": E takes the handle")
	return held

## The handle's prompt from `feet`: [detail, key].
func prompt_from(feet: Vector3, id: String, label: String) -> Array:
	driver.stage_pose(label,feet)
	await frames(6)
	driver.look(control(jig,"kit:"+id).point)
	var p: Dictionary=prompt()
	return [p.detail if game.target.get("action","")=="kit:"+id else "not aimed: "+str(game.target.get("action","")),p.key]

## Real frames until the beams stand at `to` ("up" or "down") or are held,
## at most `limit`: {beat (s before they first move), swing (s moving),
## peak (degrees a second), first, last (degrees in their first and last
## 0.2 s), half (their angle at half time), held, at}.
func watch(to: String, limit: int = 600) -> Dictionary:
	var trace: Array=[float(jig.beams_deg)]
	for frame in limit:
		await frames(1)
		trace.append(float(jig.beams_deg))
		# (A hold just cleared takes a tick or two to go.)
		if jig.beams_stop()==to or (frame>3 and not jig.beams_held.is_empty()):break
	var first:=-1;var peak:=0.0
	for k in range(1,trace.size()):
		if first<0 and trace[k]!=trace[k-1]:first=k
		peak=maxf(peak,absf(trace[k]-trace[k-1])*60.0)
	var moved: int=trace.size()-first if first>=0 else 0
	return {"beat":(first-1)/60.0 if first>=0 else -1.0,"swing":moved/60.0,"peak":peak,
		"first":absf(trace[first+11]-trace[first-1]) if moved>24 else -1.0,"last":absf(trace[-1]-trace[-13]) if moved>24 else -1.0,
		"half":trace[first-1+moved/2] if moved>0 else -1.0,"held":str(jig.beams_held),"at":float(jig.beams_deg)}

## Supplied: the beams at `degrees` as a swing left them there (not kept by
## any save: the cradle works out where they belong and goes on from here).
func beams_at(degrees: float) -> void:
	# How far through the eased swing that angle is.
	var low:=0.0;var high:=1.0
	for step in 30:
		var mid:=(low+high)/2
		if 90.0*smoothstep(0.0,1.0,mid)<degrees:low=mid
		else:high=mid
	jig.beams_deg=degrees;jig.beams_run=degrees/90.0 if degrees in [0.0,90.0] else (low+high)/2
	jig.beams_wait=0.0;jig.beams_gain=1.0;jig.beams_held=""
	jig._sync_moving();jig._pose()

## A hold just cleared: on real frames the beams move on toward `to` within
## `ticks` (0.75 s), held by nothing; the rest of the swing is then supplied.
func goes_on(to: String, ticks: int = 45) -> bool:
	var from: float=jig.beams_deg
	var seen: Dictionary=await watch(to,ticks)
	var moved: bool=seen.held.is_empty() and jig.blocked_reason.is_empty() and (jig.beams_deg>from+.5 if to=="up" else jig.beams_deg<from-.5)
	beams_at(90.0 if to=="up" else 0.0)
	await frames(2)
	return moved and jig.beams_stop()==to and not jig.moving

## A loose part of `kind` lying at `at` (supplied).
func loose_part(kind: String, at: Vector3, size: Vector3) -> WorkshopPart:
	var part:=WorkshopPart.new();part.kind=kind;part.freeze=true;part.collision_layer=Motion.PARTS
	var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=size
	part.add_child(shape);game.add_child(part);part.global_position=at
	return part

# Saves -----------------------------------------------------------------------
## Writes the workshop as Save does, to its own file. `expects`: the cradle
## after a reload: beams, rear_clamps_closed, `moved` true when the
## player's saved spot is then inside the cradle (they are put at the spawn),
## or `either` true when it only touches the foot.
func keep(label: String, expects: Dictionary) -> void:
	var path: String="user://clamp-beams-%d-%d.json"%[OS.get_process_id(),kept.size()]
	var error: String=Save.new(game,path).write(game.save.snapshot())
	expect(error.is_empty(),"saved, "+label+": "+error)
	kept.append({"label":label,"path":path,"expects":expects,"player":game.player.global_position})

## Frees the workshop and loads each kept save in turn: it restores, the beams
## stand at rest where they belong, nothing moves or says anything, and the
## player stands free.
func reload_kept() -> void:
	game.free();await frames(2)
	for entry in kept:
		var loaded: Node=instantiate_workshop(self,{"save_path":entry.path})
		await _until_started(loaded);await frames(8)
		loaded.set_paused(false)
		var cradle: Node=loaded.equipment.get_equipment("foot_jig")
		var e: Dictionary=entry.expects
		var first: String=cradle.beams_stop()
		await frames(30)
		var beam: Node3D=cradle.solids.filter(func(body):return body.name=="ClampBeamCollision")[0]
		var drawn: bool=cradle.beams.transform.is_equal_approx(cradle.tip_transform(90.0 if e.beams=="up" else 0.0)) and (beam.global_position.y>2.0)==(e.beams=="up")
		expect(loaded.restored_save and first==e.beams and cradle.beams_stop()==e.beams and drawn and not cradle.moving and cradle.beams_held.is_empty() and cradle.blocked_reason.is_empty()
			and cradle.rear_clamps_closed==e.get("rear_clamps_closed",false) and cradle.capture().keys()==SAVED,
			"reloaded, %s: the beams stand %s at rest, drawn and solid there (restored %s, first %s, now %s, moving %s, held '%s')"%[entry.label,e.beams,loaded.restored_save,first,cradle.beams_stop(),cradle.moving,cradle.beams_held])
		var at: Vector3=loaded.player.global_position
		var kept_place: bool=Vector2(at.x,at.z).distance_to(Vector2(entry.player.x,entry.player.z))<.3
		var at_spawn: bool=Vector2(at.x,at.z).distance_to(Vector2(loaded.SPAWN[0],loaded.SPAWN[2]))<.3
		expect(not loaded.save._player_blocked() and at.y>-.2 and (kept_place or at_spawn if e.get("either",false) else kept_place!=bool(e.get("moved",false))),
			"reloaded, %s: the player stands free %s (%.2f, %.2f, %.2f)"%[entry.label,"at the spawn" if e.get("moved",false) else "there or at the spawn" if e.get("either",false) else "where they saved",at.x,at.y,at.z])
		Save.delete(entry.path)
		loaded.free();await frames(2)
	kept.clear()

# Drawn pieces ---------------------------------------------------------------
func _tips(node: Node) -> bool:return node==jig.beams or jig.beams.is_ancestor_of(node)
func _strut(piece: Dictionary) -> bool:return str(piece.id).begins_with("strut_")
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

## The standing pieces by family, and the shapes of the foot `foot`.
func _standing(foot: String = "foot") -> Dictionary:
	var out: Dictionary={}
	for piece in _cradle_pieces():
		if _tips(piece.node):continue
		var family: String=_family(piece.id)
		if not out.has(family):out[family]=[]
		out[family].append(piece)
	out["foot rig"]=Gaps.pieces([carrier])
	# The sole pallets are the leg rig's boxes, drawn as their solids.
	out["sole pallet"]=[]
	for body in rail.layout.cradle.get_children():
		if body is StaticBody3D and str(body.name).begins_with("Pallet"):out["sole pallet"].append_array(Gaps.shapes(body,str(body.name).trim_suffix("Collision")))
	out["foot"]=Gaps.shapes(game.runtime.node(foot),foot)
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

func print_gaps(tag: String) -> void:
	for family in tightest:print("%s_GAP %s: %.1f mm (%s / %s) %s"%[tag,family,tightest[family].gap*1000,tightest[family].a,tightest[family].b,tightest[family].at])

## Tips the beams through their travel in 5 degree steps (supplied poses) and
## measures every tipping piece against what stands, and each spring strut
## against the frame it rides. `loaded`: sole pallet #1 and the bare foot wait
## at HANDOVER.
func swept(loaded: bool) -> void:
	var rest: Dictionary=jig.capture()
	var standing: Dictionary=_standing()
	if not loaded:standing.erase("foot")
	var label: String="bare foot at HANDOVER" if loaded else "no foot"
	var worst: Dictionary={"gap":INF};var foot: Dictionary={"gap":INF}
	var reach: Array=[]
	for step in 19:
		var degrees: float=step*5.0
		jig.beams_deg=degrees;jig._pose()
		var tipping: Array=Gaps.pieces([jig.beams])
		tipping.append_array(_handles())
		var struts: Array=tipping.filter(_strut)
		var frame: Array=tipping.filter(func(p):return not _strut(p))
		for family in standing:
			var found: Dictionary=Gaps.nearest(tipping,standing[family],.3,_joint)
			_note(family+", "+label,found,"%d°"%degrees)
			if family=="foot":
				if found.gap<foot.gap:foot=found.merged({"at":"%d°"%degrees})
			elif found.gap<worst.gap:worst=found.merged({"at":"%d° %s"%[degrees,family]})
		var ridden: Dictionary=Gaps.nearest(struts,frame,.08,_joint)
		_note("spring struts on the frame they ride",ridden,"%d°"%degrees)
		if ridden.gap<worst.gap:worst=ridden.merged({"at":"%d° frame"%degrees})
		# Each strut runs from its tail pin to the horn's.
		for strut in jig.struts:
			var eye: Vector3=(strut.rod as Node3D).global_position
			var pin: Vector3=jig.roll_pivot.global_transform*(strut.horn as Vector3)
			if eye.distance_to(pin)>.002:worst={"gap":-1.0,"a":"strut rod eye","b":"horn pin","at":"%d°: %.1f mm apart"%[degrees,eye.distance_to(pin)*1000]}
		if step in [0,18]:reach.append(absf((jig.struts[0].rod as Node3D).position.z))
	jig.apply(rest)
	expect(worst.gap>=MIN_GAP,"%s: tipped through 0-90°, no drawn piece comes within %d mm of another but at its joints (tightest %.1f mm, %s / %s at %s)"%[label,int(MIN_GAP*1000),worst.gap*1000,worst.get("a",""),worst.get("b",""),worst.get("at","")])
	if loaded:expect(foot.gap>=FOOT_GAP,"the tipping pieces pass the bare foot no nearer than its 3 mm fit between the beams (tightest %.1f mm, %s at %s)"%[foot.gap*1000,foot.get("a",""),foot.get("at","")])
	# The struts push the beams up: shortest and squeezed with the beams
	# latched down. The rod stays in its body both ways, and the coil never
	# closes solid.
	var look: Dictionary=preload("res://scripts/foot_cradle_look.gd").STRUT
	var coil: Array=reach.map(func(length):return length-float(jig.struts[0].seat))
	expect(reach[1]>reach[0]+.2 and float(look.body)+float(look.rod)-reach[1]>=.05 and reach[0]-float(look.rod)>=.02 and coil[0]>=(float(look.turns)+2)*float(look.wire),
		"the spring struts are squeezed with the beams down (%.3f m, coil %.3f m) and let out with them up (%.3f m, coil %.3f m), the rod still %.0f mm in its body"%[reach[0],coil[0],reach[1],coil[1],(float(look.body)+float(look.rod)-reach[1])*1000])

## The armoured foot `foot` on its pallet rises from HANDOVER to TRAVEL past
## the raised beams (supplied poses of the foot rig).
func risen(foot: String = "foot") -> void:
	var rest: Dictionary=carrier.capture()
	var tipping: Array=Gaps.pieces([jig.beams])
	var worst: Dictionary={"gap":INF}
	for step in 6:
		carrier.path=step/5.0;carrier._pose()
		for family in ["foot","foot rig","sole pallet"]:
			var found: Dictionary=Gaps.nearest(tipping,_standing(foot)[family],.4)
			_note("%s, the armoured %s rising past the raised beams"%[family,foot.replace("_"," ")],found,"lift %d%%"%(step*20))
			if found.gap<worst.gap:worst=found.merged({"at":"lift %d%% %s"%[step*20,family]})
	carrier.apply(rest);carrier._pose()
	expect(worst.gap>=.05,"the armoured %s, its pallet and the foot rig rise past the raised beams with 50 mm to spare (tightest %.0f mm, %s / %s at %s)"%[foot.replace("_"," "),worst.gap*1000,worst.get("a",""),worst.get("b",""),worst.get("at","")])

## The cradle rolled 0-90 degrees with the beams down: what the tip-up added
## (hinge tube, horns, stops, lugs, spring struts, lines) against the floor
## and everything that does not roll.
func rolled() -> void:
	var rest: Dictionary=jig.capture()
	var fixed: Array=_cradle_pieces().filter(func(p):return p.node!=jig.roll_pivot and not jig.roll_pivot.is_ancestor_of(p.node))
	fixed.append_array(Gaps.pieces([carrier]))
	var worst: Dictionary={"gap":INF};var floor_gap:=INF;var lowest: String=""
	for step in 10:
		jig.roll_deg=step*10.0;jig._pose()
		var added: Array=Gaps.pieces([jig.roll_pivot]).filter(func(p):return ADDED.any(func(prefix):return str(p.id).begins_with(prefix)))
		var found: Dictionary=Gaps.nearest(added,fixed,.08,_joint)
		if found.gap<worst.gap:worst=found.merged({"at":"%d°"%(step*10)})
		for piece in added:
			if piece.aabb.position.y<floor_gap:floor_gap=piece.aabb.position.y;lowest="%s at %d°"%[piece.id,step*10]
	jig.apply(rest)
	_note("rolled, the added pieces and the fixed frame",worst,worst.get("at",""))
	tightest["rolled, the added pieces over the floor"]={"gap":floor_gap,"a":lowest,"b":"floor","at":""}
	expect(worst.gap>=MIN_GAP and floor_gap>=.03,"rolled through 0-90°, the hinge tube, horns, stops and spring struts clear the fixed frame (%.1f mm, %s / %s at %s) and the floor (%.0f mm, %s)"%[worst.gap*1000,worst.get("a",""),worst.get("b",""),worst.get("at",""),floor_gap*1000,lowest])
