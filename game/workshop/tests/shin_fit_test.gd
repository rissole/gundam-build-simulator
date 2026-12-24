extends "res://tests/kit/model_fit.gd"
## The shin model (robot-look/shin-left.glb, mirrored for the right leg) against
## what holds it, read from the layout without booting the workshop: the ankle
## and knee braces stowed, sliding and engaged, the leg holder's noses, the
## storage racks and the crane's near magnet. Each seats flat on a face of the
## model and nothing stands inside it.
const ORIGIN := Vector3(0,1.395,0)

func _initialize() -> void:run.call_deferred()

func run() -> void:
	for owner in ["left_leg","right_leg"]:against(owner)
	var passed: bool = checks.all(func(check):return check.passed)
	print("SHIN_FIT ","PASS " if passed else "FAIL ",checks.size()," checks")
	quit(0 if passed else 1)

func against(owner: String) -> void:
	var right: bool = owner=="right_leg"
	var sign_x: float = -1.0 if right else 1.0
	var entry: Dictionary = Models.part_entry(Models.registry(),("R-" if right else "")+"LG-100__001","")
	var faces := triangles(entry)
	expect(faces.size()>10000,"%s: the shin shows its model (%d triangles)"%[owner,faces.size()])
	var layout: Dictionary = Layout.layout()
	braces_seat(faces,owner,"shin","fixed_y",0)
	var holder: Dictionary = layout.workshop.rail.holder
	for hand in [-1.0,1.0]:
		var nose: Dictionary = holder.noses[0]
		var lo := Vector3(minf(hand*holder.nose_x[0],hand*holder.nose_x[1]),nose.y[0],nose.z[0])
		var size := Vector3(holder.nose_x[1]-holder.nose_x[0],nose.y[1]-nose.y[0],nose.z[1]-nose.z[0])
		expect(not enters(faces,AABB(lo,size)),"%s: the holder's nose stops at the shin's pad"%owner)
		seat(faces,0,hand*holder.nose_x[0],lo+size/2,size,"%s: the holder's nose at x %.2f"%[owner,hand*holder.nose_x[0]])
	var task: Dictionary = layout.crane.tasks["right_shin" if right else "shin"]
	rack_seats(faces,owner,task,ORIGIN)
	magnet_seats(faces,owner,task,ORIGIN)
	# Flange: the bolts' holes, and room round each for its socket.
	for x in [-.2,.2]:
		for z in [-.15,.15]:
			expect(not enters(faces,AABB(Vector3(x-.012,1.37,z-.012),Vector3(.024,.6,.024))),"%s: the ankle bolt at %.2f, %.2f passes the flange"%[owner,x,z])
			expect(not enters(faces,AABB(Vector3(x-.04,1.412,z-.06),Vector3(.08,.638,.12))),"%s: its socket has room"%owner)
	# The foot's hose plug enters the electrical socket from the front.
	# The left shin's socket is a part of its own (author_leg_wiring.py); the
	# right shin still draws a stand-in. The real one has contacts deep in its bore.
	var plug := Vector3(sign_x*.343,1.41,0)
	if not right:
		expect(not enters(faces,AABB(plug-Vector3.ONE*.06,Vector3.ONE*.12)),"%s: no socket is drawn on the shin until it is fitted"%owner)
		faces = triangles(Models.part_entry(Models.registry(),"LG-513__001",""))
	expect(not enters(faces,AABB(plug+Vector3(-.011,-.011,-.10),Vector3(.022,.022,.13 if right else .122))) and enters(faces,AABB(plug+Vector3(-.03,-.03,.005),Vector3(.06,.06,.02))),"%s: the electrical socket is open to the hose plug"%owner)
