extends "res://tests/manual_load_cue_test.gd"
## The ankle ring set on the core prop (K02), from the ankle stage's staged save.

func run() -> void:
	if not await opened("actuator"):return done()
	expect(stages.jog(jig,"prop+").is_empty(),"supplied: the core prop raised to PREP")
	await frames(3)
	# Lowered again, the manual itself goes back to raising it (K01).
	await unready("K02","prop",{"prop_y":float(jig.spec.prop.stops.retracted)},{"prop_y":float(jig.spec.prop.stops.prep)},"K01")
	await set_on("K02","ring","foot_prop",[Vector3(12.6,.025,2.4),Vector3(12.75,.025,4.5)],func():return jig.ring_pose(),func():return jig.ring_on_prop())
	done()
