#!/usr/bin/env python3
"""Render an offline, script-free SVG from the public GitHub contribution calendar."""
import datetime as dt
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import argparse

class Calendar(HTMLParser):
    days = None
    def __init__(self):
        super().__init__()
        self.days = {}
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            level = int(a["data-level"])
            if 0 <= level <= 4:
                self.days[dt.date.fromisoformat(a["data-date"])] = level

def render(days, dark):
    first, last = min(days), max(days)
    first -= dt.timedelta(days=(first.weekday()+1)%7)
    cols = (last-first).days//7 + 1
    step = 14
    palette = ['#e9eee7','#a4d4a6','#65b67a','#28875b','#10583e'] if not dark else ['#202a2f','#12452e','#166b3c','#218851','#58dc87']
    purple = ['#7540bd','#a36eea','#bd9af2'] if not dark else ['#d6abff','#af71ee','#8050c1']
    route = [(0,5)]
    for x in range(cols):
        if x > 0:
            route.append((x,route[-1][1]))
        candidates = [y for y in range(7) if days.get(first+dt.timedelta(days=x*7+y),0)]
        y = route[-1][1]
        dest = min(candidates,key=lambda z:abs(z-y)) if candidates else y
        while y != dest:
            y += 1 if dest > y else -1
            route.append((x,y))
    n = len(route)
    def point(x,y): return (8+x*step,8+y*step)
    palette_empty=palette[0]
    hits = {xy:i for i,xy in enumerate(route)}
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {cols*step+16} 125" role="img" aria-label="Public GitHub contributions, {first:%b %Y} to {last:%b %Y}">',
      '<title>GitHub contribution snake</title><desc>A purple snake crosses Muhammad’s public contribution calendar. Green intensity shows contribution levels.</desc>',
      '<style>.still{display:none}@media(prefers-reduced-motion:reduce){.motion{display:none}.still{display:inline}}</style>']
    for moving in (False,True):
        svg.append('<g class="'+('motion' if moving else 'still')+'">')
        for d,lvl in sorted(days.items()):
            delta=(d-first).days
            xy=(delta//7,delta%7)
            x,y=point(*xy)
            sprite=f'<rect x="{x}" y="{y}" width="10" height="10" rx="2.2" fill="{palette[lvl]}"'
            if moving and lvl and xy in hits:
                svg.append(sprite+f'><set attributeName="fill" to="{palette_empty}" begin="{4.65*hits[xy]/n:.3f}s" fill="freeze"/></rect>')
            else:
                svg.append(sprite+'/>')
        if moving:
            for j in reversed(range(3)):
                pts=';'.join(' '.join(map(str,point(*route[max(0,i-j)]))) for i in range(n))
                svg.append(f'<rect width="10" height="10" rx="3" fill="{purple[j]}"><animateTransform attributeName="transform" type="translate" values="{pts}" dur="4.65s" calcMode="discrete" fill="freeze"/></rect>')
            width=cols*step
            svg.append(f'<rect x="8" y="112" width="{width}" height="3" rx="1.5" fill="{palette_empty}"/><rect x="8" y="112" width="0" height="3" rx="1.5" fill="{purple[1]}"><animate attributeName="width" from="0" to="{width}" dur="4.65s" fill="freeze"/></rect>')
        svg.append('</g>')
    return '\n'.join(svg+['</svg>'])+'\n'

if __name__ == "__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--source", type=Path)
    opt=args.parse_args()
    if opt.source:
        raw=opt.source.read_text()
    else:
        req=Request("https://github.com/users/muhamedaldias/contributions",headers={"User-Agent":"Signal contribution profile"})
        with urlopen(req,timeout=15) as res:
            raw=res.read().decode()
    cal=Calendar()
    cal.feed(raw)
    if not 330 <= len(cal.days) <= 380:
        raise SystemExit("GitHub did not return the expected public calendar; existing assets were not changed.")
    out=Path(__file__).resolve().parents[1]/"assets"
    for theme in ("light","dark"):
        (out/f"snake-{theme}.svg").write_text(render(cal.days,theme=="dark"))
    print(f"{len(cal.days)} public days; last visible day: {max(cal.days)}")
