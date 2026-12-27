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
## 6. The lead screws' thread stays in the nut: its crests rise and fall with
##    the carriage.
## 7. No piece passes through a control's drawn handle but those it is bolted
##    to or plugged into (MOUNTS), each lever thrown both ways.
## leg_station_look_right_test reads the states with a leg on the rig again,
## with the right leg.
## 8. A cued stop's ghost copies the drawn part and stands at the stop.
const Chain = preload("res://tests/rig_support_chain_test.gd")
const RigPanel = preload("res://scripts/leg_rig_panel.gd")
const DEPTH := .001
## Control -> the pieces it is mounted on: the lift chain's bracket bolted to its
## bevel box, the gate boxes let into their blocks (the lever's tail swings
## inside), the drive bar's post bolted to the step's crosshead, the clamp
## handles' hoses in the beam's couplings, the dock buttons' posts standing on the floor through the base plates,
## with the conduit clipped to the post and entering the button's seat from below.
const MOUNTS := [["lift","chain_box"],["walkway_l","GalleryL_lever_block"],["walkway_r","GalleryR_lever_block"],
	["cart","step_head"],["clamps_left","coupling"],["clamps_right","coupling"],
	["tower_left","tower_grout"],["tower_left","tower_base"],["tower_left","tower_conduit_0"],["tower_left","tower_conduit_band"],
	["tower_right","tower_grout"],["tower_right","tower_base"],["tower_right","tower_conduit_0"],["tower_right","tower_conduit_band"]]
const TRIANGLES := 40000
const DRAWS := 30
## Pairs of one mechanism that share space: telescoping stages in their
## sleeves, the nuts round the lead screws, the railing let into a knee ram's
## mast, a drop bar's hinge in the rail post it hangs on.
const NESTED := [["_ram0_","_ram0_"],["_ram1_","_ram1_"],["lead_screw_","carriage_bronze_"],["lead_screw_","carriage_barrel_"],
	["_outer_post2","knee_ram_Mast"],["_outer_rail","knee_ram_Mast"],["_outer_toe","knee_ram_Mast"],
	["_endbar","_outer_post0"],["_endbar","_outer_rail110"],["_headbar","_stair_toppost"],["_headbar","_stair_rail"]]
var game: Node
var rail: Node
var carrier: Node
var station: RefCounted
var groups: Array=[]
var others: Array=[]

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game=await boot_workshop(side()+"_leg_dock")
	await frames(3)
	rail=game.equipment.get_equipment("leg_rail");carrier=game.equipment.get_equipment("foot_carrier")
	station=rail.layout.cradle.station
	groups=_groups(station.root,[])
	others=_groups(carrier,[])
	others.append_array(_groups(rail.layout.cradle,[station.root]))
	if side()=="left":
		budget()
		seats()
		ghosts()
		threads()
	else:expect(rail.active_assembly=="right_leg" and not _robot().is_empty(),"the right leg lies on the rig (%d boxes)"%_robot().size())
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
	if side()=="right":
		finish();return
	# No leg on the rig: the bare fork, table and walkways through their travel.
	home.merge({"release":0.0,"roll_height_m":0.0,"roll_deg":0.0,"tail_latched":false,"engaged":false})
	for value in [0.0,.25,.5,.75,1.0]:check("the carriage at %.2f of its travel, fork open"%value,home.merged({"tail_carriage":value,"tail_quill":0.0}),false)
	expect(_latches()==0.0,"the latch bolts are drawn back with no pallet in the fork")
	# Along its whole run, with the foot rig's guide ends over the table lever's
	# duct on their way to parking.
	var over: float=RigPanel.TABLE_POST.x
	var stops: Array=[float(s.lanes.left),float(s.station_x),over-.62,over,over+.62,float(s.lanes.parking)]
	for k in 16:stops.append(lerpf(s.lanes.left,s.lanes.parking,(k+.5)/16))
	for x in stops:check("the table at %.2f"%x,{"index_x":x},false)
	rail.index_x=float(s.station_x)
	for value in [1.0,1.05,1.5,2.0]:check("walkways at %.2f"%value,{"gallery_l":value,"gallery_r":value},false)
	# The struts fold past the deck's edge. The retracted noses' undrawn solids
	# reach into the deck on the way; the drawn noses close inside their heads.
	for walk in [1.0,0.0]:
		for value in [1.0,2.0,3.0,3.5]+range(20).map(func(k):return 4.0+k*.05)+[5.0]:check("walkways at %.0f, clamps at release %.2f"%[walk,value],{"gallery_l":walk,"gallery_r":walk,"release":value},false)
	handles("at home",{})
	handles("carriage down, fork open",{"tail_carriage":0.0,"tail_quill":0.0})
	handles("fork at HOLD, walkways between stops",{"tail_quill":.25,"gallery_l":.5,"gallery_r":1.5})
	handles("fork engaged, walkways LOW",{"tail_quill":.85,"gallery_l":1.0,"gallery_r":1.0})
	handles("carriage half way, walkways HIGH",{"tail_carriage":.5,"tail_quill":0.0,"gallery_l":2.0,"gallery_r":2.0})
	for lane in ["left","right"]:
		for z in [float(s.home_z),lerpf(s.home_z,s.bay_z,.5),float(s.bay_z)]:handles("cart in the %s lane at %.1f"%[lane,z],{"tail_carriage":1.0,"gallery_l":0.0,"gallery_r":0.0,"index_x":float(s.lanes[lane]),"travel_z":z})
	for x in stops:handles("table at %.2f"%x,{"index_x":x,"travel_z":float(s.home_z)})
	rail.index_x=float(s.station_x)
	# The foot rig brings the pallet: along its route, turned, seated, backed off.
	var was: Array=[carrier.path,carrier.withdrawal,carrier.park]
	for quill in [0.0,.85]:
		for step in ([1.0,1.5,2.0,2.5,3.0] if quill==0 else [3.0]):
			for back in ([0.0] if step<3 else [0.0,.5,1.0]):
				if quill>0 and back>0:continue
				carrier.path=step;carrier.withdrawal=back;carrier.park=0.0;carrier._pose()
				check("the foot rig at %.1f, back %.1f, fork at %.2f"%[step,back,quill],{"release":5.0,"tail_carriage":0.0 if step>=3 else 1.0,"tail_quill":quill},false)
	carrier.path=was[0];carrier.withdrawal=was[1];carrier.park=was[2];carrier._pose()
	finish()

func side() -> String:return "left"

func finish() -> void:
	var passed=checks.all(func(c):return c.passed)
	print("LEG_STATION_LOOK","_RIGHT " if side()=="right" else " ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## Pose the rig (and the leg on it), then judge every group against every
## other. `robot`: whether the leg is on the rig here.
func check(when: String, values: Dictionary, robot := true) -> void:
	for key in values:rail.set(key,values[key])
	rail._pose()
	var mine: Array=_live(groups);var rest: Array=_live(others)
	rest.append(_group("solids",_members()))
	rest.append(_group("knee rams",_rams()))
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
		for piece in Chain.PlatformKit.pieces_of(g.node):
			var box: Dictionary=Chain.obb(g.node.global_transform*piece.xf,piece.size)
			box.id=str(piece.id);box.by=str(piece.carried_by);boxes.append(box)
		out.append(_group(str(g.node.name),boxes))
	return out

static func _group(title: String, boxes: Array) -> Dictionary:
	var all: AABB=AABB() if boxes.is_empty() else boxes[0].aabb
	for box in boxes:all=all.merge(box.aabb)
	return {"name":title,"boxes":boxes,"aabb":all}

## The knee rams' davits folded over the walkways (knee_ram.gd), by kit node.
func _rams() -> Array:
	var out: Array=[]
	for mesh: MeshInstance3D in game.equipment.get_equipment("knee_ram").find_children("*","MeshInstance3D",true,false):
		if not mesh.is_visible_in_tree() or mesh.mesh==null or Chain._overlay(mesh):continue
		var aabb: AABB=mesh.mesh.get_aabb()
		var box: Dictionary=Chain.obb(mesh.global_transform*Transform3D(Basis.IDENTITY,aabb.get_center()),aabb.size)
		box.id="knee_ram_"+str(mesh.name);box.by="";out.append(box)
	return out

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
		if not body.has_meta("assembly_id") or str(game.model.top_level(str(body.get_meta("assembly_id"))))!=side()+"_leg":continue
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

## The lift chain's bevel box and the walkway levers' blocks end
## where the handles' valve blocks begin.
func seats() -> void:
	var kit=rail.kit
	var wheel: Vector3=kit.parts.lift.root.global_position
	var box: Array=groups.filter(func(g):return str(g.node.name)=="Portal")[0].pieces.filter(func(p):return p.id=="chain_box")
	var face: AABB=box[0].xf*AABB(-box[0].size/2,box[0].size)
	expect(absf(wheel.z-kit.OWN.chain.CHAIN_OUT-face.end.z)<.002 and wheel.x>face.position.x and wheel.x<face.end.x and wheel.y>face.position.y and wheel.y<face.end.y,"the lift chain's bracket meets its bevel box %s %s"%[wheel,face])
	for id in ["walkway_l","walkway_r"]:
		var under: AABB=kit.parts[id].under;var seat: Array=RigPanel.WALKWAY_SEAT[-1 if id=="walkway_l" else 1]
		expect(absf(under.position.y-seat[2])<.002 and Vector2(under.get_center().x-seat[0],under.get_center().z-seat[1]).length()<.002,id+"'s block stands under its gate box "+str(under))

func threads() -> void:
	var note:=thread_rides(station.screws.multimesh.mesh,float(station.SCREW.r)*1.25,station.SCREW.lead,station.screw_turn)
	expect(note.is_empty(),"the lead screws' thread moves with the carriage"+note)

## A lead screw's crests, read from the drawn mesh at two carriage heights: at
## any one bearing they must move exactly as far as the carriage. Empty, or what
## was found.
static func thread_rides(mesh: Mesh, crest: float, lead: float, turned: Callable) -> String:
	var points: PackedVector3Array=mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX]
	var rows:=func(axis: float) -> Array:
		var turn: Basis=turned.call(axis);var found: Dictionary={}
		for p in points:
			if absf(Vector2(p.x,p.y).length()-crest)>.0005:continue
			var at: Vector3=turn*p
			# The height of this thread edge at bearing 0, within one lead.
			found[snappedf(fposmod(at.y-lead*atan2(-at.z,at.x)/TAU,lead),.0005)]=true
		return found.keys()
	var low: Array=rows.call(2.35);var high: Array=rows.call(2.35+lead*.2)
	low.sort();high.sort()
	var near:=func(value: float, among: Array) -> bool:return among.any(func(v):return minf(fposmod(v-value,lead),fposmod(value-v,lead))<.0011)
	if low.size() in [2,3,4] and low.all(func(v):return near.call(v+lead*.2,high)) and not low.all(func(v):return near.call(v-lead*.2,high)):return ""
	return ": %s, %.3f m up %s"%[str(low),lead*.2,str(high)]

var _handle_faces: Dictionary={}
## Every drawn handle mesh against every drawn piece, its levers at rest and
## thrown both ways.
func handles(when: String, values: Dictionary) -> void:
	for key in values:rail.set(key,values[key])
	rail._pose()
	var hits: Dictionary={};var count:=0
	for thrown in [0.0,-1.0,1.0]:
		var held: Dictionary={}
		for id in rail.kit.specs:
			var spec: Dictionary=rail.kit.specs[id];var arm: Node3D=rail.kit.parts[id].get("arm")
			if arm==null or not str(spec.type) in ["jog","selector"]:continue
			held[arm]=arm.basis
			var reach: float=float(spec.throw) if spec.type=="jog" else float(spec.notches[-1].angle)
			if thrown!=0:arm.basis=Basis(Vector3.BACK,-deg_to_rad(thrown*reach))
			if rail.kit.parts[id].has("lower"):
				var linked: Node3D=rail.kit.parts[id].lower.arm
				held[linked]=linked.basis
				linked.basis=arm.basis
		var mine: Array=_live(groups)+_live(others)
		for id in rail.kit.parts:
			for mesh in _handle_meshes(rail.kit.parts[id]):
				count+=1
				if not _handle_faces.has(mesh.mesh):_handle_faces[mesh.mesh]=mesh.mesh.get_faces()
				var bounds: AABB=mesh.mesh.get_aabb()
				var box: Dictionary=Chain.obb(mesh.global_transform*Transform3D(Basis.IDENTITY,bounds.get_center()),bounds.size)
				for g in mine:
					if not g.aabb.intersects(box.aabb):continue
					for piece in g.boxes:
						if sunk(piece,box)<=DEPTH:continue
						var key: String="%s in %s"%[piece.id,id]
						if hits.has(key) or MOUNTS.any(func(m):return id==m[0] and str(piece.id)==m[1]):continue
						if _pierced(piece,mesh.global_transform,_handle_faces[mesh.mesh]):hits[key]=true
		for arm in held:arm.basis=held[arm]
	expect(count>=30 and hits.is_empty(),"%s: no drawn piece passes through a handle, thrown either way (%d meshes) %s"%[when,count,str(hits.keys().slice(0,12))])

func _handle_meshes(record: Dictionary) -> Array:
	var root: Node3D=record.root
	return ([root]+root.find_children("*","MeshInstance3D",true,false)).filter(func(m):return m is MeshInstance3D and m.mesh!=null and m.is_visible_in_tree() and not m.has_meta("pickup_outline"))

## A triangle reaches more than DEPTH inside the piece's box.
static func _pierced(piece: Dictionary, xf: Transform3D, faces: PackedVector3Array) -> bool:
	var frame:=Transform3D(Basis(piece.a[0],piece.a[1],piece.a[2]),piece.c).affine_inverse()*xf
	var h:=Vector3(piece.h[0],piece.h[1],piece.h[2])-Vector3.ONE*DEPTH
	if minf(h.x,minf(h.y,h.z))<=0:return false
	for t in range(0,faces.size(),3):
		var polygon: Array=[frame*faces[t],frame*faces[t+1],frame*faces[t+2]]
		for axis in 3:
			for way in [1.0,-1.0]:
				if polygon.is_empty():break
				var kept: Array=[]
				for i in polygon.size():
					var p: Vector3=polygon[i];var q: Vector3=polygon[i-1]
					var dp: float=h[axis]-way*p[axis];var dq: float=h[axis]-way*q[axis]
					if (dp>=0)!=(dq>=0):kept.append(q.lerp(p,dq/(dq-dp)))
					if dp>=0:kept.append(p)
				polygon=kept
		if not polygon.is_empty():return true
	return false

## The carriage, the fork and a walkway deck cued to their next stops.
func ghosts() -> void:
	var guide=game.manual_control_guidance;var was: Array=[guide.machine,guide.objective]
	var spec: Dictionary=rail.spec
	for cue in [["carriage:raise",station.carriage,Vector3(0,float(spec.tailstock.parked_axis)-float(spec.lying_y),0)],
			["support:open",station.slides,Vector3(0,0,float(spec.tailstock.quill.open)-rail.tail_quill)],
			["gallery_l:high",station.walkways[-1].deck,Vector3(0,rail.gallery_high()-station.walkways[-1].deck.global_position.y,0)]]:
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
