"""Build the WRGuide Beta 18 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta18.zip'
output = root / 'beta18-site'
digest = '43eeae2b20e9d9f6399aa4fb4c5b2f52cd12992f5ca990c8edc9be4b5a4db87c'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 18 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1454 or bundle.testzip():
        raise SystemExit('Incomplete Beta 18 package')
    if b'BETA 18' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta18-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 18 built in', output)

