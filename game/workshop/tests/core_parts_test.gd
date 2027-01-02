extends "res://tests/kit/harness.gd"
## The power core's parts data and models (assets/power-core/, scripts/core_parts.gd).
## Data and meshes only, no workshop boot: every piece draws its model with the
## kit's finishes; copies share one mesh; seats lie on the models; the whole core
## goes together through the assembly model, page by page, and comes apart again.
const Core = preload("res://scripts/core_parts.gd")
const Finish = preload("res://scripts/robot_kit_finish.gd")
const Content = preload("res://scripts/workshop_content.gd")
const SEAT = .0005
# The early latch and lid trials borrow these two pieces before final assembly.
const TRIAL_PARTS = ["HD-303__HD_face_1_002", "HD-208__HD_bowl_1_001"]

func _initialize() -> void:call_deferred("run")

func run() -> void:
	models()
	finishes()
	await builds()
	var passed=checks.all(func(check):return check.passed)
	print("CORE_PARTS ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

# The two camera feet stand 600 mm apart. Both use the right camera's exports.
func camera_copies(doc: Dictionary) -> Array:
	var copies := []
	for page in doc.order:
		if page.has("unit") and int(page.unit[0])==2:copies.append_array(page.slots)
	return copies

func models() -> void:
	var second := camera_copies(Core.data(Core.EYE))
	expect(second.size()==139,"All 139 second camera seats use the other foot")
	var sources: Dictionary = Core.load_sources()
	var bare: Array = []
	var off: Array = []
	var odd: Array = []
	var hardware := band_hardware()
	var bell_registry: Dictionary = Core.data("res://assets/boosters/rest/booster-rest.json").sources
	var seated := 0
	var pump_seats := 0
	var pump_hardware := 0
	var fitted_hardware := 0
	var rebased := []
	# Every piece of the chest has its step: none waits outside what the game loads.
	var rest: Dictionary = Core.data(Core.REST).sources
	expect(rest.is_empty(),"%d chest pieces wait for a step"%rest.size())
	head_models(sources)
	for uid in rest:sources[uid] = {"mesh":Core.mesh(uid),"transform":Core.seat(uid),"family":rest[uid].family}
	for path in Core.FILES+[Core.REST]:
		var records: Dictionary = Core.data(path).sources
		var kinds: Dictionary = Core.data(path).parts
		for uid in records:
			var record: Dictionary = records[uid]
			var mesh: Mesh = sources[uid].mesh
			if mesh == null or mesh.get_surface_count() == 0:bare.append(uid);continue
			for surface in mesh.get_surface_count():
				var material: Material = mesh.surface_get_material(surface)
				if material == null or not Finish.FINISHES.has(material.resource_name) or material != Finish.material(material.resource_name):bare.append(uid)
			# What the hand holds is as large as its kind says. A mirrored mesh is its first one's size.
			if path in [Core.CHEST,Core.REST,Core.EYE,Core.FINGER] and kinds.has(record.family.to_lower()):
				var size: Array = record.get("collision_shapes",kinds[record.family.to_lower()].collision_shapes)[0].size
				var gap: Vector3 = (mesh.get_aabb().size-Vector3(size[0],size[1],size[2])).abs()
				if maxf(gap.x,maxf(gap.y,gap.z)) > .002:odd.append(uid)
			if path in [Core.BAND,Core.PUMP,Core.CHAMBER]:
				# The importer keeps the parent pose as a reference. Mesh extraction
				# must not bake that pose in and then apply it again at installation.
				var piece: Dictionary = Core.model(record.model,path)[record.node]
				if piece.pieces.size()!=1 or not piece.pieces[0].offset.is_equal_approx(Transform3D.IDENTITY) or not piece.pieces[0].mesh.get_aabb().is_equal_approx(mesh.get_aabb()):rebased.append(uid)
				# Stock hardware has a single mesh at the origin for many different seats.
				if path==Core.CHAMBER:
					if record.model not in ["boosters_chamber","boosters_small_chamber"]:continue
				elif path==Core.PUMP:
					if record.model not in ["boosters_pump","boosters_small_pump"]:
						pump_hardware += 1
						continue
					pump_seats += 1
				elif hardware.has(uid):
					var seat: Transform3D = hardware[uid]
					if sources[uid].transform.origin.distance_to(seat.origin)>SEAT or not sources[uid].transform.basis.is_equal_approx(seat.basis):off.append(uid)
					fitted_hardware += 1
					continue
				else:seated += 1
			# A copy the chest's file doesn't draw has its first one's node; its seat is the design's.
			# The engine's are matched to its models' own copies, but for the hardware and the halves turned round.
			if record.model in ["hardware","rest_hardware","turned","chest_hardware","thruster-unit","boosters_thrust_hardware"] or (path in [Core.CHEST,Core.REST] and record.node != uid):continue
			if path == Core.THRUST and record.model in ["boosters","engine_hardware"]:continue # its own stock screws
			if path == Core.BELL and record.model in ["boosters","boosters_bell_hardware"]:continue # one mesh at many seats
			# The main screen's model stands on its bench, its seat is on the cockpit's door.
			if path == Core.CHEST and record.family >= "CH-681" and record.family <= "CH-688":continue
			# The coils' and leads' later copies stand a whole number of 0.32 m steps behind the file's.
			var pose: Transform3D = Core.model(record.model,path)[record.node].pose
			if path == Core.BELL and record.model == "engine_hardware":
				# Stock is at the origin. Both the installed screw and its section
				# view use the registered seat, prior to the diagram offset.
				var seat: Dictionary = bell_registry[uid.trim_suffix("__approach")]
				if seat.sub!="bell" or seat.family!=record.family or seat.node!=record.node:off.append(uid)
				var q: Array = seat.quaternion
				pose = Transform3D(Basis(Quaternion(q[0],q[1],q[2],q[3])),AssemblyRuntime.vec(seat.position))
			if path == Core.BELL and record.family=="BP-273" and uid.ends_with("__insertion"):
				# The diagram shows the ears upright before the driver's quarter
				# turn. The pivot is the recessed head, off the mesh origin.
				var slots: Dictionary = Core.data(path).assemblies["booster_bell_%d"%int(record.unit)].slots
				var petal: Dictionary = slots[slots[uid.trim_suffix("__insertion")].requires[0]]
				var axis := AssemblyRuntime.vec(petal.outward).normalized()
				var head := axis*preload("res://scripts/bell_stud_driver.gd").HEAD+Vector3.UP*pose.origin.y
				var turn := Basis(axis,PI/2)
				pose = Transform3D(turn*pose.basis,head+turn*(pose.origin-head))
			if path == Core.EYE:
				pose.origin.y -= Core.data(path).robot_y
				if uid in second:pose.origin.x -= .60
			var gap: Vector3 = sources[uid].transform.origin-pose.origin
			if record.model == "coil":gap.z -= .32*roundf(gap.z/.32)
			if gap.length() > SEAT or not sources[uid].transform.basis.is_equal_approx(pose.basis):off.append(uid)
	# Two kits of 53 pieces plus a fitted view for each of six split pins.
	expect(seated==68 and fitted_hardware==44 and hardware.size()==44 and rebased.is_empty(),"the band loads 68 seated models and 44 hardware views in their own frames: "+str(rebased))
	expect(pump_seats==108 and pump_hardware==114 and rebased.is_empty(),"both pumps load all pieces and six alternate views: "+str(rebased))
	expect(sources.size()==Core.FILES.reduce(func(sum,path):return sum+Core.data(path).sources.size(),0) and bare.is_empty(),"every piece of the core, chest, calf engines, clamp bands, pumps, chambers and thrust frame draws a model in the kit's finishes: %d %s"%[sources.size(),str(bare.slice(0,4))])
	expect(odd.is_empty(),"every chest piece's mesh has its kind's size: %d %s"%[odd.size(),str(odd.slice(0,12))])
	expect(off.is_empty(),"every seat lies on its model within 0.5 mm: %d %s"%[off.size(),str(off.slice(0,12))])
	var seen := {}
	var split: Array = []
	for uid in sources:
		var path: String = Core.file(uid)
		var key: String = path+Core.data(path).sources[uid].model+"/"+Core.data(path).sources[uid].node
		if seen.has(key) and seen[key] != sources[uid].mesh:split.append(uid)
		seen[key] = sources[uid].mesh
	expect(split.is_empty() and seen.size() < sources.size(),"copies share one mesh")
	expect(Core.pieces("PC-307__001").size() == 12 and Core.pieces("PC-309__004").size() == 12,"each winding also comes as its twelve turns")

func head_models(stock: Dictionary) -> void:
	expect(not Core._data.has(Core.HEAD_REST) and not Core._models.keys().any(func(glb):return glb.contains("/head/rest/")), "stock loading leaves the head data and models unopened")
	var eye: Dictionary = Core.data(Core.EYE)
	for uid in TRIAL_PARTS:
		expect(eye.sources.has(uid) and eye.items.filter(func(item):return item.instance_id==uid).size()==1,"One stock item for trial and installation of "+uid)
	var doc: Dictionary = Core.data(Core.HEAD_REST)
	var wrong := []
	var expected := []
	for page in eye.order+eye.stand:expected.append_array(page.slots)
	expect(expected.size()==eye.sources.size() and expected.all(func(uid):return stock.has(uid)), "Every build and stand source is live")
	expect(doc.order.is_empty() and doc.missing.is_empty() and doc.sources.keys()==["HD-413__HD_crest_1_001"],"Only the crest nut is parked")
	for uid in doc.sources:
		var record: Dictionary = doc.sources[uid]
		var model: Dictionary = Core.model(record.model,Core.HEAD_REST)[record.node]
		var mesh: Mesh = Core.mesh(uid)
		var pose: Transform3D = model.pose
		pose.origin.y -= doc.robot_y
		var seat := Core.seat(uid)
		if stock.has(uid) or seat.origin.distance_to(pose.origin)>SEAT or not seat.basis.is_equal_approx(pose.basis):wrong.append("seat "+uid)
		if mesh == null or mesh.get_surface_count()==0 or model.pieces.size()!=1:
			wrong.append(uid)
			continue
		if not mesh.get_aabb().is_equal_approx(model.pieces[0].mesh.get_aabb()):wrong.append("bounds "+uid)
		var key: String = doc.shared_kinds.get(record.family,record.family.to_lower())
		if doc.parts.has(key):
			var size: Array = record.get("collision_shapes",doc.parts[key].collision_shapes)[0].size
			var gap := (mesh.get_aabb().size-Vector3(size[0],size[1],size[2])).abs()
			if maxf(gap.x,maxf(gap.y,gap.z)) > .002:wrong.append("size "+uid)
		for i in mesh.get_surface_count():
			var mat := mesh.surface_get_material(i)
			if mat == null or not Finish.FINISHES.has(mat.resource_name) or mat != Finish.material(mat.resource_name):wrong.append("finish "+uid)
	expect(wrong.is_empty(),"Parked crest nut mesh, finish, size and seat: "+str(wrong))

## Hardware seats from the actual mating pieces and the dimensions of the
## clamp (design/torso/backpack/parts/band.py). Axes here are P, A, -Q.
func band_hardware() -> Dictionary:
	var seats := {}
	var doc := Core.data(Core.BAND)
	var along := Basis(Vector3.BACK,Vector3.UP,Vector3.LEFT)
	var crank := Vector3(.100-.097*cos(deg_to_rad(5)),.190,.576-.097*sin(deg_to_rad(5)))
	var hook := Vector3(.210,.190,.576)
	var axis := crank.direction_to(hook)
	var washer := Basis(Vector3.UP,axis,Vector3.UP.cross(axis))
	var nut := washer*Basis(Vector3.UP,PI/2)
	for assembly in doc.assemblies.values():
		var groups: Dictionary = assembly.band.groups
		for i in 8:
			var shoe := band_piece(doc,groups["BP-302"][i])
			# Dowel starts at the outer ear, 26.7 mm behind the shoe centre.
			seats[groups["D-08060"][i]] = Transform3D(along,shoe*Vector3(.0267,-.0305,0))
		# Washer and locknuts bear against the end of the ten springs.
		seats[groups["W-24"][0]] = Transform3D(washer,hook-.034*axis)
		for i in 2:seats[groups["N-24"][i]] = Transform3D(nut,hook-(.030-.019*i)*axis)
		for i in 3:
			var hinge := band_piece(doc,groups["BP-305"][i])
			var split: String = groups["P-03025"][i]
			var eye := Basis(Vector3.UP,PI) if hinge.origin.x<0 else Basis.IDENTITY
			seats[split] = Transform3D(eye,hinge*Vector3(0,-.034,0))
			seats[split+"__bent"] = seats[split]
		seats[groups["D-20055"][0]] = Transform3D(along,crank+Vector3.DOWN*.0274)
		for i in 2:
			var grip := band_piece(doc,groups["BP-311"][i])
			for side in 2:
				var normal := Vector3.UP if side==0 else Vector3.DOWN
				var head := grip*Vector3(0,normal.y*.027,-.0118)
				seats[groups["H-08025"][2*i+side]] = Transform3D(Basis(Vector3.BACK,normal,Vector3.BACK.cross(normal)),head)
	return seats

func band_piece(doc: Dictionary, uid: String) -> Transform3D:
	var source: Dictionary = doc.sources[uid]
	return Core.model(source.model,Core.BAND)[source.node].pose

func finishes() -> void:
	var glass: ShaderMaterial = Finish.material("K.CoreGlass")
	expect(glass.shader == Finish.GLASS_SHADER and is_equal_approx(glass.get_shader_parameter("opacity"),.35),"clear glass is 35% opaque")
	expect(is_equal_approx(Finish.material("K.CoreGlow").get_shader_parameter("glow"),.6) and is_zero_approx(Finish.material("K.Ivory").get_shader_parameter("glow")),"only the glow finish gives light")
	expect(Finish.material("K.BlueGlass").shader == Finish.SHADER,"display glass isn't see-through: it fills the pilot's view")
	expect(Core.mesh("PC-416__001").surface_get_material(0).resource_name == "K.CoreGlass" and Core.mesh("PC-413__001").surface_get_material(0).resource_name == "K.CoreGlow","the heart's tube is glass round a glowing arc tube")

func builds() -> void:
	var core: Dictionary = Core.data()
	var game: Dictionary = Content.load_workshop()
	var data: Dictionary = {"version":1,"parts":core.parts.duplicate(),"assemblies":core.assemblies}
	expect(core.shared_kinds.all(func(kind):return game.data.parts.has(kind)),"the shared screws and washer are the game's own")
	# The coils, leads and cap are built (core-build.json); nothing else is yet.
	var playable: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://assets/power-core/core-build.json"))
	# They stand on the hall's shelves (core_storage_test), so the game has each kind and piece, once, as the core's.
	expect(core.parts.keys().all(func(kind):return game.data.parts[kind].title == core.parts[kind].title) and core.assemblies.keys().all(func(id):return playable.assemblies.has(id) or not game.data.assemblies.has(id)),"no kind or definition clashes with the game's")
	var stock := {}
	for part in game.scenario.parts:stock[part.instance_id] = stock.get(part.instance_id,[])+[part.kind]
	expect(core.items.all(func(item):return stock.get(item.instance_id) == [item.kind] and not game.content.sources.has(item.instance_id)),"no piece clashes with the game's stock")
	for kind in core.shared_kinds:
		if game.data.parts.has(kind):data.parts[kind] = game.data.parts[kind]
	var whole: Dictionary = core.builds.filter(func(build):return build.definition == "power_core")[0]
	var model = AssemblyModel.new()
	var errors: Array = model.configure(data,{"version":1,"parts":core.items,"parents":[whole],"builds":core.builds.filter(func(build):return build != whole)})
	expect(errors.is_empty(),"the parts data configures: "+str(errors.slice(0,4)))
	if not errors.is_empty():return
	var by_id := {}
	var mounted := {}
	for build in core.builds:
		by_id[build.id] = build
		if build.has("parent"):mounted[build.parent+"/"+build.slot] = build.id
	var depth := func(build: Dictionary) -> int:
		var up := 0
		while build.has("parent"):
			build = by_id[build.parent]
			up += 1
		return up
	# Innermost first; inside each, the build pages in order.
	var order: Array = core.builds.duplicate()
	order.sort_custom(func(a,b):return depth.call(a) > depth.call(b))
	var refused: Array = []
	var fitted := 0
	for build in order:
		if build != whole:model.assemblies[build.id].location = "station:left"
		for page in core.assemblies[build.definition].pages:
			for slot in page.slots:
				var need: Dictionary = core.assemblies[build.definition].slots[slot]
				if not model.assemblies[build.id].slots[slot].is_empty():
					fitted += 1  # the root
					continue
				var uid: String
				if need.has("assembly"):
					uid = mounted[build.id+"/"+slot]
					model.assemblies[uid].location = "held"
				else:
					uid = build.seats[slot]
					model.set_item_location(uid,"pocket" if data.parts[need.accepts].carry_class == "pocket" else "held")
					fitted += 1
				var result: Dictionary = model.install(build.id,slot,uid)
				if not result.ok:refused.append(build.id+"/"+slot+": "+result.error)
	expect(refused.is_empty() and fitted == 770,"all 770 pieces go in, page by page: %d, %s" % [fitted,str(refused.slice(0,4))])
	expect(model.milestone(whole.id,"ready"),"the finished core is ready")
	await mounted_seats(core,model,order)

## The finished core as the game would hang it together: every sub-assembly mounted
## by the workshop's own runtime, root piece to root piece, down to the last screw.
func mounted_seats(core: Dictionary, model: AssemblyModel, order: Array) -> void:
	var frames := {}
	for uid in core.sources:frames[uid] = {"transform":Core.seat(uid)}
	var runtime = AssemblyRuntime.new(model,frames)
	var bodies := Node3D.new()
	root.add_child(bodies)
	for build in order:
		var body := Node3D.new()
		bodies.add_child(body)
		runtime.register_node(build.id,body)
	await process_frame
	var outside: Array = order.duplicate()
	outside.reverse()
	for build in outside:
		if build.has("parent"):runtime.mount(build.parent,build.slot,build.id)
	var off: Array = []
	var seated := 0
	var pump_seats := 0
	var pump_hardware := 0
	for build in outside:
		for slot in build.seats:
			var uid: String = build.seats[slot]
			var pose: Transform3D = runtime.slot_pose(build.id,slot)
			var own: Transform3D = Core.seat(uid)
			# A plain screw may stand at any angle round itself; every other piece may not.
			var tilt: float = pose.basis.y.angle_to(own.basis.y) if core.sources[uid].model == "hardware" else (pose.basis.inverse()*own.basis).get_rotation_quaternion().get_angle()
			seated += 1
			if pose.origin.distance_to(own.origin) > SEAT or tilt > .002:off.append("%s %.1f mm %.2f deg" % [uid,1000*pose.origin.distance_to(own.origin),rad_to_deg(tilt)])
	expect(seated == 770 and off.is_empty(),"mounted by the workshop's runtime, every piece stands on its own model: %d off, %s" % [off.size(),str(off.slice(0,4))])
	bodies.free()
