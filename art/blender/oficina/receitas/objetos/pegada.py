# Receita: pegadas de bota numa poça de lama (art/modelos/objetos/pegada.glb). ~1,5 m (desenho elementos.png).
import pecas as P

barro = F.material("barro_pegada", (0.10, 0.05, 0.03), rugosidade=0.6)
borda = F.material("barro_borda", (0.28, 0.18, 0.10), rugosidade=1.0)
lama = F.material("lama", (0.30, 0.20, 0.12), rugosidade=0.7)
capim = F.material("capim", (0.50, 0.55, 0.22), rugosidade=1.0)
partes = []


def poca():
    p = P.elip("poca", (0, 0, 0.0), (0.75, 0.6, 0.02), lama, detalhe=2)
    F.bagunca(p, 0.02, semente=3)
    partes.append(p)
    for k, (x, y) in enumerate(((0.6, 0.35), (-0.55, -0.4), (0.3, -0.5))):
        partes.append(F.tufo("capim%d" % k, (x, y, 0), 0.1, 0.16, capim, pontas=6, semente=k))


def marcas():
    import math
    for k, (x, y, giro, e) in enumerate(((-0.18, -0.25, 12, 1.0), (0.17, 0.18, -8, 1.0), (-0.12, 0.55, 5, 0.9))):
        g = math.radians(giro)
        def rot(dx, dy):
            return (x + dx * math.cos(g) - dy * math.sin(g), y + dx * math.sin(g) + dy * math.cos(g))
        sx, sy = rot(0, -0.11 * e)
        partes.append(P.elip("sola%d" % k, (sx, sy, 0.024), (0.075 * e, 0.12 * e, 0.01), barro, giro=(0, 0, giro)))
        hx, hy = rot(0, 0.12 * e)
        partes.append(P.elip("salto%d" % k, (hx, hy, 0.024), (0.06 * e, 0.06 * e, 0.01), barro, giro=(0, 0, giro)))
        for t in range(3):
            tx, ty = rot(0, (-0.2 + t * 0.06) * e)
            partes.append(F.caixa("trava%d%d" % (k, t), (tx, ty, 0.034), (0.1 * e, 0.014, 0.006), borda, giro=(0, 0, giro)))


PASSOS = [
    ("procurando um desenho da pegada", lambda: P.desenho(DESENHOS, "pegada", 0.8)),
    ("poça de lama", poca),
    ("três pegadas de bota", marcas),
    ("juntando", lambda: F.juntar("pegada", partes)),
]
