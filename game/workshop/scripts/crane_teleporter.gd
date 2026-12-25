extends Node3D
## The crane teleporter (models/workshop/crane_teleporter.py): a pad the player
## walks onto, a waist-high rail and one large button that stands them on the
## crane platform (user, 2026-12-25: "a pad you stand on, with a waist-high rail
## and large operation button"). service_crane.gd owns what the button does.
## Model frame: the pad's middle on the floor, open to +Z, the button at -Z.
const RigKit = preload("res://scripts/rig_kit.gd")
const MODEL = "crane_teleporter"
const PLAYER_NAME = "crane teleporter"
## The amber of the model's `glow` and `glass`, and how much of it the unlit
## glass keeps. The manual's cue is yellower (#FFC71F).
const GLOW = Color("f08a10")
const GLASS = Color("c96f0c")
const UNLIT = .24
const GLASS_ALPHA = .64
## How bright the lamps burn. At rest they are low and steady, or the pad would
## always look like the manual's next step. The button alone answers the player:
## bright while E at it works, dark while something refuses it.
const IDLE = .3
const READY = 1.6
const FLARE = 5.0
enum State {IDLE,READY,REFUSED}
const BUTTON = [IDLE,READY,0.0]
## The press: how far the button sinks, and its seconds down and back up. Every
## lamp flares with it.
const SINK = .014
const DOWN_SECONDS = .08
const BACK_SECONDS = .4
## The pad's edge is walked up like a ramp, as every stair is: [radius, height].
const RAMP = [[.74,0.0],[.50,.12]]
const RAMP_SIDES = 24
## The posts' and the rail's places round the pad, in degrees from the button.
const POSTS = [-72,-24,24,72]
const RADIUS = .53
const RAIL_ARC = 156
const RAIL_BOXES = 6
const RAIL_SIZE = Vector2(.09,.10)
const RAIL_Y = 1.12
const POST_SIZE = Vector2(.08,1.17)
## The button's housing along the button's own axis: radius, from, to. It ends
## under the pressed face, so nothing solid hides the hand's point.
const HOUSING = [.142,-.10,.006]
var button: MeshInstance3D
## Where the hand presses: the point the prompt and the player's aim go to.
var hand: Node3D
var lamps := {}
## Set by service_crane.gd: what E at the button would do, and a press under way.
var state := State.IDLE
var pressed := false
## 0 at rest, 1 with the button down and the lamps at full flare.
var _down := 0.0
var _shown := [State.IDLE,0.0]
var _button_up: Transform3D

func setup(at: Vector3, yaw: float) -> void:
	name = "CraneTeleporter";position = at;rotation.y = deg_to_rad(yaw)
	RigKit.add(self,MODEL,["CraneTeleporter","Duct"]).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	lamps = {"glow":_lamp(GLOW),"glass":_lamp(GLASS,GLASS_ALPHA),"button":_lamp(GLOW)}
	for node in ["Lamp_Floor","Lamp_Rim","Lamp_Posts"]:_light(RigKit.lens(self,MODEL,node,RigKit.at(MODEL,node)))
	button = RigKit.lens(self,MODEL,"Button",RigKit.at(MODEL,"Button"))
	button.material_override = lamps.button;_button_up = button.transform
	hand = Node3D.new();hand.name = "Hand";add_child(hand);hand.transform = RigKit.at(MODEL,"Hand")
	_make_solids()

func physics(delta: float) -> void:
	_down = move_toward(_down,float(pressed),delta/(DOWN_SECONDS if pressed else BACK_SECONDS))
	if _shown == [state,_down]:return
	_shown = [state,_down]
	button.transform = _button_up.translated_local(Vector3.DOWN*SINK*_down)
	for part in lamps:lamps[part].emission_energy_multiplier = lerpf(BUTTON[state] if part == "button" else IDLE,FLARE,_down)

func _lamp(colour: Color, alpha: float = 1.0) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(colour.srgb_to_linear()*UNLIT,1).linear_to_srgb()
	material.albedo_color.a = alpha
	if alpha < 1:material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.roughness = .25
	material.emission_enabled = true;material.emission = colour;material.emission_energy_multiplier = IDLE
	return material

## Each lamp surface by its own paint: the glass, or the light behind it.
func _light(lens: MeshInstance3D) -> void:
	for surface in lens.mesh.get_surface_count():
		var paint: String = lens.mesh.surface_get_material(surface).resource_name
		lens.set_surface_override_material(surface,lamps["glass" if paint.begins_with("glass") else "glow"])

func _make_solids() -> void:
	var body := StaticBody3D.new();body.name = "CraneTeleporterSolid";body.collision_layer = PhysicsLayers.WORLD
	body.set_meta("player_name",PLAYER_NAME);add_child(body)
	var pad := ConvexPolygonShape3D.new();var points := PackedVector3Array()
	for ring in RAMP:
		for i in RAMP_SIDES:points.append(Vector3(ring[0]*sin(TAU*i/RAMP_SIDES),ring[1],ring[0]*cos(TAU*i/RAMP_SIDES)))
	pad.points = points
	_solid(body,pad,Transform3D.IDENTITY)
	for angle in POSTS:
		var post := CylinderShape3D.new();post.radius = POST_SIZE.x;post.height = POST_SIZE.y
		_solid(body,post,_round(angle,POST_SIZE.y/2))
	var arc := float(RAIL_ARC)/RAIL_BOXES
	for i in RAIL_BOXES:
		var bar := BoxShape3D.new();bar.size = Vector3(2*(RADIUS+RAIL_SIZE.x/2)*tan(deg_to_rad(arc/2)),RAIL_SIZE.y,RAIL_SIZE.x)
		_solid(body,bar,_round((i+.5)*arc-RAIL_ARC/2.0,RAIL_Y))
	var housing := CylinderShape3D.new();housing.radius = HOUSING[0];housing.height = HOUSING[2]-HOUSING[1]
	_solid(body,housing,RigKit.at(MODEL,"Button").translated_local(Vector3.UP*(HOUSING[1]+HOUSING[2])/2))

func _solid(body: StaticBody3D, shape: Shape3D, at: Transform3D) -> void:
	var collision := CollisionShape3D.new();collision.shape = shape;collision.transform = at;body.add_child(collision)

## A place on the rail's circle, facing the pad's middle.
func _round(degrees: float, y: float) -> Transform3D:
	var turn := deg_to_rad(degrees)
	return Transform3D(Basis(Vector3.UP,-turn),Vector3(RADIUS*sin(turn),y,-RADIUS*cos(turn)))
