extends "res://scripts/equipment.gd"
## The parts trolley: a hand cart that carries the hand parts of the pages ahead
## from the shelves to the work (design/game/parts-trolley.md). Optional: no step
## and no other pickup knows about it. A part on it is at the model location
## "trolley"; where it lies is this script's `cargo`. Local frame: length along x,
## the side rack toward +z, a push bar at each end.
## A part too heavy for the hands (`carry` "trolley") lies alone or in a low pile on the
## top deck. It slides on from its shelf and off into its place on the work, each time with
## the trolley beside it: "Heavy parts" below.
const Names = preload("res://scripts/player_names.gd")
const Hold = preload("res://scripts/equipment_button.gd")
const Sounds = preload("res://scripts/rig_sounds.gd")
const RigKit = preload("res://scripts/rig_kit.gd")
const MODEL := "parts_trolley"
## Backed against the shelving: a wider slit there would be one more narrow gap
## in the hall (tests/kit/layout_limits.gd).
const HOME := Vector3(8.15,0,-.58)
const HALF := Vector2(.65,.45)
const DECK_Z := -.10
const DECKS := {"top":{"y":.86,"room":.95},"low":{"y":.30,"room":.52}}
const CELL := .05
const CELLS := Vector2i(24,12)
## The rack: a long part lies on its own two arms, pinned at the lowest free hole.
const LONG := 1.2
const RACK_Z := .25
const RACK_ROOM := Vector3(3.0,1.0,.45)
const RACK_LOW := .20
const RACK_TOP := 1.26
const HOLE := .02
## How far an arm reaches down: under the part on it, and at its pin.
const ARM_THICK := .02
const ARM_PIN := .05
const LONG_PARTS := 4
## A heavy part may overhang the deck this wide, this many to a pile; what it slides from
## or into is no further than BESIDE from the deck's edge.
const HEAVY_WIDE := .66
const HEAVY_PILE := 2
const BESIDE := 1.1
const SUPPORT := "parts_trolley"
const SLIDE := 1.2
const FIT := .005
const BAR_Y := 1.02
## Metres the pusher stands behind the bar, and walks at (player_controller.gd).
const STAND_OFF := .55
## How far a brush against something may push them off that place.
const ARM := .40
const WALK := 2.8
const RUN := 4.5
const TURN := PI/2
## Seconds to full speed empty, and what each piece on it adds, up to HEAVIEST.
const PICK_UP := .45
const PER_PIECE := .02
const HEAVIEST := .85
## Brushing past something it is steered nearly along, it glides: sideways a share of its
## way, turning this fast, at this share of its speed. Met steeper than STEEP, it stops.
const STEEP := .5
const GLIDE := .35
const GLIDE_TURN := .7
const GLIDE_PACE := .7
## Caught by an edge no more than this, it is walked aside clear of it, this fast.
const CAUGHT := .08
const ASIDE := .5
## A caster this near straight back to front (radians) starts to swing round.
const SWING := PI-.1
## Seconds it rolls on for once let go.
const ROLL_ON := .25
const FLOOR_STEP := .03
const NEAR := 4.0
## Metres it may have been moved since a part came off it, for undo to put that part back.
const STILL_THERE := 8.0

## One entry per place: {"at": "top"|"low"|"rack", "cell": [x, z] or [hole, 0], "kind", "uids"}.
var cargo: Array = []
## Where each part taken off it lay, and where it stood then, for undo: uid -> {"at", "cell", "stood": [x, z]}.
var taken: Dictionary = {}
var revision := 0
var body: AnimatableBody3D
var bars: Dictionary = {}
var lamps: Array[Node3D] = []
var holders: Dictionary = {}
var lights: Node3D
var speed := 0.0
var spin := 0.0
## The end the player pushes from (1 or -1), or 0.
var grip := 0
var _solids: Dictionary = {}
var _attitudes: Dictionary = {}
var _rotations: Dictionary = {}
var _looks: Dictionary = {}
var _arms: Array[Node3D] = []
## Its four casters: {"swivel", "wheel"}, the wheel behind its swivel's axis.
var casters: Array[Dictionary] = []
var _ghost: MeshInstance3D
var _fits_colour: StandardMaterial3D
var _full_colour: StandardMaterial3D
var _spot: Dictionary = {}
var _spot_key := ""
var _errors: Dictionary = {}
var _errors_at := -1
var _voices: Dictionary = {}
var _airborne := 0.0
var _feet := Vector3.ZERO
var _rolled := 0.0
var _turned_off := 0.0
var _dirty := true
var _settle := true
## Heavy parts on their way, uid -> {"from", "rise", "t"} and for one going into the work
## {"shown", "fitted"}: the piece drawn on the way and the one hidden till it lies there.
var _slides: Dictionary = {}

func setup(workshop: Node3D) -> void:
	game = workshop;equipment_id = "parts_trolley";name = "PartsTrolley"
	position = HOME
	body = AnimatableBody3D.new();body.sync_to_physics = false
	body.collision_layer = PhysicsLayers.WORLD;body.collision_mask = 0
	body.set_meta("player_name","parts trolley")
	add_child(body)
	_draw()
	for id in ["cart","top","rack"]:
		var shape := CollisionShape3D.new();shape.shape = BoxShape3D.new();body.add_child(shape);_solids[id] = shape
	_box_solid("cart",AABB(Vector3(-HALF.x,0,-HALF.y),Vector3(HALF.x*2,DECKS.top.y,HALF.y*2)))
	for end in bars:
		var rail := CollisionShape3D.new();rail.shape = BoxShape3D.new()
		rail.shape.size = Vector3(.05,BAR_Y-DECKS.top.y+.02,.5);rail.position = Vector3(end*(HALF.x-.025),(BAR_Y+DECKS.top.y)/2,DECK_Z)
		body.add_child(rail)
	_ghost = MeshInstance3D.new();_ghost.visible = false;_ghost.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(_ghost)
	lights = preload("res://scripts/pick_lights.gd").new();game.add_child(lights);lights.setup(game,self)
	game.model.changed.connect(func():_dirty = true)
	_solidify()

## The model (models/parts-trolley, its GLB copied to assets/rig-kit): the frame in one
## piece, and by themselves the rack's arms, the bars, their lamps' lenses and the casters.
func _draw() -> void:
	_shown("Body",body).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for i in LONG_PARTS:_arms.append(_shown("Arms_%d"%(i+1),body,"Arms_1"))
	for i in 2:
		var end: int = [-1,1][i]
		var bar := _shown("Bar_%d"%i,body,"Bar_0")
		Hold.set_hold_handler(bar,_hold.bind(end));bars[end] = bar
		var lamp := RigKit.lens(body,MODEL,"Lamp_%d"%i,RigKit.at(MODEL,"Lamp_%d"%i))
		lamp.material_override = _glow(Color("5fe08a"));lamp.visible = false;lamps.append(lamp)
	for i in 4:
		# Its two brake pedals on the side away from the rack, whose lowest arms they would meet.
		var swivel := _shown("Swivel_%d"%i,body,"Swivel_%d"%(i%2))
		casters.append({"swivel":swivel,"wheel":_shown("Wheel_%d"%i,swivel,"Wheel_0")})
	# Its painted place on the floor.
	var paint: Material = game.material(Color("d8d2bd"))
	for side in [-1,1]:
		for line in [[Vector3(0,.006,side*.455),Vector3(1.6,.004,.04)],[Vector3(side*.78,.006,0),Vector3(.04,.004,.95)]]:
			game.box(game,HOME+line[0],line[1],paint)

## One node of the model where it rests, drawn with `as_node`'s mesh: equal ones share one.
func _shown(node: String, under: Node3D, as_node: String = node) -> MeshInstance3D:
	var at := RigKit.at(MODEL,node)
	if under != body:at = RigKit.at(MODEL,str(under.name)).affine_inverse()*at
	var shown := RigKit.add(under,MODEL,as_node,at);shown.name = node
	return shown

## The casters trail behind the way each is taken and their wheels roll that far. Taken
## back the way it came, a caster swings round, as a real one does.
func _trail(from: Transform3D, to: Transform3D, yaw: float) -> void:
	for i in casters.size():
		var swivel: Node3D = casters[i].swivel
		var wheel: Node3D = casters[i].wheel
		var step: Vector3 = to.basis.inverse()*(to*swivel.position-from*swivel.position)
		# The cart turns over a wheel that stands still.
		var heading: float = swivel.rotation.y-yaw
		var gone := Vector2(step.x,step.z).length()
		if gone > .00001:
			var way := atan2(-step.z,step.x)
			var off := wrapf(heading-way,-PI,PI)
			if absf(off) > SWING:off = SWING*(1.0 if i%2==0 else -1.0)
			var left := 2*atan(tan(off/2)*exp(-gone/-wheel.position.x))
			wheel.rotation.z = fposmod(wheel.rotation.z-gone*(cos(off)+cos(left))/2/(swivel.position.y+wheel.position.y),TAU)
			heading = way+left
		swivel.rotation.y = wrapf(heading,-PI,PI)

static func _glow(colour: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = colour;material.emission_enabled = true;material.emission = colour
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	return material

# ------------------------------------------------------------------- the load

## How a kind lies on "top", "low" or "rack": {"basis", "bounds", "size", "cells"},
## or {} where it can't. The shelf's attitude first, then lying lower.
func attitude(kind: String, at: String) -> Dictionary:
	var key := at+"/"+kind
	if _attitudes.has(key):return _attitudes[key]
	var box: AABB = _drawn(game.type_sources[kind]).box
	# As it lies on its shelf (part_storage.gd); a save is read before the shelves are up.
	if _rotations.is_empty():_rotations = preload("res://scripts/hangar_layout.gd").layout().workshop.parts_hall.rotations.merged(game.leg_content.get("hip_kit_rotations",{}))
	var turn: Vector3 = AssemblyRuntime.vec(_rotations.get(game.model.definitions.parts[kind].family,[0,0,0]))
	if not [turn.x,turn.y,turn.z].all(func(angle):return is_zero_approx(fposmod(angle+1,90.0)-1)):turn = Vector3.ZERO
	var shelf := Basis.from_euler(turn*PI/180)
	var found := {}
	var best := INF
	if heavy(kind):
		if at=="top":found = _flat(box)
		if at=="top" or not is_long(kind):_attitudes[key] = found;return found
	for tip in [Basis.IDENTITY,Basis(Vector3.RIGHT,PI/2),Basis(Vector3.BACK,PI/2)]:
		for yaw in [0.0,PI/2]:
			var basis: Basis = (Basis(Vector3.UP,yaw)*tip*shelf).orthonormalized()
			var size: Vector3 = (Transform3D(basis,Vector3.ZERO)*box).size
			if size.x+FIT < size.z:continue
			var rank: float
			if at=="rack":
				if size.x <= LONG+FIT or size.x > RACK_ROOM.x or size.y > RACK_ROOM.y or size.z > RACK_ROOM.z:continue
				rank = size.z
			else:
				if size.x > CELLS.x*CELL+FIT or size.z > CELLS.y*CELL+FIT or size.y > DECKS[at].room+FIT:continue
				rank = 0.0 if tip==Basis.IDENTITY else 1.0+size.y
			if rank < best-FIT:
				best = rank
				found = {"basis":basis,"size":size,"cells":Vector2i(maxi(1,ceili((size.x-FIT)/CELL)),maxi(1,ceili((size.z-FIT)/CELL)))}
	_attitudes[key] = found
	return found

## A heavy part lies on its broadest side, its own upright up if it can, its length along the deck.
func _flat(box: AABB) -> Dictionary:
	var found := {}
	var best := INF
	for tip in [Basis.IDENTITY,Basis(Vector3.RIGHT,PI/2),Basis(Vector3.BACK,PI/2)]:
		for yaw in [0.0,PI/2]:
			var basis: Basis = (Basis(Vector3.UP,yaw)*tip).orthonormalized()
			var size: Vector3 = (Transform3D(basis,Vector3.ZERO)*box).size
			if size.x+FIT < size.z or size.x > CELLS.x*CELL+FIT or size.z > HEAVY_WIDE:continue
			if size.y < best-FIT:
				best = size.y
				found = {"basis":basis,"size":size,"cells":Vector2i(ceili((size.x-FIT)/CELL),mini(CELLS.y,ceili((size.z-FIT)/CELL)))}
	return found

## A part as the game draws it, in its own frame: {"mesh", "transform", "box"}.
func _drawn(uid: String) -> Dictionary:
	if not _looks.has(uid):
		var shown: MeshInstance3D = game._mesh(uid)
		_looks[uid] = {"mesh":shown.mesh,"transform":shown.transform,"box":shown.transform*shown.mesh.get_aabb()}
		shown.free()
	return _looks[uid]

func is_long(kind: String) -> bool:
	var size: Vector3 = _drawn(game.type_sources[kind]).box.size
	return size[size.max_axis_index()] > LONG+FIT

## How many of a kind lie on each other at one place: flat ones, to the deck's room.
func stack_limit(kind: String, at: String) -> int:
	var lies := attitude(kind,at)
	if at=="rack" or lies.is_empty() or lies.size.y > .25*minf(lies.size.x,lies.size.z):return 1
	if heavy(kind):return HEAVY_PILE
	return maxi(1,floori((DECKS[at].room+FIT)/lies.size.y))

func _entry_at(at: String, cell: Array) -> Dictionary:
	for entry in cargo:
		if entry.at==at and int(entry.cell[0])==int(cell[0]) and int(entry.cell[1])==int(cell[1]):return entry
	return {}

func _open(at: String, cell: Vector2i, cells: Vector2i) -> bool:
	if cell.x < 0 or cell.y < 0 or cell.x+cells.x > CELLS.x or cell.y+cells.y > CELLS.y:return false
	var wanted := Rect2i(cell,cells)
	return not cargo.any(func(entry):return entry.at==at and wanted.intersects(Rect2i(Vector2i(entry.cell[0],entry.cell[1]),attitude(entry.kind,at).cells)))

## The free place nearest `cell` (the footprint's low corner), or null.
func _nearest_open(at: String, cell: Vector2i, cells: Vector2i) -> Variant:
	var best: Variant = null
	var least := INF
	for x in CELLS.x-cells.x+1:
		for z in CELLS.y-cells.y+1:
			var away := Vector2(x-cell.x,z-cell.y).length_squared()
			if away < least and _open(at,Vector2i(x,z),cells):least = away;best = Vector2i(x,z)
	return best

## The lowest hole free for a long kind beside the rack parts among `on`, or -1.
func free_hole(kind: String, on: Array = cargo) -> int:
	var lies := attitude(kind,"rack")
	if lies.is_empty():return -1
	for i in floori((RACK_TOP-RACK_LOW-lies.size.y+FIT)/HOLE)+1:
		if _hole_open(kind,i,on):return i
	return -1

func _hole_open(kind: String, hole: int, on: Array = cargo) -> bool:
	var others: Array = on.filter(func(entry):return entry.at=="rack")
	var low := RACK_LOW+hole*HOLE
	var high: float = low+attitude(kind,"rack").size.y+HOLE
	return others.size() < LONG_PARTS and not others.any(func(entry):return RACK_LOW+entry.cell[0]*HOLE < high and RACK_LOW+entry.cell[0]*HOLE+attitude(entry.kind,"rack").size.y+HOLE > low+FIT)

## Any place for one more of a kind: [at, cell], or [] when the trolley is full for it.
func room_for(kind: String) -> Array:
	if is_long(kind):
		var hole := free_hole(kind)
		return [] if hole < 0 else ["rack",[hole,0]]
	for at in ["low","top"]:
		var limit := stack_limit(kind,at)
		for entry in cargo:
			if entry.at==at and entry.kind==kind and entry.uids.size() < limit:return [at,entry.cell]
	for at in ["low","top"]:
		var lies := attitude(kind,at)
		if lies.is_empty():continue
		for x in CELLS.x-lies.cells.x+1:
			for z in CELLS.y-lies.cells.y+1:
				if _open(at,Vector2i(x,z),lies.cells):return [at,[x,z]]
	return []

## The middle of the `index`th piece of an entry.
func _middle(entry: Dictionary, index: int) -> Vector3:
	var lies := attitude(entry.kind,entry.at)
	var size: Vector3 = lies.size
	if entry.at=="rack":return Vector3(0,RACK_LOW+entry.cell[0]*HOLE+size.y/2,RACK_Z+size.z/2)
	# A part up to FIT wider than its cells keeps off the frame at the deck's edge.
	var deck := Vector2(CELLS)*CELL
	var spare := ((deck-Vector2(size.x,size.z))/2).max(Vector2.ZERO)
	var middle := (Vector2(entry.cell[0],entry.cell[1])*CELL+Vector2(lies.cells)*CELL/2-deck/2).clamp(-spare,spare)
	return Vector3(middle.x,DECKS[entry.at].y+size.y*(index+.5),DECK_Z+middle.y)

func _pose(entry: Dictionary, index: int, uid: String) -> Transform3D:
	var basis: Basis = attitude(entry.kind,entry.at).basis
	return Transform3D(basis,_middle(entry,index)-basis*_drawn(uid).box.get_center())

func _box_of(entry: Dictionary) -> AABB:
	var lies := attitude(entry.kind,entry.at)
	var box := AABB(_middle(entry,0)-lies.size/2,lies.size)
	box.size.y *= entry.uids.size()
	return box

func kinds() -> Dictionary:
	var result := {}
	for entry in cargo:result[entry.kind] = int(result.get(entry.kind,0))+entry.uids.size()
	return result

func pieces() -> int:return cargo.reduce(func(total,entry):return total+entry.uids.size(),0)

## Keeps the load to what the model says is on the trolley, then draws it.
func _reconcile() -> void:
	_dirty = false
	var here: Array = game.model.uids_at("trolley")
	var kept := {}
	var changed := false
	# Back on its shelf or on here, a part's old place is forgotten.
	for uid in taken.keys():
		if game.model.items[uid].location in ["bin","trolley"]:taken.erase(uid)
	for entry in cargo:
		var stay: Array = entry.uids.filter(func(uid):return uid in here and not kept.has(uid) and game.model.items[uid].kind==entry.kind)
		if stay.size() != entry.uids.size():entry.uids = stay;changed = true
		for uid in stay:kept[uid] = true
	if changed:cargo = cargo.filter(func(entry):return not entry.uids.is_empty())
	for uid in here:
		if kept.has(uid):continue
		changed = true
		var room := room_for(game.model.items[uid].kind)
		if room.is_empty():game.model.set_item_location(uid,"bin")
		else:_add(uid,room[0],room[1])
	if changed and game.storage != null:game.storage.refresh()
	if changed or holders.size() != kept.size():_sync()

func _add(uid: String, at: String, cell: Array) -> void:
	var entry := _entry_at(at,cell)
	if entry.is_empty():cargo.append({"at":at,"cell":[int(cell[0]),int(cell[1])],"kind":game.model.items[uid].kind,"uids":[uid]})
	else:entry.uids.append(uid)

func _sync() -> void:
	revision += 1
	var wanted := {}
	for entry in cargo:
		for i in entry.uids.size():wanted[entry.uids[i]] = _pose(entry,i,entry.uids[i])
	for uid in holders.keys():
		if not wanted.has(uid):holders[uid].free();holders.erase(uid)
	for uid in wanted:
		if not holders.has(uid):
			var holder := Node3D.new();body.add_child(holder);holder.add_child(game._mesh(uid));holders[uid] = holder
		if not _slides.has(uid):holders[uid].transform = wanted[uid]
	_solidify()

func _load_box(at: String, more: Variant = null) -> Variant:
	var box: Variant = more
	for entry in cargo:
		if entry.at==at:box = _box_of(entry) if box == null else box.merge(_box_of(entry))
	return box

func _solidify() -> void:
	var long: Array = cargo.filter(func(entry):return entry.at=="rack")
	for i in _arms.size():
		_arms[i].position.y = RACK_LOW+(long[i].cell[0]*HOLE if i < long.size() else i*.24)
		_arms[i].visible = i < long.size() or not long.any(func(entry):return _in_way(_arms[i].position.y,entry))
	for at in ["top","rack"]:
		var box: Variant = _load_box(at)
		_solids[at].disabled = box == null
		if box != null:_box_solid(at,box)

## Whether an idle pair of arms at this height would stand in a rack part or its arms.
func _in_way(height: float, entry: Dictionary) -> bool:
	var part := _box_of(entry)
	return height > part.position.y-ARM_PIN and height < maxf(part.end.y+ARM_THICK,part.position.y+ARM_PIN)

func _box_solid(id: String, box: AABB) -> void:
	_solids[id].shape.size = box.size;_solids[id].position = box.get_center()

# ------------------------------------------------------------- aim and actions

func _near() -> bool:
	return game.camera.global_position.distance_to(global_position+Vector3.UP*.8) < NEAR

func controls() -> Array[Dictionary]:
	_spot = {}
	if grip != 0 or not _near():return []
	var result: Array[Dictionary] = []
	var bar := _bar_entry()
	var aim := _aim_entry()
	var shelf := _shelf_entry()
	if not shelf.is_empty():result.append(shelf)
	if not bar.is_empty():
		var eye: Vector3 = game.camera.global_position
		var on_bar: bool = game.targeting.aim_score(bar.point,.06) != INF
		if on_bar and not aim.is_empty() and eye.distance_to(bar.point) < eye.distance_to(aim.point):aim = {}
		result.append(bar)
	if aim.is_empty():_spot = {}
	else:result.append(aim)
	return result

## The bar of the end the player stands behind, where the view passes nearest.
func _bar_entry() -> Dictionary:
	var stood := to_local(game.player.global_position)
	if absf(stood.x) < HALF.x+.05 or absf(stood.z-DECK_Z) > 1.2:return {}
	return _bar(1 if stood.x > 0 else -1)

func _bar(end: int) -> Dictionary:
	var a := to_global(Vector3(end*(HALF.x-.025),BAR_Y,DECK_Z-.25))
	var b := to_global(Vector3(end*(HALF.x-.025),BAR_Y,DECK_Z+.25))
	var eye: Vector3 = game.camera.global_position
	var near := Geometry3D.get_closest_points_between_segments(a,b,eye,eye-game.camera.global_basis.z*NEAR)[0] if grip==0 else (a+b)/2
	var extra := {"point":near,"verb":"Push","allowed":[body],"allow_body_hit":true,"kit":self,"kit_id":str(end),"stands":true}
	if grip != 0:extra.held_key = "W A S D"
	return control_entry(bars[end],"push:"+str(end),"Parts trolley",.16,extra)

## The aim and prompt while the bar is in hand (targeting.gd).
func entry_for(id: String) -> Dictionary:return _bar(int(id))

func _aim_entry() -> Dictionary:
	var to_cart := global_transform.affine_inverse()
	var eye: Vector3 = to_cart*game.camera.global_position
	var way: Vector3 = (to_cart.basis*-game.camera.global_basis.z).normalized()
	var held: String = game.model.held_item()
	var build: String = game.held_build()
	var least := INF
	var met := {}
	var at_point := Vector3.ZERO
	for entry in cargo:
		var point: Variant = _box_of(entry).intersects_ray(eye,way)
		if point != null and eye.distance_squared_to(point) < least:least = eye.distance_squared_to(point);at_point = point;met = entry
	if held.is_empty() and build.is_empty() and met.is_empty():return {}
	var deck: String = met.get("at","")
	for id in DECKS:
		var slab := AABB(Vector3(-HALF.x,DECKS[id].y-.04,DECK_Z-.31),Vector3(HALF.x*2,.04,.62))
		var point: Variant = slab.intersects_ray(eye,way)
		if point != null and eye.distance_squared_to(point) < least:least = eye.distance_squared_to(point);at_point = point;met = {};deck = id
	if sqrt(least) > game.REACH+.25 and least != INF:return {}
	if held.is_empty() and build.is_empty():
		if met.is_empty():return {}
		var uid: String = met.uids.back()
		if heavy(met.kind):return _heavy_entry(met.kind,uid,to_global(at_point))
		return control_entry(holders[uid],"take:"+uid,game.components.title(met.kind),.3,{"point":to_global(at_point),"input":"pickup","allowed":[body],"allow_body_hit":true})
	var kind: String = game.model.items[held].kind if not held.is_empty() else ""
	if deck.is_empty():
		var rack: Variant = AABB(Vector3(-HALF.x,.15,RACK_Z-.05),Vector3(HALF.x*2,.8,.25)).intersects_ray(eye,way)
		if rack == null or eye.distance_to(rack) > game.REACH+.25:return {}
		at_point = rack;deck = "rack"
	var entry := {"point":to_global(at_point),"input":"place","allowed":[body],"allow_body_hit":true}
	if held.is_empty():return control_entry(self,"store:build",Names.assembly(game.model,build),.3,entry)
	_spot = _place(kind,deck,at_point)
	return control_entry(self,"store:%s:%d:%d"%[_spot.at,_spot.cell[0],_spot.cell[1]],"Parts trolley",.3,entry)

## Where a kind would go for a view that meets `deck` at `point`: {"at", "cell", "lies"}.
func _place(kind: String, deck: String, point: Vector3) -> Dictionary:
	if is_long(kind) or (deck=="rack" and room_for(kind).is_empty()):return {"at":"rack","cell":[free_hole(kind),0]}
	if deck=="rack":deck = "top"
	var lies := attitude(kind,deck)
	if lies.is_empty():return {"at":deck,"cell":[-1,-1]}
	var cell := Vector2i(roundi((point.x+CELLS.x*CELL/2)/CELL-lies.cells.x/2.0),roundi((point.z-DECK_Z+CELLS.y*CELL/2)/CELL-lies.cells.y/2.0))
	cell = cell.clamp(Vector2i.ZERO,CELLS-lies.cells)
	var pointed := Vector2i(floori((point.x+CELLS.x*CELL/2)/CELL),floori((point.z-DECK_Z+CELLS.y*CELL/2)/CELL))
	var key := "%s/%s/%s/%s/%d"%[kind,deck,cell,pointed,revision]
	if key==_spot_key and not _errors.get("spot",{}).is_empty():return _errors.spot
	_spot_key = key
	# On its own kind's pile where that is pointed at; else the nearest free place, or on
	# a full deck any pile of it with room.
	var limit := stack_limit(kind,deck)
	var result := {"at":deck,"cell":[cell.x,cell.y]}
	var piles := cargo.filter(func(entry):return entry.at==deck and entry.kind==kind and entry.uids.size() < limit)
	var under := piles.filter(func(entry):return Rect2i(Vector2i(entry.cell[0],entry.cell[1]),lies.cells).has_point(pointed))
	if not under.is_empty():result.cell = under[0].cell
	elif not _open(deck,cell,lies.cells):
		var near: Variant = _nearest_open(deck,cell,lies.cells)
		if near != null:result.cell = [near.x,near.y]
		elif not piles.is_empty():result.cell = piles[0].cell
	_errors.spot = result
	return result

func action_error(action: String) -> String:
	if game.paused:return "Resume the workshop first."
	match action.get_slice(":",0):
		"push":
			if grip == 0 and game.model.hands_occupied():return game.model.set_down_first()
			var hoist: Node = game.equipment.get_equipment("floor_hoist")
			return hoist.holds_cart() if hoist != null else ""
		"take":return "" if not game.model.hands_occupied() else game.model.set_down_first()
		"store":return _store_error(action)
		"load","back","fit":return _slide_error(action)
	return "Unknown parts trolley control."

func _store_error(action: String) -> String:
	if action=="store:build":return "Carry the %s by hand."%Names.inline(Names.assembly(game.model,game.held_build()))
	var uid: String = game.model.held_item()
	if uid.is_empty():return "Pick up a part first."
	var frame := Engine.get_physics_frames()
	var key := "%s/%s/%d/%s"%[uid,action,revision,global_position]
	if _errors_at==frame and _errors.get("key","")==key:return _errors.error
	_errors_at = frame;_errors.key = key
	_errors.error = _why_not(uid,action.get_slice(":",1),[int(action.get_slice(":",2)),int(action.get_slice(":",3))])
	return _errors.error

func _why_not(uid: String, at: String, cell: Array) -> String:
	var kind: String = game.model.items[uid].kind
	var name: String = Names.inline(Names.part(game.model,kind))
	var lies := attitude(kind,at)
	var there: bool = not lies.is_empty() and cell[0] >= 0
	if there and at != "rack":
		var pile := _entry_at(at,cell)
		there = not pile.is_empty() and pile.kind==kind and pile.uids.size() < stack_limit(kind,at) or _open(at,Vector2i(cell[0],cell[1]),lies.cells)
	if not there:
		if ["top","low","rack"].all(func(place):return attitude(kind,place).is_empty()):return "Carry the %s by hand."%name
		var room := room_for(kind)
		if room.is_empty():return "Take a %spart off the parts trolley first."%("long " if is_long(kind) else "")
		return "Put the %s on the %s."%[name,{"top":"top deck","low":"lower deck","rack":"side rack"}[room[0]]]
	if at=="low":return ""
	# What it adds to the solid load must not land in a shelf, a machine or a player.
	var grown: AABB = _load_box(at,_box_of({"at":at,"cell":cell,"kind":kind,"uids":[uid]}))
	var ignored: Array[RID] = [body.get_rid()]
	if is_instance_valid(game.components.held_body):ignored.append(game.components.held_body.get_rid())
	var hit := _overlap(_shrunk(grown,.01),global_transform,PhysicsLayers.ALL,ignored)
	if hit==null:return ""
	if hit==game.player:return "Step back from the parts trolley."
	var against: String = Names.obstacle(game.model,hit)
	return "Pull the parts trolley clear of the %s first."%(Names.inline(against) if not against.is_empty() else "shelf")

func request(action: String) -> String:
	var error := action_error(action)
	if not error.is_empty():return error
	var what := action.get_slice(":",0)
	if what=="store":
		var uid: String = game.model.held_item()
		var held: Node3D = game.components.held_body
		error = game.model.load_trolley(uid)
		if not error.is_empty():return error
		_add(uid,action.get_slice(":",1),[int(action.get_slice(":",2)),int(action.get_slice(":",3))])
		game.components.held_body = null
		if is_instance_valid(held):held.queue_free()
		_reconcile();_say("thud",-14)
	elif what=="take":
		var uid := action.trim_prefix("take:")
		if not holders.has(uid):return "Look for the part on its shelf."
		var from: Transform3D = holders[uid].global_transform
		var lay: Dictionary = cargo.filter(func(entry):return uid in entry.uids)[0]
		error = game.model.unload_trolley(uid)
		if not error.is_empty():return error
		taken[uid] = {"at":lay.at,"cell":lay.cell,"stood":[global_position.x,global_position.z]}
		_reconcile();game.components.hold_at(uid,from)
	elif what=="load":
		var kind := action.trim_prefix("load:")
		var uid: String = game.model.find_item(kind,"bin")
		var from: Transform3D = _on_shelf(kind).global_transform
		var room := room_for(kind)
		game.model.slide_part(uid,"bin","trolley")
		_add(uid,room[0],room[1]);_send(uid,from,.03);_reconcile()
	elif what=="back":
		error = game.model.slide_part(action.trim_prefix("back:"),"trolley","bin")
		_reconcile();_say("thud",-14)
	elif what=="fit":error = slide_in(action.get_slice(":",1),action.get_slice(":",2),heavy_piece(game.model.slot_definition(action.get_slice(":",1),action.get_slice(":",2)).accepts))
	game.hud.refresh()
	if not error.is_empty():return error
	return ""

# ---------------------------------------------------------------- heavy parts

## Whether the trolley is the machine for a kind.
func heavy(kind: String) -> bool:
	return game.model.support_definitions.get(SUPPORT,{}).get("parts",[]).has(kind)

## The heavy piece of a kind that lies on top of its pile here, or "".
func heavy_piece(kind: String) -> String:
	for entry in cargo:
		if entry.kind==kind and heavy(kind):return entry.uids.back()
	return ""

func piece_for(owner: String, sid: String) -> String:return heavy_piece(game.model.slot_definition(owner,sid).accepts)

func fetch_error(owner: String, sid: String) -> String:
	return "Load the %s on the parts trolley."%Names.inline(Names.part(game.model,game.model.slot_definition(owner,sid).accepts))

func _on_shelf(kind: String) -> Node3D:
	var bin: Variant = game.bins.get(kind)
	if not is_instance_valid(bin) or not (bin as Node3D).is_visible_in_tree() or int(game.storage.stock_counts.get(kind,0)) <= 0:return null
	return (bin as Node3D).get_node_or_null("ShelfPart")

## Metres over the floor from the deck's edge to a box in the hall.
func _off(box: AABB) -> float:
	var near := to_local(global_position.clamp(box.position,box.end))-Vector3(0,0,DECK_Z)
	return Vector2(maxf(0,absf(near.x)-HALF.x),maxf(0,absf(near.z)-CELLS.y*CELL/2)).length()

func _off_shelf(kind: String) -> float:
	var shown := _on_shelf(kind)
	return INF if shown == null else _off(shown.global_transform*(_drawn(game.type_sources[kind]).box as AABB))

## Why a heavy part can't slide into a connection from where the trolley stands, or "".
func away_error(owner: String, sid: String) -> String:
	var kind: String = game.model.slot_definition(owner,sid).accepts
	var box: AABB = game.components.slot_pose(owner,sid)*(_drawn(game.type_sources[kind]).box as AABB)
	return "" if _off(box) <= BESIDE else _roll_up(owner)

## For the glow at a connection: green waits for the aim here (targeting.gd's own ghost).
func lets_in(_owner: String, _sid: String) -> bool:return false

func _roll_up(owner: String) -> String:return "Roll the parts trolley up to the %s."%Names.inline(Names.assembly(game.model,owner))

## The heavy part on its shelf the player aims at.
func _shelf_entry() -> Dictionary:
	var found := {}
	var best := INF
	for kind in game.model.support_definitions.get(SUPPORT,{}).get("parts",[]):
		var shown := _on_shelf(kind)
		if shown == null:continue
		var bin: Node3D = game.bins[kind]
		var point: Vector3 = game.targeting._bin_point(bin)
		if game.camera.global_position.distance_to(point) > game.REACH+.5 or bin.global_basis.z.dot(game.camera.global_position-bin.global_position) <= 0:continue
		var off: float = game.targeting.aim_score(point,.35)
		if off < best:
			best = off
			found = control_entry(shown,"load:"+kind,game.components.title(kind),.35,{"point":point,"allowed":[bin,body],"allow_body_hit":true,"on_stock":kind,"outline":true,"verb":"Slide on"})
	return found

## The heavy part on the deck the player aims at: into its place beside the work, back beside its shelf.
func _heavy_entry(kind: String, uid: String, point: Vector3) -> Dictionary:
	var extra := {"point":point,"allowed":[body],"allow_body_hit":true,"outline":true}
	for place in _places(kind):
		if away_error(place[0],place[1]).is_empty():return control_entry(holders[uid],"fit:%s:%s"%place,game.components.title(kind),.3,extra.merged({"verb":"Slide in"}))
	if game.bins.has(kind) and _off_home(kind) <= BESIDE:return control_entry(holders[uid],"back:"+uid,game.components.title(kind),.3,extra.merged({"verb":"Put back"}))
	return {}

func _off_home(kind: String) -> float:
	var bin: Node3D = game.bins[kind]
	return _off(AABB(bin.global_position,Vector3.ZERO))

## The connections that could take a heavy kind now, wherever the trolley stands: [owner, slot].
func _places(kind: String) -> Array:
	var result: Array = []
	var gated: Array = []
	var uid := heavy_piece(kind)
	for owner in game.model.assemblies:
		if not game.interactable_assembly(owner):continue
		var slots: Dictionary = game.model.assemblies[owner].slots
		for sid in slots:
			if not str(slots[sid]).is_empty() or game.components.mover(owner,sid) != self or game.model.slot_definition(owner,sid).accepts != kind:continue
			if not game.components.placement_error(owner,sid,uid).is_empty():continue
			if game.equipment.slot_state_error(owner,sid).is_empty():result.append([owner,sid])
			else:gated.append([owner,sid])
	# Prefer an open connection. A blocked one still needs its refusal on the
	# aimed part when there is nowhere nearby the load can go.
	return result+gated

func _slide_error(action: String) -> String:
	if game.model.hands_occupied():return game.model.set_down_first()
	if not _slides.is_empty():return "Wait for the %s to lie still."%Names.inline(Names.part(game.model,game.model.items[_slides.keys()[0]].kind))
	match action.get_slice(":",0):
		"load":
			var kind := action.trim_prefix("load:")
			if _on_shelf(kind) == null:return "Look for the part on its shelf."
			var room := room_for(kind)
			if room.is_empty():return "Clear the parts trolley's top deck first."
			if _off_shelf(kind) > BESIDE:return game.model._machine_move("Lift",kind)
			return _why_not(game.model.find_item(kind,"bin"),room[0],room[1])
		"fit":
			var owner := action.get_slice(":",1);var sid := action.get_slice(":",2)
			var error: String = game.equipment_access_error(owner)
			# Called both to display the prompt and again by request() on E.
			if error.is_empty():error = game.equipment.slot_state_error(owner,sid)
			if error.is_empty():error = away_error(owner,sid)
			return error if not error.is_empty() else game.components.placement_error(owner,sid,heavy_piece(game.model.slot_definition(owner,sid).accepts))
	return ""

## A heavy part goes off the deck into its place; the model has it there at once.
func slide_in(owner: String, sid: String, uid: String) -> String:
	if not _slides.is_empty():return _slide_error("back:")
	if not holders.has(uid):return "Load the part on the parts trolley."
	var from: Transform3D = holders[uid].global_transform
	var result: Dictionary = game.model.install_supported(owner,sid,uid,SUPPORT)
	if not result.ok:return result.error
	_reconcile();game.components.sync(owner)
	var fitted: MeshInstance3D = _fitted(owner,uid)
	if fitted != null:
		var shown: MeshInstance3D = game._mesh(uid);add_child(shown);shown.top_level = true
		fitted.visible = false;_regroup(owner)
		_send(uid,from,.18);_slides[uid].merge({"owner":owner,"sid":sid,"shown":shown,"fitted":fitted})
		_draw_slides(0.0)
	return ""

func _fitted(owner: String, uid: String) -> MeshInstance3D:
	for piece in game.assembly_node(owner).get_children():
		if piece.get_meta("component_uid","")==uid:return piece
	return null

func _regroup(owner: String) -> void:
	var node: Node3D = game.assembly_node(owner)
	if node.has_meta("assembly_render_group"):node.get_meta("assembly_render_group").refresh()

## Z takes a heavy part off the work again, back onto the deck.
func undo(owner: String) -> Dictionary:
	if not game.model.assemblies.has(owner) or game.model.assemblies[owner].history.is_empty():return {"handled":false,"error":""}
	var step: Dictionary = game.model.assemblies[owner].history.back()
	if game.components.mover(owner,step.slot) != self:return {"handled":false,"error":""}
	var kind: String = game.model.items[step.uid].kind
	var error: String = game.equipment_access_error(owner)
	if error.is_empty() and game.model.slot_definition(owner,step.slot).get("fitting_only",false):
		error = game.equipment.slot_state_error(owner,step.slot)
	if error.is_empty() and not _slides.is_empty():error = _slide_error("back:")
	if error.is_empty():error = away_error(owner,step.slot)
	if error.is_empty() and room_for(kind).is_empty():error = "Clear the parts trolley's top deck first."
	if not error.is_empty():return {"handled":true,"error":error}
	var from: Transform3D = game.components.slot_pose(owner,step.slot)
	var room := room_for(kind)
	var result: Dictionary = game.model.undo_supported(owner,SUPPORT)
	if not result.ok:return {"handled":true,"error":result.error}
	_add(step.uid,room[0],room[1]);_send(step.uid,from,.18);_reconcile()
	game.components.sync(owner);game.hud.refresh()
	return {"handled":true,"error":""}

func _send(uid: String, from: Transform3D, rise: float) -> void:
	_slides[uid] = {"from":from,"rise":rise,"t":0.0}
	_say("scrape",-16)

## Each on its way: a little up, across, and down.
func _draw_slides(delta: float) -> void:
	for uid in _slides.keys():
		var slide: Dictionary = _slides[uid]
		var node: Node3D = slide.shown if slide.has("shown") else holders.get(uid)
		if not is_instance_valid(node) or (slide.has("shown") and not is_instance_valid(slide.fitted)):
			if slide.has("shown") and is_instance_valid(slide.shown):slide.shown.queue_free()
			_slides.erase(uid);continue
		slide.t = minf(1.0,slide.t+delta/SLIDE)
		var to: Transform3D = _resting(uid) if not slide.has("shown") else game.components.slot_pose(slide.owner,slide.sid)
		var from: Transform3D = slide.from
		# Alike either way up: it needn't roll over for it.
		if from.basis.y.dot(to.basis.y) < -.5:from.basis = from.basis*Basis(Vector3.BACK,PI)
		var across := smoothstep(.18,.82,float(slide.t))
		var way := Transform3D(Basis(from.basis.get_rotation_quaternion().slerp(to.basis.get_rotation_quaternion(),across)),from.origin.lerp(to.origin,across))
		var high: float = maxf(from.origin.y,to.origin.y)+slide.rise
		way.origin.y = lerpf(lerpf(from.origin.y,high,smoothstep(0.0,.22,float(slide.t))),to.origin.y,smoothstep(.78,1.0,float(slide.t)))
		node.global_transform = way*(_drawn(uid).transform as Transform3D) if slide.has("shown") else way
		if slide.t < 1.0:continue
		_slides.erase(uid);_say("thud",-10)
		if slide.has("shown"):slide.shown.queue_free();slide.fitted.visible = true;_regroup(slide.owner)
		else:node.global_transform = to

func _resting(uid: String) -> Transform3D:
	for entry in cargo:
		if uid in entry.uids:return global_transform*_pose(entry,entry.uids.find(uid),uid)
	return holders[uid].global_transform

## Where the manual sends the player for what these open connections take: the part on its
## shelf, and the trolley until it stands beside it.
func heavy_sources(owner: String, sids: Array) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	var beside := false
	var wanted := {}
	for sid in sids:
		var takes: String = game.model.slot_definition(owner,sid).accepts
		wanted[takes] = int(wanted.get(takes,0))+1
	for kind in wanted:
		var here := int(kinds().get(kind,0))
		if here >= wanted[kind] or (here > 0 and (not _loading() or room_for(kind).is_empty())):continue
		var shown := _on_shelf(kind)
		if shown == null:continue
		result.append({"bin":kind,"node":shown,"point":shown.global_transform*(_drawn(game.type_sources[kind]).box as AABB).get_center()})
		beside = beside or _off_shelf(kind) <= BESIDE
	if not result.is_empty() and grip==0 and not beside:
		var bar := _near_bar()
		result.append({"push":true,"node":bar.node,"point":bar.point})
	return result

func _near_bar() -> Dictionary:
	var eye: Vector3 = game.camera.global_position
	return _bar(1 if eye.distance_to(bars[1].global_position) < eye.distance_to(bars[-1].global_position) else -1)

## An undone part goes back where it lay on the trolley: false, for its shelf, where that
## place is no longer free or the trolley has been pushed away since.
func take_back(uid: String) -> bool:
	var lay: Dictionary = taken.get(uid,{})
	if lay.is_empty() or Vector2(global_position.x-lay.stood[0],global_position.z-lay.stood[1]).length() > STILL_THERE:return false
	if lay.at=="rack" and not _hole_open(game.model.items[uid].kind,lay.cell[0]) or not _why_not(uid,lay.at,lay.cell).is_empty():return false
	game.model.set_item_location(uid,"trolley")
	_add(uid,lay.at,lay.cell)
	game.model.changed.emit()
	_reconcile();_say("thud",-14)
	return true

## The ghost of the part in hand where a click would set it down.
func _process(delta: float) -> void:
	_ghost.visible = false
	if not _slides.is_empty() and not game.paused:_draw_slides(delta)
	if _spot.is_empty() or game.paused or game.target.get("controller")!=self or not str(game.target.action).begins_with("store:"):return
	var uid: String = game.model.held_item()
	if uid.is_empty() or _spot.cell[0] < 0:return
	var kind: String = game.model.items[uid].kind
	if attitude(kind,_spot.at).is_empty():return
	if _fits_colour == null:
		_fits_colour = game.ghost_material.duplicate();_fits_colour.albedo_color = game.SNAP_READY_COLOR;_fits_colour.no_depth_test = false
		_full_colour = _fits_colour.duplicate();_full_colour.albedo_color = game.SNAP_DISTANT_COLOR
	var pile := _entry_at(_spot.at,_spot.cell)
	_ghost.mesh = _drawn(uid).mesh
	_ghost.transform = _pose({"at":_spot.at,"cell":_spot.cell,"kind":kind},pile.uids.size() if pile.get("kind","")==kind else 0,uid)*_drawn(uid).transform
	_ghost.material_override = _fits_colour if game.hud.target_panel.visible and action_error(game.target.action).is_empty() and game.camera.global_position.distance_to(game.target.point) <= game.REACH else _full_colour
	_ghost.visible = true

# --------------------------------------------------------------------- pushing

func _hold(held: bool, _delta: float, end: int) -> void:
	if held and grip==0:
		grip = end;_airborne = 0.0
		game.player.add_collision_exception_with(body);_say("clack",-16)
	elif not held and grip != 0:_let_go()

func _let_go() -> void:
	grip = 0
	game.player.remove_collision_exception_with(body)

func physics(delta: float) -> void:
	if _dirty:_reconcile()
	if _settle:
		# A saved place that something else now fills: back to its own.
		_settle = false
		if _depth(global_transform,_ignored()) > .05:_stand(Transform3D(Basis.IDENTITY,HOME))
	if game.paused:return
	if grip != 0:
		_airborne = 0.0 if game.player.is_on_floor() else _airborne+delta
		if _airborne > .25:game.desktop_input.release_control()
	var forward := -float(grip) if grip != 0 else 0.0
	var ahead := 0.0
	var turn := 0.0
	if grip != 0:
		var keys: Object = game.player_controller
		ahead = float(keys.movement_pressed(KEY_W))-float(keys.movement_pressed(KEY_S))
		turn = float(keys.movement_pressed(KEY_A))-float(keys.movement_pressed(KEY_D))
		var top := RUN if keys.movement_pressed(KEY_SHIFT) else WALK
		var full := HEAVIEST if cargo.any(func(entry):return heavy(entry.kind)) else minf(PICK_UP+PER_PIECE*pieces(),HEAVIEST)
		# `speed` is along the cart's own +x, whichever end pushes.
		speed = move_toward(speed,forward*ahead*top,delta*maxf(top,absf(speed))/full)
		spin = move_toward(spin,turn*TURN,delta*TURN/(full*.6))
	else:
		speed = move_toward(speed,0.0,delta*maxf(WALK,absf(speed))/ROLL_ON)
		spin = move_toward(spin,0.0,delta*TURN/ROLL_ON)
	if not (is_zero_approx(speed) and is_zero_approx(spin)):_roll(delta)
	if grip != 0:_step_in(delta)

## One tick of rolling: the whole move, then without the turn, then gliding along what
## it brushes, then the turn alone, then what is left of the gap. Nothing is ever pushed.
func _roll(delta: float) -> void:
	var from := global_transform
	var ignored := _ignored()
	var stuck := _depth(from,ignored)
	var go := speed*delta
	if _try(from,go,0.0,spin*delta,ignored,stuck):return
	if not is_zero_approx(spin) and not is_zero_approx(speed) and _try(from,go,0.0,0.0,ignored,stuck):spin = 0.0;return
	if not is_zero_approx(speed):
		var off := _pushed_off(from.translated_local(Vector3(go,0,0)),ignored)
		if off != Vector2.ZERO and -off.x*signf(go) < STEEP:
			for way in [[1.0,1.0],[1.0,0.0],[0.0,1.0]]:
				if _try(from,go*GLIDE_PACE,absf(go)*GLIDE*signf(off.y)*way[0],GLIDE_TURN*delta*_turned_off*way[1],ignored,stuck):return
		for side in [-1.0,1.0]:
			if grip != 0 and _depth(from.translated_local(Vector3(signf(go)*CAUGHT*1.5,0,side*CAUGHT)),ignored)==0.0 and _try(from,0.0,side*ASIDE*delta,0.0,ignored,stuck):speed = move_toward(speed,0.0,absf(speed)*.2);return
	if not is_zero_approx(spin) and _try(from,0.0,0.0,spin*delta,ignored,stuck):_bump();return
	if not is_zero_approx(speed) and _try(from,go*.3,0.0,0.0,ignored,stuck):spin = 0.0;_bump();return
	_bump();spin = 0.0

## Which way what it would meet at `pose` stands off it, in its own frame (along, aside),
## and in `_turned_off` which way that turns it.
func _pushed_off(pose: Transform3D, ignored: Array[RID]) -> Vector2:
	var way := Vector3.ZERO
	var torque := 0.0
	for box in _hulls():
		var pairs := get_world_3d().direct_space_state.collide_shape(_query(box,pose,PhysicsLayers.ALL,ignored),16)
		for i in range(0,pairs.size(),2):
			var push: Vector3 = (pairs[i+1]-pairs[i])*Vector3(1,0,1)
			way += push;torque += (pairs[i]-pose.origin).cross(push).y
	_turned_off = signf(torque)
	var flat := pose.basis.inverse()*way
	return Vector2(flat.x,flat.z).normalized()

## Rolls it `along` and `aside` in its own frame and turns it, where that is clear.
func _try(from: Transform3D, along: float, aside: float, yaw: float, ignored: Array[RID], stuck: float) -> bool:
	var basis := (Basis(Vector3.UP,yaw)*from.basis).orthonormalized()
	var to := Transform3D(basis,from.origin+basis.x*along+basis.z*aside)
	if not _clear(from,to,ignored,stuck):return false
	_move(from,to,yaw)
	_rolled += absf(along)
	if _rolled > .6:_rolled = 0.0;_say("tick",-24)
	return true

func _bump() -> void:
	if absf(speed) > .8:_say("clunk",-14)
	speed = 0.0

func _ignored() -> Array[RID]:
	var ignored: Array[RID] = [body.get_rid()]
	if grip != 0:ignored.append(game.player.get_rid())
	return ignored

func _clear(from: Transform3D, to: Transform3D, ignored: Array[RID], stuck: float) -> bool:
	var deep := _depth(to,ignored)
	# Something closed in on it: any move that eases it out is allowed.
	if deep > 0.0 and (stuck <= 0.0 or deep >= stuck):return false
	for x in [-HALF.x+.03,HALF.x-.03]:
		for z in [-HALF.y+.03,HALF.y-.03]:
			if not _floored(to*Vector3(x,0,z),0.0):return false
	if grip==0:return true
	var feet: Vector3 = game.player.global_position
	_feet = _slide(to*(from.affine_inverse()*feet)-feet)
	# Never closer to the bar or further off the place than that, but a pusher who
	# already is may always go the better way.
	var was := _strain(from,feet)
	var now := _strain(to,_feet)
	if (now.x > 0.0 and now.x > was.x+.0005) or (now.y > ARM and now.y > was.y+.0005):return false
	return _floored(_feet,feet.y)

## How far inside the bar's elbow room feet are, and how far off the place behind it.
func _strain(pose: Transform3D, feet: Vector3) -> Vector2:
	var stood: Vector3 = pose.affine_inverse()*feet
	return Vector2(HALF.x+.30-stood.x*grip,Vector2(stood.x-grip*(HALF.x+STAND_OFF),stood.z-DECK_Z).length())

## Where a step takes the pusher, slid along what they brush against.
func _slide(step: Vector3) -> Vector3:
	var hit := KinematicCollision3D.new()
	var at: Transform3D = game.player.global_transform.translated(Vector3.UP*.02)
	var feet: Vector3 = game.player.global_position
	if not game.player.test_move(at,step,hit):return feet+step
	var there: Vector3 = hit.get_travel()
	var rest: Vector3 = hit.get_remainder().slide(hit.get_normal())
	there.y = 0;rest.y = 0
	if game.player.test_move(at.translated(there),rest,hit):rest = hit.get_travel()*Vector3(1,0,1)
	return feet+there+rest

## Flat floor at `level` under a point: no pit, step or ramp.
func _floored(at: Vector3, level: float) -> bool:
	var query := PhysicsRayQueryParameters3D.create(Vector3(at.x,level+.25,at.z),Vector3(at.x,level-.25,at.z),PhysicsLayers.WORLD,[body.get_rid(),game.player.get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return not hit.is_empty() and absf(hit.position.y-level) <= FLOOR_STEP

## The solid boxes the push test uses: the cart clear of the floor and of what
## lies on its deck, then its load.
func _hulls() -> Array[AABB]:
	var result: Array[AABB] = [AABB(Vector3(-HALF.x,.05,-HALF.y),Vector3(HALF.x*2,.78,HALF.y*2))]
	for at in ["top","rack"]:
		if not _solids[at].disabled:result.append(_shrunk(AABB(_solids[at].position-_solids[at].shape.size/2,_solids[at].shape.size),.005))
	return result

## A box a little smaller all round; a thin part's never turns inside out.
static func _shrunk(box: AABB, by: float) -> AABB:
	var less := (box.size*.25).min(Vector3.ONE*by)
	return AABB(box.position+less,box.size-less*2)

func _query(box: AABB, pose: Transform3D, mask: int, ignored: Array[RID]) -> PhysicsShapeQueryParameters3D:
	var query := PhysicsShapeQueryParameters3D.new()
	var shape := BoxShape3D.new();shape.size = box.size
	query.shape = shape;query.transform = pose*Transform3D(Basis.IDENTITY,box.get_center());query.collision_mask = mask;query.exclude = ignored
	return query

func _overlap(box: AABB, pose: Transform3D, mask: int, ignored: Array[RID]) -> Object:
	var hits := get_world_3d().direct_space_state.intersect_shape(_query(box,pose,mask,ignored),1)
	return null if hits.is_empty() else hits[0].collider

## How deep the cart and its load would stand in anything there; 0 when clear.
func _depth(pose: Transform3D, ignored: Array[RID]) -> float:
	var deepest := 0.0
	for box in _hulls():
		var query := _query(box,pose,PhysicsLayers.ALL,ignored)
		var space := get_world_3d().direct_space_state
		if space.intersect_shape(query,1).is_empty():continue
		var pairs := space.collide_shape(query,16)
		deepest = maxf(deepest,.0001)
		for i in range(0,pairs.size(),2):deepest = maxf(deepest,pairs[i].distance_to(pairs[i+1]))
	return deepest

func _move(from: Transform3D, to: Transform3D, yaw: float) -> void:
	_stand(to)
	_trail(from,to,yaw)
	if grip==0:return
	game.player.global_position = _feet
	game.player.rotate_y(yaw)
	_place_player()

## The bars glow while a refusal asks for the trolley (manual_control_guidance.gd).
func refusal_controls(reason: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if reason.begins_with("Roll the parts trolley") and grip==0:result.assign([_bar(1),_bar(-1)])
	return result

func _stand(at: Transform3D) -> void:
	global_transform = at
	body.force_update_transform()
	PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

func _place_player() -> void:
	PhysicsServer3D.body_set_state(game.player.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,game.player.global_transform)

## The pusher walks to the place behind the bar, if there is room.
func _step_in(delta: float) -> void:
	var feet: Vector3 = game.player.global_position
	var place := to_global(Vector3(grip*(HALF.x+STAND_OFF),0,DECK_Z));place.y = feet.y
	var step := (place-feet).limit_length(WALK*delta)
	if step.length() < .002:return
	var next := _slide(step)
	if next.distance_to(place) > feet.distance_to(place):return
	game.player.global_position = next
	_place_player()

func _say(sound: String, volume: float) -> void:
	if not _voices.has(sound):
		var player := AudioStreamPlayer3D.new();player.stream = Sounds.stream(sound);player.unit_size = 4;player.max_distance = 25
		player.position.y = .4;add_child(player);_voices[sound] = player
	_voices[sound].volume_db = volume;_voices[sound].pitch_scale = randf_range(.94,1.06);_voices[sound].play()

func set_ready_lamp(on: bool) -> void:
	for lamp in lamps:lamp.visible = on

# ------------------------------------------------------------ manual and saves

## The parts hall and the trolley's own place before it.
static func in_hall(at: Vector3) -> bool:return at.x < 12.5 and at.z < .3

func carries_kind(kind: String) -> bool:return cargo.any(func(entry):return entry.kind==kind)

func _loading() -> bool:return in_hall(global_position) and in_hall(game.player.global_position)

## Whether the manual asks the trolley for a kind, not its shelf: it carries one, and
## the player isn't still in the hall with more of them to load.
func supplies(kind: String) -> bool:return carries_kind(kind) and not (_loading() and lights.lit.has(kind))

## Where the manual sends the player for a kind the trolley supplies: nowhere while the
## white lamps lead them round the hall, else to the piece on the trolley.
func manual_sources(kind: String) -> Array[Dictionary]:
	var result: Array[Dictionary] = []
	if _loading() and lights.visible:return result
	for entry in cargo:
		if entry.kind!=kind or not holders.has(entry.uids.back()):continue
		result.append({"trolley":entry.uids.back(),"node":holders[entry.uids.back()],"point":to_global(_box_of(entry).get_center())})
	return result

func capture() -> Dictionary:
	return {"at":[global_position.x,global_position.z,global_rotation.y],"load":cargo.duplicate(true),"taken":taken.duplicate(true)}

func apply(data: Dictionary) -> void:
	if grip != 0:_let_go()
	speed = 0.0;spin = 0.0;cargo = [];taken = {}
	var at: Variant = data.get("at")
	var placed: bool = at is Array and at.size()==3 and at.all(func(value):return (value is float or value is int) and is_finite(value))
	_stand(Transform3D(Basis(Vector3.UP,float(at[2])),Vector3(at[0],0,at[1])) if placed else Transform3D(Basis.IDENTITY,HOME))
	var saved: Variant = data.get("load",[])
	for entry in saved if saved is Array else []:
		if not entry is Dictionary or not entry.get("uids") is Array or not entry.get("cell") is Array or entry.cell.size()!=2 or not entry.get("at","") in ["top","low","rack"]:continue
		var kind := str(entry.get("kind",""))
		if not game.type_sources.has(kind) or attitude(kind,entry.at).is_empty():continue
		var cell := [int(entry.cell[0]),int(entry.cell[1])]
		if entry.at=="rack":
			if cell[0] < 0 or cell[0]*HOLE > RACK_TOP-RACK_LOW:continue
		elif not _open(entry.at,Vector2i(cell[0],cell[1]),attitude(kind,entry.at).cells):continue
		cargo.append({"at":entry.at,"cell":cell,"kind":kind,"uids":entry.uids.slice(0,stack_limit(kind,entry.at))})
	var known: Variant = data.get("taken",{})
	for uid in known if known is Dictionary else {}:
		var lay: Variant = known[uid]
		if not game.model.items.has(uid) or not lay is Dictionary or not lay.get("at","") in ["top","low","rack"]:continue
		if [lay.get("cell"),lay.get("stood")].all(func(pair):return pair is Array and pair.size()==2):taken[uid] = {"at":lay.at,"cell":[int(lay.cell[0]),int(lay.cell[1])],"stood":lay.stood}
	_reconcile();_sync();_settle = true
