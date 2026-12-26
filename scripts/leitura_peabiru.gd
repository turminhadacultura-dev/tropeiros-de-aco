extends Challenge
## Ações da Fase 3. Uma leitura correta basta para ganhar a página.
const P := preload("res://scripts/pecas_peabiru.gd")
const RAIO := 2.1
const ATRASO := 2.4
var jogo
var trecho: Node3D
var movel: Node3D
var aviso: Label3D
var cortina: Array[Node3D] = []
var som: AudioStreamPlayer3D
var tempo := 0.0
var impacto := -1.0
var aberto := false
var alinhado := 0.0
var ultimo_z := INF
var distraiu := false
var _batida := -1
var luar: OmniLight3D

func montar(g, s: CampSite, i: int, dados: Dictionary, ctx: Dictionary) -> void:
	jogo = g
	super.build(g.world, s, g.day, i, dados, ctx)
	trecho = Node3D.new()
	add_child(trecho)
	trecho.global_position = _terreno()
	var centro := s.global_position
	centro.y = trecho.global_position.y
	trecho.look_at(centro, Vector3.UP, true)
	match index:
		0:
			P.fita(_alvo("fita", "Conferir a fita", -1.45, 1.12))
			P.sulco(_alvo("laje", "Examinar a pedra lisa", 1.45, 0.14))
		1:
			movel = P.muro(trecho)
			_alvo("agua", "Seguir a água", -1.5, 0.1)
		2:
			P.por(_alvo("mudo", "Escutar o tronco", -1.75, 1.1), Props.make("imbuia"))
			var tronco := _alvo("eco", "Escutar o tronco", 1.75, 1.1)
			movel = P.por(tronco, Props.make("imbuia"))
			aviso = P.legenda(tronco, 1.9)
			som = AudioStreamPlayer3D.new()
			tronco.add_child(som)
			som.stream = ChefeGuardiao._som_estrondo()
			som.bus = "Efeitos"
			som.volume_db = -7
			som.max_distance = 13
		3:
			var disco := P.grupo(trecho, 0, 2.5)
			_assentar(disco)
			P.aro(disco, 0.87, P.CLARA)
			aviso = P.legenda(disco, 0.45)
			P.forquilha(_alvo("perfil", "Alinhar as pontas", 0, 1.43, -1.35), true)
			var b := MeshBuf.new()
			Props.ell(b, Vector3(0,0.62,0.34), Vector3(0.49,0.91,0.38), P.ROCHA)
			P.por(trecho, Props._node(b))
		4:
			var guarda := Modelos.criar("personagens/corvo_vigia")
			movel = P.por(trecho, guarda if guarda else Props.make("lampiao"))
			aviso = P.legenda(trecho, 1.86)
			P.fita(P.grupo(trecho, 0, -1.75))
			P.sulco(_alvo("desvio", "Passar pela lateral", 1.65, 0.12))
		5:
			P.rastro(_alvo("fresco", "Examinar a lama", -1.38, 0.1), true)
			P.rastro(_alvo("seco", "Examinar as folhas", 1.38, 0.1), false)
			for k in 3:
				var caco := P.por(trecho, Props.make("ceramica_fragmento"), Vector3(0.22*sin(k*3.8),0.08,k*0.41-0.4))
				caco.scale *= 1.9
				caco.rotation.y = k*1.4
		6:
			cortina = P.cortina(_alvo("cipo", "Afastar os cipós", 0, 1.24))
			P.sulco(P.grupo(trecho, 0, -0.82))
		7:
			movel = P.pilar(_alvo("pilar", "Estalar o rebenque", 0, 1.13))
			P.aro(trecho, RAIO, P.OURO)
			aviso = P.legenda(trecho, 2.25)
		8:
			P.forquilha(_alvo("ponta", "Reconhecer o perfil", 1.6, 1.34), false)
			P.forquilha(_alvo("forquilha", "Reconhecer o perfil", -1.6, 1.34), true)
			luar = OmniLight3D.new()
			trecho.add_child(luar)
			luar.position = Vector3(0,3.25,1.6)
			luar.light_color = Color("94caff")
			luar.omni_range = 7.0
			luar.light_energy = 4.3
			luar.hide()
			for t in targets:
				t.needs = "night"

## Procura área plana com espaço para avançar em ambos os lados da passagem.
func _terreno() -> Vector3:
	var melhor := _spot(5.2, 6.5)
	var custo := INF
	for i in 32:
		var frente := Vector3.FORWARD.rotated(Vector3.UP, TAU*i/32.0)
		var lateral := frente.cross(Vector3.UP)
		var centro := site.to_global(frente*6.3)
		centro.y = world.height_at(centro.x, centro.z)
		var nota := 0.0
		for x in [-2.2, 0.0, 2.2]:
			for z in [-1.6, 0.0, 1.6]:
				var p := site.to_global(frente*(6.3+z)+lateral*x)
				var h := world.height_at(p.x,p.z)
				if not world.in_bounds(p.x,p.z,22) or h < world.water_level + 0.25 or _blocked(p):
					nota = INF
					break
				nota += absf(h-centro.y) + world.sample(world.forest,p.x,p.z)
				if site.to_local(p).distance_to(Vector3(-1.2,0,-4.2)) < 1.75:
					nota += 12
		if nota < custo:
			custo = nota
			melhor = centro
	return melhor

func _assentar(n: Node3D) -> void:
	var p := n.global_position
	n.global_position.y = world.height_at(p.x,p.z)

func _alvo(id: String, verbo: String, x: float, altura: float, z := 0.0) -> Node3D:
	var n := P.grupo(trecho, x, z)
	_assentar(n)
	var t := _new_target(id, id, "pick")
	t.node = n
	t.base = n.global_position
	t.focus_h = altura
	t.verb = verbo
	t.reach = 5.8 if index in [2,3,8] else 3.4
	if id not in ["fita", "mudo", "seco", "ponta"]:
		_add_sparkle(t)
	return n

func activate() -> void:
	super.activate()
	ultimo_z = INF

func is_done() -> bool:
	for t in targets:
		if t.found:
			return true
	return false

func restore(keys: Array) -> void:
	for t in targets:
		t.found = keys.has(t.key)
	impacto = -1
	ultimo_z = INF
	if index == 6:
		aberto = is_done()
		_abrir_rama()

func _abrir_rama() -> void:
	for i in cortina.size():
		cortina[i].position.x = (1.03 if i == 1 else -1.03) if aberto else 0.0

func best_focus(cam: Vector3, fwd: Vector3) -> Dictionary:
	if is_done() or index in [1,3,4] or aberto or impacto >= 0 or (index == 8 and day.night <= 0.5):
		return {}
	return super.best_focus(cam, fwd)

func prompt_for(t: Dictionary) -> String:
	return ("[Q]  " if index == 7 else "[E]  ") + str(t.verb)

func checklist() -> Array[String]:
	if is_done():
		return ["✓  Caminho encontrado"]
	if index == 6 and aberto:
		return ["Passe entre os cipós até a outra ponta da laje."]
	if index in [1,4,6] and trecho.to_local(jogo.player.global_position).z < -0.8 and (aberto or index != 6):
		return ["Volte ao lado da fogueira e passe em direção à mata."]
	if index == 7 and impacto >= 0:
		return ["Saia do círculo!"]
	if index == 8 and day.night <= 0.5:
		return ["Olhe para o fogo da toca e use [E] para esperar a noite."]
	return [str(spec.instruction)]

func _dica(msg: String) -> void:
	jogo.ui.show_toast(msg, 3.2)

func mark_found(t: Dictionary, animar: bool) -> void:
	if not active or is_done():
		return
	match t.id:
		"fita":
			_dica("A tinta ainda mancha os dedos. Quem gastou a pedra ao lado?")
		"mudo":
			_dica("Nada aqui. Espere a batida e veja qual casca se mexe.")
		"seco":
			_dica("Folhas inteiras sobre a sola. Procure o barro que ainda brilha.")
		"ponta":
			_dica("Falta uma ponta. Lembra da forquilha?")
		"cipo":
			aberto = true
			_abrir_rama()
			ultimo_z = trecho.to_local(jogo.player.global_position).z
		"pilar":
			_dica("Use o rebenque [Q] e se afaste.")
		"laje", "eco", "fresco", "forquilha":
			if need_met(t):
				super.mark_found(t, animar)

func estalar() -> void:
	if index == 7 and active and not is_done() and impacto < 0:
		var p := trecho.to_local(jogo.player.global_position)
		if Vector2(p.x,p.z).length() > RAIO:
			_dica("Entre no círculo para chamar o golpe.")
			return
		impacto = ATRASO
		jogo._play(Ambience.make_bell())
		aviso.text = "Afaste-se!"

func _passagem(p: Vector3) -> void:
	var centro: float = targets[0].node.position.x
	if absf(p.x-centro) < 0.92 and absf(p.z) < 0.9:
		if index == 4 and not distraiu:
			if absf(ultimo_z) >= 0.9:
				_dica("Ele viu! Recue um passo e espere que se vire.")
		elif index != 6 or aberto:
			if ultimo_z < 1.5 and ultimo_z > 0.0 and p.z <= 0.0:
				super.mark_found(targets[0], true)
	elif index == 1 and absf(p.x-1.5)<0.8 and absf(p.z)<0.9 and absf(ultimo_z)>=0.9:
		_dica("Só poeira. Siga a água na outra abertura.")
	ultimo_z = p.z

func update_gaze(cam: Vector3, fwd: Vector3, dt: float) -> Dictionary:
	if not active or index != 3 or is_done():
		return {}
	var pos := trecho.to_local(jogo.player.global_position)
	var no_disco := Vector2(pos.x,pos.z-2.5).length() <= 0.88
	aviso.text = "" if no_disco else "Pise aqui"
	if not no_disco or fwd.dot((focus_point(targets[0])-cam).normalized()) < 0.973:
		alinhado = 0.0
		return {}
	alinhado += dt
	if alinhado >= 1.0:
		super.mark_found(targets[0], true)
		return {}
	return {"label":"A forquilha", "progress":alinhado, "hint":""}

func _process(delta: float) -> void:
	if luar != null:
		luar.visible = day.night > 0.45 and active and not is_done()
	if not active or is_done() or jogo.state != jogo.State.PLAYING:
		return
	super._process(delta)
	var p := trecho.to_local(jogo.player.global_position)
	if absf(p.y)>2.3 or p.length_squared() > 225.0:
		ultimo_z = INF
		if impacto < 0:
			return

	tempo += delta
	match index:
		2:
			var pulso := fmod(tempo, 3.2)
			if _batida != int(tempo/3.2):
				_batida = int(tempo/3.2)
				som.play()
			movel.position.x = 0.078*sin(pulso*41.0) if pulso < 0.8 else 0.0
			aviso.text = "Toc… toc…" if pulso < 1.32 else ""
		4:
			var ciclo := fmod(tempo, 8.0)
			distraiu = ciclo > 2.5 and ciclo < 7.4
			movel.rotation.y = PI * (1.0-smoothstep(1.8,2.5,ciclo)+smoothstep(7.4,8.0,ciclo))
			aviso.text = "De costas" if distraiu else "De olho na passagem"
		7:
			if impacto >= 0:
				impacto = maxf(0.0, impacto-delta)
				aviso.text = "Impacto em %.1f s" % impacto
				movel.visible = sin(tempo*6.0)>0
				if impacto <= 0:
					impacto = -1
					movel.show()
					jogo._play(ChefeGuardiao._som_estrondo())
					if Vector2(p.x,p.z).length() > RAIO:
						aviso.text = ""
						super.mark_found(targets[0], true)
					else:
						aviso.text = "Tente de novo"
						_dica("A pancada caiu no círculo. Saia dele antes do golpe.")
	if index in [1,4,6]:
		_passagem(p)
