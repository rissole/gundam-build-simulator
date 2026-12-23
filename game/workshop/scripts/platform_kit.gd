extends RefCounted
## The platform kit (design/game/rig-redesign/platform-kit.md): one builder
## for every work deck, rail, stair, telescopic ram, drop bar and landing,
## from platform layout data. Rig code keeps no deck geometry of its own.
##
## - Static pieces merge into one mesh per finish per group; a group is a
##   node that moves as one (a fixed gallery, a moving deck, a ram stage).
## - Every piece records what carries it (`carried_by`: another piece of the
##   group, a piece of a parent group, "floor" or "host"). Each group node
##   holds its pieces in local space as the meta "platform_kit_pieces", so
##   rig_support_chain_test can walk every chain down to the floor.
## - Collision is simple (kit rule 7): a slab per deck, a slab per rail run,
##   one hidden ramp per flight. Treads, stringers, posts and tubes have none:
##   the player walks every stair on its ramp and never hops a step.
const Geometry = preload("res://scripts/gantry_mesh.gd")
const Surfaces = preload("res://scripts/hangar_surfaces.gd")
const FINISH = preload("res://scripts/gantry_finish.gdshader")

## The one palette of rigs and platforms (language B1, decision B13): colour,
## finish (gantry_finish.gdshader's; 4, matte rubber, is rig_finish.gdshader's
## alone), chamfer. From graphite down they are for rigs (rig_builder.gd, rig_kit.gd).
const ROLES := {
	"frame": ["58666b",0,.012],      # slate structure
	"foundation": ["39464b",0,.006], # base plates, foot plates, grout pads
	"deck": ["465359",2,.002],       # deck plates, treads, leaves
	"rail": ["bb893b",1,.005],       # ochre: fixed rails and stairs
	"moving": ["f6ad22",1,.005],     # safety yellow: everything that moves, nosings
	"metal": ["b3b9bf",3,.002],      # ram stages, anchors
	"grip": ["31363e",0,.002],       # rail clamps, collars, jaws
	"graphite": ["31363e",4,.002],   # soft grips: knobs, rims, sleeves, mats
	"pad": ["1c2025",4,.004],        # rubber: pads, hoses
	"chrome": ["d5d9dc",3,.001],     # ground rods
	"bronze": ["a9793a",3,.001],     # nuts and bushes
	"stripe": ["222526",1,.001],     # the black of a hazard stripe
}
## Platform dimensions (language B6, kit R1/R3/S1/D1).
const RAIL_TOP := 1.10
const RAIL_MID := .55
const STAIR_RAIL_TOP := .95
const STAIR_RAIL_MID := .50
const TOE := .15
const TUBE := .024
const POST_GAP := 1.5
const PLATE := .04
const BEAM := .15
const SUPPORT_GAP := 2.4

static var _materials: Dictionary = {}
static var _meshes: Dictionary = {}

## The shared finish material for `role`.
static func material(role: String) -> Material:
	if _materials.has(role):return _materials[role]
	var spec: Array = ROLES[role]
	var maps: Dictionary = Surfaces.maps()
	var mat := ShaderMaterial.new();mat.shader = FINISH
	mat.set_shader_parameter("paint",Color(spec[0]))
	mat.set_shader_parameter("finish",spec[1])
	mat.set_shader_parameter("grain_map",maps.paint)
	mat.set_shader_parameter("rough_map",maps.roughness)
	mat.set_shader_parameter("normal_map",maps.normal)
	_materials[role] = mat
	return mat

# Groups -------------------------------------------------------------------
var group: Node3D
var _surfaces: Dictionary = {}
var _pieces: Array = []
var _group_name := ""

## Start drawing into `node` (local space). Finish the previous group first.
func begin(node: Node3D, name_prefix: String = "") -> void:
	if group != null:finish()
	group = node;_surfaces = {};_pieces = [];_group_name = name_prefix if not name_prefix.is_empty() else str(node.name)

## Commit the current group: its meshes, and its pieces as meta.
func finish() -> void:
	if group == null:return
	_draw()
	var held: Array = group.get_meta("platform_kit_pieces",[])
	held.append_array(_pieces)
	group.set_meta("platform_kit_pieces",held)
	group = null;_surfaces = {};_pieces = []

## One MeshInstance3D per finish.
func _draw() -> void:
	for role in _surfaces:
		var surface: SurfaceTool = _surfaces[role]
		var mesh := MeshInstance3D.new();mesh.name = "Kit_"+role
		mesh.mesh = surface.commit();mesh.material_override = material(role)
		mesh.set_meta("platform_kit_mesh",true)
		if role in ["metal","grip"]:mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		group.add_child(mesh)

func _add(role: String, mesh: Mesh, xf: Transform3D) -> void:
	if not _surfaces.has(role):
		var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES);_surfaces[role] = surface
	_surfaces[role].append_from(mesh,0,xf)

func _piece(id: String, xf: Transform3D, size: Vector3, carried_by: String, role: String) -> void:
	_pieces.append({"id":id,"xf":xf,"size":size,"carried_by":carried_by,"role":role})

## A chamfered box: `center` and `basis` in group space.
func box(id: String, center: Vector3, size: Vector3, role: String, carried_by: String, basis: Basis = Basis.IDENTITY, bevel: float = -1.0) -> void:
	var chamfer: float = ROLES[role][2] if bevel < 0 else bevel
	var key := "box/%s/%.4f"%[str(size.snapped(Vector3.ONE*.0005)),chamfer]
	if not _meshes.has(key):_meshes[key] = Geometry.box(size,chamfer)
	var xf := Transform3D(basis,center)
	_add(role,_meshes[key],xf)
	_piece(id,xf,size,carried_by,role)

## A box between two corners (axis-aligned).
func span(id: String, lo: Vector3, hi: Vector3, role: String, carried_by: String) -> void:
	var a := Vector3(minf(lo.x,hi.x),minf(lo.y,hi.y),minf(lo.z,hi.z));var b := Vector3(maxf(lo.x,hi.x),maxf(lo.y,hi.y),maxf(lo.z,hi.z))
	box(id,(a+b)/2,b-a,role,carried_by)

## An eight-sided tube from `a` to `b` (rails, posts, ram stages).
func tube(id: String, a: Vector3, b: Vector3, radius: float, role: String, carried_by: String, sides: int = 8) -> void:
	var length := a.distance_to(b)
	if length < .001:return
	var key := "tube/%.3f/%.4f/%d"%[length,radius,sides]
	if not _meshes.has(key):_meshes[key] = _tube_mesh(length,radius,sides)
	var y := (b-a)/length
	var x := Vector3.UP.cross(y) if absf(y.y) < .99 else Vector3.RIGHT
	x = x.normalized();var z := x.cross(y).normalized()
	var xf := Transform3D(Basis(x,y,z),(a+b)/2)
	_add(role,_meshes[key],xf)
	_piece(id,xf,Vector3(radius*2,length,radius*2),carried_by,role)

## A tube along a polyline. Segment `anchor` is carried by `carried_by`; the
## others hang from their neighbour toward it (bent from one tube).
func polyline(id: String, points: Array, radius: float, role: String, carried_by: String, anchor: int = 0) -> void:
	for k in range(points.size()-1):
		var carrier: String = carried_by if k==anchor else "%s_%d"%[id,k+1 if k<anchor else k-1]
		tube("%s_%d"%[id,k],points[k],points[k+1],radius,role,carrier)

## A plate shaped by a side outline (u along local x, v up), extruded `width`
## along local z about `xf`: stringers with level feet and plumb tops.
func prism(id: String, outline: PackedVector2Array, xf: Transform3D, width: float, role: String, carried_by: String) -> void:
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var count := outline.size();var h := width/2
	var lo := Vector2(INF,INF);var hi := Vector2(-INF,-INF)
	for p in outline:lo = Vector2(minf(lo.x,p.x),minf(lo.y,p.y));hi = Vector2(maxf(hi.x,p.x),maxf(hi.y,p.y))
	for side in [-1.0,1.0]:
		var face: Array = []
		for p in outline:face.append(Vector3(p.x,p.y,side*h))
		for k in range(1,count-1):_tri(surface,[face[0],face[k],face[k+1]],Vector3(0,0,side))
	for k in count:
		var p: Vector2 = outline[k];var q: Vector2 = outline[(k+1)%count]
		var edge := q-p;var n := Vector3(edge.y,-edge.x,0).normalized()
		if n.dot(Vector3((p.x+q.x)/2-(lo.x+hi.x)/2,(p.y+q.y)/2-(lo.y+hi.y)/2,0)) < 0:n = -n
		_tri(surface,[Vector3(p.x,p.y,-h),Vector3(q.x,q.y,-h),Vector3(q.x,q.y,h)],n)
		_tri(surface,[Vector3(p.x,p.y,-h),Vector3(q.x,q.y,h),Vector3(p.x,p.y,h)],n)
	surface.index();surface.generate_tangents()
	_add(role,surface.commit(),xf)
	var center := Vector3((lo.x+hi.x)/2,(lo.y+hi.y)/2,0)
	_piece(id,xf*Transform3D(Basis.IDENTITY,center),Vector3(hi.x-lo.x,hi.y-lo.y,width),carried_by,role)

static func _tri(surface: SurfaceTool, points: Array, normal: Vector3, half: Vector2 = Vector2.ONE) -> void:
	if (points[1]-points[0]).cross(points[2]-points[0]).dot(normal) > 0:points.reverse()
	var axis := normal.abs().max_axis_index();var u := (axis+1)%3;var v := (axis+2)%3
	for p: Vector3 in points:
		surface.set_normal(normal);surface.set_color(Color(1,1,1,0))
		surface.set_uv(Vector2(p[u],p[v]));surface.set_uv2(half)
		surface.add_vertex(p)

static func _tube_mesh(length: float, radius: float, sides: int) -> ArrayMesh:
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := length/2
	for k in sides:
		var a0 := TAU*k/sides;var a1 := TAU*(k+1)/sides
		var p0 := Vector3(cos(a0),0,sin(a0))*radius;var p1 := Vector3(cos(a1),0,sin(a1))*radius
		var n := Vector3(cos((a0+a1)/2),0,sin((a0+a1)/2))
		var quad := [p0+Vector3(0,-h,0),p1+Vector3(0,-h,0),p1+Vector3(0,h,0),p0+Vector3(0,h,0)]
		for tri in [[quad[0],quad[1],quad[2]],[quad[0],quad[2],quad[3]]]:
			if (tri[1]-tri[0]).cross(tri[2]-tri[0]).dot(n) > 0:tri.reverse()
			for p: Vector3 in tri:
				surface.set_normal(n);surface.set_color(Color(1,1,1,1))
				surface.set_uv(Vector2(atan2(p.z,p.x)*radius,p.y));surface.set_uv2(Vector2(radius*PI/sides,h))
				surface.add_vertex(p)
		for end in [-1.0,1.0]:
			var tri := [Vector3(0,end*h,0),p0+Vector3(0,end*h,0),p1+Vector3(0,end*h,0)]
			if (tri[1]-tri[0]).cross(tri[2]-tri[0]).dot(Vector3(0,end,0)) > 0:tri.reverse()
			for p: Vector3 in tri:
				surface.set_normal(Vector3(0,end,0));surface.set_color(Color(1,1,1,0))
				surface.set_uv(Vector2(p.x,p.z));surface.set_uv2(Vector2(radius,radius))
				surface.add_vertex(p)
	surface.index();surface.generate_tangents()
	return surface.commit()

## A collision slab (walk surface or rail run) on the WORLD layer, no mesh.
static func slab(parent: Node3D, title: String, center: Vector3, size: Vector3, basis: Basis = Basis.IDENTITY) -> StaticBody3D:
	var body := StaticBody3D.new();body.name = title;body.collision_layer = PhysicsLayers.WORLD
	body.transform = Transform3D(basis,center);parent.add_child(body)
	var shape := CollisionShape3D.new();var box_shape := BoxShape3D.new();box_shape.size = size
	shape.shape = box_shape;body.add_child(shape)
	body.set_meta("platform_kit_collision",true)
	return body

# Modules ------------------------------------------------------------------
## A base plate on a grout pad with four anchors (B3): returns the plate id.
func base_plate(id: String, at: Vector3, size: float, carried_by: String = "floor") -> String:
	span(id+"_pad",Vector3(at.x-size/2-.02,at.y,at.z-size/2-.02),Vector3(at.x+size/2+.02,at.y+.02,at.z+size/2+.02),"foundation",carried_by)
	span(id,Vector3(at.x-size/2,at.y+.02,at.z-size/2),Vector3(at.x+size/2,at.y+.04,at.z+size/2),"foundation",id+"_pad")
	var inset := size/2-.045
	for dx in [-inset,inset]:
		for dz in [-inset,inset]:
			tube(id+"_anchor",Vector3(at.x+dx,at.y+.04,at.z+dz),Vector3(at.x+dx,at.y+.065,at.z+dz),.014,"metal",id,6)
	return id

## A rail run (R1) along a straight edge line at walking height `top`:
## posts at most 1.5 m apart on side clamps, top and mid rails, a toe board on
## the walking side. `inward` points from the rail onto the deck. Returns the
## post positions. `beam` carries the clamps.
func rail_run(id: String, a: Vector3, b: Vector3, top: float, inward: Vector3, role: String, beam: String, toe_role: String = "frame", posts_at: Array = []) -> Array:
	var length := Vector2(b.x-a.x,b.z-a.z).length()
	var along := (b-a);along.y = 0;along = along.normalized()
	var stations: Array = posts_at.duplicate()
	if stations.is_empty():
		var bays := maxi(1,ceili(length/POST_GAP-.001))
		for k in bays+1:stations.append(float(k)/bays*length)
	var posts: Array = []
	for k in stations.size():
		var s: float = stations[k];var p := a+along*s;p.y = top
		var post := "%s_post%d"%[id,k]
		# The clamp bolts to the edge beam's outer face; the post stands in it.
		box(post+"_clamp",p+Vector3(0,-BEAM/2-PLATE,0)+inward*.012,Vector3(.07,.12,.07),"grip",beam)
		tube(post,p+Vector3(0,-BEAM-PLATE+.02,0),p+Vector3(0,RAIL_TOP,0),TUBE,role,post+"_clamp")
		posts.append(p)
	var first := "%s_post0"%id
	for height in [RAIL_TOP,RAIL_MID]:
		tube("%s_rail%d"%[id,int(height*100)],a+Vector3(0,top+height-a.y,0)-along*.02,b+Vector3(0,top+height-b.y,0)+along*.02,TUBE,role,first)
	# Toe board: on the deck plate, just inside the posts.
	var toe_a := a+inward*(TUBE+.006);var toe_b := b+inward*(TUBE+.006)
	var mid := (toe_a+toe_b)/2;mid.y = top+TOE/2
	var basis := Basis(along,Vector3.UP,along.cross(Vector3.UP))
	box(id+"_toe",mid,Vector3(length,TOE,.008),toe_role,first,basis,.002)
	return posts

## A deck on posts (D1) with its edges and stairs. `data`: {id, top,
## deck: [x0, x1, z0, z1], edges: {"x-"|"x+"|"z-"|"z+": "rail"|"work"},
## stairs: [{edge, at, width, run, risers}], rails: "rail"|"moving",
## rail_collision: false when the rails must stay visual only}.
## Collision goes to `bodies` (the owner's parent node).
func deck_on_posts(data: Dictionary, bodies: Node3D) -> void:
	var id: String = data.id;var top: float = data.top
	var x0: float = data.deck[0];var x1: float = data.deck[1];var z0: float = data.deck[2];var z1: float = data.deck[3]
	var rail_role: String = data.get("rails","rail")
	var under := top-PLATE
	span(id+"_plate",Vector3(x0,under,z0),Vector3(x1,top,z1),"deck",id+"_beam_x-")
	slab(bodies,id+"_Deck",Vector3((x0+x1)/2,top-.05,(z0+z1)/2),Vector3(x1-x0,.1,z1-z0))
	# C150 edge beams, end beams and cross members under the plate.
	span(id+"_beam_x-",Vector3(x0,under-BEAM,z0),Vector3(x0+.075,under,z1),"frame",id+"_post_x-0")
	span(id+"_beam_x+",Vector3(x1-.075,under-BEAM,z0),Vector3(x1,under,z1),"frame",id+"_post_x+0")
	span(id+"_beam_z-",Vector3(x0,under-BEAM,z0),Vector3(x1,under,z0+.075),"frame",id+"_beam_x-")
	span(id+"_beam_z+",Vector3(x0,under-BEAM,z1-.075),Vector3(x1,under,z1),"frame",id+"_beam_x-")
	var bays := maxi(1,ceili((z1-z0)/1.2-.001))
	for k in range(1,bays):
		var z := lerpf(z0,z1,float(k)/bays)
		span("%s_cross%d"%[id,k],Vector3(x0+.075,under-.12,z-.035),Vector3(x1-.075,under,z+.035),"frame",id+"_beam_x-")
	# SHS 100 posts under both edge beams, at most 2.4 m apart, on base plates.
	var spans := maxi(1,ceili((z1-z0-.1)/SUPPORT_GAP-.001))
	for side in ["x-","x+"]:
		var x := x0+.05 if side=="x-" else x1-.05
		for k in spans+1:
			var z := lerpf(z0+.05,z1-.05,float(k)/spans)
			var plate := base_plate("%s_base_%s%d"%[id,side,k],Vector3(x,0,z),.30)
			span("%s_post_%s%d"%[id,side,k],Vector3(x-.05,.04,z-.05),Vector3(x+.05,under-BEAM,z+.05),"frame",plate)
	if top > 2.0:
		for side in ["x-","x+"]:
			var x := x0+.05 if side=="x-" else x1-.05
			var basis := Basis(Vector3.RIGHT,atan2(under-BEAM-.3,z1-z0-.2))
			box(id+"_brace_"+side,Vector3(x,(under-BEAM+.3)/2,(z0+z1)/2),Vector3(.008,.06,Vector2(z1-z0-.2,under-BEAM-.3).length()),"frame",id+"_post_"+side+"0",basis)
	# Edges: rails (R1) with openings where stairs arrive; work edges (R2).
	var stairs: Array = data.get("stairs",[])
	var off := TUBE+.012
	for edge in ["x-","x+","z-","z+"]:
		var kind: String = data.edges.get(edge,"rail")
		var along_x: bool = edge.begins_with("z")
		var outward: float = -1.0 if edge.ends_with("-") else 1.0
		var fixed: float = (z0 if edge=="z-" else z1) if along_x else (x0 if edge=="x-" else x1)
		var lo: float = x0 if along_x else z0;var hi: float = x1 if along_x else z1
		var inward := Vector3(0,0,-outward) if along_x else Vector3(-outward,0,0)
		if kind=="work":
			_nosing(id+"_nosing_"+edge,_edge_point(along_x,lo,top,fixed-outward*.025),_edge_point(along_x,hi,top,fixed-outward*.025),id+"_plate")
			continue
		# A rail runs to the shared corner post when the crossing edge has a rail.
		if data.edges.get("x-" if along_x else "z-","rail")=="rail":lo -= off
		if data.edges.get("x+" if along_x else "z+","rail")=="rail":hi += off
		var runs: Array = [[lo,hi]]
		for flight in stairs:
			if flight.edge != edge:continue
			# The opening ends at the stair's rail line: its end posts are the
			# stair rails' top posts.
			var c: float = flight.at;var w: float = float(flight.width)/2+.025
			var next: Array = []
			for r in runs:
				if c+w <= r[0] or c-w >= r[1]:next.append(r);continue
				if c-w-r[0] > .05:next.append([r[0],c-w])
				if r[1]-(c+w) > .05:next.append([c+w,r[1]])
			runs = next
			_nosing(id+"_nosing_stair",_edge_point(along_x,c-w+.025,top,fixed-outward*.025),_edge_point(along_x,c+w-.025,top,fixed-outward*.025),id+"_plate")
		for k in runs.size():
			var r: Array = runs[k]
			var a := _edge_point(along_x,r[0],top,fixed+outward*off);var b := _edge_point(along_x,r[1],top,fixed+outward*off)
			rail_run("%s_rail_%s%d"%[id,edge,k],a,b,top,inward,rail_role,id+"_beam_"+edge)
			if not data.get("rail_collision",true):continue
			var mid := (a+b)/2;mid.y = top+RAIL_TOP/2
			var size := Vector3(r[1]-r[0],RAIL_TOP,.04) if along_x else Vector3(.04,RAIL_TOP,r[1]-r[0])
			slab(bodies,"%s_Rail_%s%d"%[id,edge,k],mid,size)
	for k in stairs.size():
		stair_on_edge("%s_stair%d"%[id,k],data,stairs[k],bodies)

static func _edge_point(along_x: bool, s: float, y: float, fixed: float) -> Vector3:
	return Vector3(s,y,fixed) if along_x else Vector3(fixed,y,s)

func _nosing(id: String, a: Vector3, b: Vector3, carried_by: String) -> void:
	var along := b-a;along.y = 0;var length := along.length()
	if length < .01:return
	along = along/length
	box(id,(a+b)/2+Vector3(0,-.02,0),Vector3(length,.042,.05),"moving",carried_by,Basis(along,Vector3.UP,along.cross(Vector3.UP)),.002)

## The frame of a stair arriving at a deck edge: origin on the floor under the
## foot, local +x from the foot toward the deck, +y up, +z across.
static func stair_frame(data: Dictionary, flight: Dictionary) -> Transform3D:
	var x0: float = data.deck[0];var x1: float = data.deck[1];var z0: float = data.deck[2];var z1: float = data.deck[3]
	var run: float = flight.run;var c: float = flight.at
	var head: Vector3;var climb: Vector3
	match str(flight.edge):
		"x-":head = Vector3(x0,0,c);climb = Vector3.RIGHT
		"x+":head = Vector3(x1,0,c);climb = Vector3.LEFT
		"z-":head = Vector3(c,0,z0);climb = Vector3.BACK
		_:head = Vector3(c,0,z1);climb = Vector3.FORWARD
	return Transform3D(Basis(climb,Vector3.UP,climb.cross(Vector3.UP)),head-climb*run)

## A standard stair (S1) to a fixed deck edge: rails on both sides with
## collision, top cleats bolted to the deck's edge beam.
func stair_on_edge(id: String, data: Dictionary, flight: Dictionary, bodies: Node3D) -> void:
	var frame := stair_frame(data,flight)
	var deck: String = data.id
	stair(id,frame,{"run":float(flight.run),"rise":float(data.top),"width":float(flight.width),"risers":int(flight.risers),
		"top":deck+"_beam_"+str(flight.edge),"rails":"rail","collide":[data.get("rail_collision",true),data.get("rail_collision",true)],"bodies":bodies,"overrun":float(flight.get("rail_overrun",.3))})

## One flight in `frame` (see stair_frame). `spec`: run, rise, width, risers;
## top: the piece its stringer tops bolt to, or "posts" (its own top posts
## carry it, for a stair to a moving deck); rails: finish; collide: [low z
## side, high z side] rail collision; inside: stringers within the width
## (narrow S2/S3 stairs); ramp: false when the owner keeps its own ramp;
## bodies: collision parent; base: what the feet stand on ("floor"/"host");
## floor_y: the walking surface under the foot. Returns {"head_bar": pivot}
## when spec.head_bar (the pivot sits on the high-z top post; rotate it about
## local x: 0 closed across the stair, PI/2 raised).
func stair(id: String, frame: Transform3D, spec: Dictionary) -> Dictionary:
	var run: float = spec.run;var rise: float = spec.rise;var width: float = spec.width;var n: int = spec.risers
	var floor_y: float = spec.get("floor_y",0.0);var base: String = spec.get("base","floor")
	var role: String = spec.get("rails","rail");var inside: bool = spec.get("inside",false)
	var pitch := atan2(rise,run);var slope := rise/run;var length := Vector2(run,rise).length()
	var result := {}
	if spec.get("ramp",true):
		var normal := Vector3(-sin(pitch),cos(pitch),0)
		var ramp_center := Vector3(run/2,floor_y+rise/2,0)-normal*.05
		slab(spec.bodies,id+"_StairRamp",frame*ramp_center,Vector3(length,.1,width),frame.basis*Basis(Vector3.BACK,pitch))
	var depth: float = .15 if inside else .20
	var thick := .05
	var over := .07 # stringer top above the ramp line
	var tread_w: float = width-2*thick if inside else width
	var stringer_z: float = width/2-thick/2 if inside else width/2+thick/2
	# Stringers: level foot on a foot plate, plumb top at the head.
	var dv := depth/cos(pitch)
	var foot := floor_y+.015
	var x_bot := (foot+dv-over-floor_y)/slope
	var top_cut := run-(.0 if spec.get("top","")!="posts" else .02)
	for side in [-1,1]:
		var sid := "%s_stringer%d"%[id,side]
		var plate := "%s_foot%d"%[id,side]
		# The toe is cut plumb at the foot of the ramp: nothing passes the foot.
		var fx := maxf(x_bot/2,.1)
		span(plate,frame*Vector3(fx-.1,floor_y,side*stringer_z-.075),frame*Vector3(fx+.1,floor_y+.015,side*stringer_z+.075),"foundation",base)
		var outline := PackedVector2Array([Vector2(0,foot),Vector2(x_bot,foot),Vector2(top_cut,floor_y+slope*top_cut+over-dv),Vector2(top_cut,floor_y+slope*top_cut+over),Vector2(0,floor_y+over)])
		prism(sid,outline,frame*Transform3D(Basis.IDENTITY,Vector3(0,0,side*stringer_z)),thick,role,plate)
	# Treads centred on the ramp line (the walk never leaves them by more than
	# half a riser), open with no risers, each with a yellow nosing.
	var going := run/n
	for k in range(1,n):
		var cx := run*k/n;var ty := floor_y+rise*k/n
		var tid := "%s_tread%d"%[id,k]
		box(tid,frame*Vector3(cx,ty-.0175,0),Vector3(going+.01,.035,tread_w),"deck","%s_stringer1"%id,frame.basis)
		box(tid+"_nosing",frame*Vector3(cx-going/2+.025,ty-.02,0),Vector3(.05,.044,tread_w),"moving",tid,frame.basis,.002)
	# Top: cleats to the deck beam, or two posts down to the walking surface.
	var top: String = spec.get("top","")
	var rail_z: float = stringer_z
	var post_x := run-.045
	var top_posts := {}
	for side in [-1,1]:
		var sid := "%s_stringer%d"%[id,side]
		if top=="posts":
			var pid := "%s_toppost%d"%[id,side]
			var plate := base_plate(pid+"_base",frame*Vector3(post_x,floor_y,side*rail_z),.16,base)
			span(pid,frame*Vector3(post_x-.04,floor_y+.04,side*rail_z-.04),frame*Vector3(post_x+.04,floor_y+rise+STAIR_RAIL_TOP,side*rail_z+.04),role,plate)
			top_posts[side] = pid
		elif not top.is_empty():
			box(sid+"_cleat",frame*Vector3(run-.006,floor_y+rise-.1,side*stringer_z),Vector3(.012,.16,thick+.02),"frame",top,frame.basis)
	# Rails (R3) on both sides: posts on the stringer tops at most 1.5 m apart,
	# top rail 0.95 m over the nosing line running 0.3 m past the foot with a
	# downturn, mid rail 0.5 m. At the head they end on the stair's own top
	# posts, or on the deck rail's opening posts (which the deck draws).
	var end_x: float = post_x if top=="posts" else run-(TUBE+.012)
	var stations: Array = [.2]
	var bays := maxi(1,ceili((end_x-.2)/POST_GAP-.001))
	for k in range(1,bays+1):stations.append(lerpf(.2,end_x,float(k)/bays))
	var collide: Array = spec.get("collide",[false,false])
	var head_top: float = floor_y+rise+(STAIR_RAIL_TOP if top=="posts" else RAIL_TOP)
	var head_mid: float = floor_y+rise+(STAIR_RAIL_MID if top=="posts" else RAIL_MID)
	for side in [-1,1]:
		var z: float = side*rail_z
		var first := "%s_rail%d_post0"%[id,side]
		for k in stations.size()-1:
			var s: float = stations[k]
			tube("%s_rail%d_post%d"%[id,side,k],frame*Vector3(s,floor_y+slope*s+over-.01,z),frame*Vector3(s,floor_y+slope*s+STAIR_RAIL_TOP,z),TUBE,role,"%s_stringer%d"%[id,side])
		# R3 runs 0.3 m past the foot with a downturn where the floor allows
		# (`overrun`); where the footprint can't grow, the downturn is at the foot.
		var overrun: float = spec.get("overrun",.3)
		polyline("%s_rail%d_top"%[id,side],[frame*Vector3(-overrun,floor_y+STAIR_RAIL_TOP-.15,z),frame*Vector3(-overrun,floor_y+STAIR_RAIL_TOP,z),frame*Vector3(.0 if overrun>.01 else .2,floor_y+STAIR_RAIL_TOP+(slope*.2 if overrun<=.01 else .0),z),
			frame*Vector3(end_x-.12,floor_y+slope*(end_x-.12)+STAIR_RAIL_TOP,z),frame*Vector3(end_x,head_top,z)],TUBE,role,first,2)
		tube("%s_rail%d_mid"%[id,side],frame*Vector3(.2,floor_y+slope*.2+STAIR_RAIL_MID,z),frame*Vector3(end_x,head_mid,z),TUBE,role,first)
		if collide[0 if side<0 else 1]:
			var n_side := Vector3(-sin(pitch),cos(pitch),0)
			var c := Vector3(run/2,floor_y+rise/2,side*(width/2+.03))+n_side*.5
			slab(spec.bodies,"%s_Rail%d"%[id,side],frame*c,Vector3(length,1.0,.04),frame.basis*Basis(Vector3.BACK,pitch))
	if spec.get("head_bar",false):
		# The drop bar hinges on the high-z top post and closes across the head.
		var bar_side: int = spec.get("bar_side",1)
		var pivot := Node3D.new();pivot.name = id+"_HeadBar"
		var turn := Basis.IDENTITY if bar_side > 0 else Basis(Vector3.UP,PI)
		pivot.transform = frame*Transform3D(turn,Vector3(post_x,floor_y+rise+STAIR_RAIL_TOP-.06,bar_side*rail_z))
		pivot.set_meta("rest",pivot.transform)
		group.add_child(pivot)
		result.head_bar = pivot
		result.head_bar_carrier = top_posts.get(bar_side,"")
		result.head_bar_length = 2*rail_z
	return result

## Pose a drop bar: 0 closed across its opening, 1 raised upright.
static func pose_bar(pivot: Node3D, raised: float) -> void:
	var rest: Transform3D = pivot.get_meta("rest",pivot.transform)
	var xf := Transform3D(rest.basis*Basis(Vector3.RIGHT,PI/2*clampf(raised,0,1)),rest.origin)
	if not pivot.transform.is_equal_approx(xf):pivot.transform = xf

## A drop bar: a yellow tube from the pivot along -z (closed across the
## opening); pose it by rotating the pivot about x (PI/2 raised).
func drop_bar(id: String, pivot: Node3D, length: float, carried_by: String) -> void:
	var held_group := group;var held_surfaces := _surfaces;var held_pieces := _pieces;var held_name := _group_name
	group = null;_surfaces = {};_pieces = []
	begin(pivot)
	box(id+"_hinge",Vector3(0,0,0),Vector3(.07,.09,.07),"grip",carried_by)
	tube(id,Vector3(0,0,-.03),Vector3(0,0,-length),TUBE*1.2,"moving",id+"_hinge")
	box(id+"_end",Vector3(0,0,-length),Vector3(.05,.05,.03),"grip",id)
	finish()
	group = held_group;_surfaces = held_surfaces;_pieces = held_pieces;_group_name = held_name

# Moving decks ---------------------------------------------------------------
## A walkway that rides two telescopic rams on a sliding table (kit M), with
## its sliding leaf, its steep stair (S3) and the two drop bars: the deck's end
## bar and the stair-head bar, both closed whenever the deck is off its
## lowest working height, so the stair never leads into air. Visual only: the
## owner keeps the walkway's collision records (sweeps, riding, cargo).
## `g`: the owner's gallery data; side -1 (left) or 1; `segments`: the leaf's
## z runs. Nodes are in table space (x from the table centre, world y and z);
## pose them with pose_walkway.
func walkway(root: Node3D, title: String, g: Dictionary, side: int, table: Dictionary, segments: Array) -> Dictionary:
	var s := float(side)
	var d0: float = g.deck[0];var d1: float = g.deck[1];var z0: float = g.z[0];var z1: float = g.z[1]
	var low: float = g.heights[1];var high: float = g.heights[2]
	var table_top: float = table.thickness
	var off := TUBE+.012
	var nodes := {}
	var table_node := Node3D.new();table_node.name = title;root.add_child(table_node)
	var deck_node := Node3D.new();deck_node.name = "Deck";table_node.add_child(deck_node)
	var leaf_node := Node3D.new();leaf_node.name = "Leaf";deck_node.add_child(leaf_node)
	var edge_node := Node3D.new();edge_node.name = "WorkEdge";leaf_node.add_child(edge_node)
	nodes.merge({"table":table_node,"deck":deck_node,"leaf":leaf_node,"work_edge":edge_node,"stages":[],"low":low,"high":high,"side":side})
	var x := func(a: float) -> float:return s*a
	var lo := func(a: float, b: float) -> float:return minf(s*a,s*b)
	var hi := func(a: float, b: float) -> float:return maxf(s*a,s*b)
	# Deck frame (y 0 at the walking surface): plate, a 300 mm outer girder for
	# the 5.3 m span between rams, an inner channel, end and cross members.
	begin(deck_node)
	var gird := title+"_girder"
	span(title+"_plate",Vector3(lo.call(d0,d1),-PLATE,z0),Vector3(hi.call(d0,d1),0,z1),"deck",gird)
	span(gird,Vector3(lo.call(d1-.1,d1),-PLATE-.30,z0),Vector3(hi.call(d1-.1,d1),-PLATE,z1),"moving",title+"_ram0_head")
	span(title+"_inner",Vector3(lo.call(d0,d0+.075),-PLATE-BEAM,z0),Vector3(hi.call(d0,d0+.075),-PLATE,z1),"moving",title+"_cross0")
	var bays := maxi(1,ceili((z1-z0)/1.2-.001))
	for k in bays+1:
		# The end members run the full width: the end rails' clamps bolt to them.
		var z := lerpf(z0+.035,z1-.035,float(k)/bays)
		var wide: bool = k==0 or k==bays
		span("%s_cross%d"%[title,k],Vector3(lo.call(d0 if wide else d0+.075,d1 if wide else d1-.1),-PLATE-.12,z-.035),Vector3(hi.call(d0 if wide else d0+.075,d1 if wide else d1-.1),-PLATE,z+.035),"moving",gird)
	var ram_x := [lo.call(g.tower_x[0],g.tower_x[1]),hi.call(g.tower_x[0],g.tower_x[1])]
	for k in g.towers.size():
		var tz: Array = g.towers[k]
		span("%s_ram%d_bolster"%[title,k],Vector3(lo.call(g.tower_x[0],d1-.1),-PLATE-.30,tz[0]),Vector3(hi.call(g.tower_x[0],d1-.1),-PLATE,tz[1]),"moving",title+"_ram%d_head"%k)
		span("%s_ram%d_head"%[title,k],Vector3(ram_x[0]-.01,-.37,tz[0]-.01),Vector3(ram_x[1]+.01,-PLATE-.30,tz[1]+.01),"moving",title+"_ram%d_stage2"%k)
	# Rails (yellow: the deck moves): outer edge, head end, a knee rail at the
	# inner foot corner (the rolled calf passes over it) and the stair opening.
	rail_run(title+"_outer",Vector3(x.call(d1+off),0,z0+.04),Vector3(x.call(d1+off),0,z1+off),0.0,Vector3(-s,0,0),"moving",gird,"moving")
	rail_run(title+"_head",Vector3(x.call(d0),0,z1+off),Vector3(x.call(d1+off),0,z1+off),0.0,Vector3(0,0,-1),"moving","%s_cross%d"%[title,bays],"moving")
	var knee_a := Vector3(x.call(d0+.03),0,z0+.03);var stair_x: float = g.stair.x[0]
	var knee_b := Vector3(x.call(stair_x),0,z0+.03)
	for p in [knee_a,knee_b]:
		tube(title+"_knee_post",p+Vector3(0,-BEAM,0),p+Vector3(0,.5 if p==knee_a else RAIL_TOP,0),TUBE,"moving",title+"_cross0")
	tube(title+"_knee",knee_a+Vector3(0,.48,0),knee_b+Vector3(0,.48,0),TUBE,"moving",title+"_knee_post")
	_nosing(title+"_nosing_stair",Vector3(x.call(stair_x),0,z0+.025),Vector3(x.call(d1),0,z0+.025),title+"_plate")
	finish()
	var end_pivot := Node3D.new();end_pivot.name = "EndBar"
	var z_axis := Vector3(s,0,0)
	end_pivot.transform = Transform3D(Basis(Vector3.UP.cross(z_axis),Vector3.UP,z_axis),Vector3(x.call(d1+off),STAIR_RAIL_TOP,z0+.04))
	end_pivot.set_meta("rest",end_pivot.transform)
	deck_node.add_child(end_pivot)
	drop_bar(title+"_endbar",end_pivot,d1+off-stair_x,title+"_outer_post0")
	nodes.end_bar = end_pivot
	# The leaf: a plate that slides out of the deck's plate toward the leg, a
	# yellow nosing on its front edge, and at HIGH a toe board and knee rail.
	begin(leaf_node)
	for k in segments.size():
		var seg: Vector2 = segments[k]
		span("%s_leaf%d"%[title,k],Vector3(lo.call(0,.8),-.035,seg.x),Vector3(hi.call(0,.8),-.005,seg.y),"deck",title+"_plate")
		span("%s_leaf%d_nosing"%[title,k],Vector3(lo.call(0,.05),-.045,seg.x),Vector3(hi.call(0,.05),-.003,seg.y),"moving","%s_leaf%d"%[title,k])
	finish()
	begin(edge_node)
	for k in segments.size():
		var seg: Vector2 = segments[k]
		span("%s_toe%d"%[title,k],Vector3(lo.call(0,.04),-.005,seg.x),Vector3(hi.call(0,.04),.10,seg.y),"moving","%s_leaf%d"%[title,k])
		var posts := maxi(1,ceili((seg.y-seg.x-.1)/POST_GAP-.001))
		for j in posts+1:
			var pz := lerpf(seg.x+.05,seg.y-.05,float(j)/posts)
			tube("%s_edge%d_post"%[title,k],Vector3(x.call(.07),-.005,pz),Vector3(x.call(.07),.5,pz),TUBE,"moving","%s_leaf%d"%[title,k])
		tube("%s_edge%d_rail"%[title,k],Vector3(x.call(.07),.48,seg.x+.03),Vector3(x.call(.07),.48,seg.y-.03),TUBE,"moving","%s_edge%d_post"%[title,k])
	finish()
	# Rams: a slate sleeve on a base plate on the table, two chromed stages with
	# collars; the head plate stays under the deck at every height.
	begin(table_node)
	var table_x: float = table.half_width
	for k in g.towers.size():
		var tz: Array = g.towers[k]
		var plate := "%s_ram%d_base"%[title,k]
		var pz0: float = maxf(float(tz[0])-.025,float(g.stair.z[1]));var pz1: float = minf(float(tz[1])+.025,float(table.z[1]))
		span(plate,Vector3(maxf(ram_x[0]-.025,-table_x),table_top,pz0),Vector3(minf(ram_x[1]+.025,table_x),table_top+.025,pz1),"foundation","host")
		span("%s_ram%d_sleeve"%[title,k],Vector3(ram_x[0],table_top+.025,tz[0]),Vector3(ram_x[1],1.05,tz[1]),"frame",plate)
	finish()
	for k in g.towers.size():
		var tz: Array = g.towers[k]
		var c := Vector3((ram_x[0]+ram_x[1])/2,0,(float(tz[0])+float(tz[1]))/2)
		var pair: Array = []
		for j in [1,2]:
			var stage := Node3D.new();stage.name = "Ram%dStage%d"%[k,j];table_node.add_child(stage)
			begin(stage)
			var r: float = .14 if j==1 else .10
			var carrier: String = ("%s_ram%d_sleeve" if j==1 else "%s_ram%d_stage1")%[title,k]
			tube("%s_ram%d_stage%d"%[title,k,j],c+Vector3(0,-1.05,0),c,r,"metal",carrier,12)
			tube("%s_ram%d_collar%d"%[title,k,j],c+Vector3(0,-.035,0),c,r+.018,"grip","%s_ram%d_stage%d"%[title,k,j],12)
			finish()
			pair.append(stage)
		nodes.stages.append(pair)
	# The stair (S3, 41 degrees, decision B14): ochre stringers inside its 0.55 m,
	# open treads with yellow nosings over the owner's hidden ramp, rails both
	# sides, its own top posts to the table and the stair-head bar on them.
	var sx: float = (g.stair.x[0]+g.stair.x[1])/2
	var frame := Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.BACK.cross(Vector3.UP)),Vector3(x.call(sx),0,g.stair.z[0]))
	begin(table_node)
	var flight := stair(title+"_stair",frame,{"run":float(g.stair.z[1])-float(g.stair.z[0]),"rise":low-table_top,"width":float(g.stair.x[1])-float(g.stair.x[0]),
		"risers":int(g.stair.get("risers",9)),"floor_y":table_top,"base":"host","rails":"rail","inside":true,"top":"posts","ramp":false,
		"head_bar":true,"bar_side":-side,"overrun":0.0})
	finish()
	drop_bar(title+"_headbar",flight.head_bar,flight.head_bar_length,flight.head_bar_carrier)
	nodes.head_bar = flight.head_bar
	return nodes

## Pose a walkway's nodes from its owner's state: the table's x, the deck's
## walking height and the leaf's inner edge (|x| from the table centre).
static func pose_walkway(nodes: Dictionary, table_x: float, deck: float, inner: float) -> void:
	var table_node: Node3D = nodes.table
	if not is_equal_approx(table_node.position.x,table_x):table_node.position.x = table_x
	var deck_node: Node3D = nodes.deck
	if not is_equal_approx(deck_node.position.y,deck):deck_node.position.y = deck
	var leaf: Node3D = nodes.leaf
	var lx: float = float(nodes.side)*inner
	if not is_equal_approx(leaf.position.x,lx):leaf.position.x = lx
	var low: float = nodes.low;var high: float = nodes.high
	var edge: Node3D = nodes.work_edge
	if edge.visible != (deck > low+.001):edge.visible = deck > low+.001
	# The stages share the stroke: the inner stage's head stays under the deck.
	var f := clampf((deck-low)/maxf(high-low,.001),0,1)
	var tops := [lerpf(low-.41,high-1.26,f),deck-.37]
	for pair in nodes.stages:
		for j in 2:
			var stage: Node3D = pair[j]
			if not is_equal_approx(stage.position.y,tops[j]):stage.position.y = tops[j]
	# Both bars close as soon as the deck leaves its lowest working height.
	var raised := 1.0-clampf((deck-low-.02)/.08,0,1)
	pose_bar(nodes.end_bar,raised);pose_bar(nodes.head_bar,raised)
