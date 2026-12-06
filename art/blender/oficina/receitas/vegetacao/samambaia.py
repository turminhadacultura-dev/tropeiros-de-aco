# Receita: samambaia (art/modelos/vegetacao/samambaia.glb e _longe.glb).
# Desenho: art/desenhos/vegetacao/caminho.jpg (as samambaias da frente). ~2 m de largura, ~0,8 m de altura.
import plantas

P = plantas.Planta("samambaia", DESENHOS, semente=44)
LONGE = 0.5
folha = P.material("folha", "folha_samambaia", (0.42, 0.50, 0.22))

PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(4.0, (-1.0, 4.0, -0.3))),
    ("as folhas grandes, abertas em roda", lambda: P.leque((0, 0, 0.03), 9, 1.05, 60, 0.85, 0.15, folha, queda=0.2, segs=8)),
    ("as folhas novas do meio, mais em pé", lambda: P.leque((0, 0, 0.03), 5, 0.75, 72, 0.6, 0.13, folha, queda=0.2, segs=7)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando por dentro", lambda: P.sombrear(1.0)),
]
