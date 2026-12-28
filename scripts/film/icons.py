"""Models and renders the 3D tech stack icons with Blender."""
import bpy, math, sys, random, re, json
from math import pi, sin, cos, radians as R
from mathutils import Vector, Matrix
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SI="logos/"
C=bpy.context;ROOT=None
def lin(h):
    h=h.lstrip("#");return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/3294.6 for i in(0,2,4))+(1,)
def mat(col,rough=.28,metal=0.,coat=.8,emit=0.,trans=0.,alpha=1.):
    m=bpy.data.materials.new("m");m.use_nodes=True;b=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED");I=b.inputs
    I["Base Color"].default_value=lin(col);I["Roughness"].default_value=rough;I["Metallic"].default_value=metal
    I["Coat Weight"].default_value=coat;I["Coat Roughness"].default_value=.08
    if emit:I["Emission Color"].default_value=lin(col);I["Emission Strength"].default_value=emit
    if trans:I["Transmission Weight"].default_value=trans;I["IOR"].default_value=1.25
    I["Alpha"].default_value=alpha
    return m
def add(o,m):
    if m:o.data.materials.clear();o.data.materials.append(m)
    o.parent=ROOT;return o
def smooth(o,ang=40):
    for p in o.data.polygons:p.use_smooth=True
    return o
def box(x,y,z,sx,sy,sz,m,bev=.03,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z),rotation=rot);o=C.object;o.scale=(sx,sy,sz);bpy.ops.object.transform_apply(location=False,rotation=False)
    if bev:
        d=o.modifiers.new("b","BEVEL");d.width=min(bev,sx*.49,sy*.49,sz*.49);d.segments=4;d.harden_normals=False
    return add(smooth(o) if bev else o,m)
def cyl(p,q,r,m,bev=.02,r2=None,seg=64):
    p,q=Vector(p),Vector(q);d=q-p
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r,radius2=r if r2 is None else r2,depth=d.length,location=(p+q)/2,rotation=d.to_track_quat("Z","Y").to_euler());o=C.object
    if bev:b=o.modifiers.new("b","BEVEL");b.width=bev;b.segments=4;b.limit_method="ANGLE"
    smooth(o);b=o.modifiers.new("w","WEIGHTED_NORMAL");b.keep_sharp=False;return add(o,m)
def ball(p,r,m,s=(1,1,1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=r,location=p);o=C.object;o.scale=s;return add(smooth(o),m)
def ring(p,a,b,m,rot=(pi/2,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=a,minor_radius=b,major_segments=128,minor_segments=24,location=p,rotation=rot);return add(smooth(C.object),m)
def shape(cs,m,y=0,depth=.2,bev=.025,scale=1,ox=0,oz=0):
    """Extrudes closed 2D contours (x,z) with a rounded edge."""
    cu=bpy.data.curves.new("s","CURVE");cu.dimensions="2D";cu.fill_mode="BOTH";cu.extrude=depth/2;cu.bevel_depth=bev;cu.bevel_resolution=3;cu.offset=-bev*.75
    for c in cs:
        s=cu.splines.new("POLY");s.points.add(len(c)-1)
        for i,(x,z) in enumerate(c):s.points[i].co=((x-ox)*scale,(z-oz)*scale,0,1)
        s.use_cyclic_u=True
    o=bpy.data.objects.new("s",cu);C.collection.objects.link(o);o.rotation_euler=(pi/2,0,0);o.location=(0,y,0);return add(o,m)
def tube(pts,r,m):
    cu=bpy.data.curves.new("t","CURVE");cu.dimensions="3D";cu.bevel_depth=r;cu.bevel_resolution=8;cu.use_fill_caps=True
    s=cu.splines.new("POLY");s.points.add(len(pts)-1)
    for i,p in enumerate(pts):s.points[i].co=(*p,1)
    o=bpy.data.objects.new("t",cu);C.collection.objects.link(o);return add(o,m)
def contours(slug):
    d=re.search(r' d="([^"]+)"',open(SI+slug+".svg").read())[1];pen=RecordingPen();parse_path(d,pen);out=[];cur=[]
    for op,a in pen.value:
        if op=="moveTo":
            if len(cur)>2:out.append(cur)
            cur=[a[0]]
        elif op=="lineTo":cur.append(a[0])
        elif op in("curveTo","qCurveTo"):
            P=[cur[-1],*a];n=len(P)-1;K=10
            for i in range(1,K+1):
                t=i/K;Q=P
                while len(Q)>1:Q=[((1-t)*u[0]+t*v[0],(1-t)*u[1]+t*v[1]) for u,v in zip(Q,Q[1:])]
                cur.append(Q[0])
        elif op in("closePath","endPath"):
            if len(cur)>2:out.append(cur)
            cur=[]
    r=[]
    for c in out+([cur] if len(cur)>2 else []):
        k=[c[0]]
        for p in c[1:]:
            if math.dist(p,k[-1])>.012:k.append(p)
        if math.dist(k[0],k[-1])<.012:k.pop()
        if len(k)>2:r.append([(x,24-y) for x,y in k])
    return r
def rrect(w,h,r,n=12):
    return [(sx*(w/2-r)+r*cos(a0+i/n*pi/2),sz*(h/2-r)+r*sin(a0+i/n*pi/2)) for sx,sz,a0 in((1,1,0),(-1,1,pi/2),(-1,-1,pi),(1,-1,3*pi/2)) for i in range(n+1)]
def circ(r,cx=0,cz=0,n=96):return [(cx+r*cos(i/n*2*pi),cz+r*sin(i/n*2*pi)) for i in range(n)]
# ---------- tools ----------
COL=dict(python="#3b82c4",typescript="#2f74c0",javascript="#f7d51d",c="#6f9fd8",pytorch="#f0502e",opencv="",ultralytics="#4d6bff",huggingface="#ffc81e",
 react="#4fd4fb",nextdotjs="#f2f4f7",vite="#9a4dff",fastapi="#0aa596",nodedotjs="#5fae4b",express="#e9edf2",postgresql="#4a78ee",sqlite="#2492d8",redis="#ff4438",qdrant="#e02a55",docker="#2496ed",git="#f4512f")
BACK=dict(typescript="#ffffff",javascript="#1c1c20",c="#ffffff",nextdotjs="#101318",fastapi="#ffffff",huggingface="#3a2a12")
def logo(k):
    cs=contours(k);s=2/24;kw=dict(scale=s,ox=12,oz=12,depth=.34,bev=.022 if k!="sqlite" else .006)
    if k=="python":
        for f,c in((lambda z:z>12,"#3b82c4"),(lambda z:z<=12,"#ffd23b")):
            shape([q for q in cs if f(sum(p[1] for p in q)/len(q))],mat(c),**kw)
    elif k=="opencv":
        def cen(q):return sum(p[0] for p in q)/len(q),sum(p[1] for p in q)/len(q)
        for q in cs:
            x,z=cen(q);shape([q],mat("#ff3b3b" if z>13 else "#22c55e" if x<12 else "#3b6bff"),**kw)
    else:
        shape(cs,mat(COL[k]),**kw)
        if k in BACK:
            b=max(cs,key=lambda q:max(p[0] for p in q)-min(p[0] for p in q))
            shape([[(12+(x-12)*.95,12+(z-12)*.95) for x,z in b]],mat(BACK[k],coat=.3),y=.07,scale=s,ox=12,oz=12,depth=.18,bev=.01)
def sql():
    a,b=mat("#19b8c9"),mat("#e8fbff")
    for i in range(3):cyl((0,0,-.92+i*.62),(0,0,-.92+i*.62+.5),.82,a,.07);cyl((0,0,-.45+i*.62),(0,0,-.36+i*.62),.70,b,0)
    ROOT.rotation_euler=(R(14),0,0)
def java():
    w,o=mat("#f6f1e8"),mat("#f0862b")
    cyl((0,0,-.85),(0,0,.12),.52,w,.06,.70);cyl((0,0,.10),(0,0,.135),.60,mat("#5a2d12",.15),0);ring((.74,0,-.30),.27,.075,w);cyl((0,0,-1.0),(0,0,-.91),.98,o,.04)
    for x,h in((-.26,.75),(0,1.0),(.26,.75)):tube([(x+.09*sin(t/20*2*pi),0,.28+h*t/20) for t in range(21)],.05,o)
    ROOT.rotation_euler=(R(12),0,R(-14))
MISC=dict(java=java,sql=sql)
def area(loc,size,col,p):
    d=bpy.data.lights.new("a","AREA");d.size=size[0];d.shape="RECTANGLE";d.size_y=size[1];d.color=col;d.energy=p;o=bpy.data.objects.new("a",d);C.collection.objects.link(o);o.location=loc;o.rotation_euler=(-Vector(loc)).to_track_quat("-Z","Y").to_euler()
def render(k,px,spp):
    global ROOT
    bpy.ops.wm.read_factory_settings(use_empty=True);S=C.scene;S.render.engine="CYCLES";S.cycles.samples=spp;S.cycles.use_denoising=True;S.cycles.max_bounces=8;S.render.threads_mode="AUTO"
    S.render.film_transparent=True;S.cycles.film_transparent_glass=True;S.render.resolution_x=S.render.resolution_y=px;S.view_settings.view_transform="Khronos PBR Neutral"
    S.view_settings.exposure=-.05;S.render.image_settings.file_format="PNG";S.render.image_settings.color_mode="RGBA"
    w=bpy.data.worlds.new("w");S.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=="BACKGROUND");bg.inputs[0].default_value=(.10,.17,.24,1);bg.inputs[1].default_value=.9
    ROOT=bpy.data.objects.new("root",None);C.collection.objects.link(ROOT)
    if k in MISC:
        MISC[k]()
        if not any(ROOT.rotation_euler):ROOT.rotation_euler=(R(9),0,R(-24))
    else:logo(k);ROOT.rotation_euler=(R(9),0,R(-24))
    C.view_layer.update();dg=C.evaluated_depsgraph_get();P=[]
    for o in C.scene.objects:
        if o.type in("MESH","CURVE","FONT") and not o.hide_render:
            e=o.evaluated_get(dg);me=e.to_mesh();P+=[e.matrix_world@v.co for v in me.vertices];e.to_mesh_clear()
    lo=[min(p[i] for p in P) for i in range(3)];hi=[max(p[i] for p in P) for i in range(3)];ce=(Vector(lo)+Vector(hi))/2;ex=max(hi[0]-lo[0],hi[2]-lo[2]);ROOT.location-=ce;f=ex/2.4
    area((-3.2*f,-3.6*f,4*f),(3*f,3*f),(.82,.93,1),420*f*f);area((4*f,-1.2*f,1.2*f),(1.2*f,4*f),(1,.62,.32),420*f*f);area((-3.6*f,2.6*f,.5*f),(1*f,4*f),(.35,.7,1),260*f*f);area((0,-5*f,-2.6*f),(5*f,1.2*f),(1,.72,.5),60*f*f)
    cd=bpy.data.cameras.new("c");cd.lens=85;cam=bpy.data.objects.new("c",cd);C.collection.objects.link(cam);cam.location=(0,-ex*2.75,0);cam.rotation_euler=(pi/2,0,0);S.camera=cam
    S.render.filepath=os.getcwd()+f"/renders/icons/{k}.png";bpy.ops.render.render(write_still=True)
if __name__=="__main__":
    a=sys.argv[1:];px,spp=int(a[0]),int(a[1]);ks=a[2:] or [*COL,*MISC]
    for k in ks:render(k,px,spp)
