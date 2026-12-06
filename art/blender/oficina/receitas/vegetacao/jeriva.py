# Receita: jerivá, a palmeira dos capões (art/modelos/vegetacao/jeriva.glb e _longe.glb).
# Desenho: art/desenhos/vegetacao/caminho.jpg. ~10 m; coroa de folhas arqueadas, algumas secas penduradas.
# No jogo: "folha" = folhas com vento, "palha" = folhas secas e coquinhos, o resto = tronco.
import math
import plantas
from mathutils import Vector

P = plantas.Planta("jeriva", DESENHOS, semente=55)
LONGE = 0.4
H = 8.0
tronco = P.material("tronco", "tronco_jeriva", (0.55, 0.50, 0.43))
folha = P.material("folha", "folha_jeriva", (0.55, 0.55, 0.24))
seca = P.material("seca", "palha_seca_jeriva", (0.58, 0.42, 0.20))
TOPO = Vector((0.35, 0.15, H))


def fazer_tronco():
    pts, rs = [], []
    for k in range(11):
        t = k / 10
        pts.append((0.35 * t * t + 0.05 * math.sin(t * 7), 0.15 * t * t, -0.3 + (H + 0.3) * t))
        rs.append(0.17 + 0.05 * (1 - t) + 0.08 * max(0.0, 1 - t / 0.08))
    P.tronco(pts, rs, tronco, lados=7)


def bainhas():
    # O "palmito": as bainhas das folhas engrossando o alto do tronco.
    import ferramentas as F
    b = F.esfera("bainhas", TOPO - Vector((0, 0, 0.35)), 0.26, tronco, escala=(1, 1, 2.0), detalhe=2, suave=False)
    P.partes.append(b)
    P.partes.append(F.tubo("broto", [TOPO, TOPO + Vector((0.05, 0, 1.3))], [0.06, 0.01], folha, lados=4))


PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(16.0, (-3.0, 10.0, -1.0))),
    ("erguendo o tronco fino do jerivá", fazer_tronco),
    ("o palmito no alto do tronco", bainhas),
    ("as folhas de cima, arqueadas", lambda: P.leque(TOPO, 7, 4.4, 58, 0.6, 0.8, folha, queda=0.5, segs=10, avanco=0.35)),
    ("as folhas de baixo, mais abertas", lambda: P.leque(TOPO - Vector((0, 0, 0.15)), 9, 4.6, 22, 0.55, 0.8, folha, queda=0.5, segs=10, avanco=0.35)),
    ("folhas secas penduradas", lambda: P.leque(TOPO - Vector((0, 0, 0.45)), 3, 2.6, -62, 0.05, 0.4, seca, queda=0.7, segs=8)),
    ("o cacho de coquinhos", lambda: P.bolotas(9, 0.08, 0.5, 0.18, seca, centro=TOPO + Vector((0.4, 0, -1.2)), achatar=1.0, detalhe=1)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando a coroa", lambda: P.sombrear(3.5)),
]
