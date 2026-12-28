extends "res://tests/kit/stage_section.gd"
## Shared by the crane hook ride cases on the hip delivery (crane_ride_test,
## crane_ride_landing_test): the rider's scripted keys and steering, the rig
## clearance check and the manual step readers. Each case starts from its own
## staged-save fixture and stays independent.
var crane: Node
var ride: Node3D
var fixture: Node
var driver: RefCounted
const UPPER_BAND_Z = 23.4
## Each case's summary label and evidence file.
var summary_label := "CRANE_RIDE"
var evidence := "res://verification/crane-ride.json"
var evidence_scope := ""

func bind() -> void:
	crane=game.equipment.get_equipment("service_crane");ride=crane.ride
	fixture=game.equipment.get_equipment("module_supports")

func hold(keys: Array, count: int) -> void:
	for code in keys:game.scripted_controls[code]=true
	await frames(count)
	for code in keys:game.scripted_controls[code]=false
	await frames(2)

func release_keys() -> void:
	for code in [KEY_W,KEY_A,KEY_S,KEY_D,KEY_SPACE,KEY_C]:game.scripted_controls[code]=false

## Steer by eye: face the goal and hold W, braking in time; Space/C for height.
func fly_to(goal: Vector3, loaded: bool, tolerance: float = .12, limit: int = 1500, required: bool = true) -> bool:
	for tick in limit:
		var at: Vector3=ride.load_frame.origin if loaded else crane._beam_pose().origin
		var gap: Vector3=goal-at
		var flat=Vector2(gap.x,gap.z)
		var speed=Vector2(ride.velocity.x,ride.velocity.z).length()
		if flat.length()<tolerance and absf(gap.y)<tolerance:
			release_keys()
			if ride.velocity.length()<.01:return true
		else:
			if flat.length()>.02:game.player.rotation.y=atan2(-gap.x,-gap.z)
			game.scripted_controls[KEY_W]=flat.length()>tolerance*.5+speed*speed/(2*float(ride.spec.braking))
			var rise=absf(ride.velocity.y)
			game.scripted_controls[KEY_SPACE]=gap.y>tolerance*.5+rise*rise/(2*float(ride.spec.braking))
			game.scripted_controls[KEY_C]=gap.y<-tolerance*.5-rise*rise/(2*float(ride.spec.braking))
		await frames(1)
	release_keys()
	if required:expect(false,"rider reaches "+str(goal)+" from "+str(ride.load_frame.origin if loaded else crane._beam_pose().origin)+": "+ride.blocked_reason)
	return false

## The landing lamps drawn anywhere, housing and lens together, and whether each has something solid within 3 cm under it.
func lamps_drawn() -> Array:
	var drawn: Array=[]
	for node in ride.get_children():
		if node is MeshInstance3D and node.mesh==ride.lamp_model.mesh and node.is_visible_in_tree():drawn.append(node)
	return drawn

func lamps_stand(when: String) -> void:
	var drawn := lamps_drawn()
	expect(drawn.size()==2,"the trip's two landing lamps are drawn "+when+": "+str(drawn.size()))
	for lamp in drawn:
		var at: Vector3=lamp.global_position
		var under: Dictionary=game.get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(at+Vector3.UP*.02,at+Vector3.DOWN*.03,PhysicsLayers.WORLD_MASK))
		expect(not under.is_empty() and lamp.get_node("Lens").is_visible_in_tree(),"and each stands on something, its lens between base and cap: "+str(at))

## No crane rig part may pass through the platform where the rider stands.
func rig_clear(when: String) -> void:
	var deck: Vector3=ride._deck_world()
	var room=AABB(deck-Vector3(.74,0,.74),Vector3(1.48,2.0,1.48))
	var parts: Array=[]
	var spreader: Array=crane.rig_bar.find_children("*","MeshInstance3D",true,false)
	var hanger: Array=ride.root.get_node("Hanger").find_children("*","MeshInstance3D",true,false)
	var hook: Array=[ride.root.get_node("HookBlock"),ride.root.get_node("HookBlock/FloorSpot")]
	for node in spreader+crane.end_nodes.values()+crane.cables.values()+[crane.mast_cable]+hanger+hook:
		if node.is_visible_in_tree() and (node.global_transform*node.get_aabb()).intersects(room):parts.append(str(node.name))
	expect(parts.is_empty(),"crane rig stays out of the platform "+when+": "+str(parts))

var crossed_while_opening := false
## Records whether the load enters the leaf band before the leaves stop.
func watch_crossing(access: Node) -> void:
	while not access.front_open("upper"):
		if ride.load_frame.origin.z>=UPPER_BAND_Z:crossed_while_opening=true
		await frames(1)

## The hip delivery page: call, ride onto the hip, engage the magnets, open the
## upper gantry, carry the hip into position, land, release, close the jaws.
const PICKUP_STEP = 1
const ENGAGE_STEP = 2
const UPPER_STEP = 3
const CARRY_STEP = 4
const LAND_STEP = 5
const RELEASE_STEP = 6
const JAWS_STEP = 7

func current_step() -> int:
	return int(preload("res://scripts/manual_objectives.gd").evaluate(game,"pelvis",game.runtime.definition("pelvis").manual[0]).current)

func _cue_entries() -> Array:
	game.manual_progress.refresh()
	var guidance=game.manual_control_guidance
	guidance.refresh()
	var entries: Array=guidance.machine.manual_control_entries(guidance.objective) if is_instance_valid(guidance.machine) else []
	entries.append_array(guidance._performing_entries())
	return entries

## Whether the manual's current step cues this control (at any distance).
func cued(node: Node3D) -> bool:
	return _cue_entries().any(func(entry):return entry.node==node)

## Whether the guidance actually draws this control's glow this frame.
func drawn_cue(node: Node3D) -> bool:
	return game.manual_control_guidance.visible_controls.has(node)

func cued_machine_control(id: String) -> bool:
	var machine=game.equipment.get_equipment(id)
	return _cue_entries().any(func(entry):return machine.is_ancestor_of(entry.node) or machine.controls().any(func(own):return own.node==entry.node))

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence(evidence,{"scope":evidence_scope,"checks":checks})
	print(summary_label," ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
