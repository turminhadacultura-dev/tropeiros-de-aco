# Ajudantes de construção para as receitas do rancho (casa, galpão):
# telhado de sapé de duas águas, cumeeira amarrada e remendos de pau a pique.
# Tudo em metros; frente = -Y; chão = z 0. A cumeeira corre no eixo X.

import math
import random

import ferramentas as F


def altura_no(y, z_cumeeira, angulo):
    """Altura da face de cima do telhado a uma distância |y| da cumeeira."""
    return z_cumeeira - math.tan(math.radians(angulo)) * abs(y)


def ponta_de_palha(nome, base_x, y, z, lado, angulo, largura, comprimento, mat, torto=0.0):
    """Cunha de palha pendurada na beira de uma fileira de sapé (4 triângulos)."""
    import bmesh
    from mathutils import Vector
    a = math.radians(angulo)
    desce = (lado * math.cos(a), -math.sin(a))          # direção morro abaixo do telhado
    pts = [
        (base_x - largura, y, z + 0.03),
        (base_x + largura, y, z + 0.03),
        (base_x, y - lado * 0.06, z - 0.13),                                  # por baixo (dá volume)
        (base_x + torto, y + desce[0] * comprimento, z + desce[1] * comprimento - 0.06),  # a ponta
    ]
    bm = bmesh.new()
    vs = [bm.verts.new(Vector(p)) for p in pts]
    for f in ((0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)):
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return F._novo(nome, bm, mat)


def franja(nome, partes, lado, meia_x, y_beira, z_beira, angulo, mats, passo, comprimento, semente):
    """Fileira de pontas de palha ao longo de uma beira (x de -meia_x a +meia_x)."""
    rnd = random.Random(semente)
    n = max(2, int(meia_x * 2 / passo))
    for i in range(n + 1):
        x = -meia_x + meia_x * 2 * i / n + rnd.uniform(-passo * 0.3, passo * 0.3)
        partes.append(ponta_de_palha("%s_%d" % (nome, i), x, y_beira, z_beira, lado, angulo,
                                     passo * rnd.uniform(0.55, 0.8), comprimento * rnd.uniform(0.7, 1.25),
                                     mats[rnd.randrange(len(mats))], torto=rnd.uniform(-0.05, 0.05)))


def agua(nome, partes, lado, meia_x, y_beiral, z_cumeeira, angulo, grossura, mats, semente=0):
    """Uma água do telhado de sapé (lado = -1 frente, +1 fundo), em fileiras sobrepostas,
    da maior (vai até o beiral) à menor (perto da cumeeira). A beira de cada fileira tem
    pontas de palha penduradas: é o que dá cara de sapé amarrado."""
    a = math.radians(angulo)
    comprimento = y_beiral / math.cos(a)
    # rotação em X: a ponta +Y sobe com ângulo positivo; a água da frente sobe para o +Y
    giro_x = angulo if lado < 0 else -angulo
    fileiras = (1.0, 0.72, 0.45)
    for k, fracao in enumerate(fileiras):
        c = comprimento * fracao
        meio = c / 2
        sobe = 0.08 * k                     # cada fileira um pouco acima da de baixo
        y = lado * meio * math.cos(a)
        z = z_cumeeira - meio * math.sin(a) - grossura / 2 + sobe
        ob = F.caixa("%s_fileira%d" % (nome, k), (0, y, z), (meia_x * 2 + 0.04 * k, c, grossura), mats[k % len(mats)],
                     giro=(giro_x, 0, 0), chanfro=0.03)
        partes.append(ob)
        # Beira desta fileira (y e z da face de cima, na ponta de baixo).
        yb = lado * c * math.cos(a)
        zb = z_cumeeira - c * math.sin(a) + sobe
        franja("%s_palha%d" % (nome, k), partes, lado, meia_x + 0.02 * k, yb, zb, angulo, mats,
               passo=0.14 if k == 0 else 0.17, comprimento=0.32 if k == 0 else 0.24, semente=semente * 10 + k)
        if k == 0:   # beiral com duas camadas desencontradas: a palha fica cheia
            franja("%s_palha_b" % nome, partes, lado, meia_x - 0.07, yb - lado * 0.05, zb + 0.03, angulo, mats,
                   passo=0.14, comprimento=0.26, semente=semente * 10 + 9)


def telhado(nome, partes, meia_x, y_beiral, z_cumeeira, angulo, mats, cumeeira_mat, amarra_mat,
            grossura=0.26, semente=0):
    """Telhado inteiro: as duas águas, a cumeeira de sapé enrolado e as amarras."""
    agua(nome + "_frente", partes, -1, meia_x, y_beiral, z_cumeeira, angulo, grossura, mats, semente)
    agua(nome + "_fundo", partes, +1, meia_x, y_beiral, z_cumeeira, angulo, grossura, mats, semente + 50)
    zc = z_cumeeira + 0.02
    rolo = F.tora(nome + "_cumeeira", (-meia_x - 0.05, 0, zc), (meia_x + 0.05, 0, zc), 0.17, cumeeira_mat, lados=8)
    F.bagunca(rolo, 0.02, semente=semente + 3)
    partes.append(rolo)
    for i in range(5):
        x = -meia_x * 0.8 + i * meia_x * 0.4
        partes.append(F.tora(nome + "_amarra%d" % i, (x - 0.03, 0, zc), (x + 0.03, 0, zc), 0.19, amarra_mat, lados=8))


def pau_a_pique(nome, partes, centro, largura, altura, barro_escuro, vara, normal_y=-1, semente=0):
    """Remendo onde o barro caiu e aparece a trama de varas (na parede de frente ou de fundo).
    `centro` é o ponto na face da parede; a trama fica um pouco para fora dela."""
    rnd = random.Random(semente)
    cx, cy, cz = centro
    off = normal_y * 0.012
    fundo = F.caixa(nome + "_buraco", (cx, cy + off, cz), (largura, 0.012, altura), barro_escuro)
    F.bagunca(fundo, 0.03, semente=semente)
    partes.append(fundo)
    for k in range(3):   # varas deitadas
        z = cz - altura * 0.32 + k * altura * 0.32 + rnd.uniform(-0.02, 0.02)
        partes.append(F.tora(nome + "_ripa%d" % k, (cx - largura * 0.55, cy + off * 2.5, z),
                             (cx + largura * 0.55, cy + off * 2.5, z + rnd.uniform(-0.03, 0.03)), 0.022, vara, lados=5))
    for k in range(2):   # varas em pé
        x = cx - largura * 0.25 + k * largura * 0.5
        partes.append(F.tora(nome + "_pe%d" % k, (x, cy + off * 1.8, cz - altura * 0.5),
                             (x + rnd.uniform(-0.03, 0.03), cy + off * 1.8, cz + altura * 0.5), 0.028, vara, lados=5))


def esteio(nome, partes, x, y, altura, raio, mat, semente=0, forquilha=False):
    """Esteio de madeira roliça fincado no chão (com forquilha no topo, se pedir)."""
    p = F.tora(nome, (x, y, -0.15), (x, y, altura), raio, mat, lados=7, raio_b=raio * 0.88)
    F.bagunca(p, 0.012, semente=semente)
    partes.append(p)
    if forquilha:
        for s in (-1, 1):
            partes.append(F.tora(nome + "_garfo%d" % (s + 1), (x, y, altura - 0.05),
                                 (x + s * 0.14, y, altura + 0.22), raio * 0.6, mat, lados=6))
