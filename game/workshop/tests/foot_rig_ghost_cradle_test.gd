extends "res://tests/foot_rig_ghost_test.gd"
## The foot rig raised under the finished foot, out of its pit, and the foot cradle's rows after it.

func plan() -> Dictionary:
	return {"from":"foot_sole","stages":["foot_sole"],
		"steps":[["foot","Sole support to handover"]],
		"after":"foot / Sole support to handover / lift:sole -> foot_jig"}
