class_name CraneParticipant
extends WorkshopEquipment
## Equipment the service crane talks to. A crane task names its participants by
## role: a receiver (guided_receiver) takes the load at its own connection; a
## station (receiver_equipment/source_equipment) holds a load on a support; a
## rig adapter (rig_adapter) shapes the rig over the load. One machine may play
## several roles. Every default describes the crane's own behaviour when that
## participant adds nothing, so the crane calls these directly.
## True while the receiver owns the seated load.
var active: bool = false
## Authored receiver/rig configuration, read by the crane's rig hooks.
var spec: Dictionary = {}
## Optional deployed-rig fraction used by adjustable adapters.
var rig: float = 0.0
## Station collision bodies the crane's sweeps treat as mating surfaces.
var hardware: Array[RID] = []

func _crane() -> Node:return game.equipment.get_equipment("service_crane")

# Receiver role.
## Take ownership at the exact receiving contact pose, or return an error.
func accept() -> String:return "Wrong spot"
## True when the crane may release its ends.
func secured(_state: Dictionary = {}, _model: AssemblyModel = null) -> bool:return false
## True when independent structural retention is complete.
func retained(_state: Dictionary = {}, _model: AssemblyModel = null) -> bool:return false
## Reject lowering/travel before receiver prerequisites are satisfied. Stations
## name the support they receive on as `destination`.
func receiving_error(_uid: String = "", _destination: String = "") -> String:return "Wrong spot"
## Reject attaching/detaching one crane end when support would be unsafe.
func rig_error(_action: String, _point: String) -> String:return Refusal.MAGNETS_STAY
## Reject raising the crane at this connection.
func departure_error() -> String:return Refusal.MAGNETS_STAY
## Called before an allowed receiver departure.
func depart() -> void:pass
## Seated load pose while active, independent of the travelling crane.
func load_pose() -> Transform3D:return Transform3D.IDENTITY
## Crane beam pose at the receiving connection.
func beam_pose() -> Transform3D:return Transform3D.IDENTITY
## Observe end changes after the crane refreshes its rig.
func rig_changed() -> void:pass
## Check a crane snapshot against this receiver's support requirements.
func validate_crane(_crane_state: Dictionary, _model: AssemblyModel, _state: Dictionary = {}) -> Array[String]:return []

# Station role.
## Whether this support holds `uid` securely enough for the crane to let go.
func support_secured(_uid: String = "", _model: AssemblyModel = null, _state: Dictionary = {}) -> bool:return true
## What is to be done next before this support holds `uid`, as the magnets' refusal; "" leaves them their own words.
func retention_error(_uid: String = "") -> String:return ""
## Whether seating `uid` here already holds it, so the crane may let go
## before the support's retention is closed (the hip on its gantry bearings).
func seat_holds(_uid: String = "") -> bool:return false
## Why the crane may not lift `uid` off this station again.
func reacquire_error(_uid: String = "") -> String:return ""
## Why the crane may not lift `uid` from this source station.
func source_error(_uid: String = "") -> String:return ""
## Why the crane may not lift `uid` off this source station now, asked only as a
## lift begins: what stands in the station's way, not whether the load is ready.
func lift_error(_uid: String = "") -> String:return ""
## Why a magnetic connector may not leave `uid` on this source station.
func release_error(_uid: String = "") -> String:return ""
## Follow the crane taking (`value` 1) or giving (0) the load's weight.
## What a load may touch while it leaves this station straight up.
func source_rests() -> Array[RID]:return hardware
func source_contact(_value: float, _uid: String = "") -> String:return ""

# Rig adapter role: defaults are the crane's own rig geometry.
## Rig bodies over a load at `frame`, for sweeps and gantry clearance.
func rig_solids(frame: Transform3D, _amount: float = 0.0) -> Array[Dictionary]:return _crane().rig_solids(frame)
## Crane beam pose over a load at `frame`.
func beam_for_load(frame: Transform3D) -> Transform3D:return _crane().default_beam_for_load(frame)
## Magnetic connector pose at lifting point `index` of a load at `frame`.
func end_transform(frame: Transform3D, index: int) -> Transform3D:return _crane().default_end_transform(frame,index)
## Cable contact at lifting point `index` of a load at `frame`.
func cable_position(frame: Transform3D, index: int) -> Vector3:return _crane().default_cable_position(frame,index)
## Shapes that travel with the load, in its frame.
func transport_shapes() -> Array[Dictionary]:return []
## What is drawn on the load but by this equipment, as [mesh, its pose in the load's frame].
func lifted_visuals() -> Array:return []
## Bodies the loaded sweep between two poses ignores.
func sweep_exclusions(_from: Transform3D, _to: Transform3D) -> Array[RID]:return []
## Follow a crane refresh.
func refresh_rig() -> void:pass
## Its own motion run out, for a supplied crane.
func settle() -> void:pass
## What hangs from the empty spreader, as {"shape", "transform"} from the beam, for the platform's sweep.
func hanging() -> Array[Dictionary]:return []
## Empty adapters which surround their load must centre above it before
## entering. Only the registered stroke may touch its mating surfaces.
func raised_target() -> Variant:return null
func dock_height() -> float:return 0.0
func empty_contacts(_from: Transform3D, _to: Transform3D) -> Array[RID]:return []
func engagement_error() -> String:return ""
func flight_error(_from: Transform3D, _to: Transform3D) -> String:return ""
## Why the emptied hook may not rise off its load yet.
func empty_hook_error() -> String:return ""
## Where a carried load is wanted before its landing (turned over in the air), or null, and whether
## it can be turned where it is.
func turning_target() -> Variant:return null
func turn_ready() -> bool:return false
## Whether the manual's `row` asks for the crane up off what its trip `task` put down, and still does.
func wants_raised(_row: Dictionary, _task: String, _id: String) -> bool:return false
## request/action_error and capture/validate/apply inherit equipment's safe defaults.
