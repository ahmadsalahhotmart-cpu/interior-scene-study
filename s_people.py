# The installer in the flat: 03 meets us, 04 explains, 07 fits the sash, 13 counts, 14 checks the corner, 15 shuts out the storm
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; kit.start(); import apt,tech; from kit import *; from tech import speech
a=sys.argv[sys.argv.index('--')+1:]; shot=a[0]; sc=kit.sc; MK=[tuple(m) for m in json.load(open(os.path.join(HERE,'marks.json')))[shot]]; W,H=1.65,1.4; FZ=-.92
night=shot in('03','04','15'); S=apt.build('storm' if night else 'day',gust={'03':.42,'04':.30,'15':.7}.get(shot,0)); wm=water(); D_=lambda n: bpy.data.objects[n]
if night: _,dr=drops('Beads',1300,.07,W-.07,.12,1.09,.100,.0009,.0055,wm,3); _,rn=rain(1300,-1.2,3.2,.5,4,-.6,2.2,rainmat(.30,s=1.6))
def weather(t):
    S['upd'](t)
    if night: dr(t); rn(t)
def talk(T,t,**k): o,w,r=speech(MK,t); T.face(t,open_=o,wide=w,rnd=r,**k)
def noise(t,s): return math.sin(t*1.9+s)*.5+math.sin(t*3.1+s*2.3)*.3+math.sin(t*.8+s*.7)*.5
if shot in('03','04'):
    L=(1.62,-1.02,FZ); C3=Vector((.62,-3.45,.60)); yaw=math.degrees(math.atan2(C3.x-L[0],-(C3.y-L[1]))); T=tech.Tech(L,yaw)
    key=area('KeyT',(.2,-2.6,1.55),(1.62,-1.02,.75),66 if shot=='03' else 40,'ffe9d2',.9,.7,spec=.8); area('RimT',(2.7,-.45,1.5),(1.62,-1.02,.8),26,'9dbcff',.35,.9)
if shot=='03':
    camera(40,2.4)
    def upd(t):
        weather(t); T.rig.rotation_euler.z=math.radians(lerp(yaw+62,yaw,eio(.15,1.25,t))); T.rot=math.degrees(T.rig.rotation_euler.z); T.relax(t); k=eio(.0,.9,t); k2=ss(.5,1.3,t)*(1-ss(2.3,2.9,t)); k3=ss(2.75,3.3,t)*(1-ss(4.9,5.6,t))
        cam=v3((.80,-3.75,.46),(.98,-3.25,.60),eio(-1,6.4,t)); T.head(v3((.9,0,.5),cam,k),yaw=1.6*noise(t,1),pitch=1.6*noise(t,2)+3*k3,roll=2*noise(t*.8,3)+3*k2)
        for x,s in(('R',-1),('L',1)):
            q=k2 if x=='R' else 0; q=max(q,k3*(1 if x=='R' else 0)); p0=T.world((.28*s,.02,.90)); p1=T.world((.30*s,-.36+.02*noise(t*1.6,4),1.10+.03*noise(t*2,5))) if k2>=k3 else T.world((.07*s,-.215,1.33))
            f0=T.vec((.06*s,-.18,-1)); f1=T.vec((.35*s,-.9,.30)) if k2>=k3 else T.vec((.85,-.1,.28)); n0=T.vec((-s,.1,0)); n1=T.vec((.1*-s,-.25,1)) if k2>=k3 else T.vec((0,1,.1))
            T.arm(x,p0.lerp(p1,q),T.world((.62*s,.45-.3*q,1.0)),palm=n0.lerp(n1,q),fingers=f0.lerp(f1,q))
        talk(T,t,brow=.55*k2+.15*noise(t,6)*.4,smile=.14+.30*k3,gx=0); look(cam,v3((1.40,-1.0,.52),(1.50,-1.0,.66),eio(-1,6.4,t)),T.world((0,-.1,1.72)))
    tech.only(T,key,D_('RimT'))
    run('03',5.6,upd)
if shot=='04':
    camera(66,2.4)
    def upd(t):
        weather(t); T.relax(t); cam=v3((.80,-2.92,.80),(.88,-2.70,.80),eio(-1,6,t)); T.head(cam,yaw=2.4*noise(t,1),pitch=1.8*noise(t,2)-1,roll=2.6*noise(t*.7,3)); g=ss(.3,.9,t)*(1-ss(3.7,4.5,t))
        for x,s in(('R',-1),('L',1)):
            gap=.055+.05*ss(1.0,1.6,t)*(1-ss(2.2,2.8,t)); p=T.world((.28*s,.02,.90)).lerp(T.world((gap*s+.01*noise(t*2,s),-.34,1.33+.015*noise(t*2.3,4))),g); T.arm(x,p,T.world((.60*s,.1,1.05)),palm=T.vec((-s,.1,0)),fingers=T.vec((.05*s,-.25-.3*g,-1+1.7*g))); 
        talk(T,t,brow=.12+.22*noise(t*1.2,6),smile=.16); f=T.world((0,-.1,1.74)); look(cam,v3(T.world((0,0,1.625)),T.world((0,0,1.64)),eio(-1,6,t)),f)
    tech.only(T,key,D_('RimT'))
    run('04',5.2,upd)
if shot=='07':   # the new sash goes into its track
    T=tech.Tech((1.14,-.60,FZ),180); camera(32,3.2); area('KeyT',(-.9,-2.3,1.6),(1.1,-.3,.5),40,'fff0dc',1.2,spec=.6); O('Sash_L').location.x=0; place('Drill_01',(.30,-.095,-.048),35); place('metal_toolbox',(.18,-1.15,FZ),-24); place('screwdriver',(.45,-.09,-.040),0,tilt=(90,20))
    def upd(t):
        weather(t); q=eio(.3,2.3,t); d=eio(2.2,3.0,t); y=lerp(-.20,0,q); z=lerp(.085,.030,q)-.030*d; O('Sash_R').location=(lerp(-.07,0,q),y,z); O('Sash_R').rotation_euler=(math.radians(-5*(1-q)),0,0); T.relax(t); T.turn('spine03',(1,0,0),7+4*q-2*d); T.turn('spine02',(1,0,0),3+2*q)
        look_=v3((1.2,0,1.05),(1.2,0,.12),ss(.4,1.8,t)); look_=look_.lerp(Vector((.0,-2.2,.7)),ss(3.7,4.5,t)); T.head(look_,yaw=1.2*noise(t,1),pitch=1.5*noise(t,2))
        rel=ss(3.3,4.2,t)
        for x,s in(('L',-1),('R',1)):
            X=(.835 if x=='L' else 1.578)+lerp(-.07,0,q); h=Vector((X,y-.028,.56+z)); p=h.lerp(T.world((.29*-s,.0,.90)),rel*(1 if x=='L' else 0)); T.arm(x,p,(1.14+.62*s,-.75,-.05),palm=Vector((-.10*s,1,0)).lerp(T.vec((-1,.10,0)),rel) if x=='L' else (-.10*s,1,0),fingers=v3((-.12*s,.06,1),(-.9,-.35,.05),min(1,rel*2)).lerp(T.vec((.06,-.18,-1)),max(0,rel*2-1)) if x=='L' else (-.12*s,.06,1)); T.curl(x,(.22,.10,.12,.14,.18))
        T.face(t,smile=.10+.35*rel,squint=.2,brow=-.1); cam=v3((-.55,-2.75,.50),(-.15,-2.55,.62),eio(-1,6.2,t)); look(cam,v3((1.10,-.35,.42),(1.12,-.35,.50),eio(-1,6,t)),(1.1,-.45,.7))
    tech.only(T,D_('KeyT'))
    run('07',5.4,upd)
if shot=='13':   # no need for six, twelve, fourteen
    L=(1.45,-1.10,FZ); C=Vector((.55,-3.1,.70)); yaw=math.degrees(math.atan2(C.x-L[0],-(C.y-L[1]))); T=tech.Tech(L,yaw); camera(50,2.4); area('KeyT',(-.3,-2.7,1.5),(1.45,-1.1,.7),20,'fff0dc',1.,spec=.6)
    TT=(2.85,3.63,4.42)
    def upd(t):
        weather(t); T.relax(t); cam=v3((.52,-3.20,.70),(.66,-2.95,.72),eio(-1,8,t)); n=sum(t>x-.10 for x in TT); pop=max([math.exp(-((t-x)/.13)**2) for x in TT]); T.head(cam,yaw=2*noise(t,1)+7*(ss(.8,1.1,t)*(1-ss(1.1,1.5,t))-ss(1.2,1.5,t)*(1-ss(1.6,2.0,t))),pitch=1.5*noise(t,2)+3*pop,roll=2*noise(t*.7,3)); g=ss(1.9,2.6,t)*(1-ss(6.0,6.8,t)); w=ss(.5,1.0,t)*(1-ss(1.6,2.2,t))
        p=T.world((-.28,.02,.90)).lerp(T.world((-.25,-.33,1.10)),w).lerp(T.world((-.235,-.34-.025*pop,1.37+.02*pop)),g); f=T.vec((-.06,-.18,-1)).lerp(T.vec((-.4,-.8,.2)),w).lerp(T.vec((.04,-.06,1)),g); pl=T.vec((1,.1,0)).lerp(T.vec((.1,-.2,1)),w).lerp(T.vec((.12,-1,0)),g); T.arm('R',p,T.world((-.62,.05,1.0)),palm=pl,fingers=f)
        u=lambda x:ss(x-.22,x,t); T.curl('R',[g*.9,g*(.95-.95*u(TT[0])),g*(.95-.95*u(TT[1])),g*(.95-.95*u(TT[2])),g*.95]); talk(T,t,brow=.35*pop+.25*ss(.2,.6,t)*(1-ss(1.6,2.2,t)),smile=.18+.22*ss(5.4,6.2,t)); look(cam,v3(T.world((-.06,0,1.46)),T.world((-.06,0,1.50)),eio(-1,8,t)),T.world((0,-.1,1.72)))
    tech.only(T,D_('KeyT'))
    run('13',7.2,upd)
if shot=='14':   # a thumb along the mitre
    T=tech.Tech((1.24,-.50,FZ-.07),184); camera(40,2.8); area('KeyT',(.3,-1.0,.8),(1.55,0,.12),9,'fff0dc',.5,spec=.8); O('Sash_S').location.x=0
    def upd(t):
        weather(t); T.relax(t); T.turn('spine04',(1,0,0),10*(1-.6*eio(2.3,4.4,t))); T.turn('spine03',(1,0,0),14*(1-.6*eio(2.3,4.4,t))); T.turn('spine02',(1,0,0),8); T.head((1.5,0,.2)); q=eio(.2,2.4,t); r=eio(2.3,4.4,t); tip=v3((1.33,-.012,.125),(1.565,-.012,.125),q).lerp(Vector((1.592,-.012,.40)),r)
        f=Vector((.62,.50,.10)).lerp(Vector((.35,.55,.75)),r).normalized(); T.arm('R',tip-f*.165+Vector((0,-.035,.0)),(1.75,-.75,-.1),palm=Vector((0,.9,-.45)).lerp(Vector((.2,.95,.0)),r),fingers=f); T.curl('R',(.25,.06,.20,.34,.46)); T.face(t)
        k=eio(-1,6,t); look(v3((.60,-.34,.30),(.70,-.33,.36),k),v3((1.42,-.02,.10),(1.50,-.02,.22),k),tip)
    run('14',5.4,upd)
if shot=='15':   # shut, and the storm stays outside
    T=tech.Tech((.98,-.62,FZ),172); camera(38,2.6); key=area('KeyT',(-.3,-2.3,1.35),(1.,-.6,.75),58,'ffe2c4',1.,spec=.6); area('RimT',(2.6,-.5,1.5),(1.,-.6,.7),16,'9dbcff',.4)
    O('Sash_L').location.x=0
    def upd(t):
        q=eio(.25,1.75,t); x=-.46*(1-q); O('Sash_R').location.x=x; g=.95*(1-ss(1.2,2.4,t))+.03; S['a1'][0]=g; S['a2'][0]=g; weather(t); k=ss(2.4,3.2,t); T.rig.rotation_euler.z=math.radians(lerp(172,306,eio(2.1,3.4,t))); T.rot=math.degrees(T.rig.rotation_euler.z); T.relax(t); T.turn('spine03',(0,0,1),-10*(1-k)); cam=v3((-.70,-2.85,.55),(-.45,-2.55,.66),eio(-1,6,t)); T.head(Vector((1.5+x,0,.62)).lerp(cam,k),yaw=1.2*noise(t,1),pitch=1.5*noise(t,2),roll=2*noise(t,3))
        h=Vector((1.545+x,-.10,.58)); T.arm('R',h.lerp(T.world((-.28,.02,.90)),k),Vector((1.7,-.8,.0)).lerp(T.world((-.6,.4,1.)),k),palm=Vector((.8,.6,0)).lerp(T.vec((1,.1,0)),k),fingers=Vector((.15,.75,.6)).lerp(T.vec((-.06,-.18,-1)),k)); T.curl('R',(.3,.35,.4,.45,.5)); talk(T,t,smile=.12+.38*ss(3.2,4.2,t),brow=.2*k); look(cam,v3((1.05,-.4,.42),(.98,-.5,.60),eio(-1,6,t)),T.world((0,0,1.6)))
    tech.only(T,key,D_('RimT'))
    run('15',5.0,upd)
