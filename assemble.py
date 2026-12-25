"""assemble.py FRAMES_DIR : graded web frames + film.json for the site. Needs a,b,c,calm (and …P, cb, cg when present). Leaves what is missing untouched."""
import sys,os,json,glob,shutil,subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image,ImageFilter
M=os.environ.get('OUTM') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))+'/site/media'; [os.makedirs(M+'/'+x,exist_ok=True) for x in('f','c','cmp')]; D=sys.argv[1]; final='--final' in sys.argv; Q=80 if final else 72
A,B,X=105,233,12                      # room frames, studio frames, cross-dissolve into the interactive picture
STOPS=[('storm',0,1),('water',46,1),('gap',88,1),('apart',A+22,.86),('section',A+54,.72),('tape',A+86,.58),('silicone',A+114,.46),('drain',A+142,.36),('foot',A+172,.28),('corner',A+202,.22),('whole',A+B+X-1,.18)]
def lab(s):
    p=f'{D}/labels_{s}.json'; return json.load(open(p)) if os.path.exists(p) else {}
def grade(im):
    w,h=im.size; a=np.asarray(im.convert('RGB'),np.float32)/255; hi=np.clip((a-.72)/.28,0,1)*a; g=Image.fromarray((hi*255).astype(np.uint8)).resize((w//4,h//4)).filter(ImageFilter.GaussianBlur(w/220)).resize((w,h)); g=np.asarray(g,np.float32)/255; a=1-(1-a)*(1-.30*g); a=a+.045*(a-.5)*(1-np.abs(2*a-1)); a=np.clip(a,0,1); im=Image.fromarray((a*255+.5).astype(np.uint8)); return im.filter(ImageFilter.UnsharpMask(1.1,45,2))
def src(s,f): return f'{D}/{s}/{f:04d}.jpg'
def build(k):
    P='P' if k=='P' else ''; size=(900,1600) if k=='P' else (1600,900)
    if not all(os.path.exists(src(s+P,0)) for s in 'abc'): print(k,'missing shots, skipped'); return None
    def near(s,f):      # nearest rendered frame, so a hole never breaks the film
        for d in range(60):
            for q in(f-d,f+d):
                if q>=0 and os.path.exists(src(s,q)): return src(s,q)
    tmp=f'{M}/f/{k}.new'; shutil.rmtree(tmp,ignore_errors=True); os.makedirs(tmp)
    def one(i):
        if i<A: im=Image.open(near('a'+P,i)).convert('RGB').resize(size,Image.LANCZOS)
        elif i<A+B: im=Image.open(near('b'+P,i-A)).convert('RGB').resize(size,Image.LANCZOS)
        else: t=(i-A-B+1)/X; t=t*t*(3-2*t); im=Image.blend(Image.open(near('b'+P,B-1)).convert('RGB').resize(size,Image.LANCZOS),Image.open(near('c'+P,0)).convert('RGB').resize(size,Image.LANCZOS),t)
        grade(im).save(f'{tmp}/{i:04d}.webp',quality=Q,method=3)
    with ThreadPoolExecutor(6) as ex: list(ex.map(one,range(A+B+X)))
    old=f'{M}/f/{k}'; shutil.rmtree(old,ignore_errors=True); os.rename(tmp,old)
    os.makedirs(f'{M}/c/{k}',exist_ok=True)
    def cl(i): grade(Image.open(near('c'+P,i)).convert('RGB').resize(size,Image.LANCZOS)).save(f'{M}/c/{k}/{i:04d}.webp',quality=Q,method=3)
    with ThreadPoolExecutor(6) as ex: list(ex.map(cl,range(48)))
    if os.path.exists(src('calm'+P,0)): grade(Image.open(src('calm'+P,0)).convert('RGB').resize(size,Image.LANCZOS)).save(f'{M}/calm-{k}.webp',quality=Q+4,method=4)
    print(k,A+B+X,'frames'); return True
ok={k:build(k) for k in('L','P')}; labs={k:{**lab('a'+s),**lab('b'+s)} for k,s in(('L',''),('P','P'))}
if ok['L']:
    dirs={'L':'media/f/L'}; ok['P'] and dirs.update(P='media/f/P')
    J={'temporary':not final,'frames':A+B+X,'aspect':{'L':16/9,'P':9/16},'dirs':dirs,'ext':'webp','stops':[{'id':i,'f':f,'storm':s,'labels':{k:[{'key':q,'x':round(p[0],4),'y':round(p[1],4),'dir':'up' if n%2==0 else 'down'} for n,(q,p) in enumerate(labs[k].get(i,{}).items())] for k in('L','P')}} for i,f,s in STOPS],'cues':[{'id':i,'f':f-7} for i,f,s in STOPS[3:]],'close':{'n':48}}
    json.dump(J,open(M+'/film.json','w'),ensure_ascii=False)
for s,n in(('cb','bad'),('cg','good')):
    if os.path.exists(src(s,47)):
        im=grade(Image.open(src(s,0)).convert('RGB')); im.save(f'{M}/cmp/{n}.webp',quality=82)
        sp.run(['ffmpeg','-v','error','-y','-framerate','25','-i',f'{D}/{s}/%04d.jpg','-filter_complex','[0]split[a][b];[a]trim=0:1.920,setpts=PTS-STARTPTS[f];[b]reverse,trim=0.04:1.88,setpts=PTS-STARTPTS[r];[f][r]concat,scale=1600:-2,format=yuv420p','-c:v','libx264','-crf','21','-preset','slow','-an','-movflags','+faststart',f'{M}/cmp/{n}.mp4'],check=True); print(n)
