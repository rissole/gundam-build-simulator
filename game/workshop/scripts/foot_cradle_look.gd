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
## floor. Standard fittings (the slewing ring, the head's guide rails) are rig
## kit GLBs merged into the same meshes. Nothing here collides: the cradle
## keeps its own solids (foot_jig.gd).
const KIT_DIR := "res://assets/rig-kit/"
## Rig kit paint names -> finish roles.
const PAINT := {"slate":"frame","deep_slate":"foundation","deck":"deck","yellow":"moving","ochre":"rail",
	"steel":"metal","steel_thread":"metal","bronze":"metal","graphite":"grip","rubber":"grip"}
## Rig kit node -> the part of its fitting it belongs to (file names, never shown).
const PARTS := {"SlewingRing":"stator","Pinion":"stator","Rotor":"rotor","RailCarriage":"rail","Carriage":"block"}
const HOSE := .0125
## One hazard tile: two 100 mm bands at 45 degrees (language B1).
const BAND_TILE := .2828
## How far the rear and toe jaws open (foot design H4, H5).
const REAR_OPEN := .06
const TOE_OPEN := .05

static var _fittings: Dictionary = {}
static var _hazard: StandardMaterial3D
static var _bolt: ArrayMesh
var _bolts: Array[Transform3D] = []
var _stripes: SurfaceTool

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
## Commit the group, with its bolt heads (one MultiMesh) and hazard faces.
func finish() -> void:
	if group == null:return
	var node := group
	super()
	if not _bolts.is_empty():
		var heads := MultiMesh.new();heads.transform_format = MultiMesh.TRANSFORM_3D
		if _bolt == null:_bolt = _tube_mesh(.012,.013,6)
		heads.mesh = _bolt;heads.instance_count = _bolts.size()
		for i in _bolts.size():heads.set_instance_transform(i,_bolts[i])
		var instance := MultiMeshInstance3D.new();instance.name = "Kit_bolts";instance.multimesh = heads
		instance.material_override = material("metal");instance.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		instance.visibility_range_end = 20.0
		node.add_child(instance);_bolts = []
	if _stripes != null:
		_stripes.index()
		var mesh := MeshInstance3D.new();mesh.name = "Kit_hazard";mesh.mesh = _stripes.commit()
		mesh.material_override = hazard();mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mesh.set_meta("platform_kit_mesh",true)
		node.add_child(mesh);_stripes = null

## A hex bolt head standing on a face at `at`, its axis along `normal`.
func bolt(at: Vector3, normal: Vector3, scale: float = 1.0) -> void:
	var y := normal.normalized()
	var x := (Vector3.UP.cross(y) if absf(y.y) < .99 else Vector3.RIGHT).normalized()
	_bolts.append(Transform3D(Basis(x,y,x.cross(y).normalized())*Basis.from_scale(Vector3.ONE*scale),at+y*.006*scale))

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

static func hazard() -> StandardMaterial3D:
	if _hazard != null:return _hazard
	var image := Image.create_empty(64,64,false,Image.FORMAT_RGB8)
	for y in 64:
		for x in 64:image.set_pixel(x,y,Color("f6ad22") if (x+y)%64 < 32 else Color("1c2025"))
	image.generate_mipmaps()
	_hazard = StandardMaterial3D.new();_hazard.albedo_texture = ImageTexture.create_from_image(image)
	_hazard.roughness = .6;_hazard.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	return _hazard

## A chamfered plate with shallow pockets in its top face (slots).
func plate(id: String, center: Vector3, size: Vector3, role: String, carried_by: String, pockets: Array) -> void:
	var xf := Transform3D(Basis.IDENTITY,center)
	_add(role,Geometry.box(size,ROLES[role][2],{"1+":pockets}),xf)
	_piece(id,xf,size,carried_by,role)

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
	# Readable sibling names (ClampBeam, ClampBeam2): tests and refusals find them by name.
	node.position = at;parent.add_child(node,true)
	return node

## A plate standing on a face: `outline` in metres (u out of the face, v up).
static func _out(at: Vector3, away: Vector3) -> Transform3D:
	return Transform3D(Basis(away,Vector3.UP,away.cross(Vector3.UP)),at)

# Fixed frame ----------------------------------------------------------------
## The roll head: the column on its base plate, grout pad and anchors; the
## head carriage on two guide rails with the slewing ring, its gearbox and
## motor; the roll lever's bracket and its hose pair to the motor.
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
	# The roll lever's valve block sits on a bracket on the toe-end face.
	var lever: Vector3 = jig.roll_lever()
	span("roll_bracket",Vector3(lever.x-.10,lever.y-.155,north-.17),Vector3(lever.x+.10,lever.y-.13,north),"foundation","head_column")
	prism("roll_bracket_web",PackedVector2Array([Vector2(0,0),Vector2(.15,0),Vector2(0,-.12)]),_out(Vector3(lever.x,lever.y-.155,north),Vector3.FORWARD),.012,"foundation","roll_bracket")
	# Its hose pair: round the corner, up the aisle face in clips, over the top
	# and the head plate to the motor.
	var hx := west-HOSE;var hy := top+HOSE;var motor := mount+.324
	for k in 2:
		var y: float = lever.y-.07+.032*k;var z: float = face-.04-.032*k;var x: float = ax-.045+.032*k
		polyline("roll_hose%d"%k,[Vector3(lever.x-.08,y,north-.06),Vector3(hx,y,north-.06),Vector3(hx,y,z),Vector3(hx,hy,z),Vector3(x,hy,z),
			Vector3(x,hy,face+.045),Vector3(x,ay+.585,face+.045),Vector3(x,ay+.585,motor),Vector3(x,ay+.54,motor)],HOSE,"grip","head_column",2)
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
## prop's coaming and the duct cover from the prop's post.
func _pit(jig: Node3D) -> void:
	var pit: Dictionary = spec.pit
	var x0: float = pit.x[0];var x1: float = pit.x[1];var pz0: float = pit.z[0];var pz1: float = pit.z[1]
	var panels := 4;var run: float = (pz1-pz0)/panels
	for k in panels:
		var size := Vector3(x1-x0-.008,.009,run-.006)
		var slots: Array = []
		for ix in 4:
			for iz in 4:slots.append({"rect":Rect2(Vector2(size.z*((iz+.5)/4-.5)-.0175,size.x*((ix+.5)/4-.5)-.15),Vector2(.035,.30)),"depth":.005})
		plate("pit_plate_%d"%k,Vector3((x0+x1)/2,.0075,pz0+run*(k+.5)),size,"deck","floor",slots)
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e";var edge: float = x0 if side < 0 else x1
		span("pit_nosing_"+name,Vector3(edge,.003,pz0-.05),Vector3(edge+side*.05,.016,pz1+.05),"moving","floor")
		var end: float = pz0 if side < 0 else pz1
		span("pit_nosing_"+("n" if side < 0 else "s"),Vector3(x0,.003,end),Vector3(x1,.016,end+side*.05),"moving","floor")
		stripes(Transform3D(Basis(Vector3.RIGHT,Vector3.FORWARD,Vector3.UP),Vector3((x0+x1)/2,.0045,end+side*.12)),Vector2(x1-x0+.1,.1))
	# The prop rises through a coaming round its pads; its north wall guides the column.
	var p: Dictionary = spec.prop
	var pz: float = p.z;var half: float = float(p.column)/2
	var lo := Vector3(ax-.335,-.4,pz-half-.005);var hi := Vector3(ax+.335,.05,pz+.145)
	span("prop_collar_n",Vector3(lo.x-.05,lo.y,lo.z-.05),Vector3(hi.x+.05,hi.y,lo.z),"foundation","floor")
	span("prop_collar_s",Vector3(lo.x-.05,lo.y,hi.z),Vector3(hi.x+.05,hi.y,hi.z+.05),"foundation","floor")
	span("prop_collar_w",Vector3(lo.x-.05,lo.y,lo.z),Vector3(lo.x,hi.y,hi.z),"foundation","floor")
	span("prop_collar_e",Vector3(hi.x,lo.y,lo.z),Vector3(hi.x+.05,hi.y,hi.z),"foundation","floor")
	span("prop_well",Vector3(lo.x,.003,lo.z),Vector3(hi.x,.014,hi.z),"grip","floor")
	for x: float in [lo.x-.025,ax,hi.x+.025]:
		for z: float in [lo.z-.025,hi.z+.025]:bolt(Vector3(x,.05,z),Vector3.UP)
	var post: Vector3 = jig.prop_post()
	span("prop_duct",Vector3(x1+.05,0,pz-.07),Vector3(post.x-.15,.025,pz+.07),"foundation","floor")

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
	span("table_shelf",Vector3(x0+.025,.20,tz0+.025),Vector3(x1-.025,.22,tz1-.025),"deck","table_stretcher_0")
	box("table_top",Vector3(c.x,height-.024,c.z),Vector3(s.x,.042,s.z),"deck","table_leg_00",Basis.IDENTITY,.003)
	box("table_mat",Vector3(c.x,height-.0015,c.z),Vector3(s.x-.06,.003,s.z-.06),"grip","table_top",Basis.IDENTITY,.001)

# Beam frame -----------------------------------------------------------------
## Everything that rolls with the beams: the yoke on the rotor, both beams
## with their haunches and rails, the STOW stops, the rear jaws' slide plates,
## the handwheel's gearbox and the lead screw's bearing block, the rear clamp
## toggle's bracket, and the cross shaft that carries the west jaw bar's
## stroke to the east one.
func _beam_frame(jig: Node3D) -> void:
	var b: Dictionary = spec.beams;var c: Dictionary = spec.carriage
	var bx: float = b.x;var by: float = b.y;var bw: float = b.size[0];var bh: float = b.size[1]
	var root: float = float(b.z[0])-z0;var tip: float = float(b.z[1])-z0
	var beam_top := by+bh/2;var beam_low := by-bh/2;var outer := bx+bw/2;var inner := bx-bw/2
	var r := rotor_face
	begin(jig.beams,"FootCradleBeams")
	# Yoke: bolted to the hub plate on the rotor, a web down to the cross
	# member. It stays clear of the ring's gearbox and motor through the whole
	# 90 degree roll.
	for k in 12:bolt(Vector3(cos(TAU*k/12)*.29,sin(TAU*k/12)*.29,r+.03),Vector3.BACK)
	prism("yoke_web",PackedVector2Array([Vector2(-.22,-.2),Vector2(.22,-.2),Vector2(.45,beam_top+.02),Vector2(-.45,beam_top+.02)]),Transform3D(Basis.IDENTITY,Vector3(0,0,r+.045)),.03,"moving","yoke_hub")
	box("yoke_cross",Vector3(0,by,r+.09),Vector3(2*outer,.20,.12),"moving","yoke_web",Basis.IDENTITY,.008)
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		prism("yoke_rib_"+name,PackedVector2Array([Vector2(0,0),Vector2(.09,0),Vector2(0,.15)]),_out(Vector3(side*.25,beam_top+.02,r+.06),Vector3.BACK),.012,"moving","yoke_cross")
		# The beam itself: the cradle's solid, so it keeps its own mesh.
		var size := Vector3(bw,bh,tip-root);var at := Vector3(side*bx,by,(root+tip)/2)
		_mesh(jig.beams,"ClampBeam",Geometry.box(size,.008),"moving",at)
		_piece("beam_"+name,Transform3D(Basis.IDENTITY,at),size,"yoke_cross","moving")
		# Root haunch: 0.30 m deep at the yoke, back to the beam's depth in 0.8 m.
		prism("beam_haunch_"+name,PackedVector2Array([Vector2(root,beam_low),Vector2(root+.8,beam_low),Vector2(root,beam_low-.14)]),
			Transform3D(Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT),Vector3(side*bx,0,0)),bw-.01,"moving","beam_"+name)
		# A gusset plate under the corner, below the toe carriage's travel.
		prism("yoke_gusset_"+name,PackedVector2Array([Vector2(side*outer,-(r+.15)),Vector2(side*.42,-(r+.15)),Vector2(side*inner,-(r+.52)),Vector2(side*outer,-(r+.52))]),
			Transform3D(Basis(Vector3.RIGHT,Vector3.FORWARD,Vector3.UP),Vector3(0,beam_low-.0075,0)),.015,"moving","yoke_cross")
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
		# Cross shaft: a torque shaft along each beam's outer lower corner in
		# two lugs, a lever arm at each end, a tie rod across at the yoke.
		var first: float = float(spec.rear_jaws.z[0])-z0
		for z: float in [r+.72,first-.6]:span("clamp_lug_%s%d"%[name,int(z*100)],Vector3(side*outer,beam_low-.01,z-.02),Vector3(side*(outer+.08),beam_low+.04,z+.02),"moving","beam_"+name)
		tube("clamp_shaft_"+name,Vector3(side*(outer+.06),beam_low+.015,r+.17),Vector3(side*(outer+.06),beam_low+.015,first-.1),.015,"metal","clamp_lug_%s%d"%[name,int((r+.72)*100)])
		span("clamp_arm_yoke_"+name,Vector3(side*(outer+.047),beam_low,r+.17),Vector3(side*(outer+.073),beam_top+.05,r+.20),"moving","clamp_shaft_"+name)
		span("clamp_arm_jaw_"+name,Vector3(side*(outer+.047),beam_low,first-.13),Vector3(side*(outer+.073),beam_top+.10,first-.10),"moving","clamp_shaft_"+name)
	tube("clamp_tie_rod",Vector3(-(outer+.06),beam_top+.035,r+.185),Vector3(outer+.06,beam_top+.035,r+.185),.012,"metal","clamp_arm_yoke_w")
	for x: float in [-.3,0,.3]:
		for y: float in [by-.06,by+.06]:bolt(Vector3(x,y,r+.15),Vector3.BACK)
	# West beam, outer face: the handwheel's gearbox (its lamp stands on top),
	# the lead screw to a bearing block by the yoke, the rear clamps' toggle bracket.
	var hub: Vector3 = jig.wheel_hub()
	var screw_x := -outer-.045;var screw_y := by+.02
	box("carriage_gearbox",Vector3(-outer-.085,-.31,hub.z),Vector3(.17,.42,.24),"frame","beam_w",Basis.IDENTITY,.01)
	for y: float in [-.16,-.46]:
		for z: float in [hub.z-.09,hub.z+.09]:bolt(Vector3(-outer-.17,y,z),Vector3.LEFT)
	span("screw_bearing",Vector3(-outer-.085,screw_y-.05,r+.21),Vector3(-outer,screw_y+.05,r+.27),"frame","beam_w")
	var from: float = r+.27;var to: float = hub.z-.12
	jig.lead_screw = _mesh(jig.beams,"CarriageLeadScrew",screw_mesh(to-from,.02,jig.WHEEL_UNITS),"metal",Vector3(screw_x,screw_y,(from+to)/2))
	_piece("lead_screw",Transform3D(Basis.IDENTITY,Vector3(screw_x,screw_y,(from+to)/2)),Vector3(.05,.05,to-from),"carriage_gearbox","metal")
	var toggle: Vector3 = jig.rear_toggle()
	span("rear_toggle_arm",Vector3(toggle.x-.025,by-.03,toggle.z-.05),Vector3(-outer,by+.03,toggle.z+.05),"moving","beam_w")
	span("rear_toggle_post",Vector3(toggle.x-.025,by+.03,toggle.z-.04),Vector3(toggle.x+.025,toggle.y-.04,toggle.z+.04),"moving","rear_toggle_arm")
	finish()

## Each side's rear jaws ride one flat bar: black jaw blocks in yellow
## holders, shoes on the beam's wear plates. The bar follows its first jaw as
## the rear clamps' handle poses the jaws (foot_jig.kit_pose), so all four
## open 60 mm together; the west bar carries the toggle's plunger, and each
## bar a pin through its cross-shaft arm.
func _jaw_bars(jig: Node3D) -> void:
	var j: Dictionary = spec.rear_jaws;var b: Dictionary = spec.beams
	var size: Vector3 = AssemblyRuntime.vec(j.size)
	var beam_top: float = float(b.y)+float(b.size[1])/2
	var jaw_low: float = float(j.y)-size.y/2;var jaw_top: float = float(j.y)+size.y/2
	var back: float = float(j.x)+size.x/2
	var toggle: Vector3 = jig.rear_toggle()
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		var jaws: Array = []
		for z in j.z:
			var jaw := _mesh(jig.beams,"RearJaw",Geometry.box(size,.004),"grip",Vector3(side*float(j.x),float(j.y),float(z)-z0))
			jig.rear_jaws.append({"node":jaw,"closed":jaw.position,"out":Vector3(side*REAR_OPEN,0,0)})
			jaws.append(jaw)
		# The bar's group sits on the first jaw; drawn here in beam-frame coordinates.
		var bar := Node3D.new();bar.name = "JawBar";jaws[0].add_child(bar);bar.position = -jaws[0].position
		begin(bar,"FootCradleJawBar")
		for k in jaws.size():
			var z: float = jaws[k].position.z
			span("jaw_shoe_%s%d"%[name,k],Vector3(side*(back-size.x),beam_top+.012,z-size.z/2),Vector3(side*(back+.02),jaw_low,z+size.z/2),"moving","jaw_slide_%s%d"%[name,k])
			span("jaw_holder_%s%d"%[name,k],Vector3(side*back,beam_top+.012,z-size.z/2),Vector3(side*(back+.02),jaw_top,z+size.z/2),"moving","jaw_shoe_%s%d"%[name,k])
		var z_first: float = jaws[0].position.z;var z_last: float = jaws[-1].position.z
		span("jaw_bar_"+name,Vector3(side*back,jaw_low+.04,z_first-.14),Vector3(side*(back+.02),jaw_top-.04,z_last+.14),"moving","jaw_holder_%s0"%name)
		tube("jaw_pin_"+name,Vector3(side*back,jaw_low+.07,z_first-.115),Vector3(side*(back+.12),jaw_low+.07,z_first-.115),.008,"moving","jaw_bar_"+name)
		if side < 0:
			span("jaw_plunger_lug",Vector3(-back-.02,jaw_top-.04,toggle.z-.03),Vector3(-back,jaw_top-.015,toggle.z+.03),"moving","jaw_bar_w")
			tube("jaw_plunger",Vector3(-back-.01,jaw_top-.027,toggle.z),Vector3(toggle.x-.02,jaw_top-.027,toggle.z),.010,"moving","jaw_plunger_lug")
		finish()

## The toe carriage: a bar between the beams, an upstand and two carriage
## blocks on each beam's rail, a slide plate under each black toe jaw with
## its backstop (the toe clamp toggle's post on the west), and the lead
## screw's nut on a hanger outside the west beam.
func _toe_carriage(jig: Node3D) -> void:
	var c: Dictionary = spec.carriage;var b: Dictionary = spec.beams
	var size: Vector3 = AssemblyRuntime.vec(c.size)
	var cy: float = c.y;var bx: float = b.x;var bw: float = b.size[0]
	var beam_top: float = float(b.y)+float(b.size[1])/2
	var inner := bx-bw/2;var outer := bx+bw/2
	var bar_top := cy+size.y/2;var half := size.z/2
	var jaw := Vector3(.1,.22,.22)
	var jaw_low: float = float(c.jaw_y)-jaw.y/2
	var toggle: Vector3 = jig.toe_toggle()
	for side: int in [-1,1]:
		var node := _mesh(jig.carriage_node,"ToeJaw",Geometry.box(jaw,.004),"grip",Vector3(side*float(c.jaw_x),float(c.jaw_y),0))
		jig.toe_jaws.append({"node":node,"closed":node.position,"out":Vector3(side*TOE_OPEN,0,0)})
	begin(jig.carriage_node,"FootCradleToeCarriage")
	for side: int in [-1,1]:
		var name := "w" if side < 0 else "e"
		for k in 2:
			var z0b: float = [-half,jaw.z/2][k];var z1b: float = [-jaw.z/2,half][k]
			span("toe_block_%s%d"%[name,k],Vector3(side*(inner-.005),beam_top+.005,z0b),Vector3(side*outer,beam_top+.06,z1b),"moving","beam_rail_"+name)
		span("toe_upstand_"+name,Vector3(side*(inner-.045),bar_top,-half),Vector3(side*(inner-.005),beam_top+.06,half),"moving","toe_block_%s0"%name)
		# West: out to the toggle's post. East: to a backstop behind the open jaw.
		var reach: float = -toggle.x+.025 if side < 0 else float(c.jaw_x)+jaw.x/2+TOE_OPEN+.031
		span("toe_slide_"+name,Vector3(side*(inner-.005),beam_top+.004,-jaw.z/2),Vector3(side*reach,jaw_low,jaw.z/2),"moving","toe_block_%s0"%name)
		if side < 0:span("toe_toggle_post",Vector3(toggle.x-.025,jaw_low,-.04),Vector3(toggle.x+.025,toggle.y-.04,.04),"moving","toe_slide_w")
		else:span("toe_backstop",Vector3(reach-.025,jaw_low,-.09),Vector3(reach,jaw_low+.17,.09),"moving","toe_slide_e")
	box("toe_bar",Vector3(0,cy,0),Vector3(2*(inner-.005),size.y,size.z),"moving","toe_upstand_w",Basis.IDENTITY,.006)
	# The nut rides the screw under a hanger off the north-west block.
	var screw_y: float = float(b.y)+.02
	span("toe_nut_hanger",Vector3(-outer-.10,beam_top-.01,-half),Vector3(-outer,beam_top+.06,-jaw.z/2),"moving","toe_block_w0")
	span("toe_nut",Vector3(-outer-.095,screw_y-.05,-half),Vector3(-outer-.005,beam_top-.01,-half+.12),"moving","toe_nut_hanger")
	finish()

## The core prop: the yellow column through the pit coaming, the pad plate
## and posts on top, each post capped in black where it meets the robot.
func _prop(jig: Node3D) -> void:
	var p: Dictionary = spec.prop
	begin(jig.prop_node,"FootCradleProp")
	var column: float = p.column;var column_top: float = p.column_top
	box("prop_column",Vector3(0,column_top-1.0,0),Vector3(column,2.0,column),"moving","prop_collar_n",Basis.IDENTITY,.008)
	for k in p.pads.size():
		var at: Vector3 = AssemblyRuntime.vec(p.pads[k].center);var size: Vector3 = AssemblyRuntime.vec(p.pads[k].size)
		if k == 0:
			box("prop_plate",at,size,"moving","prop_column",Basis.IDENTITY,.004)
			continue
		var cap := minf(.008,size.y/4)
		box("prop_post_%d"%k,at-Vector3(0,cap/2,0),size-Vector3(0,cap,0),"moving","prop_plate",Basis.IDENTITY,.002)
		box("prop_pad_%d"%k,at+Vector3(0,size.y/2-cap/2,0),Vector3(size.x,cap,size.z),"grip","prop_post_%d"%k,Basis.IDENTITY,.001)
	finish()
