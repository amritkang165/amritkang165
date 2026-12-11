"""Standalone preview for the small Markdown subset used by the profile.

GitHub remains the reference renderer; this preview supports native headings,
links, tables, lists, disclosures, code blocks and the banner's picture element.
The official Flisk badges load from their original Shields.io URLs.
"""

import base64
import html
import re


def inline(value):
    value=html.escape(value)
    for tag in ["sub", "/sub", "br", "br /", "strong", "/strong"]:
        value=value.replace("&lt;"+tag+"&gt;","<"+tag+">")
    value=re.sub(r"`([^`]+)`",r"<code>\1</code>",value)
    value=re.sub(r"\*\*([^*]+)\*\*",r"<strong>\1</strong>",value)
    value=re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)",r"<em>\1</em>",value)
    return re.sub(r"\[([^\]]+)\]\(([^)]+)\)",r'<a href="\2">\1</a>',value)


def markdown(value):
    rendered=[]
    for block in value.strip().split("\n\n"):
        if block.startswith(("<!--", "<p>", "<p ", "<picture>", "<a id=", "<details>", "</details>")):
            rendered.append(block)
        elif block.startswith("## "):
            title=block[3:]
            slug=re.sub(r"[^\w -]","",title.lower()).replace(" ","-")
            rendered.append(f'<h2 id="{slug}">{inline(title)}</h2>')
        elif block.startswith("```"):
            rendered.append('<pre><code>'+html.escape("\n".join(block.splitlines()[1:-1]))+'</code></pre>')
        elif block.startswith("|"):
            rows=[line.strip().strip("|").split("|") for line in block.splitlines()]
            align=['right' if cell.strip().endswith(':') else 'left' for cell in rows[1]]
            parts=['<div class="table-wrap"><table><thead><tr>']
            parts.extend(f'<th align="{align[i]}">'+inline(cell.strip())+'</th>' for i,cell in enumerate(rows[0]))
            parts.append('</tr></thead><tbody>')
            for row in rows[2:]:
                parts.append('<tr>'+''.join(f'<td align="{align[i]}">'+inline(cell.strip())+'</td>' for i,cell in enumerate(row))+'</tr>')
            parts.append('</tbody></table></div>')
            rendered.append(''.join(parts))
        elif block.startswith("- "):
            rendered.append('<ul>'+''.join('<li>'+inline(line[2:])+'</li>' for line in block.splitlines())+'</ul>')
        elif block=="---":
            rendered.append('<hr>')
        else:
            rendered.append('<p>'+inline(block.replace("\n"," "))+'</p>')
    return "\n".join(rendered)


CSS="""
*{box-sizing:border-box}body{margin:0;padding:32px;background:#0d1117;color:#e6edf3;
font:16px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
article{max-width:920px;margin:auto}img{display:block;max-width:100%;height:auto}
img[alt^="Flisk"]{display:inline-block;vertical-align:middle;margin:3px 2px 3px 0}
a{color:#79b8ff;text-decoration:none}a:hover{text-decoration:underline}
p{margin:18px 0}h2{font-size:23px;line-height:1.4;font-weight:600;margin:34px 0 16px;
padding-bottom:8px;border-bottom:1px solid #30363d}sub{font-size:12px;vertical-align:baseline;color:#9da7b3}
pre{font:13px/1.7 ui-monospace,SFMono-Regular,Consolas,monospace;padding:16px;
overflow:auto;background:#161b22;border-radius:6px}code{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;
font-size:.9em;padding:.15em .35em;background:#6e768133;border-radius:4px}pre code{padding:0;background:none;font-size:inherit}
li{margin:9px 0}ul{padding-left:24px}.table-wrap{overflow-x:auto}table{border-collapse:collapse;
width:100%;font-size:15px}th,td{padding:11px 14px;border:1px solid #30363d;text-align:left}
th{font-weight:600}td:first-child{width:29%;min-width:124px}tbody tr:nth-child(even){background:#161b2233}
th[align="right"],td[align="right"]{text-align:right}
hr{height:1px;border:0;background:#30363d;margin:30px 0}
details{margin:20px 0}summary{cursor:pointer}details[open]>summary{margin-bottom:16px}
@media(max-width:600px){body{padding:16px}th,td{padding:9px 10px}table{font-size:14px}
td:first-child{min-width:103px;width:32%}h2{font-size:21px}pre{font-size:12px}}
@media(prefers-color-scheme:light){body{background:white;color:#1f2328}a{color:#0969da}
h2,th,td{border-color:#d1d9e0}sub{color:#59636e}pre{background:#f6f8fa}
tbody tr:nth-child(even){background:#f6f8fa}hr{background:#d1d9e0}}
"""


def write_preview(files, path, root):
    rendered=markdown(files["README.md"])
    for name,value in files.items():
        if name.endswith(".svg"):
            uri="data:image/svg+xml;base64,"+base64.b64encode(value.encode()).decode()
            rendered=rendered.replace('"'+name+'"','"'+uri+'"')
    head=('<!doctype html><html lang="en"><head><meta charset="utf-8">'
          '<meta name="viewport" content="width=device-width,initial-scale=1">'
          '<title>Amrit Kang — profile preview</title><base href="'+root.as_uri()+'/">'
          '<style>'+CSS+'</style></head><body><article>')
    page=head+rendered+'</article></body></html>'
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(page,encoding="utf-8")
    (path.parent/"profile-preview.html").write_text(page,encoding="utf-8")
    # Preserve the standalone replay view for the approved banner.
    banner=rendered.split('</picture>',1)[0]+'</picture></p>'
    (path.parent/"banner-preview.html").write_text(
        head+banner+'<p><button onclick="location.reload()">Replay banner ↻</button></p></article></body></html>',
        encoding="utf-8")
