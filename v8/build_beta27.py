"""Build the WRGuide Beta 27 test site with Python 3, without dependencies."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

root = Path(__file__).resolve().parent
archive = root / 'wrguide-v8-beta27.zip'
output = root / 'beta27-site'
digest = 'd01d6991ec446154de559f323471d5506fe967ceaaa31a85662edc84e254c640'
if hashlib.sha256(archive.read_bytes()).hexdigest() != digest:
    raise SystemExit('Unexpected Beta 27 archive checksum')
with ZipFile(archive) as bundle:
    if len(bundle.namelist()) != 1455 or bundle.testzip():
        raise SystemExit('Incomplete Beta 27 package')
    if b'BETA 27' not in bundle.read('index.html') or b'noindex' not in bundle.read('vercel.json'):
        raise SystemExit('Missing beta marker or indexing protection')
    if output.exists() and any(output.iterdir()):
        raise SystemExit('Use an empty beta27-site output directory')
    bundle.extractall(output)
print('WRGuide Beta 27 built in', output)


