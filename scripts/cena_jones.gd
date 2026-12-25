class_name CenaJones
extends Node3D
## A cena do final secreto (Documento do Jogo §9.3): a fenda dourada se abre, o Dunkfield Jones sai
## dela e conversa com o Joaquim diante do Chico. Os textos são os de `CENAS_FINAL_SECRETO` (main.gd);
## este arquivo só encena: recebe a página em `ir_para()` e leva cada peça para o lugar dela.
##
## O palco olha para a câmera (−Z local): quem está em +X aparece à esquerda da tela.
## A câmera é própria; o main.gd devolve a do jogador no fim.

const DIST_CAMERA := 5.0
const ALTURA_CAMERA := 1.55
## Da Máquina até o palco (só na Fase 10).
const DIST_MAQUINA := 5.4
const ESCALA_MAQUINA := 0.8
const OURO := Color(1.0, 0.68, 0.2)

## Onde cada um fica no palco.
const LUGAR_FENDA := Vector3(-0.5, 0.0, 1.35)
const LUGAR_JONES := Vector3(-0.5, 0.0, -0.25)
## Um passo até o Chico, para entregar o relógio (as pernas ficam atrás do papel do texto).
const LUGAR_ENTREGA := Vector3(-0.35, 0.0, -1.75)
const LUGAR_JOAQUIM := Vector3(1.05, 0.0, 0.0)

## As páginas (índices de CENAS_FINAL_SECRETO): a fenda abre na 1 e se fecha na última.
const PAGINA_FENDA := 1
## Aqui o Jones estende o relógio de aço para o Chico (e a câmera chega mais perto).
const PAGINA_RELOGIO := 9
const FOV := 45.0
const FOV_RELOGIO := 40.0

var camera: Camera3D
var jones: Node3D
var joaquim: Tropeiro

var _fenda: Node3D
var _fenda_mats: Array[StandardMaterial3D] = []
var _faiscas: GPUParticles3D
var _luz: OmniLight3D
var _engrenagens: Array[Node3D] = []
var _y_jones := 0.0
var _y_entrega := 0.0
var _pagina := -1
var _ultima := 10
var _quem := ""
var _t := 0.0
## De 0 a 1, cada um anda sozinho para o seu alvo.
var _abre := 0.0
var _sai := 0.0
var _voa := 0.0
var _passo := 0.0
var _foco := Vector3.ZERO


## Acha onde montar a cena. `altura` é a função (x, z) -> chão. Com `maquina`, `base` é o centro da
## arena e o palco fica entre ela e a câmera; sem, a câmera fica na `base` (o jogador).
## Devolve {"pos", "rumo" (do palco para a câmera), "nota" (menor = melhor)}.
static func achar_lugar(altura: Callable, agua: float, bases: Array[Vector3], maquina: bool,
		espaco: PhysicsDirectSpaceState3D = null, ignorar: Array[RID] = []) -> Dictionary:
	var melhor := {}
	for base in bases:
		for k in 16:
			var d := Vector3(0, 0, 1).rotated(Vector3.UP, TAU * float(k) / 16.0)
			var o := base + d * (DIST_MAQUINA if maquina else -DIST_CAMERA)
			o.y = float(altura.call(o.x, o.z))
			var lado := d.cross(Vector3.UP)
			var cam := o + d * DIST_CAMERA
			cam.y = float(altura.call(cam.x, cam.z))
			var nota := absf(cam.y - o.y) * 1.5
			if minf(o.y, cam.y) < agua + 0.3:
				nota += 50.0
			var olho := cam + Vector3.UP * ALTURA_CAMERA
			for x: float in [-1.4, 0.0, 1.4]:
				var p := o + lado * x
				p.y = float(altura.call(p.x, p.z))
				nota += absf(p.y - o.y)
				# Nada entre a câmera e as pessoas: nem o morro, nem um tronco.
				var peito := p + Vector3.UP * 1.3
				var meio := olho.lerp(peito, 0.5)
				if float(altura.call(meio.x, meio.z)) > meio.y - 0.4:
					nota += 20.0
				if espaco != null:
					var q := PhysicsRayQueryParameters3D.create(olho, peito - d * 1.5)
					q.exclude = ignorar
					if not espaco.intersect_ray(q).is_empty():
						nota += 10.0
			if melhor.is_empty() or nota < float(melhor["nota"]):
				melhor = {"pos": o, "rumo": d, "nota": nota}
	return melhor


## Monta o palco (chame depois do `add_child`). `total` é o número de páginas.
func montar(lugar: Dictionary, altura: Callable, total: int, maquina: bool) -> void:
	_ultima = total - 1
	var rumo: Vector3 = lugar["rumo"]
	global_position = lugar["pos"]
	rotation.y = atan2(-rumo.x, -rumo.z)
	if maquina:
		var m := Modelos.criar("cenario/maquina_tempo")
		if m != null:
			m.scale = Vector3.ONE * ESCALA_MAQUINA
			add_child(m)
			m.position = _no_chao(Vector3(0, 0, DIST_MAQUINA), altura)

	_fenda = Modelos.criar_sem_giro("objetos/fenda_rasgo")
	if _fenda != null:
		add_child(_fenda)
		_fenda.position = _no_chao(LUGAR_FENDA, altura)
		_fenda.rotation.y = PI
		for no: Node in _fenda.find_children("*", "MeshInstance3D", true, false):
			var mi := no as MeshInstance3D
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			for s in mi.mesh.get_surface_count():
				var base := mi.mesh.surface_get_material(s)
				var contorno := base != null and base.resource_name.to_lower().begins_with("contorno")
				var mat := StandardMaterial3D.new()
				mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
				mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				mat.cull_mode = BaseMaterial3D.CULL_DISABLED
				mat.albedo_color = Color(1.0, 0.9, 0.55) if contorno else Color(0.95, 0.55, 0.1)
				mi.set_surface_override_material(s, mat)
				_fenda_mats.append(mat)
	_faiscas = Fenda._particulas(OURO, 0.09, 34, 1.8, false)
	# Faíscas redondas e macias: de perto, as da fenda comum parecem quadradinhos.
	var halo := Gradient.new()
	halo.set_color(0, Color.WHITE)
	halo.set_color(1, Color(1, 1, 1, 0))
	var bola := GradientTexture2D.new()
	bola.gradient = halo
	bola.fill = GradientTexture2D.FILL_RADIAL
	bola.fill_from = Vector2(0.5, 0.5)
	bola.fill_to = Vector2(0.5, 0.0)
	((_faiscas.draw_pass_1 as QuadMesh).material as StandardMaterial3D).albedo_texture = bola
	(_faiscas.process_material as ParticleProcessMaterial).emission_sphere_radius = 1.2
	add_child(_faiscas)
	_faiscas.position = _no_chao(LUGAR_FENDA, altura) + Vector3(0, 1.4, 0)
	_luz = OmniLight3D.new()
	_luz.light_color = OURO
	_luz.omni_range = 9.0
	add_child(_luz)
	_luz.position = _faiscas.position + Vector3(0, 0.6, -0.4)
	# Uma luz fraca na frente, para os rostos não sumirem à noite.
	var frente := OmniLight3D.new()
	frente.light_color = Color(1.0, 0.93, 0.84)
	frente.light_energy = 1.8
	frente.omni_range = 8.0
	frente.light_specular = 0.15   # senão a lente dos óculos estoura
	add_child(frente)
	frente.position = Vector3(0.3, 2.4, -3.2)

	for k in 5:
		var g := Modelos.criar("objetos/engrenagem_latao")
		if g == null:
			break
		add_child(g)
		_engrenagens.append(g)

	jones = ChefeCorpo.novo("dunkfield_jones")
	if jones != null:
		add_child(jones)
		_y_jones = _no_chao(LUGAR_JONES, altura).y
		_y_entrega = _no_chao(LUGAR_ENTREGA, altura).y
	joaquim = Tropeiro.new()
	joaquim.name = "JoaquimDaCena"
	joaquim.modelo_nome = "joaquim"
	add_child(joaquim)
	joaquim.build(1871)
	joaquim.position = _no_chao(LUGAR_JOAQUIM, altura)
	joaquim.rotation.y = 0.35

	if DisplayServer.get_name() != "headless":
		var som := AudioStreamPlayer.new()
		som.bus = "Efeitos"
		som.stream = Fenda.som_tique_taque()
		som.volume_db = -16.0
		add_child(som)
		som.play()

	camera = Camera3D.new()
	camera.fov = FOV
	camera.near = 0.06
	camera.far = 1600.0
	add_child(camera)
	var pc := _no_chao(Vector3(0, 0, -DIST_CAMERA), altura)
	camera.position = Vector3(pc.x, clampf(pc.y, -0.8, 0.8) + ALTURA_CAMERA, pc.z)
	_foco = _alvo_do_foco()
	_aplicar()


func _no_chao(local: Vector3, altura: Callable) -> Vector3:
	var g := to_global(local)
	g.y = float(altura.call(g.x, g.z))
	return to_local(g)


## Mostra a página `i`; `quem` é o nome de quem fala ("" = ninguém). Ao retomar um jogo salvo no
## meio da conversa, tudo já aparece no lugar.
func ir_para(i: int, quem: String) -> void:
	var retomando := _pagina < 0 and i > PAGINA_FENDA
	_gesto_do_relogio(i == PAGINA_RELOGIO, _pagina == PAGINA_RELOGIO)
	_pagina = i
	_quem = quem
	if retomando and i < _ultima:
		_abre = 1.0
		_sai = 1.0
	if _pagina != 0:
		_voa = 1.0
	if retomando:
		_foco = _alvo_do_foco()
	_aplicar()


## "Entregar" leva a mão até o Chico e "Oferecer" segura ali, em laço; depois ele volta ao parado.
func _gesto_do_relogio(agora: bool, antes: bool) -> void:
	if jones == null or agora == antes:
		return
	var anim := jones.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if anim == null or not anim.has_animation("Entregar"):
		return
	anim.clear_queue()
	if agora:
		anim.get_animation("Oferecer").loop_mode = Animation.LOOP_LINEAR
		anim.play("Entregar", 0.35)
		anim.queue("Oferecer")
	else:
		anim.play("Animation", 0.6)


func jones_em_cena() -> bool:
	return _pagina >= PAGINA_FENDA and _pagina < _ultima


func _process(delta: float) -> void:
	_t += delta
	_voa = move_toward(_voa, 1.0, delta / 5.0)
	_passo = move_toward(_passo, 1.0 if _pagina == PAGINA_RELOGIO else 0.0, delta / 1.4)
	if jones_em_cena():
		_abre = move_toward(_abre, 1.0, delta / 1.2)
		if _abre > 0.6:
			_sai = move_toward(_sai, 1.0, delta / 2.2)
	else:
		# Na despedida ele volta primeiro; só depois a fenda se fecha.
		_sai = move_toward(_sai, 0.0, delta / 1.8)
		if _sai <= 0.0:
			_abre = move_toward(_abre, 0.0, delta / 1.2)
	camera.fov = lerpf(camera.fov, FOV_RELOGIO if _pagina == PAGINA_RELOGIO else FOV, clampf(delta * 1.6, 0.0, 1.0))
	_foco = _foco.lerp(_alvo_do_foco(), clampf(delta * 1.6, 0.0, 1.0))
	if joaquim != null:
		var olha := camera.global_position
		if _quem == "Dunkfield Jones" and jones != null:
			# Meio de lado: olha para o Jones sem dar as costas ao Chico.
			olha = (jones.global_position + Vector3.UP * 2.0).lerp(camera.global_position, 0.3)
		joaquim.look_at_world(olha, true)
		joaquim.animate(0.0, delta, true)
	_aplicar()


## Para onde a câmera olha: baixo, porque o papel do texto cobre a parte de baixo da tela.
func _alvo_do_foco() -> Vector3:
	if _pagina == PAGINA_RELOGIO:
		return Vector3(-0.1, 1.37, -1.75)
	match _quem:
		"Dunkfield Jones": return Vector3(-0.15, 1.05, 0.0)
		"Joaquim": return Vector3(0.6, 0.85, 0.0)
	return Vector3(0.2, 0.95, 0.0)


func _aplicar() -> void:
	var respira := 1.0 + 0.03 * sin(_t * 2.2)
	if _fenda != null:
		_fenda.visible = _abre > 0.01
		_fenda.scale = Vector3(3.3 * maxf(_abre, 0.02) * respira, 1.35 * (0.3 + 0.7 * _abre), 1.0)
		for mat in _fenda_mats:
			mat.albedo_color.a = _abre
	if _faiscas != null:
		_faiscas.emitting = _abre > 0.05
	if _luz != null:
		_luz.light_energy = 3.0 * _abre * respira + 1.2 * float(_pagina == 0) * _voa
	if jones != null:
		var s := smoothstep(0.0, 1.0, _sai)
		jones.visible = _sai > 0.01
		jones.position = LUGAR_FENDA.lerp(LUGAR_JONES.lerp(LUGAR_ENTREGA, smoothstep(0.0, 1.0, _passo)), s)
		jones.position.y = lerpf(_y_jones, _y_entrega, _passo) + 0.03 * absf(sin((s + _passo) * PI * 3.0))
		# Dentro do rasgo ele ainda é pequeno: vem de longe.
		jones.scale = Vector3.ONE * lerpf(0.55, 1.0, smoothstep(0.0, 0.45, _sai))
		jones.rotation.y = lerp_angle(jones.rotation.y, -0.45 if _quem == "Joaquim" else -0.12, 0.05)
	for k in _engrenagens.size():
		# Sobem do alforje do Chico, dão uma volta no ar e se juntam onde a fenda vai abrir.
		var g := _engrenagens[k]
		g.visible = _pagina == 0 or _abre < 0.5 and _pagina == PAGINA_FENDA
		var a := TAU * (float(k) / 5.0 + smoothstep(0.1, 0.8, _voa))
		var raio := 0.95 * smoothstep(0.0, 0.3, _voa) * (1.0 - 0.8 * smoothstep(0.75, 1.0, _voa))
		var meio := Vector3(0.0, 0.7, -2.6).lerp(LUGAR_FENDA + Vector3(0, 1.75, -0.2), smoothstep(0.0, 0.5, _voa))
		g.position = meio + Vector3(cos(a) * raio, sin(a) * raio * 0.75, 0)
		g.scale = Vector3.ONE * lerpf(0.35, 0.6, smoothstep(0.0, 0.4, _voa))
		g.rotation.z = _t * (1.2 if k % 2 == 0 else -1.2)
	if camera != null and camera.is_inside_tree():
		camera.look_at(to_global(_foco))
