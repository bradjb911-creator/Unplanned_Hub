#!/usr/bin/env python3
"""Check feed structure, source identity, episode ordering and local asset references."""
from pathlib import Path
import json, xml.etree.ElementTree as ET
from urllib.parse import urlparse

ROOT=Path(__file__).resolve().parents[1]
IT='{http://www.itunes.com/dtds/podcast-1.0.dtd}'
data=json.loads((ROOT/'episodes.json').read_text())
assert [sum(e['season']==n for e in data['episodes']) for n in (1,2,3)]==[16,9,11]
assert len(data['companions'])==10
all_ep=data['episodes']+data['companions']
assert len({e['source_url'] for e in all_ep})==46
expected={'unplanned.xml':36,'season-1.xml':16,'season-2.xml':9,'season-3.xml':11,'companions.xml':10,'sample.xml':1}
for filename,count in expected.items():
    channel=ET.parse(ROOT/'feeds'/filename).getroot().find('channel')
    for field in ['title','description','language',IT+'image',IT+'explicit']:
        assert channel.find(field) is not None,(filename,field)
    assert channel.find(IT+'category').get('text')=='Society & Culture'
    eps=channel.findall('item')
    assert len(eps)==count,(filename,len(eps),count)
    assert len({e.findtext('guid') for e in eps})==count
    assert len({e.find('enclosure').get('url') for e in eps})==count
    for item in eps:
        enclosure=item.find('enclosure')
        assert urlparse(enclosure.get('url')).scheme=='https'
        assert int(enclosure.get('length'))>0
        assert enclosure.get('type').startswith('audio/')
        assert item.findtext('pubDate')
        assert item.findtext('description') and 'Original episode:' in item.findtext('description')
    if filename.startswith('season-'):
        assert [int(e.findtext(IT+'episode')) for e in eps]==list(range(1,count+1))
    print(f'{filename}: {count} episodes OK')
assert (ROOT/'assets/cover.jpg').is_file()
assert (ROOT/'index.html').is_file()
print('All feeds, 46 unique sources, season order, and local assets checked.')
