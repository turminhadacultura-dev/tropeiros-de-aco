# Receita: cuia de chimarrão com bomba, em cima de um toco (art/modelos/objetos/cuia.glb). Toco de 0,5 m.
import pecas as P

cuia = F.material("cuia", (0.42, 0.33, 0.12), rugosidade=0.7)
cuia_esc = F.material("cuia_escura", (0.28, 0.20, 0.07), rugosidade=0.7)
erva = F.material("erva", (0.22, 0.45, 0.12), rugosidade=1.0)
prata = F.material("prata", (0.82, 0.82, 0.85), rugosidade=0.25, metal=1.0)
chaleira = F.material("chaleira", (0.16, 0.14, 0.13), rugosidade=0.4, metal=0.7)
partes = []


def a_cuia():
    partes.append(P.elip("cuia", (0, 0, 0.6), (0.085, 0.085, 0.1), cuia, detalhe=3))
    partes.append(P.anel("boca", (0, 0, 0.685), 0.058, 0.012, cuia_esc, lados=14))
    partes.append(F.cilindro("erva", (0, 0, 0.68), 0.055, 0.01, erva, lados=12))
    partes.append(P.anel("aro", (0, 0, 0.63), 0.087, 0.006, prata, lados=16))


def bomba():
    partes.append(P.linha("bomba", [(0.0, 0, 0.62), (0.03, 0.01, 0.72), (0.05, 0.02, 0.8), (0.06, 0.022, 0.81)], 0.007, prata))
    partes.append(P.elip("bojo", (0.0, 0, 0.625), (0.016, 0.016, 0.01), prata))


def chaleira_ao_lado():
    x, y = -0.08, 0.09
    partes.append(P.elip("chaleira", (x, y, 0.56), (0.07, 0.07, 0.06), chaleira))
    partes.append(P.linha("bico", [(x - 0.06, y, 0.56), (x - 0.11, y, 0.6), (x - 0.13, y, 0.63)], 0.012, chaleira, raio_fim=0.007))
    partes.append(P.anel("alca", (x, y, 0.62), 0.045, 0.006, chaleira, eixo="y", de=0, ate=3.1416))


def iniciais():
    # "J.A." gravado na cuia (de Joaquim), virado para a frente (-Y).
    t = F.material("gravado", (0.20, 0.13, 0.05))
    y = -0.086
    partes.append(F.caixa("J1", (-0.025, y, 0.605), (0.007, 0.004, 0.04), t))
    partes.append(F.caixa("J2", (-0.033, y, 0.585), (0.016, 0.004, 0.007), t))
    for d in (-1, 1):
        partes.append(F.caixa("A%d" % (d + 1), (0.02 + d * 0.008, y, 0.6), (0.006, 0.004, 0.045), t, giro=(0, d * 18, 0)))
    partes.append(F.caixa("A3", (0.02, y, 0.596), (0.014, 0.004, 0.005), t))
    for x in (-0.012, 0.037):
        partes.append(F.caixa("ponto", (x, y, 0.583), (0.005, 0.004, 0.005), t))


PASSOS = [
    ("procurando um desenho da cuia", lambda: P.desenho(DESENHOS, "cuia", 0.8)),
    ("toco de árvore cortado", lambda: P.toco(partes, 0.5, semente=3)),
    ("cuia com erva", a_cuia),
    ("bomba de prata", bomba),
    ("chaleira de ferro ao lado", chaleira_ao_lado),
    ("as iniciais J.A. gravadas", iniciais),
    ("juntando", lambda: F.juntar("cuia", partes)),
]
