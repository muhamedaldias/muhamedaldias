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
    CHAPTERS,
    MONO,
    THEMES,
    arabic,
    document,
    gradient_stops,
    lerp_stops,
    lin,
    radial,
    rect,
    roman_numeral,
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
CYCLE = 12.0  # seconds for one pass of the artwork animation clock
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


def streak_span(vals):
    """Longest run of active days as (length, start_index, end_index); zeros if none."""
    best = (0, 0, 0)
    start = None
    for i, v in enumerate(vals):
        if v > 0:
            if start is None:
                start = i
            if i - start + 1 > best[0]:
                best = (i - start + 1, start, i)
        else:
            start = None
    return best


def peak_week_span(counts, window=7):
    """Highest-contribution 7-day window as (total, start_index, end_index); earliest wins ties."""
    running = sum(counts[:window])
    best = (running, 0, window - 1)
    for i in range(1, len(counts) - window + 1):
        running += counts[i + window - 1] - counts[i - 1]
        if running > best[0]:
            best = (running, i, i + window - 1)
    return best


def short_date(day):
    return f"{day.day} {MONTH_LABELS[day.month - 1].upper()}"


def long_date(day):
    return f"{day.day} {MONTH_LABELS[day.month - 1].title()} {day.year}"


def window_milestones(keys):
    """Milestones whose date falls inside the 365-day window, ordered by day."""
    index = {day.isoformat(): i for i, day in enumerate(keys)}
    found = []
    for item in CFG["activity"]["milestones"]:
        idx = index.get(item["date"])
        if idx is not None:
            found.append({**item, "idx": idx, "day": keys[idx]})
    return sorted(found, key=lambda m: m["idx"])


def waveform_paths(vals, x0, x1, y_base, scale):
    """Monotone cubic Hermite waveform through daily counts, plus its baseline-closed area."""
    n = len(vals)
    dx = (x1 - x0) / (n - 1)
    xs = [x0 + i * dx for i in range(n)]
    slopes = [vals[i + 1] - vals[i] for i in range(n - 1)]
    tang = [0.0] * n
    tang[0], tang[-1] = slopes[0], slopes[-1]
    for i in range(1, n - 1):
        a, b = slopes[i - 1], slopes[i]
        tang[i] = 0.0 if a * b <= 0 else 2 * a * b / (a + b)
    for i, d in enumerate(slopes):
        if d == 0:
            tang[i] = tang[i + 1] = 0.0

    def yv(value):
        return y_base - value * scale

    parts = [f"M{x0:.1f} {yv(vals[0]):.1f}"]
    for i in range(n - 1):
        parts.append(
            f"C{xs[i] + dx / 3:.1f} {yv(vals[i] + tang[i] / 3):.1f} "
            f"{xs[i + 1] - dx / 3:.1f} {yv(vals[i + 1] - tang[i + 1] / 3):.1f} "
            f"{xs[i + 1]:.1f} {yv(vals[i + 1]):.1f}"
        )
    line_d = " ".join(parts)
    area_d = f"{line_d}L{x1:.1f} {y_base:.1f}L{x0:.1f} {y_base:.1f}Z"
    return line_d, area_d


# --------------------------------------------------------------------------- hero


def hero(c, portrait_jpeg, cfg, stats):
    W, H = 900, 348
    px, py, ps = 52, 102, 172
    profile, tagline, motto, personal = cfg["profile"], cfg["tagline"], cfg["motto"], cfg["personal"]
    keys, vals = stats["keys"], stats["vals"]
    brand_a, _, brand_b = profile["brand"].partition(" / ")
    defs = ""
    body = ""

    # top bar: four-spectrum mark, wordmark label, kicker, live status dot and ident
    for i, col in enumerate(c["grad"]):
        body += rect(round(28 + (i % 2) * 7.3, 2), round(25 + (i // 2) * 7.3, 2), 5.2, 5.2, col, 1.5)
    defs += gradient_stops(c, "headInk", x1=141, x2=233)
    body += (
        f'<text x="49" y="37.5" font-family="{MONO}" font-size="13.5" font-weight="700" letter-spacing="2.1" '
        f'fill="{c["fg"]}">{escape(brand_a)} / <tspan fill="url(#headInk)">{escape(brand_b)}</tspan></text>'
    )
    body += text(742, 37, profile["kicker"], 10.8, c["muted"], weight=600, anchor="end", spacing=1.45, family=MONO)
    body += f'<circle cx="766" cy="33" r="3.2" fill="{c["mint"]}"/>'
    body += f'<circle class="pulse" cx="766" cy="33" r="3.2" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
    body += text(874, 37.5, profile["ident"], 11.5, c["muted"], weight=600, anchor="end", spacing=1.8, family=MONO)
    defs += lin("rule", 26, 0, 874, 0, [("0", c["cyan"], ".55"), (".55", c["violet"], ".28"), ("1", c["pink"], ".08")])
    body += rect(26, 57, 848, 1, "url(#rule)")

    # row 1: the personal line in English and Arabic, with the establishment date
    defs += gradient_stops(c, "markGrad")
    body += rect(262, 115, 8, 8, "url(#markGrad)", 2)
    body += text(278, 125, personal["en"], 15.4, c["fg"], weight=600)
    body += arabic(278, 144, personal["ar"], 13.4, c["muted"], weight=500, anchor="end")
    body += text(874, 125, profile["since"], 11, c["dim"], weight=600, anchor="end", spacing=1.4, family=MONO)

    # portrait: aurora halo, glass card, twinkling tile mask, active-day spectrum tiles,
    # tinted wash, vignette, drifting scan beam and corner brackets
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

    # every active day lights one cell of the 20x20 portrait grid (365 days, row-major, local time)
    tile = round(step - 2.2, 2)
    ramp = (None, 0.22, 0.48, 0.74, 1.0)
    lit = []
    for i, v in enumerate(vals):
        if v > 0:
            row, col = divmod(i, 20)
            tx, ty = round(px + col * step + 1.1, 2), round(py + row * step + 1.1, 2)
            lit.append(
                f'<rect class="lit" x="{tx}" y="{ty}" width="{tile}" height="{tile}" rx="1.7" '
                f'fill="{lerp_stops(c["grad"], ramp[v])}" stroke="{c["bg0"]}" stroke-opacity=".55" stroke-width=".7" '
                f'style="--i:{i}"/>'
            )
    today_row, today_col = divmod(len(vals) - 1, 20)
    nx, ny = round(px + today_col * step - .4, 2), round(py + today_row * step - .4, 2)
    body += (
        f'<g class="days">{"".join(lit)}'
        f'<rect class="nowTile" x="{nx}" y="{ny}" width="{round(step + .8, 2)}" height="{round(step + .8, 2)}" rx="2.4" '
        f'fill="none" stroke="{c["mint"]}" stroke-width="1.1"/></g>'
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

    # data readout under the wordmark: the snapshot numbers the portrait and the activity board share
    active, total_days = stats["active"], len(keys)
    body += (
        f'<text x="262" y="272" font-family="{MONO}" font-size="9.4" font-weight="600" letter-spacing=".9" fill="{c["muted"]}">'
        f'<tspan fill="{c["fg"]}" font-weight="800">{active}</tspan> / {total_days} DAYS ACTIVE '
        f'<tspan fill="{c["dim"]}">·</tspan> <tspan fill="{c["fg"]}" font-weight="800">{stats["contributions"]:,}</tspan> CONTRIBUTIONS '
        f'<tspan fill="{c["dim"]}">·</tspan> <tspan fill="{c["fg"]}" font-weight="800">{stats["longest"]}</tspan> DAYS LONGEST STREAK</text>'
    )
    body += text(874, 272, f"SNAPSHOT {keys[-1]:%d %b %Y}".upper(), 9.4, c["dim"], weight=700, anchor="end", spacing=1.1, family=MONO)

    # bottom rule + bilingual tagline, motto and the marginalia under the portrait
    defs += lin("rule2", 262, 0, 874, 0, [("0", c["cyan"], ".6"), (".45", c["violet"], ".35"), ("1", c["pink"], ".06")])
    body += rect(262, 282, 612, 1, "url(#rule2)")
    defs += gradient_stops(c, "mottoInk", x1=690, x2=874)
    defs += gradient_stops(c, "nameArInk", x1=52, x2=150)
    body += text(262, 303, tagline["en"], 14.6, c["fg"], weight=500)
    body += text(874, 303, motto["en"], 14.6, "url(#mottoInk)", weight=800, anchor="end")
    body += arabic(262, 326, tagline["ar"], 16.2, c["muted"], weight=500, anchor="end")
    body += arabic(874, 326, motto["ar"], 16.6, "url(#mottoInk)", weight=700, anchor="start")
    body += arabic(52, 300, profile["name_ar"], 21.5, "url(#nameArInk)", weight=700, anchor="end")
    body += text(52, 318, profile["caption"], 10.8, c["muted"], family="Georgia,'Times New Roman',serif",
                 extra='font-style="italic"')
    body += text(52, 335, profile["name_en"].upper(), 8.2, c["dim"], weight=700, spacing=1.1, family=MONO)

    # drifting pixels in the negative space
    floats = [
        (240, 92, 4, c["cyan"], 3, -18, 6.2, 0),
        (848, 74, 4, c["pink"], -3, -16, 7.1, -2.1),
        (238, 180, 3, c["blue"], 2.5, -14, 6.6, -1.2),
        (240, 336, 3, c["violet"], 3, -16, 7.4, -3.6),
        (700, 338, 3, c["cyan"], -2.5, -12, 8.0, -5.5),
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
        ".pulse{animation:pulse 2.4s ease-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes pulse{0%{opacity:.95;transform:scale(1)}70%{opacity:.2;transform:scale(2.6)}100%{opacity:0;transform:scale(2.6)}}"
        ".float{opacity:0;animation:drift var(--dur,6s) linear var(--delay,0s) infinite}"
        "@keyframes drift{0%{opacity:0;transform:translate(0,0)}12%{opacity:.85}70%{opacity:.45}100%{opacity:0;transform:translate(var(--dx,0px),var(--dy,-18px))}}"
        ".arm{animation:arm 6.8s ease-in-out infinite}"
        "@keyframes arm{0%,100%{opacity:.5}50%{opacity:.95}}"
        ".lit{animation:lit 5.8s ease-in-out infinite;animation-delay:calc(var(--i,0)*-.41s)}"
        "@keyframes lit{0%,100%{opacity:.66}50%{opacity:1}}"
        ".nowTile{animation:nowRing 3.2s ease-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes nowRing{0%{transform:scale(1);opacity:.95}70%{transform:scale(1.5);opacity:.15}100%{transform:scale(1.5);opacity:0}}"
        "@media(prefers-reduced-motion:reduce){.scanbar{animation:none;opacity:0}.float{animation:none;opacity:0}"
        ".pulse,.arm{animation:none;opacity:.85}.lit{animation:none;opacity:.94}.nowTile{animation:none;opacity:.9}}"
    )
    title = f"{profile['name_en']} · {profile['name_ar']} — {profile['brand']}"
    desc = (
        f"An aurora-toned portrait of {profile['name_en']} revealed through twinkling tiles, with {active} of its 400 tiles "
        f"lit in spectrum colours to mark {active} active days and a mint ring on today. Beside it, the italic gradient wordmark "
        f"{profile['wordmark']}. Personal line: {personal['en']} / {personal['ar']} "
        f"Readout: {active} / {total_days} days active, {stats['contributions']:,} contributions, {stats['longest']} days longest streak, "
        f"snapshot {long_date(keys[-1])}. Bilingual tagline: {tagline['en']} / {tagline['ar']} "
        f"Motto: {motto['en']} / {motto['ar']} Beneath the portrait: {profile['name_ar']}, the caption \u201c{profile['caption']}\u201d "
        f"and the name {profile['name_en']}."
    )
    return document(W, H, title, desc, c, defs, body, css=css, rx=20)


# --------------------------------------------------------------------------- activity + waveform


def guide_step(top):
    """Nice round step between horizontal count guides for a given daily maximum."""
    for step in (5, 10, 20, 25, 50, 100, 200, 250, 500, 1000):
        if top / step <= 6:
            return step
    return 1000


def mono_w(value, size, spacing=0.0):
    """Approximate advance width of a monospace run, used only to place legend items."""
    return len(value) * (size * 0.6 + spacing)


def place_milestones(points, x_lo, x_hi, y_min, y_base, r=7.2):
    """Seat numbered milestone chips above their data points without overlaps.

    Candidates are tried in order (above the point, on it, higher tiers, sideways) and a chip
    is accepted only when it clears every chip already seated and stays inside the plot.
    """
    candidates = ((0, -15), (0, 0), (0, -32), (-16, -8), (-17, -17), (0, -47), (-30, -6), (-31, -20), (15, -17), (-17, 8))
    placed = []
    for item, px, py in points:
        chosen = None
        for ox, oy in candidates:
            cx, cy = px + ox, py + oy
            if not (x_lo + r <= cx <= x_hi - r and y_min + r <= cy <= y_base - r):
                continue
            if all((cx - qx) ** 2 + (cy - qy) ** 2 >= (2 * r + 2.2) ** 2 for qx, qy in placed):
                chosen = (cx, cy)
                break
        if chosen is None:
            chosen = (px, py)
        placed.append(chosen)
        yield item, px, py, chosen[0], chosen[1]


def board(c, keys, vals, counts):
    W, H = 900, 504
    defs = ""
    body = ""
    total = len(keys)
    active = sum(v > 0 for v in vals)
    contributions = sum(counts)
    longest, streak_s, streak_e = streak_span(vals)
    peak_total, peak_s, peak_e = peak_week_span(counts)
    max_count = max(counts) if counts else 0
    max_idx = counts.index(max_count) if counts else 0
    first_active = next((i for i, v in enumerate(vals) if v > 0), None)
    act = section_cfg(CFG, "activity")

    # shared paint: spectrum inks, panel sheen and rules
    defs += gradient_stops(c, "numGrad", x1=22, x2=878)
    defs += gradient_stops(c, "markGrad")
    defs += (
        '<linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{c["sheen_color"]}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="{c["sheen_color"]}" stop-opacity="{c["sheen"]}"/>'
        f'<stop offset="1" stop-color="{c["sheen_color"]}" stop-opacity="0"/></linearGradient>'
    )
    defs += lin("rule", 22, 0, 878, 0, [("0", c["cyan"], ".55"), (".55", c["violet"], ".28"), ("1", c["pink"], ".08")])

    # header
    for i, col in enumerate(c["grad"]):
        body += rect(round(22 + (i % 2) * 5.6, 2), round(19 + (i // 2) * 5.6, 2), 4.2, 4.2, col, 1.2)
    body += text(44, 38.5, "PUBLIC ACTIVITY", 18.5, "url(#numGrad)", weight=800, spacing=1.6)
    body += f'<rect x="248" y="22" width="1" height="20" fill="{c["line2"]}" fill-opacity=".7"/>'
    body += arabic(262, 38.5, act["ar"], 18.5, c["muted"], weight=700, anchor="end")
    body += text(878, 37.5, f"SNAPSHOT / {keys[-1]:%Y-%m-%d}", 11.5, c["muted"], weight=600, anchor="end", spacing=1.4, family=MONO)
    body += rect(22, 55, 856, 1, "url(#rule)")

    # stat tiles
    stats = [
        (f"{active}", "ACTIVE DAYS", f"OF {total} DAYS"),
        (f"{longest}", "LONGEST STREAK", f"{short_date(keys[streak_s]).upper()}–{keys[streak_e]:%d}"),
        (f"{peak_total}", "PEAK WEEK", f"7-DAY · {short_date(keys[peak_s]).upper()}–{keys[peak_e]:%d}"),
        (f"{contributions:,}", "VISIBLE CONTRIBUTIONS", "OVER 1 YEAR"),
    ]
    card_y, card_h, card_w, gap = 67, 84, 208, 8
    for i, (value, label, note) in enumerate(stats):
        x = 22 + i * (card_w + gap)
        body += rect(x, card_y, card_w, card_h, c["plate"], 14, f'stroke="{c["line"]}" stroke-width="1"')
        body += text(x + 14, card_y + 24, label, 10.2, c["muted"], weight=700, spacing=1.1, family=MONO)
        body += text(x + 13.5, card_y + 66, value, 31, "url(#numGrad)", weight=800)
        body += text(x + card_w - 14, card_y + 65, note, 8.2, c["dim"], weight=600, anchor="end", spacing=.9, family=MONO)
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
        body += f'<rect class="sheen" x="{x + 8}" y="{card_y}" width="54" height="{card_h}" fill="url(#sheenGrad)" style="--i:{i}"/>'

    # waveform section label
    body += rect(22, 163, 8, 8, "url(#markGrad)", 2)
    body += text(38, 172, "CONTRIBUTION WAVEFORM", 11.5, c["fg"], weight=700, spacing=1.3, family=MONO)
    body += text(878, 172, "ONE POINT PER DAY / UTC", 10, c["dim"], weight=600, anchor="end", spacing=1.1, family=MONO)

    # waveform panel
    panel_x, panel_y, panel_w, panel_h = 18, 182, 864, 270
    x0, x1 = 66, 858
    y_top, y_base = 232, 422
    dx = (x1 - x0) / (total - 1)
    scale = (y_base - y_top - 8) / max(1, max_count)

    def X(i):
        return x0 + i * dx

    def Y(v):
        return y_base - v * scale

    body += rect(panel_x, panel_y, panel_w, panel_h, c["gridbg"], 14, f'stroke="{c["line"]}" stroke-width="1"')

    # month grid + count guides
    months_seen = set()
    for i, day in enumerate(keys):
        if day.day == 1 and day.month not in months_seen:
            months_seen.add(day.month)
            mx = round(X(i), 1)
            body += f'<path d="M{mx} {y_top}V{y_base}" stroke="{c["line"]}" stroke-opacity=".75" stroke-width="1" stroke-dasharray="2 4"/>'
            body += text(round(mx + 4, 1), 440, MONTH_LABELS[day.month - 1].upper(), 8.8, c["muted"], weight=600, spacing=.5, family=MONO)
    step = guide_step(max_count)
    for g in range(step, max_count + 1, step):
        gy = round(Y(g), 1)
        body += f'<path d="M{x0} {gy}H{x1}" stroke="{c["line"]}" stroke-opacity=".6" stroke-width="1" stroke-dasharray="2 5"/>'
        body += text(60, round(gy + 2.8, 1), str(g), 8.2, c["dim"], weight=600, anchor="end", family=MONO)

    # longest-streak and peak-week ribbons (nested at the right edge of the year)
    streak_x = (round(X(streak_s) - dx / 2, 1), round(X(streak_e) + dx / 2, 1))
    peak_x = (round(X(peak_s) - dx / 2, 1), round(X(peak_e) + dx / 2, 1))
    body += rect(streak_x[0], y_top, round(streak_x[1] - streak_x[0], 1), y_base + 6 - y_top, c["violet"], 2.5,
                 f'fill-opacity=".11" stroke="{c["violet"]}" stroke-opacity=".45" stroke-width=".8"')
    body += rect(streak_x[0], y_top, round(streak_x[1] - streak_x[0], 1), 2.8, c["violet"], 1.4)
    body += rect(peak_x[0], y_top + 3.4, round(peak_x[1] - peak_x[0], 1), y_base + 6 - y_top - 3.4, c["pink"], 2.5,
                 f'fill-opacity=".12" stroke="{c["pink"]}" stroke-opacity=".5" stroke-width=".8"')
    body += rect(peak_x[0], y_top + 3.4, round(peak_x[1] - peak_x[0], 1), 2.8, c["pink"], 1.4)

    # baseline + daily rug (365 ticks; active days recoloured in spectrum order)
    body += rect(x0, y_base, x1 - x0, 1.1, c["line2"], 0, 'fill-opacity=".75"')
    body += (
        f'<path d="M{x0} {y_base + 3.8}H{x1}" fill="none" stroke="{c["muted"]}" stroke-opacity=".45" '
        f'stroke-width="1" stroke-dasharray="1 {dx - 1:.5f}" stroke-dashoffset="-.5"/>'
    )
    ramp = (None, 0.22, 0.48, 0.74, 1.0)
    for level in range(1, 5):
        seg = "".join(f"M{X(i):.1f} {y_base + 2.2}v4" for i, v in enumerate(vals) if v == level)
        if seg:
            body += f'<path d="{seg}" fill="none" stroke="{lerp_stops(c["grad"], ramp[level])}" stroke-width="1.3"/>'

    # milestone leader lines + ribbon leaders sit under the waveform
    milestones = window_milestones(keys)
    marks = [
        (m, X(m["idx"]), Y(counts[m["idx"]]))
        for m in milestones
    ]
    seats = list(place_milestones([(m, px, py) for m, px, py in marks], x0, x1, y_top, y_base))
    for m, px, py, cx, cy in seats:
        if (cx, cy) != (px, py):
            body += f'<path d="M{cx:.1f} {cy:.1f}L{px:.1f} {py:.1f}" stroke="{c["muted"]}" stroke-opacity=".7" stroke-width=".9"/>'

    # quiet stretch before the first active day, when there is room to say so
    if first_active is not None and first_active >= 45:
        end_x = X(first_active) - 10
        note_x, note_y = x0 + 12, y_base - 13
        note = f"SILENT · {first_active} DAYS UNTIL {short_date(keys[first_active]).upper()}"
        body += text(note_x, note_y, note, 8.2, c["dim"], weight=600, spacing=1.1, family=MONO)
        if end_x > note_x + mono_w(note, 8.2, 1.1) + 14:
            lx = round(note_x + mono_w(note, 8.2, 1.1) + 8, 1)
            body += f'<path d="M{lx} {note_y - 3}H{round(end_x, 1)}" stroke="{c["dim"]}" stroke-opacity=".5" stroke-width=".8" stroke-dasharray="1 3"/>'

    # streak + peak labels left of the ribbons, with dashed leaders to the bands
    ribbon_labels = (
        (streak_x[0], y_base - 107, c["violet"], "LONGEST STREAK", f"{longest} DAYS"),
        (peak_x[0], y_base - 63, c["pink"], "PEAK WEEK", f"{peak_total} CONTRIBUTIONS"),
    )
    label_end = 754
    for band_x, ly, col, head, tail in ribbon_labels:
        body += f'<path d="M{label_end + 6} {ly - 3}H{band_x}" stroke="{col}" stroke-opacity=".62" stroke-width="1" stroke-dasharray="2 2.6" stroke-linecap="round"/>'
        body += f'<circle cx="{band_x}" cy="{ly - 3}" r="1.8" fill="{col}"/>'

    # spectrum waveform: one path in defs, reused for area fill, halo and crisp stroke
    line_d, _ = waveform_paths(vals, x0, x1, y_base, scale)
    defs += f'<path id="wave" d="{line_d}"/>'
    defs += gradient_stops(c, "waveArea", x1=x0, x2=x1)
    defs += gradient_stops(c, "waveInk", x1=x0, x2=x1)
    defs += lin("waveFade", 0, y_base, 0, y_top, [("0", c["cyan"], ".26"), (".55", c["blue"], ".07"), ("1", c["violet"], "0")])
    body += '<use href="#wave" fill="url(#waveArea)" fill-opacity=".17" stroke="none"/>'
    body += '<use href="#wave" fill="url(#waveFade)" stroke="none"/>'
    body += '<use class="waveGlow" href="#wave" fill="none" stroke="url(#waveInk)" stroke-width="5.5" stroke-linejoin="round" stroke-linecap="round"/>'
    body += '<use href="#wave" fill="none" stroke="url(#waveInk)" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/>'

    # ribbon labels on top of the waveform
    for band_x, ly, col, head, tail in ribbon_labels:
        body += (
            f'<text x="{label_end}" y="{ly}" text-anchor="end" font-family="{MONO}" font-size="8.8" letter-spacing=".8">'
            f'<tspan fill="{col}" font-weight="800">{escape(head)}</tspan>'
            f'<tspan fill="{c["muted"]}" font-weight="600"> · {escape(tail)}</tspan></text>'
        )

    # numbered milestone chips: opaque seats with gradient rings, anchor dots on the curve
    for m, px, py, cx, cy in seats:
        body += f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7.2" fill="{c["bg0"]}" stroke="url(#waveInk)" stroke-width="1.5"/>'
        body += text(round(cx, 1), round(cy + 2.6, 1), m["no"], 7.4, c["fg"], weight=700, anchor="middle", spacing=.2, family=MONO)
    for m, px, py, cx, cy in seats:
        if (cx, cy) != (px, py):
            body += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="2.3" fill="url(#waveInk)" stroke="{c["bg0"]}" stroke-width=".8"/>'

    # legend inside the panel: two rows of milestones, today marker on the right of row one
    legend_x, legend_row, legend_y = 36, 0, (202, 217)
    legend_max = 752
    for m in milestones:
        date_s = short_date(m["day"]).upper()
        width = 17 + mono_w(m["label"], 8.6, .55) + mono_w(" · " + date_s, 8.6, .55)
        if legend_row == 0 and legend_x + width > legend_max:
            legend_row, legend_x = 1, 36
        ly = legend_y[legend_row]
        body += f'<circle cx="{round(legend_x + 6.5, 1)}" cy="{round(ly - 3.1, 1)}" r="6.4" fill="{c["gridbg"]}" stroke="url(#waveInk)" stroke-width="1.3"/>'
        body += text(round(legend_x + 6.5, 1), round(ly - .6, 1), m["no"], 7.0, c["fg"], weight=700, anchor="middle", spacing=.2, family=MONO)
        body += (
            f'<text x="{round(legend_x + 17, 1)}" y="{ly}" font-family="{MONO}" font-size="8.6" letter-spacing=".55">'
            f'<tspan fill="{c["fg"]}" font-weight="700">{escape(m["label"])}</tspan>'
            f'<tspan fill="{c["dim"]}" font-weight="600"> · {escape(date_s)}</tspan></text>'
        )
        legend_x = round(legend_x + width + 18, 1)
    today_label = f"TODAY · {short_date(keys[-1]).upper()}"
    today_w = mono_w(today_label, 8.8, 1.0)
    body += f'<circle cx="{round(864 - today_w - 9, 1)}" cy="{"198.9"}" r="3" fill="{c["mint"]}"/>'
    body += text(864, 202, today_label, 8.8, c["mint"], weight=700, anchor="end", spacing=1.0, family=MONO)

    # today beacon at the right edge of the year
    body += f'<path class="todayLine" d="M{x1} {y_top}V{y_base + 5}" stroke="{c["mint"]}" stroke-opacity=".6" stroke-width="1" stroke-dasharray="2.2 3"/>'
    body += f'<circle class="beaconPulse" cx="{x1}" cy="{y_base}" r="3.1" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
    body += f'<circle class="beacon" cx="{x1}" cy="{y_base}" r="3.1" fill="{c["mint"]}"/>'

    # footer line
    window = f"{keys[0]:%d %b %Y} – {keys[-1]:%d %b %Y}".upper()
    body += text(22, 478, f"PUBLIC GITHUB CALENDAR / {window} UTC", 10, c["dim"], weight=600, spacing=.8, family=MONO)
    body += text(878, 478, f"WAVEFORM · {total} DAYS · {active} ACTIVE · LIVE", 10, c["dim"], weight=600, anchor="end", spacing=.8, family=MONO)

    css = (
        ".waveGlow{opacity:.2;animation:waveGlow 5.6s ease-in-out infinite}"
        "@keyframes waveGlow{0%,100%{opacity:.13}50%{opacity:.36}}"
        ".beaconPulse{animation:beaconPulse 3.2s ease-out infinite;transform-box:fill-box;transform-origin:center}"
        "@keyframes beaconPulse{0%{opacity:.95;transform:scale(1)}70%{opacity:.15;transform:scale(2.8)}100%{opacity:0;transform:scale(2.8)}}"
        ".beacon{animation:beacon 3.2s ease-in-out infinite}"
        "@keyframes beacon{0%,100%{opacity:1}50%{opacity:.55}}"
        ".todayLine{animation:march 1.6s linear infinite}"
        "@keyframes march{to{stroke-dashoffset:-10.4}}"
        ".sheen{opacity:0;animation:sheen 9s ease-in-out infinite;animation-delay:calc(var(--i,0)*1.25s + 2.4s)}"
        "@keyframes sheen{0%{opacity:0;transform:translateX(-30px)}5%{opacity:1}14%{opacity:.9;transform:translateX(150px)}20%,100%{opacity:0;transform:translateX(160px)}}"
        "@media(prefers-reduced-motion:reduce){.waveGlow,.beaconPulse,.beacon,.todayLine,.sheen{animation:none}"
        ".beaconPulse{opacity:0}.sheen{opacity:0}}"
    )
    milestone_text = "; ".join(
        f"{m['no']} {m['label']} on {short_date(m['day'])} ({counts[m['idx']]} contribution{'s' if counts[m['idx']] != 1 else ''})" for m in milestones
    )
    summary = (
        f"{active} active days out of {total}; {contributions:,} visible contributions. "
        f"Peak day {max_count} on {short_date(keys[max_idx])}. Longest streak {longest} days ({short_date(keys[streak_s])} to {short_date(keys[streak_e])}). "
        f"Peak week {peak_total} contributions ({short_date(keys[peak_s])} to {short_date(keys[peak_e])}). "
        + (f"Milestones on the curve: {milestone_text}. " if milestone_text else "")
        + (f"The first {first_active} days are silent. " if first_active else "")
        + f"A smooth spectrum waveform plots each day's count, with a pulsing today beacon on {short_date(keys[-1])}."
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
    defs += lin("leadInk", 252, 0, 650, 0, [("0", c["line2"], ".18"), (".45", c["muted"], ".62"), ("1", c["line2"], ".22")])
    defs += (
        '<linearGradient id="checkInk" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{c["cyan"]}"/><stop offset=".55" stop-color="{c["violet"]}"/>'
        f'<stop offset="1" stop-color="{c["pink"]}"/></linearGradient>'
    )
    body += f'<text x="26" y="32" fill="{c["cyan"]}" font-family="{MONO}" font-size="16" font-weight="700">$</text>'
    body += text(46, 32, foot["command"], 16, c["fg"], weight=700, family=MONO)
    body += text(874, 31, foot["end_label"], 10.5, c["muted"], weight=700, anchor="end", spacing=1.5, family=MONO)
    body += (
        '<line x1="252" y1="27.3" x2="650" y2="27.3" stroke="url(#leadInk)" stroke-width="1.7" '
        'stroke-linecap="round" stroke-dasharray="0.1 5.6"/>'
    )
    body += rect(26, 43, 848, 1, "url(#rule)")

    # spectrum carrier: one square per tick, a wave travels along it and both ends fade softly
    defs += (
        '<linearGradient id="carrierInk" gradientUnits="userSpaceOnUse" x1="26" y1="0" x2="874" y2="0">'
        '<stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".05" stop-color="#fff" stop-opacity="1"/>'
        '<stop offset=".95" stop-color="#fff" stop-opacity="1"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        "</linearGradient>"
    )
    defs += '<mask id="carrierFade" maskUnits="userSpaceOnUse" x="26" y="48" width="848" height="16">'
    defs += '<rect x="26" y="48" width="848" height="16" fill="url(#carrierInk)"/></mask>'
    body += '<g mask="url(#carrierFade)">'
    n = 85
    for i in range(n):
        x = 26 + i * 10
        col = lerp_stops(c["grad"], i / (n - 1))
        body += (
            f'<rect class="wave" x="{x}" y="52" width="8" height="8" rx="2" fill="{col}" '
            f'style="animation-delay:-{i * 0.054:.3f}s"/>'
        )
    body += "</g>"

    body += '<g class="ok">'
    body += f'<circle cx="32" cy="82" r="7" fill="none" stroke="url(#checkInk)" stroke-width="1.6"/>'
    body += f'<path d="M28.6 82.2 L31.2 84.8 L35.6 79.6" fill="none" stroke="url(#checkInk)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    body += "</g>"
    body += text(46, 86, foot["status"], 12.5, c["muted"], weight=500, family=MONO)
    body += text(874, 86, profile["build"], 10, c["dim"], weight=700, anchor="end", spacing=1.4, family=MONO)

    # transmission log: the four chapters in Roman numerals, closed by a mint check
    stages = [section_cfg(cfg, sid)["stage_en"] for sid in CHAPTERS]
    numerals = [roman_numeral(i + 1) for i in range(len(CHAPTERS))]
    log_plain = " · ".join(f"{num} {stage}" for num, stage in zip(numerals, stages))
    log_x, log_size, log_spacing = 306.0, 9.6, 1.05
    log_body = ""
    for i, (num, stage) in enumerate(zip(numerals, stages)):
        if i:
            log_body += f'<tspan fill="{c["dim"]}"> · </tspan>'
        log_body += f'<tspan fill="{c["grad"][i]}">{num}</tspan><tspan fill="{c["fg"]}"> {escape(stage)}</tspan>'
    body += (
        f'<text x="{log_x}" y="86" font-family="{MONO}" font-size="{log_size}" font-weight="700" '
        f'letter-spacing="{log_spacing}">{log_body}</text>'
    )
    loop_cx = round(log_x + mono_w(log_plain, log_size, log_spacing) + 17, 1)
    loop_cy = 82.6
    body += '<g class="loop">'
    body += f'<circle cx="{loop_cx}" cy="{loop_cy}" r="5.6" fill="none" stroke="{c["mint"]}" stroke-width="1.3"/>'
    body += (
        f'<path d="M{round(loop_cx - 2.6, 2)} {round(loop_cy + .2, 2)} L{round(loop_cx - .6, 2)} {round(loop_cy + 2.2, 2)} '
        f'L{round(loop_cx + 3, 2)} {round(loop_cy - 2, 2)}" fill="none" stroke="{c["mint"]}" stroke-width="1.5" '
        'stroke-linecap="round" stroke-linejoin="round"/></g>'
    )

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
        ".loop{animation:ok 4.8s ease-in-out infinite}"
        "@media(prefers-reduced-motion:reduce){.wave{animation:none;opacity:.8}.ok,.loop{animation:none;opacity:.9}"
        ".sigWipe{animation:none;transform:none}.sigInk{animation:none;opacity:1}.sigNib{display:none}.sealSpin{animation:none}}"
    )
    title = f"{foot['end_label']} · {profile['name_en']} — {profile['brand']}"
    desc = (
        f"Decorative colophon; no command is executed. Terminal line: $ {foot['command']} — {foot['status']}, "
        f"with a dotted leader to {foot['end_label']}. "
        "A wave travels along a spectrum of 85 squares that fades softly at both ends. "
        f"A transmission log reads {log_plain}, closed by a mint check. "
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
    stats = {
        "keys": keys,
        "vals": vals,
        "counts": counts,
        "active": sum(v > 0 for v in vals),
        "contributions": sum(counts),
        "longest": streak_span(vals)[0],
    }
    if not args.activity_only:
        portrait_jpeg = b64encode((DATA / "portrait-detail.jpg").read_bytes()).decode("ascii")
    outputs = {}
    for theme, c in THEMES.items():
        chart, summary = board(c, keys, vals, counts)
        outputs[f"activity-{theme}.svg"] = chart
        if not args.activity_only:
            outputs[f"hero-{theme}.svg"] = hero(c, portrait_jpeg, CFG, stats)
            outputs[f"footer-{theme}.svg"] = footer(c, CFG)
    # Generate everything before replacing existing assets; fail-closed on malformed calendar data.
    for name, content in outputs.items():
        write_asset(DATA / name, content)
    if args.refresh or args.source_html:
        write_asset(path, json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n")
    print(keys[0], keys[-1], summary)


if __name__ == "__main__":
    main()
