extends Node
## What finishing something looks like (playtest 2026-12-29, PT11): the hall
## dims, a band of light runs along the finished piece from one end to the
## other, the piece glows a moment, and the hall comes back. The player keeps
## full control and nothing about the build changes.
##
## The hall dims by the picture's exposure, one number that both renderers apply
## as they draw: lamps, windows and painted light go down together, nothing is
## baked or compiled, and putting the number back restores all of it exactly.
## The light is a copy of each piece's mesh drawn over it, as a child of that
## piece, so it follows the crane or a turning rig.
const SHADER = preload("res://scripts/payoff.gdshader")
const Outline = preload("res://scripts/interaction_outline.gd")
## How dark the hall goes, 1 being its own light.
const DIM := .32
## Seconds: the hall goes dark, the band runs, the glow holds, the hall comes back.
const PIECE = {"dark":.2,"sweep":1.0,"hold":.35,"back":.45}
## A whole section: a foot, a leg, the hip.
const SECTION = {"dark":.35,"sweep":2.1,"hold":.8,"back":.8}
## The band is a warm white; what it has passed glows in the green of done.
const BAND = Color("fff4d6")
const GLOW = Color("58e0a4")
const BAND_LIGHT := 1.5
const GLOW_LIGHT := .45
## The browser adds light after its tone curve, where the same amount shows more.
const BROWSER_LIGHT := .6
## The band's width: a share of the piece's length, within these in metres.
const WIDTH_SHARE := .16
const WIDTH_METRES = [.02,.7]
## The pieces with the broadest side get the light, up to so many draw calls (one for each
## surface of a copy). On a build of hundreds the rest are too small for it to show.
const MOST_DRAWS := 340
## Chapters whose last step finishes a whole section, and what it is.
const SECTIONS = {"left_foot_sole":"foot","hip_armour":"pelvis","left_calf":"left_leg","right_leg_build":"right_leg",
	"chest_base_floor":"chest_base","core":"power_core","face":"pelvis"}
## What marks a mesh as part of a build: a part, a supplied module's part, or a
## merged drawing of several (hardware, an armour shell).
const PIECE_METAS = ["component_uid","source_uid","assembly_render_proxy","merge_group"]
var game: Node
var environment: Environment
var bright := 1.0
var browser := false
## One entry for each piece the light is on: {"owner", "times", "at", "material", "copies", "axis", "start", "length"}.
var running: Array[Dictionary] = []
## Finished since the last frame, as [owner, section].
var due: Array = []
## 0 the hall's own light, 1 dark.
var dark := 0.0
var _finished: Dictionary = {}
## A section's chapter -> its steps as [owner, page], the last one first.
var _steps: Dictionary = {}

func setup(workshop: Node) -> void:
	game = workshop
	name = "Payoff"
	environment = game.get_world_3d().environment
	bright = environment.tonemap_exposure
	browser = RenderingServer.get_current_rendering_method() == "gl_compatibility"
	for chapter in game.manual_progress._data.chapters:
		if not chapter.id in SECTIONS:continue
		_steps[chapter.id] = chapter.steps.map(func(step):return [str(step[0]),int(step[1])])
		_steps[chapter.id].reverse()
	# What is finished already, loaded or supplied, is not news.
	for chapter in _steps:_finished[chapter] = _section_done(chapter)
	game.manual_progress.updated.connect(_sections_changed)
	set_process(false)

static func new_material() -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = SHADER
	material.set_shader_parameter("band_color",BAND)
	material.set_shader_parameter("glow_color",GLOW)
	return material

## Runs the payoff on a finished assembly, whatever it stands or hangs on. One
## that comes while another runs keeps the hall dark; the hall comes back once.
## Starts on the next frame, once the piece that finished it is in the scene. Not behind
## the menu: Esc can beat the manual's word of a finished section by a moment.
func celebrate(owner: String, section: bool = false) -> void:
	if game.paused:return
	due.append([owner,section])
	set_process(true)

func _start(owner: String, section: bool) -> void:
	var members: Array[String] = game.runtime.descendants(owner)
	# A build that is part of one just finished shares its light.
	for other in running:
		if other.section and owner in game.runtime.descendants(other.owner):return
	for i in range(running.size()-1,-1,-1):
		if running[i].owner in members:_end(i)
	var pieces := _pieces(members)
	if pieces.is_empty():return
	var entry := {"owner":owner,"section":section,"times":SECTION if section else PIECE,"at":0.0,"material":game.milestone_material.duplicate(),"copies":[]}
	for piece in pieces:
		var copy := MeshInstance3D.new()
		copy.mesh = piece.mesh
		copy.material_override = entry.material
		copy.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		copy.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		# A cue over a piece, not a piece: outlines and merged drawings pass it by.
		copy.set_meta(Outline.OUTLINE_META,true)
		piece.add_child(copy)
		entry.copies.append(copy)
	_measure(entry,pieces)
	running.append(entry)

## The meshes drawn for these assemblies, the broadest first. By area, not length: a long
## thin rod shows less than a compact armour plate.
func _pieces(members: Array[String], most: int = MOST_DRAWS) -> Array:
	var found: Dictionary = {}
	for member in members:
		var node: Node3D = game.runtime.node(member)
		if node.is_visible_in_tree():_drawn(node,found)
	var row: Array = found.keys().map(func(piece):
		var box: Vector3 = (piece.global_transform*piece.mesh.get_aabb()).size
		return [maxf(box.x*box.y,maxf(box.y*box.z,box.z*box.x)),piece])
	row.sort_custom(func(a,b):return a[0] > b[0])
	var draws := 0
	var fit := 0
	while fit < row.size():
		draws += row[fit][1].mesh.get_surface_count()
		if draws > most:break
		fit += 1
	# A pair stays alike: with no room for the right one, the left stays dark too.
	if fit < row.size():
		var next: float = row[fit][0]
		while fit > 0 and row[fit-1][0] < next*1.01:fit -= 1
	return row.slice(0,fit).map(func(entry):return entry[1])

## A supplied module keeps its parts in a node of their own below its body.
func _drawn(node: Node, found: Dictionary) -> void:
	for child in node.get_children():
		if not child is Node3D or not child.visible or child.has_meta(Outline.OUTLINE_META):continue
		if child is MeshInstance3D and child.mesh != null and child.layers != 0 and PIECE_METAS.any(child.has_meta):found[child] = true
		_drawn(child,found)

## The band runs along the piece's longest side: up a standing piece, and
## otherwise from the player's left to the right. Kept in the assembly's own
## frame, so it holds as the piece moves.
func _measure(entry: Dictionary, pieces: Array) -> void:
	var frame: Node3D = game.runtime.node(entry.owner)
	var into := frame.global_transform.affine_inverse()
	var box := AABB()
	for i in pieces.size():
		var part: AABB = into*pieces[i].global_transform*pieces[i].mesh.get_aabb()
		box = part if i == 0 else box.merge(part)
	var side := box.get_longest_axis_index()
	var axis := Vector3.ZERO
	axis[side] = 1.0
	var way: Vector3 = (frame.global_basis*axis).normalized()
	if (way.y if absf(way.y) > .7 else way.dot(game.camera.global_basis.x)) < 0:axis = -axis
	entry.length = maxf(box.size[side],.001)
	entry.axis = axis
	entry.start = box.get_center().dot(axis)-entry.length*.5
	var metres: float = entry.length*(frame.global_basis*axis).length()
	entry.width = clampf(metres*WIDTH_SHARE,WIDTH_METRES[0],WIDTH_METRES[1])/metres

func _process(delta: float) -> void:
	step(delta)

func step(delta: float) -> void:
	for entry in due:_start(entry[0],entry[1])
	due.clear()
	var held := false
	for i in range(running.size()-1,-1,-1):
		var entry: Dictionary = running[i]
		entry.at += delta
		if entry.at >= _until_back(entry.times)+entry.times.back or not is_instance_valid(game.runtime.node(entry.owner)):
			_end(i)
			continue
		if entry.at < _until_back(entry.times):held = true
	var times: Dictionary = running[-1].times if not running.is_empty() else PIECE
	dark = move_toward(dark,1.0 if held else 0.0,delta/(times.dark if held else times.back))
	if dark == 0.0:environment.tonemap_exposure = bright
	else:environment.tonemap_exposure = bright*lerpf(1.0,DIM,smoothstep(0.0,1.0,dark))
	for entry in running:_light(entry)
	if running.is_empty() and dark == 0.0:set_process(false)

static func _until_back(times: Dictionary) -> float:return times.dark+times.sweep+times.hold

## The band's place and strength at this moment. What the dark takes from the
## picture is given back to the light.
func _light(entry: Dictionary) -> void:
	var times: Dictionary = entry.times
	var run := clampf((entry.at-times.dark*.5)/times.sweep,0.0,1.0)
	var fading := 1.0-clampf((entry.at-_until_back(times))/times.back,0.0,1.0)
	var against := bright/environment.tonemap_exposure*(BROWSER_LIGHT if browser else 1.0)
	var into: Transform3D = game.runtime.node(entry.owner).global_transform.affine_inverse()
	var axis: Vector3 = entry.axis/entry.length
	var row: Vector3 = into.basis.transposed()*axis
	var material: ShaderMaterial = entry.material
	material.set_shader_parameter("along",Vector4(row.x,row.y,row.z,axis.dot(into.origin)-entry.start/entry.length))
	material.set_shader_parameter("width",entry.width)
	material.set_shader_parameter("head",lerpf(-entry.width*.2,1.0+entry.width*3.0,run))
	material.set_shader_parameter("band",BAND_LIGHT*against*fading)
	material.set_shader_parameter("glow",GLOW_LIGHT*against*fading*fading)

func _end(index: int) -> void:
	for copy in running[index].copies:
		if is_instance_valid(copy):copy.queue_free()
	running.remove_at(index)

## Ends every payoff at once and gives the hall its light back: the pause menu, a
## stage starting, the scene leaving.
func cancel() -> void:
	due.clear()
	for i in range(running.size()-1,-1,-1):_end(i)
	dark = 0.0
	if environment != null:environment.tonemap_exposure = bright
	set_process(false)

func _exit_tree() -> void:
	cancel()

func _section_done(chapter: String) -> bool:
	return _steps[chapter].all(func(step):return game.manual_progress.status(step[0],step[1]) == "done")

func _sections_changed() -> void:
	for chapter in _steps:
		if _finished[chapter] or not _section_done(chapter):continue
		_finished[chapter] = true
		if game.started and not game.staging:celebrate(SECTIONS[chapter],true)
