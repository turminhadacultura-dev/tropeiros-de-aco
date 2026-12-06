# Receita: ferradura em cima de um toco (art/modelos/objetos/ferradura.glb). Toco de 0,55 m.
import math
import pecas as P

ferro = F.material("ferro_velho", (0.50, 0.50, 0.53), rugosidade=0.45, metal=0.8)
cravo = F.material("cravo", (0.25, 0.25, 0.27), rugosidade=0.5, metal=0.8)
ferrugem = F.material("ferrugem", (0.48, 0.26, 0.12))
partes = []


def ferradura():
    de, ate = math.radians(-35), math.radians(215)
    partes.append(P.anel("ferradura", (0, 0, 0.578), 0.11, 0.022, ferro, eixo="z", lados=16, lados_tubo=6, de=de, ate=ate))
    for k in (3, 6, 10, 13):
        a = de + (ate - de) * k / 16
        partes.append(F.cilindro("cravo%d" % k, (math.cos(a) * 0.11, math.sin(a) * 0.11, 0.59), 0.011, 0.014, cravo, lados=5))
    partes.append(P.elip("ferrugem", (0.06, 0.07, 0.58), (0.03, 0.02, 0.01), ferrugem))


def cravos_soltos():
    for k, (x, y) in enumerate(((-0.12, -0.08), (0.08, -0.12))):
        partes.append(F.caixa("cravo_solto%d" % k, (x, y, 0.556), (0.06, 0.012, 0.012), cravo, giro=(0, 0, 30 + k * 70)))


PASSOS = [
    ("procurando um desenho da ferradura", lambda: P.desenho(DESENHOS, "ferradura", 0.8)),
    ("toco de árvore cortado", lambda: P.toco(partes, 0.55, semente=2)),
    ("ferradura com os cravos", ferradura),
    ("cravos soltos no toco", cravos_soltos),
    ("juntando", lambda: F.juntar("ferradura", partes)),
]
