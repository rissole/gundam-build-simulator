extends "res://tests/hip_rig_look_test.gd"
## The hip rig as drawn with each other module's insert on it (chest,
## backpack and the head's five): the hip's saddles, columns, jaws and their hoses go with
## the hip's insert, every piece still reaches the floor, the insert's rails stand
## on drawn seats, and nothing drawn passes through the insert or its module.
## The inserts themselves are the blockout's boxes until those modules are built.
const SEATS := {"chest":["bulky_chest_rail_","chest_seat"],"core":["bulky_insert_core_rail_","core_seat"],"backpack":["bulky_backpack_spine_","backpack_seat"]}
## The keel drawer, pushed in, stands where the inserts and modules above it need
## to be, as its rails, plate and arm did before they were drawn like this: the
## layout never set it aside for them. Read apart, so nothing else joins it.
const DRAWER := {"chest":["pull_arm"],"core":["keel_saddle_","carriage_","pull_arm"],"head_baseplate":["bed_channel_","bed_stiffener","drawer_stop_","slide_","carriage_rail_"],"head_crown":["carriage_","pull_arm"]}

func run() -> void:
	game=await boot_workshop("pelvis")
	await _ready_rig()
	var stages=Stages.new(game);var away:=0
	game.model.assemblies.pelvis.location="support:pelvis_gantry"
	var templates: Array=supports.spec.templates.keys() if supports.spec.templates is Dictionary else supports.spec.templates.duplicate()
	templates.erase("core")  # hip_rig_look_core_insert_test
	for owner in templates:
		if owner!="pelvis":stages._fill(owner)
		game.runtime.node(owner).global_position=Vector3(-20-4*away,40,26);away+=1
	for template in templates:
		if template=="pelvis":continue
		game.model.assemblies[template].location="support:bulky_fixture"
		supports.source_release=0.0;supports.template=template;supports._pose()
		await _drawn()
		_insert(template)
		game.model.assemblies[template].location="service"
		game.runtime.node(template).global_position=Vector3(-20,40,26)
	_end("HIP_RIG_LOOK_INSERTS")

func _assembly(template: String) -> String:return "power_core" if template=="core" else template

func _insert(template: String) -> void:
	var groups:=drawn_groups();var ids: Dictionary={}
	for group in groups:
		for box in group:ids[box.id]=true
	expect(not ids.keys().any(func(id):return id.begins_with("jaw_") or id.begins_with("column") or id.begins_with("saddle") or id.begins_with("hose")),"%s: the hip's saddles, columns, jaws and hoses go with its insert"%template)
	kit_chains("module_supports",[roots[1]],"%s on the rig"%template)
	var body: Node3D=game.runtime.node(_assembly(template))
	var robot:=triangles([body],body.global_transform,AABB(Vector3.ONE*-6,Vector3.ONE*12))
	var module: Dictionary={};into(groups,robot,body.global_transform,"at rest",module)
	_aside(template,module)
	expect(robot.count>100 and module.is_empty(),"%s stands clear of the drawn rig (%d triangles)"%[template,robot.count]+brief(module))
	var boxes: Array=[]
	for id in supports.blockout.pieces:
		var piece: Dictionary=supports.blockout.pieces[id]
		if not piece.has("body") or not piece.visual.is_visible_in_tree() or not (id.begins_with("bulky_insert_") or id.begins_with("bulky_"+template) or id.begins_with("bulky_jaw_"+template)):continue
		var box:=obb(piece.body.global_transform,piece.shape.shape.size);box.id=id;boxes.append(box)
	var through: Dictionary={};crossing_boxes(groups,boxes,through)
	_aside(template,through)
	expect(not boxes.is_empty() and through.is_empty(),"%s: its insert stands clear of the drawn rig (%d boxes)"%[template,boxes.size()]+brief(through))
	if SEATS.has(template):
		for box in boxes:
			if box.id.begins_with(SEATS[template][0]):expect(groups.any(func(g):return g.any(func(b):return b.id.begins_with(SEATS[template][1]) and touching(b,box,.002))),"%s stands on its seat"%box.id)
	coplanar()

func _aside(template: String, hits: Dictionary) -> void:
	var held: Array=[]
	for id in hits.keys():
		# The heads' posts stand on the floor, down through the deck.
		if DRAWER.get(template,[]).any(func(start):return id.begins_with(start)) or template.begins_with("head_") and id.begins_with("sill_") and id.ends_with("_post"):held.append(id);hits.erase(id)
	if not held.is_empty():print("HIP_RIG_LOOK_INSERTS %s stands in: "%template,", ".join(held))

func crossing_boxes(groups: Array, boxes: Array, hits: Dictionary) -> void:
	for group in groups:
		for p in group:
			for q in boxes:
				if p.aabb.intersects(q.aabb) and touching(p,q,-SINK):hits[p.id+" through "+q.id]="at rest"
