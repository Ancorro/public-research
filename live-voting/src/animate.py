"""Private motion figure. Run from any directory with Pillow, matplotlib and ffmpeg."""
import csv, json, math, os, subprocess, io, sys
from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageColor
from matplotlib.mathtext import math_to_image
from matplotlib.font_manager import FontProperties
root=Path(__file__).resolve().parents[1]
out=root/'build'/'edit-film'
out.mkdir(parents=True,exist_ok=True)
with (root/'data/timing.csv').open() as f:
    r={(d['arm_id'],d['policy_id']):d for d in csv.DictReader(f) if d['concurrency_B']=='16'}
A,B,C,D=[r[m,p] for p in ('fixed_8_async','async_per_req_asc_085') for m in ('unedited','edited')]
def val(row,k): return float(row[k])
time=lambda row:val(row,'total_wall_seconds')
tokens=lambda row:val(row,'total_generated_tokens')
attempts=lambda row:round(val(row,'mean_rollouts_per_prompt')*40)
gains=[100*(1-f(D)/f(A)) for f in (time,tokens)]
assert [round(x,1) for x in gains]==[39,57.5] and [attempts(i) for i in (A,B,D)]==[320,320,125]
assert all(q['n_prompts']=='40' and q['gpu_name']=='NVIDIA H200 NVL' for q in [A,B,C,D])
data=json.loads((root/'data/edit.json').read_text())
weights=data['extraction_weights']['27']
mult=[1-20*x/(math.hypot(*weights)+1e-12) for x in weights]
assert round(mult[0],2)==-16.90
@lru_cache(None)
def face(k,n):
    return ImageFont.truetype(os.getenv(k,{'ROMAN':'cambria.ttc','SANS':'segoeui.ttf','BOLD':'segoeuib.ttf','ITALIC':'cambriai.ttf'}[k]),n)
@lru_cache(None)
def formula(s,col):
    buf=io.BytesIO()
    math_to_image('$'+s+'$',buf,prop=FontProperties(size=28,math_fontfamily='stix'),dpi=160,format='png',color='black')
    alpha=Image.open(buf).convert('L').point(lambda v:255-v)
    img=Image.new('RGBA',alpha.size,col)
    img.putalpha(alpha)
    return img
def ramp(t):
    t=min(1,max(0,t))
    return t*t*(3-2*t)
def mix(a,b,z):
    return tuple(round(x+(y-x)*z) for x,y in zip(ImageColor.getrgb(a),ImageColor.getrgb(b)))
def frame(t,dark):
    t=t%24
    bg,fg,dim,grid,teal,ochre=('#0F172A','#F1F5F9','#B9C7D9','#2A3A50','#57E1C2','#FFB275') if dark else ('#FFFFFF','#1A1D21','#465568','#DAE1E6','#00715E','#AD4922')
    im=Image.new('RGB',(1080,1080),bg)
    d=ImageDraw.Draw(im)
    def label(x,y,s,n=34,k='SANS',col=fg,anchor='lm'):
        font=face(k,n)
        l,top,right,bot=d.textbbox((x,y),s,font=font,anchor=anchor)
        assert l>=12 and right<=1068 and top>=0 and bot<=1080,(s,l,right)
        d.text((x,y),s,font=font,anchor=anchor,fill=col)
    def line(x,y,u,v,col=grid,n=2):
        d.line((x,y,u,v),fill=col,width=n)
    def mathline(y,s):
        eq=formula(s,fg)
        assert eq.width<976,eq.width
        im.paste(eq,((1080-eq.width)//2,y-eq.height//2),eq)
    def dot(x,y,col,size=10):
        d.ellipse((x-size,y-size,x+size,y+size),col)
    def top(left,right):
        label(58,59,left,30,'BOLD')
        label(1022,59,right,30,'SANS',dim,'rm')
        line(58,102,1022,102)
    if t<4 or t>=19:
        top('Qwen3-4B    ·    Editing and voting','40 questions  ·  H200  ·  16 slots')
        for x,num,title in [(58,'39.0%','less time'),(420,'57.5%','fewer tokens'),(817,'+6','correct')]:
            label(x,192,num,91,'ROMAN',teal)
            label(x,271,title,38)
        X=lambda u:154+(u-450000)/800000*820
        Y=lambda v:794-(v-250)*2.01
        label(60,357,'Batch time (seconds)',29,'BOLD',dim)
        for y in [250,300,350,400,450]:
            line(146,Y(y),1000,Y(y))
            label(119,Y(y),str(y),29,'SANS',dim,'rm')
        for v in [500000,750000,1000000,1250000]:
            label(X(v),830,f'{v:,}',28,'SANS',dim,'mm')
        label(568,891,'Generated tokens',30,'BOLD',dim,'mm')
        xy=lambda q:(X(tokens(q)),Y(time(q)))
        for src,dst,col,start in [(A,B,ochre,0),(B,D,teal,.86),(A,C,dim,0),(C,D,dim,.86)]:
            x,y=xy(src);u,v=xy(dst)
            z=1 if t<4 else ramp((t-19-start)/.95)
            line(x,y,x+z*(u-x),y+z*(v-y),col,5 if col!=dim else 2)
        for row,s,dx,dy,anchor,col,delay in [(A,'Original',-22,-9,'rm',fg,0),(B,'Edit only',24,-12,'lm',ochre,.72),(C,'Voting only',-21,-55,'rm',fg,.72),(D,'Edit + voting',24,5,'lm',teal,1.58)]:
            if t>=19 and t-19<delay:continue
            x,y=xy(row);dot(x,y,bg,17);dot(x,y,col,11)
            label(x+dx,y+dy,s,32,'BOLD',col,anchor)
        line(58,938,1022,938)
        label(58,979,'8 attempts per question vs. stopping on agreement.',32)
        label(58,1031,'31 → 37 correct with both changes. One run per setting.',30,'SANS',dim)
    elif t<9.5:
        top('Weight editing','Layer 27   ·   archived extraction')
        label(56,184,'Eight output directions',67,'ROMAN')
        label(58,271,'Proposed multiplier on a selected column',37,'SANS',dim)
        mathline(378,r'q_j^\top(W+B)_{:i}=(1-20d_j)\,q_j^\top W_{:i}')
        x=lambda v:926+v*42
        for tick in [-16,-12,-8,-4,0]:
            line(x(tick),493,x(tick),898)
            label(x(tick),461,str(tick).replace('-','−'),27,'SANS',dim,'mm')
        for j,m in enumerate(mult):
            y=525+49*j
            label(48,y,str(j+1),29,'SANS',dim)
            z=ramp((t-4.25-j*.105)/1.4)
            u=x(m*z)
            line(x(0),y,u,y,teal if j else ochre,6)
            dot(u,y,teal if j else ochre,9)
            if z==1:label(u-19,y,f'−{abs(m):.2f}',28,'BOLD',fg,'rm')
        line(58,931,1022,931)
        label(58,978,'The first component changes sign and grows 16.9×.',34)
        label(58,1029,'Calibration changes these values before storage.',31,'SANS',dim)
    elif t<15:
        top('Calibration','Worked example   ·   rank 2')
        label(56,182,'How the edit spreads',68,'ROMAN')
        mathline(307,r'D=B\,(I+K/\lambda)^{-1}')
        a=[math.cos(math.pi*(i+.5)/18) for i in range(18)]
        b=[math.cos(2*math.pi*(i+.5)/18) for i in range(18)]
        z=ramp((t-10.55)/2.7)
        # K/lambda = aa' + bb'. Both orthogonal vectors have squared norm 9.
        def F(i,j):return int(i==j)-(a[i]*a[j]+b[i]*b[j])*z/(1+9*z)
        for j in range(18):
            for i in range(10):
                val=math.cos((i+.5)*math.pi/10)*F(2,j)+math.sin((i+.5)*2*math.pi/10)*F(10,j)
                x,y=99+j*49,401+i*43
                d.rectangle((x,y,x+45,y+39),mix(grid,teal if val>0 else ochre,min(1,abs(val)**.42)))
        label(540,882,'Two selected columns' if z==0 else 'All 18 columns change' if z==1 else 'Filtering the update',36,'BOLD',fg,'mm')
        line(58,931,1022,931)
        label(58,978,'The filter mixes columns without increasing rank.',34)
        label(58,1029,'Green is positive. Orange is negative. Gray is zero.',30,'SANS',dim)
    else:
        top('Weight editing and voting','40 questions   ·   16 slots')
        label(56,181,'Length and attempt count',65,'ROMAN')
        for j,(title,lo,hi,first,second,units) in enumerate([
            ('Mean tokens per attempt',tokens(A)/320,tokens(B)/320,'Original','Edited',''),
            ('Total attempts',320,125,'Edited','Edited + voting','')]):
            y=325+330*j
            label(58,y,title,40,'BOLD')
            for i,(v,name) in enumerate([(lo,first),(hi,second)]):
                h=y+94+i*96
                label(58,h,name,34)
                z=ramp((t-15-j*.85)/1.2) if i else 1
                line(344,h,856,h,grid,23)
                line(344,h,344+512*(1-z+z*v/lo),h,teal if i else dim,23)
                if z==1:label(1020,h,f'{v:,.0f}',43,'ROMAN',fg,'rm')
        line(58,931,1022,931)
        label(58,978,'Both length measurements use 8 attempts per question.',32)
        label(58,1029,'Voting uses the edited model and stops on agreement.',30,'SANS',dim)
    return im
if __name__=='__main__':
    for dark in (True,False):
        stem='edit-dark' if dark else 'edit-light'
        assert frame(0,dark).tobytes()==frame(24,dark).tobytes()
        for t in [0,7,10,14,18,20]:
            frame(t,dark).save(out/f'{stem}-{t}.png')
        if '--check' in sys.argv:continue
        enc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','20','-i','-','-c:v','libx264','-threads','2','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-movflags','+faststart',str(out/f'{stem}.mp4')],stdin=subprocess.PIPE)
        for n in range(480):enc.stdin.write(frame(n/20,dark).tobytes())
        enc.stdin.close()
        assert enc.wait()==0
