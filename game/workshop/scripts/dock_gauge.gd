extends WorkshopEquipment
## The gauging disc is supported under its rim at the open rear of the dock.
## A dry pass locates the rails laterally before the screws can be torqued.
const GripButton=preload("res://scripts/equipment_button.gd")
const Shutter=preload("res://scripts/dock_shutter.gd")
const Nut=preload("res://scripts/nut_wind.gd")
const BASE="chest_base"
const NOSE="dock_nose"
# Positions of the front face of the disc. The three stops leave the
# corresponding pair of chair screws clear on both sides.
const STOPS=[1.28,-.53,-.34,.66,1.12,1.28]
var order: Array[String]=commands()
var screws: Dictionary={}
var index:=0
var progress:=0.0
var caught:=false
var aligned:=false
var carriage: Node3D
var handle: MeshInstance3D
var nut: RefCounted
var stroke:=0.0
var grip_eye:=Vector3.INF
var dirty:=true
var contacts: Array[MeshInstance3D]=[]
const POWER=["feed","breaker_1","breaker_2","breaker_3","withdraw"]
var buttons: Array[MeshInstance3D]=[]
var lamp: MeshInstance3D
var lead: Array[MeshInstance3D]=[]
var spring:=0.0
var current: String:
	get:return order[index] if index<order.size() else ""

static func commands() -> Array[String]:
	var actions: Array[String]=["push"]
	for i in 4:
		for j in 4:actions.append("tighten_"+str(actions.size()-1))
		actions.append("back_"+str(i))
	actions.append_array(POWER)
	actions.append_array(["air_in","air_out"])
	return actions

func setup(workshop: Node) -> void:
	game=workshop
	equipment_id="dock_gauge"
	nut=Nut.new(game)
	visible=false
	if not game.model.assemblies.has(NOSE):return
	for sid in game.runtime.definition(BASE).slots:
		var spec: Dictionary=game.model.slot_definition(BASE,sid)
		if spec.has("gauge_order"):
			var command:=order[int(spec.gauge_order)+1]
			screws[command]=sid
			game.runtime.mounted_poses[BASE+"."+sid]=screw_pose.bind(command)
	carriage=Node3D.new()
	add_child(carriage)
	# Ground steel disc, keys, short pilot nose and a hollow pull handle.
	cylinder(carriage,.42,.06,.03,"667178")
	cylinder(carriage,.085,.12,-.06,"aab4b6")
	cylinder(carriage,.021,1.34,.73,"9aa3a4")
	handle=cylinder(carriage,.037,.22,1.50,"be8732")
	cylinder(carriage,.017,.004,1.611,"23282b")
	for side in [-1,1]:
		var angle: float=side*PI/4
		var centre:=Vector3(0,-.43,.03).rotated(Vector3.BACK,angle)
		box(carriage,Vector3(.020,.04,.056),centre,angle)
		box(carriage,Vector3(.036 if side<0 else .056,.014,.056),centre+Vector3(0,-.011,0).rotated(Vector3.BACK,angle),angle)
		var contact:=cylinder(carriage,.036,.005,.062,"ff9b26")
		contact.position+=centre-Vector3.BACK*.03
		var glow:=contact.material_override as StandardMaterial3D
		glow.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
		glow.no_depth_test=true
		glow.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
		glow.render_priority=10
		contact.visible=false
		contacts.append(contact)
	# The rest clips onto the ring beyond the wear strip stops.
	box(self,Vector3(.05,.08,.32),Vector3(0,-.46,1.2),0)
	box(self,Vector3(.08,.04,.18),Vector3(0,-.52,1.11),0)
	for i in 3:
		var button:=cylinder(self,.011,.019,-.715,"373e40")
		button.position.x=(i-1)*.1
		button.position.y=11.6725-11.95
		buttons.append(button)
	lamp=cylinder(self,.020,.003,1.161,"174039")
	lamp.position+=Vector3(-.52,.23,0)
	for i in 18:lead.append(cylinder(self,.011,.1,0,"24272b"))
	game.model.changed.connect(invalidate)

func invalidate() -> void:dirty=true

func cylinder(parent: Node3D,r: float,h: float,z: float,paint: String) -> MeshInstance3D:
	var mesh:=CylinderMesh.new()
	mesh.height=h
	mesh.top_radius=r
	mesh.bottom_radius=r
	var part:=piece(parent,mesh,paint)
	part.rotation.x=PI/2
	part.position.z=z
	return part

func box(parent: Node3D,size: Vector3,centre: Vector3,angle: float) -> void:
	var mesh:=BoxMesh.new()
	mesh.size=size
	var part:=piece(parent,mesh,"78858a")
	part.position=centre
	part.rotation.z=angle

func piece(parent: Node3D,mesh: Mesh,paint: String) -> MeshInstance3D:
	var node:=MeshInstance3D.new()
	var material:=StandardMaterial3D.new()
	material.albedo_color=Color(paint)
	material.metallic=.58
	material.roughness=.39
	node.mesh=mesh
	node.material_override=material
	parent.add_child(node)
	return node

func in_dock() -> bool:
	return not current.is_empty() and (progress>0 or index>0 and current not in ["feed","air_in"])

func _screw(sid: String) -> MeshInstance3D:
	for child in game.runtime.node(BASE).get_children():
		if child is MeshInstance3D and child.get_meta("slot_id","")==sid:return child
	return null

func depth() -> float:
	if current.begins_with("breaker_"):return STOPS[1]
	if current in ["withdraw","air_out"]:return lerpf(STOPS[1],STOPS[0],progress)
	if index==0 or current in ["feed","air_in"]:return lerpf(STOPS[0],STOPS[1],progress)
	if current.is_empty():return STOPS[-1]
	var frame:=1+int((index-1)/5.0)
	return lerpf(STOPS[frame],STOPS[frame+1],progress if current.begins_with("back") else 0.0)

# A hand-started screw stands proud from the moment it is fitted.
func screw_pose(cmd: String) -> Transform3D:
	var rest: Transform3D=game.runtime.local_slot_pose(BASE,screws[cmd],false)
	var left:=0.0 if order.find(cmd)<index else 1.0-progress if cmd==current else 1.0
	return rest*Transform3D(Basis(Vector3.UP,TAU*left),Vector3.UP*.004*left)

func _lit(node: MeshInstance3D,on: bool) -> void:
	var paint:=node.material_override as StandardMaterial3D
	paint.emission_enabled=on
	paint.emission=Color("53ff91")
	paint.albedo_color=Color("63f592" if on else "17342c")

func power_pose() -> void:
	var live:=4 if current.begins_with("air_") else POWER.find(current)
	var at:=Vector3(0,0,depth()+1.61)
	for i in lead.size():
		var section:=lead[i]
		section.visible=live>=0
		if live<0:continue
		# A trailing lead curves down from the moving socket to the rear supply.
		var t: float=(i+1.0)/lead.size()
		var end:=Vector3(.36*t*t,-1.0*t*t,lerpf(depth()+1.61,3.16,t))
		section.position=(at+end)*.5
		section.basis=Basis(Quaternion(Vector3.UP,at.direction_to(end)))
		section.scale.y=at.distance_to(end)/.1+.025
		at=end
	for i in buttons.size():
		var button:=buttons[i]
		button.visible=live>=0
		var pressed:=live>i+1
		button.position.z=-.715+.012*(1.0 if pressed else progress if live==i+1 else 0.0)
		_lit(button,pressed and depth()<=-.51)
	lamp.visible=live>=0
	_lit(lamp,live==4 and depth()<=-.51)

func refresh() -> void:
	if not dirty or handle==null:return
	dirty=false
	var base: Node3D=game.runtime.node(BASE)
	var ready: bool=game.model.assemblies[NOSE].parent==BASE and game.model.assemblies[BASE].location=="support:chest_lift_bed"
	if ready:
		for slot in screws.values():
			if game.model.assemblies[BASE].slots[slot].is_empty():ready=false;break
	visible=ready and not current.is_empty()
	if current=="air_in":
		visible = ready and game.model.milestone(BASE,"roof_secured") and game.equipment.get_equipment("chest_lift").manual_state().raised
	if ready and current=="feed":
		visible=game.model.milestone(BASE,"powered")
		if visible:
			var winds: Node=game.equipment.get_equipment("thread_wind")
			for sid in game.runtime.definition(BASE).milestones.powered:
				if winds.home.get(BASE+"."+sid,1.0)<1:visible=false;break
	if not ready:return
	global_transform=game.runtime.frame_transform(BASE)*Transform3D(Basis.IDENTITY,Vector3(0,11.95,0))
	var at:=depth()
	carriage.position.z=at
	power_pose()
	if game.model.assemblies.hatch_frame.parent==BASE:
		var live := current=="air_out" and at<=-.51
		game.equipment.get_equipment("intake_drive").powered = live
		game.equipment.get_equipment("hatch_drive").light(live)
	Shutter.press(game,clampf((-.465-at)/.065,0,1))
	var shift:=.002*(0.0 if aligned else 1.0)
	for id in ["dock_narrow","dock_wide"]:
		var rail: Node3D=game.runtime.node(id)
		rail.global_transform=game.runtime.mount_pose(BASE,id,id)
		rail.position.x+=shift if id=="dock_narrow" else -shift
	for cmd in screws:
		var sid: String=screws[cmd]
		var part:=_screw(sid)
		if part==null:continue
		part.transform=screw_pose(cmd)
	base.set_meta("visual_revision",int(base.get_meta("visual_revision",0))+1)

func physics(delta: float) -> void:
	if current=="air_in" and not visible and game.model.assemblies.chest_top.parent==BASE and game.equipment.get_equipment("chest_lift").manual_state().raised:dirty=true
	refresh()
	if handle==null:return
	var pulse:=.5+.5*sin(Time.get_ticks_msec()*.012)
	for contact in contacts:
		contact.visible=caught
		if caught:contact.material_override.albedo_color=Color(1,.48,.06,.32+.66*pulse)
	if spring>0:
		spring=maxf(0,spring-delta)
		var kick:=sin(PI*spring/.32)
		handle.position.z=1.50+.078*kick
		# Exaggerate the short recoil, then settle on the true centres.
		for id in ["dock_narrow","dock_wide"]:
			var rail: Node3D=game.runtime.node(id)
			rail.global_transform=game.runtime.mount_pose(BASE,id,id)
			rail.position.x+=kick*(-.013 if id=="dock_narrow" else .013)
	if visible and current.begins_with("breaker_") and game.target.get("controller")==self:
		show_arrows(buttons[POWER.find(current)-1].global_position,Vector2.DOWN,false,false)
	elif visible and current in ["push","feed","withdraw","air_in","air_out"] and game.target.get("controller")==self:
		show_arrows(handle.global_position,Vector2.DOWN if caught or current in ["withdraw","air_out"] else Vector2.UP,false,aligned)
	else:clear_arrows()
	if visible and not in_dock():
		global_transform=game.runtime.frame_transform(BASE)*Transform3D(Basis.IDENTITY,Vector3(0,11.95,0))

func controls() -> Array[Dictionary]:
	refresh()
	var result: Array[Dictionary]=[]
	if not visible:return result
	if current.begins_with("breaker_"):
		var button:=buttons[POWER.find(current)-1]
		GripButton.set_hold_handler(button,hold.bind(current))
		result.append(control_entry(button,current,"Breaker",.035,{"point":button.global_position,
			"allowed":[game.runtime.node(BASE)],"outline":true,"input":"spin","on_build":BASE,
			"on_work":true,"verb":"Push","drag_target":self}))
		return result
	var turning:=screws.has(current)
	var part:=_screw(screws[current]) if turning else handle
	if part==null:return result
	GripButton.set_hold_handler(part,hold.bind(current))
	var verb:="Tighten" if turning else "Pull back" if caught or current not in ["push","feed","air_in"] else "Push"
	var title: String=game.components.title(game.model.slot_definition(BASE,screws[current]).accepts) if turning else "Round gauge"
	var rail_head:=turning and index>5
	if rail_head:part.set_meta("sight_build",BASE)
	var spot: Vector3=part.to_global(Vector3.UP*.008) if rail_head else part.global_position
	result.append(control_entry(part,current,title,.07,{"point":spot,"allowed":[part] if rail_head else [game.runtime.node(BASE),self],"allow_body_hit":rail_head,
		"outline":true,"input":"spin","on_build":BASE,"on_work":true,"verb":verb,"drag_target":self}))
	return result

func action_error(action: String) -> String:
	if not visible or action!=current:return Refusal.FITTED
	if not game.equipment.get_equipment("chest_lift").manual_state().raised:return "Raise the chest lift"
	return Refusal.HANDS_FULL if game.model.hands_occupied() else ""

func drag(_action: String,motion: Vector2,_reset:=false) -> void:
	if screws.has(current):nut.move(motion)
	else:stroke+=motion.y

func hold(on: bool,delta: float,key: String) -> void:
	if not on:
		grip_eye=Vector3.INF
		nut.let_go()
		stroke=0
		return
	if key!=current or not action_error(key).is_empty():return
	if nut.held.is_empty():nut.take(key)
	if screws.has(key):
		var part:=_screw(screws[key])
		# The tool stays engaged as the head sinks below the lip. A change
		# of viewpoint needs a fresh sightline before turning any farther.
		if index>5 and grip_eye.distance_to(game.camera.global_position)>.02:
			var spot:=part.to_global(Vector3.UP*.008)
			if game.camera.global_position.distance_to(spot)>game.REACH or not game.targeting.can_see(spot,[part],true):
				nut.finish()
				return
			grip_eye=game.camera.global_position
		progress=clampf(progress+nut.turns(delta,part.global_position),0,1)
	else:
		var input: float=-stroke/300.0 if key in ["push","feed","air_in"] else stroke/120.0
		if key.begins_with("breaker_"):input=stroke/70.0
		elif key in ["withdraw","air_out"]:input=stroke/300.0
		stroke=0
		# The first key binds. Back off 36 mm to let the loose seats centre.
		if index==0 and not aligned:
			progress=clampf(progress+input*.45,0,.18)
			if progress>=.18:caught=true
			elif caught and progress<=.16:
				caught=false
				aligned=true
				spring=.32
			var prompt: Dictionary=game.desktop_input.dragged().get("prompt",{})
			if prompt.get("controller")==self:prompt.verb="Pull back" if caught else "Push"
		else:progress=clampf(progress+input,0,1)
	dirty=true
	if progress>=1:
		nut.finish()
		index+=1
		progress=0
		refresh()
		game.refresh_assembly_collision(BASE)
		game.model.changed.emit()
	else:refresh()

func manual_by_hand(_objective: Dictionary) -> bool:return true
func manual_commands() -> Array:return order
func command_label(action: String,_task: String="") -> String:
	if action.begins_with("breaker_"):return "Push the breaker"
	if action in ["feed","air_in"]:return "Push the gauge in"
	if action in ["withdraw","air_out"]:return "Pull the gauge out"
	return "Push the gauge" if action=="push" else "Draw the gauge back" if action.begins_with("back") else "Tighten the screw"
func manual_state() -> Dictionary:
	var state:={}
	for n in order.size():state[order[n]]=n<index
	return state
func manual_effect(objective: Dictionary) -> Dictionary:return {objective.command:true}

func capture() -> Dictionary:return {"index":index,"progress":progress,"caught":caught,"aligned":aligned}
func validate(data: Variant,_candidate: AssemblyModel=null,_world: Dictionary={}) -> Array[String]:
	if not data is Dictionary or not data.get("aligned") is bool or not data.get("caught") is bool:return ["Invalid gauge"]
	if not data.get("index") is float and not data.get("index") is int:return ["Invalid gauge"]
	if not data.get("progress") is float and not data.get("progress") is int:return ["Invalid gauge"]
	if data.index<0 or data.index>order.size() or data.index!=int(data.index) or not is_finite(data.progress) or data.progress<0 or data.progress>=1:return ["Invalid gauge"]
	if data.index>0 and not data.aligned or data.caught and (data.aligned or data.progress<=.16):return ["Invalid gauge"]
	if not data.aligned and data.progress>.18:return ["Invalid gauge"]
	if data.index==order.size() and data.progress!=0:return ["Invalid gauge"]
	return []
func apply(data: Dictionary) -> void:
	spring=0
	if handle!=null:handle.position.z=1.50
	index=int(data.index)
	progress=data.progress
	caught=data.caught
	aligned=data.aligned
	dirty=true
func supplied_command(key: String) -> void:
	if key!=current:return
	index+=1
	aligned=true
	caught=false
	progress=0
	dirty=true
	refresh()
	game.model.changed.emit()
