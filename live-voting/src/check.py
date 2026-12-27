"""Recompute the reported comparisons from published policy summaries."""
import csv
from pathlib import Path
rows=list(csv.DictReader((Path(__file__).resolve().parents[1]/'data/timing.csv').open()))
assert len(rows)==24
def value(b,a,p,key='total_wall_seconds'):
    row,=[r for r in rows if (r['concurrency_B'],r['arm_id'],r['policy_id'])==(str(b),a,p)]
    assert int(row['n_prompts'])==40
    return float(row[key])
for b in [4,8,16]:
    for arm in ['unedited','edited']:
        wave=value(b,arm,'sync_wave_asc_085')
        independent=value(b,arm,'async_per_req_asc_085')
        print(b,arm,'time change vs waves (%)',100*(independent/wave-1))
for key in ['total_wall_seconds','total_generated_tokens']:
    x=value(16,'edited','async_per_req_asc_085',key)
    for arm,p in [('unedited','fixed_8_async'),('unedited','async_per_req_asc_085'),('edited','sync_wave_asc_085')]:
        y=value(16,arm,p,key)
        print(key,arm,p,'ratio',y/x,'change (%)',100*(x/y-1))
