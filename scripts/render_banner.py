#!/usr/bin/env python3
"""Embed the current portrait in the editable robotics banner template."""
from base64 import b64encode
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
MARKER = "__AVATAR_BASE64__"

def render_banner() -> str:
    template = (ASSETS / "robotics-header.svg.in").read_text(encoding="utf-8")
    if template.count(MARKER) != 1:
        raise ValueError("Expected exactly one portrait token")
    photo = (ASSETS / "avatar.jpeg").read_bytes()
    if not photo.startswith(b"\xff\xd8"):
        raise ValueError("Expected a JPEG portrait at assets/avatar.jpeg")
    result = template.replace(MARKER, b64encode(photo).decode("ascii"))
    ET.fromstring(result)
    return result

if __name__ == "__main__":
    (ASSETS / "robotics-header.svg").write_text(render_banner(), encoding="utf-8")
    print("Rendered robotics banner with embedded circular profile photo.")
