extends RefCounted
## The leg rig's interlock table: which conditions each control needs, and the
## lamps each control box shows. Conditions are evaluated against the rail;
## peer facts (front open, hip secured, braces) are direct queries.

## Per action, the condition names it needs in lamp order. A dictionary picks
## a list by one rail fact: `carrying` (leg on the rig) or `engaged` (clamps
## holding a leg).
const ACTIONS = {
	"support":["at_build","braced","turnover"],
	"lift+":["at_build","foot","under","braced"],
	"lift-":["at_build","under","braced","neutral_roll"],
	"roll+":["at_build","foot","under","braced","raised"],
	"roll-":["at_build","foot","under","braced","raised"],
	"lever":{"when":"carrying","yes":["on","turnover","away","braced"],"no":["on","turnover","clamps_at_rest"]},
	"travel+":{"when":"carrying","yes":["at_hip","flat","clamps","away","braced","complete"],"no":["at_hip","flat","clamps"]},
	"travel-":{"when":"carrying","yes":["at_hip","flat","clamps","away","braced"],"no":["at_hip","flat","clamps"]},
	"rise+":{"when":"carrying","yes":["bay","at_hip","front","hip","complete","braced","clamps"],"no":["bay","at_hip","clamps"]},
	"rise-":{"when":"engaged","yes":["front","braced"],"no":["clamps"]},
}
## Lamps per control box: the union of these actions' conditions.
const BOXES = {"bogie":["travel+","rise+"],"turnover":["roll+","lift-"],"lever":["lever"]}

## One condition another mechanism must meet: a lamp label, its state, and the
## refusal naming that mechanism and where its control is.
static func need(label: String, ok: bool, refusal: String) -> Dictionary:
	return {"label":label,"ok":ok,"refusal":refusal}

## Every condition, evaluated now.
static func conditions(rail) -> Dictionary:
	var game=rail.game
	var spec=rail.spec
	var carrying=rail._carrying()
	var braces=game.equipment.get_equipment("joint_restraints")
	var brace_error: String=braces.required_error(rail.active_assembly) if braces!=null and carrying else ""
	var access=game.equipment.get_equipment("workshop_access")
	# The lower front lets the bogie through as soon as it starts to open.
	var front_open: bool=access==null or access.front_opened("lower")
	var gantry=game.equipment.get_equipment("module_supports")
	var lane_label: String=rail._detent_label(rail._lane_x())
	var result={}
	result.at_build=need("TABLE AT MIDDLE (RIGHT HIP · BUILD)",carrying and rail.at_station(),"At the foot end, move the transfer table lever to the "+rail._detent_label(float(spec.station_x))+" first.")
	result.under=need("FOOT SUPPORT UNDER FOOT",rail.foot_support==0,"Push the foot support back under the foot first (under the foot, from either side of the rig).")
	result.away=need("FOOT SUPPORT AWAY",rail.foot_support>=1,"Pull the foot support away from the foot first (under the foot, from either side of the rig).")
	result.braced=need("BRACES LOCKED",brace_error.is_empty(),brace_error)
	result.turnover=need("TURNOVER LOWERED",rail.roll_deg==0 and rail.roll_height_m==0,"Roll the turnover to neutral and lower it first (turnover box at the head end of the table).")
	result.on=need("BOGIE ON TABLE",rail.on_table(),"Drive the bogie back onto the table first (bogie box: TO TABLE).")
	result.at_hip=need("TABLE AT "+lane_label.to_upper(),absf(rail.index_x-rail._lane_x())<=rail.EPS,"At the foot end, move the transfer table lever to the "+lane_label+" first.")
	result.flat=need("LEG LYING FLAT",rail.tilt_deg<=rail.EPS and rail.rise_m<=rail.EPS,"Lower the leg flat first (bogie box: LOWER).")
	result.clamps=need("CLAMPS CLOSED" if carrying else "CLAMPS RELEASED",rail.release==0 if carrying else rail.release==5,
		"Finish moving the leg clamps first." if rail.release>0 and rail.release<5 else "Tap the leg clamps switch to RELEASE the empty holder first (on the bogie).")
	result.bay=need("BOGIE AT BAY STOP",absf(rail.travel_z-float(spec.bay_z))<=rail.EPS,"Drive the bogie to the bay stop first (bogie box: TO BAY).")
	result.front=need("LOWER GANTRY OPEN",front_open,"Open the lower gantry first (LOWER GANTRY panel at 8.4 m beside the left lift).")
	result.hip=need("HIP GANTRY SECURED",gantry==null or gantry.support_secured(),"Secure the hip assembly on the gantry first.")
	result.complete=need("LEG COMPLETE",game.model.milestone(rail.active_assembly,"structural_ready"),"Complete the structural leg and every retaining connection first.")
	result.neutral_roll=need("ROLL NEUTRAL",rail.roll_deg==0,"Roll the turnover back to neutral before lowering it.")
	result.raised=need("TURNOVER RAISED",rail.roll_height_m>=rail._lift_max()-rail.EPS,"Raise the turnover fully before rolling.")
	result.foot=need("FOOT RECEIVED",not game.model.assemblies[rail.active_assembly].slots.get("foot","").is_empty(),"Transfer the prepared foot onto the leg rig first.")
	result.clamps_at_rest=need("CLAMPS AT REST",rail.release==0 or rail.release==5,"Finish moving the leg clamps first.")
	return result

## The conditions one control needs right now, in lamp order.
static func needs(rail, action: String) -> Array:
	var all: Dictionary=conditions(rail)
	if not ACTIONS.has(action):
		return []
	var names=ACTIONS[action]
	if names is Dictionary:
		var fact: bool=rail._carrying() if names.when=="carrying" else rail.engaged
		names=names.yes if fact else names.no
	return names.map(func(id):return all[id])

## Lamps per box: every condition its controls need right now.
static func box_needs(rail, id: String) -> Array:
	var result: Array=[]
	var seen: Dictionary={}
	for action in BOXES[id]:
		for item in needs(rail,action):
			if seen.has(item.label):
				continue
			seen[item.label]=true
			result.append(item)
	return result
