extends "res://scripts/arm_oil.gd"
const BED = Vector3(19.35,1.62,-1.51)
const CENTRE = Vector3(0,-4,-.303)
const END = 32
var jaws := []
var flags := []
var harness: MeshInstance3D

func book() -> String:return "arm_tray"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	parts("valve-tray.json")
	run_of(0,"Lower")
	run_of(1,"Wind",4)
	run_of(5,"Slide")
	run_of(6,"Tighten",2)
	action("tray.4",0,"Roll")
	run_of(8,"Tap")
	run_of(9,"Clip")
	run_of(10,"Torque",4)
	run_of(14,"Press",11)
	for i in 3:run_of(25+i,"Lower")
	run_of(28,"Tighten",12)
	arrange([0,3,1,2,4,7,5,6,8,11,9,10])
	run_of(40,"Slide",3)
	action("tray.9",40,"Check")
	for i in 6:run_of(43+i*6,["Thread","Feed","Centre","Wind","Slide","Tighten"][i],6)
	for i in 6:action("tray.16",67+i,"Pulse")
	run_of(79,"Thread",4)
	run_of(83,"Clamp",2)
	run_of(85,"Torque",8)
	action("tray.20",83,"Pull")
	run_of(93,"Tighten",4)
	assert(ops.size()==END)
	for side in [-1,1]:
		var jaw := Shape.new()
		jaw.box(Transform3D.IDENTITY,Vector3(.19,.076,.032),"ochre")
		jaw.box(Transform3D(Basis.IDENTITY,Vector3(0,-.16,.035*side)),Vector3(.105,.26,.038),"slate")
		jaws.append(jaw.commit(self,"Jaw"))
		var flag := Shape.new()
		flag.box(Transform3D.IDENTITY,Vector3(.056,.05,.018),"yellow" if side==1 else "steel")
		flag.rod(Vector3.ZERO,Vector3.DOWN*.115,.006,"slate")
		flags.append(flag.commit(self,"OilFlag"))
	var rig := Shape.new()
	for i in range(79,83):
		rig.rod(rows[i].at+Vector3.FORWARD*.032,CENTRE+Vector3.FORWARD*.49,.009,"rubber")
	harness = rig.commit(self,"EyeSlings")

func bench() -> Transform3D:
	var b := dock.basis*Basis(Vector3.RIGHT,(1-progress(places.Roll))*PI)
	return Transform3D(b,BED-b*CENTRE)

func seated(r: Dictionary) -> Transform3D:
	if step>places.Pull or r.index>=93:return dock
	return bench()

func landing(r: Dictionary) -> Transform3D:
	if verb()=="Pull":return dock
	if verb()=="Roll":return Transform3D(dock.basis,BED-dock.basis*CENTRE)
	return seated(r)

func label() -> String:
	if verb()=="Pull":return "Tray grab bar"
	return super.label()

func jack_pose() -> void:
	super.jack_pose()
	for i in 2:
		jaws[i].position = BED+Vector3(0,0,(2*i-1)*(.222+.095*(1-progress(0)+smoothstep(0,.06,progress(places.Pull)))))
		flags[i].visible = verb()=="Pulse"
		flags[i].position = BED+Vector3(-.29,.13,-.08+.16*i)
	harness.visible = (held and verb()=="Pull") or step==places.Pull+1
	if harness.visible:
		harness.global_transform = dock
		jog(dock*(CENTRE+Vector3.FORWARD*.49))

func follow() -> void:
	super.follow()
	if not held:return
	match verb():
		"Roll","Pull":
			var t := bench()
			if verb()=="Pull":
				var a := t*CENTRE
				var b := dock*CENTRE
				var p := a.lerp(Vector3(a.x,2.12,a.z),smoothstep(.06,.24,stroke))
				p = p.lerp(Vector3(b.x,2.12,b.z),smoothstep(.24,.75,stroke)).lerp(b,smoothstep(.75,1,stroke))
				t.origin = p-t.basis*CENTRE
				harness.global_transform = t
				jog(t*(CENTRE+Vector3.FORWARD*.49))
			for r in rows:
				if r.order<step:r.mesh.global_transform = t
		"Check":
			for i in range(40,43):rows[i].mesh.global_transform = bench().translated_local(Vector3.RIGHT*.011*sin(TAU*stroke))
		"Pulse":
			var coil: int = current().index-67
			var push := (1-2*(coil%2))*smoothstep(.04,.23,stroke)
			rows[40+floori(coil*.5)].mesh.global_transform = bench().translated_local(Vector3.RIGHT*.011*push)
			for i in 2:
				flags[i].position.y = BED.y+.13+(2*i-1)*push*.061
				flags[i].position.z = BED.z+(2*i-1)*(.08-.16*absf(push))

func direction() -> Vector2:
	if verb()=="Check":return Vector2.RIGHT if stroke<.5 else Vector2.LEFT
	return super.direction()

func stop() -> float:
	if verb()=="Pulse" or (verb()=="Check" and stroke<.5):return .5
	return super.stop()

# Release the switch at the detent. The springs centre the spool before
# another winding can be energised. Partial strokes can be resumed.
func _hold(down: bool, delta: float) -> void:
	var release := dragging and not down and verb()=="Pulse" and stroke==.5
	super(down,delta)
	if release:
		step += 1
		drop()
