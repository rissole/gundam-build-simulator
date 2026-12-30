extends "res://scripts/arm_digits.gd"

const END = 162
var starts := []
var pushes := []
var bends := []
var post: MeshInstance3D


func book() -> String:return "arm_fingers"

func setup(owner_mast: Node) -> void:
	super.setup(owner_mast)
	kits()
	for side in 4:
		var i := 110*side
		var prefix := str(rows[i].page).get_slice(".",0)+"."
		starts.append(ops.size())
		if side>0:
			for j in [0,3,6]:run_of(i+j,"Press",3)
			run_of(i+9,"Turn",3)
			for j in [12,18,24]:
				run_of(i+j,"Slide",3)
				run_of(i+j+3,"Snap",3)
			action(prefix+"3",i+28,"Spin")
			for j in [30,35]:
				run_of(i+j,"Fit",2)
				screws(i+j+2,2)
				run_of(i+j+4,"Press")
			for j in [40,44,48]:
				run_of(i+j,"Slide",2)
				run_of(i+j+2,"Press",2)
			screws(i+52,16)
			run_of(i+68,"Fit",2)
			screws(i+70,2)
			run_of(i+72,"Press")
			for j in [73,75,77]:run_of(i+j,"Pin",2)
			bends.append(ops.size())
			action(prefix+"8",i+28,"Curl")
			action(prefix+"8",i+28,"Open")
			run_of(i+79,"Pull")
			for j in [80,84,88]:
				run_of(i+j,"Fit")
				screws(i+j+1,2)
				run_of(i+j+3,"Press",2 if j==88 else 1)
			run_of(i+93,"Snap",3)
			for j in [96,99,102]:
				run_of(i+j,"Fit")
				screws(i+j+1,2)
			action(prefix+"11",i+96,"Curl")
		pushes.append(ops.size())
		action(prefix+"12",i+69,"Push")
		run_of(i+105,"Plug")
		screws(i+106,4)
	post = bench.model.parts.Carriage
	assert(ops.size()==END)

func transferring() -> bool:return step in pushes

func offer() -> bool:return not held and step in starts and step>0
func swap() -> void:
	if offer():
		step = pushes[starts.find(step)]
		refresh()

func controls() -> Array[Dictionary]:
	var result := super.controls()
	if offer():
		result.append(mast.control_entry(post,"swap:ram","Finished finger",.1,
			{"point":post.global_position,"allowed":[bench.body],"verb":"Swap","outline":true,"allow_body_hit":true}))
	return result

func point(marker: Node) -> void:
	if offer() and mast.game.target.get("action")=="swap:ram":marker.mark(post.global_position)
	else:super(marker)

func refresh() -> void:
	super.refresh()
	if offer():guide._colour(post)
	if held and verb()=="Push":
		var copies := []
		for r in fingers[current().side].slice(0,105):
			copies.append({"node":r.mesh,"pose":landing(r)})
		guide.goal.show_parts(copies,"finger"+str(step))

func seated(r: Dictionary) -> Transform3D:
	var side: int = r.side
	if side>0 and step<pushes[side]:return work(side)
	var local := 0.0 if step>pushes[side] else .706*(1-progress(pushes[side]))
	return links(side,Vector3.ZERO)[0].translated(Vector3.BACK*local)

func landing(r: Dictionary) -> Transform3D:
	if verb()=="Push":return links(r.side,Vector3(90,0,0))[r.link]
	return seated(r)

func entry() -> Dictionary:
	var e := super.entry()
	if transferring() and not held and rigging==FREE:e.verb = "Grip"
	return e

func label() -> String:
	if verb()=="Push":return "Finger"
	return super.label()

func path_blocked() -> bool:
	if verb()!="Push" or not held:return false
	var feet: Vector3 = mast.game.player.global_position
	return feet.x>22.86 and feet.x<24.78 and feet.z> -1.31 and feet.z<.49

func jack_pose() -> void:
	bench.state.merge({"front":.68,"row":.95,"turn":1.0,"feed":0.0},true)
	for side in 4:
		if step<starts[side]:continue
		var n: int = pushes[side]
		var curl := progress(n-1) if side else 1.0
		if side:curl += progress(bends[side-1])-progress(bends[side-1]+1)
		var frames := links(side,Vector3(90*curl,0,0))
		var offset := Vector3.BACK*.706*(1-progress(n))
		for i in 4:frames[i] = frames[i].translated(offset)
		if step<n:
			var placement: Transform3D = work(side)*links(side,Vector3.ZERO)[0].affine_inverse()
			for i in 4:frames[i] = placement*frames[i].translated(-offset)
		finger_pose(side,frames)
		if step in range(n,n+3):
			bench.state.turn = 0.0
			bench.state.row = 1.19645+HEIGHTS[side]
			bench.state.feed = lerpf(.36,-.346,progress(n))
		if step>=n:continue
		if verb()=="Spin" or curl>0:
			for i in [24,27,28,29]:
				stock_spin(fingers[side][i],frames[1],stroke if verb()=="Spin" else curl*7,Vector3.RIGHT)
	bench._pose()

func work(side: int) -> Transform3D:
	# Keep the long links flat on both bench pads. Only the root swings
	# during the trial and final curls. The short lot loses 31.2 mm.
	var angle := progress(pushes[side]-1)+progress(bends[side-1])-progress(bends[side-1]+1)
	var half := .505 if side<2 else .4894
	var pivot := Vector3(.06,-6.6,-.14)
	var joint := pickup()*Vector3(-half,0,-.025)
	var b := pickup().basis*dock.basis*Basis(Vector3.FORWARD,deg_to_rad(90*(1-angle)))
	return Transform3D(b,joint-b*pivot)
