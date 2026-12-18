"""Run python v8/audit.py after building the isolated preview."""
import json,base64,io
from pathlib import Path
from urllib.parse import urlsplit,urljoin,parse_qs
from lxml import html
from PIL import Image
src=Path(__file__).resolve().parents[1]
out=src.parent/'beta12-1-site'
def read(f):return json.loads(f.read_text())
cat=read(out/'catalog.json')
book=read(out/'book.json')
conf=read(out/'vercel.json')
legacy={k for h in cat for k in h['legacy'].values()}
ids={h['id'] for h in cat}
share={'/share/heroes/'+k+'.html' for k in legacy}|{'/share/aram/'+k+'.html' for k in ids}
assert len(share)==349
share.update('/share/augment/'+k+'.html' for k in ids)
assert len(share)==493 and not conf['rewrites']
for url in share:
 d=html.parse(str(out/url[1:]))
 for prop in ['title','description','image','url']:
  meta=d.xpath('//meta[@property=$key]/@content',key='og:'+prop)
  assert len(meta)==1 and meta[0]
  if prop=='url':assert urlsplit(meta[0]).path==url
  if prop=='image':assert (out/urlsplit(meta[0]).path[1:]).is_file()
assert all((out/urlsplit(r['destination']).path.lstrip('/')).is_file() for r in conf['redirects'])
assert any(h['key']=='X-Robots-Tag' and 'noindex' in h['value'] for h in conf['headers'][0]['headers'])
assert 'Disallow: /' in (out/'robots.txt').read_text()
assert not (out/'ads.txt').exists()
links=set();docs=list(out.rglob('*.html'))
for f in docs:
 d=html.parse(str(f))
 assert not d.xpath('//a[not(@href)]|//iframe|//ins|//script[starts-with(@src,"http")]'),f
 assert d.xpath('//meta[@name="robots" and contains(@content,"noindex")]'),f
 for link in d.xpath('//a/@href|//img/@src|//script/@src|//link[not(@rel="canonical")]/@href'):
  u=urlsplit(urljoin('/'+str(f.relative_to(out)),link))
  if u.scheme or u.netloc:continue
  path=out/u.path.lstrip('/')
  assert u.path in share or (path/'index.html' if path.is_dir() else path).is_file(),(f,link)
  if u.fragment:assert html.parse(str(path)).xpath('//*[@id=$id]',id=u.fragment),(f,link)
  q=parse_qs(u.query)
  if 'hero' in q:assert q['hero'][0] in ids|legacy,link
  if 'id' in q:assert q['id'][0] in ids,link
  links.add(u.geturl())
print('HTML',len(docs),'local targets',len(links),'share',len(share))
images=set();missing=set();total=0
for f in (out/'assets/images').rglob('*'):
 if f.is_file() and f.suffix!='.svg':
  with Image.open(f) as im:im.load()
  total+=1
for x in book.values():
 if x.get('icon'):assert (out/x['icon']).is_file()
 else:assert x['group']=='增幅裝置'
for folder in ['rift','standard','augment']:
 files=list((out/folder).glob('*.json'))
 plans=0
 for f in files:
  d=read(f)
  assert d['summary'] and d['runes'] and d['spells']
  for p in d.get('plans',[d]):
   assert len(p['items'])==5 and all(k in book for k in p['items'])
   plans+=1
  if folder=='rift':
   assert len(d['abilities'])==5 and d['skillSequence'] and d['combos'] and d['matchups']
   for a in d['abilities']:
    if not a['icon']:missing.add(a['title']);continue
    if a['icon'] not in images:
     with Image.open(io.BytesIO(base64.b64decode(a['icon'].split(',')[1]))) as im:im.load()
     images.add(a['icon'])
 print(folder,len(files),'builds',plans)
print('raster files',total,'unique inline icons',len(images),'fallback',sorted(missing))
assert not missing,missing
archive='assets/data/logic-review-7.3f-v127.json'
assert (src/archive).read_bytes()==(out/archive).read_bytes()
# Read-only comparison with the source tree. Do not publish production files.
import re
from lxml import etree
old=read(src/'assets/data/heroes.json')['heroCatalog']
expected={h['id']:{r['roleId']:r['detailHeroId'] for r in h['roles'] if r.get('detailHeroId')} for h in old}
assert expected=={h['id']:h['legacy'] for h in cat}
assert len(expected)==144 and sum(map(len,expected.values()))==205
print('member hero IDs',len(expected),'role mappings',sum(map(len,expected.values())))
sourceConf=read(src/'vercel.json')
assert all(any(t['source']==r['source'] and t['destination']==r['destination'] and not t['permanent'] for t in conf['redirects']) for r in sourceConf['redirects'])
assert any(r['source']=='/pages/heroes.html' and r.get('has') for r in sourceConf['headers'])
robots=(src/'robots.txt').read_text()
sourceUrls=set()
for name in ['sitemap.xml','sitemap-editorial.xml']:
 assert 'https://www.wrguide.com/'+name in robots
 urls=etree.parse(str(src/name)).xpath('//*[local-name()="loc"]/text()')
 for url in urls:
  assert urlsplit(url).netloc=='www.wrguide.com'
  path=out/urlsplit(url).path.lstrip('/')
  d=html.parse(str(path/'index.html' if path.is_dir() else path))
  assert d.xpath('//link[@rel="canonical"]/@href')==[url],url
 sourceUrls.update(urls)
assert len(sourceUrls)==37
verify=list(src.glob('google*.html'))
assert verify and all(f.name in f.read_text() and not (out/f.name).exists() for f in verify)
publisher=re.search(r'pub-\d+', (src/'ads.txt').read_text()).group()
assert 'ca-'+publisher in (src/'index.html').read_text()
for f in docs+list(out.rglob('*.js')):
 content=f.read_text()
 if f==out/"app.js":
  import os
  ref=os.environ.get("WR_TEST_REF","")
  if ref:
   assert re.fullmatch("[a-z0-9]{20}",ref) and ref not in (src/"assets/js/supabase-config.js").read_text()
   content=content.replace("https://"+ref+".supabase.co","")
 assert all(s not in content for s in [publisher,'pagead2.googlesyndication.com','adsbygoogle.js','supabase.co','googletagmanager.com']),f
assert not (out/'pages/auth-callback.html').exists()
print('canonical',len(sourceUrls),'source redirects',len(sourceConf['redirects']),'verification files',len(verify),'preview isolated')
# Match article structure, text and section anchors, in reading order.
def sections(path):
 d=html.parse(str(path),html.HTMLParser(encoding='utf-8'))
 return [(e.tag,e.get('id'),''.join(e.text_content().split())) for e in d.xpath('//article//*[self::h2 or self::h3 or self::li or self::p]')]
stories={p.name for p in (src/'articles').glob('*.html')}-{'index.html'}
assert stories=={p.name for p in (out/'articles').glob('*.html')}-{'index.html'}
nodes=0
for name in stories:
 original=sections(src/'articles'/name)
 assert original and original==sections(out/'articles'/name),name
 nodes+=len(original)
print('article parity',len(stories),nodes)
