"""Build the WRGuide Beta 37 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-a1.zip'
output = root / 'a1-site'
digest = 'fe6554a8442d8ab51871715b3c477ba2f0a5c5be4c2cb1edce8af62cc090e99f'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 37 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1463 or bundle.testzip():
        raise SystemExit('Incomplete Beta 37 package')
    if b'BETA 37' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty a1-site output directory')
    bundle.extractall(output)




# RC1.9: reproducible data/UI overlay against the checksum-verified original A1 archive.
# Only v8 preview files are changed; preserve original app authentication and security config.
import base64, gzip, zlib, json, re
parts=sorted((root/'rc19').glob('patchset.part*'))
if len(parts)!=6:
    raise SystemExit('Incomplete RC1.9 patch parts')
delta=b''.join(x.read_bytes() for x in parts)
if hashlib.sha256(delta).hexdigest()!='5a5c41cc3885c27d996ff9fee4e0e6d2f1e6dca008236543f5e530c8c1742f07':
    raise SystemExit('Unexpected RC1.9 patch digest')
patches=json.loads(gzip.decompress(delta))
if len(patches)!=1003:
    raise SystemExit('Unexpected patch count')
for relative,prior_sha,expected_sha,compressed in patches:
    target=(output/relative).resolve()
    if not target.is_relative_to(output.resolve()) or relative in {'app.js','ad-preview.js','vercel.json','robots.txt'}:
        raise SystemExit('Unsafe patch path')
    before=target.read_bytes() if target.exists() else b''
    if prior_sha is not None:
        if hashlib.sha256(before).hexdigest()!=prior_sha:
            raise SystemExit('Wrong patch base: '+relative)
        d=zlib.decompressobj(zdict=before[-32768:])
        data=d.decompress(base64.b64decode(compressed))+d.flush()
    else:
        if target.exists():
            raise SystemExit('Unexpected pre-existing patch file')
        data=zlib.decompress(base64.b64decode(compressed))
    if hashlib.sha256(data).hexdigest()!=expected_sha:
        raise SystemExit('Wrong patch output: '+relative)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_bytes(data)
app=output/'app.js'
original=app.read_text()
test_config=re.search(r'const account11=\(\(\)=>\{\s*const config=(\{[^\n]+\})',original)
if not test_config:
    raise SystemExit('Missing A1 Auth configuration')
cfg=json.loads(test_config.group(1))
if cfg.get('url')!='https://zpxdapfahllixloccwtd.supabase.co' or not cfg.get('key','').startswith('sb_publishable_'):
    raise SystemExit('RC1.9 must use independent preview publishable key')
# Keep the player source reviewable in Git. Patch no longer needs to be regenerated for future UI edits.
for source,dest in [('players-client.js','players-rc19.js'),('players-client.css','players-rc19.css'),('players-page.html','pages/players.html')]:
    src=root/'rc19'/source
    if not src.is_file():
        raise SystemExit('Missing readable RC1.9 source '+source)
    (output/dest).write_bytes(src.read_bytes())
player=output/'players-rc19.js'
if player.read_text().count('__RC19_AUTH_CONFIG__')!=1:
    raise SystemExit('Unexpected player client template')
player.write_text(player.read_text().replace('__RC19_AUTH_CONFIG__',json.dumps(cfg)))
# Preserve all established A1 login, favorites, premium and ad behaviors.
oldlink='<a href="/pages/changelog.html">本站更新 <b>Beta 37</b> ›</a></div>'
newlink='<a href="/pages/changelog.html">本站更新 <b>RC1.9</b> ›</a><a href="/pages/players.html">玩家找隊友 ›</a></div>'
account='<div class="accountActions"></div><div class="authStage"></div>'
if original.count(oldlink)!=1 or original.count(account)!=1:
    raise SystemExit('Unexpected A1 navigation')
app.write_text(original.replace('7.3h','7.3i').replace(oldlink,newlink).replace(account,account+'<a class="toolLink" href="/pages/players.html">玩家找隊友 ›</a>'))
for f in output.rglob('*.html'):
    html=f.read_text()
    newer=html.replace('/app.js?v=37a1"','/app.js?v=37a1-rc19"').replace('8.0　BETA 37','8.0　RC1.9')
    if newer!=html: f.write_text(newer)
print('RC1.9 synchronized preview patch',len(patches))

import json,re
p=output
rev={}
for h in json.loads((p/'catalog.json').read_text()):
 i=h['id']
 paths=[p/'rift'/f'{i}-{k}.json' for k in h['roles']]+[p/m/f'{i}.json' for m in ['standard','augment']]
 rev[i]=hashlib.sha256(json.dumps([h]+[json.loads(f.read_text()) for f in paths if f.exists()],sort_keys=True).encode()).hexdigest()[:16]
f=p/'app.js'
# RC1.1: only the fixed HTTPS preview origin may use the independent test Auth project.
# Retain the original, checksum-verified A1 bundle and existing data.
js = f.read_text()
old_gate = "const enabled=config && location.hostname==='wrguide-v8-development.vercel.app'"
new_gate = "const enabled=config && location.origin==='https://wild-rift-guide-git-v8-development-zk98.vercel.app'"
if js.count(old_gate) != 1 or 'https://zpxdapfahllixloccwtd.supabase.co' not in js:
    raise SystemExit('Unexpected preview membership configuration')
js = js.replace(old_gate, new_gate, 1)
js = re.sub(r'^const revisions30=.*$', 'const revisions30='+json.dumps(rev), js, flags=re.M)
f.write_text(js)
print('RC1.1 membership origin check passed')

# RC1.4: the independent static article/share pages use the same test Auth origin.
ad_script=p/'ad-preview.js'
ad_js=ad_script.read_text()
if ad_js.count(old_gate) != 1 or 'https://zpxdapfahllixloccwtd.supabase.co' not in ad_js:
    raise SystemExit('Unexpected static-page preview membership configuration')
ad_script.write_text(ad_js.replace(old_gate, new_gate, 1))
# Change only the resource version to invalidate cached copies of the old gate.
ad_refs=0
for html_file in p.rglob('*.html'):
    html=html_file.read_text()
    updated=html.replace('/ad-preview.js?v=37a1"', '/ad-preview.js?v=37a1-rc14"')
    if updated != html:
        html_file.write_text(updated)
        ad_refs+=1
if ad_refs == 0:
    raise SystemExit('No static-page ad preview script references found')
print('RC1.4 static-page membership origin check passed',ad_refs)


from urllib.parse import urljoin,urlsplit,unquote
def require(ok,message):
 if not ok:raise SystemExit(message)
for cfg in [root/'vercel.json',p/'vercel.json']:
 require(any(x['source']=='/(.*)' and any(h['key'].lower()=='x-robots-tag' and 'noindex' in h['value'] for h in x['headers']) for x in json.loads(cfg.read_text())['headers']),str(cfg))
require('Disallow: /' in (p/'robots.txt').read_text().splitlines(),'robots.txt')
heroes=json.loads((p/'catalog.json').read_text())
require(len(heroes)==len(rev)==144,'Hero count')
paths=[]
for h in heroes:
 require(h['roles'] and set(h['roles'])==set(h['legacy']),h['id'])
 paths.extend(['rift/'+h['id']+'-'+k+'.json' for k in h['roles']]+[m+'/'+h['id']+'.json' for m in ['standard','augment']])
 require((p/h['pic']).is_file(),h['pic'])
require(len(paths)==493,'Guide count')
for key in paths:require(json.loads((p/key).read_text()),key)
pages=list(p.rglob('*.html'))
for page in pages:
 html=page.read_text()
 for v in re.findall(r'(?:src|href)="([^"]+)"',html):
  target=urlsplit(urljoin('https://local/'+page.relative_to(p).as_posix(),v))
  if target.hostname=='local':
   dest=p/unquote(target.path).lstrip('/')
   require((dest/'index.html' if dest.is_dir() else dest).is_file(),str(page)+' -> '+v)
 require('pagead2.googlesyndication.com/pagead/js/adsbygoogle.js' not in html,str(page))
print('RC1.9 checks passed',len(pages),len(paths))
require(not (p/'ads.txt').exists() and not (p/'sitemap.xml').exists(),'Preview must not publish production index/ads')
require('location.origin==='+repr('https://wild-rift-guide-git-v8-development-zk98.vercel.app') in (p/'app.js').read_text(),'Preview Auth gate')
require(all('noindex' in x.read_text() for x in pages),'missing noindex')


