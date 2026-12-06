# Receita: barraca de lona do esconderijo (art/modelos/cenario/toca_barraca.glb).
# Referência: art/desenhos/cenario/toca-frente.jpg (lona bege, remendo marrom, porta com a aba enrolada).
# 2,4 m de largura (x), 3,0 m de fundo (y), 1,6 m de altura; a porta fica na frente (-Y).

import glob
import os

lona = F.material("lona", (0.86, 0.78, 0.60), rugosidade=0.95)
lona_escura = F.material("lona_escura", (0.55, 0.42, 0.28), rugosidade=0.95)
remendo = F.material("remendo", (0.50, 0.31, 0.19), rugosidade=0.95)
dentro = F.material("dentro", (0.12, 0.08, 0.05), rugosidade=1.0)
madeira = F.material("madeira", (0.45, 0.32, 0.20))
madeira_cortada = F.material("madeira_cortada", (0.80, 0.64, 0.42))
corda = F.material("corda", (0.66, 0.56, 0.40))
partes = []

W, D, H = 1.2, 1.5, 1.6        # meia largura, meio fundo, altura da cumeeira
R0, R1, R2 = (0, -D, H), (0, 0, H - 0.07), (0, D, H)
L0, L1, L2 = (-W, -D, 0), (-W - 0.06, 0, 0), (-W, D, 0)
D0, D1, D2 = (W, -D, 0), (W + 0.06, 0, 0), (W, D, 0)


def _lerp(a, b, t):
    return tuple(a[k] + (b[k] - a[k]) * t for k in range(3))


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "toca*frente*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=3.6, x=0.0)


def chao():
    # Marca de chão batido embaixo da barraca (terra mais escura).
    partes.append(F.cilindro("chao", (0, 0, 0.0), 1.9, 0.012, F.material("terra", (0.36, 0.27, 0.18)), lados=10))


def lona_telhado():
    # Os dois lados do telhado, com a cumeeira um pouco cedida no meio.
    ob = F.malha("lona_lados", [L0, L1, L2, R0, R1, R2, D0, D1, D2],
                 [(0, 3, 4, 1), (1, 4, 5, 2), (6, 7, 4, 3), (7, 8, 5, 4)], lona)
    F.bagunca(ob, 0.015, semente=2)
    partes.append(ob)


def fundo():
    # Parede de trás, fechada.
    partes.append(F.malha("lona_fundo", [L2, D2, R2], [(0, 1, 2)], lona))


def porta():
    # Frente: a metade esquerda fechada; a direita aberta, mostrando o escuro de dentro.
    meio = (0.05, -D, 0)
    partes.append(F.malha("aba_fechada", [L0, meio, R0], [(0, 1, 2)], lona))
    partes.append(F.malha("vao_escuro", [(0, -D + 0.25, 0), (W - 0.1, -D + 0.25, 0), (0, -D + 0.25, H - 0.08)], [(0, 1, 2)], dentro))
    partes.append(F.malha("vao_lado", [(0, -D, 0), (W, -D, 0), (W - 0.1, -D + 0.25, 0), (0, -D + 0.25, 0)], [(0, 1, 2, 3)], dentro))


def aba_enrolada():
    # A aba da porta enrolada e amarrada na lateral.
    a = _lerp(R0, D0, 0.08)
    b = _lerp(R0, D0, 0.92)
    partes.append(F.tora("aba_rolo", (a[0] + 0.05, a[1] - 0.06, a[2]), (b[0] + 0.02, b[1] - 0.06, b[2] + 0.05), 0.075, lona_escura, lados=7))
    m = _lerp(R0, D0, 0.5)
    partes.append(F.tora("amarra_aba", (m[0] - 0.03, m[1] - 0.16, m[2] + 0.06), (m[0] + 0.07, m[1] + 0.03, m[2] - 0.05), 0.02, corda, lados=5))


def remendo_lona():
    # Remendo costurado no lado esquerdo, perto da frente.
    def ponto(u, v):   # u: da frente para o meio; v: do chão para a cumeeira
        baixo = _lerp(L0, L1, u)
        cima = _lerp(R0, R1, u)
        p = _lerp(baixo, cima, v)
        return (p[0] - 0.012, p[1], p[2] + 0.009)
    pts = [ponto(0.25, 0.42), ponto(0.75, 0.42), ponto(0.75, 0.80), ponto(0.25, 0.80)]
    partes.append(F.malha("remendo", pts, [(0, 3, 2, 1)], remendo))


def lenha_dentro():
    # Lenha guardada lá dentro, aparecendo pela porta.
    for k, (x, z) in enumerate(((0.35, 0.08), (0.55, 0.08), (0.75, 0.08), (0.45, 0.22), (0.65, 0.22))):
        partes.append(F.tora("lenha%d" % k, (x, -D + 0.12, z), (x, -D + 0.85, z), 0.07, madeira, madeira_cortada))


def esteios():
    # Varas que seguram a cumeeira, na frente e atrás.
    partes.append(F.tora("vara_frente", (0, -D - 0.02, 0), (0, -D - 0.02, H + 0.12), 0.035, madeira))
    partes.append(F.tora("vara_fundo", (0, D + 0.02, 0), (0, D + 0.02, H + 0.12), 0.035, madeira))


def cordas_estacas():
    # Cordas esticadas até as estacas fincadas no chão.
    pontos = [((0, -D - 0.02, H + 0.08), (0, -D - 0.95, 0.04)), ((0, D + 0.02, H + 0.08), (0, D + 0.95, 0.04)),
              (_lerp(L0, R0, 0.55), (-W - 0.75, -D + 0.35, 0.04)), (_lerp(L2, R2, 0.55), (-W - 0.75, D - 0.35, 0.04)),
              (_lerp(D0, R0, 0.55), (W + 0.75, -D + 0.35, 0.04)), (_lerp(D2, R2, 0.55), (W + 0.75, D - 0.35, 0.04))]
    for k, (a, b) in enumerate(pontos):
        partes.append(F.tora("corda%d" % k, a, b, 0.012, corda, lados=4))
        partes.append(F.tora("estaca%d" % k, (b[0], b[1], -0.05), (b[0], b[1], 0.2), 0.025, madeira, lados=5, raio_b=0.012))


def juntar():
    F.juntar("toca_barraca", partes)


PASSOS = [
    ("procurando o seu desenho (toca-frente)", desenho),
    ("estendendo a lona do telhado", lona_telhado),
    ("fechando o fundo", fundo),
    ("abrindo a porta", porta),
    ("enrolando e amarrando a aba", aba_enrolada),
    ("costurando o remendo marrom", remendo_lona),
    ("guardando lenha lá dentro", lenha_dentro),
    ("fincando as varas da cumeeira", esteios),
    ("esticando as cordas até as estacas", cordas_estacas),
    ("juntando tudo numa peça só", juntar),
]
