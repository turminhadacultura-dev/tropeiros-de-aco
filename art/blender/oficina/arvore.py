# Gerador de araucárias da oficina (Caminho das Tropas), usado pelas receitas de vegetacao/.
# Referência: art/desenhos/vegetacao/araucaria.jpg (jovem, adulta madura, gigante centenária, seca).
#
# Materiais: "casca" e "folhas" (ou "seca"). No jogo o tronco e a copa trocam esses materiais
# pelos do jogo, com vento: só o nome importa ("folha" no nome = copa).

import glob
import math
import os
import random

from mathutils import Vector

import ferramentas as F


def _mats():
    return {
        "casca": F.material("casca", (0.50, 0.34, 0.22)),
        "folhas": F.material("folhas", (0.24, 0.37, 0.15)),
        "seca": F.material("seca_galho", (0.62, 0.58, 0.52)),
    }


class Araucaria:
    """Monta a árvore em passos (para a oficina mostrar um de cada vez)."""

    def __init__(self, nome, desenhos, semente=1, H=19.0):
        self.nome = nome
        self.desenhos = desenhos
        self.rnd = random.Random(semente)
        self.H = H
        self.partes = []
        self.lean = Vector((self.rnd.uniform(-0.5, 0.5), self.rnd.uniform(-0.5, 0.5), 0))
        self.m = None

    # ------------------------------------------------------------ peças

    def eixo(self, t):
        """Ponto do tronco na fração t da altura (um pouco torto)."""
        return Vector((self.lean.x * t * t + math.sin(t * 5.0) * 0.08, self.lean.y * t * t, t * self.H))

    def desenho(self):
        self.m = _mats()
        imgs = sorted(glob.glob(os.path.join(self.desenhos, "araucaria*.*")))
        if imgs:
            ref = F.referencia(imgs[0], "frente", altura=46.0)
            ref.location = (-4.0, 16.0, -1.0)

    def tronco(self, r0=0.42, r1=0.11, segs=10, lados=8, tocos=6, cor="casca"):
        pts, raios = [], []
        for k in range(segs + 1):
            t = k / segs
            p = self.eixo(t)
            if k == 0:
                p.z = -0.4
            pts.append(p)
            raios.append(r0 + (r1 - r0) * t ** 0.8 + 0.22 * max(0.0, 1.0 - t / 0.06))
        self.partes.append(F.tubo("tronco", pts, raios, self.m[cor], lados=lados))
        if r0 >= 0.3:   # raízes aparentes no pé (referência araucaria.png)
            for k in range(5):
                a = math.tau * k / 5 + self.rnd.uniform(-0.3, 0.3)
                d = Vector((math.cos(a), math.sin(a), 0))
                self.partes.append(F.tubo("raiz", [d * r0 * 0.5 + Vector((0, 0, r0 * 1.6)), d * r0 * 1.5 + Vector((0, 0, r0 * 0.25)),
                                                   d * r0 * 2.6 + Vector((0, 0, -0.1))], [r0 * 0.45, r0 * 0.3, r0 * 0.1], self.m[cor], lados=5))
        # Tocos de galhos que caíram (os espinhos do tronco no desenho).
        for k in range(tocos):
            t = self.rnd.uniform(0.25, 0.6)
            a = self.rnd.uniform(0, math.tau)
            p = self.eixo(t)
            d = Vector((math.cos(a), math.sin(a), 0.25))
            self.partes.append(F.tubo("toco", [p, p + d * self.rnd.uniform(0.35, 0.6)], [0.07, 0.015], self.m[cor], lados=3))

    def galhos(self, z, n, L, alvo_ponta, lados=3, r=0.14, curva=2.6, cor="casca"):
        """Um andar (verticilo) de galhos saindo do tronco na altura z, com as pontas
        subindo até `alvo_ponta` (o candelabro). Devolve as pontas para os tufos."""
        t_eixo = z / self.H
        base = self.eixo(t_eixo)
        a0 = self.rnd.uniform(0, math.tau)
        pontas = []
        for b in range(n):
            a = a0 + math.tau * b / n + self.rnd.uniform(-0.25, 0.25)
            d = Vector((math.cos(a), math.sin(a), 0))
            LL = L * self.rnd.uniform(0.85, 1.15)
            sobe = max(alvo_ponta + self.rnd.uniform(-0.5, 0.5) - z, 0.3)
            pts, raios = [], []
            for k in range(5):
                t = k / 4
                p = base + d * LL * t ** 0.9 + Vector((0, 0, -0.1 * LL * math.sin(math.pi * t) + sobe * t ** curva))
                pts.append(p)
                raios.append(r * (1.0 - 0.7 * t))
            self.partes.append(F.tubo("galho", pts, raios, self.m[cor], lados=lados))
            pontas.append((pts, LL))
        return pontas

    def pompom(self, c, r):
        """Tufo redondo da copa (referência araucaria.png): uma cúpula com 4 gomos em volta, achatada."""
        m = self.m["folhas"]
        miolo = F.esfera("pompom", c + Vector((0, 0, r * 0.12)), 1.0, m, escala=(r, r, r * 0.62), detalhe=1)
        F.bagunca(miolo, r * 0.06, semente=self.rnd.randint(0, 9999))
        self.partes.append(miolo)
        a0 = self.rnd.uniform(0, math.tau)
        for k in range(4):
            a = a0 + math.tau * k / 4
            g = F.esfera("gomo", c + Vector((math.cos(a) * r * 0.68, math.sin(a) * r * 0.68, -r * 0.12)), 1.0, m,
                         escala=(r * 0.52, r * 0.52, r * 0.38), detalhe=0)
            self.partes.append(g)

    def tufos(self, pontas, raio=1.1, altura=0.9, meio=True):
        for pts, LL in pontas:
            ponta = pts[-1]
            r = raio * (0.8 + 0.05 * LL)
            self.pompom(ponta + Vector((0, 0, altura * 0.15)), r)
            if meio and LL > 3.5:   # mais um tufo no meio do galho comprido: copa cheia
                p = (pts[2] + pts[3]) / 2
                self.pompom(p + Vector((0, 0, altura * 0.4)), r * 0.75)

    def tufo_topo(self, raio=1.4, altura=1.1):
        topo = self.eixo(1.0)
        self.pompom(topo + Vector((0, 0, 0.2)), raio)

    def saia(self, z, raio, queda=0.45, pontas=7):
        """Andar de folhas da araucária jovem: um 'guarda-chuva' pontudo em volta do tronco."""
        c = self.eixo(z / self.H)
        self.partes.append(F.tufo("saia", c, raio, -queda, self.m["folhas"], pontas=pontas, semente=self.rnd.randint(0, 9999), camadas=1))

    def juntar(self):
        ob = F.juntar(self.nome, self.partes)
        F.uv_cilindrico(ob, 4.0)
        return ob

    def sombrear(self, raio_copa):
        ob = bpy_obj(self.nome)
        F.sombrear(ob, (0.0, 0.0), raio_copa)


def bpy_obj(nome):
    import bpy
    return bpy.data.objects[nome]
