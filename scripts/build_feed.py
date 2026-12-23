"""Writes feed.xml with every scheduled pin whose date is today or earlier (UTC)."""
import json, datetime, pathlib, os
from feed_checks import check, validate
from email.utils import format_datetime
from xml.sax.saxutils import escape

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://wolff2.github.io"
started = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0)
today = started.date()
feeds = dict([("home-bakery-system", "Home Bakery"), ("family-care-hub", "Family Care"), ("estate-executor-kit", "Estate Executor"), ("homecare-pro", "HomeCare Pro"), ("stableledger-pro", "StableLedger Pro"), ("carecheck-pro", "CareCheck Pro"), ("caregiver-handoff-pro", "Caregiver Handoff Pro")])
pins = json.loads((ROOT / "data/pins.json").read_text())
live = [p for p in pins if datetime.date.fromisoformat(p["date"]) <= today]
# first time an item goes live, stamp it with the real time so Pinterest sees it as new
pub_path = ROOT / "data/published.json"
published = json.loads(pub_path.read_text()) if pub_path.exists() else {}
check(ROOT,pins,published,today,feeds)
stamp = started.isoformat()
for p in live:
    published.setdefault(p["guid"], stamp)

live.sort(key=lambda p: published[p["guid"]], reverse=True)

def item(p):
    d = datetime.datetime.fromisoformat(published[p["guid"]])
    size = (ROOT / "pins" / p["image"].rsplit("/", 1)[1]).stat().st_size
    return f"""  <item>
   <title>{escape(p['title'])}</title>
   <link>{escape(p['link'])}</link>
   <description>{escape(p['description'])}</description>
   <guid isPermaLink="false">{p['guid']}</guid>
   <pubDate>{format_datetime(d)}</pubDate>
   <enclosure url="{escape(p['image'])}" length="{size}" type="image/jpeg"/>
   <media:content url="{escape(p['image'])}" medium="image" type="image/jpeg"/>
  </item>"""

def write(name, items, title):
    description = "Horse boarding, livery and stable management with StableLedger Pro" if name == "feed-stableledger-pro.xml" else "Spreadsheet templates for Google Sheets and Excel"
    if name == "feed-carecheck-pro.xml":
        description = "Home care invoice checks, caregiver hours and family payment records"
    if name == "feed-caregiver-handoff-pro.xml":
        description = "Family caregiver handoffs, respite care schedules and return checklists"
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/">
 <channel>
  <title>{title}</title>
  <link>{SITE}/</link>
  <description>{description}</description>
  <language>en</language>
  <lastBuildDate>{now}</lastBuildDate>
{chr(10).join(item(p) for p in items)}
 </channel>
</rss>
"""
    validate(xml, items)
    (ROOT / name).write_text(xml)

now = format_datetime(started)
write("feed.xml", live, "LumivexaStore")
for slug, t in feeds.items():
    write(f"feed-{slug}.xml", [p for p in live if p.get("feed") == slug], f"LumivexaStore - {t}")
pub_path.write_text(json.dumps(published, indent=1))
print(f"{len(live)} of {len(pins)} pins live")
