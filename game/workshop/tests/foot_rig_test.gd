extends "res://tests/kit/harness.gd"
## The frame-up left foot on the real foot rig, from one boot at the start of
## the ankle stage (the frame and cradle supplied through the rig): interlocks
## refuse with a reason, guarded moves pause for a person and resume, the prop
## seats the ring, the carriage joins the forefoot, bench interludes mount, the
## sole support takes the foot when the rear clamps open, the foot rides onto
## the current leg rig and the empty carrier returns through its pit.
## Then sole pallet #1 between the foot rig and the leg rig's tailstock (foot
## T06, leg holder Revision 3.2; supplied rig states): the pallet is never
## nowhere, its controls run the rig in low under the portal carriage
## and bolt it on at the seat, then carry the pallet home (one lever per
## mechanism, each segment at its own duration). Revision 3.3: the crane lifts empty pallet #1
## by its lift lugs to its rest, and only then may the right foot land, on its
## own pallet #2 (the pallets' places are derived, never saved).
## Supplied progress only; never playtest evidence. Left-leg docking and the
## right leg's start run in robot_workshop_test and `--stage=complete`.
const Stages=preload("res://scripts/build_stages.gd")
func _initialize() -> void:call_deferred("run")

## Holds a jog with physics ticks until it settles, or until it is held by an obstruction.
func hold(machine: Node, action: String, until_blocked: bool) -> void:
	machine.set_jog(action)
	for tick in 300:
		machine.physics(.1)
		if until_blocked and not machine.blocked_reason.is_empty():return
		if machine.jog_settled():break
	machine.set_jog("")

## Requests one action and runs the machine's physics until it stops; returns
## the 0.1 s ticks it ran (-1 when refused or still moving).
func operate(machine: Node, action: String) -> int:
	var error: String=machine.request(action)
	expect(error.is_empty(),machine.equipment_id+" accepts "+action+": "+error)
	var ticks: int=0
	for step in 600:
		if not machine.moving:break
		machine.physics(.1);ticks+=1
	expect(error.is_empty() and not machine.moving,machine.equipment_id+" finishes "+action+": "+str(machine.blocked_reason))
	return ticks if error.is_empty() and not machine.moving else -1

## FA-02 sole parts: the clamp beams clear them and the sole pallet covers them.
const SOLE_PARTS=["FA-300__001","FA-301__001","FA-302__001","FA-302__002","FA-303__001","FA-303__002","FA-304__001","FA-304__002"]

## A foot part's world box through its slot (FA-02 meshes sit in their part frames).
func part_box(game: Node, owner: String, uid: String) -> AABB:
	var definition: Dictionary=game.model.definitions.assemblies[game.model.assemblies[owner].definition]
	for sid in definition.slots:
		if str(definition.slots[sid].get("pose_source",""))==uid:return game.runtime.slot_pose(owner,sid)*game.source[uid].mesh.get_aabb()
	return AABB()

func node_box(node: Node3D) -> AABB:
	return node.global_transform*(node as MeshInstance3D).mesh.get_aabb()

## Distance between two boxes; 0 when they touch or overlap.
func gap(a: AABB, b: AABB) -> float:
	var d:=Vector3.ZERO
	for i in 3:d[i]=maxf(0.0,maxf(a.position[i]-b.end[i],b.position[i]-a.end[i]))
	return d.length()

func nearest(boxes: Array, parts: Array) -> float:
	var least:=INF
	for a in boxes:
		for b in parts:least=minf(least,gap(a,b))
	return least

## One Sutherland-Hodgman pass: the polygon's part on one side of a plane.
func clip(polygon: Array, axis: int, limit: float, below: bool) -> Array:
	var out: Array=[]
	for i in polygon.size():
		var p: Vector3=polygon[i];var q: Vector3=polygon[i-1]
		var p_in: bool=p[axis]<=limit if below else p[axis]>=limit
		var q_in: bool=q[axis]<=limit if below else q[axis]>=limit
		if p_in!=q_in:out.append(q.lerp(p,(limit-q[axis])/(p[axis]-q[axis])))
		if p_in:out.append(p)
	return out

## Installed foot parts whose mesh reaches into one of `boxes` (world): each
## part's triangles in world space, clipped to each box. Every installed piece
## of the foot and its mounted builds counts, hardware included.
func intruding(game: Node, boxes: Array) -> Array:
	var found: Array=[]
	for owner in game.runtime.descendants("foot"):
		var definition: Dictionary=game.model.definitions.assemblies[game.model.assemblies[owner].definition]
		for sid in definition.slots:
			var uid: String=str(game.model.assemblies[owner].slots[sid])
			if uid.is_empty() or game.model.assemblies.has(uid) or definition.slots[sid].has("assembly"):continue
			var source: String=game.source_uid(str(definition.slots[sid].pose_source))
			if not game.source.has(source):continue
			var pose: Transform3D=game.runtime.slot_pose(owner,sid)
			var mesh: Mesh=game.source[source].mesh
			var near: Array=boxes.filter(func(box):return (pose*mesh.get_aabb()).intersects(box))
			if near.is_empty():continue
			var hit:=false
			for surface in mesh.get_surface_count():
				var arrays: Array=mesh.surface_get_arrays(surface)
				var vertices: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
				var indices: PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
				for t in range(0,indices.size(),3):
					var triangle: Array=[pose*vertices[indices[t]],pose*vertices[indices[t+1]],pose*vertices[indices[t+2]]]
					for box in near:
						var polygon: Array=triangle
						for axis in 3:
							if polygon.is_empty():break
							polygon=clip(clip(polygon,axis,box.position[axis],false),axis,box.end[axis],true)
						if not polygon.is_empty():hit=true;break
					if hit:break
				if hit:break
			if hit:found.append(owner+"/"+sid)
	return found

## Every piece a look script drew under `root`, as world boxes by id (the
## looks record one box per piece; a second piece of the same id gets "#2").
func piece_boxes(root: Node) -> Dictionary:
	var found: Dictionary={}
	for node in [root]+root.find_children("*","Node3D",true,false):
		if not node.is_visible_in_tree():continue
		for piece in node.get_meta("platform_kit_pieces",[]):
			var key: String=str(piece.id);var n:=1
			while found.has(key):
				n+=1;key="%s#%d"%[piece.id,n]
			found[key]=(node.global_transform*piece.xf)*AABB(-piece.size/2,piece.size)
	return found

## Every drawn piece that rolls with the Foot cradle's beams, as world boxes by
## id: the look's pieces under the roll frame (foot_cradle_look.gd) and its toe
## jaw meshes. Boxes, so read them with the cradle upright.
func look_boxes(jig: Node) -> Dictionary:
	var found: Dictionary=piece_boxes(jig.roll_pivot)
	for node in jig.roll_pivot.find_children("*Jaw*","MeshInstance3D",true,false):
		if not node.has_meta("platform_kit_mesh"):found[str(node.name)]=node_box(node)
	return found

## The collision boxes of the foot and of what stands on the cradle with it
## (`owners`: top-level assemblies), in world space.
func robot_boxes(game: Node, owners: Array) -> Dictionary:
	var found: Dictionary={}
	for body in game.find_children("*","CollisionObject3D",true,false):
		if not body.has_meta("assembly_id"):continue
		var id: String=str(body.get_meta("assembly_id"))
		if not str(game.model.top_level(id)) in owners:continue
		for child in body.get_children():
			if child is CollisionShape3D and not child.disabled and child.shape!=null:
				found["%s/%s/%d"%[id,body.name,child.get_index()]]=child.global_transform*child.shape.get_debug_mesh().get_aabb()
	return found

## Sole pallet #1 on the sole support: its plate, its four lift lugs and its
## two pins, from the leg rig's pallet records in the carrier's pallet frame
## (the boxes its collision uses and its one drawn mesh is built from).
func pallet_boxes(carrier: Node) -> Dictionary:
	var found: Dictionary={}
	for record in carrier.layout.cradle.pallet_records(carrier.pallet_frame()):found[str(record.id)]=record.pose*AABB(-record.size/2,record.size)
	return found

## How far two boxes reach into each other: the least overlap of the three
## axes, 0 or less when they are apart or only touch.
func sunk(a: AABB, b: AABB) -> float:
	var least:=INF
	for i in 3:least=minf(least,minf(a.end[i],b.end[i])-maxf(a.position[i],b.position[i]))
	return least

## Look pieces sunk more than 1 mm into one of `solids` ({id: box}), deepest first.
func look_into(jig: Node, solids: Dictionary) -> Array:
	var hits: Array=[]
	var pieces: Dictionary=look_boxes(jig)
	for id in pieces:
		for other in solids:
			var depth: float=sunk(pieces[id],solids[other])
			if depth>.001:hits.append([depth,"%s into %s by %.3f m"%[id,other,depth]])
	hits.sort_custom(func(a,b):return a[0]>b[0])
	return hits.map(func(hit):return hit[1])

## Nothing the cradle draws on its roll frame reaches into the foot's collision
## boxes or into what stands on the cradle with it.
func look_clear(game: Node, jig: Node, when: String) -> void:
	var pieces: Dictionary=look_boxes(jig)
	var robot: Dictionary=robot_boxes(game,["foot","forefoot"])
	var into: Array=look_into(jig,robot)
	expect(jig.roll_deg==0.0 and pieces.size()>=40 and not robot.is_empty() and into.is_empty(),"every drawn piece of the roll frame clears the foot's collision boxes %s (%d pieces, %d boxes) %s"%[when,pieces.size(),robot.size(),str(into.slice(0,6))])

## Sole pallet #1 at HANDOVER under the closed clamps: nothing drawn on the
## roll frame reaches into its plate, lift lugs or pins, or into a drawn piece
## of the foot rig under it, at any stop of the toe carriage (the carriage
## posed at each stop, then put back).
func look_clears_pallet(game: Node, jig: Node, carrier: Node) -> void:
	var pallet: Dictionary=pallet_boxes(carrier)
	var lugs: int=pallet.keys().filter(func(id):return id.begins_with("PalletLug")).size()
	var pins: int=pallet.keys().filter(func(id):return id.begins_with("PalletPin")).size()
	var drawn: Node3D=game.equipment.get_equipment("leg_rail").layout.cradle.pieces.Pallet_toe.visual
	var shown: bool=drawn.is_visible_in_tree() and (pallet.Pallet_toe as AABB).grow(.005).has_point(drawn.global_position)
	expect(carrier.at_handover() and carrier.holds_pallet() and shown and jig.rear_clamps_closed and jig.roll_deg==0.0 and lugs==4 and pins==2 and pallet.size()==10,"sole pallet #1 stands at HANDOVER under the closed clamps with its plate, four lift lugs and two pins (%d boxes)"%pallet.size())
	var rig: Dictionary=piece_boxes(carrier)
	var was: float=jig.carriage
	var into: Array=[];var into_rig: Array=[]
	for stop in jig.spec.carriage.offsets:
		jig.carriage=float(jig.spec.carriage.offsets[stop]);jig._pose()
		for hit in look_into(jig,pallet):into.append("%s (toe carriage at %s)"%[hit,stop])
		for hit in look_into(jig,rig):into_rig.append("%s (toe carriage at %s)"%[hit,stop])
	jig.carriage=was;jig._pose()
	expect(into.is_empty(),"every drawn piece of the roll frame clears sole pallet #1 at HANDOVER "+str(into.slice(0,8)))
	expect(rig.size()>=100 and into_rig.is_empty(),"every drawn piece of the roll frame clears the drawn foot rig at HANDOVER (%d foot rig pieces) %s"%[rig.size(),str(into_rig.slice(0,8))])

## The closed rear jaws, grown by `margin`, against every installed part.
func rear_jaws_clear(game: Node, jig: Node, when: String, margin: float = .002) -> void:
	var jaws: Array=rear_jaw_boxes(jig).map(func(box):return box.grow(margin))
	var into: Array=intruding(game,jaws)
	expect(jig.rear_clamps_closed and jaws.size()==4 and into.is_empty(),"the closed rear jaws clear every installed part "+when+" "+str(into.slice(0,4)))

## The four black rear jaw blocks, two on each jaw bar.
func rear_jaw_boxes(jig: Node) -> Array:
	var pieces: Dictionary=look_boxes(jig)
	return pieces.keys().filter(func(id):return id.begins_with("rear_jaw_") or id.begins_with("RearJaw")).map(func(id):return pieces[id])

## The jig's FA-02 fit with the frame clamped and the forefoot on the carriage
## at BUILD: the rear jaws clear the FA-100 rails, the toe jaws the FA-104 rails
## and the clamp beams every sole part's place; no drawn piece of the roll
## frame reaches into the foot's or the forefoot's collision boxes.
func jig_fit(game: Node, jig: Node) -> void:
	var pieces: Dictionary=look_boxes(jig)
	var rear: Array=rear_jaw_boxes(jig)
	var toe: Array=jig.find_children("ToeJaw*","MeshInstance3D",true,false).map(node_box)
	var beams: Array=["beam_w","beam_e"].filter(func(id):return pieces.has(id)).map(func(id):return pieces[id])
	var rails: Array=["FA-100__001","FA-100__002"].map(func(uid):return part_box(game,"foot",uid))
	var fore: Array=["FA-104__001","FA-104__002"].map(func(uid):return part_box(game,"forefoot",uid))
	var sole: Array=SOLE_PARTS.map(func(uid):return part_box(game,"foot",uid))
	expect(jig.rear_clamps_closed and rear.size()==4 and nearest(rear,rails)>.005,"the closed rear jaws clear the FA-100 rails (%.3f m)"%nearest(rear,rails))
	expect(toe.size()==2 and nearest(toe,fore)>.005,"the toe jaws clear the FA-104 rails (%.3f m)"%nearest(toe,fore))
	expect(beams.size()==2 and nearest(beams,sole)>.005,"the clamp beams clear every FA-02 sole part (%.3f m)"%nearest(beams,sole))
	look_clear(game,jig,"with the frame clamped and the forefoot at BUILD")
	# Sole pallet #1's plate covers every FA-02 sole part (sole frame: x, z).
	var pallet: Dictionary=JSON.parse_string(FileAccess.get_file_as_string("res://assets/workshop-layout.json")).workshop.rail.pallet
	var records: Dictionary=preload("res://scripts/foot_sources.gd").data().sources
	var outside: Array=SOLE_PARTS.filter(func(uid):
		var box: Array=records[uid].bounds.source
		return maxf(-float(box[0][0]),float(box[1][0]))>float(pallet.width)/2 or float(box[0][2])<float(pallet.centre)-float(pallet.length)/2 or float(box[1][2])>float(pallet.centre)+float(pallet.length)/2)
	expect(outside.is_empty(),"the sole pallet's plate covers every FA-02 sole part "+str(outside))

## The whole route at its authored segment durations, in 0.1 s ticks.
func route_ticks(carrier: Node) -> int:
	var seconds: float=0.0
	for duration in carrier.spec.durations:seconds+=float(duration)
	return roundi(seconds/.1)

func stand(game: Node, at: Vector3) -> void:
	game.automation.place_player(at)
	await frames(2)

func run() -> void:
	var game=await boot_workshop("actuator")
	var stages=Stages.new(game)
	var jig=game.equipment.get_equipment("foot_jig")
	var carrier=game.equipment.get_equipment("foot_carrier")
	var clear:=Vector3(jig.axis.x-3.5,0.05,6.0)
	expect(stages.stage_errors("actuator").is_empty(),"the frame stage completes through the real rig "+str(stages.stage_errors("actuator")))
	expect(game.model.milestone("foot","cradle_secured") and game.model.assemblies.foot.slots["FA-103__001"]=="FA-103__001","the cradle rode the crane and is bolted down")
	var crane=game.equipment.get_equipment("service_crane")
	expect(crane.station=="park" and crane.attached_count()==0 and crane.next_route()=="socket_l","the crane parked after the cradle trip; the hip rig's left socket is its next load")
	jig_fit(game,jig)
	rear_jaws_clear(game,jig,"with the frame and cradle in")
	# Interlocks name one reason on the control.
	expect(jig.action_error("prop-")=="The prop is retracted; raise it instead.","the prop refuses below its lowest stop")
	expect(carrier.action_error("drive+")=="Fit all six sole pads first.","parked, the drive names what the lift waits for: "+carrier.action_error("drive+"))
	expect(carrier.action_error("lift+")=="Fit all six sole pads first.","the sole support waits for the pads under a framed foot")
	expect(game.equipment.placement_error("foot","FA-300__001")=="Roll the foot onto its side.","underside work waits for the roll")
	expect(game.station_error("foot_prop","ring")=="Raise the core prop to PREP." and game.station_error("foot_carriage","forefoot").is_empty(),"the prop refuses the ring below PREP; the carriage holds the forefoot at BUILD")
	# Roll guard: the sweep waits for the player, then resumes.
	await stand(game,Vector3(jig.axis.x,0.05,jig.home.origin.z-.3))
	hold(jig,"roll+",true)
	expect(jig.roll_deg==0.0 and jig.blocked_reason=="Step out of the travel area.","the roll waits while the player stands in its sweep: "+jig.blocked_reason)
	await stand(game,clear)
	hold(jig,"roll+",false)
	expect(jig.roll_stop()=="90","the roll resumes and reaches 90° once clear: "+jig.blocked_reason)
	expect(game.runtime.node("foot").global_transform.basis.y.dot(Vector3.RIGHT)>.99,"the rolled foot's sole faces the outer aisle")
	expect(game.equipment.placement_error("foot","FA-300__001").is_empty() and game.equipment.placement_error("foot","FA-201__001")!="Roll the foot onto its side.","rolled, the underside opens")
	var rolled_back: String=stages.jog(jig,"roll-")
	expect(rolled_back.is_empty() and jig.roll_stop()=="0","the jig rolls back upright: "+rolled_back)
	# Core: the ring rides the prop to the pin line.
	expect(stages.complete("actuator").is_empty(),"the ankle and pitch drive stage completes")
	expect(game.model.assemblies.ring.parent=="foot" and game.model.assemblies.adapter.parent=="foot" and game.model.assemblies.pitch.parent=="foot","the ring seated on the prop and the bench adapter and pitch actuator mounted")
	expect(jig.action_error("prop-")=="Pin both ankle drives first.","the prop holds the ring until both ankle drives are pinned")
	expect(stages.stage_errors("foot_drives").is_empty(),"the drives stage starts "+str(stages.stage_errors("foot_drives")))
	expect(stages.complete("foot_drives").is_empty(),"hinge, drives and wiring complete")
	rear_jaws_clear(game,jig,"with the drives and wiring in")
	look_clear(game,jig,"with the drives and wiring in")
	expect(game.model.assemblies.forefoot.parent=="foot" and game.model.assemblies.roll_drive.parent=="foot" and game.model.assemblies.toe_drive.parent=="foot" and game.model.assemblies.junction_box.parent=="foot","the carriage joined the forefoot and every bench interlude mounted")
	expect(jig.carriage_stop()=="stow" and not jig.toe_clamp_closed and jig.prop_stop()=="retracted","the carriage stowed open and the prop retracted")
	expect(game.equipment.slot_state_error("foot","FA-402__001")=="Fit all six sole pads first.","armour waits for the rear clamps, and names what they wait for: "+game.equipment.slot_state_error("foot","FA-402__001"))
	expect(stages.stage_errors("foot_sole").is_empty(),"the sole stage starts "+str(stages.stage_errors("foot_sole")))
	# The sole stage, step by step, with the sole support's rise pausing for whoever stands over its pit.
	expect(stages.jog(jig,"roll+").is_empty() and stages._foot_fill("foot",["P"]).is_empty() and stages.jog(jig,"roll-").is_empty(),"the foot rolls for its sole pads and back")
	rear_jaws_clear(game,jig,"with the sole in")
	look_clear(game,jig,"with the sole in")
	# Just behind the FA-02 heel (z 6.15), over the support's rear end: a spot
	# clear of the foot, so the player is not pushed out of it onto something.
	var over_pit:=Vector3(14.1,0.2,6.42)
	await stand(game,over_pit)
	expect(game.player.global_position.distance_to(over_pit)<.1,"the player stands over the sole support's pit: "+str(game.player.global_position))
	hold(carrier,"lift+",true)
	expect(carrier.park>0.0 and carrier.blocked_reason=="Step out of the travel area.","the rising sole support waits for the player over its pit: "+carrier.blocked_reason)
	await stand(game,clear)
	hold(carrier,"lift+",false)
	expect(carrier.park==0.0 and not carrier.moving,"it resumes once clear and reaches handover")
	look_clears_pallet(game,jig,carrier)
	var stowed: Array=jig.carriage_node.find_children("*","MeshInstance3D",true,false).map(node_box)
	var toe_cap: AABB=part_box(game,"foot","FA-400__001")
	expect(nearest(stowed,[toe_cap])>=.10,"the stowed toe carriage stands 0.10 m or more off the FA-02 toe cap (%.3f m)"%nearest(stowed,[toe_cap]))
	expect(stages.command(jig,"clamps").is_empty() and stages.jog(jig,"beams+").is_empty() and stages._foot_fill("foot",["A"]).is_empty(),"sole and armour complete, the clamp beams tipped up between")
	var stops: Array=carrier.find_children("LocatedSoleEndStop*","MeshInstance3D",true,false).map(node_box)
	var heel: Array=SOLE_PARTS.map(func(uid):return part_box(game,"foot",uid))
	expect(stops.size()==2 and nearest(stops,heel)>.005 and nearest(stops,heel)<.02 and stops.all(func(b):return heel.all(func(h):return b.position.z>=h.end.z)),"the sole end stops sit just behind the FA-02 heel, 5–20 mm off it (%.3f m)"%nearest(stops,heel))
	expect(game.model.assemblies.foot.location=="support:foot_carrier" and carrier.park==0.0 and not jig.rear_clamps_closed,"opening the rear clamps over the raised sole support handed the foot over")
	expect(jig.action_error("clamps")=="The foot is on the sole support. Use the foot rig.","the empty jig stays open")
	expect(game.model.milestone("foot","complete") and game.model.integrity_errors().is_empty(),"the finished foot is complete with valid ownership")
	expect(game.runtime.node("foot").global_transform.is_equal_approx(carrier.pose_at(0)),"the sole support holds the foot exactly where the jig left it")
	expect(stages.stage_errors("hip_frame").is_empty(),"the hip frame stage starts "+str(stages.stage_errors("hip_frame")))
	# The hand controls ride the foot on the sole support onto the current leg
	# rig, one mechanism each (lift to TRAVEL, drive, tip to seat), each
	# segment at its own duration; before the shin, turning back, driving home
	# and lowering bring the foot back to HANDOVER.
	var whole: int=route_ticks(carrier)
	var docked: int=0
	for action in ["lift+","drive+","turn+"]:docked+=operate(carrier,action)
	expect(game.model.assemblies.foot.parent=="left_leg" and carrier.path==carrier.last_phase,"lift, drive and turn ride the foot onto the current leg rig and seat it")
	expect(absi(docked-whole)<=4,"each mechanism runs its segment at its own duration: %d ticks for %d"%[docked,whole])
	expect(carrier.action_error("drive-")=="Bolt the shin flange first.","seated, backing off waits for the shin: "+carrier.action_error("drive-"))
	var back: int=0
	for action in ["turn-","drive-","lift-"]:back+=operate(carrier,action)
	expect(carrier.path==0.0 and not carrier.moving and carrier.carrying() and carrier.at_handover(),"turning back before the shin returns the foot to the support; driving home and lowering bring it to HANDOVER")
	expect(absi(back-whole)<=4,"back too, each segment at its own duration: %d ticks for %d"%[back,whole])
	expect(jig.beams_stop()=="up","the empty cradle's clamp beams stand up")
	pallet_recovery(game,carrier)
	empty_pallet_trip(game,carrier)
	var failed=checks.filter(func(check):return not check.passed).size()
	print("FOOT_RIG ","PASS " if failed==0 else "FAIL ",checks.size()," checks")
	quit(1 if failed else 0)

## Foot T06 with supplied states: the left foot has gone with its leg (its node
## leaves the dispatch area) and the fork holds the pallet at HOLD.
func pallet_recovery(game: Node, carrier: Node) -> void:
	var rail=game.equipment.get_equipment("leg_rail")
	var toe: MeshInstance3D=rail.layout.cradle.pieces.Pallet_toe.visual
	var shown=func() -> bool:
		var record=rail.layout.cradle.geometry(rail.snapshot_pose(rail._state())).filter(func(r):return r.id=="Pallet_toe")[0]
		return toe.visible and toe.global_position.distance_to(record.pose.origin)<.005
	expect(rail.tailstock_state()=="open" and carrier.holds_pallet() and shown.call(),"the foot rig carries sole pallet #1, shown under the foot")
	expect(carrier.pallet_frame().origin.y<carrier.pose_at(0).origin.y,"the pallet sits under the foot's sole datum")
	game.model.assemblies.foot.location="support:foot_jig"
	var foot: Node3D=game.runtime.node("foot");foot.global_position+=Vector3(0,0,-40)
	for id in ["foot"]+game.runtime.descendants("foot"):
		var body=game.runtime.node(id)
		if body is CollisionObject3D:
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)
	rail.tail_latched=true;rail.tail_carriage=0.0;rail.tail_quill=float(rail.spec.tailstock.quill.hold);rail._pose()
	expect(not carrier.holds_pallet() and rail.tailstock_state()=="hold" and shown.call(),"the tailstock holds the pallet away from the foot rig")
	expect(carrier.receiving_error("right_foot")=="Recover the sole pallet first.","the right foot cannot land on a bare sole support: "+carrier.receiving_error("right_foot"))
	# T05 left the empty support home low, backed off its pallet.
	carrier.withdrawal=1.0;carrier._pose()
	expect(carrier.action_error("lift+")=="Push the foot clamp in first.","T06 waits for the tailstock to bring the pallet back: "+carrier.action_error("lift+"))
	expect(carrier.manual_state().bolted==false,"the bare sole support is not bolted to a pallet")
	expect(rail.tap_stroke()=="in","the tailstock tap pushes in from HOLD")
	if operate(rail,"tailstock")<0:return
	expect(rail.tailstock_state()=="engaged","IN returns the pallet to the seat")
	expect(rail.stroke_tailstock("open")=="Drive the foot rig onto the pallet first.","OPEN waits for the foot rig to bolt on")
	expect(rail.tap_stroke()=="away","before the foot rig bolts on, the tap would pull back to HOLD")
	# T06: the empty support runs in low under the carriage (lift, drive, turn),
	# then lifts up to the pallet's back and drives onto it; the bolts shoot.
	for action in ["lift+","drive+","turn+","lift+"]:
		if operate(carrier,action)<0:return
	expect(carrier.path==carrier.last_phase and is_equal_approx(carrier.withdrawal,.5) and not carrier.bolted_at_seat(),"turned in under the pallet and lifted up to it, still backed off")
	expect(carrier.action_error("turn-")=="Lower the foot rig first.","backed off at travel height, it turns back only once lowered: "+carrier.action_error("turn-"))
	if operate(carrier,"drive+")<0:return
	expect(carrier.path==carrier.last_phase and carrier.withdrawal==0 and carrier.bolted_at_seat() and carrier.manual_state().bolted,"driven onto the pallet, the support bolts to its back at the seat")
	expect(carrier.action_error("turn-")=="Open the foot clamp first.","the foot rig cannot leave with the fork still on the pins: "+carrier.action_error("turn-"))
	expect(rail.tap_stroke()=="open","with the foot rig bolted on, the tap opens the fork")
	if operate(rail,"tailstock")<0:return
	expect(rail.tailstock_state()=="lowered" and not rail.tail_latched and carrier.holds_pallet() and shown.call(),"OPEN leaves the pallet on the foot rig at the seat, the fork open and low")
	expect(carrier.action_error("turn-")=="Raise the foot clamp lift first.","the foot rig waits for the foot clamp lift to raise the open fork: "+carrier.action_error("turn-"))
	var lift_error: String=Stages.new(game).jog(rail,"carriage+")
	expect(lift_error.is_empty() and rail.tailstock_state()=="open","the foot clamp lift raises the open fork clear: "+lift_error)
	var at_seat: Transform3D=carrier.pallet_frame()
	for action in ["turn-","drive-","lift-"]:
		if operate(carrier,action)<0:return
	expect(carrier.path==0 and carrier.park==0.0 and carrier.holds_pallet() and carrier.pallet_frame().origin.distance_to(at_seat.origin)>1.0,"the foot rig carries the pallet home at HANDOVER: path %.2f holds %s %s"%[carrier.path,str(carrier.holds_pallet()),carrier.blocked_reason])
	expect(carrier.receiving_error("right_foot")=="Stow the empty pallet first.","with pallet #1 home the right foot waits for its crane trip: "+carrier.receiving_error("right_foot"))
	expect(carrier.validate(carrier.capture()).is_empty(),"the at-rest foot rig validates: "+str(carrier.validate(carrier.capture())))

## Revision 3.3 after T06 (supplied: the left foot has left on its leg): the
## crane takes empty pallet #1 by its four lift lugs off the foot rig at
## HANDOVER (the back bolts draw as the hook takes it) to the rest beside the
## right-foot store; the bare support then waits for the right foot on pallet #2.
func empty_pallet_trip(game: Node, carrier: Node) -> void:
	var stages=Stages.new(game)
	var crane=game.equipment.get_equipment("service_crane")
	var pallets=game.equipment.get_equipment("sole_pallets")
	var rail=game.equipment.get_equipment("leg_rail")
	var body: Node3D=game.runtime.node("sole_pallet")
	var toe: MeshInstance3D=rail.layout.cradle.pieces.Pallet_toe.visual
	var lug: MeshInstance3D=rail.layout.cradle.pieces.PalletLug_1.visual
	expect(toe.visible and lug.visible and not body.visible and body.collision_layer==0,"the foot rig draws pallet #1 with its lift lugs; its crane body waits hidden")
	expect(crane._ready_error("empty_pallet")=="Recover the sole pallet first.","the empty pallet waits for the left foot to leave on its leg: "+crane._ready_error("empty_pallet"))
	var left: Dictionary=game.model.assemblies.foot
	left.parent="left_leg";left.parent_slot="foot";left.location="parent";game.model.assemblies.left_leg.slots.foot="foot"
	expect(crane._ready_error("empty_pallet").is_empty(),"after T06 the empty pallet is ready: "+crane._ready_error("empty_pallet"))
	expect(pallets.state().get("pallet_1")=="foot rig" and pallets.state().get("pallet_2")=="store" and pallets.validate({}).is_empty(),"derived: pallet #1 on the foot rig, #2 in the store "+str(pallets.state()))
	crane._select_route("empty_pallet")
	var error: String=stages._commands(crane,["go:source","down"])
	expect(error.is_empty(),"the spreader comes down over the foot rig: "+error)
	stages.supply_rig(crane,true)
	expect(carrier.action_error("lift-")=="Detach the crane first.","the sole support holds still under the hooked pallet: "+carrier.action_error("lift-"))
	error=stages._commands(crane,["up"])
	expect(error.is_empty() and game.model.assemblies.sole_pallet.location=="support:crane_rigging","the hook lifts pallet #1 off the foot rig: "+error)
	expect(body.visible and body.collision_layer!=0 and not toe.visible and not carrier.holds_pallet() and not carrier.manual_state().bolted,"the back bolts drew: the crane carries the pallet's body and the support is bare")
	error=stages._commands(crane,["go:receiver","down"])
	expect(error.is_empty() and game.model.assemblies.sole_pallet.location=="support:pallet_rest","the crane sets pallet #1 on its rest: "+error)
	expect(body.global_transform.is_equal_approx(pallets.rest_pose) and absf(body.global_position.x-float(game.leg_layout.layout().workshop.pallet_rest.position[0]))<.001,"pallet #1 sits on the rest beside the right-foot store")
	expect(pallets.state().get("row")==3 and pallets.validate({}).is_empty(),"derived: pallet #1 on its rest, #2 still in the store "+str(pallets.state()))
	stages.supply_rig(crane,false)
	error=stages._commands(crane,["up","go:park"])
	expect(error.is_empty(),"the empty spreader parks: "+error)
	expect(carrier.receiving_error("right_foot")=="Close the right leg clamps first." and not carrier.holds_pallet(),"the bare support now waits only for the right leg's selection, and says so: "+carrier.receiving_error("right_foot"))
	# The right foot's refusal names the leg rig's next step (supplied rig states).
	var home_z: float=rail.travel_z
	rail.travel_z=home_z+1.0
	expect(carrier.receiving_error("right_foot")=="Bring the leg rig home first.","the leg rig away from the table: "+carrier.receiving_error("right_foot"))
	rail.travel_z=home_z;rail.active_assembly="right_leg";rail.release=5.0
	expect(carrier.receiving_error("right_foot")=="Close the right leg clamps first.","the right hand chosen but still folded: "+carrier.receiving_error("right_foot"))
	rail.release=0.0
	expect(carrier.receiving_error("right_foot").is_empty(),"the deployed right hand takes the right foot: "+carrier.receiving_error("right_foot"))
	carrier.park=1.0
	expect(carrier.receiving_error("right_foot")=="Raise the foot rig first.","the sole support lowered at dispatch: "+carrier.receiving_error("right_foot"))
	carrier.park=0.0
	rail.active_assembly="left_leg"
	# Pallet #2 waits under the right foot on the store's stand and rides the crane with it.
	var foot: Node3D=game.runtime.node("right_foot")
	var piece: Dictionary=pallets.pieces[0]
	var expected: Vector3=(foot.global_transform*pallets.root_to_sole*piece.local).origin
	expect(piece.visual.visible and piece.body.collision_layer!=0 and piece.visual.global_position.distance_to(expected)<.001,"pallet #2 sits under the right foot in its store")
	crane._select_route("right_foot")
	expect(pallets.transport_shapes().size()==pallets.pieces.size() and crane.config.spec.rig_adapter=="sole_pallets","the right foot's crane load carries pallet #2's plate, pins and lugs")
	expect(crane.points.all(func(point):return absf(absf(point.x)-.875)<.001 and absf(point.y+.702)<.001),"the spreader's four legs take the lift lugs outside the foot (|x| 0.875)")
	# Combinations outside the table are refused.
	game.model.assemblies.sole_pallet.location="support:foot_rig_pallet";game.model.assemblies.right_foot.location="support:foot_carrier"
	expect(not pallets.validate({}).is_empty(),"the right foot's pallet never shares the foot rig with pallet #1")
	game.model.assemblies.sole_pallet.location="support:pallet_rest"
	expect(pallets.validate({}).is_empty() and pallets.state().get("row")==4,"the right foot lands on the bare support once pallet #1 is on its rest")
	game.model.assemblies.right_foot.location="support:right_foot_store"
