#!/usr/bin/env python3
"""Check refresh correctness, editable Markdown and genuine calendar data."""
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from render_stats import START, END, update_marked_block, statistics_block, calendar_svg
from render_banner import render_banner
root=Path(__file__).resolve().parents[1]
stats=json.loads((root/"assets/stats.json").read_text())
readme=(root/"README.md").read_text()
assert stats["total_contributions"]==sum(stats["yearly"].values())
assert stats["last_12_months"]==sum(stats["daily"].values())
assert stats["last_12_months"]<=stats["total_contributions"]
badge_count=len(re.findall(r"https://img\.shields\.io/static/v1\?",readme))
assert readme.count(START)==readme.count(END)==1
assert update_marked_block(readme,statistics_block(stats))==readme
assert update_marked_block("before\n"+START+"\nold\n"+END+"\nafter\n","new")=="before\n"+START+"\nnew\n"+END+"\nafter\n"
for malformed in ["no markers",END+"\n"+START,START+START+END]:
    try: update_marked_block(malformed,"new")
    except ValueError: pass
    else: raise AssertionError("Malformed markers should fail closed")
svg=(root/"assets/contribution-calendar.svg").read_text()
assert svg==calendar_svg(stats)
doc=ET.fromstring(svg)
ns={"s":"http://www.w3.org/2000/svg"}
assert len(doc.findall(".//s:rect/s:title",ns))==len(stats["daily"])
assert not doc.findall(".//s:script",ns)
for file in ("avatar.jpeg","muj-logo.png","contribution-calendar.svg","robotics-header.svg"):
    assert (root/"assets"/file).is_file(), file
banner=(root/"assets/robotics-header.svg").read_text()
assert banner==render_banner()
banner_doc=ET.fromstring(banner)
portrait=banner_doc.find(".//s:image",ns)
assert portrait is not None and portrait.get("{http://www.w3.org/1999/xlink}href","").startswith("data:image/jpeg;base64,")
assert not banner_doc.findall(".//s:script",ns)
assert "@keyframes" in banner and "prefers-reduced-motion" in banner
assert "./assets/robotics-header.svg" in readme
print(f"PASS: Editable Markdown ({badge_count} technology badges), live stats, 12-month calendar, preservation of user edits.")
