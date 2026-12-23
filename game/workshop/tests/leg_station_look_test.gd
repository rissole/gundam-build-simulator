extends "res://tests/kit/harness.gd"
## The leg rig's drawn station (scripts/leg_station_look.gd: foot clamp, table,
## walkways, leg cart) in every state of its machines, from the stage where the
## left leg lies clamped on it:
## 1. No drawn piece passes through a piece of another moving group, the leg
##    and its foot, the sole pallet, the foot rig or the other drawn members of
##    the rig (strongbacks, hip clamp, bay towers): 1 mm at most, as oriented
##    boxes. NESTED lists the only pairs that share space by design.
## 2. The drawing follows the solids: table, cart, carriage, fork tips, decks.
## 3. A latch bolt stands across each slot exactly while a pallet's pin is in it.
## 4. The blocks drawn for the levers meet their valve blocks.
## 5. The budget: 40k triangles in 30 draw calls.
## 6. A cued stop's ghost copies the drawn part and stands at the stop.
const Chain = preload("res://tests/rig_support_chain_test.gd")
const RigPanel = preload("res://scripts/leg_rig_panel.gd")
const DEPTH := .001
const TRIANGLES := 40000
const DRAWS := 30
## Pairs of one mechanism that share space: telescoping stages in their
## sleeves, the nuts round the lead screws, a drop bar's hinge in the rail post
## it hangs on.
const NESTED := [["_ram0_","_ram0_"],["_ram1_","_ram1_"],["lead_screw_","carriage_bronze_"],
	["_endbar","_outer_post0"],["_endbar","_outer_rail110"],["_headbar","_stair_toppost"],["_headbar","_stair_rail"]]
var game: Node
var rail: Node
var carrier: Node
var station: RefCounted
var groups: Array=[]
var others: Array=[]

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game=await boot_workshop("left_leg_dock")
	await frames(3)
	rail=game.equipment.get_equipment("leg_rail");carrier=game.equipment.get_equipment("foot_carrier")
	station=rail.layout.cradle.station
	groups=_groups(station.root,[])
	others=_groups(carrier,[])
	others.append_array(_groups(rail.layout.cradle,[station.root]))
	budget()
	seats()
	ghosts()
	var s: Dictionary=rail.spec
	var pieces:=0
	for g in groups:pieces+=g.pieces.size()
	expect(pieces>=600 and groups.size()>=20 and others.size()>=5,"the station's %d pieces in %d groups, %d other drawn groups"%[pieces,groups.size(),others.size()])
	# The leg clamped on the fork, as the stage leaves it, and what may move round it.
	check("the leg clamped at the station",{})
	for value in [0.0,.5,1.0]:check("walkways at %.1f beside the leg"%value,{"gallery_l":value,"gallery_r":value})
	rail.tail_quill=.25;check("the fork at HOLD with the pallet",{})
	expect(_latches()==1.0,"the latch bolts stand behind the held pallet's pins")
	var home: Dictionary={"gallery_l":0.0,"gallery_r":0.0}
	for lane in ["left","right"]:
		for z in [float(s.home_z),lerpf(s.home_z,s.bay_z,.5),float(s.bay_z)]:
			check("the leg cart in the %s lane at %.1f"%[lane,z],home.merged({"index_x":float(s.lanes[lane]),"travel_z":z}))
	home.merge({"index_x":float(s.station_x),"travel_z":float(s.home_z)})
	# Turned over on the heads (parked, but its code can run).
	check("lifted and rolled 45",home.merged({"release":5.0,"roll_height_m":1.25,"roll_deg":45.0}))
	check("rolled 90",{"roll_deg":90.0});check("rolled 180",{"roll_deg":180.0})
	# No leg on the rig: the bare fork, table and walkways through their travel.
	home.merge({"release":0.0,"roll_height_m":0.0,"roll_deg":0.0,"tail_latched":false,"engaged":false})
	for value in [0.0,.25,.5,.75,1.0]:check("the carriage at %.2f of its travel, fork open"%value,home.merged({"tail_carriage":value,"tail_quill":0.0}),false)
	expect(_latches()==0.0,"the latch bolts are drawn back with no pallet in the fork")
	for x in [float(s.lanes.left),float(s.station_x),lerpf(s.station_x,s.lanes.parking,.5),float(s.lanes.parking)]:
		check("the table at %.1f"%x,{"index_x":x},false)
	rail.index_x=float(s.station_x)
	for value in [1.0,1.05,1.5,2.0]:check("walkways at %.2f"%value,{"gallery_l":value,"gallery_r":value},false)
	for value in [1.0,3.0,4.0,5.0]:check("clamps at release %.0f"%value,{"gallery_l":0.0,"gallery_r":0.0,"release":value},false)
	# The foot rig brings the pallet: along its route, turned, seated, backed off.
	var was: Array=[carrier.path,carrier.withdrawal,carrier.park]
	for quill in [0.0,.85]:
		for step in ([1.0,1.5,2.0,2.5,3.0] if quill==0 else [3.0]):
			for back in ([0.0] if step<3 else [0.0,.5,1.0]):
				if quill>0 and back>0:continue
				carrier.path=step;carrier.withdrawal=back;carrier.park=0.0;carrier._pose()
				check("the foot rig at %.1f, back %.1f, fork at %.2f"%[step,back,quill],{"release":5.0,"tail_carriage":0.0 if step>=3 else 1.0,"tail_quill":quill},false)
	carrier.path=was[0];carrier.withdrawal=was[1];carrier.park=was[2];carrier._pose()
	var passed=checks.all(func(c):return c.passed)
	print("LEG_STATION_LOOK ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## Pose the rig (and the leg on it), then judge every group against every
## other. `robot`: whether the leg is on the rig here.
func check(when: String, values: Dictionary, robot := true) -> void:
	for key in values:rail.set(key,values[key])
	rail._pose()
	var mine: Array=_live(groups);var rest: Array=_live(others)
	rest.append(_group("solids",_members()))
	if robot:rest.append(_group("leg",_robot()))
	var hits: Dictionary={}
	for i in mine.size():
		for j in range(i+1,mine.size()):_judge(mine[i],mine[j],hits)
		for other in rest:_judge(mine[i],other,hits)
	var lines: Array=hits.keys();lines.sort_custom(func(a,b):return hits[a]>hits[b])
	expect(hits.is_empty(),"%s: no drawn piece passes through another%s"%[when,"" if hits.is_empty() else ": "+"; ".join(lines.slice(0,8).map(func(k):return "%s %.3f"%[k,hits[k]]))])
	follows(when)

func _judge(p: Dictionary, q: Dictionary, hits: Dictionary) -> void:
	if not p.aabb.intersects(q.aabb):return
	var near: Array=q.boxes.filter(func(b):return b.aabb.intersects(p.aabb))
	if near.is_empty():return
	for a in p.boxes:
		if not a.aabb.intersects(q.aabb):continue
		for b in near:
			if a.by==b.id or b.by==a.id or _nested(a.id,b.id):continue
			var d: float=sunk(a,b)
			if d>DEPTH:hits["%s in %s"%[a.id,b.id]]=maxf(d,hits.get("%s in %s"%[a.id,b.id],0.0))

static func _nested(a: String, b: String) -> bool:
	return NESTED.any(func(pair):return (a.contains(pair[0]) and b.contains(pair[1])) or (b.contains(pair[0]) and a.contains(pair[1])))

## How far two oriented boxes reach into each other: the least overlap over
## the separating axes, 0 when they are apart.
static func sunk(p: Dictionary, q: Dictionary) -> float:
	if not p.aabb.intersects(q.aabb):return 0.0
	var axes: Array=p.a.duplicate();axes.append_array(q.a)
	for i in 3:
		for j in 3:
			var cross: Vector3=p.a[i].cross(q.a[j])
			if cross.length_squared()>1e-6:axes.append(cross.normalized())
	var least:=INF;var d: Vector3=q.c-p.c
	for axis: Vector3 in axes:
		if axis==Vector3.ZERO:continue
		var reach:=0.0
		for i in 3:reach+=absf(p.a[i].dot(axis))*p.h[i]+absf(q.a[i].dot(axis))*q.h[i]
		least=minf(least,reach-absf(d.dot(axis)))
		if least<=0:return 0.0
	return least

## Nodes under `root` that carry kit pieces, less those under `skip`.
func _groups(root: Node, skip: Array) -> Array:
	var out: Array=[]
	for node in [root]+root.find_children("*","Node3D",true,false):
		if node.has_meta("platform_kit_pieces") and not skip.any(func(s):return s==node or s.is_ancestor_of(node)):out.append({"node":node,"pieces":node.get_meta("platform_kit_pieces")})
	return out

func _live(from: Array) -> Array:
	var out: Array=[]
	for g in from:
		if not g.node.is_visible_in_tree():continue
		var boxes: Array=[]
		for piece in g.node.get_meta("platform_kit_pieces"):
			var box: Dictionary=Chain.obb(g.node.global_transform*piece.xf,piece.size)
			box.id=str(piece.id);box.by=str(piece.carried_by);boxes.append(box)
		out.append(_group(str(g.node.name),boxes))
	return out

static func _group(title: String, boxes: Array) -> Dictionary:
	var all: AABB=AABB() if boxes.is_empty() else boxes[0].aabb
	for box in boxes:all=all.merge(box.aabb)
	return {"name":title,"boxes":boxes,"aabb":all}

## The rig's members that are drawn as their own solids (the pallet and what
## has no look yet), as leg_cradle.gd shows them.
func _members() -> Array:
	var out: Array=[]
	for id in rail.layout.cradle.pieces:
		var visual: MeshInstance3D=rail.layout.cradle.pieces[id].visual
		if not visual.is_visible_in_tree():continue
		var box: Dictionary=Chain.obb(visual.global_transform,Vector3.ONE);box.id=str(id);box.by="";out.append(box)
	return out

func _robot() -> Array:
	var out: Array=[]
	for body in game.find_children("*","CollisionObject3D",true,false):
		if not body.has_meta("assembly_id") or str(game.model.top_level(str(body.get_meta("assembly_id"))))!="left_leg":continue
		for child in body.get_children():
			if not child is CollisionShape3D or child.disabled or child.shape==null:continue
			var bounds: AABB=child.shape.get_debug_mesh().get_aabb()
			var box: Dictionary=Chain.obb(child.global_transform*Transform3D(Basis.IDENTITY,bounds.get_center()),bounds.size)
			box.id="%s/%s"%[body.get_meta("assembly_id"),body.name];box.by="";out.append(box)
	return out

func _latches() -> float:return station._latched

## The drawn parts stand where their solids do.
func follows(when: String) -> void:
	var pieces: Dictionary=rail.layout.cradle.pieces;var off: Array=[]
	var b: Dictionary=rail.spec.holder.bogie
	for pair in [["table",station.table.global_position.x,pieces.TransferTable.body.global_position.x],
			["cart x",station.cart.global_position.x,(pieces.CradleBogie_1.body.global_position.x+pieces["CradleBogie_-1"].body.global_position.x)/2],
			["cart z",station.cart.global_position.z+(float(b.z[0])+float(b.z[1]))/2,pieces.CradleBogie_1.body.global_position.z],
			["carriage",station.carriage.global_position.y,pieces.TailstockCarriage.body.global_position.y],
			["left deck",station.walkways[-1].deck.global_position.y,pieces.GalleryL_Deck.body.global_position.y+float(rail.spec.galleries.thickness)/2],
			["right deck",station.walkways[1].deck.global_position.y,pieces.GalleryR_Deck.body.global_position.y+float(rail.spec.galleries.thickness)/2]]:
		if absf(pair[1]-pair[2])>.001:off.append("%s %.3f"%[pair[0],pair[1]-pair[2]])
	# A tip's box and its solid end at the same place.
	for piece in station.slides.get_meta("platform_kit_pieces"):
		if piece.id!="slide_cheek_e":continue
		var end: Vector3=station.slides.global_transform*(piece.xf*Vector3(0,0,piece.size.z/2))
		var solid: Transform3D=pieces.TailstockArm_1.body.global_transform
		if absf((solid.affine_inverse()*end).y-pieces.TailstockArm_1.shape.shape.size.y/2)>.001:off.append("fork tip")
	if not off.is_empty():expect(false,when+": the drawing left its solids: "+", ".join(off))

## The lift's shelf, the clamp levers' seats and the walkway levers' blocks end
## where the handles' valve blocks begin.
func seats() -> void:
	var kit=rail.kit
	expect(absf(kit.parts.lift.wedge.position.y-RigPanel.LIFT_SEAT)<.002,"the lift's shelf meets its valve block (%.4f)"%kit.parts.lift.wedge.position.y)
	for lane in ["left","right"]:
		expect(absf(kit.parts["clamps_"+lane].wedge.position.y-RigPanel.CLAMP_SEAT)<.002,"the %s leg clamps' seat meets its valve block"%lane)
	for id in ["walkway_l","walkway_r"]:
		var under: AABB=kit.parts[id].under;var seat: Array=RigPanel.WALKWAY_SEAT[-1 if id=="walkway_l" else 1]
		expect(absf(under.position.y-seat[2])<.002 and Vector2(under.get_center().x-seat[0],under.get_center().z-seat[1]).length()<.002,id+"'s block stands under its gate box "+str(under))

## The carriage, the fork and a walkway deck cued to their next stops.
func ghosts() -> void:
	var guide=game.manual_control_guidance;var was: Array=[guide.machine,guide.objective]
	var spec: Dictionary=rail.spec
	for cue in [["carriage:raise",station.carriage,Vector3(0,float(spec.tailstock.parked_axis)-float(spec.lying_y),0)],
			["support:open",station.slides,Vector3(0,0,float(spec.tailstock.quill.open)-rail.tail_quill)],
			["gallery_l:high",station.walkways[-1].deck,Vector3(0,float(spec.galleries.heights[2])-station.walkways[-1].deck.global_position.y,0)]]:
		guide.machine=rail;guide.objective={"command":cue[0]};rail._refresh()
		var moved: Vector3=rail.ghost.global_position-cue[1].global_position
		expect(rail.ghost.visible and rail.ghost.get_child_count()>0 and moved.distance_to(cue[2])<.002,"%s: the ghost copies the drawn part at its stop, %s away"%[cue[0],str(moved)])
	guide.machine=was[0];guide.objective=was[1];rail._refresh()

func budget() -> void:
	var triangles:=0;var draws:=0
	for node in station.root.find_children("*","GeometryInstance3D",true,false):
		var mesh: Mesh=node.multimesh.mesh if node is MultiMeshInstance3D else node.mesh
		var count: int=node.multimesh.instance_count if node is MultiMeshInstance3D else 1
		for k in mesh.get_surface_count():
			var indexed: int=mesh.surface_get_array_index_len(k)
			var n: int=(indexed if indexed>0 else mesh.surface_get_array_len(k))/3*count
			triangles+=n;draws+=1
			print("LEG_STATION %s/%s %d"%[node.get_parent().name,node.name,n])
	expect(triangles<=TRIANGLES and draws<=DRAWS,"the station draws %d triangles in %d calls (budget %d in %d)"%[triangles,draws,TRIANGLES,DRAWS])
