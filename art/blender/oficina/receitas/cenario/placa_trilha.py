# Receita: placa do Caminho de Viamão (art/modelos/cenario/placa_trilha.glb).
# Poste de ~1,8 m; tábua lisa de 2,1 m com o centro a 1,6 m (o jogo escreve o texto na frente, em y = -0.1).
# F (ferramentas) e DESENHOS (pasta dos desenhos do usuário) vêm da oficina.

import glob
import os

madeira_poste = F.material("madeira_poste", (0.36, 0.25, 0.16))
madeira_tabua = F.material("madeira_tabua", (0.55, 0.41, 0.27))
madeira_escura = F.material("madeira_escura", (0.27, 0.18, 0.11))
ferro = F.material("ferro_prego", (0.12, 0.11, 0.10), rugosidade=0.5, metal=0.8)
partes = []


def desenho():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "placa_trilha*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=2.2)


def poste():
    p = F.cilindro("poste", (0, 0.07, -0.25), 0.065, 2.0, madeira_poste, lados=7)
    F.bagunca(p, 0.008, semente=3)
    partes.append(p)


def ponta():
    # Topo do poste cortado a facão, em ponta.
    partes.append(F.cilindro("ponta", (0, 0.07, 1.75), 0.065, 0.12, madeira_poste, lados=7, raio_topo=0.015))


def tabuas():
    # Duas tábuas deitadas, com uma fresta entre elas.
    for k, z in enumerate((1.735, 1.465)):
        t = F.caixa("tabua%d" % k, (0, 0, z), (2.1, 0.05, 0.26), madeira_tabua, giro=(0, (-1.2, 0.8)[k], 0), chanfro=0.008)
        F.bagunca(t, 0.004, semente=7 + k)
        partes.append(t)


def travessas():
    # Ripas de trás que prendem as tábuas ao poste.
    for x in (-0.85, 0.85):
        partes.append(F.caixa("ripa", (x, 0.04, 1.6), (0.07, 0.03, 0.6), madeira_escura))


def pregos():
    for x in (-0.85, 0.0, 0.85):
        for z in (1.735, 1.465):
            if x == 0.0:
                continue
            partes.append(F.cilindro("prego", (x, -0.027, z), 0.012, 0.006, ferro, lados=6, giro=(90, 0, 0)))


def amarra():
    # Tira de couro amarrando a tábua no poste.
    partes.append(F.caixa("couro", (0, 0.07, 1.6), (0.16, 0.16, 0.05), F.material("couro", (0.40, 0.26, 0.14)), giro=(0, 0, 45)))


def pedras():
    # Pedras calçando o pé do poste.
    for k, (x, y, r) in enumerate(((0.12, 0.0, 0.09), (-0.1, 0.12, 0.08), (0.02, 0.2, 0.07), (-0.08, -0.06, 0.06))):
        s = F.esfera("pedra%d" % k, (x, y + 0.07, r * 0.4), r, F.material("pedra", (0.50, 0.48, 0.45)), escala=(1.2, 1.0, 0.65), detalhe=1, suave=False)
        F.bagunca(s, r * 0.15, semente=20 + k)
        partes.append(s)


def juntar():
    F.juntar("placa_trilha", partes)


PASSOS = [
    ("procurando o seu desenho de referência", desenho),
    ("fincando o poste de madeira", poste),
    ("cortando a ponta do poste a facão", ponta),
    ("pregando as duas tábuas", tabuas),
    ("ripas de trás, para firmar", travessas),
    ("pregos de ferro", pregos),
    ("amarrando com tira de couro", amarra),
    ("calçando o pé com pedras", pedras),
    ("juntando tudo numa peça só (mais leve para o jogo)", juntar),
]
