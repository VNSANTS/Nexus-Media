extends Node3D
## Original procedural voxel pilot. No external assets or network calls.

const DURATION := 10.0
var elapsed := 0.0
var actor: Node3D
var left_leg: Node3D
var right_leg: Node3D
var left_arm: Node3D
var right_arm: Node3D
var door: Node3D
var camera: Camera3D
var relic: MeshInstance3D
var glow: OmniLight3D
var materials: Dictionary = {}

func block(parent: Node3D, at: Vector3, dimensions: Vector3, color: Color) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = dimensions
	instance.mesh = mesh
	if not materials.has(color):
		var material := StandardMaterial3D.new()
		material.albedo_color = color
		material.roughness = 1.0
		materials[color] = material
	instance.material_override = materials[color]
	parent.add_child(instance)
	instance.position = at
	return instance

func pivot(parent: Node3D, at: Vector3) -> Node3D:
	var joint := Node3D.new()
	parent.add_child(joint)
	joint.position = at
	return joint

func tree(x: float, z: float) -> void:
	block(self, Vector3(x, 1.1, z), Vector3(0.55, 2.2, 0.55), Color("#76513d"))
	block(self, Vector3(x, 2.5, z), Vector3(2.1, 1.3, 2.0), Color("#345d45"))
	block(self, Vector3(x, 3.35, z), Vector3(1.4, 0.6, 1.4), Color("#52784d"))

func _ready() -> void:
	var environment_node := WorldEnvironment.new()
	var world := Environment.new()
	world.background_mode = Environment.BG_COLOR
	world.background_color = Color("#718a9c")
	world.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	world.ambient_light_color = Color("#b8cde0")
	world.ambient_light_energy = 0.7
	environment_node.environment = world
	add_child(environment_node)
	var sun := DirectionalLight3D.new()
	add_child(sun)
	sun.rotation_degrees = Vector3(-42, -35, 0)
	sun.light_color = Color("#ffe1b5")
	sun.light_energy = 1.1
	sun.shadow_enabled = true

	block(self, Vector3(0, -0.55, 0), Vector3(22, 1, 22), Color("#587b48"))
	for z in range(-8, 8):
		block(self, Vector3(0, -0.025, z), Vector3(1.8, 0.08, 0.98), Color("#ad9874") if z % 2 == 0 else Color("#bba785"))
	for coords in [Vector2(-4, -4), Vector2(4, -3), Vector2(-5, 1), Vector2(5, 2), Vector2(-3.5, 6), Vector2(4, 6)]:
		tree(coords.x, coords.y)
	# Cabin with a real opening at the front (+Z).
	var wood := Color("#8d654c")
	block(self, Vector3(-2.0, 1.4, -5), Vector3(1, 2.8, 4), wood)
	block(self, Vector3(2.0, 1.4, -5), Vector3(1, 2.8, 4), wood)
	block(self, Vector3(0, 1.4, -6.8), Vector3(4, 2.8, 0.4), wood)
	block(self, Vector3(-1.45, 1.4, -3.2), Vector3(1.15, 2.8, 0.4), wood)
	block(self, Vector3(1.45, 1.4, -3.2), Vector3(1.15, 2.8, 0.4), wood)
	block(self, Vector3(0, 2.5, -3.2), Vector3(1.75, 0.6, 0.4), wood)
	for i in range(3):
		block(self, Vector3(0, 2.95 + i * 0.34, -5), Vector3(5.5 - i * 1.4, 0.34, 4.7), Color("#423848"))
	door = pivot(self, Vector3(-0.86, 0, -2.96))
	block(door, Vector3(0.86, 1.1, 0), Vector3(1.72, 2.2, 0.16), Color("#4c3939"))
	block(door, Vector3(1.45, 1.05, 0.13), Vector3(0.13, 0.13, 0.13), Color("#d3b27a"))
	block(self, Vector3(0, 0.55, -4.8), Vector3(0.85, 1.1, 0.85), Color("#383b48"))
	relic = block(self, Vector3(0, 1.35, -4.8), Vector3(0.4, 0.4, 0.4), Color("#5ef9db"))
	var emissive := StandardMaterial3D.new()
	emissive.albedo_color = Color("#5ef9db")
	emissive.emission_enabled = true
	emissive.emission = Color("#27eab9")
	emissive.emission_energy_multiplier = 2.0
	relic.material_override = emissive
	glow = OmniLight3D.new()
	add_child(glow)
	glow.position = relic.position
	glow.light_color = Color("#44f4c9")
	glow.omni_range = 4.0
	glow.light_energy = 0.0

	actor = pivot(self, Vector3(0, 0, 3.2))
	var skin := Color("#dca27b")
	var jacket := Color("#315b81")
	var pants := Color("#343e58")
	block(actor, Vector3(0, 1.45, 0), Vector3(0.72, 0.86, 0.42), jacket)
	block(actor, Vector3(0, 2.17, 0), Vector3(0.68, 0.68, 0.68), skin)
	block(actor, Vector3(0, 2.51, 0), Vector3(0.70, 0.13, 0.70), Color("#49352d"))
	for x in [-0.17, 0.17]:
		block(actor, Vector3(x, 2.22, -0.346), Vector3(0.11, 0.10, 0.025), Color("#253041"))
	left_leg = pivot(actor, Vector3(-0.19, 1.02, 0))
	right_leg = pivot(actor, Vector3(0.19, 1.02, 0))
	for leg in [left_leg, right_leg]:
		block(leg, Vector3(0, -0.43, 0), Vector3(0.34, 0.86, 0.36), pants)
		block(leg, Vector3(0, -0.90, -0.04), Vector3(0.36, 0.18, 0.47), Color("#252832"))
	left_arm = pivot(actor, Vector3(-0.52, 1.8, 0))
	right_arm = pivot(actor, Vector3(0.52, 1.8, 0))
	for arm in [left_arm, right_arm]:
		block(arm, Vector3(0, -0.27, 0), Vector3(0.30, 0.54, 0.34), jacket)
		block(arm, Vector3(0, -0.63, 0), Vector3(0.30, 0.18, 0.34), skin)

	camera = Camera3D.new()
	add_child(camera)
	camera.current = true
	camera.fov = 48.0
	update_shot(0.0)

func update_shot(t: float) -> void:
	var walking := clampf(t / 4.0, 0.0, 1.0)
	actor.position.z = lerpf(3.2, -1.8, walking)
	var swing := sin(t * 10.0) * 0.48 * (1.0 - smoothstep(3.5, 4.0, t))
	left_leg.rotation.x = swing
	right_leg.rotation.x = -swing
	left_arm.rotation.x = -swing * 0.8
	right_arm.rotation.x = swing * 0.8 - 0.75 * smoothstep(4.0, 5.0, t) * (1.0 - smoothstep(5.3, 6.0, t))
	actor.position.y = absf(swing) * 0.045
	door.rotation.y = -1.5 * smoothstep(4.4, 6.0, t)
	relic.rotation.y = t * 1.4
	relic.position.y = 1.35 + sin(t * 2.5) * 0.12
	glow.position = relic.position
	glow.light_energy = smoothstep(5.5, 7.0, t) * 1.8
	if t < 4.0:
		camera.position = actor.position + Vector3(4.3, 2.8, 4.7)
		camera.look_at(actor.position + Vector3(0, 1.35, -0.8))
	elif t < 6.5:
		camera.position = Vector3(2.8, 2.2, 1.0)
		camera.look_at(Vector3(0, 1.3, -3.0))
	else:
		camera.position = Vector3(0.38, 1.9, -3.05 - (t - 6.5) * 0.22)
		camera.look_at(relic.position)

func _process(delta: float) -> void:
	update_shot(minf(elapsed, DURATION))
	elapsed += delta
	if elapsed >= DURATION and not OS.has_feature("movie"):
		elapsed = 0.0
