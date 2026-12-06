# Receita: arbusto alto e estreito (vassoura), quase uma arvoreta (art/modelos/vegetacao/arbusto_alto.glb e _longe.glb).
# ~2,6 m de altura, 1,4 m de largura: quebra a linha das moitas redondas.
import plantas

P = plantas.Planta("arbusto_alto", DESENHOS, semente=37)
LONGE = 0.35
folha = P.material("folha", "folha_moita_alta", (0.30, 0.38, 0.16))
galho = P.material("galho", "galho_moita", (0.33, 0.24, 0.16))

PASSOS = [
    ("procurando o seu desenho (caminho)", lambda: P.desenho(5.0, (-1.0, 5.0, -0.4))),
    ("o miolo alto", lambda: P.bolotas(3, 0.5, 2.6, 0.25, folha, achatar=1.3)),
    ("bolotas subindo", lambda: P.bolotas(6, 0.42, 2.0, 0.6, folha, achatar=1.1, chao=0.5)),
    ("a saia", lambda: P.bolotas(5, 0.5, 1.1, 0.65, folha, achatar=1.0, detalhe=1)),
    ("folhinhas soltas", lambda: P.folhas_soltas(45, 0.22, folha)),
    ("galhinhos", lambda: P.galhinhos(3, galho)),
    ("juntando tudo numa peça só", P.juntar),
    ("sombreando", lambda: P.sombrear(0.7)),
]
