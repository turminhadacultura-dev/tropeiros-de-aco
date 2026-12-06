# Receita: moita baixa e espalhada, de bolotas facetadas (art/modelos/vegetacao/arbusto_baixo.glb e _longe.glb).
# Referências "Designer (2).png" e "(5).png": as moitas largas do chão da mata. ~3 m de largura, 0,9 m de altura.
import plantas

P = plantas.Planta("arbusto_baixo", DESENHOS, semente=23)
LONGE = 0.35
folha = P.material("folha", "folha_moita_baixa", (0.27, 0.38, 0.15))
galho = P.material("galho", "galho_moita", (0.33, 0.24, 0.16))

PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(5.0, (-1.0, 5.0, -0.4))),
    ("bolotas largas e baixas", lambda: P.bolotas(7, 0.55, 0.85, 1.4, folha, achatar=0.6, detalhe=1)),
    ("a borda encostando no chão", lambda: P.bolotas(6, 0.38, 0.4, 1.7, folha, achatar=0.55, detalhe=1)),
    ("folhinhas soltas", lambda: P.folhas_soltas(40, 0.22, folha)),
    ("galhinhos", lambda: P.galhinhos(3, galho)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando", lambda: P.sombrear(1.2)),
]
