#!/usr/bin/env python3
"""Generate Amrit's animated README atlas. Python 3.12+, standard library only.

Edit profile/constellation.json for identity, links, clusters and project cards.
The prose below supplies contribution attribution and measurement context.
Run with --check in CI, or --preview PATH for a standalone browser preview.
No network, credentials, JavaScript, or third-party fonts are needed.
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import random
import sys
import textwrap
import xml.etree.ElementTree as ET

from constellation_sky import banner, nebula
from constellation_visuals import render as visual_panel

ROOT = Path(__file__).resolve().parents[2]
ASSETS = "assets/constellation"
FONT = "'Helvetica Neue', Arial, sans-serif"
MONO = "ui-monospace, 'SFMono-Regular', Consolas, monospace"
SERIF = "Georgia, 'Times New Roman', serif"
THEMES = {
    "dark": {
        "bg": "#060d1b", "panel": "#0a1425", "ink": "#e4edfa",
        "muted": "#a4bad6", "faint": "#859cbd", "line": "#9cbce7",
        "accent": "#a5caff", "blue": "#b8d6ff", "border": "#22334d",
        "wash": "#315b98", "star": "#e4edfa",
    },
    "light": {
        "bg": "#0a1428", "panel": "#0d1a30", "ink": "#edf3ff",
        "muted": "#b1c4dd", "faint": "#91a9ca", "line": "#acc7ec",
        "accent": "#b7d4ff", "blue": "#c2ddff", "border": "#344862",
        "wash": "#375f9c", "star": "#edf3ff",
    },
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def text(x, y, content, size=18, color="ink", *, theme, anchor="start",
         family=FONT, weight=400, spacing=None):
    tracking = f' letter-spacing="{spacing}"' if spacing is not None else ""
    return (f'<text x="{x}" y="{y}" fill="{theme.get(color, color)}" '
            f'font-family="{esc(family)}" font-size="{size}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{tracking}>{esc(content)}</text>')


def shell(width, height, title, description, body, theme, *, static=False):
    # All animation is CSS so the same asset works when embedded as an image.
    # Keep the base state complete: reduced motion and static viewers retain it.
    motion = "" if static else """
      .twinkle { animation: twinkle 5s ease-in-out infinite; }
      .halo { animation: breathe 6s ease-in-out infinite; }
      .diagram-flow {stroke-dasharray:5 7;animation:flow 3s linear infinite}
      .scan {animation:scan 4s ease-in-out infinite}
      .booking {animation:replan 7s ease-in-out infinite}
      .orbit {transform-origin:0px 0px;animation:orbit 45s linear infinite}
      .cursor {animation:cursor 1.5s steps(1) infinite}
      .cat-eyes {animation:cat-blink 6s linear infinite}
      .tail {animation:tail 5s ease-in-out infinite}
      @keyframes twinkle { 0%,100% {opacity:.35} 50% {opacity:.95} }
      @keyframes breathe { 0%,100% {opacity:.45} 50% {opacity:1} }
      @keyframes flow {to {stroke-dashoffset:-48}}
      @keyframes scan {50% {transform:translateY(55px);opacity:.55}}
      @keyframes replan {0%,18%,100% {transform:translate(0,0)} 40%,72% {transform:translate(99px,30px)}}
      @keyframes orbit {to {transform:rotate(360deg)}}
      @keyframes cursor {50% {opacity:0}}
      @keyframes cat-blink {0%,91%,97%,100% {opacity:1} 94% {opacity:0}}
      @keyframes tail {0%,100% {transform:rotate(-6deg)} 50% {transform:rotate(8deg)}}
      @media (prefers-reduced-motion: reduce) {
        .twinkle,.halo,.diagram-flow,.scan,.booking,.orbit,.cursor,.cat-eyes,.tail {animation:none!important}
      }
    """
    rng=random.Random(sum(map(ord,title)))
    sky=[]
    for i in range(max(22,int(width*height/3600))):
        x,y=rng.uniform(12,width-12),rng.uniform(12,height-12)
        sky.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.choice([.45,.65,.85])}" fill="{theme["star"]}" opacity="{rng.uniform(.12,.45):.2f}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
  <title id="title">{esc(title)}</title>
  <desc id="desc">{esc(description)}</desc>
  <defs>
    <radialGradient id="sky"><stop stop-color="{theme['wash']}" stop-opacity=".25"/><stop offset="1" stop-color="{theme['bg']}" stop-opacity="0"/></radialGradient>
    <radialGradient id="aura"><stop stop-color="{theme['accent']}" stop-opacity=".65"/><stop offset=".2" stop-color="{theme['accent']}" stop-opacity=".2"/><stop offset="1" stop-color="{theme['accent']}" stop-opacity="0"/></radialGradient>
    <linearGradient id="silver-type" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ffffff"/><stop offset="1" stop-color="#a5c3ed"/></linearGradient>
    <clipPath id="frame"><rect width="{width}" height="{height}" rx="14"/></clipPath>
  </defs>
  <style>text {{ font-variant-ligatures:none; }} {motion}</style>
  <g clip-path="url(#frame)">
    <rect width="{width}" height="{height}" fill="{theme['bg']}"/>
    <image width="{width}" height="{height}" href="{nebula()}" preserveAspectRatio="xMidYMid slice" opacity=".42"/>
    <rect width="{width}" height="{height}" fill="{theme['bg']}" opacity=".28"/>
    {''.join(sky)}
    {''.join(body)}
  </g>
  <rect x=".5" y=".5" width="{width-1}" height="{height-1}" rx="14" fill="none" stroke="{theme['border']}" stroke-opacity=".65"/>
</svg>
'''


def star(x, y, theme, major=False, delay=0):
    radius = 2.6 if major else 1.5
    parts = [f'<circle class="halo" cx="{x}" cy="{y}" r="{radius*6}" fill="url(#aura)" style="animation-delay:-{delay}s"/>',
             f'<circle class="twinkle" cx="{x}" cy="{y}" r="{radius}" fill="{theme["star"]}" style="animation-delay:-{delay}s"/>']
    if major:
        parts.append(f'<path d="M{x-9} {y}h18 M{x} {y-9}v18" stroke="{theme["blue"]}" stroke-width=".65" opacity=".8"/>')
    return "".join(parts)


def connection(points, theme, delay=0):
    d = "M" + " L".join(f"{x},{y}" for x,y in points)
    return f'<path d="{d}" fill="none" stroke="{theme["line"]}" stroke-width=".85" stroke-opacity=".6"/>'


DRAW = {"text":text,"shell":shell,"star":star,"connection":connection}


def project_card(project,index,theme,mobile=False):
    return visual_panel("project",{"project":project,"index":index},theme,mobile,DRAW)


def personal_card(data,theme,mobile=False):
    return visual_panel("personal",data,theme,mobile,DRAW)


SECTIONS = [
    ("selected-builds", "selected builds", "a few things i’ve built. follow a star to the source."),
    ("open-source", "open source", "small fixes count. so does making someone else’s tool easier to use."),
    ("right-now", "right now", "what i’m working on, and what’s still taking shape."),
    ("off-the-clock", "field notes", "the person between the projects."),
]


def section_card(index, title, subtitle, theme, mobile=False):
    w,h=(720,137) if mobile else (1200,104)
    p=[text(30,53 if mobile else 49,f'{index:02d} / {title}',34 if mobile else 31,
            "url(#silver-type)",theme=theme,family=SERIF),
       text(32,99 if mobile else 81,subtitle,19 if mobile else 17,"muted",theme=theme)]
    if not mobile:
        points=[(970,44),(1025,24),(1090,43),(1160,29)]
        p.append(connection(points,theme))
        for i,(x,y) in enumerate(points):
            p.append(star(x,y,theme,i==1,delay=i))
    return shell(w,h,title,subtitle,p,theme)


def contribution_card(item, theme, mobile=False):
    w,h=(720,358) if mobile else (1200,218)
    p=[text(32,42 if mobile else 35,f'FLISK / MERGED PR #{item["number"]}',16 if mobile else 13,
            "accent",theme=theme,family=MONO,spacing=1),
       text(30,110 if mobile else 91,item["title"],37 if mobile else 36,
            "url(#silver-type)",theme=theme,family=SERIF)]
    y=165 if mobile else 130
    for line in item["lines"]:
        for wrapped in textwrap.wrap(line,54 if mobile else 90):
            p.append(text(32,y,wrapped,23 if mobile else 18,"muted",theme=theme))
            y+=31 if mobile else 26
    p.append(text(32,322 if mobile else 193,item["stack"],18 if mobile else 14,"faint",theme=theme))
    if not mobile:
        points=[(925,115),(995,65),(1095,100),(1050,160),(925,115)]
        p.append(connection(points,theme))
        for i,(x,y) in enumerate(dict.fromkeys(points)):
            p.append(star(x,y,theme,i==1,delay=i))
        p.append(text(1155,193,"MERGED ↗",12,"accent",theme=theme,anchor="end",family=MONO,spacing=1))
    return shell(w,h,item["title"],item["alt"],p,theme)


def lab_card(theme, mobile=False):
    w,h=(720,420) if mobile else (1200,244)
    p=[text(32,42 if mobile else 36,"IN THE LAB / PRIVATE BUILD",15 if mobile else 13,
            "accent",theme=theme,family=MONO,spacing=1.5),
       text(30,111 if mobile else 94,"JattChat",51 if mobile else 48,
            "url(#silver-type)",theme=theme,family=SERIF),
       text(32,161 if mobile else 132,"your thoughts, your phone.",26 if mobile else 23,"accent",theme=theme),
       text(32,220 if mobile else 175,"native, on-device AI conversations.",23 if mobile else 18,"muted",theme=theme),
       text(32,255 if mobile else 203,"SwiftUI · SwiftData · Foundation Models",22 if mobile else 16,"muted",theme=theme),
       text(32,374 if mobile else 229,"private build · coming soon",21 if mobile else 14,"faint",theme=theme)]
    x,y=(584,56) if mobile else (1020,43)
    p += [f'<rect x="{x}" y="{y}" width="80" height="147" rx="15" fill="{theme["bg"]}" stroke="{theme["line"]}" stroke-opacity=".55"/>',
          f'<path d="M{x+27} {y+12}h26 M{x+25} {y+135}h30" stroke="{theme["line"]}" stroke-linecap="round" stroke-opacity=".6"/>']
    points=[(x+18,y+90),(x+36,y+52),(x+60,y+76),(x+42,y+111)]
    p.append(connection(points,theme))
    for i,(sx,sy) in enumerate(points):
        p.append(star(sx,sy,theme,i==1,delay=i))
    return shell(w,h,"JattChat — private build","JattChat: native on-device AI chat using Apple's Foundation Models, SwiftUI and SwiftData. Private build, coming soon on compatible iPhones with the system model available.",p,theme)


def footer_card(data, theme, mobile=False):
    w,h=(720,338) if mobile else (1200,224)
    p=[text(32,42 if mobile else 36,"THE NEXT IDEA",15 if mobile else 13,"accent",theme=theme,family=MONO,spacing=2),
       text(30,114 if mobile else 100,"have something in mind?",43 if mobile else 45,
            "url(#silver-type)",theme=theme,family=SERIF),
       text(32,165 if mobile else 149,"let’s connect the dots.",27 if mobile else 24,"muted",theme=theme),
       text(32,294 if mobile else 198,data["links"]["email"].removeprefix("mailto:")+" ↗",22 if mobile else 17,"accent",theme=theme)]
    points=([(490,216),(570,192),(660,239),(580,262)] if mobile else
            [(925,112),(1000,57),(1110,108),(1070,174),(925,112)])
    p.append(connection(points,theme))
    for i,(x,y) in enumerate(dict.fromkeys(points)):
        p.append(star(x,y,theme,i==1,delay=i))
    return shell(w,h,"Have something in mind? Let's connect the dots.","Email Amrit Kang at "+data["links"]["email"].removeprefix("mailto:")+".",p,theme)


def heading(section):
    anchor,title,subtitle=section
    return f'<a id="{anchor}"></a>\n\n<h2>\n'+picture("section-"+anchor,title+" — "+subtitle,mobile=True,block=False)+'\n</h2>'


def picture(stem, alt, *, link=None, mobile=False, reduced=False, block=True):
    sources=[]
    if reduced:
        for mode in ["dark","light"]:
            color=f" and (prefers-color-scheme: {mode})" if mode=="dark" else ""
            sources.append(f'  <source media="(max-width: 600px){color} and (prefers-reduced-motion: reduce)" srcset="{ASSETS}/{stem}-mobile-{mode}-still.svg" />')
        sources.append(f'  <source media="(prefers-color-scheme: dark) and (prefers-reduced-motion: reduce)" srcset="{ASSETS}/{stem}-dark-still.svg" />')
        sources.append(f'  <source media="(prefers-reduced-motion: reduce)" srcset="{ASSETS}/{stem}-light-still.svg" />')
    if mobile:
        sources.append(f'  <source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="{ASSETS}/{stem}-mobile-dark.svg" />')
        sources.append(f'  <source media="(max-width: 600px)" srcset="{ASSETS}/{stem}-mobile-light.svg" />')
    sources.append(f'  <source media="(prefers-color-scheme: dark)" srcset="{ASSETS}/{stem}-dark.svg" />')
    result='<picture>\n'+'\n'.join(sources)+f'\n  <img src="{ASSETS}/{stem}-light.svg" width="100%" alt="{esc(alt)}" />\n</picture>'
    if link:
        result=f'<a href="{esc(link)}">\n{result}\n</a>'
    return f'<p>\n{result}\n</p>' if block else result


def readme(data):
    links=data["links"]
    chunks=["<!-- Generated by .github/scripts/constellation.py. Edit profile/constellation.json or the generator. -->",
        picture("atlas","Amrit Kang’s silver-blue constellation. A light reveals each interest once, then the stars gently twinkle. Bengaluru; BITS Pilani; native apps, backends and AI.",mobile=True,reduced=True),
        f'<p align="center"><a href="{links["portfolio"]}">portfolio ↗</a> &nbsp; / &nbsp; <a href="{links["linkedin"]}">linkedin ↗</a> &nbsp; / &nbsp; <a href="{links["email"]}">say hello ↗</a></p>',
        picture("toolbox","Animated toolbox: Python, Go, Swift, React, AWS and LLM APIs. Connections show interests, not scores.",mobile=True),
        '<p align="center"><a href="#selected-builds">builds</a> · <a href="#open-source">upstream</a> · <a href="#right-now">now</a> · <a href="#off-the-clock">off the clock</a></p>',
        heading(SECTIONS[0])]
    for project in data["projects"]:
        chunks.append(picture(project["id"],project["alt"]+" Illustrated workflow.",link=project["url"],mobile=True))
    chunks += [picture("sidequests","Side quests: exHacker’s agent graph, iffy.ai’s branching simulations, TintAudit’s Swift/WASM contrast tool, and Gotermi as a blinking terminal cat.",mobile=True),
        '<p align="center"><a href="https://github.com/amritkang165/exHacker">exHacker ↗</a> · <a href="https://github.com/amritkang165/iffy-ai">iffy.ai ↗</a> · <a href="https://github.com/amritkang165/TintAudit">TintAudit ↗</a> · <a href="https://github.com/amritkang165/Gotermi">Gotermi ↗</a></p>',
        heading(SECTIONS[1]),
        picture("upstream","Merged upstream contributions to Swift Collections, Neo.mjs, Flisk, PMD and Wirelight. Flisk organization member, Green Belt and founding contributor #6.",mobile=True),
        '<p align="center"><a href="https://github.com/apple/swift-collections/pull/888">Swift Collections ↗</a> · <a href="https://github.com/neomjs/neo/pull/21118">Neo.mjs ↗</a> · <a href="https://github.com/flisk-sh/flisk/pull/3828">Flisk ↗</a> · <a href="https://github.com/pmd/pmd/pull/7311">PMD ↗</a> · <a href="https://github.com/boatngin/wirelight/pull/34">Wirelight ↗</a></p>',
        heading(SECTIONS[2]),
        picture("passport","BITS Pilani B.Sc. Computer Science, 2025–2029, CGPA 9.27. Grabware SDE and Forward Deployed Engineer Intern since May 2026: deployment, infrastructure and integrations.",mobile=True),
        picture("jattchat","JattChat: private on-device AI chat using Apple’s Foundation Models, SwiftUI and SwiftData. Coming soon on compatible iPhones with the system model available.",mobile=True),
        heading(SECTIONS[3]),
        picture("field-notes","Off the clock: Designing Data-Intensive Applications, Apple platforms, systems and agents; Hack Club Bengaluru and Ignite Room. Fun fact: I’m Jatt.",mobile=True),
        picture("footer","Have something in mind? Let’s connect the dots. Email Amrit Kang.",link=links["email"],mobile=True),
        f'<p align="center"><a href="{links["posts"]}">posts ↗</a> · <a href="{links["aws"]}">AWS Builder ↗</a> · <a href="profile/BUILD_NOTES.md">build notes, credits & measurements ↗</a></p>']
    return "\n\n".join(chunks)+"\n"


def outputs(data):
    result={}
    for mode,theme in THEMES.items():
        for mobile in [False,True]:
            stem="atlas-mobile" if mobile else "atlas"
            for static in [False,True]:
                suffix="-still" if static else ""
                result[f"{ASSETS}/{stem}-{mode}{suffix}.svg"]=banner(data,mobile=mobile,static=static,light=mode=="light")
        for i,project in enumerate(data["projects"],1):
            result[f'{ASSETS}/{project["id"]}-{mode}.svg']=project_card(project,i,theme)
            result[f'{ASSETS}/{project["id"]}-mobile-{mode}.svg']=project_card(project,i,theme,mobile=True)
        result[f"{ASSETS}/field-notes-{mode}.svg"]=personal_card(data,theme)
        result[f"{ASSETS}/field-notes-mobile-{mode}.svg"]=personal_card(data,theme,mobile=True)
        for kind in ["toolbox","sidequests","upstream","passport"]:
            result[f"{ASSETS}/{kind}-{mode}.svg"]=visual_panel(kind,data,theme,False,DRAW)
            result[f"{ASSETS}/{kind}-mobile-{mode}.svg"]=visual_panel(kind,data,theme,True,DRAW)
        for i,(anchor,title,subtitle) in enumerate(SECTIONS,1):
            result[f"{ASSETS}/section-{anchor}-{mode}.svg"]=section_card(i,title,subtitle,theme)
            result[f"{ASSETS}/section-{anchor}-mobile-{mode}.svg"]=section_card(i,title,subtitle,theme,mobile=True)
        for item in data["contributions"]:
            result[f'{ASSETS}/{item["id"]}-{mode}.svg']=contribution_card(item,theme)
            result[f'{ASSETS}/{item["id"]}-mobile-{mode}.svg']=contribution_card(item,theme,mobile=True)
        for stem,renderer in [("jattchat",lambda mobile:lab_card(theme,mobile)),
                              ("footer",lambda mobile:footer_card(data,theme,mobile))]:
            result[f"{ASSETS}/{stem}-{mode}.svg"]=renderer(False)
            result[f"{ASSETS}/{stem}-mobile-{mode}.svg"]=renderer(True)
    result["README.md"]=readme(data)
    return {name:"\n".join(line.rstrip() for line in content.splitlines())+"\n"
            for name,content in result.items()}


def validate(files):
    for name,content in files.items():
        if not name.endswith(".svg"):
            continue
        root=ET.fromstring(content)
        ns={"svg":"http://www.w3.org/2000/svg"}
        assert root.find("svg:title",ns) is not None, name
        assert root.find("svg:desc",ns) is not None, name
        ids=[item.attrib["id"] for item in root.iter() if "id" in item.attrib]
        assert len(ids)==len(set(ids)), f"Duplicate IDs: {name}"
        assert not root.findall(".//svg:script",ns), name
        for item in root.iter():
            if "href" in item.attrib:
                assert item.attrib["href"].startswith(("#", "data:image/png;base64,")), name


def preview(files, path):
    # Inline SVGs need unique IDs. Each img loads an independent data document.
    import base64
    def uri(name):
        return "data:image/svg+xml;base64,"+base64.b64encode(files[name].encode()).decode()
    contents=[]
    for mode in THEMES:
        desktop=uri(f"{ASSETS}/atlas-{mode}.svg")
        mobile=uri(f"{ASSETS}/atlas-mobile-{mode}.svg")
        contents.append(f'<section class="{mode}"><h1>{mode} sky</h1><picture><source media="(max-width:600px)" srcset="{mobile}"><img src="{desktop}" alt="{mode} constellation"></picture>')
        for name in ["toolbox", "section-selected-builds", "clippit", "meraward", "scheduler", "pocki", "regit",
                     "sidequests", "section-open-source", "upstream", "section-right-now",
                     "passport", "jattchat", "section-off-the-clock", "field-notes", "footer"]:
            desktop=uri(f"{ASSETS}/{name}-{mode}.svg")
            mobile=uri(f"{ASSETS}/{name}-mobile-{mode}.svg")
            contents.append(f'<picture><source media="(max-width:600px)" srcset="{mobile}"><img src="{desktop}" alt="{esc(name)}"></picture>')
        contents.append('</section>')
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Amrit — constellation preview</title><style>*{box-sizing:border-box}body{margin:0;background:#151b24;font:16px system-ui}section{max-width:1280px;padding:30px;margin:auto}section.dark{background:#0d1117;color:#edf3ff}section.light{background:#fff;color:#172c42}h1{font-size:14px;font-weight:400;letter-spacing:2px}img{width:100%;display:block;margin:0 0 20px}@media(max-width:600px){section{padding:12px}}</style>'+''.join(contents)+'</html>',encoding="utf-8")
    desktop=uri(f"{ASSETS}/atlas-dark.svg")
    mobile=uri(f"{ASSETS}/atlas-mobile-dark.svg")
    desktop_still=uri(f"{ASSETS}/atlas-dark-still.svg")
    mobile_still=uri(f"{ASSETS}/atlas-mobile-dark-still.svg")
    (path.parent/"banner-preview.html").write_text('''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Amrit — silver-blue constellation</title>
<style>body{margin:0;background:#030814;color:#a4bad6;font:14px system-ui;min-height:100vh;display:grid;place-content:center}main{max-width:1280px;margin:20px}img{width:100%;display:block}footer{display:flex;gap:20px;align-items:center;padding:20px 0}button{color:#dcecff;background:#0d203a;border:1px solid #2c4262;border-radius:20px;padding:8px 16px;cursor:pointer}@media(max-width:600px){main{margin:10px}}</style><main><picture>
'''+f'<source media="(max-width:600px) and (prefers-reduced-motion:reduce)" srcset="{mobile_still}">'+
        f'<source media="(prefers-reduced-motion:reduce)" srcset="{desktop_still}">'+
        f'<source media="(max-width:600px)" srcset="{mobile}"><img src="{desktop}" alt="Amrit’s silver-blue constellation, revealed one star at a time.">'+
        '</picture><footer><button onclick="location.reload()">Replay reveal ↻</button><span>one reveal, then a quietly twinkling sky.</span></footer></main></html>',encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="fail if generated files differ; write nothing")
    parser.add_argument("--preview",type=Path,help="also create a standalone HTML visual preview")
    args=parser.parse_args()
    if args.check and args.preview:
        parser.error("--check and --preview cannot be combined")
    data=json.loads((ROOT/"profile/constellation.json").read_text(encoding="utf-8"))
    files=outputs(data)
    validate(files)
    stale=[]
    for name,content in files.items():
        path=ROOT/name
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8")!=content:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_text(content,encoding="utf-8")
    if stale:
        print("Regenerate with: python3 .github/scripts/constellation.py",file=sys.stderr)
        print("Out of date: "+", ".join(stale),file=sys.stderr)
        return 1
    if args.preview:
        preview(files,args.preview)
        print(f"Preview: {args.preview.resolve()}")
    print(f'{"Checked" if args.check else "Generated"} README and {len(files)-1} SVG assets.')
    return 0


if __name__=="__main__":
    raise SystemExit(main())
