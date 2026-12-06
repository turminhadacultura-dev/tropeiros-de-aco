# Receita: saco de mantimentos (farinha, feijão) amarrado na boca (art/modelos/objetos/saco_de_mantimentos.glb). ~0,7 m.
import math
import pecas as P

pano = F.material("pano_saco", (0.74, 0.64, 0.46), rugosidade=1.0)
remendo = F.material("remendo", (0.55, 0.45, 0.32), rugosidade=1.0)
corda = F.material("corda", (0.45, 0.30, 0.15))
farinha = F.material("farinha", (0.93, 0.90, 0.84), rugosidade=1.0)
feijao = F.material("feijao", (0.25, 0.12, 0.08), rugosidade=0.6)
partes = []


def saco():
    s = P.elip("saco", (0, 0, 0.3), (0.26, 0.22, 0.32), pano, detalhe=3)
    F.bagunca(s, 0.02, semente=1)
    partes.append(s)
    partes.append(P.elip("pescoco", (0, 0, 0.64), (0.08, 0.07, 0.07), pano))
    partes.append(P.elip("orelha", (0.05, 0, 0.72), (0.06, 0.04, 0.05), pano, giro=(0, 25, 0)))
    partes.append(P.anel("amarra", (0, 0, 0.61), 0.085, 0.016, corda, lados=12))
    partes.append(P.linha("ponta_corda", [(0.08, -0.03, 0.61), (0.14, -0.08, 0.5), (0.15, -0.1, 0.4)], 0.012, corda))


def remendo_e_farinha():
    partes.append(F.caixa("remendo", (0.1, -0.205, 0.28), (0.14, 0.02, 0.12), remendo, giro=(0, 8, -20)))
    partes.append(P.elip("mancha", (-0.05, -0.155, 0.49), (0.09, 0.025, 0.045), farinha, giro=(-35, 0, 0)))


def derramado():
    partes.append(P.elip("monte_farinha", (-0.28, -0.22, 0.0), (0.12, 0.1, 0.035), farinha, detalhe=1))
    for k in range(7):
        a = k * 2.4
        partes.append(P.elip("feijao%d" % k, (0.24 + math.cos(a) * 0.07, -0.26 + math.sin(a) * 0.05, 0.012),
                             (0.014, 0.009, 0.008), feijao, giro=(0, 0, k * 50), detalhe=1))


PASSOS = [
    ("procurando um desenho do saco", lambda: P.desenho(DESENHOS, "saco", 0.9)),
    ("saco de pano amarrado", saco),
    ("remendo e mancha de farinha", remendo_e_farinha),
    ("um pouco de farinha e feijão no chão", derramado),
    ("juntando", lambda: F.juntar("saco_de_mantimentos", partes)),
]
