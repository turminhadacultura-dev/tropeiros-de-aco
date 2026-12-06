# Ajudantes para as receitas de objetos pequenos (objetos dos desafios, pistas da trilha).
# Tudo em metros; frente = -Y; chão = z 0.

import glob
import math
import os
import random

import ferramentas as F


def desenho(pasta, nome, altura=1.0):
    """Se houver um desenho do usuário com o nome da peça, põe atrás como referência."""
    imgs = sorted(glob.glob(os.path.join(pasta, nome + "*.*")))
    if imgs:
        F.referencia(imgs[0], "frente", altura=altura)


def toco(partes, altura, raio=0.2, semente=1):
    """Toco de árvore cortado (onde ficam a ferradura, a cuia...): casca, miolo com anéis e raízes."""
    rnd = random.Random(semente)
    casca = F.material("casca_toco", (0.36, 0.26, 0.17))
    miolo = F.material("miolo_toco", (0.80, 0.64, 0.42))
    anel = F.material("anel_toco", (0.62, 0.46, 0.28))
    t = F.cilindro("toco", (0, 0, -0.05), raio, altura + 0.05, casca, lados=9, raio_topo=raio * 0.9)
    F.bagunca(t, 0.012, semente=semente)
    partes.append(t)
    partes.append(F.cilindro("toco_topo", (0, 0, altura - 0.004), raio * 0.86, 0.012, miolo, lados=9))
    partes.append(F.cilindro("toco_anel", (0, 0, altura + 0.006), raio * 0.45, 0.004, anel, lados=9))
    for k in range(4):
        a = k * math.tau / 4 + rnd.uniform(-0.4, 0.4)
        partes.append(F.tora("raiz%d" % k, (math.cos(a) * raio * 0.75, math.sin(a) * raio * 0.75, 0.1),
                             (math.cos(a) * raio * 1.45, math.sin(a) * raio * 1.45, 0.0), 0.075, casca, lados=6, raio_b=0.035))


def anel(nome, centro, raio, grossura, mat, eixo="z", lados=12, lados_tubo=5, de=0.0, ate=math.tau):
    """Arco ou anel de tubo (alça, estribo, ferradura). eixo: plano do anel ('z' = deitado)."""
    pts = []
    n = lados
    for k in range(n + 1):
        a = de + (ate - de) * k / n
        c, s = math.cos(a) * raio, math.sin(a) * raio
        if eixo == "z":
            p = (centro[0] + c, centro[1] + s, centro[2])
        elif eixo == "y":
            p = (centro[0] + c, centro[1], centro[2] + s)
        else:
            p = (centro[0], centro[1] + c, centro[2] + s)
        pts.append(p)
    return F.tubo(nome, pts, [grossura] * len(pts), mat, lados=lados_tubo)


def elip(nome, centro, raios, mat, giro=(0, 0, 0), detalhe=2, suave=True):
    """Elipsoide com os três raios (x, y, z) e giro em graus."""
    ob = F.esfera(nome, centro, 1.0, mat, escala=raios, detalhe=detalhe, suave=suave)
    ob.rotation_euler = [math.radians(a) for a in giro]
    return ob


def linha(nome, pontos, raio, mat, lados=5, raio_fim=None):
    """Tubo fino por uma lista de pontos (corda, alça, perna de bicho); afina até raio_fim."""
    rf = raio if raio_fim is None else raio_fim
    n = len(pontos)
    raios = [raio + (rf - raio) * i / max(1, n - 1) for i in range(n)]
    return F.tubo(nome, pontos, raios, mat, lados=lados)


def curva(a, b, c, n=6):
    """Pontos de uma curva suave (Bézier quadrática) de a até c, puxada por b."""
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(tuple((1 - t) ** 2 * a[k] + 2 * (1 - t) * t * b[k] + t * t * c[k] for k in range(3)))
    return pts


def pivo(ob, ponto):
    """Põe a origem do objeto em `ponto` sem mexer na forma (o jogo gira a peça em volta dele)."""
    from mathutils import Matrix, Vector
    ob.data.transform(ob.matrix_world)
    ob.data.transform(Matrix.Translation(-Vector(ponto)))
    ob.matrix_world = Matrix.Translation(Vector(ponto))
    return ob


def G(x, y, z):
    """Ponto nas medidas do jogo (Godot: y para cima, frente = -z) → Blender (z para cima, frente = -y).
    O jogo gira o modelo 180°: x do jogo = -x do Blender, z do jogo = y do Blender."""
    return (-x, z, y)


def GR(rx, ry, rz):
    """Raios (x, y, z) do jogo → raios no Blender."""
    return (rx, rz, ry)
