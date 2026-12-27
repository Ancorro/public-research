import json,subprocess,os
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
r=json.load(open('data/results.json'))
v=[r[a][b]['mean_actual_generated_tokens_per_prompt'] for a,b in [('unedited','fixed_maj@8'),('unedited','asc_tau0.75'),('nullspace_right_alphaedit','asc_tau0.75')]]
assert v==[31088.2,17413.9,13768.1]
assert [round(100*(1-v[i]/v[j]),1) for i,j in [(1,0),(2,1),(2,0)]]==[44,20.9,55.7]
@lru_cache(None)
def font(s,b):
 return ImageFont.truetype(os.getenv('BOLD' if b else 'REGULAR','segoeuib.ttf' if b else 'segoeui.ttf'),s)
for theme,bg,ink,accent,muted,pale in [('dark','#0F172A','#F1F5F9','#59e4c4','#a7bad5','#263752'),('light','white','#1A1D21','#007765','#465c78','#e3ecf5')]:
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x720','-r','20','-i','-','-c:v','libx264','-threads','2','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',theme+'.mp4'],stdin=subprocess.PIPE)
 for n in range(280):
  t=n/20
  im=Image.new('RGB',(720,720),bg); d=ImageDraw.Draw(im)
  def label(x,y,s,size,c=ink,b=True,anchor='lm'):
   f=font(size,b)
   l,_,h,_=d.textbbox((x,y),s,font=f,anchor=anchor)
   assert l>=0 and h<720,s
   d.text((x,y),s,font=f,fill=c,anchor=anchor)
  label(42,52,'QWEN3-4B    /    VOTING ON ANSWERS',20,accent)
  if t<6:
   label(42,132,'When can we stop?',53)
   label(42,205,'Example   /   What is 3 times 4?',31,muted,False)
   for i in range(8):
    x=42+i*81
    hit=i<2 and t>0.7+i*1.1
    skip=t>3.25 and i>=2
    d.rounded_rectangle((x,276,x+67,364),12,accent if hit else pale)
    label(x+34,318,'12' if hit else ('-' if skip else '?'),32,bg if hit else muted,True,'mm')
   if t>1.8:
    label(42,427,'Two votes for 12. No other answer.',30)
    label(42,484,'Vote confidence   87.5%   >   75% cutoff',27,muted)
   if t>3.25:label(42,565,'Skip six attempts',43,accent)
   label(42,658,'Agreement can still give a wrong answer.',24,muted,False)
  else:
   label(42,124,'Tokens per question',48)
   label(42,185,'Replay of 160 math and science questions',26,muted,False)
   for i,s in enumerate(['Eight attempts','Stop on vote confidence','Same rule + edited weights']):
    z=min(1,max(0,(t-6-i*1.25)*1.4)); y=262+i*105
    if not z:continue
    label(42,y,s,26);label(677,y,format(v[i],',.0f'),29,ink,True,'rm')
    d.rounded_rectangle((42,y+30,678,y+55),10,pale)
    d.rounded_rectangle((42,y+30,42+636*v[i]/v[0]*z,y+55),10,accent if i==2 else muted)
   if t>9.5:
    label(42,589,'20.9% fewer with the edit',38,accent)
    label(42,648,'55.7% fewer vs. eight original attempts',26,muted,False)
  if n in (95,230):im.save('build/'+theme+str(n)+'.png')
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
