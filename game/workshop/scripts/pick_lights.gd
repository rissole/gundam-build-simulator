extends Node3D
## White lamps on the shelves and drawers that the manual's pages ahead still
## need, until the parts trolley would be full, and one on each aisle's sign.
## Shown only while the trolley is near the player. No text and no aim of its own.
const NEAR := 8.0
const FULL := .85
const SHELF := Vector3(.18,.022,.014)
const SIGN := Vector3(.28,.05,.03)
## Seconds between looks at which page the manual is on.
const PAGE_CHECK := .25
var game: Node
var trolley: Node
var shelves: MultiMeshInstance3D
var signs: MultiMeshInstance3D
var lit: Dictionary = {}
var last_usec := 0
var _dirty := true
var _page := ""
var _wait := 0.0
var _places: Dictionary = {}

func setup(workshop: Node, cart: Node) -> void:
	game = workshop;trolley = cart;name = "PickLights";visible = false
	var glow := StandardMaterial3D.new()
	glow.albedo_color = Color.WHITE;glow.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shelves = _lamps(SHELF,glow);signs = _lamps(SIGN,glow)
	game.model.changed.connect(func():_dirty = true)

func _lamps(size: Vector3, glow: Material) -> MultiMeshInstance3D:
	var lamps := MultiMeshInstance3D.new()
	# A dark holder round the lamp: white alone is lost on a pale drawer.
	var holder := StandardMaterial3D.new();holder.albedo_color = Color("2b2d30");holder.roughness = .7
	var mesh := ArrayMesh.new()
	for part in [[size,Vector3.ZERO,glow],[size+Vector3(.016,.016,-.004),Vector3(0,0,-.004),holder]]:
		var box := BoxMesh.new();box.size = part[0]
		var surface := SurfaceTool.new();surface.append_from(box,0,Transform3D(Basis.IDENTITY,part[1]))
		surface.set_material(part[2]);surface.commit(mesh)
	lamps.multimesh = MultiMesh.new();lamps.multimesh.transform_format = MultiMesh.TRANSFORM_3D;lamps.multimesh.mesh = mesh
	lamps.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(lamps)
	return lamps

func _process(delta: float) -> void:
	if not game.started or not is_instance_valid(trolley):return
	var near: bool = game.player.global_position.distance_to(trolley.global_position) <= NEAR
	if visible != near:
		visible = near
		if not near:trolley.set_ready_lamp(false)
		_dirty = true
	if not near:return
	_wait -= delta
	if _wait <= 0.0:
		_wait = PAGE_CHECK
		var step: Dictionary = game.manual_progress.tracked()
		var page := "" if step.is_empty() else "%s#%d"%[step.owner,step.page]
		if page != _page:_page = page;_dirty = true
	if _dirty:refresh()

func refresh() -> void:
	var began := Time.get_ticks_usec()
	_dirty = false
	lit = needed()
	_place(lit.keys())
	trolley.set_ready_lamp(lit.is_empty() and not trolley.cargo.is_empty())
	last_usec = Time.get_ticks_usec()-began

## Kind -> pieces the pages ahead need beyond what the trolley, the pockets and
## the hands hold, page by page, until the trolley would be full.
func needed() -> Dictionary:
	var result := {}
	var progress = game.manual_progress
	var step: Dictionary = progress.tracked()
	if step.is_empty():return result
	var parts: Dictionary = game.model.definitions.parts
	var have: Dictionary = trolley.kinds()
	var small := {}
	for place in ["pocket","held"]:
		for uid in game.model.uids_at(place):
			var kind: String = game.model.items[uid].kind
			have[kind] = int(have.get(kind,0))+1
			if place=="pocket":small[kind] = true
	var stock: Dictionary = game.storage.stock_counts.duplicate()
	# A sum of footprints, not a packing: near enough to say "that is a load".
	var room: float = 2.0*trolley.CELLS.x*trolley.CELLS.y
	var rack: Array = []
	for entry in trolley.cargo:
		if entry.at=="rack":rack.append(entry)
		else:
			var cells: Vector2i = trolley.attitude(entry.kind,entry.at).cells
			room -= cells.x*cells.y
	room *= FULL
	var seen := {}
	var reached := false
	# The next hand part must really have a place; the rest go by the sum.
	var first := true
	for row in progress._order:
		if not reached and (str(row.owner) != str(step.owner) or int(row.page) != int(step.page)):continue
		reached = true
		var owner := str(row.owner)
		if progress.status(owner,int(row.page))=="done" or not game.model.assemblies.has(owner):continue
		var slots: Dictionary = game.model.assemblies[owner].slots
		for sid in progress._tracked_slots(row.definition):
			if seen.has(owner+"/"+sid) or not str(slots.get(sid,"")).is_empty():continue
			seen[owner+"/"+sid] = true
			var slot: Dictionary = game.model.slot_definition(owner,sid)
			var kind := str(slot.get("accepts",""))
			if kind.is_empty() or (slot.get("support_required",false) and not trolley.heavy(kind)) or not game.bins.has(kind):continue
			var carry := str(parts[kind].get("carry_class","hand"))
			if carry=="equipment" and not trolley.heavy(kind):continue
			if int(have.get(kind,0)) > 0:have[kind] -= 1;continue
			if int(stock.get(kind,0)) <= 0:continue
			if carry=="pocket":
				if not small.has(kind) and small.size() >= AssemblyModel.POCKET_SLOTS:return result
				small[kind] = true
			else:
				var long: bool = trolley.is_long(kind)
				var lies: Dictionary = trolley.attitude(kind,"rack" if long else "top")
				if lies.is_empty():continue
				var already := int(result.get(kind,0))
				if first and trolley.room_for(kind).is_empty():return result
				first = false
				if long:
					var hole: int = trolley.free_hole(kind,rack)
					if hole < 0:return result
					rack.append({"at":"rack","cell":[hole,0],"kind":kind})
				elif already%trolley.stack_limit(kind,"top")==0:
					room -= lies.cells.x*lies.cells.y
					if room < 0:return result
			stock[kind] -= 1
			result[kind] = int(result.get(kind,0))+1
	return result

func _place(kinds: Array) -> void:
	var at: Array[Transform3D] = []
	var aisles := {}
	for kind in kinds:
		var bin: Node3D = game.bins[kind]
		if not bin.is_visible_in_tree():continue
		if not _places.has(kind):_places[kind] = _lamp_at(bin)
		at.append(bin.global_transform*_places[kind])
		aisles[bin.get_meta("section","")] = true
	_fill(shelves.multimesh,at)
	var over: Array[Transform3D] = []
	for section in game.storage.hall.sections if game.storage != null else []:
		if aisles.has(section.id) and section.title != null:
			over.append(Transform3D(Basis.IDENTITY,Vector3(section.cx+1.05,game.storage.hall.header[1]-.25,section.get("sign_z",section.z1)+.015)))
	_fill(signs.multimesh,over)

func _fill(lamps: MultiMesh, at: Array[Transform3D]) -> void:
	if lamps.instance_count < at.size():lamps.instance_count = at.size()+16
	for i in at.size():lamps.set_instance_transform(i,at[i])
	lamps.visible_instance_count = at.size()

## The bank lamp sits beside the pull, scaled to the drawer, clear of its number.
static func _lamp_at(bin: Node3D) -> Transform3D:
	if bin.has_meta("front"):
		var size: Vector2 = bin.get_meta("front")
		var span := minf(.06,size.x*.19)
		var scale := Vector3(span/SHELF.x,.012/(SHELF.y+.016),1)
		return Transform3D(Basis.from_scale(scale),Vector3(size.x*.36,bin.get_meta("pull_y",.012-size.y/2),.278))
	if bin.get_meta("drawer",false):
		var compact: bool = bin.get_meta("compact")
		return Transform3D(Basis.from_scale(Vector3(.38 if compact else .72,1,1)),Vector3(.125 if compact else .24,-.09 if compact else -.155,.278))
	# Even the 400 mm shelf has room for the holder next to its card.
	return Transform3D(Basis.from_scale(Vector3(.38,1,1)),Vector3(.15,-.02,.298))
