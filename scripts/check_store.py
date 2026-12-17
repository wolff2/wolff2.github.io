"""Check only known Etsy listing URLs. Never make a remote outage block a feed build."""
import datetime
import urllib.request
import urllib.error
from build_guides import PRODUCTS, ROOT

def probe(url):
    req = urllib.request.Request(url, headers={'User-Agent':'LumivexaStore/1.0 (listing link check)'})
    try:
        with urllib.request.urlopen(req, timeout=8) as result:
            if url.split('/')[4] not in result.geturl().split('/'):
                return 'Unexpected redirect'
    except urllib.error.HTTPError as exc:
        return 'Missing listing' if exc.code in (404,410) else 'Unverified HTTP '+str(exc.code)
    except (OSError, ValueError):
        return 'Could not verify'
    return None

if __name__=='__main__':
    known = {v['page'] for v in PRODUCTS.values()}
    for f in (ROOT/'shop').glob('*.html'):
        if '/shop/'+f.name not in known and f.name!='index.html':
            print('::warning::New shop page needs product and Pin metadata: '+f.name)
    if datetime.datetime.now(datetime.timezone.utc).weekday()==0:
        for p in PRODUCTS.values():
            result=probe(p['etsy'])
            if result:
                print('::warning::'+result+' — '+p['page'])
