"""Build the WRGuide Beta 19 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta19.zip'
output = root / 'beta19-site'
digest = 'a5ca31dad8ab953e1519122dfb93b2bd3ab3543d235a781aca46499ef4cb12ce'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 19 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 19 package')
    if b'BETA 19' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta19-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 19 built in', output)

