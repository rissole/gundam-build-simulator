extends RefCounted
## Travel is in screen pixels or clockwise turns. Rate limits physical travel
## per second, never the mouse demand. ZERO means project the part's axis.
## A stroke commits on release. Only a fitted thread retains partial travel.
const ROWS := {
	"lower":{"axis":Vector2.DOWN,"pixels":140.0},
	"lift":{"axis":Vector2.UP,"pixels":65.0},
	"push":{"axis":Vector2.UP,"pixels":170.0},
	"press":{"axis":Vector2.UP,"pixels":125.0,"return":true},
	"stretch":{"axis":Vector2.RIGHT,"pixels":125.0},
	"tap":{"axis":Vector2.DOWN,"pixels":55.0},
	"slow":{"axis":Vector2.UP,"pixels":105.0,"reject_at":24.0,"return":true},
	"jerk":{"axis":Vector2.UP,"trigger":24.0,"return":true},
	"wind":{"turns":1.0},
	"quarter":{"turns":.25},
	"thread":{"turns":1.0},
	"fitted_thread":{"turns":"slot"},
	"rod":{"axis":Vector2.ZERO,"pixels":125.0,"return":true,"rate":6.0},
	"damped":{"axis":Vector2.ZERO,"pixels":125.0,"return":true,"rate":.85},
	"air_screw":{"axis":Vector2.RIGHT,"pixels":125.0,"return":true,"rate":6.0},
	"stomp":{"axis":Vector2.DOWN,"pixels":125.0,"return":true,"rate":6.0},
	"head_slide":{"axis":Vector2.ZERO,"pixels":85.0},
	"finger_pull":{"axis":Vector2.ZERO,"pixels":220.0,"rate":1.55},
	"sit":{"input":"click"},"release":{"input":"click"},"snap":{"input":"click"},
	"place":{"input":"carry"},
}
## A save belongs to the machine. Command keys carry a fitted identity
## on the seat, completion on the pedals and fractional travel on a thread.
const STATE := {
	"seat_work":{"hold":"release","save":"strokes","value":"piece"},
	"pedal_bench":{"hold":"release","save":"made","value":"keys"},
	"thread_wind":{"hold":"retain","save":"home","value":"fraction"},
}
const PEDALS := {"push":"rod","turn":"air_screw","slow":"damped","left":"stomp","right":"stomp","rack":"place"}
## Mechanisms with their own constraints and save formats.
const MACHINES := {
	"press":"equipment_button","slide":"engine_frame","squeeze":"core_controls",
	"mallet":"mallet","pull":"rig_ring","pump":"pump_drive","turn_over":"turn_rig",
	"crane":"service_crane","hoist":"floor_hoist","wind_nut":"line_couplings",
}

static func snapshot(machine: String, progress: Dictionary) -> Dictionary:
	var policy: Dictionary = STATE[machine]
	var data := {}
	if policy.value=="keys":data[policy.save] = progress.keys()
	else:data[policy.save] = progress.duplicate()
	return data

static func released(machine: String, row: Dictionary, amount: float, complete: bool) -> float:
	if STATE[machine].hold=="retain":return amount
	return amount if complete and not row.get("return",false) else 0.0

static func input_for(row: Dictionary) -> String:
	return row.get("input","spin" if row.has("turns") else "drag")

static func direction(row: Dictionary, projected := Vector2.ZERO) -> Vector2:
	var axis: Vector2 = row.get("axis",Vector2.UP)
	return projected if axis==Vector2.ZERO else axis

static func blocked(row: Dictionary, motion: Vector2) -> bool:
	return row.has("reject_at") and motion.dot(direction(row))>=row.reject_at

static func slide(row: Dictionary, current: float, motion: Vector2, projected := Vector2.ZERO) -> float:
	var along := motion.dot(direction(row,projected))
	if row.has("trigger"):return 1.0 if along>=row.trigger else current
	return clampf(current+along/float(row.pixels),0,1)

static func advance(row: Dictionary, current: float, demand: float, delta: float) -> float:
	return move_toward(current,demand,delta*float(row.rate))

static func wind(row: Dictionary, current: float, turns: float, slot_turns := 0.0) -> float:
	var travel := slot_turns if row.turns is String else float(row.turns)
	return clampf(current+turns/travel,0,1)
