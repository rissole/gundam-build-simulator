class_name PhysicsLayers
extends RefCounted
## Collision layer bits; names match [layer_names] in project.godot.
const WORLD := 1
const LOOSE_PARTS := 2
const ASSEMBLIES := 4
const PLAYER := 8
const WORLD_MASK := WORLD | LOOSE_PARTS | ASSEMBLIES  # 7
const ALL := WORLD | LOOSE_PARTS | ASSEMBLIES | PLAYER  # 15
