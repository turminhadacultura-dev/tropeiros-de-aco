# Plantas do capão (desenho art/desenhos/vegetacao/caminho.jpg): moitas, samambaia,
# jerivá e árvore de copa redonda. Usado pelas receitas de vegetacao/.
# No jogo, os materiais são trocados pelos do jogo (com vento) pelo nome: "folha", "copa",
# "palha", "galho"... (ver Vegetation.build).

import glob
import math
import os
import random

from mathutils import Vector

import ferramentas as F

OURO = math.pi * (3 - math.sqrt(5))   # ângulo de ouro: espalha as bolotas sem repetir


class Planta:
    def __init__(self, nome, desenhos, semente=1):
        self.nome = nome
        self.desenhos = desenhos
        self.rnd = random.Random(semente)
        self.partes = []
        self.bolas = []
        self.m = {}

    def desenho(self, altura, pos):
        imgs = sorted(glob.glob(os.path.join(self.desenhos, "caminho*.*")))
        if imgs:
            ref = F.referencia(imgs[0], "frente", altura=altura)
            ref.location = pos

    def material(self, chave, nome, cor):
        self.m[chave] = F.material(nome, cor, rugosidade=0.9)
        return self.m[chave]

    # ------------------------------------------------------------ moitas e copas

    def bolotas(self, n, raio, altura, largura, mat, centro=(0, 0, 0), achatar=0.85, chao=0.0, detalhe=2):
        """Bolotas folhudas em cúpula (moita, ou copa se `centro` estiver no alto)."""
        c0 = Vector(centro)
        for k in range(n):
            a = k * OURO + self.rnd.uniform(-0.3, 0.3)
            d = 0.0 if k == 0 else largura * math.sqrt((k + 0.5) / n) * self.rnd.uniform(0.75, 1.05)
            r = raio * self.rnd.uniform(0.75, 1.15) * (1.0 - 0.25 * d / max(largura, 0.01))
            topo = altura * math.sqrt(max(0.0, 1.0 - (d / (largura + raio)) ** 2))
            z = max(topo - r * 0.9, chao + r * 0.55)
            c = c0 + Vector((math.cos(a) * d, math.sin(a) * d, z))
            ob = F.esfera("bolota", c, r, mat, escala=(1.0, 1.0, achatar), detalhe=detalhe, suave=False)
            ob.rotation_euler.z = self.rnd.uniform(0, math.tau)
            F.bagunca(ob, r * 0.16, semente=self.rnd.randint(0, 9999))
            self.partes.append(ob)
            self.bolas.append((c, r))

    def folhas_soltas(self, n, tam, mat):
        self.partes.append(F.folhinhas("folhinhas", self.bolas, n, tam, mat, semente=self.rnd.randint(0, 9999)))

    def galhinhos(self, n, mat, raio=0.035):
        """Galhinhos que aparecem por baixo da moita."""
        for k in range(n):
            c, r = self.bolas[k % len(self.bolas)]
            base = Vector((self.rnd.uniform(-0.1, 0.1), self.rnd.uniform(-0.1, 0.1), -0.08))
            meio = base.lerp(c, 0.5) + Vector((self.rnd.uniform(-0.12, 0.12), self.rnd.uniform(-0.12, 0.12), 0))
            self.partes.append(F.tubo("galhinho", [base, meio, c], [raio, raio * 0.7, raio * 0.4], mat, lados=3))

    # ------------------------------------------------------------ troncos

    def tronco(self, pontos, raios, mat, lados=7):
        self.partes.append(F.tubo("tronco", [Vector(p) for p in pontos], raios, mat, lados=lados))

    def galho(self, a, b, r0, r1, mat, curva=0.0):
        a, b = Vector(a), Vector(b)
        m = a.lerp(b, 0.5) + Vector((0, 0, curva))
        self.partes.append(F.tubo("galho", [a, m, b], [r0, (r0 + r1) / 2, r1], mat, lados=5))

    # ------------------------------------------------------------ frondes

    def leque(self, base, n, L, sobe, cai, largura, mat, queda=0.3, segs=8, giro0=None, abre=1.0, avanco=0.5):
        """Folhas compridas saindo de um ponto (samambaia, coroa do jerivá). `sobe` = ângulo
        inicial (graus); `cai` = quanto a ponta arqueia para baixo (fração de L)."""
        base = Vector(base)
        g0 = self.rnd.uniform(0, math.tau) if giro0 is None else giro0
        for k in range(n):
            a = g0 + math.tau * k / n + self.rnd.uniform(-0.2, 0.2)
            el = math.radians(sobe + self.rnd.uniform(-8, 8))
            LL = L * self.rnd.uniform(0.85, 1.1)
            d = Vector((math.cos(a), math.sin(a), 0))
            pts, ws = [], []
            for i in range(segs + 1):
                t = i / segs
                p = base + d * (LL * t * math.cos(el) * abre) + Vector((0, 0, LL * t * math.sin(el) - cai * LL * t * t))
                pts.append(p)
                ws.append(largura * math.sin(math.pi * min(1.0, 0.12 + t * 0.95)) * (1.0 - 0.3 * t))
            self.partes.append(F.fronde("fronde", pts, ws, mat, queda=queda, avanco=avanco))

    # ------------------------------------------------------------ fim

    def juntar(self):
        ob = F.juntar(self.nome, self.partes)
        F.uv_cilindrico(ob, 2.0)
        return ob

    def sombrear(self, raio):
        import bpy
        F.sombrear(bpy.data.objects[self.nome], (0.0, 0.0), raio)
