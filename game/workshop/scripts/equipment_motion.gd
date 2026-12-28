extends RefCounted
## Shared guarded-motion policy. Controllers supply their actual load/rig shapes
## and intentional contact exclusions; this owns the horizon and obstacle feedback.
const Sweep = preload("res://scripts/motion_sweep.gd")
const Names = preload("res://scripts/player_names.gd")
const Refusal = preload("res://scripts/refusal.gd")
const LOOKAHEAD = 0.25
const STRUCTURE = PhysicsLayers.WORLD
const PARTS = PhysicsLayers.LOOSE_PARTS
const ASSEMBLIES = PhysicsLayers.ASSEMBLIES
const PLAYER = PhysicsLayers.PLAYER
const ALL = PhysicsLayers.ALL

## A short reservation in metres, always covering the actual physics step.
## metres_per_unit also accounts for rotation at the outer edge of a load.
static func ahead(current: float, goal: float, step: float, metres_per_unit: float = 1.0) -> float:
	return move_toward(current,goal,maxf(absf(step),LOOKAHEAD/maxf(.001,metres_per_unit)))

static func travel(from: Transform3D, to: Transform3D, radius: float) -> float:
	return from.origin.distance_to(to.origin)+from.basis.get_rotation_quaternion().angle_to(to.basis.get_rotation_quaternion())*radius

## Follow route corners rather than casting a chord across them. `step` is the
## next actual route coordinate, which must be covered even on a long frame.
static func path_ahead(route: Array[Transform3D], current: float, goal: float, step: float, radius: float) -> float:
	var cursor = current
	var remaining = LOOKAHEAD
	var direction = signf(goal-current)
	while absf(cursor-goal) > .00001 and remaining > .00001:
		var index = clampi(floori(cursor+.00001) if direction > 0 else ceili(cursor-.00001)-1,0,route.size()-2)
		var end = minf(goal,index+1) if direction > 0 else maxf(goal,index)
		var scale = maxf(.001,travel(route[index],route[index+1],radius))
		var amount = minf(absf(end-cursor),remaining/scale)
		cursor += direction*amount
		remaining -= amount*scale
	return maxf(cursor,step) if direction > 0 else minf(cursor,step) if direction < 0 else step

static func overlap(equipment: Node, shape: Shape3D, at: Transform3D, excluded: Array[RID], margin: float = .001, mask: int = ALL) -> Dictionary:
	return describe(equipment,Sweep.overlap(equipment.get_world_3d().direct_space_state,shape,at,mask,_passable(equipment,excluded),margin))

static func sweep(equipment: Node, groups: Array, samples: int, pose_at: Callable, excluded: Array[RID], mask: int = ALL, exclusions_at: Callable = Callable()) -> Dictionary:
	var guarded: Array = []
	for group in groups:
		var entry: Dictionary = group.duplicate()
		entry["cast"] = true
		entry["error"] = ""
		guarded.append(entry)
	return describe(equipment,Sweep.sweep(equipment.get_world_3d().direct_space_state,guarded,samples,pose_at,mask,_passable(equipment,excluded),equipment.equipment_id,exclusions_at))

## A gantry front is open to machines from the moment its leaves start to
## open (user decision, 2026-12-19), so its swinging solids are not obstacles.
static func _passable(equipment: Node, excluded: Array[RID]) -> Array[RID]:
	var game: Variant = equipment.get("game")
	var registry: Variant = game.get("equipment") if game is Object and is_instance_valid(game) else null
	var access: Variant = registry.get_equipment("workshop_access") if registry is Object else null
	if not access is Object or not access.has_method("opening_rids"):return excluded
	var rids: Array[RID] = access.opening_rids()
	if rids.is_empty():return excluded
	var result: Array[RID] = excluded.duplicate()
	result.append_array(rids)
	return result

## What takes away a thing that rolls or lies loose, standing at `place`; "" for anything else.
static func away(model, body: Object, place: String) -> String:
	var named: String = Names.obstacle(model,body)
	if named in [Names.EQUIPMENT.parts_trolley,Names.EQUIPMENT.floor_hoist]:return Refusal.away(named,"Roll the %s away from the %s."%[named,place])
	if named == Names.EQUIPMENT.mobile_platform:return Refusal.away(named,"Move the mobile platform away from the %s."%place)
	if named.is_empty() or not body is CollisionObject3D:return ""
	if body.has_meta("hoist_load"):return "Lift the %s away from the %s with the floor hoist."%[Names.inline(named),place]
	return "Move the loose %s away from the %s."%[Names.inline(named),place] if body.collision_layer & PARTS else ""

const CRANE_IN_THE_WAY := "Move the crane clear."
const HITS := "The %s hits the %s. Send it back."
static func describe(equipment: Node, hit: Dictionary) -> Dictionary:
	if hit.is_empty():return {}
	var body = hit.get("collider")
	var kind = "structure"
	var game: Node = equipment.game
	var message = ""
	var hit_scenery = ""
	if is_instance_valid(body):
		if body == equipment.carried_body():
			kind = "hand_load";message = "Move the component in your hands out of the travel area."
		elif body == game.get("player") or body is CollisionObject3D and body.collision_layer & PLAYER:
			kind = "player";message = "Step out of the travel area."
		elif body is WorkshopPart:
			kind = "part"
			var components = game.get("components")
			var title: String = components.title(body.kind) if is_instance_valid(components) and components.has_method("title") else body.kind.replace("_"," ")
			message = "Move the loose %s out of the travel area." % title
		elif body is CollisionObject3D and body.collision_layer & (PARTS | ASSEMBLIES):
			# Node names are internal ids, never player text.
			kind = "part";message = "Move the component out of the travel area."
			# The crane's rider can't move a load on its stand or a build in its rig, and may fly over (crane_ride.gd).
			if str(equipment.get("equipment_id")) == "service_crane" and game.get("model") is AssemblyModel:
				hit_scenery = Names.inline(Names.obstacle(game.model,body)).trim_prefix("prepared ")
				if not hit_scenery.is_empty():message = HITS % ["crane",hit_scenery]
	if kind == "structure":
		# Scenery: name the machine and what it hits (player_names.gd), then the way out.
		var machine: String = Names.EQUIPMENT.get(str(equipment.get("equipment_id")),"machine")
		var hit_name: String = Names.obstacle(game.get("model"),body) if is_instance_valid(body) and game.get("model") is AssemblyModel else ""
		# A dock button runs its tower one way only: move what can move.
		if hit_name == Names.EQUIPMENT.mobile_platform and str(equipment.get("jog")).begins_with("rise"):message = Refusal.away(hit_name,"Move the mobile platform clear.")
		elif hit_name == Names.EQUIPMENT.parts_trolley:message = Refusal.away(hit_name,"Move the parts trolley clear.")
		elif hit_name == Names.EQUIPMENT.floor_hoist:message = Refusal.away(hit_name,"Roll the floor hoist clear.")
		# Left hanging over the leg by a rider who got off: its console, which then glows, flies it to its next trip.
		elif hit_name == Names.EQUIPMENT.service_crane and machine != hit_name:message = Refusal.away(hit_name,CRANE_IN_THE_WAY)
		else:
			message = (HITS % [Names.inline(machine),Names.inline(hit_name)]) if not hit_name.is_empty() else "The %s is blocked. Send it back." % Names.inline(machine)
			hit_scenery = Names.inline(hit_name)
	# `scenery` names what a machine was sent back from; a ridden crane may fly over it.
	var result = {"error":message,"kind":kind,"collider":body,"scenery":hit_scenery}
	equipment.motion_obstruction = result
	return result
