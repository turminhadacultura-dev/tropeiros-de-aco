# Oficina do Caminho das Tropas: monta um modelo no Blender, passo a passo, à vista.
#
#   blender art/blender/MODELO-BASE.blend --python art/blender/oficina/oficina.py -- cenario/placa_trilha
#
# Lê a receita art/blender/oficina/receitas/<grupo>/<nome>.py (lista PASSOS de (texto, função)),
# executa um passo por vez (com pausa, para dar para acompanhar), salva o .blend em
# art/blender/<grupo>/<nome>.blend e exporta para art/modelos/<grupo>/<nome>.glb.
# Opções depois do "--":  rapido (sem pausas)   sair (fecha o Blender no fim)   foto (tira fotos)

import importlib.util
import math
import os
import sys
import bpy

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import ferramentas as F  # noqa: E402

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
# Uma ou várias peças, uma depois da outra: cenario/toca_barraca cenario/fogueira ...
NOMES = [a for a in args if "/" in a] or ["cenario/placa_trilha"]
NOME = NOMES[0]
RAPIDO = "rapido" in args or bpy.app.background
SAIR = "sair" in args
FOTO = "foto" in args
PAUSA = 0.0 if RAPIDO else 1.6

RAIZ_BLENDER = os.path.dirname(AQUI)                  # art/blender
RAIZ_ART = os.path.dirname(RAIZ_BLENDER)              # art
FOTOS = os.path.join(AQUI, "fotos")

PASSOS = []
RECEITA = [None]


def _carregar(nome):
    """Lê a receita da peça e prepara a lista de passos."""
    global NOME, PASSOS
    NOME = nome
    # Ao vivo a janela fica aberta horas: relê as ferramentas a cada peça (o Claude pode ter
    # mudado alguma) e esquece os ajudantes (plantas, arvore, construcao) para serem lidos de novo.
    import importlib
    import sys as _sys
    importlib.reload(F)
    for _m in ("plantas", "arvore", "construcao", "pecas"):
        _sys.modules.pop(_m, None)
    F._mats.clear()
    F.apagar_tudo_menos_ref()
    for ob in list(bpy.context.scene.objects):
        if ob.name.startswith("REF_desenho"):
            bpy.data.objects.remove(ob, do_unlink=True)
    spec = importlib.util.spec_from_file_location("receita", os.path.join(AQUI, "receitas", nome + ".py"))
    receita = importlib.util.module_from_spec(spec)
    receita.F = F
    receita.DESENHOS = os.path.join(RAIZ_ART, "desenhos", os.path.dirname(nome))
    receita.TEXTURAS = os.path.join(AQUI, "texturas")
    spec.loader.exec_module(receita)
    PASSOS = list(receita.PASSOS)
    RECEITA[0] = receita


def _vista():
    """Área 3D da janela (para enquadrar e mostrar o texto do passo)."""
    if bpy.app.background:
        return None
    for win in bpy.context.window_manager.windows:
        for area in win.screen.areas:
            if area.type == "VIEW_3D":
                reg = next(r for r in area.regions if r.type == "WINDOW")
                return win, area, reg
    return None


def _mostrar(texto):
    print("[oficina] " + texto)
    v = _vista()
    if v:
        v[1].header_text_set("Oficina Caminho das Tropas  —  " + texto)


def _enquadrar(tudo=False):
    v = _vista()
    if not v:
        return
    win, area, reg = v
    sp = area.spaces.active
    sp.shading.type = "MATERIAL" if not RAPIDO else "SOLID"
    sp.overlay.show_extras = True
    with bpy.context.temp_override(window=win, area=area, region=reg):
        if tudo:
            for o in bpy.context.scene.objects:
                o.select_set(not o.name.startswith("REF_"))
        bpy.ops.view3d.view_selected(use_all_regions=False)
    r3 = sp.region_3d
    r3.view_rotation = _rot_tres_quartos()
    r3.view_distance = max(r3.view_distance * 1.25, 2.5)
    sp.clip_end = max(sp.clip_end, 500.0)


def _rot_tres_quartos():
    from mathutils import Euler
    return Euler((math.radians(70), 0, math.radians(-30)), "XYZ").to_quaternion()


def _foto(nome):
    if not FOTO:
        return
    os.makedirs(FOTOS, exist_ok=True)
    v = _vista()
    if v:
        win, area, reg = v
        with bpy.context.temp_override(window=win, area=area, region=reg):
            bpy.ops.screen.screenshot_area(filepath=os.path.join(FOTOS, nome + ".png"))


def _salvar_e_exportar():
    destino = os.path.join(RAIZ_BLENDER, NOME + ".blend")
    os.makedirs(os.path.dirname(destino), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=destino)
    caminho = os.path.join(RAIZ_BLENDER, "exportar_para_o_jogo.py")
    exec(compile(open(caminho, encoding="utf-8").read(), caminho, "exec"), {"__name__": "__main__"})


def _exportar_longe():
    """Se a receita pede (LONGE = fração), exporta também <nome>_longe.glb, mais simples,
    para o jogo mostrar de longe (as árvores são milhares)."""
    fracao = getattr(RECEITA[0], "LONGE", None)
    if not fracao:
        return
    ob = bpy.data.objects.get(os.path.basename(NOME))
    if ob is None:
        return
    _mostrar("fazendo a versão de longe (mais simples, para o jogo aguentar milhares)")
    mod = ob.modifiers.new("longe", "DECIMATE")
    mod.ratio = fracao
    destino = os.path.join(RAIZ_ART, "modelos", NOME + "_longe.glb")
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    opcoes = dict(filepath=destino, export_format="GLB", export_yup=True, use_selection=True, export_apply=True)
    try:
        bpy.ops.export_scene.gltf(export_vertex_color="ACTIVE", **opcoes)
    except TypeError:
        bpy.ops.export_scene.gltf(**opcoes)
    dg = bpy.context.evaluated_depsgraph_get()
    me = ob.evaluated_get(dg).to_mesh()
    me.calc_loop_triangles()
    print("Exportado: %s  (%d triângulos)" % (destino, len(me.loop_triangles)))
    ob.evaluated_get(dg).to_mesh_clear()
    ob.modifiers.remove(mod)


_i = [0]
_fila = [0]
_ocupada = [True]
AO_VIVO = "aovivo" in args
FILA = os.path.join(AQUI, "fila")   # ao vivo: o Claude deixa aqui um .txt com as peças a montar


def _procurar_pedido():
    """Oficina ao vivo: olha se chegou um pedido novo (arquivo .txt com uma peça por linha)."""
    global NOMES
    os.makedirs(FILA, exist_ok=True)
    pedidos = sorted(f for f in os.listdir(FILA) if f.endswith(".txt"))
    if not pedidos:
        return False
    caminho = os.path.join(FILA, pedidos[0])
    try:
        nomes = [l.strip() for l in open(caminho, encoding="utf-8") if "/" in l]
    finally:
        os.remove(caminho)
    if not nomes:
        return False
    NOMES = nomes
    _fila[0] = 0
    _i[0] = 0
    _carregar(NOMES[0])
    _ocupada[0] = True
    return True


def _passo():
    try:
        return _passo_seguro()
    except Exception as e:  # um erro na receita não derruba a oficina ao vivo
        import traceback
        traceback.print_exc()
        _mostrar("ERRO em %s: %s  (o Claude vai corrigir)" % (NOME, e))
        _ocupada[0] = False
        return 1.0 if AO_VIVO else None


def _passo_seguro():
    if not _ocupada[0]:
        if _procurar_pedido():
            _mostrar("pedido novo: " + ", ".join(NOMES))
            return 1.5
        return 1.0
    i = _i[0]
    if i < len(PASSOS):
        texto, fn = PASSOS[i]
        _mostrar("%s  —  passo %d de %d: %s" % (os.path.basename(NOME), i + 1, len(PASSOS), texto))
        fn()
        _enquadrar(tudo=(i == len(PASSOS) - 1))
        _i[0] += 1
        return PAUSA
    _enquadrar(tudo=True)
    _foto("pronto")
    _mostrar("salvando e exportando para o jogo...")
    _salvar_e_exportar()
    _exportar_longe()
    _mostrar("pronto! %s exportado para art/modelos/%s.glb" % (NOME, NOME))
    _foto("final_" + os.path.basename(NOME))
    print("[oficina] PECA_PRONTA " + NOME)
    _fila[0] += 1
    if _fila[0] < len(NOMES):
        # Próxima peça: limpa a cena (ficam só as referências de tamanho).
        _carregar(NOMES[_fila[0]])
        _i[0] = 0
        _mostrar("próxima peça: " + NOME)
        return 0.0 if RAPIDO else 3.0
    if AO_VIVO:
        _ocupada[0] = False
        print("[oficina] ESPERANDO")
        _mostrar("pronto: %s  —  esperando a próxima peça do Claude..." % os.path.basename(NOME))
        return 1.0
    if SAIR:
        bpy.ops.wm.quit_blender()
    return None


if AO_VIVO and not [a for a in args if "/" in a]:
    _ocupada[0] = False
    F.apagar_tudo_menos_ref()
    _mostrar("oficina ao vivo: esperando a primeira peça do Claude...")
    bpy.app.timers.register(_passo, first_interval=1.0, persistent=True)
else:
    _carregar(NOME)
    if bpy.app.background:
        while _passo() is not None:
            pass
    else:
        _mostrar("abrindo a receita " + NOME)
        bpy.app.timers.register(_passo, first_interval=2.0, persistent=True)
