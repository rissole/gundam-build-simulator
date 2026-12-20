extends "res://tests/kit/harness.gd"
## Render separation on a small synthetic frame: slot-authored merge groups
## close when their last member is installed in any order, `render: "separate"`
## pieces never batch even when installed after setup, and batching is enabled
## per assembly definition.
const Groups = preload("res://scripts/assembly_render_group.gd")

const DEFINITION = {"render_groups":true,"root_slot":"root","slots":{
	"root":{"accepts":"base"},
	"a":{"accepts":"plate","merge_group":"shell"},
	"b":{"accepts":"plate","merge_group":"shell"},
	"c":{"accepts":"plate","merge_group":"shell"},
	"arm":{"accepts":"arm","render":"separate"},
	"child":{"assembly":"other","milestone":"ready"}}}

var shape := BoxMesh.new()

func _initialize() -> void:call_deferred("run")

func piece(body: Node3D, sid: String, x: float) -> MeshInstance3D:
	var mesh := MeshInstance3D.new();mesh.mesh = shape
	mesh.position = Vector3(.1+x,.2,.2);mesh.layers = 5
	mesh.set_meta("slot_id",sid);mesh.set_meta("component_uid",sid+"_uid")
	Groups.tag_slot_visual(mesh,DEFINITION.slots.get(sid,{}))
	body.add_child(mesh)
	return mesh

func keys(group: Node) -> Array:return group.groups.keys()

func merged(group: Node, name: String) -> Array:
	return keys(group).filter(func(key):return str(key).begins_with("merge="+name+":"))

func batched(group: Node, mesh: MeshInstance3D) -> bool:
	return group.groups.values().any(func(entry):return entry.pieces.has(mesh))

func settle(group: Node) -> void:
	var deadline := Time.get_ticks_msec()+3000
	while group.busy() and Time.get_ticks_msec()<deadline:
		group._process(0)
		await create_timer(0.005).timeout

func run() -> void:
	shape.size = Vector3(.1,.1,.1)
	expect(Groups.closures_for(DEFINITION) == {"shell":["a","b","c"]},"slot merge groups list their part slots; child-assembly slots never join")
	expect(Groups.enabled_for("pelvis",DEFINITION,"PV-100"),"a definition enables its own render groups")
	expect(not Groups.enabled_for("pelvis",{"slots":{}},"PV-100"),"other definitions stay unbatched")
	expect(Groups.enabled_for("foot",{},"") and Groups.enabled_for("x",{},"R-FA-101"),"the foot and FA- parts keep their batching")
	var bad := {"version":1,"parts":{"base":{"family":"B","title":"B","carry_class":"hand"}},"assemblies":{"one":{"root_slot":"root","slots":{
		"root":{"accepts":"base"},"x":{"accepts":"base","render":"merged","merge_group":""}}}}}
	var errors := AssemblyModel.validate_definitions(bad)
	expect(errors.any(func(e):return e.begins_with("Unknown render mode")) and errors.any(func(e):return e.begins_with("Merge groups")),"unknown render modes and empty merge groups fail validation")

	var body := Node3D.new();root.add_child(body)
	var base := piece(body,"root",0)
	# Installed out of order, all in one batching cell.
	var c := piece(body,"c",.3)
	var a := piece(body,"a",0)
	var loose := piece(body,"bolt",.15)
	var group := Groups.new()
	var separate: Array[MeshInstance3D] = [base]
	group.setup(body,separate,Groups.closures_for(DEFINITION))
	expect(merged(group,"shell").is_empty(),"an open merge group does not batch as its group")
	expect(batched(group,a) and batched(group,c),"open-group members batch by cell meanwhile")
	expect(not batched(group,base),"the setup-separate root stays out")
	var b := piece(body,"b",.45)
	group.refresh()
	var shell := merged(group,"shell")
	expect(shell.size() == 1 and group.groups[shell[0]].pieces.size() == 3,"the group closes when its last member is installed")
	expect(not group.groups[shell[0]].pieces.has(loose),"the closed group holds only its members")
	var arm := piece(body,"arm",.2)
	group.refresh()
	expect(arm.has_meta(Groups.SEPARATE_META) and not batched(group,arm),"a separate slot's mesh installed after setup never batches")
	await settle(group)
	expect(is_instance_valid(group.groups[merged(group,"shell")[0]].proxy) and [a,b,c].all(func(m):return m.layers == 0),"the closed group compiles into one proxy")
	expect(arm.layers == 5,"the separate piece keeps rendering itself")
	body.remove_child(b);b.free()
	group.refresh()
	expect(merged(group,"shell").is_empty() and a.layers == 5 and c.layers == 5,"an undo reopens only the affected group")
	expect(batched(group,a) and batched(group,c),"reopened members return to cell batching")
	# GLB-tagged pieces without slot data keep merging at once.
	var far := piece(body,"glb_far",4.0);far.set_meta(Groups.MERGE_META,"model")
	var near := piece(body,"glb_near",0.05);near.set_meta(Groups.MERGE_META,"model")
	group.refresh()
	expect(merged(group,"model").size() == 1,"model merge groups without slot closures merge immediately")
	var tag_a := piece(body,"glb_tag_a",2.0);tag_a.set_meta(Groups.MERGE_META,"shell")
	var tag_b := piece(body,"glb_tag_b",6.0);tag_b.set_meta(Groups.MERGE_META,"shell")
	group.refresh()
	var named: Array = keys(group).filter(func(key):return str(key).begins_with("model=shell:"))
	expect(named.size() == 1 and group.groups[named[0]].pieces.size() == 2 and merged(group,"shell").is_empty(),"a model tag sharing a slot group's name merges on its own and leaves the slot group open")
	await settle(group)
	group.free()
	expect(a.layers == 5 and arm.layers == 5,"freeing the controller restores every source")
	body.free()
	await process_frame
	finish()

func finish() -> void:
	print("RENDER_SEPARATION ","PASS " if checks.all(func(c):return c.passed) else "FAIL ",checks.size()," checks")
	quit(0 if checks.all(func(c):return c.passed) else 1)
