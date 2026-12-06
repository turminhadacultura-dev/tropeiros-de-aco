# Receita: caixote com lampião e livro, saco de provisões e pilha de lenha
# (art/modelos/cenario/toca_suprimentos.glb). A frente (-Y) fica virada para a fogueira.

import os

tabua = F.material("tabua_caixote", (0.58, 0.44, 0.29))
tabua_escura = F.material("tabua_caixote_escura", (0.38, 0.27, 0.17))
ferro = F.material("ferro", (0.14, 0.13, 0.12), rugosidade=0.5, metal=0.7)
vidro = F.material("vidro_lampiao", (1.0, 0.78, 0.42), rugosidade=0.2, brilho=2.5)
capa = F.material("capa_livro", (0.50, 0.20, 0.13))
papel = F.material("papel", (0.90, 0.85, 0.72))
aniagem = F.material("aniagem", (0.77, 0.66, 0.46), rugosidade=1.0)
corda = F.material("corda", (0.60, 0.50, 0.35))
casca = F.material("casca", (0.42, 0.30, 0.19))
miolo = F.material("miolo", (0.80, 0.64, 0.42))
partes = []

CX = -0.45   # caixote à esquerda, saco no meio, lenha à direita


def caixote():
    partes.append(F.caixa("caixote", (CX, 0, 0.25), (0.7, 0.5, 0.5), tabua, chanfro=0.01))
    # Frestas entre as tábuas (na frente e dos lados).
    for z in (0.17, 0.33):
        partes.append(F.caixa("fresta", (CX, -0.252, z), (0.66, 0.006, 0.012), tabua_escura))
        partes.append(F.caixa("fresta_l", (CX - 0.352, 0, z), (0.006, 0.46, 0.012), tabua_escura))


def quinas():
    # Ripas escuras nas quinas e na borda de cima.
    for x in (CX - 0.33, CX + 0.33):
        for y in (-0.23, 0.23):
            partes.append(F.caixa("quina", (x, y, 0.25), (0.06, 0.06, 0.5), tabua_escura))
    partes.append(F.caixa("borda_f", (CX, -0.235, 0.475), (0.7, 0.04, 0.05), tabua_escura))
    partes.append(F.caixa("borda_t", (CX, 0.235, 0.475), (0.7, 0.04, 0.05), tabua_escura))


def lampiao():
    x, y, z = CX - 0.17, -0.04, 0.5
    partes.append(F.cilindro("lamp_base", (x, y, z), 0.065, 0.04, ferro, lados=8))
    partes.append(F.cilindro("lamp_vidro", (x, y, z + 0.04), 0.05, 0.13, vidro, lados=8))
    for k in range(4):
        import math
        a = math.tau * k / 4 + 0.4
        partes.append(F.cilindro("lamp_grade", (x + math.cos(a) * 0.055, y + math.sin(a) * 0.055, z + 0.04), 0.008, 0.13, ferro, lados=4))
    partes.append(F.cilindro("lamp_tampa", (x, y, z + 0.17), 0.068, 0.06, ferro, lados=8, raio_topo=0.025))
    partes.append(F.tora("lamp_alca", (x - 0.045, y, z + 0.22), (x + 0.045, y, z + 0.22), 0.007, ferro, lados=4))
    partes.append(F.tora("lamp_alca_l", (x - 0.045, y, z + 0.22), (x - 0.03, y, z + 0.27), 0.007, ferro, lados=4))
    partes.append(F.tora("lamp_alca_r", (x + 0.045, y, z + 0.22), (x + 0.03, y, z + 0.27), 0.007, ferro, lados=4))


def livro():
    x, y, z = CX + 0.12, 0.0, 0.5
    partes.append(F.caixa("livro_capa", (x, y, z + 0.022), (0.24, 0.17, 0.044), capa, giro=(0, 0, 12)))
    partes.append(F.caixa("livro_folhas", (x + 0.004, y - 0.004, z + 0.022), (0.23, 0.16, 0.032), papel, giro=(0, 0, 12)))


def saco():
    s = F.esfera("saco", (0.22, 0.02, 0.3), 1.0, aniagem, escala=(0.24, 0.19, 0.30), detalhe=2, suave=False)
    for v in s.data.vertices:          # fundo assentado no chão e frente achatada (para o rótulo)
        if v.co.z < -0.24:
            v.co.z = -0.24 - (v.co.z + 0.24) * 0.2
        if v.co.y < -0.15:
            v.co.y = -0.15 + (v.co.y + 0.15) * 0.15
    s.data.update()
    F.bagunca(s, 0.012, semente=5)
    partes.append(s)


def boca_do_saco():
    partes.append(F.cilindro("saco_pescoco", (0.22, 0.03, 0.56), 0.07, 0.07, aniagem, lados=7))
    partes.append(F.cilindro("saco_amarra", (0.22, 0.03, 0.59), 0.075, 0.025, corda, lados=7))
    partes.append(F.cilindro("saco_boca", (0.22, 0.03, 0.615), 0.06, 0.09, aniagem, lados=7, raio_topo=0.11))


def rotulo():
    img = os.path.join(TEXTURAS, "saco_provisoes.png")
    partes.append(F.quadro("rotulo", (0.22, -0.137, 0.31), 0.25, 0.19, img))


def lenha():
    # Pilha de lenha com as pontas cortadas viradas para a frente: 3, 2 e 1 toras.
    for fila, (n, z) in enumerate(((3, 0.075), (2, 0.2), (1, 0.325))):
        for k in range(n):
            x = 0.78 + (k - (n - 1) / 2) * 0.155
            partes.append(F.tora("lenha", (x, -0.3, z), (x, 0.3 + 0.04 * ((k + fila) % 2), z), 0.075, casca, miolo))


def juntar():
    F.juntar("toca_suprimentos", partes)


PASSOS = [
    ("montando o caixote de tábuas", caixote),
    ("ripas escuras nas quinas", quinas),
    ("o lampião em cima do caixote", lampiao),
    ("o livro de anotações", livro),
    ("o saco de aniagem", saco),
    ("amarrando a boca do saco", boca_do_saco),
    ("carimbando PROVISÕES - PARANÁ", rotulo),
    ("empilhando a lenha", lenha),
    ("juntando tudo numa peça só", juntar),
]
