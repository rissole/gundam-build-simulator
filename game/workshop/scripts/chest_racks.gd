extends Node3D
## The chest's largest pieces on four low racks in the assembly stores, bolted into
## one L (each drawn in its own axes and turned), and behind them the neck's trestles and shoes on the floor until they are
## carried to their place (workshop-layout.json chest_racks and chest_trestles.stock, from tools/chest_racks.py). A number is one bin (part_storage.gd)
## with every piece of it in sight: the next one to go is the bin's ShelfPart, and
## the bin goes on to the piece after it as they leave.
const Builder = preload("res://scripts/rig_builder.gd")
const Kit = preload("res://scripts/rig_kit.gd")
const Signs = preload("res://scripts/primitives.gd")
const Layout = preload("res://scripts/hangar_layout.gd")
## The skid's rails and ties: top and height.
const TOP := .18
const DEEP := .12
const BEARER := .08
const PAD := .02
const RAIL := .08
const POST := .06
## A card on the skid leans back to be read from above.
const LEAN := -35.0
## Not aisle 6's "chest": its sign lamp (pick_lights.gd) must not send anyone there for these.
const SECTION := "chest_racks"
var storage: Node
var data: Dictionary
## kind -> {bin, props, solids, packing, stock (the pieces' poses in the world, the next to go first), card}
var stocked := {}
var _build := Builder.new()
var _body: StaticBody3D
var _stowed := false

func setup(shelves: Node) -> void:
	storage = shelves;name = "ChestRacks"
	data = Layout.layout().workshop.chest_racks
	for rack in data.racks:_rack(rack,data.places.filter(func(place):return place.rack == rack.id))
	var gear: Dictionary = Layout.layout().workshop.chest_trestles.stock
	var frame := Node3D.new();frame.name = "ChestGear";frame.rotation.y = deg_to_rad(gear.turn);add_child(frame)
	for place in gear.places:_bin(frame,gear,place)

## A drawn member that is solid as it looks.
func _member(id: String, at: Vector3, size: Vector3, role: String, by: String) -> void:
	_build.box(id,at,size,role,by)
	storage._collision(_body,at,size)

func _rack(rack: Dictionary, places: Array) -> void:
	var x0: float = rack.bounds[0];var x1: float = rack.bounds[1];var z0: float = rack.bounds[2];var z1: float = rack.bounds[3]
	var frame := Node3D.new();frame.name = str(rack.id).to_pascal_case()
	frame.rotation.y = deg_to_rad(rack.turn)
	add_child(frame)
	_body = StaticBody3D.new();_body.name = frame.name+"Solid";_body.collision_layer = PhysicsLayers.WORLD
	_body.set_meta("player_name","chest rack")
	frame.add_child(_body)
	_build.begin(frame)
	var rails: Array[float] = [z0+RAIL/2,float(rack.get("rail_z",(z0+z1)/2)),z1-RAIL/2]
	for k in 3:
		_member("rail_%d"%k,Vector3((x0+x1)/2,TOP-DEEP/2,rails[k]),Vector3(x1-x0,DEEP,RAIL),"frame","tie_0")
	var bays: int = ceili((x1-x0)/1.7)
	for k in bays+1:
		var x := lerpf(x0+.06,x1-.06,float(k)/bays)
		_member("tie_%d"%k,Vector3(x,TOP-DEEP/2,(z0+z1)/2),Vector3(.08,DEEP-.008,z1-z0-.012),"frame","foot_%d_0"%k)
		for i in 3:
			_build.block("foot_%d_%d"%[k,i],Vector3(x,.034,rails[i]),Vector3(.06,.056,.05),"foundation","sole_%d_%d"%[k,i])
			_build.box("sole_%d_%d"%[k,i],Vector3(x,.006,rails[i]+[.02,0,-.02][i]),Vector3(.16,.012,.12),"foundation","floor")
		for side in [-1,1]:
			var face := z0 if side < 0 else z1
			# Joints of the long rails are plated; the other ties are bolted through.
			var plated: bool = k > 0 and k < bays and k%2 == 0
			if plated:_build.block("splice_%d_%d"%[k,side],Vector3(x,TOP-DEEP/2,face+side*.003),Vector3(.26,.08,.006),"foundation","rail_%d"%(0 if side < 0 else 2))
			for dx in ([-.09,.09] if plated else [0.0]):
				for dy in [-.025,.025]:_build.bolt(Vector3(x+dx,TOP-DEEP/2+dy,face+side*(.006 if plated else 0.0)),Vector3(0,0,side),.8)
	# Flanges fill the gap to the next rack, so all four stand as one frame.
	for join in rack.joins:
		var id := "join_%.2f"%join[1]
		_member(id,Vector3(join[0],TOP-DEEP/2,join[1]),Vector3(.02,DEEP-.02,.16),"foundation","rail_1")
		for dy in [-.028,.028]:_build.bolt(Vector3(join[0]-.01,TOP-DEEP/2+dy,join[2]),Vector3(-1,0,0),.8)
	# A tie to the wall column behind the rack, a foot plate on the column.
	for tie in rack.get("ties",[]):
		var id := "tie_wall_%.2f"%tie[0]
		_member(id,Vector3(tie[0],TOP-DEEP/2,(z1+tie[1])/2),Vector3(.08,DEEP-.02,tie[1]-z1),"frame","rail_2")
		_build.block(id+"_foot",Vector3(tie[0],TOP-DEEP/2,tie[1]-.006),Vector3(.22,DEEP,.012),"foundation",id)
		for dx in [-.08,.08]:_build.bolt(Vector3(tie[0]+dx,TOP-DEEP/2,tie[1]-.012),Vector3(0,0,-1),.8)
	var cards: Array[Dictionary] = []
	var bearers := {}
	for place in places:
		_bed(rack,place,bearers)
		cards.append({"number":place.number,"pose":_bin(frame,rack,place)})
	if places.any(func(place):return place.has("lean")):_lean_rails(places.filter(func(place):return place.has("lean")),rack.rail_z)
	if places.any(func(place):return place.bed == "deck"):_hoist_bay(rack)
	elif places.any(func(place):return place.bed == "slot"):
		var hoops := []
		for place in places:
			if place.bed=="slot":
				for at in place.stock:
					var half: float = place.get("pitch",.33)*.5
					for x in [at[0]-half,at[0]+half]:
						if not hoops.any(func(hoop):return absf(hoop-x)<.04):hoops.append(x)
		_dividers(hoops,z0,z1)
	if rack.id=="chest_rack_c1":
		# The 680 mm test ball rests across the two rubber bearers.
		for side in [-1,1]:
			_member("ball_pad_"+str(side),Vector3(24.06+.19*side,.225,4.67),Vector3(.05,.09,.5),"pad","rail_1")
	_build.finish()
	_draw_cards(frame,cards,Vector3((x0+x1)/2,0,(z0+z1)/2))

## The head's bench comes up where the brow and cheek plates stood: by then they are all on the chest.
func _stow() -> void:
	var head: Node = storage.game.equipment.get_equipment("head_hoist") if storage.game.get("equipment") != null else null
	if _stowed or head == null or head.bench == null:return
	_stowed = true
	for id in ["armour_front","armour_crossbar"]:
		var frame: Node3D = get_node(id.to_pascal_case())
		frame.hide()
		for body in frame.find_children("*","CollisionObject3D",true,false):
			body.collision_layer = 0;body.collision_mask = 0

## What a number's pieces lie or stand on.
func _bed(rack: Dictionary, place: Dictionary, bearers: Dictionary) -> void:
	var z0: float = rack.bounds[2]+.01;var z1: float = rack.bounds[3]-.01
	var id: String = str(place.kind)
	if place.get("packing",0)>0:return
	if place.bed == "slot":
		for at in place.stock:_build.box("bed_%s_%.2f"%[id,at[0]],Vector3(at[0],(TOP+at[1])/2,(z0+z1)/2),Vector3(.09,at[1]-TOP,z1-z0),"pad","rail_1")
		return
	# In a rack of two lines a bearer ends over the middle rail.
	if rack.has("rail_z"):
		if place.facing == "front":z1 = float(rack.rail_z)-.025
		else:z0 = float(rack.rail_z)+.025
		# Pieces one behind the other lie on one bearer, over the middle rail to the far side.
		if place.has("about"):z0 = rack.bounds[2]+.01;z1 = rack.bounds[3]-.01
	# What stands on a shoulder hangs so far down between its two bearers.
	var under: float = place.stock.map(func(at):return at[1]).min()+float(place.get("hangs",0.0))
	# On the low bed the rubber is on the skid itself: its bearers lie level with the rails, between them.
	# The full rail span stays low under the floor and bands behind the neck stock.
	var rise := maxf(0.0,under-PAD-TOP-BEARER) if place.bed == "bearers" else 0.0
	var deep: float = minf(BEARER if place.bed == "bearers" else BEARER-.02,under-PAD-TOP)
	if deep < .001:
		deep = DEEP-.008
		if place.facing == "front":z0 = rack.bounds[2]+RAIL;z1 = float(rack.rail_z)-RAIL/2
		else:z0 = float(rack.rail_z)+RAIL/2;z1 = rack.bounds[3]-RAIL
	var seen := {}
	for at in place.stock:
		for dx in place.bearers:
			var x: float = at[0]+dx
			if seen.has(Vector2(x,at[2])):continue
			seen[Vector2(x,at[2])] = true
			var key := "%s_%.3f_%.2f_%.2f"%[place.bed,x,z0,under-rise]
			if not bearers.has(key):
				bearers[key] = "bearer_"+key
				_member(bearers[key],Vector3(x,under-rise-PAD-deep/2,(z0+z1)/2),Vector3(.07,deep,z1-z0),"frame","rail_0" if place.bed == "bearers" else "beam_front")
			var half: float = place.size[2]/2
			var support: String = bearers[key]
			if rise > .001:
				# Raise only the length carrying this pad. Keep the collision on the drawn steel.
				var riser := "riser_%s_%.3f"%[id,x]
				_member(riser,Vector3(x,under-PAD-rise/2,at[2]),Vector3(.07,rise,half*2-.03),"frame",support)
				support = riser
			_build.block("pad_%s_%.3f_%.2f"%[id,x,at[2]],Vector3(x,under-PAD/2,at[2]),Vector3(.056,PAD,half*2-.03),"pad",support)
			# A stop before what could slide off, where the rack has the room.
			var out: float = -1.0 if place.facing == "front" else 1.0
			var edge: float = at[2]+out*half
			if rack.has("rail_z") and absf((rack.bounds[2] if out < 0 else rack.bounds[3])-edge) > .045:
				_build.box("stop_%s_%.3f_%.2f"%[id,x,at[2]],Vector3(x,under+.012,edge+out*.017),Vector3(.056,.064,.03),"moving",bearers[key])
			# What stands on edge leans on a post behind it, rubber to the piece.
			if place.has("stays"):
				var post := "stay_%s_%.3f_%.2f"%[id,x,at[2]];var back: float = at[2]-out*half
				_build.box(post,Vector3(x,under-PAD+place.stays/2,back-out*.030),Vector3(.056,place.stays,.036),"frame",bearers[key])
				_build.block(post+"_face",Vector3(x,under+place.stays*.72,back-out*.007),Vector3(.044,place.stays*.36,.010),"pad",post)

## The rail between a rack's two lines: tall pieces stand against its rubber, a finger either side of each.
func _lean_rails(places: Array, z: float) -> void:
	var out: float = -1.0 if places[0].facing == "front" else 1.0
	var levels := {}
	for place in places:levels.get_or_add(place.lean,[]).append(place)
	var posts := {}
	for level in levels:
		var edges: Array[float] = []
		for place in levels[level]:
			for at in place.stock:
				for side in [-1,1]:edges.append(at[0]+side*place.size[0]/2)
		edges.sort()
		var ends := [edges[0]-.06,edges[-1]+.06]
		for x in ends:posts[snappedf(x,.01)] = maxf(posts.get(snappedf(x,.01),0.0),level)
		for y in [level,.28+.25]:
			var id := "lean_%.2f_%.2f"%[level,y]
			_member(id,Vector3((ends[0]+ends[1])/2,y,z),Vector3(ends[1]-ends[0],.05,.044),"frame","post_%.2f"%snappedf(ends[0],.01))
			_build.block(id+"_face",Vector3((ends[0]+ends[1])/2,y,z+out*.035),Vector3(ends[1]-ends[0]-POST-.01,.04,.026),"pad",id)
		var gaps: Array[float] = [edges[0]-.026]
		for k in range(1,edges.size()-1,2):gaps.append((edges[k]+edges[k+1])/2)
		gaps.append(edges[-1]+.026)
		for k in gaps.size():_build.box("finger_%.2f_%d"%[level,k],Vector3(gaps[k],level,z+out*.10),Vector3(.022,.04,.16),"moving","lean_%.2f_%.2f"%[level,level])
	for x in posts:
		var top: float = posts[x]+.06
		_member("post_%.2f"%x,Vector3(x,(TOP+top)/2,z),Vector3(POST,top-TOP,POST),"frame","rail_1")
		_build.box("cap_%.2f"%x,Vector3(x,top+.004,z),Vector3(POST+.008,.008,POST+.008),"foundation","post_%.2f"%x)
		for side in [-1,1]:_build.gusset("gusset_%.2f_%d"%[x,side],Vector3(x+side*POST/2,TOP,z),Vector3(side,0,0),Vector3.UP,.028,.14,.010,"frame","post_%.2f"%x)

## Slots for plates on edge, and beside them the hoist's bay: a shelf high enough over the feet for its sling.
func _hoist_bay(rack: Dictionary) -> void:
	var z0: float = rack.bounds[2];var z1: float = rack.bounds[3]
	var a: float = data.hoist_bay[0]+POST/2;var b: float = data.hoist_bay[1]-POST/2
	_dividers(data.hoops,z0,z1)
	var beam := 1.27
	for z in [z0+POST/2,z1-POST/2]:
		var end := "front" if z < (z0+z1)/2 else "back"
		for x in [a,b]:
			var id := "post_%s_%d"%[end,0 if x == a else 1]
			_member(id,Vector3(x,(TOP+beam+.03)/2,z),Vector3(POST,beam+.03-TOP,POST),"frame","rail_0" if end == "front" else "rail_2")
			_build.gusset(id+"_g",Vector3(x+(POST/2 if x == a else -POST/2),beam-.03,z),Vector3(1 if x == a else -1,0,0),Vector3.DOWN,.10,.10,.010,"frame",id)
			for y in [beam-.012,beam+.012]:_build.bolt(Vector3(x,y,z+(-POST/2 if end == "front" else POST/2)),Vector3(0,0,-1 if end == "front" else 1),.8)
		_member("beam_"+end,Vector3((a+b)/2,beam,z),Vector3(b-a-POST,.06,.05),"frame","post_%s_0"%end)
	for x in [a,b]:
		var n := 0 if x == a else 1
		_member("side_%d"%n,Vector3(x,beam,(z0+z1)/2),Vector3(.05,.06,z1-z0-POST*2),"frame","post_front_%d"%n)
		_build.tube("brace_%d"%n,Vector3(x,TOP+.03,z0+POST),Vector3(x,beam-.03,z1-POST),.011,"rail","post_front_%d"%n)
	_build.tube("cross_0",Vector3(a+.03,TOP+.03,z1-.040),Vector3(b-.03,beam-.03,z1-.040),.011,"rail","post_back_0")
	_build.tube("cross_1",Vector3(b-.03,TOP+.03,z1-.018),Vector3(a+.03,beam-.03,z1-.018),.011,"rail","post_back_1")

## One bin for a number. Returns its card's pose.
func _bin(frame: Node3D, rack: Dictionary, place: Dictionary) -> Transform3D:
	var north: bool = place.facing == "front"
	var turn := Basis(Vector3.UP,PI) if north else Basis.IDENTITY
	# Taken from its rack's edge, wherever its pieces stand behind it.
	var edge: float = rack.bounds[2]+.27 if north else rack.bounds[3]-.27
	var bin: StaticBody3D = storage._new_bin(frame,place.kind,SECTION,Vector3.ZERO,false)
	bin.basis = turn
	var size := AssemblyRuntime.vec(place.size)
	var stock: Array[Vector3] = [];stock.assign(place.stock.map(func(at):return AssemblyRuntime.vec(at)))
	var record := {"bin":bin,"props":[],"solids":[],"packing":null,"stock":stock,"edge":edge,"size":size,"aside":float(place.get("aside",0.0)),"trips":place.get("trips",[]),"lying":[]}
	var mesh: MeshInstance3D = storage.game._mesh(storage.game.type_sources[place.kind])
	var basis := turn.inverse()*Basis.from_euler(AssemblyRuntime.vec(place.turn)*PI/180.0)
	record.turns = [];record.seats = []
	var points := mesh.mesh.get_faces() if place.get("mesh_bounds",false) else PackedVector3Array()
	for k in stock.size():
		# `over`: that piece goes into the chest turned over about its own z, and lies here so.
		var lies := basis*Basis(Vector3.BACK,PI) if place.get("over",-1) == k else basis
		# `about`: that one lies half a turn round.
		if place.get("about",-1) == k:lies = basis*Basis(Vector3.UP,PI)
		var bounds: AABB = Transform3D(lies,Vector3.ZERO)*mesh.mesh.get_aabb()
		if not points.is_empty():
			bounds = AABB(lies*points[0],Vector3.ZERO)
			for vertex in points:bounds = bounds.expand(lies*vertex)
		record.turns.append(lies);record.seats.append(-Vector3(bounds.get_center().x,bounds.position.y,bounds.get_center().z))
	for k in stock.size():
		var prop: MeshInstance3D = mesh if k == 0 else mesh.duplicate()
		prop.name = "ShelfPart" if k == 0 else "Stock%d"%k
		bin.add_child(prop);record.props.append(prop)
		storage._collision(bin,Vector3.ZERO,size)
		record.solids.append(bin.get_child(-1))
	if place.get("packing",0)>0:
		var spacers := StaticBody3D.new()
		spacers.collision_layer = PhysicsLayers.WORLD
		frame.add_child(spacers)
		record.spacers = spacers
		for dx in place.bearers:
			var pad := Vector3(.056,place.packing,size.z*.68)
			var pos: Vector3 = stock.back()+Vector3(dx,-pad.y/2,0)
			storage._member(spacers,Builder.painted(Builder.plain_box(pad),"pad"),pos)
			storage._collision(spacers,pos,pad)
	var pile: bool = stock.size() > 1 and absf(stock[0].y-stock[1].y) > .001
	if pile:
		# Rubber strips keep the upper plate off the lower one for the slings.
		var strips := Node3D.new();strips.name = "Packing";bin.add_child(strips)
		var high: float = stock[0].y-stock[1].y-size.y
		for dx in place.bearers:storage._member(strips,Builder.painted(Builder.plain_box(Vector3(.056,high,size.z-.06)),"pad"),turn.inverse()*Vector3(dx,0,0)-Vector3.UP*high/2)
		record.packing = strips
	bin.set_meta("stands",size.y);bin.set_meta("deck_x",(turn.inverse()*Vector3(-record.aside,0,0)).x)
	bin.set_meta("opening",Vector2(size.x/2,size.y+.12))
	stocked[place.kind] = record
	if place.bed == "floor":
		# No rack, no card.
		record.card = Vector3(stock[0].x,.2,edge);restock(place.kind,stock.size())
		return Transform3D.IDENTITY
	# Its card: on the skid's face, or on the shelf's beam.
	var width := .16 if place.bed == "slot" else .20
	var high: bool = place.bed == "deck"
	var xs: Array = stock.map(func(at):return at.x)
	var middle: float = (xs.min()+xs.max())/2
	middle += record.aside
	var out := Vector3(0,0,-1.0 if north else 1.0)
	var face: float = rack.bounds[2] if north else rack.bounds[3]
	var clip := Transform3D(turn if high else turn*Basis(Vector3.RIGHT,deg_to_rad(LEAN)),Vector3(middle,1.27 if high else .17,face)+out*(.004 if high else .040))
	var narrow := Vector3(width/.20,width/3/.10 if width < .20 else 1.0,1)
	_build._fold(Kit.mesh("clip_200",Kit.parts("clip_200")),clip*Transform3D(Basis.from_scale(narrow),Vector3.ZERO))
	if not high:_build.block("ledge_"+str(place.kind),Vector3(middle,.13,face)+out*.014,Vector3(width*.6,.02,.034),"foundation","rail_0" if north else "rail_2")
	var card: Transform3D = clip*Transform3D(Basis.from_scale(Vector3(width,width/(3.0 if width < .20 else 2.0),1)),Kit.at("clip_200","Card").origin)
	record.card = card.origin
	restock(place.kind,stock.size())
	return card

## The crane's own loads still lying at a number's place, the next to go first.
func _lying(record: Dictionary) -> Array:
	var tasks: Dictionary = Layout.layout().crane.tasks
	return record.trips.map(func(trip):return tasks[trip]).filter(func(task):
		var model: AssemblyModel = storage.game.model
		return str(model.assemblies.get(task.load_uid,model.items.get(task.load_uid,{})).get("location","")) == "support:"+task.source_support).map(func(task):return task.load_uid)

## Their bodies, which the crane keeps.
func loads(kind: String) -> Array:
	if not stocked.has(kind) or stocked[kind].lying.is_empty():return []
	var crane: Node = storage.game.equipment.get_equipment("service_crane") if storage.game.get("equipment") != null else null
	return stocked[kind].lying.map(func(uid):return crane._stock_body(uid)) if crane != null else []

## After a change of the model: the bin goes on to the next load as the crane takes one.
func refresh() -> void:
	for kind in stocked:
		if not stocked[kind].trips.is_empty() and _lying(stocked[kind]) != stocked[kind].lying:restock(kind,storage.stock_counts.get(kind,0))
	_stow()

## `count` pieces of a kind are left: they stand where they stood, and the bin is at the next one.
func restock(kind: String, count: int) -> void:
	if not stocked.has(kind):return
	var record: Dictionary = stocked[kind]
	var stock: Array[Vector3] = record.stock
	record.lying = _lying(record)
	if record.has("spacers"):
		record.spacers.visible = count>0 or not record.lying.is_empty()
		record.spacers.collision_layer = PhysicsLayers.WORLD if record.spacers.visible else 0
	var next: int = clampi(stock.size()-maxi(count,record.lying.size()),0,stock.size()-1)
	var bin: Node3D = record.bin
	bin.position = Vector3(stock[next].x+record.aside,stock[next].y,record.edge)
	var back := bin.basis.inverse()
	for k in stock.size():
		var here: bool = k < count
		record.props[k].visible = here
		record.solids[k].disabled = not here
		if not here:continue
		var at: Vector3 = back*(stock[next+k]-bin.position)
		record.props[k].transform = Transform3D(record.turns[next+k],at+record.seats[next+k])
		record.solids[k].position = at+Vector3.UP*record.size.y/2
	var first: Vector3 = back*(stock[next]-bin.position)
	if record.packing != null:
		record.packing.visible = count > 1
		record.packing.position = first
	bin.set_meta("stock_centre",first+Vector3.UP*record.size.y/2)
	bin.set_meta("print_centre",back*(record.card-bin.position))

## A rack's cards in one draw, about its own middle, so they show as far off as a shelf's.
func _draw_cards(frame: Node3D, cards: Array[Dictionary], middle: Vector3) -> void:
	var sheet: Texture2D = load("res://assets/lettering/chest.png")
	var finish := ShaderMaterial.new();finish.shader = preload("res://scripts/card_sheet.gdshader")
	finish.set_shader_parameter("sheet",sheet)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D;batch.use_custom_data = true
	batch.mesh = QuadMesh.new();batch.mesh.size = Vector2.ONE
	batch.instance_count = cards.size()
	for i in cards.size():
		batch.set_instance_transform(i,Transform3D(Basis.IDENTITY,-middle)*cards[i].pose)
		batch.set_instance_custom_data(i,Signs.region("chest",cards[i].number,sheet))
	var node := MultiMeshInstance3D.new();node.name = "Cards"
	node.multimesh = batch;node.material_override = finish;node.position = middle
	node.visibility_range_end = 14.0;node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta("visual_only",true)
	frame.add_child(node)

func _dividers(hoops: Array, z0: float, z1: float) -> void:
	for k in hoops.size():
		var x: float = hoops[k]
		var hoop := [Vector3(x,TOP-.01,z0+.05),Vector3(x,.58,z0+.05),Vector3(x,.62,z0+.09),Vector3(x,.62,z1-.09),Vector3(x,.58,z1-.05),Vector3(x,TOP-.01,z1-.05)]
		_build.polyline("hoop_%d"%k,hoop,.012,"rail","rail_0")
		storage._collision(_body,Vector3(x,(TOP+.632)/2,(z0+z1)/2),Vector3(.024,.632-TOP,z1-z0-.076))
