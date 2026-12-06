# Receita: caldeirão pendurado sobre o fogo numa trave de forquilhas (art/modelos/cenario/trempe_caldeirao.glb).
# Do desenho acampamentos.png. Vai em cima da fogueira da toca (centro em 0, 0, 0; o fogo é do jogo).
import pecas as P

madeira = F.material("madeira", (0.38, 0.26, 0.16))
madeira_clara = F.material("madeira_clara", (0.58, 0.43, 0.27))
ferro = F.material("ferro_caldeirao", (0.12, 0.11, 0.11), rugosidade=0.55, metal=0.6)
corrente = F.material("corrente", (0.30, 0.29, 0.28), rugosidade=0.4, metal=0.8)
caldo = F.material("caldo", (0.45, 0.30, 0.12), rugosidade=0.3)
partes = []
X = 0.95


def forquilhas():
    for s in (-1, 1):
        partes.append(F.tora("forquilha%d" % (s + 1), (s * X, 0, -0.2), (s * X, 0, 1.15), 0.05, madeira, madeira_clara, lados=6))
        for d in (-1, 1):
            partes.append(F.tora("galho%d%d" % (s + 1, d + 1), (s * X, 0, 1.05), (s * X + d * 0.1, 0, 1.3), 0.03, madeira, lados=5))
    partes.append(F.tora("trave", (-X - 0.2, 0, 1.18), (X + 0.2, 0, 1.18), 0.035, madeira, madeira_clara, lados=6))


def caldeirao():
    for k in range(5):
        partes.append(P.anel("elo%d" % k, (0, 0, 1.12 - k * 0.07), 0.025, 0.006, corrente, eixo="x" if k % 2 else "y", lados=8, lados_tubo=4))
    partes.append(P.anel("alca", (0, 0, 0.72), 0.24, 0.01, corrente, eixo="y", de=0, ate=3.1416, lados=10))
    partes.append(P.elip("caldeirao", (0, 0, 0.58), (0.26, 0.26, 0.2), ferro, detalhe=3))
    partes.append(P.anel("borda", (0, 0, 0.72), 0.23, 0.02, ferro, lados=16))
    partes.append(F.cilindro("caldo", (0, 0, 0.7), 0.21, 0.012, caldo, lados=14))
    for s in (-1, 1):
        partes.append(P.anel("orelha%d" % (s + 1), (s * 0.24, 0, 0.72), 0.035, 0.01, ferro, eixo="y", lados=8))


PASSOS = [
    ("procurando o desenho do acampamento", lambda: P.desenho(DESENHOS, "acampamentos", 1.5)),
    ("forquilhas e trave", forquilhas),
    ("caldeirão pendurado na corrente", caldeirao),
    ("juntando", lambda: F.juntar("trempe_caldeirao", partes)),
]
