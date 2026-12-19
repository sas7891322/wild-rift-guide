"""Build the WRGuide Beta 26 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta26.zip'
output = root / 'beta26-site'
digest = 'fa64eff06668d65cb8165dfc108abd8d0f690bb508517b7be7268272fc7793d8'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 26 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 26 package')
    if b'BETA 26' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta26-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 26 built in', output)


