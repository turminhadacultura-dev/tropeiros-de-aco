# Receita: bracatinga, árvore fina e alta de copa rala (art/modelos/vegetacao/arvore_bracatinga.glb e _longe.glb).
# Cresce em bando na beira do capão. ~10 m, tronco fino que entorta, copa alta de tufos pequenos.
# Material "copa_bracatinga" (verde-acinzentado mais claro).
import plantas
from mathutils import Vector

P = plantas.Planta("arvore_bracatinga", DESENHOS, semente=311)
LONGE = 0.3
casca = P.material("casca", "casca_bracatinga", (0.50, 0.46, 0.40))
copa = P.material("copa", "copa_bracatinga", (0.36, 0.44, 0.22))
C = Vector((0.5, 0.2, 6.4))
PONTAS = [(-1.6, 0.6, 9.0), (2.2, -0.5, 8.6), (0.8, 1.8, 9.6), (0.2, -1.4, 9.4), (1.4, 0.4, 10.2), (-0.9, -0.6, 7.8), (1.6, 1.2, 7.6)]


def fazer_tronco():
    P.tronco([(0, 0, -0.3), (0.0, 0, 0.5), (0.35, 0.1, 3.5), C], [0.2, 0.16, 0.13, 0.1], casca, lados=6)


def galhos():
    for fim in PONTAS:
        P.galho(C, fim, 0.08, 0.03, casca, curva=0.4)


def copa_tufos():
    for f in PONTAS:
        P.bolotas(4, 0.95, 0.8, 0.9, copa, centro=Vector(f) + Vector((0, 0, -0.3)), achatar=0.75, detalhe=1)


PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(14.0, (-3.0, 10.0, -1.0))),
    ("o tronco fino", fazer_tronco),
    ("os galhos subindo", galhos),
    ("tufos ralos nas pontas", copa_tufos),
    ("folhinhas soltas", lambda: P.folhas_soltas(40, 0.35, copa)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando", lambda: P.sombrear(2.5)),
]
