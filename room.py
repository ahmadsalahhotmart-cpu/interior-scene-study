# The flat, for the scroll film: a (storm, water, gap, into the dark), c (the good sash slides shut), calm (morning), cb / cg (ordinary against ours)
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.environ.get('F2') or HERE)
import kit; kit.start(); import apt; from kit import *
a=sys.argv[sys.argv.index('--')+1:]; shot=a[0]; TALL=shot.endswith('P'); base=shot[:-1] if TALL else shot; sc=kit.sc; W,H=1.65,1.4; FZ=-.92; D=bpy.data
sc.render.resolution_x,sc.render.resolution_y=(900,1600) if TALL else (1600,900)
wm=water(); bsdf(wm).inputs['Roughness'].default_value=.01
N={'a':105,'c':48,'calm':1,'cb':48,'cg':48}[base]; PER=48/25
def cam(lens,f=2.8,clip=.005):
    camera(lens,f); d=kit.CAM.data; d.clip_start=clip; d.sensor_width=d.sensor_height=36; d.sensor_fit='VERTICAL' if TALL else 'HORIZONTAL'; return d
def six(x): x=cl(x); return x*x*x*(x*(6*x-15)+10)
vs=lambda a_,b_,x:(lambda q:q*q*(3-2*q))(np.clip((x-a_)/(b_-a_),0,1))
def ball(name='Drop',seg=24):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=16,radius=1); me=D.meshes.new(name); bm.to_mesh(me); bm.free(); me.shade_smooth(); return me
# ---------- water on the marble: a creeping sheet, hanging threads, falling drops ----------
def sill_water(x0=.10,x1=1.46,loop=False):
    T1=2.3 if loop else 3.6
    def reach(x,t): u=(x-.10)/1.36; return .36*(.06+.94*ss(-.7,T1,t))*np.maximum(.03,.52+.32*np.sin(u*9+.7)+.18*np.sin(u*23+2)+.10*np.sin(u*47)+.035*np.sin(u*121+1))
    w=2*math.pi/PER
    def film(u,v,t):
        v=1-(1-v)**2.4; x=x0+(x1-x0)*u; rc_=np.clip(reach(x,9. if loop else t),0,.1705); y=-rc_*v; q=w*t*2 if loop else t*5; e=np.clip((1-v)*rc_/.0042,0,1)   # a rounded lip a few millimetres wide, then nearly flat
        h=.0023*np.sqrt(e*(2-e))*np.clip(np.minimum(u,1-u)*30,0,1)**.5*(1+.10*np.sin(v*14-q+3*np.sin(u*9))); return x,y,-.0478+h
    fl_=film_mat(tint='cdd2d4'); next(q for q in fl_.node_tree.nodes if q.type=='LAYER_WEIGHT').inputs[0].default_value=.20; lm=film_mat('LensM','dde1e3',30); fo,fm=grid('Film',460,80,film,fl_); fo.visible_shadow=False
    xs=np.array([.33,.415,.52,.62,.735,.83,.93,1.04,1.17]); wd=np.array([.010,.006,.012,.007,.011,.006,.010,.008,.011]); ts_=np.linspace(-.5,4,226)
    tp=np.array([next((q for q in ts_ if reach(x,q)>=.168),99.)+.45 for x in xs]); ln=np.array([.030,.022,.034,.024,.033,.020,.030,.026,.032])
    if loop: tp=np.where(tp<50,-3.,99.)
    r1=np.random.default_rng(21); bl=ball('Lens',18); k=0   # loose beads the sheet has not reached
    for i in range(400):
        x=r1.uniform(x0+.03,x1); y=r1.uniform(.02,.163); rr=.0011+.0050*r1.random()**2.6
        if float(reach(x,9.))<y-rr-.004 and k<85: o=ob(f'Lens{k}',bl if k==0 else bl.copy(),lm); o.scale=(rr*r1.uniform(.9,1.3),rr,rr*.42); o.location=(x,-y,-.0479); o.visible_shadow=False; k+=1
    def riv(i):
        def f(u,v,t):
            g=ss(tp[i]-.5,tp[i]+.15,t); an=(u-.5)*np.pi; ww=wd[i]*(.75+.25*np.cos(v*5+i)+.45*vs(.7,.95,v))*np.sqrt(np.clip(1.02-v**9,0,1)); wob=np.sin(v*6+i+(w*t if loop else t*2))
            return xs[i]+ww*np.sin(an)+.002*wob,-.1705-(.0045+.0035*vs(.65,.95,v))*np.cos(an)*np.sqrt(np.clip(1.0-v**9,0,1))*g,-.0445-ln[i]*g*v
        o,g=grid(f'Riv{i}',22,44,f,wm); o.visible_shadow=False; return g
    R=[riv(i) for i in range(len(xs))]; me=ball(); B=[ob(f'Drop{i}',me if i==0 else me.copy(),wm) for i in range(len(xs))]
    def upd(t):
        fm(t); [q(t) for q in R]
        for i,o in enumerate(B):
            o.visible_shadow=False; z0=-.0445-ln[i]; P_=PER if loop else 1.05+.09*i; q=np.mod(t+i*.37,P_) if loop else (np.mod(t-tp[i],P_) if t>tp[i] else -1); r=wd[i]*.62
            if q<0: o.scale=(0,0,0); continue
            if q<.45: g=ss(0,.45,q); o.scale=(r*g,r*g,r*g*(1+.5*g)); o.location=(xs[i],-.1755,z0-.004-.007*g)
            else: d=q-.45; st=min(.5,d*2.2); z=z0-.013-4.9*d*d; k=0 if z<FZ+.01 else 1; o.scale=(k*r*(1-.25*st),k*r*(1-.25*st),k*r*(1.15+st)); o.location=(xs[i],-.1755,z)
    return upd
# ---------- the badly made corner: our own window's lower left mitre, cut open and left uneven ----------
def bad_corner(h=.0029):
    raw=mat('RawCut','b7b2a9',.42,.75); C=Vector((1.425,0,1.425))
    def plane_(s):   # both saw lines meet far away at the opposite corner, so only this corner stands open
        p=Vector((-s*h*.7071,0,s*h*.7071)); d=(C-p).normalized(); n=Vector((d.z,0,-d.x)); return p,(n if s>0 else -n)
    pa,na=plane_(1); pb,nb=plane_(-1); ct=O('Casing_Trim'); c2=ct.copy(); c2.data=ct.data.copy(); c2.name='Casing_Trim_B'; sc.collection.objects.link(c2)
    up=[ct,O('Jamb_L'),O('Jamb_Inner_L')]; lo=[c2,O('Sill_Track')]; O('Jamb_Cap_L0').hide_render=True; O('Jamb_Cap_L0').hide_viewport=True
    cut(up,pa,na,raw); cut(lo,pb,nb,raw)
    for o,s in [(o,1) for o in up[:2]]+[(o,-1) for o in lo]:   # nobody sawed this straight: the outer end gapes, one side stands proud
        p,n=(pa,na) if s>0 else (pb,nb)
        for v in o.data.vertices:
            if v.co.x<.06 and v.co.z<.06 and abs((v.co-p).dot(n))<2e-5:
                q=cl((.045-v.co.x)/.095)
                if s>0: v.co.z+=.0052*q*q; v.co.y-=.0022*q
                else: v.co.x+=.0034*q
        o.data.update()
    dark=emit('Dark','000000',0); mesh('DarkBack',[(-.012,.030,-.012),(.044,.030,-.012),(.044,.030,.044),(-.012,.030,.044)],[(0,1,2,3)],dark,False)
    mesh('DarkBack2',[(-.052,-.0006,-.0495),(-.030,-.0006,-.0495),(.004,-.0006,-.014),(.004,-.0006,.012),(-.014,-.0006,.004),(-.052,-.0006,-.030)],[(0,1,2,3,4,5)],dark,False)
    from mathutils.bvhtree import BVHTree
    trees=[]
    for o in up+lo:
        bm=bmesh.new(); bm.from_mesh(o.data); trees.append(BVHTree.FromBMesh(bm)); bm.free()
    def face(x,z):
        h_=[q[0].y for q in (tr.ray_cast(Vector((x,-.08,z)),Vector((0,1,0)),.2) for tr in trees) if q[0] is not None]; return min(min(h_) if h_ else -.0145,.004)
    # water that finds the way: threads down the face, beads around the joint
    X=[(-.0365,.0036,.0),(-.0225,.0024,.4),(-.0075,.0031,.8),(.0065,.0021,1.3)]; G=[]
    for i,(x,w_,ph) in enumerate(X):
        z1=x-.0035 if x<0 else -.0015; yb=np.array([face(x,z1+(-.0475-z1)*q) for q in np.linspace(0,1,60)]); yb=np.minimum(yb,np.convolve(np.pad(yb,3,'edge'),np.ones(7)/7,'valid'))[:,None]
        def f(u,v,t,x=x,w_=w_,ph=ph,i=i,z1=z1,yb=yb):
            z=z1+(-.0475-z1)*v; an=(u-.5)*np.pi; pul=1+.28*np.sin(v*11-t*7+ph*5)+.16*np.sin(v*23-t*11+ph); e=np.clip(v*9,.05,1)**.5
            foot=1+1.6*np.clip((v-.88)/.12,0,1)**2; return x+w_*foot*e*np.sin(an)*(.85+.15*pul)+.0011*np.sin(v*7+ph*4+t*1.1),yb+.0003-.0017*np.cos(an)*pul*e,z
        o,g=grid(f'Thread{i}',18,60,f,wm); o.visible_shadow=False; G.append(g)
    rng=np.random.default_rng(12); me=ball('Bead',20); B=[]
    for i in range(46):
        q=rng.uniform(-.047,.040); off=abs(rng.normal(0,.010)); off=off+.0065 if rng.random()<.62 else -off-.0100; r=rng.uniform(.0006,.0022); x=q+off*.7; z=q-off*.7-.001
        if x>.05 or z<-.046 or x<-.049 or z>.05: continue
        y=face(x,z)
        o=ob(f'b{i}',me if i==0 else me.copy(),wm); o.visible_shadow=False; mv=rng.random()<.35 and off>0 and z<-.004; B.append((o,x,y,z,r,rng.random()*2,mv,rng.uniform(.8,1.4)))
    air=airmat('AirBad','ffc7a0',1.3,.26,.8); P=[]
    for i in range(16):   # draught: leaves the joint together, bends up and into the room
        s=np.linspace(0,1,90); q=rng.uniform(-.044,.040); d=rng.normal(0,.5,2); y=.004-.20*s; k=np.clip(-(y+.006),0,1)**1.7*3.2; P.append(np.stack([q+.0005+(d[0]*.30-.30)*k+.010*np.sin(s*6+i)*k*3,y,q+.0012+(d[1]*.22+.42)*k+.008*np.sin(s*5+i*2)*k*3],1))
    tubes('Leak',P,.00013,air,6)
    def upd(t,op):
        mset(air,T=t,OP=op); [g(t) for g in G]
        for o,x,y,z,r,ph,mv,sq in B:
            zz=z; k=1
            if mv: u=((t+ph)%2.)/2; k=min(1,u*4)*(1-ss(.94,1,u)); zz=z-ss(.35,1,u)*max(0,z+.046)
            o.scale=(r*k,r*.62*k,r*sq*k); o.location=(x,y,zz)
    return upd
def flash(ts,amp=1.):
    f=area('Flash',(W/2+1.0,3.0,2.0),(W/2,-1.2,-.4),0,'cfe0ff',2.4); n=sc.world.node_tree.nodes; s0=n['Seen'].inputs[1].default_value; ce=next(q for q in D.materials['CityM'].node_tree.nodes if q.type=='EMISSION'); c0=ce.inputs[1].default_value
    def g(t):
        k=0
        for t0 in ts:
            d=t-t0
            if 0<=d<.6: k=max(k,amp*(1 if d<.06 else .25 if d<.12 else .85*math.exp(-(d-.12)*7)))
        f.data.energy=2600*k; n['Seen'].inputs[1].default_value=s0*(1+7*k); ce.inputs[1].default_value=c0*(1+2.2*k)
    return g
def storm_out(nr=1500,op=.32,s=1.7):
    _,dr=drops('Beads',1500,.07,W-.07,.12,1.09,.100,.0009,.0062,wm,3); _,rn=rain(nr,-1.2,3.2,.5,4,-.6,2.2,rainmat(op,s=s)); return lambda t:(dr(t),rn(t))
def finish(upd,anch=None):
    """LAB=1: where the labels sit at each stop; otherwise render."""
    if os.environ.get('LAB'):
        o={}
        for st,(f,pts) in (anch or {}).items(): upd(f/25); o[st]={k:project(p)[:2] for k,p in pts.items()}
        p=os.environ.get('OUT',HERE); os.makedirs(p,exist_ok=True); json.dump(o,open(os.path.join(p,f'labels_{shot}.json'),'w')); print('LAB',shot,o,flush=True); return
    run(shot,N/25,upd)
# ---------- a: one take ----------
if base=='a':
    S=apt.build('storm'); O('Sash_R').location.x=0; out=storm_out(2100,.50,2.3); sc.world.node_tree.nodes['Seen'].inputs[1].default_value*=1.5; fl=flash([5.2+17/25],.8); S['a1'][0]=1.9; S['a2'][0]=2.05
    wat=sill_water(-.045,1.46); bad=bad_corner(); moon=S['moon']; moon.visible_glossy=False
    K=[(area('K2',(.1,-1.1,.75),(.8,-.1,-.05),1,'d6e2ff',1.3,.8,spec=0),12.,10,40),(area('K2s',(.35,-1.5,.95),(.75,-.1,-.05),1,'ffd2a0',1.1,.06),1.3,10,40),(area('K3',(1.9,.05,.30),(.8,-.12,-.05),1,'ffc48a',.14),7.,10,40),(area('G1',(.42,-.42,.40),(0,0,0),1,'ffd9ae',.30,.22),2.6,50,84),(area('G2',(-.10,-.34,.16),(0,0,0),1,'c6dcff',.05,.22),.55,50,84)]
    J=Vector((.0165,0,.0165)); d_=cam(26,2.6,.0006); k0=eio(-.8,6.0,5.2)
    def st(f,loc,tgt,foc,lens,fs,sh=0): l,q=Vector(loc),Vector(tgt); return f,q,(l-q).normalized(),(l-q).length,Vector(foc),lens,fs,sh
    def st2(f,dr,dist,tgt,foc,lens,fs,sh=0): return f,Vector(tgt),Vector(dr).normalized(),dist,Vector(foc),lens,fs,sh
    if not TALL: ST=[st(0,(1.80,-4.45,.35),(.50,0,.12),(.84,-.1,.4),26,2.6),st(46,(1.20,-.63,.165),(.84,-.12,.024),(.87,-.168,-.05),38,5.0),st2(88,(.46,-.86,.30),.31,(.016,-.01,.001),(-.004,-.012,-.002),60,11)]
    else: hide('P_modern_coffee_table_02','P_wooden_bowl_01','Rug'); hide(*[f'B{i}{k}' for i in range(3) for k in 'absp']); ST=[st(0,(.86,-4.35,.12),(.86,0,.12),(.84,-.1,.4),31,2.6,-.155),st(46,(1.10,-.66,.22),(.84,-.15,-.015),(.88,-.168,-.05),40,5.0),st2(88,(.34,-.90,.30),.42,(-.002,-.01,-.030),(-.004,-.012,-.002),60,11)]
    DIP=-.16
    def path(f):
        if f>=88:
            _,q,n,L,fo,le,fs,sh=ST[2]; x=cl((f-88)/15); k=x**2.4; e=six(x*1.45); P=Vector((J.x,.040,J.z)); L2=L*(.012/L)**k; t_=q.lerp(P,e); n2=n.lerp(Vector((.03,-1,.02)),e).normalized(); return t_+n2*L2,t_,fo.lerp(J,e),le,fs*(L/L2)**1.3,sh
        A,B=(ST[0],ST[1]) if f<=46 else (ST[1],ST[2]); x=(f-A[0])/(B[0]-A[0]); k=.65*six(x)+.35*ss(0,1,x); t_=A[1].lerp(B[1],k); L=math.exp(lerp(math.log(A[3]),math.log(B[3]),k)); n=A[2].lerp(B[2],k).normalized(); loc=t_+n*L
        if f<=46: loc.z+=DIP*4*k*(1-k)
        else: loc=t_+n*L*(1+.9*(4*k*(1-k))**1.5)   # drift back while passing along the sill, so the picture never rushes
        return loc,t_,A[4].lerp(B[4],k),math.exp(lerp(math.log(A[5]),math.log(B[5]),k)),math.exp(lerp(math.log(A[6]),math.log(B[6]),k)),lerp(A[7],B[7],k)
    ex0=sc.view_settings.exposure
    def upd(t):
        f=t*25; T=5.2+t; S['upd'](T); out(T); fl(T); wat(1.0+t); bad(1+t,.26*ss(56,80,f)*(1-ss(93,100,f))); moon.data.energy=lerp(1100,240,ss(6,40,f))
        for o,e,f0,f1 in K: o.data.energy=e*ss(f0,f1,f)
        loc,tg,fo,le,fs,sh=path(f); look(loc,tg,fo,le); d_.shift_y=sh; d_.dof.aperture_fstop=min(fs,900); sc.view_settings.exposure=ex0-14*ss(99,103.4,f)
        if f>=103.9: sc.view_settings.exposure=-32
    finish(upd,{'water':(46,{'sill':(.90,-.150,-.046)}),'gap':(88,{'joint':(-.016,-.015,-.016)})})
# ---------- c / calm: the locked camera of the closing ----------
if base in('c','calm'):
    day=base=='calm'; S=apt.build('day' if day else 'storm',gust=0 if day else 1.); O('Sash_L').location.x=0; hide('P_modern_ceiling_lamp_01')
    cam(34 if TALL else 38,4.0); L_,T_=((.825,-3.9,.30),(.825,0,.42)) if TALL else ((1.02,-3.05,.42),(1.02,0,.62)); TE=1.9
    if day:
        gl=mat('TeaGlass','ffffff',.02,0,Transmission_Weight=1.,IOR=1.45); tea=mat('Tea','a8480f',.05,0,Transmission_Weight=.85,IOR=1.33); c=(.36,-.105,-.048); lathe('Saucer',[(0,0),(.045,.002),(.062,.010),(.060,.012),(.044,.005),(0,.004)],c,mat('SaucerM','eee9df',.2,Coat_Weight=.5)); g=lathe('Glass',[(0,.007),(.024,.008),(.027,.03),(.024,.055),(.031,.088),(.0295,.088),(.0222,.055),(.025,.03),(.022,.011),(0,.010)],c,gl); g.visible_shadow=False; tt=lathe('TeaIn',[(0,.0105),(.0218,.0115),(.0246,.03),(.0219,.055),(.0262,.074),(0,.074)],c,tea); tt.visible_shadow=False; out=lambda t:None; vw=sc.view_settings; vw.exposure-=.42; O('Bounce').data.color=lin('ffeed8')[:3]; O('Bounce').data.energy*=.75
        im=D.images['Skyline']; w_,h_=im.size; px=np.empty(w_*h_*4,np.float32); im.pixels.foreach_get(px); px=px.reshape(h_,w_,4)
        for q in range(3): px[...,q]=px[...,q]*.70+(1.,.94,.84)[q]*.30   # morning haze, soft with distance
        i2=bpy.data.images.new('SkylineSoft',w_,h_); i2.pixels.foreach_set(px.ravel()); i2.pack(); next(q for q in D.materials['SkyM'].node_tree.nodes if q.type=='TEX_IMAGE').image=i2; O('Skyline').location.x+=2.7
        sl=D.lights.new('SunIn','SPOT'); sl.energy=3800; sl.color=lin('ffc98a')[:3]; sl.shadow_soft_size=.006; sl.spot_size=math.radians(40); sl.spot_blend=.2; so=D.objects.new('SunIn',sl); sc.collection.objects.link(so); so.location=(-1.7,-4.7,1.55); aim(so,(1.75,-.1,.50)); so.visible_glossy=False; bpy.context.view_layer.update(); Mx=so.matrix_world.copy(); gb=mat('Gobo','000000',1.)
        for i,(x0,x1,y0,y1) in enumerate(((-.6,.6,.115,.6),(-.6,.6,-.6,-.115),(-.6,-.085,-.12,.12),(.085,.6,-.12,.12),(-.006,.006,-.12,.12),(-.09,.09,.030,.040))): o=mesh(f'Gobo{i}',[Mx@Vector((x,y,-1.)) for x,y in((x0,y0),(x1,y0),(x1,y1),(x0,y1))],[(0,1,2,3)],gb,False); o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False
    else: out=storm_out(1700,.30,1.6); area('Warm',(-.6,-3.6,1.6),(.6,-.4,.2),26,'ffd6a8',1.6,spec=.2); sm=rainmat(.30,s=1.5); _,sp=rain(120,1.12,1.62,-.75,.12,-.06,1.12,sm,speed=6.,ln=.10,w=.0009,wind=(-1.6,-4.5),seed=5); smx=next(q for q in sm.node_tree.nodes if q.type=='MIX_SHADER')
    def upd(t):
        q=1. if day else cl(t*25/47); op=1-q; O('Sash_R').location.x=-.45*op; g=op**.85 if op>0 else 0
        if not day: S['a1'][0]=.95*g; S['a2'][0]=1.55*g; sp(t+3); smx.inputs[0].default_value=.20*op
        S['upd'](TE if day else TE-1.88+t); out(t+3); look(L_,T_,(W/2,0,.6))
    finish(upd,{})
# ---------- cb / cg: ordinary against ours, one locked frame ----------
if base in('cb','cg'):
    bad_=base=='cb'; S=apt.build('storm',gust=1.); O('Sash_R').location.x=0; out=storm_out(1700,.30,1.6); hide('P_modern_ceiling_lamp_01','Rug','P_modern_coffee_table_02','P_wooden_bowl_01'); hide(*[f'B{i}{k}' for i in range(3) for k in 'absp']); cam(24,4.5); w0=2*math.pi/PER; pap=mat('Paper','efe9dc',.8); lp=O('LampP').data; lp.energy=95 if bad_ else 190; area('Warm',(-.6,-3.8,1.5),(.7,-.4,-.2),24 if bad_ else 40,'ffcf9a' if not bad_ else 'e9dcc8',1.6,spec=.2)
    def cur(x0,x1,side,seed,A,n=9):   # the flat's curtains again, but every motion repeats after 48 frames
        o=O('Curtain'+str(seed)); u,v=np.meshgrid(np.linspace(0,1,260),np.linspace(0,1,70))
        def f(t):
            th=w0*t; w=(1-v)**1.7; k=n*2*math.pi; q=k*u+1.3*np.sin(5.1*u+seed*3)+.7*np.sin(2.4*(1-v)+seed+u*4); x=x0+(x1-x0)*u+.012*np.sin(k*u*2+1)*(.4+.6*(1-v)); y=-.15+(.030+.020*np.sin(7*u+seed))*np.tanh(1.7*np.sin(q))*(.6+.55*(1-v))+.006*np.sin(2*q+v*9); z=1.655-(1-v)*(1.655-FZ-.015)
            g=A*(.80+.16*math.sin(th+seed)+.07*math.sin(2*th+seed*2)); inn=u if side>0 else 1-u; y=y-g*w*(.24+.68*inn)*(1+.25*np.sin(4.5*v-th+u*3))-A*.02*w*np.sin(2*th+u*9+v*6); x=x+side*g*w*.12*inn; z=z+g*w*w*.12*inn
            o.data.vertices.foreach_set('co',np.stack([x,y,z],-1).astype(np.float32).ravel()); o.data.update()
        return f
    C=[cur(-.68,-.06,1,1.,1.15 if bad_ else 0),cur(W+.06,W+.68,-1,2.2,1.3 if bad_ else 0)]; wat=pud=None; tab=(-1.72,-.95,FZ+.549); PG=[]
    if bad_:
        wat=sill_water(loop=True)
        def pd(u,v,t):
            an=u*2*np.pi; r=(1+.20*np.sin(an*3+1)+.13*np.sin(an*5+2.4)+.08*np.sin(an*9+.6)+.05*np.sin(an*17+2))*v; x=.80+.78*r*np.cos(an); y=-.40+.33*r*np.sin(an); rp=sum(np.exp(-((x-c)**2+(y+.176)**2)/.02)*np.sin(np.hypot(x-c,y+.176)*150-2*w0*t+i) for i,c in enumerate((.33,.62,.93,1.17))); return x,y,FZ+.0008+.0030*np.sqrt(np.clip(1-v**8,0,1))+.0005*rp*(1-v**4)
        pm=film_mat('PudM','8d8a86',14); next(q for q in pm.node_tree.nodes if q.type=='LAYER_WEIGHT').inputs[0].default_value=.16; po,pud=grid('Puddle',220,60,pd,pm); po.visible_shadow=False; r2=np.random.default_rng(5); bl=ball('Spat',16)
        for i in range(60):
            an=r2.uniform(0,6.283); rr=1.08+abs(r2.normal(0,.22)); q=r2.uniform(.004,.020)*(1.3-.5*min(1.4,rr)); y=-.40+.36*rr*math.sin(an)
            if y<-.03: o=ob(f'Spat{i}',bl if i==0 else bl.copy(),pm); o.scale=(q*1.2,q,.0022); o.location=(.80+.84*rr*math.cos(an),y,FZ+.0008); o.visible_shadow=False
        for i,(x,y,z,r) in enumerate(((-.62,-1.05,FZ,.5),(-.15,-1.42,FZ,2.1),(1.62,-1.22,FZ,1.1),(1.05,-1.30,FZ,3.4),(-1.05,-1.55,FZ,.1))): PG.append((x,y,z+.004,r,1))
    else:
        for i in range(5): PG.append((tab[0]+.10,tab[1]-.135,tab[2]+.0012*i,.12+.03*(i%3),0))
    pgs=[]
    for i,(x,y,z,r,m) in enumerate(PG):
        def f(u,v_,t,m=m,i=i): b=vs(.45,1,v_)*m; return (u-.5)*.21*(1 if m else .7),(v_-.5)*.297*(1 if m else .7),b*(.030+.018*np.sin(w0*t+i*1.7)+.006*np.sin(2*w0*t+i+u*3))+m*.002*np.sin(u*9+i)
        o,g=grid(f'Page{i}',12,16,f,pap); o.location=(x,y,z); o.rotation_euler.z=r; pgs.append(g)
    def upd(t):
        [f(t) for f in C]; out(t+3); [g(t) for g in pgs]
        if bad_: wat(t); pud(t)
        look((.50,-4.15,.46),(.50,0,.10),(W/2,-.2,.3))
    finish(upd,{})
