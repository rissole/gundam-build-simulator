extends RefCounted
## The leg rig's interlock table (design/game/leg-holder-and-gantry-grip.md,
## "Controls, interlocks and ghosts"): which conditions each control needs.
## Conditions are evaluated against the rail; peer facts (front open, hip
## secured, braces, the foot rig) are direct queries. The tailstock, headstock,
## clamps and gallery strokes have their own refusals in the rail. Players know
## the tailstock as the foot clamp, the headstock as the hip clamp, the
## galleries as walkways and the bogie as the leg cart; refusals use those names.

## Per action, the condition names it needs in order. A dictionary picks a list
## by whether the holder carries a leg with structure on it (`loaded`) or the
## active leg is mounted and gripped at the dock (`engaged`). Empty-holder rule:
## every holder move with nothing carried needs release 5.
const ACTIONS = {
	"lift+":["at_build","heads_gripping","clamps_released","braced","foot_rig_clear"],
	"lift-":["at_build","heads_gripping","neutral_roll"],
	# What the lift waits for comes before it: raised, all of that holds.
	"roll+":["at_build","heads_gripping","clamps_released","braced","foot_rig_clear","raised","galleries_not_high"],
	"roll-":["at_build","heads_gripping","clamps_released","braced","foot_rig_clear","raised","galleries_not_high"],
	# An unbuilt leg never leaves the station (the tailstock holds its pallet from
	# S03 to D01): after the braces, "complete" names that before the heads do.
	"lever":{"when":"loaded","yes":["on","turnover","braced","complete","heads_parked","foot_rig_clear","clamps_closed"],"no":["on","turnover","heads_parked","empty_released"]},
	"travel+":{"when":"loaded","yes":["at_hip","flat","braced","complete","heads_parked","strongback_stow","ride_stow","clamps_closed"],"no":["at_hip","flat","heads_parked","strongback_stow","ride_stow","empty_released"]},
	"travel-":{"when":"loaded","yes":["at_hip","flat","heads_parked","strongback_stow","ride_stow","clamps_closed","braced"],"no":["at_hip","flat","strongback_stow","ride_stow","empty_released"]},
	"rise+":{"when":"loaded","yes":["bay","at_hip","front","hip","complete","braced","clamps_closed"],"no":["bay","at_hip","front","empty_released"]},
	"rise-":{"when":"engaged","yes":["front","braced"],"no":["empty_released"]},
}

## One condition: a short label and its state, and the refusal naming what to do.
static func need(label: String, ok: bool, refusal: String) -> Dictionary:
	return {"label":label,"ok":ok,"refusal":refusal}

## Every condition, evaluated now.
static func conditions(rail) -> Dictionary:
	var game=rail.game
	var spec=rail.spec
	var loaded: bool=rail._loaded()
	var braces=game.equipment.get_equipment("joint_restraints")
	var brace_error: String=braces.required_error(rail.active_assembly) if braces!=null and loaded else ""
	var latches=game.equipment.get_equipment("shin_latches")
	var latch_error: String=latches.open_error(rail.active_assembly) if latches!=null else ""
	var access=game.equipment.get_equipment("workshop_access")
	# The lower front lets the leg through as soon as it starts to open.
	var front_open: bool=access==null or access.front_opened("lower")
	var gantry=game.equipment.get_equipment("module_supports")
	var side: String="gallery_l" if rail.lane=="left" else "gallery_r"
	var unfinished: String=game.model.finish_first(rail.active_assembly,"structural_ready")
	var result={}
	result.at_build=need("AT BUILD",rail.at_station(),"Move the table to the build station first.")
	result.turnover=need("TURNOVER LOWERED",rail.roll_deg==0 and rail.roll_height_m==0,rail.lower_next())
	result.heads_gripping=need("HEADS GRIPPING",rail._heads_gripping(),rail.gripping_refusal())
	result.heads_parked=need("HEADS PARKED",rail._heads_parked(),rail.parked_refusal())
	result.clamps_closed=need("CLAMPS CLOSED",rail.release==0,"Close the leg clamps first.")
	result.clamps_released=need("CLAMPS RELEASED",rail.release==5,"Release the leg clamps first.")
	result.empty_released=need("CLAMPS RELEASED",rail.release==5,"Release the empty leg clamps first.")
	result.braced=need("BRACES LOCKED",brace_error.is_empty(),brace_error)
	result.foot_rig_clear=need("FOOT RIG CLEAR",not rail._leg_at_station() or rail._carrier_clear(),"Send the foot rig home first.")
	result.strongback_stow=need("GALLERY STOWED",float(rail.get(side))<=rail.EPS,"Stow the "+("left" if rail.lane=="left" else "right")+" walkway first.")
	# The cart's rider passes under the right walkway's leaf in both lanes.
	result.ride_stow=need("RIDE SIDE CLEAR",rail.gallery_r<=rail.EPS,"Stow the right walkway first.")
	result.galleries_not_high=need("GALLERIES NOT HIGH",rail.gallery_l<1+rail.EPS and rail.gallery_r<1+rail.EPS,"Lower the walkways from HIGH first.")
	result.on=need("LEG CART ON TABLE",rail.on_table(),"Drive the leg cart back onto the table first.")
	result.at_hip=need("TABLE AT HIP",absf(rail.index_x-rail._lane_x())<=rail.EPS,"Move the table to the "+rail.lane+"-hip notch first.")
	result.flat=need("LEG LYING FLAT",rail.tilt_deg<=rail.EPS and rail.rise_m<=rail.EPS,rail.tower_next())
	result.bay=need("LEG CART AT BAY",absf(rail.travel_z-float(spec.bay_z))<=rail.EPS,"Drive the leg cart to the bay first.")
	result.front=need("LOWER GANTRY OPEN",front_open,"Open the lower gantry first.")
	result.hip=need("HIP GANTRY SECURED",gantry==null or gantry.gantry_secured(),"Secure the hip assembly on the gantry first.")
	result.complete=need("LEG COMPLETE",unfinished.is_empty() and latch_error.is_empty(),unfinished if not unfinished.is_empty() else latch_error)
	result.neutral_roll=need("ROLL 0",rail.roll_deg==0,rail.lower_next())
	result.raised=need("TURNOVER RAISED",rail.roll_height_m>=rail._lift_max()-rail.EPS,"Raise the leg fully with the foot clamp lift first.")
	return result

## The conditions one control needs right now, in order.
static func needs(rail, action: String) -> Array:
	if not ACTIONS.has(action):
		return []
	var all: Dictionary=conditions(rail)
	var names=ACTIONS[action]
	if names is Dictionary:
		var fact: bool=rail._loaded() if names.when=="loaded" else rail.engaged
		names=names.yes if fact else names.no
	return names.map(func(id):return all[id])
