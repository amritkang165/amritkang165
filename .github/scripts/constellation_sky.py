"""A procedural night sky with a single, ordered constellation reveal.

The texture, trees, stars and animation are generated here; no reference photo
or external assets are embedded. Only Python's standard library is used.
"""

import base64
from functools import lru_cache
import html
import math
import random
import struct
import zlib


SILVER = "#e4edfa"
BLUE = "#9fc9ff"
MUTED = "#a4bad6"
FONT = "'Helvetica Neue', Arial, sans-serif"


def label(x, y, value, size=18, color=SILVER, family=FONT, spacing=0, anchor="start"):
    return (f'<text x="{x}" y="{y}" font-family="{html.escape(family, quote=True)}" '
            f'font-size="{size}" font-weight="300" letter-spacing="{spacing}" '
            f'text-anchor="{anchor}" fill="{color}">{html.escape(value)}</text>')


@lru_cache(maxsize=1)
def nebula():
    """Small, smooth multiscale noise texture, encoded as a self-contained PNG."""
    w, h = 480, 300
    rng = random.Random(2805)
    grids = []
    for cells in [5, 11, 23, 47, 95]:
        grids.append((cells, [[rng.random() for _ in range(cells+1)]
                              for _ in range(cells+1)]))

    def noise(x, y):
        total = 0
        for octave, (cells, grid) in enumerate(grids):
            gx, gy = min(x*cells, cells-1e-9), min(y*cells, cells-1e-9)
            ix, iy = int(gx), int(gy)
            fx, fy = gx-ix, gy-iy
            fx, fy = fx*fx*(3-2*fx), fy*fy*(3-2*fy)
            a = grid[iy][ix]*(1-fx)+grid[iy][ix+1]*fx
            b = grid[iy+1][ix]*(1-fx)+grid[iy+1][ix+1]*fx
            total += ((a*(1-fy)+b*fy)-.5) / (1.8**octave)
        return total

    pixels = bytearray()
    for py in range(h):
        pixels.append(0)  # PNG row filter: none.
        for px in range(w):
            x, y = px/w, py/h
            n = noise(x, y)
            band = math.exp(-((y-(1.16-1.08*x+n*.38))/.25)**2)
            dust = max(0, .7+n)*band*max(.3, 1-max(0, -n)*2.7)
            blue = max(0, noise(1-x*.82, y*.85)+.48)
            violet = math.exp(-(((x-.83)/.27)**2+((y-.27)/.32)**2))
            vignette = max(.30, 1-((x-.53)**2+(y-.5)**2)*1.0)
            grain = rng.uniform(-1.6, 1.6)
            colors = (4+dust*23+blue*3+violet*13,
                      10+dust*52+blue*7+violet*5,
                      25+dust*110+blue*15+violet*24)
            pixels.extend(max(0, min(255, int(c*vignette+grain))) for c in colors)

    def chunk(kind, data):
        return (struct.pack("!I", len(data))+kind+data+
                struct.pack("!I", zlib.crc32(kind+data)&0xffffffff))

    png = (b"\x89PNG\r\n\x1a\n"+
           chunk(b"IHDR", struct.pack("!2I5B", w, h, 8, 2, 0, 0, 0))+
           chunk(b"IDAT", zlib.compress(bytes(pixels), 9))+chunk(b"IEND", b""))
    return "data:image/png;base64,"+base64.b64encode(png).decode()


def pine(x, bottom, height, seed):
    """Irregular silhouetted branches, like trees at the edge of a sky photo."""
    rng = random.Random(seed)
    top = bottom-height
    p = [f'<path d="M{x-2} {bottom} L{x+1} {top} L{x+4} {bottom}Z"/>']
    for i in range(22):
        t = (i+1)/24
        y = top+height*t
        span = height*(.035+.21*t)*rng.uniform(.75, 1.25)
        for side in [-1, 1]:
            end = x+side*span
            tip = y+height*rng.uniform(.015, .055)
            p.append(f'<path d="M{x} {y-5:.1f} L{end:.1f} {tip:.1f} '
                     f'L{x+side*span*.65:.1f} {tip-3:.1f} L{x+side*span*.84:.1f} {tip+height*.018:.1f} '
                     f'L{x} {y+height*.038:.1f}Z"/>')
    return "".join(p)


def arrival(content, at, name=""):
    return (f'<g class="arrival" data-reveal="{name}" '
            f'style="--at:{at:.3f}s">{content}</g>')


def distant_constellation(points, name, x, y, at):
    """Decorative sky sketches, with invented names rather than sky coordinates."""
    d="M"+" L".join(f"{px},{py}" for px,py in points)
    pieces=[f'<path d="{d}" fill="none" stroke="#a8c7ef" stroke-width=".6" opacity=".55"/>']
    for px,py in points:
        pieces.append(f'<circle cx="{px}" cy="{py}" r="1.25" fill="#d4e4ff"/>')
    pieces.append(label(x,y,name,10,"#b1c5e3",spacing=2.2))
    return f'<g class="sky-detail" opacity=".35" style="--at:{at:.3f}s">'+"".join(pieces)+'</g>'


def companion_stars(anchor, points, at, idle):
    """Fine, connected satellite stars branch from a star the light has reached."""
    d="M"+" L".join(f"{x},{y}" for x,y in [anchor]+points)
    pieces=[f'<path d="{d}" fill="none" stroke="#a5bfeb" stroke-width=".55" stroke-opacity=".45"/>']
    for j,(x,y) in enumerate(points):
        pieces.append(f'<g class="companion-glint" style="--idle:{idle+j*.23:.2f}s;--period:{4+j}s">'
                      f'<circle cx="{x}" cy="{y}" r="7" fill="url(#star-halo)"/>'
                      f'<circle cx="{x}" cy="{y}" r="1.5" fill="#d6e6ff"/>'
                      f'<path d="M{x-4},{y}h8 M{x},{y-4}v8" stroke="#adcfff" stroke-width=".45" opacity=".55"/></g>')
    return arrival(''.join(pieces),at,"companion-stars")


def banner(data, *, mobile=False, static=False, light=False):
    w, h = (720, 1240) if mobile else (1280, 760)
    # The connected geometry takes its cue from Orion's shoulders, belt and legs.
    if mobile:
        points = [(-20, 280), (90, 280), (200, 250), (245, 200), (280, 215),
                  (260, 290), (315, 365), (375, 340), (430, 390), (550, 375),
                  (550, 290), (510, 220), (570, 285), (575, 440), (540, 480),
                  (520, 500), (420, 510), (390, 535), (355, 555), (320, 690),
                  (490, 670), (420, 510), (260, 640), (140, 610)]
    else:
        points = [(-20, 400), (215, 395), (360, 420), (430, 350), (490, 310),
                  (480, 240), (535, 220), (530, 305), (585, 390), (650, 365),
                  (705, 415), (835, 405), (835, 315), (800, 245), (855, 313),
                  (855, 450), (825, 490), (805, 505), (700, 515), (670, 535),
                  (645, 555), (605, 665), (770, 645), (700, 515), (575, 620), (400, 600)]

    travel, start = 13.2, .5
    distances = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total = sum(distances)
    times = [start]
    for distance in distances:
        times.append(times[-1]+travel*distance/total)
    finish = start+travel
    idle = finish+.6
    route = "M"+" L".join(f"{x},{y}" for x,y in points)
    p = [f'<image width="{w}" height="{h}" preserveAspectRatio="none" href="{nebula()}"/>',
         f'<rect width="{w}" height="{h}" fill="url(#night-shade)"/>',
         f'<ellipse cx="{w*.57:.1f}" cy="{h*.5:.1f}" rx="{w*.46:.1f}" ry="{h*.48:.1f}" fill="url(#atmosphere)"/>']
    # Broad, low-contrast light behind the stars; motion waits for the reveal.
    p.append(f'<g class="aurora" opacity=".22" fill="none" filter="url(#aurora-soften)" style="--idle:{idle}s">'
             f'<path d="M{-w*.1:.1f},{h*.44:.1f} Q{w*.36:.1f},{-h*.12:.1f} {w*1.1:.1f},{h*.32:.1f}" stroke="#7aafff" stroke-width="35"/>'
             f'<path d="M{w*.1:.1f},{h*.19:.1f} Q{w*.57:.1f},{h*.5:.1f} {w*1.1:.1f},{h*.05:.1f}" stroke="#887fdb" stroke-width="26"/></g>')
    rng = random.Random(165)
    # The background stars stay quiet during the story; a sparse subset twinkles
    # only after the last constellation star has been visited.
    for i in range(1350 if mobile else 2200):
        x, y = rng.uniform(3, w-3), rng.uniform(3, h-3)
        radius = rng.choices([.35, .5, .7, 1.0, 1.3], [30, 30, 24, 13, 3])[0]
        opacity = rng.uniform(.18, .78)
        motion = (f' class="field-spark" style="--idle:{idle+rng.uniform(0,4):.2f}s;'
                  f'--period:{rng.uniform(3,7):.2f}s"') if i % 17 == 0 else ""
        p.append(f'<circle{motion} cx="{x:.2f}" cy="{y:.2f}" r="{radius}" fill="{rng.choice([SILVER, BLUE, "#bed6f6", "#c1c5ed"])}" opacity="{opacity:.2f}"/>')

    # Distant diffraction glints stay smaller than the main constellation.
    glints = ([(82,185),(660,84),(665,575),(68,905),(610,1130)] if mobile else
              [(139,248),(380,74),(704,113),(1084,188),(1024,457),(302,702),(1137,646)])
    for i,(x,y) in enumerate(glints):
        p.append(f'<g class="distant-glint" style="--idle:{idle+1+i*.43:.2f}s;--period:{5+i%3}s" opacity=".48">'
                 f'<circle cx="{x}" cy="{y}" r="7" fill="#99bdff" opacity=".2" filter="url(#bloom)"/>'
                 f'<path d="M{x-5},{y}h10 M{x},{y-7}v14" stroke="#cce1ff" stroke-width=".55"/>'
                 f'<circle cx="{x}" cy="{y}" r="1" fill="#edf4ff"/></g>')

    if mobile:
        p.append(distant_constellation([(444,73),(475,55),(509,79),(547,61),(565,97)],
                                       "THE NEXT IDEA",444,125,idle+.3))
    else:
        p.append(distant_constellation([(964,130),(1003,98),(1052,123),(1083,88),(1118,123)],
                                       "THE NEXT IDEA",985,165,idle+.3))
        p.append(distant_constellation([(98,480),(136,458),(162,497),(196,478),(215,510)],
                                       "LATE NIGHTS",111,545,idle+.9))

    p.append('<g fill="#020811" opacity=".94">')
    trees = ([(0,h+20,300),(45,h+15,190),(704,h+30,380),(665,h+20,180)] if mobile
             else [(0,h+15,235),(52,h+25,135),(1260,h+25,350),(1200,h+25,235),(1160,h+10,140)])
    for i, (x, bottom, height) in enumerate(trees):
        p.append(pine(x,bottom,height,28+i))
    p.append('</g>')

    companions = (
        [(2,[(135,205),(100,185),(75,210)]),
         (6,[(200,365),(175,400),(225,425)]),
         (10,[(630,265),(665,310),(630,335)]),
         (15,[(610,535),(650,505),(670,545)]),
         (len(points)-1,[(100,670),(145,705),(195,690)])] if mobile else
        [(2,[(285,465),(305,510),(250,525)]),
         (7,[(440,280),(408,220),(440,190)]),
         (13,[(905,210),(925,240),(902,265)]),
         (18,[(815,555),(835,598),(875,578)]),
         (len(points)-1,[(340,550),(300,570),(340,590)])])
    for index, satellites in companions:
        p.append(companion_stars(points[index],satellites,times[index]+.08,idle+.4))

    # Every segment starts exactly when the traveler leaves its preceding star.
    for i, (a, b) in enumerate(zip(points, points[1:])):
        d = f'M{a[0]},{a[1]} L{b[0]},{b[1]}'
        length = math.dist(a, b)
        p.append(f'<path class="thread" data-segment="{i}" d="{d}" '
                 f'fill="none" stroke="#c0daff" stroke-width=".85" stroke-opacity=".58" '
                 f'stroke-dasharray="{length:.4f} {length:.4f}" style="--length:{length:.4f}px;--at:{times[i]:.4f}s;--duration:{times[i+1]-times[i]:.4f}s"/>')
    # Small cross-links complete the shoulders and the belt after both endpoints.
    edges = [(3,5),(6,8),(16,20)] if mobile else [(4,6),(8,10),(20,22)]
    for a, b in edges:
        length = math.dist(points[a], points[b])
        p.append(f'<path class="thread" d="M{points[a][0]},{points[a][1]} L{points[b][0]},{points[b][1]}" '
                 f'fill="none" stroke="#b1caee" stroke-width=".65" stroke-opacity=".34" '
                 f'stroke-dasharray="{length:.4f} {length:.4f}" style="--length:{length:.4f}px;--at:{max(times[a],times[b]):.4f}s;--duration:.45s"/>')

    for i, (x, y) in enumerate(points[1:], 1):
        if points[i] in points[1:i]:
            continue
        r = 2.2 if i % 3 else 2.9
        ray = 7 if i % 3 else 11
        star = (f'<g class="star-breathe" style="--idle:{idle+i*.07:.2f}s;--period:{3+i%5:.1f}s">'
                f'<circle cx="{x}" cy="{y}" r="{r*7}" fill="url(#star-halo)"/>'
                f'<circle cx="{x}" cy="{y}" r="{r*3}" fill="#83baff" opacity=".36" filter="url(#bloom)"/>'
                f'<path d="M{x-ray},{y}h{ray*2} M{x},{y-ray}v{ray*2}" stroke="#dcecff" stroke-width=".65" opacity=".8"/>'
                f'<path d="M{x-ray*.45},{y-ray*.45}l{ray*.9},{ray*.9} M{x+ray*.45},{y-ray*.45}l{-ray*.9},{ray*.9}" stroke="#b6d5ff" stroke-width=".4" opacity=".5"/>'
                f'<circle cx="{x}" cy="{y}" r="{r}" fill="#eef5ff"/>'
                f'<circle class="first-flare" cx="{x}" cy="{y}" r="{r*3}" fill="#dcecff" '
                f'filter="url(#bloom)" style="--at:{times[i]:.3f}s"/></g>')
        p.append(arrival(star,times[i],f"star-{i}"))

    # A tiny binary-star orbit rewards a second look without covering a label.
    x,y=points[6]
    orbit=(f'<g transform="translate({x} {y}) rotate(-28) scale(1 .48)">'
           '<circle r="21" fill="none" stroke="#aacbfa" stroke-width=".6" stroke-opacity=".28"/>'
           f'<g class="orbiter" style="--idle:{idle}s">'
           '<circle cx="21" r="7" fill="url(#star-halo)"/>'
           '<circle cx="21" r="1.8" fill="#dfefff"/></g></g>')
    p.append(arrival(orbit,finish-.1,"binary-star"))

    if not static:
        # Brief signals follow the finished connections, separated by quiet sky.
        for width,glow in [(5,' filter="url(#bloom)"'),(1.5,"")]:
            p.append(f'<path class="signal" d="{route}" pathLength="1000" fill="none" '
                     f'stroke="#d9edff" stroke-width="{width}" stroke-linecap="round" '
                     f'stroke-dasharray="7 993"{glow} style="--idle:{idle+4}s"/>')
        p.append(f'<g class="traveler" style="--start:{start}s;--travel:{travel}s">'
                 f'<path d="M-33,0 Q-9,-4 2,0 Q-9,4 -33,0" fill="url(#comet-tail)"/>'
                 f'<circle r="15" fill="url(#star-halo)"/>'
                 f'<circle r="7" fill="#9fcaff" opacity=".8" filter="url(#bloom)"/>'
                 f'<circle r="2.8" fill="#ffffff"/>'
                 f'<animateMotion begin="{start}s" dur="{travel}s" path="{route}" rotate="auto" calcMode="paced" fill="freeze"/></g>')
        # A single soft bloom marks completion and then fades away.
        x,y=points[-1]
        p.append(f'<circle class="completion-ring" cx="{x}" cy="{y}" r="30" fill="none" stroke="#8abaff" stroke-width=".7" vector-effect="non-scaling-stroke" '
                 f'style="--at:{finish:.3f}s;transform-origin:{x}px {y}px"/>')
        p.append(f'<ellipse class="completion-glow" cx="{w*.52:.1f}" cy="{h*.54:.1f}" rx="{w*.52:.1f}" ry="{h*.38:.1f}" fill="url(#atmosphere)" style="--at:{finish:.3f}s"/>')
        # A small meteor passes through empty sky, with long quiet intervals.
        x,y=(680,185) if mobile else (1180,92)
        p.append(f'<g class="meteor" style="--idle:{idle+8:.3f}s;transform-origin:{x}px {y}px">'
                 f'<path d="M{x},{y}l72,-30" stroke="url(#meteor-tail)" stroke-width="1" stroke-linecap="round"/>'
                 f'<circle cx="{x}" cy="{y}" r="1.1" fill="#dcecff"/></g>')

    title_at = times[1]+.1
    if mobile:
        header = (label(38,52,"after hours, under the same sky.",15,MUTED,spacing=1.1)+
                  label(35,112,data["name"].lower(),55,"url(#silver-type)",family="Georgia, serif",spacing=-1.1)+
                  label(38,151,"backends · Apple apps · AI",21,MUTED)+
                  '<path d="M38 177H310" stroke="url(#signature-line)" stroke-width=".65"/>')
        notes = [(0,40,825,2,"Python · Go · AWS"),(1,390,825,6,"Swift · SwiftUI"),
                 (2,40,947,10,"agents · retrieval"),(3,390,947,15,"Flisk · Green Belt"),
                 (4,40,1069,len(points)-1,"Hack Club · Ignite Room")]
        footer = (label(40,1173,"Bengaluru · BITS Pilani",20,MUTED)+
                  label(40,1210,"different interests. the same curiosity.",18,MUTED))
    else:
        header = (label(60,63,"after hours, under the same sky.",14,MUTED,spacing=1.5)+
                  label(56,130,data["name"].lower(),64,"url(#silver-type)",family="Georgia, serif",spacing=-1.2)+
                  label(60,170,"backends · Apple apps · AI",20,MUTED)+
                  '<path d="M60 196H365" stroke="url(#signature-line)" stroke-width=".65"/>'+
                  label(60,223,"the idea usually arrives at 2am.",13,"#8ca4c5",spacing=.4))
        notes = [(0,70,316,2,"Python · Go · AWS"),(1,565,249,7,"Swift · SwiftUI"),
                 (2,952,304,13,"agents · retrieval"),(3,930,551,18,"Flisk · Green Belt"),
                 (4,100,606,len(points)-1,"Hack Club · Ignite Room")]
        footer = (label(60,721,"Bengaluru · BITS Pilani",15,MUTED)+
                  label(1220,721,"different interests. the same curiosity.",14,MUTED,anchor="end"))
    p.append(arrival(header,title_at,"identity"))
    for index, x, y, node, note in notes:
        contents = (label(x,y,data["clusters"][index]["name"],26 if mobile else 24,SILVER)+
                    label(x,y+34,note,21 if mobile else 17,BLUE)+
                    label(x,y+64 if mobile else y+61,data["clusters"][index].get("detail", ""),18 if mobile else 14,"#9bb0cf"))
        p.append(arrival(contents,times[node]+.1,data["clusters"][index]["id"]))
    p.append(arrival(footer,finish+.2,"footer"))

    motion = "" if static else """
      .arrival {animation:arrive .7s ease-out var(--at) both}
      .thread {animation:connect var(--duration) linear var(--at) both}
      .traveler {animation:traveler-life var(--travel) linear var(--start) both}
      .first-flare {animation:flare 1.1s ease-out var(--at) both}
      .star-breathe {animation:shimmer var(--period) ease-in-out var(--idle) infinite}
      .field-spark {animation:field-twinkle var(--period) ease-in-out var(--idle) infinite}
      .distant-glint {animation:distant-shimmer var(--period) ease-in-out var(--idle) infinite}
      .completion-ring {animation:completion-ring 2.5s ease-out var(--at) both}
      .completion-glow {animation:completion-glow 3s ease-in-out var(--at) both}
      .meteor {animation:meteor-pass 26s linear var(--idle) infinite both}
      .companion-glint {animation:distant-shimmer var(--period) ease-in-out var(--idle) infinite}
      .sky-detail {animation:discover 2.5s ease-out var(--at) both}
      .aurora {animation:aurora-drift 24s ease-in-out var(--idle) infinite}
      .orbiter {animation:orbit 22s linear var(--idle) infinite}
      .signal {animation:signal-pass 34s linear var(--idle) infinite both}
      @keyframes arrive {from {opacity:0} to {opacity:1}}
      @keyframes connect {from {stroke-dashoffset:var(--length)} to {stroke-dashoffset:0}}
      @keyframes traveler-life {0% {opacity:0} 2%,96% {opacity:1} 100% {opacity:0}}
      @keyframes flare {0% {opacity:0} 12% {opacity:.85} 100% {opacity:0}}
      @keyframes shimmer {0%,100% {opacity:1} 50% {opacity:.5}}
      @keyframes field-twinkle {0%,100% {opacity:.2} 50% {opacity:.85}}
      @keyframes distant-shimmer {0%,100% {opacity:.22} 50% {opacity:.8}}
      @keyframes completion-ring {0% {opacity:0;transform:scale(.3)} 10% {opacity:.3} 100% {opacity:0;transform:scale(19)}}
      @keyframes completion-glow {0%,100% {opacity:0} 40% {opacity:.6}}
      @keyframes meteor-pass {0% {opacity:0;transform:translate(0,0)} 1% {opacity:.7} 4% {opacity:0;transform:translate(-260px,110px)} 100% {opacity:0;transform:translate(-260px,110px)}}
      @keyframes discover {from {opacity:0} to {opacity:.35}}
      @keyframes aurora-drift {0%,100% {opacity:.22;transform:translate(0,0)} 50% {opacity:.36;transform:translate(16px,-9px)}}
      @keyframes orbit {from {transform:rotate(0deg)} to {transform:rotate(360deg)}}
      @keyframes signal-pass {0% {opacity:0;stroke-dashoffset:7} 1% {opacity:.8} 19% {opacity:.8} 21% {opacity:0;stroke-dashoffset:-1000} 100% {opacity:0;stroke-dashoffset:-1000}}
    """
    # Base values are the finished sky. Reduced-motion and non-animated viewers
    # see every label and connection immediately, with no moving traveler.
    css = motion+"""
      .first-flare,.completion-ring,.completion-glow,.signal {opacity:0}
      @media (prefers-reduced-motion: reduce) {
        .arrival,.thread,.star-breathe,.field-spark,.first-flare,.traveler,.distant-glint,.completion-ring,.completion-glow,.meteor,.companion-glint,.sky-detail,.aurora,.orbiter,.signal {animation:none!important}
        .arrival {opacity:1!important} .thread {stroke-dashoffset:0!important}
        .traveler,.first-flare,.completion-ring,.completion-glow,.meteor,.signal {display:none}
      }
    """
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc" data-reveal-end="{finish:.1f}">
  <title id="title">Amrit Kang — after hours, under the same sky</title>
  <desc id="desc">A silver-blue constellation in a deep blue star-filled sky, with pine silhouettes at the edges. A light starts at the left and visits each main star once, revealing Amrit's systems, native Apple apps, AI, open source and community interests. Companion stars hint at Clippit, MERAWARD, scheduling, Pocki, JattChat (in progress), ReGit, exHacker, iffy.ai and developer tooling. After the path completes, the entire constellation stays visible and gently twinkles. Faint aurora light drifts behind the stars, a tiny companion orbits, and occasional signals run along the completed connections. Two decorative patterns, The Next Idea and Late Nights, emerge in the distance. Bengaluru; BITS Pilani.</desc>
  <defs>
    <filter id="bloom" x="-150%" y="-150%" width="400%" height="400%"><feGaussianBlur stdDeviation="3"/></filter>
    <filter id="aurora-soften" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="22"/></filter>
    <radialGradient id="atmosphere"><stop stop-color="#426eb8" stop-opacity=".14"/><stop offset=".6" stop-color="#4b5d9c" stop-opacity=".045"/><stop offset="1" stop-color="#111a39" stop-opacity="0"/></radialGradient>
    <radialGradient id="star-halo"><stop stop-color="#daeaff" stop-opacity=".65"/><stop offset=".18" stop-color="#8fbeff" stop-opacity=".2"/><stop offset="1" stop-color="#638aff" stop-opacity="0"/></radialGradient>
    <linearGradient id="silver-type" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#ffffff"/><stop offset=".48" stop-color="#e4edff"/><stop offset="1" stop-color="#9dbbe5"/></linearGradient>
    <linearGradient id="signature-line"><stop stop-color="#a8c8f5" stop-opacity=".5"/><stop offset="1" stop-color="#91b4e9" stop-opacity="0"/></linearGradient>
    <linearGradient id="comet-tail"><stop stop-color="#76aaff" stop-opacity="0"/><stop offset=".8" stop-color="#b7d9ff" stop-opacity=".5"/><stop offset="1" stop-color="#ffffff"/></linearGradient>
    <linearGradient id="meteor-tail"><stop stop-color="#dcecff" stop-opacity=".7"/><stop offset="1" stop-color="#8dbaff" stop-opacity="0"/></linearGradient>
    <linearGradient id="night-shade" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#050b1c" stop-opacity="{'.28' if light else '.40'}"/><stop offset=".6" stop-color="#060e24" stop-opacity=".02"/><stop offset="1" stop-color="#020715" stop-opacity=".4"/></linearGradient>
    <clipPath id="frame"><rect width="{w}" height="{h}" rx="14"/></clipPath>
  </defs>
  <style>{css}</style>
  <g clip-path="url(#frame)">{''.join(p)}</g>
</svg>
'''
