"""One organic photo per account and Istanbul day. No automatic replay of ambiguous writes."""
import datetime as dt
import json, os, re, subprocess, sys, time
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
STATE = ROOT / '.social-state'
FB = '1552032271319348'
IG = '17841439893765305'
RESERVED = [603,602,606,605,601,610,609,613,607,612]
BLOCKED = {dt.date(2026,12,17)+dt.timedelta(days=i*3) for i in range(len(RESERVED))}
TZ = ZoneInfo("Europe/Istanbul")
CHANNELS = ('facebook','instagram')

def catalog():
    products=json.loads((ROOT/'data/social-products.json').read_text())
    result={}
    for p in json.loads((ROOT/'data/pins.json').read_text()):
        match=re.fullmatch(r'lumivexa-pin-(\d+)',p['guid'])
        if not match or int(match[1])<601: continue
        n=int(match[1])
        page=urlsplit(p['link']).path
        if page not in products: continue
        image=p['image']
        if not re.fullmatch(r'https://wolff2\.github\.io/pins/[a-z0-9-]+-'+str(n)+r'\.jpg',image):
            raise ValueError('Unexpected image path')
        etsy,tags=products[page]
        if n in result or not re.fullmatch(r'https://www.etsy.com/listing/[0-9]+(?:/[a-z0-9-]+)?',etsy):
            raise ValueError('Invalid catalog')
        result[n]=(p,etsy,tags)
    if not set(RESERVED)<=result.keys(): raise ValueError('Missing reserved items')
    return result

def prepare():
    from PIL import Image
    for n,(p,_,_) in catalog().items():
        out=STATE/f'{n}.jpg'
        if out.exists(): continue
        with Image.open(ROOT/'pins'/Path(p['image']).name) as im:
            im.thumbnail((1080,1350),Image.Resampling.LANCZOS)
            frame=Image.new('RGB',(1080,1350),'#f5f2ea')
            frame.paste(im,((1080-im.width)//2,(1350-im.height)//2))
            frame.save(out,quality=94,subsampling=0,optimize=True)

def pick(network,day,history,posts):
    if network=='facebook' and day in BLOCKED: return None
    if day.isoformat() in history: return None
    used={e['pin'] for e in history.values()}
    if network=='facebook': used.update(RESERVED)
    last=history[max(history)]['pin'] if history else None
    # Give each weekly product post the next open slot on or after its date.
    candidates = posts.keys() - used
    weekly = {n for n in candidates if posts[n][0]['feed'] in {'stableledger-pro', 'caregiver-handoff-pro', 'carecheck-pro'}}
    due = {n for n in weekly if posts[n][0]['date'] <= day.isoformat()}
    available=sorted((candidates-weekly)|due,key=lambda n:(posts[n][1]==posts.get(last,(None,None))[1],n not in due,n!=603,n))
    if not available and weekly: return None
    if not available: raise RuntimeError('Queue empty. Add fresh content.')
    if len(available)<8: print('::warning::Fewer than eight photos remain')
    return available[0]

def caption(network,n,item):
    p,link,tags=item
    title=p['title'].split(' | ')[0]
    copy=p['description']
    if network=='facebook':
        return f"{title}\n\n{copy}\n\nShop on Etsy: {link}?utm_source=facebook&utm_medium=social&utm_campaign=github_daily&utm_content=pin_{n}"
    return f"{title}\n\n{copy}\n\nSave this checklist. Find LumivexaStore on Etsy.\n\n{tags} #LumivexaStore"

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args): return None

def graph(network,path,body=None,fields=None):
    host='graph.facebook.com'  # Unified Login system-user token
    token=os.environ['FB_TOKEN' if network=='facebook' else 'IG_TOKEN']
    url=f'https://{host}/v26.0/{path}'
    if fields: url+='?'+urlencode({'fields':fields})
    req=Request(url,data=None if body is None else urlencode(body).encode(),
                headers={'Authorization':'Bearer '+token})
    try:
        with build_opener(NoRedirect).open(req,timeout=45) as res:
            return json.load(res)
    except HTTPError as err:
        try: code=int(json.load(err)['error']['code'])
        except Exception: code=0
        raise RuntimeError(f'Meta HTTP {err.code}, error code {code}') from None

def check(network):
    if network=='facebook':
        if str(graph(network,'me',fields='id')['id'])!=FB: raise ValueError('Wrong Facebook Page')
        return FB
    me=graph(network,IG,fields='id,username')
    uid=str(me['id'])
    if uid!=IG or me['username'].lower()!=os.environ['IG_USERNAME'].strip().lstrip('@').lower():
        raise ValueError('Wrong Instagram account')
    return uid

def save(network,history):
    path=STATE/(network+'.json')
    path.write_text(json.dumps(history,indent=2,sort_keys=True)+'\n')
    subprocess.run(['bash',str(ROOT/'scripts/social-state.sh'),'save'],cwd=ROOT,check=True)

def run(network,day,live=False):
    path=STATE/(network+'.json')
    history=json.loads(path.read_text()) if path.exists() else {}
    posts=catalog()
    n=pick(network,day,history,posts)
    if not n:
        print(network,'reserved or already handled'); return
    text=caption(network,n,posts[n])
    print(network,day,n,posts[n][0]['title'])
    if not live: return
    uid=check(network)
    image=posts[n][0]['image']
    if network=='instagram':
        image=f'https://raw.githubusercontent.com/wolff2/wolff2.github.io/social-state/{n}.jpg'
    with build_opener(NoRedirect).open(image,timeout=30) as src:
        if src.read(2)!=b'\xff\xd8': raise ValueError('Image not ready')
    if network=='instagram':
        cid=str(graph(network,uid+'/media',{'image_url':image,'caption':text})['id'])
        if not cid.isdigit(): raise ValueError('Invalid container')
        for i in range(10):
            s=graph(network,cid,fields='status_code')['status_code']
            if s=='FINISHED': break
            if s!='IN_PROGRESS': raise RuntimeError('Container not ready')
            time.sleep(12)
        else: raise RuntimeError('Instagram processing timeout')
        endpoint,params=uid+'/media_publish',{'creation_id':cid}
    else:
        endpoint,params=uid+'/photos',{'url':image,'message':text,'published':'true'}
    record={'pin':n,'status':'pending'}
    history[day.isoformat()]=record
    save(network,history)
    result=graph(network,endpoint,params)
    if not result.get('id'): raise RuntimeError('Check account before retry')
    record.update(status='published',id=str(result.get('post_id') or result['id']))
    save(network,history)

if __name__=='__main__':
    if sys.argv[1]=='prepare': prepare()
    else:
        day=dt.datetime.now(TZ).date()
        for network in CHANNELS:
            if sys.argv[1]=='preview': run(network,day)
            elif sys.argv[1]==network:
                required=['FB_TOKEN'] if network=='facebook' else ['IG_TOKEN','IG_USERNAME']
                if not all(os.getenv(k) for k in required):
                    print(network,'inactive: account secrets missing')
                elif os.getenv('MODE')=='publish': run(network,day,True)
                else:
                    check(network)
                    print(network,'identity verified')
