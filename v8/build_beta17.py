"""Build the WRGuide Beta 17 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta17.zip'
output = root / 'beta17-site'
digest = '1e70bfbf3fdc4bb3bb23ccae00dfb0b7e2712f30c1f426e1cf1246b66210912e'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 17 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1454 or bundle.testzip():
        raise SystemExit('Incomplete Beta 17 package')
    if b'BETA 17' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta17-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 17 built in', output)
