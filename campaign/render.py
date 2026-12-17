"""Render the winter campaign's original checklist and product cards."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
from functools import lru_cache
import json
root=Path(__file__).resolve().parents[1]
# slug, name, guide label, background, accent, product preview
catalog={
'exec':('estate-executor-kit','Estate Executor Kit','Estate paperwork','#202E4A','#EEC594','estate-executor-kit-02_roadmap.jpg'),
'care':('family-care-hub','Family Care Hub','Family caregiving','#154947','#FBC599','family-care-hub-06_profile.jpg'),
'cake':('cake-pricing-calculator','Cake Pricing Calculator','Cake pricing','#652047','#FFCCA9','cake-pricing-calculator-02_quote.jpg'),
'bake':('home-bakery-system','Home Bakery System','Home bakery','#702C38','#FBD594','home-bakery-system-03_orders.jpg'),
'stable':('stableledger-pro','StableLedger Pro','Horse boarding','#123F38','#F5CC8B','stableledger-dashboard.jpg'),
'shift':('shift-family-pro','Shift Family Pro','Shift work families','#1D4256','#FFBD89','shift-family-dashboard.jpg')}
def cards():
 for row in (root/'campaign/cards.txt').read_text().splitlines():
  if '|' not in row: k=row
  else: yield k,row.split('|')
@lru_cache(None)
def font(f,n):
 return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVu'+f+'.ttf',n)
def render(i,k,card):
 slug,name,label,main,gold,preview=catalog[k]
 fmt=i%8
 light=fmt in (1,3,4,6)
 ink,paper=('#FFFCF6',main) if not light else (main,'#FFF9EF')
 accent=gold if not light else main
 im=Image.new('RGB',(1000,1500),paper)
 d=ImageDraw.Draw(im)
 def block(t,x,y,w,h,sz,color,f='Sans',align='left'):
  for size in range(sz,23,-1):
   ft=font(f,size)
   lines=['']
   for word in t.split():
    new=(lines[-1]+' '+word).strip()
    if ft.getlength(new)>w:lines.append(word)
    else: lines[-1]=new
   text='\n'.join(lines)
   a,b,r,v=d.multiline_textbbox((0,0),text,font=ft,spacing=10,align=align)
   if r-a<=w and v-b<=h:
    dx=(w-r+a)//2 if align=='center' else 0
    d.multiline_text((x+dx-a,y+(h-v+b)//2-b),text,font=ft,fill=color,spacing=10,align=align)
    return size
  raise ValueError(t)
 mid='center' if fmt in [1,2,4,7] else 'left'
 d.rectangle((0,0,1000,17),gold)
 block(label.upper(),65,55,690,60,33,accent,'Sans-Bold')
 for j in range(3):
  d.ellipse((805+j*43,75,827+j*43,97),fill=accent if j<=i%3 else None,outline=accent,width=3)
 screenshot=fmt in [2,6]
 assert block(card[0],62,148,872,265 if screenshot else 383,95 if not screenshot else 80,ink,'Serif' if fmt%3 else 'Sans-Bold',mid)>=48
 if screenshot:
  with Image.open(root/'shop/img'/preview) as raw:
   pic=ImageOps.contain(raw.convert('RGB'),(860,475))
   im.paste(pic,((1000-pic.width)//2,430+(475-pic.height)//2))
 else:
  d.line((65,565,935,565),fill=accent,width=3)
 for j,line in enumerate(card[1:]):
  y=(924+j*110 if screenshot else 620+j*204)
  h=104 if screenshot else 172
  if fmt in [1,5]:
   d.rounded_rectangle((53,y,947,y+h),26,fill=main if light else '#FFF9EF')
   col=paper
  else:col=ink
  cy=y+h//2
  if fmt in [0,3,4]:
   d.rounded_rectangle((80,cy-25,130,cy+25),8,outline=accent,width=4)
  else:block(str(j+1).zfill(2),76,y,72,h,39,col,'Sans-Bold')
  assert block(line,173,y+4,732,h-8,42 if screenshot else 49,col,'Sans')>=30
 d.rounded_rectangle((54,1290,946,1403),55,fill=gold)
 block(('View ' if fmt%2 else 'Explore ')+name+' on Etsy',77,1290,846,113,39,main,'Sans-Bold','center')
 block('L U M I V E X A S T O R E',50,1424,900,49,23+2,ink,'Sans-Bold','center')
 out=root/f'pins/{slug}-{i}.jpg'
 im.save(out,quality=89,optimize=True,progressive=True)
 return out
if __name__=='__main__':
 import hashlib
 hashes=set()
 for i,(k,card) in enumerate(cards(),701):
  out=render(i,k,card)
  hashes.add(hashlib.sha256(out.read_bytes()).digest())
 assert len(hashes)==157
 print('157 distinct cards rendered')

