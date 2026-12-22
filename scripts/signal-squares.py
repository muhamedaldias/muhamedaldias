#!/usr/bin/env python3
"""Build GitHub-safe SVGs; offline by default, using a dated public snapshot."""
import argparse
from base64 import b64encode
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from html import escape
from html.parser import HTMLParser
import json
import re
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets/squares"
FONT = "ui-monospace,SFMono-Regular,Consolas,Liberation Mono,monospace"
# Wordmark outlines from Instrument Serif Italic by Rodrigo Fuenzalida and Jordan Egstad
# (Google Fonts, SIL OFL 1.1). Rendered artwork, not an embedded font.
WORDMARK = 'M259 10Q254 10 250 13Q246 16 246 26L236 636Q236 643 231.5 643Q227 643 225 637L78 86Q71 58 77.5 43.5Q84 29 108 25L120 23Q132 22 132 12Q132 0 113 0H-28Q-43 0 -43 10Q-43 21 -27 23L-13 25Q14 29 27 43.5Q40 58 47 86L198 654Q203 675 198 682Q193 689 171 693L154 696Q138 699 138 709Q138 720 156 720H276Q305 720 305 690L311 193Q311 186 315.5 185.5Q320 185 323 191L565 695Q577 720 603 720H724Q736 720 736 710Q736 700 719 697L695 693Q673 689 665 682Q657 675 652 654L536 66Q532 45 536.5 38Q541 31 561 27L578 24Q588 23 591 19.5Q594 16 594 12Q594 0 576 0H398Q384 0 384 10Q384 20 400 23L424 27Q446 31 454.5 38Q463 45 467 66L580 633Q582 640 577 641.5Q572 643 569 637L277 26Q273 16 268.5 13Q264 10 259 10ZM768 -9Q731 -9 717.5 24.5Q704 58 719 113L798 403Q806 432 802 448Q798 464 784 464Q761 464 737.5 429Q714 394 697 332Q694 321 684 321Q670 321 675 341Q698 425 735.5 470.5Q773 516 818 516Q854 516 866 483Q878 450 862 393L782 103Q763 34 795 34Q815 34 841 61Q867 88 895.5 135Q924 182 952 242Q980 302 1003 368Q1026 434 1041 499Q1044 510 1055 510H1095Q1109 510 1106 497L1012 95Q1001 48 1029 48Q1071 48 1117 175Q1121 188 1131 188Q1137 188 1139.5 183Q1142 178 1139 170Q1112 85 1075 38Q1038 -9 997 -9Q925 -9 949 96L975 207Q977 214 972.5 215Q968 216 965 210Q907 90 858 40.5Q809 -9 768 -9ZM1483 -9Q1447 -9 1429 21Q1411 51 1427 114L1504 404Q1515 443 1507.5 458Q1500 473 1486 473Q1464 473 1436.5 445.5Q1409 418 1379.5 370.5Q1350 323 1322.5 263.5Q1295 204 1272 138.5Q1249 73 1235 11Q1232 0 1221 0H1179Q1165 0 1168 13L1314 640Q1319 658 1314.5 665Q1310 672 1296 673L1266 676Q1251 677 1253 689Q1255 698 1267 700Q1303 706 1331 714.5Q1359 723 1376 737Q1384 743 1391 743Q1403 743 1400 728L1302 303Q1301 296 1305 295Q1309 294 1312 300Q1352 382 1388 429Q1424 476 1455.5 496Q1487 516 1513 516Q1550 516 1567 486Q1584 456 1567 394L1491 104Q1484 76 1490 62Q1496 48 1512 48Q1532 48 1551 74.5Q1570 101 1592 175Q1595 186 1605 186Q1613 186 1614.5 180Q1616 174 1614 166Q1595 98 1573 59.5Q1551 21 1528.5 6Q1506 -9 1483 -9ZM1726 -9Q1690 -9 1670 22Q1650 53 1650 113Q1650 170 1666 227.5Q1682 285 1710 337Q1738 389 1773.5 429Q1809 469 1848.5 492.5Q1888 516 1927 516Q1946 516 1963 508.5Q1980 501 1991 485Q1997 476 2003 476Q2009 476 2015 485Q2026 501 2033 505.5Q2040 510 2046 510Q2059 510 2056 496L1967 113Q1952 48 1987 48Q2010 48 2028.5 79Q2047 110 2066 175Q2069 186 2079 186Q2086 186 2088 180Q2090 174 2088 166Q2069 72 2037 31.5Q2005 -9 1960 -9Q1921 -9 1904.5 24Q1888 57 1901 114L1914 169Q1916 176 1911.5 177Q1907 178 1904 172Q1849 71 1806.5 31Q1764 -9 1726 -9ZM1751 42Q1775 42 1804 71Q1833 100 1861.5 146Q1890 192 1914 245Q1938 298 1952.5 347Q1967 396 1967 430Q1967 491 1924 491Q1898 491 1869 467.5Q1840 444 1813.5 404Q1787 364 1765.5 313.5Q1744 263 1731 208.5Q1718 154 1718 102Q1718 67 1726.5 54.5Q1735 42 1751 42ZM2702 -9Q2666 -9 2648 21Q2630 51 2646 114L2723 404Q2734 443 2726.5 458Q2719 473 2705 473Q2685 473 2659 445.5Q2633 418 2604.5 371Q2576 324 2549 264Q2522 204 2499 139Q2476 74 2461 11Q2458 0 2447 0H2408Q2394 0 2397 13L2489 404Q2498 443 2491.5 458Q2485 473 2471 473Q2452 473 2426 445.5Q2400 418 2372 371Q2344 324 2317 264Q2290 204 2267 139Q2244 74 2230 11Q2227 0 2216 0H2175Q2161 0 2164 13L2259 412Q2264 434 2260.5 446.5Q2257 459 2242 459Q2224 459 2202.5 432.5Q2181 406 2154 332Q2150 319 2140 319Q2125 319 2132 337Q2154 406 2178.5 445Q2203 484 2228 500Q2253 516 2274 516Q2307 516 2321 491.5Q2335 467 2322 411L2297 303Q2296 296 2300 295Q2304 294 2307 300Q2365 420 2412 468Q2459 516 2498 516Q2535 516 2550.5 486Q2566 456 2552 394L2531 303Q2530 296 2534 295Q2538 294 2541 300Q2579 381 2612.5 428.5Q2646 476 2676 496Q2706 516 2732 516Q2769 516 2786 486Q2803 456 2786 394L2710 104Q2703 76 2709 62Q2715 48 2731 48Q2751 48 2770.5 74.5Q2790 101 2811 175Q2814 186 2824 186Q2832 186 2833.5 180Q2835 174 2833 166Q2814 98 2792 59.5Q2770 21 2747.5 6Q2725 -9 2702 -9ZM3447 -9Q3411 -9 3393 21Q3375 51 3391 114L3468 404Q3479 443 3471.5 458Q3464 473 3450 473Q3430 473 3404 445.5Q3378 418 3349.5 371Q3321 324 3294 264Q3267 204 3244 139Q3221 74 3206 11Q3203 0 3192 0H3153Q3139 0 3142 13L3234 404Q3243 443 3236.5 458Q3230 473 3216 473Q3197 473 3171 445.5Q3145 418 3117 371Q3089 324 3062 264Q3035 204 3012 139Q2989 74 2975 11Q2972 0 2961 0H2920Q2906 0 2909 13L3004 412Q3009 434 3005.5 446.5Q3002 459 2987 459Q2969 459 2947.5 432.5Q2926 406 2899 332Q2895 319 2885 319Q2870 319 2877 337Q2899 406 2923.5 445Q2948 484 2973 500Q2998 516 3019 516Q3052 516 3066 491.5Q3080 467 3067 411L3042 303Q3041 296 3045 295Q3049 294 3052 300Q3110 420 3157 468Q3204 516 3243 516Q3280 516 3295.5 486Q3311 456 3297 394L3276 303Q3275 296 3279 295Q3283 294 3286 300Q3324 381 3357.5 428.5Q3391 476 3421 496Q3451 516 3477 516Q3514 516 3531 486Q3548 456 3531 394L3455 104Q3448 76 3454 62Q3460 48 3476 48Q3496 48 3515.5 74.5Q3535 101 3556 175Q3559 186 3569 186Q3577 186 3578.5 180Q3580 174 3578 166Q3559 98 3537 59.5Q3515 21 3492.5 6Q3470 -9 3447 -9ZM3690 -9Q3654 -9 3634 22Q3614 53 3614 113Q3614 170 3630 227.5Q3646 285 3674 337Q3702 389 3737.5 429Q3773 469 3812.5 492.5Q3852 516 3891 516Q3910 516 3927 508.5Q3944 501 3955 485Q3961 476 3967 476Q3973 476 3979 485Q3990 501 3997 505.5Q4004 510 4010 510Q4023 510 4020 496L3931 113Q3916 48 3951 48Q3974 48 3992.5 79Q4011 110 4030 175Q4033 186 4043 186Q4050 186 4052 180Q4054 174 4052 166Q4033 72 4001 31.5Q3969 -9 3924 -9Q3885 -9 3868.5 24Q3852 57 3865 114L3878 169Q3880 176 3875.5 177Q3871 178 3868 172Q3813 71 3770.5 31Q3728 -9 3690 -9ZM3715 42Q3739 42 3768 71Q3797 100 3825.5 146Q3854 192 3878 245Q3902 298 3916.5 347Q3931 396 3931 430Q3931 491 3888 491Q3862 491 3833 467.5Q3804 444 3777.5 404Q3751 364 3729.5 313.5Q3708 263 3695 208.5Q3682 154 3682 102Q3682 67 3690.5 54.5Q3699 42 3715 42ZM4165 -9Q4128 -9 4108 22Q4088 53 4088 113Q4088 170 4104 227.5Q4120 285 4148 337Q4176 389 4211.5 429Q4247 469 4286.5 492.5Q4326 516 4365 516Q4392 516 4412 502Q4426 493 4429 508L4461 640Q4466 658 4461.5 665Q4457 672 4443 673L4413 676Q4398 677 4400 689Q4402 698 4414 700Q4450 706 4478 714.5Q4506 723 4523 737Q4531 743 4538 743Q4550 743 4547 728L4405 113Q4390 48 4425 48Q4448 48 4466.5 79Q4485 110 4504 175Q4507 186 4517 186Q4524 186 4526 180Q4528 174 4526 166Q4507 72 4473.5 31.5Q4440 -9 4395 -9Q4356 -9 4339.5 24Q4323 57 4336 114L4347 160Q4349 167 4344.5 168Q4340 169 4337 163Q4289 69 4246 30Q4203 -9 4165 -9ZM4189 42Q4213 42 4242 71Q4271 100 4299.5 146Q4328 192 4352 245Q4376 298 4390.5 347Q4405 396 4405 430Q4405 491 4362 491Q4336 491 4307 467.5Q4278 444 4251.5 404Q4225 364 4203.5 313.5Q4182 263 4169 208.5Q4156 154 4156 102Q4156 67 4165.5 54.5Q4175 42 4189 42Z'
WORDMARK_TRANSFORM = 'matrix(0.11196793 0 0 -0.11196793 333.8146 176.0922)'
THEMES = {
    "dark": dict(bg="#100d0f", plate="#171013", line="#382228", fg="#fff1eb", muted="#ceb3ad", red="#ff8278",
                 cells=["#271a1e","#653039","#a63846","#df4758","#ff8280"],
                 portrait=["#291318","#491a25","#742936","#aa3745","#e34c55","#ff7772","#ffb197"]),
    "light": dict(bg="#f8efe4", plate="#fff8ef", line="#d9beb4", fg="#30191b", muted="#6e4847", red="#a62c3d",
                  cells=["#ead6cc","#e8a697","#cc645e","#a83846","#811e31"],
                  portrait=["#e9cfc5","#e9a69b","#de7c73","#c35755","#aa3947","#8e263a","#6d182d"]),
}
CALENDAR_URL = "https://github.com/users/muhamedaldias/contributions"
WINDOW = 365


class CalendarParser(HTMLParser):
    """Read dates/levels from day cells and counts from their GitHub tooltips."""

    def __init__(self):
        super().__init__()
        self.days = {}
        self.ids = {}
        self.counts = {}
        self.tooltip = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            day = a["data-date"]
            ident = a.get("id")
            level = int(a["data-level"])
            if not ident or ident in self.ids or day in self.days or level not in range(5):
                raise ValueError("Unexpected or duplicate GitHub calendar cell")
            self.days[day] = level
            self.ids[ident] = day
        elif tag == "tool-tip" and a.get("for", "").startswith("contribution-day-component-"):
            self.tooltip = (a["for"], [])

    def handle_data(self, data):
        if self.tooltip:
            self.tooltip[1].append(data)

    def handle_endtag(self, tag):
        if tag != "tool-tip" or not self.tooltip:
            return
        ident, parts = self.tooltip
        self.tooltip = None
        message = " ".join("".join(parts).split())
        m = re.match(r"(No|[0-9][0-9,]*) contributions? on ", message, re.I)
        if m:
            if ident in self.counts:
                raise ValueError("Duplicate GitHub calendar tooltip")
            self.counts[ident] = 0 if m[1].lower() == "no" else int(m[1].replace(",", ""))


def validate(snapshot):
    days, counts = snapshot["days"], snapshot["counts"]
    keys = sorted(map(date.fromisoformat, days))
    if len(keys) != WINDOW or keys[-1] - keys[0] != timedelta(days=WINDOW-1):
        raise ValueError("Expected exactly 365 consecutive days")
    if set(days) != set(counts) or any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("Missing or invalid daily contribution counts")
    if any(type(l) is not int or l not in range(5) or bool(l) != bool(counts[k]) for k,l in days.items()):
        raise ValueError("Calendar intensity and counts disagree")
    return keys


def parse_calendar(raw, through):
    parser = CalendarParser()
    parser.feed(raw)
    parser.close()
    dates = [(through-timedelta(days=i)).isoformat() for i in range(WINDOW-1,-1,-1)]
    day_to_id = {day:ident for ident,day in parser.ids.items()}
    try:
        days = {day:parser.days[day] for day in dates}
        counts = {day:parser.counts[day_to_id[day]] for day in dates}
    except KeyError as exc:
        raise ValueError(f"GitHub did not return a complete current calendar ({exc.args[0]})") from None
    snapshot = {"source":CALENDAR_URL,"through_utc":through.isoformat(),"days":days,"counts":counts}
    validate(snapshot)
    return snapshot


def refresh(through):
    req = Request(CALENDAR_URL, headers={"User-Agent":"SIGNAL-Squares/3", "Accept-Language":"en-US"})
    with urlopen(req, timeout=25) as res:
        raw = res.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Unexpectedly large GitHub calendar response")
    return parse_calendar(raw.decode("utf-8"),through)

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

def hero(c, portrait_jpeg):
    body=rect(18,18,864,268,c["plate"],9)
    body+=rect(34,37,8,8,c["red"])+text(54,46,"SIGNAL / FIELD NOTES",15,c["fg"],'letter-spacing="2"')
    body+=text(866,46,"IDENT / 002",13,c["muted"],'text-anchor="end" letter-spacing="2"')
    body+=f'<path d="M35 62H864 M302 77V259" stroke="{c["line"]}"/>'
    # The board itself is the background. The original avatar stays smooth when revealed.
    face_colors = (
        ("#201215", "#5e252d", "#aa3e46", "#ef6e64", "#ffc3a7")
        if c is THEMES["dark"] else
        ("#381820", "#78333a", "#b4514d", "#de806d", "#f3bc9d")
    )
    face_tiles = [(x,y,8.12,"white",(x-73)/370+(y-75)/480)
                  for x in range(73,257,8) for y in range(75,259,8)]
    curve = ''.join(
        f'<feFunc{channel} type="table" tableValues="'
        + " ".join(f"{int(color[1+i*2:3+i*2],16)/255:.5f}" for color in face_colors) + '"/>'
        for i,channel in enumerate("RGB")
    )
    body+=('<defs>'
           '<radialGradient id="face-falloff"><stop offset=".82" stop-color="white"/>'
           '<stop offset="1" stop-color="white" stop-opacity="0"/></radialGradient>'
           '<mask id="face-edge" maskUnits="userSpaceOnUse" x="73" y="75" width="184" height="184">'
           '<rect x="73" y="75" width="184" height="184" fill="url(#face-falloff)"/></mask>'
           '<mask id="face-tiles" maskUnits="userSpaceOnUse" x="73" y="75" width="184" height="184">'
           + twinkle(face_tiles,"face") + '</mask>'
           '<filter id="face-tone" color-interpolation-filters="sRGB">'
           '<feColorMatrix type="matrix" values=".2126 .7152 .0722 0 0 .2126 .7152 .0722 0 0 .2126 .7152 .0722 0 0 0 0 0 1 0"/>'
           '<feComponentTransfer>'+curve+'</feComponentTransfer></filter>'
           '</defs><g mask="url(#face-edge)"><g mask="url(#face-tiles)">'
           '<image xmlns:xlink="http://www.w3.org/1999/xlink" '
           'x="73" y="75" width="184" height="184" filter="url(#face-tone)" '
           'xlink:href="data:image/jpeg;base64,'+portrait_jpeg+'"/></g></g>')
    # A tiled mask reveals the smooth italic outline with the original timing.
    name_tiles = [(x,y,10.12,"white",(x-320)/780+(y-80)/210)
                  for x in range(320,858,10) for y in range(80,191,10)]
    body+=('<defs><linearGradient id="name-ink" x1="0" y1="1" x2="0" y2="0">'
           f'<stop offset="0" stop-color="{c["cells"][4]}"/><stop offset=".55" stop-color="{c["cells"][3]}"/>'
           f'<stop offset="1" stop-color="{c["cells"][2]}"/></linearGradient>'
           '<mask id="name-tiles" maskUnits="userSpaceOnUse" x="320" y="80" width="540" height="112">'
           +twinkle(name_tiles,"name")+'</mask></defs>'
           f'<g mask="url(#name-tiles)"><path fill="url(#name-ink)" transform="{WORDMARK_TRANSFORM}" d="{WORDMARK}"/></g>')
    body+=rect(332,133,504,2,c["red"],0,'class="shimmer"')+rect(91,161,160,2,c["red"],0,'class="shimmer"')
    return svg(900,304,"Muhammad Faisal Al-Da’is", "A softly cropped crimson portrait and an italic Muhammad wordmark appear through contribution tiles. Offline computer vision and Arabic–English software.",c,body)

def run(values):
    longest=current=0
    for level in values:
        current=current+1 if level else 0
        longest=max(current,longest)
    return longest,current

MONTH_LABELS = ("Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec")


def monthly_active_days(keys, vals):
    """The snapshot month plus four preceding calendar months, oldest first."""
    month = keys[-1].replace(day=1)
    buckets = {}
    for _ in range(5):
        buckets[(month.year, month.month)] = 0
        month = (month-timedelta(days=1)).replace(day=1)
    for day, level in zip(keys, vals):
        k = (day.year, day.month)
        if k in buckets and level > 0:
            buckets[k] += 1
    return [(MONTH_LABELS[m-1],n) for (y,m),n in sorted(buckets.items())]


def board(c, keys, vals, counts):
    first=keys[0]-timedelta(days=(keys[0].weekday()+1)%7)
    total=len(keys)
    active=sum(v>0 for v in vals)
    contributions=sum(counts)
    longest,current=run(vals)
    monthly=monthly_active_days(keys,vals)
    body=text(25,33,"■  PUBLIC ACTIVITY",18,c["fg"],'font-weight="700"')
    body+=text(875,33,f"SNAPSHOT / {keys[-1]:%Y-%m-%d}",14,c["muted"],'text-anchor="end"')
    body+=f'<path d="M25 49H875" stroke="{c["line"]}"/>'
    for i,(n,label) in enumerate([(active,"ACTIVE DAYS"),(longest,"LONGEST STREAK"),(current,"STREAK AT SNAPSHOT"),(f"{contributions:,}","VISIBLE CONTRIBUTIONS")]):
        x=24+i*215
        body+=rect(x,63,205,78,c["plate"],4)
        body+=text(x+12,103,str(n),28,c["red"],'font-weight="700"')+text(x+12,124,label,13,c["muted"])
    body+=text(26,173,"ACTIVE DAYS / LAST 5 MONTHS",14,c["fg"])
    for i,(month,n) in enumerate(monthly):
        x=30+i*88
        for j in range(10):
            y=262-j*7
            body+=rect(x,y,57,5,c["cells"][0])
            # Use one 31-day scale for all months; fill the last tile proportionally.
            height=5*min(1,max(0,n*10/31-j))
            if height:
                body+=rect(x,round(y+5-height,3),57,round(height,3),c["cells"][2+j//4],
                           extra=f'class="build" style="--lag:{.24+j*.09:.2f}s;--cycle:14s"')
        body+=text(x+28.5,193,str(n),16,c["red"],'text-anchor="middle"')
        body+=text(x+28.5,286,month,13,c["muted"],'text-anchor="middle"')
    # One date per cell, not a histogram of activity levels.
    recent=list(zip(keys,vals,counts))[-14:]
    body+=('<style>.recent-shine{opacity:0;animation:recent-sweep 14s var(--trail-delay,0s) both infinite}'
           '@keyframes recent-sweep{0%,7%,28%,100%{opacity:0} 13%{opacity:.31} 19%{opacity:.08}}'
           '@media(prefers-reduced-motion:reduce){.recent-shine{animation:none;opacity:0}}</style>')
    body+=text(495,173,"RECENT ACTIVITY / 14 DAYS",14,c["fg"])
    body+=text(875,173,f"{recent[0][0]:%d %b}–{recent[-1][0]:%d %b}",11,c["muted"],'text-anchor="end"')
    for i,(day,level,count) in enumerate(recent):
        row,col=divmod(i,7)
        x,y=496+54*col,189+49*row
        body+=f'<g class="recent-day" data-date="{day.isoformat()}" data-count="{count}">'
        body+=f'<title>{day:%d %b %Y}: {count:,} visible contributions</title>'
        body+=rect(x,y,39,39,c["cells"][0],4,f'stroke="{c["line"]}"')
        if level:
            delay=.20+col*.14+row*.19
            body+=rect(x,y,39,39,c["cells"][level],4,
                       f'class="build" style="--lag:{delay:.2f}s;--cycle:14s"')
            shine_delay=.38+col*.18+row*.21
            body+=rect(x+1,y+1,37,37,"none",4,
                       f'class="recent-shine" style="--trail-delay:{shine_delay:.2f}s" stroke="{c["red"]}" stroke-width="2"')
        if i==len(recent)-1:
            body+=rect(x-2,y-2,43,43,"none",6,f'stroke="{c["red"]}" stroke-width="1"')
        halo=f'text-anchor="middle" paint-order="stroke" stroke="{c["bg"]}" stroke-width="1.8" stroke-linejoin="round"'
        body+=text(x+19.5,y+16,f"{day.day:02d}",14,c["fg"],halo+' font-weight="700"')
        body+=text(x+19.5,y+32,f"{count:,}",11,c["fg"],halo)
        body+='</g>'
    body+=text(495,298,"DATE / VISIBLE CONTRIBUTIONS",10,c["muted"],'letter-spacing=".55"')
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
        body+=rect(x,y,13,13,c["cells"][0])
        if v:
            cells.append((x,y,13,c["cells"][v],week/54))
    for y,l in [(373,"SU"),(415,"WE"),(457,"SA")]:
        body+=text(29,y,l,10,c["muted"])
    body+=twinkle(cells,"calendar","15")
    body+=text(26,482,f"PUBLIC GITHUB CALENDAR / {keys[0]:%d %b %Y} – {keys[-1]:%d %b %Y} UTC",12,c["muted"])
    summary=f"{active} active days. Longest streak {longest} days. Streak at snapshot {current} day{'' if current == 1 else 's'}. {contributions:,} visible contributions over {total} days."
    summary += " Recent monthly active days: " + ", ".join(f"{m} {n}" for m,n in monthly) + "."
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
    ap.add_argument("--activity-only",action="store_true",help="Do not regenerate hero or footer artwork")
    ap.add_argument("--source-html",type=Path,help="Validate a saved public GitHub calendar response")
    ap.add_argument("--through",type=date.fromisoformat,help="UTC end date (defaults to today)")
    args=ap.parse_args()
    if args.refresh and args.source_html:
        ap.error("Use either --refresh or --source-html")
    through = args.through or datetime.now(timezone.utc).date()
    path=DATA/"calendar.json"
    if args.source_html:
        snapshot=parse_calendar(args.source_html.read_text(encoding="utf-8"),through)
    elif args.refresh:
        snapshot=refresh(through)
    else:
        snapshot=json.loads(path.read_text(encoding="utf-8"))
    keys=validate(snapshot)
    vals=[snapshot["days"][d.isoformat()] for d in keys]
    counts=[snapshot["counts"][d.isoformat()] for d in keys]
    if not args.activity_only:
        portrait_jpeg = b64encode((DATA/"portrait-detail.jpg").read_bytes()).decode("ascii")
    outputs={}
    for theme,c in THEMES.items():
        chart,summary=board(c,keys,vals,counts)
        outputs[f"activity-{theme}.svg"]=chart
        if not args.activity_only:
            outputs[f"hero-{theme}.svg"]=hero(c,portrait_jpeg)
            outputs[f"footer-{theme}.svg"]=footer(c)
    # Validate input and generate everything before replacing existing assets.
    for name,content in outputs.items():
        (DATA/name).write_text(content,encoding="utf-8")
    if args.refresh or args.source_html:
        path.write_text(json.dumps(snapshot,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(keys[0],keys[-1],summary)

if __name__=="__main__":
    main()
