"""Build the WRGuide Beta 22 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta22.zip'
output = root / 'beta22-site'
digest = 'a26f52174900aa64f728b8465a7de4c35d7ab41653e6fca508ac6031d7bceda2'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 22 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 22 package')
    if b'BETA 22' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta22-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 22 built in', output)


