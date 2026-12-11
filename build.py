"""Render the exhibition catalogue as independently readable static pages."""
import html
import json
import re
from pathlib import Path
from collections import defaultdict

root = Path(__file__).parent
out = root / "dist"
source = (root / "content.md").read_text()
images = json.loads((root / "image-data.json").read_text())
decor = json.loads((root / "decor.json").read_text())
e = html.escape
sections = dict(zip(*(iter(re.split(r'^## (.+)$', source, flags=re.M)[1:]),)*2))
notes = dict(re.findall(r'^\[\^n(\d+)\]: (.+)$', sections['Notes'], re.M))
rooms = [key for key in sections if key.startswith('Gallery ')]
names = ['Entrance'] + [r.split(' — ')[1] for r in rooms] + ['Conclusion','Bibliography']
files = ['index.html'] + [f'gallery-{i}.html' for i in range(1,5)] + ['conclusion.html','bibliography.html']
roman = ['','I','II','III','IV']
works = {}
for room, name in enumerate(rooms,1):
    parts = re.split(r'^### (\d+)\. \*(.+?)\*\s*$',sections[name],flags=re.M)
    for num,title,body in zip(parts[1::3],parts[2::3],parts[3::3]):
        blocks = [b.strip() for b in body.split('\n\n') if b.strip()]
        label = next(b for b in blocks if b.startswith('**Object label'))
        artist,date,*_ = label.split('**',2)[-1].strip().split(' | ')
        works[num] = dict(title=title, artist=artist, date=date, room=room, blocks=blocks)
assert len(works)==10 and len(rooms)==4

def link(i):
    return f'{files[works[i]["room"]]}#work-{i}'

def inline(s):
    # Tokenize links first, keeping underscores inside Wikimedia file names intact.
    tokens=[]
    def a(label,url):
        tokens.append(f'<a href="{e(url,quote=True)}">{e(label)}</a>')
        return f'@@{len(tokens)-1}@@'
    s=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',lambda m:a(*m.groups()),s)
    def url(m):
        raw=m[0].rstrip('.,;')
        return a(raw,raw)+m[0][len(raw):]
    s=re.sub(r'https?://[^\s<>]+',url,s)
    s=e(s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'\*([^*]+?)\*',r'<i>\1</i>',s)
    def ref(m):
        k=m[1]
        n=note_numbers.setdefault(k,len(note_numbers)+1)
        refs[k].append(f'ref-{n}-{len(refs[k])+1}')
        return f'<sup><a id="{refs[k][-1]}" href="#note-{n}" aria-label="Note {n}">{n}</a></sup>'
    s=re.sub(r'\s*\[\^n(\d+)\]',ref,s)
    return re.sub(r'@@(\d+)@@',lambda m:tokens[int(m[1])],s)

def paragraph(s):
    return '<p>'+inline(s)+'</p>'

def img(i, loading='lazy'):
    d = images[i]
    return f'<img src="{e(d["file"])}" alt="{e(d["alt"])}" loading="{loading}" decoding="async">'


def figures(i):
    work = works[i]
    image = images[i]
    blocks = work['blocks']
    caption = next(b for b in blocks if b.startswith('**Artwork caption'))
    caption = inline(caption.removeprefix('**Artwork caption.** ').strip())
    record = next(b for b in blocks if b.startswith('[Official Met collection record]'))
    image_note = next(b for b in blocks if b.startswith('**Image source')).split()[-1]
    record_link = inline(record)
    source = e(image['source'])
    if record.endswith(f'({image["source"]})'):
        links = record_link + inline(image_note)
    else:
        links = record_link + f' · <a href="{source}">Image record</a>' + inline(image_note)
    original = Path(image['file']).name
    return f'''<figure class="object"><a class="enlarge" href="originals/{original}" data-zoom aria-label="Enlarge {e(work["title"])}">{img(i)}<span>Enlarge image ＋</span></a><figcaption>{caption}<br>{e(image["rights"])}<br>{links}</figcaption></figure>'''


def home():
    cover=f'''<section class="cover"><div class="cover-inner"><div class="cover-copy"><p class="kicker">Student-curated virtual tour</p><h1>The Age<br>of <em>Machines</em></h1><p class="subtitle">Technology and Industrialization<br>in Modern Art</p><a class="button" href="{files[1]}">Enter Gallery I</a></div><figure class="cover-art"><a href="{link("01")}">{img("01",loading="eager")}</a><figcaption><span>HONORÉ DAUMIER</span> <i>The Third-Class Carriage</i> · <a href="{link("01")}">Object label</a></figcaption></figure></div></section>'''
    intro=''.join(paragraph(b.strip()) for b in sections['Introduction'].strip().split('\n\n') if b.strip())
    cards=''
    for n,i in enumerate(['02','04','07','08'],1):
        cards+=f'<a class="room-link" href="{files[n]}"><span class="room-thumb">{img(i)}</span><small>Gallery {roman[n]}</small><h3>{names[n]}</h3></a>'
    timeline=''.join(f'<li><a href="{link(i)}"><b>{e(works[i]["date"])}</b><span>{e(works[i]["title"])}</span></a></li>' for i in ['03','01','02','06','04','05','08','07','09','10'])
    return cover+f'<div class="wrap"><section class="intro split"><div><h2>Introduction</h2><p class="by">Curated by<br><strong>Ratna Koushik Appasani</strong><br>ART 328 · Trinity Western University</p></div><div class="prose">{intro}</div></section><section class="division"><h2>Explore the galleries</h2><div class="rooms">{cards}</div></section><section class="division"><h2>Exhibition timeline</h2><ol class="timeline">{timeline}</ol></section></div>'

def impression(i):
    return ' · Crystal Bridges impression, 2012.394' if i=='09' else ''


def gallery(n):
    room=sections[rooms[n-1]]
    lead=room.split('###')[0].strip()
    items=[i for i,w in works.items() if w['room']==n]
    menu=''.join(f'<a href="#work-{i}">{i} <i>{e(works[i]["title"])}</i></a>' for i in items)
    result=f'<section class="roomhead"><div class="wrap"><p class="kicker">Gallery {roman[n]} of IV</p><h1>{names[n]}</h1><p>{inline(lead)}</p></div></section><div class="wrap"><nav class="objectlinks" aria-label="Works in this room">{menu}</nav>'
    question=''
    for i in items:
        w=works[i]
        label=w['blocks'][0].split('**',2)[-1].strip().replace(' | ',' · ')
        result+=f'<article class="exhibit" id="work-{i}"><div class="eyebrow">Catalogue / {i}</div><h2>{e(w["title"])}</h2><p class="label">{inline(label)}</p><div class="exhibit-layout"><div>{figures(i)}</div><div class="prose">'
        for b in w['blocks'][1:]:
            if b.startswith(('**Artwork caption', '**Image source', '[Official')):
                continue
            if b.startswith('**Compare before'):
                question = b.removeprefix('**Compare before moving on:** ').strip()
            else:
                result += paragraph(b)
        result+='</div></div></article>'
    choices=''.join(f'<option value="{i}">{e(works[i]["artist"])} · {e(works[i]["title"])}</option>' for i in works)
    pair=items[:2]
    panes=''
    for idx,i in enumerate(pair):
        opts=choices.replace(f'value="{i}"',f'value="{i}" selected')
        panes+=f'<div><label>Work {idx+1}<select>{opts}</select></label><figure>{img(i)}<figcaption><a href="{link(i)}">{e(works[i]["title"])}{impression(i)}</a></figcaption></figure></div>'
    return result+f'<section class="compare"><h2>Compare works</h2>{paragraph(question)}<div class="pair">{panes}</div></section></div>'

def references():
    entries=[paragraph(s.strip()) for s in sections['Bibliography'].strip().split('\n\n') if s.strip()]
    rights=''.join(f'<p><i>{e(w["title"])}</i>. {e(images[i]["rights"])} <a href="{e(images[i]["source"])}">Image record</a>.</p>' for i,w in works.items())
    archive=''.join(f'<p>{e(item["credit"])} <a href="{e(item["source"])}">Library of Congress record</a>.</p>' for item in decor)
    return '<section class="paper wrap"><h1>Bibliography</h1><div class="bib">'+''.join(entries)+'</div><h2>Reproduction credits</h2>'+rights+'<h2 id="archive">Archival illustrations</h2>'+archive+'</section>'

note_numbers={}
for n,filename in enumerate(files):
    refs=defaultdict(list)
    if n==0: body=home()
    elif n<=4: body=gallery(n)
    elif n==5: body='<section class="paper wrap"><h1>Conclusion</h1>'+''.join(paragraph(b.strip()) for b in sections['Conclusion'].strip().split('\n\n') if b.strip())+'</section>'
    else: body=references()
    if refs:
        body+='<section class="notes wrap"><h2>Notes</h2><ol>'
        for k,back in refs.items():
            number=note_numbers[k]
            returns=' '.join(f'<a href="#{r}" aria-label="Return to citation {number}, occurrence {j}">↩{j if len(back)>1 else ""}</a>' for j,r in enumerate(back,1))
            body+=f'<li value="{number}" id="note-{number}">{inline(notes[k])} {returns}</li>'
        body+='</ol></section>'
    nav=''.join(f'<a href="{f}" '+('aria-current="page"' if j==n else '')+f'>{("Gallery "+roman[j]) if 0<j<5 else names[j]}</a>' for j,f in enumerate(files))
    steps=([f'<a href="{files[n-1]}">Previous · {names[n-1]}</a>'] if n else [])+([f'<a href="{files[n+1]}">Next · {names[n+1]}</a>'] if n+1<len(files) else [])
    pathnav=''.join(steps)
    interactions = ''
    if 1 <= n <= 4:
        data = {i: dict(src=d['file'], alt=d['alt'], title=works[i]['title'] + impression(i), href=link(i))
                for i, d in images.items()}
        interactions = f'''<dialog aria-label="Enlarged artwork"><div class="zoomtools"><a target="_blank" rel="noopener">Open full-resolution image</a><button type="button" autofocus>Close</button></div><img alt=""></dialog><script id="images" type="application/json">{json.dumps(data)}</script><script src="museum.js"></script>'''
    (out/filename).write_text(f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{names[n]} · The Age of Machines</title><link rel="stylesheet" href="museum.css"></head><body class="page-{n}" id="top"><a class="skip" href="#main">Skip to exhibition</a><header><div class="mast"><a class="wordmark" href="index.html">The Age of Machines</a><span class="edition">A virtual exhibition &nbsp; / &nbsp; ART 328</span></div><nav aria-label="Exhibition">{nav}</nav></header><main id="main">{body}</main><footer><div class="pager">{pathnav}</div><div class="foot"><p>Student-curated virtual tour by Ratna Koushik Appasani.<br>An independent academic project featuring works in The Metropolitan Museum of Art collection.</p><p><a href="bibliography.html#archive">Illustration credits</a> · <a href="#top">Back to top</a></p></div></footer>{interactions}</body></html>''')
