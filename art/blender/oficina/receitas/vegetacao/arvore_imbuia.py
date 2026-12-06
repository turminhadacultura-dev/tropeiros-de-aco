# Receita: imbuia velha de copa larga e baixa (art/modelos/vegetacao/arvore_imbuia.glb e _longe.glb).
# Referência "Designer (2).png" (a árvore grande do capão): tronco grosso, galhos abrindo em leque,
# copa de bolotas facetadas. ~11 m de altura, ~11 m de copa. Material "copa_imbuia".
import plantas
from mathutils import Vector

P = plantas.Planta("arvore_imbuia", DESENHOS, semente=207)
LONGE = 0.25
casca = P.material("casca", "casca_imbuia", (0.42, 0.31, 0.23))
copa = P.material("copa", "copa_imbuia", (0.25, 0.35, 0.15))
C = Vector((0.0, 0.0, 3.4))
PONTAS = [(-4.2, 1.2, 7.6), (3.9, -1.6, 7.9), (1.0, 4.0, 8.4), (-1.2, -4.0, 8.2), (3.4, 2.8, 8.9), (-3.0, -2.0, 9.0)]


def fazer_tronco():
    P.tronco([(0, 0, -0.4), (0.05, 0, 0.3), (0.1, 0.06, 2.0), C], [0.85, 0.62, 0.52, 0.45], casca, lados=8)
    for a in range(5):                      # sapopemas (raízes de fora)
        import math
        d = Vector((math.cos(a * 1.3), math.sin(a * 1.3), 0))
        P.galho(d * 0.4 + Vector((0, 0, 0.6)), d * 1.5 + Vector((0, 0, -0.1)), 0.24, 0.1, casca, curva=-0.1)


def galhos():
    for fim in PONTAS:
        meio = C.lerp(Vector(fim), 0.5) + Vector((0, 0, -0.4))
        P.galho(C, meio, 0.34, 0.2, casca, curva=0.2)
        P.galho(meio, fim, 0.2, 0.08, casca, curva=0.3)


def copa_pontas():
    for k, f in enumerate(PONTAS):
        P.bolotas(3, 1.7, 1.4, 1.0, copa, centro=Vector(f) + Vector((0, 0, -0.5)), achatar=0.85, detalhe=1)


PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(16.0, (-3.0, 10.0, -1.0))),
    ("o tronco grosso e as sapopemas", fazer_tronco),
    ("os galhos abrindo em leque", galhos),
    ("a copa: um tufo em cada ponta", copa_pontas),
    ("a copa: o miolo", lambda: P.bolotas(7, 2.0, 10.4, 2.6, copa, centro=(0, 0, 0), chao=7.0, achatar=0.85, detalhe=1)),
    ("folhinhas soltas na borda da copa", lambda: P.folhas_soltas(70, 0.5, copa)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando o miolo da copa", lambda: P.sombrear(5.0)),
]
