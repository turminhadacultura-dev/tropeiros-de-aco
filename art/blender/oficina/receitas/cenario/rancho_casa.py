# Receita: casinha de pau a pique dos pousos (art/modelos/cenario/rancho_casa.glb).
# Paredes de barro sobre trama de varas, esteios roliços nos cantos, telhado de sapé de duas
# águas. 5 m de largura (x) × 3,6 m de fundo (y), paredes de 2,45 m, cumeeira a ~3,7 m.
# A porta (aberta) fica na frente (-Y), virada para o terreiro e a trilha.
# No jogo a lamparina fica lá dentro, logo atrás da porta.

import glob
import os

import construcao as C

barro = F.material("cal", (0.92, 0.89, 0.82), rugosidade=0.95)
barro_escuro = F.material("cal_sombra", (0.84, 0.80, 0.72), rugosidade=0.95)
barro_cru = F.material("barro", (0.62, 0.43, 0.28), rugosidade=0.95)
pedra = F.material("pedra", (0.55, 0.52, 0.47))
barro_claro = F.material("barro_respingo", (0.66, 0.52, 0.38), rugosidade=0.95)
madeira = F.material("madeira", (0.38, 0.26, 0.16))
madeira_clara = F.material("madeira_clara", (0.55, 0.40, 0.25))
vara = F.material("vara", (0.46, 0.34, 0.21))
sape = F.material("sape", (0.80, 0.66, 0.38), rugosidade=1.0)
sape_escuro = F.material("sape_escuro", (0.62, 0.49, 0.26), rugosidade=1.0)
sape_velho = F.material("sape_velho", (0.52, 0.44, 0.30), rugosidade=1.0)
cipo = F.material("cipo", (0.30, 0.24, 0.14))
escuro = F.material("dentro", (0.07, 0.05, 0.04), rugosidade=1.0)
terra = F.material("terra_batida", (0.42, 0.31, 0.21), rugosidade=1.0)
pote = F.material("barro_pote", (0.66, 0.33, 0.20), rugosidade=0.8)
partes = []

W, D, H = 2.5, 1.8, 2.45         # meia largura, meio fundo, altura das paredes
E = 0.16                          # espessura da parede
ANG = 32                          # inclinação do telhado (graus)
BEIRAL_Y = D + 0.6                # o telhado passa da parede na frente e no fundo
ZC = H + 0.1 + C.math.tan(C.math.radians(ANG)) * (D + 0.08)   # altura da cumeeira
PORTA = (-0.1, 0.9, 1.9)          # x da esquerda, x da direita, altura do vão


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "rancho*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=4.0)


def chao():
    # Terreiro batido em volta da casa (um pouco acima do chão, para não sumir no relevo).
    partes.append(F.caixa("chao", (0, -0.2, 0.0), (W * 2 + 0.9, D * 2 + 1.3, 0.12), terra, chanfro=0.04))


def paredes():
    # Fundo e lados inteiros; a frente em três pedaços, deixando o vão da porta.
    pe, pd, ph = PORTA
    partes.append(F.caixa("parede_fundo", (0, D - E / 2, H / 2), (W * 2, E, H), barro))
    partes.append(F.caixa("parede_esq", (-W + E / 2, 0, H / 2), (E, D * 2, H), barro_escuro))
    partes.append(F.caixa("parede_dir", (W - E / 2, 0, H / 2), (E, D * 2, H), barro_escuro))
    esq = pe - (-W)
    dir_ = W - pd
    partes.append(F.caixa("frente_esq", (-W + esq / 2, -D + E / 2, H / 2), (esq, E, H), barro))
    partes.append(F.caixa("frente_dir", (pd + dir_ / 2, -D + E / 2, H / 2), (dir_, E, H), barro))
    partes.append(F.caixa("verga", ((pe + pd) / 2, -D + E / 2, (ph + H) / 2), (pd - pe, E, H - ph), barro))
    for ob in partes[-6:]:
        F.bagunca(ob, 0.012, semente=len(partes))
    # Escuro de dentro, visto pela porta e pela janela.
    partes.append(F.caixa("dentro", (0, 0, H / 2), (W * 2 - E * 2 - 0.02, D * 2 - E * 2 - 0.02, H - 0.02), escuro))


def empenas():
    # Triângulos de barro entre o alto das paredes e a cumeeira, nos dois lados.
    for s in (-1, 1):
        x = s * (W - 0.02)
        pts = [(x, -D, H), (x, D, H), (x, 0, ZC - 0.1)]
        faces = [(0, 1, 2)] if s > 0 else [(0, 2, 1)]
        partes.append(F.malha("empena%d" % (s + 1), pts, faces, barro_escuro))


def barrado():
    # Barra de barro mais claro embaixo (respingo da chuva) em volta das paredes.
    partes.append(F.caixa("barra_frente_esq", (-W + (PORTA[0] + W) / 2, -D - 0.005, 0.22), (PORTA[0] + W, 0.02, 0.44), barro_claro))
    partes.append(F.caixa("barra_frente_dir", ((PORTA[1] + W) / 2, -D - 0.005, 0.22), (W - PORTA[1], 0.02, 0.44), barro_claro))
    for s in (-1, 1):
        partes.append(F.caixa("barra_lado%d" % (s + 1), (s * (W + 0.005), 0, 0.22), (0.02, D * 2, 0.44), barro_claro))


def trama():
    # Onde o barro caiu e aparece a trama de varas (o "pau a pique").
    C.pau_a_pique("trama1", partes, (-2.05, -D, 1.75), 0.55, 0.42, barro_cru, vara, -1, semente=1)
    C.pau_a_pique("trama2", partes, (2.05, -D, 0.75), 0.4, 0.3, barro_cru, vara, -1, semente=2)
    C.pau_a_pique("trama3", partes, (-0.9, D, 1.2), 0.6, 0.5, barro_cru, vara, +1, semente=3)


def esteios():
    for i, (x, y) in enumerate(((-W, -D), (W, -D), (-W, D), (W, D))):
        C.esteio("esteio%d" % i, partes, x, y, H + 0.12, 0.11, madeira, semente=i)
    # Frechais: as vigas que correm em cima das paredes e seguram o telhado.
    for s in (-1, 1):
        partes.append(F.tora("frechal%d" % (s + 1), (-W - 0.45, s * D, H + 0.08), (W + 0.45, s * D, H + 0.08), 0.09, madeira, madeira_clara))


def porta():
    pe, pd, ph = PORTA
    # Batentes e soleira.
    partes.append(F.caixa("batente_e", (pe - 0.05, -D - 0.02, ph / 2), (0.1, E + 0.06, ph), madeira))
    partes.append(F.caixa("batente_d", (pd + 0.05, -D - 0.02, ph / 2), (0.1, E + 0.06, ph), madeira))
    partes.append(F.caixa("batente_cima", ((pe + pd) / 2, -D - 0.02, ph + 0.05), (pd - pe + 0.2, E + 0.06, 0.1), madeira))
    partes.append(F.caixa("soleira", ((pe + pd) / 2, -D - 0.06, 0.06), (pd - pe + 0.3, 0.3, 0.12), madeira_clara))
    # A folha da porta, de tábuas, aberta para fora.
    import math
    ang = 72
    dx, dy = math.cos(math.radians(-ang)), math.sin(math.radians(-ang))
    larg = pd - pe - 0.05
    cx, cy = pe + dx * larg / 2, -D - 0.06 + dy * larg / 2
    folha = F.caixa("folha", (cx, cy, ph / 2 - 0.02), (larg, 0.05, ph - 0.08), madeira_clara, giro=(0, 0, -ang))
    F.bagunca(folha, 0.006, semente=4)
    partes.append(folha)
    for k, z in enumerate((0.35, ph - 0.45)):
        partes.append(F.caixa("travessa%d" % k, (cx - 0.03 * dy * -1, cy - 0.03, z), (larg * 0.9, 0.04, 0.1), madeira, giro=(0, 0, -ang)))


def janela():
    # Janela de tramela na frente, com a portinhola aberta.
    x, z, lw, lh = -1.45, 1.35, 0.62, 0.55
    partes.append(F.caixa("vao_janela", (x, -D - 0.006, z), (lw, 0.02, lh), escuro))
    for nome, c, t in (("j_cima", (x, -D - 0.03, z + lh / 2 + 0.04), (lw + 0.16, 0.06, 0.08)),
                       ("j_baixo", (x, -D - 0.05, z - lh / 2 - 0.04), (lw + 0.24, 0.12, 0.08)),
                       ("j_esq", (x - lw / 2 - 0.04, -D - 0.03, z), (0.08, 0.06, lh)),
                       ("j_dir", (x + lw / 2 + 0.04, -D - 0.03, z), (0.08, 0.06, lh))):
        partes.append(F.caixa(nome, c, t, madeira))
    partes.append(F.caixa("portinhola", (x - lw / 2 - 0.1, -D - 0.32, z), (lw, 0.04, lh), madeira_clara, giro=(0, 0, 100)))


def telhado():
    C.telhado("sape", partes, W + 0.42, BEIRAL_Y, ZC, ANG, [sape, sape_escuro, sape_velho], sape_escuro, cipo,
              grossura=0.28, semente=5)


def coisas_da_porta():
    # Banco de tábua, um pote d'água de barro e lenha empilhada no oitão.
    bx = 1.75
    partes.append(F.caixa("banco", (bx, -D - 0.42, 0.45), (1.25, 0.32, 0.07), madeira_clara, chanfro=0.01))
    for s in (-1, 1):
        partes.append(F.caixa("pe_banco%d" % (s + 1), (bx + s * 0.48, -D - 0.42, 0.21), (0.08, 0.26, 0.42), madeira))
    partes.append(F.esfera("pote", (-0.5, -D - 0.38, 0.3), 0.24, pote, escala=(1, 1, 1.15)))
    partes.append(F.cilindro("boca_pote", (-0.5, -D - 0.38, 0.52), 0.09, 0.12, pote, lados=8, raio_topo=0.11))
    partes.append(F.cilindro("tampa_pote", (-0.5, -D - 0.38, 0.64), 0.12, 0.03, madeira, lados=8))
    # Lenha empilhada deitada ao longo da parede da direita (3 + 2 + 1).
    k = 0
    for fila, quantas in enumerate((3, 2, 1)):
        for i in range(quantas):
            x = W + 0.28 + (i - (quantas - 1) / 2) * 0.21
            z = 0.1 + fila * 0.18
            partes.append(F.tora("lenha%d" % k, (x, -0.9 + 0.04 * i, z), (x + 0.02, 0.35 - 0.05 * fila, z), 0.095, madeira, madeira_clara))
            k += 1


def madeiramento():
    # Esteios de madeira escura no meio das paredes e a viga de baixo (como nas casas caiadas do desenho).
    for k, x in enumerate((-0.62, 1.1)):
        partes.append(F.caixa("esteio_frente%d" % k, (x, -D - 0.03, H / 2), (0.14, 0.08, H), madeira))
    for s in (-1, 1):
        partes.append(F.caixa("esteio_lado%d" % (s + 1), (s * (W + 0.03), 0, H / 2), (0.08, 0.14, H), madeira))
    partes.append(F.caixa("viga_frente", (0, -D - 0.035, H - 0.08), (W * 2, 0.08, 0.14), madeira))
    janela2()


def janela2():
    x, z, lw, lh = 1.6, 1.35, 0.55, 0.55
    partes.append(F.caixa("vao_janela2", (x, -D - 0.006, z), (lw, 0.02, lh), escuro))
    for nome, c, t in (("j2_cima", (x, -D - 0.04, z + lh / 2 + 0.04), (lw + 0.16, 0.08, 0.08)),
                       ("j2_baixo", (x, -D - 0.06, z - lh / 2 - 0.04), (lw + 0.24, 0.12, 0.08)),
                       ("j2_esq", (x - lw / 2 - 0.04, -D - 0.04, z), (0.08, 0.08, lh)),
                       ("j2_dir", (x + lw / 2 + 0.04, -D - 0.04, z), (0.08, 0.08, lh)),
                       ("j2_cruz_v", (x, -D - 0.03, z), (0.04, 0.04, lh)),
                       ("j2_cruz_h", (x, -D - 0.03, z), (lw, 0.04, 0.04))):
        partes.append(F.caixa(nome, c, t, madeira))


def chamine():
    # Chaminé de barro e pedra saindo do telhado, perto da cumeeira, nos fundos da casa.
    x, y = 1.3, 0.55
    partes.append(F.caixa("chamine", (x, y, ZC - 0.1), (0.5, 0.45, 1.5), barro_cru, chanfro=0.03))
    partes.append(F.caixa("chamine_topo", (x, y, ZC + 0.7), (0.6, 0.55, 0.1), pedra, chanfro=0.02))


def degraus():
    pe, pd, _ = PORTA
    for k in range(2):
        d = F.caixa("degrau%d" % k, ((pe + pd) / 2, -D - 0.3 - k * 0.28, 0.1 - k * 0.06), (pd - pe + 0.5 - k * 0.1, 0.32, 0.14), pedra, chanfro=0.03)
        F.bagunca(d, 0.012, semente=20 + k)
        partes.append(d)


def juntar():
    F.juntar("rancho_casa", partes)


PASSOS = [
    ("procurando um desenho do rancho", desenho),
    ("batendo o chão do terreiro", chao),
    ("levantando as paredes de pau a pique, caiadas", paredes),
    ("fechando as empenas dos lados", empenas),
    ("barrado de barro claro (respingo da chuva)", barrado),
    ("mostrando a trama de varas do pau a pique", trama),
    ("fincando os esteios e os frechais", esteios),
    ("pondo a porta de tábuas, aberta", porta),
    ("abrindo a janela de tramela", janela),
    ("esteios de madeira e outra janela", madeiramento),
    ("cobrindo com sapé, em fileiras", telhado),
    ("chaminé de barro e pedra", chamine),
    ("degraus de pedra na porta", degraus),
    ("banco, pote d'água e lenha", coisas_da_porta),
    ("juntando tudo numa peça só", juntar),
]
