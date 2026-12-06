# Receita: cavalete de pintor com o quadro de 1,3 × 1,0 m (art/modelos/cenario/cavalete.glb).
# O jogo põe a pintura e o pano por cima (centro do quadro a 1,25 m, inclinado 9° para trás) e pode
# esticar o cavalete para o tamanho de cada obra. A pintura fica virada para a frente (-Y, a trilha).
import math
import pecas as P

madeira = F.material("madeira_cavalete", (0.50, 0.36, 0.22))
moldura = F.material("moldura", (0.36, 0.24, 0.13))
tinta = F.material("respingo", (0.70, 0.30, 0.15))
partes = []
LX, LY = 1.3, 1.0
CZ = 0.75 + LY / 2
INC = -9


def pernas():
    s = LX * 0.45
    for sx in (-1, 1):
        partes.append(F.caixa("perna%d" % (sx + 1), (sx * s, -0.1, CZ * 0.55 + 0.25), (0.07, 0.07, 2 * (CZ * 0.55 + 0.4)), madeira, giro=(-INC, -sx * 7, 0)))
    partes.append(F.caixa("perna_tras", (0, 0.55, CZ * 0.5), (0.06, 0.06, 2 * CZ * 0.55), madeira, giro=(-26, 0, 0)))
    partes.append(F.caixa("apoio", (0, -0.02, 0.72), (2 * s + 0.3, 0.16, 0.06), madeira, giro=(-INC, 0, 0)))
    partes.append(P.elip("respingo", (0.2, -0.11, 0.73), (0.04, 0.02, 0.005), tinta, giro=(0, 0, 0)))


def a_moldura():
    fw = 0.05
    hx, hy = LX / 2, LY / 2
    r = math.radians(-INC)
    def no_quadro(x, z):
        return (x, 0.0 + math.sin(r) * z, CZ + math.cos(r) * z)
    for nome, (x, z), (sx, sz) in (("cima", (0, hy + fw / 2), (LX + 2 * fw, fw)), ("baixo", (0, -hy - fw / 2), (LX + 2 * fw, fw)),
                                    ("esq", (-hx - fw / 2, 0), (fw, LY)), ("dir", (hx + fw / 2, 0), (fw, LY))):
        partes.append(F.caixa("moldura_" + nome, no_quadro(x, z), (sx, 0.06, sz), moldura, giro=(-INC, 0, 0)))
    partes.append(F.caixa("fundo", (0, 0.03 + math.sin(r) * 0, CZ), (LX, 0.015, LY), madeira, giro=(-INC, 0, 0)))


PASSOS = [
    ("procurando um desenho do cavalete", lambda: P.desenho(DESENHOS, "cavalete", 2.0)),
    ("pernas e apoio", pernas),
    ("moldura do quadro (a pintura entra no jogo)", a_moldura),
    ("juntando", lambda: F.juntar("cavalete", partes)),
]
