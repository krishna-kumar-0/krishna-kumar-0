#!/usr/bin/env python3
"""Generate an isometric contribution city and an animated aquarium as SVG.

No dependencies beyond Python 3.10+. Uses GitHub's contribution calendar.
No token is stored in any generated file. No JavaScript or remote SVG assets.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parents[1]
USER = "krishna-kumar-0"
QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays { date weekday contributionCount }
        }
      }
    }
  }
}
"""
W, H = 1200, 450
FONT = "Inter,Arial,Helvetica,sans-serif"
MONO = "ui-monospace,Consolas,monospace"
LIME = "#d7ff3c"
MUTED = "#96a7b3"


@dataclass(frozen=True)
class Day:
    date: date
    week: int
    weekday: int
    count: int


def get_calendar(login: str, token: str) -> dict:
    req = Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": login}}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "krishna-profile-visuals"},
        method="POST",
    )
    try:
        with urlopen(req, timeout=45) as response:
            payload = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"GitHub GraphQL HTTP {exc.code}; verify authentication and permissions.") from None
    except URLError as exc:
        raise RuntimeError(f"GitHub GraphQL network error: {exc.reason}") from None
    if payload.get("errors"):
        messages = "; ".join(str(e.get("message", "Unknown error")) for e in payload["errors"])
        raise RuntimeError(f"GitHub GraphQL returned errors: {messages}")
    user = payload.get("data", {}).get("user")
    if not user:
        raise RuntimeError(f"GitHub user {login!r} was not found.")
    return user["contributionsCollection"]["contributionCalendar"]


def parse_calendar(calendar: dict) -> tuple[list[Day], int]:
    weeks = calendar["weeks"]
    if not 1 <= len(weeks) <= 54:
        raise ValueError("Unexpected calendar length.")
    days = []
    seen = set()
    for i, week in enumerate(weeks):
        for item in week["contributionDays"]:
            d = date.fromisoformat(item["date"])
            weekday = int(item["weekday"])
            count = int(item["contributionCount"])
            if weekday != (d.weekday() + 1) % 7 or count < 0 or d in seen:
                raise ValueError("Unexpected contribution data.")
            seen.add(d)
            days.append(Day(d, i, weekday, count))
    if not days:
        raise ValueError("No contribution days returned by GitHub.")
    days.sort(key=lambda day: day.date)
    return days, int(calendar["totalContributions"])


def placeholder_days() -> list[Day]:
    # Clearly labeled illustration before the first authenticated run.
    rng = random.Random(42)
    today = date.today()
    first = today - timedelta(days=364)
    sunday = first - timedelta(days=(first.weekday() + 1) % 7)
    return [Day(first + timedelta(days=i), ((first+timedelta(days=i))-sunday).days // 7,
                ((first+timedelta(days=i)).weekday()+1)%7,
                rng.choice([1, 2, 3, 5, 8, 13, 21]) if rng.random() < (.14 + .36*(i/364)) else 0)
            for i in range(365)]


def text(x, y, value, size=15, color=MUTED, weight=400, anchor="start", font=FONT):
    return (f'<text x="{x}" y="{y}" fill="{color}" font-family="{font}" '
            f'font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>')


def polygon(points, fill, stroke="", width=1, extra=""):
    pts = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
    s = f' stroke="{stroke}" stroke-width="{width}"' if stroke else ""
    return f'<polygon points="{pts}" fill="{fill}"{s} {extra}/>'


def frame(title, description, subtitle, status, accent, bg):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="title desc">',
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>',
        f'<rect x="1" y="1" width="1198" height="448" rx="22" fill="{bg}" stroke="#263847" stroke-width="1.5"/>',
        text(32, 33, "K R I S H N A  /  C O N T R I B U T I O N  L A B", 11, accent, 600, font=MONO),
        text(32, 65, title, 29, "#f2f7f8", 700),
        text(32, 87, subtitle, 13),
        text(1168, 42, status, 15, accent, 600, "end", MONO),
    ]


def summary(days, total):
    if total is None:
        return "DESIGN PREVIEW / NOT LIVE DATA", "Illustrative data only • Run GitHub Actions to populate your actual contribution calendar."
    return (f"{total:,} CONTRIBUTIONS  /  {sum(d.count > 0 for d in days)} ACTIVE DAYS",
            f"{days[0].date:%d %b %Y} — {days[-1].date:%d %b %Y}  •  GitHub contribution calendar")


def level(count, maxcount):
    if count <= 0:
        return 0
    return min(4, max(1, math.ceil(4 * math.log1p(count) / math.log1p(max(1, maxcount)))))


def city(days: list[Day], total: int | None) -> str:
    status, period = summary(days, total)
    out = frame("Contribution City", "Isometric buildings representing daily GitHub contributions.",
                "Every building is a day. Taller towers mean more contributions.", status, LIME, "#0a151c")
    out += ['''<defs>
      <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#10252c"/><stop offset="1" stop-color="#0b1720"/></linearGradient>
      <radialGradient id="light"><stop stop-color="#8cf620" stop-opacity=".22"/><stop offset="1" stop-color="#8cf620" stop-opacity="0"/></radialGradient>
      <clipPath id="scene"><rect x="22" y="105" width="1156" height="298" rx="14"/></clipPath>
    </defs>''',
            '<rect x="22" y="105" width="1156" height="298" rx="14" fill="url(#sky)" stroke="#24434a"/>',
            '<g clip-path="url(#scene)">',
            '<ellipse cx="790" cy="230" rx="430" ry="160" fill="url(#light)"/>']
    for i in range(24):
        x = 48 + (i * 127) % 1100
        y = 113 + (i * 31) % 105
        out.append(f'<circle cx="{x}" cy="{y}" r="{0.8 if i%3 else 1.4}" fill="#87b1a0" opacity=".35"/>')
    # Consistent two-axis projection. The faces are real projected polygons.
    def coord(week, weekday):
        return (145 + 18.7*week - 13.0*weekday, 200 + 1.8*week + 12.0*weekday)
    def tile(x, y, height=0, sx=0, sy=0):
        # Top corners follow the same projection as the city grid.
        x += sx
        y += sy - height
        return [(x-15.25, y+5), (x+3.45, y+7), (x+16.45, y-5), (x-2.25, y-7)]
    # Platform wider than the calendar, with visible base thickness.
    lo, hi = min(d.week for d in days), max(d.week for d in days)
    a=coord(lo-.58,-.7); b=coord(hi+.7,-.7); c=coord(hi+.7,6.7); d=coord(lo-.58,6.7)
    out += [polygon([d,c,(c[0],c[1]+10),(d[0],d[1]+10)], "#102d31", "#2a5352"),
            polygon([b,c,(c[0],c[1]+10),(b[0],b[1]+10)], "#193b3c", "#2a5352"),
            polygon([a,b,c,d], "#12282a", "#3b6760")]
    maxcount = max((d.count for d in days), default=1)
    palette = [("#203c3e","#142a2f","#162e32"),("#55a566","#236455","#317b54"),
               ("#81c94f","#2d7752","#4d9e55"),("#b5e34b","#4f924b","#79aa47"),("#defd68","#6cad3f","#94c84a")]
    # First paint every footprint; sort towers in depth order for correct occlusion.
    ordered = sorted(days, key=lambda p: coord(p.week,p.weekday)[1])
    for item in ordered:
        x,y = coord(item.week,item.weekday)
        fill = palette[level(item.count,maxcount)][0] if item.count else "#1e3638"
        out.append(polygon(tile(x,y), fill, "#10252b", 1, 'opacity=".72"'))
    for item in ordered:
        if not item.count:
            continue
        x,y=coord(item.week,item.weekday)
        h = 8 + 85*math.log1p(item.count)/math.log1p(maxcount)
        bot = [(x+(px-x)*.80, y+(py-y)*.80) for px,py in tile(x,y)]
        top = [(px,py-h) for px,py in bot]
        colors = palette[level(item.count,maxcount)]
        label = "Illustrative tower (not live data)" if total is None else f"{item.date.isoformat()}: {item.count} contributions"
        out.append(f'<g><title>{escape(label)}</title>')
        out.append(polygon([bot[0],bot[1],top[1],top[0]], colors[1], "#102a2c", .65))
        out.append(polygon([bot[1],bot[2],top[2],top[1]], colors[2], "#102a2c", .65))
        out.append(polygon(top, colors[0], "#c5f582", .45))
        # Window strips reveal vertical height, not extra data.
        for j in range(1,int(h//10)+1):
            yy=y+5-j*9
            out.append(f'<path d="M{x-9:.1f} {yy:.1f} l9 1" stroke="#daf9a0" stroke-width="1.3" opacity=".38"/>')
        if level(item.count,maxcount)==4:
            out.append(f'<circle cx="{x:.2f}" cy="{y-h-1:.2f}" r="2" fill="#f6ffb8"><animate attributeName="opacity" values="1;.25;1" dur="{2+(item.week%3)}s" repeatCount="indefinite"/></circle>')
        out.append('</g>')
    out += ['</g>', text(32, 427, period, 12),
            '<circle cx="955" cy="423" r="4" fill="#55a566"/>', text(965, 427, "Lower", 12),
            '<circle cx="1038" cy="423" r="4" fill="#defd68"/>', text(1048, 427, "Higher activity", 12),
            '</svg>']
    return "\n".join(out)


def fish(x, y, scale, color, tail, path, duration, delay):
    # Static origin is visible even in renderers with animation disabled.
    return f'''<g transform="translate({x} {y})"><g>
      <animateMotion path="{path}" dur="{duration}s" begin="{delay}s" rotate="auto" repeatCount="indefinite"/>
      <g transform="scale({scale})">
        <ellipse cx="-3" cy="0" rx="34" ry="19" fill="{color}" opacity=".12"/>
        <path d="M-20 0 L-38 -14 L-36 0 L-38 14 Z" fill="{tail}"><animate attributeName="opacity" values=".75;1;.75" dur=".7s" repeatCount="indefinite"/></path>
        <path d="M-25 0 Q-7 -21 10 -12 Q25 -6 28 0 Q23 12 10 13 Q-7 20 -25 0Z" fill="{color}" stroke="{tail}" stroke-width="1"/>
        <path d="M-4 -9 Q-13 -23 -20 -10 L-9 -2Z" fill="{tail}" opacity=".7"/>
        <path d="M-3 3 Q2 13 11 5 L5 0Z" fill="{tail}" opacity=".8"/>
        <circle cx="17" cy="-3" r="4" fill="#f6fdff"/><circle cx="18" cy="-3" r="2" fill="#0a1822"/>
        <path d="M24 3h3" stroke="#071b25" stroke-width="1.2" stroke-linecap="round"/>
      </g></g></g>'''


def aquarium(days: list[Day], total: int | None) -> str:
    status, period = summary(days,total)
    out = frame("Contribution Aquarium", "Animated fish swim over a calendar of daily GitHub contribution tiles.",
                "Swim through a year of code. Each glowing tile is one day of activity.", status, "#5fe6db", "#08151f")
    out += ['''<defs>
      <linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#103b4d"/><stop offset=".5" stop-color="#0c2739"/><stop offset="1" stop-color="#081b27"/></linearGradient>
      <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#7ce9e8" stop-opacity=".13"/><stop offset="1" stop-color="#7ce9e8" stop-opacity="0"/></linearGradient>
      <clipPath id="tank"><rect x="23" y="105" width="1154" height="298" rx="14"/></clipPath>
    </defs>''',
            '<rect x="23" y="105" width="1154" height="298" rx="14" fill="url(#water)" stroke="#286672" stroke-width="1.5"/>',
            '<g clip-path="url(#tank)">',
            '<path d="M50 105 L230 105 L490 375 L335 375Z M370 105L460 105L755 375L650 375Z M840 105L940 105L1130 370L1020 370Z" fill="url(#beam)"/>',
            '<path d="M24 118 Q105 109 185 118 T345 118 T505 118 T665 118 T825 118 T985 118 T1177 118" fill="none" stroke="#84e5e5" opacity=".45" stroke-width="1.5"/>']
    peak = max((d.count for d in days), default=1)
    palette = ["#173a49", "#1d797e", "#30a49b", "#60d5b7", "#c5f582"]
    for item in days:
        x,y = 110+18.8*item.week, 153+23*item.weekday
        lv = level(item.count,peak)
        fill = palette[lv]
        label = "Illustrative tile (not live data)" if total is None else f"{item.date.isoformat()}: {item.count} contributions"
        out.append(f'<rect x="{x:.1f}" y="{y}" width="15" height="17" rx="3" fill="{fill}" opacity="{.82 if lv else .75}"><title>{escape(label)}</title></rect>')
    for i in range(7):
        out.append(text(90,166+23*i,["S","M","T","W","T","F","S"][i],10,"#80b3bb",anchor="end",font=MONO))
    # Sand, gravel, kelp and bubbles are decorative, never encoded as contribution counts.
    out += ['<path d="M20 376Q165 359 300 380T570 380T850 374T1180 372V405H20Z" fill="#163b40"/>',
            '<path d="M20 389Q180 373 350 390T700 388T1180 382V405H20Z" fill="#235057"/>']
    for i in range(32):
        x=32+i*36; y=394+(i%3)*3
        out.append(f'<ellipse cx="{x}" cy="{y}" rx="{3+i%4}" ry="{1+i%3}" fill="#53676a" opacity=".6"/>')
    for x, height in [(46,76),(70,54),(1160,73),(1133,48),(1070,28),(260,32)]:
        out.append(f'<path d="M{x} 397 Q{x-14} {397-height*.6} {x+5} {397-height} Q{x+22} {397-height*.42} {x} 397" fill="#2c7772" opacity=".85"/>')
        out.append(f'<path d="M{x+5} 397 Q{x+25} {397-height*.58} {x+12} {397-height*.8}" fill="none" stroke="#55a79a" stroke-width="3" stroke-linecap="round"/>')
    for i in range(15):
        x=48+(i*79)%1104; y=342+(i%4)*10; r=2+i%4
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="#8feee9" opacity=".25"><animateTransform attributeName="transform" type="translate" values="0 0;5 -210" dur="{7+i%6}s" begin="-{i%7}s" repeatCount="indefinite"/><animate attributeName="opacity" values=".25;.65;0" dur="{7+i%6}s" begin="-{i%7}s" repeatCount="indefinite"/></circle>')
    out += [fish(135, 247, .85, "#efc66c", "#e0915c", "M0 0 C240 -64 760 -90 935 -30 C1050 50 540 100 200 70 C60 60 -20 26 0 0 Z", 27, -2),
            fish(1060, 316, .68, "#70dedc", "#3c9eaf", "M0 0 C-240 -40 -800 70 -950 -55 C-1010 -120 -400 -115 -120 -55 C-35 -35 15 -16 0 0 Z", 31, -14),
            fish(385, 124, .56, "#f296b4", "#b962a0", "M0 0 C170 -5 580 -5 680 60 C700 90 400 170 110 120 C-30 90 -50 10 0 0 Z", 22, -8),
            '</g>', text(32, 427, period, 12),
            '<rect x="982" y="416" width="12" height="12" rx="2" fill="#1d797e"/>', text(1000, 427, "Less", 12),
            '<rect x="1048" y="416" width="12" height="12" rx="2" fill="#c5f582"/>', text(1066, 427, "More activity", 12),
            '</svg>']
    return "\n".join(out)


def write_visuals(days, total, output):
    output.mkdir(parents=True, exist_ok=True)
    results = {"city.svg": city(days,total), "fish-tank.svg": aquarium(days,total)}
    for name, content in results.items():
        ET.fromstring(content)  # Refuse to publish invalid XML.
        (output/name).write_text(content+"\n",encoding="utf-8")
        print(f"Generated {output/name}")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--login",default=USER)
    parser.add_argument("--output",type=Path,default=ROOT/"assets")
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--placeholder",action="store_true",help="Generate clearly labeled illustrative initial artwork")
    mode.add_argument("--calendar-json",type=Path,help="Use a GitHub contributionCalendar JSON payload for offline testing")
    args=parser.parse_args()
    if args.placeholder:
        days,total=placeholder_days(),None
    elif args.calendar_json:
        days,total=parse_calendar(json.loads(args.calendar_json.read_text(encoding="utf-8")))
    else:
        token=os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            parser.error("GH_TOKEN is required for live data; use --placeholder for the initial artwork.")
        try:
            days,total=parse_calendar(get_calendar(args.login,token))
        except (RuntimeError,ValueError,KeyError,TypeError) as exc:
            parser.exit(1,f"Contribution visual update failed: {exc}\n")
    write_visuals(days,total,args.output)


if __name__ == "__main__":
    main()
