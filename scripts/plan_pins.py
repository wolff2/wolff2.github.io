"""Append prepared Pin records to the next free dates. Run locally before committing."""
import datetime as dt
import json, sys
from pathlib import Path
from build_guides import PRODUCTS, ROOT, SITE

def schedule(rows, new, start):
    used={row['date'] for row in rows}
    pages={item['page'] for item in PRODUCTS.values()}
    for item in new:
        while start.isoformat() in used:
            start+=dt.timedelta(days=1)
        row={**item,'date':start.isoformat()}
        if row['link'].split('?')[0] not in {SITE+p for p in pages}:
            raise ValueError('Register the product in build_guides.PRODUCTS first')
        if not (ROOT/'pins'/row['image'].split('/')[-1]).is_file():
            raise ValueError('Missing image')
        for key in ('guid','image','link','title','description'):
            if not row[key].strip() or any(r[key].strip().casefold()==row[key].strip().casefold() for r in rows):
                raise ValueError('Missing or duplicate '+key)
        if row['feed'] not in {r['feed'] for r in rows}:
            raise ValueError('Unknown board')
        rows.append(row)
        used.add(row['date'])
    return rows

if __name__=='__main__':
    path=ROOT/'data/pins.json'
    rows=schedule(json.loads(path.read_text()),json.loads(Path(sys.argv[1]).read_text()),dt.date.fromisoformat(sys.argv[2]))
    tmp=path.with_suffix('.json.tmp')
    tmp.write_text(json.dumps(rows,indent=1,ensure_ascii=False))
    tmp.replace(path)
