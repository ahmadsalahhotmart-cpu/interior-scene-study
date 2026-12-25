# Shot b / bP: one unbroken camera move through a dark studio. The window hangs taken apart, then every part seats home.
# blender -b --factory-startup -P studio.py -- b [--still t,t2]      LAB=1 writes label positions instead of rendering
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.environ.get('F2') or HERE)
import kit; kit.start(); from kit import *
a=sys.argv[sys.argv.index('--')+1:]; shot=a[0]; P=shot.endswith('P'); sc=kit.sc; D=bpy.data; W,H=1.65,1.4; N_=233
STOP=dict(apart=22,section=54,tape=86,silicone=114,drain=142,foot=172,corner=202,whole=232)
sc.render.resolution_x,sc.render.resolution_y=(900,1600) if P else (1600,900); sc.view_settings.exposure=0
kit.glass('f3f8f6',1.,True); RUB=D.materials['MAT_Rubber_Gasket']; b=bsdf(RUB); b.inputs['Base Color'].default_value=lin('1b1d20'); b.inputs['Roughness'].default_value=.42
sm=lambda q:(lambda x:x*x*x*(10+x*(6*x-15)))(cl(q))
def seat(a_,b_,f): return 1-cl((f-a_)/(b_-a_))**2.3        # falls in, stops dead
# ---------- materials ----------
def sawn():
    m=mat('Cut_Alu','f4f2ee',.36,.55); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(.5,0,0); mp.inputs['Scale'].default_value=(1,40,2600); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=3; L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.2; bp.inputs['Distance'].default_value=.0002; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],bsdf(m).inputs['Normal']); return m
CUT=sawn(); GE=mat('GlassCut','5fae98',.12,0,Coat_Weight=.6); wm=water(rough=.015)
def backdrop():
    """Graphite with one soft pool of light, fixed to the frame, seen by the camera only; reflections get a dim cool dome."""
    nt=sc.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); cx,cy=(.5,.62) if P else (.40,.54); sx,sy=(1.25,.95) if P else (1.0,.95)
    mp.inputs['Location'].default_value=(-cx*sx,-cy*sy,0); mp.inputs['Scale'].default_value=(sx,sy,0); L(tc.outputs['Window'],mp.inputs[0]); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(mp.outputs[0],ln.inputs[0])
    r=N('ShaderNodeMapRange'); r.interpolation_type='SMOOTHERSTEP'; r.inputs[1].default_value=0; r.inputs[2].default_value=.72; r.inputs[3].default_value=1; r.inputs[4].default_value=0; L(ln.outputs['Value'],r.inputs[0])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; L(r.outputs[0],x.inputs[0]); x.inputs[6].default_value=lin('0b0e12'); x.inputs[7].default_value=lin('30353b')
    seen=N('ShaderNodeBackground'); seen.name='Seen'; L(x.outputs[2],seen.inputs[0]); lit=N('ShaderNodeBackground'); lit.name='Lit'; lit.inputs[0].default_value=lin('9fb4cc'); lit.inputs[1].default_value=.05
    lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(lit.outputs[0],mx.inputs[1]); L(seen.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputWorld'); L(mx.outputs[0],o.inputs[0]); sc.world.cycles.sampling_method='NONE'
    return seen,lit
SEEN,LIT=backdrop()
def floor_mat():
    """Satin graphite that dissolves into the backdrop away from the light."""
    m=mat('Floor','26292d',.30,0,Specular_IOR_Level=.45); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); c=N('ShaderNodeCombineXYZ'); c.name='C'; d=N('ShaderNodeVectorMath'); d.operation='DISTANCE'; L(g.outputs['Position'],d.inputs[0]); L(c.outputs[0],d.inputs[1])
    r=N('ShaderNodeMapRange'); r.name='R'; r.interpolation_type='SMOOTHERSTEP'; r.inputs[3].default_value=1; r.inputs[4].default_value=0; L(d.outputs['Value'],r.inputs[0]); mx=N('ShaderNodeMixShader'); t=N('ShaderNodeBsdfTransparent'); o=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'); L(r.outputs[0],mx.inputs[0]); L(t.outputs[0],mx.inputs[1]); L(bsdf(m).outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0])
    n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=900; n.inputs['Detail'].default_value=2; L(g.outputs['Position'],n.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.06; bp.inputs['Distance'].default_value=.0004; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],bsdf(m).inputs['Normal']); return m
FM=floor_mat(); FLOOR=mesh('Floor',[(-4,-9,0),(14,-9,0),(14,4,0),(-4,4,0)],[(0,1,2,3)],FM,False)
# ---------- copies of the window for the close views ----------
for s in('Sash_R','Sash_L','Sash_S'): O(s).location.x=0
bpy.context.view_layer.update()
class Sample:
    def __init__(s,name,groups,x0,x1,z1,pre=None):
        s.root=D.objects.new('S_'+name,None); sc.collection.objects.link(s.root); s.m={}
        for g in groups:
            for o in kids(O(g)):
                c=o.copy(); sc.collection.objects.link(c); s.m[o.name]=c; c.hide_render=False
        for n,c in s.m.items(): p=O(n).parent; c.parent=s.m.get(p.name,s.root) if p else s.root
        if pre: pre(s.m)
        M=[c for c in s.m.values() if c.type=='MESH']; cut(M,(x0,0,0),(-1,0,0),CUT); cut(M,(x1,0,0),(1,0,0),CUT); cut(M,(0,0,z1),(0,0,1),CUT)
        for n,c in s.m.items():
            if n.startswith('Glass_') and not c.hide_render:
                c.data.materials.append(GE)
                for q in c.data.polygons:
                    if abs(q.normal.x)>.9 or q.normal.z>.9: q.material_index=len(c.data.materials)-1
        for n in [n for n,c in s.m.items() if c.hide_render]: D.objects.remove(s.m.pop(n))
        s.x=[]
    def add(s,*o):
        for q in o: q.parent=s.root; s.x.append(q)
    def show(s,on):
        for o in list(s.m.values())+s.x: o.hide_render=not on
Y0=-2.62; Y3,Y4,Y5,Y6,YW=(Y0-.26*i for i in(1,2,3,4,5)); XW=5.3; ZW=.052
S2=Sample('sec',('Frame','Sash_L','Sash_R','Sash_S'),.62,1.06,.30,lambda m:setattr(m['Sash_R'],'location',Vector((-.30,0,0)))); S2.root.location=(2.0-.62,Y0,0)
S3=Sample('tape',('Frame','Sash_R'),.98,1.34,.30); S3.root.location=(2.65-.98,Y3,0)
S4=Sample('sil',('Frame','Casing','Sash_R'),.55,1.20,.26); S4.root.location=(3.42-.86,Y4,.092)
S5=Sample('drain',('Frame','Sash_L','Sash_S'),.60,1.05,.24); S5.root.location=(4.08+.825,Y5+.25,.076); S5.root.rotation_euler=(0,0,math.pi)
S6=Sample('foot',('Frame','Sash_R'),.98,1.34,.24); S6.root.location=(4.7-.98,Y6,0)
ROW=[S2,S3,S4,S5,S6]
# tape
y0=.020; tp=mat('Tape','f1efe8',.55); ln=mat('Liner','b5322c',.35,0,Coat_Weight=.4); m2=mat('Rubber2','2b2e33',.38,0,Coat_Weight=.25)
S3.add(box('TapeB',.9801,1.339,y0+.0085,y0+.029,.0962,.0984,tp,.0003,1))
def liner(u,v,k):
    x=.9795+.36*u; edge=.984+.075*k+.42*k**5; d=np.clip(edge-x,0,1); R=.016; an=np.minimum(d/R,math.pi*1.15); over=np.clip(d-R*math.pi*1.15,0,1); return np.where(d>0,edge-R*np.sin(an)+over*.96,x),y0+.0089+.0195*v,.0986+np.where(d>0,R*(1-np.cos(an))+over*.20,0)
lo,lf=grid('Liner',140,3,liner,ln); S3.add(lo); [q.data.materials.clear() or q.data.materials.append(m2) for q in(S3.m['Gasket_R_In'],S3.m['Gasket_R_Out'])]
GL=[S3.m[n] for n in('Glass_R_Inner','Glass_R_Outer','Spacer_R','Spacer_Seal_A_R','Spacer_Seal_B_R')]
B={}
def off(o,d,k):
    if o.name not in B: B[o.name]=o.location.copy()
    o.location=B[o.name]+Vector(d)*k
# silicone
def stone():
    """Honed pale marble with soft grey veins."""
    m=mat('Stone','d6d2cb',.24,0,Coat_Weight=.15); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=5; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.62; n.inputs['Distortion'].default_value=1.6; L(g.outputs['Position'],n.inputs['Vector']); c=N('ShaderNodeValToRGB'); e=c.color_ramp.elements; e[0].position=.36; e[0].color=lin('c9c5be'); e[1].position=.62; e[1].color=lin('d9d5ce'); q=e.new(.50); q.color=lin('b3b0ab'); q=e.new(.475); q.color=lin('d8d4cd'); q=e.new(.525); q.color=lin('d8d4cd'); L(n.outputs[0],c.inputs[0]); L(c.outputs[0],bsdf(m).inputs['Base Color']); return m
marble=stone()
S4.add(box('Slab',.50,1.25,-.19,.03,-.092,-.0502,marble,.0025))
sil=mat('Silicone','f4f2ec',.22,0,Subsurface_Weight=.25,Coat_Weight=.5); X0=.552; seg=14; n=420; aa=np.linspace(0,2*math.pi,seg,endpoint=False); uu=np.linspace(0,1,n); BF=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
head=lambda f: lerp(.60,.875,sm((f-90)/26))+.10*sm((f-116)/16)
def bead(f): h=head(f); x=X0+(h-X0)*uu; r=.0050*(1+.03*np.sin(x*260)+.03*np.sin(x*97))*np.clip((h-x)/.006,.05,1)**.5; return np.stack([np.repeat(x[:,None],seg,1),-.0135+r[:,None]*np.cos(aa),-.0490+r[:,None]*np.sin(aa)*.95+.0006],-1).reshape(-1,3).astype(np.float32)
bo=mesh('Bead',bead(0),BF,sil); G=D.objects.new('Gun',None); sc.collection.objects.link(G); noz=mat('Nozzle','e4e2da',.35,0,Subsurface_Weight=.2); tb=mat('Tube','dcdad3',.30,0,Coat_Weight=.4); blk=mat('Cap','15171a',.4)
for o in (lathe('N',[(0,0),(.0030,0),(.0042,.004),(.0092,.072),(.0135,.075),(.0135,.086)],(0,0,0),noz,48),lathe('C',[(.0135,.086),(.019,.088),(.019,.10),(.0235,.101),(.0245,.105),(.0245,.32),(0,.32)],(0,0,0),tb,64),lathe('Cr',[(.0247,.125),(.0250,.125),(.0250,.30),(.0247,.30)],(0,0,0),blk,64)): o.parent=G; S4.x.append(o)
G.rotation_mode='QUATERNION'; G.rotation_quaternion=Vector((.62,-.50,.60)).normalized().to_track_quat('Z','Y'); G.parent=S4.root; S4.add(bo)
# drain
S5.add(box('OutSill',.56,1.09,.193,.44,-.076,-.045,marble,.003)); XD=.825; sg=18; ns=80; ab=np.linspace(0,2*math.pi,sg,endpoint=False); s_=np.linspace(0,1,ns); SF=[(i*sg+j,i*sg+(j+1)%sg,(i+1)*sg+(j+1)%sg,(i+1)*sg+j) for i in range(ns-1) for j in range(sg)]
def stream(t):
    g=eo(.0,.55,t,2); l=s_*g; tt=l*.115; y=.206+.42*tt; z=.0125-4.9*tt**2*.95-.004*l; wx=.0150*(1-.35*l)+.0016*np.sin(l*34-t*26); wz=.0036*(1+.7*l)+.0011*np.sin(l*46-t*31); x=XD+.0028*np.sin(l*16-t*14)*l; e=np.clip((1-s_)*14,.05,1)**.5; r1=(wx*e)[:,None]; r2=(wz*e)[:,None]; return np.stack([x[:,None]+r1*np.cos(ab)*(1+.10*np.sin(3*ab+l[:,None]*30-t*18)),y[:,None]+r2*np.sin(ab),z[:,None]+r2*np.sin(ab)*.5],-1).reshape(-1,3).astype(np.float32)
ws=mesh('Stream',stream(1),SF,wm)
def wfilm(u,v,t): x=.601+.448*u; y=.150+.061*v; return x,y,.0302-(y-.148)*.161+.0018+.0009*np.sin(x*70-t*7)*np.sin(y*160+t*5)+.0006*np.sin(x*190+t*9)
def pool(u,v,t):
    q=np.exp(-((u-.5)/.22)**2); g=ss(.25,1.3,t); w=.03+.17*g; x=XD+(u-.5)*2*w*(1+.10*np.sin(v*9)+.06*np.sin(v*23+1)); y=.206+.05*(1-g)+(.05+.182*g)*v*(1-.25*np.abs(u-.5)*2); return x,y,-.0448+.0018*np.clip(np.minimum((1-v)*8,np.minimum(u,1-u)*14),0,1)**.5*(.55+.45*q)*(1+.35*np.sin(y*120-t*22+np.sin(x*30)*2)+.25*np.sin(x*95+t*6))
f1,fm=grid('Flow',200,16,wfilm,film_mat('FM1')); f2,pl=grid('Pool',220,60,pool,film_mat('FM2','b9bdc2')); rng=np.random.default_rng(6); M=60; ph=rng.random(M); vx=rng.normal(0,.20,M); vy=rng.uniform(-.1,.5,M); vz=rng.uniform(.3,.85,M); rr=rng.uniform(.0007,.0020,M); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bv=np.array([v.co for v in bm.verts]); bf=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); K=len(bv)
def spl(t): q=np.mod(t*1.6+ph,1)*.18; on=t>.42; c=np.stack([XD+vx*q,.255+vy*q,-.042+vz*q-4.9*q*q],1); on=on*(c[:,2]>-.044); return (c[:,None]+bv[None]*(rr*on)[:,None,None]).reshape(-1,3).astype(np.float32)
so=mesh('Splash',spl(0),[[a_+i*K for a_ in f] for i in range(M) for f in bf],wm); S5.add(ws,f1,f2,so)
for o in(ws,f1,f2,so): o.visible_shadow=False
# foot: block and bristles ride with the sash
rng=np.random.default_rng(3); V=[];F=[]
for y in(.0262,.0478):
    for i in range(7600): x=.981+rng.random()*(.020 if i<3600 else .355); yy=y+rng.normal(0,.0017); l=rng.uniform(.0100,.0118); dx,dy=rng.normal(0,.0006,2); w=.0002; k=len(V); V+=[(x-w,yy,.0345),(x+w,yy,.0345),(x+dx,yy+dy,.0345-l)]; F.append((k,k+1,k+2))
br=mesh('Bristles',V,F,mat('Bristle','b4bac4',.6,Sheen_Weight=.5),False); ru=mat('Block','383c42',.42,0,Coat_Weight=.2); BL=[br,box('BlockA',.982,1.010,.0215,.0525,.0428,.076,ru,.0016,3),box('BlockB',.999,1.032,.0215,.0318,.0235,.034,ru,.0012,3),box('BlockC',.999,1.032,.0425,.0525,.0235,.034,ru,.0012,3)]
for o in BL: o.parent=S6.m['Sash_R']; S6.x.append(o)
# ---------- the whole window: casing sawn into four mitred bars, groups for the exploded view ----------
trim=next(o for o in kids(O('Casing')) if o.type=='MESH'); BAR={}
for nme,pl_ in dict(B=(((0,0,0),(-1,0,1)),((W,0,0),(1,0,1))),R=(((W,0,0),(-1,0,-1)),((W,0,H),(-1,0,1))),T=(((W,0,H),(1,0,-1)),((0,0,H),(-1,0,-1))),L=(((0,0,H),(1,0,1)),((0,0,0),(1,0,-1)))).items():
    c=trim.copy(); sc.collection.objects.link(c); c.name='Bar_'+nme; BAR[nme]=c
    for co,no in pl_: cut([c],co,no,CUT)
D.objects.remove(trim)
WR=O('Window'); WIN=[o for o in kids(WR) if o.type=='MESH']; SHU=set(o.name for o in kids(O('Shutter')))
def pick(*pre): return [o for o in WIN if o.name.startswith(pre)]
EX=[]   # object, direction, start, contact
def ex(objs,d,t0,t1): EX.extend((o,Vector(d),t0,t1) for o in objs)
ex([O('Shutter')],(0,1.25,-.10),26,41); ex([O('Shutter_Box'),O('Roller')],(0,.95,.30),27,42); ex([O('Box_Panel')],(0,-.34,.26),30,44)
ex(pick('Jamb_L','Jamb_Cap_L','Jamb_Inner_L','Shutter_Guide_L','Guide_Brush_L','Jamb_Brush_L'),(-.10,0,0),25,36); ex(pick('Jamb_R','Jamb_Cap_R','Jamb_Inner_R','Shutter_Guide_R','Guide_Brush_R','Jamb_Brush_R'),(.10,0,0),25,36); ex(pick('Head'),(0,0,.09),25,36); ex(pick('Sill_Track','Rail_F','Drain_Slot')+[O('Rail_R'),O('Rail_S')],(0,0,-.09),25,36)
ex([O('Sash_S')],(0,.62,0),27,40)
for s,y,t in(('L',.24,28),('R',-.42,30)):
    ex([O('Sash_'+s)],(0,y,0),t,t+13)
    for nm,d in dict(Gasket_X_In=-.17,Glass_X_Inner=.075,Spacer_X=.12,Spacer_Seal_A_X=.11,Spacer_Seal_B_X=.13,Glass_X_Outer=.165,Gasket_X_Out=.21).items(): ex([O(nm.replace('_X','_'+s))],(0,d,0),t-2,t+9)
    ex(pick('Handle_'+s),(0,-.26,0),t+2,t+14); ex(pick('Wheel_'+s,'Wheel_Pin_'+s,'Wheel_Carriage_'+s,'Foot_Brush_'+s),(0,0,-.085),t-2,t+9)
ex(BAR.values(),(0,-.84,0),31,45); BASE={o.name:o.location.copy() for o,*_ in EX}
OPEN=-.45
# ---------- light that travels with the eye ----------
LT={}
for k,o_,e,c,sx,sy in(('Key',(-1.15,-1.45,1.35),50,'fff1e2',.9,.7),('Rim',(1.25,1.55,1.05),84,'cfe0ff',.28,1.7),('Strip',(.1,-.35,1.75),30,'f3f6ff',3.0,.16),('Side',(1.9,-1.1,.35),4,'b9cdea',.18,1.6),('Face',(-1.75,-.40,.30),15,'fbf3e8',.8,.6),('Card',(1.5,-1.95,.10),11,'cddaea',1.3,1.3)): LT[k]=(area(k,(0,0,0),(0,0,-1),e,c,sx,sy),Vector(o_),e,sx,sy)
nofl=D.collections.new('NoFloor'); nofl.objects.link(FLOOR); nofl.collection_objects[0].light_linking.link_state='EXCLUDE'     # the rim must not glare in the floor
for k in('Rim','Card','Side'): LT[k][0].light_linking.receiver_collection=nofl
def light(c,s,g):
    for k,(o,d,e,sx,sy) in LT.items():
        o.location=c+d*s; aim(o,c); o.data.size=sx*s; o.data.size_y=sy*s; o.data.energy=e*s*s*g.get(k,1)*g['all']
    q=FM.node_tree.nodes['C'].inputs; q[0].default_value=c.x; q[1].default_value=c.y; r=FM.node_tree.nodes['R']; r.inputs[1].default_value=.35*s; r.inputs[2].default_value=2.6*s; r.inputs[3].default_value=g['fl']
# ---------- camera: one key per stop; between them a single eased arc that leans back into the dark ----------
def K_(f,foc,dl,dt,lens,fs,s,shift=(.13,0),pl=1.,pshift=-.13,pside=.045,bow=(0,0,0),pd=None,gain=1.,lc=None):
    foc=Vector(foc); return dict(f=f,foc=foc,loc=foc+(Vector(pd or dl)*pl if P else Vector(dl)),tgt=foc+Vector(dt),lens=lens*(.62 if P else 1),fs=fs,s=s,sh=(pside,pshift) if P else shift,bow=Vector(bow),gain=gain,lc=Vector(lc) if lc else foc)
C0=Vector((.82,-.05,.68)); WO=Vector((XW,YW,ZW))
KEY=[K_(0,(.95,-.30,.50),(-.32,-.55,.02),(0,0,0),42,2.8,1.15,(0,0),lc=C0,pshift=0,pside=0),
 K_(22,C0,(-3.18,-4.19,1.28),(-.02,0,-.01),42,4,1.25,(.10,0),pl=.98,pshift=-.10,pside=0,bow=(-.2,-.3,.1),gain=1.5),
 K_(54,(2.0,Y0+.075,.090),(-.50,-.40,.21),(.05,0,.008),58,8,.42,pl=1.2,bow=(-.2,-.55,.30)),
 K_(86,(2.65,Y3+.037,.142),(-.36,-.30,.15),(.012,0,.006),58,10,.34,pl=1.05,bow=(0,-.42,.13)),
 K_(114,(3.42,Y4-.0135,.046),(-.30,-.41,.215),(.01,0,.018),50,8,.40,pl=1.05,bow=(0,-.42,.13)),
 K_(142,(4.08,Y5+.03,.066),(-.22,-.48,.17),(.0,0,.0),54,8,.42,pl=1.05,bow=(0,-.40,.12)),
 K_(172,(4.7,Y6+.036,.054),(-.27,-.23,.085),(.010,0,.004),80,9,.30,pl=1.05,bow=(0,-.42,.13)),
 K_(202,WO+Vector((W+.010,-.014,-.010)),(-.17,-.60,.19),(-.012,0,.03),62,8,.46,pl=1.25,bow=(0,-.75,.22),gain=1.1),
 dict(f=232,foc=WO+Vector((1.02,0,.62)),loc=WO+Vector((.825,-3.9,.30) if P else (1.02,-3.05,.42)),tgt=WO+Vector((.825,0,.42) if P else (1.02,0,.62)),lens=34 if P else 38,fs=5.6,s=1.2,sh=(0,0),bow=Vector((0,-.1,0)),gain=.78,lc=WO+Vector((.82,0,.66)))]
kit.camera(42,4); CAM=kit.CAM; CAM.data.sensor_width=36; CAM.data.sensor_height=36
if P: CAM.data.sensor_fit='VERTICAL'
gl_=lambda a_,b_,k:a_*(b_/a_)**k
def eye(f):
    i=min(max(j for j in range(len(KEY)) if KEY[j]['f']<=f),len(KEY)-2); A,Z=KEY[i],KEY[i+1]; q=(f-A['f'])/(Z['f']-A['f']); k=.025*q+.975*sm(q)
    if i==0: k=1-(1-q)**2.6
    bw=max(0,4*k*(1-k))**1.25; loc=A['loc'].lerp(Z['loc'],k)+Z['bow']*bw; kt=k if i==0 else .025*q+.975*sm(q*1.16); tgt=A['tgt'].lerp(Z['tgt'],kt); foc=A['foc'].lerp(Z['foc'],kt)
    CAM.data.shift_x=lerp(A['sh'][0],Z['sh'][0],k); CAM.data.shift_y=lerp(A['sh'][1],Z['sh'][1],k); CAM.data.dof.aperture_fstop=gl_(A['fs'],Z['fs'],k); look(loc,tgt,foc,gl_(A['lens'],Z['lens'],k))
    s=gl_(A['s'],Z['s'],k)*(1+.35*bw*(0<i<len(KEY)-2)); on=ss(0,13,f); light(A['lc'].lerp(Z['lc'],k),s,dict(all=on*lerp(A['gain'],Z['gain'],k),fl=ss(36,48,f))); SEEN.inputs[1].default_value=on; LIT.inputs[1].default_value=.05*on
def upd(t):
    f=min(t*FPS,N_-1); late=f>=100
    WR.location=(XW,YW,ZW) if late else (0,0,0); wv=f<=49 or f>=175
    for o in WIN: o.hide_render=not wv or (late and o.name in SHU)
    for o,d,t0,t1 in EX: o.location=BASE[o.name]+d*(0 if late else 1.06-.06*ss(0,22,f) if f<=22 else seat(t0,t1,f))
    O('Sash_R').location.x=OPEN if late else 0
    if late: k=(lerp(.12,.019,sm((f-178)/20)) if f<203 else .019*seat(203,208,f))/.085; BAR['B'].location=BASE['Bar_B']+Vector((-.085,0,0))*k+Vector((-.0003,0,0)); BAR['R'].location=BASE['Bar_R']+Vector((0,0,.085))*k+Vector((0,0,.0003))
    rv=f<=203; [s.show(rv) for s in ROW]; FLOOR.hide_render=f<36
    if rv:
        off(S2.m['Sash_L'],(0,0,.20),seat(37,50,f)); off(S2.m['Sash_S'],(0,0,.27),seat(35,48,f)); off(S2.m['Sash_R'],(0,0,.13),seat(39,52,f))
        lf(.10+.63*ss(62,84,f)+.60*ss(88,95,f)); lo.hide_render=f>=96; g=lerp(.17,.085,ss(66,83,f)) if f<89 else .085*seat(89,98,f)
        for o in GL: off(o,(0,0,1),g)
        q=lerp(1.,.62,ss(66,83,f)) if f<92 else .62*seat(92,102,f); off(S3.m['Gasket_R_In'],(0,-.022,.075),q); off(S3.m['Gasket_R_Out'],(0,.022,.075),q)
        bo.data.vertices.foreach_set('co',bead(f).ravel()); bo.data.update(); G.location=(head(f),-.0165,-.0455)
        tw=(f-124)/25; ws.data.vertices.foreach_set('co',stream(max(0,tw)).ravel()); ws.data.update(); ws.hide_render=tw<=0; f2.hide_render=tw<.25; so.data.vertices.foreach_set('co',spl(tw).ravel()); so.data.update(); fm(tw); pl(tw)
        off(S6.m['Sash_R'],(0,0,1),lerp(.085,.019,sm((f-150)/19)) if f<175 else .019*seat(175,185,f))
    eye(f)
# ---------- labels ----------
def at(o,x,y,z): bpy.context.view_layer.update(); c=[o.matrix_world@Vector(q) for q in o.bound_box]; f=lambda i,k:lerp(min(p[i] for p in c),max(p[i] for p in c),k); return Vector((f(0,x),f(1,y),f(2,z)))
def loc_(s,p): bpy.context.view_layer.update(); return s.root.matrix_world@Vector(p)
LABS=dict(apart=dict(frame=lambda:at(O('Jamb_L'),.5,0,.35),sash=lambda:at(O('Stile_R_R'),.5,0,.25),glass=lambda:at(O('Glass_R_Inner'),.45,.5,.45),rubber=lambda:at(O('Gasket_R_In'),.01,.5,.7),shutter=lambda:at(O('Slat_04_Body'),.92,.5,.5),box=lambda:at(O('Box_Top'),.7,0,.9)),
 section=dict(chamber=lambda:loc_(S2,(.62,.037,.087)),rail=lambda:loc_(S2,(.62,.037,.036))),tape=dict(tape=lambda:loc_(S3,(.985,.037,.0984)),rubber=lambda:at(S3.m['Gasket_R_In'],0,.5,.25),glass=lambda:at(S3.m['Glass_R_Inner'],0,.5,.10)),
 silicone=dict(bead=lambda:loc_(S4,(head(114)-.03,-.0175,-.047))),drain=dict(slot=lambda:loc_(S5,(XD,.2105,.0125))),foot=dict(block=lambda:at(BL[1],0,.3,.5),brush=lambda:S6.m['Sash_R'].matrix_world@Vector((.984,.0262,.0265))),corner=dict(mitre=lambda:WO+Vector((W+.022,-.0145,-.022))),whole=dict(sash=lambda:at(O('Stile_R_R'),.5,0,.55)))
if os.environ.get('LAB') or '--lab' in a:
    o={}
    for s,f in STOP.items(): upd(f/FPS); bpy.context.view_layer.update(); o[s]={k:project(v())[:2] for k,v in LABS[s].items()}
    d=os.environ.get('OUT') or HERE; os.makedirs(d,exist_ok=True); json.dump(o,open(os.path.join(d,f'labels_{shot}.json'),'w'),indent=1); print('LAB',json.dumps(o),flush=True)
else: run(shot,N_/FPS,upd)
