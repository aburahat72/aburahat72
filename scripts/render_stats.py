#!/usr/bin/env python3
"""Render just the managed README statistics block and a standalone activity chart."""
from __future__ import annotations
import datetime as dt
import html
import json
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/"assets"
START="<!-- PROFILE-STATS:START -->"
END="<!-- PROFILE-STATS:END -->"

def update_marked_block(readme: str, block: str) -> str:
    """Leave user-owned Markdown exactly unchanged outside the single managed block."""
    if readme.count(START)!=1 or readme.count(END)!=1:
        raise ValueError("Expected exactly one START and END statistics marker; README retained")
    head, sep, tail=readme.partition(START)
    if END in head or END not in tail:
        raise ValueError("Statistics markers are out of order; README retained")
    _, _, after=tail.partition(END)
    return head+sep+"\n"+block.rstrip()+"\n"+END+after

def statistics_block(stats: dict) -> str:
    keys=["total_contributions","last_12_months","public_repositories","repository_stars","followers"]
    values=" | ".join(f"**{stats[k]:,}**" for k in keys)
    years=list(sorted(stats["yearly"].items(), key=lambda pair:int(pair[0]),reverse=True))
    rows="\n".join(f"| {year} | {count:,} |" for year,count in years)
    return f"""
| Total contributions | Last 12 months | Public repositories | Repository stars | Followers |
| :---: | :---: | :---: | :---: | :---: |
| {values} |

### Yearly Contributions

| Calendar year | Contributions |
| :---: | ---: |
{rows}

<sub>Public GitHub contributions · Updated {stats['as_of']} · Refreshed daily by GitHub Actions.</sub>
""".strip()

def esc(s): return html.escape(str(s),quote=True)

def calendar_svg(stats: dict) -> str:
    data={dt.date.fromisoformat(key):int(value) for key,value in stats["daily"].items()}
    if not data or sum(data.values()) != stats["last_12_months"]:
        raise ValueError("Daily contribution count does not match rolling total")
    lo, hi=min(data), max(data)
    first=lo-dt.timedelta(days=(lo.weekday()+1)%7)
    weeks=(hi-first).days//7+1
    if weeks not in (52,53,54):
        raise ValueError(f"Unexpected calendar width: {weeks} weeks")
    width,height=920,204
    x0,y0=44,61
    step=15.7
    cell=12.2
    colors=["#253747","#1f5968","#237a88","#40a5b0","#7ed0d5"]
    def level(value):
        return 0 if value==0 else 1 if value==1 else 2 if value<=3 else 3 if value<=6 else 4
    a=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc" font-family="Segoe UI, Arial, sans-serif">',
       '<title id="title">Public GitHub contribution activity</title>',
       f'<desc id="desc">{stats["last_12_months"]:,} contributions in the last year. Daily activity retrieved from GitHub, last refreshed {esc(stats["as_of"])}.</desc>',
       '<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#142536"/><stop offset="1" stop-color="#101b28"/></linearGradient><clipPath id="grid"><rect x="44" y="61" width="848" height="110"/></clipPath></defs>',
       '<style>.scan{animation:scan 11s linear infinite}@keyframes scan{0%,100%{opacity:0;transform:translateX(0)}8%{opacity:.3}92%{opacity:.3;transform:translateX(840px)}}@media(prefers-reduced-motion:reduce){.scan{animation:none;opacity:0}}</style>',
       '<rect x="1" y="1" width="918" height="202" rx="13" fill="url(#bg)" stroke="#355267"/>',
       '<text x="20" y="27" fill="#edf3f9" font-size="17" font-weight="600">Contribution activity</text>',
       f'<text x="898" y="27" text-anchor="end" fill="#83c8d2" font-size="14" font-weight="600">{stats["last_12_months"]:,} contributions · last year</text>']
    month_positions={}
    for day,count in sorted(data.items()):
        offset=(day-first).days
        col,row=divmod(offset,7)
        month_positions.setdefault((day.year,day.month),(col,day))
        x,y=x0+col*step,y0+row*step
        a.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell}" height="{cell}" rx="2.3" fill="{colors[level(count)]}"><title>{esc(day.isoformat())}: {count} contributions</title></rect>')
    last_label=-3
    for _,(col,day) in month_positions.items():
        if col-last_label<3: continue
        a.append(f'<text x="{x0+col*step:.2f}" y="53" fill="#aebdca" font-size="11">{day.strftime("%b")}</text>')
        last_label=col
    for row,name in [(1,"Mon"),(3,"Wed"),(5,"Fri")]:
        a.append(f'<text x="8" y="{y0+row*step+10:.2f}" font-size="10.5" fill="#aebdca">{name}</text>')
    a.append('<g clip-path="url(#grid)"><rect class="scan" opacity="0" x="44" y="61" width="3" height="110" fill="#b8e6ef"/></g>')
    a.append('<text x="20" y="188" font-size="11" fill="#9eafbd">Less</text>')
    for i,c in enumerate(colors): a.append(f'<rect x="{48+i*15}" y="178" width="12" height="12" rx="2" fill="{c}"/>')
    a.append('<text x="126" y="188" font-size="11" fill="#9eafbd">More</text>')
    a.append(f'<text x="898" y="188" text-anchor="end" font-size="11" fill="#9eafbd">Updated {esc(stats["as_of"])}</text>')
    a.append('</svg>')
    svg="\n".join(a)+"\n"
    ET.fromstring(svg)
    return svg

def write():
    stats=json.loads((ASSETS/"stats.json").read_text(encoding="utf-8"))
    assert stats["total_contributions"]==sum(stats["yearly"].values())
    assert stats["last_12_months"]==sum(stats["daily"].values())
    readme_path=ROOT/"README.md"
    result=update_marked_block(readme_path.read_text(encoding="utf-8"),statistics_block(stats))
    chart=calendar_svg(stats)
    # Construct and validate both outputs before touching either file.
    readme_path.write_text(result,encoding="utf-8")
    (ASSETS/"contribution-calendar.svg").write_text(chart,encoding="utf-8")
    print(f"Rendered native README stats and {len(stats['daily'])} contribution days.")

if __name__=="__main__":
    write()
