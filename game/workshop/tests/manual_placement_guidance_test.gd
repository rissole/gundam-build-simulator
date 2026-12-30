extends "res://tests/kit/harness.gd"
## Held-part destination selection, and the unstarted build's own cue, against
## a stub manual and build. No workshop
## construction, walked acceptance or rendered review.
const Guidance = preload("res://scripts/manual_placement_guidance.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
class Progress extends RefCounted:
	var current=0
	var ticked=[]
	var locked=false
	var definition={"objectives":[{"op":"fit","slots":["bolt_a","bolt_b","pin"]},{"op":"seat","slot":"arm"},{"op":"seat","slot":"arm","via":{"machine":"crane","command":"lower"}}]}
	func tracked() -> Dictionary:return {"owner":"frame","page":0,"definition":definition}
	func status(_owner: String,_page: int) -> String:return "locked" if locked else "ready"
	func evaluation(_owner: String,_page: int) -> Dictionary:return {"current":current,"ticked":ticked}
class Model extends RefCounted:
	var assemblies={"frame":{"definition":"frame","slots":{"bolt_a":"","bolt_b":"","pin":"","arm":""}},"arm":{"definition":"arm","location":"loose","slots":{}}}
	var items={"b1":{"kind":"bolt","location":"pocket"},"p1":{"kind":"pin","location":"pocket"}}
	var blocked: Array=[]
	var slots={"bolt_a":{"accepts":"bolt","pose_source":"bolt"},"bolt_b":{"accepts":"bolt","pose_source":"bolt"},"pin":{"accepts":"pin","pose_source":"pin"},"arm":{"assembly":"arm"}}
	var pockets: Array[String]=["","","",""]
	var selected_pocket=0
	var held=""
	var prepared=true
	var definitions={"assemblies":{"arm":{},"frame":{}},"parts":{"bolt":{"carry_class":"pocket"},"nut":{"carry_class":"pocket"},"pin":{"carry_class":"hand"}}}
	func slot_definition(_owner: String,sid: String) -> Dictionary:return slots[sid]
	func placement_error(_owner: String,sid: String,_what: String) -> String:return "Blocked" if sid in blocked else ""
	func held_item() -> String:return held
	func hands_occupied() -> bool:return not held.is_empty() or assemblies.values().any(func(build):return build.get("location","")=="held")
	func find_item(kind: String,location: String) -> String:
		for uid in items:
			if items[uid].kind==kind and items[uid].location==location:return uid
		return ""
	func count_at(kind: String,location: String) -> int:return items.values().filter(func(item):return item.kind==kind and item.location==location).size()
	func milestone(_owner: String,_name: String) -> bool:return prepared
	## The stub's own items, moved without an index to keep.
	func put(uid: String,location: String) -> void:items[uid]["location"]=location
class Components extends RefCounted:
	var source: Dictionary
	func preview_mesh(key: String) -> Mesh:return source[key].mesh
	var model: Model
	var uid=""
	## The held part's place on its shelf, and the held build's home.
	var shelf: MeshInstance3D
	var home: Variant
	func shelf_place(_uid: String) -> Dictionary:return {"mesh":shelf.mesh,"at":shelf.global_transform} if shelf!=null else {}
	func home_full(_build: String) -> bool:return false
	func set_down_pose(_build: String) -> Variant:return home
	func selected_uid(_kind: String) -> String:return uid
	func placement_error(owner: String,sid: String,item: String) -> String:return model.placement_error(owner,sid,item)
	func slot_point(_owner: String,sid: String) -> Vector3:return Components.at(sid)
	## "m0" on: a row of many.
	static func at(sid: String) -> Vector3:
		if sid.begins_with("m"):return Vector3(int(sid.trim_prefix("m"))*.1,-3,0)
		return Vector3(1 if sid=="bolt_a" else 2,0,0)
	func receiving_bodies(_owner: String,sid: String) -> Array:return [sid]
	func service_access(_owner: String,_sid: String) -> bool:return false
	func drawer_of(_owner: String) -> Node3D:return null
	func sight_depth(_owner: String,_sid: String) -> float:return .065
## The sightlines to the places, set by hand.
class Sight extends RefCounted:
	var covered=[]
	var looks:=0
	func can_see(_point: Vector3,allowed: Array,_body_hit: bool,_depth: float) -> bool:
		looks+=1
		return not allowed[0] in covered
	## No floor to be led over here: floor_way_test has that.
	func on_foot() -> bool:return false
## The work's sightlines and the way round (work_stands.gd), set by hand.
class Stands extends Node:
	var station="near"
	var hidden={}
	var angle=1.0
	var offered={}
	func hold_of(owner: String) -> String:return station if owner=="frame" else ""
	func places(list: Array) -> Array:return list.map(func(p):return {"owner":p.owner,"sid":p.sid,"point":Vector3.ZERO})
	func seen(found: Dictionary) -> bool:return not hidden.get(found.sid,false)
	func offer() -> Dictionary:return offered
	func last_offer() -> Dictionary:return offered
	func shown_instead() -> Dictionary:return {}
	func turning() -> String:return station if held else ""
	func way_round(at: String,_found: Array) -> Dictionary:return {"station":at,"axis":Vector3.UP*signf(angle),"angle":absf(angle)}
	var held=false
	func arrow_on(owner: String,sid: String,_point: Vector3,_depth := .065) -> String:
		if hold_of(owner).is_empty() or not hidden.get(sid,false):return "place"
		return "" if held else "work"
	func mark_work(marker: Node3D,_owner: String,by: String) -> void:marker.mark(Vector3(0,0,-2),AABB(),Transform3D.IDENTITY,by)
	func point_way(marker: Node3D,way: Dictionary) -> void:marker.turn_around(Vector3.DOWN,Vector3(0,0,-2),.5,-way.axis.y)
class Registry extends RefCounted:
	var stands: Node
	func get_equipment(id: String) -> Node:return stands if id=="work_stands" else null
class Runtime extends RefCounted:
	var piece: MeshInstance3D
	func descendants(_owner: String) -> Array:return []
	func definition(_owner: String) -> Dictionary:return {}
	func visual_pieces(_owner: String) -> Array:return [{"visual":piece,"transform":Transform3D.IDENTITY}]
	func mount_pose(_owner: String,_sid: String,_child: String) -> Transform3D:return Transform3D(Basis.IDENTITY,Vector3(0,2,0))
class World extends Node3D:
	const SNAP_READY_COLOR=Color(0.35,1.0,0.73,0.40)
	const SNAP_DISTANT_COLOR=Color(1.0,0.78,0.12,0.55)
	const REACH=2.35
	const SNAP_DISCOVERY_RANGE=6.0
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
	var ghost_material:=StandardMaterial3D.new()
	var camera: Camera3D
	var bodies={}
	var stations={}
	var builds={}
	var bins={}
	var loose={}
	var targeting: RefCounted
	var equipment: RefCounted = Registry.new()
	func held_build() -> String:return held
	func interactable_assembly(owner: String) -> bool:return owner=="frame"
	func slot_pose(_owner: String,sid: String) -> Transform3D:return Transform3D(Basis.IDENTITY,Components.at(sid))
	func assembly_node(_owner: String) -> Node3D:return self
	func mount_point(_sid: String,_owner: String,_child: String) -> Vector3:return Vector3(0,2,0)
var game: World
func _initialize() -> void:run.call_deferred()

func sids(cue) -> Array:return cue.placements().map(func(p):return p.sid)
func shown(cue) -> int:return cue.component_ghosts.filter(func(g):return g.visible).size()
## Positive when the arrowhead lies the positive way round the stand from the eye.
func lead(cue) -> float:
	var pivot: Vector3=game.stations.near.global_position
	var to_eye: Vector3=game.camera.global_position-pivot;to_eye.y=0
	var to_head: Vector3=cue.cue_marker.arc_line[-1]-pivot;to_head.y=0
	return to_eye.cross(to_head).y

func run() -> void:
	game=World.new();root.add_child(game)
	game.components.model=game.model
	game.components.source=game.source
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
	game.camera.position=Vector3(3,0,10);cue.update()
	expect(cue.cue_marker.marker.visible and cue.cue_marker.pointed==Vector3(2,0,0),"From afar, the cone points at the nearest destination itself, not between them")
	var near_size: Vector2=cue.cue_marker.marker.covers().size
	game.camera.position=Vector3(3,0,20);cue.update()
	expect(cue.cue_marker.marker.covers().size.is_equal_approx(near_size) and near_size.y>30,"The arrow keeps its size on screen at any distance: "+str(near_size))
	expect(not cue.cue_marker.edge_arrow.visible,"No edge arrow while the destination is on screen")
	game.camera.position=Vector3(1.5,0,-10);cue.update()
	var screen: Rect2=cue.cue_marker.edge_arrow.get_viewport().get_visible_rect()
	expect(cue.cue_marker.edge_arrow.visible and is_equal_approx(cue.cue_marker.edge_arrow.rotation,0.0) and cue.cue_marker.edge_arrow.position.y<screen.end.y*(1.0-Marker.EDGE_BOTTOM_SHARE),"Straight behind, the edge arrow points to a side, clear of the pocket bar")
	game.camera.position=Vector3(-8,0,-10);cue.update()
	expect(cue.cue_marker.edge_arrow.visible and is_equal_approx(cue.cue_marker.edge_arrow.rotation,0.0),"Behind and to one side, the edge arrow points the way to turn")
	one_place(cue)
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
	expect(cue.cue_marker.pointed==Vector3(2,0,0) and cue.cue_marker.marker.color==Marker.AMBER,"and the arrow stays on it, amber while a click would not fit it")
	var stood: Transform3D=game.camera.transform
	game.camera.transform=Transform3D(Basis.IDENTITY,Vector3(2,0,3))
	game.ghost_material.albedo_color=game.SNAP_READY_COLOR;cue.update()
	game.camera.transform=stood
	expect(cue.cue_marker.marker.color==Marker.READY and Color(game.SNAP_READY_COLOR,1)==Marker.READY,"green like its place once a click fits it")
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
	pickup_cue(cue)
	var passed=checks.all(func(check):return check.passed)
	print("MANUAL_PLACEMENT_GUIDANCE ","PASS" if passed else "FAIL"," ",checks.size()," checks")
	quit(0 if passed else 1)

func aim_of(bin: Node3D) -> Vector3:return preload("res://scripts/part_storage.gd").aim_point(bin)

## Where `at` shows on screen, in view heights from the top left.
func on_screen(at: Vector3) -> Vector2:
	return game.camera.unproject_position(at)/game.camera.get_viewport().get_visible_rect().size.y

## The arrow marks one place, up close too, clear of what is aimed at, and keeps to it
## (playtest 2026-12-29: it hung over the middle of four washers and went out in reach).
func one_place(cue) -> void:
	var marker: Control=cue.cue_marker.marker
	var tall: float=marker.get_viewport().get_visible_rect().size.y
	var bolt:=AABB(Vector3(-.02,-.02,-.02),Vector3(.04,.04,.04))
	var big: Mesh=game.source.bolt.mesh
	game.source.bolt.mesh=BoxMesh.new();game.source.bolt.mesh.size=bolt.size
	cue.cue_marker.bob_share=0.0
	for away in [4.0,2.0,1.0,.5]:
		for way in [Vector3(0,0,1),Vector3(.5,.7,.6),Vector3(0,.99,.1)]:
			game.camera.position=Vector3(2,0,0)+way.normalized()*away;game.camera.look_at(Vector3(2,0,0));cue.update()
			var aim:=on_screen(Vector3(2,0,0))
			var arrow: Rect2=marker.covers()
			var tip:=Vector2(arrow.get_center().x,arrow.end.y)/tall
			var edge: float=aim.y
			for corner in 8:edge=minf(edge,on_screen(Vector3(2,0,0)+bolt.get_endpoint(corner)).y)
			expect(marker.visible and cue.cue_marker.pointed==Vector3(2,0,0) and absf(tip.x-aim.x)<.002 and tip.y<edge+.002 and aim.y-tip.y<maxf(.03,(aim.y-edge)*1.4+.02) and arrow.size.y<tall*.08,"%.1f m off along %s: the arrow's tip is just clear of the 4 cm bolt, %.3f of the view from its middle (its edge %.3f)"%[away,way,aim.y-tip.y,aim.y-edge])
	cue.cue_marker.bob_share=Marker.MARKER_BOB
	# Shifting weight between two places as near: the arrow keeps to one.
	game.camera.rotation=Vector3.ZERO
	var marks: Array=[]
	for tick in 60:
		game.camera.position=Vector3(1.5+.2*sin(tick*.7),0,1.5);cue.update();marks.append(cue.cue_marker.pointed)
	expect(marks.all(func(at):return at==marks[0]),"Between two places about as near, the arrow keeps to one as the player shifts")
	game.camera.position=Vector3(.6,0,1.5);cue.update()
	expect(cue.cue_marker.pointed==Vector3(1,0,0),"Gone over to the other, it moves there")
	# The place near the top of the view, with no room for the arrow above it.
	game.camera.position=Vector3(1,0,2);game.camera.rotation.x=-.6;cue.update()
	var over: float=on_screen(Vector3(1,0,0)).y
	expect(over>0 and over<.08 and marker.visible and marker.covers().end.x/tall<on_screen(Vector3(1,0,0)).x and marker.covers().position.y>0,"At the top of the view (%.3f down) the arrow points from its left, whole on screen: %s"%[over,marker.covers()])
	game.camera.rotation.x=0
	# A nearer place out of sight gives way to one the player sees, once that has settled.
	var turns:=Sight.new();game.targeting=turns;turns.covered=["bolt_a"]
	cue._sight.clear();cue.update()
	expect(cue.cue_marker.pointed==Vector3(2,0,0),"The nearest place is behind the work: the arrow is on the next one in sight")
	turns.covered=["bolt_b"];turns.looks=0;cue.update()
	expect(cue.cue_marker.pointed==Vector3(2,0,0) and turns.looks<=cue.LOOKS_PER_FRAME,"A change of sight moves nothing at once, and a frame takes only a few looks (%d)"%turns.looks)
	cue.sight_settle_seconds=0.0;cue.update();cue.sight_settle_seconds=.4
	expect(cue.cue_marker.pointed==Vector3(1,0,0),"Settled, the arrow goes to the place in sight now: "+str(cue.cue_marker.pointed))
	turns.covered=["bolt_a","bolt_b"];cue._sight.clear();cue.update()
	expect(cue.cue_marker.pointed!=null,"None in sight: it still marks one")
	var plain: Color=game.ghost_material.albedo_color
	game.ghost_material.albedo_color=game.SNAP_READY_COLOR
	many_places(cue,turns)
	between_two(cue)
	game.ghost_material.albedo_color=plain
	game.targeting=null
	game.source.bolt.mesh=big

## Twenty alike (a turbine wheel's blades): 12 glow, and the one aimed at is always among
## those the arrow may mark. Their first looks are spread over frames too.
func many_places(cue, turns: Sight) -> void:
	var objective: Dictionary=game.manual_progress.definition.objectives[0]
	var before: Array=objective.slots
	objective.slots=range(20).map(func(n):return "m%d"%n)
	for sid in objective.slots:
		game.model.assemblies.frame.slots[sid]="";game.model.slots[sid]={"accepts":"bolt","pose_source":"bolt"}
	turns.covered=["m0","m1","m2"];cue._sight.clear();cue._marked.clear()
	game.camera.transform=Transform3D(Basis.IDENTITY,Vector3(0,-3,2))
	var most:=0;var places: Array=[]
	for frame in 8:
		turns.looks=0;cue.update();most=maxi(most,turns.looks)
		if places.is_empty() or places[-1]!=cue.cue_marker.pointed:places.append(cue.cue_marker.pointed)
	expect(most==cue.LOOKS_PER_FRAME,"Come up to 12 places at once, a frame still takes only %d looks (%d)"%[cue.LOOKS_PER_FRAME,most])
	expect(places.size()<=2 and places[-1]==Components.at("m3"),"and the arrow is soon on the nearest in sight, by one move at most: "+str(places))
	turns.covered=[]
	game.camera.position.x=1.7;game.target={"type":"component","owner":"frame","sid":"m17"};game.ghost.visible=true
	cue.update()
	expect(shown(cue)==12 and sids(cue).has("m17") and cue.cue_marker.pointed==Components.at("m17") and cue.cue_marker.marker.color==Marker.READY,"Aimed at the 18th of 20, the arrow is on it at once and green, with 12 others glowing")
	game.target={};game.ghost.visible=false;cue.update()
	expect(shown(cue)==13 and cue.cue_marker.pointed==Components.at("m17"),"Aimed away, it stays there and that place glows")
	objective.slots=before

## The aim midway between two alike hops from one to the other with every step
## (2026-12-29: 38 times on one walk up to the core's retainers).
func between_two(cue) -> void:
	game.camera.transform=Transform3D(Basis.IDENTITY,Vector3(1.5,0,2))
	game.ghost.visible=true;cue._marked.clear();cue.aim_settle_seconds=10.0
	var marks: Array=[]
	for frame in 20:
		game.target={"type":"component","owner":"frame","sid":["bolt_a","bolt_b"][frame%2]};cue.update()
		marks.append([cue.cue_marker.pointed,cue.cue_marker.marker.color])
	expect(marks.all(func(mark):return mark==[Vector3(1,0,0),Marker.READY]),"The aim hopping between two places moves neither the arrow nor its colour")
	cue.aim_settle_seconds=0.0;cue.update()
	expect(cue.cue_marker.pointed==Vector3(2,0,0),"It goes to the place the aim has stayed on")
	cue.aim_settle_seconds=10.0;game.camera.position.x=1.0;game.target.sid="bolt_a";cue.update()
	expect(cue.cue_marker.pointed==Vector3(1,0,0),"and at once to one aimed at straight")
	cue.aim_settle_seconds=0.15;game.target={};game.ghost.visible=false;cue.update()

## Destinations that all face away on a stand's work turn the cue to the stand.
func turn_cue(cue) -> void:
	game.builds={};game.model.assemblies.frame.slots.bolt_a="";game.components.uid="b1";game.camera.position=Vector3.ZERO
	var stands=Stands.new();game.add_child(stands)
	var registry=Registry.new();registry.stands=stands
	game.equipment=registry;cue.turn_settle_seconds=0.0;cue.turn_look_seconds=0.0
	cue.update()
	expect(cue.turn_way.is_empty() and not cue.cue_marker.arc.visible and cue.component_ghosts[0].material_override==cue.material,"Destinations in view keep their pulse, with no turn cue")
	stands.hidden={"bolt_a":true,"bolt_b":true};cue.update()
	expect(cue.turn_way.get("station","")=="near" and cue.cue_marker.arc.visible and shown(cue)==2 and cue.component_ghosts.slice(0,2).all(func(g):return g.material_override==cue.hidden_material),"When every destination faces away on its bench, the arc shows and they glow through the work")
	expect(cue.hidden_material.shader==cue.material.shader and cue.hidden_material.get_shader_parameter("dim_alpha")>=.4,"That glow is the same shader, never weak")
	var arc: Control=cue.cue_marker.arc
	expect(arc.color==Marker.AMBER and arc._layers.map(func(layer):return layer[1])==cue.cue_marker.marker._layers.map(func(layer):return layer[1]),"The arc is drawn as the arrow is: amber, a dark rim, a pale hairline")
	expect(arc._layers.all(func(layer):return not Geometry2D.triangulate_polygon(layer[0]).is_empty()),"in whole shapes")
	stands.held=true;cue.update()
	expect(arc.visible and not cue.cue_marker.marker.visible and not cue.cue_marker.edge_arrow.visible and cue.component_ghosts.slice(0,2).all(func(g):return g.visible and g.material_override==cue.hidden_material),"While holding R: the arc stays, alone, and the places still glow through")
	expect(lead(cue)>0,"The arrowhead leads the way round")
	stands.held=false;cue.update()
	stands.angle=-1.0;cue.update()
	expect(lead(cue)<0,"and the other way when that is shorter")
	stands.offered={"station":"near","axis":Vector3.UP,"angle":2.0};cue.update()
	expect(is_same(cue.turn_way,stands.offered) and lead(cue)>0,"The suggested turn is the way the arc shows")
	stands.offered={}
	cue.turn_settle_seconds=100000.0;stands.hidden={"bolt_a":false,"bolt_b":true};cue.update()
	expect(not cue.turn_way.is_empty() and cue.cue_marker.arc.visible,"A destination coming into view must stay in view a moment before the turn cue goes")
	cue.turn_settle_seconds=0.0;cue.update()
	expect(cue.turn_way.is_empty() and not cue.cue_marker.arc.visible and cue.component_ghosts[0].material_override==cue.material,"Once any destination is in view the arc goes and the pulse returns")
	stands.hidden={"bolt_a":true,"bolt_b":true};cue.update()
	cue.turn_settle_seconds=100000.0;game.camera.position=Vector3(1.5,0,10);cue.update()
	expect(cue.turn_way.is_empty() and not cue.cue_marker.arc.visible,"Out of range the turn cue goes at once")
	game.camera.position=Vector3.ZERO;cue.turn_settle_seconds=0.0;stands.station="";cue.update()
	expect(cue.turn_way.is_empty() and not cue.cue_marker.arc.visible,"Work not on a bench never shows the turn cue")
	stands.station="near";cue.update();game.paused=true;cue.update()
	expect(cue.turn_way.is_empty() and not cue.cue_marker.arc.visible,"Pause clears the turn cue")
	game.paused=false
	cue.cue_marker.turn_around(Vector3.UP,Vector3(0,0,-2),.2,1.0)
	cue.cue_marker.point_at(AABB(Vector3(0,0,-5),Vector3.ONE))
	expect(not cue.cue_marker.arc.visible and cue.cue_marker.marker.visible,"The arrow never stands beside the turn arc")
	cue.cue_marker.turn_around(Vector3.UP,Vector3(0,0,-2),.2,1.0)
	expect(cue.cue_marker.arc.visible and not cue.cue_marker.marker.visible and not cue.cue_marker.edge_arrow.visible,"Nor the turn arc beside the arrow")
	cue.cue_marker.clear()
	expect(not cue.cue_marker.arc.visible,"Clearing the marker hides the arc too")

## What is in the hands and goes nowhere now is put back before the next hand part is offered: its
## place on its shelf, or the build's home, glows and has the arrow; pocket parts still glow beside it.
func put_back_first(cue) -> void:
	game.equipment=Registry.new()
	var whole: Array=game.manual_progress.definition.objectives
	game.manual_progress.definition.objectives=[{"op":"fit","slots":["pin","bolt_a","bolt_b"]}]
	for i in 4:game.model.pockets[i]=""
	for uid in ["b1","b2"]:game.model.put(uid,"bin")
	game.model.items["n9"]={"kind":"other","location":"held"};game.model.definitions.parts["other"]={"carry_class":"hand"}
	game.model.held="n9";game.components.uid="n9";cue.update()
	expect("pin" in fetched(cue),"With no shelf of its own to go back to, the next part still glows")
	var shelf=MeshInstance3D.new();shelf.mesh=BoxMesh.new();game.add_child(shelf);shelf.position=Vector3(0,1,-9)
	game.components.shelf=shelf;cue.update()
	expect(cue.placements()==[{"home":"n9"}] and fetched(cue)==["bolt"] and shown(cue)==1,"Its own shelf glows and no other hand part does: %s %s"%[cue.placements(),fetched(cue)])
	game.camera.position=Vector3(0,1,-6);cue.update()
	expect(cue.cue_marker.pointed==shelf.position,"with the arrow, beside it")
	game.target={"action":"put:n9"};cue.update()
	expect(shown(cue)==0,"Aimed at, the green one takes over")
	game.model.assemblies["bench"]={"slots":{"spare":""},"location":"station:a"};game.model.slots["spare"]={"accepts":"other"}
	game.target={"type":"component","owner":"bench","sid":"spare"};cue.update()
	expect(cue.placements().is_empty() and shown(cue)==0,"Held at an open place for it on other work, it isn't sent back: %s"%[cue.placements()])
	game.model.assemblies.bench.slots.spare="full";cue.update()
	expect(cue.placements()==[{"home":"n9"}],"nor kept from its shelf by a filled one")
	game.model.assemblies.erase("bench");game.model.slots.erase("spare")
	game.target={};game.model.items.erase("n9");game.model.put("p1","held");game.model.held="p1";game.components.uid="p1";cue.update()
	expect(sids(cue)==["pin"],"The part the page asks for has its place")
	game.model.put("p1","bin");game.model.held="";game.components.uid=""
	game.held="arm";game.model.assemblies.arm.location="held";cue.update()
	expect("pin" in fetched(cue),"A build with no home free: the next part glows")
	game.components.home=Transform3D(Basis.IDENTITY,Vector3(0,1,-9));cue.update()
	expect(cue.placements()==[{"home":"arm","build":"arm"}] and fetched(cue)==["bolt"] and cue.assembly_ghost.visible and cue.assembly_ghost.global_position==Vector3(0,1,-9),"A build in the hands goes home first: %s %s"%[cue.placements(),fetched(cue)])
	game.held="";game.model.assemblies.arm.location="loose";game.components.home=null;game.components.shelf=null;game.equipment=Registry.new()
	game.manual_progress.definition.objectives=whole;cue.update()

## The kinds (or loose parts and builds) the trip fetches from, sorted.
func fetched(cue) -> Array:
	var names: Array=cue.sources.map(func(found):return str(found.get("bin",found.get("loose",found.get("build","")))))
	names.sort()
	return names
## The nodes the pickup glows are on, in the order of the cue's sources (trip
## order: the hand part first, then the pocket kinds).
func glowing(cue) -> Array:
	return cue.source_outlines.map(func(outline):return outline.focused).filter(func(node):return node!=null)

## With what the step's next stretch of hand work takes not all carried, the
## cue points at where to get it, in one trip (playtest 2026-12-23): every short
## pocket kind and one hand part glow at once, the marker over the nearest.
## Here a bolt is a pocket part and the pin a hand part.
func pickup_cue(cue) -> void:
	game.targeting=null;game.equipment=Registry.new();game.builds={};game.held=""
	game.manual_progress.current=0;game.components.uid=""
	game.model.assemblies.frame.slots.bolt_a="";game.model.assemblies.frame.slots.bolt_b="";game.model.assemblies.frame.slots.pin=""
	game.model.items={"b1":{"kind":"bolt","location":"bin"},"b2":{"kind":"bolt","location":"bin"},"p1":{"kind":"pin","location":"bin"}}
	for kind in ["bolt","pin","nut"]:
		var bin=StaticBody3D.new();game.add_child(bin);game.bins[kind]=bin
		var face=MeshInstance3D.new();face.mesh=BoxMesh.new();face.mesh.size=Vector3(.4,.3,.5);bin.add_child(face)
	game.bins.bolt.position=Vector3(10,0,0);game.bins.pin.position=Vector3(-10,0,0);game.bins.nut.position=Vector3(0,0,12)
	game.camera.position=Vector3(6,1,0);cue.update()
	expect(fetched(cue)==["bolt","pin"] and cue.source.get("bin","")=="bolt" and cue.source.node==game.bins.bolt and cue.placements().is_empty(),"Empty hands: every bin stocking a part of the trip is a source; the cue's is the nearest")
	expect(glowing(cue)==[game.bins.pin,game.bins.bolt],"Both bins glow at once, as cued controls do, in trip order")
	expect(cue.cue_marker.pointed==aim_of(game.bins.bolt),"From afar, the marker points at the nearest bin, not between them")
	game.camera.position=Vector3(5.7,1,0);cue.update()
	expect(cue.source.get("bin","")=="bolt","A step on the spot leaves it there")
	game.camera.position=Vector3(-6,1,0);cue.update()
	expect(cue.source.get("bin","")=="pin" and glowing(cue)==[game.bins.pin,game.bins.bolt],"The cone follows the nearest; both still glow, each keeping its glow as the player moves")
	game.model.put("p1","installed");cue.update()
	expect(fetched(cue)==["bolt"],"An empty bin is never cued")
	game.model.slots.pin["requires"]=["bolt_a"];game.model.put("p1","bin");cue.update()
	expect(fetched(cue)==["bolt"],"A hand part whose connection waits on another is not fetched yet: no pocket part comes out while the hands are full")
	game.model.slots.pin.erase("requires")
	# A pocket part behind another connection of the trip (a screw behind its washer).
	game.model.slots["nut"]={"accepts":"nut","pose_source":"bolt","requires":["bolt_a"]};game.model.assemblies.frame.slots["nut"]=""
	game.model.items["n1"]={"kind":"nut","location":"bin"}
	var objectives: Array=game.manual_progress.definition.objectives
	objectives[0].slots.append("nut");cue.update()
	expect(fetched(cue)==["bolt","nut","pin"] and glowing(cue).size()==3,"A pocket part whose connection waits on another of the trip comes on the same trip")
	# The trip ends at the page's next machine objective, unless its state is already right.
	var page: Array=objectives.duplicate()
	game.manual_progress.definition.objectives=[{"op":"fit","slots":["bolt_a","bolt_b"]},{"op":"operate","machine":"crane","command":"lower"},{"op":"fit","slots":["pin","nut"]}]
	cue.update()
	expect(fetched(cue)==["bolt"],"The trip stops at a machine objective still to do")
	game.manual_progress.ticked=[false,true,false];cue.update()
	expect(fetched(cue)==["bolt","nut"],"A machine state already right is no step between; a later objective's hand part waits for its turn")
	game.manual_progress.definition.objectives=page;game.manual_progress.ticked=[]
	var part=RigidBody3D.new();game.add_child(part);part.position=Vector3(-4,0,0)
	var mesh=MeshInstance3D.new();mesh.mesh=BoxMesh.new();part.add_child(mesh)
	game.model.items["b3"]={"kind":"bolt","location":"loose"};game.loose={"b3":part};cue.update()
	expect(fetched(cue)==["b3","nut","pin"],"A loose part nearer than its bin is that kind's source")
	game.loose={};game.model.items.erase("b3");part.queue_free()
	game.target={"type":"bin","kind":"pin"};cue.update()
	expect(cue.source.get("bin","")=="pin" and not game.bins.pin in glowing(cue) and cue.cue_marker.pointed==aim_of(game.bins.pin) and game.bins.bolt in glowing(cue),"Aiming at a cued bin hands over to its pickup outline, the marker on it; the trip's other bins keep glowing")
	game.target={}
	game.model.put("b1","pocket");game.model.pockets[2]="bolt";cue.update()
	expect(fetched(cue)==["bolt","nut","pin"],"A stack short of what the trip fits is topped up on the same trip")
	game.model.put("b2","pocket");cue.update()
	expect(fetched(cue)==["nut","pin"],"A kind stops glowing once the pocket holds all the trip fits")
	game.model.put("n1","pocket");game.model.pockets[1]="nut";cue.update()
	expect(fetched(cue)==["pin"],"Every pocket kind carried: only the hand part is left")
	game.model.put("p1","held");game.model.held="p1";game.components.uid="p1";cue.update()
	expect(cue.sources.is_empty() and cue.source.is_empty() and sids(cue)==["pin"] and shown(cue)==1,"Carrying everything, the cue moves to the destinations")
	game.model.blocked=["bolt_a","bolt_b","pin"];cue.update()
	expect(cue.sources.is_empty(),"A held part the objective takes is never fetched again, even where its seat refuses it now")
	game.model.blocked=[];game.model.put("p1","bin");game.model.held="";game.components.uid=""
	# Pockets full: taking a new kind swaps out the selected stack.
	for uid in ["b1","b2","n1"]:game.model.put(uid,"bin")
	for i in 4:game.model.pockets[i]=["x","y","z","w"][i]
	game.model.selected_pocket=0;cue.update()
	expect(fetched(cue)==["bolt","pin"],"With every pocket full, one new kind comes, swapping out the selected stack")
	game.model.pockets[0]="bolt";game.model.put("b1","pocket");game.model.put("b2","pocket");cue.update()
	expect(fetched(cue)==["pin"],"but never in place of a stack of the trip that ranks above it (one that could go in now)")
	# A hand part and two pocket kinds behind it, one free pocket: the second
	# kind would swap out the first, so it waits for a later trip.
	for sid in ["bolt_a","bolt_b","nut"]:game.model.slots[sid]["requires"]=["pin"]
	for i in 4:game.model.pockets[i]=["x","y","z",""][i]
	for uid in ["b1","b2"]:game.model.put(uid,"bin")
	game.model.selected_pocket=0;cue.update()
	expect(fetched(cue)==["bolt","pin"],"One free pocket: the trip's first pocket kind comes, with the hand part")
	game.model.put("b1","pocket");game.model.put("b2","pocket");game.model.pockets[3]="bolt";game.model.selected_pocket=3;cue.update()
	expect(fetched(cue)==["pin"],"Taken, the second pocket kind is not cued: it would swap out the first, and they would keep swapping")
	game.model.put("p1","held");game.model.held="p1";game.components.uid="p1";cue.update()
	expect(cue.sources.is_empty() and sids(cue)==["pin"] and shown(cue)==1,"Once the hand part is held, its destination shows")
	game.model.put("p1","bin");game.model.held="";game.components.uid=""
	for sid in ["bolt_a","bolt_b"]:game.model.slots[sid].erase("requires")
	game.model.slots.nut["requires"]=["bolt_a"]
	put_back_first(cue)
	# Every pocket full, the selected stack a later objective's that could go in
	# now: the current objective's new kind still comes.
	var whole: Array=game.manual_progress.definition.objectives
	game.manual_progress.definition.objectives=[{"op":"fit","slots":["bolt_a","bolt_b"]},{"op":"fit","slots":["nut"]}]
	game.model.slots.nut.erase("requires")
	for uid in ["b1","b2"]:game.model.put(uid,"bin")
	game.model.put("n1","pocket");game.model.pockets[3]="nut";cue.update()
	expect(fetched(cue)==["bolt"],"The current objective's new kind may swap out a later objective's stack")
	game.manual_progress.definition.objectives=whole;game.model.put("n1","bin")
	for i in 4:game.model.pockets[i]=""
	for uid in ["b1","b2"]:game.model.put(uid,"bin")
	objectives[0].slots.erase("nut");game.model.slots.erase("nut");game.model.assemblies.frame.slots.erase("nut");game.model.items.erase("n1")
	game.manual_progress.current=1;game.model.assemblies.arm.location="loose";game.builds={"arm":{}};game.model.slots.arm["milestone"]="prepared"
	var arm_body=Node3D.new();game.add_child(arm_body);arm_body.position=Vector3(0,0,-8);game.bodies.arm=arm_body
	cue.update()
	expect(cue.source.get("build","")=="arm" and cue.assembly_ghost.visible and cue.source.point==Vector3(0,0,-8),"A build the objective mounts is the source and glows where it lies")
	game.model.prepared=false;cue.update()
	expect(cue.source.is_empty(),"An unprepared build is not fetched")
	game.model.prepared=true;game.model.assemblies.arm.location="fixture";cue.update()
	expect(cue.source.is_empty(),"A build held by a fixture is not fetched")
	game.manual_progress.current=2;game.model.assemblies.arm.location="loose";cue.update()
	expect(cue.source.is_empty(),"Machine-guided seats rely on their control cues")
	game.manual_progress.current=0;game.manual_progress.locked=true;cue.update()
	expect(cue.source.is_empty(),"A locked step fetches nothing")
	game.manual_progress.locked=false
	game.model.slots.arm.erase("milestone")
