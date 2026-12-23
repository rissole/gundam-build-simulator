extends "res://scripts/platform_kit.gd"
## The Foot cradle's structure and look (design/game/rig-redesign/foot.md,
## "Foot jig" table; language Part B): the roll head column on its base plate,
## the head carriage on guide rails with the slewing ring, the beam yoke, the
## clamp beams with their haunch and rail, the rear jaw bars, the toe carriage,
## the lead screw, the core prop, the pit plate with its nosing and the kit
## table. Drawn from the foot_jig layout data and merged per finish into one
## mesh per group that moves as one (the fixed frame, the ring's rotor, the
## beam frame, each rear jaw bar, the toe carriage, the core prop). Every piece
## names what carries it, so rig_support_chain_test walks each chain to the
## floor, and records its box, so foot_rig_test reads every piece of the roll
## frame against the foot and the sole pallet. Standard fittings (the slewing
## ring, the head's guide rails) are rig kit GLBs merged into the same meshes.
## Nothing here collides: the cradle keeps its own solids (foot_jig.gd).
const Dressing = preload("res://scripts/hangar_dressing.gd")
## The foot rig's drawing: its guides, wheel flanges and chain tray cross the pit's edge.
const RigLook = preload("res://scripts/foot_rig_look.gd")
## The handle kit's models: where the roll lever's valve block has its ports.
const RigKit = preload("res://scripts/rig_kit.gd")
const KIT_DIR := "res://assets/rig-kit/"
## Rig kit paint names -> finish roles.
const PAINT := {"slate":"frame","deep_slate":"foundation","deck":"deck","yellow":"moving","ochre":"rail",
	"steel":"metal","steel_thread":"metal","bronze":"metal","graphite":"grip","rubber":"grip"}
## Rig kit node -> the part of its fitting it belongs to (file names, never shown).
const PARTS := {"SlewingRing":"stator","Pinion":"stator","Rotor":"rotor","RailCarriage":"rail","Carriage":"block"}
const HOSE := .0125
## One hazard tile: two 100 mm bands at 45 degrees (language B1).
const BAND_TILE := .2828

static var _fittings: Dictionary = {}
static var _hazard: StandardMaterial3D
static var _rubber_paint: StandardMaterial3D
static var _bolt: ArrayMesh
var _stripes: SurfaceTool
var _rubber: SurfaceTool

# Shared dimensions (world unless noted; "local" is the beam frame, whose
# origin is the roll pivot).
var spec: Dictionary
var ax: float
var ay: float
var z0: float
var west: float
var east: float
var north: float
var face: float
var top: float
## World z of the head plate's front, where the slewing ring bolts on.
var mount: float
## Local z of the rotor's face, where the yoke hub bolts on.
var rotor_face: float

func build(jig: Node3D) -> void:
	spec = jig.spec
	var hc: Vector3 = AssemblyRuntime.vec(spec.head.center);var hs: Vector3 = AssemblyRuntime.vec(spec.head.size)
	ax = jig.axis.x;ay = jig.axis.y;z0 = hc.z
	west = hc.x-hs.x/2;east = hc.x+hs.x/2;north = hc.z-hs.z/2;face = hc.z+hs.z/2;top = hc.y+hs.y/2
	mount = face+.126;rotor_face = mount+.10-z0
	_roll_head(jig)
	_pit(jig)
	_kit_table()
	finish()
	begin(jig.roll_pivot,"FootCradleRotor")
	fitting("ring_rotor","slewing_ring",Transform3D(Basis.IDENTITY,Vector3(0,0,mount-z0)),"ring_stator","rotor",["steel"])
	# The yoke's hub plate is the rotor's face: it stays when the beams fold away.
	tube("yoke_hub",Vector3(0,0,rotor_face),Vector3(0,0,rotor_face+.03),.34,"moving","ring_rotor",20)
	finish()
	_beam_frame(jig)
	_jaw_bars(jig)
	_toe_carriage(jig)
	_prop(jig)

# Groups -------------------------------------------------------------------
## Commit the group, with its rubber and its hazard faces.
func finish() -> void:
	if group == null:return
	var node := group
	super()
	if _rubber != null:
		node.add_child(_drawn("Kit_rubber",_rubber.commit(),rubber()));_rubber = null
	if _stripes != null:
		_stripes.index()
		node.add_child(_drawn("Kit_hazard",_stripes.commit(),hazard()));_stripes = null

static func _drawn(title: String, mesh: Mesh, paint: Material) -> MeshInstance3D:
	var node := MeshInstance3D.new();node.name = title;node.mesh = mesh;node.material_override = paint
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;node.set_meta("platform_kit_mesh",true)
	return node

## Rubber (hoses, the table mat, the prop's well) is plain matte black: the
## painted finishes mottle thin dark pieces.
func _add(role: String, mesh: Mesh, xf: Transform3D) -> void:
	if role != "rubber":
		super(role,mesh,xf);return
	if _rubber == null:
		_rubber = SurfaceTool.new();_rubber.begin(Mesh.PRIMITIVE_TRIANGLES)
	_rubber.append_from(mesh,0,xf)

static func rubber() -> StandardMaterial3D:
	if _rubber_paint == null:
		_rubber_paint = StandardMaterial3D.new();_rubber_paint.albedo_color = Color("24272b");_rubber_paint.roughness = .92
	return _rubber_paint

## A hex bolt head standing on a face at `at`, its axis along `normal`:
## machined steel, or painted over with the member it holds (`role`).
func bolt(at: Vector3, normal: Vector3, scale: float = 1.0, role: String = "metal") -> void:
	var y := normal.normalized()
	var x := (Vector3.UP.cross(y) if absf(y.y) < .99 else Vector3.RIGHT).normalized()
	if _bolt == null:_bolt = _tube_mesh(.012,.013,6)
	_add(role,_bolt,Transform3D(Basis(x,y,x.cross(y).normalized())*Basis.from_scale(Vector3.ONE*scale),at+y*.006*scale))

## Black and yellow bands on one face: a quad at `xf` (its x and y span the
## face, +z faces out), `size` metres.
func stripes(xf: Transform3D, size: Vector2) -> void:
	if _stripes == null:
		_stripes = SurfaceTool.new();_stripes.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := size/2
	var corners: Array[Vector2] = [Vector2(-h.x,-h.y),Vector2(h.x,-h.y),Vector2(h.x,h.y),Vector2(-h.x,h.y)]
	var normal := xf.basis.z.normalized()
	for tri: Array in [[0,1,2],[0,2,3]]:
		var order: Array = tri
		var p: Array = order.map(func(i):return xf*Vector3(corners[i].x,corners[i].y,0))
		# Godot's front winding is clockwise.
		if (p[1]-p[0]).cross(p[2]-p[0]).dot(normal) > 0:order = [tri[0],tri[2],tri[1]]
		for i: int in order:
			_stripes.set_normal(normal);_stripes.set_uv(corners[i]/BAND_TILE)
			_stripes.add_vertex(xf*Vector3(corners[i].x,corners[i].y,0))

## The hangar's hazard bands (hangar_dressing.gd), on this look's metric face UVs.
static func hazard() -> StandardMaterial3D:
	if _hazard != null:return _hazard
	_hazard = StandardMaterial3D.new();_hazard.albedo_texture = Dressing.hazard_texture()
	_hazard.roughness = .6;_hazard.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return _hazard

## A deck plate (tread on its top face), with shallow pockets in the top face
## (slots) if any. It leaves out the deck finish's painted border, which the
## shader draws from each face's half-extents: on the cradle that ochre stays
## with the nosing.
func deck_plate(id: String, center: Vector3, size: Vector3, carried_by: String, pockets: Array = [], bevel: float = .002) -> void:
	var xf := Transform3D(Basis.IDENTITY,center)
	var arrays: Array = Geometry.box(size,bevel,{} if pockets.is_empty() else {"1+":pockets}).surface_get_arrays(0)
	var half: PackedVector2Array = arrays[Mesh.ARRAY_TEX_UV2]
	for i in half.size():half[i] += Vector2.ONE
	arrays[Mesh.ARRAY_TEX_UV2] = half
	var mesh := ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	_add("deck",mesh,xf)
	_piece(id,xf,size,carried_by,"deck")

## A rig kit GLB merged into this group's finishes at `xf`: one `part` of it
## (PARTS: its fixed body, or one moving part), less the paints in `drop`.
## One piece, the box round what was taken.
func fitting(id: String, file: String, xf: Transform3D, carried_by: String, part: String, drop: Array = []) -> void:
	var bounds := AABB();var found := false
	for surface: Dictionary in _fitting(file):
		if PARTS.get(surface.node,"") != part or surface.paint in drop:continue
		_add(PAINT[surface.paint],surface.mesh,xf*surface.xf)
		var box: AABB = surface.xf*surface.mesh.get_aabb()
		bounds = bounds.merge(box) if found else box
		found = true
	if not found:
		push_error("Rig kit %s has no %s"%[file,part]);return
	_piece(id,xf*Transform3D(Basis.IDENTITY,bounds.get_center()),bounds.size,carried_by,"frame")

static func _fitting(file: String) -> Array:
	if _fittings.has(file):return _fittings[file]
	var scene: Node = (load(KIT_DIR+file+".glb") as PackedScene).instantiate()
	var parts: Array = []
	_collect(scene,Transform3D.IDENTITY,parts)
	scene.free()
	_fittings[file] = parts
	return parts

static func _collect(node: Node, xf: Transform3D, parts: Array) -> void:
	var here: Transform3D = xf*(node as Node3D).transform if node is Node3D else xf
	if node is MeshInstance3D and node.mesh != null:
		for s in node.mesh.get_surface_count():
			var paint: Material = node.mesh.surface_get_material(s)
			var paint_name := str(paint.resource_name) if paint != null else ""
			parts.append({"node":str(node.name),"paint":paint_name if PAINT.has(paint_name) else "slate","xf":here,"mesh":_finished(node.mesh,s)})
	for child in node.get_children():_collect(child,here,parts)

## One kit surface in the finish shader's vertex format: metric UVs, no
## flange lines (small UV2), no chips (alpha 0), tangents for its grain.
static func _finished(mesh: Mesh, s: int) -> ArrayMesh:
	var arrays: Array = mesh.surface_get_arrays(s)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
	var normals: PackedVector3Array = arrays[Mesh.ARRAY_NORMAL]
	var indices: Variant = arrays[Mesh.ARRAY_INDEX]
	var count: int = indices.size() if indices != null else vertices.size()
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in count:
		var i: int = indices[k] if indices != null else k
		var p := vertices[i];var n := normals[i]
		var axis := n.abs().max_axis_index()
		surface.set_normal(n);surface.set_color(Color(1,1,1,0))
		surface.set_uv(Vector2(p[(axis+1)%3],p[(axis+2)%3]));surface.set_uv2(Vector2(.05,.05))
		surface.add_vertex(p)
	surface.index();surface.generate_tangents()
	return surface.commit()

## A lead screw along z about its own axis: a core with one raised thread of
## `lead` metres per turn, so it reads as turning.
static func screw_mesh(length: float, radius: float, lead: float) -> ArrayMesh:
	var surface := SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.append_from(_tube_mesh(length,radius,10),0,Transform3D(Basis(Vector3.RIGHT,PI/2),Vector3.ZERO))
	var crest := radius*1.25;var half := lead*.2;var per_turn := 8
	var steps := int((length-2*half)/(lead/per_turn))
	for k in steps:
		var a0 := TAU*k/per_turn;var a1 := TAU*(k+1)/per_turn
		var za := -length/2+half+lead*k/per_turn;var zb := za+lead/per_turn
		var d0 := Vector3(cos(a0),sin(a0),0);var d1 := Vector3(cos(a1),sin(a1),0)
		var out := (d0+d1).normalized()
		var quads: Array = [
			[[d0*crest+Vector3(0,0,za-half),d1*crest+Vector3(0,0,zb-half),d1*crest+Vector3(0,0,zb+half),d0*crest+Vector3(0,0,za+half)],out],
			[[d0*radius+Vector3(0,0,za-half),d1*radius+Vector3(0,0,zb-half),d1*crest+Vector3(0,0,zb-half),d0*crest+Vector3(0,0,za-half)],Vector3(0,0,-1)],
			[[d0*radius+Vector3(0,0,za+half),d1*radius+Vector3(0,0,zb+half),d1*crest+Vector3(0,0,zb+half),d0*crest+Vector3(0,0,za+half)],Vector3(0,0,1)]]
		for quad: Array in quads:
			var q: Array = quad[0]
			_tri(surface,[q[0],q[1],q[2]],quad[1]);_tri(surface,[q[0],q[2],q[3]],quad[1])
	surface.index();surface.generate_tangents()
	return surface.commit()

func _mesh(parent: Node3D, title: String, mesh: Mesh, role: String, at: Vector3) -> MeshInstance3D:
	var node := MeshInstance3D.new();node.name = title;node.mesh = mesh;node.material_override = material(role)
	if role in ["metal","grip"]:node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Readable sibling names (ToeJaw, ToeJaw2): tests find them by name.
	node.position = at;parent.add_child(node,true)
	return node

## A plate standing on a face: `outline` in metres (u out of the face, v up).
static func _out(at: Vector3, away: Vector3) -> Transform3D:
	return Transform3D(Basis(away,Vector3.UP,away.cross(Vector3.UP)),at)

# Fixed frame ----------------------------------------------------------------
## The roll head: the column on its base plate, grout pad and anchors; the
## head carriage on two guide rails with the slewing ring, its gearbox and
## motor; the roll lever's mounting plate and its hose pair to the motor.
func _roll_head(jig: Node3D) -> void:
	begin(jig,"FootCradle")
	span("head_grout",Vector3(west-.12,0,north-.12),Vector3(east+.12,.02,face+.12),"foundation","floor")
	span("head_base",Vector3(west-.10,.02,north-.10),Vector3(east+.10,.05,face+.10),"foundation","head_grout")
	for x: float in [west-.05,ax,east+.05]:
		for z: float in [north-.05,face+.05]:bolt(Vector3(x,.05,z),Vector3.UP,1.6)
	box("head_column",Vector3(ax,(top+.05)/2,z0),Vector3(east-west,top-.05,face-north),"frame","head_base",Basis.IDENTITY,.012)
	span("head_cap",Vector3(west+.02,top,north+.02),Vector3(east-.02,top+.02,face-.10),"foundation","head_column")
	for x: float in [west+.06,east-.06]:
		for z: float in [north+.06,face-.14]:bolt(Vector3(x,top+.02,z),Vector3.UP)
	# Gusset feet on the north face and both sides. The beams' roots sweep past
	# the south face, so it carries none.
	var gusset := PackedVector2Array([Vector2(0,0),Vector2(.09,0),Vector2(0,.24)])
	for k in 2:prism("head_gusset_n%d"%k,gusset,_out(Vector3(ax+(-.38 if k==0 else .38),.05,north),Vector3.FORWARD),.016,"frame","head_base")
	prism("head_gusset_w",gusset,_out(Vector3(west,.05,z0),Vector3.LEFT),.016,"frame","head_base")
	prism("head_gusset_e",gusset,_out(Vector3(east,.05,z0),Vector3.RIGHT),.016,"frame","head_base")
	# The roll lever's valve block (rig kit: its own back plate and gussets)
	# bolts to a mounting plate on the toe-end face.
	var lever: Vector3 = jig.roll_lever()
	span("roll_bracket",Vector3(lever.x-.10,lever.y-.225,north-.006),Vector3(lever.x+.10,lever.y-.015,north),"foundation","head_column")
	# Its hose pair, from the block's two ports: under the block, round the
	# corner, up the aisle face in clips, over the top and the head plate to the motor.
	var hx := west-HOSE;var hy := top+HOSE;var motor := mount+.324
	var pivot: Vector3 = RigKit.at("jog_lever_side","Lever").origin
	for k in 2:
		# The kit block faces the toe end: its right is the cradle's west.
		var from: Vector3 = (RigControls.JOG_PORTS[k] as Vector3)-pivot
		var port := lever+Vector3(-from.x,from.y,-from.z)
		var y: float = lever.y-.26+.032*k;var z: float = face-.04-.032*k;var x: float = ax-.045+.032*k
		polyline("roll_hose%d"%k,[port,Vector3(port.x,y,port.z),Vector3(hx,y,port.z),Vector3(hx,y,z),Vector3(hx,hy,z),Vector3(x,hy,z),
			Vector3(x,hy,face+.045),Vector3(x,ay+.585,face+.045),Vector3(x,ay+.585,motor),Vector3(x,ay+.54,motor)],HOSE,"rubber","head_column",3)
	for y: float in [.9,1.25]:box("roll_hose_clip_%d"%int(y*100),Vector3(west-.016,y,face-.056),Vector3(.032,.03,.085),"frame","head_column")
	box("roll_hose_clip_top",Vector3((west+ax)/2,top+.016,face-.056),Vector3(.03,.032,.085),"frame","head_column")
	# Guide rails and carriage blocks (kit) on the south face. Kept inside the
	# beams' swept circle: nothing here is more than 0.77 m from the roll axis.
	var along := Basis(Vector3(0,1,0),Vector3(0,0,1),Vector3(1,0,0))
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e";var x: float = ax+side*.40
		fitting("head_rail_"+name,"rail_carriage",Transform3D(along*Basis.from_scale(Vector3(.94,1,1)),Vector3(x,.99,face)),"head_column","rail")
		for k in 2:fitting("head_block_%s%d"%[name,k],"rail_carriage",Transform3D(along,Vector3(x,.74+.56*k,face)),"head_rail_"+name,"block")
	box("head_plate",Vector3(ax,(.62+ay+.55)/2,face+.106),Vector3(1.0,ay+.55-.62,.04),"frame","head_block_w0",Basis.IDENTITY,.006)
	fitting("ring_stator","slewing_ring",Transform3D(Basis.IDENTITY,Vector3(ax,ay,mount)),"head_plate","stator")

## The pit under the cradle: a slotted floor plate in four panels inside a
## 50 mm yellow nosing, striped bands on the floor at both ends, the core
## prop's coaming, well and cylinder head, and the duct cover from the prop's post.
## The foot rig (foot_rig_look.gd) shares the pit: its lift deck lies 4 mm
## over the plate, its guides, wheel flanges and chain tray cross the south
## edge through gaps in the nosing, and its cradle and sole pallet #1 rise
## round the coaming, which stays inside the pallet's centre opening.
func _pit(jig: Node3D) -> void:
	var pit: Dictionary = spec.pit
	var x0: float = pit.x[0];var x1: float = pit.x[1];var pz0: float = pit.z[0];var pz1: float = pit.z[1]
	var panels := 4;var run: float = (pz1-pz0)/panels
	for k in panels:
		var size := Vector3(x1-x0-.008,.007,run-.006)
		var slots: Array = []
		for ix in 4:
			for iz in 4:slots.append({"rect":Rect2(Vector2(size.z*((iz+.5)/4-.5)-.0175,size.x*((ix+.5)/4-.5)-.15),Vector2(.035,.30)),"depth":.005})
		deck_plate("pit_plate_%d"%k,Vector3((x0+x1)/2,.0065,pz0+run*(k+.5)),size,"floor",slots)
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e";var edge: float = x0 if side < 0 else x1
		span("pit_nosing_"+name,Vector3(edge,.003,pz0-.05),Vector3(edge+side*.05,.016,pz1+.05),"moving","floor")
		var end: float = pz0 if side < 0 else pz1
		if side < 0:span("pit_nosing_n",Vector3(x0,.003,end),Vector3(x1,.016,end+side*.05),"moving","floor")
		stripes(Transform3D(Basis(Vector3.RIGHT,Vector3.FORWARD,Vector3.UP),Vector3((x0+x1)/2,.0045,end+side*.12)),Vector2(x1-x0+.1,.1))
	# The south nosing stops either side of what the foot rig runs across it:
	# the chain tray, and each guide with the wheel flange inside it.
	var tray: float = ax+float(RigLook.CHAIN.x);var gauge: float = RigLook.GAUGE;var rail: float = RigLook.RAIL.x/2
	var gaps: Array = [[tray-.075,tray+.075],[ax-gauge-rail-.01,ax-gauge+rail+.025],[ax+gauge-rail-.025,ax+gauge+rail+.01]]
	var from := x0;var n := 0
	for gap: Array in gaps+[[x1,x1]]:
		# Shorter than 0.1 m between two gaps: left out.
		if float(gap[0])-from >= .1:
			span("pit_nosing_s%d"%n,Vector3(from,.003,pz1),Vector3(gap[0],.016,pz1+.05),"moving","floor");n += 1
		from = maxf(from,gap[1])
	# The prop rises through a 6 mm plate coaming round its pads, out of a
	# dark well. The foot rig's cradle rises round it: its side members stand
	# 9 mm outside, and its back-bolt housings come up 10 mm behind the pads,
	# so the south wall has 2 mm each side. The bogie's belly passes 20 mm
	# over it. The ram runs in the head of its cylinder, hung under the
	# coaming below the floor.
	var p: Dictionary = spec.prop
	var pz: float = p.z;var half: float = float(p.column)/2
	var wall := .006
	var lo := Vector3(ax-.325,-.4,pz-half-.005);var hi := Vector3(ax+.325,.04,pz+.142)
	var mid := (lo+hi)/2;var tall := hi.y-lo.y
	box("prop_collar_n",Vector3(mid.x,mid.y,lo.z-wall/2),Vector3(hi.x-lo.x+2*wall,tall,wall),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_collar_s",Vector3(mid.x,mid.y,hi.z+wall/2),Vector3(hi.x-lo.x+2*wall,tall,wall),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_collar_w",Vector3(lo.x-wall/2,mid.y,mid.z),Vector3(wall,tall,hi.z-lo.z),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_collar_e",Vector3(hi.x+wall/2,mid.y,mid.z),Vector3(wall,tall,hi.z-lo.z),"foundation","floor",Basis.IDENTITY,.002)
	box("prop_well",Vector3(mid.x,.0085,mid.z),Vector3(hi.x-lo.x,.011,hi.z-lo.z),"rubber","floor",Basis.IDENTITY,.001)
	span("prop_cylinder",Vector3(ax-.13,lo.y-.22,lo.z-.005),Vector3(ax+.13,lo.y,pz+.13),"foundation","prop_collar_n")
	# The duct runs to the base plate of the prop lever's post (the handle
	# kit's column: its hose pair comes down its west face into the duct).
	var post: Vector3 = (jig.kit.parts.prop.base as Node3D).global_position
	span("prop_duct",Vector3(x1+.05,0,pz-.07),Vector3(post.x-RigControls.POST_BASE/2,.025,pz+.07),"foundation","floor")

## The kit table: SHS 60 legs on foot plates with levelling feet, an apron, a
## deck top with a rubber mat (its top is the table's), a lower shelf.
func _kit_table() -> void:
	var c: Vector3 = AssemblyRuntime.vec(spec.kit_table.center);var s: Vector3 = AssemblyRuntime.vec(spec.kit_table.size)
	var x0 := c.x-s.x/2;var x1 := c.x+s.x/2;var tz0 := c.z-s.z/2;var tz1 := c.z+s.z/2;var height := c.y+s.y/2
	for ix in 2:
		for iz in 3:
			var x: float = [x0+.05,x1-.05][ix];var z: float = [tz0+.05,c.z,tz1-.05][iz]
			var leg := "table_leg_%d%d"%[ix,iz]
			span(leg+"_plate",Vector3(x-.06,0,z-.06),Vector3(x+.06,.012,z+.06),"foundation","floor")
			tube(leg+"_foot",Vector3(x,.012,z),Vector3(x,.035,z),.018,"metal",leg+"_plate")
			span(leg,Vector3(x-.03,.035,z-.03),Vector3(x+.03,height-.045,z+.03),"frame",leg+"_foot")
	for ix in 2:
		var x: float = [x0+.05,x1-.05][ix]
		span("table_apron_%d"%ix,Vector3(x-.03,height-.125,tz0+.02),Vector3(x+.03,height-.045,tz1-.02),"frame","table_leg_%d0"%ix)
		span("table_stretcher_%d"%ix,Vector3(x-.03,.14,tz0+.02),Vector3(x+.03,.20,tz1-.02),"frame","table_leg_%d0"%ix)
	for iz in 2:
		var z: float = [tz0+.05,tz1-.05][iz]
		span("table_end_apron_%d"%iz,Vector3(x0+.02,height-.125,z-.03),Vector3(x1-.02,height-.045,z+.03),"frame","table_leg_0%d"%(iz*2))
	deck_plate("table_shelf",Vector3(c.x,.21,c.z),Vector3(s.x-.05,.02,s.z-.05),"table_stretcher_0")
	deck_plate("table_top",Vector3(c.x,height-.024,c.z),Vector3(s.x,.042,s.z),"table_leg_00",[],.003)
	box("table_mat",Vector3(c.x,height-.0015,c.z),Vector3(s.x-.06,.003,s.z-.06),"rubber","table_top",Basis.IDENTITY,.001)

# Beam frame -----------------------------------------------------------------
## Everything that rolls with the beams: the yoke on the rotor, both beams
## with their haunches and rails, the STOW stops, the rear jaws' slide plates,
## the handwheel's gearbox and the lead screw's bearing block, the rear clamp
## toggle's bracket, and the rear clamps' linkage: a torque shaft under each
## beam and the rods across the yoke through a bell crank.
## Sole pallet #1 rises under the beams to HANDOVER (foot_rig_test reads every
## piece here against it): its lift lugs stand against the beams' outer faces
## up to 48 mm over the beams' undersides, 1.24 m and 4.14 m from the beams'
## root, and its plate 52 mm under them from 1.0 m on. So what hangs under a
## beam stays inside the beam's width, and what stands on its outer face stays
## off the lugs' places or above them.
func _beam_frame(jig: Node3D) -> void:
	var b: Dictionary = spec.beams;var c: Dictionary = spec.carriage
	var bx: float = b.x;var by: float = b.y;var bw: float = b.size[0];var bh: float = b.size[1]
	var root: float = float(b.z[0])-z0;var tip: float = float(b.z[1])-z0
	var beam_top := by+bh/2;var beam_low := by-bh/2;var outer := bx+bw/2;var inner := bx-bw/2
	var r := rotor_face
	var cross_top := by+.10
	var first: float = float(spec.rear_jaws.z[0])-z0
	begin(jig.beams,"FootCradleBeams")
	# Yoke: a tapered box bolted to the hub plate on the rotor, down to the
	# cross member, with a cap plate and a wing gusset each side of its foot.
	# It stays clear of the ring's gearbox and motor through the whole 90 degree roll.
	for k in 12:
		if k < 8 or k > 10:bolt(Vector3(cos(TAU*k/12)*.29,sin(TAU*k/12)*.29,r+.03),Vector3.BACK)
	prism("yoke_web",PackedVector2Array([Vector2(-.22,-.2),Vector2(.22,-.2),Vector2(.45,cross_top),Vector2(-.45,cross_top)]),Transform3D(Basis.IDENTITY,Vector3(0,0,r+.08)),.10,"moving","yoke_hub")
	span("yoke_cap",Vector3(-.24,-.2,r+.03),Vector3(.24,-.184,r+.14),"moving","yoke_web")
	for x: float in [-.13,.13]:bolt(Vector3(x,-.25,r+.13),Vector3.BACK,1.3)
	for x: float in [-.27,0,.27]:bolt(Vector3(x,-.33,r+.13),Vector3.BACK,1.3)
	box("yoke_cross",Vector3(0,by,r+.09),Vector3(2*outer,.20,.12),"moving","yoke_web",Basis.IDENTITY,.008)
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		prism("yoke_wing_"+name,PackedVector2Array([Vector2(side*.45,cross_top),Vector2(side*.66,cross_top),Vector2(side*.335,-.285)]),Transform3D(Basis.IDENTITY,Vector3(0,0,r+.08)),.016,"moving","yoke_cross")
		# The beam (its solid is foot_jig's).
		box("beam_"+name,Vector3(side*bx,by,(root+tip)/2),Vector3(bw,bh,tip-root),"moving","yoke_cross",Basis.IDENTITY,.008)
		# Root haunch: 0.30 m deep at the yoke, back to the beam's depth in
		# 0.8 m, under the beam's inner half; the clamp shaft runs under the outer half.
		var haunch := .042
		prism("beam_haunch_"+name,PackedVector2Array([Vector2(root,beam_low),Vector2(root+.8,beam_low),Vector2(root,beam_low-.14)]),
			Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(side*(inner+.005+haunch/2),0,0)),haunch,"moving","beam_"+name)
		# A gusset plate in the corner, under the toe carriage's travel.
		prism("yoke_gusset_"+name,PackedVector2Array([Vector2(side*inner,-(r+.15)),Vector2(side*(inner-.32),-(r+.15)),Vector2(side*inner,-(r+.47))]),
			Transform3D(Basis(Vector3.RIGHT,Vector3.FORWARD,Vector3.UP),Vector3(0,beam_low+.006,0)),.012,"moving","yoke_cross")
		# The toe carriage's rail, from the STOW stop to past JOINED.
		var stow: float = float(c.z_joined)-float(c.offsets.stow)-z0-float(c.size[2])/2
		var joined: float = float(c.z_joined)-z0+float(c.size[2])/2
		span("beam_rail_"+name,Vector3(side*bx-.017,beam_top,stow-.07),Vector3(side*bx+.017,beam_top+.016,joined+.07),"metal","beam_"+name)
		span("stow_stop_"+name,Vector3(side*inner+side*.005,beam_top,stow-.05),Vector3(side*outer-side*.005,beam_top+.08,stow-.002),"frame","beam_"+name)
		stripes(Transform3D(Basis.IDENTITY,Vector3(side*bx,beam_top+.04,stow-.001)),Vector2(bw-.014,.074))
		# A wear plate under each rear jaw; the jaw slides out across it.
		for k in spec.rear_jaws.z.size():
			var z: float = float(spec.rear_jaws.z[k])-z0
			span("jaw_slide_%s%d"%[name,k],Vector3(side*(inner-.005),beam_top,z-.12),Vector3(side*(outer+.06),beam_top+.012,z+.12),"metal","beam_"+name)
		# Rear clamp linkage: a torque shaft in two hangers under the beam's
		# outer half, 12 mm or more over the pallet's plate. A crank at each
		# end comes out under the beam and up its outer face: to the jaw bar's
		# pin at one end, to the rod across the yoke at the other.
		var sx := side*(outer-.028);var sy := beam_low-.022
		var yoke_z: float = r+(.169 if side < 0 else .225)
		for k in 2:
			var z: float = [root+.95,first-.55][k]
			span("clamp_hanger_%s%d"%[name,k],Vector3(sx-.019,beam_low-.04,z-.02),Vector3(sx+.019,beam_low,z+.02),"moving","beam_"+name)
		tube("clamp_shaft_"+name,Vector3(sx,sy,yoke_z-.012),Vector3(sx,sy,first-.10),.011,"metal","clamp_hanger_%s0"%name)
		for end: Array in [["yoke",yoke_z-.012,yoke_z+.012,.012,.038,beam_top+.065],["jaw",first-.125,first-.10,.047,.073,beam_top+.10]]:
			var crank := "clamp_%s_"+str(end[0])+"_"+name
			span(crank%"foot",Vector3(side*(outer-.047),beam_low-.04,end[1]),Vector3(side*(outer+float(end[4])),beam_low-.008,end[2]),"moving","clamp_shaft_"+name)
			span(crank%"arm",Vector3(side*(outer+float(end[3])),beam_low-.04,end[1]),Vector3(side*(outer+float(end[4])),end[5],end[2]),"moving",crank%"foot")
		# The rod from this side's arm to the bell crank on the cross member.
		tube("clamp_rod_"+name,Vector3(side*(outer+.025),beam_top+.045,yoke_z),Vector3(-side*.012,beam_top+.045,yoke_z),.009,"metal","clamp_arm_yoke_"+name)
	# The bell crank turns on a seat off the cross member: the west rod pulls
	# one end, the other pushes the east rod, so both jaw bars open outward.
	span("clamp_crank_seat",Vector3(-.05,cross_top-.012,r+.15),Vector3(.05,cross_top,r+.26),"moving","yoke_cross")
	box("clamp_crank",Vector3(0,cross_top+.008,r+.197),Vector3(.036,.016,.10),"moving","clamp_crank_seat",Basis.IDENTITY,.004)
	bolt(Vector3(0,cross_top+.016,r+.197),Vector3.UP,1.4)
	for x: float in [-.3,0,.3]:
		for y: float in [by-.06,by+.06]:bolt(Vector3(x,y,r+.15),Vector3.BACK)
	# West beam, outer face: the handwheel's gearbox (its lamp stands on top),
	# the lead screw to a bearing block by the yoke, the rear clamps' toggle
	# bracket. All of it rides 22 mm or more over the pallet's lift lugs.
	var hub: Vector3 = jig.wheel_hub()
	var screw_x := -outer-.045;var screw_y := by+.04
	box("carriage_gearbox",Vector3(-outer-.085,(by-.10)/2,hub.z),Vector3(.17,-.10-by,.24),"frame","beam_w",Basis.IDENTITY,.01)
	for y: float in [-.15,by+.05]:
		for z: float in [hub.z-.09,hub.z+.09]:bolt(Vector3(-outer-.17,y,z),Vector3.LEFT)
	span("screw_bearing",Vector3(-outer-.085,screw_y-.05,r+.21),Vector3(-outer,screw_y+.05,r+.27),"frame","beam_w")
	var from: float = r+.27;var to: float = hub.z-.12
	jig.lead_screw = _mesh(jig.beams,"CarriageLeadScrew",screw_mesh(to-from,.02,jig.WHEEL_UNITS),"metal",Vector3(screw_x,screw_y,(from+to)/2))
	_piece("lead_screw",Transform3D(Basis.IDENTITY,Vector3(screw_x,screw_y,(from+to)/2)),Vector3(.05,.05,to-from),"carriage_gearbox","metal")
	var toggle: Vector3 = jig.rear_toggle()
	span("rear_toggle_arm",Vector3(toggle.x-.025,by-.03,toggle.z-.05),Vector3(-outer,by+.03,toggle.z+.05),"moving","beam_w")
	span("rear_toggle_post",Vector3(toggle.x-.025,by+.03,toggle.z-.04),Vector3(toggle.x+.025,toggle.y-.04,toggle.z+.04),"moving","rear_toggle_arm")
	finish()

## Each side's rear jaws ride one flat bar: two black jaw blocks in yellow
## holders, shoes on the beam's wear plates. The rear clamps' handle slides
## the bar (foot_jig.kit_pose), so all four jaws open together; the west bar
## carries the toggle's plunger, and each bar a pin through its crank arm.
func _jaw_bars(jig: Node3D) -> void:
	var j: Dictionary = spec.rear_jaws;var b: Dictionary = spec.beams
	var size: Vector3 = AssemblyRuntime.vec(j.size)
	var beam_top: float = float(b.y)+float(b.size[1])/2
	var jaw_low: float = float(j.y)-size.y/2;var jaw_top: float = float(j.y)+size.y/2
	var back: float = float(j.x)+size.x/2
	var toggle: Vector3 = jig.rear_toggle()
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		var bar := Node3D.new();bar.name = "RearJawBar";jig.beams.add_child(bar,true)
		jig.rear_jaws.append({"node":bar,"closed":bar.position,"out":Vector3(side*float(jig.REAR_OPEN),0,0)})
		begin(bar,"FootCradleJawBar")
		for k in j.z.size():
			var z: float = float(j.z[k])-z0
			span("jaw_shoe_%s%d"%[name,k],Vector3(side*(back-size.x),beam_top+.012,z-size.z/2),Vector3(side*(back+.02),jaw_low,z+size.z/2),"moving","jaw_slide_%s%d"%[name,k])
			span("jaw_holder_%s%d"%[name,k],Vector3(side*back,beam_top+.012,z-size.z/2),Vector3(side*(back+.02),jaw_top,z+size.z/2),"moving","jaw_shoe_%s%d"%[name,k])
			# The jaw keeps its layout size: the clearance tests read it.
			box("rear_jaw_%s%d"%[name,k],Vector3(side*float(j.x),float(j.y),z),size,"grip","jaw_holder_%s%d"%[name,k],Basis.IDENTITY,.004)
		var z_first: float = float(j.z[0])-z0;var z_last: float = float(j.z[-1])-z0
		span("jaw_bar_"+name,Vector3(side*back,jaw_low+.04,z_first-.14),Vector3(side*(back+.02),jaw_top-.04,z_last+.14),"moving","jaw_holder_%s0"%name)
		tube("jaw_pin_"+name,Vector3(side*back,jaw_low+.07,z_first-.115),Vector3(side*(back+.12),jaw_low+.07,z_first-.115),.008,"moving","jaw_bar_"+name)
		if side < 0:
			span("jaw_plunger_lug",Vector3(-back-.02,jaw_top-.04,toggle.z-.03),Vector3(-back,jaw_top-.015,toggle.z+.03),"moving","jaw_bar_w")
			tube("jaw_plunger",Vector3(-back-.01,jaw_top-.027,toggle.z),Vector3(toggle.x-.02,jaw_top-.027,toggle.z),.010,"moving","jaw_plunger_lug")
		finish()

## The toe carriage: a cross-member of two tubes and three ribs between end
## plates, two carriage blocks on each beam's rail, a slide plate under each
## black toe jaw with its backstop (the toe clamp toggle's post on the west),
## and the lead screw's nut on a hanger outside the west beam. The end plates
## stand 13 mm outside the forefoot's collision box (foot_rig_test).
func _toe_carriage(jig: Node3D) -> void:
	var c: Dictionary = spec.carriage;var b: Dictionary = spec.beams
	var size: Vector3 = AssemblyRuntime.vec(c.size)
	var cy: float = c.y;var bx: float = b.x;var bw: float = b.size[0]
	var beam_top: float = float(b.y)+float(b.size[1])/2
	var inner := bx-bw/2;var outer := bx+bw/2
	var half := size.z/2
	var jaw := Vector3(.1,.22,.22)
	var jaw_low: float = float(c.jaw_y)-jaw.y/2
	var toggle: Vector3 = jig.toe_toggle()
	var open: float = jig.TOE_OPEN
	for side: int in [-1,1]:
		var node := _mesh(jig.carriage_node,"ToeJaw",Geometry.box(jaw,.004),"grip",Vector3(side*float(c.jaw_x),float(c.jaw_y),0))
		jig.toe_jaws.append({"node":node,"closed":node.position,"out":Vector3(side*open,0,0)})
	begin(jig.carriage_node,"FootCradleToeCarriage")
	# The end plates' outer faces, 5 mm off the beams; 12 mm plate.
	var end := inner-.005;var plate := .012
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		for k in 2:
			var z0b: float = [-half,jaw.z/2][k];var z1b: float = [-jaw.z/2,half][k]
			span("toe_block_%s%d"%[name,k],Vector3(side*(inner-.005),beam_top+.005,z0b),Vector3(side*outer,beam_top+.06,z1b),"moving","beam_rail_"+name)
		span("toe_upstand_"+name,Vector3(side*(end-plate),cy-size.y/2,-half),Vector3(side*end,beam_top+.06,half),"moving","toe_block_%s0"%name)
		# Painted over with the carriage.
		for z: float in [-.125,.125]:bolt(Vector3(side*(end-plate),beam_top+.02,z),Vector3(-side,0,0),1.3,"moving")
		for z: float in [-.04,.04]:bolt(Vector3(side*(end-plate),cy,z),Vector3(-side,0,0),1.3,"moving")
		# West: out to the toggle's post. East: to a backstop behind the open jaw.
		var reach: float = -toggle.x+.025 if side < 0 else float(c.jaw_x)+jaw.x/2+open+.031
		span("toe_slide_"+name,Vector3(side*(inner-.005),beam_top+.004,-jaw.z/2),Vector3(side*reach,jaw_low,jaw.z/2),"moving","toe_block_%s0"%name)
		if side < 0:span("toe_toggle_post",Vector3(toggle.x-.025,jaw_low,-.04),Vector3(toggle.x+.025,toggle.y-.04,.04),"moving","toe_slide_w")
		else:span("toe_backstop",Vector3(reach-.025,jaw_low,-.09),Vector3(reach,jaw_low+.17,.09),"moving","toe_slide_e")
	# The cross-member, inside the carriage's solid (foot_jig's bar).
	var tube_z := .125;var tube_w := .09;var tube_h := size.y-.01
	for k in 2:
		box("toe_tube_"+["n","s"][k],Vector3(0,cy,[-tube_z,tube_z][k]),Vector3(2*(end-plate),tube_h,tube_w),"moving","toe_upstand_w",Basis.IDENTITY,.01)
	for k in 3:
		box("toe_rib_%d"%k,Vector3([-.36,0.0,.36][k],cy,0),Vector3(.05,tube_h-.03,2*tube_z-tube_w),"moving","toe_tube_n",Basis.IDENTITY,.004)
	# The nut rides the screw under a hanger off the north-west block.
	var screw_y: float = float(b.y)+.04
	span("toe_nut_hanger",Vector3(-outer-.10,beam_top-.01,-half),Vector3(-outer,beam_top+.06,-jaw.z/2),"moving","toe_block_w0")
	span("toe_nut",Vector3(-outer-.095,screw_y-.045,-half),Vector3(-outer-.005,beam_top-.01,-half+.12),"moving","toe_nut_hanger")
	finish()

## The core prop: a round steel ram out of the well, a yellow crosshead
## under the pad plate, the posts on top, each post capped in black where it
## meets the robot.
func _prop(jig: Node3D) -> void:
	var p: Dictionary = spec.prop
	begin(jig.prop_node,"FootCradleProp")
	# The pad plate's underside; the crosshead hangs 0.10 m under it.
	var under: float = p.column_top;var head := .10
	var plate_z: float = p.pads[0].center[2]
	tube("prop_ram",Vector3(0,under-2.0,0),Vector3(0,under-head+.01,0),.08,"metal","prop_cylinder",14)
	tube("prop_ram_collar",Vector3(0,under-head-.035,0),Vector3(0,under-head,0),.105,"moving","prop_ram",14)
	box("prop_crosshead",Vector3(0,under-head/2,plate_z),Vector3(.46,head,.21),"moving","prop_ram_collar",Basis.IDENTITY,.012)
	for x: float in [-.17,.17]:
		for way: float in [-1.0,1.0]:bolt(Vector3(x,under-head/2,plate_z+way*.105),Vector3(0,0,way),1.4)
	for k in p.pads.size():
		var at: Vector3 = AssemblyRuntime.vec(p.pads[k].center);var size: Vector3 = AssemblyRuntime.vec(p.pads[k].size)
		if k == 0:
			box("prop_plate",at,size,"moving","prop_crosshead",Basis.IDENTITY,.004)
			continue
		var cap := minf(.008,size.y/4)
		box("prop_post_%d"%k,at-Vector3(0,cap/2,0),size-Vector3(0,cap,0),"moving","prop_plate",Basis.IDENTITY,.002)
		box("prop_pad_%d"%k,at+Vector3(0,size.y/2-cap/2,0),Vector3(size.x,cap,size.z),"grip","prop_post_%d"%k,Basis.IDENTITY,.001)
	finish()
