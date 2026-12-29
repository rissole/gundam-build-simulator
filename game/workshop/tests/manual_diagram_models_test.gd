extends "res://tests/kit/harness.gd"
## Exercise the real panel selection and cameras without a rendering device.
const Diagram = preload("res://scripts/manual_diagram.gd")
const Models = preload("res://scripts/visual_models.gd")
# At least 12 pixels across or 8.4 high in a full-size figure.
const MIN_SHARE := .02
var fasteners := 0
var faults := []
var highlighted := 0
var context := 0

func _initialize() -> void:run.call_deferred()

func run() -> void:
	var game = await boot_workshop("foot")
	check_seats(game)
	var diagram := Diagram.new()
	root.add_child(diagram)
	var pages := 0
	var book: Dictionary = game.manual_progress._data
	for chapter in book.chapters + [book.reference]:
		for row in chapter.get("steps",[]):
			var step: Dictionary = game.manual_progress._make_step(row)
			if step.is_empty():
				faults.append("Missing page "+str(row))
				continue
			pages += 1
			var page := "%s/%s" % [chapter.get("id","reference"),step.title]
			var selection: Array = game.hud.diagram_entries(step.owner,step.page)
			var entries: Array = selection[0]
			var views: Array = selection[1]
			diagram.show_parts(game,entries,views)
			if views.is_empty():
				check_panel(game,diagram,entries,page)
			else:
				for i in views.size():
					var view: Dictionary = views[i]
					var panel = diagram.panels.get_child(i).get_child(-1)
					var parts := []
					for uid in view.sources:parts.append({"source":uid,"highlight":true})
					for uid in view.get("context",[]):parts.append({"source":uid})
					# Equipment-only steps can intentionally show context alone.
					if view.sources.is_empty() and str(chapter.get("id","")).begins_with("hip_"):
						faults.append(page+" empty highlights")
					check_panel(game,panel,parts,page,view)
		await process_frame
	expect(pages > 0 and highlighted > 0,"Checked %d pages, %d registered highlights and %d context parts"%[pages,highlighted,context])
	expect(faults.is_empty(),"%d diagram errors %s"%[faults.size(),faults.slice(0,6)])
	diagram.free()
	game.queue_free()
	await process_frame
	var passed := checks.all(func(c):return c.passed)
	print("MANUAL_DIAGRAM_MODELS ","PASS" if passed else "FAIL"," ",checks.size()," checks, ",fasteners," hardware highlights")
	quit(0 if passed else 1)

func check_panel(game: Node, panel: Node, entries: Array, page: String, view: Dictionary = {}) -> void:
	if panel.stage.get_child_count() != entries.size():
		faults.append(page+" wrong part count")
		return
	check_hardware(panel,entries,page)
	var camera: Camera3D = panel.camera
	var height := camera.size
	var width: float = height*panel.viewport.size.x/panel.viewport.size.y
	for i in entries.size():
		var entry: Dictionary = entries[i]
		var uid: String = game.source_uid(entry.source)
		if Models.part_entry(Models.registry(),uid,game.part_number(uid)).is_empty():continue
		var shown: MeshInstance3D = panel.stage.get_child(i)
		var shelf: MeshInstance3D = game._mesh(entry.source)
		var label := page+" "+uid
		if shelf.mesh == game.source[uid].mesh or shown.mesh != shelf.mesh:faults.append(label+" wrong mesh")
		if game.components.preview_mesh(uid) != shelf.mesh:faults.append(label+" wrong ghost")
		shelf.free()
		var expected: Transform3D = game.source[uid].transform
		if entry.get("highlight",false):
			if view.is_empty() and not entry.get("installed",false):expected.origin.y -= .055
			var offset = view.get("offsets",{}).get(entry.source,[0,0,0])
			expected.origin += Vector3(offset[0],offset[1],offset[2])
		if not shown.transform.is_equal_approx(expected):faults.append(label+" wrong pose")
		if not entry.get("highlight",false):
			context += 1
			continue
		highlighted += 1
		var box: AABB = (camera.transform.affine_inverse()*shown.transform)*shown.mesh.get_aabb()
		var share := maxf(box.size.x/width,box.size.y/height)
		if box.position.x < -width/2 or box.end.x > width/2 or box.position.y < -height/2 or box.end.y > height/2 or box.end.z > -camera.near or box.position.z < -camera.far:
			faults.append(label+" clipped")
		if share < MIN_SHARE:faults.append(label+" too small")

# Test actual pixel centres in the orthographic viewport. Faint context is
# transparent. Every opaque highlight, registered or otherwise, can occlude.
func check_hardware(panel: Node, entries: Array, page: String) -> void:
	if not page.get_slice("/",0) in ["hip_frame","hip_waist","hip_armour","left_leg_build","left_calf","left_leg_dock","right_leg_dock"]:return
	var hardware := {}
	var faces := PackedVector3Array()
	var ends := []
	var size: Vector2i = panel.viewport.size
	var scale: float = size.y / panel.camera.size
	var camera: Transform3D = panel.camera.transform.affine_inverse()
	for i in entries.size():
		if not entries[i].get("highlight",false):continue
		var uid: String = entries[i].source
		var code := uid.trim_prefix("R-").trim_prefix("PV-").trim_prefix("LG-")
		if code.begins_with("W-") or code.begins_with("H-") or code.begins_with("S-") or code.left(2) in ["H1","H2","H3"]:
			hardware[i] = uid
	if hardware.is_empty():return
	for i in entries.size():
		var node: MeshInstance3D = panel.stage.get_child(i)
		if entries[i].get("highlight",false):
			faces.append_array((camera*node.transform)*node.mesh.get_faces())
		ends.append(faces.size()/3)
	var surface := TriangleMesh.new()
	surface.create_from_faces(faces)
	for i in hardware:
		var node: MeshInstance3D = panel.stage.get_child(i)
		var bounds: AABB = (camera*node.transform)*node.mesh.get_aabb()
		var start: int = ends[i-1] if i else 0
		var seen := false
		for y in range(maxi(0,floori(bounds.position.y*scale+size.y*.5)),mini(size.y,ceili(bounds.end.y*scale+size.y*.5))):
			for x in range(maxi(0,floori(bounds.position.x*scale+size.x*.5)),mini(size.x,ceili(bounds.end.x*scale+size.x*.5))):
				var ray := Vector3((x+.5-size.x*.5)/scale,(y+.5-size.y*.5)/scale,-panel.camera.near)
				var hit := surface.intersect_ray(ray,Vector3.FORWARD)
				if hit and hit.face_index >= start and hit.face_index < ends[i] and hit.position.z >= -panel.camera.far:
					seen = true
					break
			if seen:break
		if not seen:faults.append(page+" hidden "+hardware[i])
		fasteners += 1

# A bore has no face at its centre. Look for contact around the washer rim
# on the actual hall mesh, in the same assembly frame as the slot.
func check_seats(game: Node) -> void:
	var count := 0
	for aid in ["pelvis","hip_yaw","hip_lean","hip_socket_l","hip_socket_r","left_leg","knee_cylinder"]:
		var slots: Dictionary = game.model.definitions.assemblies[aid].slots
		var surfaces := {}
		for sid in slots:
			var slot: Dictionary = slots[sid]
			var uid: String = slot.get("pose_source","")
			if not ("washer" in sid or uid.begins_with("W-36__")):continue
			var receiving: String = slot.requires[0]
			if sid.begins_with("collar_2/"):receiving = "collar_2"
			var parent: String = slots[receiving].get("pose_source","")
			var offset := Vector3.ZERO
			if receiving in ["socket_l","socket_r"]:
				parent = "PV-110-L__001" if receiving == "socket_l" else "R-PV-110-L__001"
				offset.x = -1.1 if receiving == "socket_l" else 1.1
			if receiving == "liner":parent = slots.root.pose_source
			if receiving == "bearing":parent = "PV-300__001"
			if receiving == "keel":
				parent = "PV-105__001"
				offset = Vector3(0,.15,-.10)
			if receiving in ["upper_engine","lower_engine"]:
				parent = "LG-441__EA001"
				var mount: Dictionary = slots[receiving]
				var pose := Transform3D(Basis.from_euler(AssemblyRuntime.vec(mount.snap_rotation_degrees)*PI/180),AssemblyRuntime.vec(mount.snap_position))
				var engine := TriangleMesh.new()
				var frame: String = game.model.definitions.assemblies.leg_engine.frame_source
				engine.create_from_faces(pose*game.source[frame].transform.affine_inverse()*hall_faces(game,parent))
				surfaces[parent] = engine
			if parent.is_empty():
				faults.append(aid+" missing seat for "+sid)
				continue
			if not surfaces.has(parent):
				var tree := TriangleMesh.new()
				var faces := hall_faces(game,parent)
				if receiving == "bearing":faces.append_array(hall_faces(game,"PV-103__001"))
				tree.create_from_faces(faces)
				surfaces[parent] = tree
			var washer := hall_faces(game,uid)
			if slot.has("snap_position"):offset -= AssemblyRuntime.vec(slot.snap_position)-game.source[uid].transform.origin
			if not touches(surfaces[parent],washer,offset):faults.append(aid+" "+sid+" misses "+parent)
			count += 1
	expect(count > 0,"Sampled %d washer seats"%count)

func hall_faces(game: Node, uid: String) -> PackedVector3Array:
	var piece: MeshInstance3D = game._mesh(uid)
	var faces: PackedVector3Array = game.source[uid].transform*piece.mesh.get_faces()
	piece.free()
	return faces

func touches(tree: TriangleMesh, washer: PackedVector3Array, offset: Vector3) -> bool:
	for i in range(0,washer.size(),3):
		var a := washer[i]
		var b := washer[i+1]
		var c := washer[i+2]
		var p := (a+b+c)/3-offset
		var normal := (b-a).cross(c-a).normalized()
		var hit := tree.intersect_ray(p+normal*.001,-normal)
		if hit and hit.position.distance_to(p) <= .0005 and absf(normal.dot(hit.normal)) > .99:return true
	return false
