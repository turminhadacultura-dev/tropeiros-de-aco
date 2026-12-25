extends Challenge
## Cada chave salva identifica a ação tomada. As alternativas não são uma lista de coleta.
const P := preload("res://scripts/pecas_trilhos.gd")
const FREIO := 0.65
var jogo
var _tempo := 0.0
var _ensaio := -1.0
var _peca: Node3D
var _letreiro: Label3D
var _onda: Node3D
var _som: AudioStreamPlayer3D
var _ultimo_som := -1
var _sons: Array[AudioStream] = []
var _placa: Label3D
var _rota := ""

func montar(g, s: CampSite, i: int, dados: Dictionary, ctx: Dictionary) -> void:
	jogo = g
	super.build(g.world, s, g.day, i, dados, ctx)
	var local := _clareira()
	var raiz := Node3D.new()
	add_child(raiz)
	raiz.global_position = local
	raiz.look_at(Vector3(s.global_position.x,local.y,s.global_position.z),Vector3.UP,true)
	match i:
		0:
			P.bancada(raiz)
			P.bloco(raiz,Vector3(0,0.88,0),Vector3(0.64,0.02,0.55),P.PAPEL)
			_peca = P.ferradura(raiz)
			_letreiro = P.texto(raiz,"J.A.",Vector3(0,1.25,0))
			_letreiro.hide()
			_alvo(raiz,"bilhete","Virar a ferradura",0.94)
		1:
			P.bloco(raiz,Vector3(0,0.04,0),Vector3(1.2,0.09,1.65),Color("634027"))
			for k in 3:
				P.objeto(raiz,"pegada",Vector3(0.14 if k==1 else -0.14,0.11,k*0.47-0.5))
			_alvo(raiz,"bota","Examinar o barro",0.16)
		2:
			P.bancada(raiz)
			P.bloco(raiz,Vector3(0,0.91,0),Vector3(1.25,0.14,0.72),P.FERRO)
			P.bloco(raiz,Vector3(0,0.99,0),Vector3(1.14,0.02,0.62),Color("439995"))
			_onda = P.bloco(raiz,Vector3(0,1.01,0),Vector3(1,0.02,0.045),Color("bdf6ff"))
			_letreiro = P.texto(raiz,"",Vector3(0,1.52,0))
			_escolha(raiz,-1.52,"mata","Apontar para o capão","CAPÃO")
			_escolha(raiz,1.52,"linha","Apontar para a linha","LINHA")
			_som = AudioStreamPlayer3D.new()
			raiz.add_child(_som)
			_som.max_distance = 14
			_som.bus = "Efeitos"
			_sons = [Ambience.make_whistle(),Ambience.make_train_whistle()]
		3:
			P.pilha(raiz)
			_peca = P.homem(raiz,false)
			var poste := Node3D.new()
			raiz.add_child(poste)
			poste.position = Vector3(0.26,0.14,-0.6)
			_placa = P.placa(poste,"14 h")
			_alvo(raiz,"troca","Espiar a troca atrás das toras",1.14)
		4:
			_escolha(raiz,-0.93,"real","Indicar o trem das 14 h","14 h")
			_escolha(raiz,0.93,"falso","Indicar o trem das 16 h","16 h")
			P.bloco(raiz,Vector3(1.38,1.08,0.09),Vector3(0.21,0.06,0.04),Color.BLACK)
		5:
			P.bancada(raiz)
			P.objeto(raiz,"panela",Vector3(-0.18,0.88,0))
			P.caneca(raiz,Vector3(0.36,0.88,0))
			_alvo(raiz,"tampa","Ler o recado na marmita",0.95)
		6:
			var luz := _lado(raiz,-1.45)
			P.homem(luz,true).rotation.y = PI
			P.bancada(luz)
			P.objeto(luz,"lampiao",Vector3(0,0.88,0))
			_alvo(luz,"rapaz","Responder ao rapaz",1.1)
			var lenha := _lado(raiz,1.45)
			P.pilha(lenha)
			P.homem(lenha,false)
			P.objeto(lenha,"chave_torta",Vector3(0,0.97,0))
			_alvo(lenha,"vigia","Ficar calado e espiar o vigia",1.0)
		7:
			_peca = P.vagao(raiz)
			_letreiro = P.texto(raiz,"",Vector3(0,1.55,0))
			_alvo(_peca,"freio","Sinalizar freio",0.89)
		8:
			for id in ["lampiao","chave"]:
				var portao := _lado(raiz,-1.36 if id=="lampiao" else 1.36)
				P.portao(portao,id=="lampiao")
				_alvo(portao,id,"Assobiar para o rapaz abrir" if id=="lampiao" else "Usar a chave do vigia",1.05)
			_atualizar_rota()

## Reserva espaço para os trilhos e verifica também o caminho entre a fogueira e a peça.
func _clareira() -> Vector3:
	var melhor := _spot(5.0,6.5)
	var melhor_nota := INF
	for i in 32:
		var rumo := Vector3.FORWARD.rotated(Vector3.UP,TAU*i/32.0)
		var local := rumo*5.9
		var lateral := rumo.cross(Vector3.UP)
		var centro := site.to_global(local)
		centro.y = world.height_at(centro.x,centro.z)
		var nota := 0.0
		for x in [-2.4,0.0,2.4]:
			var ponto := site.to_global(local + lateral*x)
			var altura := world.height_at(ponto.x,ponto.z)
			if altura < world.water_level+0.3 or not world.in_bounds(ponto.x,ponto.z,22.0):
				nota = INF
				break
			nota += absf(altura-centro.y)+world.sample(world.forest,ponto.x,ponto.z)
		for obstaculo in [Vector3(-1.2,0,-4.2),Vector3(-3.4,0,3),Vector3(2.6,0,-1.2),Vector3(2.6,0,2.2),Vector3(-1.5,0,-6)]:
			var folga := Geometry3D.get_closest_point_to_segment(obstaculo,rumo*2.0,local).distance_to(obstaculo)
			nota += maxf(3.1-folga,0.0)*4
		if nota < melhor_nota:
			melhor_nota = nota
			melhor = centro
	return melhor

func _lado(p: Node3D, x: float) -> Node3D:
	var n := Node3D.new()
	p.add_child(n)
	n.position.x = x
	var pos := n.global_position
	pos.y = world.height_at(pos.x,pos.z)
	n.global_position = pos
	return n

func _escolha(p: Node3D, x: float, id: String, acao: String, legenda: String) -> void:
	var n := _lado(p,x)
	P.placa(n,legenda)
	_alvo(n,id,acao,1.25)

func _alvo(n: Node3D, id: String, acao: String, altura: float) -> void:
	var t := _new_target(id,id,"pick")
	t.node = n
	t.base = n.global_position
	t.verb = acao
	t.label = acao
	t.focus_h = altura
	t.reach = 9.0 if id=="lampiao" else (5.5 if index in [2,3,7] else 3.8)
	_add_sparkle(t)

func caminho() -> String:
	# O salvo antigo sem escolha mantém a via da chave disponível.
	return "rapaz" if targets[0].found else "vigia"

func _atualizar_rota() -> void:
	# Partidas anteriores à revisão já podem ter passado pela sétima toca.
	var escolha = jogo.challenges[6]
	_rota = "lampiao" if escolha.caminho()=="rapaz" else "chave"
	for t in targets:
		t.node.visible = t.id == _rota

func restore(keys: Array) -> void:
	for t in targets:
		t.found = false
	super.restore(keys)
	if index == 8:
		_atualizar_rota()
		for t in targets:
			t.node.get_node("Folha").rotation.y = 1.54 if t.found else 0.0

func activate() -> void:
	super.activate()
	if index == 8:
		_atualizar_rota()

func best_focus(cam: Vector3, fwd: Vector3) -> Dictionary:
	if is_done():
		return {}
	if index == 8:
		if not jogo.collected[6]:
			return {}
		var t := targets[0] if _rota=="lampiao" else targets[1]
		var v := focus_point(t)-cam
		return t if active and v.length() <= t.reach and v.normalized().dot(fwd)>0.8 else {}
	return super.best_focus(cam,fwd)

func prompt_for(t: Dictionary) -> String:
	return "[E]  " + str(t.verb)

func is_done() -> bool:
	for t in targets:
		if t.found:
			return true
	return false

func checklist() -> Array[String]:
	if is_done():
		return ["✓  Pista decifrada"]
	if index==1:
		return ["Examine a marca da bota no barro."]
	if index==5:
		return ["Leia a marmita junto à caneca."]
	if index == 3 and _ensaio >= 0:
		return ["Continue olhando a placa." if _ensaio<2.2 else "[E]  Anote a troca de horário."]
	if index == 8:
		if not jogo.collected[6]:
			return ["Decida primeiro na toca 7."]
		return ["Mire no lampião e assobie de longe." if _rota=="lampiao" else "Abra a porteira com a chave."]
	return [str(spec.instruction)]

func _dica(texto: String) -> void:
	jogo.ui.show_toast(texto,3.5)

func mark_found(t: Dictionary, animate: bool) -> void:
	if is_done():
		return
	if animate:
		if not active:
			return
		match index:
			0:
				_letreiro.show()
				var virar := create_tween()
				virar.tween_property(_peca,"position:y",1.2,0.17)
				virar.parallel().tween_property(_peca,"rotation:x",PI,0.33)
				virar.parallel().tween_property(_peca,"position:x",0.37,0.32)
				virar.tween_property(_peca,"position:y",0.95,0.16)
			2:
				if t.id=="linha":
					_dica("A máquina faz ondas. Onde apitou com a água lisa?")
					return
			3:
				if _ensaio < 0:
					_ensaio = 0
					_dica("Olha a mão dele. Qual horário vai sumir?")
					return
				if _ensaio < 2.2:
					return
			4:
				if t.id=="real":
					_dica("14 h era a placa antiga. Qual mentira o vigia deixou à vista?")
					return
			6:
				if t.id=="rapaz":
					jogo._play(Ambience.make_whistle())
			7:
				if absf(_peca.position.x)>FREIO:
					_dica("Fora da faixa. Mire na listra central do vagão e tente de novo.")
					return
				_letreiro.text = "FREIO  •  RAMAL →"
				jogo._play(Ambience.make_bell())
			8:
				if not jogo.collected[6]:
					_dica("Volte à toca 7. O rapaz ainda espera sua resposta.")
					return
				if t.id != _rota:
					return
				if _rota=="lampiao":
					jogo._play(Ambience.make_whistle())
				create_tween().tween_property(t.node.get_node("Folha"),"rotation:y",1.54,0.45)
	super.mark_found(t,animate)
	if index == 6 and jogo.challenges.size()>8:
		jogo.challenges[8]._atualizar_rota()

func _process(delta: float) -> void:
	if not active or is_done() or jogo.state != jogo.State.PLAYING:
		return
	super._process(delta)
	_tempo += delta
	match index:
		2:
			var lado := 1 if fmod(_tempo,7.0)>=3.5 else 0
			_onda.visible = lado==1
			_onda.position.z = sin(_tempo*10.0)*0.25
			_letreiro.text = "Lembrança   •   apito longo →" if lado==1 else "← assobio curto   •   lembrança"
			if lado != _ultimo_som and jogo.player.global_position.distance_to(_som.global_position)<14:
				_ultimo_som = lado
				_som.position.x = 1.52 if lado==1 else -1.52
				_som.stream = _sons[lado]
				_som.play()
		3:
			if _ensaio >= 0 and _ensaio < 2.2 and jogo._focus_ch == self:
				_ensaio += delta
				_peca.position.x = lerpf(-0.88,0.95,clampf(_ensaio/2.2,0,1))
				if _ensaio >= 1.35:
					_placa.text = "16 h"
				if _ensaio >= 2.2:
					targets[0].verb = "Anotar a troca das 14 h pelas 16 h"
		7:
			_peca.position.x = sin(_tempo*0.92-PI/2)*1.65
			_letreiro.text = "▼  FREAR  [E]" if absf(_peca.position.x)<=FREIO else "Faixa de parada"
