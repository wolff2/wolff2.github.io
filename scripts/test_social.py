from unittest.mock import patch
from tempfile import TemporaryDirectory
import datetime as d
from pathlib import Path
import social as s
import json, os
p=s.catalog()
assert len(p)>=72
for channel in s.CHANNELS:
    h={}
    for i in range(72):
        day=d.date(2026,12,17)+d.timedelta(days=i)
        n=s.pick(channel,day,h,p)
        if channel=='facebook' and day in s.BLOCKED:
            assert n is None
            continue
        assert n and (channel!='facebook' or n not in s.RESERVED)
        assert len(s.caption(channel,n,p[n]))<2200
        h[day.isoformat()]={'pin':n}
        assert not s.pick(channel,day,h,p)
    assert len({r['pin'] for r in h.values()})==len(h)
with patch.object(s,'graph',return_value={'id':'wrong','username':'wrong','user_id':'23'}),patch.dict(os.environ,IG_USERNAME='test'):
    for network in s.CHANNELS:
        try: s.check(network)
        except ValueError: pass
        else: raise AssertionError('wrong identity accepted')
with patch.object(s,'graph',return_value={'id':s.IG,'username':'lumivexastore'}) as api, patch.dict(os.environ,IG_USERNAME='lumivexastore'):
    assert s.check('instagram')==s.IG
    api.assert_called_once_with('instagram',s.IG,fields='id,username')
    for wrong in [{'id':'123','username':'lumivexastore'},{'id':s.IG,'username':'other'}]:
        api.return_value=wrong
        try: s.check('instagram')
        except ValueError: pass
        else: raise AssertionError('Instagram identity mismatch')
for net in s.CHANNELS:
    for fail in [False,True]:
        with TemporaryDirectory() as tmp, patch.object(s,'STATE',Path(tmp)),patch.object(s,'check',return_value='123'),patch.object(s,'build_opener') as op,patch.object(s.subprocess,'run'),patch.object(s,'graph') as graph:
            op.return_value.open.return_value.__enter__.return_value.read.return_value=b'\xff\xd8'
            graph.side_effect=([{'id':'222'},{'status_code':'FINISHED'}] if net=='instagram' else [])+[TimeoutError() if fail else {'id':'333'}]
            day=d.date(2026,12,18)
            try: s.run(net,day,True)
            except TimeoutError: assert fail
            row=json.loads((s.STATE/(net+'.json')).read_text())[str(day)]
            assert row['status']==('pending' if fail else 'published')
            count=graph.call_count
            s.run(net,day,True)
            assert count==graph.call_count
weekly={n for n,item in p.items() if item[0]["feed"]=="stableledger-pro"}
assert len(weekly)>=12
for channel in s.CHANNELS:
    simulated={}
    for i in range(90):
        day=d.date(2026,12,17)+d.timedelta(days=i)
        if len(simulated)==len(p)-(len(s.RESERVED) if channel=="facebook" else 0): break
        n=s.pick(channel,day,simulated,p)
        if not n: continue
        if n in weekly:
            assert p[n][0]["date"] <= str(day)
            assert p[n][1]=="https://www.etsy.com/listing/4642702364"
        simulated[str(day)]={"pin":n}
    assert weekly <= {e["pin"] for e in simulated.values()}
print('Social checks passed')

handoffs={n for n,item in p.items() if item[0]['feed']=='caregiver-handoff-pro'}
assert set(range(685,697)) <= handoffs
for net in s.CHANNELS:
    h={}
    for i in range(90):
        day=d.date(2026,12,17)+d.timedelta(days=i)
        n=s.pick(net,day,h,p)
        if n is None: continue
        if n in handoffs:
            assert str(day)>=p[n][0]['date']
            assert p[n][1]=='https://www.etsy.com/listing/4644674491'
            assert len(s.caption(net,n,p[n]))<2200
        h[str(day)]={'pin':n}
        if handoffs <= {v['pin'] for v in h.values()}: break
    assert handoffs <= {v['pin'] for v in h.values()}
    print(net,'first handoff',next(day for day,v in h.items() if v['pin'] in handoffs))

care = {n for n, item in p.items() if item[0]['feed'] == 'carecheck-pro'}
assert set(range(697,709)) <= care
for net in s.CHANNELS:
    history = {}
    for offset in range(95):
        day = d.date(2026,12,17) + d.timedelta(days=offset)
        n = s.pick(net,day,history,p)
        if n is None:
            continue
        if n in care:
            assert p[n][0]['date'] <= str(day)
            assert p[n][1] == 'https://www.etsy.com/listing/4646799406'
            assert len(s.caption(net,n,p[n])) < 2200
        history[str(day)] = {'pin': n}
        assert s.pick(net,day,history,p) is None
        if set(range(697,709)) <= {v['pin'] for v in history.values()}:
            break
    chosen = [k for k,v in history.items() if v['pin'] in range(697,709)]
    assert len(chosen) == 12
    print(net, 'CareCheck Pro simulation', chosen)
