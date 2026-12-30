extends RefCounted
## What only its own screws hold: home in the work it is fitted, but stays on the floor hoist's hook until so many of
## them are in. Its connection says so (tools/hoist_hold.py): `hold` {count, screws}, and `short`, how far from its
## place in the owner's frame it hangs until those screws draw it there. floor_hoist.gd owns this.
const RenderGroup = preload("res://scripts/assembly_render_group.gd")
const WORDS := {1:"One more screw",2:"Two screws first",3:"Three screws first",4:"Four screws first"}
const DRAW_SECONDS := .6

var game: Node3D
## The connection whose part hangs on the hook fitted, [owner, slot], or [].
var at: Array = []
## Every connection with a `hold`, [owner, slot].
var places: Array = []
## "owner.slot" -> 0 at its `short`, 1 in its place.
var drawn := {}
var _asked := false

func setup(workshop: Node3D, slots: Array) -> void:
	game = workshop
	places = slots.filter(func(place):return game.model.slot_definition(place[0],place[1]).has("hold"))
	for place in places:
		var hold := _hold(place)
		if not hold.has("short"):continue
		drawn[_key(place)] = 0.0
		for sid in [place[1]]+hold.screws:game.runtime.mounted_poses[_key([place[0],sid])] = _pose.bind(place,sid)
	game.model.changed.connect(func():_asked = true)
	settle()

static func _key(place: Array) -> String:return str(place[0])+"."+str(place[1])
func _hold(place: Array) -> Dictionary:return game.model.slot_definition(place[0],place[1]).hold
func _pose(place: Array, sid: String) -> Transform3D:
	var seat: Transform3D = game.runtime.local_slot_pose(place[0],sid,false)
	return Transform3D(seat.basis,seat.origin+AssemblyRuntime.vec(_hold(place).short)*(1.0-float(drawn[_key(place)])))

## The part that hangs here fitted, or "".
func uid() -> String:return "" if at.is_empty() else str(game.model.assemblies[at[0]].slots.get(at[1],""))
## As it is drawn in the work.
func node() -> Node3D:
	for child in game.runtime.node(at[0]).get_children():
		if child.get_meta("slot_id","") == at[1]:return child
	return game.runtime.node(at[0])

func _left(place: Array) -> int:
	var slots: Dictionary = game.model.assemblies[place[0]].slots;var hold := _hold(place)
	return maxi(0,int(hold.count)-hold.screws.filter(func(sid):return not str(slots[sid]).is_empty()).size())
## Why the hook can't go yet, or "".
func error() -> String:return WORDS.get(0 if at.is_empty() else _left(at),"")

func state() -> Dictionary:
	var result := {}
	for place in places:result["holds:"+str(place[1])] = at == place
	return result

# Drawn home -----------------------------------------------------------------
func _goal(place: Array) -> float:return 1.0 if _left(place) == 0 else 0.0

## A loaded game: all where they belong at once.
func settle() -> void:
	_asked = false
	for place in places:
		if drawn.has(_key(place)):drawn[_key(place)] = _goal(place);_draw(place,false)

func step(delta: float) -> void:
	if not _asked:return
	_asked = false
	for place in places:
		var key := _key(place)
		if not drawn.has(key) or drawn[key] == _goal(place):continue
		drawn[key] = move_toward(drawn[key],_goal(place),delta/DRAW_SECONDS)
		var under_way: bool = drawn[key] != _goal(place)
		_asked = _asked or under_way
		_draw(place,under_way)
		if not under_way:game.refresh_assembly_collision(game.model.top_level(place[0]))

## The part and its screws where they are now, drawn apart from the rest while they move.
func _draw(place: Array, apart: bool) -> void:
	var owner: Node3D = game.runtime.node(place[0])
	if owner == null:return
	var pieces: Array = [place[1]]+_hold(place).screws;var changed := false
	for child in owner.get_children():
		if not child is MeshInstance3D or not child.get_meta("slot_id","") in pieces:continue
		child.transform = _pose(place,child.get_meta("slot_id"))
		if child.has_meta(RenderGroup.SEPARATE_META) != apart:child.set_meta(RenderGroup.SEPARATE_META,true if apart else null)
		changed = true
	if changed:owner.set_meta("visual_revision",int(owner.get_meta("visual_revision",0))+1)
