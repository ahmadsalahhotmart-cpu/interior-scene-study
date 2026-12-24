# The flat itself: 01 storm, 02 water on the marble, 11 the drains from outside, 10 silicone, 16 calm evening
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; kit.start(); import apt; from kit import *
a=sys.argv[sys.argv.index('--')+1:]; shot=a[0]; sc=kit.sc; W,H=1.65,1.4; FZ=-.92; wm=water()
def lightning(S,ts):
    f=area('Flash',(W/2+1.0,3.0,2.0),(W/2,-1.2,-.4),0,'cfe0ff',2.4); n=sc.world.node_tree.nodes; s0=n['Seen'].inputs[1].default_value; ce=next(q for q in bpy.data.materials['CityM'].node_tree.nodes if q.type=='EMISSION'); c0=ce.inputs[1].default_value
    def g(t):
        k=0
        for t0 in ts:
            d=t-t0
            if 0<=d<.6: k=max(k,(1 if d<.06 else .25 if d<.12 else .85*math.exp(-(d-.12)*7)))
        f.data.energy=2600*k; n['Seen'].inputs[1].default_value=s0*(1+7*k); ce.inputs[1].default_value=c0*(1+2.2*k)
    return g
if shot=='01':
    S=apt.build('storm'); O('Sash_R').location.x=0; _,dr=drops('Beads',1500,.07,W-.07,.12,1.09,.100,.0009,.0062,wm,3); _,rn=rain(1500,-1.2,3.2,.5,4,-.6,2.2,rainmat(.32,s=1.7)); fl=lightning(S,[1.15,3.6]); camera(26,2.6); S['a1'][0]=1.55; S['a2'][0]=1.35; pap=mat('Paper','efe9dc',.8); rng=np.random.default_rng(8); PP=[]
    for i in range(6):
        c0=Vector((.62+rng.uniform(-.35,.3),-2.75+rng.uniform(-.25,.25),FZ+.37)); v=Vector((rng.uniform(-.5,.5),-rng.uniform(.35,.75),rng.uniform(.55,1.05))); ph=rng.random()*6; t0=.25+.28*i
        def f(u,v_,t,ph=ph,t0=t0): q=ss(t0,t0+.5,t); return (u-.5)*.21,(v_-.5)*.297,.030*q*np.sin(u*3.2+t*7+ph)*np.cos(v_*2.6-t*5+ph)
        o,g=grid(f'Page{i}',12,14,f,pap); PP.append((o,g,c0,v,ph,t0))
    def pages(t):
        for o,g,c0,v,ph,t0 in PP:
            q=max(0,t-t0); g(t); o.location=c0+Vector((v.x*q+.12*math.sin(q*3+ph)*min(1,q),v.y*q,v.z*q-.42*q*q*.55+.05*math.sin(q*5+ph)*min(1,q))); o.location.z=max(FZ+.03,o.location.z); o.rotation_euler=(1.1*math.sin(q*2.2+ph)*min(1,q*2),.9*math.sin(q*2.9+ph*2)*min(1,q*2),ph+q*1.6)
    def upd(t): S['upd'](t); dr(t); rn(t); fl(t); pages(t); k=eio(-.8,6.0,t); look(v3((1.95,-4.55,.34),(1.45,-3.75,.36),k),v3((.52,0,.06),(.78,0,.24),k),(.84,-.1,.4))
    run('01',5.2,upd)
if shot=='02':
    S=apt.build('storm'); _,dr=drops('Beads',900,.07,W-.07,.12,1.09,.100,.0009,.006,wm,3); area('K2',(.2,-.9,.55),(.8,-.1,-.05),5,'bcd4ff',.5,.25); area('K3',(1.9,.05,.30),(.8,-.12,-.05),7,'ffc48a',.14); camera(58,3.2); S['moon'].data.energy=300; wm.node_tree.nodes; bsdf(wm).inputs['Roughness'].default_value=.01
    def reach(x,t): u=(x-.10)/1.36; return .36*(.06+.94*ss(-.7,2.3,t))*(.62+.25*np.sin(u*9+.7)+.14*np.sin(u*23+2)+.08*np.sin(u*47))
    def film(u,v,t):
        x=.10+1.36*u; y=-(np.clip(reach(x,t),0,.1705))*v; h=.0052*np.clip((1-v)*7,0,1)**.5*np.clip(np.minimum(u,1-u)*30,0,1)**.5*(1+.14*np.sin(v*18-t*6+3*np.sin(u*9))); return x,y,-.0478+h
    fo,fm=grid('Film',420,80,film,film_mat(tint='b3b6b8')); fo.visible_shadow=False
    xs=np.array([.33,.415,.52,.62,.735,.83,.93,1.04,1.17]); wd=np.array([.010,.006,.012,.007,.011,.006,.010,.008,.011]); ts_=np.linspace(-.5,4,226); tp=np.array([next((q for q in ts_ if reach(x,q)>=.168),99.)+.45 for x in xs]); ln=np.array([.030,.022,.034,.024,.033,.020,.030,.026,.032]); vs=lambda a,b,x:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
    def riv(i):
        def f(u,v,t):
            g=ss(tp[i]-.5,tp[i]+.15,t); an=(u-.5)*np.pi; w=wd[i]*(.75+.25*np.cos(v*5+i)+.45*vs(.7,.95,v))*np.sqrt(np.clip(1.02-v**9,0,1)); return xs[i]+w*np.sin(an)+.002*np.sin(v*6+i+t*2),-.1705-(.0045+.0035*vs(.65,.95,v))*np.cos(an)*np.sqrt(np.clip(1.0-v**9,0,1))*g,-.0445-ln[i]*g*v
        o,g=grid(f'Riv{i}',22,44,f,wm); o.visible_shadow=False; return g
    R=[riv(i) for i in range(len(xs))]; bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=1); me=bpy.data.meshes.new('Drop'); bm.to_mesh(me); bm.free(); me.shade_smooth(); D=[ob(f'Drop{i}',me if i==0 else me.copy(),wm) for i in range(len(xs))]
    def upd(t):
        S['upd'](t); dr(t); fm(t); [q(t) for q in R]
        for i,o in enumerate(D):
            o.visible_shadow=False; z0=-.0445-ln[i]; P_=1.05+.09*i; q=np.mod(t-tp[i],P_) if t>tp[i] else -1; r=wd[i]*.62
            if q<0: o.scale=(0,0,0); continue
            if q<.45: g=ss(0,.45,q); o.scale=(r*g,r*g,r*g*(1+.5*g)); o.location=(xs[i],-.1755,z0-.004-.007*g)
            else: d=q-.45; st=min(.5,d*2.2); o.scale=(r*(1-.25*st),r*(1-.25*st),r*(1.15+st)); o.location=(xs[i],-.1755,z0-.013-4.9*d*d)
        k=eio(-.6,4.0,t); look(v3((1.44,-.62,.20),(1.20,-.60,.085),k),v3((.76,-.10,-.03),(.74,-.13,-.055),k),(.80,-.16,-.05))
    run('02',3.4,upd)
if shot=='11':   # outside in the rain, a warm room behind the glass
    S=apt.build('storm',gust=0); st=pbr('OutStone','marble_01',2.0,coord='World',bump=.2,rough=.35,val=.8,sat=.4); box('OutSill',-.12,W+.12,.19,.44,-.075,-.045,st,.004); fac=pbr('Facade','painted_plaster_wall',.9,tint='c9b79c',coord='World',bump=1.2)
    for n,b in dict(L=(-3,-.012,-3,3),R=(W+.012,4.5,-3,3),T=(-.012,W+.012,H+.012,3),B=(-.012,W+.012,-3,-.075)).items(): box('Fac'+n,b[0],b[1],.30,.34,b[2],b[3],fac)
    area('Out',(1.2,1.9,.9),(.8,.2,0),9,'c9dcff',.8,.4); area('Low',(-.5,.9,.35),(.6,.2,0),3,'ffd9ac',.5); S['moon'].data.energy=26; point('In',(.8,-1.3,.7),170,'ffc98c',.2); sc.view_settings.exposure=.1; camera(46,3.2)
    rng=np.random.default_rng(6); xs=[.345,.825,1.305]; seg=18; n=90; aa=np.linspace(0,2*math.pi,seg,endpoint=False); s_=np.linspace(0,1,n); F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
    def stream(i,t):
        g=eo(.05+i*.22,.85+i*.22,t,2); l=s_*g; tt=l*.115; y=.200+.55*tt; z=.0125-4.9*tt**2*.95-.004*l; wx=.0135*(1-.35*l)+.0016*np.sin(l*34-t*26+i); wz=.0036*(1+.7*l)+.0011*np.sin(l*46-t*31+i*2); x=xs[i]+.0028*np.sin(l*16-t*14+i)*l; e=np.clip((1-s_)*14,.05,1)**.5; r1=(wx*e)[:,None]; r2=(wz*e)[:,None]; return np.stack([x[:,None]+r1*np.cos(aa)*(1+.10*np.sin(3*aa+l[:,None]*30-t*18)),y[:,None]+r2*np.sin(aa),z[:,None]+r2*np.sin(aa)*.5],-1).reshape(-1,3).astype(np.float32)
    ws=[mesh(f'st{i}',stream(i,1),F,wm) for i in range(3)]
    def film(u,v,t): x=.05+1.55*u; y=.150+.061*v; return x,y,.0302-(y-.148)*.161+.0018+.0009*np.sin(x*70-t*7)*np.sin(y*160+t*5)+.0006*np.sin(x*190+t*9)
    def pool(u,v,t):
        x=-.10+1.85*u; q=sum(np.exp(-((x-c)/.13)**2) for c in xs); y=.205+(.2345)*v; return x,y,-.0448+.0016*np.clip((1-v)*20,0,1)**.5*(.55+.45*q)*(1+.35*np.sin(y*120-t*22+np.sin(x*30)*2)+.25*np.sin(x*95+t*6))
    f1,fm=grid('Flow',420,16,film,film_mat('FM1')); f2,pl=grid('Pool',460,60,pool,film_mat('FM2','b9bdc2')); _,rn=rain(1100,-.5,2.3,.12,1.5,-.4,1.2,rainmat(.22,s=.8),wind=(.3,-1.0),w=.0010); _,dr=drops('Beads',800,.07,W-.07,.12,1.09,.100,.001,.006,wm,3)
    M=170; bx=rng.integers(0,3,M); ph=rng.random(M); vx=rng.normal(0,.20,M); vy=rng.uniform(-.1,.55,M); vz=rng.uniform(.3,.95,M); rr=rng.uniform(.0008,.0024,M); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); bv=np.array([v.co for v in bm.verts]); bf=[[v.index for v in f.verts] for f in bm.faces]; bm.free(); K=len(bv)
    def spl(t): q=np.mod(t*1.6+ph,1)*.2; on=(t>.5+bx*.22); c=np.stack([np.array(xs)[bx]+vx*q,.262+vy*q,-.042+vz*q-4.9*q*q],1); on=on*(c[:,2]>-.046); return (c[:,None]+bv[None]*(rr*on)[:,None,None]).reshape(-1,3).astype(np.float32)
    so=mesh('Splash',spl(0),[[a_+i*K for a_ in f] for i in range(M) for f in bf],wm)
    for o in ws+[f1,f2,so]: o.visible_shadow=False
    def upd(t):
        for i,o in enumerate(ws): o.data.vertices.foreach_set('co',stream(i,t+.6).ravel()); o.data.update()
        so.data.vertices.foreach_set('co',spl(t+.6).ravel()); so.data.update(); fm(t); pl(t); rn(t); dr(t); k=eio(-1,5.6,t); look(v3((-.14,.98,.30),(.04,.90,.17),k),v3((.74,.20,.02),(.76,.20,-.01),k),(.45,.21,.0))
    run('11',4.2,upd,{'drain':(xs[1],.205,.012)})
if shot=='10':   # the bead goes on where frame meets marble
    import tech
    S=apt.build('day',curtains=False); area('KeyT',(-.2,-1.1,.8),(.8,0,-.03),7,'fff0dc',.5,spec=.8); area('Bd',(1.3,-.55,.18),(.8,0,-.04),2.2,'dfe8ff',.4,.06); camera(36,3.2); sil=mat('Silicone','f4f2ec',.22,0,Subsurface_Weight=.25,Coat_Weight=.5); X0,X1=.25,1.12; seg=14; n=520; aa=np.linspace(0,2*math.pi,seg,endpoint=False); u=np.linspace(0,1,n); F=[(i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j) for i in range(n-1) for j in range(seg)]
    head=lambda t: lerp(.62,.86,eio(-.8,5.0,t))
    def bead(t): h=head(t); x=X0+(h-X0)*u; r=.0046*(1+.03*np.sin(x*260)+.03*np.sin(x*97))*np.clip((h-x)/.006,.05,1)**.5; return np.stack([np.repeat(x[:,None],seg,1),-.0125+r[:,None]*np.cos(aa),-.0478+r[:,None]*np.sin(aa)*.95+.0008],-1).reshape(-1,3).astype(np.float32)
    bo=mesh('Bead',bead(0),F,sil); G=bpy.data.objects.new('Gun',None); sc.collection.objects.link(G); noz=mat('Nozzle','e4e2da',.35,0,Subsurface_Weight=.2); tb=mat('Tube','e9e7e1',.30,0,Coat_Weight=.4); st=mat('GunS','8d9094',.32,1.); blk=mat('GunK','141518',.5); red=mat('Lab','a5302a',.4)
    P=[lathe('N',[(0,0),(.0032,0),(.0044,.004),(.0098,.075),(.0135,.078),(.0135,.086)],(0,0,0),noz,48),lathe('C',[(.0135,.086),(.019,.088),(.019,.10),(.0235,.101),(.0245,.105),(.0245,.32),(0,.32)],(0,0,0),tb,64),lathe('B',[(.0247,.135),(.0247,.215)],(0,0,0),red,64),lathe('Cr',[(.0265,.10),(.0275,.10),(.0275,.112),(.0265,.112)],(0,0,0),st,64),lathe('Cr2',[(0,.322),(.0275,.322),(.0275,.336),(0,.336)],(0,0,0),st,64),cyl('Rodg',(0,0,.44),.004,.26,'Z',st,16)]
    for q in (0,math.pi): P.append(cyl('Bar',(.0285*math.cos(q),.0285*math.sin(q),.215),.0024,.235,'Z',st,12))
    for o in P: o.parent=G
    d=Vector((.52,-.66,.54)).normalized(); G.rotation_mode='QUATERNION'; G.rotation_quaternion=d.to_track_quat('Z','Y'); T=tech.Tech((.80,-.52,FZ-.20),180)
    def upd(t):
        S['upd'](t); bo.data.vertices.foreach_set('co',bead(t).ravel()); bo.data.update(); h=head(t); tip=Vector((h,-.0155,-.0445)); G.location=tip; T.loc.x=.80+(h-.74)*.9; T.rig.location.x=T.loc.x; T.relax(t); T.turn('spine03',(1,0,0),16); T.turn('spine02',(1,0,0),10); T.head(tip)
        sd=d.cross(Vector((0,0,1))).normalized(); up=sd.cross(d).normalized()   # hand wraps the cartridge from above
        c=tip+d*.165; T.arm('R',c+up*.052+sd*.075-d*.0,(1.75,-.95,-.05),palm=-up*.9-sd*.45,fingers=-sd*.85-up*.35-d*.25); T.curl('R',(.30,.42,.46,.50,.54)); T.arm('L',tip+d*.40-up*.02-sd*.06,(.45,-1.0,-.1),palm=sd*.9+up*.2,fingers=(up*.2-d*.9)); T.curl('L',.62); T.face(t)
        k=eio(-1,5.6,t); c_=.74+.5*(h-.74); look((c_-.30+.04*k,-.34,.13-.02*k),(c_+.055,-.05,.012),(h-.010,-.014,-.047))
    run('10',4.8,upd)
if shot=='16':   # same flat, same storm, nothing moves
    import tech
    S=apt.build('storm',gust=.02); O('Sash_L').location.x=0; _,dr=drops('Beads',1200,.07,W-.07,.12,1.09,.100,.0009,.0055,wm,3); _,rn=rain(1300,-1.2,3.2,.5,4,-.6,2.2,rainmat(.28,s=1.5)); fl=lightning(S,[2.6]); area('Warm',(-.6,-3.6,1.6),(.6,-.4,.2),30,'ffcf9a',1.6,spec=.2)
    gl=mat('TeaGlass','ffffff',.02,0,Transmission_Weight=1.,IOR=1.45); tea=mat('Tea','7a2c08',.05,0,Transmission_Weight=.75,IOR=1.33); c=(.52,-3.05,FZ+.352); lathe('Saucer',[(0,0),(.045,.002),(.062,.010),(.060,.012),(.044,.005),(0,.004)],c,mat('SaucerM','eee9df',.2,Coat_Weight=.5)); g=lathe('Glass',[(0,.007),(.024,.008),(.027,.03),(.024,.055),(.031,.088),(.0295,.088),(.0222,.055),(.025,.03),(.022,.011),(0,.010)],c,gl); g.visible_shadow=False; tt=lathe('TeaIn',[(0,.0105),(.0218,.0115),(.0246,.03),(.0219,.055),(.0262,.074),(0,.074)],c,tea); tt.visible_shadow=False
    T=tech.Tech((1.80,-1.10,FZ),-20); camera(34,2.4); tech.only(T,area('KeyT',(.7,-2.9,1.35),(1.8,-1.1,.75),70,'ffe2c4',.9,spec=.6),area('RimT',(2.8,-.5,1.5),(1.8,-1.1,.8),16,'9dbcff',.35,.9))
    def upd(t):
        S['upd'](t); dr(t); rn(t); fl(t); T.relax(t); k=ss(.8,1.9,t); cam=v3((.42,-3.92,-.20),(.58,-4.35,.10),eio(-1,8,t)); T.head(v3((.6,.6,.9),cam,k),yaw=1.5*math.sin(t*1.3)); T.face(t,smile=.22+.35*ss(1.8,2.8,t))
        for x,s in(('R',-1),('L',1)): T.arm(x,T.world((-.07*s,-.235-.045*(s>0),1.20+.03*s)),T.world((.45*s,-.02,1.02)),palm=T.vec((0,1,0)),fingers=T.vec((-s,.10,.10))); T.curl(x,(.2,.2,.24,.28,.3))
        look(cam,v3((.98,-.6,.18),(1.0,-.6,.34),eio(-1,8,t)),v3((.52,-3.05,-.5),(1.9,-1.0,.6),ss(.7,1.9,t)))
        CAMf=ss(5.2,6.6,t); kit.CAM.data.dof.focus_distance=lerp(kit.CAM.data.dof.focus_distance,.45,CAMf); 
    run('16',9.0,upd)
