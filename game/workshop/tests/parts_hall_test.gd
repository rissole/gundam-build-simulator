extends "res://tests/kit/harness.gd"
## Build only the hall and loose builds. No hangar, other equipment or stage replay.
const Layout = preload("res://scripts/hangar_layout.gd")
const Lights = preload("res://scripts/pick_lights.gd")
const Mirror = preload("res://scripts/mirrored_sources.gd")
## One parts hall with six original aisles in build order from the
## Foot Bay end, each at least this wide; a family's aisles by its prefix. The
## legs' parts are also in the new halves of the deep aisles (F6b).
const WIDTH = 2.85
const PREFIX = {"FA":["foot_1","foot_2"],"PV":["hip_1","hip_2"],"LG":["limbs_torso","legs","leg_drives"],"CH":["limbs_torso"],"BP":["limbs_torso"],"SH":["head"],"PD":["head"],"HD":["head"],"PC":["foot_2","core_works","core_shell"]}

## What more than one of the foot, the hip, the legs and the power core has fetched,
## and the core's other screws.
const Core = preload("res://scripts/core_parts.gd")
const SHARED = ["C-12030","D-08030","D-12030","D-12040","G-01","H-06012","H-06016","H-06020","H-06025","H-06050","H-08020","H-08025","H-08030","H-08035","H-08040","H-10020","H-10025","H-10030","H-10040","H-10050","H-10100","H-12030","H-12040","H-12050","H-16060","H-20060","H-24070","H-24100","H-36140","L-08020","OR-026","PC-D12025","PC-F12025","PC-F8016","PC-H16","PC-H16030","PC-H8020","R-12","R-44","W-10","W-12","W-16","W-20","W-24","W-36"]

class Fixture extends "res://scripts/workshop.gd":
	func _ready() -> void:pass
	func interactable_assembly(owner: String) -> bool:
		return builds.has(owner) and super.interactable_assembly(owner)

class Prompt extends CanvasLayer:
	var key := ""
	var action := ""
	var quiet_errors := false
	var text := ""
	var said := ""
	func present_target(shown,offered="",label="",_point=null,_valid=false):
		text = shown
		key = offered
		action = label
	func handle_manual_browser_input(_event):return false
	func toast(message,ok=false):
		if ok or not quiet_errors:said = message
	func refresh():pass

var game: Fixture
var layout: Dictionary
var hall: Dictionary
var stands: Node

## One control in front of the drawers.
class Dial extends WorkshopEquipment:
	var entry := {}
	func controls() -> Array[Dictionary]:return [entry]
	func action_error(_action: String) -> String:return ""

func _initialize() -> void:run.call_deferred()

func setup() -> void:
	layout = Layout.layout()
	hall = layout.workshop.parts_hall
	var data = preload("res://tests/kit/model_workshop.gd").new()
	expect(data.setup().is_empty(),"Production stock configures")
	Staging.prepare(data)
	game = Fixture.new()
	game.automated_test = true
	root.add_child(game)
	game.set_process(false)
	game.set_physics_process(false)
	game.model = data.model
	game.config = data.loaded.scenario
	game.leg_content = data.leg_content
	game.runtime = AssemblyRuntime.new(game.model,game.source)
	data.free()
	game.components = preload("res://scripts/component_interaction.gd").new(game)
	game.add_child(game.components)
	game.components.setup()
	game.player_controller.make()
	game.world._make_preparation_area()
	game.leg_content.equipment = {}
	game.equipment_factory.build(["work_stands"])
	# A row that holds a lambda keeps the factory, and with it every machine's script, at exit.
	expect(game.equipment_factory._rows.all(func(row):return row.setup.is_standard()),"every machine's row names its setup")
	stands = game.equipment.get_equipment("work_stands")
	stands.set_process(false)
	game.hud = Prompt.new()
	game.add_child(game.hud)
	game._make_ghost()
	game.journey = preload("res://scripts/stock_policy.gd").new(game)
	# The foot's sources as the workshop loads them: FA-02 meshes in their part frames.
	game.source.merge(preload("res://scripts/foot_sources.gd").load_sources(game.config.foot_glbs))
	preload("res://scripts/core_parts.gd").add_sources(game.source,game.leg_content.core_sources)
	game.source.merge(preload("res://scripts/core_parts.gd").load_sources())
	for item in game.model.items.values():
		if item.location!="bin" or game.type_sources.has(item.kind):continue
		game.type_sources[item.kind] = item.source_id
		var uid: String = game.leg_content.mirror_sources.get(item.source_id,item.source_id)
		if game.model.definitions.parts[item.kind].carry_class=="pocket":continue
		if not game.source.has(uid):
			LegSourceGeometry.add_sources(game.source,{"sources":{uid:game.leg_content.sources[uid]}})
		if uid!=item.source_id:Mirror.ensure(game.source,item.source_id,uid)
	preload("res://scripts/core_parts.gd").add_stock(game.source,game.type_sources)
	for start in hall.starts:
		var id: String = start.build
		game.builds[id] = game.config.builds.filter(func(b):return b.id==id).front()
		game.components.make_build(id)
	for id in game.model.assemblies:
		if game.builds.has(id):continue
		var frame := Node3D.new()
		game.add_child(frame)
		game.runtime.register_node(id,frame)
	game.storage = preload("res://scripts/part_storage.gd").new(game)
	game.add_child(game.storage)
	game.storage.setup()
	game.model.changed.connect(game.storage.refresh)
	game.started = true
	game.paused = false

## Keep testing the same pickup rays in the now-empty bays. Check the
## production identities on their rack first, then stock one extra test piece
## in each bay. The rack builds keep their own roots throughout.
func stock_core_test_bays() -> void:
	for id in ["core_nose","core_quarter_near","core_contact","core_nose_cover","core_door","core_hinge_1","core_rim_block_1","core_grab_block","core_hinge_block","core_latch_1","core_tail_1","core_shaft","core_strut_1","core_lever","core_heart","core_panel_near","core_lid","core_pad_far"]:
		var assembly: Dictionary = game.model.assemblies[id]
		var root_id: String = assembly.slots[game.runtime.definition(id).root_slot]
		var item: Dictionary = game.model.items[root_id].duplicate()
		expect(item.owner==id and game.model.count_at(item.kind,"bin")==0 and preload("res://scripts/waiting_rack.gd").has(id),id+" begins on the waiting rack with its shelf empty")
		item.owner = ""
		item.slot = ""
		item.instance_id = root_id+"_test"
		game.model.items[item.instance_id] = item
		game.model.set_item_location(item.instance_id,"bin")
	game.model.reindex()
	game.storage.refresh()

func sections_of(family: String) -> Array:
	if family in bridge_drawers:return ["foot_2"]
	if family=="CH-281":return ["cockpit"]
	if family in ["CH-283","CH-284"]:return ["core_shell"]
	if family in ["CH-896","CH-897"]:return ["booster_engines"]
	if family=="CH-898":return ["leg_drives"]
	if family in ["CH-778-C","CH-628","CH-629"]:return ["hip_1"]
	if family in "CH-641 CH-676 CH-979-B D-04030 D-06025 D-08045 H-06010 H-06035 H-10080 H-12120 R-14".split(" "):return ["foot_2"]
	if family in ["CH-601-R", "CH-924"]:return ["legs"]
	if family in "CH-601-L CH-663 CH-751 CH-752 CH-921 CH-925 CH-927 D-12022".split(" "):return ["cockpit"]
	if family in "CH-604 CH-607 CH-608 CH-609 CH-610 CH-611 CH-612 CH-613 CH-614 CH-615 CH-616 CH-617 CH-618 CH-619 CH-620 CH-623 CH-624 CH-625 CH-626 CH-627 CH-631 CH-634 CH-635 CH-639 CH-640 CH-652 CH-658 CH-665 CH-682 CH-683 CH-684 CH-756 CH-757 CH-758 CH-762 CH-763 CH-764 CH-765 CH-766 CH-767 CH-768 CH-769 CH-770 CH-772 CH-773 CH-774-A CH-774-B CH-775 CH-776 CH-777 CH-778-A CH-778-B CH-779-A CH-779-B CH-779-D CH-907 CH-918-B CH-920-R CH-992-R CH-993-L CH-993-R CH-994-L CH-994-R".split(" "):return ["leg_drives"]
	if family in "CH-632 CH-633 CH-636 CH-637 CH-638 CH-653 CH-655 CH-656 CH-659 CH-660 CH-661 CH-662 CH-664 CH-671 CH-673 CH-674 CH-675 CH-677 CH-688 CH-904 CH-920-L CH-952-L CH-952-R CH-953 CH-971-L CH-971-R CH-974-A CH-996-L CH-996-R".split(" "):return ["core_works"]
	if family in "CH-602 CH-603 CH-621 CH-651 CH-654 CH-666 CH-667 CH-669 CH-670 CH-681 CH-685 CH-779-C CH-906-A CH-906-B CH-906-C CH-906-D CH-906-E CH-906-F CH-906-G CH-906-J CH-907-S CH-918-A CH-918-C CH-918-D CH-918-E CH-919-F CH-919-J CH-919-K CH-923 CH-927-B CH-934-A CH-934-B CH-936-A CH-937-A-L CH-937-A-R CH-937-B CH-937-C CH-937-D CH-943 CH-946 CH-947 CH-948 CH-960-L CH-960-R CH-977-B CH-978-D CH-978-F CH-992-L CH-997-L CH-997-R CH-998-L CH-998-R D-30150 H-10090 H-12150 H-16030 H-16150".split(" "):return ["core_shell"]
	if family in "CH-753 CH-754 CH-755 CH-760 CH-761 D-08050 H-08012 OR-016 P-02012".split(" "):return ["chest"]
	if family in "CH-926 CH-932-B CH-954 CH-955 CH-956 CH-957-L CH-957-R CH-958 CH-961 CH-962 CH-964-L CH-964-R CH-965 CH-966 CH-969 CH-970-A CH-970-B CH-970-C CH-970-D CH-970-E CH-972 CH-973-A CH-973-C CH-973-D CH-973-E CH-974-B CH-976-L CH-976-R CH-977-E CH-977-F CH-977-G CH-977-H CH-978-E CH-978-G".split(" "):return ["booster_engines"]
	# One home per shared number, including the builds waiting in the deep aisles.
	if family in "CH-989-R CH-989-L CH-879-C".split(" "):return ["leg_drives"]
	if family in "CH-891-A CH-895-A CH-895-C CH-335-R CH-335-L CH-323-R CH-323-L CH-892-A CH-892-B CH-892-C CH-190 CH-982-R CH-984-R CH-858 CH-984-L CH-982-L".split(" "):return ["core_works"]
	if family in "CH-988-R CH-988-L CH-990-R CH-873-R CH-887-D CH-873-L CH-990-L CH-881-A CH-890-A CH-890-D CH-899-R CH-899-L CH-889-C CH-889-D CH-889-F".split(" "):return ["booster_engines"]
	if family in "CH-163 CH-165 CH-166 CH-164 CH-172 CH-173 CH-171 CH-174 CH-175 CH-176 CH-153 CH-170 CH-157 CH-155 CH-158 CH-167 CH-154 CH-168 CH-199 CH-185 CH-187 CH-186 CH-182 CH-188 CH-194 CH-192 CH-193 CH-193-F CH-191 CH-197 CH-151 R-120 CH-183".split(" "):return ["core_shell"]
	if family in "CH-328 CH-329 CH-332 CH-334 CH-340 CH-341 CH-342 CH-344 CH-346 CH-347 CH-348 CH-349-G CH-349-A CH-349-B CH-349-C CH-331 CH-333 CH-330 CH-349-E CH-349-F D-06022 L-08012 L-08030 L-08050 L-10025 L-10045 L-10060 L-10085 L-16090 CH-196 D-06036 P-02016".split(" "):return ["cockpit"]
	if family.begins_with("CH-3") and int(family.substr(3,3)) in range(321,350):return ["core_shell"]
	if family in "CH-987-R CH-987-L CH-868 CH-866 CH-879-G CH-879-H CH-879-J CH-871 CH-874 CH-876 CH-878-A CH-878-C CH-879-A CH-879-D CH-879-E CH-885-C CH-885-D CH-885-E CH-895-B".split(" "):return ["cockpit"]
	if family.begins_with("CH-8") and int(family.substr(3,3)) in [881,882,883,884,885,886,887,888,889,890,893,894] and family not in ["CH-885-B","CH-893-A"]:return ["cockpit"]
	if family.begins_with("CH-8") or family.begins_with("CH-48") or family.begins_with("CH-49") or family in "CH-759 CH-981-R CH-981-L CH-983-R CH-983-L CH-985-L CH-985-R CH-986-L CH-986-R D-40270 OR-010 H-24200 H-24300 N-10 OR-240".split(" "):return ["core_shell"]
	if family in SHARED:return ["fasteners"]
	if Core.data(Core.FINGER).parts.has(family.to_lower()):return ["legs"]
	# The chest's own screws, pins and seals stand with it, whatever their number starts with.
	if column_of(family).get("section","")=="chest":return ["chest"]
	if (family.begins_with("CH-7") or family.begins_with("CH-4") or family.begins_with("CH-5") or family in ["OR-150","H-06030","D-16080","D-20100","OR-050","R-25","H-10060","H-06060","H-12080"]) and Core.data(Core.CHEST).parts.has(family.to_lower()):return ["cockpit"]
	if Core.data(Core.BAND).parts.has(family.to_lower()):return ["core_works"]
	if Core.data(Core.PUMP).parts.has(family.to_lower()) or Core.data(Core.CHAMBER).parts.has(family.to_lower()) or Core.data(Core.THRUST).parts.has(family.to_lower()):return ["booster_engines"]
	if Core.data(Core.BELL).parts.has(family.to_lower()):return ["booster_bells"]
	# So do the calf engine's, in aisle 1.
	if (Core.data(Core.ENGINE).parts.has(family.to_lower()) or family=="H-16040") and not family.begins_with("LG-"):return ["leg_drives"]
	if family in ["H-24060","H-24120","S-12050"]:return PREFIX.FA
	if family in ["H-36090","H-24090","S-36140","S-24090"]:return PREFIX.LG
	return PREFIX.get(family.get_slice("-",0),[])

## The hall column that holds a family.
func column_of(family: String) -> Dictionary:
	for column in hall.columns+hall.end_bays:
		if family in column.families:return column
	return {}

## The dummy renderer cannot read back instance buffers. Check the inputs to
## each draw, including the atlas address and the quad in its bin's frame.
func _check_cards() -> void:
	var bad := []
	var sheets := {}
	for batch in game.find_children("Cards_*","MultiMeshInstance3D",true,false):
		var section := str(batch.name).trim_prefix("Cards_")
		var sheet: Texture2D = batch.material_override.get_shader_parameter("sheet")
		var mesh: MultiMesh = batch.multimesh
		var cards: Dictionary = game.storage.cards[section]
		if section in sheets or sheet.resource_path.get_file().get_basename()!=section or not mesh.use_custom_data or mesh.mesh.get_faces().size()!=6 or mesh.instance_count!=cards.size():
			bad.append(section)
		sheets[section] = true
		var used := {}
		var bounds := AABB(cards.values()[0].origin,Vector3.ZERO)
		for pose in cards.values():bounds = bounds.expand(pose.origin)
		for family in cards:
			if bounds.get_center().distance_to(cards[family].origin)+1.5+.3>=batch.visibility_range_end:
				bad.append(family+" cut off at 1.5 m")
			var uv: Color = game.storage.Signs.region(section,family,sheet)
			if used.has(uv) or uv.r+uv.b>1 or uv.g+uv.a>1:bad.append(family)
			used[uv] = true
	for kind in game.bins:
		var bin: Node3D = game.bins[kind]
		var section: String = bin.get_meta("section")
		if section in ["chest_racks","engine_hand_rack"]:continue   # chest_racks_test, frame_beams_test
		var family: String = game.model.definitions.parts[kind].family
		if not sheets.has(section) or not game.storage.cards[section].has(family):
			bad.append(family)
			continue
		var pose: Transform3D = bin.global_transform.affine_inverse()*game.storage.cards[section][family]
		var card: Rect2 = bin.get_meta("card")
		if Vector2(pose.origin.x,pose.origin.y).distance_to(card.get_center())>.001 or absf(pose.basis.x.length()-card.size.x)>.001 or pose.basis.z.z<.99 or pose.origin.z<.22:
			bad.append(family)
	expect(bad.is_empty(),"One printed quad per bin, right sheet, number, size and facing: "+str(bad.slice(0,8)))

var bridge_drawers := []

func stock() -> void:
	for bay in JSON.parse_string(FileAccess.get_file_as_string("res://assets/head/stand-bays.json")):
		if bay[0]=="foot_2":bridge_drawers.append(bay[3])
	_check_cards()
	var bins := {}
	var errors := []
	var scaled := []
	var obscured := []
	for node in game.storage.find_children("*","StaticBody3D",true,false):
		if not node.has_meta("bin_kind"):continue
		var kind: String = node.get_meta("bin_kind")
		var part: Dictionary = game.model.definitions.parts[kind]
		if node.get_meta("section") in ["chest_racks","engine_hand_rack"]:continue   # on the open floor: chest_racks_test, frame_beams_test
		var bay: Array = hall.end_bays.filter(func(c):return part.family in c.families)
		var allowed: Array = sections_of(part.family)
		var section: String = node.get_meta("section")
		# Compact cabinets and the hardware bank keep small hand parts in drawers
		# too; elsewhere a drawer holds exactly the pocket parts.
		var column: Dictionary = column_of(part.family)
		var drawer: bool = part.carry_class=="pocket" or column.get("type","") in ["c","m","d","h"] or part.family in SHARED
		# The chest's long pocket strips stand on a shelf; its small drawers have a cabinet of their own.
		# So do the calf engine's thin seals.
		if section in ["chest","cockpit","core_shell","booster_engines","booster_bells"] or (Core.data(Core.ENGINE).parts.has(kind) or Core.data(Core.CHEST).parts.has(kind)) and section!="fasteners":drawer = column.type in ["c","m","h"]
		if bins.has(kind) or game.bins.get(kind)!=node or section not in allowed:errors.append(kind)
		if node.get_meta("drawer")!=drawer or node.has_node("ShelfPart")==drawer or not node.has_meta("cabinet"):errors.append(kind+" drawer")
		var light := Lights._lamp_at(node)
		var size := (Lights.SHELF+Vector3(.016,.016,0))*light.basis.get_scale()
		var lamp := Rect2(Vector2(light.origin.x-size.x/2,light.origin.y-size.y/2),Vector2(size.x,size.y))
		var printed: Rect2 = node.get_meta("card")
		if printed.intersects(lamp):obscured.append(part.family)
		var aim: Vector3 = node.global_transform*Vector3(0,.13,.27)
		if not bay.is_empty():
			# Too tall for a shelf: upright in its bay on the end of the shelving, facing the hall's front.
			var stands_at: AABB = node.global_transform*node.get_node("ShelfPart").transform*node.get_node("ShelfPart").mesh.get_aabb()
			if not node.global_basis.z.is_equal_approx(Vector3.BACK) or stands_at.position.x<bay[0].x0 or stands_at.end.x>bay[0].x1 or stands_at.position.z<bay[0].z0 or stands_at.end.z>bay[0].z1 or absf(stands_at.position.y-.16)>.002:errors.append(kind+" outside its bay "+str(stands_at))
		elif section=="fasteners":
			var front: Vector3 = game.storage.aim_point(node)
			if not node.global_basis.z.is_equal_approx(Vector3.BACK) or absf(front.z-(hall.fasteners.z1-.03))>.001 or front.x<hall.fasteners.x0 or front.x>hall.fasteners.x1:errors.append(kind)
		else:
			var aisle: Dictionary = hall.sections.filter(func(a):return a.id==section).front()
			var inside: Vector3 = aim+node.global_basis.z*.1
			# A deep aisle's own bins go on behind the opening, where its end wall's stood.
			var deep: Array = hall.deep.filter(func(room):return room.aisle==section)
			var back: float = aisle.z0 if deep.is_empty() else deep[0].z0
			if inside.x<aisle.x0 or inside.x>aisle.x1 or inside.z<back or inside.z>aisle.z1:errors.append(kind)
		if not drawer:
			var prop: MeshInstance3D = node.get_node("ShelfPart")
			if not prop.global_basis.get_scale().is_equal_approx(Vector3.ONE):scaled.append(part.family)
			# A part with a detailed model (visual_models.gd) shows that mesh instead.
			if prop.mesh!=game.source[game.type_sources[kind]].mesh and not prop.has_meta("visual_model"):errors.append(kind)
			var bounds := drawn_box(prop,prop.transform)
			# A detailed model is true size; the PV-530 cap (0.55 m at its
			# thinnest) and the leg's service block (0.544 m) may overhang the
			# 0.54 m shelf by up to 1 cm.
			var half_depth: float = .281 if kind in ["pv-530-l","pv-530-r","lg-250-l"] and prop.has_meta("visual_model") else .271
			# The calf engine's bronze liner on its side is 0.574 m deep; its rack is 0.576.
			if kind=="lg-642":half_depth = .2871
			if bounds.position.z<-half_depth or bounds.end.z>half_depth:errors.append(kind+" deeper than its shelf")
		bins[kind] = true
	expect(obscured.is_empty(),"Every printed card clears its pick lamp: "+str(obscured.slice(0,8)))
	expect(scaled.is_empty(),"Every shelf and bay displays its full-size source mesh. Scaled parts "+str(scaled))
	# The orientation room's parts stay in its own rack; its hub starts on its bench.
	var room: Dictionary = layout.workshop.orientation
	var room_kinds: Array = game.type_sources.keys().filter(func(k):return game.model.definitions.parts[k].family in ["OR-100","OR-110","OR-120","H-12025"])
	var hall_kinds: Array = game.type_sources.keys().filter(func(k):return k not in room_kinds)
	# A coil's outer winding comes off the inner one's reel.
	hall_kinds = hall_kinds.filter(func(k):return not hall.same_stock.has(game.model.definitions.parts[k].family))
	# The chest's largest pieces stand on the open floor in the plan, with no place there yet.
	hall_kinds = hall_kinds.filter(func(k):return game.model.definitions.parts[k].family not in Core.data(Core.CHEST).floor)
	# The two crane-only wedges each start on three pads at the low bench.
	for i in [1,2]:
		var uid := "BP-156__%03d"%i
		expect(game.model.items[uid].location=="support:wedge_stand_%d"%i and not game.bins.has("bp-156"),
			uid+" occupies its own floor stand")
	hall_kinds.erase("bp-156")
	# The flares are the roots of their builds, on the same bed from the start.
	for i in [1,2]:expect(game.model.assemblies["booster_chamber_%d"%i].location=="support:chamber_bed_%d"%i and not game.bins.has("bp-157"),"flare %d stands on the low bed"%i)
	hall_kinds.erase("bp-157")
	expect(game.model.assemblies.socket_ball.location=="support:ball_cradle" and not game.bins.has("wg-12"),"the wooden ball rests on C1")
	hall_kinds.erase("wg-12")
	# The first thrust frame's joint flange is the root of its build and too wide for a shelf.
	expect(game.model.assemblies.booster_engine_1.location=="support:plate_rack_1" and not game.bins.has("bp-201"),"the joint flange leans in the plate rack")
	hall_kinds.erase("bp-201")
	expect(game.model.assemblies.booster_bell_1.location=="support:bell_neck_rack_1" and not game.bins.has("bp-251"),"The bell neck starts on the rear skid")
	expect(game.model.items["BP-256__001"].location=="support:bell_upper_rack_1" and not game.bins.has("bp-256"),"The upper ring starts beside the neck")
	expect(game.model.items["BP-267__001"].location=="support:bell_lower_rack_1" and not game.bins.has("bp-267"),"The lower ring starts on its own pad")
	for kind in ["bp-259","bp-260","bp-262","bp-263","bp-264","bp-265","bp-266","bp-268","bp-269","bp-270","bp-271","bp-272","bp-273","bp-274","bp-275","bp-276"]:
		var pieces: Array = Core.data(Core.BELL).items.filter(func(item):return item.kind==kind)
		expect(not pieces.is_empty() and pieces.size()==game.model.count_at(kind,"bin")
			and pieces.all(func(item):return game.model.items[item.instance_id].location=="bin")
			and game.bins[kind].get_meta("section")=="booster_bells",kind+" starts on its shelf in the bell aisle")
	hall_kinds.erase("bp-251")
	hall_kinds.erase("bp-256")
	hall_kinds.erase("bp-267")
	var supported := ["501","502","747","578-r","578-l","205","221","731","311","301","206","412"]
	for drawing in [101,102,103,111,112,113,201,202,203,204,211,212,401,402,403]:
		for side in ["r","l"]:supported.append(str(drawing)+"-"+side)
	for number in supported:
		var kind: String = "hd-"+number
		var copies := []
		for item in game.model.items.values():
			if item.kind==kind:copies.append(item.location)
		expect(copies==["support:head_"+number.replace("-","_")] and not game.bins.has(kind),kind+" starts on its head bench support")
		hall_kinds.erase(kind)
	# The bridge has a separate bench support for each copy, even for paired leads.
	for drawing in [701,702,703,705,723]:
		var kind := "hd-%d"%drawing
		var homes := ["support:head_%d_001"%drawing]
		if drawing!=701:homes.append("support:head_%d_002"%drawing)
		var copies := []
		for item in game.model.items.values():
			if item.kind==kind:copies.append(item.location)
		copies.sort()
		expect(copies==homes and not game.bins.has(kind),kind+" starts on its numbered supports")
		hall_kinds.erase(kind)
	expect(game.model.items["BP-212__001"].location=="support:plate_rack_2" and not game.bins.has("bp-212"),"and the base plate under it")
	hall_kinds.erase("bp-212")
	for beam in ["bp-208","bp-209","bp-231"]:
		expect(game.bins.has(beam) and game.bins[beam].get_meta("section")=="engine_hand_rack",beam+" lies on the beam rack")
		hall_kinds.erase(beam)
	# The neck's trestles and their shoes wait on the floor behind chest rack B1.
	for kind in ["wg-10","wg-11"]:
		expect(game.bins.has(kind) and game.bins[kind].global_position.z>22.0 and not bins.has(kind),kind+" waits behind the chest racks")
		hall_kinds.erase(kind)
	expect(bins.size()==hall_kinds.size() and hall_kinds.all(func(k):return bins.has(k)),"All stocked kinds have one physical location: missing "+str(hall_kinds.filter(func(k):return not bins.has(k))))
	var racked: Array = ["or-110","or-120","h-12025"].filter(func(k):return game.bins.has(k) and game.bins[k].global_position.x<room.annex.x1 and game.bins[k].get_parent().get_parent().name=="OrientationRack")
	expect(racked.size()==3 and room_kinds.all(func(k):return k in racked or k=="or-100"),"The orientation room's three stocked parts are in its own rack: "+str(racked))
	expect(errors.is_empty(),"Family, facing, section, label, count and drawer/shelf contract: "+str(errors))

## Everything a hip cylinder is built from stands in one place, at aisle 3's
## mouth: its parts' bins, each inside its own drawer or bay, and the six
## barrels upright on the deck kept for them (user, 2026-12-25: "a random set of
## PV parts along a wall").
func hip_cylinder_kit() -> void:
	var aisle: Dictionary = hall.sections.filter(func(a):return a.id=="hip_1").front()
	var wrong := []
	for slot in game.model.definitions.assemblies.hip_cylinder.slots.values():
		var kind: String = slot.get("accepts","")
		if kind=="pv-201" or kind.is_empty():continue
		var bin: Node3D = game.bins[kind]
		if bin.get_meta("section")!="hip_1" or bin.global_position.z<aisle.z1-2.6:wrong.append(kind)
		var prop: MeshInstance3D = bin.get_node_or_null("ShelfPart")
		if prop==null:continue
		var column := column_of(game.model.definitions.parts[kind].family)
		var stands: AABB = bin.global_transform*prop.transform*prop.mesh.get_aabb()
		var over: float = hall.decks[1]-.04 if column.type=="L" else hall.height-.05
		if stands.position.x<column.x0 or stands.end.x>column.x1 or stands.position.z<column.z0 or stands.end.z>column.z1 or stands.end.y>over:wrong.append(kind+" outside its place "+str(stands))
	var bay: Dictionary = hall.columns.filter(func(c):return "PV-201" in c.get("rests",{}).values()).front()
	var barrels: Array = game.leg_content.builds.filter(func(b):return b.definition=="hip_cylinder")
	for build in barrels:
		# Flange down: its foot is 99 mm under the base eye's centre.
		if bay.section!="hip_1" or bay.z0<aisle.z1-2.6 or absf(build.home[1]+.099-hall.decks[1])>.001 or build.home[2]-.1<bay.z0 or build.home[2]+.1>bay.z1:wrong.append(build.id)
	expect(wrong.is_empty() and barrels.size()==6,"The hip cylinders' whole kit stands together at aisle 3's mouth, each part inside its place: "+str(wrong))

## Each deep aisle's new half runs on 12.8 m under the hall's height limit,
## shelved end to end on both sides and across the end wall, its own name over
## it, and its empty bays drawn as shelving with their decks or drawers.
func deep_aisles() -> void:
	expect(hall.deep.map(func(room):return room.aisle)==["hip_2","foot_1","foot_2","hip_1","limbs_torso","head","booster_engines","booster_bells"],"Aisles 1 through 6, 8 and 9 are deep")
	for room in hall.deep:
		var front: Dictionary = hall.sections.filter(func(a):return a.id==room.aisle).front()
		var standalone: bool = room.aisle in ["booster_engines","booster_bells"]
		var half := front
		var start: float = front.z0
		if standalone:
			start = -9.05
			var number := 8 if room.aisle=="booster_engines" else 9
			expect(front.n==number and is_equal_approx(front.z1,start) and is_equal_approx(front.cx,18.275 if number==8 else 22.325) and is_equal_approx(front.z1-front.z0,12.0) and room.walls==["west" if number==8 else "east"],"Aisle %d starts behind staging with a wall on its outer edge"%number)
		else:
			half = hall.sections.filter(func(a):return a.id!=room.aisle and is_equal_approx(a.x0,front.x0)).front()
			expect(half.n==front.n and half.title!=front.title and is_equal_approx(half.z1,front.z0) and is_equal_approx(half.z1-half.z0,12.8),half.id+" goes on from aisle %d"%front.n)
		expect(is_equal_approx(room.z1-room.z0,12.8) and is_equal_approx(room.roof,3.4),half.id+" fills the low room")
		# The standalone racks end at the faces of the two rear roof posts.
		var rear: float = room.z0
		if standalone:
			expect(is_equal_approx(room.corner_posts,.6),half.id+" has 600 mm corner posts")
			rear += room.corner_posts
			expect(is_equal_approx(half.z0,rear),half.id+" bays reach the posts")
		for face in ["west","east"]:
			var side: float = room.x0+.3 if face=="west" else room.x1-.3
			var solid: Array = hall.units.filter(func(u):return u.x0<side and u.x1>side and u.z0<=rear+.001 and u.z1>=minf(room.z1,start)-.001)
			expect(solid.size()==1,half.id+" has shelving along the "+face+" side")
			if standalone and solid.size()==1:
				var unit: Dictionary = solid.front()
				var body := game.storage.get_node_or_null(unit.id) as StaticBody3D
				expect(is_equal_approx(unit.x0,side-.3) and is_equal_approx(unit.x1,side+.3) and is_equal_approx(unit.z0,rear) and is_equal_approx(unit.z1,start) and body!=null and body.get_child_count()>0,
					half.id+" "+face+" rack runs from the mouth flush to the post")
		# No stretch of blank wall between or after the bays.
		for side in [["x0",room.x0],["x1",room.x1]]:
			var run: Array = hall.columns.filter(func(c):return is_equal_approx(c[side[0]],side[1]) and c.z0<start-.01)
			run.sort_custom(func(a,b):return a.z1>b.z1)
			var at: float = start
			for column in run:
				if not is_equal_approx(column.z1,at):break
				at = column.z0
			expect(is_equal_approx(at,half.z0),half.id+"'s bays go on to the end wall, to %.2f"%at)
		var end: Array = hall.columns.filter(func(c):return c.section==half.id and c.face=="back")
		expect(is_equal_approx(end.reduce(func(sum,c):return sum+c.x1-c.x0,0.0),2.4),half.id+"'s end wall is shelved")
	fitted_bays()
	var long: Array = hall.columns.filter(func(c):return c.type=="X")
	expect(long.size()==6 and long.all(func(c):return is_equal_approx(c.x1-c.x0 if c.face=="back" else c.z1-c.z0,2.4)),"Six bays take parts up to 2.4 m")
	expect(long.any(func(c):return c.section=="legs" and c.face=="back" and c.families==["LG-260-A","LG-260-B"]),"the mirrored brackets share the end bay in Legs")

## Sheets, bars and lights that the shelf plan asks for in `sections`: a tall
## bay has one of each sheet and bar, a slotted bay a sheet between its places
## and a bar per shelf, and every upper shelf a light per 800 mm.
func _bay_plan(sections: Array) -> Dictionary:
	var plan := {"divider_166":0,"bar_80":0,"strip":0}
	for column in hall.columns:
		var kind: String = column.type
		if not column.section in sections or column.get("shared_deck",false) or hall.furniture.drawers.has(kind):continue
		var levels: Array = column.get("levels",hall.furniture.shelves.get(kind,[]))
		plan.divider_166+=levels.size()*(int(kind=="t")+maxi(hall.furniture.across.get(kind,[]).size()-1,0))
		if kind in ["t","T","f","g"]:plan.bar_80+=levels.size()
		var width: float = .8 if kind=="t" else column.x1-column.x0 if column.face in ["front","back"] else column.z1-column.z0
		if not column.get("arms",false):plan.strip+=levels.filter(func(level):return level>.8).size()*roundi(width/.8)
	return plan

## Check the authored opening itself, including the other half of a
## divided deck. Count all fronts, including blank holders, at their pitch.
func fitted_bays() -> void:
	var counts := {}
	expect(hall.furniture.sections.size()==hall.sections.size() and hall.sections.all(func(a):return a.id in hall.furniture.sections),"All sections fitted")
	for section in hall.furniture.sections+["fasteners","orientation"]:
		var group: Dictionary = game.storage.fittings[section]
		for model in group:
			var instances := []
			var shared: Mesh
			for run in game.storage.fitting_batches:
				if run.section!=section or run.model!=model:continue
				if shared==null:shared = run.full
				expect(run.batch.instance_count==run.poses.size() and run.full==shared and shared.get_surface_count()==1,
					section+" repeats "+model+" in one surface")
				instances.append_array(run.poses)
			if section in ["foot_2","core_works"]:counts[model] = counts.get(model,0)+instances.size()
			expect(instances.size()==group[model].size() and group[model].all(func(pose):return instances.has(pose)),section+" draws all "+model)
	expect(counts.bay_shell==55 and counts.upright==44 and counts.end_panel_60==4 and counts.end_panel_120==1,"Aisle 2 has three continuous runs of bays with closed ends "+str(counts))
	var panel: Mesh = game.storage.get_node("foot_2_end_panel_120").multimesh.mesh
	var end: AABB = game.storage.fittings.foot_2.end_panel_120.front()*panel.get_aabb()
	expect(end.get_center().is_equal_approx(Vector3(8.15,1.0675,-1.037)) and is_equal_approx(end.size.x,1.185),"One framed pressing spans the full paired end at the right of aisle 2")
	expect(counts.front_m==105 and counts.front_m2==10 and counts.front_c==60 and counts.front_d==20 and counts.front_h==60,"All five sizes of slate front, including spares")
	var planned := _bay_plan(["foot_2","core_works"])
	expect(["divider_166","bar_80","strip"].all(func(model):return counts.get(model,0)==planned[model]),
		"Tall bays divided and retained, upper shelves lit "+str(planned))
	var missing := []
	for column in hall.columns:
		expect(column.section in hall.furniture.sections,"Every bay fitted in "+column.section)
		var group: Dictionary = game.storage.fittings[column.section]
		var frame := Transform3D(Basis(Vector3.UP,game.storage.YAW[column.facing]),Vector3((column.x0+column.x1)/2,0,(column.z0+column.z1)/2))
		if column.face=="back":
			var aisle: Dictionary = hall.sections.filter(func(a):return a.id==column.section).front()
			for side in [-1,1]:
				if not column.get("left_end" if side<0 else "right_end",false):continue
				var x: float = (aisle.x0+column.x0)/2 if side<0 else (aisle.x1+column.x1)/2
				var face := Vector3(x,0,column.z1-.029)
				expect(group.end_panel_60.any(func(p):return p.origin.is_equal_approx(face)),column.section+" framed return at "+str(face))
		var tall: bool = column.type=="t"
		if tall:frame = frame.translated_local(Vector3.RIGHT*(-.2 if column.get("shared_deck",false) else .2))
		var wanted := {}
		if column.type in ["d","c","m","h"]:
			wanted["cabinet_"+column.type] = [Vector3.ZERO]
			if column.type=="d":
				wanted.front_d = [Vector3(0,.4,.245),Vector3(0,.8375,.245),Vector3(0,1.275,.245),Vector3(0,1.725,.245)]
			elif column.type=="c":
				wanted.front_c = []
				for i in 12:wanted.front_c.append(Vector3((i%2-.5)*.375,.3*(1+i/2),.245))
			elif column.type=="h":
				wanted.front_h = []
				for i in 60:wanted.front_h.append(Vector3((i%5-2)*.15,.225+.15*(i/5),.245))
			else:
				wanted.front_m2 = [Vector3(-.1875,.2625,.245),Vector3(.1875,.2625,.245)]
				wanted.front_m = []
				for i in 21:wanted.front_m.append(Vector3((i%3-1)*.25,1.8375-.225*(i/3),.245))
		elif tall:
			# Both columns describe the same deck. The keeper ends at its divider so
			# the hoist can draw the upright post out of the right half.
			var short_bar: bool = column.get("half_bar",false) or column.get("hoisted",false)
			wanted = {"deck_80":[Vector3.UP*.21],"divider_166":[Vector3.UP*.21],"bar_80":[Vector3(-.2 if short_bar else 0.0,.66,-.006)]}
			if column.get("hoisted",false):
				var bars: Array = group.bar_80.filter(func(p):return absf((frame.affine_inverse()*p.origin).x)<.4 and is_equal_approx((frame.affine_inverse()*p.origin).z,-.006))
				expect(bars.size()==1 and is_equal_approx(bars[0].basis.x.length(),.5),"Only the neighbouring half of the hoist bay has a keeper")
		elif column.type=="P":
			wanted = {"deck_160":[Vector3.UP*.21],"bar_160":[Vector3(0,.66,-.006)]}
			# The two liners lie on their sides, without a bar across them.
			if column.families[0] in ["LG-642","BP-255"]:wanted.erase("bar_160")
		elif column.type=="T":
			wanted = {"deck_80":[Vector3.UP*.21],"bar_80":[Vector3(0,.66,-.006)]}
		elif column.type in ["w","f","g"]:
			# Upright slots between sheets.
			wanted = {"deck_80":[Vector3.UP*.21],"divider_166":[]}
			if column.type=="w":wanted.deck_80.append(Vector3.UP*1.11)
			else:wanted.bar_80 = [Vector3(0,1.1,-.010)]
			for deck in wanted.deck_80:
				if column.type=="g":
					for i in 7:wanted.divider_166.append(deck+Vector3((i-3)*.0948,0,0))
				else:
					for i in 4:wanted.divider_166.append(deck+Vector3((i-1.5)*.152,0,0))
		elif column.type=="k":
			wanted = {"deck_80":[Vector3.UP*.21,Vector3.UP*.81,Vector3.UP*1.41],"divider_166":[Vector3.UP*.21,Vector3.UP*.81,Vector3.UP*1.41]}
		elif column.type=="l":
			wanted = {"deck_160":[Vector3.UP*.21,Vector3.UP*.64,Vector3.UP*1.07,Vector3.UP*1.5]}
		elif column.type=="R":
			wanted = {"rack_strip":[],"rack_arm":[]}
			for x in [-.8,0,.8]:
				wanted.rack_strip.append(Vector3(x,0,0))
				for y in [.21,.555,.9,1.245,1.59]:wanted.rack_arm.append(Vector3(x,y,-.273))
		elif "PV-540" in column.families or "PV-550" in column.families:
			wanted = {"rack_strip":[],"rack_arm":[]}
			for x in [-.8,0,.8]:
				wanted.rack_strip.append(Vector3(x,0,0))
				for y in [.33,1.13]:wanted.rack_arm.append(Vector3(x,y,-.273))
		else:
			var decks := [.21,.81,1.41] if column.type=="s" else [.21,1.11]
			var x := 0.0
			for family in column.families:
				match family:
					"FA-100-A":x = -.14
					"FA-101":
						x = -.16
						decks[0] = .24
					"FA-104-B":x = -.02
					"FA-301","FA-400","FA-300":decks[1] = .96
					"PV-111":decks[1] = 1.01
					"PV-521-L","PV-521-R":decks[1] = 1.30
					"PV-511":decks = [.21,.74]
					"LG-341","PV-203":decks[1] = 1.15
					"LG-510":decks[1] = .99
					"LG-330","PC-207":decks[2] = 1.35
					"LG-320-L","LG-325-L":decks[1] = 1.05
			if column.has("levels"):decks = column.levels
			var model: String = {"s":"deck_80","L":"deck_160","X":"deck_240"}[column.type]
			wanted[model] = []
			for y in decks:wanted[model].append(Vector3(x,y,0))
		if column.type not in ["c","d","m","h"]:
			var levels: Array = column.get("levels",hall.furniture.shelves[column.type])
			var across: Array = hall.furniture.across.get(column.type,[0.0])
			for i in column.families.size():
				if column.families[i]==null:continue
				var row: int = i/across.size()
				var bin: Node3D = game.bins[game.storage.by_family[column.families[i]]]
				var part: MeshInstance3D = bin.get_node("ShelfPart")
				var box := drawn_box(part,bin.transform*part.transform)
				var ceiling: float = levels[row+1]-.06 if row+1<levels.size() else 3.2 if column.get("open_top",false) else 1.95
				var span: float = column.x1-column.x0 if column.face=="back" else column.z1-column.z0
				span = column.get("span",span)
				if across.size()>1:span = across[1]-across[0]
				var dx: float = column.get("deck_x",0)+across[i%across.size()]
				var right := dx+span/2-.0025
				if column.families[i] in ["FA-100-A","FA-100-B"]:
					expect(column.rail_end and is_equal_approx(snappedf(box.end.x,.001),1.062),"Long tips through the relieved end")
					right = 1.062
				expect(absf(box.position.y-levels[row])<.001 and box.end.y<=ceiling and box.position.x>=dx-span/2+.0025 and box.end.x<=right and box.size.z<=.576,
					column.families[i]+" rests clear of the next lip, web and cap "+str(box))
		for model in wanted:
			for point in wanted[model]:
				if not group[model].any(func(p):return p.origin.is_equal_approx(frame*point)):
					missing.append([model,frame*point])
	expect(missing.is_empty(),"Every occupied and empty bay has its fittings at the right places "+str(missing.slice(0,4)))

## Every hand part stocked in the hall goes under the aisle signs and into the
## deep aisles in the hands, from level to 20 degrees up; the longest, however
## the player looks.
func carried_clear() -> void:
	var clear: float = hall.header[0]
	for room in hall.deep:clear = minf(clear,room.roof)
	var tops := {}
	for kind in game.bins:
		var part: Dictionary = game.model.definitions.parts[kind]
		if part.carry_class=="pocket":continue
		# A build's first piece (a bare coil's tube) waits on the rack, not here.
		if game.model.count_at(kind,"bin")==0:continue
		game._spawn_loose(game.model.find_item(kind,"bin"),true)
		var body: WorkshopPart = game.loose.values()[-1]
		game.loose.erase(body.uid)
		var profile: Dictionary = part.get("handling",{}).duplicate()
		profile.basis = Basis.from_euler(AssemblyRuntime.vec(profile.get("rotation_degrees",[0,0,0]))*PI/180.0)
		var held: AABB = Transform3D(profile.basis,SolidHandling.carry_offset(body,Basis.IDENTITY,profile))*SolidHandling.bounds(body)
		var top := 0.0
		for i in 8:
			for up in ([0,5,10,15,20,30,45,60,75] if part.family=="LG-512" else [0,5,10,15,20]):top = maxf(top,(Basis(Vector3.RIGHT,deg_to_rad(up))*held.get_endpoint(i)).y)
		tops[part.family] = game.camera.position.y+top
		body.free()
	var high: Array = tops.keys().filter(func(family):return tops[family]>=clear)
	expect(tops.size()>40 and high.is_empty(),"%d hand parts pass under the signs and the deep aisles' roof at %.2f m; LG-512 to %.2f %s"%[tops.size(),clear,tops["LG-512"],str(high)])

## The hardware bank keeps exactly what sections share, each in a drawer its whole
## stock fits, and no other cabinet has it too.
func hardware_stock() -> void:
	var sizes := {}
	var tight := []
	for drawer in hall.fasteners.drawers:
		sizes[drawer.size] = sizes.get(drawer.size,0)+1
		if drawer.family==null:continue
		var kind: String = game.storage.by_family[drawer.family]
		var clear: Array = hall.fasteners.clear[drawer.size].duplicate()
		var uid: String = game.type_sources[kind]
		if not game.source.has(uid):LegSourceGeometry.add_sources(game.source,{"sources":{uid:game.leg_content.sources[uid]}})
		var piece: Vector3 = game.source[uid].mesh.get_aabb().size
		var stocked: int = game.model.count_at(kind,"bin")
		var room: float = clear.reduce(func(a,b):return a*b,.85) # 15% left over the pile
		clear.sort()
		var sides := [piece.x,piece.y,piece.z];sides.sort()
		if stocked==0 or stocked*piece.x*piece.y*piece.z>room or range(3).any(func(i):return sides[i]>clear[i]):tight.append("%s x%d"%[drawer.family,stocked])
	# All sources, including the chest. The supplied lower calf engine
	# already carries two of the M6 screws and five of the M8 screws.
	var loose := {"h-06016":58+81-2+4+8,"h-08025":72+32-5+6}
	# Count the joints on each playable bell independently of drawer stock.
	# A tube bank takes one M8 screw, a lip segment takes three.
	var bells := Core.data(Core.BELL)
	for bell in bells.parents:
		for slot in bells.assemblies[bell.definition].slots.values():
			match slot.get("accepts"):
				"bp-262":loose["h-08025"] += 1
				"bp-275":loose["h-08025"] += 3
	for screw in loose:
		var total: int = game.model.count_at(screw,"bin")
		expect(total==loose[screw],"%s includes both engines, pumps, screw rings, chambers, shoulder motors, thrust frame, cameras, chest and bells in the shared drawer: %d"%[screw,total])
	var kept: Array = hall.fasteners.drawers.map(func(d):return d.family).filter(func(f):return f!=null)
	kept.sort()
	expect(kept==SHARED and SHARED.all(func(f):return column_of(f).is_empty()),"The bank is the one home of the shared fasteners: "+str(kept))
	var bank: Dictionary = game.storage.fittings.fasteners
	expect(bank.bank_body.size()==1 and bank.front_b1.size()==4 and bank.front_b2.size()==20 and bank.front_b3.size()==48,"All 72 bank fronts, including spares")
	expect(sizes=={"large":4,"medium":20,"small":48},"The bank has drawers of three sizes: "+str(sizes))
	expect(tight.is_empty(),"Every shared fastener's whole stock fits its drawer: "+str(tight))

## Every drawer of a full bank (the empty ones stocked with other parts
## for this) is taken by looking at its front, at the middle and near two
## corners, standing and crouched, from 1.2 m in front of it to 2 m off.
func hardware_aim() -> void:
	var bank: Dictionary = hall.fasteners.duplicate(true)
	var used: Array = bank.drawers.map(func(d):return d.family)
	var spare: Array = game.bins.keys().filter(func(k):return game.model.count_at(k,"bin")>0 and game.model.definitions.parts[k].family not in used).map(func(k):return game.model.definitions.parts[k].family)
	for drawer in bank.drawers:
		if drawer.family==null:drawer.family = spare.pop_front()
	game.storage.get_node("HardwareBank").free()
	game.bins = {}
	game.storage._hardware_bank(bank)
	await frames(2)
	# The picture, the number and the name lie on their own front, clear of each other.
	var spilled := []
	for drawer in bank.drawers:
		var bin: Node3D = game.bins[game.storage.by_family[drawer.family]]
		var card: Rect2 = bin.get_meta("card")
		var front := Rect2(-drawer.w/2,-drawer.h/2+.016,drawer.w,drawer.h-.016)
		if not front.encloses(card):spilled.append("%s %s %s"%[drawer.size,drawer.family,card])
	expect(spilled.is_empty(),"Every bank drawer's picture and lettering fit its front: "+str(spilled.slice(0,6)))
	var missed := []
	var looks := 0
	for crouched in [false,true]:
		game.crouched = crouched
		game.camera.position.y = .93 if crouched else 1.63
		for drawer in bank.drawers:
			var kind: String = game.storage.by_family[drawer.family]
			var front: Vector3 = game.storage.aim_point(game.bins[kind])
			for far in [false,true]:
				# On the bank's centre line: 1.2 m off the front, then the eye 2 m from it.
				var x: float = (bank.x0+bank.x1)/2
				var z := 1.2
				if far:z = maxf(z,sqrt(4.0-pow(game.camera.position.y-front.y,2)-pow(x-front.x,2)))
				game.automation.place_player(Vector3(x,.01,front.z+z))
				for corner in [Vector2.ZERO,Vector2(.45,.45),Vector2(-.45,-.45)]:
					game.automation.look_at_point(front+Vector3(corner.x*drawer.w,corner.y*drawer.h,0))
					game._update_target()
					looks += 1
					if game.target.get("kind","")!=kind or game.targeting.offered_key!="E":missed.append("%s %s at (%.2f, %.2f), %s, %s, %s"%[drawer.size,drawer.family,drawer.x,drawer.y,"crouched" if crouched else "standing","far" if far else "near",str(corner)])
	expect(looks==72*2*2*3 and missed.is_empty(),"Every drawer of the full bank is taken by looking at its front: %d of %d looks missed %s"%[missed.size(),looks,str(missed.slice(0,4))])
	# A build standing in front keeps the aim wherever it is looked at, near its
	# edges too, over the drawers it hides.
	game.crouched = false
	game.camera.position.y = 1.63
	var build: WorkshopPart = game.bodies.roll_drive
	var size: AABB = SolidHandling.bounds(build)
	build.global_transform = Transform3D(Basis.IDENTITY,Vector3((bank.x0+bank.x1)/2,1.2,bank.z1+.45)-size.get_center())
	game.automation.place_player(Vector3((bank.x0+bank.x1)/2,.01,bank.z1+1.6))
	await frames(2)
	var stolen := []
	var hidden := 0
	for x in range(-4,5):
		for y in range(-4,5):
			var point := build.global_transform*(size.get_center()+Vector3(x*size.size.x,y*size.size.y,0)*.12)
			game.automation.look_at_point(point)
			var eye: Vector3 = game.camera.global_position
			var ray := PhysicsRayQueryParameters3D.create(eye,eye+(point-eye).normalized()*3,game.WORLD_MASK,[game.player.get_rid()])
			if game.get_world_3d().direct_space_state.intersect_ray(ray).get("collider")!=build:continue
			hidden += 1
			game._update_target()
			if game.target.get("build","")!="roll_drive" or game.targeting.offered_key!="E":stolen.append("(%d, %d) %s"%[x,y,str(game.target.get("kind",game.target.get("type","none")))])
	build.global_position.y -= 5
	expect(hidden>20 and stolen.is_empty(),"The roll actuator in front of the full bank keeps the aim: %d of %d looks lost %s"%[stolen.size(),hidden,str(stolen.slice(0,6))])
	# So does a control, out to its edge, with the drawers in plain sight past it.
	build.global_position.y -= 5
	await frames(2)
	var control := Dial.new()
	control.game = game;control.equipment_id = "dial"
	game.add_child(control)
	var at := Vector3((bank.x0+bank.x1)/2,1.2,bank.z1+.6)
	control.entry = control.control_entry(game.stations.prep4,"dial","Dial",.078,{"point":at})
	game.equipment.register(control)
	var dial: Dictionary = control.entry
	var lost := []
	for turn in 8:
		for out in [0.0,.5,.9]:
			game.automation.look_at_point(dial.point+Vector3(cos(turn*PI/4),sin(turn*PI/4),0)*out*dial.radius)
			game._update_target()
			if game.target.get("action","")!="dial":lost.append("%d, %.1f: %s"%[turn,out,str(game.target.get("kind",game.target.get("type","none")))])
	expect(lost.is_empty(),"A control in front of the bank keeps the aim out to its edge: "+str(lost))
	control.entry.point = Vector3.DOWN*50

## The drawn part's faces cut down to a box in `frame`: what of the part is in it.
func inside(prop: MeshInstance3D, frame: Transform3D, box: AABB) -> PackedVector3Array:
	var found := PackedVector3Array()
	var sides: Array[Plane] = []
	for axis in 3:
		var way := Vector3.ZERO;way[axis] = 1
		sides.append(Plane(way,box.end[axis]));sides.append(Plane(-way,-box.position[axis]))
	var points: PackedVector3Array = frame.affine_inverse()*prop.global_transform*prop.mesh.get_faces()
	for i in range(0,points.size(),3):
		var piece := points.slice(i,i+3)
		for side in sides:
			if not piece.is_empty():piece = Geometry3D.clip_polygon(piece,side)
		found.append_array(piece)
	return found

## Every rail a part leans on is over its deck, and the part touches its face and isn't in it: rubber
## 5 mm thick, upright behind a part that leans 6 to 10 degrees. And nothing in a panel rack is in its bars.
func rails() -> void:
	# The shin harness and the core's PC-215 aren't flat behind: their rails stand further off.
	const HOLLOW := ["lg-512","pc-215"]
	var wrong := []
	var seen := 0
	for kind in game.bins:
		var bin: Node3D = game.bins[kind]
		if not bin.has_node("ShelfPart"):continue
		for rail in [bin.get_node_or_null("PanelRail"),bin.get_node_or_null("LeanRail")]:
			if rail==null:continue
			seen += 1
			var panel: bool = rail.name=="PanelRail"
			var face: Transform3D = rail.global_transform*(Transform3D(Basis(Vector3.UP,PI),Vector3.FORWARD*.02) if panel else Transform3D.IDENTITY)
			var half := Vector2(rail.get_meta("width")/2,.03 if panel else .015)
			var gap := INF
			for point in inside(bin.get_node("ShelfPart"),face,AABB(Vector3(-half.x,-half.y,-.6),Vector3(half.x*2,half.y*2,1.2))):gap = minf(gap,point.z)
			if gap<-.0026 or gap>(.13 if kind in HOLLOW else .005) or bin.to_local(face.origin).y<half.y:wrong.append("%s %s: %.1f mm off, %.0f mm up"%[kind,rail.name,gap*1000,bin.to_local(face.origin).y*1000])
	expect(seen>40 and wrong.is_empty(),"All %d rails parts lean on are over their decks, touching the part and not in it: %s"%[seen,str(wrong)])
	var cut := []
	for family in ["PD-100-A","PV-520","LG-441","LG-455-B","LG-642","BP-151","BP-255","OR-898","OR-884","OR-1050","BP-257","BP-258","BP-259","BP-260","BP-261"]:
		var prop: MeshInstance3D = game.bins[game.storage.by_family[family]].get_node("ShelfPart")
		var around: AABB = prop.global_transform*prop.mesh.get_aabb()
		for batch in game.storage.fitting_batches:
			if batch.model not in ["steel","bar_160"]:continue
			for pose: Transform3D in batch.poses:
				var box: AABB = batch.full.get_aabb()
				if around.intersects(pose*box) and inside(prop,pose,box.grow(-.003)).size()>0:cut.append("%s in a bar at %s"%[family,str(pose.origin)])
	expect(cut.is_empty(),"The panel racks' bars pass clear of what stands in them: "+str(cut))

func panel_racks() -> void:
	# Two identical levelled rings on a single low deck. Only the rear
	# copy touches the leaning rail, with the front one clear of the lip.
	var rings: Node3D = game.bins["bp-151"]
	var back: MeshInstance3D = rings.get_node("ShelfPart")
	var rbox := drawn_box(back,back.transform)
	var spacing: float = Core.data(Core.CHAMBER).builds[0].home_forward
	var depth := 0.0
	var normal := Basis(Vector3.RIGHT,deg_to_rad(-96))*Vector3.UP
	for v in back.mesh.get_faces():
		var p: Vector3 = back.basis*v
		depth = maxf(depth,absf(p.dot(normal)))
	expect(absf(rbox.position.y)<.0001 and rbox.position.z>-.288 and rbox.end.z+spacing<.25 and
		2*depth<spacing*absf(normal.z) and rings.has_node("LeanRail"),
		"Both BP-151 rings clear each other and the front lip at 6 degrees: %s front %.5f + %.5f, thickness %.5f, rail %s"%[rbox,rbox.end.z,spacing,2*depth,rings.has_node("LeanRail")])
	# Each on its column's low deck, at the column's centre.
	var locations := {}
	for family in ["PD-100-A","PD-100-B","PV-520"]:
		var column: Dictionary = column_of(family)
		locations[family] = Vector3((column.x0+column.x1)/2,.21,(column.z0+column.z1)/2)
	expect(game.storage.find_children("PanelRail","MeshInstance3D",true,false).size()==3,"Rails on the front pauldron panel, centre skirt and shin harness")
	for family in locations:
		var bin: Node3D = game.bins[game.storage.by_family[family]]
		var rail: MeshInstance3D = bin.get_node_or_null("PanelRail")
		var panel: bool = family in ["PD-100-A","PV-520"]
		expect(bin.global_position.is_equal_approx(locations[family]) and is_instance_valid(rail)==panel,family+" has the assigned low deck and aisle position")
		if not panel or not rail:continue
		var prop: MeshInstance3D = bin.get_node("ShelfPart")
		var bounds := prop.transform*prop.mesh.get_aabb()
		var lean := rad_to_deg(acos(clampf(prop.basis.y.y,-1,1)))
		var rear := prop.mesh.get_aabb().end.z
		var support := (prop.transform.affine_inverse()*rail.transform)*rail.mesh.get_aabb()
		var bottom := INF
		for vertex in prop.mesh.get_faces():
			bottom = minf(bottom,(prop.transform*vertex).y)
		var mid_deck := bin.get_parent().get_children().any(func(node):return node is MeshInstance3D and absf(node.position.y-1.15)<.05)
		expect(is_zero_approx(bottom) and not mid_deck and is_equal_approx(support.size.x,1.595) and is_equal_approx(support.position.z,rear),family+" rests against a rail with no mid deck")
		expect(lean>=8 and lean<=10 and prop.basis.y.z<0 and -prop.basis.z.z>.98 and
			bounds.size.x<1.595 and bin.position.y+bounds.end.y<2.1,
			"%s faces the aisle at %.1f degrees with top at %.3f m"%[family,lean,bin.position.y+bounds.end.y])

func distance_to_box(point: Vector3, box: AABB) -> float:
	return point.distance_to(point.clamp(box.position,box.end))

## The box round a mesh; a part lying tilted on its shelf (part_storage.gd _display) by its own points.
func drawn_box(node: MeshInstance3D, at: Transform3D) -> AABB:
	if node.name!="ShelfPart" or fmod(node.rotation_degrees.x,90.0)==0 and fmod(node.rotation_degrees.z,90.0)==0:return at*node.mesh.get_aabb()
	var points: PackedVector3Array = at*node.mesh.get_faces()
	var box := AABB(points[0],Vector3.ZERO)
	for point in points:box = box.expand(point)
	return box

func geometry() -> void:
	for bench in hall.benches:
		var frame = game.get_node(bench.id)
		var visual: MeshInstance3D = frame.find_children("*","MeshInstance3D",true,false).front()
		var orange := false
		for surface in visual.mesh.get_surface_count():
			var paint: StandardMaterial3D = visual.get_active_material(surface)
			var color := paint.albedo_color
			if color.r > .85 and color.g > .25 and color.g < .65 and color.b < .25:
				orange = true
		expect(orange,bench.id+" exports the safety orange finish")
		var actual: AABB = visual.global_transform*visual.mesh.get_aabb()
		var authored := AABB(Vector3(bench.x0,0,bench.z0),Vector3(bench.x1-bench.x0,bench.top,bench.z1-bench.z0))
		expect(actual.is_equal_approx(authored),bench.id+" mesh fits its footprint and support height")
	var errors := []
	var obstacles: Array[AABB] = []
	for parent in [game.storage,game.get_node("bench_1"),game.get_node("bench_2"),stands]:
		for node in parent.find_children("*","Node3D",true,false):
			# The orientation room's stands sit on its raised floor, outside the hall.
			if node.global_position.x<layout.workshop.orientation.annex.x1:continue
			var box: AABB
			if node is MeshInstance3D:box = drawn_box(node,node.global_transform)
			elif node is CollisionShape3D:box = node.global_transform*node.shape.get_debug_mesh().get_aabb()
			else:continue
			# Stock and shelving stay under 3.2 m; only the aisle signs over them hang
			# higher, to be out of a carried part's way (carried_clear).
			var over_aisle: bool = box.position.y>hall.height-.001 and box.end.y<hall.header[1]+.001 and hall.sections.any(func(s):return absf(box.get_center().z-s.get("sign_z",s.z1)+.04)<.05)
			if box.end.y>3.2001 and not over_aisle:errors.append(node.get_path())
			for station in game.stations.values():
				if distance_to_box(station.global_position,box)<.54999:errors.append(node.get_path())
			obstacles.append(box)
	for run in game.storage.fitting_batches:
		if run.section=="orientation":continue
		for pose in run.poses:
			var box: AABB = pose*run.full.get_aabb()
			if box.end.y>3.2001 or game.stations.values().any(func(station):return distance_to_box(station.global_position,box)<.54999):errors.append(run.model+" "+str(box))
			obstacles.append(box)
	expect(errors.is_empty(),"All hall meshes and solids but the aisle signs respect 3.2 m height, and all the stand spheres: "+str(errors))
	for aisle in hall.sections:
		var region := AABB(Vector3(aisle.x0,.02,aisle.z0),Vector3(aisle.x1-aisle.x0,2.36,aisle.z1-aisle.z0)).grow(-.0001)
		expect(aisle.x1-aisle.x0>=WIDTH-.0001 and not obstacles.any(func(box):return box.intersects(region)),aisle.id+" has its full clear width")
	for id in ["left_pauldron","right_pauldron"]:
		var task: Dictionary = layout.crane.tasks[id]
		var stand: Dictionary = hall.stands.filter(func(s):return s.id==id+"_store").front()
		var at := Vector3(stand.x,1.45,stand.z)
		var record: Dictionary = game.config.parents.filter(func(p):return p.id==id).front()
		var correct := AssemblyRuntime.vec(record.home).is_equal_approx(at) and AssemblyRuntime.vec(task.source_pose.position).is_equal_approx(at)
		var supports := 0
		for solid in layout.workshop.solids:
			if not solid.id.begins_with(id+"_store_"):continue
			supports += 1
			correct = correct and is_equal_approx(solid.position[0],at.x+(-.575 if id=="left_pauldron" else .575)) and is_equal_approx(absf(solid.position[2]-at.z),.43)
		expect(correct and supports==4 and AssemblyRuntime.vec(task.route_positions[0]).is_equal_approx(at) and AssemblyRuntime.vec(task.route_positions[1]).is_equal_approx(Vector3(at.x,18.7,at.z)),id+" home, posts, saddles, source and lift agree")
		# Conservative swept boxes include the two spreader ends and cables.
		var clear := true
		for i in task.route_positions.size()-1:
			var a := AssemblyRuntime.vec(task.route_positions[i])
			var sweep := AABB(a,Vector3.ZERO).expand(AssemblyRuntime.vec(task.route_positions[i+1])).grow(task.sweep_radius)
			if obstacles.any(func(box):return box.intersects(sweep)):clear = false
		expect(clear and is_equal_approx(task.sweep_radius,1.2),id+" route clears hall and benches")

func builds() -> void:
	# Each from its bench's west and north edges (author_pitch_actuator.py, author_foot_build.py).
	var on_bench := func(id: String, dx: float, dz: float) -> Vector2:
		var b: Dictionary = hall.benches.filter(func(b):return b.id==id).front()
		return Vector2(b.x0+dx,b.z0+dz)
	var homes := {"pitch":on_bench.call("bench_2",2.35,.3),"roll_drive":on_bench.call("bench_3",1.3,.4),"toe_drive":on_bench.call("bench_4",1.3,.4),"junction_box":on_bench.call("bench_3",2.42,.18)}
	expect(hall.starts.size()==4,"The pitch motor and the foot bench interludes start on benches")
	for start in hall.starts:
		var bench: Dictionary = hall.benches.filter(func(b):return start.x>b.x0 and start.x<b.x1 and start.z>b.z0 and start.z<b.z1).front()
		var body: WorkshopPart = game.bodies[start.build]
		var root_mesh: MeshInstance3D = body.get_child(0)
		var visual := root_mesh.global_transform*root_mesh.mesh.get_aabb()
		var box := visual.merge(body.global_transform*SolidHandling.bounds(body))
		var center := Vector2(root_mesh.global_position.x,root_mesh.global_position.z)
		expect(Vector2(start.x,start.z).is_equal_approx(homes[start.build]) and center.distance_to(homes[start.build])<.005 and
			absf(visual.position.y-bench.top)<.005 and box.position.x>bench.x0 and box.end.x<bench.x1 and
			box.position.z>bench.z0 and box.end.z<bench.z1,start.build+" rests wholly on the correct worktop")
		var clear := true
		for parent in [stands,game.get_node(bench.id)]:
			for node in parent.find_children("*","CollisionShape3D",true,false):
				var obstacle: AABB = node.global_transform*node.shape.get_debug_mesh().get_aabb()
				if obstacle.end.y>bench.top+.001 and box.intersects(obstacle):clear = false
		var nearest := INF
		for id in game.stations:
			nearest = minf(nearest,distance_to_box(game.stations[id].global_position,box))
		expect(clear and nearest>.55,
			"%s clears the stands and controls, %.3f m from station centre"%[start.build,nearest])
		var radius := 0.0
		var recipe := game.runtime.definition(start.build)
		for sid in recipe.slots:
			var mesh: Mesh = game.source[recipe.slots[sid].pose_source].mesh
			var pose := game.runtime.local_slot_pose(start.build,sid)
			for surface in mesh.get_surface_count():
				for vertex in mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]:
					radius = maxf(radius,(pose*vertex).length())
		expect(radius>0 and radius<=.55,"%s finished mesh radius %.5f m"%[start.build,radius])

func button(pressed: bool, twice := false, index := MOUSE_BUTTON_LEFT) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = index
	event.pressed = pressed
	event.double_click = twice
	game.handle_desktop_input(event)

func aim(at: Vector3, distance := 1.1) -> void:
	game.automation.place_player(Vector3(at.x,.01,at.z+distance))
	game.automation.look_at_point(at)
	game._update_target()

func collect_from_shelf(family: String, uid: String) -> void:
	var kind: String = game.storage.by_family[family]
	var bin: Node3D = game.bins[kind]
	var point := bin.global_transform*Vector3(0,.13,.27)
	game.automation.place_player(Vector3(point.x,.01,point.z)+bin.global_basis.z*1.25)
	game.automation.look_at_point(point)
	game._update_target()
	var driver := PlayerDriver.new(game)
	driver.tap(KEY_E)
	var part: WorkshopPart = game.components.held_body
	expect(is_instance_valid(part) and part.uid==uid and not bin.get_node("ShelfPart").visible,"Collect "+family+" and hide its last copy: %s, target %s"%[str(game.model.held_item()),str(game.target)])
	if not is_instance_valid(part):return
	var box := bin.global_transform.affine_inverse()*part.global_transform*SolidHandling.bounds(part)
	expect(box.position.z>.3,"Carried geometry starts on the aisle side")
	game.components.drop(true)
	expect(bin.get_node("ShelfPart").visible and game.model.count_at(kind,"bin")==1,"Returning "+family+" refreshes prop and count")

func collect_and_hang() -> void:
	var drawer: Node3D = game.bins["w-12"]
	var stocked: int = game.model.count_at("w-12","bin")
	var point: Vector3 = game.storage.aim_point(drawer)
	var front: Vector3 = point+drawer.global_basis.z*1.0
	game.automation.place_player(Vector3(front.x,.01,front.z))
	game.automation.look_at_point(point)
	game._update_target()
	var driver := PlayerDriver.new(game)
	driver.tap(KEY_E)
	expect(game.selected_kind=="w-12" and game.model.count_at("w-12","bin")<stocked,"A fastener drawer stocks a pocket from its stock")
	aim(game.bodies.roll_drive.global_position,1.5)
	driver.tap(KEY_E)
	expect(game.held_build()=="roll_drive","Desktop pickup selects the loose roll actuator")
	var station: Node3D = game.stations.prep7
	aim(station.global_position,1.5)
	for i in 10:game.apply_carry_intent(game.bodies.roll_drive,1.0/60)
	game._update_target()
	button(true)
	button(false)
	expect(game.model.assemblies.roll_drive.location=="station:prep7","Ordinary left click suspends the actuator at stand E, beside the foot jig")
	# Its drive cartridge first (a hand part), then the first washer through the preview.
	game.automation.fill("roll_drive",1)
	var slot := "W-12__1001"  # BR01's first washer (FA-02 roll motor stack)
	aim(game.components.slot_point("roll_drive",slot),1.3)
	button(true)
	button(false)
	expect(not game.model.assemblies.roll_drive.slots[slot].is_empty(),"Fit a washer on the workbench through the preview")
	expect(game.model.integrity_errors().is_empty(),"Fitting on a bench preserves ownership")
	for index in AssemblyModel.POCKET_SLOTS:game.model.clear_pocket(index)

func finished_builds() -> void:
	for id in ["roll_drive","toe_drive","pitch"]:
		if id!="roll_drive":game.automation.suspend_at_station(id,"prep9" if id=="toe_drive" else "prep3")
		game.automation.fill(id)
		var body: WorkshopPart = game.bodies[id]
		var fits := SolidHandling.fits_station(body,game.stations.prep)
		expect(game.build_prepared(id) and fits,"%s completed collision sweep radius %.5f m prepared %s fits %s"%[id,body.get_meta("sweep_radius",0.0),game.build_prepared(id),fits])

func recover_motor() -> void:
	var motor: WorkshopPart = game.bodies.pitch
	motor.global_transform = Transform3D(Basis.IDENTITY,Vector3.DOWN*4)
	motor.angular_velocity = Vector3.ONE
	game.components.place_at_home("pitch")
	var root_mesh: MeshInstance3D = motor.get_child(0)
	expect(root_mesh.global_position.distance_to(game.home_position("pitch"))<.005 and
		absf((root_mesh.global_transform*root_mesh.mesh.get_aabb()).position.y-.8)<.005 and
		motor.angular_velocity.is_zero_approx(),"Recovered motor returns flat to its workbench")

func key(pressed: bool, code := KEY_R) -> void:
	var event := InputEventKey.new()
	event.physical_keycode = code
	event.pressed = pressed
	game.handle_desktop_input(event)

func turned_by_hand() -> void:
	expect(game.stations.keys().filter(func(id):return id.begins_with("prep"))==["prep","prep2","prep3","prep4","prep7","prep8","prep9","prep10","prep5","prep6"] and stands.controls().is_empty(),"Eight Foot Bay stands and the orientation room's two, with no controls of their own")
	var station: Node3D = game.stations.prep4
	expect(game.automation.suspend_at_station("junction_box","prep4").is_empty(),"The junction box fits the fourth stand")
	var pad: WorkshopPart = game.bodies.junction_box
	var input := InputEventMouseMotion.new()
	input.relative = Vector2(40,-30)
	stands.set_pose("prep4",Basis.IDENTITY)
	aim(station.global_position,3.1)
	key(true)
	expect(game.desktop_input.turning().is_empty(),"R can't grab distant work")
	key(false)
	aim(station.global_position)
	var blocker := StaticBody3D.new()
	game.add_child(blocker)
	blocker.position = game.camera.global_position.lerp(station.global_position,.5)
	var wall := CollisionShape3D.new()
	wall.shape = BoxShape3D.new()
	wall.shape.size = Vector3(.4,.4,.05)
	blocker.add_child(wall)
	blocker.force_update_transform()
	key(true)
	expect(game.desktop_input.turning().is_empty(),"nor work behind another solid")
	key(false)
	blocker.free()
	aim(station.global_position)
	var view: Basis = game.camera.global_basis
	key(true)
	expect(game.desktop_input.turning()=="prep4","R takes the suspended pad in hand")
	game.desktop_input.physics(.3)
	expect(game.camera.global_basis.is_equal_approx(view) and station.basis.is_equal_approx(game.PREP_BASIS),"held without moving, nothing moves")
	game.handle_desktop_input(input)
	var pose := Basis(view.x,-30*stands.SPEED)*Basis(view.y,40*stands.SPEED)*game.PREP_BASIS
	expect(station.basis.is_equal_approx(pose) and game.camera.global_basis.is_equal_approx(view),"the mouse turns it about the view's own axes and the view holds still")
	pad.force_update_transform()
	var physical: Transform3D = PhysicsServer3D.body_get_state(pad.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM)
	expect(physical.is_equal_approx(station.global_transform) and pad.get_child(0).global_transform.is_equal_approx(physical),"Pad mesh and physics follow before the next tick")
	key(false)
	expect(game.desktop_input.turning().is_empty() and station.basis.is_equal_approx(pose) and game.stations.prep2.basis.is_equal_approx(game.PREP_BASIS),"let go, it stays as it is, and no other stand has moved")
	game.handle_desktop_input(input)
	expect(not game.camera.global_basis.is_equal_approx(view),"and the mouse looks round again")
	expect(stands.capture().turned.keys()==["prep4"],"How it is turned is saved")

func run() -> void:
	setup()
	stock()
	hip_cylinder_kit()
	hardware_stock()
	rails()
	panel_racks()
	deep_aisles()
	carried_clear()
	geometry()
	await frames(4)
	builds()
	recover_motor()
	collect_from_shelf("FA-510-A","FA-510__001")
	collect_from_shelf("PV-520","PV-520__001")
	collect_from_shelf("LG-512","LG-512__001") # In aisle 5's new half.
	# The calf's side stays from their end bays, solid only while they stand there; its hatches from their shelves.
	for family in ["LG-482-L","LG-483-L"]:
		await frames(1) # The last one put back is gone from the physics.
		collect_from_shelf(family,family+"__001")
		expect(not game.bins[game.storage.by_family[family]].get_node("Standing").disabled,family+" back in its bay is solid")
	for family in ["LG-460-A","LG-460-B"]:collect_from_shelf(family,family+"__001")
	# Two of each: the front calf stays, the hinge pins, and what moved for them, the knee stop to a drawer and the bearing cover to a top shelf.
	for family in ["LG-480","LG-461","LG-155","LG-330"]:
		var bin: Node3D = game.bins[game.storage.by_family[family]]
		var point: Vector3 = bin.global_transform*Vector3(0,0,.27)
		game.automation.place_player(Vector3(point.x,.01,point.z)+bin.global_basis.z*1.25)
		game.automation.look_at_point(point)
		game._update_target()
		PlayerDriver.new(game).tap(KEY_E)
		var part: WorkshopPart = game.components.held_body
		expect(is_instance_valid(part) and part.uid.begins_with(family),"E takes "+family+" from its place: "+str(game.model.held_item()))
		if is_instance_valid(part):game.components.drop(true)
	collect_and_hang()
	finished_builds()
	turned_by_hand()
	await hardware_aim()
	var passed := checks.all(func(c):return c.passed)
	print("PARTS_HALL ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free()
	quit(0 if passed else 1)
