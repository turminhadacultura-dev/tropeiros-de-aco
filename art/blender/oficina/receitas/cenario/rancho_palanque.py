# Receita: palanque de amarrar as mulas no terreiro do pouso (art/modelos/cenario/rancho_palanque.glb).
# Dois moirões e uma trave de ~4,7 m que corre de frente para trás (eixo Y, o da seta),
# argolas e cordas, um cocho d'água de madeira e um monte de capim cortado.

import glob
import os

madeira = F.material("madeira", (0.38, 0.26, 0.16))
madeira_clara = F.material("madeira_clara", (0.58, 0.43, 0.27))
madeira_molhada = F.material("madeira_molhada", (0.30, 0.22, 0.15))
ferro = F.material("ferro", (0.14, 0.13, 0.12), rugosidade=0.5, metal=0.8)
corda = F.material("corda", (0.66, 0.56, 0.40))
agua = F.material("agua", (0.22, 0.30, 0.30), rugosidade=0.1)
capim = F.material("capim_cortado", (0.70, 0.62, 0.32), rugosidade=1.0)
terra = F.material("terra_pisada", (0.40, 0.30, 0.20), rugosidade=1.0)
partes = []


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "palanque*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=2.0)


def chao():
    # Chão pisado pelas mulas embaixo da trave.
    c = F.cilindro("chao", (0, 0, -0.04), 1.0, 0.08, terra, lados=10)
    c.scale = (1.0, 2.9, 1.0)
    partes.append(c)


def moiroes():
    for k, y in enumerate((-2.2, 2.2)):
        m = F.tora("moirao%d" % k, (0, y, -0.2), (0, y, 1.38), 0.11, madeira, madeira_clara, lados=7, raio_b=0.095)
        F.bagunca(m, 0.012, semente=k)
        partes.append(m)


def trave():
    t = F.tora("trave", (0, -2.42, 1.12), (0.02, 2.42, 1.15), 0.075, madeira, madeira_clara, lados=7)
    F.bagunca(t, 0.01, semente=5)
    partes.append(t)
    for k, y in enumerate((-2.2, 2.2)):   # amarração da trave no moirão
        partes.append(F.tora("amarra%d" % k, (0, y - 0.06, 1.13), (0, y + 0.06, 1.13), 0.1, corda, lados=6))


def argolas():
    # Argolas de ferro e pedaços de corda onde a tropa amarra o cabresto.
    for k, y in enumerate((-1.3, -0.2, 0.9, 1.7)):
        partes.append(F.tora("argola%d" % k, (0.06, y, 1.02), (0.06, y, 1.08), 0.06, ferro, lados=8))
        if k % 2 == 0:
            partes.append(F.tora("corda%d" % k, (0.07, y, 1.02), (0.22, y + 0.12, 0.55), 0.018, corda, lados=4))


def cocho():
    # Cocho de tábuas com água, do lado de dentro do terreiro.
    x, y, L = -0.75, 0.6, 1.6
    partes.append(F.caixa("cocho_fundo", (x, y, 0.32), (0.5, L, 0.06), madeira_molhada))
    for s in (-1, 1):
        partes.append(F.caixa("cocho_lado%d" % (s + 1), (x + s * 0.24, y, 0.42), (0.05, L, 0.26), madeira_molhada))
        partes.append(F.caixa("cocho_ponta%d" % (s + 1), (x, y + s * (L / 2 - 0.02), 0.42), (0.5, 0.05, 0.26), madeira_molhada))
        partes.append(F.caixa("cocho_pe%d" % (s + 1), (x, y + s * (L / 2 - 0.2), 0.15), (0.42, 0.08, 0.3), madeira))
    partes.append(F.caixa("agua", (x, y, 0.47), (0.42, L - 0.08, 0.02), agua))


def capim_cortado():
    # Monte de capim cortado para as mulas (tufos amontoados).
    for k, (x, y, r, h) in enumerate(((0.75, -1.2, 0.42, 0.45), (0.95, -0.8, 0.32, 0.35), (0.55, -1.55, 0.3, 0.3))):
        partes.append(F.tufo("capim%d" % k, (x, y, 0.0), r, h, capim, pontas=9, semente=k + 2, camadas=2))


def juntar():
    F.juntar("rancho_palanque", partes)


PASSOS = [
    ("procurando um desenho do palanque", desenho),
    ("fincando os dois moirões", moiroes),
    ("amarrando a trave", trave),
    ("argolas e cordas de amarrar", argolas),
    ("cocho d'água de tábuas", cocho),
    ("um monte de capim cortado", capim_cortado),
    ("juntando tudo numa peça só", juntar),
]
