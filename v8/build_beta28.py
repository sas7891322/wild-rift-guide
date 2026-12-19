"""Build the WRGuide Beta 28 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta28.zip'
output = root / 'beta28-site'
digest = '59c41858e46ef0159d97b08864f8c971d7cd762baeec8cc5088ff418d0c1d517'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 28 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 28 package')
    if b'BETA 28' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta28-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 28 built in', output)


