"""Render from the published CSV. The two-question timeline is illustrative."""
import csv,os,subprocess,math
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageColor

root=Path(__file__).resolve().parents[1]
out=root/'build'
out.mkdir(exist_ok=True)
rows=list(csv.DictReader((root/'data/timing.csv').open()))
def read(b,p):
    r,=[r for r in rows if r['concurrency_B']==str(b) and r['arm_id']=='edited' and r['policy_id']==p]
    assert r['n_prompts']=='40'
    return float(r['total_wall_seconds']),int(r['total_generated_tokens'])
pairs=[(read(b,'sync_wave_asc_085'),read(b,'async_per_req_asc_085')) for b in (4,8,16)]
(w,wt),(a,at)=pairs[-1]
assert round(w-a,2)==9 and at-wt==32688
assert [round(100*(y[0]/x[0]-1),1) for x,y in pairs]==[10.8,25.2,-3.2]
@lru_cache(None)
def font(n,kind):
    return ImageFont.truetype(os.environ.get(kind,dict(REGULAR='segoeui.ttf',BOLD='segoeuib.ttf',SERIF='georgia.ttf')[kind]),n)
def mix(c,d,p):
    return tuple(round(x+(y-x)*p) for x,y in zip(ImageColor.getrgb(c),ImageColor.getrgb(d)))
def frame(t,dark):
    bg,fg,sub,blue,orange,grid=('#0F172A','#F1F5F9','#B4C2DA','#62D7EF','#FFB477','#293854') if dark else ('#FFFFFF','#1A1D21','#46556A','#006C88','#A54804','#DFE6ED')
    im=Image.new('RGB',(1080,1080),bg)
    g=ImageDraw.Draw(im)
    def text(x,y,s,n=32,c=fg,k='REGULAR',anchor='lm'):
        f=font(n,k)
        box=g.textbbox((x,y),s,font=f,anchor=anchor)
        assert box[0]>=16 and box[2]<=1064 and box[1]>=0 and box[3]<=1080,(s,box)
        g.text((x,y),s,font=f,fill=c,anchor=anchor)
    def line(x,y,u,v,c=grid,r=2):
        g.line((x,y,u,v),c,r)
    def progress(start,duration):
        x=max(0,min(1,(t-start)/duration))
        return x*x*(3-2*x)
    def arrow(x,y,u,v,c):
        line(x,y,u,v,c,8)
        q=math.atan2(v-y,u-x)
        g.polygon([(u,v)]+[(u-30*math.cos(q+r),v-30*math.sin(q+r)) for r in [-.45,.45]],c)
    if t<7:
        text(58,61,'QWEN3-4B     /     WEIGHT EDITING',28,sub,'BOLD')
        text(55,153,'Shorten each attempt',72,fg,'SERIF')
        text(58,246,'In layers 27 and 30, the edit targets',39)
        text(58,300,'patterns linked to longer answers.',39)
        text(58,395,'Example of one weight update',32,sub,'BOLD')
        x,y=113,816
        for j in range(5):
            line(x,y-j*84,963,y-j*84,grid)
        for j in range(11):line(x+j*85,y,x+j*85,480,grid)
        # Two example eigenvalues in units of the calibration mean: 4 and 1/9.
        z=progress(1.7,2.6)
        arrow(x,y,x+642,y-295,orange)
        text(770,521,'Proposed',34,orange,'BOLD')
        if z>0:
            dx=642*(1-z+z/5)
            dy=295*(1-z+z*.9)
            arrow(x,y,x+dx,y-dy,blue)
            if z>.75:text(x+dx+22,y-dy-24,'Applied',34,blue,'BOLD')
        text(111,861,'Direction often active in sample text',30,sub)
        text(58,948,'The edit shrinks most along directions',39,fg,'BOLD')
        text(58,1005,'the model uses often on that text.',39,fg,'BOLD')
    elif t<13:
        text(58,61,'WEIGHT EDITING     /     MEASURED',28,sub,'BOLD')
        text(55,153,'Eight attempts either way',67,fg,'SERIF')
        text(58,242,'Mean tokens per attempt across 40 questions',37,sub)
        z=progress(7.6,2.2)
        for i,(name,tokens,c) in enumerate([('Original weights',original,orange),('Edited weights',edited,blue)]):
            x=58+510*i
            text(x,350,name,38,c,'BOLD')
            for j in range(8):
                y=423+j*51
                line(x,y,x+424,y,grid,13)
                line(x,y,x+424*(1-z*(1-tokens/original)),y,c,13)
            text(x,855,f'{round((original+z*(tokens-original))/320):,} tokens',43,c,'BOLD')
        if t>9.8:
            text(58,960,'14.8% fewer tokens per attempt',44,fg,'BOLD')
            text(58,1020,'All eight lines show the mean for their group.',30,sub)
    elif t<22:
        t-=13
        text(58,61,'ADAPTIVE VOTING     /     ILLUSTRATION',27,sub,'BOLD')
        text(55,144,'When can the next vote start?',64,fg,'SERIF')
        text(58,219,'Two questions. Each starts with two answers.',37)
        clock=min(14,max(0,(t-.65)*1.95))
        for i,offset in enumerate([8,3]):
            top=309+335*i
            color=[orange,blue][i]
            text(58,top,['Wait for the round','Decide independently'][i],39,color,'BOLD')
            x=lambda z:175+58*z
            for j in range(4):
                y=top+68+j*49
                line(175,y,987,y)
            for j in (0,2):
                y=top+92+j*49
                text(58,y,['Q1','Q2'][j//2],32,fg,'BOLD')
                line(128,y-25,128,y+25,sub,3)
            if i==0 and clock>3:
                g.rounded_rectangle((x(3),top+48,x(min(8,clock)),top+136),5,fill=mix(bg,orange,.13))
                if clock>5.7:text(x(5.5),top+92,'waiting',29,orange,'BOLD','mm')
            events=[(0,0,3,'7'),(1,0,2,'9'),(2,0,6,'12'),(3,0,8,'12')]
            events += [(0,offset+j*2,offset+j*2+2,'7') for j in range(3)]
            for row,start,end,answer in events:
                y=top+68+row*49
                if clock<=start:continue
                right=x(min(clock,end))
                line(x(start)+2,y,right,y,color,7)
                if clock>=end:
                    g.rounded_rectangle((right-45,y-21,right+2,y+21),9,color)
                    text(right-21,y-1,answer,27,bg,'BOLD','mm')
                else:g.ellipse((right-8,y-8,right+8,y+8),color)
            if clock<offset+6:
                line(x(clock),top+41,x(clock),top+241,fg,2)
            else:text(1006,top,'Finished',31,color,'BOLD','rm')
        text(58,959,'Q1 needs more votes if its answers differ.' if clock<3 else
             'Q1 can try again while Q2 finishes.' if clock<8 else
             'Q1 stops at four votes for 7 and one for 9.',36,fg,'BOLD')
        text(58,1021,'Numbers show answers. Matching votes can end sampling.',30,sub)
    else:
        text(58,61,'QWEN3-4B     /     H200     /     16 SLOTS',28,sub,'BOLD')
        text(55,146,'Time for all 40 questions',66,fg,'SERIF')
        text(58,222,'Edited model, independent voting',32,sub)
        text(58,268,'Average attempts per question fell from 8 to 3.125.',36,fg,'BOLD')
        for j,(label,pol) in enumerate([('Eight attempts','fixed_8_async'),('Vote in rounds','sync_wave_asc_085'),('Vote independently','async_per_req_asc_085')]):
            y=337+178*j
            text(58,y,label,36,fg,'BOLD')
            for i,arm in enumerate(['unedited','edited']):
                c=[orange,blue][i]
                v=timings[arm,pol]
                h=y+53+48*i
                text(58,h,['Original','Edited'][i],30,c,'BOLD')
                line(225,h,225+640*v/450*progress(22+j*.55,1),h,c,19)
                text(1020,h,f'{v:.1f} s',33,fg,'BOLD','rm')
        line(58,846,1020,846)
        if t>=24.2:
            text(58,919,'441 to 269 seconds with both changes',43,fg,'BOLD')
            text(58,997,'One run each. Rounds won at 4 and 8 slots.',33,sub)
    return im
if __name__=='__main__':
    selected={(r['arm_id'],r['policy_id']):r for r in rows if r['concurrency_B']=='16'}
    timings={k:float(v['total_wall_seconds']) for k,v in selected.items()}
    original,edited=[int(selected[arm,'fixed_8_async']['total_generated_tokens']) for arm in ('unedited','edited')]
    assert round(100*(1-edited/original),1)==14.8
    assert float(selected['edited','async_per_req_asc_085']['mean_rollouts_per_prompt'])==3.125
    for dark in (True,False):
        stem='voting_dark' if dark else 'voting'
        for t in [0,4,11,17,21,26]:
            frame(t,dark).save(out/f'{stem}{t}.png')
        frame(26,dark).save(out/f'{stem}_poster.png')
        proc=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1080','-r','20','-i','-','-c:v','libx264','-crf','16','-preset','veryfast','-threads','2','-pix_fmt','yuv420p','-movflags','+faststart',str(out/f'{stem}.mp4')],stdin=subprocess.PIPE)
        for n in range(580):
            proc.stdin.write(frame(n/20,dark).tobytes())
        proc.stdin.close()
        assert proc.wait()==0
