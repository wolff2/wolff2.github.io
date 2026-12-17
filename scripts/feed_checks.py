"""Check all scheduled records before publication and report queue gaps in Actions."""
import json, os, re, unicodedata
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from xml.etree import ElementTree as ET
from html.parser import HTMLParser
from build_guides import PRODUCTS, SITE

class Links(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.urls = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        if tag == 'a' and dict(attrs).get('href'):
            self.urls.append(dict(attrs)['href'].split('?')[0])

def require(test, message):
    if not test:
        raise ValueError(message)

def check(root, pins, published, today, feeds):
    guides = json.loads((root/'data/guides.json').read_text())
    pages = {p['page']:p for p in PRODUCTS.values()}
    guide_dates = {'/guides/'+g['slug']+'.html':date.fromisoformat(g['date']) for g in guides}
    known = set()
    dates = set()
    queue = {name:[] for name in pages}
    for path, info in pages.items():
        page = root/path[1:]
        links = Links(page.read_text()).urls
        require(info['etsy'] in links, 'Missing expected Etsy listing on '+path)
        for link in links:
            if link.startswith('/guides/') and link.endswith('.html'):
                require(link in guide_dates and guide_dates[link]<=today and (root/link[1:]).exists(),link)
    for p in pins:
        day = date.fromisoformat(p['date'])
        dates.add(day)
        for field in ('guid','title','description','image','link'):
            value = ' '.join(unicodedata.normalize('NFKC',p[field]).casefold().split())
            require(value and (field,value) not in known, 'Missing or duplicate '+field+' for '+p['guid'])
            known.add((field,value))
        require(re.fullmatch(r'[A-Za-z0-9_-]+',p['guid']),p['guid'])
        require(p['feed'] in feeds,'Unknown feed for '+p['guid'])
        require(re.fullmatch(re.escape(SITE)+r'/pins/[A-Za-z0-9_-]+\.jpg',p['image']),p['image'])
        image = root/'pins'/p['image'].split('/')[-1]
        with image.open('rb') as handle:
            require(handle.read(2)==b'\xff\xd8',str(image))
            handle.seek(-2,2)
            require(handle.read()==b'\xff\xd9',str(image))
        dest = urlsplit(p['link'])
        path = dest.path
        require(p['link'].startswith(SITE+'/') and path in (pages.keys() | guide_dates.keys()),p['link'])
        if path in pages:
            key = parse_qs(dest.query).get('pin',[])
            require(key==[p['guid'].split('-')[-1]] and key[0].isdigit(),p['link'])
            if day>today:
                queue[path].append(day)
        else:
            require(guide_dates[path]<=day,'Guide scheduled too late for '+p['guid'])
        if day<=today:
            require((root/path[1:]).is_file(),'Missing destination '+path)
        elif p['guid'] in published:
            raise ValueError('Previously published Pin moved into the future '+p['guid'])
    require(set(published)<={p['guid'] for p in pins}, 'Missing previously published Pins')
    missing = [today+timedelta(days=i) for i in range(1,15) if today+timedelta(days=i) not in dates]
    report = ['## Pin queue · '+str(today),'','Product | Upcoming direct Pins | Last date','---|---:|---']
    for path, days in queue.items():
        report.append(f"{path} | {len(days)} | {max(days) if days else 'empty'}")
        if len(days)<=2:
            print('::warning::Low Pin queue for '+path)
    if missing:
        print('::warning::No Pins scheduled on '+', '.join(map(str,missing)))
        report.append('\nMissing dates: '+', '.join(map(str,missing)))
    if os.getenv('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a') as fp:
            print('\n'.join(report),file=fp)

def validate(xml, items):
    actual=ET.fromstring(xml).findall('channel/item')
    require([i.findtext('guid') for i in actual]==[p['guid'] for p in items],'Invalid feed membership')
    for item,p in zip(actual,items):
        require(item.findtext('link')==p['link'] and item.find('enclosure').get('url')==p['image'],p['guid'])
