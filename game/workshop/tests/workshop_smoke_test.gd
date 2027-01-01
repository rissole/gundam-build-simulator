extends "res://tests/kit/harness.gd"
## Exactly one fresh scene, no stage replay or equipment journey.
## The same count with the core's inserts and clamps on, measured 2026-12-26: lower only.
const CORE_ON:={"islands":65,"narrow_gaps":10}
func _initialize() -> void:call_deferred("run")
func run() -> void:
	var game=instantiate_workshop(self)
	await frames(2)
	expect(game.started and not game.paused and not game.hud.pause_panel.visible,"fresh workshop enters play without the pause menu")
	expect(game.get_window().dpi_changed.is_connected(game._update_render_scale),"startup connects the native window DPI signal, including in headless checks")
	game.get_window().dpi_changed.emit()
	expect(game.equipment.ids().size()==game.equipment.ids().reduce(func(ids,id):ids[id]=true;return ids,{}).size(),"registered equipment identities are unique")
	for id in game.EQUIPMENT:expect(game.equipment.get_equipment(id)!=null,"startup registers "+id)
	# The machines the hip, leg and foot designs gate on are ready for gates now.
	expect(game.equipment.get_equipment("head_stand").base == null,"The head stand waits for both pauldrons")
	var uncovered: Array[String]=game.equipment.gate_coverage_errors(["module_supports","captive_controls","joint_restraints","leg_rail","foot_jig"])
	expect(uncovered.is_empty(),"every control of a slot-gated machine declares its state effect or neutrality "+str(uncovered))
	expect(game.model.assemblies.foot.location=="support:foot_jig" and game.model.milestone("right_foot","complete"),"initial supports and supplied right foot are correct")
	expect(["ring","forefoot","adapter","pitch","roll_drive","toe_drive","junction_box"].all(func(id):return game.model.assemblies[id].parent.is_empty()),"left foot subassemblies remain available to build")
	expect(game.model.assemblies.foot.slots.values().all(func(uid):return str(uid).is_empty()),"the left foot starts as bare stock")
	# The foot's sources are sources.json's part frames; no content poses them over.
	var foot_sources=preload("res://scripts/foot_sources.gd")
	var records: Dictionary=foot_sources.data().sources
	var off: Array=records.keys().filter(func(uid):return not game.source.has(uid) or not game.source[uid].transform.is_equal_approx(foot_sources.frame(uid)))
	expect(off.is_empty(),"the booted foot sources are sources.json's %d part frames %s"%[records.size(),str(off.slice(0,4))])
	var posed: Array=["robot-content.json","pitch-workshop.json","foot-build-content.json","leg-prototype-content.json"].filter(func(name):return JSON.parse_string(FileAccess.get_file_as_string("res://assets/"+name)).has("source_poses"))
	expect(not game.config.has("source_poses") and posed.is_empty(),"no content carries a source pose overlay "+str(posed))
	right_foot_armour(game)
	var room=game.equipment.get_equipment("orientation")
	expect(room.manual=="none" and not game.hud.manual.visible and game.model.integrity_errors().is_empty(),"a fresh workshop starts with no manual held and valid ownership")
	# The closed orientation room hides the hangar; show it again so the checks
	# below see the hangar as the player will. The room re-hides on its next tick.
	expect(room.hidden_part()=="hangar","the hangar is hidden behind the orientation room's closed door")
	for node in room._hidden:node.visible=room._hidden[node]
	room._hidden.clear();room._hiding=""
	var missing := preload("res://tests/kit/save_roundtrip.gd").missing_solids(game)
	expect(missing.is_empty(),"fresh workshop builds have their solids: "+str(missing))
	expect(game.save != null and not game.save.enabled(),"automated boots never read or write the human save")
	expect(game.equipment.get_equipment("arm_mast")==null and game.runtime.node("right_arm").is_visible_in_tree() and game.runtime.node("right_arm").collision_layer!=0,"ordinary launch retains the right arm and omits the mast")
	var braces=game.equipment.get_equipment("joint_restraints")
	var crane=game.equipment.get_equipment("service_crane")
	expect(braces.fixtures.size()==12 and braces.fixtures.all(func(fixture):return fixture.node.is_visible_in_tree() and not fixture.locked),"all attached braces start visibly parked on source stock")
	expect(braces.fixtures.all(func(fixture):return fixture.node.get_parent()==crane.stock_bodies[game.model.slot_definition(fixture.owner,fixture.spec.attachment).pose_source]),"fresh braces attach to physical members instead of empty logical legs")
	expect(preload("res://scripts/build_stages.gd").new(game).stage_errors("orientation").is_empty(),"actual startup satisfies fresh stage boundary")
	# AGENTS.md "Player-facing text": world labels are short names, never sentences.
	var decimal := RegEx.create_from_string("[0-9][.][0-9](?! m\\b)")  # a height in metres may have one
	var fractions := []
	var wordy:=[]
	for node in game.find_children("*","Label3D",true,false):
		if decimal.search(node.text):fractions.append(node.text)
		var words:=Array(node.text.split(" ",false)).filter(func(w):return w not in ["·","/","×","—","+","&"])
		if node.is_visible_in_tree() and (words.size()>6 or node.text.contains(". ") or node.text.ends_with(".")):wordy.append(node.text.replace("\n"," ⏎ "))
	var print_regions: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/lettering/regions.json"))
	for sheet in print_regions.values():
		for legend in sheet:
			if decimal.search(legend):fractions.append(legend)
	expect(fractions.is_empty(),"whole painted numbers on every world label, plate, card and stencil: "+str(fractions))
	var gates: Array = game.storage.find_children("AisleSign","MeshInstance3D",true,false)
	var sections: Array = game.storage.hall.sections.filter(func(section):return section.title!=null)
	var numbers: Array = sections.map(func(section):return str(int(section.n)))
	var correct := not numbers.is_empty() and gates.size()==numbers.size()
	for i in mini(gates.size(),numbers.size()):
		var gate: Node = gates[i]
		if gate.get_child_count()!=2:correct=false
		for face in gate.get_children():
			var labels := face.find_children("*","Label3D",true,false)
			var digits := labels.filter(func(label):return label.text.is_valid_int())
			if digits.size()!=1 or digits[0].text!=numbers[i]:correct=false
	expect(correct,"both faces of each named gate show its aisle number: %d gates, expected %s"%[gates.size(),str(numbers)])
	expect(wordy.is_empty(),"world labels are short names, not sentences: "+str(wordy))
	# Layout limits (organisation strategy rule 5): this boot has every piece
	# of equipment at home; its islands and narrow gaps only go down.
	const Limits=preload("res://tests/kit/layout_limits.gd")
	var limits: Array=Limits.check(game)
	print("LAYOUT_LIMITS ",limits[1])
	expect(limits[0],limits[1])
	switched_equipment_counts(game,Limits)
	# Browser shader warm-up: never on automated boots; its samples cover cues that only draw on interaction.
	var warmup=preload("res://scripts/shader_warmup.gd")
	expect(not warmup.needed(game),"automated boots skip the browser shader warm-up")
	var samples=warmup._samples(game)
	var sampled=samples.get_children().map(func(sample):return sample.material_override)
	for cue in [game.ghost_material,game.milestone_material,game.interaction_outline.outline_material,game.manual_placement_guidance.material,game.manual_control_guidance.outlines[0].outline_material]:
		expect(cue in sampled,"shader warm-up samples "+str(cue.get("shader").resource_path if cue is ShaderMaterial else "a standard cue material"))
	expect(preload("res://scripts/rig_kit.gd").material() in sampled,"shader warm-up samples the one rig material")
	expect(sampled.size()>50 and sampled.size()==Array(sampled).reduce(func(seen,m):seen[m]=true;return seen,{}).size(),"shader warm-up samples each workshop material once: "+str(sampled.size()))
	samples.free()
	var key=InputEventKey.new();key.physical_keycode=KEY_ESCAPE;key.pressed=true
	game.handle_desktop_input(key)
	expect(game.paused and game.hud.pause_panel.visible,"production Escape input opens the pause menu")
	game.handle_desktop_input(key)
	expect(not game.paused and not game.hud.pause_panel.visible,"Escape resumes play and hides the pause menu")
	var passed=checks.all(func(c):return c.passed)
	print("WORKSHOP_SMOKE ","PASS " if passed else "FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)

## FA-02 Phase 3: the prepared right foot shows the foot's shells and their
## captive collars mirrored (context, not stock; no -R part numbers). The
## shells collide (FOOT_COLLIDER_FAMILIES); the pocket-sized collars don't.
## Each looks as the left part: its mesh reflected in X, the same surface
## materials, and its winding reversed with the reflection, so its faces still
## point along their normals (no inside-out faces).
func right_foot_armour(game: Node) -> void:
	const ARMOUR=["FA-400","FA-401","FA-402","FA-403","FA-404","FA-405"]
	var body: Node=game.runtime.node("right_foot")
	var shown: Dictionary={};var solid: Dictionary={}
	for child in body.get_node("MirroredPreparedFootContext").get_children():
		if child is MeshInstance3D:shown[String(child.get_meta("source_uid",""))]=child
	for child in body.get_children():
		if child is CollisionShape3D:solid[String(child.get_meta("source_uid",""))]=true
	var armour: Array=game.config.get("right_foot_context",[]).filter(func(uid):return uid.get_slice("__",0).trim_suffix("-L") in ARMOUR)
	expect(armour.size()==25 and armour.all(func(uid):return shown.has("R-"+uid)),"the prepared right foot shows the 5 shells and 20 collars, mirrored (%d)"%armour.size())
	expect(armour.all(func(uid):return solid.has("R-"+uid)==not uid.begins_with("FA-405")),"its mirrored shells collide and their collars don't")
	var flip:=Transform3D(Basis.FLIP_X,Vector3.ZERO)
	var unlike: Array=[]
	for uid in armour.filter(func(uid):return shown.has("R-"+uid)):
		var left: Mesh=game.source[uid].mesh;var visual: MeshInstance3D=shown["R-"+uid];var right: Mesh=visual.mesh
		var box: AABB=flip*left.get_aabb()
		var same_finish: bool=visual.material_override==null and right.get_surface_count()==left.get_surface_count() and range(left.get_surface_count()).all(func(s):return right.surface_get_material(s)==left.surface_get_material(s))
		var agree: float=faces_agree(left)
		if not (same_finish and right.get_aabb().position.is_equal_approx(box.position) and right.get_aabb().size.is_equal_approx(box.size) and agree>0.9 and absf(faces_agree(right)-agree)<0.001):unlike.append(uid)
	expect(unlike.is_empty(),"each mirrored shell and collar is its left part reflected, in the same finish, faces outward "+str(unlike))

## Share of triangles whose clockwise winding agrees with their vertex normals.
static func faces_agree(mesh: Mesh) -> float:
	var agree:=0;var total:=0
	for surface in mesh.get_surface_count():
		var arrays: Array=mesh.surface_get_arrays(surface)
		var points: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX];var normals: PackedVector3Array=arrays[Mesh.ARRAY_NORMAL]
		var indices: PackedInt32Array=arrays[Mesh.ARRAY_INDEX] if arrays[Mesh.ARRAY_INDEX]!=null else PackedInt32Array(range(points.size()))
		for i in range(0,indices.size(),3):
			var face:=(points[indices[i+2]]-points[indices[i]]).cross(points[indices[i+1]]-points[indices[i]])
			if face.length_squared()<1e-14:continue
			total+=1
			if face.dot(normals[indices[i]]+normals[indices[i+1]]+normals[indices[i+2]])>0:agree+=1
	return float(agree)/maxf(1,total)

## The count leaves out only what is switched off: an insert set counts, with
## the machine it brings, from the moment it is fitted until it is put away.
func switched_equipment_counts(game: Node, limits: Script) -> void:
	var supports=game.equipment.get_equipment("module_supports")
	var counted=func(prefix):return limits.obstacles(game).filter(func(r):return str(r.name).begins_with(prefix)).size()
	var fitted: String=supports.template
	expect(counted.call("bulky_insert_core")==0 and counted.call("ClampPost")==0,"the layout count leaves out inserts that are put away")
	supports.template="core";supports._pose()
	expect(counted.call("bulky_insert_core")>0 and counted.call("ClampPost")>0,"the layout count takes in the core's inserts and clamps once fitted")
	expect(counted.call("bulky_insert_"+fitted)==0,"and leaves out the set they replace")
	var result: Dictionary=limits.measure(limits.obstacles(game))
	var islands: int=mini(68,CORE_ON.islands+limits.machine_islands(game,result))
	var most:="with the core's inserts and clamps on: %d islands (at most %d), %d narrow gaps (at most %d)"%[result.islands,islands,result.gaps.size(),CORE_ON.narrow_gaps]
	print("LAYOUT_LIMITS ",most)
	expect(result.islands<=islands and result.gaps.size()<=CORE_ON.narrow_gaps,most)
	supports.template=fitted;supports._pose()
	expect(counted.call("bulky_insert_"+fitted)>0 and counted.call("ClampPost")==0,"the first set counts again once it is back")
