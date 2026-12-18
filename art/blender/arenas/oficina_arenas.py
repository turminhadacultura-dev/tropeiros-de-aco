"""Blender 5.3, executar com -b --factory-startup -P art/blender/arenas/oficina_arenas.py.
Unidade em metros. A frente olha para -Y. Cada peça de roupa usa o repouso do rig original.
"""
import bpy, math, random
from math import sin,cos,pi,tau
from mathutils import Vector as V, Euler, Matrix
from pathlib import Path
pasta=Path(__file__).resolve().parent
saida=pasta.parents[1]/"modelos"/"arenas"
saida.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
R=random.Random(1871)
def rgb(c):
    return tuple(((x/255+.055)/1.055)**2.4 if x>10 else x/3294.6 for x in bytes.fromhex(c))
def material(nome,metal,brilho):
    m=bpy.data.materials.new(nome)
    t=m.node_tree
    b=t.nodes.get("Principled BSDF")
    b.inputs["Metallic"].default_value=metal
    b.inputs["Roughness"].default_value=.39 if metal else .86
    a=t.nodes.new('ShaderNodeVertexColor')
    a.layer_name="Tinta"
    t.links.new(a.outputs[0],b.inputs["Base Color"])
    if brilho:
        b.inputs["Emission Strength"].default_value=1.0
        b.inputs["Emission Color"].default_value=(*rgb(brilho),1)
    return m
mats=[material("Guache",0,None),material("Ferro brunido",.52,None),material("Brasa",0,"ff9a3a"),material("Luar",0,"54deed")]
madeira="783e26";mel="ca8144";esc="382327";ouro="f5b952";aco="324454";prata="9cb7bf";vermelho="b63228";preto="192133";gelo="73e8ee";linho="ffe2ac"
I=Matrix.Identity(3)
def rot(x=0,y=0,z=0):return Euler((x,y,z)).to_matrix()
def parte(nome):
    global verts,faces,cores,ids,n
    verts,faces,cores,ids,n=[],[],[],[],"A%02d_"%f+nome
def geo(vs,fs,c,m=0):
    base=len(verts)
    verts.extend(vs)
    cor=rgb(c)
    for f in fs:
        faces.append(tuple(i+base for i in f))
        ids.append(m)
        k=R.uniform(.88,1.04)
        cores.extend([tuple(min(1,x*k) for x in cor)+(1,)]*len(f))
def fim():
    mesh=bpy.data.meshes.new(n)
    mesh.from_pydata(verts,[],faces)
    mesh.update()
    assert not mesh.validate(), n
    for mat in mats:mesh.materials.append(mat)
    mesh.polygons.foreach_set("material_index",ids)
    attr=mesh.color_attributes.new(name="Tinta",type="BYTE_COLOR",domain="CORNER")
    attr.data.foreach_set("color",[k for cor in cores for k in cor])
    mesh.color_attributes.active_color=attr
    ob=bpy.data.objects.new(n,mesh)
    colecao.objects.link(ob)
    return ob
def caixa(p,s,c,m=0,r=I):
    a,b,h=(x/2 for x in s)
    vs=[V(p)+r@V((i*a,j*b,z*h)) for z in [-1,1] for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
    geo(vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c,m)
def perfil(p,aneis,c,m=0,q=10,r=I,aspecto=1,ruido=0):
    vs=[];fs=[]
    for z,rad in aneis:
        for i in range(q):
            a=tau*i/q;d=rad*R.uniform(1-ruido,1+ruido)
            vs.append(V(p)+r@V((cos(a)*d,sin(a)*d*aspecto,z)))
    for j in range(len(aneis)-1):
        for i in range(q):
            a=j*q+i;b=j*q+(i+1)%q
            fs.append((a,b,b+q,a+q))
    fs.extend([tuple(reversed(range(q))),tuple(range(len(vs)-q,len(vs)))])
    geo(vs,fs,c,m)
def haste(a,b,d,c,m=0,q=8,final=None):
    v=V(b)-V(a)
    perfil(a,[(0,d),(v.length,d if final is None else final)],c,m,q,v.to_track_quat('Z','Y').to_matrix())
def viga(a,b,s,c,m=0):
    v=V(b)-V(a)
    caixa((V(b)+V(a))/2,(s,s,v.length),c,m,v.to_track_quat('Z','Y').to_matrix())
def aro(p,d,w,c,m=0,q=24,r=None):
    if r is None:r=rot(pi/2)
    vs=[];fs=[]
    for i in range(q):
        for k in range(6):
            a=i*tau/q;b=k*tau/6
            vs.append(V(p)+r@V(((d+w*cos(b))*cos(a),(d+w*cos(b))*sin(a),w*sin(b))))
            x=i*6+k;y=i*6+(k+1)%6
            fs.append((x,(x+6)%(6*q),(y+6)%(6*q),y))
    geo(vs,fs,c,m)
def pedra(x,y,z,d,h,c,asp=.82):
    perfil((x,y,z),[(-.45*h,d*.83),(h*.24,d),(h*.79,d*.86),(h,d*.58)],c,0,8,rot(0,R.uniform(-.1,.1),R.random()),asp,.18)
def cristal(x,y,z,h,d,c,m=0,incl=0):
    perfil((x,y,z),[(-.12*h,d*.8),(.66*h,d),(.79*h,d*.88),(h,.005)],c,m,5,rot(0,incl,.3),.8,.12)
def lampiao(x,y,z,s=1):
    for k in [-1,1]:
        perfil((x,y,z+k*.24*s),[(-.06*s,.19*s),(.06*s,.15*s)],aco,1,8)
    perfil((x,y,z),[(-.2*s,.12*s),(0,.18*s),(.2*s,.12*s)],linho,2,8)
    for k in [-1,1]:haste((x+k*.145*s,y,z-.22*s),(x+k*.145*s,y,z+.22*s),.022*s,esc)
    aro((x,y,z+.36*s),.1*s,.019*s,aco,1,12)
def telhado(x,y,z,w,d,cor):
    for k in [-1,1]:
        caixa((x,y+k*d*.25,z+.36),(w,d*.5+.25,.17),cor,0,rot(-k*.32))
        for i in range(int(w*3)):
            haste((x-w*.5+i/3,y,z+.46+d*.08),(x-w*.5+i/3,y+k*(d*.5+.1),z+.46-d*.08),.055,"c7603a",0,6)
    haste((x-w*.5-.1,y,z+.5+d*.08),(x+w*.5+.1,y,z+.5+d*.08),.13,cor)
def bandeira(x,y,h,c):
    haste((x,y,-1),(x,y,h+.35),.075,esc)
    cristal(x,y,h+.32,.28,.12,ouro,1)
    haste((x-.76,y,h),(x+.76,y,h),.055,mel)
    for k in [-1,1]:
        caixa((x+k*.29,y,h-1.1),(.62,.055,2.18),c)
        caixa((x+k*.535,y-.04,h-1.1),(.045,.04,2.1),ouro)
        viga((x,y-.065,h-1.16),(x+k*.45,y-.065,h-.73),.09,linho)
        viga((x,y-.065,h-1.47),(x+k*.34,y-.065,h-1.15),.07,ouro)
    caixa((x,y-.05,h-1.94),(1.13,.04,.08),ouro)
def pinheiro(x,y,h):
    haste((x,y,-1),(x,y,h),.28,esc,0,7,.08)
    for i in range(4):
        z=h*(.24+.18*i);d=h*(.24-.038*i)
        perfil((x,y,z),[(-.3,d),(h*.28,.08)],"204151",0,9,ruido=.1)
        perfil((x,y,z),[(0,d*.96),(h*.28,.09)],"e4f6ff",0,9,ruido=.12)
def janela(x,y,z,w=1,h=1.55,cor="356579"):
    caixa((x,y,z),(w+.21,.15,h+.2),cor)
    caixa((x,y-.095,z),(w,.09,h),linho,2)
    for j in [-1,0,1]:
        caixa((x+w*.5*j,y-.18,z),(.065,.085,h+.1),cor)
        caixa((x,y-.18,z+h*.5*j),(w+.24,.1,.07),cor)
    caixa((x,y-.2,z-h*.5-.08),(w+.36,.34,.14),linho)
def engrenagem(x,y,z,d,c):
    aro((x,y,z),d,.1*d,c,1,32)
    for k in range(16):
        a=k*tau/16
        caixa((x+d*1.09*cos(a),y,z+d*1.09*sin(a)),(.22*d,.17*d,.19*d),c,1,rot(0,-a))
        if k%2==0:haste((x,y,z),(x+d*cos(a),y,z+d*sin(a)),.047*d,c,1)
    haste((x,y-.16*d,z),(x,y+.16*d,z),.22*d,c,1,12)
def rocha(f,x,y,h,d):
    if f==7:
        for j,(r,k) in enumerate([(1.12,.32),(.84,.53),(1,.71),(1.24,.93),(1.12,1)]):
            p=[0,.32,.53,.71,.93][j]
            perfil((x,y,0),[(h*p-.6,r*d),(h*k,r*d*.94)],["7f4032","b05a39","cc713c","db8a50","f4ae69"][j],0,10,ruido=.1)
    else:
        pedra(x,y,0,d,h, R.choice({3:["45483c","66664f"],4:["313354","49436d"],5:["525963","535650"],9:["445967","586779"],10:["493442","714448"]}[f]))
        if f==9:pedra(x,y,h*.91,d*.81,h*.2,"eefaff")
        if f==3:pedra(x,y,h*.92,d*.78,h*.16,"758344")
def mata(x,y,s,cor):
    for j in range(9):
        a=j*2.4
        v=V((cos(a),sin(a),0))
        o=V((x,y,0))
        geo([o,o+v*.27*s+V((0,0,.34*s)),o+v*s*R.uniform(.45,.97)+V((0,0,s*R.uniform(.4,1.1))),o+v*.3*s+V((-v.y*.18*s,v.x*.18*s,.26*s))],[(0,1,2),(0,2,3)],cor)

def painel(f,tipo):
    parte(["Marco","Ala","Borda"][tipo])
    if tipo==2:
        if f in (1,2,6,8):
            for x in range(-4,5,2):
                caixa((x,0,.1),(.19,.21,2.8),madeira)
                caixa((x,0,1.42),(.24,.25,.08),mel)
            for z in [.45,1.03]:caixa((0,0,z),(8.2,.1,.2),mel)
            for x in [-4,4]:
                if f==1:bandeira(x,.12,3.8,vermelho)
                else:lampiao(x,0,1.79)
        else:
            for k in range(7):
                x=k*1.2-3.6
                rocha(f,x,0,R.uniform(.4,1.6),R.uniform(.6,1.2))
                if f in (4,9):cristal(x,-.9,0,R.uniform(.5,1.8),.24,gelo,3,k*.08-.3)
        for k in range(12):
            mata(R.uniform(-4,4),R.uniform(-1.3,-.6),R.uniform(.4,1.2),{9:"b5e3fc",4:"998ad5",7:"ffc765",10:"a95649"}.get(f,"959447"))
    elif f==1:
        if tipo==0:
            for x in [-4,-2,0,2,4]:
                caixa((x,0,1.45),(.26,.28,5.25),madeira)
                viga((x,0,2.85),(x+.93,0,3.96),.12,mel)
            telhado(0,1,3.85,9.8,5,"853621")
            caixa((0,0,3.91),(9.65,.32,.38),esc)
            for x in [-3,3]:
                lampiao(x,-.12,3.32,1.5)
                for i in range(5):
                    caixa((x+(i%3)*.82-.8,.45,.44+.86*(i//3)),(.8,1.5,.81),R.choice(["e5b451","b68536"]))
            for k in range(24):
                x=k*.47-5.4
                caixa((x,2,.7),(.45,.1,3.75),R.choice([mel,madeira,"93482d"]))
        else:
            for x in [-3,3]:bandeira(x,0,5,vermelho)
            for y in [-.65,.65]:
                for x in [-1.45,1.45]:engrenagem(x,y,.7,.66,madeira)
            caixa((0,0,1),(4,1.6,.28),mel)
            for x in [-1.7,-.9,0,.9,1.7]:
                for k in range(9):
                    a=k*pi/9;b=(k+1)*pi/9
                    haste((x,cos(a),1.35+1.4*sin(a)),(x,cos(b),1.35+1.4*sin(b)),.045,esc)
            for k in range(9):
                a=(k+.5)*pi/9
                caixa((0,.96*cos(a),1.35+1.37*sin(a)),(3.39,.5,.065),linho,0,rot(a+pi/2))
    elif f==2:
        if tipo==0:
            for x in [-1.55,1.55]:
                for y in [-1,1]:viga((x*1.4,y*1.6,-1.4),(x,y,5.4),.32,esc)
            for k in [-1,1]:viga((k*2,-1.5,.2),(-k*1.55,-1,4.9),.19,mel)
            caixa((0,0,5.1),(5.8,5.6,.26),madeira)
            perfil((0,0,0),[(5.2,2.15),(8.1,2.15)],"8b4536",0,22)
            for z in [5.34,6.45,7.87]:perfil((0,0,z),[(0,2.21),(.17,2.21)],aco,1,22)
            perfil((0,0,8),[(0,2.68),(1.45,.12)],"35485a",1,22)
            for x in [-2.4,2.4]:
                haste((x,0,-1),(x,0,6.22),.21,aco,1)
                haste((x,0,6.22),(0,0,6.22),.21,aco,1)
                lampiao(x,-2.2,5.65,1.6)
        else:
            caixa((0,1,1.6),(8,4,6),"9f5339")
            for x in range(-3,4,2):janela(x,-1.03,2.75,1.08,1.7,esc)
            for x in [-4,0,4]:caixa((x,-1.12,1.9),(.27,.44,6),"814332")
            telhado(0,1,4.63,9,5,aco)
            for x in [-2,2]:
                perfil((x,2,0),[(3,.78),(10+x,.5)],"8c4231",0,12)
                for z in [9+x,10+x]:perfil((x,2,z),[(-.23,.59),(0,.59)],preto,1)
    elif f in (3,4,7,9,10):
        for i in range(5):
            x=i*2-4
            h=R.uniform(4,9) if tipo==0 else R.uniform(2.5,5)
            rocha(f,x,2,h,1.8)
        if f==3:
            for x in [-2.6,2.6]:
                for j in range(5):
                    caixa((x,0,j*1.08-.25),(1.65-j*.1,1.38,1.06),"79765d",0,rot(0,0,R.uniform(-.07,.07)))
                for z in [.8,3.75]:
                    caixa((x,-.71,z),(.68,.07,.68),preto,0,rot(0,pi/4))
                    caixa((x,-.78,z),(.35,.07,.35),gelo,3,rot(0,pi/4))
                for i in range(8):haste((x+R.uniform(-1,1),-.84,5.36),(x+R.uniform(-1,1),-.98,R.uniform(2.4,4.9)),.046,"546a32")
            caixa((0,0,4.94),(7.8,1.7,.88),"929279")
            caixa((0,0,5.5),(8.4,1.95,.3),"798744")
            for k in range(-5,6):caixa((k*.6,-.88,4.98),(.22,.11,.22),gelo,3,rot(0,pi/4))
        if f==4:
            for i in range(14):
                x=R.uniform(-4.7,4.7)
                cristal(x,R.uniform(-1,1),0,R.uniform(1.6,7.8),R.uniform(.35,.92),R.choice(["6d6bb3","89bdec","a485cf","4e6393"]),0,x*.12)
            for i in range(8):cristal(R.uniform(-4.4,4.4),-1.1,0,R.uniform(.55,2.5),.19,gelo,3,R.uniform(-.42,.42))
        if f==7:
            for x in [-2.7,2.7]:
                rocha(f,x,-.5,7 if tipo==0 else 4,1.42)
                for j in range(6):mata(x+R.uniform(-1.4,1.4),-1.2,R.uniform(.65,1.6),"d69948")
            if tipo==0:
                caixa((0,0,6.2),(6.5,2.3,1.18),"ba623f",0,rot(.03,.08))
                aro((0,-1.32,4.95),1.03,.09,ouro,1)
                for j in range(12):
                    a=tau*j/12
                    viga((cos(a)*1.2,-1.3,4.95+sin(a)*1.2),(cos(a)*1.54,-1.3,4.95+sin(a)*1.54),.09,ouro,1)
        if f==9:
            for x in [-4,-2.2,1.7,3.4]:pinheiro(x,0,R.uniform(5.8,11.8))
            for i in range(8):
                x=R.uniform(-4.5,4.5)
                pedra(x,-1,0,1.36,.78,"d8efff")
                cristal(x,-1.5,0,R.uniform(.7,3.5),.33,"84c9f3",0,x*.13)
        if f==10:
            for x in [-2.8,2.8]:
                perfil((x,0,0),[(-1,1.05),(1,.91),(1.3,.58),(6,.58),(6.42,.83)],aco,1,8)
                for z in [1.3,4.8,6.31]:
                    aro((x,0,z),.73,.13,ouro,1,12,I)
                cristal(x,0,6.32,2,.55,gelo,3)
                bandeira(x,-1.22,4.9,"652649")
            if tipo==0:
                aro((0,-.2,5),2.44,.18,ouro,1)
                aro((0,-.22,5),2.1,.045,gelo,3)
                for j in range(24):
                    a=j*tau/24
                    caixa((2.1*cos(a),-.35,5+2.1*sin(a)),(.48 if j%3==0 else .18,.15,.11),ouro,1,rot(0,-a))
    elif f==5:
        for x in range(-4,5,2):
            haste((x,0,-2),(x,0,1.5),.21,madeira)
            for z in [1,1.19]:aro((x,0,z),.23,.05,mel,0,10,I)
        for k in range(22):caixa((-4+k*.38,1,.84),(.365,2.9,.18),R.choice([mel,madeira,"99613b"]))
        if tipo==0:
            for x in [-2,2]:
                viga((x,0,.9),(x,0,5.5),.35,esc)
                viga((x,0,3.6),(x*.32,0,5.4),.23,mel)
            caixa((0,0,5.5),(6,.55,.4),madeira)
            engrenagem(0,-.38,5.5,.72,aco)
            for x in [-.6,.6]:haste((x,-.41,5.5),(x,-.41,3.08),.04,esc)
            caixa((0,-.41,2.4),(1.88,1.27,1.58),mel)
            for x in [-.77,.77]:viga((x,-1.08,1.75),(-x,-1.08,3.07),.13,madeira)
        else:
            for j in range(7):rocha(f,j-3,2.42,R.uniform(1.4,4.8),1.46)
            for x in [-3,3]:lampiao(x,0,1.63,1.5)
    elif f in (6,8):
        cor="e7c78d" if f==6 else ["c2794b","f3d9a6"][tipo]
        tinta="37544e" if f==6 else ["245170","87392b"][tipo]
        z=4.2 if f==6 else 6.45
        caixa((0,1,z*.5-.9),(8,4,z+1.8),cor)
        telhado(0,1,z,9.12,5.35,"9d422d")
        for x in [-3.8,-1.02,1.02,3.8]:caixa((x,-1.16,z*.5),(.17,.26,z),tinta)
        for x in [-2.46,2.46]:janela(x,-1.16,1.99,1.56,1.85,tinta)
        caixa((0,-1.1,1.51),(1.84,.26,3.24),madeira)
        for x in [-.77,.77]:lampiao(x,-1.58,2.62,1.16)
        if f==8:
            for x in [-2.46,0,2.46]:janela(x,-1.1,4.97,1.57,1.9,tinta)
            caixa((0,-1.58,3.43),(8.42,1.41,.16),madeira)
            for k in range(-14,15):caixa((k*.28,-2.18,4),(.055,.06,1.09),tinta)
            caixa((0,-2.18,4.55),(8.31,.13,.12),tinta)
            if tipo==0:
                caixa((0,1,7.58),(3,3.2,3.1),cor)
                telhado(0,1,9.19,3.8,4,"763830")
                haste((0,-.64,7.78),(0,-.79,7.78),1.03,linho,0,24)
                aro((0,-.82,7.78),1.04,.09,tinta)
                viga((0,-.91,7.78),(.62,-.91,8.19),.09,esc)
                viga((0,-.91,7.78),(-.1,-.91,8.32),.09,esc)
        else:
            for x in [-4.2,4.2]:
                for k in range(6):caixa((x,-1.8,k*.52-.38),(1,.95,.49),"756656")
                bandeira(x,-1.82,5.75,"75232c")
    fim()

def traje(f):
    # Coordenadas do modelo em repouso antes da escala aplicada pelo jogo.
    if f==1:
        parte("Nuca")
        for k in [-1,1]:
            for j in range(3):
                cristal(.16*k,1.24-j*.06,1.83,.28+j*.07,.062,[vermelho,ouro,vermelho][j],0,k*(.34+j*.17))
            viga((0,1.56,1.75),(.17*k,1.41,1.91),.045,ouro,1)
        aro((0,1.575,1.75),.067,.018,ouro,1,12)
        fim()
        parte("Dorso")
        for s in [-1,1]:
            for j in range(6):
                x=.405*s
                caixa((x,-.63+j*.104,1.12),(.052,.102,.47+.12*sin(j*.6)),vermelho,0,rot(0,s*.09))
                caixa((x*1.05,-.63+j*.104,.95-.065*sin(j*.6)),(.045,.099,.043),ouro,1)
            aro((.45*s,-.37,1.16),.116,.022,ouro,1,16,rot(0,pi/2))
        fim()
    if f==2:
        parte("Locomotiva")
        for k in [-1,1]:
            for i in range(6):
                z=.46+i*.17
                caixa((k*.86,-4.38,z),(.15,.24,.12),ouro,1)
            for i in range(10):
                caixa((k*(.035+.086*i),-4.53+i*.013,.63),(.055,.25,.8),aco,1,rot(.42))
            viga((0,-4.67,.74),(k*.95,-4.41,1.2),.105,"a63828",1)
            haste((k*.91,-3.75,1.37),(k*.91,-3.75,2.41),.045,ouro,1)
            lampiao(k*.91,-3.75,2.51,.75)
            for z in [1.16,1.64]:
                haste((k*.87,-3.57,z),(k*.87,1.36,z),.064,"cd8346",1)
            for i in range(11):
                haste((k*.9,-3+i*.4,1.39),(k*.97,-3+i*.4,1.39),.045,ouro,1)
        aro((0,-4.21,1.64),.44,.08,ouro,1)
        haste((0,-4.21,1.64),(0,-4.26,1.64),.39,aco,1,18)
        haste((0,-4.27,1.64),(0,-4.31,1.64),.225,linho,2,16)
        fim()
        for k in [-1,1]:
            parte("BielaD" if k==1 else "BielaE")
            haste((k*.98,-2.84,.48),(k*.98,1.02,.48),.072,prata,1)
            for i in range(4):haste((k*.95,-2.84+i*1.28,.48),(k*1.035,-2.84+i*1.28,.48),.125,ouro,1)
            fim()
    if f==3:
        parte("Cabeca")
        for i in range(-3,4):
            x=i*.119
            cristal(x,-.01,3.08,.62-abs(i)*.095,.118,"516457",0,x*.87)
            cristal(x,.13,3.07,.42-abs(i)*.071,.046,gelo,3,x*.87)
        for s in [-1,1]:
            caixa((s*.17,.38,2.91),(.25,.09,.065),gelo,3,rot(0,-s*.29))
            viga((0,.37,2.98),(s*.4,.32,3.09),.096,"485642")
        fim()
        for k in [1,-1]:
            parte("Antebraco_D" if k>0 else "Antebraco_E")
            for i in range(3):
                aro((1.08*k,.005,1.05+i*.2),.353,.058 if i!=1 else .025,["4b584b",gelo,"687362"][i],3 if i==1 else 0,8,I)
            for i in [-1,0,1]:
                cristal(1.38*k,i*.18,1.42,.49,.142,"708055",0,.7*k)
            fim()
    if f in (4,6,8,10):
        parte("cabeca" if f==8 else "Cabeca")
        z={4:.94,6:1.,8:.974,10:1.24}[f]
        d={4:.207,6:.206,8:.19,10:.286}[f]
        if f==4:
            for i in range(9):
                a=pi*i/8
                caixa((cos(a)*.43,-.18,.79+sin(a)*.43),(.046,.055,.14),gelo if i%2 else "86b8ec",3 if i%2 else 1,rot(0,pi/2-a))
            aro((0,-.2,.79),.43,.012,"8d99df",1,24)
        else:
            aro((0,.014,z),d,.024,ouro,1,18,I)
            for i in range(4):
                a=.15+i*.22
                cristal(-d,.02,z,.19+i*.034,.044,["3f4050","cb782d","262838",ouro][i],1,-a)
        fim()
        parte("corpo" if f==8 else "Tronco")
        h={4:.61,6:.64,8:.583,10:.754}[f]
        for s in [-1,1]:
            if f==4:
                for k in range(3):cristal(s*(.158+k*.052),0,h-.06,.182-k*.014,.06,"79c7ec",1,s*(.52+k*.27))
            if f==6:
                for i in range(10):
                    aro((s*(.026+.017*i),.176-.004*i,h-.06+.012*i),.024,.006,ouro if i%2 else prata,1,10,rot(pi/2,0,.84*(i%2)))
            if f==8:
                for i in range(6):
                    x=.075+i*.025
                    haste((s*x,.185,h-.06+.01*i),(s*x,.19,h-.153+.01*i),.011,ouro,1)
            if f==10:
                for j in range(5):
                    cristal(s*(.19+j*.05),0,h-.07,.315-j*.027,.078,["462043","262436","56315b",preto,ouro][j],1,s*(.38+j*.245))
                viga((0,.237,h-.137),(s*.27,.14,h+.033),.035,ouro,1)
        if f==10:cristal(0,.255,h-.19,.17,.071,gelo,3)
        fim()
        if f==6:
            parte("Antebraco_D")
            for i in range(16):
                aro((.275+.18*sin(i*.23),.136+i*.034,.184-.154*sin(i*.22)),.031,.008,prata,1,10,rot(0,.88*(i%2),.13))
            lampiao(.235,.192,.078,.33)
            fim()
    if f==5:
        parte("Conves")
        for s in [-1,1]:
            for i in range(10):
                y=-3.32+i*.72
                haste((s*1.61,y,.7),(s*1.61,y,1.23),.043,aco,1)
            for z in [.96,1.23]:haste((s*1.61,-3.32,z),(s*1.61,3.16,z),.036,mel,1)
            for y in [-2.75,0,2.68]:
                aro((s*1.73,y,.84),.32,.09,vermelho,0,16,rot(0,pi/2))
                for k in [-1,1]:caixa((s*1.74,y,.84+k*.32),(.175,.136,.18),linho)
            lampiao(s*1.56,3.07,1.54)
            for i in range(5):caixa((s*1.36,-1.16+.55*i,1.89),(.08,.36,.39),linho,2)
        for z in [2.87,3.22,3.5]:aro((.48,-.82,z),.343,.049,ouro,1,16,I)
        fim()
    if f==7:
        for s in [-1,1]:
            parte("Asa_D2" if s==1 else "Asa_E2")
            for i in range(7):
                a=s*(.36+.18*i)
                x=s*(1.14+i*.13)
                perfil((x,-.18,.68),[(0,.095),(.45,.112),(1.14-.038*i,.005)],["365069","c78a44","1c3246"][i%3],1,5,rot(pi/2,0,a),.36)
                haste((x,-.16,.73),(x,-.16,.78),.047,ouro,1)
            fim()
        parte("Cabeca")
        for s in [-1,1]:
            viga((0,.85,.92),(s*.275,.6,.99),.052,ouro,1)
            caixa((s*.17,.736,.86),(.103,.08,.04),"ff6031",2,rot(0,-s*.33))
        fim()
    if f==9:
        parte("Pescoco")
        for i in range(-4,5):
            cristal(i*.07,.38,1.13,.62-abs(i)*.07,.092,"84d1ed" if i%3 else gelo,3 if i%3==0 else 1,i*.31)
        fim()
        parte("Corpo")
        for i in range(7):
            cristal(0,.17-i*.136,1.125,.34-i*.031,.093,"94bcd8",1)
        fim()
        parte("Cabeca")
        for s in [-1,1]:
            for j in range(3):cristal(s*.247,.86-j*.088,1.2,.31,.073,"c0edff",1,s*(1.75+j*.21))
            caixa((s*.16,1.183,1.34),(.126,.061,.036),gelo,3,rot(0,-s*.21))
        fim()
    if f==10:
        parte("Relogio")
        for i in range(36):
            a=tau*i/36
            caixa((2.47*cos(a),-.72,3.74+2.47*sin(a)),(.42 if i%3==0 else .16,.07,.068),ouro if i%3 else gelo,1 if i%3 else 3,rot(0,-a))
        aro((0,-.72,3.74),2.31,.045,ouro,1,48)
        fim()

for f in range(1,11):
    colecao=bpy.data.collections.new("Arena_%02d"%f)
    bpy.context.scene.collection.children.link(colecao)
    for k in range(3):painel(f,k)
    traje(f)
    bpy.ops.object.select_all(action="DESELECT")
    for obj in colecao.objects:obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(saida/("arena_%02d.glb"%f)),use_selection=True,export_format="GLB",export_animations=False,export_vertex_color="ACTIVE",export_all_vertex_colors=False,export_yup=True)
    print("ARENA",f,sum(len(o.data.polygons) for o in colecao.objects))
    for j,o in enumerate(colecao.objects):
        o.location=((j%3-1)*13,(f-1)*24+(j//3)*7,0)
bpy.ops.wm.save_as_mainfile(filepath=str(pasta/"Dez_Arenas.blend"),compress=True)
