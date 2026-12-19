"""Build the WRGuide Beta 20 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta20.zip'
output = root / 'beta20-site'
digest = '7db5f83d0fd1108c22285b68478d516f861a19ad253a15ebd1c9d32cebf88114'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 20 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 20 package')
    if b'BETA 20' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta20-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 20 built in', output)


