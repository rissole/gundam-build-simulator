extends "res://tests/kit/rig_input_section.gd"
## The knee ram by hand (scripts/knee_ram.gd, scripts/rig_ram.gd), from the knee
## fork seated on its crane with its axle still to come (stage_recipes.gd
## <side>_knee_axle): the player stands on the walkway, clicks the axle into the
## bore, holds E on the ram's bar and works S. Nothing here calls the machine's
## kit_* interface but to read it.
const Ram = preload("res://scripts/knee_ram.gd")
var PATH := "user://knee-ram-test-%d.json" % OS.get_process_id()
const Save = preload("res://scripts/workshop_save.gd")
var ram: Node
var rec: Dictionary
var own: RefCounted
var leg: String
var id: String

func side() -> String:return "left"

func begin_ram() -> bool:
	leg = side()+"_leg"
	if not await begin(side()+"_knee_axle"):return false
	bind()
	return true

func bind() -> void:
	ram = game.equipment.get_equipment("knee_ram");rec = ram.rams[leg];id = rec.id;own = ram.kit.own[id]

## Takes the axle from its shelf (supplied carry) and clicks it into the bore
## from the walkway.
func axle_in(label: String, settle: int = 20) -> bool:
	driver.stage_pose(label,ram._stand(leg));await frames(3)
	if game.model.held_item().is_empty():game.components.collect(game.model.slot_definition(leg,"axle").accepts);await frames(3)
	driver.look(game.components.slot_point(leg,"axle"));await frames(settle)
	driver.click();await frames(1);driver.click(MOUSE_BUTTON_LEFT,false,false);await frames(2)
	expect(ram.fitted(leg),label+": the axle goes into the bore from the walkway ("+game.hud.toast_label.text+")")
	return ram.fitted(leg)

## Waits for the ram to come down (`down`) or to fold away. Seconds taken.
func wait_ram(down: bool, limit: int = 360) -> float:
	for tick in limit:
		if ram.standing(leg) if down else not rec.out:return tick/60.0
		await frames(1)
	return INF

## Draws the held ram for `ticks`, or right back. Seconds drawn.
func draw(ticks: int = 200) -> float:
	driver.key(KEY_S)
	var n := 0
	while n < ticks and not (own.state == "draw" and own.x <= -own.DRAW):await frames(1);n += 1
	return n/60.0

## Lets S go and waits for the ram to land and hang still. {drove, landed (s),
## speed, still (s)}.
func swing() -> Dictionary:
	var from: float = rec.driven;var tolls: int = _cue("toll")
	driver.key(KEY_S,false)
	var n := 0
	while n < 200 and _cue("toll") == tolls and not (own.state.is_empty() and n > 2):await frames(1);n += 1
	var out := {"landed":n/60.0,"speed":own.landed,"struck":_cue("toll") > tolls,"pitch":ram.kit.parts[id].players.one.pitch_scale}
	while n < 500 and not (own.still() and rec.blow.is_empty()):await frames(1);n += 1
	out.still = n/60.0;out.drove = rec.driven-from
	return out

func _cue(sound: String) -> int:return int(ram.kit.cues(id).get(sound,0))
## How far the axle stands out of its seat, as drawn, and where the seat is.
func seat() -> float:return rec.side*((game.runtime.node(leg).global_transform*game.runtime.local_slot_pose(leg,"axle",false)).origin.x-rail.index_x)
func axle_x() -> float:return rec.side*(ram._axle_mesh(leg).global_position.x-rail.index_x)

## The share of the axle's free end (its face and the side toward the player)
## that the ram's bar leaves in sight from here, and whether it is in frame.
func axle_seen() -> Dictionary:
	var eye: Vector3 = game.camera.global_position;var space = game.get_world_3d().direct_space_state
	var mesh: MeshInstance3D = ram._axle_mesh(leg);var box: AABB = mesh.global_transform*mesh.mesh.get_aabb()
	var middle := box.get_center();var end: float = box.end.x if rec.side > 0 else box.position.x
	var seen := 0;var all := 0;var frame := 0
	for ring in 5:
		for k in 16:
			var out := Vector3(0,sin(TAU*k/16),cos(TAU*k/16))
			var p: Vector3;var normal: Vector3
			if ring == 0:p = Vector3(end,middle.y,middle.z)+out*.10;normal = Vector3(rec.side,0,0)
			else:p = Vector3(end-rec.side*(ring-.5)/4*(.04+Ram.PROUD-rec.driven),middle.y,middle.z)+out*box.size.y/2;normal = out
			if normal.dot(eye-p) <= 0:continue
			all += 1
			var query := PhysicsRayQueryParameters3D.create(eye,p,PhysicsLayers.WORLD)
			var hit: Dictionary = space.intersect_ray(query)
			if hit.is_empty() or not hit.collider in [ram.rams[leg].bar,ram.rams[leg].beam]:seen += 1
			if game.camera.is_position_in_frustum(p):frame += 1
	return {"seen":float(seen)/all,"frame":float(frame)/all}

## Written to disk with the bar drawn, then launched from it.
func reload() -> void:
	driver.stage_pose("at the bar",ram._stand(leg));await frames(2)
	await take(ram,id,"before the reload","Swing");await draw(40)
	var feet: Vector3 = game.player.global_position
	var error: String = Save.new(game,PATH).write(game.save.snapshot())
	expect(error.is_empty(),"the save writes with the bar drawn: "+error)
	driver.key(KEY_E,false);driver.key(KEY_S,false)
	game.free();await frames(2)
	await launch(PATH)
	expect(game.restored_save,"the save loads")
	expect(is_equal_approx(rec.driven,Ram.BLOW) and is_equal_approx(axle_x(),seat()+Ram.PROUD-Ram.BLOW),"the axle is where the blow left it (%.3f m out)"%(axle_x()-seat()))
	expect(ram.standing(leg) and own.still(),"its ram hangs ready over it")
	expect(game.player.global_position.distance_to(feet) < .1,"the player stands where they saved")
	Save.delete(PATH)

func launch(path: String) -> void:
	game = instantiate_workshop(self,{"save_path":path});await frames(8);game.set_paused(false)
	game.save.path = "";game.save_path = ""
	rail = game.equipment.get_equipment("leg_rail");driver = PlayerDriver.new(game);bind()

func finish_ram(tag: String) -> void:
	var passed = checks.all(func(check):return check.passed)
	print(tag," PASS " if passed else " FAIL ",checks.size()," checks")
	game.free();quit(0 if passed else 1)
