extends Challenge
const P := preload("res://scripts/pecas_peabiru.gd")
const F := preload("res://scripts/pecas_furnas.gd")
const ORDEM := [1, 2, 0]
var jogo
var trecho: Node3D
var cantis: Array[Node3D] = []
var movel: Node3D
var aviso: Label3D
var tempo := 0.0
var passo := 0
var pulso := false
var firme := 0.0

func montar(g, s: CampSite, i: int, dados: Dictionary, ctx: Dictionary) -> void:
	jogo = g
	super.build(g.world, s, g.day, i, dados, ctx)
	trecho = P.grupo(self,0)
	trecho.global_position = _clareira()
	trecho.look_at(Vector3(s.global_position.x,trecho.global_position.y,s.global_position.z),Vector3.UP,true)
	match i:
		0:
			F.espelho(_alvo("parado",-1.28,"Examinar o vidro"),F.VIOLETA)
			movel = F.espelho(_alvo("balanco",1.28,"Examinar o vidro"),F.GELO)
		1:
			F.sino(_alvo("duplo",-1.34,"Tocar os dois cristais"),2)
			F.sino(_alvo("simples",1.34,"Tocar o cristal"),1)
		2:
			var salto := _alvo("salto",0,"",1.65)
			F.aro(salto,1.15,F.OURO)
			movel = F.aro(salto,1.15,F.GELO)
			movel.position.y = 1.32
			for x in [-1.15,1.15]:
				F.joia(P.grupo(salto,x),F.GELO,1.4)
		3:
			var espelho := _alvo("inversao",0,"")
			F.portal(espelho,1.04,1.19,F.VIOLETA)
			movel = F.joia(espelho,F.GELO)
			F.portal(P.grupo(espelho,0.74),0.29,1.18,F.OURO)
			for x in [-1.5,0.0,1.5]:
				var piso := P.grupo(espelho,x,2.4)
				_assentar(piso)
				F.aro(piso,0.68,F.VIOLETA)
		4:
			for k in 3:
				F.sino(_alvo("som%d" % k,(k-1)*1.65,"Tocar %d" % (k+1)),k+1)
		5:
			F.espelho(_alvo("voz",-1.28,"Guardar a voz · pulso mais longo"),F.GELO)
			F.espelho(_alvo("braco",1.28,"Guardar o gesto · alvo mais baixo"),F.OURO)
		6:
			var sino := _alvo("pausa",0,"Abafar o sino")
			movel = F.sino(sino,3)
			aviso = P.legenda(sino,2.52)
		7:
			var peito := _alvo("peito",0,"Golpear no salto",1.95)
			F.aro(peito,2.0,F.OURO)
			movel = F.espelho(peito,F.VIOLETA)
			aviso = P.legenda(peito,2.74)
		8:
			for k in 2:
				var n := _alvo("marca" if k else "inteiro",1.22 if k else -1.22,"Examinar o cantil")
				F.base(n)
				cantis.append(F.cantil(n,k==1))

func _assentar(n: Node3D) -> void:
	n.global_position.y = world.height_at(n.global_position.x,n.global_position.z)

func _alvo(id: String, x: float, verbo: String, h := 1.25) -> Node3D:
	var n := P.grupo(trecho,x)
	_assentar(n)
	var t := _new_target(id,id,"pick")
	t.node = n
	t.base = n.global_position
	t.verb = verbo
	t.focus_h = h
	t.reach = 4.6
	if id not in ["parado","simples","inteiro"]:
		_add_sparkle(t)
	return n

func is_done() -> bool:
	for t in targets:
		if t.found:
			return true
	return false

func restore(keys: Array) -> void:
	for t in targets:
		t.found = keys.has(t.key)
	passo = 0
	firme = 0.0

func _escolha(id: String) -> bool:
	return jogo.challenges[5].found_keys().has(id+"#0")

func checklist() -> Array[String]:
	if is_done():
		return ["✓ Eco reconhecido"]
	if not jogo._era_cumprida(index):
		return ["Procure a cascata na entrada da picada."]
	var linhas: Array[String] = [str(spec.instruction)]
	if index == 4:
		linhas.append("Notas certas · %d/3" % passo)
	if index == 6 and _escolha("voz"):
		linhas.append("Voz guardada · pausa prolongada")
	if index == 7 and _escolha("braco"):
		linhas.append("Gesto guardado · alvo mais baixo")
	return linhas

func best_focus(cam: Vector3, fwd: Vector3) -> Dictionary:
	if is_done() or index in [2,3]:
		return {}
	# Durante o salto a câmera passa acima do alvo. Preserve a mira horizontal.
	if index == 7 and active and targets[0].node.global_position.distance_to(cam)<4.6:
		var ate: Vector3 = targets[0].node.global_position-cam
		if Vector2(ate.x,ate.z).normalized().dot(Vector2(fwd.x,fwd.z).normalized())>0.8:
			return targets[0]
	return super.best_focus(cam,fwd)

func prompt_for(t: Dictionary) -> String:
	return ("[Q] " if index==7 else "[E] ")+str(t.verb)

func _dica(texto: String) -> void:
	jogo.ui.show_toast(texto,2.5)

func mark_found(t: Dictionary, animar: bool) -> void:
	if not active or is_done():
		return
	if not jogo._era_cumprida(index):
		_dica("Falta ouvir o cristal no alto da cascata da entrada.")
		return
	match index:
		0,1,8:
			if t.id in ["parado","simples","inteiro"]:
				_dica({0:"Vidro parado. Procure a pedra que dança.",1:"Uma só voz. O eco pediu duas.",8:"Metal sem um risco. Onde está o amassado?"}[index])
				return
		2,3:
			return
		4:
			if t != targets[ORDEM[passo]]:
				passo = 0
				_dica("O eco se perdeu. Recomece com dois cristais.")
				return
			passo += 1
			jogo._play(jogo._chime)
			if passo < 3:
				return
		6:
			if not pulso:
				_dica("Espere a luz encolher e o aviso de silêncio.")
				return
		7:
			_dica("Use o rebenque [Q] no alto do salto.")
			return
	super.mark_found(t,animar)

func _alto() -> bool:
	var p: Vector3 = jogo.player.global_position
	var altura := p.y-world.height_at(p.x,p.z)
	return jogo.gravidade.leve() and not jogo.player.is_on_floor() and altura >= (0.6 if index==7 and _escolha("braco") else 1.12)

func golpear() -> void:
	if not active or is_done() or index!=7:
		return
	var p := trecho.to_local(jogo.player.global_position)
	if Vector2(p.x,p.z).length()>2.0 or not _alto():
		_dica("Dentro do círculo, pule no ar leve. Acerte a luz no alto.")
		return
	super.mark_found(targets[0],true)

func _process(delta: float) -> void:
	if not active or is_done() or jogo.state != jogo.State.PLAYING:
		return
	super._process(delta)
	tempo += delta
	var p := trecho.to_local(jogo.player.global_position)
	var perto := Vector2(p.x,p.z).length()
	match index:
		0:
			movel.position.x = 0.34*sin(tempo*3.4)
		2:
			if perto<=1.15 and _alto():
				super.mark_found(targets[0],true)
		3:
			movel.position.x = clampf(-p.x*0.5,-1.35,1.35)
			var alinhado := absf(movel.position.x-0.74)<0.21 and absf(p.z-2.4)<0.7 and absf(p.y)<1.25
			firme = firme+delta if alinhado else 0.0
			movel.scale = Vector3.ONE*(0.55 if alinhado else 0.85)
			if firme>=0.65:
				super.mark_found(targets[0],true)
		6:
			var janela := 2.2 if _escolha("voz") else 1.15
			var agora := fmod(tempo,3.6)<janela
			if pulso and not agora and perto<7:
				jogo._play(jogo._chime)
			pulso = agora
			movel.scale = Vector3.ONE*(0.17 if pulso else 0.76)
			aviso.text = "Silêncio · E" if pulso else "Toc…"
		7:
			var alto := perto<=2.0 and _alto()
			movel.position.y = (1.53 if _escolha("braco") else 2.05) if alto else 1.26
			aviso.text = "Golpeie! [Q]" if alto else ("Pule" if jogo.gravidade.leve() else "Aguarde o ar leve")
		8:
			for k in cantis.size():
				cantis[k].position.y = 1.23+0.12*sin(tempo*2.0+targets[k].phase)

## Reserva a frente da instalação para o jogador e evita a bandeira e a barraca.
func _clareira() -> Vector3:
	var melhor := _spot(5.6,6.4)
	var custo := INF
	for i in 24:
		var eixo := Vector3.BACK.rotated(Vector3.UP,TAU*i/24.0)
		var centro := site.to_global(eixo*6.6)
		centro.y = world.height_at(centro.x,centro.z)
		var nota := 0.0
		for x in [-1.8,0.0,1.8]:
			for r in [3.5,5.2,6.6]:
				var local: Vector3 = eixo*r+eixo.cross(Vector3.UP)*x
				var p := site.to_global(local)
				if _blocked(p) or local.distance_to(Vector3(-1.2,0,-4.2))<1.8:
					nota += 10.0
				if not world.in_bounds(p.x,p.z,24):
					nota = INF
					break
				nota += absf(world.height_at(p.x,p.z)-centro.y)+world.sample(world.forest,p.x,p.z)
		if nota < custo:
			custo = nota
			melhor = centro
	return melhor
