# Receita: moita dourada (amarelo de outono) (art/modelos/vegetacao/arbusto_dourado.glb e _longe.glb).
# Desenho: art/desenhos/vegetacao/caminho.jpg. ~1,8 m de largura, ~1,4 m de altura.
# No jogo: material "folha_moita_dourada" vira a folhagem com vento; "galho" vira os galhinhos.
import plantas

P = plantas.Planta("arbusto_dourado", DESENHOS, semente=33)
LONGE = 0.35
folha = P.material("folha", "folha_moita_dourada", (0.70, 0.55, 0.20))
galho = P.material("galho", "galho_moita", (0.33, 0.24, 0.16))

PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(5.0, (-1.0, 5.0, -0.4))),
    ("o miolo da moita", lambda: P.bolotas(2, 0.45, 1.4, 0.3, folha)),
    ("as bolotas de folhas em volta", lambda: P.bolotas(4, 0.42, 1.1, 0.8, folha)),
    ("a saia de folhas encostando no chão", lambda: P.bolotas(5, 0.38, 0.55, 1.0, folha, achatar=0.7, detalhe=1)),
    ("folhinhas soltas na borda", lambda: P.folhas_soltas(50, 0.22, folha)),
    ("os galhinhos por baixo", lambda: P.galhinhos(3, galho)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando o miolo", lambda: P.sombrear(0.8)),
]
