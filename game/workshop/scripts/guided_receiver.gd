class_name CraneParticipant
extends WorkshopEquipment
## Equipment the service crane talks to. A crane task names its participants by
## role: a receiver (guided_receiver) takes the load at its own connection; a
## station (receiver_equipment/source_equipment) holds a load on a support; a
## rig adapter (rig_adapter) shapes the rig over the load; a crossing
## (crossing_equipment) stands under the route. One machine may play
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
func accept() -> String:return "Land the load at its own work place."
## True when the crane may release its ends.
func secured(_state: Dictionary = {}, _model: AssemblyModel = null) -> bool:return false
## True when independent structural retention is complete.
func retained(_state: Dictionary = {}, _model: AssemblyModel = null) -> bool:return false
## Reject lowering/travel before receiver prerequisites are satisfied. Stations
## name the support they receive on as `destination`.
func receiving_error(_uid: String = "", _destination: String = "") -> String:return "Land the load at its own work place."
## Reject attaching/detaching one crane end when support would be unsafe.
func rig_error(_action: String, _point: String) -> String:return "Keep the magnetic connectors on here."
## Reject raising the crane at this connection.
func departure_error() -> String:return "Keep the crane attached here."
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
## Crossing role: why `uid`'s trip may not start over this machine as it stands.
func crossing_error(_uid: String = "") -> String:return ""
## Follow the crane taking (`value` 1) or giving (0) the load's weight.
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
## Bodies the loaded sweep between two poses ignores.
func sweep_exclusions(_from: Transform3D, _to: Transform3D) -> Array[RID]:return []
## Follow a crane refresh.
func refresh_rig() -> void:pass
## request/action_error and capture/validate/apply inherit equipment's safe defaults.
