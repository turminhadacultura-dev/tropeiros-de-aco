# Receita: homem do bando do Corvo, vigia e salteador (art/modelos/personagens/bando_corvo.glb).
# O sapo tropeiro da receita tropeiro.py (lida daqui) com cara de bandido, sem assustar demais:
# lenço escuro tapando a boca, olhos meio fechados (desconfiados), pena de corvo no chapéu,
# cartucheira cruzada no peito e facão na cintura. O jogo pinta poncho e chapéu de preto.
import math
import os

from mathutils import Vector

_aqui = os.path.normpath(os.path.join(os.path.dirname(DESENHOS), "..", "blender", "oficina", "receitas", "personagens", "tropeiro.py"))
exec(compile(open(_aqui, encoding="utf-8").read(), _aqui, "exec"), globals())

lenco = F.material("lenco_bando", (0.30, 0.12, 0.11), rugosidade=0.95)
pena = F.material("pena_corvo", (0.05, 0.05, 0.08), rugosidade=0.35)
cartucheira = F.material("cartucheira", (0.28, 0.17, 0.09), rugosidade=0.7)
bala = F.material("bala", (0.72, 0.58, 0.30), rugosidade=0.3, metal=0.9)
bainha = F.material("bainha", (0.22, 0.13, 0.07), rugosidade=0.7)


def desenho_bando():
    imgs = sorted(glob.glob(os.path.join(DESENHOS, "bando*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=2.1, x=1.4)


def lenco_na_cara():
    c = partes["cabeca"]
    L = 0.27
    xs = [L * (k / 14 * 2 - 1) for k in range(15)]
    cima = lambda x: 1.585 - 0.015 * (x / L) ** 2
    baixo = lambda x: 1.5 - 0.1 * (1 - abs(x) / L)        # ponta em "V" no meio, como lenço dobrado
    c.append(_faixa("lenco", xs, cima, baixo, lenco, afasta=0.032, linhas=6))
    c.append(F.esfera("no_lenco", (0.0, 0.25, 1.58), 0.05, lenco, escala=(1.2, 0.8, 0.9), detalhe=2))


def olhos_desconfiados():
    c = partes["cabeca"]
    for _, s in LADOS:
        x = s * 0.145
        p = F.esfera("palpebra", (x, -0.157, 1.775), 0.075, pele, escala=(1.0, 1.0, 0.55), detalhe=2)
        p.rotation_euler = (0, math.radians(s * 12), 0)
        c.append(p)


def pena_no_chapeu():
    c = partes["cabeca"]
    p = F.esfera("pena", (0.17, 0.1, 1.9), 1.0, pena, escala=(0.018, 0.035, 0.13), detalhe=2)
    p.rotation_euler = (math.radians(-20), math.radians(25), 0)
    c.append(p)


def cartucheira_no_peito():
    c = partes["corpo"]
    pts = [Vector((0.24, -0.25, 1.22)), Vector((0.05, -0.34, 1.04)), Vector((-0.2, -0.28, 0.86))]
    c.append(F.tubo("cartucheira", pts, [0.03, 0.03, 0.03], cartucheira, lados=6))
    for k in range(7):
        t = 0.12 + k * 0.12
        a, b, d = pts
        p = a.lerp(b, t * 2) if t < 0.5 else b.lerp(d, (t - 0.5) * 2)
        c.append(F.cilindro("bala%d" % k, (p.x, p.y - 0.03, p.z - 0.02), 0.011, 0.05, bala, lados=5))


def facao():
    c = partes["corpo"]
    c.append(F.caixa("bainha", (0.2, -0.13, 0.62), (0.03, 0.07, 0.36), bainha, giro=(0, -8, 0)))
    c.append(F.tora("cabo_facao", (0.215, -0.13, 0.8), (0.225, -0.13, 0.93), 0.022, cabo, lados=6))


PASSOS[0] = ("procurando o seu desenho (bando do Corvo)", desenho_bando)
PASSOS[-1:-1] = [
    ("lenço escuro tapando a boca", lenco_na_cara),
    ("olhos desconfiados", olhos_desconfiados),
    ("pena de corvo no chapéu", pena_no_chapeu),
    ("cartucheira cruzada no peito", cartucheira_no_peito),
    ("facão na cintura", facao),
]
