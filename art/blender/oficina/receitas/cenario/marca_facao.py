# Receita: mourão fino com um X talhado a facão (art/modelos/cenario/marca_facao.glb). ~1,2 m.
# É o rastro do bando: só se vê de perto. O X aparece dos dois lados (frente e trás).
import pecas as P

casca = F.material("casca", (0.32, 0.23, 0.15))
corte = F.material("corte_claro", (0.86, 0.74, 0.52))
galho = F.material("galho_seco", (0.26, 0.18, 0.12))
folha = F.material("folha_seca", (0.55, 0.38, 0.18), rugosidade=1.0)
partes = []


def mourao():
    m = F.tora("mourao", (0, 0, -0.07), (0.02, 0, 1.17), 0.075, casca, corte, lados=6, raio_b=0.06)
    F.bagunca(m, 0.008, semente=3)
    partes.append(m)


def marca_x():
    for lado in (-1, 1):
        y = lado * 0.074
        for s in (-1, 1):
            partes.append(F.caixa("x%d%d" % (lado + 1, s + 1), (0.01, y, 0.82), (0.024, 0.012, 0.19), corte, giro=(0, s * 40, 0)))
        partes.append(F.caixa("lasca%d" % (lado + 1), (0.02, y * 1.05, 0.7), (0.04, 0.01, 0.022), corte, giro=(0, 20, 0)))


def no_chao():
    partes.append(F.tora("galho", (0.08, 0.05, 0.03), (0.6, 0.25, 0.03), 0.025, galho, lados=5))
    partes.append(F.tora("galhinho", (0.35, 0.15, 0.03), (0.45, 0.02, 0.06), 0.012, galho, lados=4))
    for k, (x, y) in enumerate(((-0.15, 0.1), (0.2, -0.12), (-0.05, -0.18))):
        partes.append(P.elip("folha%d" % k, (x, y, 0.005), (0.05, 0.025, 0.004), folha, giro=(0, 0, k * 60), detalhe=1))


PASSOS = [
    ("procurando um desenho da marca", lambda: P.desenho(DESENHOS, "marca_facao", 1.4)),
    ("mourão fino", mourao),
    ("X talhado a facão", marca_x),
    ("galho quebrado e folhas no pé", no_chao),
    ("juntando", lambda: F.juntar("marca_facao", partes)),
]
