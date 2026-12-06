# Receita: jararaca enrolada (art/modelos/bichos/jararaca.glb). ~0,5 m de roda.
# Duas peças: "corpo" (enrolado no chão) e "cabeca" (pescoço e cabeça; a junta fica a 8 cm do chão, no meio:
# o jogo a abaixa quando a cobra está calma, levanta em S quando se assusta e estica no bote).
import math
import pecas as P
from pecas import G, GR

base = F.material("jararaca", (0.46, 0.36, 0.22), rugosidade=0.5)
escura = F.material("jararaca_mancha", (0.20, 0.14, 0.08), rugosidade=0.5)
clara = F.material("jararaca_clara", (0.62, 0.52, 0.34), rugosidade=0.5)
olho = F.material("jararaca_olho", (0.75, 0.60, 0.10), rugosidade=0.2)
lingua = F.material("jararaca_lingua", (0.20, 0.05, 0.08))
corpo, cabeca = [], []
J = 0.08   # altura da junta do pescoço


def enrolada():
    voltas, n = 2.3, 34
    prev = None
    for k in range(n + 1):
        u = k / n
        a = u * voltas * math.tau
        r = 0.24 + (0.06 - 0.24) * u
        pt = G(math.cos(a) * r, 0.035 + u * 0.05, math.sin(a) * r)
        if prev:
            mat = escura if k % 3 == 0 else (clara if k % 3 == 1 else base)
            raio = 0.037 + (0.031 - 0.037) * u
            corpo.append(F.tubo("gomo%d" % k, [prev, pt], [raio, raio], mat, lados=7))
            corpo.append(F.esfera("junta%d" % k, pt, raio, mat, detalhe=1))
        prev = pt
    corpo.append(P.linha("rabo", [G(0.24, 0.03, 0), G(0.3, 0.02, 0.12), G(0.28, 0.015, 0.2)], 0.022, base, raio_fim=0.004))


def a_cabeca():
    cabeca.append(P.linha("pescoco", [G(0, J, 0), G(0, J + 0.1, 0.04), G(0, J + 0.2, -0.02), G(0, J + 0.24, -0.1)], 0.03, base, lados=7, raio_fim=0.026))
    cabeca.append(P.elip("cabeca", G(0, J + 0.25, -0.15), GR(0.05, 0.026, 0.07), base))
    cabeca.append(P.elip("desenho", G(0, J + 0.262, -0.15), GR(0.034, 0.012, 0.055), escura))
    cabeca.append(P.linha("lingua", [G(0, J + 0.245, -0.21), G(0, J + 0.245, -0.25), G(0.012, J + 0.25, -0.27)], 0.004, lingua, lados=3))
    for sx in (-1, 1):
        cabeca.append(P.elip("olho", G(sx * 0.038, J + 0.26, -0.18), (0.009,) * 3, olho))
        cabeca.append(P.elip("faixa", G(sx * 0.042, J + 0.252, -0.15), GR(0.006, 0.006, 0.04), escura))


PASSOS = [
    ("procurando um desenho da jararaca", lambda: P.desenho(DESENHOS, "jararaca", 0.6)),
    ("corpo enrolado com as manchas", enrolada),
    ("juntando o corpo", lambda: F.juntar("corpo", corpo)),
    ("pescoço e cabeça triangular", a_cabeca),
    ("juntando a cabeça", lambda: F.juntar("cabeca", cabeca)),
]
