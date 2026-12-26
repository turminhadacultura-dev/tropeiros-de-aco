extends RefCounted
## --fase=3 --selftest --so=leitura
var jogo
var ch
var ok := true

func _confere(condicao: bool, texto: String) -> void:
	ok = jogo._check(condicao, texto) and ok

func _posicao(x: float, z: float, olhar: Vector3) -> void:
	var p: Vector3 = ch.trecho.to_global(Vector3(x,0,z))
	p.y = jogo.world.height_at(p.x,p.z)+0.06
	jogo.player.global_position = p
	jogo.player.velocity = Vector3.ZERO
	jogo._look_from(p, olhar)
	await jogo._frames(4)

func _usar(i: int, distancia := 2.45, acao := "interact") -> void:
	var t: Dictionary = ch.targets[i]
	await _posicao(t.node.position.x, distancia, ch.focus_point(t))
	_confere(jogo._focus_kind=="target" and jogo._focus_target.get("id")==t.id, "mira em "+str(t.id))
	var evento := InputEventAction.new()
	evento.action = acao
	evento.pressed = true
	jogo._input(evento)

func _passar(x: float) -> void:
	var para: Vector3 = ch.trecho.to_global(Vector3(x,1,-3))
	for z in [1.25,0.45,-0.22,-0.75]:
		await _posicao(x,z,para)

func _esperar(segundos: float) -> void:
	await jogo.get_tree().create_timer(segundos).timeout

func testar(g) -> bool:
	jogo = g
	if g._fase.id_atual != 3:
		return g._check(false,"Use --fase=3 para testar a leitura do caminho.")
	ok = g._test_peabiru()
	for i in 9:
		ch = g.challenges[i]
		if g.stage[i]==0:
			g._arrive(i)
		g._close_story()
		g.day.running = false
		g.day.hour = 14.0
		g.day.apply()
		match i:
			0:
				g._focus_vestigio = g._vestigios[0]
				g._ler_vestigio()
				_confere(g._vestigios[0].node.visible and not ch.is_done(),"conferir vestígio mantém a peça no lugar")
				await _usar(0)
				_confere(not ch.is_done(), "fita falsa não libera a página")
				await _usar(1)
			1:
				await _passar(1.5)
				_confere(not ch.is_done(),"passagem seca não vale")
				await _passar(-1.5)
			2:
				await _usar(0)
				_confere(not ch.is_done(),"tronco mudo permite outra tentativa")
				await _usar(1)
			3:
				var fp: Vector3 = ch.focus_point(ch.targets[0])
				await _posicao(1.6,2.5,fp)
				await _esperar(1.1)
				_confere(not ch.is_done(),"fora do disco não há alinhamento")
				await _posicao(0,2.5,fp)
				await _esperar(1.15)
			4:
				ch.tempo = 0
				await _passar(1.65)
				_confere(not ch.is_done(),"vigia atento barra a passagem")
				ch.tempo = 3.0
				await _passar(1.65)
			5:
				await _usar(1)
				_confere(not ch.is_done(),"folhas secas denunciam o rastro velho")
				await _usar(0)
			6:
				await _passar(0)
				_confere(not ch.is_done(), "cipó fechado impede o atalho")
				await _usar(0)
				_confere(ch.aberto and not ch.is_done(), "a passagem aberta ainda exige atravessar")
				await _passar(0)
			7:
				await _usar(0,1.55,"golpe")
				_confere(ch.impacto>0,"o rebenque atrai a pancada")
				await _esperar(2.65)
				_confere(not ch.is_done(),"ficar no círculo não vale")
				await _usar(0,1.55,"golpe")
				await _posicao(0,3.45,ch.focus_point(ch.targets[0]))
				await _esperar(2.65)
			8:
				_confere(ch.pending_need()=="night","de dia a fogueira oferece descanso")
				var pos: Vector3 = ch.site.global_position
				var fogo: Vector3 = ch.trecho.to_local(pos)
				await _posicao(fogo.x,fogo.z-2.3,pos+Vector3.UP*0.4)
				_confere(g._focus_kind=="fire","mira na fogueira da toca")
				await g._interact()
				_confere(g.day.night>0.5,"descanso traz a noite")
				await _usar(0)
				_confere(not ch.is_done(),"a ponta simples não vale")
				await _usar(1)
		await _esperar(1.3)
		if not g.collected[i] or g.state!=g.State.REWARD:
			return g._check(false,"recompensa da toca %d" % (i+1))
		g._close_reward()
		g._close_story()
		_confere(ch.found_keys().size()==1,"uma ação e uma página na toca %d" % (i+1))
	g._save_progress()
	g._args.erase("selftest")
	var leu: bool = g._load_progress()
	g._args["selftest"] = true
	_confere(leu and g._chefe_liberado() and g.challenges[6].aberto,"recarga mantém a cortina aberta e libera o Guardião")
	return ok
