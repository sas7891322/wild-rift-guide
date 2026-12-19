"""Build the WRGuide Beta 24 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta24.zip'
output = root / 'beta24-site'
digest = '6d67dc08cd61c11362fd7f8afebf92209a8320acea6fb5f462f022d8c2f11a6c'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 24 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 24 package')
    if b'BETA 24' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta24-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 24 built in', output)


