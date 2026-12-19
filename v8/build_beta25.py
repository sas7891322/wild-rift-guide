"""Build the WRGuide Beta 25 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta25.zip'
output = root / 'beta25-site'
digest = 'dba8fe27917259970645ea28cb8436472959fa207e2405d9aab2aea7d0c4cd68'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 25 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 25 package')
    if b'BETA 25' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta25-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 25 built in', output)


