extends "res://tests/kit/harness.gd"
## Exercise the real panel selection and cameras without a rendering device.
const Diagram = preload("res://scripts/manual_diagram.gd")
const Models = preload("res://scripts/visual_models.gd")
# At least 12 pixels across or 8.4 high in a full-size figure.
const MIN_SHARE := .02
var faults := []
var highlighted := 0
var context := 0

func _initialize() -> void:run.call_deferred()

func run() -> void:
	var game = await boot_workshop("foot")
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
	quit(0 if checks.all(func(c):return c.passed) else 1)

func check_panel(game: Node, panel: Node, entries: Array, page: String, view: Dictionary = {}) -> void:
	if panel.stage.get_child_count() != entries.size():
		faults.append(page+" wrong part count")
		return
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
