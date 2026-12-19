extends "res://tests/kit/harness.gd"
## Held-part destination selection, and the unstarted build's own cue, against
## a stub manual and build. No workshop
## construction, walked acceptance or rendered review.
const Guidance = preload("res://scripts/manual_placement_guidance.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
class Progress extends RefCounted:
	var current=0
	var locked=false
	var definition={"objectives":[{"op":"fit","slots":["bolt_a","bolt_b","pin"]},{"op":"seat","slot":"arm"},{"op":"seat","slot":"arm","via":{"machine":"crane","command":"lower"}}]}
	func tracked() -> Dictionary:return {"owner":"frame","page":0,"definition":definition}
	func status(_owner: String,_page: int) -> String:return "locked" if locked else "ready"
	func evaluation(_owner: String,_page: int) -> Dictionary:return {"current":current}
class Model extends RefCounted:
	var assemblies={"frame":{"definition":"frame","slots":{"bolt_a":"","bolt_b":"","pin":"","arm":""}},"arm":{"definition":"arm","location":"loose","slots":{}}}
	var items={"b1":{"kind":"bolt"},"p1":{"kind":"pin"}}
	var blocked: Array=[]
	var slots={"bolt_a":{"accepts":"bolt","pose_source":"bolt"},"bolt_b":{"accepts":"bolt","pose_source":"bolt"},"pin":{"accepts":"pin","pose_source":"pin"},"arm":{"assembly":"arm"}}
	func slot_definition(_owner: String,sid: String) -> Dictionary:return slots[sid]
	func placement_error(_owner: String,sid: String,_what: String) -> String:return "Blocked" if sid in blocked else ""
class Components extends RefCounted:
	var model: Model
	var uid=""
	func selected_uid(_kind: String) -> String:return uid
	func placement_error(owner: String,sid: String,item: String) -> String:return model.placement_error(owner,sid,item)
	func slot_point(_owner: String,sid: String) -> Vector3:return Vector3(1 if sid=="bolt_a" else 2,0,0)
## The sightline verdicts behind "Turn the stand", set by hand.
class Turns extends RefCounted:
	var station="near"
	var hidden={}
	func work_station(_owner: String) -> String:return station
	func turn_needed(_owner: String,sid: String,_point: Vector3) -> bool:return hidden.get(sid,false)
class Stands extends Node:
	var bias=1.0
	var dial={"action":"turn:near"}
	func turn_control(id: String) -> Dictionary:return dial if id=="near" else {}
	func turn_axis(_id: String) -> Vector3:return Vector3.UP
	func turn_bias(_id: String,_points: Array,_eye: Vector3) -> float:return bias
class Registry extends RefCounted:
	var stands: Node
	func get_equipment(id: String) -> Node:return stands if id=="work_stands" else null
class Runtime extends RefCounted:
	var piece: MeshInstance3D
	func descendants(_owner: String) -> Array:return []
	func visual_pieces(_owner: String) -> Array:return [{"visual":piece,"transform":Transform3D.IDENTITY}]
	func mount_pose(_owner: String,_sid: String,_child: String) -> Transform3D:return Transform3D(Basis.IDENTITY,Vector3(0,2,0))
class World extends Node3D:
	const SNAP_READY_COLOR=Color(0.35,1.0,0.73,0.40)
	const SNAP_DISTANT_COLOR=Color(1.0,0.78,0.12,0.55)
	const REACH=2.35
	var model=Model.new()
	var components=Components.new()
	var manual_progress=Progress.new()
	var runtime=Runtime.new()
	var source={"bolt":MeshInstance3D.new(),"pin":MeshInstance3D.new()}
	var selected_kind=""
	var held=""
	var paused=false
	var target={}
	var ghost: MeshInstance3D
	var camera: Camera3D
	var bodies={}
	var stations={}
	var builds={}
	var targeting: RefCounted
	var equipment: RefCounted
	func held_build() -> String:return held
	func interactable_assembly(owner: String) -> bool:return owner=="frame"
	func slot_pose(_owner: String,sid: String) -> Transform3D:return Transform3D(Basis.IDENTITY,Vector3(1 if sid=="bolt_a" else 2,0,0))
	func assembly_node(_owner: String) -> Node3D:return self
var game: World
func _initialize() -> void:run.call_deferred()

func sids(cue) -> Array:return cue.placements().map(func(p):return p.sid)
func shown(cue) -> int:return cue.component_ghosts.filter(func(g):return g.visible).size()
## Positive when the arrowhead lies the positive way round the stand from the eye.
func lead(cue) -> float:
	var pivot: Vector3=game.stations.near.global_position
	var to_eye: Vector3=game.camera.global_position-pivot;to_eye.y=0
	var to_head: Vector3=cue.cue_marker.arc_head.global_position-pivot;to_head.y=0
	return to_eye.cross(to_head).y

func run() -> void:
	game=World.new();root.add_child(game)
	game.components.model=game.model
	for kind in game.source:
		game.source[kind].mesh=BoxMesh.new();game.add_child(game.source[kind])
	game.runtime.piece=MeshInstance3D.new();game.runtime.piece.mesh=BoxMesh.new();game.add_child(game.runtime.piece)
	game.ghost=MeshInstance3D.new();game.add_child(game.ghost);game.ghost.visible=false
	game.camera=Camera3D.new();game.add_child(game.camera)
	var frame=StaticBody3D.new();game.add_child(frame);game.bodies.frame=frame
	var shape=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=Vector3(.5,.5,.5);frame.add_child(shape)
	for station in ["near","far","small"]:
		var node=Node3D.new();game.add_child(node);game.stations[station]=node
		node.position=Vector3(0,0,{"near":-2,"far":-6,"small":-1}[station])
		node.set_meta("work_volume",Vector3(.2,.2,.2) if station=="small" else Vector3.ONE)
	var cue=Guidance.new();game.add_child(cue);cue.setup(game)
	cue.update();expect(shown(cue)==0 and sids(cue).is_empty(),"Empty hands show no destination")
	game.components.uid="b1";cue.update()
	expect(sids(cue)==["bolt_a","bolt_b"] and shown(cue)==2,"A held bolt glows at every empty bolt connection of the current objective")
	expect(cue.component_ghosts[0].global_position==Vector3(1,0,0) and cue.component_ghosts[0].mesh==game.source.bolt.mesh,"The glow uses the part's mesh at its seated pose")
	expect(cue.material.shader.code.contains("depth_test_disabled"),"The glow renders through intervening geometry")
	game.camera.position=Vector3(1.5,0,10);cue.update()
	expect(cue.cue_marker.marker.visible and Vector2(cue.cue_marker.marker.global_position.x,cue.cue_marker.marker.global_position.z).is_equal_approx(Vector2(1.5,0)) and cue.cue_marker.marker.global_position.y>0.5,"From afar, one marker hovers above the centre of every destination")
	expect(cue.cue_marker.material.shader==cue.material.shader and cue.cue_marker.marker.material_override==cue.cue_marker.material,"The marker shares the glow's shader, so it needs no extra compile")
	var near_size: float=cue.cue_marker.marker.global_basis.get_scale().y
	game.camera.position=Vector3(1.5,0,20);cue.update()
	expect(is_equal_approx(cue.cue_marker.marker.global_basis.get_scale().y/near_size,(20.0-0.5)/(10.0-0.5)) or cue.cue_marker.marker.global_basis.get_scale().y>near_size*1.8,"The marker grows with distance to keep its screen size")
	expect(not cue.cue_marker.edge_arrow.visible,"No edge arrow while the destination is on screen")
	game.camera.position=Vector3(1.5,0,-10);cue.update()
	var screen: Rect2=cue.cue_marker.edge_arrow.get_viewport().get_visible_rect()
	expect(cue.cue_marker.edge_arrow.visible and is_equal_approx(cue.cue_marker.edge_arrow.rotation,0.0) and cue.cue_marker.edge_arrow.position.y<screen.end.y*(1.0-Marker.EDGE_BOTTOM_SHARE),"Straight behind, the edge arrow points to a side, clear of the pocket bar")
	game.camera.position=Vector3(-8,0,-10);cue.update()
	expect(cue.cue_marker.edge_arrow.visible and is_equal_approx(cue.cue_marker.edge_arrow.rotation,0.0),"Behind and to one side, the edge arrow points the way to turn")
	game.camera.position=Vector3(1.5,0,2);cue.update()
	expect(not cue.cue_marker.marker.visible and shown(cue)==2,"In reach, the marker hides and the glow stays")
	game.camera.position=Vector3(1.5,1.2,1.2);game.camera.look_at(Vector3(1.5,0,0));cue.update();game.camera.rotation=Vector3.ZERO
	expect(not cue.cue_marker.edge_arrow.visible,"No edge arrow while the destination is in view, even if the cone's point is not")
	game.camera.position=Vector3.ZERO
	expect(Marker.edge_point(Rect2(10,10,180,80),Vector2(1,0))==Vector2(190,50) and Marker.edge_point(Rect2(10,10,180,80),Vector2(1,1))==Vector2(140,90),"The edge arrow sits where its bearing leaves the inset screen")
	var glow: Color=cue.material.get_shader_parameter("glow_color")
	expect(glow.is_equal_approx(Color(game.SNAP_DISTANT_COLOR,1.0)) and not glow.is_equal_approx(Color(game.SNAP_READY_COLOR,1.0)),"The unchecked glow is amber; ready green is left to the aimed preview")
	game.model.assemblies.frame.slots.bolt_a="b0";cue.update()
	expect(sids(cue)==["bolt_b"],"Filled connections stop glowing")
	game.model.blocked=["bolt_b"];cue.update()
	expect(sids(cue).is_empty(),"Placements the recipe would refuse do not glow")
	game.model.blocked=[];game.components.uid="p1";cue.update()
	expect(sids(cue)==["pin"],"Each held kind glows only at connections that accept it")
	game.target={"type":"component","owner":"frame","sid":"pin"};game.ghost.visible=true;cue.update()
	expect(shown(cue)==0,"The aimed snap preview replaces the glow at that connection")
	expect(not cue.cue_marker.marker.visible and not cue.cue_marker.edge_arrow.visible,"Aiming at the destination hides the marker and edge arrow")
	game.ghost.visible=false;game.target={}
	game.manual_progress.locked=true;cue.update();expect(shown(cue)==0,"A locked step shows no destination")
	game.manual_progress.locked=false
	game.manual_progress.current=1;cue.update()
	expect(sids(cue).is_empty(),"A part for an earlier objective does not glow once the manual has moved on")
	game.components.uid="";game.held="arm";cue.update()
	expect(cue.placements().size()==1 and cue.assembly_ghost.visible and cue.assembly_ghost.global_position==Vector3(0,2,0),"A held assembly glows at its mount for a hand-seated objective")
	game.manual_progress.current=2;cue.update()
	expect(not cue.assembly_ghost.visible,"Machine-guided seats rely on their control cues instead")
	game.manual_progress.current=1;game.paused=true;cue.update()
	expect(not cue.assembly_ghost.visible and not cue.cue_marker.marker.visible and not cue.cue_marker.edge_arrow.visible,"Pause hides the glow, marker and edge arrow")
	game.paused=false;game.held="frame";game.model.assemblies.frame.location="held";cue.update()
	expect(cue.placements()==[{"station":"near","build":"frame"}] and cue.assembly_ghost.global_position==Vector3(0,0,-2),"Holding the step's own build glows at the nearest station with room for it")
	game.model.assemblies.arm.location="station:near";cue.update()
	expect(cue.placements()==[{"station":"far","build":"frame"}],"Occupied stations are skipped")
	game.model.assemblies["spare"]={"definition":"arm","location":"station:far","slots":{}};cue.update()
	expect(cue.placements().is_empty() and not cue.assembly_ghost.visible,"No glow when no station can take the build")
	game.held="";game.model.assemblies.frame.location="loose";game.builds={"frame":{}};game.manual_progress.current=0;cue.update()
	expect(cue.placements()==[{"pickup":"frame","build":"frame"}] and cue.assembly_ghost.visible and cue.assembly_ghost.global_position==Vector3.ZERO,"Before the step's build hangs on a stand, the build glows where it lies")
	game.target={"type":"assembly","build":"frame"};cue.update()
	expect(not cue.assembly_ghost.visible,"Aiming at the build to pick it up hands over to its pickup outline")
	game.target={}
	turn_cue(cue)
	var passed=checks.all(func(check):return check.passed)
	print("MANUAL_PLACEMENT_GUIDANCE ","PASS" if passed else "FAIL"," ",checks.size()," checks")
	quit(0 if passed else 1)

## Destinations that all face away on a stand's work turn the cue to the stand.
func turn_cue(cue) -> void:
	game.builds={};game.model.assemblies.frame.slots.bolt_a="";game.components.uid="b1";game.camera.position=Vector3.ZERO
	var turns=Turns.new();var stands=Stands.new();game.add_child(stands)
	var registry=Registry.new();registry.stands=stands
	game.targeting=turns;game.equipment=registry;cue.turn_settle_seconds=0.0
	cue.update()
	expect(cue.turn_station.is_empty() and not cue.cue_marker.arc.visible and cue.component_ghosts[0].material_override==cue.material and cue.turn_controls().is_empty(),"Destinations in view keep their pulse, with no turn cue")
	turns.hidden={"bolt_a":true,"bolt_b":true};cue.update()
	expect(cue.turn_station=="near" and cue.cue_marker.arc.visible and shown(cue)==2 and cue.component_ghosts.slice(0,2).all(func(g):return g.material_override==cue.faint_material),"When every destination faces away on its stand, the arc shows and their glows go faint")
	expect(cue.faint_material.shader==cue.material.shader and cue.faint_material.get_shader_parameter("dim_alpha")==cue.faint_material.get_shader_parameter("bright_alpha"),"The faint glow is the same shader, held steady")
	expect(cue.cue_marker.arc_head.material_override==cue.cue_marker.material and cue.cue_marker.arc_dashes.all(func(d):return d.material_override==cue.cue_marker.material),"The arc is drawn in the marker's own glow")
	expect(cue.turn_controls()==[stands.dial],"The stand's TURN dial is offered to the control cue")
	expect(cue.cue_marker.arc_head.global_position.y<game.stations.near.global_position.y-0.15,"The arc sits under the work")
	expect(cue.turn_sign==1.0 and lead(cue)>0,"The arrowhead leads the positive way when that way round is shorter")
	stands.bias=-0.5;cue.update()
	expect(cue.turn_sign==-1.0 and lead(cue)<0,"and the other way when that is shorter")
	stands.bias=0.1;cue.update()
	expect(cue.turn_sign==-1.0,"Straight behind, the arc keeps the way it showed")
	cue.turn_settle_seconds=100000.0;turns.hidden={"bolt_a":false,"bolt_b":true};cue.update()
	expect(cue.turn_station=="near" and cue.cue_marker.arc.visible,"A destination coming into view must stay in view a moment before the turn cue goes")
	cue.turn_settle_seconds=0.0;cue.update()
	expect(cue.turn_station.is_empty() and not cue.cue_marker.arc.visible and cue.component_ghosts[0].material_override==cue.material,"Once any destination is in view the arc goes and the pulse returns")
	turns.hidden={"bolt_a":true,"bolt_b":true};cue.update()
	cue.turn_settle_seconds=100000.0;game.camera.position=Vector3(1.5,0,10);cue.update()
	expect(cue.turn_station.is_empty() and not cue.cue_marker.arc.visible,"Out of range the turn cue goes at once")
	game.camera.position=Vector3.ZERO;cue.turn_settle_seconds=0.0;turns.station="";cue.update()
	expect(cue.turn_station.is_empty() and not cue.cue_marker.arc.visible,"Work not on a stand never shows the turn cue")
	turns.station="near";cue.update();game.paused=true;cue.update()
	expect(cue.turn_station.is_empty() and not cue.cue_marker.arc.visible,"Pause clears the turn cue")
	game.paused=false
	cue.cue_marker.turn_around(Vector3.UP,Vector3.ZERO,AABB(Vector3(-.1,-.1,-.1),Vector3(.2,.2,.2)),1.0)
	cue.cue_marker.point_at(AABB(Vector3(0,0,-5),Vector3.ONE))
	expect(cue.cue_marker.arc.visible,"Pointing the cone leaves the turn arc alone")
	cue.cue_marker.clear()
	expect(not cue.cue_marker.arc.visible,"Clearing the marker hides the arc too")
