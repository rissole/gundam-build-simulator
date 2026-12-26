extends "res://tests/workshop_surfaces_test.gd"
## The inter-object surface audit cannot see inside a single baked draw.
## Inspect the original GLBs and each unique generated draw, including LODs.
const LIMIT := .0001
const DEPTH := .0005
var scanned := {}
var problems := []
const Kit = preload("res://scripts/rig_kit.gd")

func run() -> void:
	var start := Time.get_ticks_msec()
	_thresholds()
	var scene := build_scene()
	var storage := preload("res://scripts/part_storage.gd").new(scene.game)
	for file in DirAccess.get_files_at("res://assets/rig-kit"):
		if not file.ends_with(".glb"):continue
		_model("rig-kit/"+file)
		var key := file.get_basename()
		if key in ["upright","bay_shell","clip_200","divider_166","rack_arm","rack_strip","bar_80","bar_160","end_panel_60"] or key.get_slice("_",0) in ["front","deck","cabinet"]:
			var source: Mesh=storage._fitting_mesh(key)
			_scan("storage/"+key,source)
			_scan("storage/"+key+" far",storage._distant_mesh(key,source))
	storage.free()
	for file in ["mobile-platform.glb","crane-hook-platform.glb","gantry-button.glb","fabrication-bench.glb"]:
		_model(file)
	# A single imported part and subsets of it already ran above.
	# Scan each source once, but always check generated distance meshes.
	var imports := []
	for key in Kit._meshes:
		if not "+" in key:imports.append(Kit._meshes[key])
	for pieces in preload("res://scripts/lift_finish.gd")._fixed.values():imports.append_array(pieces)
	for node in scene.game.find_children("*","MeshInstance3D",true,false):
		if not node.mesh is ArrayMesh:continue
		if not node.mesh in imports:
			var mat: Material=node.material_override
			var deck: bool=mat is ShaderMaterial and mat.get_shader_parameter("finish")==5
			_scan(str(node.name),node.mesh,deck)
		if node.mesh.has_meta("far_profile"):_scan(str(node.name)+" far",node.mesh.get_meta("far_profile"))
	var elapsed := Time.get_ticks_msec()-start
	print("MESHES ",scanned.size()," ms ",elapsed)
	_report()
	expect(elapsed<10000 and scanned.size()>100,"Scanned %d meshes in %d ms"%[scanned.size(),elapsed])
	scene.game.free()
	var passed := checks.all(func(c):return c.passed)
	print("WORKSHOP_PAINT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

# Keep a location for every Blender repair, including each resized instance
# of the imported hoist arm. Never exempt a whole model, material or pair.
# Entries disappear as assets are rebuilt. No generated repairs are deferred.
const DEFERRED := "res://tests/kit/blender_faces.txt"

func _description(issue: Array) -> String:
	var box: AABB=issue[2]
	var normal: Vector3=issue[3]
	return "%s | %s | %s | %s | %s | %.2f" % [issue[0]," + ".join(issue[1]),
		Vector3i((box.get_center()*1000).round()),Vector3i((box.size*1000).round()),
		normal.snapped(Vector3.ONE*.01),issue[4]]

func _report() -> void:
	var known := {}
	for line in FileAccess.get_file_as_string(DEFERRED).split("\n",false):
		known[line]=known.get(line,0)+1
	var found := 0
	for issue in problems:
		var line := _description(issue)
		if known.get(line,0)>0:
			known[line]-=1
			continue
		print("PAINT ",line)
		found+=1
	print("Shared faces ",problems.size(),", previously logged in Blender assets ",problems.size()-found)
	expect(found==0,"No unrecorded paint overlaps (%d)"%found)

func _model(file: String) -> void:
	var model = load("res://assets/"+file).instantiate()
	for node in model.find_children("*","MeshInstance3D"):
		_scan(file.get_file()+"/"+str(node.name),node.mesh)
	model.free()

func _thresholds() -> void:
	# Each triangle is under 1 cm². The pair makes one continuous patch.
	for sample in [[.011,.000499,true],[.011,.000502,false],[.010,0,false],[.009,0,false],[.011,0,false,true]]:
		var b := preload("res://scripts/rig_builder.gd").new()
		for side in [0,1]:
			b.block("sheet",Vector3.UP*(.004+side*sample[1]),Vector3(sample[0],.008,sample[0]),"frame" if side else "moving","floor")
		if sample.size()==4:b.block("shell",Vector3.ZERO,Vector3.ONE,"pad","floor")
		_scan("fixture",b.baked_mesh())
		expect((not problems.is_empty())==sample[2],"Shared face boundary "+str(sample))
		problems.clear()

func _scan(id: String, mesh: Mesh, deck := false) -> void:
	if scanned.has(mesh):return
	scanned[mesh]=true
	var buckets := {}
	var sweep := mesh.get_aabb().size.max_axis_index()
	var tree: TriangleMesh
	var geometry: PackedVector3Array
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var points: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var indices=arrays[Mesh.ARRAY_INDEX]
		var colors=arrays[Mesh.ARRAY_COLOR]
		if mesh.get_surface_count()==1 and colors==null:return
		var mat := mesh.surface_get_material(surface)
		var name := mat.resource_name if mat else ""
		if name.is_empty() and mat is StandardMaterial3D:name=mat.albedo_color.to_html(false)
		for i in range(0,indices.size() if indices!=null else points.size(),3):
			var j: int=i if indices==null else indices[i]
			var a := points[j]
			var b := points[i+1 if indices==null else indices[i+1]]
			var c := points[i+2 if indices==null else indices[i+2]]
			var normal := (c-a).cross(b-a).normalized()
			if normal==Vector3.ZERO:continue
			var paint := name
			if colors!=null:
				paint+=colors[j].to_html(false)
				if deck:paint+="/tread" if colors[j].a>.9 else ("/nosing" if colors[j].a<.4 else "/beam")
			var face := {"box":AABB(a,Vector3.ZERO).expand(b).expand(c),"vertices":PackedVector3Array([a,b,c]),"normal":normal,"paint":paint}
			var axis := normal.abs().max_axis_index()
			var key := axis*2+int(normal[axis]>0)
			# Sort on the longest span, and bracket candidates by depth.
			# Broad faces are inserted into every bin their bounds touch.
			var lo := floori((face.box.position[axis]-DEPTH)/.05)
			var hi := floori((face.box.end[axis]+DEPTH)/.05)
			face.first=lo
			for bin in range(lo,hi+1):
				buckets.get_or_add(Vector2i(key,bin),[]).append(face)
	var patches := {}
	for k in buckets:
		var faces: Array=buckets[k]
		if faces.size()<2 or faces.all(func(f):return f.paint==faces[0].paint):continue
		var along: int=sweep if sweep!=k.x/2 else (k.x/2+1)%3
		faces.sort_custom(func(a,b):return a.box.position[along]<b.box.position[along])
		# Many teeth, rods and holes may occupy one plane, all of
		# the same paint. Only visit active spans of another paint.
		var active := {}
		for i in faces.size():
			var a: Dictionary=faces[i]
			var bounds: AABB=a.box.grow(DEPTH+.000001)
			active.get_or_add(a.paint,[]).append(a)
			for paint in active:
				if paint==a.paint:continue
				var spans: Array=active[paint]
				for j in range(spans.size()-1,-1,-1):
					var b: Dictionary=spans[j]
					if b.box.end[along]<bounds.position[along]:
						spans.remove_at(j)
						continue
					if not bounds.intersects(b.box) or a.normal.dot(b.normal)<.9999:continue
					if k.y!=maxi(a.first,b.first):continue
					if Audit._plane_separation(a,b)>DEPTH+.000001:continue
					var hit := Audit._intersection(a.vertices,b.vertices,a.normal)
					if hit.area<1e-10:continue
					if tree==null:
						tree=mesh.generate_triangle_mesh()
						geometry=mesh.get_faces()
					if _buried(tree,geometry,hit.polygon,a.normal):continue
					_patch(patches,a,b,hit.polygon)
	for pair in patches:
		for patch in patches[pair]:
			var area := 0.0
			for poly in patch.polygons:
				for i in range(1,poly.size()-1):
					area+=(poly[i]-poly[0]).cross(poly[i+1]-poly[0])
			area=absf(area)*.5e-6/patch.n.abs()[patch.axis]
			if area>LIMIT+1e-9:problems.append([id,pair,patch.box,patch.n,snappedf(area*10000,.01)])

# One continuous face may be split into many triangles. Project in mm and
# subtract regions already covered (e.g. a bolt flush with two slate skins).
func _patch(patches: Dictionary, a: Dictionary, b: Dictionary, polygon: PackedVector3Array) -> void:
	var pair := [a.paint,b.paint]
	pair.sort()
	var group: Array=patches.get_or_add(pair,[])
	var box := AABB(polygon[0],Vector3.ZERO)
	var axis: int=a.normal.abs().max_axis_index()
	var outline := PackedVector2Array()
	for point in polygon:
		box=box.expand(point)
		outline.append(Audit._project(point,axis)*1000)
	if Geometry2D.is_polygon_clockwise(outline):outline.reverse()
	var added := [outline]
	var kept := []
	for h in range(group.size()-1,-1,-1):
		var old: Dictionary=group[h]
		if axis!=old.axis or old.n.dot(a.normal)<.9999 or not box.grow(.000001).intersects(old.box):continue
		if absf(old.n.dot(old.origin-polygon[0]))>.00001:continue
		for poly in old.polygons:
			var remaining := []
			for piece in added:remaining.append_array(Geometry2D.clip_polygons(piece,poly))
			added=remaining
		kept.append_array(old.polygons)
		box=box.merge(old.box)
		group.remove_at(h)
	kept.append_array(added)
	group.append({"polygons":kept,"box":box,"n":a.normal,"origin":polygon[0],"axis":axis})

# Probe from just outside both paints. Hitting an outward exit before an
# entrance means another shell already contains the starting point.
func _buried(tree: TriangleMesh, points: PackedVector3Array, polygon: PackedVector3Array, normal: Vector3) -> bool:
	var centre := Vector3.ZERO
	for point in polygon:centre+=point
	centre/=polygon.size()
	for point in polygon:
		var hit := tree.intersect_ray(point.lerp(centre,.002)+normal*.00052,normal)
		if hit.is_empty():return false
		var i: int=3*hit.face_index
		if (points[i+2]-points[i]).cross(points[i+1]-points[i]).dot(normal)<=0:return false
	return true
