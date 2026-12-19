"""Build the WRGuide Beta 23 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta23.zip'
output = root / 'beta23-site'
digest = '90041b36204e49bb57a6e5e3ef45129a0d64d669d99ace692f868f80ccdbe70c'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 23 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 23 package')
    if b'BETA 23' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta23-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 23 built in', output)


