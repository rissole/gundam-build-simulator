extends "res://tests/kit/stage_section.gd"
## The foot rig's highlight in the left leg's steps, launched as a player
## launches (harness.gd launch_fixture; playtest 2026-12-24: "just a small part
## of the foot rig", "stuck on even when ive moved on to the crane step"). The
## stage runner works the rig; before each of its controls the manual is on
## that control's row, turned to by hand where the runner is out of its order:
## 1. the ghost shows before anything moves, and is exactly what the row moves,
##    each mesh where it then stops: the bogie, mast, cradle, ring and the foot
##    or pallet it brings, green once there;
## 2. the control that works the row is cued: the whole lever or ring, or the
##    button's cap;
## 3. a model change, or the page turned away and back, leaves it so;
## 4. on any other machine's row no foot rig ghost, outline or marker is left,
##    and every other machine's ghost shows for its own rows only.
## foot_rig_ghost_right_test and foot_rig_ghost_cradle_test run the other steps.
## Model states and poses, no physics or input.
const RigTarget=preload("res://scripts/rig_target.gd")
const NEAR:=.005
var guide: Node
## The foot rig's rows worked with their ghost shown, as "owner / step / command".
var seen: Dictionary={}
## Each step after a foot rig row: "row -> machine".
var after: Dictionary={}
var bad: Dictionary={}
## The run under way: its row, the ghost's meshes [mesh, world pose], and where
## every mesh of the rig and its load stood.
var row: String=""
var shown: Array=[]
var stood: Dictionary={}
## What the player at the foot rig's post looks at while the cues are drawn.
var looked_at: Vector3

## The stage the runner's save stands at, the stages worked, the manual's foot
## rig steps [owner, title] they hold, and what must follow a foot rig row.
func plan() -> Dictionary:
	return {"from":"left_leg_build","stages":["left_leg_build","hip_cylinders_a","left_leg_dock"],
		"steps":[["left_leg","Dock the prepared foot"],["left_leg","Clamp the foot"],["left_leg","Recover the sole pallet"]],
		"after":"left_leg / Recover the sole pallet / lift:handover -> service_crane"}

func run() -> void:
	var todo: Dictionary=plan()
	game=await launch_fixture(todo.from)
	stages=Stages.new(game);stages.observer=self
	carrier=game.equipment.get_equipment("foot_carrier");guide=game.manual_control_guidance
	var rows: Array=[]
	for step in game.manual_progress._order:
		if [str(step.owner),str(step.definition.title)] in todo.steps:
			for objective in step.definition.objectives:
				if _of_carrier(objective):rows.append("%s / %s / %s"%[step.owner,step.definition.title,carrier._command(objective)])
	for stage in todo.stages:
		var error: String=stages.complete(stage)
		expect(error.is_empty(),"supplied: "+stage+": "+error)
		if not error.is_empty():break
		look(stage+" done")
	expect(rows.size()>0 and rows.all(func(each):return seen.has(each)),"every foot rig row was worked with its ghost shown: %s of %s"%[seen.keys(),rows])
	expect(after.has(todo.after),"the row after: %s in %s"%[todo.after,after.keys()])
	expect(bad.is_empty(),"the foot rig's highlight is the whole move, and its own row's only:\n  "+"\n  ".join(bad.keys().map(func(text):return text+" ("+bad[text]+")")))
	var passed: bool=checks.all(func(c):return c.passed)
	print("FOOT_RIG_GHOST ","PASS " if passed else "FAIL ",checks.size()," checks, ",seen.size()," rows")
	game.free();quit(0 if passed else 1)

func _of_carrier(objective: Dictionary) -> bool:
	var via: Variant=objective.get("via")
	return str(objective.get("machine",via.get("machine","") if via is Dictionary else ""))=="foot_carrier"
func _fault(text: String, at: String) -> void:
	if not bad.has(text):bad[text]=at
func fill(owner: String, permitted: Array) -> void:Staging.fill(game,owner,permitted)

func before_control(controller: Node, action: String) -> void:
	var at: String="before %s %s"%[controller.equipment_id,action]
	look(at)
	if controller==carrier and action in carrier.JOGS:start_run(action,at)

## What a frame of play does once the machines have stopped: the finished run is
## judged, the manual moves on, and its cues are drawn.
func look(at: String) -> void:
	arrived()
	looked_at=carrier.post_at()+Vector3.UP
	var was: Node=guide.machine
	game.manual_progress._update()
	if was==carrier and guide.machine!=carrier and is_instance_valid(guide.machine):after["%s -> %s"%[row,guide.machine.equipment_id]]=true
	cues(at)

func cues(at: String) -> void:
	var camera: Camera3D=game.camera;var home: Transform3D=camera.global_transform
	camera.global_position=carrier.post_stand()+Vector3.UP*1.68;camera.look_at(looked_at)
	guide.update()
	camera.global_transform=home
	for machine in game.equipment.all():
		var ghost: Variant=machine.get("ghost")
		if not ghost is RigTarget:continue
		if machine!=guide.machine and ghost.visible:_fault("%s's ghost shows on %s's row"%[machine.equipment_id,guide.machine.equipment_id if is_instance_valid(guide.machine) else "no"],at)
		if machine==guide.machine and machine.has_method("objective_target"):
			var target: Variant=machine.objective_target()
			var wanted: bool=target!=null and not ((target is Dictionary or target is Array) and target.is_empty())
			if wanted!=ghost.visible:_fault("%s's ghost is %s on its own row %s"%[machine.equipment_id,"shown" if ghost.visible else "missing",guide.objective.get("command","")],at)
	if guide.machine==carrier:return
	for outline in guide.outlines:
		if is_instance_valid(outline.focused) and carrier.is_ancestor_of(outline.focused):_fault("%s stays outlined"%outline.focused.get_path(),at)
	if is_instance_valid(guide.marked) and carrier.is_ancestor_of(guide.marked):_fault("the marker stays on the foot rig",at)

## The manual on the row this control works, and its ghost before it moves.
func start_run(action: String, at: String) -> void:
	var id: String=str(carrier.control_action(action)).trim_prefix("kit:")
	if not _on_row(action):
		for step in game.manual_progress._order:
			if not step.definition.get("objectives",[]).any(_of_carrier) or game.manual_progress.status(str(step.owner),int(step.page)) in ["done","locked"]:continue
			game.manual_progress.pin(str(step.owner),int(step.page))
			if _on_row(action):break
	if not _on_row(action):_fault("no page of the manual is on the row of %s"%action,at);return
	var tracked: Dictionary=game.manual_progress.tracked()
	row="%s / %s / %s"%[tracked.owner,tracked.definition.title,carrier._command(guide.objective)];seen[row]=true
	if not carrier.ghost.visible:_fault(row+": no ghost before it moves",at);return
	if carrier.ghost.material.get_shader_parameter("glow_color")==RigTarget.GHOST_READY_COLOR:_fault(row+": the ghost is green before it moves",at)
	looked_at=carrier.kit.grip_point(id)
	cues(at)
	var part: Node3D=carrier.kit.parts[id].grip
	if guide.marked!=part:_fault("%s: the marker is not on the %s"%[row,id],at)
	var lit: Array=guide.outlines.filter(func(outline):return outline.focused==part)
	var size: float=0.0
	if not lit.is_empty():size=(preload("res://scripts/manual_cue_marker.gd").bounds_of(part) as AABB).get_longest_axis_size()
	var least: float={"up":.12,"down":.12,"drive":.4,"turn":.8}[id]
	if size<least:_fault("%s: %.2f m of the %s is lit"%[row,size,id],at)
	var count: int=copies().size()
	game.model.changed.emit();game.manual_progress._update()
	if copies().size()!=count:_fault(row+": a model change loses the ghost",at)
	_turn_away(count,at)
	shown=copies();stood={}
	for mesh in rig_meshes():stood[mesh]=mesh.global_transform

func _on_row(action: String) -> bool:
	if guide.machine!=carrier:return false
	var command: String=carrier._command(guide.objective)
	return command.get_slice(":",0)+("+" if int(carrier.COMMAND_DIRECTION[command])>0 else "-")==action

## Another machine's page turned to by hand, a finished page, and back.
func _turn_away(count: int, at: String) -> void:
	var pin: Dictionary=game.manual_progress.pinned.duplicate();var here: Dictionary=game.manual_progress.tracked()
	var away: Dictionary={};var done: Dictionary={}
	for step in game.manual_progress._order:
		var status: String=game.manual_progress.status(str(step.owner),int(step.page))
		if status=="done":done=step
		elif status!="locked" and away.is_empty() and not step.definition.get("objectives",[]).any(_of_carrier):away=step
	for step in [away,done]:
		if step.is_empty():continue
		game.manual_progress.pin(str(step.owner),int(step.page))
		cues(at+", page turned to "+str(step.definition.title))
	game.manual_progress.pin(str(here.owner),int(here.page))
	if copies().size()!=count:_fault(row+": the ghost is lost once the page is turned back",at)
	game.manual_progress.pinned=pin

## The run stopped: the ghost was every mesh that moved, where it stands now.
func arrived() -> void:
	if stood.is_empty():return
	if carrier.ghost.visible and carrier.ghost.material.get_shader_parameter("glow_color")!=RigTarget.GHOST_READY_COLOR:_fault(row+": the ghost is not green once there","")
	var moved: int=0
	# Mesh resource -> the poses its copies show, and its drawn meshes stand at.
	var goals: Dictionary={};var ends: Dictionary={}
	for copy in shown:goals.get_or_add(copy[0],[]).append(copy[1])
	for mesh in stood:
		if not is_instance_valid(mesh):continue
		var end: Transform3D=mesh.global_transform
		ends.get_or_add(mesh.mesh,[]).append(end)
		if _together(stood[mesh],end):continue
		moved+=1
		if not goals.get(mesh.mesh,[]).any(_together.bind(end)):_fault("%s: %s moves and no ghost shows where to"%[row,mesh.name],"")
	if moved==0:_fault(row+": nothing moved","")
	for copy in shown:
		if not ends.get(copy[0],[]).any(_together.bind(copy[1])):_fault("%s: a ghost piece shows where nothing stops"%row,"")
	stood={};shown=[]

static func _together(a: Transform3D, b: Transform3D) -> bool:
	return a.origin.distance_to(b.origin)<NEAR and (a.basis.x-b.basis.x).length()+(a.basis.y-b.basis.y).length()+(a.basis.z-b.basis.z).length()<.02

func copies() -> Array:
	return [] if not carrier.ghost.visible else carrier.ghost.find_children("*","MeshInstance3D",true,false).map(func(copy):return [copy.mesh,copy.global_transform])

## Every drawn mesh of the foot rig, the foot it holds and the pallet. The hand
## controls on the post go with the hand.
func rig_meshes() -> Array:
	var found: Array=[];var roots: Array=[carrier]
	if carrier.carrying():roots.append(game.runtime.node(carrier.assembly_id))
	for id in carrier.layout.cradle.pieces:
		if str(id).begins_with("Pallet"):roots.append(carrier.layout.cradle.pieces[id].visual)
	var skip: Array=["up","down","drive"].map(func(id):return carrier.kit.parts[id].root)
	for root in roots:_gather(root,skip,found)
	return found

func _gather(node: Node, skip: Array, found: Array) -> void:
	if node in skip or ["pickup_outline","assembly_render_proxy","visual_only"].any(func(tag):return node.has_meta(tag)) or node is Node3D and not node.is_visible_in_tree():return
	if node is MeshInstance3D and node.mesh!=null:found.append(node)
	for child in node.get_children():_gather(child,skip,found)
