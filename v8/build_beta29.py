"""Build the WRGuide Beta 29 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta29.zip'
output = root / 'beta29-site'
digest = '028bf307a06b6a533c577ef3cf24d98c804c564da987fe6d01ec947c2b2b253e'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 29 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 29 package')
    if b'BETA 29' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta29-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 29 built in', output)


