# Receita: placa com o nome do pouso, na beira do terreiro (art/modelos/cenario/placa_rancho.glb).
# O jogo escreve o nome dos DOIS lados da tábua, a 1,65 m de altura e a 10 cm do centro:
# por isso a tábua é fina (6 cm) e os postes ficam nas pontas, fora do texto.
# Tábua de 2,1 × 0,6 m; um telhadinho de tábuas protege a placa da chuva.

import glob
import os

madeira = F.material("madeira_poste", (0.36, 0.25, 0.16))
tabua = F.material("madeira_tabua", (0.60, 0.46, 0.30))
escura = F.material("madeira_escura", (0.27, 0.18, 0.11))
ferro = F.material("ferro_prego", (0.12, 0.11, 0.10), rugosidade=0.5, metal=0.8)
pedra = F.material("pedra", (0.48, 0.47, 0.44))
partes = []

XP = 1.13   # x dos postes (a tábua vai de -1,05 a 1,05)


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "placa_rancho*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=2.4)


def postes():
    for k, x in enumerate((-XP, XP)):
        p = F.tora("poste%d" % k, (x, 0, -0.25), (x, 0, 2.12), 0.065, madeira, lados=7)
        F.bagunca(p, 0.008, semente=k)
        partes.append(p)


def tabua_do_nome():
    t = F.caixa("tabua", (0, 0, 1.65), (2.1, 0.06, 0.6), tabua, chanfro=0.01)
    F.bagunca(t, 0.004, semente=4)
    partes.append(t)
    # Moldura fina de ripas escuras (só nas bordas, longe do texto).
    partes.append(F.caixa("ripa_cima", (0, 0, 1.97), (2.2, 0.08, 0.05), escura))
    partes.append(F.caixa("ripa_baixo", (0, 0, 1.33), (2.2, 0.08, 0.05), escura))


def pregos():
    for x in (-XP, XP):
        for z in (1.45, 1.85):
            for s in (-1, 1):
                partes.append(F.cilindro("prego", (x, s * 0.068, z), 0.014, 0.008, ferro, lados=6, giro=(90, 0, 0)))


def telhadinho():
    # Duas tábuas em "V" invertido em cima dos postes.
    for s in (-1, 1):
        partes.append(F.caixa("telha%d" % (s + 1), (0, s * 0.13, 2.17), (2.55, 0.32, 0.035), escura, giro=(-s * 32, 0, 0)))
    partes.append(F.tora("cumeeira", (-1.3, 0, 2.26), (1.3, 0, 2.26), 0.03, madeira, lados=5))


def pedras():
    for k, x in enumerate((-XP, XP)):
        for j in range(3):
            import math
            a = j * 2.1 + k
            pe = F.esfera("pedra%d_%d" % (k, j), (x + math.cos(a) * 0.16, math.sin(a) * 0.16, 0.05), 0.11, pedra,
                          escala=(1.2, 1.0, 0.75), detalhe=1, suave=False)
            F.bagunca(pe, 0.008, semente=k * 3 + j)
            partes.append(pe)


def juntar():
    F.juntar("placa_rancho", partes)


PASSOS = [
    ("procurando um desenho da placa", desenho),
    ("fincando os dois postes", postes),
    ("pregando a tábua do nome do pouso", tabua_do_nome),
    ("pregos", pregos),
    ("telhadinho contra a chuva", telhadinho),
    ("pedras calçando os pés", pedras),
    ("juntando tudo numa peça só", juntar),
]
