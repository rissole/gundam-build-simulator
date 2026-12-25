extends "res://tests/rig_support_chain_test.gd"
## The hip rig as drawn (scripts/hip_rig_look.gd: the heavy module rig, keel
## drawer, both socket stands and the heavy-part rack), posed through every
## state its mechanisms reach:
## 1. every piece still touches what carries it;
## 2. no drawn piece passes through a drawn piece of another group that moves
##    against it (FITS lists the sliding fits), a gallery, or a drawn handle
##    (MOUNTS lists what each handle is bolted to);
## 3. no drawn piece passes through the robot, read by its drawn triangles: a
##    full socket on each stand at every 5° of its turn and lifted out, the keel
##    along the drawer, the rack's three loads;
## 4. no two drawn faces lie in one plane, facing the same way (they flicker);
## 5. both stands share their meshes, and the rig stays in its budget.
## Here from the hip build's first stage; hip_rig_look_built_test reads the rig
## against the built hip. The look moves nothing, so poses are set directly.
const Look = preload("res://scripts/hip_rig_look.gd")
const Audit = preload("res://tests/geometry_surface_audit.gd")
const StationTest = preload("res://tests/leg_station_look_test.gd")
const Stages = preload("res://scripts/build_stages.gd")
const SINK := .002
const TRIANGLES := 100000
const DRAWS := 60
## Sliding fits and shafts in their bearings, by the piece ids' starts.
const FITS := [["jaw_block","jaw_rail"],["trunnion_","bearing"],["trunnion_","gearbox"],["trunnion_","stop_plate"],["trunnion_","stand_cap"],["trunnion_","wheel_plate"],["jack_screw","jack_"],["jack_nut","jack_screw"]]
## Handle -> the pieces it is bolted to.
const MOUNTS := {"keel":["pull_arm"],"stand_l":["wheel_plate"],"stand_r":["wheel_plate"]}
## Lifted out or turned, a socket passes these only below the floor line: its
## lugs reach 0.065 m under the floor with the pivot 1.1 m up.
const WELL := ["well_floor"]
## Where the shared kit's models may lie in one plane, in one paint: a deck's two
## edge beams, rail posts (with their clamps and rails) and toe boards meeting at
## a corner.
const CORNERS := [["_beam_x","_beam_z"],["_rail_x","_rail_z"]]
const AT_CORNERS := ["_beam_","_rail_","_post_","_plate","_nosing_"]
const CELL := .12
var hip: Node3D
var supports: Node
var roots: Array=[]

func run() -> void:
	game=await boot_workshop("hip_frame")
	await _ready_rig()
	var stages=Stages.new(game)
	for owner in ["socket_l","socket_r","keel"]:stages._fill(owner)
	await _drawn()
	mechanisms()
	standing()
	sockets()
	drawer()
	rack()
	coplanar()
	budget()
	_end("HIP_RIG_LOOK")

func _ready_rig() -> void:
	await frames(3)
	hip=game.equipment.get_equipment("hip_rig");supports=game.equipment.get_equipment("module_supports")
	roots=[hip,supports.blockout.groups.bulky_fixture]
	await _drawn()

func _end(title: String) -> void:
	var passed=checks.all(func(check):return check.passed)
	print(title," ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## Until the robot's render groups have built their merged meshes.
func _drawn() -> void:
	await frames(6)
	var deadline:=Time.get_ticks_msec()+20000
	while game.find_children("AssemblyRenderGroup","",true,false).any(func(g):return g.busy()) and Time.get_ticks_msec()<deadline:await process_frame
	await frames(2)

static func brief(hits: Dictionary) -> String:
	return "" if hits.is_empty() else " (%d): "%hits.size()+"; ".join(hits.keys().slice(0,45).map(func(k):return "%s [%s]"%[k,str(hits[k])]))

# Drawn pieces ----------------------------------------------------------------
## Each node's pieces as one group, in world space.
func drawn_groups(nodes: Array=[]) -> Array:
	var out: Array=[]
	if nodes.is_empty():nodes=roots
	for root in nodes:
		for node in [root]+root.find_children("*","Node3D",true,false):
			if not node.has_meta("platform_kit_pieces") or not node.is_visible_in_tree():continue
			var group: Array=[]
			for piece in PlatformKit.pieces_of(node):
				var box:=obb(node.global_transform*piece.xf,piece.size)
				box.id=str(piece.id);box.by=str(piece.carried_by);group.append(box)
			if not group.is_empty():out.append(group)
	return out

static func fits(a: String, b: String) -> bool:
	return FITS.any(func(fit):return a.begins_with(fit[0]) and b.begins_with(fit[1]) or b.begins_with(fit[0]) and a.begins_with(fit[1]))

func crossing(groups: Array, title: String, hits: Dictionary) -> void:
	var bounds: Array=groups.map(func(group):
		var all: AABB=group[0].aabb
		for box in group:all=all.merge(box.aabb)
		return all)
	for i in groups.size():
		for j in range(i+1,groups.size()):
			if not bounds[i].intersects(bounds[j]):continue
			for p in groups[i]:
				if not p.aabb.intersects(bounds[j]):continue
				for q in groups[j]:
					if p.aabb.intersects(q.aabb) and not fits(p.id,q.id) and touching(p,q,-SINK):
						var pair: String=p.id+" through "+q.id
						if not hits.has(pair):hits[pair]=title

## The stands, the drawer and the jaws set where their strokes would put them.
func pose(turned: float, out: float, open: float) -> void:
	for id in hip.cradles:Look.turn(hip.cradles[id],turned)
	hip.slide_node.position=Vector3(0,0,-hip.spec.slide.travel*out);hip.slide_middle.position=hip.slide_node.position/2
	supports.blockout.apply_frames(supports.frames_at(0.0,open,supports.jaws));supports.look.pose_jaws(supports.jaw_travel()*open)

func mechanisms() -> void:
	var across: Dictionary={};var held: Dictionary={};var seen:=0
	for k in 37:
		var t: float=k/36.0
		pose(t,t,t)
		var title:="at %.2f of every stroke"%t
		var groups:=drawn_groups();seen=groups.reduce(func(sum,g):return sum+g.size(),0)
		crossing(groups,title,across)
		handles(groups,title,held,t)
		if k%6==0:
			kit_chains("hip_rig",[hip],title);kit_chains("module_supports",[roots[1]],title)
	hip.sync();supports._pose()
	expect(seen>600,"the rig's drawn pieces are read (%d)"%seen)
	expect(across.is_empty(),"no drawn piece passes through another moving group along any stroke"+brief(across))
	expect(held.is_empty(),"no drawn piece passes through a handle but its own mount along any stroke"+brief(held))

## Nothing is drawn where a person stands to work a handle.
func standing() -> void:
	var hits: Dictionary={}
	for k in 14:
		var out: float=k/13.0;pose(out,out,0.0)
		for id in ["keel","stand_l","stand_r"]:
			var at: Vector3=hip.kit.stand(id)+(Vector3(0,0,-hip.spec.slide.travel*(out-hip.slide)) if id=="keel" else Vector3.ZERO)
			var person:=AABB(at+Vector3(-.26,.03,-.26),Vector3(.52,1.72,.52))
			for group in drawn_groups():
				for box in group:
					if box.aabb.intersects(person):hits["%s at the %s stand"%[box.id,id]]="stroke %.2f"%out
	hip.sync()
	expect(hits.is_empty(),"nothing is drawn where a person stands at a handle"+brief(hits))

var _faces: Dictionary={}
func handles(groups: Array, title: String, hits: Dictionary, out: float) -> void:
	for id in ["keel","stand_l","stand_r"]:
		var record: Dictionary=hip.kit.parts[id]
		# The T-bar goes with the drawer.
		var moved:=Vector3(0,0,-hip.spec.slide.travel*(out-hip.slide)) if id=="keel" else Vector3.ZERO
		for mesh in [record.root]+record.root.find_children("*","MeshInstance3D",true,false):
			if not mesh is MeshInstance3D or mesh.mesh==null or not mesh.is_visible_in_tree() or mesh.has_meta("pickup_outline"):continue
			if not _faces.has(mesh.mesh):_faces[mesh.mesh]=mesh.mesh.get_faces()
			var at: Transform3D=mesh.global_transform.translated(moved);var bounds: AABB=at*mesh.mesh.get_aabb()
			for group in groups:
				for piece in group:
					if not piece.aabb.intersects(bounds) or MOUNTS[id].has(piece.id) or hits.has(piece.id+" in "+id):continue
					if StationTest._pierced(piece,at,_faces[mesh.mesh]):hits[piece.id+" in "+id]=title

# The robot -------------------------------------------------------------------
## The visible triangles under `bodies` in `frame`, by the cells they touch.
func triangles(bodies: Array, frame: Transform3D, reach: AABB) -> Dictionary:
	var inverse:=frame.affine_inverse();var cells: Dictionary={};var count:=0
	for body in bodies:
		for mesh in body.find_children("*","MeshInstance3D",true,false):
			if mesh.mesh==null or not mesh.is_visible_in_tree() or mesh.has_meta("pickup_outline") or _is_handle(mesh):continue
			var at: Transform3D=inverse*mesh.global_transform
			if not (at*mesh.mesh.get_aabb()).intersects(reach):continue
			var faces: PackedVector3Array=at*mesh.mesh.get_faces()
			for t in range(0,faces.size(),3):
				var a: Vector3=faces[t];var b: Vector3=faces[t+1];var c: Vector3=faces[t+2]
				var lo:=a.min(b).min(c);var hi:=a.max(b).max(c)
				if lo.x>reach.end.x or lo.y>reach.end.y or lo.z>reach.end.z or hi.x<reach.position.x or hi.y<reach.position.y or hi.z<reach.position.z:continue
				count+=1
				var tri: Array=[AABB(lo,hi-lo),a,b,c]
				var from:=Vector3i((lo/CELL).floor());var to:=Vector3i((hi/CELL).floor())
				for x in range(from.x,to.x+1):
					for y in range(from.y,to.y+1):
						for z in range(from.z,to.z+1):
							var cell:=Vector3i(x,y,z)
							if not cells.has(cell):cells[cell]=[]
							cells[cell].append(tri)
	return {"cells":cells,"count":count,"reach":reach}

## Pins, plugs and screws worked by hand ride the hip but are the rig's handles.
func _is_handle(mesh: Node) -> bool:
	return hip.kit.is_ancestor_of(mesh) or supports.kit.is_ancestor_of(mesh)

## Pieces a triangle of `robot` (standing at `frame`) reaches more than SINK into.
func into(groups: Array, robot: Dictionary, frame: Transform3D, title: String, hits: Dictionary, skip: Array=[]) -> void:
	var inverse:=frame.affine_inverse();var near: AABB=frame*robot.reach
	for group in groups:
		for box in group:
			if hits.has(box.id) or skip.any(func(s):return box.id.begins_with(s)) or not box.aabb.intersects(near) or box.h[box.h.min_axis_index()]<=SINK:continue
			var at: Transform3D=inverse*Transform3D(Basis(box.a[0],box.a[1],box.a[2]),box.c)
			var bounds: AABB=(at*AABB(-box.h,box.h*2)).intersection(robot.reach)
			if bounds.size==Vector3.ZERO:continue
			if _reached(bounds,at,box.h,robot.cells):hits[box.id]=title

## The rig's collision boxes under `nodes`, as drawn_groups gives its pieces.
func solid_groups(nodes: Array=[]) -> Array:
	var group: Array=[]
	for root in (roots if nodes.is_empty() else nodes):
		for shape in root.find_children("*","CollisionShape3D",true,false):
			var body: CollisionObject3D=shape.get_parent()
			if shape.disabled or not shape.shape is BoxShape3D or not body.collision_layer & game.WORLD_MASK:continue
			var box:=obb(shape.global_transform,shape.shape.size);box.id="solid "+str(body.name);group.append(box)
	return [group]

## Pieces met anywhere on the way as `robot` goes straight up by `height` from
## `frame`: an upright box is stretched down by the height, which is exact; a
## tilted one is read every 5 mm.
func risen(groups: Array, robot: Dictionary, frame: Transform3D, height: float, title: String, hits: Dictionary, skip: Array=[]) -> void:
	var upright: Array=[];var tilted: Array=[]
	for group in groups:
		for box in group:
			var axis:=-1
			for i in 3:
				if absf(box.a[i].y)>.99999:axis=i
			if axis<0:tilted.append(box);continue
			var tall: Dictionary=box.duplicate(true)
			tall.c.y-=height/2;tall.h[axis]+=height/2
			tall.aabb=AABB(box.aabb.position-Vector3(0,height,0),box.aabb.size+Vector3(0,height,0));upright.append(tall)
	into([upright],robot,frame,title,hits,skip)
	for k in range(1,ceili(height/.005)+1):into([tilted],robot,frame.translated(Vector3.UP*minf(k*.005,height)),"%s, %.3f m up"%[title,k*.005],hits,skip)

func _reached(bounds: AABB, at: Transform3D, half: Vector3, cells: Dictionary) -> bool:
	var from:=Vector3i((bounds.position/CELL).floor());var to:=Vector3i((bounds.end/CELL).floor())
	for x in range(from.x,to.x+1):
		for y in range(from.y,to.y+1):
			for z in range(from.z,to.z+1):
				for tri in cells.get(Vector3i(x,y,z),[]):
					if bounds.intersects(tri[0]) and cuts(tri,at,half):return true
	return false

static func cuts(tri: Array, box: Transform3D, full: Vector3) -> bool:
	var inverse:=box.affine_inverse();var half:=full-Vector3.ONE*SINK
	var poly: Array=[inverse*tri[1],inverse*tri[2],inverse*tri[3]]
	for axis in 3:
		for side in [-1.0,1.0]:
			var kept: Array=[]
			for i in poly.size():
				var p: Vector3=poly[i];var q: Vector3=poly[i-1]
				var p_in: bool=p[axis]*side<=half[axis];var q_in: bool=q[axis]*side<=half[axis]
				if p_in!=q_in:kept.append(q.lerp(p,(side*half[axis]-q[axis])/(p[axis]-q[axis])))
				if p_in:kept.append(p)
			poly=kept
			if poly.is_empty():return false
	return true

func sockets() -> void:
	for owner in ["socket_l","socket_r"]:
		var stand: String="socket_stand_"+owner.get_slice("_",1);var body: Node3D=game.runtime.node(owner)
		var robot:=triangles([body],body.global_transform,AABB(Vector3.ONE*-1.4,Vector3.ONE*2.8))
		expect(robot.count>50000,"%s is read with its liner and catches (%d triangles)"%[owner,robot.count])
		var turning: Dictionary={};var lifted: Dictionary={}
		for k in 37:
			var t: float=k/36.0;pose(t,0.0,0.0)
			into(drawn_groups([hip]),robot,hip._socket_pose(stand,t),"turned %d°"%(k*5),turning,WELL)
		for k in range(1,41):into(drawn_groups([hip]),robot,hip._socket_pose(stand,1.0).translated(Vector3.UP*k*.05),"lifted %.2f m"%(k*.05),lifted)
		# The crane sets it down in front of the crossbeam and slides it home.
		var landing: Dictionary={};var route: Array=game.leg_layout.crane_contract(owner).route
		pose(1.0,0.0,0.0)
		for leg in range(route.size()-3,route.size()-1):
			for k in 21:into(drawn_groups(),robot,route[leg].interpolate_with(route[leg+1],k/20.0),"route leg %d at %.2f"%[leg+1,k/20.0],landing)
		expect(landing.is_empty(),owner+" lands on the hip clear of the rig, the drawer and the galleries"+brief(landing))
		expect(turning.is_empty(),owner+" clears its stand through its whole turn"+brief(turning))
		expect(lifted.is_empty(),owner+" lifts out of its stand"+brief(lifted))
	hip.sync()

func drawer() -> void:
	var body: Node3D=game.runtime.node("keel")
	var robot:=triangles([body],body.global_transform,AABB(Vector3.ONE*-1.2,Vector3.ONE*2.4))
	var frame:=body.global_transform;var hits: Dictionary={}
	for k in 27:
		var out: float=k/26.0;pose(0.0,out,0.0)
		into(drawn_groups(),robot,frame.translated(Vector3(0,0,-hip.spec.slide.travel*(out-hip.slide))),"drawer at %.2f"%out,hits)
	hip.sync()
	expect(robot.count>5000 and hits.is_empty(),"the keel rides the drawer clear of the rig (%d triangles)"%robot.count+brief(hits))
	pose(0.0,0.0,0.0)
	var saddles: Array=drawn_groups([hip.slide_node]).reduce(func(all,g):return all+g,[]).filter(func(b):return b.id.begins_with("keel_saddle"))
	expect(saddles.size()==2 and saddles.all(func(b):return absf(b.aabb.end.y-.95)<.001),"the keel stands on its saddles' tops")

func rack() -> void:
	var loads: Array=[game.runtime.node("yaw"),game.runtime.node("lean")]
	for node in game.find_children("*","CollisionObject3D",true,false):
		if str(node.get_meta("equipment_item_uid",""))=="PV-300__001":loads.append(node);break
	expect(loads.size()==3,"the rack's three loads are found")
	var rack_groups:=drawn_groups([hip.get_node("HeavyRackLook")])
	for body in loads:
		var robot:=triangles([body],Transform3D.IDENTITY,AABB(Vector3(-1,-.1,2.5),Vector3(9,2,4)))
		var hits: Dictionary={};into(rack_groups,robot,Transform3D.IDENTITY,"resting",hits)
		expect(robot.count>20 and hits.is_empty(),"%s rests on its rack (%d triangles)"%[body.name,robot.count]+brief(hits))
		# Let down 4 mm it must meet at least two pads: it stands on them.
		var pads: Array=[[]]
		for box in rack_groups[0]:
			if box.id.begins_with("rack_pad"):var each: Dictionary=box.duplicate();each.id="%s@%.2f,%.2f"%[box.id,box.c.x,box.c.z];pads[0].append(each)
		var on: Dictionary={};into(pads,robot,Transform3D(Basis.IDENTITY,Vector3.DOWN*.004),"",on)
		expect(on.size()==4,"%s stands on four pads (%d)"%[body.name,on.size()])

# Surfaces and cost -------------------------------------------------------------
func _meshes() -> Array:
	var out: Array=[]
	for root in roots:
		for mesh in root.find_children("*","MeshInstance3D",true,false):
			if mesh.has_meta("platform_kit_mesh") and mesh.is_visible_in_tree():out.append(mesh)
	return out

func _meet(a: Dictionary, b: Dictionary) -> bool:
	return range(3).all(func(i):return a.lower[i]<=b.upper[i] and b.lower[i]<=a.upper[i])

func coplanar() -> void:
	var found: Dictionary={};var corners:=0
	var kit: Array=drawn_groups().reduce(func(all,g):return all+g,[]).filter(func(b):return b.id.contains("gallery"))
	for t in [0.0,1.0]:
		pose(t,t,t)
		var planes: Dictionary={}
		for mesh in _meshes():
			var arrays: Array=mesh.mesh.surface_get_arrays(0);var paint: PackedColorArray=arrays[Mesh.ARRAY_COLOR];var order: PackedInt32Array=arrays[Mesh.ARRAY_INDEX]
			for tri in Audit.triangles(mesh):
				tri.paint=paint[order[tri.triangle*3]]
				tri.lower=tri.vertices[0].min(tri.vertices[1]).min(tri.vertices[2]);tri.upper=tri.vertices[0].max(tri.vertices[1]).max(tri.vertices[2])
				var n: Vector3=tri.normal;var d: float=n.dot(tri.vertices[0])
				if n.y<-.99 and tri.vertices[0].y<.002:continue # what stands on the floor
				var key:=Vector4i(roundi(n.x*200),roundi(n.y*200),roundi(n.z*200),roundi(d*2000))
				tri.path=str(mesh.name).trim_prefix("Rig_")
				for side in [0,1]:
					var k:=key+Vector4i(0,0,0,side)
					if not planes.has(k):planes[k]=[]
					planes[k].append(tri)
		for list in planes.values():
			if list.size()<2:continue
			var axis: int=(list[0].normal.abs().max_axis_index()+1)%3
			list.sort_custom(func(a,b):return a.lower[axis]<b.lower[axis])
			for i in list.size():
				var a: Dictionary=list[i]
				for j in range(i+1,list.size()):
					var b: Dictionary=list[j]
					if b.lower[axis]>a.upper[axis]:break
					if a.normal.dot(b.normal)<.9999 or not _meet(a,b):continue
					if Audit._plane_separation(a,b)>.0005:continue
					var overlap: Dictionary=Audit._intersection(a.vertices,b.vertices,a.normal)
					if overlap.area<.00002:continue
					var middle:=Vector3.ZERO
					for p in overlap.polygon:middle+=p/overlap.polygon.size()
					if _covered(middle,a.normal,planes):continue
					var key: String="%s %s facing %s near %s"%[a.path,"itself" if a.path==b.path else b.path,str(a.normal.snappedf(.1)),str((middle-Look.ORIGIN).snappedf(.02))]
					# Two pieces of one paint sharing a corner of the kit's own models.
					if a.path==b.path and a.paint.is_equal_approx(b.paint) and _kit_corner(kit,middle):corners+=1;continue
					found[key]="%.1f cm2"%(overlap.area*10000)
	hip.sync();supports._pose()
	print("HIP_RIG_LOOK shared kit faces in one plane and one paint: ",corners)
	expect(found.is_empty(),"no two drawn faces lie in one plane"+brief(found))

static func _kit_corner(kit: Array, at: Vector3) -> bool:
	var ids: Array=kit.filter(func(box):return box.aabb.grow(.002).has_point(at) and _holds(box,at)).map(func(box):return box.id)
	return ids.all(func(id):return AT_CORNERS.any(func(word):return id.contains(word))) and CORNERS.any(func(pair):return ids.any(func(id):return id.contains(pair[0])) and ids.any(func(id):return id.contains(pair[1])))

static func _holds(box: Dictionary, at: Vector3) -> bool:
	var d: Vector3=at-box.c
	return range(3).all(func(k):return absf(d.dot(box.a[k]))<=box.h[k]+.002)

## Rig faces lying in the plane of a robot face, facing the same way.
func flush(robot: Dictionary, frame: Transform3D) -> Dictionary:
	var found: Dictionary={};var inverse:=frame.affine_inverse()
	for mesh in _meshes():
		if not (inverse*mesh.global_transform*mesh.mesh.get_aabb()).intersects(robot.reach):continue
		var faces: PackedVector3Array=(inverse*mesh.global_transform)*mesh.mesh.get_faces()
		for t in range(0,faces.size(),3):
			var a: Vector3=faces[t];var b: Vector3=faces[t+1];var c: Vector3=faces[t+2]
			var n:=(b-a).cross(c-a).normalized();var lo:=a.min(b).min(c);var box:=AABB(lo,a.max(b).max(c)-lo).grow(.0005)
			if n==Vector3.ZERO or not box.intersects(robot.reach):continue
			var from:=Vector3i((box.position/CELL).floor());var to:=Vector3i((box.end/CELL).floor())
			for x in range(from.x,to.x+1):
				for y in range(from.y,to.y+1):
					for z in range(from.z,to.z+1):
						for tri in robot.cells.get(Vector3i(x,y,z),[]):
							if absf(n.dot(tri[1]-a))>.0005 or not box.intersects(tri[0]):continue
							var m: Vector3=(tri[2]-tri[1]).cross(tri[3]-tri[1]).normalized()
							if m.dot(n)<.9999:continue
							var overlap: Dictionary=Audit._intersection(PackedVector3Array([a,b,c]),PackedVector3Array([tri[1],tri[2],tri[3]]),n)
							if overlap.area>.00002:found["%s near %s"%[str(mesh.name),str((frame*a-Look.ORIGIN).snappedf(.02))]]="%.1f cm2"%(overlap.area*10000)
	return found

## Whether a face lying against this plane from the other side hides `at`: the
## end of one piece on the face of the next.
func _covered(at: Vector3, normal: Vector3, planes: Dictionary) -> bool:
	var n:=-normal
	for tri in planes.get(Vector4i(roundi(n.x*200),roundi(n.y*200),roundi(n.z*200),roundi(n.dot(at)*2000)),[]):
		var v: PackedVector3Array=tri.vertices;var inside:=true
		for k in 3:
			var edge: Vector3=v[(k+1)%3]-v[k]
			if edge.cross(at-v[k]).dot((v[1]-v[0]).cross(v[2]-v[0]))<-1e-9:inside=false
		if inside:return true
	return false

func budget() -> void:
	var cost: Dictionary={};var total:=Vector2i.ZERO
	for mesh in _meshes():
		var member: String=str(mesh.name)
		for pair in [["Rack","rack"],["Heavy","heavy rig"],["Hip","heavy rig"],["Slide","drawer"],["Carriage","drawer"],["Stand_","stands"],["Cradle_","stands"],["gallery","galleries"]]:
			if member.contains(pair[0]):member=pair[1];break
		var one:=Vector2i(mesh.mesh.get_faces().size()/3,mesh.mesh.get_surface_count())
		cost[member]=cost.get(member,Vector2i.ZERO)+one;total+=one
	print("HIP_RIG_LOOK_COST (triangles, draws) ",cost," total ",total)
	expect(total.x<=TRIANGLES and total.y<=DRAWS,"the rig stays in its budget (%d triangles, %d draws)"%[total.x,total.y])
	var cradles: Array=hip.cradles.values()
	expect(cradles.size()==2 and cradles[0].mesh==cradles[1].mesh and hip.get_node("Rig_Stand_socket_stand_l").mesh==hip.get_node("Rig_Stand_socket_stand_r").mesh,"both socket stands draw the same meshes")
