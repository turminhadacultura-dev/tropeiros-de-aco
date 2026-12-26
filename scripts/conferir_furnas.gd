extends RefCounted
## --fase=4 --selftest --so=ecos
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

func _eco(i: int) -> void:
	var k: int = jogo._cascata_da_toca(i)
	if k<0:
		return
	var c: Cascata = jogo._cascatas[k].node
	_confere(not jogo._era_cumprida(i),"eco pendente na entrada %d" % (i+1))
	jogo.gravidade.forcar("leve")
	jogo.player.velocity = Vector3.ZERO
	jogo.player.global_position = c.to_global(Vector3(0.2,Cascata.TOPO+0.05,0.45))
	jogo._look_from(jogo.player.global_position,c.cristal.global_position+Vector3.UP*0.4)
	await jogo._frames(8)
	_confere(jogo._focus_kind=="cascata","cristal no platô %d" % (i+1))
	await jogo._interact()
	_confere(jogo._era_cumprida(i),"eco do platô %d" % (i+1))

func testar(g) -> bool:
	jogo = g
	if g._fase.id_atual != 4:
		return g._check(false,"Use --fase=4 para testar os ecos.")
	var voz: bool = not g._args.has("gesto")
	g.dangers_on = false
	for i in 9:
		ch = g.challenges[i]
		await _eco(i)
		if g.stage[i]==0:
			g._arrive(i)
		g._close_story()
		var alvo: Vector3 = ch.focus_point(ch.targets[0])
		match i:
			0,8:
				await _usar(0)
				_confere(not ch.is_done(),"a cópia não entrega a página")
				await _usar(1)
			1:
				await _usar(1)
				_confere(not ch.is_done(),"uma ponta não vale por duas")
				await _usar(0)
			2:
				g.gravidade.forcar("pesada")
				await _posicao(0,0.3,alvo)
				g.player.velocity.y = Player.JUMP
				await g._frames(45)
				_confere(not ch.is_done(),"salto curto não chega ao aro")
				g.gravidade.forcar("leve")
				g.player.velocity.y = Player.JUMP
				await g._frames(40)
			3:
				await _posicao(1.5,2.4,alvo)
				await g._frames(46)
				_confere(not ch.is_done(),"lado oposto não alinha")
				await _posicao(-1.5,2.4,alvo)
				await g._frames(46)
			4:
				await _usar(1)
				await _usar(0)
				_confere(ch.passo==0 and not ch.is_done(),"senha incorreta permite recomeçar")
				for k in [1,2,0]:
					await _usar(k)
			5:
				await _usar(0 if voz else 1)
			6:
				ch.tempo = 1.5
				await g._frames(2)
				_confere(ch.pulso==voz,"a voz prolonga a pausa")
				ch.tempo = 2.8
				await _usar(0)
				_confere(not ch.is_done(),"sino tocando não libera página")
				ch.tempo = 0.1
				await _usar(0)
			7:
				g.gravidade.forcar("leve")
				await _usar(0,1.7,"golpe")
				_confere(not ch.is_done(),"golpe no chão não vale")
				g.player.velocity.y = Player.JUMP
				await g._frames(14)
				_confere(ch._alto()!=voz,"o gesto permite acertar mais cedo")
				if voz:
					await g._frames(11)
				await g._frames(2)
				var evento := InputEventAction.new()
				evento.action = "golpe"
				evento.pressed = true
				g._input(evento)
		await g.get_tree().create_timer(1.35).timeout
		if not g.collected[i] or g.state!=g.State.REWARD:
			return g._check(false,"recompensa da toca %d" % (i+1))
		g._close_reward()
		g._close_story()
		_confere(ch.found_keys().size()==1,"página da toca %d" % (i+1))
	g._save_progress()
	g.challenges[5].restore([])
	g._args.erase("selftest")
	var leu: bool = g._load_progress()
	g._args["selftest"] = true
	_confere(leu and g._chefe_liberado() and ch._escolha("voz" if voz else "braco"),"recarga guarda a escolha e libera a arena")
	return ok
