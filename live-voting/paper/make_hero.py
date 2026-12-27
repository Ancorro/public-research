"""Build the first figure from the four matched H200 observations."""
from pathlib import Path
import csv
root=Path(__file__).resolve().parent
with (root.parent/'data/timing.csv').open() as f:
    data={(r['arm_id'],r['policy_id']):r for r in csv.DictReader(f) if r['concurrency_B']=='16'}
rows=[data[a,p] for p in ['fixed_8_async','async_per_req_asc_085'] for a in ['unedited','edited']]
assert all(r['gpu_name']=='NVIDIA H200 NVL' and int(r['n_prompts'])==40 for r in rows)
t,n,c=[[float(r[k]) for r in rows] for k in ['total_wall_seconds','total_generated_tokens','n_correct']]
def label(x,y,s,style=''):
    print(fr'\node[anchor=west,inner sep=0pt,{style}] at ({x},{y}) {{{s}}};')
label(0,110,'Qwen3-4B',r'font=\bfseries')
label(0,94,'40 questions')
for x,vals,limit,width,fmt,title,subtitle in [
 (118,t,450,82,'.1f',fr'{100*(1-t[-1]/t[0]):.1f}\% less time','Batch time (seconds)'),
 (251,n,1200000,76,',.0f',fr'{100*(1-n[-1]/n[0]):.1f}\% fewer tokens','Generated tokens'),
 (392,[v*2.5 for v in c],100,54,'.1f',fr'+{(c[-1]-c[0])*2.5:.0f} points','Accuracy')]:
    label(x,110,title,r'font=\large\bfseries,text=sea')
    label(x,94,subtitle)
    for i,v in enumerate(vals):
        y=70-i*21
        col=['ink!70','sea!75!black','ink!70','sea!75!black'][i]
        end=x+width*v/limit
        print(fr'\fill[{col}] ({x},{y-3.6}) rectangle ({end:.3f},{y+3.6});')
        label(x+width+43 if x==251 else x+width+27 if x==118 else x+width+38,y,format(v,fmt)+(r'\%' if x==392 else ''),r'anchor=east,font=\small')
for i,name in enumerate(['Original, 8 tries','Edited, 8 tries','Original, up to 8','Edited, up to 8']):
    label(0,70-21*i,name,r'font=\bfseries' if i==3 else '')
print(r'\draw[ink!60] (0,83)--(484,83) (0,-5)--(484,-5);')
print(r'\draw[ink!25] (0,38.5)--(484,38.5);')
