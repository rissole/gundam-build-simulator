extends RefCounted
## Visual replacements for the complete final-assembly access/gantry system.
## Decks retain the slab envelope. Guard runs drop from the existing
## hand tube to the deck, stopping at every authored cut in the rail.
## Existing MeshInstance nodes, parents, visual offsets, visibility, colliders,
## supports and controller references survive. No new lights.
const Masks = preload("res://scripts/render_masks.gd")
const Grip = preload("res://scripts/grip_finish.gd")
const Geometry = preload("res://scripts/gantry_mesh.gd")
const Surfaces = preload("res://scripts/hangar_surfaces.gd")
const FINISH = preload("res://scripts/gantry_finish.gdshader")
const Platform = preload("res://scripts/platform_kit.gd")
const SLATE: String = Platform.ROLES.frame[0]
const PREFIXES = ["gantry_","outer_left_","outer_right_","outer_inner_","wing_",
	"hinge_front_guard_","hinge_rear_guard_","access_gate_","finger_","hip_apron_","rear_outer_",
	"rear_inner_","hip_link_","rope_","lift_left_","lift_right_"]
var records: Array[Dictionary] = []
var additions: Array[MeshInstance3D] = []
var labels: Array[MeshInstance3D] = []
var materials: Dictionary = {}
var meshes: Dictionary = {}
var jambs := {}
var detail := []
var carriers := []

## Collect after assembly. Measure distance to the nearest point on
## the long bridge, so the end trucks stay detailed at either runway.
func collect_detail(game: Node) -> void:
	for node: MeshInstance3D in game.find_children("*","MeshInstance3D",true,false):
		if node.mesh==null or not node.mesh.has_meta("far_profile"):continue
		var box := node.mesh.get_aabb()
		var near := 7.5 if box.size.x>10 or node.name=="crane_trolley" else 4.0
		near=node.mesh.get_meta("detail_range",near)
		detail.append([node,node.mesh,node.mesh.get_meta("far_profile"),box,near])

func update_detail(eye: Vector3) -> void:
	for carrier in carriers:carrier.detail(eye)
	for item in detail:
		var node: MeshInstance3D = item[0]
		var box: AABB = node.global_transform*item[3]
		var distance := eye.distance_to(eye.clamp(box.position,box.end))
		if distance>item[4]+.25 and node.mesh==item[1]:node.mesh = item[2]
		elif distance<item[4] and node.mesh==item[2]:node.mesh = item[1]


func build(blockout: Node3D, lifts: Array = []) -> void:
	_materials()
	for piece in blockout.pieces.values():
		if not selected(piece.spec.id) or piece.spec.material!="yellow" or not piece.spec.id.contains("_post"):continue
		var post: MeshInstance3D = piece.visual
		if post.visible:jambs.get_or_add(post.get_parent(),[]).append(post.position)
	for id: String in blockout.pieces:
		if not selected(id):continue
		var piece: Dictionary = blockout.pieces[id]
		var visual: MeshInstance3D = piece.visual
		var role: String = "deck" if piece.spec.material=="deck" else "rail" if piece.spec.material=="yellow" else "frame"
		if id.begins_with("gantry_bearing_") or id.ends_with("_rod"):role="metal"
		if id.begins_with("gantry_foot_"):role="foundation"
		if not lifts.is_empty() and id.begins_with("lift_") and id.ends_with("_landing_floor"):continue
		_replace(visual,id,role,AssemblyRuntime.vec(piece.spec.size))
		# The whole rear walk hangs a few metres under the hip lamps, which burn it out.
		if id.begins_with("rope_") and piece.spec.position[1] > 19 and piece.spec.position[2] > 26:
			Masks.set_layers(visual,preload("res://scripts/hangar_dressing.gd").REAR_WALK)
	for lift: Node3D in lifts:
		if lift.finish:
			carriers.append(lift.finish)
			preload("res://scripts/lift_finish.gd").landings(blockout,lift)
	_stencils(blockout)

static func selected(id: String) -> bool:
	for prefix: String in PREFIXES:
		if id.begins_with(prefix):return true
	return false

func _materials() -> void:
	var textures = Surfaces.maps()
	var finishes = {"frame":[SLATE,0],"rail":["bb893b",1],"deck":[Platform.ROLES.deck[0],5],"metal":["919995",3],"foundation":["39464b",0]}
	for role in finishes:
		var spec: Array = finishes[role]
		var material = ShaderMaterial.new();material.shader=FINISH
		material.set_shader_parameter("paint",Color(spec[0]))
		material.set_shader_parameter("finish",spec[1])
		material.set_shader_parameter("grain_map",textures.paint)
		material.set_shader_parameter("rough_map",textures.roughness)
		material.set_shader_parameter("normal_map",textures.normal)
		if role=="deck":
			material.set_shader_parameter("nosing",Color(Platform.ROLES.moving[0]))
			material.set_shader_parameter("beam",Color(SLATE))
			material.set_shader_parameter("nose_fraction",Geometry.NOSE_FRACTION)
		materials[role]=material

## The platform kit's spacing and tube section, cut to each old run. Existing
## jambs have their own meshes, except on the free inner runs and folding
## guards, where the sockets must travel with the rail.
func _stations(visual: MeshInstance3D, size: Vector3, ends: bool, setback: float) -> Array:
	var length := maxf(size.x,size.z)
	var bays := maxi(1,ceili((length-setback-.08)/Platform.POST_GAP))
	var stations := []
	for k in range(0 if ends or setback>0 else 1,bays+1 if ends else bays):
		var offset := setback/2+(float(k)/bays-.5)*(length-setback-.08)
		var at := visual.position+(Vector3.RIGHT if size.x>size.z else Vector3.BACK)*offset
		# The links share their jambs with the outer walk, and the rope
		# walkway has two intermediate uprights already in the layout.
		var filled := false
		for post: Vector3 in jambs.get(visual.get_parent(),[]):
			if absf(at.y-post.y-.55)<.01 and Vector2(at.x-post.x,at.z-post.z).length()<.08:
				filled = true
				break
		if not filled:stations.append(offset)
	return stations

## One rolled I section. Both ends run into the mast and the foot, whose
## plates cover the joints.
func _knee(size: Vector3) -> ArrayMesh:
	var b = preload("res://scripts/rig_builder.gd").new()
	b.block("web",Vector3.ZERO,Vector3(.024,size.y,size.z-.04),"frame","seat")
	for side in [-1,1]:
		b.block("flange",Vector3.BACK*(size.z/2-.01)*side,Vector3(size.x,size.y,.020),"frame","web")
		for across in [-1,1]:
			b.gusset("cheek",Vector3(across*.012,side*(size.y/2-(.12 if side<0 else .30)),0),Vector3.RIGHT*across,-Vector3.UP*side,.105,.215,.018,"frame","web")
	return b.baked_mesh()

## A plate bolted flat on the mast or the foot; the bolts stand in its solid.
func _seat(size: Vector3) -> ArrayMesh:
	var b = preload("res://scripts/rig_builder.gd").new()
	var out := Vector3.BACK if size.z<size.y else Vector3.UP
	var deep := absf(size.dot(out))
	var thick := deep-.012*1.4
	var plate := size-out*(deep-thick)
	b.box("plate",out*(thick-deep)/2,plate,"foundation","mast",Basis.IDENTITY,.004)
	for x in [-.16,.16]:
		for along in ([-.24,0.0,.24] if out==Vector3.BACK else [-.10,.10]):
			b.bolt(Vector3(x,0,0)+(Vector3.UP if out==Vector3.BACK else Vector3.BACK)*along+out*(thick-deep/2),out,1.4)
	return b.baked_mesh()

func _replace(visual: MeshInstance3D, id: String, role: String, solid_size: Vector3) -> void:
	if not visual.mesh is BoxMesh:return
	var original: BoxMesh = visual.mesh
	var size: Vector3 = original.size
	var recesses: Dictionary = {}
	var bevel = .002 if role=="deck" else .001 if role=="metal" else .006 if role=="rail" else .012
	var knee := id.begins_with("gantry_knee_")
	var seat := id.begins_with("gantry_seat_")
	var foot = id.begins_with("gantry_foot_")
	var column = id.begins_with("gantry_column_")
	if foot:
		bevel=.008
		# Y+ face coordinates are (Z,X); anchors follow the existing base size.
		var pockets: Array = []
		var layout := _anchor_centres(size)
		for x in [-layout.x,layout.x]:
			for z in [layout.w-layout.z,layout.w+layout.z]:
				pockets.append({"rect":Rect2(Vector2(z,x)-Vector2.ONE*.07,Vector2.ONE*.14),"depth":.03})
		recesses["1+"]=pockets
	var key = role+"/"+str(size)+"/"+str(bevel)+"/"+str(recesses)
	var span := role=="rail" and (id.contains("_rail") or id.begins_with("outer_inner_") or id.begins_with("hinge_front_guard_right_"))
	var folding := id.ends_with("_guard") and id.begins_with("rear_")
	var post := role=="rail" and id.contains("_post") and is_equal_approx(size.y,1.02)
	var floor_y := -size.y/2
	if span:
		# The fixed control bank rail stands 4 mm above the others.
		var level := 0.0
		if visual.position.y>Platform.RAIL_TOP:
			level = snappedf(visual.position.y-1.06,.1)
		floor_y = snappedf(level-visual.position.y,.001)
	var ends := folding or id.begins_with("outer_inner_") or id.begins_with("hinge_front_guard_right_")
	# The west guard reaches 780 mm from the axle at the open stop.
	# Start both lower members and their socket 20 mm beyond that reach.
	# On the east side the fixed guard ends outside the sweep.
	var setback := 0.0
	if id.begins_with("wing_left_") and id.ends_with("_front_rail_0"):
		setback = .80-(visual.position.x-size.x/2)
	var stations := _stations(visual,size,ends,setback) if span or folding else []
	if span or folding:key += "/guard/"+str(floor_y)+"/"+str(stations)+"/"+str(setback)
	elif post:key += "/post"
	var grip := Grip.model_for(id,size)
	var reverse := Grip.reversed_hand(id,grip)
	if not grip.is_empty():key+="/"+grip+str(reverse)
	var davit := id.begins_with("rope_davit_") or id.begins_with("rope_boom_") or "_davit_pier_" in id
	var pulley := "reverse" if "rear" in id or "_front_r_" in id else "davit"
	var support := id.begins_with("wing_support_") or id.begins_with("rope_exit_lift_") \
		or id in ["wing_corner_right","rope_exit_west_post","rope_exit_support"] \
		or (id.begins_with("wing_") and (id.ends_with("_mast") or id.ends_with("_tie_member")))
	if support:key += "/support"
	var drive := ""
	if role=="deck":
		if id.begins_with("finger_"):drive="slide"
		elif id.begins_with("rear_inner_") or id.begins_with("rear_outer_"):drive="bearing"
		key+=drive
	if column:key += "/mast"
	if knee:key += "/knee"
	if seat:key += "/seat"
	if davit:key += "/"+pulley+str(solid_size)
	if not meshes.has(key):
		if not grip.is_empty():meshes[key]=Grip.member(grip,reverse,size)
		elif column:meshes[key]=preload("res://scripts/gantry_mast.gd").new().build()
		elif support:meshes[key]=preload("res://scripts/gantry_mast.gd").new().support(id,size)
		elif knee:meshes[key]=_knee(size)
		elif seat:meshes[key]=_seat(size)
		elif davit:meshes[key] = preload("res://scripts/hoist_finish.gd").member(id,solid_size,size)
		elif role=="deck":meshes[key]=Geometry.deck(size,drive)
		elif span or folding:meshes[key]=Geometry.guard(size,floor_y,stations,Platform.TUBE,Platform.RAIL_MID,Platform.TOE,setback)
		elif post:meshes[key]=Geometry.upright(size,Platform.TUBE)
		elif not recesses.is_empty():meshes[key]=Geometry.box(size,bevel,recesses)
		else:meshes[key]=Geometry.section(size,bevel)
	records.append({"id":id,"visual":visual,"original_bounds":original.get_aabb(),
		"transform":visual.transform,"parent":visual.get_parent(),"visible":visual.visible,
		"role":role,"recesses":recesses})
	if span or folding:records.back().guard_floor = floor_y
	visual.mesh=meshes[key];visual.material_override=null if davit or knee or seat or column or support else materials[role]
	if not grip.is_empty():
		visual.material_override=preload("res://scripts/rig_kit.gd").material()
		records.back().grip=grip
	if foot:_anchors(visual)
	if column:_cover_screws(visual)

## X and Z half-pitches, seat height and the 25 mm offset of the pair.
## The pockets, hardware and distant relief use the same bolt pattern.
func _anchor_centres(size: Vector3) -> Vector4:
	return Vector4(size.x/2-.20,size.y/2-.03,size.z/2-.225,-.025)

func _anchors(parent: MeshInstance3D) -> void:
	var surface = SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var layout := _anchor_centres(parent.mesh.get_aabb().size)
	materials.foundation.set_shader_parameter("anchor_centres",layout)
	for x in [-layout.x,layout.x]:
		for z in [layout.w-layout.z,layout.w+layout.z]:
			var floor_y := layout.y
			_cylinder(surface,Vector3(x,floor_y+.002,z),.055,.004,16)
			_cylinder(surface,Vector3(x,floor_y+.013,z),.043,.018,6)
			_cylinder(surface,Vector3(x,floor_y+.024,z),.020,.004,12)
	_add_hardware(parent,surface,"RecessedFoundationAnchors")

func _cover_screws(parent: MeshInstance3D) -> void:
	var surface = SurfaceTool.new();surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var half = parent.mesh.get_aabb().size/2
	for x in [-.17,.17]:
		for y in [1.72,2.09]:
			_cylinder(surface,Vector3(x,y-parent.position.y,-half.z+.002),.009,.002,6,Basis(Vector3.RIGHT,-PI/2))
	_add_hardware(parent,surface,"CaptiveCoverScrews")

func _cylinder(surface: SurfaceTool, at: Vector3, radius: float, height: float, sides: int, basis: Basis = Basis.IDENTITY) -> void:
	var cylinder = CylinderMesh.new();cylinder.top_radius=radius;cylinder.bottom_radius=radius
	# Each cylinder seats against another surface. Its buried end and
	# intermediate rings on a straight shank would only add triangles.
	cylinder.height=height;cylinder.radial_segments=sides;cylinder.rings=0
	cylinder.cap_bottom=false
	surface.append_from(cylinder,0,Transform3D(basis,at))

func _add_hardware(parent: MeshInstance3D, surface: SurfaceTool, title: String) -> void:
	var node = MeshInstance3D.new();node.name=title
	if not meshes.has(title):meshes[title]=surface.commit()
	node.mesh=meshes[title]
	# Hardware is opaque and stays in the recessed face. Use one simple shared
	# material: these meshes use cylinder UVs, not the frame's metric face UVs.
	if not materials.has("fastener"):
		var mat = StandardMaterial3D.new();mat.albedo_color=Color("8e9693");mat.metallic=.75;mat.roughness=.48
		materials.fastener=mat
	node.material_override=materials.fastener
	parent.add_child(node);additions.append(node)

func _stencils(blockout: Node3D) -> void:
	for side in ["left","right"]:
		for level in ["8.4","20.6"]:
			var id = ("outer_" if level=="8.4" else "wing_hinge_")+side+"_"+level+"_floor"
			var deck: MeshInstance3D=blockout.pieces[id].visual
			var half = deck.mesh.get_aabb().size/2
			var text := "8.4 m HIP" if level=="8.4" else "20.6 m ROPE ACCESS"
			var web_y: float = Geometry.LOWER_FLANGE/2-half.y*Geometry.NOSE_FRACTION
			var label := preload("res://scripts/primitives.gd").stencil(deck,text,Vector3(0,web_y,-half.z+Geometry.web_depth(half*2)-.001),.6,PI)
			labels.append(label)
