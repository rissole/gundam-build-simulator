extends "res://scripts/equipment.gd"
## The floor hoist (models/rigs/chest-hoist): a counterbalanced stacker rolled by its
## push bar, pumped up stroke by stroke and let down with a valve knob. Its hook takes
## a heavy part by its eyes with a chain sling and stands it on any flat ground.
## Front is -z. Numbers, solids and loads: workshop-layout.json workshop.floor_hoist
## (author_workshop_blockout.py floor_hoist()). A part on the hook is at the model
## location "support:floor_hoist", one set down at "floor"; where it stands is `laid`.
## A part on a shelf is taken from there if it lies eyes up with room over it for the
## sling and the arm: where its bin shows it (part_storage.gd "ShelfPart") is `waiting`.
const RigKit = preload("res://scripts/rig_kit.gd")
const WayArrows = preload("res://scripts/way_arrows.gd")
const RigSounds = preload("res://scripts/rig_sounds.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const Names = preload("res://scripts/player_names.gd")
const HoistHold = preload("res://scripts/hoist_hold.gd")
const Straps = preload("res://scripts/load_straps.gd")
const SUPPORT := "floor_hoist"
const PAINTS := {"yellow":"marking","steel":"worn"}
## It turns about its front wheels, which don't swivel.
const AXLE := -.50
const BAR := Vector3(0,1.03,.59)
const PUMP := Vector3(.20,.48,.46)
const VALVE := Vector3(-.21,.48,.48)
const NEAR := 4.0
## What it covers of the floor.
const ROUND := AABB(Vector3(-.45,0,-.65),Vector3(.90,1,1.26))
## What its wheels stand on: only its toes reach out over an edge.
const WHEELS := AABB(Vector3(-.42,0,-.52),Vector3(.84,1,1.05))
## Metres behind the bar the pusher stands, how far a brush may push them off that, and the least room.
const STAND_OFF := .52
const ARM := .40
const ELBOW := .30
## Metres a second and seconds to full speed: empty, and with a part on the hook.
const WALK := [2.0,1.1]
const RUN := [2.9,1.4]
const PICK_UP := [.7,1.3]
const TURN := [1.0,.6]
const LOCK := .15
const FLOOR_STEP := .03
const SLOT := .015
## The handle's stops in degrees over from upright, degrees a pixel, and degrees a second it can be moved.
const HANDLE := [8.0,58.0]
const HANDLE_PIXEL := .22
const HANDLE_PACE := [170.0,95.0]
## The knob's full turn in degrees, degrees a pixel, metres a second wide open, and the last stretch eased.
const KNOB := 150.0
const KNOB_PIXEL := .5
## Open this far it lets the hook down. Before that arrowheads on its far rim show which way it opens:
## degrees round it, how far out of its middle, over it, and their size.
const OPENS := 6.0
const HEADS := {"round":[-90.0,-45.0,0.0,45.0],"out":.075,"over":.03,"size":.5}
const SINK := .32
const EASE := .10
## The sling: ring to leg, a leg's length, a leg's root beside the middle, and an eye's height.
const RING := .044
const LEG := .340
const ROOT := .012
const EYE := .041
## Slack: where along a leg its forged hook starts, how high over the face a lying link's middle stays,
## and how steeply the hook can rise into its eye without coming under that.
const HOOK_FROM := .237
const LIE := .016
const HOOK_RISE := .2
## The hook may be this far beside the part's balance point, this much lower than the tight chain, and sink on.
const BESIDE := .22
const BAY := .45
const SLACK := .16
## The arm's top over the hook's seat, and how far a part on a shelf must be lifted to be drawn out.
const OVER := .30
const FREE := .06
## Seconds a held key may push at something before the reason shows, and what a swinging part keeps of its speed.
const HELD_UP := .35
const BOUNCE := .25
const DAMPING := 1.3
const SWING_MOST := .30
const YAW_PULL := 5.0
const YAW_DAMPING := 2.2
const CLEAR := .004
## How far into the part its own hull stays under it, how much of its lean a part gets back in a second,
## and how far the machine has to get before a reason goes.
const SKIN := .001
const LEAN_BACK := 2.5
## A part goes into the work along its slot's `way`: this far beside that line, this much too
## high or low and turned, the work lets it in, and it is drawn onto the line this fast.
const GUIDE := .10
const GUIDE_HIGH := .06
const GUIDE_TURN := .22
## Pumped up more than it needs, a part still goes down onto its place from this far over its way in.
const TOO_HIGH := .30
const GUIDE_PULL := 8.0
const GUIDE_LEAD := .03
## It is home this near its place. From home it must come this far out before it goes home again by itself.
const HOME_IN := .012
const HOME_OUT := .05
## Metres over the floor from its place within which the work speaks of its line, not of coming nearer.
const AT_WORK := .8
## Within which a part from above is turned straight for its place, and lets the place show through it.
const TURN_BY := 1.5
const CART_NEAR := 5.0
## A part longer than that is turned before it comes near the work: so far off, and its own half length.
const TURN_ROOM := .5
## A part let down from above comes over its place this share of its way up.
const OVER_IT := .6
## So far beside the side a level way in is come to from, in degrees, the pusher is led round to it: from the first, until
## within the second. Narrower where something stands beside the way (`stood`). The spot is so far out, the part's middle that
## much before its place.
const ROUND_SIDE := [35.0,20.0]
const NARROW_SIDE := [8.0,4.0]
const COME_OUT := [1.0,.7,1.3]
const GOT_AWAY := .03
## No further under a part than this is what carries it: a rack's rubber is drawn, not solid.
const CARRIED := .08
const EDGE := .02
const READY := Color("5fe08a")

var data: Dictionary
var body: AnimatableBody3D
var parts: Dictionary = {}
var solids: Dictionary = {}
## The hook seat's height; the inner mast rises half as far.
var height := .4
var speed := 0.0
var spin := 0.0
var gripped := false
var pumping := false
var lowering := false
## The handle's angle over from upright and where the hand wants it; the knob's opening in degrees.
var stroke := 8.0
var pull := 8.0
var opening := 0.0
var _ways: WayArrows
var moving: bool:
	get:return speed != 0.0 or spin != 0.0 or lowering or pumping
## Where each part it set down stands: uid -> its balance point's transform, eyes up.
var laid: Dictionary = {}
## The next part of each kind it can take off a shelf: uid -> the same.
var waiting: Dictionary = {}
var bodies: Dictionary = {}
var load_uid := ""
## On the hook but standing on the ground, the chain slack.
var seated := false
## Physics ticks since anything carried it.
var _bare := 0
var _bob := Vector3.ZERO
var _drift := Vector2.ZERO
var _yaw := 0.0
var _yaw_speed := 0.0
var _yaw_from := 0.0
## Where the machine was when the part was last moved, and how much of the chain's lean the part has: 0 upright.
var _swung_at := Transform3D.IDENTITY
var _lean := 0.0
var _feet := Vector3.ZERO
var _dirty := true
## What hangs here fitted until its screws hold it.
var _hold := HoistHold.new()
var _of_kind: Dictionary = {}
var _counted := -1
var _sling: Node3D
## Each leg's pieces for the slack chain: node, how far down the leg its middle is.
var _links: Dictionary = {}
var _laid_for: Dictionary = {}
var _eyes: Array[MeshInstance3D] = []
var _cart_at: Transform3D
var _pin: MeshInstance3D
var _straps: Straps
var _strap_look: Material
var _belts: Array[MeshInstance3D] = []
var _mark: Node3D
var _glow: Dictionary = {}
var _voices: Dictionary = {}
var _rolled := 0.0
var _pressed := 0.0
var _why := ""
var _held_why := ""
var _held_way := {}
var _got := 0.0
## The connections the hoist fills, [owner, slot], and the one the part on the hook goes into next:
## {"owner", "sid", "to", "way", "far"}, `to` where it hangs when it is home, `way` the way out.
var _takes: Array = []
var _takes_of := -1
var _place: Dictionary = {}
var _came_out := true
var _coming_round := false

func setup(workshop: Node3D, layout: Node) -> void:
	game = workshop;equipment_id = "floor_hoist";name = "FloorHoist"
	data = layout.layout().workshop.floor_hoist
	height = data.hook[0]
	game.model.support_definitions[SUPPORT] = {"parts":data.loads.keys(),"out_of_reach":data.loads.keys()}
	body = AnimatableBody3D.new();body.name = "FloorHoistBody";body.sync_to_physics = false
	body.collision_layer = PhysicsLayers.WORLD;body.collision_mask = 0
	body.set_meta("player_name","floor hoist");add_child(body)
	for model in [["base",Vector3.ZERO],["mast",Vector3.ZERO],["carriage",Vector3.ZERO],["pump",PUMP],["valve",VALVE]]:_draw("floor_hoist_"+model[0],model[1])
	for group in data.solids:
		solids[group] = []
		for box in data.solids[group]:
			var solid := CollisionShape3D.new();solid.shape = BoxShape3D.new()
			solid.shape.size = Vector3(box[1]-box[0],box[3]-box[2],box[5]-box[4])
			body.add_child(solid)
			solids[group].append({"node":solid,"at":Vector3(box[0]+box[1],box[2]+box[3],box[4]+box[5])/2})
	Hold.set_hold_handler(parts.Bar,_push);Hold.set_hold_handler(parts.Handle,_pump);Hold.set_hold_handler(parts.Knob,_lower)
	for colour in {"ready":READY,"far":Color(game.SNAP_DISTANT_COLOR,1)}.keys():
		var paint := StandardMaterial3D.new();paint.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		paint.albedo_color = READY if colour == "ready" else Color(game.SNAP_DISTANT_COLOR,1);_glow[colour] = paint
	var strap := BoxMesh.new();strap.size = Vector3(.028,1,.004);strap.material = game.material(Color("1c2025"),0.0)
	for i in 4:
		var belt := MeshInstance3D.new();belt.mesh = strap;belt.name = "Belt_%d"%i;body.add_child(belt);_belts.append(belt)
	_sling = Node3D.new();_sling.name = "Sling";add_child(_sling);_sling.top_level = true
	RigKit.add(_sling,"chain_sling","Ring")
	for leg in ["Leg_L","Leg_R"]:_split(RigKit.add(_sling,"chain_sling",leg,RigKit.at("chain_sling",leg)))
	for i in 2:
		var eye := RigKit.add(self,"eye_bolt","Eye");eye.top_level = true;eye.name = "Eye_%d"%i;_eyes.append(eye)
	_pin = RigKit.add(self,"lift_pin","Pin");_pin.top_level = true;_pin.name = "Pin"
	_straps = Straps.new();_straps.setup(game,2);_straps.top_level = true;_strap_look = _straps.material_override;add_child(_straps)
	_ways = WayArrows.new();add_child(_ways);_ways.setup(game.runtime);_ways.top_level = true
	_mark = Node3D.new();_mark.name = "Landing";add_child(_mark);_mark.top_level = true
	for i in 4:
		var strip := MeshInstance3D.new();strip.mesh = BoxMesh.new();strip.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF;_mark.add_child(strip)
	game.model.changed.connect(func():_dirty = true)
	_hold.setup(game,_slots())
	_stand(_home(data.home));_pose()

static func _home(at: Array) -> Transform3D:return Transform3D(Basis(Vector3.UP,deg_to_rad(at[2])),Vector3(at[0],0,at[1]))

func _draw(model: String, at: Vector3) -> void:
	# A caster's wheel goes round with its fork, a needle and a hook with what carries them.
	var root := Node3D.new();root.name = model;root.position = at;body.add_child(root);parts[model] = root
	for node in RigKit.parts(model):
		var under: Node3D = parts["Caster_"+node.right(1)] if str(node).begins_with("Roller_") else root
		var rest := RigKit.at(model,node)
		if under != root:rest = RigKit.at(model,under.name).affine_inverse()*rest
		parts[node] = RigKit.add(under,model,node,rest,[],PAINTS)
	for node in parts:
		if parts[node] is MeshInstance3D and node in ["Base","Mast","Carriage"]:parts[node].cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON

# The load --------------------------------------------------------------------
func _kind(uid: String) -> String:return game.model.items[uid].kind if game.model.items.has(uid) else ""
func _named(uid: String) -> String:return Names.brief(Names.part(game.model,_kind(uid)))
## Its weight and its eyes: a copy that goes in turned over has its own.
func _spec(uid: String) -> Dictionary:
	var row: Dictionary = data.loads[_kind(uid)]
	return row.get("copies",{}).get(uid,row)
static func _vec(at: Array) -> Vector3:return Vector3(at[0],at[1],at[2])

## Half the way between its eyes, along the sling.
func _half(uid: String) -> float:
	var eyes: Array = _spec(uid).eyes
	return _vec(eyes[0]).distance_to(_vec(eyes[-1]))/2

## The chain's end over the face the eyes stand on; a hollow part hangs by the lift pin through its own
## cross hole, `pin` under its top. A part without eyes hangs in `strap`s, round it where its eyes would stand:
## {"loop": how far their upper end is over it, "round": its section there, y0, y1, z0, z1}.
func _rise(uid: String) -> float:
	var spec := _spec(uid)
	return -float(spec.pin) if spec.has("pin") else float(spec.strap.loop) if spec.has("strap") else EYE

## A single strap hangs on the hook itself, without the chain.
func _bare_strap(uid: String) -> bool:return _spec(uid).has("strap") and _spec(uid).eyes.size() == 1

## From the hook's seat down to that face, the chain tight.
func _reach(uid: String) -> float:
	return _rise(uid) if _bare_strap(uid) else RING+sqrt(LEG*LEG-pow(_half(uid)-ROOT,2))+_rise(uid)

## The hook may sink on this far under a tight chain, or into a strap's loop.
func _give(uid: String) -> float:return _rise(uid)*.6 if _bare_strap(uid) else SLACK

## The part in the frame of its balance point: y out of the face with the eyes, x along the sling.
func _slung(uid: String) -> Transform3D:
	var spec := _spec(uid);var up := _vec(spec.normal)
	var a := _vec(spec.eyes[0]);var b := _vec(spec.eyes[-1])
	var along := (b-a).normalized() if a != b else up.cross(Vector3.UP if absf(up.y) < .9 else Vector3.RIGHT).normalized()
	return Transform3D(Basis(along,up,along.cross(up)),(a+b)/2).affine_inverse()

## The part's own box round, in the balance point's frame.
func _box(uid: String) -> AABB:
	var box: Variant = null;var slung := _slung(uid)
	for shape in game.model.definitions.parts[_kind(uid)].collision_shapes:
		var local := Transform3D(Basis.from_euler(_vec(shape.get("rotation_degrees",[0,0,0]))*PI/180),_vec(shape.position))
		var one: AABB = (slung*local)*AABB(-_vec(shape.size)/2,_vec(shape.size))
		box = one if box == null else box.merge(one)
	return box

func _body_of(uid: String) -> AnimatableBody3D:
	if bodies.has(uid):return bodies[uid]
	var made := AnimatableBody3D.new();made.name = "Load_"+uid;made.sync_to_physics = false
	made.collision_layer = PhysicsLayers.WORLD;made.collision_mask = 0
	made.set_meta("player_name",_named(uid));made.set_meta("hoist_load",uid)
	add_child(made);made.top_level = true
	var slung := _slung(uid)
	var held := Node3D.new();held.transform = slung;held.name = "Part";made.add_child(held);held.add_child(game._mesh(uid))
	var solid := CollisionShape3D.new();solid.shape = BoxShape3D.new();var box := _box(uid)
	solid.shape.size = box.size;solid.position = box.get_center();made.add_child(solid)
	bodies[uid] = made
	return made

## The copies of each kind it can take, in the model's order: the model has thousands of other things.
func _copies() -> Dictionary:
	if _counted != game.model.items.size():
		_counted = game.model.items.size();_of_kind = {}
		for kind in data.loads:_of_kind[kind] = []
		for uid in game.model.items:
			if _of_kind.has(_kind(uid)):_of_kind[_kind(uid)].append(uid)
	return _of_kind

## Keeps to what the model says: a part gone elsewhere is forgotten, one with no place here is back on its shelf.
func _reconcile() -> void:
	_dirty = false
	var fitted := _hold.uid()
	if fitted.is_empty():_hold.at = []
	var here: Array = game.model.uids_at("floor")+game.model.uids_at("support:"+SUPPORT)+([] if fitted.is_empty() else [fitted])
	for uid in here.filter(func(gone):return not laid.has(gone)):
		here.erase(uid);game.model.set_item_location(uid,"bin")
		if game.storage != null:game.storage.refresh()
	for uid in bodies.keys():
		if not uid in here or uid == fitted:bodies[uid].free();bodies.erase(uid)
	for uid in laid.keys():
		if not uid in here:laid.erase(uid)
	if not load_uid.is_empty() and (not load_uid in here or game.model.items[load_uid].location == "floor"):load_uid = "";seated = false
	for uid in here:
		if uid != fitted:_set_body(uid,laid[uid])
	_look_on_shelves()

## What stands on the shelves within its means: a kind's next piece where its bin shows it.
func _look_on_shelves() -> void:
	waiting = {}
	var beyond: Array = []
	for kind in _copies():
		beyond.append(kind)
		var shown := _shelf_part(kind);var next: int = _of_kind[kind].find_custom(func(uid):return game.model.items[uid].location == "bin")
		if shown == null or next < 0 or not shown.visible:continue
		var uid: String = _of_kind[kind][next]
		var at := shown.global_transform*_slung(uid).affine_inverse()
		if at.basis.y.y < .999:continue
		# What lay on it of its own kind has gone: its solid is still there for a tick.
		# Thin interleaves leave only 3 mm of air. The old 20 mm
		# start was already inside the plate above the lifting eyes.
		var up := _ray(at.origin+Vector3.UP*.001,at.origin+Vector3.UP*(_reach(uid)+OVER+FREE),[game.bins[kind].get_rid()] as Array[RID])
		if up.is_empty():waiting[uid] = at;beyond.pop_back()
	# And what lies on top on the parts trolley's deck, eyes up: from a shelf the arm can't get into.
	var cart := _cart()
	if cart != null:
		_cart_at = cart.global_transform
		for entry in cart.cargo:
			var uid: String = entry.uids.back()
			if not _of_kind.has(entry.kind) or laid.has(uid):continue
			if not _over_on_rack(entry).is_empty():continue
			var at: Transform3D = cart.holders[uid].global_transform*_slung(uid).affine_inverse()
			if at.basis.y.y >= .999:waiting[uid] = at.orthonormalized()
	game.model.support_definitions[SUPPORT].out_of_reach = beyond

## On the trolley's side rack, the topmost part too low over `entry` for the arm and the sling to come in, or "".
func _over_on_rack(entry: Dictionary) -> String:
	var cart := _cart()
	if entry.at != "rack":return ""
	var face: float = (cart._pose(entry,0,entry.uids[0])*_slung(entry.uids[0]).affine_inverse()).origin.y+_reach(entry.uids[0])+OVER
	var over: Array = cart.cargo.filter(func(other):return other.at == "rack" and other.cell[0] > entry.cell[0])
	if not over.any(func(other):return cart._box_of(other).position.y < face):return ""
	over.sort_custom(func(a,b):return a.cell[0] > b.cell[0])
	return over[0].uids.back()

## What lies too low over the only part of `kinds` there is on the side rack, or "": it comes off first.
func _buried(kinds: Array) -> String:
	var cart := _cart()
	if cart == null or (laid.keys()+waiting.keys()).any(func(uid):return _kind(uid) in kinds):return ""
	for entry in cart.cargo:
		if entry.kind in kinds and _of_kind.has(entry.kind) and not _over_on_rack(entry).is_empty():return _over_on_rack(entry)
	return ""

func _cart() -> Node3D:return game.equipment.get_equipment("parts_trolley")
func _on_cart(uid: String) -> bool:return _cart() != null and _cart().holders.has(uid)
## A part that waits: on its shelf or on the parts trolley.
func _shown(uid: String) -> Node3D:return _cart().holders[uid] if _on_cart(uid) else _shelf_part(_kind(uid))

## Where the part on the hook lies on the trolley, not yet lifted off it: {"at", "cell"}, or {}.
func _cart_place() -> Dictionary:
	var cart := _cart()
	if cart == null or load_uid.is_empty() or not seated or not _hold.at.is_empty() or not cart.heavy(_kind(load_uid)):return {}
	var at := "rack" if cart.is_long(_kind(load_uid)) else "top"
	var lies: Dictionary = cart.attitude(_kind(load_uid),at)
	if lies.is_empty():return {}
	# As the trolley lays it: by how it is drawn, which may be more than its solid.
	var middle: Vector3 = cart.to_local(laid[load_uid]*_slung(load_uid)*cart._drawn(game.type_sources[_kind(load_uid)]).box.get_center())
	var cell := [roundi((middle.x/cart.CELL+cart.CELLS.x-lies.cells.x)/2.0+(middle.x/cart.CELL)/2.0),roundi((middle.z-cart.DECK_Z)/cart.CELL+(cart.CELLS.y-lies.cells.y)/2.0)]
	if at == "rack":cell = [roundi((middle.y-lies.size.y/2-cart.RACK_LOW)/cart.HOLE),0]
	var entry := {"at":at,"cell":cell,"kind":_kind(load_uid)}
	if cart._middle(entry,0).distance_to(middle) > .03:return {}
	return entry if (cart._hole_open(_kind(load_uid),cell[0]) if at == "rack" else cart._open("top",Vector2i(cell[0],cell[1]),lies.cells)) else {}

## Whether the trolley may not roll: a part on its deck hangs on this hook (parts_trolley.gd).
func holds_cart() -> String:
	return "" if _cart_place().is_empty() else ask(["pump","unhook"],"Raise the hook")

## A bay shows its next copy only once the last one is out of it.
func _keep_back() -> void:
	if game.storage == null:return
	var kept := {}
	for uid in laid:
		var bin: Variant = game.bins.get(_kind(uid))
		if is_instance_valid(bin) and (bin as Node3D).has_node("Standing") and _flat(laid[uid].origin-(bin as Node3D).global_position).length() < BAY:kept[_kind(uid)] = true
	if kept == game.storage.kept_back:return
	game.storage.kept_back = kept;game.storage.refresh();_dirty = true

func _shelf_part(kind: String) -> Node3D:
	var bin: Variant = game.bins.get(kind)
	return (bin as Node3D).get_node_or_null("ShelfPart") if is_instance_valid(bin) else null

func _stands(uid: String) -> Transform3D:return laid[uid] if laid.has(uid) else waiting[uid]

func _set_body(uid: String, at: Transform3D) -> void:
	var moved := _body_of(uid);moved.global_transform = at;moved.force_update_transform()
	PhysicsServer3D.body_set_state(moved.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,at)

func hook() -> Vector3:return to_global(Vector3(0,height,-float(data.reach)))

## The part nearest under the hook, or "": of two in one bay, the one the hook is at.
func _under() -> String:
	var best := "";var least := INF
	for uid in laid.keys()+waiting.keys():
		var off := hook()-_stands(uid).origin;var away := _flat(off).length()
		if uid == load_uid or away > 1.6:continue
		away += absf(off.y-_reach(uid))
		if away < least:least = away;best = uid
	return best

static func _flat(at: Vector3) -> Vector2:return Vector2(at.x,at.z)

func _hook_error(uid: String) -> String:
	var off := hook()-_stands(uid).origin
	if _flat(off).length() > BESIDE:
		if off.y > _reach(uid)+.002 and _covered(uid):return ask(["lower"],"Lower the hook")
		return ask(["push"],"Hook over the %s"%_named(uid))
	# At its lowest a hair short of what lies on the floor will do.
	if off.y > _reach(uid)+.002 and height > float(data.hook[0])+.001:return ask(["lower"],"Lower the hook")
	if off.y < _reach(uid)-_give(uid)-.02:return ask(["pump"],"Raise the hook")
	return ""

## Something lies over the part, too low for the arm to come in at this height.
func _covered(uid: String) -> bool:
	var off := hook()-_stands(uid).origin
	return _deep(_hulls(global_transform.translated(Vector3(-off.x,0,-off.z)),0.0).slice(solids.base.size()+solids.mast.size())) > 0.0

# Controls --------------------------------------------------------------------
func _at(model: String, node: String) -> Vector3:return parts[model].global_transform*RigKit.at(model,node).origin

func controls() -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if gripped or game.camera.global_position.distance_to(to_global(Vector3(0,.9,-.5))) > NEAR:return result
	var spun := {"allowed":[body],"allow_body_hit":true,"input":"spin","drag_target":self}
	if is_instance_valid(fixture) and fixture.transferring():spun.outline = true
	var stood := to_local(game.player.global_position)
	if stood.z > .2:result.append(_bar())
	if height < float(data.hook[1])-.001:result.append(control_entry(parts.Handle,"pump","Floor hoist",.09,spun.merged({"point":parts.Handle.global_transform*Vector3(0,.47,0),"verb":"Pump"})))
	if height > float(data.hook[0])+.001 and not (seated and _slack() >= _give(load_uid)-.001):result.append(_knob(spun))
	if carrying_fixture():return result
	var uid := load_uid if not load_uid.is_empty() else _under()
	if not uid.is_empty() and uid == load_uid and not seated:
		result.append(control_entry(bodies[uid],"turn:"+uid,game.components.title(_kind(uid)),.2,{"point":bodies[uid].global_transform*Vector3(0,.03,0),"allowed":[bodies[uid],body],"allow_body_hit":true,"on_work":true,"manual_command":"turn","verb":"Turn","outline":true}))
	elif not uid.is_empty():result.append(_hook_entry(uid))
	return result

func _hook_entry(uid: String) -> Dictionary:
	var verb := "unhook" if uid == load_uid else "hook"
	var fitted: bool = uid == _hold.uid()
	var part: Node3D = _hold.node() if fitted else bodies[uid] if bodies.has(uid) else _shown(uid)
	var extra := {"point":(bodies[uid].global_transform if bodies.has(uid) else _stands(uid))*Vector3(0,.03,0),"allowed":[part,body],"allow_body_hit":true,
		"verb":"Unhook" if uid == load_uid else "Hook on","outline":true,"manual_command":verb,
		# Aimed at it is meant, not a place in the work behind it that takes a screw left in the pocket.
		"on_work":true}
	if fitted:extra.allowed = [game.assembly_node(game.model.top_level(_hold.at[0])),body]
	elif _on_cart(uid):extra.allowed = [_cart().body,body]
	# Hooked, it still lies between the trolley's arms.
	elif uid == load_uid and not _cart_place().is_empty():extra.allowed.append(_cart().body)
	elif not bodies.has(uid):
		var bin: Node3D = game.bins[_kind(uid)]
		extra.merge({"allowed":[bin,body],"on_stock":_kind(uid)},true)
		# In a bay of the shelving it is aimed at through the opening, as what the hands take there.
		if bin.has_node("Standing"):extra.point = game.targeting._bin_point(bin)
	return control_entry(part,verb+":"+uid,game.components.title(_kind(uid)),.2,extra)

# A part its screws hold leaves the hook as a step of its own in the manual.
const MANUAL_COMMANDS = ["unhook"]
func manual_commands() -> Array:return MANUAL_COMMANDS
func command_label(action: String, _task: String = "") -> String:return "Unhook" if action == "unhook" else ""
func manual_subject(_objective: Dictionary) -> String:return "Floor hoist"
func manual_state() -> Dictionary:return _hold.state()
func manual_effect(objective: Dictionary) -> Dictionary:
	for proof in objective.get("completed_by",{}).get("all",[]):
		if proof.get("machine","") == equipment_id:return proof.state
	return {}
## From however far.
func manual_control_entries(_objective: Dictionary) -> Array[Dictionary]:
	return [_hook_entry(load_uid)] as Array[Dictionary] if not _hold.at.is_empty() and not gripped and action_error("unhook:"+load_uid).is_empty() else [] as Array[Dictionary]

## Why the part fitted on this hook keeps it here: its screws, else the hook itself. "" with none.
func _held_error() -> String:
	if _hold.at.is_empty():return ""
	return _hold.error() if not _hold.error().is_empty() else ask(["unhook"],"Unhook the %s"%_named(load_uid))

## The same for a machine that would move `build` (chest_lift.gd, service_crane.gd).
func keeps(build: String) -> String:
	if not _hold.at.is_empty():return _held_error() if game.model.top_level(_hold.at[0]) == build else ""
	return ask(["unhook"],"Unhook the %s"%_named(load_uid)) if home_in() and game.model.top_level(_place.owner) == build else ""

func _knob(spun: Dictionary) -> Dictionary:return control_entry(parts.Knob,"lower","Floor hoist",.07,spun.merged({"point":parts.Knob.global_transform*Vector3(0,.02,0),"verb":"Lower"}))

## With a part on the hook, the control its place names: what brings it on from here (manual_control_guidance.gd).
func next_controls() -> Array[Dictionary]:
	if load_uid.is_empty() or _place.is_empty() or home_in() or game.model.hands_occupied():return []
	var reason: String = game.equipment.lead(Refusal.asked(away_error.bind(_place.owner,_place.sid)))
	return game.equipment.answer_controls(reason).filter(func(entry):return not str(entry.action).begins_with("unhook"))

func way_controls(asked: Array) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	# At the bar the way on is already in hand, unless it is the knob.
	if gripped and asked == ["lower"]:result.append(_knob({"allowed":[body],"allow_body_hit":true}))
	if gripped:return result
	if asked.has("push"):result.append(_bar())
	for entry in controls():
		if entry.action != "push" and asked.has(entry.get("manual_command",entry.action)):result.append(entry)
	return result

func _bar() -> Dictionary:
	var a := to_global(BAR-Vector3(.28,0,0));var b := to_global(BAR+Vector3(.28,0,0));var eye: Vector3 = game.camera.global_position
	var near := (a+b)/2 if gripped else Geometry3D.get_closest_points_between_segments(a,b,eye,eye-game.camera.global_basis.z*NEAR)[0]
	var extra := {"point":near,"verb":"Push","allowed":[body],"allow_body_hit":true,"kit":self,"kit_id":"bar","stands":true}
	if gripped:extra.held_key = "W A S D"
	return control_entry(parts.Bar,"push","Floor hoist",.12,extra)

## The aim and prompt while the bar is in hand (targeting.gd).
func entry_for(_id: String) -> Dictionary:return _bar()

func action_error(action: String) -> String:
	if game.paused:return Refusal.PAUSED
	if carrying_fixture():
		if action not in ["pump","lower","push"]:return "Hook occupied"
		var why: String = fixture.hoist_error(action)
		if why!="":return why
	var uid := action.get_slice(":",1)
	match action.get_slice(":",0):
		"push":
			if not gripped and game.model.hands_occupied():return Refusal.HANDS_FULL
			if not _hold.at.is_empty():return _held_error()
			if seated and not _cart_place().is_empty():return holds_cart()
			return ask(["pump","unhook"],"Unhook the %s"%_named(load_uid) if home_in() else "Raise the hook") if seated else ""
		"pump":return Refusal.HANDS_FULL if game.model.hands_occupied() else _held_error()
		"lower":return Refusal.HANDS_FULL if game.model.hands_occupied() else ""
		"hook":
			if not _hold.at.is_empty():return _held_error()
			if not load_uid.is_empty():return ask(["unhook"],"Unhook the %s"%_named(load_uid))
			if not laid.has(uid) and not waiting.has(uid):return "Unknown floor hoist control."
			return Refusal.HANDS_FULL if game.model.hands_occupied() else _hook_error(uid)
		"turn":return Refusal.HANDS_FULL if game.model.hands_occupied() else _turn_error(_turned_for())
		"unhook":
			if game.model.hands_occupied():return Refusal.HANDS_FULL
			if not _hold.at.is_empty():return _hold.error()
			# Home in the work, letting go fits it: what the place waits for comes first.
			if home_in():return game.equipment.slot_state_error(_place.owner,_place.sid)
			return "" if seated and _carried() else ask(["lower"],"Lower the %s"%_named(load_uid))
	return "Unknown floor hoist control."

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	var uid := action.get_slice(":",1)
	match action.get_slice(":",0):
		"hook":
			laid[uid] = _stands(uid);waiting.erase(uid);_set_body(uid,laid[uid])
			_take(uid);game.model.set_item_location(uid,"support:"+SUPPORT)
		"unhook":
			if not _hold.at.is_empty():
				_hold.at = [];load_uid = "";seated = false;_place = {};_reconcile()
			elif home_in():
				var place := _place
				var result: Dictionary = game.model.install_supported(place.owner,place.sid,uid,SUPPORT)
				if not result.ok:return result.error
				load_uid = "";seated = false;_place = {}
				_reconcile();game.components.sync(place.owner)
			else:
				var back := _cart_place()
				load_uid = "";seated = false
				game.model.set_item_location(uid,"floor" if back.is_empty() else "trolley")
				if not back.is_empty():_cart()._add(uid,back.at,back.cell);_cart()._reconcile()
			_say("clack",-12)
		"turn":_yaw_from = _turned_for();_say("clack",-20)
		_:return ""
	game.model.changed.emit();_pose();game.hud.refresh()
	return ""

func _push(held: bool, _delta: float) -> void:
	if held and not gripped:
		if not action_error("push").is_empty():return
		gripped = true;game.player.add_collision_exception_with(body);_say("clack",-16)
	elif not held and gripped:_let_go()

func _let_go() -> void:
	gripped = false;blocked_reason = "";_pressed = 0.0;game.player.remove_collision_exception_with(body);_say("clack",-18)

func _pump(held: bool, _delta: float) -> void:
	if held and not pumping:pull = stroke
	pumping = held
	if not held:blocked_reason = ""

func _lower(held: bool, _delta: float) -> void:
	lowering = held
	if not held:
		if opening > 5:_say("tick",-12)
		opening = 0.0;blocked_reason = ""

## The mouse while E holds the handle or the knob: away from you is the stroke, to the left opens the valve.
func drag(action: String, motion: Vector2, _reset := false) -> void:
	if action == "pump":pull = clampf(pull-motion.y*HANDLE_PIXEL,HANDLE[0],HANDLE[1])
	elif action == "lower":opening = clampf(opening-motion.x*KNOB_PIXEL,0.0,KNOB)

# Motion ----------------------------------------------------------------------
# Standalone fixtures keep their own work and save its attachment with the job.
# The hoist still owns the handle, valve, wheels, driver and collision sweep.
var socket: Node
var fixture: Node:
	get:
		if is_instance_valid(socket) and socket.attached():return socket
		return fixture

func carrying_fixture() -> bool:
	return is_instance_valid(fixture) and fixture.attached()

func _heavy() -> int:return 1 if carrying_fixture() or (not load_uid.is_empty() and not seated) else 0
func _slack() -> float:return _reach(load_uid)-(height-_bob.y) if not load_uid.is_empty() else 0.0

func physics(delta: float) -> void:
	var cart := _cart()
	if _dirty or cart != null and not cart.cargo.is_empty() and cart.global_transform != _cart_at:_reconcile()
	_keep_back()
	if game.paused:return
	_hold.step(delta);_find_place()
	# What it stood on has gone, as on a deck that a loaded save sends home: the hook has its weight.
	_bare = _bare+1 if seated and not _carried() else 0
	if _bare > 3:seated = false
	_work_pump(delta);_work_valve(delta);_drive(delta);_swing(delta)
	_pose();_show_way()

func _work_pump(delta: float) -> void:
	if not pumping:return
	var from := stroke
	var next := move_toward(stroke,pull,HANDLE_PACE[_heavy()]*delta)
	if next > from:
		var whole := sin(deg_to_rad(HANDLE[1]))-sin(deg_to_rad(HANDLE[0]))
		var rise: float = float(data.stroke)*(sin(deg_to_rad(next))-sin(deg_to_rad(from)))/whole
		rise = minf(rise,float(data.hook[1])-height)
		if carrying_fixture() and fixture==socket:
			blocked_reason = fixture.hoist_error("pump")
			if not blocked_reason.is_empty():pull = stroke;return
		blocked_reason = _in_the_way(global_transform,rise)
		if not blocked_reason.is_empty():pull = stroke;return
		height += rise
		if seated and _slack() <= 0.0:
			seated = false;_say("thud",-14)
	if from < HANDLE[1]-1 and next >= HANDLE[1]-1:_say("clunk",-18)
	stroke = next

func _work_valve(delta: float) -> void:
	if not lowering or opening < OPENS:blocked_reason = "" if lowering else blocked_reason;return
	# Align the actual carriage before opening the valve over a seat.
	# A green target alone only proves that the guide has caught the load.
	if not seated and not load_uid.is_empty() and _down() and _guided(_hang()):
		if not _centre_for_descent(delta):return
	var sink := SINK*pow(opening/KNOB,1.5)
	var room: float = height-float(data.hook[0])
	if carrying_fixture():
		room = minf(room,fixture.drop_room())
		if room<=0:
			blocked_reason = fixture.lower_error()
			return
	if seated:room = minf(room,_give(load_uid)-_slack())
	elif not load_uid.is_empty():
		var gap := _gap()
		if gap <= CLEAR:
			if _guided(_hang()):
				blocked_reason = ""
				if _along(_hang()) <= HOME_OUT:_go_home()
				return
			blocked_reason = _ground_error()
			if blocked_reason.is_empty():_seat()
			return
		room = minf(room,gap)
	var fall := minf(minf(sink,maxf(.012,room/EASE*SINK*.5))*delta,maxf(room,0.0))
	if fall <= 0.0:return
	blocked_reason = _in_the_way(global_transform,-fall)
	if not blocked_reason.is_empty():return
	if not seated and not load_uid.is_empty() and _down() and _guided(_hang()):
		# Down a leaning line the hoist goes along, and the part with it.
		var aside: Vector3 = _place.way*Vector3(1,0,1)*(-fall/_place.way.y)
		if aside.length() > .00001:
			if not _shifted(aside):return
			_bob += aside
	height -= fall

## The hook over the part's own line into the work, as high as the part hangs: some lean.
func _centre_for_descent(delta: float) -> bool:
	var line: Vector3 = _place.to.origin+_place.way*maxf(_along(_hang()),0.0)
	var offset: Vector3 = (line-hook())*Vector3(1,0,1)
	if offset.length()>GUIDE+SWING_MOST:
		blocked_reason = ask("push","Move the hoist closer")
		return false
	if offset.length()>.0001:
		_shifted(offset.limit_length(minf(.008,.24*delta)))
		return false
	blocked_reason = ""
	return _flat(hook()-_bob).length()<.0005 and absf(_askew(_hang()))<.001

## Rolls the hoist aside by `shift` where it has room and floor, else says why not.
func _shifted(shift: Vector3) -> bool:
	var to := global_transform.translated(shift)
	if _depth(to)>0:
		blocked_reason = _clear_of(_met)
		return false
	for wheel in [Vector3(-.395,0,AXLE),Vector3(.395,0,AXLE),Vector3(-.33,0,.47),Vector3(.33,0,.47)]:
		if not _floored(to*wheel,0.0):
			blocked_reason = _no_floor(to)
			return false
	_trail(global_transform,to,-shift.dot(global_basis.z))
	_stand(to)
	return true

## How far the hanging part is over what is under it.
func _gap() -> float:
	var box := _box(load_uid);var least := 1.0
	for corner in _corners(box,.02):least = minf(least,_ground(_hang()*corner,1.0))
	least = minf(least,_ground(_hang()*Vector3(box.get_center().x,box.position.y,box.get_center().z),1.0))
	# On its line into the work it goes down to where it is home.
	return maxf(_hang().origin.y-_place.to.origin.y,0.0) if _guided(_hang()) else least

static func _corners(box: AABB, inside: float) -> Array[Vector3]:
	var result: Array[Vector3] = []
	for x in [box.position.x+inside,box.end.x-inside]:
		for z in [box.position.z+inside,box.end.z-inside]:result.append(Vector3(x,box.position.y,z))
	return result

func _ray(from: Vector3, to: Vector3, past: Array[RID] = []) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(from,to,PhysicsLayers.WORLD_MASK,_own(true)+past)
	return get_world_3d().direct_space_state.intersect_ray(query)

func _ground(at: Vector3, far: float) -> float:
	var hit := _ray(at+Vector3.UP*.05,at+Vector3.DOWN*far)
	return far if hit.is_empty() else at.y-hit.position.y

## Whether the part on the hook stands on something: its place in the work, or anything solid close under it, a rack's
## two bearers as well as a deck or the floor.
func _carried() -> bool:
	return home_in() or rests(get_world_3d().direct_space_state,_hang(),_box(load_uid),_own(true))

## Whether `box`, standing at `at`, has anything solid close under it besides `own`. What only its edge meets doesn't
## count, and a plate thinner than two edges is asked by half its thickness.
static func rests(space: PhysicsDirectSpaceState3D, at: Transform3D, box: AABB, own: Array[RID]) -> bool:
	var under := PhysicsShapeQueryParameters3D.new();under.shape = BoxShape3D.new()
	under.shape.size = Vector3(maxf(box.size.x-EDGE*2,box.size.x/2),CARRIED,maxf(box.size.z-EDGE*2,box.size.z/2))
	under.transform = at*Transform3D(Basis.IDENTITY,Vector3(box.get_center().x,box.position.y-CARRIED/2,box.get_center().z))
	under.collision_mask = PhysicsLayers.WORLD_MASK;under.exclude = own
	return not space.intersect_shape(under,1).is_empty()

## Where a hanging part comes down: the hit under each of its corners, {} where there is nothing.
func _tops(far: float) -> Array:
	return _corners(_box(load_uid),.03).map(func(corner):return _ray(_hang()*corner+Vector3.UP*.05,_hang()*corner+Vector3.DOWN*far))

## The first of `tops` that could roll or turn away with a part on it: any machine, or a loose thing. The chest lift's
## plate and the edge of its pit are floor.
func _rolls(tops: Array) -> Object:
	var lift: Node = game.equipment.get_equipment("chest_lift")
	for top in tops:
		var node: Node = top.get("collider")
		if node == null or node == lift.plate or lift.is_ancestor_of(node) and not node is AnimatableBody3D:continue
		if node is AnimatableBody3D or node is RigidBody3D:return node
		while node != null and not node.get("equipment_id") is String:node = node.get_parent()
		if node != null:return top.collider
	return null

func _ground_error() -> String:
	var tops := _tops(.2);var rolls := _rolls(tops)
	var level := _hang().origin.y+_box(load_uid).position.y
	if rolls == null and tops.all(func(top):return not top.is_empty() and level-top.position.y <= .03):return ""
	return ask("push","Find flat floor")

func _seat() -> void:
	seated = true;_bob = Vector3(_bob.x,_bob.y-_gap(),_bob.z);_drift = Vector2.ZERO;_yaw_speed = 0.0
	laid[load_uid] = _hang();_say("thud",-6)

## The hanging part upright under the chain, without its tilt.
func _hang() -> Transform3D:return Transform3D(Basis(Vector3.UP,_yaw),_bob)

func _swing(delta: float) -> void:
	if load_uid.is_empty():return
	var from := _swung_at;_swung_at = global_transform
	if seated:laid[load_uid] = _hang();_lean = 0.0;return
	var top := hook();var reach := _reach(load_uid)
	var off := _flat(_bob-top)
	_drift += (-off*9.8/(reach+.15)-_drift*DAMPING)*delta
	off = (off+_drift*delta).limit_length(reach*.7 if _bare_strap(load_uid) else SWING_MOST)
	var goal := global_rotation.y+_yaw_from
	_yaw_speed += (wrapf(goal-_yaw,-PI,PI)*YAW_PULL-_yaw_speed*YAW_DAMPING)*delta
	var was := _hang();var stuck := _load_depth(was)
	var free := _hung(_flat(top)+off,_yaw+_yaw_speed*delta)
	if _guided(free):
		free = _drawn_in(free,delta)
		var in_by := _along(free)
		if in_by > HOME_OUT:_came_out = true
		elif _came_out and in_by <= HOME_IN and not _down():_go_home();return
	if not _swings_to(free,was.origin.y,stuck):
		# At something's side it goes only where the machine takes it: _drive and the pump found that way clear.
		_drift *= -BOUNCE;_yaw_speed *= -BOUNCE
		var taken := global_transform*from.affine_inverse()*was
		if not _swings_to(_hung(_flat(taken.origin),taken.basis.get_euler().y),was.origin.y,stuck):_bob = was.origin
	laid[load_uid] = _hang();_find_lean(delta)

## The part hanging at the chain's whole length, its balance point over `at`.
func _hung(at: Vector2, yaw: float) -> Transform3D:
	var top := hook();var reach := _reach(load_uid);var off := at-_flat(top)
	return Transform3D(Basis(Vector3.UP,yaw),Vector3(at.x,top.y-sqrt(maxf(reach*reach-off.length_squared(),.01)),at.y))

## Moves the part to `to`, or up to `high` over it if it comes down on something there: it slides on that, the chain slack.
func _swings_to(to: Transform3D, high: float, stuck: float) -> bool:
	if _load_depth(to) > stuck:
		var low := to.origin.y
		if high <= low or _load_depth(to.translated(Vector3.UP*(high-low))) > stuck:return false
		for i in 7:
			var middle := (low+high)/2
			if _load_depth(to.translated(Vector3.UP*(middle-to.origin.y))) > stuck:low = middle
			else:high = middle
		to.origin.y = high
	_bob = to.origin;_yaw = to.basis.get_euler().y
	return true

## As it is drawn: leaning with the chain, but not into what it is beside or on.
func _drawn(lean: float) -> Transform3D:
	var chain := (hook()-_bob).normalized()
	return Transform3D(Basis(Quaternion(Vector3.UP,Vector3.UP.slerp(chain,lean) if lean > 0.0 else Vector3.UP))*Basis(Vector3.UP,_yaw),_bob)

func _find_lean(delta: float) -> void:
	if _guided(_hang()):
		_lean = 0.0
		return
	var most := 0.0 if _bob.y > _hung(_flat(_bob),_yaw).origin.y+.002 else minf(_lean+LEAN_BACK*delta,1.0)
	while most > .01 and _load_depth(_drawn(most)) > 0.0:most *= .6
	_lean = most if most > .01 else 0.0

func _own(player := false) -> Array[RID]:
	var own: Array[RID] = [body.get_rid()]
	if gripped or player:own.append(game.player.get_rid())
	if carrying_fixture() and fixture.has_method("frame_rid"):own.append(fixture.frame_rid())
	if bodies.has(load_uid):own.append(bodies[load_uid].get_rid())
	return own

## The solids it moves with, at `pose` and `rise` higher: [box, transform], and true for the part on the hook.
func _hulls(pose: Transform3D, rise: float) -> Array:
	var result: Array = []
	for group in solids:
		var up: float = 0.0 if group == "base" else (height+rise-float(data.hook[0]))/2 if group == "mast" else height+rise
		for solid in solids[group]:
			if not is_zero_approx(rise) and group=="base":continue
			var size: Vector3 = solid.node.shape.size
			if group!="base":size -= Vector3.ONE*.01
			result.append([size,pose*Transform3D(Basis.IDENTITY,solid.at+Vector3.UP*up)])
	if is_instance_valid(fixture) and fixture.transferring():fixture.add_load_hulls(result,pose,rise)
	if not load_uid.is_empty() and not seated:result.append(_load_hull(pose*global_transform.affine_inverse()*_hang(),rise))
	return result

func _load_hull(at: Transform3D, rise := 0.0) -> Array:
	var box := _box(load_uid)
	return [box.size-Vector3.ONE*SKIN*2,at.translated(Vector3.UP*rise)*Transform3D(Basis.IDENTITY,box.get_center()),at.translated(Vector3.UP*rise)]

func _load_depth(at: Transform3D) -> float:return _deep([_load_hull(at)])

## How deep it would stand in what is there, and in `_met` the first of it.
var _met: Object
var _brushed: Object
func _depth(pose: Transform3D, rise := 0.0) -> float:return _deep(_hulls(pose,rise))

func _deep(hulls: Array) -> float:
	_met = null
	var deepest := 0.0;var space := get_world_3d().direct_space_state;var all := _own();var into := _into()
	var services: Dictionary = game.get_meta("hall_services",{})
	for hull in hulls:
		# Project onto both sets of box axes. Exact for upright loads and
		# conservative for a swinging load. Keep a depth for backing out.
		var local := AABB(-.5*hull[0],hull[0])
		var world: AABB = hull[1]*local
		for fitting in services:
			var box: AABB = services[fitting]
			if not world.intersects(box):continue
			var other: AABB = hull[1].affine_inverse()*box
			if not local.intersects(other):continue
			if _met==null:_met = fitting
			var gap := (world.get_center()-box.get_center()).abs()
			var offset := other.get_center().abs()
			var overlap := ((world.size+box.size)*.5-gap).min((local.size+other.size)*.5-offset)
			deepest = maxf(deepest,minf(overlap.x,minf(overlap.y,overlap.z)))
		# The work lets in what is on its line; everything else keeps clear of it.
		var own: Array[RID] = all+into if hull.size() > 2 and not into.is_empty() and _guided(hull[2]) else all
		var query := PhysicsShapeQueryParameters3D.new();var shape := BoxShape3D.new();shape.size = hull[0]
		query.shape = shape;query.transform = hull[1];query.collision_mask = PhysicsLayers.ALL;query.exclude = own
		if hull.size() > 2:shape.margin = 0.0
		if hull.size()==4:query.exclude = own+(hull[3] if hull[3] is Array else [hull[3]])
		var hits := space.intersect_shape(query,1)
		if hits.is_empty() and hull.size() > 2:hits = _edge_hits(hull,query.exclude)
		if hits.is_empty():continue
		if _met == null:_met = hits[0].collider
		var pairs := space.collide_shape(query,8);deepest = maxf(deepest,.0001)
		for i in range(0,pairs.size(),2):deepest = maxf(deepest,pairs[i].distance_to(pairs[i+1]))
	return deepest

## The physics rounds the edges of its boxes, by up to a centimetre: the part's own edges are run past them as rays, which see them sharp.
func _edge_hits(hull: Array, own: Array[RID]) -> Array[Dictionary]:
	var result: Array[Dictionary] = [];var space := get_world_3d().direct_space_state
	for along in 3:
		for side in 4:
			var from: Vector3 = hull[0]/2
			if side & 1:from[(along+1)%3] *= -1
			if side & 2:from[(along+2)%3] *= -1
			var to := from;to[along] *= -1
			var query := PhysicsRayQueryParameters3D.create(hull[1]*from,hull[1]*to,PhysicsLayers.ALL,own);query.hit_from_inside = true
			var hit := space.intersect_ray(query)
			if not hit.is_empty():return [hit] as Array[Dictionary]
	return result

func _in_the_way(pose: Transform3D, rise: float) -> String:
	# Up, a finger's breadth is kept: the hulls are a little smaller than the machine.
	var deep := _depth(pose,rise+(.012 if rise > 0.0 else 0.0))
	if deep <= 0.0:return ""
	var against := _met
	var stuck := _depth(pose,0.0)
	if stuck > 0.0 and deep <= stuck:return ""
	return _clear_of(against)

func _clear_of(against: Object) -> String:
	if against == game.player or against == carried_body():return _step_back()
	if not _place.is_empty() and against == game.assembly_node(game.model.top_level(_place.owner)):return away_error(_place.owner,_place.sid)
	var crane: Node = game.equipment.get_equipment("service_crane")
	if crane != null and against is Node and crane.is_ancestor_of(against):return Refusal.move("crane")
	return ask("push","Blocked by the %s"%_called(against))

# Check the step we are asking for, even if the last turn only brushed
# the obstacle and left the pusher too close to the bar.
func _step_back() -> String:
	var hit := KinematicCollision3D.new()
	var at: Transform3D = game.player.global_transform.translated(Vector3.UP*.02)
	var away := (at.origin-to_global(BAR))*Vector3(1,0,1)
	if game.player.test_move(at,away.normalized()*.3,hit):
		var obstacle := hit.get_collider()
		if obstacle!=body and obstacle!=carried_body():return _clear_of(obstacle)
	return Refusal.STEP_BACK

func _called(against: Object) -> String:
	var named: String = Names.obstacle(game.model,against)
	return Names.brief(named) if not named.is_empty() else "shelf"

func _drive(delta: float) -> void:
	var heavy := _heavy()
	if gripped:
		var keys: Object = game.player_controller
		if seated or not game.player.is_on_floor() and game.player.global_position.y > .3:game.desktop_input.release_control();return
		var ahead := float(keys.movement_pressed(KEY_W))-float(keys.movement_pressed(KEY_S))
		var turn := float(keys.movement_pressed(KEY_A))-float(keys.movement_pressed(KEY_D))
		var top: float = (RUN if keys.movement_pressed(KEY_SHIFT) else WALK)[heavy]
		speed = move_toward(speed,ahead*top,delta*maxf(top,absf(speed))/PICK_UP[heavy])
		spin = move_toward(spin,turn*TURN[heavy],delta*TURN[heavy]/(PICK_UP[heavy]*.7))
	else:
		speed = move_toward(speed,0.0,delta*WALK[0]/LOCK);spin = move_toward(spin,0.0,delta*TURN[0]/LOCK)
	if speed == 0.0 and spin == 0.0:
		if gripped:_step_in(delta);_free()
		return
	var stuck := _depth(global_transform);_why = ""
	var before := global_transform
	for way in [[1.0,spin],[.6,.5],[.6,-.5],[1.0,0.0],[0.0,spin],[.3,0.0]]:
		if way[0] == 0.0 and spin == 0.0:continue
		# Neither rolling nor turning is no way out: a turn on the spot that is held keeps its reason.
		if speed == 0.0 and way[1] == 0.0:continue
		if way[0] == .6 and (absf(speed) < .2 or spin != 0.0 or _depth(_moved(speed*delta*2,0.0)) == 0.0):continue
		if not _try(speed*way[0]*delta,way[1]*delta,stuck):continue
		if way[0] < .6:_bump()
		if way[1] == 0.0:spin = 0.0
		if not gripped:return
		_step_in(delta);_got += before.origin.distance_to(global_position)+absf(way[1]*delta)
		if _pressed == 0.0 or _got > GOT_AWAY:_free()
		else:_press(delta)
		return
	_bump();spin = 0.0;_got = 0.0
	if gripped:_press(delta)

func _free() -> void:_pressed = 0.0;_got = 0.0;blocked_reason = ""

## Creeping up to a thing and off it again is still being held up by it.
func _press(delta: float) -> void:
	if not _why.is_empty():_held_why = _why;_held_way = Refusal.way(_why)
	_pressed += delta
	if _pressed > HELD_UP:blocked_reason = Refusal.again(_held_why,_held_way)

func _bump() -> void:
	if absf(speed) > .6:_say("clunk",-10)
	speed = 0.0

## Its place after rolling `along` and turning about its front wheels.
func _moved(along: float, yaw: float) -> Transform3D:
	var axle := to_global(Vector3(0,0,AXLE));var basis := (Basis(Vector3.UP,yaw)*global_basis).orthonormalized()
	return Transform3D(basis,axle-basis.z*along-basis*Vector3(0,0,AXLE))

func _try(along: float, yaw: float, stuck: float) -> bool:
	var from := global_transform;var to := _moved(along,yaw)
	# Include the handle ends and the hook between frames when turning.
	var steps := ceili((absf(along)+absf(yaw)*2.0)/.012)
	for i in range(1,steps):
		var fraction := float(i)/steps
		if _depth(_moved(along*fraction,yaw*fraction))>stuck:return _held_by(_clear_of(_met))
	var deep := _depth(to)
	if deep > 0.0 and (stuck <= 0.0 or deep >= stuck):
		if not _why.is_empty():return false
		var against := _met
		return _held_by(ask(["lower"],"Lower the hook") if _fits_lower(to) else _clear_of(against))
	for wheel in [Vector3(-.395,0,AXLE),Vector3(.395,0,AXLE),Vector3(-.33,0,.47),Vector3(.33,0,.47)]:
		if not _floored(to*wheel,0.0):return _held_by(_no_floor(to))
	if gripped:
		var feet: Vector3 = game.player.global_position
		_feet = _slide(to*(from.affine_inverse()*feet)-feet)
		var was := _strain(from,feet);var now := _strain(to,_feet)
		if (now.x>0.0 and now.x>=was.x) or (now.y>ARM and now.y>=was.y):
			return _held_by(_clear_of(_brushed) if _brushed!=null else _step_back())
		if not _floored(_feet,feet.y):
			return _held_by(_clear_of(_brushed) if _brushed != null else _no_floor(to))
	_trail(from,to,along)
	_stand(to)
	if gripped:game.player.global_position = _feet;game.player.rotate_y(yaw);_place_player()
	_rolled += absf(along)
	if _rolled > .7:_rolled = 0.0;_say("tick",-24)
	return true

## With an empty hook: let down where it stands, would it roll to `to`?
func _fits_lower(to: Transform3D) -> bool:
	if not load_uid.is_empty() or _deep(_hulls(to,0.0).slice(0,solids.base.size())) > 0.0:return false
	var drop := .05
	while height-drop >= float(data.hook[0]) and _depth(global_transform,-drop) == 0.0:
		if _depth(to,-drop) == 0.0:return true
		drop += .05
	return false

## The first reason of a tick is the one for the way the keys ask.
func _held_by(reason: String) -> bool:
	if _why.is_empty():_why = reason
	return false

func _no_floor(to: Transform3D) -> String:
	var open: String = game.equipment.get_equipment("chest_lift").pit_error(WHEELS,to)
	return ask("push","Find flat floor") if open.is_empty() else open

func _strain(pose: Transform3D, feet: Vector3) -> Vector2:
	var stood: Vector3 = pose.affine_inverse()*feet
	return Vector2(.614+ELBOW-stood.z,Vector2(stood.x,stood.z-BAR.z-STAND_OFF).length())

## Where a step takes the pusher, slid along what they brush against.
func _slide(step: Vector3) -> Vector3:
	var hit := KinematicCollision3D.new();var at: Transform3D = game.player.global_transform.translated(Vector3.UP*.02)
	var feet: Vector3 = game.player.global_position
	_brushed = null
	if not game.player.test_move(at,step,hit):return feet+step
	_brushed = hit.get_collider()
	var there: Vector3 = hit.get_travel()*Vector3(1,0,1);var rest: Vector3 = hit.get_remainder().slide(hit.get_normal())*Vector3(1,0,1)
	if game.player.test_move(at.translated(there),rest,hit):rest = hit.get_travel()*Vector3(1,0,1)
	return feet+there+rest

func _floored(at: Vector3, level: float) -> bool:
	if _flat_at(at,level):return true
	# A slot as narrow as the one round the lift's plate is no hole: there is floor on both sides of it.
	return [Vector3(SLOT,0,0),Vector3(0,0,SLOT)].any(func(side):return _flat_at(at+side,level) and _flat_at(at-side,level))

func _flat_at(at: Vector3, level: float) -> bool:
	var hit := _ray(Vector3(at.x,level+.25,at.z),Vector3(at.x,level-.25,at.z))
	return not hit.is_empty() and absf(hit.position.y-level) <= FLOOR_STEP

func _step_in(delta: float) -> void:
	var feet: Vector3 = game.player.global_position;var place := to_global(Vector3(0,0,BAR.z+STAND_OFF));place.y = feet.y
	var step := (place-feet).limit_length(2.8*delta)
	if step.length() < .002:return
	var next := _slide(step)
	if next.distance_to(place) <= feet.distance_to(place):game.player.global_position = next;_place_player()

func _place_player() -> void:
	PhysicsServer3D.body_set_state(game.player.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,game.player.global_transform)

func _stand(at: Transform3D) -> void:
	global_transform = at;body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

## The front wheels roll, the casters swing round behind the way they are taken.
func _trail(from: Transform3D, to: Transform3D, along: float) -> void:
	var turned := wrapf(to.basis.get_euler().y-from.basis.get_euler().y,-PI,PI)
	for side in [["L",-1.0],["R",1.0]]:
		var wheel: Node3D = parts["Wheel_"+side[0]];wheel.rotation.x = fposmod(wheel.rotation.x-(along+side[1]*turned*.395)/.095,TAU)
		var caster: Node3D = parts["Caster_"+side[0]]
		var step: Vector3 = to.basis.inverse()*(to*caster.position-from*caster.position);var gone := Vector2(step.x,step.z).length()
		if gone < .00001:continue
		caster.rotation.y = lerp_angle(caster.rotation.y-turned,atan2(-step.x,-step.z),1-exp(-gone/.05))
		var roller: Node3D = parts["Roller_"+side[0]];roller.rotation.x = fposmod(roller.rotation.x-gone/.06,TAU)

# Into the work ---------------------------------------------------------------
## A heavy part on the hook goes home in the work as it hangs: rolled in along a level way, or let down
## along one from above. Home, it stands there with its chain slack, and unhooked it is fitted. A copy
## that goes in turned over has its eyes on its other face, so it only has a line into its own place.

func _slots() -> Array:
	if _takes_of != game.model.assemblies.size():
		_takes_of = game.model.assemblies.size();_takes = []
		for owner in game.model.assemblies:
			for sid in game.model.assemblies[owner].slots:
				if game.model.slot_definition(owner,sid).get("source_supports",[]).has(SUPPORT):_takes.append([owner,sid])
	return _takes

## Where `uid` hangs when it is home in a connection, or null where it would hang turned over.
func _home_in(owner: String, sid: String, uid: String) -> Variant:
	var to: Transform3D = game.components.slot_pose(owner,sid)*_slung(uid).affine_inverse()
	return to.orthonormalized() if to.basis.y.normalized().y > .999 else null

func _out_of(owner: String, sid: String) -> Vector3:
	return game.assembly_node(owner).global_basis*_vec(game.model.slot_definition(owner,sid).way)

func _find_place() -> void:
	var was := _place;_place = {}
	game.components.hung_body = null
	if load_uid.is_empty():_came_out = true;return
	if not _hold.at.is_empty():
		# Its screws draw it in, and the hook's hold on it goes along.
		_place = _placed(_hold.at[0],_hold.at[1],_home_in(_hold.at[0],_hold.at[1],load_uid));_bob = _place.to.origin
		laid[load_uid] = Transform3D(laid[load_uid].basis,_bob);return
	# A matching rim still in storage can be nearer than the rim on
	# the trestles. Keep a blocked seat only to explain its refusal
	# when none of the matching seats is ready.
	var least := INF
	var blocked := true
	for entry in _slots():
		if not game.interactable_assembly(entry[0]) or not str(game.model.assemblies[entry[0]].slots[entry[1]]).is_empty() or game.model.slot_definition(entry[0],entry[1]).accepts != _kind(load_uid):continue
		var to: Variant = _home_in(entry[0],entry[1],load_uid)
		if to == null or not game.components.placement_error(entry[0],entry[1],load_uid,false).is_empty():continue
		var away: float = to.origin.distance_to(_hang().origin)
		var gated: bool = not game.equipment.slot_state_error(entry[0],entry[1]).is_empty()
		if (blocked and not gated) or (blocked==gated and away<least):
			blocked = gated
			least = away;_place = _placed(entry[0],entry[1],to)
	if was.get("sid","") != _place.get("sid",""):_came_out = true
	if not _place.is_empty() and not home_in() and _flat(_place.to.origin-_hang().origin).length() < TURN_BY:game.components.hung_body = bodies.get(load_uid)

func _placed(owner: String, sid: String, to: Transform3D) -> Dictionary:
	var out := _out_of(owner,sid)
	# Where the hoist stands for it, if not at the end of the way in.
	var stood: Array = game.model.slot_definition(owner,sid).get("stood",[])
	return {"owner":owner,"sid":sid,"to":to,"way":out.normalized(),"far":out.length(),"narrow":not stood.is_empty(),"stood":out if stood.is_empty() else game.assembly_node(owner).global_basis*_vec(stood)}

func _down() -> bool:return not _place.is_empty() and _place.way.y > .5
func _along(at: Transform3D) -> float:return (at.origin-_place.to.origin).dot(_place.way)
func _beside(at: Transform3D) -> Vector3:return at.origin-_place.to.origin-_place.way*_along(at)
func _askew(at: Transform3D) -> float:return wrapf(at.basis.get_euler().y-_place.to.basis.get_euler().y,-PI,PI)

## Whether a part hanging at `at` is on its line into the work.
func _guided(at: Transform3D) -> bool:
	if _place.is_empty():return false
	var along := _along(at);var beside := _beside(at)
	return along > -.05 and along < _place.far+(TOO_HIGH if _down() else .05) and _flat(beside).length() <= GUIDE and absf(beside.y) <= GUIDE_HIGH and absf(_askew(at)) <= GUIDE_TURN

## Drawn onto its line, and no further than home. Level with its place only as it goes in.
func _drawn_in(at: Transform3D, delta: float) -> Transform3D:
	# On the work's own ways it doesn't swing on ahead of the hook that brings it.
	var pull := minf(1.0,GUIDE_PULL*delta);var beside := _beside(at)
	var along := maxf(maxf(_along(at),(hook()-_place.to.origin).dot(_place.way)-GUIDE_LEAD),0.0) if not _down() else maxf(_along(at),0.0)
	var high := beside.y*clampf(along/.15,0.0,1.0) if not _down() else beside.y
	_drift -= _flat(Vector3(_drift.x,0,_drift.y)-_place.way*Vector3(_drift.x,0,_drift.y).dot(_place.way))
	_yaw_speed = 0.0
	# A flush shoulder slides along the head. Once centred, use the
	# seat's actual line instead of easing forever against its edge.
	if _down() and _flat(beside).length()<.0005 and absf(_askew(at))<.001:
		var seat: Transform3D = _place.to
		seat.origin += _place.way*along
		return seat
	return Transform3D(Basis(Vector3.UP,at.basis.get_euler().y-_askew(at)*pull),_place.to.origin+_place.way*along+Vector3(beside.x,0,beside.z)*(1-pull)+Vector3.UP*high)

func _go_home() -> void:
	seated = true;_came_out = false;_bob = _place.to.origin;_yaw = _place.to.basis.get_euler().y;_drift = Vector2.ZERO;_yaw_speed = 0.0
	laid[load_uid] = _hang();_say("thud",-4)
	if not game.model.slot_definition(_place.owner,_place.sid).has("hold"):return
	# Fitted as it hangs: its screws go in now. What refuses it says so at Unhook.
	_hold.at = [_place.owner,_place.sid]
	if not game.model.install_supported(_place.owner,_place.sid,load_uid,SUPPORT).ok:_hold.at = [];return
	_reconcile();game.components.sync(_place.owner);game.hud.refresh()

## Whether the part on the hook stands home in the work.
func home_in() -> bool:
	return seated and not _place.is_empty() and _hang().origin.distance_to(_place.to.origin) < .02

## The solids of the work the part goes into, and of what that lies on.
func _into() -> Array[RID]:
	var result: Array[RID] = []
	if _place.is_empty():return result
	var build: String = game.model.top_level(_place.owner)
	result.append(game.assembly_node(build).get_rid())
	# What it lies on touches the part too: the lift's keys come up through both.
	var lift: Node = game.equipment.get_equipment("chest_lift")
	if lift != null and build == lift.BASE and lift.start_error("").is_empty():result.append(lift.head.get_rid())
	var stands: Node = game.equipment.get_equipment("chest_stands")
	if stands != null and stands.data.builds.has(build):result.append(stands.stands.get_rid())
	var trestles: Node = game.equipment.get_equipment("chest_trestles")
	if trestles != null and trestles.data.builds.has(build):result.append_array(trestles.hardware)
	return result

## The turn a hand gives the hanging part, from the hoist's own: straight to the one with which the hoist stands
## outside a level way in, or at work over its place to the one it goes in by; else a quarter. A hoist that comes
## from another side gets it in line from there: turned for the right side already, or with no room for that turn.
func _turned_for() -> float:
	if not _place.is_empty() and (not _down() or _flat(_place.to.origin-_hang().origin).length() < TURN_BY):
		var turns: Array = [global_rotation.y] if _down() else [atan2(_place.stood.x,_place.stood.z),global_rotation.y]
		turns = turns.map(func(stood):return wrapf(_place.to.basis.get_euler().y-stood,-PI,PI)).filter(func(wanted):return absf(wrapf(wanted-_yaw_from,-PI,PI)) > .2)
		var free: Array = turns if turns.size() < 2 else turns.filter(func(wanted):return _turn_error(wanted).is_empty())
		if not turns.is_empty():return turns[0] if free.is_empty() else free[0]
	return wrapf(_yaw_from+PI/2,-PI,PI)

## Where the pusher stands for a level insertion or a drop with an authored approach, while they push the hoist from another side; null
## once they are round, or where there is no room for them.
func come_round(owner: String, sid: String) -> Variant:
	if not gripped or seated or _place.is_empty() or (_down() and not _place.narrow) or _place.owner != owner or _place.sid != sid:return null
	var way := _flat(_place.stood).normalized();var home: Vector3 = _place.to.origin
	var off := absf(way.angle_to(_flat(game.player.global_position-home)))
	if off < deg_to_rad((NARROW_SIDE if _place.narrow else ROUND_SIDE)[int(_coming_round)]):
		_coming_round = false
		return null
	_coming_round = true
	var stands: Node = game.equipment.get_equipment("work_stands")
	for out in COME_OUT:
		var far: float = float(data.reach)+BAR.z+STAND_OFF+out
		var spot := Vector3(home.x+way.x*far,global_position.y,home.z+way.y*far)
		if stands == null or stands.stands_free(spot):return spot
	return null

## Half the way across the part, over the floor: what it needs round its balance point to turn.
func _round() -> float:
	var box := _box(load_uid)
	return Vector2(maxf(-box.position.x,box.end.x),maxf(-box.position.z,box.end.z)).length()

## What a turn of the hanging part to `turned` would swing it against.
func _turn_error(turned: float) -> String:
	var from := _hang();var swing := wrapf(global_rotation.y+turned-_yaw,-PI,PI);var stuck := _load_depth(from)+.002
	var steps := ceili(absf(swing)/.2)
	for i in range(1,steps):
		if _load_depth(Transform3D(Basis(Vector3.UP,_yaw+swing*i/steps),from.origin)) > stuck:return ask(["push","pump"],"No room to turn")
	return ""

## The part on the hook, for a connection it fits (component_interaction.gd MOVERS).
func piece_for(owner: String, sid: String) -> String:
	return load_uid if _kind(load_uid) == game.model.slot_definition(owner,sid).accepts and _home_in(owner,sid,load_uid) != null else ""

func fetch_error(owner: String, sid: String) -> String:
	var kind: String = game.model.slot_definition(owner,sid).accepts
	var named := Names.brief(Names.part(game.model,kind))
	# The left one's place, the right one on the hook.
	if not load_uid.is_empty() and _kind(load_uid) != kind and _either_side(_kind(load_uid)) == _either_side(kind):return Refusal.WRONG_SIDE
	var cart := _cart()
	if cart != null and cart.heavy(kind) and _kind(load_uid) != kind and not laid.keys().any(func(uid):return _kind(uid) == kind):
		if cart.heavy_piece(kind).is_empty():return cart.fetch_error(owner,sid)
		if _cart_far(owner,sid):return cart._roll_up()
		if load_uid.is_empty() and not _buried([kind]).is_empty():return "Take off the %s"%_named(_buried([kind]))
	return Refusal.WRONG_SIDE if _kind(load_uid) == kind else "Hook on the %s"%named

static func _either_side(kind: String) -> String:return kind.trim_suffix("-l").trim_suffix("-r")

func lets_in(owner: String, sid: String) -> bool:
	# A freshly hooked load still rests on its rack, shelf or trolley.
	return _place.get("sid","") == sid and _place.owner == owner and (home_in() or not seated and _guided(_hang()))

## What still keeps the part on the hook out of a connection. Never "": unhooking it there fits it.
func away_error(owner: String, sid: String) -> String:
	if _place.get("sid","") != sid or _place.owner != owner:return fetch_error(owner,sid) if piece_for(owner,sid).is_empty() else "Bring the %s closer"%_named(load_uid)
	var named := _named(load_uid)
	if home_in():return ask(["unhook"],"Unhook the %s"%named)
	if _guided(_hang()):return ask(["lower"],"Lower the %s"%named) if _down() else ask(["push"],"Push the %s in"%named)
	var beside := _beside(_hang())
	# The longer beams need to turn before the arms obstruct them. Offer the turn
	# as soon as it can line up the part, including a diagonal approach from behind.
	var away := _flat(_hang().origin-_place.to.origin).length()
	var askew := absf(_askew(_hang())) > GUIDE_TURN
	if away >= (TURN_BY if _down() else maxf(AT_WORK,_round()+TURN_ROOM) if askew else AT_WORK):return ask(["push"],"Bring the %s closer"%named)
	if askew:
		var stopped := _turn_error(_turned_for())
		return ask(["turn"],"Turn the %s"%named) if stopped.is_empty() else stopped
	if _down():
		if _along(_hang()) < _place.far*OVER_IT:return ask(["pump"],"Raise the %s"%named)
	elif beside.y > GUIDE_HIGH:return ask(["lower"],"Lower the %s"%named)
	elif beside.y < -GUIDE_HIGH:return ask(["pump"],"Raise the %s"%named)
	return ask(["push"],"Line up the %s"%named)

func slide_in(owner: String, sid: String, _uid: String) -> String:return away_error(owner,sid)

## Where the manual sends the player for what these open connections take: the part, and the hoist until
## its hook is there; and home in the work, the part to unhook.
func heavy_sources(owner: String, sids: Array) -> Array[Dictionary]:
	if _dirty:_reconcile()
	var result: Array[Dictionary] = []
	if not _hold.at.is_empty():return [{"hook":load_uid,"node":_hold.node(),"point":laid[load_uid].origin}] as Array[Dictionary] if _hold.error().is_empty() else result
	if home_in():return [{"hook":load_uid,"node":bodies[load_uid],"point":bodies[load_uid].global_position}] as Array[Dictionary]
	if sids.any(func(sid):return not piece_for(owner,sid).is_empty()):return result
	for uid in laid.keys()+waiting.keys():
		if uid == load_uid or not sids.any(func(sid):return game.model.slot_definition(owner,sid).accepts == _kind(uid) and _home_in(owner,sid,uid) != null):continue
		var node: Node3D = bodies[uid] if bodies.has(uid) else _shown(uid)
		result.append({"hook":uid,"node":node,"point":_stands(uid).origin})
		if gripped:break
		# On the trolley still far from the work, the trolley comes first, and what else it takes there.
		if _on_cart(uid) and _cart_far(owner,sids[0]):
			var rest: Array[Dictionary] = _cart().heavy_sources(owner,sids)
			if not rest.is_empty():return rest
			result.clear()
			# With its bar in hand the way to the work shows (manual_placement_guidance.gd _places).
			if _cart().grip != 0:return result
			result.append({"push":true,"node":_cart()._near_bar().node,"point":_cart()._near_bar().point})
			break
		# Beside it, what brings the hook onto it; else the bar.
		var asked: Array = Refusal.way(Refusal.asked(_hook_error.bind(uid))).get("way",[]) if _under() == uid else ["push"]
		for control in [["push",parts.Bar],["pump",parts.Handle],["lower",parts.Knob]]:
			if asked.has(control[0]):result.append({"push":true,"node":control[1],"point":control[1].global_position})
		break
	if not result.is_empty():return result
	var buried := _buried(sids.map(func(sid):return game.model.slot_definition(owner,sid).accepts))
	if not buried.is_empty() and not _cart_far(owner,sids[0]):return [{"hook":buried,"node":_shown(buried),"point":_shown(buried).global_position}] as Array[Dictionary]
	if _cart() != null and sids.any(func(sid):return _cart().heavy(game.model.slot_definition(owner,sid).accepts)):result = _cart().heavy_sources(owner,sids)
	# With nothing on the hook the page is never dark: the part itself shows, however it lies.
	for uid in _known():
		if not result.is_empty():break
		if not sids.any(func(sid):return game.model.slot_definition(owner,sid).accepts == _kind(uid)):continue
		var node: Node3D = bodies[uid] if bodies.has(uid) else _shown(uid)
		if node != null and node.is_visible_in_tree():result.append({"hook":uid,"node":node,"point":node.global_position})
	return result

## Every part it can carry that is not fitted yet, off the shelves first.
func _known() -> Array:
	var loose: Array = _copies().values().reduce(func(sum,uids):return sum+uids,[]).filter(func(uid):return game.model.items[uid].location != "installed")
	return loose.filter(_out)+loose.filter(func(uid):return not _out(uid))
func _out(uid: String) -> bool:return game.model.items[uid].location != "bin"

## Too far from the work for the hoist to take the part straight across.
func _cart_far(owner: String, sid: String) -> bool:
	return _flat(_cart().global_position-game.components.slot_point(owner,sid)).length() > CART_NEAR

func _take(uid: String) -> void:
	load_uid = uid;seated = true;_bob = laid[uid].origin;_drift = Vector2.ZERO;_yaw_speed = 0.0
	_yaw = (laid[uid] as Transform3D).basis.get_euler().y;_yaw_from = wrapf(_yaw-global_rotation.y,-PI,PI);_say("clack",-8)

# What is drawn ---------------------------------------------------------------
## Which way the knob opens, from when E is offered at it until it turns.
func _show_way() -> void:
	var offered: bool = game.target.get("controller") == self and game.target.get("action","") == "lower" and not game.targeting.offered_key.is_empty()
	if opening >= OPENS or not (offered or lowering):
		_ways.clear();return
	var eye: Vector3 = game.camera.global_position
	var middle: Vector3 = parts.Knob.global_position+Vector3.UP*HEADS.over
	var far: Vector3 = (middle-eye).slide(Vector3.UP).normalized()*HEADS.out
	_ways.along(HEADS.round.map(func(turned):return middle+far.rotated(Vector3.UP,deg_to_rad(turned))),eye,HEADS.size)

func _pose() -> void:
	var mast: float = (height-float(data.hook[0]))/2
	parts.floor_hoist_mast.position.y = mast;parts.floor_hoist_carriage.position.y = height
	for group in solids:
		for solid in solids[group]:solid.node.position = solid.at+Vector3.UP*(0.0 if group == "base" else mast if group == "mast" else height)
	parts.Handle.rotation.x = -deg_to_rad(stroke);parts.Plunger.position.y = .24-.05*sin(deg_to_rad(stroke))
	parts.Knob.rotation.y = deg_to_rad(opening);parts.Brake.rotation.x = -deg_to_rad(30) if gripped else 0.0
	var share := clampf(float(_spec(load_uid).kg)/500.0,0,1)*clampf(1-maxf(_slack(),0)/.02,0,1) if not load_uid.is_empty() else 0.0
	if carrying_fixture():share = fixture.mass()/500.0
	parts.Needle.basis = parts.Needle.basis.slerp(Basis(Vector3(0,1,1).normalized(),-share*deg_to_rad(270)*.5)*Basis(Vector3(0,1,1).normalized(),-share*deg_to_rad(270)*.5),.2).orthonormalized()
	var over := 1.885+mast
	for i in 4:
		var x := -.125 if i < 2 else .125;var low: float = .60 if i%2 == 0 else height+.25
		_belts[i].position = Vector3(x,(low+over)/2,-.514 if i%2 == 0 else -.586);_belts[i].scale.y = over-low
	_pose_load()
	if carrying_fixture():fixture.pose_load()

func _pose_load() -> void:
	var near := load_uid if not load_uid.is_empty() else _under()
	var hooked := not load_uid.is_empty()
	var strapped: bool = not near.is_empty() and _spec(near).has("strap")
	_sling.visible = hooked and not _bare_strap(near);_straps.visible = strapped;_mark.visible = hooked and not seated and not _guided(_hang())
	var pinned: bool = not near.is_empty() and _spec(near).has("pin")
	for eye in _eyes:eye.visible = not near.is_empty() and not pinned and not strapped
	_pin.visible = pinned
	var fitted: bool = not near.is_empty() and near == _hold.uid()
	if near.is_empty() or hooked and not (laid.has(near) and (fitted or bodies.has(near))):return
	var at := _stands(near);var top := hook()
	if hooked:
		var chain := (top-_bob).normalized()
		if not seated:at = _drawn(_lean)
		if not fitted:_set_body(near,at)
		# The ring stays on the hook; each leg goes to its own eye, straight if that takes its whole length.
		_sling.global_transform = Transform3D(Basis(Quaternion(Vector3.UP,chain))*Basis(Vector3.UP,_yaw),top)
		for side in [["Leg_L",-1.0],["Leg_R",1.0]]:
			var leg: MeshInstance3D = _sling.get_node(side[0])
			var root: Vector3 = at.affine_inverse()*(_sling.global_transform*Vector3(side[1]*ROOT,-RING,0))
			_pose_leg(leg,at,root,Vector3(side[1]*_half(near),_rise(near),0),side[1])
	var ready: bool = hooked or _hook_error(near).is_empty()
	if pinned:
		_pin.global_transform = at*Transform3D(Basis.IDENTITY,Vector3.UP*_rise(near))
		_pin.material_override = null if hooked else _glow.ready if ready else _glow.far
	if strapped:_wrap(near,at,hooked,ready)
	for i in 2:
		_eyes[i].global_transform = at*Transform3D(Basis.IDENTITY,Vector3(_half(near)*(i*2-1),0,0))
		_eyes[i].material_override = null if hooked else _glow.ready if ready else _glow.far
	if _mark.visible:_pose_mark(near)

## Its straps as they lie round it, up to the chain's hooks or the hoist's own, or standing up over it before it hangs.
func _wrap(uid: String, at: Transform3D, hooked: bool, ready: bool) -> void:
	var spec := _spec(uid);var part := at*_slung(uid);var up := _vec(spec.normal);var section: Array = spec.strap.round
	for n in _straps.multimesh.instance_count/Straps.SEGMENTS:
		if n >= spec.eyes.size():_straps.lay(n,PackedVector3Array(),Vector3.RIGHT);continue
		var eye := _vec(spec.eyes[n]);var top := eye+up*_rise(uid)
		if hooked and _bare_strap(uid):top = part.affine_inverse()*hook()
		var corners := [[0,2],[1,2],[1,3],[0,3]].map(func(c):return Vector3(eye.x,section[c[0]],section[c[1]]))
		var way := Straps.round_section(top,corners,func(p):return Vector2(p.z,p.y*up.y),func(p):return Vector3(eye.x,p.y*up.y,p.x))
		for i in way.size():way[i] = part*way[i]
		_straps.lay(n,way,part.basis.x)
	_straps.material_override = _strap_look if hooked else _glow.ready if ready else _glow.far

## The leg's axis in its own mesh: the models' legs are drawn 32 degrees apart from straight down.
static func _axis(side: float) -> Vector3:return Vector3(side*sin(deg_to_rad(32)),-cos(deg_to_rad(32)),0)

## A leg's mesh cut into its separate closed pieces, once: the links, and everything from HOOK_FROM on as its hook.
func _split(leg: MeshInstance3D) -> void:
	var arrays: Array = leg.mesh.surface_get_arrays(0);var axis := _axis(-1.0 if leg.name == "Leg_L" else 1.0)
	var vertices: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX];var indices: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
	# Vertices at one place are one, and a triangle joins its three.
	var places := {};var of := PackedInt32Array()
	for vertex in vertices:of.append(places.get_or_add(Vector3i((vertex*100000).round()),places.size()))
	var joined := PackedInt32Array(range(places.size()))
	var first := func(one: int) -> int:
		while joined[one] != one:one = joined[one]
		return one
	for i in indices.size():
		if i%3 > 0:
			var from: int = first.call(of[indices[i]]);joined[from] = first.call(of[indices[i-i%3]])
	var boxes := {}
	for i in vertices.size():
		var piece: int = first.call(of[i])
		boxes[piece] = (boxes[piece] as AABB).expand(vertices[i]) if boxes.has(piece) else AABB(vertices[i],Vector3.ZERO)
	var groups := {}
	for piece in boxes:
		var down: float = boxes[piece].get_center().dot(axis)
		groups[piece] = "Hook" if down > HOOK_FROM else "Link_%03d"%roundi(down*1000)
	var made := {}
	for i in indices:
		var group: String = groups[first.call(of[i])]
		if not made.has(group):made[group] = {"index":{},"data":[PackedVector3Array(),PackedVector3Array(),PackedColorArray(),PackedInt32Array()]}
		var one: Dictionary = made[group];var data_of: Array = one.data
		if not one.index.has(i):
			one.index[i] = data_of[0].size();data_of[0].append(vertices[i]);data_of[1].append(arrays[Mesh.ARRAY_NORMAL][i]);data_of[2].append(arrays[Mesh.ARRAY_COLOR][i])
		data_of[3].append(one.index[i])
	var links: Array = []
	for group in made:
		var surface: Array = [];surface.resize(Mesh.ARRAY_MAX);var data_of: Array = made[group].data
		surface[Mesh.ARRAY_VERTEX] = data_of[0];surface[Mesh.ARRAY_NORMAL] = data_of[1];surface[Mesh.ARRAY_COLOR] = data_of[2];surface[Mesh.ARRAY_INDEX] = data_of[3]
		var mesh := ArrayMesh.new();mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,surface);mesh.surface_set_material(0,leg.mesh.surface_get_material(0))
		var node := MeshInstance3D.new();node.name = group;node.mesh = mesh;node.cast_shadow = leg.cast_shadow;node.visible = false
		leg.add_child(node)
		if group != "Hook":links.append([node,mesh.get_aabb().get_center().dot(axis)])
	links.sort_custom(func(a,b):return a[1] < b[1])
	_links[leg.name] = {"whole":leg.mesh,"links":links,"hook":leg.get_node("Hook")}

## From `root` on the ring to `eye`, both in the frame of the part (y = 0 its face with the eyes).
## Taking its whole length, the leg is one mesh; slack, its pieces lie along the line it hangs in.
func _pose_leg(leg: MeshInstance3D, at: Transform3D, root: Vector3, eye: Vector3, side: float) -> void:
	var made: Dictionary = _links[leg.name]
	var key := [at,root,eye]
	if _laid_for.has(leg.name) and range(3).all(func(i):return _laid_for[leg.name][i].is_equal_approx(key[i])):return
	_laid_for[leg.name] = key
	var slack := root.distance_to(eye) < LEG-.0005
	leg.mesh = null if slack else made.whole
	for node in leg.get_children():node.visible = slack
	var axis := _axis(side)
	if not slack:
		# Seen from the sling, as it is when tight.
		var to: Vector3 = _sling.global_transform.affine_inverse()*(at*eye)-Vector3(side*ROOT,-RING,0)
		leg.transform = Transform3D(Basis(Quaternion(axis,to.normalized())),Vector3(side*ROOT,-RING,0))
		return
	leg.global_transform = at
	# The hook is stiff: it leads into the eye the way the chain comes, and the links take up the rest.
	var into := (eye-root).normalized();var chord := into;var line: PackedVector3Array
	var apart := root.distance_to(eye);var stiff := LEG-HOOK_FROM
	# How far off the straight way the hook can point and still be reached by the links.
	var most := acos(clampf((apart*apart+stiff*stiff-HOOK_FROM*HOOK_FROM)/(2*apart*stiff),-1.0,1.0))
	# The line is made longer by what the straight links cut off its corners.
	var reach := HOOK_FROM;var places := PackedVector3Array();places.resize(made.links.size())
	for i in 10:
		var up := minf(into.y,HOOK_RISE);var level := Vector3(into.x,0,into.z).normalized()
		into = level*sqrt(1-up*up)+Vector3.UP*up
		if chord.angle_to(into) > most:into = chord.slerp(into,most/chord.angle_to(into))
		line = _hanging(root,eye-into*stiff,reach)
		var sum := 0.0;var from := root
		for n in places.size():
			places[n] = _on(line,made.links[n][1]*reach/HOOK_FROM);sum += from.distance_to(places[n]);from = places[n]
		reach = maxf(reach+HOOK_FROM-sum-from.distance_to(line[-1]),HOOK_FROM)
		into = into.lerp((line[-1]-line[-5]).normalized(),.5).normalized()
	line.append(eye)
	# Lying, a piece's width stays level.
	var across: Vector3 = at.basis.inverse()*_sling.global_basis.z;across = Vector3(across.x,0,across.z).normalized()
	for n in places.size():
		var link: Array = made.links[n];var middle: float = link[1]*reach/HOOK_FROM
		var along := (_on(line,middle+.013)-_on(line,middle-.013)).normalized()
		across = (across-along*across.dot(along)).normalized()
		link[0].transform = _turned(axis,along,across,places[n],link[1])
	var end := (eye-line[-2]).normalized()
	made.hook.transform = _turned(axis,end,(across-end*across.dot(end)).normalized(),eye,LEG)

## A piece that was `down` the straight leg, its axis now `along`, its width still `across`.
static func _turned(axis: Vector3, along: Vector3, across: Vector3, place: Vector3, down: float) -> Transform3D:
	var basis := Basis(along,across.cross(along),across)*Basis(axis,Vector3.BACK.cross(axis),Vector3.BACK).transposed()
	return Transform3D(basis,place-basis*(axis*down))

static func _on(line: PackedVector3Array, along: float) -> Vector3:
	for i in line.size()-1:
		var step := line[i].distance_to(line[i+1])
		if along <= step or i == line.size()-2:return line[i].lerp(line[i+1],along/step) if step > 0 else line[i]
		along -= step
	return line[0]

## The line `length` long hanging between two points over the face: sagging, lying on the face where
## it would go into it, and bowed to the side if that is still too short.
static func _hanging(from: Vector3, to: Vector3, length: float) -> PackedVector3Array:
	var side := Vector3.UP.cross(Vector3(to.x-from.x,0,to.z-from.z)).normalized()
	var line := PackedVector3Array();line.resize(25)
	var lay := func(sag: float, bow: float) -> float:
		var sum := 0.0
		for i in line.size():
			var t := float(i)/(line.size()-1)
			var point := from.lerp(to,t)+side*bow*sin(PI*t)
			point.y = maxf(point.y-sag*4*t*(1-t),LIE)
			line[i] = point
			if i > 0:sum += line[i-1].distance_to(point)
		return sum
	var bowed: bool = lay.call(1.0,0.0) < length
	var low := 0.0;var high := .3 if bowed else 1.0
	for i in 20:
		var middle := (low+high)/2
		if lay.call(1.0 if bowed else middle,middle if bowed else 0.0) < length:low = middle
		else:high = middle
	return line

## A frame on the ground under the hanging part: green where it can stand.
func _pose_mark(uid: String) -> void:
	var box := _box(uid);var gap := _ground(_hang()*Vector3(box.get_center().x,box.position.y,box.get_center().z),3.0)
	_mark.visible = gap < 2.9
	var tops := _tops(3.0);var level := _hang().origin.y+box.position.y-gap
	var flat: bool = _rolls(tops) == null and tops.all(func(top):return not top.is_empty() and absf(top.position.y-level) < .03)
	_mark.global_transform = Transform3D(Basis(Vector3.UP,_yaw),_hang()*Vector3(0,box.position.y,0)+Vector3.DOWN*(gap-.004))
	for i in 4:
		var strip: MeshInstance3D = _mark.get_child(i);var side := -1.0 if i%2 == 0 else 1.0;var middle := box.get_center()
		strip.mesh.size = Vector3(box.size.x+.06,.004,.025) if i < 2 else Vector3(.025,.004,box.size.z+.01)
		strip.position = Vector3(middle.x,0,middle.z+side*(box.size.z/2+.0175)) if i < 2 else Vector3(middle.x+side*(box.size.x/2+.0175),0,middle.z)
		strip.material_override = _glow.ready if flat else _glow.far

func _say(sound: String, volume: float) -> void:
	if not _voices.has(sound):
		var player := AudioStreamPlayer3D.new();player.stream = RigSounds.stream(sound);player.unit_size = 4;player.max_distance = 25
		player.position.y = .6;add_child(player);_voices[sound] = player
	_voices[sound].volume_db = volume;_voices[sound].pitch_scale = randf_range(.94,1.06);_voices[sound].play()

# Saving ----------------------------------------------------------------------
func saves_in_motion() -> bool:return true

func capture() -> Dictionary:
	# A part the model took off the hook this tick is no load any more (_reconcile).
	var held := load_uid if game.model.items.has(load_uid) and game.model.items[load_uid].location == "support:"+SUPPORT else ""
	var stands: Array = []
	for uid in laid:
		var at: Transform3D = laid[uid];stands.append({"uid":uid,"at":[at.origin.x,at.origin.y,at.origin.z,at.basis.get_euler().y]})
	# What hangs here fitted already is no load to the model, but in `holds`.
	return {"version":1,"at":[global_position.x,global_position.z,global_rotation.y],"height":height,"load":held,"seated":seated and not held.is_empty(),"turned":_yaw_from,"laid":stands,"holds":_hold.at.duplicate()}

func validate(saved: Variant, candidate: AssemblyModel = null, _world: Dictionary = {}) -> Array[String]:
	if not PoseCodec.same_keys(saved,["version","at","height","load","seated","turned","laid","holds"]) or saved.version != 1:return ["Invalid floor hoist snapshot."]
	if not PoseCodec.number(saved.height) or saved.height < data.hook[0]-.001 or saved.height > data.hook[1]+.001:return ["Floor hoist height exceeds its limits."]
	if not saved.at is Array or saved.at.size() != 3 or not saved.at.all(PoseCodec.number) or not PoseCodec.number(saved.turned) or not saved.laid is Array:return ["Invalid floor hoist place."]
	if not saved.laid.all(func(stand):return stand is Dictionary and stand.get("uid") is String and stand.get("at") is Array and stand.at.size() == 4 and stand.at.all(PoseCodec.number)):return ["Invalid floor hoist load."]
	if not saved.load is String or not saved.seated is bool or saved.seated and saved.load.is_empty():return ["Invalid floor hoist load."]
	if not saved.load.is_empty() and not saved.laid.any(func(stand):return stand.uid == saved.load):return ["Invalid floor hoist load."]
	if not saved.holds is Array or not (saved.holds.is_empty() or saved.holds in _hold.places and saved.load.is_empty()):return ["Invalid part on the floor hoist."]
	if candidate != null and not saved.holds.is_empty():
		var held := str(candidate.assemblies[saved.holds[0]].slots[saved.holds[1]])
		if held.is_empty() or not saved.laid.any(func(stand):return stand.uid == held):return ["Invalid part on the floor hoist."]
	if candidate != null and candidate.uids_at("support:"+SUPPORT) != ([saved.load] if not saved.load.is_empty() else []):return ["The floor hoist's load isn't the one on its hook."]
	return []

func apply(saved: Dictionary) -> void:
	if not validate(saved).is_empty():return
	if gripped:_let_go()
	speed = 0.0;spin = 0.0;pumping = false;lowering = false;opening = 0.0;blocked_reason = "";_drift = Vector2.ZERO;_yaw_speed = 0.0
	_stand(Transform3D(Basis(Vector3.UP,saved.at[2]),Vector3(saved.at[0],0,saved.at[1])))
	height = saved.height;load_uid = saved.load;seated = saved.seated;_yaw_from = saved.turned;laid = {}
	for stand in saved.laid:laid[stand.uid] = Transform3D(Basis(Vector3.UP,stand.at[3]),Vector3(stand.at[0],stand.at[1],stand.at[2]))
	_swung_at = global_transform;_lean = 0.0
	_hold.at = saved.holds.duplicate();_hold.settle()
	if not _hold.at.is_empty():load_uid = _hold.uid();seated = true
	if laid.has(load_uid):_bob = laid[load_uid].origin;_yaw = laid[load_uid].basis.get_euler().y
	_reconcile();_pose()
