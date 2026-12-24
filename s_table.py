# Samples on the dining table, the flat behind them: 05 glass unit, 06 ordinary section leaking, 08 the good section, 09 rubber and tape, 12 sash foot
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; kit.start(); import apt; from kit import *
a=sys.argv[sys.argv.index('--')+1:]; shot=a[0]; sc=kit.sc; W,H=1.65,1.4; apt.remember(); D=bpy.data
RUB=D.materials['MAT_Rubber_Gasket']; b=bsdf(RUB); b.inputs['Base Color'].default_value=lin('121316'); b.inputs['Roughness'].default_value=.45; wm=water()
NOSHUT=('Shutter','Shutter_Box','Box_Panel','Roller','Casing')
def igu(x0,x1,z0,z1,y,gap,t=.004,name='IGU'):
    g=D.materials['MAT_Glass']; e=D.materials.get('GlassEdge') or mat('GlassEdge','3f8f7c',.06,0,Transmission_Weight=.7,IOR=1.5,Coat_Weight=.5); out=[]
    for i,yy in enumerate((y,y+t+gap)):
        o=box(f'{name}_p{i}',x0,x1,yy,yy+t,z0,z1,g,.0004,2); o.data.materials.append(e)
        for p in o.data.polygons:
            if abs(p.normal.y)<.5: p.material_index=1
        out.append(o)
    sp=D.materials['MAT_Glass_Spacer']; w=.009
    for n,(a0,a1,c0,c1) in dict(b=(x0+.004,x1-.004,z0+.005,z0+.005+w),l=(x0+.004,x0+.004+w,z0+.005,z1-.004),r=(x1-.004-w,x1-.004,z0+.005,z1-.004)).items(): out.append(box(f'{name}_s{n}',a0,a1,y+t+.0004,y+t+gap-.0004,c0,c1,sp,.0004,2))
    out.append(box(f'{name}_seal',x0+.002,x1-.002,y+t,y+t+gap,z0+.0005,z0+.005,RUB)); return out
def sawn():
    """Freshly sawn aluminium: bright, with fine blade lines."""
    m=mat('Cut_Alu','f4f2ee',.34,.65); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; g=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(.5,0,0); mp.inputs['Scale'].default_value=(1,40,2600); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=3; L(g.outputs['Position'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0002; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],bsdf(m).inputs['Normal']); return m
def section(x,groups=('Frame','Sash_L','Sash_R','Sash_S')):
    cut([o for g in groups for o in kids(O(g))],(x,0,0),(-1,0,0),sawn())
    for o in list(sc.objects):
        if o.name.startswith('Glass_') and not o.hide_render:
            e=mat('CutGlass'+o.name,'3f8f7c',.06,0,Transmission_Weight=.6,Coat_Weight=1.); o.data.materials.append(e)
            for p in o.data.polygons:
                if p.normal.x<-.9: p.material_index=len(o.data.materials)-1
def shorten(x1):
    """Samples are short: saw the far end off too."""
    cut([o for g in('Frame','Sash_R','Sash_L','Sash_S') for o in kids(O(g))],(x1,0,0),(1,0,0),D.materials['Cut_Alu'])
def low(z1): cut([o for g in('Frame','Sash_R','Sash_L','Sash_S') for o in kids(O(g))],(0,0,z1),(0,0,1),D.materials['Cut_Alu'])
def shift(objs,d):
    base=[(o,o.location.copy()) for o in objs]
    def f(k):
        for o,l in base: o.location=l+Vector(d)*k
    return f
def lights(c,s,key=1.,rim=1.,warm='ffeeda',cold='cfe0ff'):
    c=Vector(c); area('Key',c+Vector((-1.2,-1.5,1.5))*s,c,20*s*s*key,warm,1.1*s,.8*s); area('Rim',c+Vector((1.5,1.4,1.1))*s,c,46*s*s*rim,cold,.4*s,1.5*s); area('Top',c+Vector((.2,-.1,1.9))*s,c,10*s*s*key,'fff6ea',1.8*s,.3*s)
if shot=='05':   # the glass unit: quiet, but not the way in
    hide('Window'); igu(-.22,.22,.0015,.50,0,.020,.005); lights((0,0,.25),.6,.8,1.6); camera(52,2.4); pads=[box(f'Pad{i}',x-.02,x+.02,-.006,.036,0,.0015,RUB) for i,x in enumerate((-.17,.17))]
    apt.table_set((0,0,0),-14,'storm'); air=airmat('Air','ffd9a8',1.4,.6,.55); rng=np.random.default_rng(3); P=[]
    for i in range(70):
        s=np.linspace(0,1,90); an=rng.uniform(-.24,.24); y=.62-1.3*s; up=rng.uniform(.0,.10); side=rng.normal(0,1); z=.06+.42*rng.random()*np.exp(-((y-.40)/.3)**2)+up; k=np.exp(-((y)/.20)**2); x=an*(1-k)+(.30+.03*abs(side))*np.sign(an+1e-3)*k; P.append(np.stack([x,y,z],1))
    tubes('Round',P,.00038,air,6); mset(air,OP=.30); parts=[o for o in sc.objects if o.name.startswith('IGU')]
    def upd(t): mset(air,T=t); k=eio(-1,5.6,t); look(v3((-.62,-1.02,.42),(-.36,-.98,.36),k),v3((.02,0,.24),(.03,0,.235),k),(-.12,-.02,.3))
    run('05',4.8,upd)
if shot=='06':   # an ordinary section, badly joined
    hide('Window'); g=mat('RawAlu','c4c6c8',.36,.85); nt=g.node_tree; sw=sawn(); E={k:D.objects.new('E'+k,None) for k in 'XZ'}; [sc.collection.objects.link(o) for o in E.values()]
    for axis in 'XZ':
        for i,(y0,y1,h) in enumerate(((0,.006,.052),(.024,.028,.040),(.048,.052,.040),(.072,.078,.058),(.0008,.0772,.012))):
            if axis=='X': o=box(f'S{i}',0,.62,y0,y1,0,h,g,.0008,2); bpy.context.view_layer.update(); cut([o],(0,0,0),(-1,0,1),sw)
            else: o=box(f'J{i}',0,h,y0,y1,0,.42,g,.0008,2); bpy.context.view_layer.update(); cut([o],(0,0,0),(1,0,-1),sw)
            o.parent=E[axis]
    igu(.055,.62,.050,.42,.026,.020,.005,'Com'); E['Z'].location=(-.0080,.0025,.0078); E['Z'].rotation_euler=(0,math.radians(-1.3),0); lights((.05,0,.08),.45,1.,1.5,warm='ffe0ba'); camera(62,2.8); tf=-.034
    apt.table_set((.12,.0,tf),-30,'storm'); wd=mat('Blk','a57a4c',.6); [box(f'Prop{i}',x-.02,x+.02,.004,.072,tf,-.0002,wd,.0015) for i,x in enumerate((.09,.52))]
    seed=np.random.default_rng(2); DR=[]; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=24,v_segments=16,radius=1); me=D.meshes.new('Dr'); bm.to_mesh(me); bm.free(); me.shade_smooth()
    for i in range(30): q=seed.uniform(.002,.055); o=ob(f'd{i}',me if i==0 else me.copy(),wm); o.visible_shadow=False; DR.append((o,q,seed.random()*1.8,seed.uniform(.0014,.0036),seed.uniform(-.004,.004)))
    def pud(u,v,t): r=(.020+.085*ss(-.4,6.6,t))*(1+.12*np.sin(u*2*np.pi*3+1)+.08*np.sin(u*2*np.pi*5+2.4)); r=r*v; an=u*2*np.pi; return .012+r*np.cos(an)*1.35,-.020+r*np.sin(an)*.8,tf+.0002+.0021*np.sqrt(np.clip(1-v**6,0,1))
    po,pu=grid('Puddle',160,24,pud,film_mat()); po.visible_shadow=False
    air=airmat('AirBad','ffb48c',1.2,.5,.8); rng=np.random.default_rng(9); P=[]
    for i in range(22): s=np.linspace(0,1,60); q=rng.uniform(.004,.05); sp=rng.normal(0,.9,2); y=.34-.72*s; w=np.clip(np.abs(y-.035)-.045,0,1); P.append(np.stack([q-.003+sp[0]*w*.28-w*.10,y,q+.002+np.abs(sp[1])*w*.28+w*.12],1))
    tubes('Leak',P,.00026,air,6); mset(air,OP=.30)
    def upd(t):
        mset(air,T=t); pu(t)
        for o,q,p,r,j in DR:
            u=((t+p)%1.8)/1.8; gr=min(1,u*3); f=max(0,u-.35); z=max(tf+.002,q-f**2*.9*q*8-(f>.45)*(f-.45)*.35); o.scale=(r*gr,r*gr*.7,r*gr*1.25); o.location=(q+j-.001,-.0014,z)
        k=eio(-1,7.4,t); look(v3((.26,-.60,.26),(.17,-.46,.17),k),v3((.11,.02,.06),(.055,.0,.035),k),(.03,0,.03))
    run('06',6.8,upd,{'joint':(.012,-.002,.018)})
if shot=='08':   # the good section, turned slowly
    hide(*NOSHUT); section(.62); shorten(1.12); low(.42); O('Sash_S').location.x=0; lights((.85,.08,.16),.7,1.,1.3); apt.table_set((.87,.05,-.003),-12,'day'); camera(50,2.8); air=airmat('Air','a9d4ff',1.5,.5,.75); rng=np.random.default_rng(4); P=[]
    for i in range(70):
        s=np.linspace(0,1,100); e=np.exp(2.3*s); y=.23+rng.uniform(0,.04)+.9*np.exp(-3.6*s); x0=.87+rng.uniform(-.2,.2); z0=rng.uniform(.03,.36); P.append(np.stack([x0+(x0-.87)*e*.12,y+.3*np.clip(s-.62,0,1)**1.5,z0+(z0-.05)*e*.12],1))
    tubes('Deflect',P,.00055,air,6); mset(air,OP=.34)
    def upd(t): mset(air,T=t); k=eio(-.6,6.8,t); an=lerp(math.radians(-64),math.radians(-30),k); R=lerp(1.02,.92,k); c=Vector((.84,.05,.15)); look((c.x+R*math.sin(an),c.y-R*math.cos(an),lerp(.42,.33,k)),c,(.63,.0,.12))
    run('08',6.0,upd)
if shot=='09':   # tape, glass, rubber
    hide(*NOSHUT); hide('Sash_L','Sash_S'); section(.98); shorten(1.40); low(.36); lights((1.0,.03,.10),.32,.9,1.4); apt.table_set((1.18,.05,-.003),-20,'day'); camera(100,3.5)
    gi=O('Gasket_R_In'); go=O('Gasket_R_Out'); gl=[O(n) for n in('Glass_R_Inner','Glass_R_Outer','Spacer_R','Spacer_Seal_A_R','Spacer_Seal_B_R')]; m2=mat('Rubber2','17181b',.42,0,Coat_Weight=.2); [o.data.materials.clear() or o.data.materials.append(m2) for o in(gi,go)]
    y0=.020; tp=mat('Tape','f1efe8',.55); ln=mat('Liner','b5322c',.35,0,Coat_Weight=.4); box('TapeB',.9801,1.399,y0+.0095,y0+.028,.0965,.0982,tp,.0002,1)
    def liner(u,v,t):
        k=cl((t-.0)/2.4); x=.9795+.42*u; edge=.984+.075*k+.42*k**5; d=np.clip(edge-x,0,1); R=.016; an=np.minimum(d/R,math.pi*1.15); over=np.clip(d-R*math.pi*1.15,0,1); return np.where(d>0,edge+R*np.sin(an)*(-1)+over*.96,x),y0+.0097+.0181*v,.0984+np.where(d>0,R*(1-np.cos(an))+over*.20,0)
    _,lf=grid('Liner',140,3,liner,ln); g1=shift([gi],(0,-.012,.075)); g2=shift([go],(0,.012,.075)); g3=shift(gl,(0,0,.17))
    def upd(t): lf(t); g3(1-eo(2.0,3.4,t)); g1(1-eo(3.0,4.0,t,4)); g2(1-eo(3.2,4.2,t,4)); k=eio(-1,6.0,t); look(v3((.70,-.22,.27),(.735,-.17,.205),k),v3((1.0,.034,.115),(.995,.034,.103),k),(.981,.034,.100))
    _z=lambda o:sum((o.matrix_world@Vector(c)).z for c in o.bound_box)/8
    run('09',5.2,upd,{'tape':(.981,.034,.098),'rub':lambda t:(.980,.047,_z(go))})
if shot=='12':   # block and brushes under the sash
    hide(*NOSHUT); hide('Sash_L','Sash_S'); section(.98); shorten(1.42); low(.34); lights((1.02,.03,.07),.32,.9,1.4); area('Under',(.80,-.10,-.0),(1.02,.03,.06),1.4,'ffdcb4',.08); apt.table_set((1.18,.05,-.003),-20,'day'); camera(90,3.2); lift=shift([O('Sash_R')],(0,0,.075)); rng=np.random.default_rng(3); V=[];F=[]
    for y in(.0262,.0478):
        for i in range(5200): x=.981+rng.random()*.42; yy=y+rng.normal(0,.0017); l=rng.uniform(.0065,.0085); dx,dy=rng.normal(0,.0006,2); w=.00016; k=len(V); V+=[(x-w,yy,.0345),(x+w,yy,.0345),(x+dx,yy+dy,.0345-l)]; F.append((k,k+1,k+2))
    bo=mesh('Bristles',V,F,mat('Bristle','8f939c',.6,Sheen_Weight=.5),False); ru=mat('Block','17181b',.46,0,Coat_Weight=.15); B=[bo,box('BlockA',.982,1.010,.0215,.0525,.0428,.076,ru,.0016,3),box('BlockB',.982,1.018,.0215,.0318,.0235,.034,ru,.0012,3),box('BlockC',.982,1.018,.0425,.0525,.0235,.034,ru,.0012,3)]
    [setattr(o,'parent',O('Sash_R')) for o in B]
    def upd(t): lift(1-eio(1.6,3.3,t)); k=eio(-1,5.6,t); look(v3((.74,-.17,.075),(.76,-.17,.115),k),v3((1.0,.036,.094),(1.0,.036,.052),ss(1.5,3.4,t)),(.983,.034,lerp(.105,.034,eio(1.6,3.3,t))))
    run('12',4.8,upd,{'foot':lambda t:tuple(B[3].matrix_world@Vector((.982,.0475,.028))),'brush':lambda t:tuple(bo.matrix_world@Vector((1.05,.0262,.030)))})
