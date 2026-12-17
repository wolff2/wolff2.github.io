"""Exercise 90 future feed builds against a disposable checkout."""
import datetime as dt, json, runpy, sys, shutil, tempfile, io, contextlib
from pathlib import Path
from unittest.mock import patch
from collections import Counter
from xml.etree import ElementTree as ET
src=Path(__file__).resolve().parents[1]
start=dt.date(2026,12,18)
original=dt.datetime
class Clock(original):
    @classmethod
    def now(cls,tz=None):
        return cls.combine(day,dt.time(5,17),tzinfo=tz)
with tempfile.TemporaryDirectory() as tmp:
    dest=Path(tmp)
    for name in ('pins','shop','data','scripts'):
        shutil.copytree(src/name,dest/name)
    sys.path.insert(0,str(dest/'scripts'))
    import build_guides as g
    pins=json.loads((dest/'data/pins.json').read_text())
    paths={p['page']:k for k,p in g.PRODUCTS.items()}
    tally=Counter()
    previous={p['guid'] for p in pins if p['date']<str(start)}
    for i in range(90):
        day=start+dt.timedelta(days=i)
        rows=[p for p in pins if p['date']==str(day)]
        assert len(rows)==len(set(p['feed'] for p in rows))==3,day
        for p in rows:
            path=p['link'].split('?')[0][len(g.SITE):]
            tally['home' if path.startswith('/guides/') else paths[path]]+=1
        g.today=day
        with patch.object(dt,'datetime',Clock),contextlib.redirect_stdout(io.StringIO()):
            g.build()
            runpy.run_path(str(dest/'scripts/build_feed.py'))
        now={e.text for e in ET.parse(dest/'feed.xml').iter('guid')}
        assert now==previous.union(p['guid'] for p in rows) and len(now)==len(previous)+3
        previous=now
    assert tally==dict(exec=80,care=55,cake=35,bake=30,stable=25,home=20,shift=15,ts=10),tally
    print('90 days, 270 distinct pins, three feeds per day',tally)

