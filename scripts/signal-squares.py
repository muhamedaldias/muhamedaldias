#!/usr/bin/env python3
"""Build GitHub-safe SVGs; offline by default, using a dated public snapshot."""
import argparse
from collections import defaultdict
from datetime import date, timedelta
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets/squares"
FONT = "ui-monospace,SFMono-Regular,Consolas,Liberation Mono,monospace"
GLYPHS = {
    "M": ("10001","11011","10101","10101","10001","10001","10001"),
    "U": ("10001","10001","10001","10001","10001","10001","01110"),
    "H": ("10001","10001","10001","11111","10001","10001","10001"),
    "A": ("01110","11011","10001","11111","10001","10001","10001"),
    "D": ("11110","10001","10001","10001","10001","10001","11110"),
}
THEMES = {
    "dark": dict(bg="#100d0f", plate="#171013", line="#382228", fg="#fff1eb", muted="#ceb3ad", red="#ff8278",
                 cells=["#271a1e","#653039","#a63846","#df4758","#ff8280"],
                 portrait=["#291318","#491a25","#742936","#aa3745","#e34c55","#ff7772","#ffb197"]),
    "light": dict(bg="#f8efe4", plate="#fff8ef", line="#d9beb4", fg="#30191b", muted="#6e4847", red="#a62c3d",
                  cells=["#ead6cc","#e8a697","#cc645e","#a83846","#811e31"],
                  portrait=["#e9cfc5","#e9a69b","#de7c73","#c35755","#aa3947","#8e263a","#6d182d"]),
}
class CalendarParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            level = int(a["data-level"])
            if level in range(5):
                self.days[a["data-date"]] = level

def validate(days):
    if not 350 <= len(days) <= 380:
        raise ValueError("Expected a full year of public daily contribution levels")
    keys = sorted(map(date.fromisoformat, days))
    if keys[-1] - keys[0] != timedelta(days=len(keys)-1) or any(type(l) is not int or l not in range(5) for l in days.values()):
        raise ValueError("Calendar is not consecutive or has invalid levels")
    return keys

def refresh(file):
    req = Request("https://github.com/users/muhamedaldias/contributions", headers={"User-Agent": "SIGNAL-Squares/2"})
    with urlopen(req, timeout=20) as res:
        raw = res.read(2_000_000).decode()
    parser = CalendarParser()
    parser.feed(raw)
    validate(parser.days)
    snapshot = dict(source="https://github.com/users/muhamedaldias/contributions", days=parser.days)
    return snapshot

def text(x,y,value,size,color,more=""):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" {more}>{escape(value)}</text>'

def rect(x,y,w,h,fill,rx=0,extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" {extra}/>'

def twinkle(cells, seed, duration="12.5"):
    # One CSS animation per group, not one per cell. Deterministic stagger.
    buckets = defaultdict(list)
    for x,y,size,color,progress in cells:
        n = sha256(f"{seed}:{x}:{y}".encode()).digest()[0] / 255
        bucket = min(13, max(0, int(progress*8+n*6)))
        buckets[(bucket,color)].append(f'M{x} {y}h{size}v{size}h-{size}z')
    return ''.join(f'<path class="build" fill="{color}" style="--lag:{b*0.105:.3f}s;--cycle:{duration}s" d="{" ".join(parts)}"/>'
                   for (b,color),parts in sorted(buckets.items()))

def svg(w,h,title,desc,c,body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">
<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>
<style>
.build{{animation:signal var(--cycle,12.5s) var(--lag,0s) both infinite}}
.shimmer{{opacity:0;animation:glint 12.5s ease both infinite}}
@keyframes signal{{0%{{opacity:0}} 4%{{opacity:.24}} 10%,83%{{opacity:1}} 89%{{opacity:.18}} 94%,100%{{opacity:0}}}}
@keyframes glint{{0%,4%,18%,77%,100%{{opacity:0}} 8%{{opacity:.19}} 14%{{opacity:.1}} 83%{{opacity:.13}}}}
@media(prefers-reduced-motion:reduce){{.build{{animation:none;opacity:1}} .shimmer{{animation:none;opacity:0}}}}
</style>
<g font-family="{FONT}">{rect(0,0,w,h,c["bg"],13, f'stroke="{c["line"]}" stroke-width="2"')}
{body}</g></svg>
'''

def hero(c, portrait):
    body=rect(18,18,864,268,c["plate"],9)
    body+=rect(34,37,8,8,c["red"])+text(54,46,"SIGNAL / FIELD NOTES",15,c["fg"],'letter-spacing="2"')
    body+=text(866,46,"IDENT / 002",13,c["muted"],'text-anchor="end" letter-spacing="2"')
    body+=f'<path d="M35 62H864 M302 77V259" stroke="{c["line"]}"/>'
    body+=rect(48,77,233,180,c["bg"],5)
    for x,y,xx,yy in [(49,78,1,1),(280,78,-1,1),(49,256,1,-1),(280,256,-1,-1)]:
        body+=f'<path d="M{x+xx*12} {y}H{x}v{yy*12}" fill="none" stroke="{c["red"]}" opacity=".7"/>'
    pixels=[]
    for y,row in enumerate(portrait):
        for x,k in enumerate(row):
            if k:
                pixels.append((79+x*4,79+y*4,3.65,c["portrait"][k-1],x/84+y/110))
    body+=twinkle(pixels,"face")
    word=[]
    for p,ch in enumerate("MUHAMMAD"):
        for y,line in enumerate(GLYPHS[ch]):
            for x,cell in enumerate(line):
                if cell=="1":
                    word.append((329+(p*6+x)*11,101+y*11,9.7,c["cells"][4 if y<3 else 3 if y<6 else 2],p/12+y/20+.18))
    body+=twinkle(word,"name")
    body+=rect(332,133,504,2,c["red"],0,'class="shimmer"')+rect(91,161,160,2,c["red"],0,'class="shimmer"')
    body+=text(329,207,"MUHAMMAD FAISAL AL-DA’IS",23,c["fg"],'font-weight="700" letter-spacing="1"')
    body+=text(329,231,"Offline computer vision / Arabic–English tools",15,c["muted"])
    body+=text(329,256,"@muhamedaldias",15,c["red"])
    return svg(900,304,"Muhammad Faisal Al-Da’is", "The public portfolio portrait and Muhammad’s name assemble from crimson contribution tiles. Offline computer vision and Arabic–English software.",c,body)

def run(values):
    longest=current=0
    for level in values:
        current=current+1 if level else 0
        longest=max(current,longest)
    return longest,current

def board(c, keys, vals):
    first=keys[0]-timedelta(days=(keys[0].weekday()+1)%7)
    total=len(keys)
    active=sum(v>0 for v in vals)
    longest,current=run(vals)
    quarters=[(i*total//4,(i+1)*total//4) for i in range(4)]
    q=[sum(v>0 for v in vals[start:end]) for start,end in quarters]
    body=text(25,33,"■  PUBLIC ACTIVITY",18,c["fg"],'font-weight="700"')
    body+=text(875,33,f"SNAPSHOT / {keys[-1]:%Y-%m-%d}",14,c["muted"],'text-anchor="end"')
    body+=f'<path d="M25 49H875" stroke="{c["line"]}"/>'
    for i,(n,label) in enumerate([(active,"ACTIVE DAYS"),(longest,"LONGEST STREAK"),(current,"STREAK AT SNAPSHOT"),(total,"DAYS OBSERVED")]):
        x=24+i*215
        body+=rect(x,63,205,78,c["plate"],4)
        body+=text(x+12,103,str(n),28,c["red"],'font-weight="700"')+text(x+12,124,label,13,c["muted"])
    body+=text(26,173,"ACTIVE DAYS / FOUR PERIODS",14,c["fg"])
    body+=text(495,173,"CONTRIBUTION INTENSITY",14,c["fg"])
    for i,n in enumerate(q):
        x=30+i*98
        for j in range(10):
            body+=rect(x,260-j*8,66,5,c["cells"][0])
        body+=twinkle([(x,260-j*8,5,c["cells"][2+j%3],j/13+i/18) for j in range((n+9)//10)],f"bar{i}","14")
        for j in range((n+9)//10):
            body+=f'<path class="build" style="--lag:{.24+j*.09:.2f}s;--cycle:14s" fill="{c["cells"][2+j//4]}" d="M{x+5} {260-j*8}h61v5h-61z"/>'
        body+=text(x,186,str(n),16,c["red"])
        body+=text(x,286,f"{keys[quarters[i][0]]:%d %b}",13,c["muted"])
    bins=[vals.count(i) for i in range(5)]
    cells=[]
    remainders=sorted(range(5), key=lambda i: (bins[i]*100)%total, reverse=True)
    counts=[n*100//total for n in bins]
    for i in remainders[:100-sum(counts)]:
        counts[i]+=1
    for i,k in enumerate([i for i,n in enumerate(counts) for _ in range(n)]):
        cells.append((495+i%20*18,193+i//20*17,13,c["cells"][k],i/140))
    body+=twinkle(cells,"waffle","14")
    body+=text(495,286,"QUIET",13,c["muted"])+text(838,286,"HIGH",13,c["muted"])
    body+=f'<path d="M25 307H875" stroke="{c["line"]}"/>'
    body+=text(25,333,"■  CONTRIBUTION TRAIL",16,c["fg"],'font-weight="700"')
    cells=[]
    months=set()
    for day,v in zip(keys,vals):
        week,row=divmod((day-first).days,7)
        x,y=58+week*15,363+row*14
        if day.day<=7 and day.month not in months and x<834:
            months.add(day.month)
            body+=text(x,353,day.strftime("%b"),11,c["muted"])
        body+=rect(x,y,11,11,c["cells"][0])
        if v:
            cells.append((x,y,11,c["cells"][v],week/54))
    for y,l in [(373,"SU"),(415,"WE"),(457,"SA")]:
        body+=text(29,y,l,10,c["muted"])
    body+=twinkle(cells,"calendar","15")
    body+=text(26,482,f"PUBLIC GITHUB CALENDAR / {keys[0]:%d %b %Y} – {keys[-1]:%d %b %Y}",12,c["muted"])
    summary=f"{active} active days. Longest streak {longest} days. Streak at snapshot {current} days. {total} days observed."
    return svg(900,503,"Public GitHub activity",summary,c,body), summary

def footer(c):
    body=text(25,30,"$ git push origin main",17,c["fg"],'font-weight="700"')
    body+=text(875,30,"SIGNAL / END OF TRANSMISSION",11,c["muted"],'text-anchor="end"')
    cells=[]
    for i in range(84):
        x=25+i*10
        body+=rect(x,46,8,8,c["cells"][0])
        cells.append((x,46,8,c["cells"][2+i%3],i/86))
    body+=twinkle(cells,"footer","13")
    body+=text(25,78,"Everything up-to-date",13,c["muted"])
    return svg(900,94,"Decorative terminal footer","A contribution-square progress bar beneath git push origin main. Decorative; no command is executed.",c,body)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refresh",action="store_true",help="Fetch the current public calendar before rendering")
    args=ap.parse_args()
    path=DATA/"calendar.json"
    snapshot=refresh(path) if args.refresh else json.loads(path.read_text())
    days=snapshot["days"]
    keys=validate(days)
    vals=[days[d.isoformat()] for d in keys]
    portrait=[[int(k) for k in line] for line in (DATA/"portrait.txt").read_text().splitlines()]
    if len(portrait)!=44 or any(len(row)!=44 or max(row)>7 for row in portrait):
        raise ValueError("Invalid portrait tile matrix")
    outputs={}
    for theme,c in THEMES.items():
        chart,summary=board(c,keys,vals)
        outputs[f"hero-{theme}.svg"]=hero(c,portrait)
        outputs[f"activity-{theme}.svg"]=chart
        outputs[f"footer-{theme}.svg"]=footer(c)
    # Validate input and generate everything before replacing existing assets.
    for name,content in outputs.items():
        (DATA/name).write_text(content,encoding="utf-8")
    if args.refresh:
        path.write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+"\n")
    print(keys[0],keys[-1],summary)

if __name__=="__main__":
    main()
