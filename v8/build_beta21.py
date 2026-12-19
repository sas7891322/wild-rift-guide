"""Build the WRGuide Beta 21 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta21.zip'
output = root / 'beta21-site'
digest = '122a82e91bd48a6813b6e8ee815a00a08b692d90bbcc265963538bba3c7f34cc'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 21 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 21 package')
    if b'BETA 21' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta21-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 21 built in', output)


