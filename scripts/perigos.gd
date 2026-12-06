class_name Perigos
extends Node3D
## Perigos do caminho:
## - jararacas enroladas no capim e na mata (avisam com um chiado; quem chega
##   perto demais leva um bote);
## - casas de marimbondo penduradas em galhos secos (perto delas, o enxame ataca
##   e persegue; correndo ou pulando na água dá para escapar);
## - vigias do bando do Corvo rondando as tocas ainda não achadas (se virem o
##   jogador por tempo bastante, ele é pego e levado de volta para a estrada;
##   agachado [C], longe da luz da lanterna e atrás das árvores, ele passa).

signal ferido(dano: int, causa: String)
signal pego(site: int)
signal vigia_desconfiou

const SNAKE_WARN := 6.0
const SNAKE_BITE := 1.7
const NEST_TRIGGER := 3.6
const SWARM_SPEED := 6.2
const SWARM_GIVE_UP := 30.0
const VIGIA_FOV := 0.6          # cosseno do meio-ângulo de visão (~53°)
const VIGIA_RANGE_DAY := 19.0
const VIGIA_RANGE_NIGHT := 9.0

var world: WorldGen
var player: Player
var day: DayCycle
var vegetation: Vegetation
var enabled := true
var cobras: Array[Dictionary] = []
var ninhos: Array[Dictionary] = []
var vigias: Array[Dictionary] = []
## Maior desconfiança entre os vigias (0..1), para o HUD.
var detect := 0.0
var _rng := RandomNumberGenerator.new()
var _hiss: AudioStreamWAV
var _buzz: AudioStreamWAV
var _t := 0.0


func build(w: WorldGen, p: Player, d: DayCycle, seed_value: int, sites: Array[CampSite], avoid: Array[Vector3]) -> void:
	world = w
	player = p
	day = d
	_rng.seed = seed_value
	_hiss = Ambience.make_hiss()
	_buzz = Ambience.make_buzz_loop()
	# Jararacas: uma no meio do rastro de algumas tocas, outras espalhadas.
	for i in range(1, sites.size()):
		if i % 2 == 0:
			continue
		var path := world.site_path[i]
		var k := int(path.size() * _rng.randf_range(0.4, 0.7))
		var fwd := path[mini(k + 1, path.size() - 1)] - path[maxi(k - 1, 0)]
		var side := Vector3(-fwd.z, 0, fwd.x).normalized() * _rng.randf_range(1.2, 2.2) * (1.0 if _rng.randf() < 0.5 else -1.0)
		_add_snake(path[k] + side)
	var tries := 0
	while cobras.size() < 18 and tries < 4000:
		tries += 1
		var c := Vector3(_rng.randf_range(-WorldGen.HALF_X + 40.0, WorldGen.HALF_X - 40.0), 0, _rng.randf_range(-WorldGen.HALF_Z + 80.0, WorldGen.HALF_Z - 80.0))
		var td := world.trail_dist_at(c.x, c.z)
		var fo := world.sample(world.forest, c.x, c.z)
		if td < 7.0 or td > 60.0 or fo < 0.15 or fo > 0.7 or world.height_at(c.x, c.z) < world.water_level + 0.5:
			continue
		if not _far(c, avoid, 30.0) or not _far_d(c, cobras, 60.0):
			continue
		_add_snake(c)
	# Marimbondos: perto do rastro de algumas tocas e na beira da mata.
	for i in range(2, sites.size(), 3):
		var path := world.site_path[i]
		var k := int(path.size() * _rng.randf_range(0.3, 0.6))
		var fwd := path[mini(k + 1, path.size() - 1)] - path[maxi(k - 1, 0)]
		var side := Vector3(-fwd.z, 0, fwd.x).normalized() * _rng.randf_range(3.5, 5.0) * (1.0 if _rng.randf() < 0.5 else -1.0)
		_add_nest(path[k] + side)
	tries = 0
	while ninhos.size() < 10 and tries < 4000:
		tries += 1
		var c := Vector3(_rng.randf_range(-WorldGen.HALF_X + 40.0, WorldGen.HALF_X - 40.0), 0, _rng.randf_range(-WorldGen.HALF_Z + 80.0, WorldGen.HALF_Z - 80.0))
		var td := world.trail_dist_at(c.x, c.z)
		var fo := world.sample(world.forest, c.x, c.z)
		if td < 9.0 or td > 45.0 or fo < 0.3 or world.height_at(c.x, c.z) < world.water_level + 0.8:
			continue
		if not _far(c, avoid, 35.0) or not _far_d(c, ninhos, 120.0) or not _far_d(c, cobras, 15.0):
			continue
		_add_nest(c)
	# Vigias do bando nas tocas mais adiantadas da história.
	for i in range(3, sites.size()):
		_add_vigia(i, sites[i])


func _far(p: Vector3, list: Array[Vector3], d: float) -> bool:
	for q in list:
		if Vector2(p.x - q.x, p.z - q.z).length() < d:
			return false
	return true


func _far_d(p: Vector3, list: Array[Dictionary], d: float) -> bool:
	for q in list:
		var qp: Vector3 = q["home"]
		if Vector2(p.x - qp.x, p.z - qp.z).length() < d:
			return false
	return true


func _ground(p: Vector3) -> Vector3:
	return Vector3(p.x, world.height_at(p.x, p.z), p.z)


# ---------------------------------------------------------------- jararaca

func _add_snake(p: Vector3) -> void:
	p = _ground(p)
	var root := Node3D.new()
	root.name = "Jararaca%d" % cobras.size()
	add_child(root)
	root.global_position = p
	root.rotation.y = _rng.randf() * TAU
	var b := MeshBuf.new()
	var base := Color(0.46, 0.36, 0.22)
	var dark := Color(0.2, 0.14, 0.08)
	# Corpo enrolado em espiral, com as manchas em "V" escuras alternadas.
	var turns := 2.3
	var segs := 26
	var prev := Vector3.ZERO
	for k in segs + 1:
		var u := float(k) / segs
		var a := u * turns * TAU
		var r := lerpf(0.24, 0.06, u)
		var pt := Vector3(cos(a) * r, 0.035 + u * 0.05, sin(a) * r)
		if k > 0:
			Props.tube(b, PackedVector3Array([prev, pt]), lerpf(0.035, 0.03, u), dark if k % 3 == 0 else base, 6)
		prev = pt
	Props.tube(b, PackedVector3Array([Vector3(0.24, 0.03, 0), Vector3(0.3, 0.02, 0.12), Vector3(0.28, 0.015, 0.2)]), 0.018, base.darkened(0.2), 5)
	var body := MeshInstance3D.new()
	body.mesh = b.to_mesh(Props.vc_mat())
	body.visibility_range_end = 30.0
	root.add_child(body)
	# Pescoço e cabeça (ficam baixos; levantam em S quando ela se assusta).
	var neck := Node3D.new()
	neck.position = Vector3(0, 0.08, 0)
	root.add_child(neck)
	var hb := MeshBuf.new()
	Props.tube(hb, PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0.1, 0.04), Vector3(0, 0.2, -0.02), Vector3(0, 0.24, -0.1)]), 0.028, base, 6)
	Props.ell(hb, Vector3(0, 0.25, -0.15), Vector3(0.045, 0.024, 0.065), base.darkened(0.1))
	Props.ell(hb, Vector3(0, 0.258, -0.15), Vector3(0.03, 0.012, 0.05), dark)
	for sx in [-1.0, 1.0]:
		Props.ell(hb, Vector3(sx * 0.035, 0.26, -0.18), Vector3(0.008, 0.008, 0.008), Color(0.75, 0.6, 0.1))
	var head := MeshInstance3D.new()
	head.mesh = hb.to_mesh(Props.vc_mat())
	head.visibility_range_end = 30.0
	neck.add_child(head)
	neck.scale = Vector3(1, 0.35, 1)
	var snd := AudioStreamPlayer3D.new()
	snd.stream = _hiss
	snd.unit_size = 3.0
	snd.max_distance = 18.0
	root.add_child(snd)
	cobras.append({"n": root, "neck": neck, "snd": snd, "home": p, "alert": 0.0, "bite_cd": 0.0, "lunge": 0.0, "hiss_cd": 0.0})


func _snakes(dt: float, pp: Vector3) -> void:
	for c in cobras:
		var n: Node3D = c["n"]
		var d := Vector2(n.global_position.x - pp.x, n.global_position.z - pp.z).length()
		c["bite_cd"] = maxf(float(c["bite_cd"]) - dt, 0.0)
		c["hiss_cd"] = maxf(float(c["hiss_cd"]) - dt, 0.0)
		if d > 25.0 and float(c["alert"]) <= 0.0:
			continue
		var neck: Node3D = c["neck"]
		var near := d < SNAKE_WARN and not player.riding
		c["alert"] = clampf(float(c["alert"]) + (dt * 3.0 if near else -dt * 0.6), 0.0, 1.0)
		var al := float(c["alert"])
		neck.scale.y = lerpf(0.35, 1.0, al)
		if al > 0.05:
			var to := pp - n.global_position
			neck.global_rotation.y = lerp_angle(neck.global_rotation.y, atan2(-to.x, -to.z), clampf(dt * 6.0, 0.0, 1.0))
			if near and float(c["hiss_cd"]) <= 0.0:
				(c["snd"] as AudioStreamPlayer3D).play()
				c["hiss_cd"] = 2.6
		# Bote: o pescoço estica para a frente e volta.
		var lunge := maxf(float(c["lunge"]) - dt, 0.0)
		c["lunge"] = lunge
		neck.position = Vector3(0, 0.08, 0) + (-neck.global_basis.z * sin(lunge / 0.35 * PI) * 0.45 if lunge > 0.0 else Vector3.ZERO)
		if enabled and d < SNAKE_BITE and al > 0.5 and float(c["bite_cd"]) <= 0.0 and not player.riding:
			c["bite_cd"] = 4.0
			c["lunge"] = 0.35
			ferido.emit(1, "jararaca")


# ---------------------------------------------------------------- marimbondos

func _add_nest(p: Vector3) -> void:
	p = _ground(p)
	var root := Node3D.new()
	root.name = "Marimbondos%d" % ninhos.size()
	add_child(root)
	root.global_position = p
	root.rotation.y = _rng.randf() * TAU
	var b := MeshBuf.new()
	var wood := Color(0.35, 0.27, 0.19)
	# Galho seco espetado, com um braço de onde pende a casa de papel.
	Props.tube(b, PackedVector3Array([Vector3(0, -0.2, 0), Vector3(0.05, 1.3, 0), Vector3(0.02, 2.6, 0.05)]), 0.07, wood, 7)
	Props.tube(b, PackedVector3Array([Vector3(0.03, 2.25, 0), Vector3(0.5, 2.45, 0.05), Vector3(0.9, 2.5, 0.1)]), 0.035, wood, 6)
	Props.tube(b, PackedVector3Array([Vector3(0.04, 1.6, 0), Vector3(-0.35, 1.9, -0.1)]), 0.025, wood, 5)
	# Casa de papel cinza-pardo, em camadas (faixas mais escuras), com a boca embaixo.
	var paper := Color(0.58, 0.54, 0.46)
	Props.ell(b, Vector3(0.62, 2.14, 0.07), Vector3(0.17, 0.27, 0.17), paper)
	for k in 4:
		var y := 2.3 - k * 0.1
		var r := 0.17 * sqrt(maxf(1.0 - pow((y - 2.14) / 0.27, 2.0), 0.05)) + 0.006
		Props.ell(b, Vector3(0.62, y, 0.07), Vector3(r, 0.018, r), paper.darkened(0.25))
	Props.ell(b, Vector3(0.62, 1.95, 0.07), Vector3(0.12, 0.08, 0.12), paper.darkened(0.12))
	Props.ell(b, Vector3(0.62, 1.88, 0.07), Vector3(0.045, 0.02, 0.045), Color(0.1, 0.09, 0.08))
	Props.tube(b, PackedVector3Array([Vector3(0.62, 2.38, 0.07), Vector3(0.63, 2.5, 0.09)]), 0.025, wood, 5)
	var mi := MeshInstance3D.new()
	mi.mesh = b.to_mesh(Props.vc_mat())
	mi.visibility_range_end = 70.0
	root.add_child(mi)
	var nest_pos := root.global_transform * Vector3(0.62, 2.0, 0.07)
	# Enxame: 28 marimbondos (MultiMesh), poucos em volta da casa quando calmo.
	var bug := MeshBuf.new()
	Props.ell(bug, Vector3(0, 0, 0.012), Vector3(0.012, 0.012, 0.022), Color(0.15, 0.12, 0.05))
	Props.ell(bug, Vector3(0, 0, -0.018), Vector3(0.009, 0.009, 0.012), Color(0.75, 0.55, 0.1))
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = bug.to_mesh(Props.vc_mat())
	mm.instance_count = 28
	var swarm := MultiMeshInstance3D.new()
	swarm.multimesh = mm
	swarm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	swarm.extra_cull_margin = 4.0
	swarm.top_level = true
	root.add_child(swarm)
	var snd := AudioStreamPlayer3D.new()
	snd.stream = _buzz
	snd.unit_size = 2.0
	snd.max_distance = 22.0
	snd.volume_db = -8.0
	snd.autoplay = true
	snd.top_level = true
	root.add_child(snd)
	snd.global_position = nest_pos
	var seeds: Array[Vector3] = []
	for k in 28:
		seeds.append(Vector3(_rng.randf() * TAU, _rng.randf_range(0.6, 1.6), _rng.randf()))
	ninhos.append({"n": root, "home": p, "nest": nest_pos, "swarm": swarm, "snd": snd, "seeds": seeds,
		"state": "calmo", "c": nest_pos, "t": 0.0, "sting_cd": 0.0})


func _wasps(dt: float, pp: Vector3) -> void:
	var chest := pp + Vector3(0, 1.3 if not player.riding else 2.1, 0)
	for w in ninhos:
		var nest: Vector3 = w["nest"]
		var dn := Vector2(nest.x - pp.x, nest.z - pp.z).length()
		var st: String = w["state"]
		if st == "calmo" and dn > 60.0:
			continue
		var c: Vector3 = w["c"]
		var snd: AudioStreamPlayer3D = w["snd"]
		w["sting_cd"] = maxf(float(w["sting_cd"]) - dt, 0.0)
		match st:
			"calmo":
				c = nest
				var trigger := NEST_TRIGGER * (1.8 if player.is_running() else (0.7 if player.crouching else 1.0))
				if enabled and dn < trigger:
					w["state"] = "ataque"
					w["t"] = 0.0
					snd.volume_db = 2.0
			"ataque":
				w["t"] = float(w["t"]) + dt
				var to := chest - c
				c += to.normalized() * minf(SWARM_SPEED * dt, to.length())
				var in_water := pp.y < world.water_level - 0.25
				if float(w["t"]) > 14.0 or dn > SWARM_GIVE_UP or in_water or not enabled:
					w["state"] = "volta"
				elif c.distance_to(chest) < 1.3 and float(w["sting_cd"]) <= 0.0:
					w["sting_cd"] = 1.8
					ferido.emit(1, "marimbondo")
			"volta":
				var to := nest - c
				c += to.normalized() * minf(4.0 * dt, to.length())
				if to.length() < 0.2:
					w["state"] = "calmo"
					snd.volume_db = -8.0
		w["c"] = c
		snd.global_position = c
		# Cada marimbondo zanza em volta do centro do enxame.
		var active: bool = w["state"] != "calmo"
		var mm := (w["swarm"] as MultiMeshInstance3D).multimesh
		var seeds: Array = w["seeds"]
		var spread := 0.9 if active else 0.35
		for k in mm.instance_count:
			var s: Vector3 = seeds[k]
			if not active and k >= 7:
				mm.set_instance_transform(k, Transform3D(Basis().scaled(Vector3.ZERO), nest))
				continue
			var a := _t * s.y * 3.0 + s.x
			var off := Vector3(cos(a) * spread * (0.5 + s.z), sin(_t * 5.0 * s.y + s.x) * 0.4 * spread, sin(a * 1.3) * spread * (0.5 + s.z))
			var pos := c + off
			mm.set_instance_transform(k, Transform3D(Basis(Vector3.UP, a), pos))


# ---------------------------------------------------------------- vigias do Corvo

func _add_vigia(i: int, site: CampSite) -> void:
	var sp := site.global_position
	var gate: Vector3 = world.site_gate[i]
	var base := atan2(gate.z - sp.z, gate.x - sp.x)
	var pts: Array[Vector3] = []
	for k in 3:
		var a := base + (k - 1) * 0.85
		var r := _rng.randf_range(15.0, 19.0)
		var c := sp + Vector3(cos(a), 0, sin(a)) * r
		if world.height_at(c.x, c.z) < world.water_level + 0.3:
			c = sp + Vector3(cos(a), 0, sin(a)) * 12.0
		pts.append(_ground(c))
	var t := Tropeiro.new()
	t.name = "Vigia%d" % (i + 1)
	t.poncho_override = Color(0.09, 0.08, 0.08)
	t.hat_override = Color(0.06, 0.05, 0.05)
	add_child(t)
	t.build(900 + i * 37)
	t.global_position = pts[0]
	vigias.append({"n": t, "site": i, "center": sp, "pts": pts, "k": 0, "wait": _rng.randf_range(1.0, 4.0),
		"meter": 0.0, "active": true, "said": false, "seen": false})


## O jogo avisa quais tocas já foram achadas: ali o vigia some.
func set_vigia_active(site: int, on: bool) -> void:
	for v in vigias:
		if int(v["site"]) == site and bool(v["active"]) != on:
			v["active"] = on
			var t: Tropeiro = v["n"]
			if on:
				t.visible = true
			else:
				t.say("Eita! Vou avisar o Corvo!", 2.0)
				var tw := t.create_tween()
				tw.tween_interval(2.0)
				tw.tween_callback(func() -> void: t.visible = false)


## Raio em que o vigia enxerga o jogador agora.
func vigia_range() -> float:
	var r := lerpf(VIGIA_RANGE_DAY, VIGIA_RANGE_NIGHT, day.night if day else 0.0)
	if player.lantern_on():
		r = maxf(r, 28.0)
	if player.crouching:
		r *= 0.5
	elif player.riding:
		r *= 1.3
	return r


func _vigias(dt: float, pp: Vector3) -> void:
	detect = 0.0
	var head := player.camera.global_position
	var space := get_world_3d().direct_space_state
	for v in vigias:
		var t: Tropeiro = v["n"]
		if not bool(v["active"]):
			continue
		var tp := t.global_position
		var d := tp.distance_to(pp)
		t.set_lantern(day != null and day.night > 0.5)
		if d > 70.0:
			t.animate(0.0, dt, false)
			continue
		# Vê? (dentro do cone, do alcance e sem árvore no meio)
		var eye := tp + Vector3(0, 1.6, 0)
		var to := head - eye
		var fwd := -t.global_basis.z
		var seen := false
		var rng := vigia_range()
		if enabled and to.length() < rng and fwd.dot(to.normalized()) > VIGIA_FOV:
			var q := PhysicsRayQueryParameters3D.create(eye, head)
			q.exclude = [player.get_rid()]
			var hit := space.intersect_ray(q)
			seen = hit.is_empty() and not (vegetation != null and vegetation.bush_blocks(eye, head))
		# Ouve? (correndo perto, ou esbarrando nele)
		var heard := enabled and ((player.is_running() and d < 8.0) or (not player.crouching and d < 2.5))
		v["seen"] = seen
		var m := float(v["meter"])
		if seen:
			m += dt * (0.55 + 1.6 * (1.0 - to.length() / rng))
		elif heard:
			m += dt * 0.9
		else:
			m -= dt * 0.3
		m = clampf(m, 0.0, 1.0)
		v["meter"] = m
		detect = maxf(detect, m)
		if m >= 1.0:
			v["meter"] = 0.0
			v["said"] = false
			t.say("Te peguei, xereta! Volta pra estrada!", 3.0)
			pego.emit(int(v["site"]))
			continue
		var moved := 0.0
		if m > 0.3 or heard:
			# Desconfiado: para e vira para o jogador.
			var dir := pp - tp
			t.rotation.y = lerp_angle(t.rotation.y, atan2(-dir.x, -dir.z), clampf(dt * (3.0 if seen else 1.5), 0.0, 1.0))
			t.look_at_world(head, true)
			if not bool(v["said"]) and m > 0.35:
				v["said"] = true
				t.say(["Hein? Quem tá aí?", "Ouvi alguma coisa...", "Apareça, se for homem!"][_rng.randi() % 3], 2.5)
				vigia_desconfiou.emit()
		else:
			if m <= 0.05:
				v["said"] = false
			t.look_at_world(head, false)
			moved = _patrol(v, dt)
		t.animate(moved, dt, d < 40.0)


func _patrol(v: Dictionary, dt: float) -> float:
	var t: Tropeiro = v["n"]
	var pts: Array = v["pts"]
	if float(v["wait"]) > 0.0:
		v["wait"] = float(v["wait"]) - dt
		# Parado, olhando para fora da toca (vigiando a mata), virando devagar.
		var c: Vector3 = v["center"]
		var out := t.global_position - c
		var yaw := atan2(-out.x, -out.z) + sin(_t * 0.5 + float(v["site"])) * 0.7
		if v.has("face"):
			yaw = float(v["face"])   # testes e capturas: olhando para um ponto fixo
		t.rotation.y = lerp_angle(t.rotation.y, yaw, clampf(dt * 1.5, 0.0, 1.0))
		return 0.0
	var target: Vector3 = pts[int(v["k"])]
	var to := target - t.global_position
	to.y = 0.0
	if to.length() < 0.4:
		v["k"] = (int(v["k"]) + 1) % pts.size()
		v["wait"] = _rng.randf_range(3.0, 6.0)
		return 0.0
	var step := minf(1.1 * dt, to.length())
	var np := t.global_position + to.normalized() * step
	np.y = world.height_at(np.x, np.z)
	t.global_position = np
	t.rotation.y = lerp_angle(t.rotation.y, atan2(-to.x, -to.z), clampf(dt * 4.0, 0.0, 1.0))
	return step


# ---------------------------------------------------------------- laço

func _process(dt: float) -> void:
	if player == null:
		return
	_t += dt
	var pp := player.global_position
	_snakes(dt, pp)
	_wasps(dt, pp)
	_vigias(dt, pp)


## Depois de um desmaio ou de ser pego: enxames voltam, vigias se acalmam.
func calm_down() -> void:
	for w in ninhos:
		if w["state"] == "ataque":
			w["state"] = "volta"
	for v in vigias:
		v["meter"] = 0.0
		v["said"] = false
	detect = 0.0
