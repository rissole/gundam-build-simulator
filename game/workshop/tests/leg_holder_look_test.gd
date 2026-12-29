extends "res://tests/rig_support_chain_test.gd"
## The leg rig's holding equipment as drawn (scripts/leg_holder_look.gd: both
## strongbacks, both bay towers, the hip clamp, the joint braces), posed through
## every state the mechanisms reach, for both hands (STATES, BRACE_STROKES):
## 1. every piece still touches what carries it;
## 2. no drawn piece passes through a drawn piece of another group that moves
##    against it (FITS lists the sliding fits: rod in barrel, pin in bore);
## 3. none passes through the rig's or the hangar's solids (the cart, the
##    walkways, the gantry, the aprons) that its own member does not stand in;
## 4. none passes through the leg's drawn parts: the noses, the cup round the
##    ball, the braces along their strokes.
## The look moves nothing and adds no solid, so the poses are set directly.
const Look = preload("res://scripts/leg_holder_look.gd")
## Two drawn pieces may touch or sink this far.
const SINK := .002
## Sliding fits, by the piece ids' starts. A strut's root eye is round and turns
## 11 mm inside its lug, which the corners of its box don't.
const FITS := [["nose_stage","nose_stage"],["nose_stage","head_"],["nose_stage","strut_head_plate"],["nose_pin","nose_stage"],["nose_pin","pin_housing"],["nose_pin","head_"],["nose_pad","nose_stage"],
	["fold_rod","fold_barrel"],["fold_rod","crank_pin"],["fold_barrel","cylinder_base"],["strut_tongue","root_pin"],["strut_blade","root_pin"],["strut_tongue","lug_"],
	["guide_block","guide_"],["lift_nut","lift_screw"],["lock_","slew_"],["slew_rotor","slew_ring"],["lock_","carriage_"],
	["clamp_inner_mast","clamp_mast"],["clamp_inner_mast","clamp_deck"],["clamp_inner_mast","clamp_chassis"],["clamp_ram","ram_guide"],["cup_shell","cup_bearing"],["clamp_wheel","track_"],
	["shoe_rod","brace_sleeve"],["beam_guide","shoe_block"],["plunger","plunger_bush"],["plunger","shoe_bar"]]
## Drawn over a solid it belongs with: the beam's doublers lie on the cart's
## seats, the dock button's post goes through the base plate, the hip clamp's floor track is flush under the cart's wheels.
const StationTest = preload("res://tests/leg_station_look_test.gd")
const ON_SOLID := {"tower_conduit":["PostCollision"],"track_":["floor","CradleWheel"],"beam":["CradleSeat"],"tower_grout":["floor","PostCollision"],"tower_base":["floor","PostCollision"],"clamp_wheel":["floor"]}
const LYING := {"travel_z":14.5,"tilt_deg":0.0,"rise_m":0.0,"release":0.0,"headstock":0.0,"roll_height_m":0.0,"roll_deg":0.0,"gallery_l":0.0,"gallery_r":0.0}
var rail: Node
var cradle: Node3D
var braces: Node

func states() -> Array:
	var bay: float=rail.spec.bay_z
	var out: Array=[["lying at the station",{}],["walkways LOW",{"gallery_l":1.0,"gallery_r":1.0}],["walkways HIGH",{"gallery_l":2.0,"gallery_r":2.0}]]
	for travel in [.35,.7,.85,1.0]:out.append(["hip clamp at %.2f"%travel,{"headstock":travel}])
	out.append(["turnover, half rolled",{"headstock":1.0,"release":5.0,"roll_height_m":rail._lift_max(),"roll_deg":90.0}])
	for release in [3.0,3.5,4.0,4.5]:out.append(["released %.1f at the station"%release,{"headstock":1.0,"release":release}])
	for release in [3.5,4.0,4.5]:out.append(["released %.1f under the LOW walkways"%release,{"headstock":1.0,"release":release,"gallery_l":1.0,"gallery_r":1.0}])
	for z in [20.1,bay-1.5,bay-.5,bay-.05,bay]:out.append(["cart at z %.2f"%z,{"travel_z":z}])
	for tilt in [1.0,2.0,3.5,5.0,6.0,15.0,45.0,75.0,90.0]:out.append(["tilted %.0f"%tilt,{"travel_z":bay,"tilt_deg":tilt}])
	for rise in [.5,1.0]:out.append(["raised %.1f"%rise,{"travel_z":bay,"tilt_deg":90.0,"rise_m":rise*float(rail.spec.dock_rise)}])
	for release in [.5,1.0,1.5,2.0,2.5,3.0,3.25,3.5,4.0,4.5,5.0]:out.append(["released %.2f"%release,{"travel_z":bay,"tilt_deg":90.0,"rise_m":float(rail.spec.dock_rise),"release":release}])
	out.append(["folded, half down",{"travel_z":bay,"tilt_deg":45.0,"release":5.0}])
	out.append(["folded on the cart",{"travel_z":bay,"release":5.0}])
	return out

func run() -> void:
	game=await boot_workshop("left_leg_dock")
	await frames(3)
	rail=game.equipment.get_equipment("leg_rail");cradle=rail.layout.cradle
	braces=game.equipment.get_equipment("joint_restraints")
	var t0:=Time.get_ticks_msec()
	var fails: Dictionary={"carried":[],"crossing":[],"solid":[]}
	var seen: int=0
	for lane in ["left","right"]:
		for state in states():
			var at: Dictionary=rail._state()
			at.merge(LYING,true);at.merge(state[1],true)
			at.lane=lane;at.index_x=float(rail.spec.lanes[lane]) if at.travel_z!=LYING.travel_z else float(rail.spec.station_x)
			cradle.apply_geometry(cradle.geometry(rail.snapshot_pose(at)))
			Look.RigPanel.sync(rail)
			await frames(1)
			var title: String=lane+" "+str(state[0])
			var groups: Array=drawn_groups()+clamp_handles()
			for group in groups:seen+=group.size()
			for hit in crossing(groups,drawn_groups(station_nodes())):fails.crossing.append(title+": "+hit)
			for hit in into_solids(groups):fails.solid.append(title+": "+hit)
			kit_chains("leg_rig",[rail,cradle],title)
	rail._pose();await frames(1)
	expect(seen>10000,"the look draws its pieces in every state (%d read)"%seen)
	expect(fails.crossing.is_empty(),"no drawn piece passes through another moving group"+brief(fails.crossing))
	expect(fails.solid.is_empty(),"no drawn piece passes through the rig's or the hangar's solids"+brief(fails.solid))
	print("LEG_HOLDER_LOOK states %d ms"%(Time.get_ticks_msec()-t0));t0=Time.get_ticks_msec()
	await against_leg()
	print("LEG_HOLDER_LOOK leg %d ms"%(Time.get_ticks_msec()-t0))
	expect_shared()
	var passed=checks.all(func(check):return check.passed)
	print("LEG_HOLDER_LOOK ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

static func brief(list: Array) -> String:
	# One line per pair of pieces, with the first state it shows in.
	var pairs: Dictionary={}
	for line in list:
		var pair: String=str(line).get_slice(": ",1).get_slice(" by ",0)
		if not pairs.has(pair):pairs[pair]=line
	return "" if list.is_empty() else " (%d pairs): "%pairs.size()+"; ".join(pairs.values().slice(0,40))

## The rest of the leg rig's drawn structure (leg_station_look.gd).
func station_nodes() -> Array:
	var root: Node3D=cradle.station.root
	return root.find_children("*","Node3D",true,false)+[root]

## Each node's pieces as one group; a MultiMesh's instances are groups of one.
func drawn_groups(nodes: Array=[]) -> Array:
	var out: Array=[]
	if nodes.is_empty():
		nodes=cradle.holder_look.root.find_children("*","Node3D",true,false)+[cradle.holder_look.root]
	for node in nodes:
		if not node.has_meta("platform_kit_pieces") or not node.is_visible_in_tree():continue
		var group: Array=[]
		for piece in PlatformKit.pieces_of(node):
			var box:=obb(node.global_transform*piece.xf,piece.size)
			box.id=str(piece.id);box.hollow=piece.get("hollow",false);box.xf=node.global_transform*piece.xf;box.size=piece.size
			group.append(box)
			if node is MultiMeshInstance3D:out.append([box])
		if not node is MultiMeshInstance3D and not group.is_empty():out.append(group)
	return out

## Each strongback's clamp handle: its bracket, and its bar all the way round
## (it is thrown in whichever state its machine is in).
func clamp_handles() -> Array:
	var out: Array=[]
	for lane in ["left","right"]:
		var own=rail.kit.own["clamps_"+lane];var root: Transform3D=rail.kit.parts["clamps_"+lane].root.global_transform
		var swing: Array=[]
		for sample in own.swept():swing.append_array(sample)
		for parts in [own.bracket(),swing]:
			var group: Array=[]
			for part in parts:
				var box:=obb(root*part[2],part[1])
				box.id="handle_%s_%s"%[lane,str(part[0]).to_lower()];box.hollow=false;box.xf=root*part[2];box.size=part[1]
				group.append(box)
			out.append(group)
	return out

static func fits(a: String, b: String) -> bool:
	for fit in FITS:
		if a.begins_with(fit[0]) and b.begins_with(fit[1]) or b.begins_with(fit[0]) and a.begins_with(fit[1]):return true
	return false

## `rest` are groups to read against `groups` only, not against each other.
func crossing(groups: Array, rest: Array=[]) -> Array:
	var hits: Array=[]
	var bounds: Array=[]
	var mine:=groups.size();groups=groups+rest
	for group in groups:
		var all: AABB=group[0].aabb
		for box in group:all=all.merge(box.aabb)
		bounds.append(all)
	for i in mine:
		for j in range(i+1,groups.size()):
			if not bounds[i].intersects(bounds[j]):continue
			for p in groups[i]:
				if not p.aabb.intersects(bounds[j]):continue
				for q in groups[j]:
					if p.aabb.intersects(q.aabb) and not fits(p.id,q.id) and not p.hollow and not q.hollow and touching(p,q,-SINK):hits.append("%s through %s by up to %s"%[p.id,q.id,str(p.aabb.intersection(q.aabb).size.snappedf(.001))])
	return hits

## Solids a piece stands in, less its own member's and the braces', the leg
## (read by its triangles below) and what ON_SOLID allows.
func into_solids(groups: Array) -> Array:
	var skip: Array[RID]=[]
	for id in cradle.pieces:
		if Look.owns(id) and cradle.pieces[id].has("body"):skip.append(cradle.pieces[id].body.get_rid())
	for fixture in braces.fixtures:
		for piece in fixture.pieces:skip.append(piece.body.get_rid())
	for body in game.find_children("*","CollisionObject3D",true,false):
		if body.has_meta("assembly_id") or body.has_meta("instance_id") or body==game.player:skip.append(body.get_rid())
	var space: PhysicsDirectSpaceState3D=game.get_world_3d().direct_space_state
	var query:=PhysicsShapeQueryParameters3D.new();var shape:=BoxShape3D.new()
	query.shape=shape;query.collision_mask=PhysicsLayers.WORLD;query.exclude=skip
	var hits: Array=[]
	for group in groups:
		for box in group:
			shape.size=(box.h*2-Vector3.ONE*SINK*2).max(Vector3.ONE*.001)
			query.transform=Transform3D(Basis(box.a[0],box.a[1],box.a[2]),box.c)
			for hit in space.intersect_shape(query,8):
				var title: String=str(hit.collider.get_meta("layout_piece",hit.collider.get_meta("blockout_id",hit.collider.name)))
				var allowed:=false
				for id in ON_SOLID:
					if box.id.begins_with(id) and ON_SOLID[id].any(func(solid):return title.begins_with(solid)):allowed=true
				if not allowed:hits.append("%s in solid %s"%[box.id,title])
	return hits

# The leg --------------------------------------------------------------------
## The installed leg's visible triangles in its frame where the holder and the
## braces reach, by the cells of CELL metres they touch.
const CELL := .15
const REACH := AABB(Vector3(-.95,.25,-1.0),Vector3(1.9,9.6,1.6))
func leg_triangles(leg: Node3D) -> Dictionary:
	var inverse:=leg.global_transform.affine_inverse()
	var own: Array=[]
	for fixture in braces.fixtures:own.append_array(fixture.node.find_children("*","MeshInstance3D",true,false))
	var cells: Dictionary={};var seen: Dictionary={"count":0,"cells":cells,"ball":0.0}
	for mesh in leg.find_children("*","MeshInstance3D",true,false):
		if mesh.mesh==null or not mesh.is_visible_in_tree() or mesh in own:continue
		var pose: Transform3D=inverse*mesh.global_transform
		if not (pose*mesh.mesh.get_aabb()).intersects(REACH):continue
		var faces: PackedVector3Array=pose*mesh.mesh.get_faces()
		for t in range(0,faces.size(),3):
			var a: Vector3=faces[t];var b: Vector3=faces[t+1];var c: Vector3=faces[t+2]
			var lo:=a.min(b).min(c);var hi:=a.max(b).max(c)
			if hi.y>=float(rail.spec.headstock.cup.y[0]):
				for p: Vector3 in [a,b,c]:
					if p.y>=float(rail.spec.headstock.cup.y[0]):seen.ball=maxf(seen.ball,p.distance_to(Vector3(0,Look.BALL.x,0)))
			if lo.x>REACH.end.x or lo.y>REACH.end.y or lo.z>REACH.end.z or hi.x<REACH.position.x or hi.y<REACH.position.y or hi.z<REACH.position.z:continue
			seen.count+=1
			var tri: Array=[AABB(lo,hi-lo),a,b,c]
			var from:=Vector3i((lo/CELL).floor());var to:=Vector3i((hi/CELL).floor())
			for x in range(from.x,to.x+1):
				for y in range(from.y,to.y+1):
					for z in range(from.z,to.z+1):
						var cell:=Vector3i(x,y,z)
						if not cells.has(cell):cells[cell]=[]
						cells[cell].append(tri)
	return seen

## Whether a triangle reaches more than SINK into an oriented box.
func cuts(tri: Array, box: Transform3D, size: Vector3) -> bool:
	var inverse:=box.affine_inverse();var half:=size/2-Vector3.ONE*SINK
	var poly: Array=[inverse*tri[1],inverse*tri[2],inverse*tri[3]]
	for axis in 3:
		for side in [-1.0,1.0]:
			var out: Array=[]
			for i in poly.size():
				var p: Vector3=poly[i];var q: Vector3=poly[i-1]
				var p_in: bool=p[axis]*side<=half[axis];var q_in: bool=q[axis]*side<=half[axis]
				if p_in!=q_in:out.append(q.lerp(p,(side*half[axis]-q[axis])/(p[axis]-q[axis])))
				if p_in:out.append(p)
			poly=out
			if poly.is_empty():return false
	return true

func into_leg(groups: Array, leg: Node3D, triangles: Dictionary) -> Array:
	var inverse:=leg.global_transform.affine_inverse();var hits: Array=[]
	for group in groups:
		for box in group:
			if box.hollow or box.h.x<=SINK or box.h.y<=SINK or box.h.z<=SINK or box.id in hits:continue
			var pose: Transform3D=inverse*Transform3D(Basis(box.a[0],box.a[1],box.a[2]),box.c)
			var bounds: AABB=(pose*AABB(-box.h,box.h*2)).intersection(REACH)
			if bounds.size==Vector3.ZERO:continue
			if reaches(bounds,pose,box.h*2,triangles.cells):hits.append(box.id)
	return hits

func reaches(bounds: AABB, pose: Transform3D, size: Vector3, cells: Dictionary) -> bool:
	var from:=Vector3i((bounds.position/CELL).floor());var to:=Vector3i((bounds.end/CELL).floor())
	for x in range(from.x,to.x+1):
		for y in range(from.y,to.y+1):
			for z in range(from.z,to.z+1):
				for tri in cells.get(Vector3i(x,y,z),[]):
					if bounds.intersects(tri[0]) and cuts(tri,pose,size):return true
	return false

func against_leg() -> void:
	var leg: Node3D=game.runtime.node("left_leg")
	var triangles: Dictionary=leg_triangles(leg)
	expect(triangles.count>50000,"the installed leg's drawn parts are read (%d triangles)"%triangles.count)
	var hits: Array=[]
	for state in [["gripping",{}],["pins out",{"release":1.0}],["noses half in",{"release":2.0}],["noses in",{"release":3.0}],["half folded",{"release":4.0}],["folded",{"release":5.0}],
			["hip clamp coming in",{"headstock":.85}],["hip clamp closed",{"headstock":1.0}]]:
		var at: Dictionary=rail._state();at.merge(LYING,true);at.merge(state[1],true)
		cradle.apply_geometry(cradle.geometry(rail.snapshot_pose(at)))
		for hit in into_leg(drawn_groups(),leg,triangles):hits.append("%s: %s into the leg"%[state[0],hit])
	rail._pose()
	expect(hits.is_empty(),"the strongbacks and the hip clamp clear the leg's drawn parts"+brief(hits))
	# The cup is a shell of revolution: nothing of the ball is outside its bore.
	var ball: float=triangles.ball
	expect(ball>.4 and ball<=Look.BALL.y+.002,"the hip clamp's liner is drawn round the ball (%.3f m in %.3f m)"%[ball,Look.BALL.y+.014])
	# The braces along their strokes, both sides, and past each other.
	var into: Array=[];var across: Array=[];var loose: Array=[]
	var fixtures: Array=braces.fixtures.filter(func(fixture):return fixture.owner=="left_leg")
	front_clearance(fixtures)
	var was: Array=fixtures.map(func(fixture):return [fixture.progress,fixture.locked])
	expect(fixtures.size()==6 and fixtures.all(func(fixture):return fixture.node.get_parent()==leg),"all six braces are on the leg")
	for key in ["ankle","knee","beam"]:
		for others in [0.0,1.0]:
			for progress in [0.0,.2,.4,.5,.6,.7,.8,.9,.94,.96,.98,.99,1.0]:
				for fixture in fixtures:
					fixture.progress=progress if fixture.spec.key==key else others
					fixture.locked=fixture.progress==1.0;braces._pose(fixture)
				var groups: Array=[]
				for fixture in fixtures:groups.append_array(drawn_groups([fixture.node]+fixture.node.find_children("Rig_*","MeshInstance3D",true,false)))
				var title: String="%s at %.2f, the others %s"%[key,progress,"home" if others else "parked"]
				for hit in crossing(groups):across.append(title+": "+hit)
				for group in groups:
					for box in group:
						for fixture in fixtures:
							var handle: AABB=fixture.node.global_transform*braces.handle_box(fixture,fixture.progress).grow(-SINK)
							if box.aabb.grow(-SINK).intersects(handle):across.append("%s: %s through the %s handle"%[title,box.id,fixture.id])
				if others==0.0:
					for hit in into_leg(groups,leg,triangles):into.append("%s: %s into the leg"%[title,hit])
				loose.append_array(unjoined(fixtures,title))
	for i in fixtures.size():
		fixtures[i].progress=was[i][0];fixtures[i].locked=was[i][1];braces._pose(fixtures[i])
	expect(into.is_empty(),"the braces clear the leg along their strokes"+brief(into))
	expect(across.is_empty(),"the braces clear each other and their handles along their strokes"+brief(across))
	expect(loose.is_empty(),"every brace piece touches what carries it along its stroke"+brief(loose))

## LG-200 only goes on at the gantry, so it is absent from the fixture above.
## Sweep each incoming front face through the fixed and sliding solids,
## including the hand grips. The union covers every intervening shoe position.
func front_clearance(fixtures: Array) -> void:
	var boxes: Array=[]
	for fixture in fixtures:
		if fixture.spec.key!="beam":continue
		boxes.append(braces.handle_box(fixture,0).merge(braces.handle_box(fixture,1)))
		for piece in fixture.pieces:
			var swept: AABB
			for t in [0.0,1.0]:
				var at: Dictionary=braces._piece_pose(fixture,piece.spec,t)
				var box:=AABB(at.point-at.size/2,at.size)
				swept=box if t==0 else swept.merge(box)
			boxes.append(swept)
	expect(boxes.size()==16,"both beam braces have seven solids and one grip")
	const Models=preload("res://scripts/visual_models.gd")
	for id in ["LG-200","LG-260-A","LG-260-B","LG-310"]:
		var source: String="knee-left" if id=="LG-310" else "thigh-armour-left"
		var node: Dictionary=Models.model_node(Models.registry(),source,id+"__001")
		var points: PackedVector3Array=node.transform*node.mesh.get_faces()
		var hits: Array=[]
		for i in range(0,points.size(),3):
			var a:=points[i];var b:=points[i+1];var c:=points[i+2]
			var lo:=a.min(b).min(c);var hi:=a.max(b).max(c)
			if lo.y>6.0 or hi.y<5.55:continue
			var tri: Array=[AABB(lo,hi-lo),a,b,c]
			for box: AABB in boxes:
				var sweep:=box.expand(box.end+Vector3.BACK)
				if sweep.intersects(tri[0]) and cuts(tri,Transform3D(Basis.IDENTITY,sweep.get_center()),sweep.size):
					hits.append(box)
		expect(points.size()>0 and hits.is_empty(),id+" clears both beam braces from the front, parked through locked: "+str(hits.slice(0,2)))

## Brace pieces that do not touch their carrier on the same side of the leg.
func unjoined(fixtures: Array, title: String) -> Array:
	var out: Array=[]
	for key in ["ankle","knee","beam"]:
		var boxes: Array=[]
		for fixture in fixtures:
			if fixture.spec.key==key:boxes.append_array(_kit_pieces([fixture.node]))
		for box in boxes:
			if box.carried_by!="host" and not boxes.any(func(other):return other.id==box.carried_by and touching(box,other,KIT_TOUCH)):out.append("%s: %s %s off its carrier %s"%[title,key,box.id,box.carried_by])
	return out

## Both hands draw the same meshes, and the whole look stays within its budget.
func expect_shared() -> void:
	var nodes: Dictionary=cradle.holder_look._nodes
	expect(nodes.beam_L.mesh==nodes.beam_R.mesh and nodes.strut_L_shin.mesh==nodes.strut_R_fork.mesh,"both hands' strongbacks draw the same meshes")
	var screws: MultiMeshInstance3D=nodes.screws
	var note: String=StationTest.thread_rides(screws.multimesh.mesh,.024*1.25,Look.SCREW_LEAD,Look.screw_turn.bind(Look.SCREW_LEAD))
	expect(note.is_empty(),"the towers' lead screws turn in their nuts as the carriage climbs"+note)
	for lane in ["left","right"]:
		var post: float=(rail.kit.parts["tower_"+lane].post as Node3D).global_position.z-float(rail.spec.towers.base_z[0])
		expect(absf(post-Look.RigPanel.TOWER_POST)<.002,"the %s dock button's post stands at TOWER_POST (%.4f)"%[lane,post])
	var calls:=0;var triangles:=0;var by_name: Dictionary={}
	var drawn: Array=cradle.holder_look.root.find_children("*","GeometryInstance3D",true,false)
	for fixture in braces.fixtures:
		if fixture.owner=="left_leg":drawn.append_array(fixture.node.find_children("Rig_*","MeshInstance3D",true,false))
	for node in drawn:
		if not node.is_visible_in_tree():continue
		var mesh: Mesh=node.multimesh.mesh if node is MultiMeshInstance3D else node.mesh
		var count: int=mesh.get_faces().size()/3*(node.multimesh.instance_count if node is MultiMeshInstance3D else 1)
		calls+=1;triangles+=count
		var title: String=str(node.name).rstrip("0123456789")
		by_name[title]=[by_name.get(title,[0,0])[0]+1,by_name.get(title,[0,0])[1]+count]
	print("LEG_HOLDER_LOOK_COST ",JSON.stringify(by_name)," braces locked: ",braces.fixtures.map(func(fixture):return fixture.locked).count(true))
	expect(calls<=40 and triangles<=55000,"the holding equipment stays in its budget (%d draws, %d triangles)"%[calls,triangles])
