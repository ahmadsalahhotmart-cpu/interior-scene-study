# The flat: one furnished living room, lit for a storm at night or a clear morning
from kit import *; import kit
RT=(.9,-2.65,-.13)
W,H=1.65,1.4; FZ=-.92; CZ=1.90; XL,XR,YB=-2.55,4.35,-5.6
def rugmat():
    m=pbr('Rug','rough_linen',7,tint='e4dccb',bump=1.4,sheen=.35,val=2.1,sat=.05); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=bsdf(m); src=b.inputs['Base Color'].links[0].from_socket; g=N('ShaderNodeNewGeometry'); s=N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'],s.inputs[0])
    def M(op,x,y=None):
        n=N('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((x,y)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L(v,n.inputs[i])
        return n.outputs[0]
    dx=M('SUBTRACT',1.40,M('ABSOLUTE',M('SUBTRACT',s.outputs[0],.65))); dy=M('SUBTRACT',1.015,M('ABSOLUTE',M('ADD',s.outputs[1],2.735))); d=M('MINIMUM',dx,dy); band=M('MULTIPLY',M('GREATER_THAN',d,.10),M('LESS_THAN',d,.16)); band2=M('MULTIPLY',M('GREATER_THAN',d,.18),M('LESS_THAN',d,.19)); k=M('ADD',M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('MULTIPLY',s.outputs[0],5.)),.5)),M('ABSOLUTE',M('SUBTRACT',M('FRACT',M('MULTIPLY',s.outputs[1],5.)),.5))); dia=M('MULTIPLY',M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',M('SUBTRACT',k,.5)),.035),M('GREATER_THAN',d,.22)),.55); f=M('MINIMUM',M('ADD',M('ADD',band,band2),dia),.85)
    x=N('ShaderNodeMix'); x.data_type='RGBA'; L(f,x.inputs[0]); L(src,x.inputs[6]); x.inputs[7].default_value=lin('4c5664'); L(x.outputs[2],b.inputs['Base Color']); return m
def dunes():
    """Own artwork for the poster frame: layered dunes under a pale sun."""
    w,h=1400,788; x=np.linspace(0,1,w)[None]; y=np.linspace(0,1,h)[:,None]; r=np.random.default_rng(4); c=np.ones((h,w,3))*np.array([.80,.70,.56]); a=lambda m:np.clip(m*h/3,0,1)[...,None]
    d=.10-np.hypot((x-.44)*w/h,y-.74); m=a(d); c=c*(1-m)+np.array([.90,.84,.72])*m
    for b,amp,f,p,col in((.60,.050,1.3,.4,(.64,.44,.30)),(.46,.070,1.7,2.1,(.50,.27,.17)),(.31,.060,2.2,.9,(.25,.20,.20)),(.16,.050,1.5,3.6,(.10,.14,.20))): m=a(b+amp*np.sin(6.283*f*x+p)+.4*amp*np.sin(6.283*2.3*f*x+2*p)-y); c=c*(1-m)+np.array(col)*m
    c=np.clip(c+r.normal(0,.018,(h,w,1)),0,1); px=np.concatenate([c,np.ones((h,w,1))],2).astype(np.float32); n=bpy.data.images.new('Dunes',w,h); n.pixels.foreach_set(px.ravel()); n.update(); n.pack()
    for m in bpy.data.materials:
        for q in(m.node_tree.nodes if m.node_tree else ()):
            if q.type=='TEX_IMAGE' and q.image and 'frame_01_artwork_diff' in q.image.name: q.image=n
            elif q.type=='TEX_IMAGE' and q.image and 'frame_01_artwork' in q.image.name: [m.node_tree.links.remove(l) for l in list(q.outputs[0].links)]

def build(mode='storm',curtains=True,furniture=True,sofa=True,dining=False,gust=None):
    kit.sc.cycles.seed=0; sc=kit.sc; day=mode!='storm'
    wall=pbr('Wall','painted_plaster_wall',.55,tint='e9e0d2' if day else 'd8cdbd',coord='World',bump=.45,sat=.25,val=1.7,ao=.3,spec=.3); white=mat('Trim','e9e5dd',.42); ceil=mat('Ceil','ece8e0',.9)
    t0,t1=.0,.30
    for n,b in dict(L=(XL,-.012,FZ,CZ),R=(W+.012,XR,FZ,CZ),T=(-.012,W+.012,H+.012,CZ),B=(-.012,W+.012,FZ,-.012)).items(): box('Wall'+n,b[0],b[1],t0,t1,b[2],b[3],wall)
    box('WLeft',XL-.1,XL,YB,.3,FZ,CZ,wall); box('WRight',XR,XR+.1,YB,.3,FZ,CZ,wall); box('WBack',XL,XR,YB-.1,YB,FZ,CZ,wall); box('Ceiling',XL-.1,XR+.1,YB-.1,.3,CZ,CZ+.1,ceil)
    for n,b in dict(A=(XL,XR,-.10,0),C=(XL,XL+.10,YB,0),D=(XR-.10,XR,YB,0)).items(): box('Cove'+n,b[0],b[1],b[2],b[3],CZ-.075,CZ,white,.012)
    fl=pbr('Parquet','herringbone_parquet',1.,bump=.7,rough=.78,val=.72 if not day else .85,sat=.95); w,d=XR-XL,-YB; k=1.9
    mesh('Floor',[(XL,YB,FZ),(XR,YB,FZ),(XR,0,FZ),(XL,0,FZ)],[(0,1,2,3)],fl,False,uv=[(0,0),(w/k,0),(w/k,d/k),(0,d/k)])
    for n,b in dict(A=(XL,XR,-.016,0),C=(XL,XL+.016,YB,0),D=(XR-.016,XR,YB,0)).items(): box('Skirt'+n,b[0],b[1],b[2],b[3],FZ,FZ+.11,white,.004)
    stone=pbr('Stone','marble_01',2.2,coord='World',bump=.15,rough=.55,val=1.15,sat=.6); box('SillStone',-.14,W+.14,-.17,-.0005,-.075,-.048,stone,.005)
    # floor socket, switch: the small things a real wall has
    for x,z in((2.05,-.62),(-.55,-.62)):
        box('Socket',x-.043,x+.043,-.008,0,z-.043,z+.043,white,.004); cyl('SockIn',(x,-.0085,z),.019,.004,'Y',mat('SockD','d5d1c8',.4),32)
        for q in(-.0095,.0095): cyl('SockH',(x+q,-.0108,z),.0024,.002,'Y',mat('SockK','0a0a0a',.6),12)
    box('Switch',2.05-.043,2.05+.043,-.008,0,.18-.043,.18+.043,white,.004); box('SwitchK',2.05-.028,2.05+.028,-.012,-.007,.18-.03,.18+.03,white,.003)
    if furniture:
        if sofa: place('sofa_03',(XL+.56,-2.55,FZ),90); place('throw_pillows_01',(XL+.62,-3.35,FZ+.44),100,.92)
        (place('modern_coffee_table_02',(.62,-2.75,FZ),8,.95) if not dining else place('dining_table',(RT[0],RT[1],FZ),0,pick=['dining_table'])); (None if dining else place('modern_arm_chair_01',(3.05,-1.12,FZ),-38)); place('potted_plant_01',(2.38,-.52,FZ),40); place('potted_plant_02',(-2.05,-.50,FZ),10,.95)
        place('modern_wooden_cabinet',(XR-.30,-3.35,FZ),-90,.92); place('side_table_01',(-1.72,-.95,FZ),4) if sofa else None
        tv=mat('TVb','050505',.18,Coat_Weight=.5); box('TV',XR-.075,XR-.03,-4.02,-2.68,.02,.78,tv,.006); place('ceramic_vase_01',(XR-.30,-2.45,FZ+.625),20,.8); place('hanging_picture_frame_01',(3.35,-.004,.72),0,.95); dunes(); place('hanging_picture_frame_03',(2.80,-.004,.62),0)
        place('modern_ceiling_lamp_01',(.75,-2.75,CZ-1.17),0); T=(.62,-2.75,FZ+.352)
        if dining:
            for x,y,r_ in((.35,-3.55,176),(1.45,-3.5,186),(.40,-1.78,-8)): place('dining_chair_02',(x,y,FZ),r_)
            T=(3.05-.1,-1.1,FZ+.40)
        if not dining: place('wooden_bowl_01',(T[0]-.20,T[1]+.17,T[2]),0,.9); bk=pbr('BookC','rough_linen',3,tint='6d7f8a',val=1.2); pg=mat('Page','e8e0cc',.85)
        for i,(w_,d_,h_,a,c) in enumerate(() if dining else ((.24,.17,.026,14,'7f3f2e'),(.22,.155,.020,6,'2f4450'),(.19,.14,.024,22,'c9b48c'))):
            z=T[2]+(0,.026,.046)[i]; mt=pbr(f'Bk{i}','rough_linen',3,tint=c,val=1.35)
            for nm,o_ in (('c0',box(f'B{i}a',-w_/2,w_/2,-d_/2,d_/2,0,.003,mt,.0008)),('c1',box(f'B{i}b',-w_/2,w_/2,-d_/2,d_/2,h_-.003,h_,mt,.0008)),('sp',box(f'B{i}s',-w_/2,-w_/2+.003,-d_/2,d_/2,0,h_,mt,.0008)),('pg',box(f'B{i}p',-w_/2+.003,w_/2-.004,-d_/2+.004,d_/2-.004,.003,h_-.003,pg))): o_.location=(T[0]+.26,T[1]-.12,z); o_.rotation_euler.z=math.radians(a)
        rug=rugmat(); r=box('Rug',-.75,2.05,-3.75,-1.72,FZ,FZ+.014,rug,.006); l=r.data.uv_layers.new(name='u')
        for p in r.data.loops: v=r.data.vertices[p.vertex_index].co; l.data[p.index].uv=(v.x/3,v.y/3)
        # table lamp on the side table
        c=(-1.72,-.95,FZ+.548); ce=mat('Ceramic','384657',.2,0,Coat_Weight=.6); br=mat('LBrass','b08a55',.25,1); lathe('LampB',[(0,0),(.075,0),(.085,.02),(.10,.09),(.085,.17),(.035,.22),(.016,.25)],c,ce); lathe('LampN',[(.012,.24),(.012,.33),(0,.33)],c,br)
        sh=pbr('Shade','rough_linen',4,tint='fff0d8',trans=.62,val=2.2,bump=.4,sat=.0); s_=lathe('LampS',[(.175,.27),(.125,.50)],c,sh); u=s_.data.uv_layers.new(name='UVMap')
        for p in s_.data.loops: i=p.vertex_index; u.data[p.index].uv=((i%64)/64*3,(i//64)*.7)
        lathe('Bulb',[(0,.33),(.02,.345),(.028,.37),(.02,.395),(0,.405)],c,emit('BulbM','ffc27a',60 if not day else 0)); LMP=point('LampP',(c[0],c[1],c[2]+.37),150 if not day else 0,'ffbe7c',.03)
    rail=mat('Rod','4a4038',.35,1); cyl('Rod',(W/2,-.15,1.66),.0125,3.1,'X',rail,24)
    for x in(W/2-1.56,W/2+1.56): cyl('Fin',(x,-.15,1.66),.024,.05,'X',rail,32,bevel=.006)
    for x in(W/2-1.4,W/2+1.4): box('Brk',x-.008,x+.008,-.15,0,1.652,1.668,rail,.003)
    cur=pbr('Curtain','rough_linen',3.2,tint='f3eadb',trans=.45,bump=.8,val=2.5,sheen=.15,sat=.06) if curtains else None; S={}
    def curtain(x0,x1,side,seed,n=9):
        amp=[(1. if not day else 0.) if gust is None else gust]
        def f(u,v,t):
            w=(1-v)**1.7; k=n*2*math.pi; ph=seed; a_=amp[0]
            q=k*u+1.3*np.sin(5.1*u+seed*3)+.7*np.sin(2.4*(1-v)+seed+u*4); x=x0+(x1-x0)*u+.012*np.sin(k*u*2+1)*(.4+.6*(1-v)); y=-.15+(.030+.020*np.sin(7*u+seed))*np.tanh(1.7*np.sin(q))*(.6+.55*(1-v))+.006*np.sin(2*q+v*9); z=1.655-(1-v)*(1.655-FZ-.015)
            gust=a_*(.62+.38*math.sin(t*1.25+seed)+.22*math.sin(t*2.9+seed*2)); inn=(u if side>0 else 1-u); y=y-gust*w*(.24+.68*inn)*(1+.25*np.sin(4.5*v-t*3.6+u*3))-a_*.02*w*np.sin(t*7+u*9+v*6); x=x+side*gust*w*.12*inn; z=z+gust*w*w*.12*inn; y=y-(1-min(1,a_))*.004*np.sin(t*.8+u*5)*w; return x,y,z
        o,up=grid('Curtain'+str(seed),260,70,f,cur); return up,amp
    if curtains: S['c1'],S['a1']=curtain(-.68,-.06,1,1.); S['c2'],S['a2']=curtain(W+.06,W+.68,-1,2.2)
    hide('Shutter'); O('Sash_S').location.x=0
    # light: practicals and the window do the work, one soft bounce stands in for the rest of the flat
    if day:
        sc.view_settings.exposure=.35; sky('homecoming_center_rooftop',6.,rot=-196,seen=3.2); s=bpy.data.lights.new('Sun','SUN'); s.energy=34; s.angle=.012; s.color=(1,.88,.72); o=bpy.data.objects.new('Sun',s); sc.collection.objects.link(o); o.rotation_euler=(Vector((-.22,-1.0,-.78))).to_track_quat('-Z','Y').to_euler(); skyline('homecoming_center_rooftop',.52,1.0,.28,.555,18,.9,78,3.4); area('Bounce',(1.2,-5.2,1.3),(.8,0,.3),260,'fff1de',3.2,2.0,spec=.0)
    else:
        sc.view_settings.exposure=.25; sky('hotel_rooftop_balcony',.42,rot=-221,tint='7c9be6',seen=.22,sat=.75,gamma=1.15); area('Fill',(1.6,-5.3,1.5),(.8,0,.3),85,'fff0de',3.2,1.8,spec=.0); ct=city(4,1800,1012,1700,(5,10)); pl=plane('City',(W/2,16,1.2),30,16.9,emit('CityM','ffffff',.62,ct)); pl.visible_diffuse=False; pl.visible_shadow=False; pl.visible_transmission=True; S['moon']=area('Moon',(W/2+.9,2.6,2.1),(W/2-.2,-1.6,-.6),1100,'8fb4ff',.5)
    pt=bpy.data.lights.new('Portal','AREA'); pt.shape='RECTANGLE'; pt.size=W; pt.size_y=H; pt.cycles.is_portal=True; po=bpy.data.objects.new('Portal',pt); sc.collection.objects.link(po); po.location=(W/2,.24,H/2); aim(po,(W/2,-1,H/2))
    def upd(t):
        for c_ in('c1','c2'):
            if c_ in S: S[c_](t+1)
    S['upd']=upd; return S

def table_set(point,rot=0,mode='day'):
    """Put the whole furnished room around a sample: 'point' (in the sample's space) becomes a spot on the dining table."""
    sc=kit.sc; old=set(sc.objects); src=[o for o in kids(O('Window')) if not o.hide_render and not o.name.startswith(('Slat','Shutter'))] ; new_={}
    for o in WIN: 
        c=bpy.data.objects.new('Rm_'+o.name,WINDATA[o.name]); sc.collection.objects.link(c); c.matrix_world=WINM[o.name]
        for i,sl in enumerate(o.material_slots): pass
    S=build(mode,dining=True,gust=0); E=bpy.data.objects.new('RoomSet',None); sc.collection.objects.link(E)
    for o in list(sc.objects):
        if o not in old and o.parent is None and o is not E: o.parent=E
    sc.view_settings.exposure-=.45
    E.matrix_world=Matrix.Translation(point)@Matrix.Rotation(math.radians(rot),4,'Z')@Matrix.Translation(-Vector((RT[0],RT[1],FZ+.7905))); S['room']=E; return S
WIN=[];WINDATA={};WINM={}
def remember():
    """Keep an untouched copy of the window for the background before a sample is cut out of it."""
    bpy.context.view_layer.update()
    for o in kids(O('Window')):
        if o.type=='MESH' and not o.name.startswith(('Slat_','Bottom_Bar','Roller')): WIN.append(o); WINDATA[o.name]=o.data.copy(); WINM[o.name]=o.matrix_world.copy()
