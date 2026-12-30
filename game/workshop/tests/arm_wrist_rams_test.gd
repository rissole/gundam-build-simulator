extends "res://tests/arm_wrist_test.gd"

func run() -> void:
	await exercise("arm_wrist_rams",0,14,[5,6])

func fit(resume: bool) -> bool:
	var j = mast.job
	if j.step in [0,30]:
		var x: Vector3 = j.BENCH
		var start := Vector3(23.96,.04,x.z+.24)
		expect(not game.save._straight_exit(start,start+Vector3.RIGHT),"never restore through the guarded bench")
		expect(game.save._straight_exit(start,start+Vector3.BACK*.3),"same aisle remains open")
		for i in 101:
			j.step = 5 if j.step==0 or j.step==5 else 35
			j.stroke = float(i)/100
			j.jack_pose()
			for k in 2:
				var drop: float = x.y-j.shoes[k].position.y
				if i<=8:expect(absf(drop)<.0001,"pads carry the rod before bore contact")
				var nose: float = .111+.9*(1-j.stroke)
				if nose<=j.stops[k]+.012:expect(drop>=.124,"barrel clears V")
		j.stroke = 0
		j.step -= 5
		j.refresh()
	return await super.fit(resume)

func position_for_fit() -> void:
	var j = mast.job
	var p: Vector3 = j.entry().point
	var feet := Vector3(18.45,.04,p.z+.14)
	if p.x>24:feet = Vector3(23.78,.04,p.z+.22)
	if p.x>25:feet = Vector3(24.81,.04,p.z+.61)
	if p.x>21 and p.x<=24:feet = Vector3(22.21,.04,p.z+.35)
	if j.verb()=="Hoist" and j.held:feet = Vector3(22.23,.04,-2.22)
	if j.step>=64 and (j.held or j.verb()=="Turn"):feet = Vector3(22.45,.04,-2.69)
	driver.stage_pose("work",feet)
	await frames(4)

func let_go() -> void:
	var j = mast.job
	if j.held and j.stroke>0 and j.supported(j.current()):
		var side := int(j.step>=j.SPAN)
		var tip: Vector3 = j.falls[side].to_global(Vector3.DOWN)
		expect(tip.distance_to(j.rigs[side].to_global(j.tip(side)))<.001,"attached hook")
		var feet: Vector3 = game.player.global_position
		var p: Vector3 = j.current().mesh.global_transform*j.current().at
		game.player.global_position = Vector3(p.x,.02,p.z)
		expect(j.path_blocked() and mast.action_error("fit")=="Path blocked","brake before contact")
		game.player.global_position = feet
		expect(not j.path_blocked(),"resume after clearance")
	if j.held and j.verb()=="Pull":
		var piston: Vector3 = j.rows[1+52*int(j.step>=30)].mesh.global_position
		expect(is_equal_approx(piston.z-j.BENCH.z,j.extension()),"piston follows rod")
	if j.held and j.verb()=="Check":
		var eye := int(j.step==61)
		expect(j.current().index==21+52*eye,"one cue per eye")
		expect(not j.current().mesh.global_basis.is_equal_approx(j.hung(eye).basis),"bore still turning")
	if j.step in [60,61,62,63,64]:
		for i in 2:
			expect(j.rigs[i].visible==(j.step<64) and j.supports[i].visible==(j.step<64),"release after both pivots")
			var eye: Vector3 = j.rows[i*52+21].mesh.global_position
			var socket: Vector3 = j.rows[i*52+46].mesh.global_transform*(Vector3.UP*1.010)
			expect(eye.distance_to(j.hung(i).origin)<.001 and absf(eye.distance_to(socket)-1.252557)<.001,"pin pitch")
	await super.let_go()
