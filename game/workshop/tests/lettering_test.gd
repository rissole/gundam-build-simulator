extends SceneTree
## Every word in the world is on a thing (design/game/workshop-look/kit.md, rules
## 6 and 7): something is right behind it, it is lit, it is set in one of the
## workshop's typefaces, and it fits its plate with its capitals in the middle.
const Lettering = preload("res://scripts/lettering.gd")
const FACES := [Lettering.STENCIL,Lettering.SIGN,Lettering.PLAIN,preload("res://assets/fonts/strong.tres")]
var game: Node
var checks := 0
var failures: Array[String] = []

func _initialize() -> void:
	run.call_deferred()

func expect(condition: bool, message: String) -> void:
	checks += 1
	if not condition:failures.append(message)

func text_of(node: Node3D) -> String:
	return node.text if node is Label3D else node.mesh.text

func run() -> void:
	game = load("res://scenes/workshop.tscn").instantiate()
	game.automated_test = true
	root.add_child(game)
	# The hangar is hidden behind the orientation room's door: show it.
	var room = game.equipment.get_equipment("orientation")
	for node in room._hidden:node.visible = room._hidden[node]
	room._hidden.clear();room._hiding = ""
	var words: Array = game.find_children("*","Label3D",true,false)+game.find_children("*","MeshInstance3D",true,false).filter(func(node):return node.mesh is TextMesh)
	words = words.filter(func(node):return node.is_visible_in_tree() and not text_of(node).is_empty())
	var meshes: Array = game.find_children("*","MeshInstance3D",true,false).filter(func(node):return node.mesh!=null and not node.mesh is TextMesh and node.is_visible_in_tree())
	var boxes: Array = meshes.map(func(node):return [node.global_transform.affine_inverse(),node.mesh.get_aabb().grow(.001)])
	expect(words.size()>800,"the hall has its lettering: "+str(words.size()))
	var air: Array = [];var unlit: Array = [];var strange: Array = [];var off: Array = [];var untyped: Array = []
	for node in words:
		var text := text_of(node)
		var face: Font = node.font if node is Label3D else node.mesh.font
		if face not in FACES:strange.append(text)
		if node is Label3D and (not node.shaded or node.double_sided or node.no_depth_test):unlit.append(text)
		# Drawer fronts are slice 2's; the parts hall's own test measures those.
		var box: AABB = node.global_transform*node.get_aabb()
		var behind: Vector3 = node.global_transform*node.get_aabb().get_center()-node.global_basis.z.normalized()*.009
		if not boxes.any(func(entry):return entry[1].has_point(entry[0]*behind)):air.append([text,box.get_center().snappedf(.01)])
		for code in text:
			if not face.has_char(code.unicode_at(0)):untyped.append(text+" "+code)
		var plate := node.get_parent() as MeshInstance3D
		if plate==null or not (String(plate.name).begins_with("Plate") or String(plate.name).begins_with("EnamelSign")):continue
		var room_on: AABB = plate.mesh.get_aabb()
		var set: AABB = node.transform*node.get_aabb()
		if set.position.x<room_on.position.x+.004 or set.end.x>room_on.end.x-.004:off.append(text+" runs off its plate")
	expect(air.is_empty(),"nothing hangs in the air: "+str(air))
	expect(unlit.is_empty(),"lettering is lit and one-sided: "+str(unlit.slice(0,8)))
	expect(strange.is_empty(),"lettering uses the role files of assets/fonts: "+str(strange.slice(0,8)))
	expect(untyped.is_empty(),"the typeface has every character: "+str(untyped.slice(0,8)))
	expect(off.is_empty(),"words fit their plates: "+str(off))
	# Kit rule 7, on the face's own outlines.
	for face in [Lettering.SIGN,Lettering.PLAIN,Lettering.STENCIL]:
		expect(absf(Lettering.capitals(face)-.69)<.02,"capitals are 0.69 of the type size: "+str(Lettering.capitals(face)))
	var mark := Lettering.stencil(game,"H",Vector3.ZERO,.2)
	var stroke: AABB = mark.mesh.get_aabb()
	expect(absf(stroke.size.y-.2)<.004 and absf(stroke.get_center().y)<.003,"a word sits by the middle of its capitals: "+str(stroke))
	var names: Array = words.filter(func(node):return String(node.name).begins_with("BayName")).map(text_of)
	names.sort()
	expect(names==["ARM PARKING","BACKPACK","CHEST","FOOT","HEAVY MODULE","LEG PARKING","LIMB","STRUCTURAL STOCK"],"every bay's name is on its floor: "+str(names))
	print("LETTERING ",words.size()," words; elsewhere than drawers: ",words.map(text_of).filter(func(text):return not "-" in text).slice(0,60))
	for failure in failures:print("FAILED ",failure)
	print("LETTERING ","PASS " if failures.is_empty() else "FAIL ",checks," checks")
	game.free()
	quit(0 if failures.is_empty() else 1)
