# Receita: grilo em cima de uma pedra (art/modelos/objetos/grilo.glb). Pedra de ~0,45 m.
import pecas as P

pedra = F.material("pedra", (0.47, 0.45, 0.42))
musgo = F.material("musgo", (0.25, 0.38, 0.12), rugosidade=1.0)
grilo = F.material("grilo", (0.32, 0.36, 0.12), rugosidade=0.5)
grilo_esc = F.material("grilo_escuro", (0.18, 0.20, 0.06), rugosidade=0.5)
partes = []


def a_pedra():
    p = P.elip("pedra", (0, 0, 0.16), (0.22, 0.2, 0.16), pedra, detalhe=2, suave=False)
    F.bagunca(p, 0.015, semente=2)
    partes.append(p)
    partes.append(P.elip("musgo", (0.08, 0.1, 0.24), (0.1, 0.08, 0.04), musgo, detalhe=1))


def o_grilo():
    z = 0.335
    partes.append(P.elip("corpo", (0, 0.01, z), (0.03, 0.075, 0.028), grilo))
    partes.append(P.elip("cabeca", (0, -0.075, z + 0.008), (0.026, 0.026, 0.028), grilo_esc))
    for sx in (-1, 1):
        partes.append(P.linha("coxa%d" % (sx + 1), [(sx * 0.02, 0.0, z), (sx * 0.055, 0.03, z + 0.05), (sx * 0.065, 0.085, z - 0.01)], 0.008, grilo, raio_fim=0.004))
        partes.append(P.linha("perninha%d" % (sx + 1), [(sx * 0.02, -0.04, z - 0.01), (sx * 0.05, -0.05, z - 0.03)], 0.004, grilo_esc))
        partes.append(P.linha("antena%d" % (sx + 1), [(sx * 0.01, -0.09, z + 0.02), (sx * 0.04, -0.15, z + 0.07), (sx * 0.06, -0.2, z + 0.06)], 0.002, grilo_esc, lados=3))


PASSOS = [
    ("procurando um desenho do grilo", lambda: P.desenho(DESENHOS, "grilo", 0.5)),
    ("pedra com musgo", a_pedra),
    ("o grilo, de antenas compridas", o_grilo),
    ("juntando", lambda: F.juntar("grilo", partes)),
]
