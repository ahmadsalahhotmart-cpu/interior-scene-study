import bpy, bmesh, math, os, sys, time, json
import numpy as np
from mathutils import Vector, Matrix
HERE=os.path.dirname(os.path.abspath(__file__)); FPS=25
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c]+[1]
def cl(x,a=0.,b=1.): return max(a,min(b,x))
def ss(a,b,x): x=cl((x-a)/(b-a)); return x*x*(3-2*x)
def eo(a,b,x,p=3): return 1-(1-cl((x-a)/(b-a)))**p       # ease out
def eio(a,b,x): x=cl((x-a)/(b-a)); return 4*x**3 if x<.5 else 1-(-2*x+2)**3/2
def lerp(a,b,t): return a+(b-a)*t
def v3(a,b,t): return Vector(a).lerp(Vector(b),t)
def bsdf(m): return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
sc=None
def start(blend='window.blend'):
    global sc
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,blend)); sc=bpy.context.scene
    r=sc.render; r.engine='CYCLES'; r.resolution_x,r.resolution_y=1920,1080; r.fps=FPS; r.use_persistent_data=True
    c=sc.cycles; c.samples=int(os.environ.get('SPP','64')); c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('NOISE','.03')); c.adaptive_min_samples=16
    c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='ACCURATE'
    c.max_bounces=8; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=6; c.transparent_max_bounces=24; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.blur_glossy=.6; c.sampling_pattern='BLUE_NOISE' if 'BLUE_NOISE' in [i.identifier for i in c.bl_rna.properties['sampling_pattern'].enum_items] else c.sampling_pattern
    if os.environ.get('GPU'):
        p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices(); [setattr(d,'use',True) for d in p.devices]; c.device='GPU'
    if os.environ.get('WB'): r.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='TEXTURE'; sc.display.shading.show_shadows=True; sc.display.shading.show_cavity=True
    if os.environ.get('TEX'): r.use_simplify=True; c.texture_limit_render=os.environ['TEX']
    if os.environ.get('LEAN'): c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.transmission_bounces=4; c.transparent_max_bounces=16; c.denoising_prefilter='FAST'; c.adaptive_min_samples=8; c.use_light_tree=True
    _=os.environ.get('MB')
    r.image_settings.file_format='JPEG'; r.image_settings.quality=96; r.use_motion_blur=False
    sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
    glass('e6eeed',1.,True); screen(.30); alu(); return sc
def alu():
    """Powder-coated aluminium: fine orange-peel, faint colour drift, worn-round edges."""
    for n,r in (('MAT_Aluminium_Taupe',.33),('MAT_Shutter_Slat',.42)):
        m=bpy.data.materials.get(n)
        if not m: continue
        nt=m.node_tree; b=bsdf(m); N=nt.nodes.new; L=nt.links.new; c=list(b.inputs['Base Color'].default_value); b.inputs['Metallic'].default_value=.5; b.inputs['Coat Weight'].default_value=.22; b.inputs['Coat Roughness'].default_value=.22
        tc=N('ShaderNodeNewGeometry'); a=N('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=1500; a.inputs['Detail'].default_value=2; L(tc.outputs['Position'],a.inputs['Vector']); g=N('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=7; g.inputs['Detail'].default_value=7; g.inputs['Roughness'].default_value=.7; L(tc.outputs['Position'],g.inputs['Vector'])
        mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=r-.025; mr.inputs[4].default_value=r+.03; L(g.outputs[0],mr.inputs[0]); L(mr.outputs[0],b.inputs['Roughness'])
        bv=N('ShaderNodeBevel'); bv.samples=3; bv.inputs['Radius'].default_value=.0009; bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.0004; L(a.outputs[0],bp.inputs['Height']); L(bv.outputs[0],bp.inputs['Normal']); L(bp.outputs[0],b.inputs['Normal'])
def world(col,s):
    b=next(n for n in sc.world.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=lin(col); b.inputs[1].default_value=s
def new(name): m=bpy.data.materials.new(name); m.use_nodes=True; return m
def mat(name,col,rough=.5,metal=0,**kw):
    m=new(name); b=bsdf(m); b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for k,v in kw.items(): b.inputs[k.replace('_',' ')].default_value=v
    return m
def emit(name,col,s=1,tex=None):
    m=new(name); nt=m.node_tree; nt.nodes.clear(); o=nt.nodes.new('ShaderNodeOutputMaterial'); e=nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value=lin(col); e.inputs[1].default_value=s; nt.links.new(e.outputs[0],o.inputs[0])
    if tex: t=nt.nodes.new('ShaderNodeTexImage'); t.image=tex; nt.links.new(t.outputs[0],e.inputs[0])
    return m
def alpha_mix(m,fac_node_fn,surf):
    pass
def glass(tint='dfe9ec',spec=1.0,front=False):
    """Thin architectural pane: fresnel reflection over tinted transparency (no refraction, clean and quick)."""
    m=bpy.data.materials['MAT_Glass']; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); gl=N('ShaderNodeBsdfAnisotropic') if hasattr(bpy.types,'ShaderNodeBsdfAnisotropic') else N('ShaderNodeBsdfGlossy')
    fr=N('ShaderNodeFresnel'); fr.inputs[0].default_value=1.52; mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=spec
    tr.inputs[0].default_value=lin(tint); gl.inputs['Roughness'].default_value=.02
    if front:   # exit faces must not go into total internal reflection
        ge=N('ShaderNodeNewGeometry'); iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=spec; L(ge.outputs['Backfacing'],iv.inputs[1]); L(iv.outputs[0],mu.inputs[1]); mu.use_clamp=True
    L(fr.outputs[0],mu.inputs[0]); L(mu.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(gl.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; return m
def screen(op=.34):
    m=bpy.data.materials['MAT_Screen']; nt=m.node_tree; b=bsdf(m); b.inputs['Alpha'].default_value=op; m.surface_render_method='BLENDED'
def ob(name,me,m=None,parent=None):
    o=bpy.data.objects.new(name,me); sc.collection.objects.link(o)
    if m: me.materials.clear(); me.materials.append(m)
    o.parent=parent; return o
def mesh(name,V,F,m=None,smooth=True,uv=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); me.update()
    if smooth: me.shade_smooth()
    if uv is not None:
        l=me.uv_layers.new(name='UVMap'); idx=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',np.asarray(uv,np.float32)[idx].ravel())
    return ob(name,me,m)
def box(name,x0,x1,y0,y1,z0,z1,m,bevel=0,seg=3):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    for v in bm.verts: v.co=((x0+x1)/2+v.co.x*(x1-x0),(y0+y1)/2+v.co.y*(y1-y0),(z0+z1)/2+v.co.z*(z1-z0))
    if bevel: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bevel,segments=seg,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if bevel: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(50))
    return ob(name,me,m)
def cyl(name,c,r,l,axis,m,seg=48,r2=None,bevel=0):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=l)
    R={'X':Matrix.Rotation(math.pi/2,4,'Y'),'Y':Matrix.Rotation(math.pi/2,4,'X'),'Z':Matrix()}[axis]; bmesh.ops.transform(bm,matrix=Matrix.Translation(c)@R,verts=bm.verts)
    if bevel: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.8],offset=bevel,segments=3,profile=.5,affect='EDGES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(40)); return ob(name,me,m)
def lathe(name,prof,c,m,n=64):
    P=[(r*math.cos(2*math.pi*i/n)+c[0],r*math.sin(2*math.pi*i/n)+c[1],z+c[2]) for r,z in prof for i in range(n)]
    F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    return mesh(name,P,F,m)
def area(name,loc,tgt,e,col='ffffff',sx=1,sy=None,spread=180,spec=1):
    l=bpy.data.lights.new(name,'AREA'); l.specular_factor=spec; l.energy=e; l.color=lin(col)[:3]; l.shape='RECTANGLE'; l.size=sx; l.size_y=sy or sx; l.spread=math.radians(spread)
    o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc; aim(o,tgt); o.visible_glossy=spec>.3; o.visible_camera=False; return o
def point(name,loc,e,col,r=.05):
    l=bpy.data.lights.new(name,'POINT'); l.energy=e; l.color=lin(col)[:3]; l.shadow_soft_size=r; o=bpy.data.objects.new(name,l); sc.collection.objects.link(o); o.location=loc; return o
def aim(o,t,roll=0): 
    q=(Vector(t)-o.location).to_track_quat('-Z','Y'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Matrix.Rotation(roll,4,'Z').to_quaternion()
CAM=None
def camera(lens=50,f=2.8,dof=True):
    global CAM
    d=bpy.data.cameras.new('Cam'); CAM=bpy.data.objects.new('Cam',d); sc.collection.objects.link(CAM); sc.camera=CAM
    d.lens=lens; d.clip_start=.005; d.clip_end=200; d.dof.use_dof=dof; d.dof.aperture_fstop=f; d.dof.aperture_blades=0; return CAM
def look(loc,tgt,focus=None,lens=None,roll=0):
    CAM.location=loc; aim(CAM,tgt,roll); CAM.data.dof.focus_distance=(Vector(focus if focus is not None else tgt)-Vector(loc)).length
    if lens: CAM.data.lens=lens
    back()
def O(n): return bpy.data.objects[n]
def kids(o): 
    out=[o]
    for c in o.children: out+=kids(c)
    return out
def hide(*names):
    for n in names:
        for o in kids(O(n)): o.hide_render=True; o.hide_viewport=True
def every(prefix): return [o for o in sc.objects if o.name.startswith(prefix)]
def cut(objs,co,no,capmat=None,flip=False):
    """Slice manifold meshes with a plane and close every section, keeping the side the normal points away from."""
    bpy.context.view_layer.update(); cap=capmat or mat('Cut_Alu','c9c4bc',.32,.85)
    for o in objs:
        if o.type!='MESH' or o.hide_render: continue
        M=o.matrix_world.inverted(); p=M@Vector(co); n=(M.to_3x3()@Vector(no)).normalized()
        d=[(v.co-p).dot(n) for v in o.data.vertices]
        if not d or max(d)<1e-7: continue
        if min(d)>-1e-7: o.hide_render=True; continue
        me=o.data.copy(); o.data=me; bm=bmesh.new(); bm.from_mesh(me)
        r=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=p,plane_no=n,clear_outer=True,dist=1e-7)
        ed=[e for e in r['geom_cut'] if isinstance(e,bmesh.types.BMEdge)]; before=set(bm.faces)
        try: bmesh.ops.triangle_fill(bm,use_beauty=True,use_dissolve=False,edges=ed,normal=n)
        except Exception as x: print('fill',o.name,x)
        isalu=me.materials and me.materials[0].name.startswith(('MAT_Alu','MAT_Shutter'))
        if isalu: me.materials.append(cap)
        for f in bm.faces:
            if f not in before:
                f.smooth=False
                if isalu: f.material_index=len(me.materials)-1
        for e in ed:
            if e.is_valid: e.smooth=False
        bm.to_mesh(me); bm.free()
        me.update()
# ---------- air, water, rain ----------
def tubes(name,paths,rad,m,seg=6,phase=None,seed=0):
    """Many soft streaks in one mesh; attributes u (along) and ph (random offset) drive the travelling pulse."""
    V=[];F=[];U=[];P=[]; rng=np.random.default_rng(seed); k0=0
    for pi,p in enumerate(paths):
        p=np.asarray(p,float); n=len(p); T=np.gradient(p,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9
        up=np.array([0,0,1.]) if abs(T[:,2]).mean()<.8 else np.array([1.,0,0]); A=np.cross(T,up); A/=np.linalg.norm(A,axis=1,keepdims=True)+1e-9; B=np.cross(T,A)
        rr=rad*(rng.uniform(.5,1.3)); a=np.arange(seg)*2*math.pi/seg
        V.append((p[:,None]+rr*(A[:,None]*np.cos(a)[None,:,None]+B[:,None]*np.sin(a)[None,:,None])).reshape(-1,3))
        F+= [(k0+i*seg+j,k0+i*seg+(j+1)%seg,k0+(i+1)*seg+(j+1)%seg,k0+(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
        U.append(np.repeat(np.linspace(0,1,n),seg)); P.append(np.full(n*seg,rng.random() if phase is None else phase[pi])); k0+=n*seg
    o=mesh(name,np.concatenate(V),F,m); me=o.data
    for nm,a in(('u',U),('ph',P)): at=me.attributes.new(nm,'FLOAT','POINT'); at.data.foreach_set('value',np.concatenate(a).astype(np.float32))
    o.visible_shadow=False; return o
def airmat(name,col,strength=3,tail=.45,speed=1.):
    m=new(name); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    def M(op,a,b=None,c=None):
        n=N('ShaderNodeMath'); n.operation=op
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if isinstance(x,(int,float)): n.inputs[i].default_value=x
            else: L(x,n.inputs[i])
        return n.outputs[0]
    u=N('ShaderNodeAttribute'); u.attribute_name='u'; ph=N('ShaderNodeAttribute'); ph.attribute_name='ph'; t=N('ShaderNodeValue'); t.name='T'; op=N('ShaderNodeValue'); op.name='OP'; op.outputs[0].default_value=1
    fr=M('FRACT',M('SUBTRACT',M('ADD',M('MULTIPLY',t.outputs[0],speed),ph.outputs['Fac']),M('MULTIPLY',u.outputs['Fac'],.8)))   # 0 at the head, grows to the tail
    a=M('POWER',M('MAXIMUM',M('SUBTRACT',1,M('DIVIDE',fr,tail)),0),1.6)
    edge=M('MULTIPLY',M('MINIMUM',M('MULTIPLY',u.outputs['Fac'],8),1),M('MINIMUM',M('MULTIPLY',M('SUBTRACT',1,u.outputs['Fac']),8),1))
    al=M('MULTIPLY',M('MULTIPLY',a,edge),op.outputs[0])
    o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); e=N('ShaderNodeEmission'); e.inputs[0].default_value=lin(col); e.inputs[1].default_value=strength
    L(al,mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(e.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; return m
def mset(m,**k):
    for a,b in k.items(): m.node_tree.nodes[a].outputs[0].default_value=b
def water(name='Water',tint='e8f6ff',rough=.03):
    m=mat(name,tint,rough,0,Transmission_Weight=1.0,IOR=1.33); m.surface_render_method='DITHERED'; m.use_raytrace_refraction=True; return m
def film_mat(name='FilmM',tint='c9ced2',scale=60):
    """A sheet of water lying on something: what is below shows through a little darker, the sheen moves on top."""
    m=new(name); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=lin(tint); gl=N('ShaderNodeBsdfAnisotropic') if hasattr(bpy.types,'ShaderNodeBsdfAnisotropic') else N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.025
    g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=2; L(g.outputs['Position'],n.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.18; bp.inputs['Distance'].default_value=.004; L(n.outputs[0],bp.inputs['Height']); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.32; L(bp.outputs[0],lw.inputs['Normal']); L(bp.outputs[0],gl.inputs['Normal']); mr=N('ShaderNodeMapRange'); mr.inputs[3].default_value=.05; mr.inputs[4].default_value=.95; L(lw.outputs['Fresnel'],mr.inputs[0]); L(mr.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(gl.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); return m
def drops(name,n,x0,x1,z0,z1,y,r0,r1,m,seed=1,flat=.45,side=1):
    """Beads on a pane, as squashed caps with slightly irregular outlines. Returns object and an update for sliding ones."""
    rng=np.random.default_rng(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bv=np.array([v.co for v in bm.verts]); bf=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); k=len(bv)
    C=np.stack([rng.uniform(x0,x1,n),np.full(n,y),rng.uniform(z0,z1,n)],1); R=r0+(r1-r0)*rng.random(n)**3.2; S=rng.uniform(.8,1.45,n)
    slide=rng.random(n)<.10; slide&=R>r0+(r1-r0)*.15; sp=rng.uniform(.03,.16,n)*slide; ph=rng.random(n)*10
    F=[[a+i*k for a in f] for i in range(n) for f in bf]
    def pos(t):
        c=C.copy(); tt=t+ph; st=tt+.5*np.sin(tt*2.3)*.6; c[:,2]=z0+np.mod(C[:,2]-z0-sp*st,z1-z0); c[:,0]+=slide*np.sin(tt*1.7)*.0016
        s=np.stack([R,np.full(n,1)*R*flat,R*S*(1+.5*slide)],1); return (c[:,None]+bv[None]*s[:,None]).reshape(-1,3).astype(np.float32)
    o=mesh(name,pos(0),F,m); o.visible_shadow=False
    def upd(t): o.data.vertices.foreach_set('co',pos(t).ravel()); o.data.update()
    return o,upd
def rain(n,x0,x1,y0,y1,z0,z1,m,speed=8.5,ln=.17,w=.0011,wind=(.9,-.7),seed=2):
    rng=np.random.default_rng(seed); X=rng.uniform(x0,x1,n);Y=rng.uniform(y0,y1,n);Z=rng.uniform(z0,z1,n); S=rng.uniform(.8,1.2,n); W=w*rng.uniform(.6,1.4,n); d=np.array([wind[0],wind[1],-speed]); d/=np.linalg.norm(d)
    def pos(t):
        q=np.mod(Z-z0-speed*S*t,z1-z0); z=z0+q; x=x0+np.mod(X-x0+wind[0]*S*t,x1-x0); y=y0+np.mod(Y-y0+wind[1]*S*t,y1-y0); p=np.stack([x,y,z],1); e=p-d*ln*S[:,None]
        s=np.zeros((n,3)); s[:,0]=W; return np.stack([p-s,p+s,e+s,e-s],1).reshape(-1,3).astype(np.float32)
    o=mesh('Rain',pos(0),[(4*i,4*i+1,4*i+2,4*i+3) for i in range(n)],m); o.visible_shadow=False
    def upd(t): o.data.vertices.foreach_set('co',pos(t).ravel()); o.data.update()
    return o,upd
def rainmat(op=.22,col='bcd3ea',s=1.2):
    m=new('RainM'); nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); e=N('ShaderNodeEmission'); e.name='E'; e.inputs[0].default_value=lin(col); e.inputs[1].default_value=s
    mx.inputs[0].default_value=op; nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); m.surface_render_method='BLENDED'; return m
def grid(name,nu,nv,fn,m,uv=True):
    u,v=np.meshgrid(np.linspace(0,1,nu),np.linspace(0,1,nv)); 
    F=[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
    o=mesh(name,np.stack(fn(u,v,0),-1).reshape(-1,3),F,m,uv=np.stack([u,v],-1).reshape(-1,2))
    def upd(t): o.data.vertices.foreach_set('co',np.stack(fn(u,v,t),-1).astype(np.float32).ravel()); o.data.update()
    return o,upd
def fabric(name,col,scale=900,trans=.35):
    m=mat(name,col,.9,0,Sheen_Weight=.35); nt=m.node_tree; b=bsdf(m); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); w=N('ShaderNodeTexWave'); w.inputs['Scale'].default_value=scale/20; w.inputs['Distortion'].default_value=.5; w2=N('ShaderNodeTexWave'); w2.bands_direction='Y'; w2.inputs['Scale'].default_value=scale/20
    ad=N('ShaderNodeMath'); L(tc.outputs['UV'],w.inputs[0]); L(tc.outputs['UV'],w2.inputs[0]); L(w.outputs[1],ad.inputs[0]); L(w2.outputs[1],ad.inputs[1]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.001; L(ad.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    if trans:
        o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); mx=N('ShaderNodeMixShader'); t=N('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value=lin(col); mx.inputs[0].default_value=trans; L(b.outputs[0],mx.inputs[1]); L(t.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    return m
def plaster(name,col,bump=.25,scale=18):
    m=mat(name,col,.92); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.65
    L(tc.outputs['Object'],n.inputs[0]); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.006; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],bsdf(m).inputs['Normal'])
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=2.2; L(tc.outputs['Object'],n2.inputs[0]); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(n2.outputs[0],mx.inputs[0]); c=lin(col); mx.inputs[6].default_value=[x*.86 for x in c[:3]]+[1]; mx.inputs[7].default_value=[min(1,x*1.08) for x in c[:3]]+[1]; L(mx.outputs[2],bsdf(m).inputs['Base Color']); return m
def wood(name,c1,c2,scale=(1,14,14),rough=.42):
    m=mat(name,c1,rough); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=scale; n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3; n.inputs['Detail'].default_value=8; n.inputs['Distortion'].default_value=.6
    L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs[0]); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.7; r.color_ramp.elements[0].color=lin(c1); r.color_ramp.elements[1].color=lin(c2); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],bsdf(m).inputs['Base Color'])
    bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.12; bp.inputs['Distance'].default_value=.002; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],bsdf(m).inputs['Normal']); return m
def img(name,a):
    h,w=a.shape[:2]; im=bpy.data.images.new(name,w,h,float_buffer=False); px=np.ones((h,w,4),np.float32); px[...,:3]=np.clip(a,0,1); im.pixels.foreach_set(px[::-1].ravel()); im.pack(); return im
def city(seed=4,w=2400,h=1350,dens=2300,r=(6,13)):
    """Night city out of focus: true round bokeh over a stormy blue gradient."""
    rng=np.random.default_rng(seed); yy,xx=np.mgrid[0:h,0:w].astype(np.float32); g=yy/h
    top,mid,bot=np.array([.030,.050,.095]),np.array([.10,.135,.21]),np.array([.03,.035,.055]); a=np.where(g[...,None]<.52,top+(mid-top)*(g[...,None]/.52)**1.6,mid+(bot-mid)*np.clip((g[...,None]-.52)/.3,0,1))
    f=np.fft.rfft2(rng.standard_normal((h,w))); ky=np.fft.fftfreq(h)[:,None]*h; kx=np.fft.rfftfreq(w)[None]*w; n=np.fft.irfft2(f*np.exp(-((ky/14)**2+(kx/8)**2)),(h,w)); n/=n.std(); a*=(1+.22*n[...,None])
    # skyline blocks stepping up the hills
    for i in range(170):
        d=rng.random(); bw=int(rng.uniform(50,150)); bx=int(rng.uniform(-40,w)); by=int(h*(.43+.42*d)-rng.uniform(0,60)); x0,x1=max(0,bx),min(w,bx+bw)
        if x1>x0: a[by:,x0:x1]=a[by:,x0:x1]*.35+np.array([.030,.036,.060])*(.5+.9*d)*.65
    cols=np.array([[1,.62,.26],[1,.74,.42],[1,.5,.2],[.75,.85,1],[1,.86,.66]])
    for i in range(dens):
        d=rng.random()**.9; cy=h*(.45+.55*d)+rng.normal(0,8); cx=rng.uniform(0,w); R=rng.uniform(*r)*(.55+.8*d); c=cols[rng.choice(5,p=[.33,.27,.14,.1,.16])]*(.08+.75*rng.random()**2.6)
        x0,x1,y0,y1=int(max(0,cx-R-2)),int(min(w,cx+R+3)),int(max(0,cy-R-2)),int(min(h,cy+R+3))
        if x1<=x0 or y1<=y0: continue
        q=np.hypot(xx[y0:y1,x0:x1]-cx,yy[y0:y1,x0:x1]-cy); k=np.clip((R-q)/1.6,0,1)*(.72+.28*np.clip(q/R,0,1)**4); a[y0:y1,x0:x1]+=k[...,None]*c
    return img('city',a**(1/1.6))
def plane(name,c,sx,sz,m,ax='Y'):
    V=[(c[0]-sx/2,c[1],c[2]-sz/2),(c[0]+sx/2,c[1],c[2]-sz/2),(c[0]+sx/2,c[1],c[2]+sz/2),(c[0]-sx/2,c[1],c[2]+sz/2)] if ax=='Y' else [(c[0]-sx/2,c[1]-sz/2,c[2]),(c[0]+sx/2,c[1]-sz/2,c[2]),(c[0]+sx/2,c[1]+sz/2,c[2]),(c[0]-sx/2,c[1]+sz/2,c[2])]
    return mesh(name,V,[(0,1,2,3)],m,False,uv=[(0,0),(1,0),(1,1),(0,1)])
# ---------- photo textures, library models, sky ----------
AS=os.path.join(HERE,'assets')
def pbr(name,tex,scale=1.,tint=None,rough=1.,bump=1.,sat=1.,val=1.,coord='UV',trans=0,rot=0,sheen=0,ao=.6,spec=.5):
    m=new(name); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=bsdf(m); tc=N('ShaderNodeTexCoord') if coord!='World' else N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value=(0,0,rot); L(tc.outputs['Position' if coord=='World' else coord],mp.inputs[0]); box_=coord!='UV'
    def T(k,data=True):
        t=N('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{AS}/tex/{tex}_{k}.jpg',check_existing=True); t.image.colorspace_settings.name='Non-Color' if data else 'sRGB'
        if box_: t.projection='BOX'; t.projection_blend=.15
        L(mp.outputs[0],t.inputs[0]); return t.outputs[0]
    h=N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; L(T('Diffuse',False),h.inputs['Color']); c=h.outputs[0]
    for col,f in ((T('AO'),ao),)+(((None,1.),) if tint else ()):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=f; L(c,x.inputs[6])
        if col is None: x.inputs[7].default_value=lin(tint)
        else: L(col,x.inputs[7])
        c=x.outputs[2]
    L(c,b.inputs['Base Color']); q=N('ShaderNodeMath'); q.operation='MULTIPLY'; q.use_clamp=True; q.inputs[1].default_value=rough; L(T('Rough'),q.inputs[0]); L(q.outputs[0],b.inputs['Roughness']); b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Specular IOR Level'].default_value=spec
    if box_: bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=min(1,.5*bump); bp.inputs['Distance'].default_value=.004*bump; L(T('Displacement'),bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    else: nm=N('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=bump; L(T('nor_gl'),nm.inputs['Color']); L(nm.outputs[0],b.inputs['Normal'])
    if trans:
        o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); mx=N('ShaderNodeMixShader'); t=N('ShaderNodeBsdfTranslucent'); L(c,t.inputs[0]); mx.inputs[0].default_value=trans; L(b.outputs[0],mx.inputs[1]); L(t.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    return m
def place(id,loc,rot=0,scale=1,pick=None,tilt=None):
    """Append a library model under one empty standing on its origin."""
    p=f'{AS}/{id}/{id}.blend'
    with bpy.data.libraries.load(p) as (s,t): t.objects=[n for n in s.objects if pick is None or n in pick]
    e=bpy.data.objects.new('P_'+id,None); sc.collection.objects.link(e); obs=[o for o in t.objects if o]
    for o in obs:
        if o.name.startswith('wdg'): continue
        sc.collection.objects.link(o)
        if o.parent is None: o.parent=e
    for im in bpy.data.images:
        if im.filepath.startswith('//') and not os.path.exists(bpy.path.abspath(im.filepath)):
            q=os.path.join(AS,id,'textures',os.path.basename(im.filepath)); q=q if os.path.exists(q) else os.path.join(AS,id,os.path.basename(im.filepath))
            if os.path.exists(q): im.filepath=q
    e.location=loc; e.rotation_euler=(math.radians(tilt[0]) if tilt else 0,math.radians(tilt[1]) if tilt else 0,math.radians(rot)); e.scale=(scale,)*3; return e
def sky(hdr,strength,rot=0,tint=None,sat=1.,seen=None,gamma=1.):
    """Panorama outside. 'seen' lets the camera see a different brightness from the light it gives."""
    nt=sc.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(rot)); e=N('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(f'{AS}/hdri/{hdr}.hdr',check_existing=True); L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],e.inputs[0])
    h=N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; L(e.outputs[0],h.inputs['Color']); g=N('ShaderNodeGamma'); g.inputs[1].default_value=gamma; L(h.outputs[0],g.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; L(g.outputs[0],x.inputs[6]); x.inputs[7].default_value=lin(tint or 'ffffff')
    b=N('ShaderNodeBackground'); b.name='Light'; b.inputs[1].default_value=strength; L(x.outputs[2],b.inputs[0]); b2=N('ShaderNodeBackground'); b2.name='Seen'; b2.inputs[1].default_value=seen if seen is not None else strength; L(x.outputs[2],b2.inputs[0]); lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(b.outputs[0],mx.inputs[1]); L(b2.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputWorld'); L(mx.outputs[0],o.inputs[0]); sc.world.cycles.sampling_method='MANUAL'; sc.world.cycles.sample_map_resolution=1024
def skyline(hdr,u0,u1,v0,v1,y,zh,wid,strength):
    """A strip of the panorama as a far backdrop, so no rooftop floor shows below the horizon."""
    im=bpy.data.images.load(f'{AS}/hdri/{hdr}.hdr',check_existing=True); w,h=im.size; px=np.empty(w*h*4,np.float32); im.pixels.foreach_get(px); a=px.reshape(h,w,4)[::-1,:,:3][int(v0*h):int(v1*h):2,int(u0*w):int(u1*w):2]; a=a/(np.percentile(a,97)+1e-6); a=np.clip(a,0,1.0)**(1/2.2); i2=img('Skyline',a); H_=wid*a.shape[0]/a.shape[1]; hz=(.5-v0)/(v1-v0); m=emit('SkyM','ffffff',strength,i2); o=plane('Skyline',(.8,y,zh+H_*(hz-.5)),wid,H_,m); o.visible_diffuse=False; o.visible_shadow=False; return o
BACK=None
def back(dist=14): pass
def frames_dir(name): d=os.path.join(os.environ.get('OUT',os.path.join(HERE,'shots')),name); os.makedirs(d,exist_ok=True); return d
def project(p):
    from bpy_extras.object_utils import world_to_camera_view as w; bpy.context.view_layer.update(); c=w(sc,CAM,Vector(p)); return [round(c.x,5),round(1-c.y,5),round(c.z,4)]
def run(name,dur,upd,anchors=None):
    """Render stills (--still t,t2) for review, or the whole shot; anchors are projected per frame for the callouts."""
    a=sys.argv[sys.argv.index('--')+1:]; n=int(round(dur*FPS)); d=frames_dir(name)
    if '--still' in a:
        s=float(os.environ.get('SCALE','.5')); sc.render.resolution_percentage=int(s*100)
        if 'BENCH' in os.environ:
            for spp,rs in((40,'2'),(20,'2'),(20,'4'),(20,'0')):
                sc.eevee.taa_render_samples=spp; sc.eevee.use_raytracing=rs!='0'
                if rs!='0': sc.eevee.ray_tracing_options.resolution_scale=rs
                tu=time.time(); upd(2.0); bpy.context.view_layer.update(); t0=time.time(); sc.render.filepath=os.path.join(d,f'b_{spp}_{rs}.jpg'); bpy.ops.render.render(write_still=True); print('STILL bench',spp,rs,'upd',round(t0-tu,2),'render',round(time.time()-t0,2),flush=True)
            return
        if os.environ.get('BORDER'): q=[float(v) for v in os.environ['BORDER'].split(',')]; sc.render.use_border=sc.render.use_crop_to_border=True; sc.render.border_min_x,sc.render.border_max_x,sc.render.border_min_y,sc.render.border_max_y=q
        for t in a[a.index('--still')+1].split(','):
            t=float(t); upd(t); sc.render.filepath=os.path.join(d,f'still_{t:05.2f}.jpg'); t0=time.time(); bpy.ops.render.render(write_still=True); print('STILL',name,t,round(time.time()-t0,1),flush=True)
            if anchors: print({k:project(v(t) if callable(v) else v) for k,v in anchors.items()},flush=True)
        return
    if os.environ.get('ANCH'):
        o=[]
        for f in range(n): upd(f/FPS); bpy.context.view_layer.update(); o.append({q:project(v(f/FPS) if callable(v) else v) for q,v in (anchors or {}).items()})
        json.dump(o,open(os.path.join(d,'anchors.json'),'w')); print('ANCH',name,len(o),o[len(o)//2],flush=True); return
    if os.environ.get('RES'): sc.render.resolution_percentage=int(float(os.environ['RES'])*100)
    anchors=None; out=[]; t0=time.time()
    a0=int(os.environ.get('F0','0')); b0=min(n,int(os.environ.get('F1',str(n))))
    for f in range(a0,b0):
        p=os.path.join(d,f'{f:04d}.jpg'); t=f/FPS
        if anchors or not os.path.exists(p): upd(t)
        if anchors: out.append({k:project(v(t) if callable(v) else v) for k,v in anchors.items()})
        if os.path.exists(p): continue
        sc.render.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p)
        if f%25==0: print('FRAME',name,f,n,round(time.time()-t0),flush=True)
    if anchors: json.dump(out,open(os.path.join(d,'anchors.json'),'w'))
    print('DONE',name,n,round(time.time()-t0),flush=True)
