#!/usr/bin/env python3
"""Generate a self-contained, animated SVG from the checked-in design data."""
from __future__ import annotations
import base64
import datetime as dt
import html
import json
import math
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
stats = json.loads((ASSETS/"stats.json").read_text())
skills = json.loads((ASSETS/"skills.json").read_text())
W, H = 1536, 1054
parts=[]
NAVY="#0b1521"; PANEL="#111f2e"; LINE="#405970"; TEXT="#edf3f9"; MUTED="#a6b7c9"; CYAN="#75c7d7"; BLUE="#9daee8"
def e(s): return html.escape(str(s), quote=True)
def emit(s): parts.append(s)
def rect(x,y,w,h,fill=PANEL,stroke="none",rx=10,sw=1,extra=""):
    emit(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
def line(x1,y1,x2,y2,color=LINE,sw=1,extra=""):
    emit(f'<path d="M{x1} {y1}H{x2}" stroke="{color}" stroke-width="{sw}" {extra}/>' if y1==y2 else f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{color}" stroke-width="{sw}" {extra}/>')
def txt(x,y,s,size=15,fill=TEXT,weight=400,anchor="start",extra=""):
    emit(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{fill}" {extra}>{e(s)}</text>')
def path_image(name):
    f=ASSETS/name
    mime="image/png" if f.suffix==".png" else "image/jpeg"
    return f"data:{mime};base64,"+base64.b64encode(f.read_bytes()).decode()
def img(name,x,y,w,h, clip=None, aspect="xMidYMid slice",extra=""):
    emit(f'<image x="{x}" y="{y}" width="{w}" height="{h}" href="{path_image(name)}" preserveAspectRatio="{aspect}"'+(f' clip-path="url(#{clip})"' if clip else "")+f' {extra}/>')
def panel(x,y,w,h,title,symbol):
    rect(x,y,w,h,"url(#card)",LINE,13,1.3)
    txt(x+17,y+29,symbol,20,BLUE,700)
    txt(x+43,y+28,title,21,TEXT,700)
    line(x+14,y+40,x+w-14,y+40,"#30485b")
def split(s, n):
    words=s.split(); result=[]; row=""
    for word in words:
        if len(row)+len(word)+1>n and row:
            result.append(row); row=word
        else: row=(row+" "+word).strip()
    if row: result.append(row)
    return result
def pill(x,y,w,label,color=CYAN):
    rect(x,y,w,24,"#142b38",color,11,.9)
    txt(x+w/2,y+16,label,11.5,color,700,"middle")
def visible_color(h):
    try:
        c=[int(h[i:i+2],16) for i in (1,3,5)]
        if sum(c)<190: return "#c3d5e8"
    except ValueError: pass
    return h

emit(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-labelledby="title desc" font-family="Inter, Segoe UI, Arial, sans-serif">')
emit('<title id="title">Abu Rahat Barbhuiya — software developer profile</title>')
emit('<desc id="desc">'+e(f'Backend and full-stack developer. {stats["total_contributions"]} total contributions, {stats["last_12_months"]} in the last year, {stats["public_repositories"]} public repositories. Seven technology groups and four featured projects.')+'</desc>')
emit('''<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0a131e"/><stop offset=".6" stop-color="#102133"/><stop offset="1" stop-color="#0b1521"/></linearGradient>
<linearGradient id="card" x1="0" y1="0" x2=".2" y2="1"><stop stop-color="#182a3b"/><stop offset="1" stop-color="#101d2a"/></linearGradient>
<linearGradient id="tile" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#203446"/><stop offset="1" stop-color="#132332"/></linearGradient>
<linearGradient id="accent" x1="0" x2="1"><stop stop-color="#5bbfd0"/><stop offset="1" stop-color="#9ba8e6"/></linearGradient>
<linearGradient id="fade"><stop stop-color="#0d1927" stop-opacity="1"/><stop offset=".35" stop-color="#0d1927" stop-opacity=".35"/><stop offset="1" stop-color="#0d1927" stop-opacity="0"/></linearGradient>
<clipPath id="portrait"><circle cx="106" cy="93" r="75"/></clipPath>
<clipPath id="workstation"><rect x="925" y="0" width="611" height="184"/></clipPath>
<clipPath id="logo"><rect x="36" y="536" width="344" height="69" rx="8"/></clipPath>
<style>
  .pulse { animation: pulse 5.5s ease-in-out infinite; }
  .cursor { animation: cursor 1.35s step-end infinite; }
  .trace { stroke-dasharray: 95 1300; animation: travel 13s linear infinite; }
  .scan { animation: scan 13s linear infinite; }
  .glow { animation: glow 4s ease-in-out infinite; }
  @keyframes pulse { 0%,100% {opacity:.14} 40% {opacity:.65} 65% {opacity:.22} }
  @keyframes cursor { 0%,50% {opacity:1} 51%,100% {opacity:0} }
  @keyframes travel { from {stroke-dashoffset: 1300} to {stroke-dashoffset: 0} }
  @keyframes scan { 0%,100% {opacity:0;transform:translateX(0px)} 10% {opacity:.36} 90% {opacity:.36;transform:translateX(326px)} }
  @keyframes glow { 0%,100% {opacity:.5} 50% {opacity:1} }
  @media (prefers-reduced-motion: reduce) { .pulse,.cursor,.trace,.scan,.glow { animation:none !important; } .scan { opacity:0 } }
</style></defs>''')
rect(0,0,W,H,"url(#bg)","none",0)
# Header: real avatar and the approved workstation artwork
img("workstation.jpeg",925,0,611,184,"workstation")
rect(915,0,265,184,"url(#fade)","none",0)
emit('<circle cx="106" cy="93" r="80" fill="#0c1725" stroke="#6caacb" stroke-width="2.5"/>')
emit('<circle cx="106" cy="93" r="83" fill="none" stroke="#8baed7" stroke-width="2" class="glow"/>')
img("avatar.jpeg",31,18,150,150,"portrait")
txt(209,33,"Hi, I’m",22,MUTED,500)
txt(209,77,"Abu Rahat Barbhuiya",43,TEXT,750)
txt(209,107,"Software Developer | Backend & Full-Stack",25,CYAN,650)
txt(209,130,"Building scalable backend systems, full-stack applications and a C++20 search engine.",14.7,TEXT)
txt(209,152,"Hailakandi, Assam, India  •  aburahat72@gmail.com  •  github.com/aburahat72",14.5,MUTED)
txt(209,173,"linkedin.com/in/abu-rahat-barbhuiya-6a20a83b9   •   Portfolio: Coming soon",14.5,MUTED)
rect(737,90,8,21,CYAN,"none",1,extra='class="cursor"')
line(18,188,1518,188,"#45667d",1.5)
line(18,188,1518,188,"#81d2e3",2,extra='class="trace" opacity=".7"')
# Left column: metrics, education, focus, activity
lx, lw = 17, 382
panel(lx,202,lw,293,"GitHub Stats","◈")
metrics=[("total_contributions",["Total","contributions"]),("last_12_months",["Last 12","months"]),("public_repositories",["Public","repositories"]),("repository_stars",["Repository","stars"]),("followers",["Followers"])]
for i,(key,labels) in enumerate(metrics):
    x=lx+7+(lw-14)*(i+.5)/5
    txt(x,277,f'{stats[key]:,}',24,CYAN if i<2 else TEXT,700,"middle")
    for k,label in enumerate(labels): txt(x,294+k*15,label,11.5,MUTED,500,"middle")
    if i<4: line(lx+7+(lw-14)*(i+1)/5,252,lx+7+(lw-14)*(i+1)/5,313,"#32495b")
line(lx+15,320,lx+lw-15,320)
yearly=list(stats["yearly"].items())
yearly=yearly[-6:] # keeps layout stable as account ages; all years remain in stats.json
max_count=max([c for _,c in yearly] or [1]) or 1
for i,(year,count) in enumerate(yearly):
    y=345+i*22
    txt(lx+19,y,year,15,TEXT,600); txt(lx+95,y,f"{count:,}",15,TEXT,600,"end")
    rect(lx+110,y-12,lw-130,12,"#243c50","none",5)
    if count: rect(lx+110,y-12,(lw-130)*count/max_count,12,"url(#accent)","none",5)
txt(lx+19,478,f"Updated {stats['as_of']} · Public GitHub activity",11.5,MUTED)
panel(lx,508,lw,177,"Education","◇")
rect(36,552,344,68,"#f7f9fc","none",8)
img("muj-logo.png",42,556,332,60,aspect="xMidYMid meet")
txt(36,642,"Bachelor’s Degree in Computer Applications",15.3,TEXT,700)
txt(36,664,"Manipal University Jaipur   ·   2023–2026",13.2,MUTED,500)
pill(309,649,63,"GPA 8+","#7ed2af")
panel(lx,698,lw,117,"Current Focus","◎")
for i,label in enumerate(["Backend & full-stack development","C++ systems engineering","Open to software engineer roles"]):
    txt(lx+19,751+i*20,"✓",16,"#7ed2af",700); txt(lx+42,751+i*20,label,14.5)
panel(lx,828,lw,209,"Contribution activity","▦")
txt(lx+17,884,"Real public contribution calendar · last 12 months",11.5,MUTED)
daily=stats["daily"]
dates={dt.date.fromisoformat(d):int(v) for d,v in daily.items()}
lo=min(dates); hi=max(dates); start=lo-dt.timedelta(days=(lo.weekday()+1)%7)
weeks=(hi-start).days//7+1
gx=lx+31; gy=914; gridw=332; step=gridw/weeks; cell=min(5.2,step-1.0)
colors=["#243b4c","#1d5969","#277c87","#41a9b5","#83d6d7"]
for day,n in sorted(dates.items()):
    offset=(day-start).days; col=offset//7; row=offset%7
    level=0 if n==0 else 1 if n<=1 else 2 if n<=3 else 3 if n<=6 else 4
    emit(f'<rect x="{gx+col*step:.2f}" y="{gy+row*(cell+2):.2f}" width="{cell:.2f}" height="{cell:.2f}" rx="1" fill="{colors[level]}"><title>{e(day.isoformat())}: {n} contributions</title></rect>')
for m in range(1,13,2):
    # Month labels positioned using the first visible day of the month.
    matches=[d for d in dates if d.month==m]
    if matches:
        col=(min(matches)-start).days//7
        txt(gx+col*step,905,min(matches).strftime("%b"),9.8,MUTED)
for i,label in [(1,"M"),(3,"W"),(5,"F")]: txt(lx+15,gy+i*(cell+2)+5,label,9.5,MUTED)
rect(gx,gy,3,7*(cell+2),"#c2f0ff","none",1,extra='class="scan" opacity="0"')
txt(lx+20,990,"Less",11,MUTED)
for i,c in enumerate(colors): rect(lx+52+i*13,981,10,10,c,"none",2)
txt(lx+125,990,"More",11,MUTED)
txt(lx+20,1017,"Code · Build · Deploy · Learn · Repeat.",12.5,CYAN,600)
# Main tech stack: individually boxed, measured layout.
rx,rw=413,1106
ty=202
panel(rx,ty,rw,541,"Tech Stack","▱")
labelw=176; tx=rx+labelw+15; available=rw-labelw-31
yy=ty+48
def tile_width(label):
    return max(95, 50+len(label)*7.8)
def tile(x,y,w,item,index):
    c=visible_color(item["color"])
    rect(x,y,w,32,"url(#tile)","#506a80",6,.9)
    # A subtle staggered accent highlight keeps the words stable during animation.
    rect(x+1,y+1,w-2,30,"none",CYAN,5,1.1,extra=f'class="pulse" style="animation-delay:{(index%18)*.18:.2f}s" opacity=".14"')
    if item["path"]:
        emit(f'<path d="{e(item["path"])}" fill="{c}" transform="translate({x+7} {y+6}) scale(.83)"/>')
    else:
        rect(x+6,y+6,22,20,"#253e52","none",4)
        txt(x+17,y+20,item["monogram"],9.4,c,750,"middle")
    txt(x+34,y+21,item["label"],13.2,TEXT,500)
index=0
for group in skills:
    rows=[]; current=[]; used=0
    for item in group["items"]:
        w=tile_width(item["label"])
        if current and used+6+w>available:
            rows.append(current); current=[]; used=0
        current.append((item,w)); used+=(6 if len(current)>1 else 0)+w
    if current: rows.append(current)
    height=len(rows)*36-4
    rect(rx+14,yy,labelw-6,height,"#203447","#536e87",8)
    labels=split(group["category"],16)
    for k,label in enumerate(labels):
        txt(rx+28,yy+height/2+5+(k-(len(labels)-1)/2)*18,label,16.5,TEXT,650)
    for j,row in enumerate(rows):
        x=tx
        for item,w in row:
            tile(x,yy+j*36,w,item,index); x+=w+6; index+=1
    yy+=height+7
if yy>ty+541: raise ValueError(f"Tech panel overflow: {yy}")
line(rx+13,ty+540,rx+rw-13,ty+540,"#5b8299",1.2)
# Four projects, original layout and individually readable descriptions.
py=756
panel(rx,py,rw,281,"Featured Projects","◆")
projects=[
    ("WebScout","C++20", ["Search engine from scratch","Crawler, index, BM25F search","C++20 · CMake · Docker"], "›_",CYAN),
    ("ARFusion Commerce","MERN",["E-commerce platform","Orders, Razorpay, inventory","React · Express · MongoDB"],"▣","#7ed2af"),
    ("Smart Healthcare","MERN",["Healthcare management","Role-based workflows, AI","React · Gemini · Jest"],"✚","#84c9d5"),
    ("Cloud File Upload","MERN",["Dashboard · cloud storage","AWS S3 uploads & metadata","MERN · AWS SDK v3"],"↑","#b8adeb"),
]
gap=9; cw=(rw-28-3*gap)/4
for i,(name,tag,description,symbol,color) in enumerate(projects):
    x=rx+14+i*(cw+gap); y=py+53; h=210
    rect(x,y,cw,h,"url(#tile)",LINE,10)
    rect(x+13,y+13,38,37,"#263d4e",color,8)
    txt(x+32,y+38,symbol,22,color,700,"middle")
    txt(x+61,y+30,name,17 if len(name)>15 else 19,TEXT,700)
    pill(x+61,y+39,58,tag,color)
    for j,s in enumerate(description):
        txt(x+14,y+91+j*23,s,14.4,TEXT if j<2 else MUTED,500)
    rect(x+14,y+172,74,25,"#1f3548","#506c82",5)
    txt(x+51,y+189,"Code ↗",12.2,CYAN,600,"middle")
    rect(x+96,y+172,100,25,"#1f3548","#506c82",5)
    txt(x+146,y+189,"Project ↗",12.2,CYAN,600,"middle")
emit('</svg>')
out="\n".join(parts)+"\n"
ET.fromstring(out)
(ASSETS/"profile-dashboard.svg").write_text(out, encoding="utf-8")
print(f"Rendered {W} × {H}, {index} technology tiles, {len(daily)} activity days")
