#!/usr/bin/env python3
"""Validate the committed, self-contained dashboard and data invariants."""
import json
from pathlib import Path
import xml.etree.ElementTree as ET
root=Path(__file__).resolve().parents[1]
assets=root/"assets"
data=json.loads((assets/"stats.json").read_text())
groups=json.loads((assets/"skills.json").read_text())
assert data["total_contributions"]==sum(data["yearly"].values())
assert data["last_12_months"]==sum(data["daily"].values())
assert data["last_12_months"]<=data["total_contributions"]
assert all(isinstance(v,int) and v>=0 for v in data["daily"].values())
assert len(groups)==7 and sum(len(x["items"]) for x in groups)==69
svg=(assets/"profile-dashboard.svg").read_text()
doc=ET.fromstring(svg)
ns={"s":"http://www.w3.org/2000/svg"}
assert doc.attrib["viewBox"]=="0 0 1536 1054"
texts=[t.text or "" for t in doc.findall(".//s:text",ns)]
for g in groups:
    for i in g["items"]: assert i["label"] in texts, i["label"]
for v in ("total_contributions","last_12_months","public_repositories","repository_stars","followers"):
    assert f'{data[v]:,}' in texts, v
assert all(i.attrib["href"].startswith("data:image/") for i in doc.findall(".//s:image",ns))
assert not doc.findall(".//s:script",ns) and "prefers-reduced-motion" in svg
print("All dashboard invariants passed.")
