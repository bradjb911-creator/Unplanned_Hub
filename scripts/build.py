#!/usr/bin/env python3
"""Build the static directory and podcast RSS files from episodes.json (stdlib only)."""
from pathlib import Path
import json, html, uuid, xml.etree.ElementTree as ET
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
IT = 'http://www.itunes.com/dtds/podcast-1.0.dtd'
ATOM = 'http://www.w3.org/2005/Atom'
ET.register_namespace('itunes', IT)
ET.register_namespace('atom', ATOM)
DATA = json.loads((ROOT / 'episodes.json').read_text())
BASE = DATA['base_url'].rstrip('/')
DISCLAIMER = 'Independently curated EconTalk conversations. Audio is streamed directly from the original publisher. This collection is not affiliated with or endorsed by EconTalk.'
def tag(parent, name, text=None, **attrs):
    el = ET.SubElement(parent, name, attrs)
    if text is not None: el.text = str(text)
    return el

def rss(filename, title, description, episodes, serial=True):
    root = ET.Element('rss', version='2.0')
    c = tag(root, 'channel')
    tag(c, 'title', title)
    tag(c, 'link', BASE + '/')
    tag(c, 'description', description + ' ' + DISCLAIMER)
    tag(c, 'language', 'en-us')
    tag(c, 'generator', 'Unplanned Podcasts static feed builder')
    tag(c, f'{{{ATOM}}}link', href=f'{BASE}/feeds/{filename}', rel='self', type='application/rss+xml')
    tag(c, f'{{{IT}}}author', 'Unplanned Podcasts · an independent collection')
    tag(c, f'{{{IT}}}explicit', 'true' if any(e['explicit'].lower() in ('true','yes') for e in episodes) else 'false')
    tag(c, f'{{{IT}}}type', 'serial' if serial else 'episodic')
    tag(c, f'{{{IT}}}block', 'Yes')
    ET.SubElement(c, f'{{{IT}}}category', {'text': 'Society & Culture'})
    tag(c, f'{{{IT}}}image', href=BASE+'/assets/cover.jpg')
    im=tag(c,'image')
    tag(im,'url',BASE+'/assets/cover.jpg'); tag(im,'title',title); tag(im,'link',BASE+'/')
    for e in episodes:
        item=tag(c,'item')
        tag(item,'title', e['headline'])
        anchor=f's{e["season"]}e{e["episode"]:02}' if e['season'] else f'companion-{e["episode"]}'
        tag(item,'link',BASE+'/#'+anchor)
        stable=uuid.uuid5(uuid.NAMESPACE_URL, e['source_url'])
        tag(item,'guid','urn:uuid:'+str(stable),isPermaLink='false')
        original=f'Original episode: {e["source_title"]}. Published: {e["published"]}. Source: {e["source_url"]}.'
        tag(item,'description',e['description']+'\n\n'+original+'\n\n'+DISCLAIMER)
        if e['published']:tag(item,'pubDate',e['published'])
        tag(item,'enclosure',url=e['audio_url'],length=str(e['audio_bytes']),type=e['audio_type'])
        tag(item,f'{{{IT}}}author','EconTalk · Russ Roberts')
        tag(item,f'{{{IT}}}explicit','true' if e['explicit'].lower() in ('true','yes') else 'false')
        tag(item,f'{{{IT}}}episodeType','full' if e['season'] else 'bonus')
        if e['duration']:tag(item,f'{{{IT}}}duration',e['duration'])
        if e['season']:
            tag(item,f'{{{IT}}}season',e['season'])
            tag(item,f'{{{IT}}}episode',e['episode'])
    ET.indent(root,space='  ')
    ET.ElementTree(root).write(ROOT/'feeds'/filename,encoding='utf-8',xml_declaration=True)

def escape(x):return html.escape(str(x),quote=True)
def subscribe(filename):return 'podcast://'+BASE.split('://',1)[1]+'/feeds/'+filename
def buttons(filename):
    u=BASE+'/feeds/'+filename
    return f'<div class="buttons"><a class="primary" href="{escape(subscribe(filename))}">Open in Apple Podcasts ↗</a><button type="button" data-copy="{escape(u)}">Copy RSS link</button><a href="feeds/{escape(filename)}">View RSS</a></div>'

def entry(e):
    anchor=f's{e["season"]}e{e["episode"]:02}' if e['season'] else f'companion-{e["episode"]}'
    code=f'S{e["season"]} · E{e["episode"]:02}' if e['season'] else f'Companion {e["episode"]}'
    return f'''<details id="{anchor}"><summary><span class="episode-no">{code}</span><span>{escape(e['headline'])}</span><span class="plus" aria-hidden="true">+</span></summary><div class="episode-body"><p class="original">{escape(e['source_title'])}</p><p>{escape(e['description'])}</p><div class="buttons"><a href="{escape(e['source_url'])}" target="_blank" rel="noopener">Episode & transcript ↗</a><a href="{escape(e['audio_url'])}">Original audio ↗</a></div></div></details>'''

def build():
    (ROOT/'feeds').mkdir(exist_ok=True)
    rss('unplanned.xml',DATA['title'],DATA['description'],DATA['episodes'])
    cards=[]
    for s in DATA['seasons']:
        ep=[e for e in DATA['episodes'] if e['season']==s['number']]
        name=f'season-{s["number"]}.xml'
        rss(name,f'UNPLANNED - EconTalk · Season {s["number"]}: {s["title"]}',s['description'],ep)
        cards.append(f'<section class="season" id="season-{s["number"]}"><div class="eyebrow">Season {s["number"]} · {len(ep)} conversations</div><h2>{escape(s["title"])}</h2><p class="intro">{escape(s["description"])}</p>{buttons(name)}<div class="episodes">'+''.join(entry(e) for e in ep)+'</div></section>')
    rss('companions.xml','UNPLANNED - EconTalk · Companion Conversations','Ten optional conversations to explore alongside the main seasons.',DATA['companions'],False)
    sample=[e for e in DATA['episodes'] if 'Sutherland' in e['title']]
    assert len(sample)==1
    rss('sample.xml','UNPLANNED - EconTalk · One-Episode Test','A one-episode feed for testing subscriptions and playback.',sample)
    companions=''.join(entry(e) for e in DATA['companions'])
    page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="Unplanned: a collection of conversations about people, power, discovery, and the institutions that shape a good life."><title>UNPLANNED - EconTalk — A collection of conversations</title><link rel="icon" href="assets/cover.jpg"><style>
    :root{--paper:#f6eddb;--ink:#153c3a;--red:#075454;--muted:#686052;--line:#d8cbb4}*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:17px/1.65 Georgia,serif}a{color:var(--red);text-underline-offset:4px}header,main,footer{max-width:1120px;margin:auto;padding:0 32px}header{display:grid;grid-template-columns:1fr 340px;gap:64px;align-items:center;padding-top:72px;padding-bottom:64px;border-bottom:1px solid var(--line)}.eyebrow,.episode-no,.original,nav,button,.buttons,footer{font-family:system-ui,sans-serif}.eyebrow{font-size:12px;letter-spacing:2px;text-transform:uppercase;color:var(--red);font-weight:700}h1{font:900 clamp(58px,8vw,100px)/.95 system-ui,sans-serif;letter-spacing:-5px;text-transform:uppercase;margin:22px 0}h2{font-size:38px;line-height:1.15;font-weight:400;margin:14px 0 18px}header p{max-width:600px;font-size:21px;line-height:1.5}.cover{width:100%;height:auto;box-shadow:10px 10px 0 #d7c4a4}.buttons{display:flex;align-items:center;flex-wrap:wrap;gap:12px;font-size:13px;margin:24px 0}.buttons a,.buttons button{padding:10px 15px;border:1px solid var(--line);text-decoration:none;border-radius:3px;background:transparent;color:var(--ink);cursor:pointer}.buttons .primary{background:var(--red);color:white;border-color:var(--red)}button:hover,.buttons a:hover{filter:brightness(.92)}nav{display:flex;gap:24px;flex-wrap:wrap;padding:24px 0;font-size:14px}nav a{color:var(--muted)}.season{padding:48px 0;border-bottom:1px solid var(--line)}.intro{max-width:800px;color:var(--muted)}.episodes{margin-top:32px}details{border-top:1px solid var(--line)}details:last-child{border-bottom:1px solid var(--line)}summary{cursor:pointer;list-style:none;display:grid;grid-template-columns:90px 1fr 24px;gap:16px;padding:19px 0;align-items:baseline;font-size:20px}summary::-webkit-details-marker{display:none}.episode-no{font-size:11px;letter-spacing:1px;color:var(--muted)}.plus{font-family:system-ui;font-size:20px;color:var(--red)}details[open] .plus{transform:rotate(45deg)}.episode-body{padding:0 40px 18px 106px;max-width:900px}.episode-body p{margin-top:0}.original{font-size:12px;color:var(--muted)}footer{padding-top:32px;padding-bottom:48px;font-size:12px;color:var(--muted)}.note{font-size:13px;color:var(--muted);font-family:system-ui,sans-serif}#copy-status{position:fixed;bottom:24px;left:50%;transform:translateX(-50%);background:var(--ink);color:white;padding:10px 20px;border-radius:4px;font:14px system-ui;display:none}@media(max-width:720px){header,main,footer{padding-left:20px;padding-right:20px}header{grid-template-columns:1fr;gap:28px;padding-top:40px;padding-bottom:36px}.cover{max-width:260px}h1{letter-spacing:-3px}h2{font-size:30px}summary{grid-template-columns:64px 1fr 18px;gap:8px;font-size:18px}.episode-body{padding-left:72px;padding-right:0}.buttons{gap:8px}.buttons a,.buttons button{padding:9px 11px}}
    </style></head><body><header><div><div class="eyebrow">A collection of conversations</div><h1>UNPLANNED - EconTalk</h1><p>People, power, discovery, and the institutions that shape a good life.</p><div class="note">Three seasons · 36 episodes · 10 companions</div>'''+buttons('unplanned.xml')+'''<p class="note">Follow the full collection or choose a season below. You can also paste an RSS link into your podcast app’s “Follow a Show by URL” option.</p></div><img class="cover" src="assets/cover.jpg" alt="Unplanned artwork: a petrol teal, red, and cream market scene beneath a translucent hand" width="1400" height="1400"></header><main><nav aria-label="Collections"><a href="#season-1">Season 1</a><a href="#season-2">Season 2</a><a href="#season-3">Season 3</a><a href="#companions">Companions</a><a href="feeds/sample.xml">Test feed</a></nav>'''+''.join(cards)+'''<section class="season" id="companions"><div class="eyebrow">Optional listening · 10 conversations</div><h2>Follow your curiosity.</h2><p class="intro">Music, language, literature, science, and more ways to explore the questions raised by the seasons.</p>'''+buttons('companions.xml')+'<div class="episodes">'+companions+'''</div></section></main><footer><p>'''+escape(DISCLAIMER)+''' All original recordings and publisher metadata remain with their respective owners. Episode pages link to the original audio and transcripts.</p><p><a href="episode-guide.md">Episode guide & copy style</a> · <a href="https://github.com/bradjb911-creator/Unplanned_Hub">Repository</a></p></footer><div id="copy-status" role="status" aria-live="polite"></div><script>document.querySelectorAll('[data-copy]').forEach(b=>b.addEventListener('click',async()=>{const s=document.getElementById('copy-status');try{await navigator.clipboard.writeText(b.dataset.copy);s.textContent='RSS link copied';}catch(e){s.textContent='Copy this RSS link: '+b.dataset.copy;}s.style.display='block';setTimeout(()=>s.style.display='none',5000);}));</script></body></html>'''
    (ROOT/'index.html').write_text(page)
    print('Built 6 RSS feeds and the static directory page.')

if __name__=='__main__':build()
