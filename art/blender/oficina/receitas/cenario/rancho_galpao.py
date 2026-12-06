# Receita: rancho aberto dos pousos, onde os tropeiros guardam as cargas
# (art/modelos/cenario/rancho_galpao.glb). Seis esteios com forquilha, telhado de sapé
# de duas águas e, debaixo, cangalhas num cavalete, bruacas de couro e fardos.
# ~4,8 m (x) × 4 m (y), beiral a ~2 m; a frente aberta (-Y) olha para o terreiro.

import glob
import os

import construcao as C

madeira = F.material("madeira", (0.38, 0.26, 0.16))
madeira_clara = F.material("madeira_clara", (0.58, 0.43, 0.27))
sape = F.material("sape", (0.80, 0.66, 0.38), rugosidade=1.0)
sape_escuro = F.material("sape_escuro", (0.62, 0.49, 0.26), rugosidade=1.0)
sape_velho = F.material("sape_velho", (0.52, 0.44, 0.30), rugosidade=1.0)
cipo = F.material("cipo", (0.30, 0.24, 0.14))
terra = F.material("terra_batida", (0.42, 0.31, 0.21), rugosidade=1.0)
couro = F.material("couro", (0.48, 0.29, 0.15), rugosidade=0.7)
couro_escuro = F.material("couro_escuro", (0.33, 0.19, 0.10), rugosidade=0.7)
lona = F.material("lona", (0.80, 0.72, 0.56), rugosidade=0.95)
corda = F.material("corda", (0.66, 0.56, 0.40))
partes = []

W, D = 2.4, 2.0          # meia largura e meio fundo (até os esteios)
H = 2.05                 # altura dos esteios dos cantos (onde apoia o telhado)
ANG = 30
ZC = H + 0.12 + C.math.tan(C.math.radians(ANG)) * D


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "rancho*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=4.0)


def chao():
    partes.append(F.caixa("chao", (0, 0, 0.0), (W * 2 + 0.8, D * 2 + 0.8, 0.1), terra, chanfro=0.04))


def esteios():
    k = 0
    for x in (-W, W):
        for y in (-D, D):
            C.esteio("esteio%d" % k, partes, x, y, H, 0.1, madeira, semente=k, forquilha=True)
            k += 1
        # Esteio do meio, mais alto, segura a cumeeira.
        C.esteio("esteio_meio%d" % k, partes, x, 0, ZC - 0.12, 0.11, madeira, semente=k, forquilha=True)
        k += 1


def vigas():
    for y in (-D, D):
        partes.append(F.tora("frechal%d" % (y > 0), (-W - 0.4, y, H + 0.1), (W + 0.4, y, H + 0.1), 0.085, madeira, madeira_clara))
    partes.append(F.tora("cumeeira_pau", (-W - 0.4, 0, ZC - 0.05), (W + 0.4, 0, ZC - 0.05), 0.09, madeira, madeira_clara))
    # Caibros: varas do frechal até a cumeeira.
    for i in range(5):
        x = -W + i * W / 2
        for s in (-1, 1):
            partes.append(F.tora("caibro%d_%d" % (i, s + 1), (x, s * (D + 0.35), H - 0.05), (x, 0, ZC + 0.02), 0.04, madeira, lados=5))


def telhado():
    C.telhado("sape", partes, W + 0.45, D + 0.5, ZC + 0.12, ANG, [sape, sape_escuro, sape_velho], sape_escuro, cipo,
              grossura=0.24, semente=8)


def cangalhas():
    # Cavalete de pau com duas cangalhas (as armações de madeira que vão no lombo da mula).
    y = 0.75
    for x in (-1.2, 1.2):
        for s in (-1, 1):
            partes.append(F.tora("pe_cavalete%d" % (s + 1), (x, y - s * 0.35, 0), (x, y + s * 0.1, 0.95), 0.05, madeira, lados=5))
    partes.append(F.tora("trave_cavalete", (-1.45, y - 0.12, 0.92), (1.45, y - 0.12, 0.92), 0.06, madeira, madeira_clara))
    for k, x in enumerate((-0.6, 0.55)):
        for dx in (-0.24, 0.24):          # dois arcos (frente e trás) em "V" invertido
            for s in (-1, 1):
                partes.append(F.caixa("arco%d_%d_%d" % (k, dx > 0, s + 1), (x + dx, y - 0.12 + s * 0.2, 0.86),
                                      (0.07, 0.5, 0.08), madeira_clara, giro=(s * 52, 0, 0)))
        for s in (-1, 1):                 # tábuas que ligam os arcos, dos dois lados
            partes.append(F.caixa("tabua%d_%d" % (k, s + 1), (x, y - 0.12 + s * 0.3, 0.74), (0.6, 0.05, 0.18), madeira,
                                  giro=(s * 52, 0, 0)))
        partes.append(F.caixa("manta%d" % k, (x, y - 0.12, 1.06), (0.7, 0.36, 0.04), couro_escuro))


def bruacas():
    # Bruacas (bolsas de couro cru) e fardos de lona amarrados, encostados no fundo.
    for k, x in enumerate((-1.7, -1.05, -0.4)):
        b = F.caixa("bruaca%d" % k, (x, D - 0.45, 0.33), (0.58, 0.42, 0.62), couro if k % 2 == 0 else couro_escuro, chanfro=0.08)
        F.bagunca(b, 0.02, semente=k)
        partes.append(b)
        partes.append(F.caixa("tampa_bruaca%d" % k, (x, D - 0.66, 0.55), (0.5, 0.05, 0.22), couro_escuro))
    for k, (x, z) in enumerate(((0.6, 0.28), (1.35, 0.28), (0.98, 0.78))):
        f = F.caixa("fardo%d" % k, (x, D - 0.5, z), (0.72, 0.55, 0.5), lona, chanfro=0.07)
        F.bagunca(f, 0.025, semente=10 + k)
        partes.append(f)
        for s in (-1, 1):
            partes.append(F.caixa("corda_fardo%d_%d" % (k, s + 1), (x + s * 0.18, D - 0.5, z), (0.04, 0.58, 0.53), corda))


def couro_enrolado():
    partes.append(F.tora("couro_rolo", (1.6, -0.9, 0.16), (2.1, -0.4, 0.16), 0.15, couro, couro_escuro, lados=8))


def juntar():
    F.juntar("rancho_galpao", partes)


PASSOS = [
    ("procurando um desenho do rancho", desenho),
    ("batendo o chão", chao),
    ("fincando os esteios com forquilha", esteios),
    ("pondo frechais, cumeeira e caibros", vigas),
    ("cobrindo com sapé", telhado),
    ("cavalete com as cangalhas", cangalhas),
    ("bruacas de couro e fardos amarrados", bruacas),
    ("um couro enrolado num canto", couro_enrolado),
    ("juntando tudo numa peça só", juntar),
]
