"""Illustrated SVG panels for the profile, rather than paragraphs in rectangles.

All diagrams are original conceptual illustrations, not application screenshots
or live measurements. Helpers are passed in to share the profile's SVG renderer.
"""



def render(kind, data, c, mobile, helpers):
    def t(x,y,value,size=18,color="ink",**kw):
        return helpers["text"](x,y,value,size,color,theme=c,**kw)

    def star(x,y,major=False,delay=0):
        return helpers["star"](x,y,c,major,delay)

    def line(points):
        return helpers["connection"](points,c)

    def done(w,h,title,description,p):
        return helpers["shell"](w,h,title,description,p,c)

    mono="ui-monospace, 'SFMono-Regular', Consolas, monospace"
    serif="Georgia, 'Times New Roman', serif"
    ink,blue,muted=c["ink"],c["accent"],c["muted"]
    stroke=c["line"]

    if kind=="project":
        project,index=data["project"],data["index"]
        w,h=(720,546) if mobile else (1200,320)
        pitches={"clippit":"clipboard history, on your Mac.","meraward":"from a pin to a complaint.","regit":"a history for the way you research.",
                 "pocki":"screenshot → review → expense.","scheduler":"interviews move. the plan adapts."}
        p=[t(30,38,f'{index:02d} / {project["category"]}',14 if mobile else 12,"muted",spacing=1),
           t(28,99 if mobile else 100,project["name"],39 if mobile else 42,"url(#silver-type)",family=serif),
           t(30,143 if mobile else 148,pitches[project["id"]],25 if mobile else 23,"accent"),
           t(30,487 if mobile else 261,project["role"],21 if mobile else 17,"muted"),
           t(30,523 if mobile else 297,project["stack"],19 if mobile else 14,"faint")]
        x,y,scale=(96,170,1.2) if mobile else (735,39,1)
        p.append(f'<g transform="translate({x},{y}) scale({scale})">')
        p.append(f'<rect width="440" height="235" rx="14" fill="{c["bg"]}" fill-opacity=".55" stroke="{c["border"]}"/>')
        p.append(t(18,23,"ILLUSTRATED WORKFLOW",10,"faint",family=mono,spacing=1.3))
        if project["id"]=="clippit":
            p += [f'<rect x="18" y="45" width="404" height="173" rx="10" fill="{c["panel"]}" stroke="{stroke}" stroke-opacity=".5"/>',
                  f'<path d="M18 73H422" stroke="{stroke}" stroke-opacity=".25"/>']
            for i in range(3):
                p.append(f'<circle cx="{34+i*13}" cy="59" r="3" fill="{blue}" opacity="{.35+i*.15}"/>')
            p += [t(91,63,"clippit / local history",12,"muted",family=mono),
                  f'<rect x="32" y="87" width="376" height="26" rx="6" fill="{c["bg"]}"/>',
                  t(44,105,"search clipboard…",13,"faint"),
                  f'<rect class="halo" x="32" y="122" width="376" height="25" rx="5" fill="#2b4d7b"/>']
            for i,caption in enumerate(['copied text','a saved snippet','OCR from an image']):
                yrow=139+i*31
                p += [f'<rect x="43" y="{yrow-11}" width="10" height="12" rx="2" fill="none" stroke="{blue}" stroke-width=".8"/>',
                      t(66,yrow,caption,13,"muted")]
        elif project["id"]=="meraward":
            p += [f'<rect x="17" y="39" width="214" height="156" rx="8" fill="#10223d"/>',
                  '<g fill="#254a79" fill-opacity=".35" stroke="#5984bb" stroke-opacity=".55" stroke-width=".7">'
                  '<path d="M18 60L70 40L108 75L75 119L18 106Z"/>'
                  '<path d="M108 40L178 40L208 77L172 120L108 75Z"/>'
                  '<path d="M75 119L108 75L172 120L143 170L89 193L50 161Z"/>'
                  '<path d="M172 120L231 93L231 168L177 194L143 170Z"/></g>',
                  '<path d="M131 68C109 68 101 94 115 109L131 132L147 109C161 94 153 68 131 68Z" fill="#a5caff"/>',
                  f'<circle cx="131" cy="91" r="7" fill="{c["bg"]}"/>',
                  '<circle class="halo" cx="131" cy="132" r="19" fill="url(#aura)"/>',
                  f'<path class="diagram-flow" d="M158 100H262 M337 115V153" fill="none" stroke="{blue}" stroke-width="1.5"/>',
                  f'<rect x="262" y="63" width="151" height="52" rx="9" fill="{c["panel"]}" stroke="{stroke}" stroke-opacity=".45"/>',
                  f'<rect x="262" y="153" width="151" height="52" rx="9" fill="{c["panel"]}" stroke="{stroke}" stroke-opacity=".45"/>',
                  t(337,95,"complaint",18,"ink",anchor="middle"),
                  t(337,185,"letter / EN + HI",16,"accent",anchor="middle"),
                  t(30,219,"voice · photo · text",14,"muted")]
        elif project["id"]=="regit":
            p += [t(23,58,"main",13,"accent",family=mono),t(164,179,"research",13,"accent",family=mono),
                  f'<path d="M35 91H406 M106 91C138 91 135 148 166 148H276C310 148 304 91 342 91" fill="none" stroke="{blue}" stroke-width="1.3"/>']
            for i,(sx,sy) in enumerate([(35,91),(106,91),(166,148),(225,148),(276,148),(342,91),(406,91)]):
                p.append(star(sx,sy,i in [1,5],i))
            p += [f'<rect x="28" y="191" width="383" height="28" rx="6" fill="#18355c" fill-opacity=".65"/>',
                  t(42,210,"+ cited notes",14,"accent",family=mono),
                  t(245,210,"semantic diff",14,"muted",family=mono),
                  f'<rect class="cursor" x="385" y="198" width="2" height="14" fill="{blue}"/>',
                  f'<path class="diagram-flow" d="M166 148H276C310 148 304 91 342 91" fill="none" stroke="#d5e7ff" stroke-width="1.5"/>']
        elif project["id"]=="pocki":
            p += [f'<rect x="20" y="52" width="111" height="139" rx="8" fill="{c["panel"]}" stroke="{stroke}" stroke-opacity=".5"/>',
                  t(35,76,"PAYMENT",10,"muted",family=mono,spacing=1),t(35,115,"₹",33,"accent"),
                  f'<path d="M35 135H109 M35 147H93 M35 159H102" stroke="{stroke}" stroke-opacity=".55" stroke-width="2"/>',
                  f'<rect class="scan" x="29" y="91" width="94" height="2" fill="{blue}"/>',
                  f'<path class="diagram-flow" d="M137 119H177" stroke="{blue}" stroke-width="1.5"/>',
                  f'<rect x="181" y="38" width="110" height="182" rx="17" fill="{c["bg"]}" stroke="{stroke}" stroke-opacity=".8"/>',
                  f'<path d="M216 49H256 M214 208H258" stroke="{stroke}" stroke-linecap="round" stroke-opacity=".6"/>',
                  t(236,77,"pocki",19,"ink",anchor="middle",family=serif),
                  f'<rect x="194" y="98" width="83" height="39" rx="8" fill="#24446d"/>',
                  t(206,124,"₹",20,"accent"),
                  f'<path d="M225 112H264 M225 122H253 M197 159H275 M197 174H262 M197 189H269" stroke="{stroke}" stroke-opacity=".55" stroke-width="2"/>',
                  '<path d="M326 119V108C326 91 352 91 352 108V119 M321 119H357V150H321Z" fill="none" stroke="#b5d2fa" stroke-width="1.4"/>',
                  t(339,177,"on-device",14,"muted",anchor="middle")]
        else:
            for col in range(4):
                p.append(t(71+col*99,51,f'room {col+1:02d}',10,"muted",family=mono,anchor="middle"))
            p.append(f'<path d="M22 62H417 M22 92H417 M22 122H417 M22 152H417 M22 182H417 M22 62V182 M121 62V182 M220 62V182 M319 62V182 M417 62V182" fill="none" stroke="{stroke}" stroke-opacity=".22"/>')
            for row,col in [(0,2),(1,3),(2,0),(2,2),(3,1),(3,3)]:
                p.append(f'<rect x="{30+col*99}" y="{67+row*30}" width="79" height="19" rx="4" fill="#547cac" fill-opacity=".45"/>')
            p += [f'<rect x="30" y="67" width="79" height="19" rx="4" fill="none" stroke="{blue}" stroke-opacity=".3" stroke-dasharray="3 3"/>',
                  f'<rect class="booking" x="30" y="67" width="79" height="19" rx="4" fill="{blue}"/>',
                  t(24,216,"one delay. a new plan.",16,"accent")]
        p.append('</g>')
        return done(w,h,project["name"],project["alt"]+" The graphic is an illustrated workflow, not an application screenshot.",p)

    if kind=="toolbox":
        w,h=(720,446) if mobile else (1200,330)
        cx,cy=(360,235) if mobile else (600,175)
        rx,ry=(250,140) if mobile else (403,105)
        nodes=([(110,170),(240,90),(480,90),(610,170),(480,365),(240,365)] if mobile else
               [(195,145),(400,78),(800,78),(1005,145),(800,261),(400,261)])
        p=[t(30,38,"TOOLBOX / THINGS I REACH FOR",15 if mobile else 12,"accent",family=mono,spacing=1.4),
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="none" stroke="{stroke}" stroke-opacity=".24" stroke-width=".7"/>',
           f'<ellipse cx="{cx}" cy="{cy}" rx="{rx*.65}" ry="{ry*.65}" fill="none" stroke="{stroke}" stroke-opacity=".13" stroke-dasharray="2 7"/>']
        for i,((x,y),name) in enumerate(zip(nodes,["Python","Go","Swift","React","AWS","LLM APIs"])):
            p.append(line([(cx,cy),(x,y)]))
            p.append(star(x,y,True,i))
            name_text=t(x,y+34,name,24 if mobile else 20,"ink",anchor="middle")
            p.append(name_text.replace('<text ',f'<text paint-order="stroke" stroke="{c["bg"]}" stroke-width="7" stroke-linejoin="round" '))
        p += [f'<circle cx="{cx}" cy="{cy}" r="34" fill="{c["bg"]}" stroke="{stroke}" stroke-opacity=".65"/>',
              t(cx,cy+9,"</>",27,"accent",family=mono,anchor="middle"),
              f'<g transform="translate({cx},{cy}) scale(1,{ry/rx:.4f})"><g class="orbit"><circle cx="{rx}" cy="0" r="4" fill="#daeaff"/></g></g>']
        return done(w,h,"Toolbox","An animated technology constellation: Python, Go, Swift, React, AWS and LLM APIs. Connections represent interests, not proficiency scores.",p)

    if kind=="sidequests":
        w,h=(720,428) if mobile else (1200,220)
        p=[t(28,30,"SIDE QUESTS / MANY TABS OPEN",14 if mobile else 11,"accent",family=mono,spacing=1.3)]
        items=[("exHacker","agent pipeline"),("iffy.ai","what if?"),("TintAudit","Swift → WASM"),("Gotermi","a terminal pet")]
        for i,(name,note) in enumerate(items):
            x,y=((180+360*(i%2),99+187*(i//2)) if mobile else (150+300*i,91))
            if i==0:
                pts=[(x-29,y),(x-14,y-26),(x+16,y-25),(x+31,y),(x+13,y+24),(x-15,y+25),(x,y)]
                for a,b in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0),(0,6),(2,6),(4,6)]:
                    p.append(line([pts[a],pts[b]]))
                for j,(sx,sy) in enumerate(pts):
                    p.append(star(sx,sy,j==6,j))
            elif i==1:
                pts=[(x-32,y-20),(x,y),(x+34,y-20),(x+34,y+24),(x-24,y+24)]
                for j in [0,2,3,4]:
                    p.append(line([pts[1],pts[j]]))
                for j,(sx,sy) in enumerate(pts):
                    p.append(star(sx,sy,j==1,j))
            elif i==2:
                p += [f'<circle cx="{x}" cy="{y}" r="26" fill="none" stroke="{blue}" stroke-width="1.1"/>',
                      f'<path d="M{x} {y-26}A26 26 0 0 1 {x} {y+26}Z" fill="{blue}"/>',
                      f'<circle cx="{x-11}" cy="{y}" r="4" fill="{blue}"/><circle cx="{x+11}" cy="{y}" r="4" fill="{c["bg"]}"/>']
            else:
                p += [f'<path d="M{x-23} {y+20}V{y-24}L{x-10} {y-13}H{x+10}L{x+23} {y-24}V{y+20}Z" fill="none" stroke="{blue}" stroke-width="1.2"/>',
                      f'<g class="cat-eyes"><circle cx="{x-8}" cy="{y}" r="2" fill="{ink}"/><circle cx="{x+8}" cy="{y}" r="2" fill="{ink}"/></g>',
                      f'<path d="M{x-4} {y+10}h8" stroke="{blue}"/>',
                      f'<path class="tail" style="transform-origin:{x+23}px {y+20}px" d="M{x+23} {y+20}C{x+56} {y+28} {x+63} {y-9} {x+42} {y-5}" fill="none" stroke="{blue}" stroke-width="1.2"/>']
            p += [t(x,y+61,name,27 if mobile else 23,"ink",anchor="middle",family=serif),
                  t(x,y+92,note,22 if mobile else 15,"muted",anchor="middle")]
        return done(w,h,"Side quests","exHacker: hackathon planning pipeline. iffy.ai: branching what-if simulations. TintAudit: Swift and WebAssembly contrast analysis. Gotermi: a Go terminal pet, illustrated as a blinking cat.",p)

    if kind=="upstream":
        w,h=(720,550) if mobile else (1200,292)
        p=[t(30,38,"MERGED UPSTREAM",15 if mobile else 12,"accent",family=mono,spacing=1.3)]
        nodes=[(85,103+i*130) for i in range(3)] if mobile else [(200,86),(600,86),(1000,86)]
        p.append(line(nodes))
        for i,(item,(x,y)) in enumerate(zip(data["upstream_profiles"],nodes)):
            p.append(star(x,y,True,i))
            tx,ty=(150,y) if mobile else (x,142)
            anchor="start" if mobile else "middle"
            p += [t(tx,ty,item["name"],35 if mobile else 30,"url(#silver-type)",family=serif,anchor=anchor),
                  t(tx,ty+39 if mobile else ty+34,item["detail"],22 if mobile else 19,"muted",anchor=anchor)]
            if i==2:
                p.append(t(tx,ty+73 if mobile else 205,"5+ merged PRs",18 if mobile else 15,"faint",anchor=anchor))
        p += [f'<path d="M30 {484 if mobile else 225}H{w-30}" stroke="{stroke}" stroke-opacity=".25"/>',
              t(30,522 if mobile else 266,"also upstream / PMD #7311 · Wirelight #34",21 if mobile else 18,"accent")]
        return done(w,h,"Merged upstream: Swift Collections, Neo.mjs and Flisk","Swift Collections contributor, merged #888. Neo.mjs contributor, two merged PRs. Flisk organization member, Green Belt, founding contributor #6 and five or more merged PRs, preserved from the existing public profile. Also merged contributions to PMD and Wirelight.",p)

    if kind=="passport":
        w,h=(720,334) if mobile else (1200,177)
        p=[]
        for x,y,eyebrow,title,note in [
            (30,43,"BITS PILANI / 2025–2029","computer science","B.Sc. · CGPA 9.27"),
            (30 if mobile else 632,207 if mobile else 43,"GRABWARE / SINCE MAY 2026","SDE & FDE intern","deployment · infrastructure · integrations")]:
            p += [t(x,y,eyebrow,16 if mobile else 12,"accent",family=mono,spacing=1),
                  t(x,y+51,title,36 if mobile else 34,"url(#silver-type)",family=serif),
                  t(x,y+91,note,23 if mobile else 19,"muted")]
        if not mobile:
            p.append(f'<path d="M600 30V147" stroke="{stroke}" stroke-opacity=".25"/>')
            p.append(star(600,88,True))
        return done(w,h,"Now: BITS Pilani and Grabware","BITS Pilani B.Sc. Computer Science, 2025–2029, CGPA 9.27. SDE and Forward Deployed Engineer Intern at Grabware since May 2026, working on deployment, infrastructure and integrations.",p)

    if kind=="personal":
        w,h=(720,426) if mobile else (1200,229)
        p=[]
        for i in range(2):
            x,y=(76,95+177*i) if mobile else (83+600*i,91)
            if i==0:
                p += [f'<path d="M{x} {y-29}Q{x-20} {y-46} {x-42} {y-29}V{y+31}Q{x-20} {y+15} {x} {y+31}Q{x+20} {y+15} {x+42} {y+31}V{y-29}Q{x+20} {y-46} {x} {y-29}V{y+31}" fill="none" stroke="{blue}" stroke-width="1.1"/>',
                      t(x,y+5,"DDIA",12,"accent",anchor="middle",family=mono)]
                title,note="curious by default.","Apple platforms · systems · agents"
            else:
                for dx,dy,r in [(-27,0,8),(0,-14,10),(27,0,8)]:
                    p += [f'<circle class="halo" cx="{x+dx}" cy="{y+dy}" r="{r}" fill="none" stroke="{blue}"/>',
                          f'<path d="M{x+dx-r-3} {y+dy+28}Q{x+dx} {y+dy+7} {x+dx+r+3} {y+dy+28}" fill="none" stroke="{blue}" stroke-width="1"/>']
                title,note="builders, together.","Hack Club · Ignite Room"
            p += [t(x+90,y,title,31 if mobile else 32,"url(#silver-type)",family=serif),
                  t(x+90,y+41,note,23 if mobile else 19,"muted")]
        p += [t(30,393 if mobile else 202,"Bengaluru / fun fact — I’m Jatt.",21 if mobile else 16,"accent")]
        return done(w,h,"Off the clock","Reading Designing Data-Intensive Applications, learning Apple platforms, systems and agents. Bringing builders together through Hack Club Bengaluru and Ignite Room. Fun fact: I'm Jatt.",p)

    raise ValueError(f"Unknown visual panel: {kind}")
