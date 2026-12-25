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
    def reach(x,t): u=(x-.10)/1.36; return .36*(.06+.94*ss(-.7,2.3,t))*(.62+.25*np.sin(u*9+.7)+.14*np.sin(u*23+2)+.08*np.sin(u*47))
    w=2*math.pi/PER
    def film(u,v,t):
        x=x0+(x1-x0)*u; y=-(np.clip(reach(x,9. if loop else t),0,.1705))*v; q=w*t*2 if loop else t*6
        h=.0052*np.clip((1-v)*7,0,1)**.5*np.clip(np.minimum(u,1-u)*30,0,1)**.5*(1+.14*np.sin(v*18-q+3*np.sin(u*9))); return x,y,-.0478+h
    fo,fm=grid('Film',460,80,film,film_mat(tint='b3b6b8')); fo.visible_shadow=False
    xs=np.array([.33,.415,.52,.62,.735,.83,.93,1.04,1.17]); wd=np.array([.010,.006,.012,.007,.011,.006,.010,.008,.011]); ts_=np.linspace(-.5,4,226)
    tp=np.array([next((q for q in ts_ if reach(x,q)>=.168),99.)+.45 for x in xs]); ln=np.array([.030,.022,.034,.024,.033,.020,.030,.026,.032])
    if loop: tp=np.zeros(9)-3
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
    dark=emit('Dark','000000',0); mesh('DarkBack',[(-.012,.046,-.012),(.16,.046,-.012),(.16,.046,.16),(-.012,.046,.16)],[(0,1,2,3)],dark,False)
    mesh('DarkBack2',[(-.052,-.0006,-.0495),(-.030,-.0006,-.0495),(.004,-.0006,-.014),(.004,-.0006,.012),(-.014,-.0006,.004),(-.052,-.0006,-.030)],[(0,1,2,3,4,5)],dark,False)
    # water that finds the way: threads down the face, beads around the joint
    X=[(-.0365,.0036,.0),(-.0225,.0024,.4),(-.0075,.0031,.8),(.0065,.0021,1.3)]; G=[]
    for i,(x,w_,ph) in enumerate(X):
        def f(u,v,t,x=x,w_=w_,ph=ph,i=i):
            z1=x+.0045 if x<0 else .0045; z=z1+(-.0475-z1)*v; an=(u-.5)*np.pi; pul=1+.28*np.sin(v*11-t*7+ph*5)+.16*np.sin(v*23-t*11+ph); e=np.clip(v*9,.05,1)**.5
            foot=1+1.6*np.clip((v-.88)/.12,0,1)**2; return x+w_*foot*e*np.sin(an)*(.85+.15*pul)+.0011*np.sin(v*7+ph*4+t*1.1),-.0143-.0017*np.cos(an)*pul*e,z
        o,g=grid(f'Thread{i}',18,60,f,wm); o.visible_shadow=False; G.append(g)
    rng=np.random.default_rng(12); me=ball('Bead',20); B=[]
    for i in range(46):
        q=rng.uniform(-.047,.040); off=rng.normal(0,.010); r=rng.uniform(.0006,.0022); x=q+off*.7; z=q-off*.7-.001; y=-.0146 if (x<0 or z<0) else -.0003
        if x>.05 or z<-.047: continue
        o=ob(f'b{i}',me if i==0 else me.copy(),wm); o.visible_shadow=False; mv=rng.random()<.35 and y<-.01; B.append((o,x,y,z,r,rng.random()*2,mv,rng.uniform(.8,1.4)))
    air=airmat('AirBad','ffb48c',1.5,.5,.8); P=[]
    for i in range(34):
        s=np.linspace(0,1,70); q=rng.uniform(-.044,.042); d=rng.normal(0,.5,2); y=.035-.25*s; k=np.clip(-(y+.016),0,1); P.append(np.stack([q+(d[0]*.55-.10)*k+.012*np.sin(s*5+i)*k*4,y,q+.0015+(np.abs(d[1])*.6+.10)*k+.010*np.sin(s*4+i*2)*k*4],1))
    tubes('Leak',P,.00022,air,6)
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
    S=apt.build('storm'); O('Sash_R').location.x=0; out=storm_out(); fl=flash([5.2+17/25],.8); S['a1'][0]=1.55; S['a2'][0]=1.35
    wat=sill_water(-.045,1.46); bad=bad_corner(); moon=S['moon']
    K=[(area('K2',(.1,-1.1,.75),(.8,-.1,-.05),1,'bcd4ff',1.3,.8),7.,10,40),(area('K3',(1.9,.05,.30),(.8,-.12,-.05),1,'ffc48a',.14),7.,10,40),(area('G1',(.42,-.42,.40),(0,0,0),1,'ffd9ae',.30,.22),2.6,50,84),(area('G2',(-.10,-.34,.16),(0,0,0),1,'c6dcff',.05,.22),.55,50,84)]
    J=Vector((.0165,0,.0165)); d_=cam(26,2.6,.0006); k0=eio(-.8,6.0,5.2)
    def st(f,loc,tgt,foc,lens,fs,sh=0): l,q=Vector(loc),Vector(tgt); return f,q,(l-q).normalized(),(l-q).length,Vector(foc),lens,fs,sh
    def st2(f,dr,dist,tgt,foc,lens,fs,sh=0): return f,Vector(tgt),Vector(dr).normalized(),dist,Vector(foc),lens,fs,sh
    if not TALL: ST=[st(0,v3((1.95,-4.55,.34),(1.45,-3.75,.36),k0),v3((.52,0,.06),(.78,0,.24),k0),(.84,-.1,.4),26,2.6),st(46,(1.22,-.602,.112),(.77,-.127,-.053),(.79,-.165,-.05),58,3.4),st2(88,(.46,-.86,.30),.31,(.016,-.01,.001),(-.004,-.012,-.002),60,11)]
    else: ST=[st(0,(.86,-4.35,.12),(.86,0,.12),(.84,-.1,.4),33,2.6,-.125),st(46,(1.10,-.72,.21),(.72,-.16,-.105),(.75,-.165,-.05),56,3.6),st2(88,(.34,-.90,.30),.42,(-.002,-.01,-.030),(-.004,-.012,-.002),60,11)]
    DIP=-.16
    def path(f):
        if f>=88:
            _,q,n,L,fo,le,fs,sh=ST[2]; x=cl((f-88)/15); k=x**2.4; e=six(x*1.45); P=Vector((J.x,.040,J.z)); L2=L*(.012/L)**k; t_=q.lerp(P,e); n2=n.lerp(Vector((.03,-1,.02)),e).normalized(); return t_+n2*L2,t_,fo.lerp(J,e),le,fs*(L/L2)**1.3,sh
        A,B=(ST[0],ST[1]) if f<=46 else (ST[1],ST[2]); k=six((f-A[0])/(B[0]-A[0])); t_=A[1].lerp(B[1],k); L=math.exp(lerp(math.log(A[3]),math.log(B[3]),k)); n=A[2].lerp(B[2],k).normalized(); loc=t_+n*L
        if f<=46: loc.z+=DIP*4*k*(1-k)
        return loc,t_,A[4].lerp(B[4],k),math.exp(lerp(math.log(A[5]),math.log(B[5]),k)),math.exp(lerp(math.log(A[6]),math.log(B[6]),k)),lerp(A[7],B[7],k)
    ex0=sc.view_settings.exposure
    def upd(t):
        f=t*25; T=5.2+t; S['upd'](T); out(T); fl(T); wat(1.0+t); bad(1+t,.42*ss(56,80,f)*(1-ss(93,100,f))); moon.data.energy=lerp(1100,420,ss(6,40,f))
        for o,e,f0,f1 in K: o.data.energy=e*ss(f0,f1,f)
        loc,tg,fo,le,fs,sh=path(f); look(loc,tg,fo,le); d_.shift_y=sh; d_.dof.aperture_fstop=min(fs,900); sc.view_settings.exposure=ex0-14*ss(99,103.4,f)
        if f>=103.9: sc.view_settings.exposure=-32
    finish(upd,{'water':(46,{'sill':(.73,-.165,-.047)}),'gap':(88,{'joint':(-.016,-.015,-.016)})})
# ---------- c / calm: the locked camera of the closing ----------
if base in('c','calm'):
    day=base=='calm'; S=apt.build('day' if day else 'storm',gust=0 if day else 1.); O('Sash_L').location.x=0; hide('P_modern_ceiling_lamp_01')
    cam(34 if TALL else 38,4.0); L_,T_=((.825,-3.9,.30),(.825,0,.42)) if TALL else ((1.02,-3.05,.42),(1.02,0,.62)); TE=1.9
    if day:
        gl=mat('TeaGlass','ffffff',.02,0,Transmission_Weight=1.,IOR=1.45); tea=mat('Tea','7a2c08',.05,0,Transmission_Weight=.75,IOR=1.33); c=(.36,-.105,-.048); lathe('Saucer',[(0,0),(.045,.002),(.062,.010),(.060,.012),(.044,.005),(0,.004)],c,mat('SaucerM','eee9df',.2,Coat_Weight=.5)); g=lathe('Glass',[(0,.007),(.024,.008),(.027,.03),(.024,.055),(.031,.088),(.0295,.088),(.0222,.055),(.025,.03),(.022,.011),(0,.010)],c,gl); g.visible_shadow=False; tt=lathe('TeaIn',[(0,.0105),(.0218,.0115),(.0246,.03),(.0219,.055),(.0262,.074),(0,.074)],c,tea); tt.visible_shadow=False; out=lambda t:None
    else: out=storm_out(1700,.30,1.6); area('Warm',(-.6,-3.6,1.6),(.6,-.4,.2),34,'ffcf9a',1.6,spec=.2)
    def upd(t):
        q=1. if day else cl(t*25/47); op=1-q; O('Sash_R').location.x=-.45*op; g=op**.85 if op>0 else 0
        if not day: S['a1'][0]=.95*g; S['a2'][0]=1.45*g
        S['upd'](TE if day else TE-1.88+t); out(t+3); look(L_,T_,(W/2,0,.6))
    finish(upd,{})
# ---------- cb / cg: ordinary against ours, one locked frame ----------
if base in('cb','cg'):
    bad_=base=='cb'; S=apt.build('storm',gust=1.); O('Sash_R').location.x=0; out=storm_out(1700,.30,1.6); hide('P_modern_ceiling_lamp_01'); cam(24,4.5); w0=2*math.pi/PER; pap=mat('Paper','efe9dc',.8); lp=O('LampP').data; lp.energy=95 if bad_ else 190; area('Warm',(-.6,-3.8,1.5),(.7,-.4,-.2),24 if bad_ else 40,'ffcf9a' if not bad_ else 'e9dcc8',1.6,spec=.2)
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
            an=u*2*np.pi; r=(1+.16*np.sin(an*3+1)+.10*np.sin(an*5+2.4)+.05*np.sin(an*9+.6))*v; x=.80+.78*r*np.cos(an); y=-.40+.33*r*np.sin(an); rp=sum(np.exp(-((x-c)**2+(y+.176)**2)/.02)*np.sin(np.hypot(x-c,y+.176)*150-2*w0*t+i) for i,c in enumerate((.33,.62,.93,1.17))); return x,y,FZ+.0008+.0030*np.sqrt(np.clip(1-v**8,0,1))+.0005*rp*(1-v**4)
        po,pud=grid('Puddle',220,60,pd,film_mat('PudM','9aa0a4',14)); po.visible_shadow=False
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
