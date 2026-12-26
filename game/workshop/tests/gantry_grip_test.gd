extends "res://tests/kit/harness.gd"
## The gantry's hip grip (design/game/leg-holder-and-gantry-grip.md, Part 2):
## the PV-100 horns seat on the bearing noses, four pin-locked hooks close on
## the horn tops from their posts, worked by handle levers under the arms; the
## hip rides in 1.30 m above its seat and descends vertically. Also the hook
## interlocks (one stroke at a time; aft hooks behind closed fore hooks, so no
## two hooks pass through each other), an obstruction pausing a hook until it
## is resumed, and a saved stroke. One fresh workshop; the hip is placed on the gantry through the
## model. Mechanical evidence only: reach, sight and feel at the rear leaves
## are the user's playtest.
const Layout=preload("res://scripts/hangar_layout.gd")
const EPS=.002
var game: Node
var supports: Node
var blockout: Node3D
var origin: Vector3

func _initialize() -> void:run.call_deferred()

func run() -> void:
	# Orientation deliberately hides every gantry visual, including cues.
	game=await boot_workshop("foot")
	supports=game.equipment.get_equipment("module_supports")
	blockout=game.leg_layout.blockout
	origin=AssemblyRuntime.vec(Layout.layout().workshop.robot.origin)
	layout_checks()
	drawing_checks()
	horn_seat_checks()
	hook_stroke_checks()
	hook_pair_checks()
	approach_checks()
	await interlock_checks()
	manual_checks()
	var passed=checks.all(func(c):return c.passed)
	print("GANTRY_GRIP ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## World AABB of an axis-aligned blockout piece, in robot coordinates
## (X right, Y forward, Z up): {x:[lo,hi], y:[lo,hi], z:[lo,hi]}.
func robot_bounds(id: String) -> Dictionary:
	var piece: Dictionary=blockout.pieces[id]
	var at: Transform3D=piece.shape.global_transform
	return robot_box(at*AABB(-piece.shape.shape.size/2,piece.shape.shape.size))

func robot_box(world: AABB) -> Dictionary:
	var lo: Vector3=world.position-origin;var hi: Vector3=world.end-origin
	return {"x":[lo.x,hi.x],"y":[-hi.z,-lo.z],"z":[lo.y,hi.y]}

static func near(a: float, b: float) -> bool:return absf(a-b)<=EPS
func span(bounds: Dictionary, axis: String, lo: float, hi: float) -> bool:return near(bounds[axis][0],lo) and near(bounds[axis][1],hi)
## The |X| span lo..hi on side s (−1 left, +1 right).
func xspan(bounds: Dictionary, lo: float, hi: float, s: int) -> bool:return span(bounds,"x",minf(s*lo,s*hi),maxf(s*lo,s*hi))

func layout_checks() -> void:
	expect(not blockout.pieces.keys().any(func(id):return id.begins_with("gantry_jaw_1") or id.begins_with("gantry_arm_1") or id.begins_with("gantry_bearing_1")),"the old inner arms, bearings and rear-skirt jaws are gone")
	expect(supports.jaw_groups==["gantry_jaw_l_fore","gantry_jaw_l_aft","gantry_jaw_r_fore","gantry_jaw_r_aft"],"four hooks, left then right, fore then aft: "+str(supports.jaw_groups))
	# Measured closed (the authored pose); a fresh gantry waits with its hooks open.
	blockout.apply_frames(supports.frames_at(0.0,0.0,[0.0,0.0,0.0,0.0]))
	var access=game.equipment.get_equipment("workshop_access")
	expect(not (access.front_groups.upper+access.front_groups.lower).any(func(id):return id.begins_with("gantry_")),"the access fronts pose none of the hooks, pins or levers")
	for side in [["l",-1],["r",1]]:
		var s: int=side[1]
		var arm=robot_bounds("gantry_arm_"+side[0])
		var head=robot_bounds("gantry_bearing_"+side[0]+"_head")
		var nose=robot_bounds("gantry_bearing_"+side[0]+"_nose")
		expect(xspan(arm,1.66,2.10,s) and span(arm,"y",-4.80,-1.50) and span(arm,"z",9.25,9.57),side[0]+" arm X±1.66..2.10, Y−4.80..−1.50, Z9.25..9.57: "+str(arm))
		expect(span(head,"y",-1.50,-.85) and span(head,"z",9.25,9.57),side[0]+" bearing head Y−1.50..−.85: "+str(head))
		expect(span(nose,"y",-.85,-.47) and span(nose,"z",9.41,9.57) and near(absf(nose.x[0]+nose.x[1])/2,1.73),side[0]+" nose X±1.66..1.80, Y−.85..−.47, top Z9.57: "+str(nose))
		# World: out of the rear upper central opening, 2.25 m over the rear hip deck.
		var world: AABB=blockout.pieces["gantry_arm_"+side[0]].shape.global_transform*AABB(-blockout.pieces["gantry_arm_"+side[0]].shape.shape.size/2,blockout.pieces["gantry_arm_"+side[0]].shape.shape.size)
		expect((world.end.x<=11.4 or world.position.x>=14.6) and near(world.position.y-8.4,2.25),side[0]+" arm leaves X11.4..14.6 open and 2.25 m over the 8.4 deck")
		for hook in [["fore",1.94,-.62,-1.55],["aft",2.06,-.80,-1.75]]:
			var key="gantry_jaw_"+side[0]+"_"+hook[0]
			var post=robot_bounds(key+"_post")
			expect(near((post.x[0]+post.x[1])/2,s*hook[1]) and near((post.y[0]+post.y[1])/2,hook[2]) and near(post.z[1],10.05),key+" post at (±%.2f, %.2f) to Z10.05: "%[hook[1],hook[2]]+str(post))
			var handle=robot_bounds(key+"_handle")
			expect(near((handle.x[0]+handle.x[1])/2,s*1.90) and near((handle.y[0]+handle.y[1])/2,hook[3]) and span(handle,"z",9.00,9.25),key+" handle under the arm at Y%.2f, Z9.00..9.25: "%hook[3]+str(handle))
			# The handle hangs within reach of the closed rear leaf at (±1.9, 8.4, 28.0).
			var stand=Vector3(13+s*1.9,8.4,28.0)
			var grip=blockout.pieces[key+"_handle"].shape.global_position
			expect(grip.y-stand.y>1.7 and Vector2(grip.x-stand.x,grip.z-stand.z).length()<.6,key+" handle is overhead at the rear-leaf standing place: "+str(grip))
			# Geometric sight and reach from a 1.63 m eye there (not a walked check).
			var eye=stand+Vector3.UP*1.63
			var control: Dictionary=supports.controls().filter(func(entry):return entry.action=="jaw:"+str(supports.jaw_groups.find(key)))[0]
			expect(game.targeting.can_see(control.point,control.allowed,true,.065,eye) and eye.distance_to(control.point)<2.35,key+" handle is in sight and reach from the rear leaf (%.2f m)"%eye.distance_to(control.point))
	supports._pose()

## Check the actual visual owners, including the separate pin and handle
## transforms. A ray clear of a solid must remain clear of its drawing.
func drawing_checks() -> void:
	var members := []
	var failures := []
	for id: String in blockout.pieces:
		if id=="gantry_crosshead" or id.begins_with("gantry_arm_") or id.begins_with("gantry_bearing_") or id.begins_with("gantry_jaw_"):
			var part: Dictionary=blockout.pieces[id]
			var mesh: Mesh=part.visual.mesh
			var bounds := AABB(-part.shape.shape.size/2,part.shape.shape.size)
			if not mesh is ArrayMesh or not bounds.is_equal_approx(mesh.get_aabb()):failures.append(id)
			members.append(part)
	# Use the manual's real outline pool and the controller's own targets.
	var cues := []
	for i in supports.jaw_groups.size():
		var id: String=supports.jaw_groups[i]
		var entry: Dictionary=supports.controls().filter(func(e):return e.action=="jaw:"+str(i))[0]
		var handle: MeshInstance3D=blockout.pieces[id+"_handle"].visual
		var glow=game.manual_control_guidance.outlines[i]
		glow.focus(entry.node)
		if entry.node!=handle or glow.copies.size()!=1:
			failures.append([id,"cue owner"])
			continue
		var copy: MeshInstance3D=glow.copies.values()[0].outline
		cues.append([handle,copy])
	for tick in 101:
		var stroke := tick*.01
		blockout.apply_frames(supports.frames_at(0,0,[stroke,stroke,stroke,stroke]))
		for part in members:
			if not part.visual.global_transform.is_equal_approx(part.shape.global_transform):
				failures.append([part.spec.id,tick])
		for pair in cues:
			if pair[0].mesh!=pair[1].mesh or not pair[0].global_transform.is_equal_approx(pair[1].global_transform) or not pair[1].is_visible_in_tree():
				failures.append(["cue pose",tick])
		if tick%10!=0:continue
		for id in supports.jaw_groups:
			var handle: MeshInstance3D=blockout.pieces[id+"_handle"].visual
			var eye := Vector3(handle.global_position.x,10.03,28.0)
			for suffix in ["_handle","_pin_rod","_finger"]:
				var target: MeshInstance3D=blockout.pieces[id+suffix].visual
				var ray := target.mesh.generate_triangle_mesh().intersect_segment(target.to_local(eye),Vector3.ZERO)
				if ray.is_empty():failures.append([id,suffix,tick])
				for other in members:
					if other.visual==target:continue
					var start: Vector3=other.visual.to_local(eye)
					var end: Vector3=other.visual.to_local(target.global_position)
					var half: Vector3=other.shape.shape.size/2
					if AABB(-half,half*2).intersects_segment(start,end)!=null:continue
					if other.visual.mesh.get_aabb().grow(.001).intersects_segment(start,end)==null:continue
					if not other.visual.mesh.generate_triangle_mesh().intersect_segment(start,end).is_empty():
						failures.append([other.spec.id,id,tick])
	game.manual_control_guidance.clear()
	supports._pose()
	expect(members.size()==39 and failures.is_empty(),"39 grip drawings on their own solids throughout the stroke, pin and cue rays "+str(failures.slice(0,5)))

## The horns' undersides sit on the noses; the footprint is the design patch.
func horn_seat_checks() -> void:
	var receiver: Transform3D=Layout.authored_pose(supports.spec.receiver_pose)
	var frame: Transform3D=receiver*game.runtime.sources["PV-100__001"].transform
	var horns: Array=[]
	for shape in game.model.definitions.parts["pv-100"].collision_shapes:
		var size=AssemblyRuntime.vec(shape.size)
		horns.append(robot_box(frame*Transform3D(Basis.IDENTITY,AssemblyRuntime.vec(shape.position))*AABB(-size/2,size)))
	expect(horns.size()==3 and near(horns.map(func(h):return h.x[0]).min(),-1.80) and near(horns.map(func(h):return h.x[1]).max(),1.80),"PV-100 is 3.60 m: a bar and two horns to X±1.80")
	for side in [["l",-1],["r",1]]:
		var s: int=side[1]
		var horn: Dictionary=horns.filter(func(h):return (h.x[0]+h.x[1])/2*s>1.0)[0]
		expect(xspan(horn,1.35,1.80,s) and span(horn,"y",-.80,-.47) and span(horn,"z",9.57,9.83),side[0]+" horn X±1.35..1.80, Y−.80..−.47, Z9.57..9.83: "+str(horn))
		var nose=robot_bounds("gantry_bearing_"+side[0]+"_nose")
		var patch=Vector2(minf(horn.x[1],nose.x[1])-maxf(horn.x[0],nose.x[0]),minf(horn.y[1],nose.y[1])-maxf(horn.y[0],nose.y[0]))
		expect(near(horn.z[0],nose.z[1]) and near(patch.x,.14) and near(patch.y,.33),side[0]+" horn underside bears on its nose over the 0.14 × 0.33 patch: "+str(patch))
		var dowel=robot_bounds("gantry_bearing_"+side[0]+"_dowel")
		expect(near(dowel.z[0],9.57) and absf((dowel.x[0]+dowel.x[1])/2-s*1.73)<.01 and absf((dowel.y[0]+dowel.y[1])/2+.635)<.01,side[0]+" locating dowel at the patch centre")

## One handle stroke: pin out, lift, swing rearward, pin in. Closed hooks lie on
## the horn tops; open ones point rearward outboard of the hip.
func hook_stroke_checks() -> void:
	var phase=supports.hook_phases(.1)
	expect(phase.pin>0 and phase.lift==0 and phase.swing==0,"the stroke pulls the pin first")
	phase=supports.hook_phases(.35)
	expect(phase.pin==1 and phase.lift>0 and phase.lift<1 and phase.swing==0,"then lifts the hook off the horn")
	phase=supports.hook_phases(.7)
	expect(phase.lift==1 and phase.swing>0 and phase.swing<1,"then swings it about its post")
	phase=supports.hook_phases(1.0)
	expect(phase.pin==0 and phase.lift==1 and phase.swing==1,"and drops the pin, locking it open")
	blockout.apply_frames(supports.frames_at(0.0,0.0,[0.0,0.0,0.0,0.0]))
	for id in supports.jaw_groups:
		var s: int=int(blockout.spec.groups[id].side)
		var finger=robot_bounds(id+"_finger")
		var over=minf(finger.y[1],-.47)-maxf(finger.y[0],-.80)
		expect(near(finger.z[0],9.83) and near(minf(absf(finger.x[0]),absf(finger.x[1])),1.70) and over>=.06-EPS,id+" closed: the finger lies on the horn top to its tip at |X|1.70: "+str(finger))
		expect(blockout.groups[id].transform.is_equal_approx(Layout.authored_pose(blockout.spec.groups[id])),id+" closed is its authored pose")
		expect(pin_engagement(id,"_keeper")>=.05-EPS,id+" closed: its pin passes through the finger root 0.05 into its keeper lug (%.3f)"%pin_engagement(id,"_keeper"))
	blockout.apply_frames(supports.frames_at(0.0,0.0,[1.0,1.0,1.0,1.0]))
	for id in supports.jaw_groups:
		var post=robot_bounds(id+"_post")
		var finger=robot_bounds(id+"_finger")
		var top=-INF;var inner=INF
		for piece in blockout.group_pieces[id]:
			var b=robot_bounds(piece.spec.id)
			top=maxf(top,b.z[1]);inner=minf(inner,minf(absf(b.x[0]),absf(b.x[1])))
		expect(finger.y[1]<post.y[0]+EPS and finger.y[0]<post.y[0]-.15,id+" open: the finger points rearward from its post: "+str(finger))
		expect(top<=10.05+EPS and inner>=1.85,id+" open: the hook stays within Z10.05 and outboard of the hip's |X|1.81 (top %.3f, inner |X| %.3f)"%[top,inner])
		expect(pin_engagement(id,"_keeper_open")>=.05-EPS,id+" open: its pin drops 0.05 into the keeper behind the post, locking it open (%.3f)"%pin_engagement(id,"_keeper_open"))
	# Pulled, the pin clears both keepers before the hook lifts or swings.
	for stroke in [.25,.35,.6,.9]:
		blockout.apply_frames(supports.frames_at(0.0,0.0,[stroke,stroke,stroke,stroke]))
		for id in supports.jaw_groups:
			var gap=minf(-pin_engagement(id,"_keeper"),-pin_engagement(id,"_keeper_open"))
			expect(gap>=.02-EPS,id+" at %d%%: its pin is clear of both keepers (%s)"%[int(stroke*100),"%.3f m over one"%gap if gap<INF else "over neither"])
	# The handle lever swings outboard with the stroke, never toward the hip.
	blockout.apply_frames(supports.frames_at(0.0,0.0,[0.0,0.0,0.0,0.0]))
	var closed=robot_bounds("gantry_jaw_l_fore_handle")
	blockout.apply_frames(supports.frames_at(0.0,0.0,[1.0,1.0,1.0,1.0]))
	var open=robot_bounds("gantry_jaw_l_fore_handle")
	expect(open.x[0]<closed.x[0]-.1 and near(open.y[1],closed.y[1]),"the left fore handle swings outboard as its hook opens")
	supports._pose()

## The pin's depth into a keeper lug (negative: its clearance above it), with
## the pin over the lug in plan.
func pin_engagement(id: String, keeper: String) -> float:
	var pin=robot_bounds(id+"_pin_rod");var lug=robot_bounds(id+keeper)
	var over: bool=pin.x[0]>=lug.x[0]-EPS and pin.x[1]<=lug.x[1]+EPS and pin.y[0]>=lug.y[0]-EPS and pin.y[1]<=lug.y[1]+EPS
	return lug.z[1]-pin.z[0] if over else -INF

## Pieces of `ids` that a blockout piece passes into (boxes shrunk 2 mm a face,
## so faces that only touch do not count).
func passes_into(id: String, ids: Array) -> Array:
	var piece: Dictionary=blockout.pieces[id]
	var query=PhysicsShapeQueryParameters3D.new()
	var box=BoxShape3D.new();box.size=piece.shape.shape.size-Vector3.ONE*.004
	query.shape=box;query.transform=piece.shape.global_transform;query.collision_mask=0xFFFFFFFF
	var bodies: Dictionary={}
	for other in ids:
		if other!=id and blockout.pieces[other].has("body"):bodies[blockout.pieces[other].body.get_rid()]=other
	var result: Array=[]
	for hit in game.get_world_3d().direct_space_state.intersect_shape(query,64):
		if bodies.has(hit.rid):result.append(bodies[hit.rid])
	return result

## Each side's two hooks over every pair of strokes. Reachable pairs (fore hook
## closed, or aft hook open: hook_order_error) never pass a hook, pin, post or
## keeper into another; the pairs the order refuses are where they would.
func hook_pair_checks() -> void:
	var strokes: Array=range(11).map(func(i):return i/10.0)
	for side in ["l","r"]:
		var fore="gantry_jaw_"+side+"_fore";var aft="gantry_jaw_"+side+"_aft"
		var moving: Dictionary={}
		var fixed: Dictionary={}
		for key in [fore,aft]:
			moving[key]=[key+"_boss",key+"_finger",key+"_pin_rod"]
			fixed[key]=[key+"_post",key+"_keeper",key+"_keeper_open"]
		var clashes: Array=[]
		var refused: Array=[]
		for f in strokes:
			for a in strokes:
				var clamps: Array=[1.0,1.0,1.0,1.0]
				clamps[supports.jaw_groups.find(fore)]=f;clamps[supports.jaw_groups.find(aft)]=a
				blockout.apply_frames(supports.frames_at(0.0,0.0,clamps))
				var hit: bool=false
				for pair in [[fore,aft],[aft,fore]]:
					for id in moving[pair[0]]:
						# A hook's boss and finger rest on its own keeper lugs' tops.
						var others: Array=moving[pair[1]]+fixed[pair[1]]+(fixed[pair[0]].slice(1) if not id.ends_with("_pin_rod") else [])
						if not passes_into(id,others).is_empty():hit=true
				if not hit:continue
				if is_zero_approx(f) or is_equal_approx(a,1.0):clashes.append([f,a])
				else:refused.append([f,a])
		expect(clashes.is_empty(),side+" hooks never pass into each other in any reachable pair of strokes: "+str(clashes))
		expect(not refused.is_empty() and refused.all(func(p):return p[0]>0 and p[1]<1),side+" with its fore hook open, the aft hook's stroke would run through it (%d refused pairs)"%refused.size())
	supports._pose()

## The hip rides in 1.30 m above its seat, then descends vertically.
func approach_checks() -> void:
	var contract: Dictionary=game.leg_layout.crane_contract("pelvis")
	var route: Array=contract.route
	var seat: Vector3=route.back().origin
	var landing: Vector3=route[route.size()-3].origin
	expect(landing.is_equal_approx(seat+Vector3.UP*1.30),"the landing target is 1.30 m above the gantry seat: "+str(landing))
	expect(is_equal_approx(route[route.size()-2].origin.x,seat.x) and is_equal_approx(route[route.size()-2].origin.z,seat.z),"the final approach is vertical")
	var slide_from: Vector3=route[route.size()-4].origin
	expect(is_equal_approx(slide_from.y,landing.y) and is_equal_approx(slide_from.x,landing.x),"the hip slides rearward at the approach height: "+str(slide_from)+" → "+str(landing))
	expect(route[1].origin.y>=landing.y-.001,"the lift reaches the approach height before the carry")
	# The hip's lowest point (lower lugs, Z8.49) over the nose pads (Z9.57).
	var bottom: float=landing.y-(9.2-8.49)
	var nose: AABB=blockout.pieces["gantry_bearing_l_nose"].shape.global_transform*AABB(-blockout.pieces["gantry_bearing_l_nose"].shape.shape.size/2,blockout.pieces["gantry_bearing_l_nose"].shape.shape.size)
	expect(bottom-nose.end.y>=.2,"the slide passes %.2f m over the nose pads"%(bottom-nose.end.y))
	var ride: Dictionary=game.equipment.get_equipment("service_crane").ride.spec.routes.pelvis
	for lamp in ride.lamps:
		var at: Vector3=AssemblyRuntime.vec(lamp)
		var on: bool=false
		for side in ["l","r"]:
			var head: AABB=blockout.pieces["gantry_bearing_"+side+"_head"].shape.global_transform*AABB(-blockout.pieces["gantry_bearing_"+side+"_head"].shape.shape.size/2,blockout.pieces["gantry_bearing_"+side+"_head"].shape.shape.size)
			if at.x>head.position.x and at.x<head.end.x and at.z>head.position.z and at.z<head.end.z and near(at.y,head.end.y):on=true
		expect(on,"a receiver lamp stands on a bearing head: "+str(at))

func tick(limit: int = 400) -> void:
	for i in limit:
		if not supports.moving:return
		supports.physics(.05)

func interlock_checks() -> void:
	game.set_paused(false)
	expect(supports.request("jaw:0")=="Seat the hip on the gantry first.","a hook does not move with no hip on the gantry")
	# Seat the built hip as the crane leaves it: on the noses, waist locks in.
	place_load(game.model,"pelvis","support:pelvis_gantry")
	var state: Dictionary=supports.capture();state.locks={"yaw":true,"lean":true}
	supports.apply(state)
	await frames(2)
	expect(game.runtime.node("pelvis").global_transform.is_equal_approx(Layout.authored_pose(supports.spec.receiver_pose)),"the hip sits at the gantry seat")
	expect(supports.seat_holds() and not supports.support_secured(),"the seated hip holds itself; it is not secured until the hooks close")
	# Each aft hook works behind its closed fore hook; only fore hooks are cued.
	for index in [1,3]:
		expect(supports.request("jaw:"+str(index))=="Close the front hook first." and not supports.moving,"aft hook %d waits for its fore hook"%index)
	expect(supports.manual_control_actions({"command":"close_jaws"})==["jaw:0","jaw:2"],"the manual cues the fore hooks first: "+str(supports.manual_control_actions({"command":"close_jaws"})))
	var error: String=supports.request("jaw:0")
	expect(error.is_empty() and supports.moving,"the left fore handle starts its hook closing: "+error)
	tick()
	expect(is_zero_approx(supports.jaws[0]) and supports.blocked_reason.is_empty(),"the hook closes onto the horn top")
	expect(supports.request("jaw:0")=="Reattach all four magnetic connectors first.","opening a hook needs the crane back on the hip")
	# Lowering a hip onto the gantry waits for all four hooks open.
	place_load(game.model,"pelvis","support:crane_rigging")
	expect(supports.receiving_error("pelvis")=="Open all four hold-down hooks first.","a closed hook refuses a descending hip")
	place_load(game.model,"pelvis","support:pelvis_gantry")
	# An obstruction on the horn top stops the aft hook as it lowers; Resume
	# finishes it.
	var block=StaticBody3D.new();block.collision_layer=PhysicsLayers.WORLD
	var shape=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(.06,.06,.06);block.add_child(shape)
	game.add_child(block);block.global_position=origin+Vector3(-1.86,9.88,.80)
	await frames(2)
	error=supports.request("jaw:1")
	tick()
	var stopped: float=supports.jaws[1]
	expect(error.is_empty() and not supports.moving and not supports.blocked_reason.is_empty() and stopped>0 and stopped<1,"the obstruction stops the aft hook part-way: %.2f, %s"%[stopped,supports.blocked_reason])
	var labels: Array=supports.controls().filter(func(entry):return entry.action=="jaw:1").map(func(entry):return entry.label)
	expect(labels==["Gantry: Resume hold-down hook"],"its handle offers Resume: "+str(labels))
	expect(supports.manual_count({"command":"close_jaws"})==Vector2i(1,4),"a stopped hook is not counted closed")
	expect(not supports.action_error("advance").is_empty(),"the rig waits for the stopped hook")
	# One hook moves at a time: the others wait for the stopped one.
	for index in [0,2]:
		expect(supports.request("jaw:"+str(index))=="Resume the stopped hook at its handle." and not supports.moving and is_equal_approx(supports.jaws[1],stopped),"hook %d waits; the stopped hook does not move"%index)
	expect(supports.manual_control_actions({"command":"close_jaws"})==["jaw:1"],"the manual cues only the stopped hook")
	# A save keeps the stopped stroke and pose.
	var saved: Dictionary=supports.capture()
	expect(supports.validate(saved).is_empty(),"the stopped hook's save validates: "+str(supports.validate(saved)))
	var other: Dictionary=saved.duplicate(true);other.jaws=[0.0,1.0,1.0,1.0];other.jaw_goals=[0.0,1.0,1.0,1.0]
	supports.apply(other);supports.apply(saved)
	expect(is_equal_approx(supports.jaws[1],stopped) and blockout.groups["gantry_jaw_l_aft"].transform.is_equal_approx(supports.hook_frames("gantry_jaw_l_aft",stopped)["gantry_jaw_l_aft"]),"a reload restores the stopped stroke and the hook's pose")
	block.free()
	await frames(2)
	error=supports.request("jaw:1")
	tick()
	expect(error.is_empty() and is_zero_approx(supports.jaws[1]) and supports.blocked_reason.is_empty(),"cleared, Resume finishes closing the aft hook: "+error)
	expect(supports.request("jaw:0")=="Open the back hook first.","a fore hook opens only behind its open aft hook")
	for index in [2,3]:
		error=supports.request("jaw:"+str(index));tick()
		expect(error.is_empty() and is_zero_approx(supports.jaws[index]),"hook %d closes"%index)
	expect(supports.support_secured() and supports.gantry_secured(),"four closed hooks and both waist pins secure the hip on the gantry")
	labels=supports.controls().filter(func(entry):return entry.action.begins_with("jaw:")).map(func(entry):return entry.label)
	expect(labels.all(func(label):return label=="Gantry: Open hold-down hook"),"closed hooks offer Open: "+str(labels))
	# A stroke stopped while opening resumes only with the crane back on; the
	# other hooks wait for it.
	var secured: Dictionary=supports.capture()
	var opening: Dictionary=secured.duplicate(true);opening.jaws=[0.0,0.0,0.0,.6];opening.jaw_goals=[0.0,0.0,0.0,1.0];opening.moving=false
	supports.apply(opening)
	expect(supports.action_error("jaw:3")=="Reattach all four magnetic connectors first.","resuming an opening stroke needs the crane back on the hip")
	expect(supports.action_error("jaw:2")=="Resume the stopped hook at its handle.","the right fore hook waits for its stopped aft hook")
	opening.jaws=[0.0,0.0,0.0,.4];opening.jaw_goals=[0.0,0.0,0.0,0.0]
	supports.apply(opening)
	expect(supports.action_error("jaw:3").is_empty(),"a stopped closing stroke resumes without the crane: "+supports.action_error("jaw:3"))
	supports.apply(secured)
	game.set_paused(true)

func manual_checks() -> void:
	var page: Dictionary=game.runtime.definition("pelvis").manual[0]
	expect(page.goal=="Crane the hip onto the gantry and close its hooks.","the delivery page closes the hooks: "+str(page.goal))
	expect(page.objectives.back().get("command","")=="close_jaws" and supports.command_label("close_jaws")=="Close the hold-down hooks","its last objective closes the hold-down hooks")
