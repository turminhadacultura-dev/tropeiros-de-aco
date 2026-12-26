extends RefCounted
## As peças de metal e vidro das nove tocas. O lado +Z aponta para a fogueira.
const P := preload("res://scripts/pecas_peabiru.gd")
const OURO := Color("ffbd57")
const GELO := Color("62edff")
const ACO := Color("302746")
const VIOLETA := Color("c084ff")

static func base(p: Node3D) -> void:
	var b := MeshBuf.new()
	for k in 3:
		var r := 0.62-0.09*k
		Props.box(b,Vector3(0,0.09+k*0.16,0),Vector3(r,0.085,r), ACO if k!=1 else Color("9d674b"),Basis(Vector3.UP,PI/4))
	P.por(p,Props._node(b))
	aro(p,0.68,GELO)

static func joia(p: Node3D, cor: Color, h := 1.18) -> Node3D:
	var b := MeshBuf.new()
	Props.ell(b,Vector3.ZERO,Vector3(0.23,0.48,0.23),cor,Basis(),2,6)
	return P.por(p,Props._node(b,_luz(cor)),Vector3.UP*h)

static func portal(p: Node3D, r: float, h: float, cor: Color) -> Node3D:
	var aro := aro(p,r,cor)
	aro.rotation.x = PI/2
	aro.position.y = h+0.1
	return aro

static func espelho(p: Node3D, cor: Color) -> Node3D:
	base(p)
	var b := MeshBuf.new()
	Props.ell(b,Vector3.UP*1.32,Vector3(0.68,0.9,0.1),ACO)
	Props.ell(b,Vector3.UP*1.32,Vector3(0.61,0.83,0.135),Color("464274"))
	for lado in [-1,1]:
		Props.box(b,Vector3(0.69*lado,0.92,0),Vector3(0.04,0.54,0.04),OURO)
		Props.ell(b,Vector3(0.69*lado,1.5,0),Vector3.ONE*0.09,OURO)
	P.por(p,Props._node(b))
	portal(p,0.65,1.32,cor).scale.z = 1.33
	var pedra := joia(p,cor,1.32)
	pedra.position.z = 0.21
	return pedra

static func sino(p: Node3D, numero: int) -> Node3D:
	base(p)
	var b := MeshBuf.new()
	for k in numero:
		var x := (k-(numero-1)*0.5)*0.3
		var h := 0.75+0.26*k
		Props.ell(b,Vector3(x,0.48+h/2,0),Vector3(0.15,h/2,0.15),Color("7f68cd"),Basis(),4,6)
		Props.ell(b,Vector3(x,0.48+h,0),Vector3.ONE*0.09,OURO)
	P.por(p,Props._node(b))
	var luz := joia(p,GELO,1.81)
	luz.scale = Vector3.ONE*0.5
	return luz

static func cantil(p: Node3D, amassado: bool) -> Node3D:
	var b := MeshBuf.new()
	var prata := Color("becde3")
	Props.ell(b,Vector3.ZERO,Vector3(0.5,0.55,0.21),ACO)
	Props.ell(b,Vector3.ZERO,Vector3(0.46,0.5,0.24),prata)
	Props.box(b,Vector3.UP*0.53,Vector3(0.12,0.11,0.1),prata)
	Props.box(b,Vector3.UP*0.66,Vector3(0.105,0.06,0.08),Color("975b34"))
	Props.tube(b,PackedVector3Array([Vector3(-0.43,0,0),Vector3(-0.61,0.37,0),Vector3(0,0.57,0),Vector3(0.6,0.33,0),Vector3(0.43,0,0)]),0.034,Color("a5502e"),6)
	if amassado:
		for lado in [-1,1]:
			Props.ell(b,Vector3(-0.12,-0.06,0.21*lado),Vector3(0.19,0.14,0.045),Color("575670"),Basis(Vector3.BACK,-0.6),3,6)
			Props.box(b,Vector3(-0.1,0.04,0.25*lado),Vector3(0.14,0.016,0.01),Color.WHITE,Basis(Vector3.BACK,-0.6))
	return P.por(p,Props._node(b),Vector3.UP*1.2)

static func _luz(cor: Color) -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = cor
	mat.emission_enabled = true
	mat.emission = cor
	mat.emission_energy_multiplier = 0.65
	return mat

static func aro(p: Node3D, raio: float, cor: Color) -> Node3D:
	var b := MeshBuf.new()
	Props.tube(b,Props._arc(Vector3.ZERO,raio,0,TAU,40,0.1),0.035,cor)
	return P.por(p,Props._node(b,_luz(cor)))
