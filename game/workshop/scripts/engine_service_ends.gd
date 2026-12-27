extends RefCounted
## The hoses are fitted once. LG-506-B has two authored poses because
## the last bend takes up the slack as the player pushes the grip home.
const Models=preload("res://scripts/visual_models.gd")
const PARKED=Vector3(0,-.07825184,-.01663296)
const STROKES=11
var strokes: Dictionary={}
var upper: MeshInstance3D
var approach: Tween

func model(data: Dictionary, spec: Dictionary) -> Dictionary:
	var key: String="LG-512__001."+spec.piece if spec.has("piece") else "LG-506-B__001"
	return Models.model_node(data,"shin-services",key)

## The parked and seated meshes have different topology. Flex only the
## cable behind each rigid plug or grip on the short stroke between them.
func stroke(id: String, spec: Dictionary, node: Dictionary, progress: float) -> Mesh:
	var step:=roundi(progress*STROKES)
	var frames: Dictionary=strokes.get_or_add(id,{})
	if frames.has(step):return frames[step]
	var home: Mesh=node.mesh
	if step==STROKES:return home
	if step==0 and id in ["lower_block","upper_igniter"]:
		# Take the upper lead where the crossover left it. The routed
		# branch then seats the last 25 mm along the socket axis.
		var parked:=Models.model_node(Models.registry(),"shin-services-parked","LG-506-B__001_parked") if id=="lower_block" else Models.model_node(Models.registry(),"shin-services","LG-512__001.ign_u_wait")
		frames[step]=Models.finished_mesh(parked.mesh,node.transform.affine_inverse()*parked.transform)
		return frames[step]
	var slide: Vector3=PARKED if id=="lower_block" else AssemblyRuntime.vec(spec.back)
	var shift: Vector3=node.transform.basis.inverse()*slide*(1.0-float(step)/STROKES)
	var result:=ArrayMesh.new()
	for surface in home.get_surface_count():
		var arrays:=home.surface_get_arrays(surface)
		var vertices: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		for i in vertices.size():
			var at: Vector3=node.transform*vertices[i]
			var weight: float
			match id:
				"upper_igniter":weight=smoothstep(.43,.68,at.z)
				"lower_igniter":weight=1.0-smoothstep(.18,.42,at.x)
				"lower_block":weight=1.0-smoothstep(2.49,2.70,at.y)*clampf((.49-at.z)/.04,0.0,1.0) if at.y<2.70 else 0.0
			vertices[i]+=shift*weight
		arrays[Mesh.ARRAY_VERTEX]=vertices
		result.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
		result.surface_set_material(surface,home.surface_get_material(surface))
	frames[step]=result
	return result

func fitted_mesh(game: Node, sid: String) -> MeshInstance3D:
	for child in game.runtime.node("left_leg").get_children():
		if child.get_meta("slot_id","")==sid:return child
	return null

## Only the player's hand fit takes the approach. A reload always starts
## seated. The drawn mesh rides with the leg in its source frame.
func guide_upper(game: Node) -> void:
	upper=fitted_mesh(game,"upper_feeds")
	if not is_instance_valid(upper):return
	var side:=signf(upper.to_local(game.player.global_position).x)
	var home:=upper.position
	var noses:=home+Vector3(0,.978148,.207912)*.029
	var under:=noses+Vector3(0,0,-.13)
	upper.position=under+Vector3(side,-.2,0)*.82
	approach=upper.create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	approach.tween_property(upper,"position",under,.33)
	approach.tween_property(upper,"position",noses,.14)
	approach.tween_property(upper,"position",home,.11)

func guiding() -> bool:
	return approach!=null and approach.is_running()
