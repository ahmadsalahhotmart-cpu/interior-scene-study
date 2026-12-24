# The installer: append, pose with IK hands, look, talk
from kit import *; import kit
D=bpy.data
class Tech:
    def __init__(s,loc=(0,0,-.92),rot=0,gloves=False):
        with D.libraries.load(os.path.join(HERE,'tech.blend')) as (a,b): b.objects=[n for n in a.objects if n.startswith('Tech')]
        for o in b.objects: kit.sc.collection.objects.link(o)
        s.rig=D.objects['Tech.rig']; s.body=D.objects['Tech']; s.loc=Vector(loc); s.rot=rot; s.rig.location=loc; s.rig.rotation_euler=(0,0,math.radians(rot)); s.P=s.rig.pose.bones
        for p in s.P: p.rotation_mode='XYZ'
        s.keys=[o.data.shape_keys.key_blocks for o in b.objects if o.type=='MESH' and o.data.shape_keys]; s.ik={}
        for o in b.objects:
            if o.type=='MESH':
                for m in o.modifiers:
                    if m.type=='SUBSURF': m.levels=0; m.render_levels=1
        for x in 'LR':
            e=D.objects.new('IK'+x,None); q=D.objects.new('Pole'+x,None); kit.sc.collection.objects.link(e); kit.sc.collection.objects.link(q)
            for n in('upperarm02.','lowerarm02.'):
                for ax in 'xyz': setattr(s.P[n+x],'lock_ik_'+ax,True)
            c=s.P['lowerarm02.'+x].constraints.new('IK'); c.target=e; c.pole_target=q; c.chain_count=4; c.pole_angle=s._pole(x); c.iterations=60; w=s.P['wrist.'+x].constraints.new('COPY_ROTATION'); w.target=e; s.ik[x]=(e,q,c,w)
            f=D.objects.new('Foot'+x,None); kn=D.objects.new('Knee'+x,None); kit.sc.collection.objects.link(f); kit.sc.collection.objects.link(kn)
            for n in('upperleg02.','lowerleg02.'):
                for ax in 'xyz': setattr(s.P[n+x],'lock_ik_'+ax,True)
        s.rest={p.name:(s.rig.data.bones[p.name].matrix_local.copy()) for p in s.P}
    def _pole(s,x): return -math.pi/2
    def world(s,v): return Matrix.Translation(s.loc)@Matrix.Rotation(math.radians(s.rot),4,'Z')@Vector(v)
    def turn(s,name,axis,deg):
        """Rotate a bone about a character-space axis (x = his left, -y = forward, z = up), on top of what is there."""
        p=s.P[name]; R=s.rest[name].to_3x3(); q=Matrix.Rotation(math.radians(deg),3,Vector(axis)); m=R.inverted()@q@R; p.rotation_mode='QUATERNION'; p.rotation_quaternion=(m.to_quaternion()@p.rotation_quaternion)
    def reset(s):
        for p in s.P: p.rotation_mode='QUATERNION'; p.rotation_quaternion=(1,0,0,0); p.location=(0,0,0)
    def arm(s,x,hand,elbow,palm=None,fingers=None):
        """Wrist position and elbow hint in world space; fingers = pointing direction, palm = the way the palm faces."""
        e,q,c,w=s.ik[x]; e.location=hand; q.location=elbow
        if fingers is None: w.influence=0; return
        w.influence=1; f=Vector(fingers).normalized(); n=Vector(palm).normalized(); n=(n-f*n.dot(f)).normalized(); s._setrot(e,x,f,n)
    def _setrot(s,e,x,f,n):
        # rest frame of the hand, measured from the finger bones
        B=s.rig.data.bones; w=B['wrist.'+x]; f0=(B['finger3-1.'+x].tail_local-w.head_local).normalized(); side=(B['finger2-1.'+x].head_local-B['finger5-1.'+x].head_local).normalized(); n0=f0.cross(side).normalized()*(-1 if x=='R' else 1); n0=(n0-f0*n0.dot(f0)).normalized()
        A=Matrix((f0,n0,f0.cross(n0))).transposed(); C=Matrix((f,n,f.cross(n))).transposed(); e.rotation_mode='QUATERNION'; e.rotation_quaternion=(C@A.inverted()@w.matrix_local.to_3x3()).to_quaternion()
    def curl(s,x,c,thumb=None):
        """c: 0 open .. 1 fist, one value or five (thumb, index .. little)."""
        c=[c]*5 if isinstance(c,(int,float)) else list(c); B=s.rig.data.bones
        side=(B['finger2-1.'+x].head_local-B['finger5-1.'+x].head_local).normalized()
        for i in range(1,5):
            for j,a in((1,72),(2,88),(3,55)): s.turn(f'finger{i+1}-{j}.{x}',side,-a*c[i]*(1 if x=='L' else 1)*s.cs[x])
        w=B['wrist.'+x]; f0=(B['finger3-1.'+x].tail_local-w.head_local).normalized(); n0=f0.cross(side).normalized()*(-1 if x=='R' else 1); goal=B['finger4-1.'+x].head_local+n0*.030-f0*.012
        for j,a in((1,34),(2,30),(3,44)):
            q=B[f'finger1-{j}.{x}']; d=(q.tail_local-q.head_local).normalized(); ax=d.cross((goal-q.head_local).normalized()); s.turn(f'finger1-{j}.{x}',ax.normalized(),a*c[0])
    cs={'L':1,'R':-1}
    def key(s,**k):
        for n,v in k.items():
            for K in s.keys:
                if n in K: K[n].value=cl(v)
    def relax(s,t=0,seed=0):
        """Standing at ease: arms down, weight shifting, breathing."""
        s.reset(); b=math.sin(t*1.6+seed); w=math.sin(t*.55+seed*2); s.turn('spine02',(1,0,0),1.0*b); s.turn('spine04',(0,1,0),1.2*w); s.turn('clavicle.L',(0,1,0),5-1.0*b); s.turn('clavicle.R',(0,1,0),-5+1.0*b)
        for x,k in(('L',1),('R',-1)): s.turn('upperleg01.'+x,(0,0,1),9*k); s.turn('upperleg01.'+x,(0,1,0),-3.4*k); s.turn('foot.'+x,(0,1,0),3.4*k)
        for x,k in(('L',1),('R',-1)):
            h=s.world((.262*k+.006*w,-.02-.004*b,.905)); s.arm(x,h,s.world((.55*k,.55,1.1)),palm=s.vec((-k,.10,0)),fingers=s.vec((.06*k,-.18,-1))); s.curl(x,(.12,.10,.15,.19,.24))
    def vec(s,v): return Matrix.Rotation(math.radians(s.rot),3,'Z')@Vector(v)
    def head(s,target=None,yaw=0,pitch=0,roll=0,amount=1.):
        """Turn neck and head towards a world point, then add small angles."""
        if target is not None:
            L=(Matrix.Translation(s.loc)@Matrix.Rotation(math.radians(s.rot),4,'Z')).inverted()@Vector(target); d=L-Vector((0,-.10,1.745)); yaw+=math.degrees(math.atan2(d.x,-d.y))*amount; pitch+=-math.degrees(math.atan2(d.z,math.hypot(d.x,d.y)))*amount
        yaw=max(-68,min(68,yaw)); pitch=24*math.tanh(pitch/24)
        for n,k in(('neck01',.22),('neck02',.2),('neck03',.13),('head',.45)): s.turn(n,(1,0,0),pitch*k); s.turn(n,(0,1,0),roll*k); s.turn(n,(0,0,1),yaw*k)
    def face(s,t,open_=0,wide=0,rnd=0,smile=.18,brow=0,squint=.16,gx=0,gy=0,seed=0):
        """Speech is three numbers (jaw, spread, round); blinks and small brow life are added here."""
        rng=np.random.default_rng(int(seed)+7); bt=np.cumsum(rng.uniform(1.6,4.2,60)); b=max([0]+[max(0,1-abs(t-x)/.075) for x in bt if abs(t-x)<.1]); b=min(1,b*1.25); lo=.02+.012*math.sin(t*2.1+seed)
        s.key(eyeWideLeft=0,eyeWideRight=0,eyeBlinkLeft=b,eyeBlinkRight=b,jawOpen=.44*open_,mouthStretchLeft=.30*wide,mouthStretchRight=.30*wide,mouthSmileLeft=smile+.20*wide,mouthSmileRight=smile*.92+.20*wide,mouthPucker=.62*rnd,mouthFunnel=.40*rnd,mouthLowerDownLeft=.45*open_+.2*wide,mouthLowerDownRight=.45*open_+.2*wide,mouthUpperUpLeft=.22*open_+.12*wide,mouthUpperUpRight=.22*open_+.12*wide,browInnerUp=.15*cl(brow)+lo,browOuterUpLeft=.75*cl(brow)+lo,browOuterUpRight=.6*cl(brow)+lo,browDownLeft=cl(.04-.4*brow),browDownRight=cl(.02-.4*brow),eyeSquintLeft=squint+.25*smile,eyeSquintRight=squint+.25*smile,cheekSquintLeft=.5*smile,cheekSquintRight=.5*smile,mouthClose=0,
              eyeLookOutLeft=max(0,gx),eyeLookInRight=max(0,gx),eyeLookInLeft=max(0,-gx),eyeLookOutRight=max(0,-gx),eyeLookUpLeft=max(0,gy),eyeLookUpRight=max(0,gy),eyeLookDownLeft=max(0,-gy),eyeLookDownRight=max(0,-gy))
def only(tech,*lights):
    """Portrait lights touch the man alone: no squares in the window, no wash on the wall."""
    c=bpy.data.collections.new('Man'); [c.objects.link(o) for o in bpy.data.objects if o.name.startswith('Tech')]
    for l in lights: l.light_linking.receiver_collection=c; l.visible_glossy=True
VIS={'a':(.75,.25,0),'e':(.42,.75,0),'i':(.22,.9,0),'o':(.45,0,.75),'u':(.20,0,1.),'m':(0,.05,.1),'f':(.10,.3,.05),'s':(.12,.6,0),'l':(.32,.35,0),'r':(.28,.2,.25),'k':(.35,.3,.05),'_':(0,0,0)}
def speech(marks,t):
    """marks: [(time, viseme letter)]; blends neighbours so the mouth never snaps."""
    if not marks: return 0,0,0
    a=np.zeros(3); w=0
    for m,v in marks:
        k=math.exp(-((t-m)/.052)**2); a+=k*np.array(VIS[v]); w+=k
    return tuple(a/max(w,.35))
def guess(text,t0,t1):
    """Rough lip track for an Arabic line spread over its time; replaced by the recording's own timing later."""
    M={'ا':'a','أ':'a','إ':'e','آ':'a','ع':'a','ح':'a','ه':'a','ة':'a','ي':'i','ى':'a','و':'u','ب':'m','م':'m','ف':'f','س':'s','ص':'s','ز':'s','ش':'u','ج':'s','ت':'s','ط':'s','د':'l','ض':'o','ل':'l','ن':'l','ر':'r','ك':'k','ق':'k','خ':'k','غ':'k','ذ':'l','ث':'f','ظ':'o'}
    s=[]
    for ch in text:
        if ch in M: s.append((M[ch],1. if ch in 'اأإآويىةع' else .62)); 
        elif ch==' ': s.append(('_',.25))
        elif ch in '،.؟!': s.append(('_',2.4))
    T=sum(d for _,d in s); out=[];c=t0
    for v,d in s: q=d/T*(t1-t0); out.append((c+q/2,v)); c+=q
    return out
