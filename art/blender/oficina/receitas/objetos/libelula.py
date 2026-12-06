# Receita: libélula azul (art/modelos/objetos/libelula.glb). Envergadura ~0,6 m (grande, para achar).
# As asas são um objeto à parte chamado "Asas": o jogo as faz bater.
import pecas as P

azul = F.material("libelula_azul", (0.10, 0.45, 0.85), rugosidade=0.3, metal=0.3)
azul_esc = F.material("libelula_azul_escuro", (0.06, 0.25, 0.55), rugosidade=0.3)
olho = F.material("libelula_olho", (0.15, 0.60, 0.30), rugosidade=0.2)
asa = F.material("asa", (0.88, 0.94, 1.0), rugosidade=0.1)
partes = []
E = 1.8


def corpo():
    partes.append(P.linha("cauda", [(0, -0.02 * E, 0), (0, 0.06 * E, 0), (0, 0.14 * E, 0.004 * E), (0, 0.22 * E, 0.012 * E)], 0.013 * E, azul, lados=6, raio_fim=0.007 * E))
    for k in range(5):
        partes.append(P.anel("gomo%d" % k, (0, (0.02 + k * 0.04) * E, 0.002 * E), 0.012 * E - k * 0.001 * E, 0.003 * E, azul_esc, eixo="x", lados=8, lados_tubo=4))
    partes.append(P.elip("torax", (0, -0.05 * E, 0), (0.022 * E, 0.032 * E, 0.022 * E), azul_esc))
    for sx in (-1, 1):
        partes.append(P.elip("olho%d" % (sx + 1), (sx * 0.013 * E, -0.088 * E, 0.006 * E), (0.014 * E, 0.014 * E, 0.016 * E), olho))


def asas():
    lista = []
    for sx in (-1, 1):
        for k, fy in enumerate((-0.065, -0.03)):
            lista.append(P.elip("asa%d%d" % (sx + 1, k), (sx * 0.09 * E, fy * E, 0.012 * E), (0.085 * E, 0.02 * E, 0.002 * E), asa,
                                giro=(0, 0, sx * (6 if k == 0 else -6))))
    F.juntar("Asas", lista)


PASSOS = [
    ("procurando um desenho da libélula", lambda: P.desenho(DESENHOS, "libelula", 0.5)),
    ("corpo azul em gomos", corpo),
    ("juntando o corpo", lambda: F.juntar("libelula", partes)),
    ("quatro asas (peça à parte: Asas)", asas),
]
