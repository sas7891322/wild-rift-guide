"""Build the WRGuide Beta 35 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta35.zip'
output = root / 'beta35-site'
digest = 'd7ebd5847ff172d3bd04c791b8875742b2faf7f8de0c4511f361e40f125f2ce2'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 35 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 35 package')
    if b'BETA 35' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta35-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 35 built in', output)



import json,re
p=output
rev={}
for h in json.loads((p/'catalog.json').read_text()):
 i=h['id']
 paths=[p/'rift'/f'{i}-{k}.json' for k in h['roles']]+[p/m/f'{i}.json' for m in ['standard','augment']]
 rev[i]=hashlib.sha256(json.dumps([h]+[json.loads(f.read_text()) for f in paths if f.exists()],sort_keys=True).encode()).hexdigest()[:16]
f=p/'app.js'
f.write_text(re.sub(r'^const revisions30=.*$', 'const revisions30='+json.dumps(rev), f.read_text(),flags=re.M))
