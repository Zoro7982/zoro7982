"""Render the public GitHub contribution calendar as a dashboard."""
from datetime import date
from pathlib import Path
import re
from urllib.request import urlopen

html = urlopen('https://github.com/users/zoro7982/contributions', timeout=30).read().decode()
counts = dict(re.findall(r'for="(contribution-day-component-[\d-]+)"[^>]*>(No|[\d,]+) contributions? on', html))
days = sorted((date.fromisoformat(d), int(counts[key].replace('No','0').replace(',','')), int(level))
              for d,key,level in re.findall(r'data-date="([\d-]+)"[^>]*id="(contribution-day-component-[\d-]+)"[^>]*data-level="(\d)"',html))
if not 360 <= len(days) <= 378:
    raise ValueError('Unexpected calendar size')
svg = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 316" font-family="monospace"><rect width="960" height="316" rx="18" fill="#07152e"/>']
def label(x,y,s,size=14,color='#b8cae5'):
    svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{s}</text>')
label(30,32,'◆  CONTRIBUTION LOG',16,'#57efc0')
label(667,32,f'{days[0][0]:%d %b %Y} — {days[-1][0]:%d %b %Y}')
best = run = 0
colors = ['#1d3050','#175f72','#1caa97','#52ebbf','#ffb568']
for i,(day,n,level) in enumerate(days):
    run = run+1 if n else 0
    best = max(run,best)
    x = 70 + i//7*16
    if day.day <= 7 and day.weekday()==6 and x < 892:
        label(x,148,day.strftime('%b'),12)
    svg.append(f'<rect x="{x}" y="{160+i%7*16}" width="13" height="13" rx="3" fill="{colors[level]}"><title>{day} · {n}</title></rect>')
for i,(title,value) in enumerate([('CONTRIBUTIONS',sum(n for _,n,_ in days)),('ACTIVE DAYS',sum(n>0 for _,n,_ in days)),('BEST STREAK',f'{best} days'),('PEAK DAY',max(n for _,n,_ in days))]):
    label(30+i*235,84,value,35,'#fff1cf')
    label(30+i*235,108,title,13)
for i,name in enumerate(['Mon','Wed','Fri']):
    label(28,187+i*32,name,12)
label(30,298,'Each square is one day.',12)
label(741,298,'Less',12)
for i,c in enumerate(colors):
    svg.append(f'<rect x="{782+i*16}" y="287" width="13" height="13" rx="3" fill="{c}"/>')
label(870,298,'More',12)
Path('activity.svg').write_text('\n'.join(svg+['</svg>']))
