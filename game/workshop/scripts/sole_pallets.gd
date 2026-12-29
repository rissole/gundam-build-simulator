extends CraneParticipant
## Sole pallets #1 and #2 (leg holder Revision 3.3): one type, a plate under
## the six sole pads with lug pins for the tailstock fork and four lift lugs
## for the crane's four-leg spreader. Where each pallet is follows from the
## model and the tailstock; nothing is saved (`derived`):
## - leg_cradle.gd draws the pallet on the foot rig or the fork (`rig_pallet`);
## - this draws pallet #2 under the right foot in its store and on the crane,
##   and shows pallet #1's model body (the `empty_pallet` crane load, its only
##   trip alone) on the crane and on its rest beside the right-foot store.
## It is the rig adapter of both pallet trips (right_foot, empty_pallet) and
## the receiving station of the pallet rest.
const Layout = preload("res://scripts/hangar_layout.gd")
const Look = preload("res://scripts/sole_pallet_look.gd")
const PALLET = "sole_pallet"
const RIGHT_FOOT = "right_foot"
const ON_RIG = "support:foot_rig_pallet"
const ON_REST = "support:pallet_rest"
const ON_CRANE = "support:crane_rigging"
const STORE = "support:right_foot_store"
## The six rows of the design's pallet table, by where pallets #1 and #2 are.
const ROWS = [["foot rig","store"],["fork","store"],["foot rig","store"],["rest","store"],["rest","foot rig"],["rest","fork"]]
var layout: Node3D
var pallet_body: CollisionObject3D
## Pallet #2 off the rig: {visual, body, shape, local, size} in its sole frame.
var pieces: Array[Dictionary] = []
## The right foot's root to its sole frame (the pallet's top-face datum).
var root_to_sole := Transform3D.IDENTITY
var rest_pose := Transform3D.IDENTITY
var store_rids: Array[RID] = []
## The store stand's braces: solids to walk round, never part of the load's
## own support. A crane trip sweeps against them like the masts.
var brace_rids: Array[RID] = []
var _shapes: Array[Dictionary] = []
## Last drawn pallet #2 frame and rig pallet, so idle refreshes change nothing.
var _frame: Variant = null
var _rig: int = -1

func setup(workshop: Node3D, scene_layout: Node3D) -> void:
	game=workshop;layout=scene_layout;equipment_id="sole_pallets"
	var data: Dictionary=Layout.layout()
	spec=data.crane.tasks.empty_pallet
	root_to_sole=Transform3D(Basis.IDENTITY,-AssemblyRuntime.vec(data.foot_carrier.root_offset))
	rest_pose=Layout.authored_pose(spec.receiver_pose)
	var blockout=layout.blockout
	var rest_pads: Array=[];var store_masts: Array=[];var store_pads: Array=[]
	for id in blockout.pieces:
		var piece: Dictionary=blockout.pieces[id]
		if not piece.has("body"):continue
		if str(id).begins_with("pallet_rest_pad_"):hardware.append(piece.body.get_rid());rest_pads.append(piece.spec)
		elif str(id).begins_with("right_foot_store_pad_"):store_rids.append(piece.body.get_rid());store_pads.append(piece.spec)
		elif str(id).begins_with("right_foot_store_mast_"):store_masts.append(piece.spec)
		else:continue
		# The blockout boxes stay as the solids; the frames below are what is drawn.
		piece.visual.visible=false
	for body in Look.rest(self,rest_pads,data.workshop.pallet_rest_rails):hardware.append(body.get_rid())
	for body in Look.store(self,store_masts,store_pads):brace_rids.append(body.get_rid())
	# Every pallet is drawn as one mesh (sole_pallet_look.gd) riding its plain
	# boxes, which stay as its pose, visibility and collision.
	var records: Array=layout.cradle.pallet_records(Transform3D.IDENTITY)
	for record in records:
		var visual:=MeshInstance3D.new();visual.name="RightFoot"+str(record.id);add_child(visual)
		var body:=StaticBody3D.new();body.name=visual.name+"Collision";body.collision_layer=0;add_child(body)
		var shape:=CollisionShape3D.new();shape.shape=BoxShape3D.new();shape.shape.size=record.size;body.add_child(shape)
		pieces.append({"visual":visual,"body":body,"local":record.pose,"size":record.size})
		_shapes.append({"shape":shape.shape,"transform":root_to_sole*record.pose})
	Look.dress_scaled(pieces.map(func(piece):return piece.visual),pieces[0].visual,records[0],records)
	if game.runtime.nodes.has(PALLET):
		pallet_body=game.runtime.node(PALLET)
		Look.dress_body(pallet_body,records)
	# The pallet the leg rig draws on the foot rig or the Foot clamp.
	var rig_visuals: Array=records.map(func(record):return layout.cradle.pieces[record.id].visual)
	Look.dress_scaled(rig_visuals,rig_visuals[0],records[0],records)
	game.model.changed.connect(_model_changed)
	_connect_crane.call_deferred()
	_pose()

func _connect_crane() -> void:
	var crane=_crane()
	if crane!=null:crane.changed.connect(_pose)
	_model_changed()

func _model_changed() -> void:
	_pose()
	# The pallet on the foot rig appears or goes when the model changes which.
	var now: int=rig_pallet()
	if now==_rig:return
	_rig=now
	var rail=game.equipment.get_equipment("leg_rail")
	if rail!=null and rail.has_method("sync_pallet"):rail.sync_pallet()

# --- Derived state ------------------------------------------------------------

## Which pallet is on the foot rig or the fork: 1, 2, or 0 while the foot rig is
## bare (pallet #1 on the crane or its rest, the right foot still to come).
static func rig_pallet_of(model: AssemblyModel) -> int:
	if not model.assemblies.has(PALLET):return 1
	if model.assemblies[PALLET].location==ON_RIG:return 1
	var foot: Dictionary=model.assemblies[RIGHT_FOOT]
	return 2 if foot.location=="support:foot_carrier" or foot.parent=="right_leg" else 0
func rig_pallet() -> int:return rig_pallet_of(game.model)

## The design's pallet table row (0-5) for the model and the tailstock's saved
## state ("open", "engaged" or "hold"), or an error outside it. Rows 0 and 2
## put the pallets in the same places (T06 needs only the leg off the station);
## row 2 once the left leg is built and has taken its foot.
static func derived(model: AssemblyModel, tailstock: String) -> Dictionary:
	if not model.assemblies.has(PALLET):return {"row":-1}
	var first: String=model.assemblies[PALLET].location
	var foot: Dictionary=model.assemblies[RIGHT_FOOT]
	var latched: bool=tailstock not in ["open","lowered"]
	var foot_on_rig: bool=foot.location=="support:foot_carrier" or foot.parent=="right_leg"
	var foot_waiting: bool=foot.parent.is_empty() and foot.location in [STORE,ON_CRANE]
	var left_gone: bool=model.assemblies.foot.parent=="left_leg"
	if first not in [ON_RIG,ON_CRANE,ON_REST]:return {"error":"Sole pallet #1 is off its supports."}
	if first!=ON_REST and not foot_waiting:return {"error":"The right foot's pallet lands only once pallet #1 is on its rest."}
	if first!=ON_RIG and not left_gone:return {"error":"Pallet #1 leaves the foot rig only once the left foot is on its leg."}
	if first==ON_RIG:return {"row":1 if latched else (2 if left_gone and model.milestone("left_leg","structural_ready") else 0)}
	if first==ON_CRANE:return {"error":"The tailstock holds no pallet."} if latched else {"row":2}
	if latched:return {"row":5} if foot.parent=="right_leg" else {"error":"The tailstock holds no pallet."}
	return {"row":4 if foot_on_rig else 3}

static func errors(model: AssemblyModel, tailstock: String) -> Array[String]:
	var result: Dictionary=derived(model,tailstock)
	var found: Array[String]=[]
	if result.has("error"):found.append(str(result.error))
	return found

## Where each pallet is now: {"row", "pallet_1", "pallet_2"}.
func state() -> Dictionary:
	var rail=game.equipment.get_equipment("leg_rail")
	var result: Dictionary=derived(game.model,rail.capture().tailstock if rail!=null else "open")
	if result.get("row",-1)>=0:result.merge({"pallet_1":ROWS[result.row][0],"pallet_2":ROWS[result.row][1]})
	if game.model.assemblies.has(PALLET) and game.model.assemblies[PALLET].location==ON_CRANE:result.pallet_1="crane"
	if game.model.assemblies[RIGHT_FOOT].location==ON_CRANE:result.pallet_2="crane"
	return result

## Saves nothing; checks the derived table against the saved tailstock.
func validate(_data: Variant, candidate: AssemblyModel = null, world: Dictionary = {}) -> Array[String]:
	var model: AssemblyModel=game.model if candidate==null else candidate
	var peer: Variant=world.get("equipment",{}).get("leg_rail")
	var rail=game.equipment.get_equipment("leg_rail")
	var tail: String=str(peer.tailstock) if peer is Dictionary and peer.has("tailstock") else (rail.capture().tailstock if rail!=null else "open")
	return errors(model,tail)

# --- Drawing ------------------------------------------------------------------

func _pose() -> void:
	var foot: Dictionary=game.model.assemblies[RIGHT_FOOT]
	var shown: bool=foot.parent.is_empty() and foot.location in [STORE,ON_CRANE]
	var layer: int=PhysicsLayers.WORLD if shown and foot.location==STORE else 0
	var frame: Transform3D=game.runtime.node(RIGHT_FOOT).global_transform*root_to_sole
	var still: bool=_frame is Transform3D and _frame==frame and pieces[0].visual.visible==shown and pieces[0].body.collision_layer==layer
	_frame=frame
	if not still:_pose_right(frame,shown,layer)
	if pallet_body==null:return
	var location: String=game.model.assemblies[PALLET].location
	var off: bool=location!=ON_RIG
	if pallet_body.visible!=off:pallet_body.visible=off
	var body_layer: int=PhysicsLayers.ASSEMBLIES if off else 0
	if pallet_body.collision_layer!=body_layer:pallet_body.collision_layer=body_layer
	var pose: Variant=null
	if location==ON_REST:pose=rest_pose
	elif location==ON_RIG:
		var carrier=game.equipment.get_equipment("foot_carrier")
		if carrier!=null:pose=carrier.pallet_frame()
	if pose is Transform3D and not pallet_body.global_transform.is_equal_approx(pose):
		pallet_body.global_transform=pose
		pallet_body.force_update_transform();PhysicsServer3D.body_set_state(pallet_body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,pallet_body.global_transform)

func _pose_right(frame: Transform3D, shown: bool, layer: int) -> void:
	for piece in pieces:
		var visual: MeshInstance3D=piece.visual;var body: StaticBody3D=piece.body
		if visual.visible!=shown:visual.visible=shown
		if body.collision_layer!=layer:body.collision_layer=layer
		if not shown:continue
		var pose: Transform3D=frame*piece.local
		visual.global_transform=Transform3D(pose.basis*Basis.from_scale(piece.size),pose.origin)
		if body.global_transform!=pose:
			body.global_transform=pose
			body.force_update_transform();PhysicsServer3D.body_set_state(body.get_rid(),PhysicsServer3D.BODY_STATE_TRANSFORM,body.global_transform)

## Pallet #2's bodies (solid only in the store).
func right_rids() -> Array[RID]:
	var result: Array[RID]=[]
	for piece in pieces:result.append(piece.body.get_rid())
	return result

# --- Rig adapter (four-leg spreader on the lift lugs) -------------------------

func _lifting_right_foot() -> bool:
	var crane=_crane()
	return crane!=null and crane.uid==RIGHT_FOOT

## Pallet #2 travels under the right foot: its plate and lugs ride the load.
func transport_shapes() -> Array[Dictionary]:
	return _shapes if _lifting_right_foot() else []

func lifted_visuals() -> Array:
	if not _lifting_right_foot():return []
	var home: Transform3D=_crane().load_body.global_transform.affine_inverse()
	return pieces.map(func(piece):return [piece.visual.mesh,home*piece.visual.global_transform])

## The pallet's own supports where it is lifted from: the store stand under
## pallet #2, and the foot rig's pallet (still solid until the hook takes it)
## under pallet #1's model body.
func sweep_exclusions(_from: Transform3D, _to: Transform3D) -> Array[RID]:
	var result: Array[RID]=[]
	if _lifting_right_foot():
		result.append_array(right_rids());result.append_array(store_rids)
	else:result.append_array(layout.cradle.pallet_rids())
	return result

func refresh_rig() -> void:_pose()

# --- Pallet rest (receiving station of the empty_pallet trip) ------------------

func receiving_error(uid: String = "", _destination: String = "") -> String:
	if uid!=PALLET:return Refusal.WRONG_LOAD
	var occupant: String=game.model.support_occupant("pallet_rest")
	return "" if occupant.is_empty() or occupant==uid else game.model.occupied_error("pallet_rest")

func seat_holds(_uid: String = "") -> bool:return true
