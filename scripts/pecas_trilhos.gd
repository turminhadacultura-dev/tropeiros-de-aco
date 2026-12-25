extends RefCounted
## Peças exclusivas das tocas ferroviárias e instrumentos do pouso.
const TABUA := Color("885033")
const ESCURO := Color("462b20")
const FERRO := Color("26353a")
const LATAO := Color("dfa348")
const PAPEL := Color("ffe6a7")

static func bloco(p: Node3D, centro: Vector3, tamanho: Vector3, cor: Color) -> Node3D:
	var b := MeshBuf.new()
	Props.box(b, centro, tamanho * 0.5, cor)
	var n := Props._node(b)
	p.add_child(n)
	return n

static func texto(p: Node3D, legenda: String, pos: Vector3) -> Label3D:
	var l := Label3D.new()
	l.text = legenda
	l.font_size = 44
	l.pixel_size = 0.0026
	l.modulate = PAPEL
	l.outline_size = 10
	l.visibility_range_end = 10.0
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	p.add_child(l)
	l.position = pos
	return l

static func objeto(p: Node3D, id: String, pos: Vector3) -> Node3D:
	var n := Props.make(id)
	p.add_child(n)
	n.position = pos
	return n

static func homem(p: Node3D, rapaz: bool) -> Node3D:
	var n := Modelos.criar("personagens/corvo_capanga" if rapaz else "personagens/corvo_vigia")
	if not n:
		n = Props.make("lampiao")
	p.add_child(n)
	n.position = Vector3(-0.88, 0, -0.52)
	return n

static func bancada(p: Node3D) -> void:
	for x in [-0.49, 0.49]:
		bloco(p, Vector3(x, 0.39, 0), Vector3(0.12, 0.86, 0.64), ESCURO)
	for i in 3:
		bloco(p, Vector3(0, 0.82, (i-1)*0.27), Vector3(1.38, 0.09, 0.26), TABUA)

static func caneca(p: Node3D, pos: Vector3) -> Node3D:
	var b := MeshBuf.new()
	var lata := Color("b5c4c2")
	Props.tube(b, PackedVector3Array([Vector3.ZERO,Vector3.UP*0.22]), 0.115, lata, 16)
	Props.tube(b, PackedVector3Array([Vector3(0.1,0.18,0),Vector3(0.22,0.18,0),Vector3(0.22,0.05,0),Vector3(0.1,0.05,0)]),0.018,lata)
	var n := Props._node(b)
	p.add_child(n)
	n.position = pos
	return n

static func pilha(p: Node3D) -> void:
	var b := MeshBuf.new()
	for i in 4:
		var y := i * 0.24 + 0.13
		Props.tube(b,PackedVector3Array([Vector3(-1,y,0),Vector3(1,y,0)]),0.13,ESCURO,10)
		Props.tube(b,PackedVector3Array([Vector3(1,y,0),Vector3(1.01,y,0)]),0.105,LATAO,10)
	p.add_child(Props._node(b))

static func placa(p: Node3D, hora: String) -> Label3D:
	bloco(p, Vector3(0,0.65,0), Vector3(0.13,1.48,0.13), ESCURO)
	bloco(p, Vector3(0,1.25,0), Vector3(1.22,0.54,0.12), LATAO)
	bloco(p, Vector3(0,1.25,0), Vector3(1.16,0.48,0.14), FERRO)
	var l := texto(p,hora,Vector3(0,1.25,0.09))
	l.font_size = 72
	l.billboard = BaseMaterial3D.BILLBOARD_DISABLED
	return l

static func portao(p: Node3D, luz: bool) -> void:
	# Cerca do ramal. As duas entradas compartilham o batente, mas têm sinais distintos.
	for lado in [-1.0,1.0]:
		for k in range(1,4):
			var x: float = lado*(0.8+k*1.28)
			bloco(p,Vector3(x,0.57,0),Vector3(0.14,1.75,0.14),ESCURO)
			for y in [0.44,1.02]:
				bloco(p,Vector3(x-lado*0.64,y,0.04),Vector3(1.28,0.14,0.09),TABUA)
	for x in [-0.8,0.8]:
		bloco(p,Vector3(x,1,0),Vector3(0.17,2.2,0.17),ESCURO)
	bloco(p,Vector3(0,2.1,0),Vector3(2.05,0.19,0.35),TABUA)
	bloco(p,Vector3(0,2.23,0),Vector3(2.23,0.08,0.53),FERRO)
	var nome := texto(p,"RAMAL" if luz else "SERVIÇO",Vector3(0,2.1,0.19))
	nome.billboard = BaseMaterial3D.BILLBOARD_DISABLED
	nome.font_size = 50
	var folha := Node3D.new()
	p.add_child(folha)
	folha.name = "Folha"
	folha.position.x = -0.72
	for y in [0.44,1.02]:
		bloco(folha,Vector3(0.72,y,0),Vector3(1.44,0.2,0.1),TABUA)
	bloco(folha,Vector3(1.3,0.73,0.08),Vector3(0.12,0.78,0.1),FERRO)
	var diagonal := bloco(folha,Vector3.ZERO,Vector3(1.37,0.12,0.09),ESCURO)
	diagonal.position = Vector3(0.72,0.73,-0.07)
	diagonal.rotation.z = 0.42
	if not luz:
		bloco(folha,Vector3(1.3,0.94,0.15),Vector3(0.23,0.26,0.12),LATAO)
		bloco(folha,Vector3(1.3,0.94,0.22),Vector3(0.04,0.09,0.02),FERRO)
	if luz:
		objeto(folha,"lampiao",Vector3(1.2,1.13,0))
		var lamp := OmniLight3D.new()
		folha.add_child(lamp)
		lamp.position = Vector3(1.2,1.55,0.24)
		lamp.light_color = LATAO
		lamp.light_energy = 3.0

static func vagao(p: Node3D) -> Node3D:
	for i in range(-6,7):
		bloco(p,Vector3(i*0.4,0.06,0),Vector3(0.2,0.13,1.36),ESCURO)
	for z in [-0.46,0.46]:
		bloco(p,Vector3(0,0.16,z),Vector3(5.1,0.1,0.09),FERRO)
	bloco(p,Vector3(0,0.12,0.89),Vector3(1.3,0.08,0.35),PAPEL)
	var v := Node3D.new()
	p.add_child(v)
	for x in [-0.55,0.55]:
		var b := MeshBuf.new()
		for z in [-0.46,0.46]:
			Props.tube(b,PackedVector3Array([Vector3(x,0.43,z-0.07),Vector3(x,0.43,z+0.07)]),0.23,FERRO,16)
		v.add_child(Props._node(b))
	for y in [0.65,0.84,1.03]:
		bloco(v,Vector3(0,y,0),Vector3(1.62,0.17,1.12),TABUA)
	for x in [-0.72,0.72]:
		bloco(v,Vector3(x,0.88,0),Vector3(0.11,0.63,1.17),FERRO)
	bloco(v,Vector3(0,0.89,0),Vector3(0.1,0.63,1.19),PAPEL)
	return v

static func ferradura(p: Node3D) -> Node3D:
	# O modelo de coleta inclui um toco. Aqui só o ferro se move sobre o bilhete.
	var b := MeshBuf.new()
	var arco := Props._arc(Vector3.ZERO,0.22,-0.55,PI+0.55,22)
	Props.tube(b,arco,0.052,Color("343132"),10)
	for i in [2,5,8,14,17,20]:
		Props.ell(b,arco[i]+Vector3.UP*0.047,Vector3(0.016,0.01,0.016),LATAO)
	var n := Props._node(b)
	p.add_child(n)
	n.position = Vector3(0,0.95,0)
	return n
