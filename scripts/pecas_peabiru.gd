extends RefCounted
## Cenografia das tocas do Peabiru. +Z olha para a fogueira.
const ROCHA := Color("655e54")
const MUSGO := Color("5d722b")
const CLARA := Color("d7ba81")
const BARRO := Color("783f26")
const OURO := Color("ebac39")
const FERRO := Color("282831")

static func por(p: Node3D, n: Node3D, pos := Vector3.ZERO) -> Node3D:
	p.add_child(n)
	n.position = pos
	return n

static func grupo(p: Node3D, x: float, z := 0.0) -> Node3D:
	return por(p, Node3D.new(), Vector3(x, 0, z))

static func legenda(p: Node3D, h: float) -> Label3D:
	var l := Label3D.new()
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.font_size = 40
	l.pixel_size = 0.0028
	l.outline_size = 10
	l.modulate = Color("ffecbb")
	l.visibility_range_end = 12.0
	p.add_child(l)
	l.position.y = h
	return l

static func aro(p: Node3D, raio: float, cor: Color) -> Node3D:
	var b := MeshBuf.new()
	Props.tube(b, Props._arc(Vector3.ZERO, raio, 0, TAU, 36, 0.1), 0.035, cor)
	return por(p, Props._node(b, Props.glow_mat()))

static func sulco(p: Node3D) -> void:
	var b := MeshBuf.new()
	for k in range(-2, 3):
		var pos := Vector3(sin(k)*0.08, 0.02, k*0.49)
		Props.ell(b, pos, Vector3(0.66,0.13,0.36), ROCHA, Basis(), 4, 8)
		Props.ell(b, pos + Vector3.UP*0.07, Vector3(0.31,0.095,0.31), CLARA, Basis(), 4, 8)
		for lado in [-1,1]:
			Props.ell(b,pos + Vector3(0.49*lado,0.09,0),Vector3(0.12,0.07,0.22),MUSGO)
	por(p, Props._node(b))

static func fita(p: Node3D) -> void:
	var b := MeshBuf.new()
	Props.tube(b, PackedVector3Array([Vector3.DOWN*0.25,Vector3.UP*1.65]),0.09,BARRO)
	var pano := Color("ce271e")
	Props.box(b,Vector3(0,1.3,0),Vector3(0.12,0.12,0.12),pano)
	for k in 2:
		Props.box(b,Vector3(0.36,1.24-k*0.15,0),Vector3(0.34,0.074,0.03),pano,Basis(Vector3.BACK,-0.15-k*0.43))
	por(p,Props._node(b))

static func muro(p: Node3D) -> Node3D:
	var b := MeshBuf.new()
	for x in [-3.0,0.0,3.0]:
		for k in 4:
			Props.box(b,Vector3(x,0.18+k*0.39,0),Vector3(0.7,0.19,0.41),ROCHA.lightened(0.05*(k%2)),Basis(Vector3.UP,0.07*sin(k)))
		Props.ell(b,Vector3(x,1.55,0),Vector3(0.74,0.095,0.48),MUSGO)
	# Água rasa entre seixos. O veio se alinha ao vão da esquerda.
	for i in range(-6,7):
		var z := i*0.28
		var x := -1.5+sin(i*0.78)*0.085
		Props.ell(b,Vector3(x,0.03,z),Vector3(0.57,0.055,0.34),Color("368f9e"),Basis(),4,9)
		Props.ell(b,Vector3(1.5,0.018,z),Vector3(0.59,0.049,0.36),BARRO,Basis(),4,8)
		for lado in [-1,1]:
			Props.ell(b,Vector3(x+lado*0.54,0.05,z),Vector3(0.16,0.12+0.06*sin(i),0.19),ROCHA.lightened(0.11*cos(i)),Basis(),3,6)
	por(p,Props._node(b))
	var a := MeshBuf.new()
	for i in 5:
		Props.ell(a,Vector3(-1.5+sin(i)*0.16,0.095,i*0.49-1.24),Vector3(0.27,0.02,0.04),Color("afffff"))
	return por(p,Props._node(a))

static func forquilha(p: Node3D, dupla: bool) -> void:
	var b := MeshBuf.new()
	for lado in ([-1,1] if dupla else [0]):
		var x: float = lado
		var h := 2.22 + x*0.24
		Props.ell(b,Vector3(x*0.68,h*0.4,0),Vector3(0.45,h*0.66,0.47),ROCHA,Basis(Vector3.BACK,-0.14*x),5,7)
		Props.ell(b,Vector3(x*0.81,h*1.02,0),Vector3(0.29,0.1,0.27),MUSGO)
	Props.ell(b,Vector3(0,0.16,0),Vector3(1.02,0.42,0.6),ROCHA)
	por(p,Props._node(b))
	var leve := MeshBuf.new()
	for i in 7:
		Props.ell(leve,Vector3(sin(i*4)*1.16,0.3+i*0.31,-0.24),Vector3.ONE*0.026,CLARA)
	por(p,Props._node(leve,Props.glow_mat()))

static func rastro(p: Node3D, novo: bool) -> void:
	var b := MeshBuf.new()
	Props.ell(b,Vector3.ZERO,Vector3(0.71,0.11,1.15),BARRO if novo else Color("ae8459"))
	for k in range(-1,2):
		var pos := Vector3(k*0.14,0.11,k*0.5)
		Props.ell(b,pos,Vector3(0.115,0.021,0.16),Color("351f19"))
		Props.box(b,pos+Vector3(0,0,0.19),Vector3(0.09,0.015,0.046),FERRO)
		if novo:
			Props.ell(b,pos+Vector3(0.25,0,0),Vector3(0.12,0.012,0.035),Color("ccac7d"))
		else:
			for i in 5:
				Props.ell(b,pos+Vector3(0.39*sin(i*4+k),0.05,0.18*cos(i)),Vector3(0.16,0.025,0.067),OURO,Basis(Vector3.UP,i),3,5)
	por(p,Props._node(b))

static func cortina(p: Node3D) -> Array[Node3D]:
	var lados: Array[Node3D] = []
	for lado in [-1,1]:
		var b := MeshBuf.new()
		Props.tube(b,PackedVector3Array([Vector3(lado*1.4,-0.2,0),Vector3(lado*1.32,2.52,0),Vector3(0,2.47,0)]),0.19,BARRO)
		por(p,Props._node(b))
		b = MeshBuf.new()
		for i in 7:
			var x: float = lado*(0.05+i*0.19)
			var corda := PackedVector3Array()
			for j in 12:
				var pos := Vector3(x+0.06*sin(i+j),2.52-j*0.225,0.14*sin(i*3+j))
				corda.append(pos)
				Props.ell(b,pos,Vector3(0.18,0.055,0.09),MUSGO.lightened((i+j)%4*0.055),Basis(Vector3.BACK,0.62*cos(j)),3,5)
			Props.tube(b,corda,0.035,Color("31522c"),5)
		lados.append(por(p,Props._node(b)))
	return lados

static func pilar(p: Node3D) -> Node3D:
	var b := MeshBuf.new()
	for k in 5:
		Props.box(b,Vector3(0,k*0.38+0.15,0),Vector3(0.38,0.18,0.38),ROCHA,Basis(Vector3.UP,k*0.05))
		Props.box(b,Vector3(0,k*0.38+0.32,0),Vector3(0.42,0.04,0.42),FERRO)
	for lado in [-1,1]:
		Props.box(b,Vector3(lado*0.29,0.98,0.41),Vector3(0.045,0.91,0.04),OURO)
		for i in 5:
			Props.ell(b,Vector3(lado*0.29,i*0.38+0.18,0.45),Vector3.ONE*0.047,FERRO)
	por(p,Props._node(b))
	var nucleo := MeshBuf.new()
	Props.box(nucleo,Vector3(0,1.13,0.43),Vector3(0.14,0.14,0.04),Color("ffa02b"),Basis(Vector3.BACK,PI/4))
	return por(p,Props._node(nucleo,Props.glow_mat()))
