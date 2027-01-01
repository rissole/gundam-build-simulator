extends Node3D
## Workshop bootstrap and facade for the one robot workshop. Input, player,
## targeting, world building and primitives live in their own modules.
const Part = preload("res://scripts/loose_part.gd")
const HUD = preload("res://scripts/hud.gd")
const LoadingScreen = preload("res://scripts/loading_screen.gd")
const Automation = preload("res://scripts/workshop_automation.gd")
const Registry = preload("res://scripts/equipment_registry.gd")
const Hands = preload("res://scripts/hand_slot.gd")
const Content = preload("res://scripts/workshop_content.gd")
const Stages = preload("res://scripts/build_stages.gd")
const Save = preload("res://scripts/workshop_save.gd")
const World = preload("res://scripts/workshop_world.gd")
const EquipmentFactory = preload("res://scripts/equipment_factory.gd")
const ShaderWarmup = preload("res://scripts/shader_warmup.gd")
const VisualModels = preload("res://scripts/visual_models.gd")
const Payoff = preload("res://scripts/payoff.gd")
## Pad-era placement lives in workshop_world.gd; these are read through `game`.
const FOOT_CENTER = World.FOOT_CENTER
const PREP_BASIS = World.PREP_BASIS
const FOOT_BASIS = World.FOOT_BASIS
const REACH = 2.35
const SNAP_DISCOVERY_RANGE = 6.0
const SNAP_READY_COLOR = Color(0.35,1.0,0.73,0.40)
## The manual's cue amber, at snap-preview strength.
const SNAP_DISTANT_COLOR = Color(preload("res://scripts/manual_cue_marker.gd").AMBER,0.55)
const WORLD_MASK = PhysicsLayers.WORLD_MASK
const JUMP_SPEED = 5.2
const LEG_CONTENT = "res://assets/leg-prototype-content.json"
const INTRO = "Build the robot from the left foot up. The step panel shows what to do next; M opens the manual."
const SPAWN = [-7.6,.03,2.4,0.0]

var primitives: RefCounted
var targeting: RefCounted
var desktop_input: RefCounted
var player_controller: RefCounted
var world: RefCounted
var automation: Automation
var model = AssemblyModel.new()
var runtime: AssemblyRuntime
var components: Node
var storage: Node
var equipment: RefCounted
## Creates and registers the equipment from its one ordered table.
var equipment_factory: RefCounted
## Every equipment id, in build order.
var EQUIPMENT: Array:
	get:
		return equipment_factory.ids()
var zones: RefCounted
var hands: RefCounted
## Stock placement.
var journey: RefCounted
var leg_content: Dictionary = {}
var leg_layout: Node3D
var gantry_dressing: RefCounted
var builds: Dictionary = {}
var bodies: Dictionary = {}
var stations: Dictionary = {}
var active_build: String = ""
var prepared_flags: Dictionary = {}
var completed_flags: Dictionary = {}
var automated_test: bool = false
## The stage this launch started from (--stage or the stage picker), or "" for the
## saved or fresh workshop.
var start_stage: String = ""
## The stage picker's choice, kept across the reload it causes: null leaves the
## command line in charge, "" loads the saved workshop, otherwise a stage id.
static var menu_start: Variant = null
## Whether this launch restored the saved workshop.
var restored_save: bool = false
## Pause-menu note describing the last --stage preparation.
var stage_notice: String = ""
## True while a --stage launch is still being prepared; nothing is saved meanwhile.
var staging: bool = false
## The save slot. Empty (no saving) unless this is a normal launch; tests opt in.
var save_path: String = ""
## Where the crane keys a player has used are kept (crane_keys.gd). A player's launch only, as the save is; tests name their own.
var crane_keys_path: String = ""
var save: RefCounted
var scripted_controls: Dictionary = {}
var config: Dictionary
var source: Dictionary = {}
# Scenario source -> part number, for visual models keyed by part number.
var _part_numbers: Dictionary = {}
var _variant_owner_ids = null
var active_ids: Array[String] = []
var part_defs: Dictionary = {}
var type_sources: Dictionary = {}
var ghost: MeshInstance3D
var ghost_material: StandardMaterial3D
## Template for the light on a finished build (payoff.gd). Each runs its own copy;
## the template exists from startup so the browser shader warm-up compiles it.
var milestone_material: ShaderMaterial
## The dimmed hall and the band of light when a build or a section is finished.
var payoff: Node
var ghost_assembly_signature: String = ""
## The manual's one cone and edge arrow, shared by control and placement cues.
var manual_cue_marker: Node3D
var manual_control_guidance: Node3D
var manual_placement_guidance: Node3D
var interaction_outline: Node3D
var foot: AnimatableBody3D
var loose: Dictionary = {}
var bins: Dictionary = {}
var player: CharacterBody3D
var camera: Camera3D
var player_collision: CollisionShape3D
var crouched: bool = false
var jump_requested: bool = false
var jump_held: bool = false
var hud: CanvasLayer
var manual_progress: RefCounted
var selected_kind: String:
	get:return model.selected_kind()
	set(value):
		var index = model.pocket_for(value)
		if index >= 0:model.select_pocket(index)
var paused: bool = true
var target: Dictionary = {}
var chime: AudioStreamPlayer
var started: bool = false
## The loading bar while startup or stage preparation runs; null otherwise.
var loading: LoadingScreen
## No sound until the player is in (_hush); null when nothing was hushed.
var silence: Node
## First-run step times (ms; native desktop, warm-up from Chrome on an M2, 2026-12-19)
## until a run stores its own.
const STARTUP_MS = {"content":50,"world":125,"foot":220,"leg sources":440,"mirrored sources":305,
	"fixtures":980,"leg context":920,"player":1,"equipment":55,"save":40,"stock":45,
	"interface":35,"state":20,"warmup":10000}
var screenshot_mode: bool = false

# Fixture subclasses replace _ready, so the stateless modules exist from construction.
func _init() -> void:
	primitives = preload("res://scripts/primitives.gd").new()
	targeting = preload("res://scripts/targeting.gd").new(self)
	desktop_input = preload("res://scripts/desktop_input.gd").new(self)
	player_controller = preload("res://scripts/player_controller.gd").new(self)
	world = World.new(self)
	automation = Automation.new(self)
	equipment = Registry.new()
	equipment.game = self
	equipment_factory = EquipmentFactory.new(self)
	hands = Hands.new(self)

func _update_render_scale() -> void:
	# Keep HUD/text at native resolution, but render the world at logical pixels.
	# Re-evaluate when moving between Retina and standard-density Mac displays.
	# The web build gets the same treatment on high-density browser displays.
	if not (OS.has_feature("macos") or OS.has_feature("web")) or DisplayServer.get_name() == "headless":
		return
	var window := get_window()
	var display_scale := DisplayServer.screen_get_scale(window.current_screen)
	window.scaling_3d_scale = 1.0 / maxf(display_scale, 1.0)

func _ready() -> void:
	_update_render_scale()
	get_window().dpi_changed.connect(_update_render_scale)
	# Player launches show a loading bar and yield a frame per step; automated
	# runs build in one call, as before.
	var steps: Array = [["content",_load_content]]
	steps.append_array(_build_world_steps())
	steps.append_array([["equipment",_build_equipment_and_builds],["save",_open_save],
		["stock",_place_player_and_stock],["interface",func():_make_ghost();_make_guidance();_make_hud()]])
	if not automated_test:
		_hush()
		var names: Array = steps.map(func(entry):return entry[0])
		names.append("state")
		if ShaderWarmup.needed(self):names.append("warmup")
		loading = LoadingScreen.new(self,"startup",names,STARTUP_MS,true)
		PhysicsServer3D.set_active(false)
	var flag := ""
	for index in steps.size():
		var result = steps[index][1].call()
		if steps[index][0] == "save":flag = result
		if loading != null:await loading.step(steps[index+1][0] if index+1 < steps.size() else "state")
	if loading != null:PhysicsServer3D.set_active(true)
	_start(flag)

## Loads the scenario and content, then configures the model and runtime.
func _load_content() -> void:
	var loaded = Content.load_workshop()
	config = loaded.scenario
	var data: Dictionary = loaded.data
	leg_content = loaded.content
	components = preload("res://scripts/component_interaction.gd").new(self)
	add_child(components)
	var errors = model.configure(data,config)
	assert(errors.is_empty(),str(errors))
	runtime = AssemblyRuntime.new(model,source)
	bind_build_views(config)
	active_build = config.builds[0].id
	for definition in config.parts:
		active_ids.append(definition.instance_id)
		part_defs[definition.instance_id] = definition

## Hangar, foot, source geometry, parent fixtures, leg context and the player body.
## The world build in loading-bar steps, slowest pieces separate.
func _build_world_steps() -> Array:
	return [["world",world.build],["foot",world.load_foot],
		["leg sources",func():preload("res://scripts/leg_source_geometry.gd").add_sources(source,leg_content)],
		["core sources",func():preload("res://scripts/core_parts.gd").add_sources(source,leg_content.get("core_sources",{}))],
		["mirrored sources",func():
			preload("res://scripts/mirrored_sources.gd").add(source,leg_content.get("mirror_sources",{}))
			for record in leg_content.parts:
				type_sources[record.kind] = record.get("source_id",record.instance_id)],
		["core stock",func():preload("res://scripts/core_parts.gd").add_stock(source,type_sources)],
		["fixtures",world.register_parent_fixtures],["leg context",world.make_leg_context],
		["player",player_controller.make]]

## The foot fixture first (builds mount on it), then the builds and supplied
## progress, then every other machine and the gantry dressing around the lifts.
func _build_equipment_and_builds() -> void:
	equipment_factory.build(["foot_jig"])
	for build in config.builds:
		components.make_build(build.id)
	components.setup()
	var prepared: Array = []
	for build in config.builds:
		if not build.has("prepared"):continue
		prepared.append(build.id)
		var held: Dictionary = model.assemblies[build.id]
		if not held.parent.is_empty():runtime.mount(held.parent,held.parent_slot,build.id)
		else:bodies[build.id].stand_still(preload("res://scripts/hangar_layout.gd").authored_pose(build))
	if not prepared.is_empty():components.sync_all(prepared)
	journey = preload("res://scripts/stock_policy.gd").new(self)
	preload("res://scripts/supplied_progress.gd").prepare(self)
	equipment_factory.build(EQUIPMENT.filter(func(id):return id != "foot_jig"))
	gantry_dressing = preload("res://scripts/gantry_dressing.gd").new()
	gantry_dressing.build(leg_layout.blockout,[equipment.get_equipment("left_lift"),equipment.get_equipment("right_lift")])
	gantry_dressing.collect_detail(self)
	# The parked crane hangs the rig of the first load that can go now, before
	# the save baseline, so a fresh workshop starts with nothing unsaved.
	equipment.get_equipment("service_crane").ride._match_rig()

## Chooses the start stage and opens the save slot, restoring it unless staging.
## Returns the --stage flag from the command line.
func _open_save() -> String:
	var flag: String = Stages.stage_flag(Array(OS.get_cmdline_user_args()))
	start_stage = flag if menu_start == null else str(menu_start)
	# Player launches keep a save; tests and tools (custom SceneTree scripts) never
	# touch it. A --stage launch starts from its stage, never the save, but Save
	# overwrites the slot with the progress made from there.
	if not automated_test and get_tree().get_script() == null:
		if save_path.is_empty():save_path = Save.PATH
		crane_keys_path = preload("res://scripts/crane_keys.gd").PATH
	save = Save.new(self,save_path)
	staging = not start_stage.is_empty()
	# Closing the window is Save & quit (see _notification).
	if save.enabled():
		get_tree().set_auto_accept_quit(false)
	restored_save = not staging and save.load_saved()
	# Restored and supplied milestones are not new: no toast or chime at startup.
	for id in builds:
		prepared_flags[id] = build_finished(id)
		completed_flags[id] = build_complete(id)
	return flag

func _place_player_and_stock() -> void:
	player_controller.spawn(SPAWN)
	# A fresh workshop starts in the orientation room behind the west wall.
	var room = equipment.get_equipment("orientation")
	if room != null and not room.released:player_controller.spawn(room.start_pose())
	_teach_again()
	storage = preload("res://scripts/part_storage.gd").new(self)
	add_child(storage)
	storage.setup()
	components.stand_on_shelves()
	# After the hall's shelving exists, so a saved spot it now fills is seen.
	save.place_builds()
	save.place_player()

## Play starting in the orientation room, by a new workshop or that stage, may be a
## second person's on this computer: what the last one learnt is forgotten.
func _teach_again() -> void:
	var room = equipment.get_equipment("orientation")
	if staging or room == null or room.released:return
	equipment.get_equipment("service_crane").ride.controls_ui.teach_again()

func _make_ghost() -> void:
	milestone_material = Payoff.new_material()
	ghost_material = primitives.new_material(SNAP_READY_COLOR,0.0)
	ghost_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS
	ghost_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ghost_material.cull_mode = BaseMaterial3D.CULL_BACK
	ghost = MeshInstance3D.new()
	ghost.material_override = ghost_material
	ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(ghost)
	ghost.visible = false

## Interaction outline, markers, manual progress and manual guidance.
func _make_guidance() -> void:
	interaction_outline = preload("res://scripts/interaction_outline.gd").new()
	add_child(interaction_outline)
	components.make_markers()
	manual_progress = preload("res://scripts/manual_progress.gd").new(self)
	manual_progress.list.on = not automated_test
	manual_cue_marker = preload("res://scripts/manual_cue_marker.gd").new()
	add_child(manual_cue_marker)
	manual_cue_marker.setup(self)
	manual_control_guidance = preload("res://scripts/manual_control_guidance.gd").new()
	add_child(manual_control_guidance)
	manual_control_guidance.setup(self)
	manual_placement_guidance = preload("res://scripts/manual_placement_guidance.gd").new()
	add_child(manual_placement_guidance)
	manual_placement_guidance.setup(self)
	payoff = Payoff.new()
	add_child(payoff)
	payoff.setup(self)

func _make_hud() -> void:
	hud = HUD.new()
	hud.game = self
	hud.step_panel.given = save.given
	add_child(hud)
	hud.open_manual("foot")

## Starts play, then runs a --stage launch or asks where to start.
func _start(flag: String) -> void:
	model.changed.connect(_state_changed)
	_make_audio()
	_state_changed()
	world.configure_assembly_rendering()
	if loading != null:await loading.step("warmup" if ShaderWarmup.needed(self) else "")
	# Browser only: compile every shader now, not on the first turn around.
	if ShaderWarmup.needed(self):await ShaderWarmup.run(self,loading)
	if loading != null:
		loading.finish()
		loading = null
	if silence != null:silence.finish()
	set_paused(false)
	started = true
	if automated_test:
		return
	if not start_stage.is_empty():
		call_deferred("run_stage",start_stage)
	# A player launch without --stage asks where to start; tests and tools never do.
	elif flag.is_empty() and menu_start == null and save.enabled():
		hud.stage_picker.open_picker(true)

## Assemblies with a part whose model has an installed variant (found once).
func _variant_owners() -> Array:
	if _variant_owner_ids == null:
		_variant_owner_ids = []
		var data: Dictionary = VisualModels.registry()
		for id in model.assemblies:
			var slots: Dictionary = model.definitions.assemblies[model.assemblies[id].definition].get("slots",{})
			for sid in slots:
				var uid: String = slots[sid].get("pose_source","")
				if not uid.is_empty() and not VisualModels.variant_assembly(data,uid,part_number(uid)).is_empty():
					_variant_owner_ids.append(id)
					break
	return _variant_owner_ids

## Part number (definition family) of the item using a mesh source, or "".
func part_number(source_id: String) -> String:
	if _part_numbers.is_empty():
		for item in model.items.values():
			_part_numbers[item.source_id] = model.definitions.parts[item.kind].family
	return _part_numbers.get(source_id,"")

func has_equipment(id: String) -> bool:
	return equipment_factory.has(id)

const PRIMED_HIP_PARTS := [
	"PV-300__001","PV-301__001","PV-302__001","PV-302__002","PV-303__001",
	"PV-310__001","PV-320__001"
]

# A separate shared material so changing the primer never dulls the shop
# palette or replaces paint on a detailed robot model.
var _primer: StandardMaterial3D

func stock_primer() -> StandardMaterial3D:
	if _primer==null:
		_primer=StandardMaterial3D.new()
		_primer.albedo_color=Color("777978")
		_primer.roughness=.96
		_primer.metallic_specular=.12
	return _primer

func _mesh(uid: String) -> MeshInstance3D:
	var mesh = MeshInstance3D.new()
	uid = resolve_source(uid) if source.has(uid) else source_uid(uid)
	mesh.mesh = source[uid].mesh
	mesh.set_meta("source_uid",uid)
	# A registered detailed model replaces only the rendered mesh; source[uid]
	# still supplies aim points and collision bounds.
	if VisualModels.has_part_models(VisualModels.registry()):
		VisualModels.apply_part(mesh,uid,part_number(uid),source[uid].transform)
	# Neutral primer only on unmodelled stock. Keep imported robot paint,
	# source geometry, aim points and all ghost/cue overlays intact.
	if mesh.mesh==source[uid].mesh and uid in PRIMED_HIP_PARTS:
		mesh.material_override=stock_primer()
	# Small generated hardware: its shadow is a few pixels but costs a full
	# shadow-pass draw. The imported foot never sets this, so its batching is unchanged.
	if source[uid].get("small",false):mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return mesh


func _make_audio() -> void:
	chime = AudioStreamPlayer.new()
	add_child(chime)
	var stream = AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = 22050
	var bytes = PackedByteArray()
	bytes.resize(22050*2)
	for i in range(22050):
		var t = float(i)/22050.0
		var sample = (sin(TAU*523.25*t)+0.55*sin(TAU*659.25*t)+0.35*sin(TAU*783.99*t))*exp(-t*5.5)*minf(1,t*80)*0.22
		bytes.encode_s16(i*2,int(sample*32767))
	stream.data = bytes
	chime.stream = stream
	chime.volume_db = -8

func set_paused(value: bool) -> void:
	paused = value
	if value and desktop_input != null:desktop_input.release_control()
	jump_requested = false
	if value and is_instance_valid(interaction_outline):interaction_outline.clear()
	if value and is_instance_valid(manual_control_guidance):manual_control_guidance.clear()
	if value and is_instance_valid(manual_placement_guidance):manual_placement_guidance.clear()
	if value and is_instance_valid(manual_cue_marker):manual_cue_marker.clear()
	if value and is_instance_valid(payoff):payoff.cancel()
	if desktop_input != null:desktop_input.capture_mouse(not value)
	if hud:
		hud.pause_panel.visible = value
		hud.crosshair.visible = not value
		if value: hud.target_panel.visible = false
		hud.show_pause(value)

func _hush() -> void:
	if silence == null:
		silence = preload("res://scripts/build_silence.gd").new()
		add_child(silence)
	silence.begin()

func _unhandled_input(event: InputEvent) -> void:
	if loading != null and not started:return
	# Verification drives the same adapter explicitly; live desktop events must
	# not rotate its scripted camera or trigger unrelated build actions.
	if not automated_test:handle_desktop_input(event)

func _physics_process(delta: float) -> void:
	if loading != null and not started:return
	if desktop_input != null:desktop_input.physics(delta)
	if not started: return
	# The player moves against equipment poses Jolt has already stepped; the
	# equipment then moves and carries any rider exactly.
	player_controller.physics(delta)
	equipment.physics(delta)
	components.physics(delta)
	var held = held_build()
	if not held.is_empty() and not paused:apply_carry_intent(bodies[held],delta)
	# A dropped piece cannot disappear permanently under the floor.
	for uid in loose.keys():
		if is_instance_valid(loose[uid]) and loose[uid].global_position.y < -3:
			_place_at_bin(loose[uid])
			loose[uid].linear_velocity = Vector3.ZERO
	for id in bodies:
		if model.assemblies[id].location == "loose" and bodies[id].global_position.y < -3:
			components.place_loose([id])

func _process(_delta: float) -> void:
	if not started:return
	gantry_dressing.update_detail(camera.global_position)
	# A drive mode keeps aim, prompts and cues; menus and panels block them.
	if desktop_input.world_blocked():
		manual_control_guidance.clear()
		manual_placement_guidance.clear()
		manual_cue_marker.clear()
		return
	_update_target()
	_update_markers()
	# Each cue may point the shared marker; the held part's destinations go last and win.
	manual_cue_marker.clear()
	var mast: Node = equipment.get_equipment("arm_mast")
	if mast!=null:
		mast.guide.point(manual_cue_marker)
		return
	manual_control_guidance.update()
	manual_placement_guidance.update()

func bind_build_views(scenario: Dictionary) -> void:
	builds.clear()
	for build in scenario.builds:builds[build.id] = build

func held_build() -> String:
	for id in builds:
		if model.assemblies[id].location == "held":return id
	return ""

func build_prepared(owner: String) -> bool:
	return model.milestone(owner,"prepared")

## Whether all of a build is on, whichever name its parent takes it by.
func build_finished(owner: String) -> bool:
	return build_prepared(owner) or model.milestone(owner,"ready")

func build_complete(owner: String) -> bool:
	var assembly: Dictionary = model.assemblies[owner]
	return not assembly.parent.is_empty() and model.milestone(assembly.parent,assembly.parent_slot+"_secured")

func home_position(id: String) -> Vector3:
	for build in config.builds:
		if build.id == id:return Vector3(build.home[0],build.home[1],build.home[2])
	push_error("No home for build "+id)
	return Vector3.ZERO

func build_label(id: String) -> String:
	for build in config.builds:
		if build.id == id:
			var definition: Dictionary = model.definitions.assemblies[build.definition]
			if model.bare_piece(id):return model.definitions.parts[definition.slots[definition.root_slot].accepts].title
			# Its first piece's number is not its own.
			if definition.has("only_station") or definition.get("drawer_root",false):return build.label
			var family: String = definition.get("part_id",model.definitions.parts[definition.slots[definition.root_slot].accepts].family)
			return family+" · "+build.get("label",definition.get("title",id))
	if model.assemblies.has(id):return model.definitions.assemblies[model.assemblies[id].definition].get("title",id)
	return id


func default_parent_id() -> String:
	var parents = AssemblyModel.scenario_parents(config)
	return parents[0].id if not parents.is_empty() else ""

func source_uid(uid: String) -> String:
	return resolve_source(model.source_uid(uid))

func resolve_source(key: String) -> String:
	# A drawer shows its baked card until a part or its manual picture is needed.
	if source.get(key,{}).erase("deferred"):
		source[key].mesh = preload("res://scripts/core_parts.gd").mesh(key)
	return key

func assembly_node(owner: String) -> Node3D:
	return runtime.node(owner)

func assembly_frame(owner: String) -> Transform3D:
	return runtime.frame_transform(owner)

func slot_pose(owner: String, sid: String) -> Transform3D:
	return runtime.slot_pose(owner,sid)

## Rig stations accept only the builds they hold (the foot jig's prop and carriage).
## A bench's long hold takes only `bench_span` builds, and its stands never do.
func station_accepts(station: String, build: String) -> bool:
	var node: Node3D = stations.get(station)
	# A stand in the part of the workshop that is shut away can't be walked to.
	if node == null or not node.is_visible_in_tree():return false
	# A build made on one machine only (the core shell) goes on no bench.
	var only := str(runtime.definition(build).get("only_station",""))
	if runtime.definition(build).get("workbench_stands",false) and station not in preload("res://scripts/build_stages.gd").CORE_STANDS:return false
	if not only.is_empty() and not makes(station,build):return false
	if node.has_meta("bench_span") and bool(node.get_meta("bench_span")) != bool(runtime.definition(build).get("bench_span",false)):return false
	return not node.has_meta("accepts_builds") or build in node.get_meta("accepts_builds")

## Whether `station` is the one place `build` is made in, or another like it beside that (`same_as`).
func makes(station: String, build: String) -> bool:
	var only := str(runtime.definition(build).get("only_station",""))
	return not only.is_empty() and only in [station,str(stations[station].get_meta("same_as",""))]

## The one place `build` is made in, with `station` on a workbench elsewhere; else "".
func own_place(station: String, build: String) -> String:
	var only := str(runtime.definition(build).get("only_station",""))
	var node: Node3D = stations.get(station)
	if only.is_empty() or only == station or node == null or not node.is_visible_in_tree() or not node.has_meta("bench_span"):return ""
	var own: Node3D = stations.get(only)
	if own == null or own.has_meta("bench_span") and own.get_meta("bench_span") and own.get_parent() == node.get_parent():return ""
	return only

## Where `build` hangs in its station's frame: the definition's `station_hold`
## (the hip cylinder is held at mid-length, lying along the bench), else at its
## own origin.
func station_hold(build: String) -> Transform3D:
	if not model.assemblies.has(build):return Transform3D.IDENTITY
	var hold: Dictionary = runtime.definition(build).get("station_hold",{})
	if hold.is_empty():return Transform3D.IDENTITY
	return Transform3D(Basis.from_euler(AssemblyRuntime.vec(hold.rotation_degrees)*PI/180.0),AssemblyRuntime.vec(hold.position))

## Whether `build` turns on its workbench: not one too long to swing round there
## (station_hold `turns` false, the knee cylinder), which only rolls.
func station_turns(build: String) -> bool:
	return not model.assemblies.has(build) or bool(runtime.definition(build).get("station_hold",{}).get("turns",true))

## A rig station's state reason for refusing a build it holds (prop not at PREP).
func station_error(station: String, build: String) -> String:
	var node: Node3D = stations.get(station)
	if node == null or not node.has_meta("station_error"):return ""
	return str((node.get_meta("station_error") as Callable).call(build))

func interactable_assembly(owner: String) -> bool:
	if not model.assemblies.has(owner):return false
	var top: String = model.top_level(owner)
	if top.is_empty():return false
	var location: String = model.assemblies[top].location
	return location == "fixture" or location.begins_with("station:") or location.begins_with("support:")

func equipment_access_error(owner: String) -> String:
	return equipment.access_error(owner)

func mount_transform(slot: String = "", owner: String = "", child: String = "") -> Transform3D:
	if child.is_empty():child = target.get("build",held_build())
	if owner.is_empty():owner = target.get("owner",model.assemblies[child].parent)
	if owner.is_empty():owner = default_parent_id()
	if slot.is_empty():slot = target.get("mount",model.assemblies[child].parent_slot)
	return runtime.mount_pose(owner,slot,child)

func mount_point(slot: String, owner: String, child: String) -> Vector3:
	var definition: Dictionary = model.slot_definition(owner,slot)
	if definition.has("target") or definition.has("target_position"):
		return assembly_node(owner).global_transform*AssemblyRuntime.vec(definition.get("target",definition.get("target_position",[])))
	var offset: Array = components.presentation.get(model.assemblies[child].definition,{}).get("mount_target_offset",[0,0,0])
	return mount_transform(slot,owner,child)*AssemblyRuntime.vec(offset)

func placement_destination() -> Transform3D:
	return stations[target.get("station","prep")].global_transform*station_hold(target.get("build",held_build())) if target.type == "prep" else mount_transform()

func apply_carry_intent(body: WorkshopPart, delta: float) -> void:
	var profile: Dictionary = model.definitions.assemblies[model.assemblies[body.get_meta("assembly_id")].definition].get("handling",{}).duplicate() if body.has_meta("assembly_id") else model.definitions.parts[body.kind].get("handling",{}).duplicate()
	var grip_basis = PREP_BASIS if body.has_meta("assembly_id") else Basis.from_euler(AssemblyRuntime.vec(profile.get("rotation_degrees",[0,0,0]))*PI/180.0)
	if not body.has_meta("assembly_id"):grip_basis = Basis(Vector3.UP,deg_to_rad(components.hand_turn(body.kind)))*grip_basis
	profile["basis"] = grip_basis
	if body.has_meta("assembly_id"):
		profile["distance"] = profile.get("distance",1.25)
	body.carry_target = camera.global_position+camera.global_basis*SolidHandling.carry_offset(body,camera.global_basis,profile)
	body.carry_basis = camera.global_basis*grip_basis
	body.max_surface_travel = float(profile.get("rotation_step_travel",0.025))
	var was_waiting = body.recovery_waiting
	body.update_grip(delta)
	if body.recovery_waiting and not was_waiting:
		var id := body.get_instance_id()
		hud.tell("Stuck: step back",func():
			var part = instance_from_id(id)
			return part != null and part.held and part.recovery_waiting)

## A build's solids: one collider a piece, all on the top build's body. Pocket hardware
## seldom has any, so most bolts change nothing and the solids already there stay.
func refresh_assembly_collision(owner: String) -> void:
	if not runtime or not runtime.nodes.has(owner):return
	var root: String = model.top_level(owner)
	var carrier: CollisionObject3D = runtime.node(root)
	var passed: bool = model.kept_out(root) == "passed_over"
	if carrier is RigidBody3D:
		if passed:
			carrier.freeze = true
			carrier.set_meta("passed_over",true)
			carrier.hide()
		elif carrier.has_meta("passed_over"):
			carrier.remove_meta("passed_over")
			carrier.show()
	var wanted := _wanted_solids(root)
	var same: bool = _solids(carrier) == carrier.get_meta("solids_made",[null]) and _same_solids(wanted,carrier.get_meta("solids_wanted",[]))
	for member in runtime.descendants(root):
		var body: CollisionObject3D = runtime.node(member)
		# Child bodies are frozen scene frames. The top owner carries the compound,
		# so carrying cannot leave competing solid child bodies behind.
		if body is RigidBody3D:
			body.collision_layer = PhysicsLayers.LOOSE_PARTS if member == root and not passed else 0
			body.collision_mask = WORLD_MASK if member == root and not passed else 0
		if member != root and not _solids(body).is_empty():same = false
	if same:return
	# Each solid put on or off a body costs as much as all it holds, so a piece whose solids
	# still stand as they were made keeps them: a click adds one piece to hundreds.
	var kept: Dictionary = {}
	if _solids(carrier) == carrier.get_meta("solids_made",[null]):
		var before: Dictionary = {}
		for piece in carrier.get_meta("solids_wanted",[]):before[piece.uid] = piece
		for piece in wanted:
			if not piece.uid.is_empty() and before.has(piece.uid) and _same_solids([piece],[before[piece.uid]]):kept[piece.uid] = true
	var made: Array[CollisionShape3D] = []
	for piece in wanted:
		if kept.has(piece.uid):continue
		for entry in SolidHandling.authored_shapes(piece.profile,piece.bounds):
			var col = CollisionShape3D.new()
			col.shape = entry.shape
			col.transform = piece.transform*entry.transform
			col.set_meta("assembly_collision",true)
			col.set_meta("physical_uid",piece.uid)
			made.append(col)
	for member in runtime.descendants(root):
		var body: CollisionObject3D = runtime.node(member)
		var gone: Array = _solids(body).map(func(solid):return solid[0]).filter(func(col):return member != root or not kept.has(col.get_meta("physical_uid","")))
		var added: Array[CollisionShape3D] = made if member == root else ([] as Array[CollisionShape3D])
		# Out of the physics world a body changes all its solids at the cost of one.
		var world: RID = PhysicsServer3D.body_get_space(body.get_rid())
		var many: bool = world.is_valid() and gone.size()+added.size() > 8
		if many:PhysicsServer3D.body_set_space(body.get_rid(),RID())
		for col in gone:
			body.remove_child(col)
			col.queue_free()
		for col in added:
			if not body.has_node("CollisionShape3D"):col.name = "CollisionShape3D"
			body.add_child(col)
		if many:PhysicsServer3D.body_set_space(body.get_rid(),world)
		body.set_meta("collision_revision",int(body.get_meta("collision_revision",0))+1)
	carrier.set_meta("solids_wanted",wanted)
	carrier.set_meta("solids_made",_solids(carrier))
	carrier.set_meta("collision_revision",int(carrier.get_meta("collision_revision",0))+1)

## The pieces of a top build that are solid: whose, what shape and where on it.
func _wanted_solids(root: String) -> Array[Dictionary]:
	var wanted: Array[Dictionary] = []
	# A build of hundreds of pieces (a calf engine) counts as few solids once it is mounted.
	var few: Dictionary = {}
	for member in runtime.descendants(root):
		var shapes: Array = runtime.definition(member).get("mounted_shapes",[])
		if shapes.is_empty() or member == root and not model.milestone(member,"ready"):continue
		for inner in runtime.descendants(member):few[inner] = true
		wanted.append({"uid":str(model.assemblies[member].slots[runtime.definition(member).root_slot]),"profile":shapes,"bounds":AABB(),
			"transform":runtime.node(root).global_transform.affine_inverse()*runtime.node(member).global_transform})
	for piece in runtime.visual_pieces(root):
		if few.has(piece.owner):continue
		var visual: MeshInstance3D = piece.visual
		var uid: String = visual.get_meta("component_uid","")
		# Equipment also draws controls (e.g. captive bolts) from source meshes.
		# Only fitted parts belong in the compound. Prepared context has its own shapes.
		if uid.is_empty():continue
		var profile: Array = []
		if model.items.has(uid):profile = model.definitions.parts[model.items[uid].kind].get("collision_shapes",[])
		var sid: String = visual.get_meta("slot_id","")
		if not sid.is_empty():profile = model.slot_definition(piece.owner,sid).get("collision_shapes",profile)
		if visual.has_meta("moving_solids"):profile = visual.get_meta("moving_solids")
		# Pocket hardware remains visible and owned, with carrying collision only
		# when its part or receiving slot authors a deliberate proxy.
		if model.items.has(uid) and model.definitions.parts[model.items[uid].kind].carry_class == "pocket" and profile.is_empty():continue
		# Source bounds, not the rendered mesh: a detailed visual model must not
		# change a part's fallback collision.
		var bounds: AABB = source[visual.get_meta("source_uid")].mesh.get_aabb() if source.has(visual.get_meta("source_uid","")) else visual.mesh.get_aabb()
		wanted.append({"uid":uid,"profile":profile,"bounds":bounds,"transform":piece.transform})
	return wanted

func _same_solids(a: Array, b: Array) -> bool:
	return a.size() == b.size() and range(a.size()).all(func(i):return a[i].uid == b[i].uid and a[i].bounds == b[i].bounds and a[i].profile == b[i].profile and a[i].transform.is_equal_approx(b[i].transform))

## The colliders a body carries now, as they are: anything done to one since shows.
func _solids(body: CollisionObject3D) -> Array:
	var made: Array = []
	for col in body.get_children():
		if col is CollisionShape3D and (body is WorkshopPart or col.has_meta("assembly_collision")):
			made.append([col,col.shape,col.transform,col.disabled])
	return made

func interact(all_stock: bool = false) -> void:
	components.interact(all_stock)

func attach() -> void:
	components.attach_target()

func suspend_build(owner: String, station: String) -> void:
	var body: WorkshopPart = bodies[owner]
	body.held = false
	# Static freeze preserves inherited station transforms between physics ticks.
	body.freeze_mode = RigidBody3D.FREEZE_MODE_STATIC
	body.freeze = true
	body.gravity_scale = 1
	body.linear_velocity = Vector3.ZERO
	body.angular_velocity = Vector3.ZERO
	square_benches()
	body.reparent(stations[station])
	body.transform = station_hold(owner)
	refresh_assembly_collision(owner)

func square_benches() -> void:
	var stands: Node = equipment.get_equipment("work_stands")
	if stands != null:stands.square()

func mount_build(owner: String) -> void:
	var assembly: Dictionary = model.assemblies[owner]
	runtime.mount(assembly.parent,assembly.parent_slot,owner)
	if model.slot_definition(assembly.parent,assembly.parent_slot).get("plug",false):
		equipment.get_equipment("coil_winder").seat_locks(owner,0.0)
	refresh_assembly_collision(assembly.parent)

func drop_selected() -> void:
	var dropped: Dictionary = equipment.drop()
	if dropped.handled:
		hud.toast(dropped.error if not dropped.error.is_empty() else dropped.status,dropped.error.is_empty())
		return
	if not model.held_item().is_empty():components.drop();return
	var held = held_build()
	# Drop with empty hands offers nothing: silent, like E at a target with no E.
	if held.is_empty():return
	var body: WorkshopPart = bodies[held]
	body.held = false
	body.freeze = false
	body.sleeping = false
	body.gravity_scale = 1
	body.linear_velocity = Vector3.ZERO
	model.move_assembly(held,"loose")

func _spawn_loose(uid: String, at_output: bool = false) -> void:
	assert(model.definitions.parts[model.items[uid].kind].carry_class != "pocket","Small items stay in drawers, pockets or assemblies.")
	var item = Part.new()
	item.uid = uid
	item.kind = model.items[uid].kind
	item.collision_layer = PhysicsLayers.LOOSE_PARTS
	item.collision_mask = WORLD_MASK
	add_child(item)
	var visual := _mesh(source_uid(uid))
	if model.definitions.parts[item.kind].has("rolled"):
		visual.mesh = preload("res://scripts/dock_line.gd").rolled(model.definitions.parts[item.kind].rolled)
	item.add_child(visual)
	var part: Dictionary = model.definitions.parts[item.kind]
	var profile: Array = part.get("loose_shapes",part.get("collision_shapes",[]))
	var shape_index = 0
	for entry in SolidHandling.authored_shapes(profile,source[source_uid(uid)].mesh.get_aabb()):
		var col = CollisionShape3D.new()
		col.name = "CollisionShape3D" if shape_index == 0 else "Solid%d"%shape_index
		col.shape = entry.shape
		col.transform = entry.transform
		item.add_child(col)
		shape_index += 1
	loose[uid] = item
	if at_output:
		_place_at_bin(item)
		return
	var desired = camera.global_position-camera.global_basis.z*0.70
	var query = PhysicsRayQueryParameters3D.create(camera.global_position,desired,WORLD_MASK)
	query.exclude = [player.get_rid(),item.get_rid()]
	var hit = get_world_3d().direct_space_state.intersect_ray(query)
	item.global_position = hit.position+hit.normal*0.09 if not hit.is_empty() else desired

## Pickup and fall recovery share the aisle side of the item's shelf.
func _place_at_bin(item: WorkshopPart) -> void:
	var bounds := SolidHandling.bounds(item)
	var center := Vector3(0,maxf(.2,bounds.size.y/2),maxf(.65,.33+bounds.size.z/2))
	item.global_transform = bins[item.kind].global_transform*Transform3D(Basis.IDENTITY,center-bounds.get_center())

func deposit() -> void:
	var holder: Node = hands.payload_holder()
	if holder != null and holder.has_method("brace_point"):
		hud.toast(holder.drop().error)
		return
	# The pocket bar shows the pieces go; an empty pocket offers nothing. No toast
	# either way (AGENTS.md "Player-facing text", rules 4 and 5).
	model.clear_pocket()

func _state_changed() -> void:
	if hud:hud.refresh()
	if components:
		for id in VisualModels.attachment_owners(model,VisualModels.registry()):components.sync_attachments(id)
		for id in _variant_owners():components.refresh_model_variants(id)
	if storage:storage.refresh()
	for id in builds:
		if build_finished(id) and not prepared_flags.get(id,false):_milestone(id,build_prepared(id))
		if build_complete(id) and not completed_flags.get(id,false):_milestone(id)
		prepared_flags[id] = build_finished(id)
		completed_flags[id] = build_complete(id)
	var errors = model.integrity_errors()
	assert(errors.is_empty(),"; ".join(errors))

## A finished build dims the hall and lights up, and chimes; the build itself and
## the step panel show the result, so no toast (AGENTS.md "Player-facing text",
## rule 5). Nothing while a stage is prepared: that work isn't the player's. A build
## finished by its "ready" milestone has never chimed, and adds no sound now
## (user, 2026-12-29).
func _milestone(owner: String, chimes: bool = true) -> void:
	if staging or payoff == null:return
	if chimes and chime and DisplayServer.get_name() != "headless":chime.play()
	payoff.celebrate(owner)

func reset_demo() -> void:
	# Reloading restores the saved workshop, if any, or re-runs a --stage launch or
	# the stage picker's last choice.
	get_tree().reload_current_scene()

## Pause menu Save & quit, and closing the window. A refused save keeps the game
## open on the pause menu with the reason; Quit without saving still leaves.
func save_and_quit() -> void:
	var error: String = save.save_now()
	if error.is_empty():
		get_tree().quit()
		return
	set_paused(true)
	hud.show_save_error(error)

func _notification(what: int) -> void:
	# What the hand holds is let go with the window: the release would never arrive.
	if what in [NOTIFICATION_WM_WINDOW_FOCUS_OUT,NOTIFICATION_APPLICATION_FOCUS_OUT] and desktop_input != null:desktop_input.release_control()
	if what != NOTIFICATION_WM_CLOSE_REQUEST or not started or not save.enabled():return
	# A stage launch saves on close only once the player has changed the build,
	# so inspecting a stage never overwrites the saved workshop.
	if not start_stage.is_empty() and (staging or not save.unsaved()):get_tree().quit()
	else:save_and_quit()

## Pause menu: forget the saved workshop and start again from a fresh launch.
func new_workshop() -> void:
	Save.delete(save_path)
	Save.notice = ""
	menu_start = ""
	reset_demo()

## Stage picker: reload into `stage` exactly as --stage=<stage> launches, or with ""
## into the saved workshop. Restart then repeats the choice.
func start_from(stage: String) -> void:
	menu_start = stage
	reset_demo()

## Overridable orchestration boundary; production always uses the real stage runner.
func create_stage_runner() -> RefCounted:return Stages.new(self)

## Development shortcut: script the sequence up to `stage`, then enter play.
## Supplied progress only; never playtest evidence.
func run_stage(stage: String) -> String:
	if stage not in Stages.ALL:
		var unknown = "Unknown stage '"+stage+"'. Use one of: "+", ".join(Stages.ALL)
		staging = false
		set_paused(true)
		if is_instance_valid(hud):hud.tell(unknown)
		# Headless suites already record the returned message. push_error would
		# fail the regression runner, which treats every ERROR line as a failure.
		if not automated_test:push_error(unknown)
		return unknown
	var title: String = Stages.TITLES[stage]
	staging = true
	_hush()
	# Asked before automated_test is raised below, which would always say no.
	var warm: bool = ShaderWarmup.needed(self)
	# Block live input before the loading bar's first frame, not after it appears.
	var was_automated = automated_test
	automated_test = true
	# A loading bar timed per stage: each earlier stage is supplied, then the
	# browser warms shaders. The toast afterwards names the stage.
	var stage_loading: LoadingScreen = null
	var sequence := Stages.new(self).stages()
	var supplied: Array = ["orientation"] if stage in ["arm_bone","arm_ring","arm_elbow","arm_frame","arm_joint","arm_rams","arm_lines","arm_shells","arm_tray","arm_cooler","arm_wrist","arm_ball","arm_wrist_rams","arm_wrist_power","arm_palm","arm_fingers","arm_grip","arm_mast"] else sequence.slice(0,maxi(0,sequence.find(stage)))
	var ids_by_title := {}
	for id in Stages.TITLES:ids_by_title[Stages.TITLES[id]] = id
	if not was_automated:
		var names: Array = supplied.duplicate()
		if warm:names.append("warmup")
		stage_loading = LoadingScreen.new(self,"stages",names,{"warmup":10000})
	await get_tree().process_frame;await get_tree().process_frame
	# Scripted controls block walking/look so the player can't step into a route.
	set_paused(false)
	var error: String = await create_stage_runner().run_to(stage,func(step_title: String):
		var id: String = ids_by_title.get(step_title,"")
		if stage_loading == null or id == stage_loading.current:return
		stage_loading.mark(id if id in supplied else ("warmup" if warm else "")))
	automated_test = was_automated
	if warm:await ShaderWarmup.run(self,stage_loading)
	if stage_loading != null:stage_loading.finish()
	silence.finish()
	stage_notice=("Started at "+title+" · earlier steps supplied") if error.is_empty() else ("Stage preparation stopped: "+error)
	# The prepared stage is the baseline: only the player's own progress is unsaved.
	save.settle()
	staging = false
	_teach_again()
	set_paused(not error.is_empty())
	if is_instance_valid(hud):
		if error.is_empty():hud.toast(stage_notice,true)
		else:hud.tell(stage_notice)
		hud.refresh_session_status()
	if not error.is_empty():push_error("Stage "+stage+": "+error)
	return error

# Facades kept for the many layout, equipment and test callers.
func material(color: Color, metal: float = 0.0, emissive: bool = false) -> StandardMaterial3D:return primitives.material(color,metal,emissive)
func box(parent: Node3D, pos: Vector3, dimensions: Vector3, mat: Material, solid: bool = false) -> MeshInstance3D:return primitives.box(parent,pos,dimensions,mat,solid)
func sign_text(parent: Node3D, text: String, pos: Vector3, font_size: int = 36, color: Color = Color("d5e2df"), pixel_size: float = 0.008) -> Label3D:return primitives.sign_text(parent,text,pos,font_size,color,pixel_size)
func handle_desktop_input(event: InputEvent) -> void:desktop_input.handle(event)
func _update_crouch(wants_crouch: bool, delta: float) -> void:player_controller.update_crouch(wants_crouch,delta)
func _update_target() -> void:targeting.update_target()
func _update_ghost(access_result: Variant = null) -> void:targeting.update_ghost(access_result)
func _update_markers() -> void:targeting.update_markers()
func _show_assembly_ghost(owner: String = "") -> void:targeting.show_assembly_ghost(owner)
func _aim_score(point: Vector3, radius: float) -> float:return targeting.aim_score(point,radius)
func _visible(point: Vector3, allowed: Array = [], allow_body_hit: bool = false, depth: float = 0.065) -> bool:return targeting.can_see(point,allowed,allow_body_hit,depth)
func _assembly_discovery_hit(owner: String) -> Variant:return targeting.assembly_discovery_hit(owner)
func _target_receivers() -> Array:return targeting.target_receivers()
func _access(allowed: Array = [], check_approach: bool = true) -> String:return targeting.access(allowed,check_approach)
func _snap_guidance_message() -> String:return targeting.snap_guidance_message()
func _carry_placement_error(destination: Transform3D, carried: WorkshopPart = null, receiving: PhysicsBody3D = null) -> String:return targeting.carry_placement_error(destination,carried,receiving)
