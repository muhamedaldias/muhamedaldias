#!/usr/bin/env python3
"""Build script-free SIGNAL / Spectrum SVGs; offline by default from a dated public snapshot."""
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

from signal_config import load_config, section as section_cfg
from signal_signature import SIGNATURE_HEIGHT, SIGNATURE_PATH, SIGNATURE_WIDTH
from signal_theme import (
    BASE_CSS,
    MONO,
    THEMES,
    arabic,
    document,
    gradient_stops,
    lerp_stops,
    lin,
    radial,
    rect,
    text,
    write_asset,
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "assets/squares"
CFG = load_config()
PROFILE = CFG["profile"]

# Wordmark outlines from Instrument Serif Italic by Rodrigo Fuenzalida and Jordan Egstad
# (Google Fonts, SIL OFL 1.1). Rendered artwork, not an embedded font.
WORDMARK = 'M259 10Q254 10 250 13Q246 16 246 26L236 636Q236 643 231.5 643Q227 643 225 637L78 86Q71 58 77.5 43.5Q84 29 108 25L120 23Q132 22 132 12Q132 0 113 0H-28Q-43 0 -43 10Q-43 21 -27 23L-13 25Q14 29 27 43.5Q40 58 47 86L198 654Q203 675 198 682Q193 689 171 693L154 696Q138 699 138 709Q138 720 156 720H276Q305 720 305 690L311 193Q311 186 315.5 185.5Q320 185 323 191L565 695Q577 720 603 720H724Q736 720 736 710Q736 700 719 697L695 693Q673 689 665 682Q657 675 652 654L536 66Q532 45 536.5 38Q541 31 561 27L578 24Q588 23 591 19.5Q594 16 594 12Q594 0 576 0H398Q384 0 384 10Q384 20 400 23L424 27Q446 31 454.5 38Q463 45 467 66L580 633Q582 640 577 641.5Q572 643 569 637L277 26Q273 16 268.5 13Q264 10 259 10ZM768 -9Q731 -9 717.5 24.5Q704 58 719 113L798 403Q806 432 802 448Q798 464 784 464Q761 464 737.5 429Q714 394 697 332Q694 321 684 321Q670 321 675 341Q698 425 735.5 470.5Q773 516 818 516Q854 516 866 483Q878 450 862 393L782 103Q763 34 795 34Q815 34 841 61Q867 88 895.5 135Q924 182 952 242Q980 302 1003 368Q1026 434 1041 499Q1044 510 1055 510H1095Q1109 510 1106 497L1012 95Q1001 48 1029 48Q1071 48 1117 175Q1121 188 1131 188Q1137 188 1139.5 183Q1142 178 1139 170Q1112 85 1075 38Q1038 -9 997 -9Q925 -9 949 96L975 207Q977 214 972.5 215Q968 216 965 210Q907 90 858 40.5Q809 -9 768 -9ZM1483 -9Q1447 -9 1429 21Q1411 51 1427 114L1504 404Q1515 443 1507.5 458Q1500 473 1486 473Q1464 473 1436.5 445.5Q1409 418 1379.5 370.5Q1350 323 1322.5 263.5Q1295 204 1272 138.5Q1249 73 1235 11Q1232 0 1221 0H1179Q1165 0 1168 13L1314 640Q1319 658 1314.5 665Q1310 672 1296 673L1266 676Q1251 677 1253 689Q1255 698 1267 700Q1303 706 1331 714.5Q1359 723 1376 737Q1384 743 1391 743Q1403 743 1400 728L1302 303Q1301 296 1305 295Q1309 294 1312 300Q1352 382 1388 429Q1424 476 1455.5 496Q1487 516 1513 516Q1550 516 1567 486Q1584 456 1567 394L1491 104Q1484 76 1490 62Q1496 48 1512 48Q1532 48 1551 74.5Q1570 101 1592 175Q1595 186 1605 186Q1613 186 1614.5 180Q1616 174 1614 166Q1595 98 1573 59.5Q1551 21 1528.5 6Q1506 -9 1483 -9ZM1726 -9Q1690 -9 1670 22Q1650 53 1650 113Q1650 170 1666 227.5Q1682 285 1710 337Q1738 389 1773.5 429Q1809 469 1848.5 492.5Q1888 516 1927 516Q1946 516 1963 508.5Q1980 501 1991 485Q1997 476 2003 476Q2009 476 2015 485Q2026 501 2033 505.5Q2040 510 2046 510Q2059 510 2056 496L1967 113Q1952 48 1987 48Q2010 48 2028.5 79Q2047 110 2066 175Q2069 186 2079 186Q2086 186 2088 180Q2090 174 2088 166Q2069 72 2037 31.5Q2005 -9 1960 -9Q1921 -9 1904.5 24Q1888 57 1901 114L1914 169Q1916 176 1911.5 177Q1907 178 1904 172Q1849 71 1806.5 31Q1764 -9 1726 -9ZM1751 42Q1775 42 1804 71Q1833 100 1861.5 146Q1890 192 1914 245Q1938 298 1952.5 347Q1967 396 1967 430Q1967 491 1924 491Q1898 491 1869 467.5Q1840 444 1813.5 404Q1787 364 1765.5 313.5Q1744 263 1731 208.5Q1718 154 1718 102Q1718 67 1726.5 54.5Q1735 42 1751 42ZM2702 -9Q2666 -9 2648 21Q2630 51 2646 114L2723 404Q2734 443 2726.5 458Q2719 473 2705 473Q2685 473 2659 445.5Q2633 418 2604.5 371Q2576 324 2549 264Q2522 204 2499 139Q2476 74 2461 11Q2458 0 2447 0H2408Q2394 0 2397 13L2489 404Q2498 443 2491.5 458Q2485 473 2471 473Q2452 473 2426 445.5Q2400 418 2372 371Q2344 324 2317 264Q2290 204 2267 139Q2244 74 2230 11Q2227 0 2216 0H2175Q2161 0 2164 13L2259 412Q2264 434 2260.5 446.5Q2257 459 2242 459Q2224 459 2202.5 432.5Q2181 406 2154 332Q2150 319 2140 319Q2125 319 2132 337Q2154 406 2178.5 445Q2203 484 2228 500Q2253 516 2274 516Q2307 516 2321 491.5Q2335 467 2322 411L2297 303Q2296 296 2300 295Q2304 294 2307 300Q2365 420 2412 468Q2459 516 2498 516Q2535 516 2550.5 486Q2566 456 2552 394L2531 303Q2530 296 2534 295Q2538 294 2541 300Q2579 381 2612.5 428.5Q2646 476 2676 496Q2706 516 2732 516Q2769 516 2786 486Q2803 456 2786 394L2710 104Q2703 76 2709 62Q2715 48 2731 48Q2751 48 2770.5 74.5Q2790 101 2811 175Q2814 186 2824 186Q2832 186 2833.5 180Q2835 174 2833 166Q2814 98 2792 59.5Q2770 21 2747.5 6Q2725 -9 2702 -9ZM3447 -9Q3411 -9 3393 21Q3375 51 3391 114L3468 404Q3479 443 3471.5 458Q3464 473 3450 473Q3430 473 3404 445.5Q3378 418 3349.5 371Q3321 324 3294 264Q3267 204 3244 139Q3221 74 3206 11Q3203 0 3192 0H3153Q3139 0 3142 13L3234 404Q3243 443 3236.5 458Q3230 473 3216 473Q3197 473 3171 445.5Q3145 418 3117 371Q3089 324 3062 264Q3035 204 3012 139Q2989 74 2975 11Q2972 0 2961 0H2920Q2906 0 2909 13L3004 412Q3009 434 3005.5 446.5Q3002 459 2987 459Q2969 459 2947.5 432.5Q2926 406 2899 332Q2895 319 2885 319Q2870 319 2877 337Q2899 406 2923.5 445Q2948 484 2973 500Q2998 516 3019 516Q3052 516 3066 491.5Q3080 467 3067 411L3042 303Q3041 296 3045 295Q3049 294 3052 300Q3110 420 3157 468Q3204 516 3243 516Q3280 516 3295.5 486Q3311 456 3297 394L3276 303Q3275 296 3279 295Q3283 294 3286 300Q3324 381 3357.5 428.5Q3391 476 3421 496Q3451 516 3477 516Q3514 516 3531 486Q3548 456 3531 394L3455 104Q3448 76 3454 62Q3460 48 3476 48Q3496 48 3515.5 74.5Q3535 101 3556 175Q3559 186 3569 186Q3577 186 3578.5 180Q3580 174 3578 166Q3559 98 3537 59.5Q3515 21 3492.5 6Q3470 -9 3447 -9ZM3690 -9Q3654 -9 3634 22Q3614 53 3614 113Q3614 170 3630 227.5Q3646 285 3674 337Q3702 389 3737.5 429Q3773 469 3812.5 492.5Q3852 516 3891 516Q3910 516 3927 508.5Q3944 501 3955 485Q3961 476 3967 476Q3973 476 3979 485Q3990 501 3997 505.5Q4004 510 4010 510Q4023 510 4020 496L3931 113Q3916 48 3951 48Q3974 48 3992.5 79Q4011 110 4030 175Q4033 186 4043 186Q4050 186 4052 180Q4054 174 4052 166Q4033 72 4001 31.5Q3969 -9 3924 -9Q3885 -9 3868.5 24Q3852 57 3865 114L3878 169Q3880 176 3875.5 177Q3871 178 3868 172Q3813 71 3770.5 31Q3728 -9 3690 -9ZM3715 42Q3739 42 3768 71Q3797 100 3825.5 146Q3854 192 3878 245Q3902 298 3916.5 347Q3931 396 3931 430Q3931 491 3888 491Q3862 491 3833 467.5Q3804 444 3777.5 404Q3751 364 3729.5 313.5Q3708 263 3695 208.5Q3682 154 3682 102Q3682 67 3690.5 54.5Q3699 42 3715 42ZM4165 -9Q4128 -9 4108 22Q4088 53 4088 113Q4088 170 4104 227.5Q4120 285 4148 337Q4176 389 4211.5 429Q4247 469 4286.5 492.5Q4326 516 4365 516Q4392 516 4412 502Q4426 493 4429 508L4461 640Q4466 658 4461.5 665Q4457 672 4443 673L4413 676Q4398 677 4400 689Q4402 698 4414 700Q4450 706 4478 714.5Q4506 723 4523 737Q4531 743 4538 743Q4550 743 4547 728L4405 113Q4390 48 4425 48Q4448 48 4466.5 79Q4485 110 4504 175Q4507 186 4517 186Q4524 186 4526 180Q4528 174 4526 166Q4507 72 4473.5 31.5Q4440 -9 4395 -9Q4356 -9 4339.5 24Q4323 57 4336 114L4347 160Q4349 167 4344.5 168Q4340 169 4337 163Q4289 69 4246 30Q4203 -9 4165 -9ZM4189 42Q4213 42 4242 71Q4271 100 4299.5 146Q4328 192 4352 245Q4376 298 4390.5 347Q4405 396 4405 430Q4405 491 4362 491Q4336 491 4307 467.5Q4278 444 4251.5 404Q4225 364 4203.5 313.5Q4182 263 4169 208.5Q4156 154 4156 102Q4156 67 4165.5 54.5Q4175 42 4189 42Z'

CALENDAR_URL = f"https://github.com/users/{PROFILE['handle']}/contributions"
WINDOW = 365
CYCLE = 12.0  # seconds for one snake pass over the contribution calendar
MONTH_LABELS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


# --------------------------------------------------------------------------- calendar data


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
    if len(keys) != WINDOW or keys[-1] - keys[0] != timedelta(days=WINDOW - 1):
        raise ValueError("Expected exactly 365 consecutive days")
    if set(days) != set(counts) or any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("Missing or invalid daily contribution counts")
    if any(type(l) is not int or l not in range(5) or bool(l) != bool(counts[k]) for k, l in days.items()):
        raise ValueError("Calendar intensity and counts disagree")
    return keys


def parse_calendar(raw, through):
    parser = CalendarParser()
    parser.feed(raw)
    parser.close()
    dates = [(through - timedelta(days=i)).isoformat() for i in range(WINDOW - 1, -1, -1)]
    day_to_id = {day: ident for ident, day in parser.ids.items()}
    try:
        days = {day: parser.days[day] for day in dates}
        counts = {day: parser.counts[day_to_id[day]] for day in dates}
    except KeyError as exc:
        raise ValueError(f"GitHub did not return a complete current calendar ({exc.args[0]})") from None
    snapshot = {"source": CALENDAR_URL, "through_utc": through.isoformat(), "days": days, "counts": counts}
    validate(snapshot)
    return snapshot


def refresh(through):
    req = Request(CALENDAR_URL, headers={"User-Agent": "SIGNAL-Spectrum/4", "Accept-Language": "en-US"})
    with urlopen(req, timeout=25) as res:
        raw = res.read(2_000_001)
    if len(raw) > 2_000_000:
        raise ValueError("Unexpectedly large GitHub calendar response")
    return parse_calendar(raw.decode("utf-8"), through)


# --------------------------------------------------------------------------- shared art helpers


def twinkle(cells, seed, duration="12.5"):
    """One CSS animation per opacity bucket, not one per cell; deterministic stagger."""
    buckets = defaultdict(list)
    for x, y, size, color, progress in cells:
        n = sha256(f"{seed}:{x}:{y}".encode()).digest()[0] / 255
        bucket = min(13, max(0, int(progress * 8 + n * 6)))
        buckets[(bucket, color)].append(f"M{x} {y}h{size}v{size}h-{size}z")
    return "".join(
        f'<path class="build" fill="{color}" style="--lag:{b * 0.105:.3f}s;--cycle:{duration}s" d="{" ".join(parts)}"/>'
        for (b, color), parts in sorted(buckets.items())
    )


def run(values):
    longest = current = 0
    for level in values:
        current = current + 1 if level else 0
        longest = max(current, longest)
    return longest, current


def monthly_active_days(keys, vals):
    """The snapshot month plus four preceding calendar months, oldest first, with days in month."""
    month = keys[-1].replace(day=1)
    buckets = {}
    for _ in range(5):
        nxt = date(month.year + (month.month == 12), month.month % 12 + 1, 1)
        buckets[(month.year, month.month)] = [0, (nxt - month).days]
        month = (month - timedelta(days=1)).replace(day=1)
    for day, level in zip(keys, vals):
        k = (day.year, day.month)
        if k in buckets and level > 0:
            buckets[k][0] += 1
    return [(MONTH_LABELS[m - 1], active, days) for (y, m), (active, days) in sorted(buckets.items())]


# --------------------------------------------------------------------------- hero


def hero(c, portrait_jpeg, cfg):
    W, H = 900, 348
    px, py, ps = 52, 102, 172
    profile, tagline, motto = cfg["profile"], cfg["tagline"], cfg["motto"]
    brand_a, _, brand_b = profile["brand"].partition(" / ")
    defs = ""
    body = ""

    # top bar: four-spectrum mark, wordmark label, live status dot and ident
    for i, col in enumerate(c["grad"]):
        body += rect(round(28 + (i % 2) * 7.3, 2), round(25 + (i // 2) * 7.3, 2), 5.2, 5.2, col, 1.5)
    defs += gradient_stops(c, "headInk", x1=141, x2=233)
    body += (
        f'<text x="49" y="37.5" font-family="{MONO}" font-size="13.5" font-weight="700" letter-spacing="2.1" '
        f'fill="{c["fg"]}">{escape(brand_a)} / <tspan fill="url(#headInk)">{escape(brand_b)}</tspan></text>'
    )
    body += f'<circle cx="766" cy="33" r="3.2" fill="{c["mint"]}"/>'
    body += f'<circle class="pulse" cx="766" cy="33" r="3.2" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
    body += text(874, 37.5, profile["ident"], 11.5, c["muted"], weight=600, anchor="end", spacing=1.8, family=MONO)
    defs += lin("rule", 26, 0, 874, 0, [("0", c["cyan"], ".55"), (".55", c["violet"], ".28"), ("1", c["pink"], ".08")])
    body += rect(26, 57, 848, 1, "url(#rule)")

    # kicker row
    defs += gradient_stops(c, "markGrad")
    body += rect(262, 118, 8, 8, "url(#markGrad)", 2)
    body += text(278, 128, profile["kicker"], 11.5, c["muted"], weight=600, spacing=1.6, family=MONO)
    body += text(874, 128, profile["since"], 11, c["dim"], weight=600, anchor="end", spacing=1.4, family=MONO)

    # portrait: aurora halo, glass card, twinkling tile mask, tinted scan beam and corner brackets
    defs += radial("faceAura", px + ps / 2, py + ps / 2, 150, c["cyan"], ".30" if c is THEMES["dark"] else ".16")
    body += f'<circle cx="{px + ps / 2}" cy="{py + ps / 2}" r="150" fill="url(#faceAura)"/>'
    defs += f'<clipPath id="faceClip"><rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="26"/></clipPath>'
    defs += lin("faceBg", px, py, px + ps, py + ps, [("0", c["portrait_bg"][0], None), ("1", c["portrait_bg"][1], None)])
    tiles = []
    step = ps / 20
    for row in range(20):
        for col in range(20):
            x = round(px + col * step, 2)
            y = round(py + row * step, 2)
            tiles.append((x, y, round(step, 2), "white", (col / 19 + row / 19) / 2))
    defs += (
        f'<mask id="faceTiles" maskUnits="userSpaceOnUse" x="{px}" y="{py}" width="{ps}" height="{ps}">'
        + twinkle(tiles, "face")
        + "</mask>"
    )
    face_colors = c["portrait"]
    curve = "".join(
        f'<feFunc{channel} type="table" tableValues="'
        + " ".join(f"{int(color[1 + ch * 2:3 + ch * 2], 16) / 255:.5f}" for color in face_colors)
        + '"/>'
        for ch, channel in enumerate("RGB")
    )
    defs += (
        '<filter id="faceTone" color-interpolation-filters="sRGB">'
        '<feColorMatrix type="matrix" values=".2126 .7152 .0722 0 0 .2126 .7152 .0722 0 0 .2126 .7152 .0722 0 0 0 0 0 1 0"/>'
        f"<feComponentTransfer>{curve}</feComponentTransfer></filter>"
    )
    defs += lin(
        "faceWash", px, py, px + ps, py + ps,
        [("0", c["cyan"], ".16"), (".5", c["violet"], ".05"), ("1", c["pink"], ".20")],
    )
    defs += (
        '<radialGradient id="faceVig" cx=".5" cy=".46" r=".74">'
        f'<stop offset=".55" stop-color="{c["bg0"]}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{c["bg0"]}" stop-opacity=".60"/></radialGradient>'
    )
    defs += (
        '<linearGradient id="scanBeam" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{c["cyan"]}" stop-opacity="0"/>'
        f'<stop offset=".8" stop-color="{c["cyan"]}" stop-opacity=".18"/>'
        f'<stop offset="1" stop-color="{c["cyan"]}" stop-opacity=".72"/></linearGradient>'
    )
    defs += lin("ringGrad", px, py, px + ps, py + ps, [("0", c["cyan"], None), (".5", c["violet"], None), ("1", c["pink"], None)])
    body += '<g clip-path="url(#faceClip)">'
    body += f'<rect x="{px}" y="{py}" width="{ps}" height="{ps}" fill="url(#faceBg)"/>'
    body += (
        f'<g mask="url(#faceTiles)"><image x="{px}" y="{py}" width="{ps}" height="{ps}" '
        f'preserveAspectRatio="xMidYMid slice" filter="url(#faceTone)" '
        f'xlink:href="data:image/jpeg;base64,{portrait_jpeg}"/></g>'
    )
    body += f'<rect x="{px}" y="{py}" width="{ps}" height="{ps}" fill="url(#faceWash)"/>'
    body += f'<rect x="{px}" y="{py}" width="{ps}" height="{ps}" fill="url(#faceVig)"/>'
    body += f'<rect class="scanbar" x="{px}" y="{py}" width="{ps}" height="20" fill="url(#scanBeam)"/>'
    body += "</g>"
    body += f'<rect x="{px}" y="{py}" width="{ps}" height="{ps}" rx="26" fill="none" stroke="url(#ringGrad)" stroke-width="1.6"/>'
    left, top, right, bottom, arm = px - 7, py - 7, px + ps + 7, py + ps + 7, 14
    brackets = (
        f"M{left} {top + arm} V{top + 6} Q{left} {top} {left + 6} {top} H{left + arm}"
        f"M{right - arm} {top} H{right - 6} Q{right} {top} {right} {top + 6} V{top + arm}"
        f"M{right} {bottom - arm} V{bottom - 6} Q{right} {bottom} {right - 6} {bottom} H{right - arm}"
        f"M{left + arm} {bottom} H{left + 6} Q{left} {bottom} {left} {bottom - 6} V{bottom - arm}"
    )
    body += f'<path class="arm" d="{brackets}" fill="none" stroke="url(#ringGrad)" stroke-width="1.6" stroke-linecap="round"/>'

    # "Muhammad" wordmark: gradient ink that drifts through the spectrum, revealed by twinkling tiles
    name_tiles = []
    for y in range(150, 254, 10):
        for x in range(262, 860, 11):
            prog = min(1.0, max(0.0, ((x - 262) / 590 + (y - 150) / 100) / 2))
            name_tiles.append((x, y, 10.1, "white", prog))
    defs += (
        '<mask id="nameTiles" maskUnits="userSpaceOnUse" x="262" y="150" width="604" height="112">'
        + twinkle(name_tiles, "name")
        + "</mask>"
    )
    stops5 = [c["grad"][0], c["grad"][1], c["grad"][2], c["grad"][3], c["grad"][0]]
    defs += (
        '<linearGradient id="nameInk" x1="0" y1="0" x2="0.5" y2="0" spreadMethod="repeat">'
        + "".join(f'<stop offset="{i / 4:.2f}" stop-color="{col}"/>' for i, col in enumerate(stops5))
        + '<animateTransform attributeName="gradientTransform" type="translate" from="0 0" to="-0.5 0" dur="7s" repeatCount="indefinite"/>'
        + "</linearGradient>"
    )
    body += (
        '<g mask="url(#nameTiles)">'
        f'<path fill="url(#nameInk)" transform="matrix(0.127 0 0 -0.127 262 250)" d="{WORDMARK}"/></g>'
    )

    # bottom rule + bilingual tagline, motto and Arabic name caption
    defs += lin("rule2", 262, 0, 874, 0, [("0", c["cyan"], ".6"), (".45", c["violet"], ".35"), ("1", c["pink"], ".06")])
    body += rect(262, 268, 612, 1, "url(#rule2)")
    defs += gradient_stops(c, "mottoInk", x1=690, x2=874)
    defs += gradient_stops(c, "nameArInk", x1=52, x2=236)
    body += text(262, 292, tagline["en"], 14.6, c["fg"], weight=500)
    body += text(874, 292, motto["en"], 14.6, "url(#mottoInk)", weight=800, anchor="end")
    body += arabic(262, 316, tagline["ar"], 16.2, c["muted"], weight=500, anchor="end")
    body += arabic(874, 316, motto["ar"], 16.6, "url(#mottoInk)", weight=700, anchor="start")
    body += arabic(52, 302, profile["name_ar"], 21.5, "url(#nameArInk)", weight=700, anchor="end")
    body += text(52, 320, profile["name_en"].upper(), 8.5, c["dim"], weight=700, spacing=1.15, family=MONO)

    # drifting pixels in the negative space
    floats = [
        (240, 92, 4, c["cyan"], 3, -18, 6.2, 0),
        (848, 74, 4, c["pink"], -3, -16, 7.1, -2.1),
        (238, 180, 3, c["blue"], 2.5, -14, 6.6, -1.2),
        (240, 330, 3, c["violet"], 3, -16, 7.4, -3.6),
        (700, 336, 3, c["cyan"], -2.5, -12, 8.0, -5.5),
        (742, 100, 3, c["cyan"], -2.5, -12, 8.0, -5.5),
    ]
    for x, y, size, col, dx, dy, dur, delay in floats:
        body += (
            f'<rect class="float" x="{x}" y="{y}" width="{size}" height="{size}" rx="1" fill="{col}" '
            f'style="--dx:{dx}px;--dy:{dy}px;--dur:{dur}s;--delay:{delay}s"/>'
        )

    css = (
        ".scanbar{animation:scan 6.8s cubic-bezier(.45,.05,.35,1) infinite}"
        "@keyframes scan{0%,6%{transform:translateY(0);opacity:0}10%{opacity:1}52%{opacity:.7}62%,100%{transform:translateY(172px);opacity:0}}"
        ".blink{animation:blink 3.4s ease-in-out infinite}"
        "@keyframes blink{0%,100%{opacity:1}50%{opacity:.35}}"
        ".pulse{animation:pulse 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes pulse{0%{opacity:.95;transform:scale(1)}70%{opacity:.2;transform:scale(2.6)}100%{opacity:0;transform:scale(2.6)}}"
        ".float{opacity:0;animation:drift var(--dur,6s) linear var(--delay,0s) infinite}"
        "@keyframes drift{0%{opacity:0;transform:translate(0,0)}12%{opacity:.85}70%{opacity:.45}100%{opacity:0;transform:translate(var(--dx,0px),var(--dy,-18px))}}"
        ".arm{animation:arm 6.8s ease-in-out infinite}"
        "@keyframes arm{0%,100%{opacity:.5}50%{opacity:.95}}"
        "@media(prefers-reduced-motion:reduce){.scanbar{animation:none;opacity:0}.float{animation:none;opacity:0}.blink,.pulse,.arm{animation:none;opacity:.85}}"
    )
    title = f"{profile['name_en']} · {profile['name_ar']} — {profile['brand']}"
    desc = (
        "An aurora-toned portrait of Muhammad Faisal revealed through twinkling tiles and swept by a light scan, "
        "beside the italic gradient wordmark Muhammad. Bilingual tagline: "
        f"{tagline['en']} / {tagline['ar']} Motto: {motto['en']} / {motto['ar']} "
        "His Arabic name is lettered beneath the portrait."
    )
    return document(W, H, title, desc, c, defs, body, css=css, rx=20)


# --------------------------------------------------------------------------- activity + snake


def snake_route(keys, vals):
    """Orthogonal route that visits every active calendar cell column by column."""
    first = keys[0] - timedelta(days=(keys[0].weekday() + 1) % 7)
    active = {}
    for i, (day, v) in enumerate(zip(keys, vals)):
        if v > 0:
            col, row = divmod((day - first).days, 7)
            active.setdefault(col, {})[row] = i
    acols = sorted(active)
    start_col = max(0, acols[0] - 3)
    last_col = acols[-1]
    rows0 = sorted(active[acols[0]])
    lo0, hi0 = rows0[0], rows0[-1]
    r = min(range(lo0, hi0 + 1), key=lambda z: (abs(z - 3), z))
    route = [(start_col, r)]

    def sweep(c, r, rows):
        lo, hi = rows[0], rows[-1]
        if r > hi:
            first_ext, second_ext = hi, lo
        elif r < lo:
            first_ext, second_ext = lo, hi
        elif (r - lo) <= (hi - r):
            first_ext, second_ext = lo, hi
        else:
            first_ext, second_ext = hi, lo
        for target in (first_ext, second_ext):
            step = 1 if target > r else -1
            while r != target:
                r += step
                route.append((c, r))
        return r

    for c in range(start_col, last_col + 1):
        if c > start_col:
            route.append((c, r))
        if c in active:
            r = sweep(c, r, sorted(active[c]))
    # leave the calendar to the right so the last lit square is eaten before the loop fades out
    for _ in range(5):
        route.append((route[-1][0] + 1, r))
    return route, first


def board(c, keys, vals, counts):
    W, H = 900, 544
    defs = ""
    body = ""
    total = len(keys)
    active = sum(v > 0 for v in vals)
    contributions = sum(counts)
    longest, current = run(vals)
    monthly = monthly_active_days(keys, vals)
    first = keys[0] - timedelta(days=(keys[0].weekday() + 1) % 7)

    # shared paint: spectrum gradient across the board, gradient type fill, glass sheen
    defs += gradient_stops(c, "numGrad", x1=22, x2=878)
    defs += gradient_stops(c, "markGrad")
    defs += (
        '<linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{c["sheen_color"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{c["sheen_color"]}" stop-opacity="{c["sheen"]}"/>'
        f'<stop offset="1" stop-color="{c["sheen_color"]}" stop-opacity="0"/></linearGradient>'
    )
    defs += lin("rule", 22, 0, 878, 0, [("0", c["cyan"], ".55"), (".55", c["violet"], ".28"), ("1", c["pink"], ".08")])
    defs += (
        '<linearGradient id="sweepGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{c["cyan"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{c["cyan"]}" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="{c["cyan"]}" stop-opacity="0"/></linearGradient>'
    )

    # header
    act = section_cfg(CFG, "activity")
    for i, col in enumerate(c["grad"]):
        body += rect(round(22 + (i % 2) * 5.6, 2), round(19 + (i // 2) * 5.6, 2), 4.2, 4.2, col, 1.2)
    body += text(44, 38.5, "PUBLIC ACTIVITY", 18.5, "url(#numGrad)", weight=800, spacing=1.6)
    body += f'<rect x="248" y="22" width="1" height="20" fill="{c["line2"]}" fill-opacity=".7"/>'
    body += arabic(262, 38.5, act["ar"], 18.5, c["muted"], weight=700, anchor="end")
    body += text(878, 37.5, f"SNAPSHOT / {keys[-1]:%Y-%m-%d}", 11.5, c["muted"], weight=600, anchor="end", spacing=1.4, family=MONO)
    body += rect(22, 55, 856, 1, "url(#rule)")

    # stat tiles
    stats = [
        (f"{active}", "ACTIVE DAYS"),
        (f"{longest}", "LONGEST STREAK"),
        (f"{current}", "STREAK AT SNAPSHOT"),
        (f"{contributions:,}", "VISIBLE CONTRIBUTIONS"),
    ]
    card_y, card_h, card_w, gap = 67, 84, 208, 8
    for i, (value, label) in enumerate(stats):
        x = 22 + i * (card_w + gap)
        body += rect(x, card_y, card_w, card_h, c["plate"], 14, f'stroke="{c["line"]}" stroke-width="1"')
        body += text(x + 14, card_y + 24, label, 10.2, c["muted"], weight=700, spacing=1.1, family=MONO)
        body += text(x + 13.5, card_y + 66, value, 31, "url(#numGrad)", weight=800)
        ox, oy = x + 176, card_y + 15
        if i == 0:  # nine-square motif
            lit = {1, 3, 5, 7, 8}
            for k in range(9):
                cx = ox + (k % 3) * 6.2
                cy = oy + (k // 3) * 6.2
                body += rect(round(cx, 1), round(cy, 1), 4.4, 4.4, "url(#numGrad)", 1.2,
                             f'opacity="{1 if k in lit else .22}"')
        elif i == 1:  # ascending bars
            for k, h in enumerate((5, 9, 6, 12)):
                body += rect(round(ox + k * 4.6, 1), oy + 14 - h, 3, h, "url(#numGrad)", 1.5, 'opacity=".9"')
        elif i == 2:  # beacon rings
            body += f'<circle cx="{ox + 7.5}" cy="{oy + 7.5}" r="6.5" fill="none" stroke="url(#numGrad)" stroke-width="2"/>'
            body += f'<circle cx="{ox + 7.5}" cy="{oy + 7.5}" r="2.2" fill="url(#numGrad)"/>'
        else:  # spark line
            body += (
                f'<path d="M{ox} {oy + 12} L{ox + 4} {oy + 8} L{ox + 8} {oy + 10} L{ox + 12} {oy + 3} L{ox + 16} {oy + 5}" '
                'fill="none" stroke="url(#numGrad)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            )
        body += (
            f'<rect class="sheen" x="{x + 8}" y="{card_y}" width="54" height="{card_h}" '
            f'fill="url(#sheenGrad)" style="--i:{i}"/>'
        )

    # monthly active-day ladders
    body += rect(22, 168, 8, 8, "url(#markGrad)", 2)
    body += text(38, 178, "ACTIVE DAYS / LAST 5 MONTHS", 11.5, c["fg"], weight=700, spacing=1.3, family=MONO)
    body += text(878, 178, "ONE COLUMN PER MONTH / UTC", 10, c["dim"], weight=600, anchor="end", spacing=1.1, family=MONO)
    m_y, m_h, m_w, m_gap = 191, 107, 164, 9
    for i, (month, n, days_in_month) in enumerate(monthly):
        x = 22 + i * (m_w + m_gap)
        body += rect(x, m_y, m_w, m_h, c["plate"], 12, f'stroke="{c["line"]}" stroke-width="1"')
        body += text(x + 14, m_y + 21, month.upper(), 10.5, c["muted"], weight=700, spacing=1.6, family=MONO)
        body += text(x + m_w - 14, m_y + 25, str(n), 22, "url(#numGrad)", weight=800, anchor="end")
        bx, bw, top, bh, pitch = x + 14, m_w - 28, m_y + 35, 4.6, 6.8
        level = n / days_in_month * 10
        for j in range(10):
            by = top + (9 - j) * pitch
            body += rect(bx, round(by, 1), bw, bh, c["track"], 2.3)
            fill = max(0.0, min(1.0, level - j))
            if fill > 0:
                fh = round(bh * fill, 2)
                fy = round(by + bh - fh, 2)
                full = fill >= 0.999
                extra = f'fill-opacity="{0.45 + 0.55 * fill:.2f}"' if not full else ""
                if full:
                    extra = f'class="led" style="animation-delay:-{(i * 1.7 + (9 - j) * 0.35):.2f}s"'
                body += rect(bx, fy, bw, fh, "url(#numGrad)", 2.3, extra)

    # contribution trail header + legend
    body += rect(22, 322, 8, 8, "url(#markGrad)", 2)
    body += text(38, 332, "CONTRIBUTION TRAIL", 11.5, c["fg"], weight=700, spacing=1.3, family=MONO)
    legend_right = 874
    body += text(legend_right, 331.5, "MORE", 9.5, c["dim"], weight=700, anchor="end", spacing=1.1, family=MONO)
    sx = legend_right - 44 - 57
    for lvl in range(5):
        body += rect(sx + lvl * 12, 322, 9, 9, c["cells"][lvl], 2.5)
    body += text(sx - 10, 331.5, "LESS", 9.5, c["dim"], weight=700, anchor="end", spacing=1.1, family=MONO)

    # calendar panel + grid
    panel = (18, 344, 864, 148, 12)
    defs += f'<clipPath id="boardClip"><rect x="{panel[0]}" y="{panel[1]}" width="{panel[2]}" height="{panel[3]}" rx="{panel[4]}"/></clipPath>'
    defs += '<rect id="cell" width="12" height="12" rx="3"/>'
    body += rect(panel[0], panel[1], panel[2], panel[3], c["gridbg"], panel[4], f'stroke="{c["line"]}" stroke-width="1"')
    GX, GY, PX, PY, CELL = 72, 374, 15, 14, 12
    months = set()
    for day in keys:
        col, _ = divmod((day - first).days, 7)
        x = GX + col * PX
        if day.day <= 7 and day.month not in months and x < 830:
            months.add(day.month)
            body += text(x, 364, day.strftime("%b"), 10.5, c["muted"], weight=600, family=MONO)
    for row, name in ((0, "SU"), (3, "WE"), (6, "SA")):
        body += text(60, GY + row * PY + 9.5, name, 9.5, c["dim"], weight=600, anchor="end", spacing=.5, family=MONO)

    # route and timing
    route, _ = snake_route(keys, vals)
    centers = [(GX + col * PX + CELL / 2, GY + row * PY + CELL / 2) for col, row in route]
    cum = [0.0]
    for a, b in zip(centers, centers[1:]):
        cum.append(cum[-1] + ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5)
    total_len = cum[-1]
    route_index = {}
    for i, cell in enumerate(route):
        route_index.setdefault(cell, i)
    active_cells = []
    for day, v in zip(keys, vals):
        col, row = divmod((day - first).days, 7)
        if v > 0:
            if (col, row) not in route_index:
                raise ValueError("Snake route missed a lit contribution cell")
            active_cells.append((col, row, v, route_index[(col, row)]))
    if len(active_cells) != active:
        raise ValueError("Snake route does not cover every active day")

    still_groups = {lvl: [] for lvl in range(5)}
    motion_empty = []
    for day, v in zip(keys, vals):
        col, row = divmod((day - first).days, 7)
        x, y = GX + col * PX, GY + row * PY
        still_groups[v].append(f'<use href="#cell" x="{x}" y="{y}"/>')
        if v == 0:
            motion_empty.append(f'<use href="#cell" x="{x}" y="{y}"/>')
    still_cells = "".join(
        f'<g fill="{c["cells"][lvl]}">' + "".join(uses) + "</g>"
        for lvl, uses in still_groups.items()
    )
    motion_cells = f'<g fill="{c["cells"][0]}">' + "".join(motion_empty) + "</g>"

    active_lit = []
    for col, row, v, ridx in active_cells:
        x, y = GX + col * PX, GY + row * PY
        te = cum[ridx] / total_len
        t1 = round(max(0.004, te - 0.003), 4)
        t2 = round(min(0.972, te + 0.007), 4)
        lit = c["cells"][v]
        eaten = c["cells"][0]
        active_lit.append(
            f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="3" fill="{lit}">'
            f'<animate attributeName="fill" values="{lit};{lit};{eaten};{eaten};{lit}" '
            f'keyTimes="0;{t1};{t2};0.976;0.992" dur="{CYCLE:g}s" repeatCount="indefinite"/></rect>'
        )

    # snake styling: tapered luminous body trailing a glowing head
    def anim_for(delay):
        dfrac = delay / CYCLE
        key_times, values = [0.0], [f"{centers[0][0]:.1f} {centers[0][1]:.1f}"]
        if dfrac > 0.0005:
            key_times.append(round(dfrac, 4))
            values.append(values[0])
        for i in range(1, len(centers)):
            kt = cum[i] / total_len + dfrac
            if kt > 1.0 + 1e-9:
                break
            key_times.append(round(min(1.0, kt), 4))
            values.append(f"{centers[i][0]:.1f} {centers[i][1]:.1f}")
            if kt >= 1.0:
                break
        if key_times[-1] < 1.0:
            key_times.append(1.0)
            values.append(values[-1])
        return (
            f'<animateTransform attributeName="transform" type="translate" calcMode="linear" '
            f'values="{";".join(values)}" keyTimes="{";".join(f"{t:.4f}" for t in key_times)}" '
            f'dur="{CYCLE:g}s" repeatCount="indefinite"/>'
        )

    seg_delay = CYCLE * 14.5 / total_len
    sizes = {1: 11.4, 2: 10.6, 3: 9.8, 4: 8.8, 5: 7.6, 6: 6.2}

    def snake_group(animated):
        parts = []
        for k in range(6, 0, -1):  # tail first
            col = c["snake"][6 - k]
            size = sizes[k]
            x0, y0 = centers[0]
            transform = f'transform="translate({x0:.1f} {y0:.1f})"'
            anim = anim_for(k * seg_delay) if animated else ""
            parts.append(
                f'<g {transform}>{anim}'
                f'<rect x="{-size / 2:.2f}" y="{-size / 2:.2f}" width="{size}" height="{size}" rx="{size * .34:.2f}" fill="{col}"/></g>'
            )
        halo_delay = seg_delay * 0.4
        x0, y0 = centers[0]
        parts.append(
            f'<g transform="translate({x0:.1f} {y0:.1f})">{anim_for(halo_delay) if animated else ""}'
            f'<rect x="-11" y="-11" width="22" height="22" rx="8" fill="{c["snake_glow"]}" opacity="{c["snake_glow_op"]}"/></g>'
        )
        parts.append(
            f'<g transform="translate({x0:.1f} {y0:.1f})">{anim_for(0) if animated else ""}'
            f'<rect x="-7" y="-7" width="14" height="14" rx="4.6" fill="{c["snake_head"]}" stroke="{c["snake_stroke"]}" stroke-width="1.1"/>'
            f'<rect x="-2.2" y="-2.2" width="4.4" height="4.4" rx="1.4" fill="{c["snake_glow"]}"/></g>'
        )
        return "".join(parts)

    def snake_at(route_positions):
        parts = []
        for k in range(6, -1, -1):
            if k == 0:
                cx, cy = centers[route_positions[0]]
                parts.append(
                    f'<g transform="translate({cx:.1f} {cy:.1f})">'
                    f'<rect x="-11" y="-11" width="22" height="22" rx="8" fill="{c["snake_glow"]}" opacity="{c["snake_glow_op"]}"/>'
                    f'<rect x="-7" y="-7" width="14" height="14" rx="4.6" fill="{c["snake_head"]}" stroke="{c["snake_stroke"]}" stroke-width="1.1"/>'
                    f'<rect x="-2.2" y="-2.2" width="4.4" height="4.4" rx="1.4" fill="{c["snake_glow"]}"/></g>'
                )
            else:
                cx, cy = centers[route_positions[k]]
                size = sizes[k]
                col = c["snake"][6 - k]
                parts.append(
                    f'<g transform="translate({cx:.1f} {cy:.1f})">'
                    f'<rect x="{-size / 2:.2f}" y="{-size / 2:.2f}" width="{size}" height="{size}" rx="{size * .34:.2f}" fill="{col}"/></g>'
                )
        return "".join(parts)

    last_active_index = max(ridx for *_, ridx in active_cells)
    still_positions = [max(0, last_active_index - k) for k in range(7)]
    still = f'<g class="still">{still_cells}{snake_at(still_positions)}</g>'
    motion = (
        '<g class="motion">'
        f'<g clip-path="url(#boardClip)"><rect class="sweep" x="18" y="344" width="110" height="148" fill="url(#sweepGrad)"/></g>'
        f'{motion_cells}{"".join(active_lit)}'
        '<g class="snake" clip-path="url(#boardClip)">'
        f'<animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.024;0.95;0.996" dur="{CYCLE:g}s" repeatCount="indefinite"/>'
        f"{snake_group(True)}</g></g>"
    )
    body += still + motion

    # footer line
    window = f"{keys[0]:%d %b %Y} – {keys[-1]:%d %b %Y}".upper()
    body += text(22, 518, f"PUBLIC GITHUB CALENDAR / {window} UTC", 10, c["dim"], weight=600, spacing=.8, family=MONO)
    body += text(878, 518, f"SNAKE · {active} SQUARES · {CYCLE:g}s LOOP", 10, c["dim"], weight=600, anchor="end", spacing=.8, family=MONO)

    css = (
        ".motion{display:inline}.still{display:none}"
        ".led{animation:led 6s ease-in-out infinite}"
        "@keyframes led{0%,100%{opacity:1}50%{opacity:.62}}"
        ".sweep{animation:sweep 12s linear infinite}"
        "@keyframes sweep{0%{transform:translateX(-140px)}100%{transform:translateX(940px)}}"
        ".sheen{opacity:0;animation:sheen 9s ease-in-out infinite;animation-delay:calc(var(--i,0)*1.25s + 2.4s)}"
        "@keyframes sheen{0%{opacity:0;transform:translateX(-30px)}5%{opacity:1}14%{opacity:.9;transform:translateX(150px)}20%,100%{opacity:0;transform:translateX(160px)}}"
        "@media(prefers-reduced-motion:reduce){.motion{display:none}.still{display:inline}.led,.sweep,.sheen{animation:none}.sheen{opacity:0}}"
    )
    act = section_cfg(CFG, "activity")
    summary = (
        f"{active} active days. Longest streak {longest} days. Streak at snapshot {current} day{'s' if current != 1 else ''}. "
        f"{contributions:,} visible contributions over {total} days. Recent monthly active days: "
        + ", ".join(f"{m} {n}" for m, n, _ in monthly)
        + f". A glowing snake glides through the grid and eats all {active} lit squares once per {CYCLE:g}-second loop."
    )
    return document(W, H, f"{act['ar']} · Public GitHub activity", f"{act['ar']} — {summary}", c, defs, body, css=css, rx=20), summary


# --------------------------------------------------------------------------- footer


def footer(c, cfg):
    W, H = 900, 252
    profile, foot = cfg["profile"], cfg["footer"]
    defs = ""
    body = ""
    defs += gradient_stops(c, "markGrad")
    defs += lin("rule", 26, 0, 874, 0, [("0", c["cyan"], ".5"), (".55", c["violet"], ".25"), ("1", c["pink"], ".08")])
    defs += (
        '<linearGradient id="checkInk" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{c["cyan"]}"/><stop offset=".55" stop-color="{c["violet"]}"/>'
        f'<stop offset="1" stop-color="{c["pink"]}"/></linearGradient>'
    )
    body += f'<text x="26" y="32" fill="{c["cyan"]}" font-family="{MONO}" font-size="16" font-weight="700">$</text>'
    body += text(46, 32, foot["command"], 16, c["fg"], weight=700, family=MONO)
    body += text(874, 31, foot["end_label"], 10.5, c["muted"], weight=700, anchor="end", spacing=1.5, family=MONO)
    body += rect(26, 43, 848, 1, "url(#rule)")

    # spectrum carrier: one square per tick, a wave travels along it
    n = 85
    for i in range(n):
        x = 26 + i * 10
        col = lerp_stops(c["grad"], i / (n - 1))
        body += (
            f'<rect class="wave" x="{x}" y="52" width="8" height="8" rx="2" fill="{col}" '
            f'style="animation-delay:-{i * 0.054:.3f}s"/>'
        )

    body += '<g class="ok">'
    body += f'<circle cx="32" cy="82" r="7" fill="none" stroke="url(#checkInk)" stroke-width="1.6"/>'
    body += f'<path d="M28.6 82.2 L31.2 84.8 L35.6 79.6" fill="none" stroke="url(#checkInk)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    body += "</g>"
    body += text(46, 86, foot["status"], 12.5, c["muted"], weight=500, family=MONO)
    body += text(874, 86, profile["build"], 10, c["dim"], weight=700, anchor="end", spacing=1.4, family=MONO)

    # colophon: self-writing signature, bilingual closing line and circular seal
    defs += lin("sep", 26, 0, 874, 0, [("0", c["cyan"], ".42"), (".5", c["violet"], ".22"), ("1", c["pink"], ".05")])
    body += rect(26, 112, 848, 1, "url(#sep)")

    for i, col in enumerate(c["grad"]):
        body += rect(round(26 + (i % 2) * 4.3, 2), round(126 + (i // 2) * 4.3, 2), 3.4, 3.4, col, 1.0)
    body += text(40, 135, foot["ink_note"], 9.2, c["dim"], weight=700, spacing=1.5, family=MONO)
    sig_w = 404.0
    sig_h = round(sig_w * SIGNATURE_HEIGHT / SIGNATURE_WIDTH, 2)
    sig_x, sig_y = 36.0, 146.0
    defs += lin(
        "sigInk", sig_x, sig_y, sig_x + sig_w, sig_y + sig_h,
        [("0", c["cyan"], None), (".36", c["blue"], None), (".68", c["violet"], None), ("1", c["pink"], None)],
    )
    defs += (
        f'<clipPath id="sigWipe"><rect class="sigWipe" x="{sig_x - 4}" y="{sig_y - 4}" '
        f'width="{sig_w + 8}" height="{sig_h + 8}"/></clipPath>'
    )
    body += (
        '<g class="sigInk" clip-path="url(#sigWipe)">'
        f'<path fill="url(#sigInk)" transform="translate({sig_x} {sig_y}) scale({sig_w / SIGNATURE_WIDTH:.4f})" '
        f'd="{SIGNATURE_PATH}"/></g>'
    )
    body += (
        f'<g class="sigNib"><circle r="7" fill="{c["cyan"]}" fill-opacity=".22"/>'
        f'<circle r="2.4" fill="{c["fg"]}"/></g>'
    )

    # seal: gradient ring, rotating dashes, arc lettering, live Arabic name and build mark
    sx, sy = 802.0, 176.0
    defs += lin(
        "sealInk", sx - 48, sy - 48, sx + 48, sy + 48,
        [("0", c["cyan"], None), (".5", c["violet"], None), ("1", c["pink"], None)],
    )
    defs += gradient_stops(c, "sealNameInk", x1=round(sx - 34, 1), x2=round(sx + 34, 1))
    defs += f'<path id="sealArc" d="M{sx - 36.5} {sy} A36.5 36.5 0 0 1 {sx + 36.5} {sy}" fill="none"/>'
    body += (
        f'<circle cx="{sx}" cy="{sy}" r="48" fill="{c["plate"]}" fill-opacity=".55" '
        'stroke="url(#sealInk)" stroke-width="2"/>'
    )
    body += (
        f'<circle cx="{sx}" cy="{sy}" r="51.5" fill="none" stroke="{c["line2"]}" stroke-opacity=".55" '
        'stroke-width=".8" stroke-dasharray="1.2 5.2" stroke-linecap="round"/>'
    )
    body += (
        f'<circle class="sealSpin" cx="{sx}" cy="{sy}" r="42.5" fill="none" stroke="{c["line2"]}" '
        'stroke-width="1.2" stroke-dasharray="1.6 4.4" stroke-linecap="round"/>'
    )
    arc_text = escape(profile["brand"].replace(" / ", " · "))
    body += (
        f'<text font-family="{MONO}" font-size="6.9" font-weight="700" letter-spacing="1.25" fill="{c["muted"]}">'
        f'<textPath xlink:href="#sealArc" startOffset="50%" text-anchor="middle">{arc_text}</textPath></text>'
    )
    for i, col in enumerate(c["grad"]):
        body += rect(round(sx - 4.4 + (i % 2) * 4.6, 2), round(sy - 23.4 + (i // 2) * 4.6, 2), 3.8, 3.8, col, 1.0)
    body += arabic(sx, sy + 6, foot["seal_ar"], 15.4, "url(#sealNameInk)", weight=700, anchor="middle")
    body += text(sx, sy + 20.5, foot["seal_sub"], 7.2, c["muted"], weight=700, anchor="middle", spacing=1.1, family=MONO)
    body += rect(round(sx - 15, 1), round(sy + 26.8, 1), 30, 1.2, "url(#sealNameInk)", .6, 'fill-opacity=".55"')

    # closing bilingual line between signature and seal
    cx = 596.0
    body += arabic(cx, 169, foot["closing_ar"], 16.4, c["fg"], weight=600, anchor="middle")
    body += text(cx, 188, foot["closing_en"].upper(), 8.3, c["muted"], weight=700, anchor="middle",
                 spacing=1.05, family=MONO)

    css = (
        ".wave{opacity:.64;animation:wave 4.8s ease-in-out infinite}"
        "@keyframes wave{0%,100%{opacity:.34;transform:translateY(0)}42%{opacity:1;transform:translateY(-1.8px)}}"
        ".ok{animation:ok 4.8s ease-in-out infinite}"
        "@keyframes ok{0%,100%{opacity:.7}50%{opacity:1}}"
        ".sigWipe{animation:sigWipe 12s cubic-bezier(.45,.05,.3,1) infinite}"
        "@keyframes sigWipe{0%{transform:translateX(-412px)}38%,86%{transform:translateX(0px)}100%{transform:translateX(0px)}}"
        ".sigInk{animation:sigFade 12s ease-in-out infinite}"
        "@keyframes sigFade{0%,84%{opacity:1}96%,100%{opacity:0}}"
        ".sigNib{opacity:.9;animation:sigNib 12s cubic-bezier(.45,.05,.3,1) infinite}"
        "@keyframes sigNib{0%{transform:translate(32px,168px);opacity:.9}34%{opacity:.9}"
        "38%,100%{transform:translate(444px,170px);opacity:0}}"
        ".sealSpin{transform-box:fill-box;transform-origin:center;animation:sealSpin 34s linear infinite}"
        "@keyframes sealSpin{to{transform:rotate(360deg)}}"
        "@media(prefers-reduced-motion:reduce){.wave{animation:none;opacity:.8}.ok{animation:none;opacity:.9}"
        ".sigWipe{animation:none;transform:none}.sigInk{animation:none;opacity:1}.sigNib{display:none}.sealSpin{animation:none}}"
    )
    title = f"{foot['end_label']} · {profile['name_en']} — {profile['brand']}"
    desc = (
        f"Decorative colophon; no command is executed. Terminal line: $ {foot['command']} — {foot['status']}. "
        "A wave travels along a spectrum of 85 squares. "
        f"A gradient signature reading {foot['signature_en']} writes itself beside a circular seal carrying "
        f"{foot['seal_ar']} and {foot['seal_sub']}. Closing line: {foot['closing_ar']} / {foot['closing_en'].rstrip('.')}."
    )
    return document(W, H, title, desc, c, defs, body, css=css, rx=18)


# --------------------------------------------------------------------------- entry point


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--refresh", action="store_true", help="Fetch the current public calendar before rendering")
    ap.add_argument("--activity-only", action="store_true", help="Do not regenerate hero or footer artwork")
    ap.add_argument("--source-html", type=Path, help="Validate a saved public GitHub calendar response")
    ap.add_argument("--through", type=date.fromisoformat, help="UTC end date (defaults to today)")
    args = ap.parse_args()
    if args.refresh and args.source_html:
        ap.error("Use either --refresh or --source-html")
    through = args.through or datetime.now(timezone.utc).date()
    path = DATA / "calendar.json"
    if args.source_html:
        snapshot = parse_calendar(args.source_html.read_text(encoding="utf-8"), through)
    elif args.refresh:
        snapshot = refresh(through)
    else:
        snapshot = json.loads(path.read_text(encoding="utf-8"))
    keys = validate(snapshot)
    vals = [snapshot["days"][d.isoformat()] for d in keys]
    counts = [snapshot["counts"][d.isoformat()] for d in keys]
    if not args.activity_only:
        portrait_jpeg = b64encode((DATA / "portrait-detail.jpg").read_bytes()).decode("ascii")
    outputs = {}
    for theme, c in THEMES.items():
        chart, summary = board(c, keys, vals, counts)
        outputs[f"activity-{theme}.svg"] = chart
        if not args.activity_only:
            outputs[f"hero-{theme}.svg"] = hero(c, portrait_jpeg, CFG)
            outputs[f"footer-{theme}.svg"] = footer(c, CFG)
    # Generate everything before replacing existing assets; fail-closed on malformed calendar data.
    for name, content in outputs.items():
        write_asset(DATA / name, content)
    if args.refresh or args.source_html:
        write_asset(path, json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n")
    print(keys[0], keys[-1], summary)


if __name__ == "__main__":
    main()
