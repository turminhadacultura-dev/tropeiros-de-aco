# Receita: o velho tropeiro Joaquim (art/modelos/personagens/joaquim.glb).
# É o sapo tropeiro da receita tropeiro.py (lida daqui, sem copiar) com cara de velho:
# bigodão e barba brancos, sobrancelhas brancas, um curativo na testa (fugiu do bando do Corvo)
# e uma bengala de galho na mão direita. As mesmas peças por junta do tropeiro.
import math
import os

from mathutils import Vector

_aqui = os.path.normpath(os.path.join(os.path.dirname(DESENHOS), "..", "blender", "oficina", "receitas", "personagens", "tropeiro.py"))
exec(compile(open(_aqui, encoding="utf-8").read(), _aqui, "exec"), globals())

barba = F.material("barba", (0.92, 0.91, 0.87), rugosidade=1.0)
barba_sombra = F.material("barba_sombra", (0.78, 0.77, 0.72), rugosidade=1.0)
pano = F.material("curativo", (0.90, 0.86, 0.76), rugosidade=1.0)
galho = F.material("bengala", (0.40, 0.28, 0.17))


def desenho_joaquim():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "joaquim*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=2.1, x=1.4)


def bigode():
    c = partes["cabeca"]
    for _, s in LADOS:
        x = s * 0.075
        y = _cara_y(x, 1.585) - 0.02
        b = F.esfera("bigode", (x, y, 1.575), 1.0, barba, escala=(0.095, 0.035, 0.03), detalhe=2)
        b.rotation_euler = (0, math.radians(-s * 18), math.radians(s * 8))
        F.bagunca(b, 0.004, semente=int(s + 2))
        c.append(b)


def barba_branca():
    c = partes["cabeca"]
    b = F.esfera("barba", (0, -0.19, 1.4), 1.0, barba, escala=(0.19, 0.1, 0.085), detalhe=3)
    F.bagunca(b, 0.01, semente=7)
    c.append(b)
    p = F.esfera("barba_ponta", (0, -0.22, 1.33), 1.0, barba_sombra, escala=(0.09, 0.06, 0.06), detalhe=2)
    F.bagunca(p, 0.008, semente=8)
    c.append(p)


def sobrancelhas():
    c = partes["cabeca"]
    for _, s in LADOS:
        b = F.esfera("sobrancelha", (s * 0.15, -0.15, 1.83), 1.0, barba, escala=(0.07, 0.03, 0.022), detalhe=2)
        b.rotation_euler = (0, math.radians(s * 14), 0)
        F.bagunca(b, 0.004, semente=int(s + 5))
        c.append(b)


def curativo():
    c = partes["cabeca"]
    x, z = 0.06, 1.79
    y = _cara_y(x, 1.7) + 0.02
    c.append(F.caixa("curativo_v", (x, y - 0.03, z), (0.03, 0.01, 0.1), pano, giro=(-50, 0, 40)))
    c.append(F.caixa("curativo_h", (x, y - 0.03, z), (0.03, 0.01, 0.1), pano, giro=(-50, 0, -40)))


def bengala():
    om = Vector((-0.25, 0, OMBRO))
    d = Vector((-0.15, -0.05, -1.0)).normalized()
    palma = om + d * 0.48 + Vector((0, -0.02, 0))
    c = partes["braco_d"]
    c.append(F.tubo("bengala", [palma + Vector((0, -0.02, 0.06)), palma + Vector((-0.02, -0.06, -0.35)), Vector((palma.x - 0.04, -0.1, 0.02))],
                    [0.022, 0.02, 0.018], galho, lados=6))
    c.append(F.tubo("castao", [palma + Vector((0, -0.02, 0.06)), palma + Vector((0, 0.04, 0.1)), palma + Vector((0, 0.08, 0.07))],
                    [0.022, 0.022, 0.02], galho, lados=6))


PASSOS[0] = ("procurando o seu desenho (Joaquim)", desenho_joaquim)
PASSOS[-1:-1] = [
    ("bigodão branco", bigode),
    ("barba branca de velho", barba_branca),
    ("sobrancelhas brancas", sobrancelhas),
    ("curativo na testa (fugiu do bando)", curativo),
    ("bengala de galho na mão direita", bengala),
]
