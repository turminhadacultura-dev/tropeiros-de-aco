# Ferramentas de modelagem usadas pelas receitas da oficina (Caminho das Tropas).
# Tudo em metros; a frente da peça é o -Y (vista Frontal, tecla 1); o chão é z = 0.

import math
import os
import bmesh
import bpy
from mathutils import Vector, Matrix

_mats = {}


def lin(c):
    """Cor como se vê na tela (sRGB, 0–1) -> valor linear que o Blender guarda."""
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c[:3])


def material(nome, cor, rugosidade=0.85, metal=0.0, textura=None, brilho=0.0):
    """Material simples (cor RGB 0–1, como se vê num seletor de cores) ou com textura."""
    cor = lin(cor)
    chave = nome
    if chave in _mats and _mats[chave].name in bpy.data.materials:
        return _mats[chave]
    m = bpy.data.materials.get(nome) or bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:  # em algumas versões o material novo vem sem nós
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        out.location = (300, 0)
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Base Color"].default_value = (cor[0], cor[1], cor[2], 1.0)
    bsdf.inputs["Roughness"].default_value = rugosidade
    bsdf.inputs["Metallic"].default_value = metal
    if brilho > 0:  # emite luz própria (vidro do lampião, brasa)
        bsdf.inputs["Emission Color"].default_value = (cor[0], cor[1], cor[2], 1.0)
        bsdf.inputs["Emission Strength"].default_value = brilho
    if textura and os.path.exists(textura):
        tex = m.node_tree.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(textura, check_existing=True)
        m.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    m.diffuse_color = (cor[0], cor[1], cor[2], 1.0)   # cor na vista sólida
    _mats[chave] = m
    return m


def _novo(nome, bm, mat, suave=False):
    me = bpy.data.meshes.new(nome)
    bm.to_mesh(me)
    bm.free()
    if suave:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    if mat:
        ob.data.materials.append(mat)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    return ob


def caixa(nome, centro, tamanho, mat=None, giro=(0, 0, 0), chanfro=0.0):
    """Caixa com `tamanho` (largura x, fundo y, altura z) centrada em `centro`."""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(tamanho), verts=bm.verts)
    if chanfro > 0:
        bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=chanfro, segments=1, affect="EDGES")
    ob = _novo(nome, bm, mat)
    ob.location = centro
    ob.rotation_euler = [math.radians(a) for a in giro]
    return ob


def cilindro(nome, base, raio, altura, mat=None, lados=8, raio_topo=None, giro=(0, 0, 0), suave=False):
    """Cilindro (ou cone, com raio_topo) em pé, com a base em `base`."""
    bm = bmesh.new()
    rt = raio if raio_topo is None else raio_topo
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=raio, radius2=rt, depth=altura)
    bmesh.ops.translate(bm, vec=Vector((0, 0, altura / 2)), verts=bm.verts)
    ob = _novo(nome, bm, mat, suave)
    ob.location = base
    ob.rotation_euler = [math.radians(a) for a in giro]
    return ob


def esfera(nome, centro, raio, mat=None, escala=(1, 1, 1), detalhe=2, suave=True):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=detalhe, radius=raio)
    bmesh.ops.scale(bm, vec=Vector(escala), verts=bm.verts)
    ob = _novo(nome, bm, mat, suave)
    ob.location = centro
    return ob


def bagunca(ob, quanto=0.01, semente=1):
    """Desalinha um pouco os vértices (madeira torta, pedra irregular)."""
    import random
    rnd = random.Random(semente)
    for v in ob.data.vertices:
        v.co += Vector((rnd.uniform(-quanto, quanto), rnd.uniform(-quanto, quanto), rnd.uniform(-quanto, quanto)))
    ob.data.update()


def juntar(nome, objetos):
    """Junta vários objetos num só (menos objetos = jogo mais leve)."""
    for o in bpy.context.selected_objects:
        o.select_set(False)
    for o in objetos:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objetos[0]
    bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = nome
    return ob


def apagar_tudo_menos_ref():
    for ob in list(bpy.context.scene.objects):
        if not ob.name.startswith("REF_"):
            bpy.data.objects.remove(ob, do_unlink=True)


def referencia(caminho, lado="frente", altura=2.0, x=0.0):
    """Põe o desenho do usuário como imagem de referência atrás da peça (REF_, não vai para o jogo)."""
    if not caminho or not os.path.exists(caminho):
        return None
    img = bpy.data.images.load(caminho, check_existing=True)
    ob = bpy.data.objects.new("REF_desenho_" + lado, None)
    ob.empty_display_type = "IMAGE"
    ob.data = img
    ob.empty_display_size = altura
    ob.empty_image_offset = (-0.5, 0.0)
    ob.color[3] = 0.55
    ob.use_empty_image_alpha = True
    if lado == "frente":
        ob.rotation_euler = (math.radians(90), 0, 0)
        ob.location = (x, 1.5, 0)
    else:  # lado
        ob.rotation_euler = (math.radians(90), 0, math.radians(90))
        ob.location = (-1.5, 0, 0)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def malha(nome, verts, faces, mat=None, mats=None, mat_faces=None):
    """Malha livre: lista de vértices (x, y, z) e faces (índices).
    Com `mats` (lista) e `mat_faces` (índice do material de cada face), usa vários materiais."""
    me = bpy.data.meshes.new(nome)
    me.from_pydata([Vector(v) for v in verts], [], faces)
    me.update()
    ob = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(ob)
    if mats:
        for m in mats:
            ob.data.materials.append(m)
        if mat_faces:
            for f, k in zip(me.polygons, mat_faces):
                f.material_index = k
    elif mat:
        ob.data.materials.append(mat)
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    return ob


def tora(nome, a, b, raio, casca, miolo=None, lados=7, raio_b=None):
    """Tora de madeira de `a` até `b`: casca dos lados e `miolo` (madeira cortada) nas pontas."""
    a = Vector(a)
    b = Vector(b)
    eixo = b - a
    rb = raio if raio_b is None else raio_b
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=lados, radius1=raio, radius2=rb, depth=eixo.length)
    ob = _novo(nome, bm, casca)
    if miolo:
        ob.data.materials.append(miolo)
        for f in ob.data.polygons:
            if abs(f.normal.z) > 0.9:
                f.material_index = 1
    ob.location = (a + b) / 2
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(eixo.normalized())
    return ob


def quadro(nome, centro, largura, altura, imagem, giro=(0, 0, 0)):
    """Plaquinha com uma imagem (rótulo, desenho). Em pé, virada para a frente (-Y)."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf is None:
        nt.nodes.clear()
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    bsdf.inputs["Roughness"].default_value = 0.95
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(imagem, check_existing=True)
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    w, h = largura / 2, altura / 2
    ob = malha(nome, [(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [(0, 1, 2, 3)], m)
    uv = ob.data.uv_layers.new(name="UVMap")
    for li, co in zip(range(4), [(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[li].uv = co
    ob.location = centro
    ob.rotation_euler = [math.radians(x) for x in giro]
    return ob


def girar_para(ob, angulo_z):
    """Gira o objeto em volta do eixo vertical (graus), mantendo o resto."""
    ob.rotation_mode = "XYZ"
    ob.rotation_euler.z += math.radians(angulo_z)


# ---------------------------------------------------------------- árvores

def tubo(nome, pontos, raios, mat=None, lados=6, tampa=True):
    """Tubo que segue uma linha de pontos (tronco, galho), com um raio em cada ponto."""
    pts = [Vector(p) for p in pontos]
    bm = bmesh.new()
    aneis = []
    u = None
    for i, p in enumerate(pts):
        if i == 0:
            t = pts[1] - pts[0]
        elif i == len(pts) - 1:
            t = pts[-1] - pts[-2]
        else:
            t = pts[i + 1] - pts[i - 1]
        t.normalize()
        if u is None:
            ref = Vector((0, 0, 1)) if abs(t.z) < 0.9 else Vector((1, 0, 0))
            u = t.cross(ref).normalized()
        else:  # transporte paralelo: o anel não torce
            u = (u - t * u.dot(t)).normalized()
        v = t.cross(u).normalized()
        aneis.append([bm.verts.new(p + (u * math.cos(math.tau * k / lados) + v * math.sin(math.tau * k / lados)) * raios[i])
                      for k in range(lados)])
    for i in range(len(aneis) - 1):
        for k in range(lados):
            bm.faces.new((aneis[i][k], aneis[i][(k + 1) % lados], aneis[i + 1][(k + 1) % lados], aneis[i + 1][k]))
    if tampa:
        bm.faces.new(aneis[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _novo(nome, bm, mat)


def tufo(nome, centro, raio, altura, mat=None, pontas=6, semente=0, camadas=2):
    """Tufo de folhas de araucária: rosetas pontudas empilhadas, com o miolo afundado (como uma tigela)."""
    import random
    rnd = random.Random(semente)
    c = Vector(centro)
    bm = bmesh.new()
    giro0 = rnd.uniform(0, math.tau)
    for camada in range(camadas):
        f = 1.0 - 0.38 * camada
        r = raio * f
        h = altura * f
        z0 = altura * 0.35 * camada
        giro = giro0 + camada * math.pi / pontas
        fundo = bm.verts.new(c + Vector((0, 0, z0 - h * 0.45)))
        topo = bm.verts.new(c + Vector((0, 0, z0 + h * 0.12)))
        n = pontas * 2
        anel = []
        for k in range(n):
            a = giro + math.tau * k / n
            ponta = k % 2 == 0
            rr = r * (1.0 if ponta else 0.5) * rnd.uniform(0.88, 1.12)
            z = z0 + (h * 0.38 if ponta else 0.0) + rnd.uniform(-0.06, 0.06) * h
            anel.append(bm.verts.new(c + Vector((math.cos(a) * rr, math.sin(a) * rr, z))))
        for k in range(n):
            a, b = anel[k], anel[(k + 1) % n]
            bm.faces.new((fundo, b, a))
            bm.faces.new((topo, a, b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return _novo(nome, bm, mat)


def sombrear(ob, centro_xy=(0.0, 0.0), raio_copa=6.0):
    """Sombra nos vértices (o jogo escurece com ela): faces viradas para baixo e o miolo
    da copa ficam mais escuros, como luz que não entra."""
    me = ob.data
    attr = me.color_attributes.get("Col") or me.color_attributes.new("Col", "BYTE_COLOR", "CORNER")
    me.color_attributes.active_color = attr
    try:
        me.color_attributes.render_color_index = me.color_attributes.active_color_index
    except AttributeError:
        pass
    cx, cy = centro_xy
    for poly in me.polygons:
        luz = 0.62 + 0.38 * (poly.normal.z * 0.5 + 0.5)
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            d = math.hypot(co.x - cx, co.y - cy) / max(raio_copa, 0.1)
            val = luz * (0.72 + 0.28 * min(d, 1.0))
            attr.data[li].color = (val, val, val, 1.0)


def uv_cilindrico(ob, escala_v=4.0):
    """Coordenadas de textura em volta do eixo vertical (o jogo põe um ruído de casca/folhas)."""
    me = ob.data
    uv = me.uv_layers.get("UVMap") or me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (math.atan2(co.y, co.x) / math.tau + 0.5, co.z / escala_v)


def fronde(nome, pontos, larguras, mat=None, queda=0.3, avanco=0.5):
    """Folha de samambaia ou de palmeira: uma nervura (lista de pontos) com folíolos
    triangulares dos dois lados. `larguras[i]` = comprimento do folíolo no ponto i;
    `queda` = quanto o folíolo cai (fração do comprimento); `avanco` = quanto aponta para a ponta."""
    pts = [Vector(p) for p in pontos]
    verts, faces = [], []
    for i in range(len(pts) - 1):
        a, b = pts[i], pts[i + 1]
        t = (b - a).normalized()
        lado = t.cross(Vector((0, 0, 1)))
        if lado.length < 1e-4:
            lado = Vector((1, 0, 0))
        lado.normalize()
        w = larguras[i]
        for s in (-1, 1):
            ponta = a + lado * (w * s) + t * (w * avanco) - Vector((0, 0, w * queda))
            k = len(verts)
            verts += [tuple(a), tuple(b), tuple(ponta)]
            faces.append((k, k + 1, k + 2) if s > 0 else (k, k + 2, k + 1))
    return malha(nome, verts, faces, mat)


def folhinhas(nome, bolotas, n, tam, mat=None, semente=0, so_em_cima=0.2):
    """Folhinhas soltas espetadas na superfície de bolotas [(centro, raio)], para a borda
    da moita/copa não ficar lisa como uma bola."""
    import random
    rnd = random.Random(semente)
    verts, faces = [], []
    for _ in range(n):
        c, r = bolotas[rnd.randrange(len(bolotas))]
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(so_em_cima - 1, 1)))
        if d.length < 1e-3:
            continue
        d.normalize()
        u = d.cross(Vector((0, 0, 1)))
        if u.length < 1e-3:
            u = Vector((1, 0, 0))
        u.normalize()
        v = d.cross(u)
        p = Vector(c) + d * r * rnd.uniform(0.8, 0.95)
        s = tam * rnd.uniform(0.7, 1.3)
        k = len(verts)
        verts += [tuple(p - u * s * 0.35), tuple(p + u * s * 0.35 + v * s * 0.1), tuple(p + d * s * 0.45 + v * s * rnd.uniform(0.4, 0.7))]
        faces.append((k, k + 1, k + 2))
    return malha(nome, verts, faces, mat)
