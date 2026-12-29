"""Verify sources and preserve the public GOATS project configuration in the ZIP."""
from hashlib import sha256
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[2]
source = root / 'windows/v5.4.15.39-burst4'
output = root / 'windows/GOATS-RT-Manager-Windows-V5.4.15.39.zip'
prefix = 'GOATS_RT_Manager_V5.4.15.39/'
expected = output.with_suffix('.zip.sha256').read_text().split()[0]
assert sha256(output.read_bytes()).hexdigest() == expected, 'Existing distribution checksum'
# The distributed configuration is public, but intentionally absent from the source folder.
with ZipFile(output) as previous:
    project = previous.read(prefix + 'goats_project.json')
config = json.loads(project)
assert set(config) == {'project', 'publishable'}, 'Public project fields only'
assert re.fullmatch(r'https://[a-z0-9]{20}\.supabase\.co', config['project'])
assert re.fullmatch(r'sb_publishable_[A-Za-z0-9_-]+', config['publishable'])
files = {}
for line in (source / 'SHA256SUMS.txt').read_text().splitlines():
    digest, name = line.split('  ', 1)
    files[name] = (source/name).read_bytes()
    assert sha256(files[name]).hexdigest() == digest, name
files['goats_project.json'] = project
files['SHA256SUMS.txt'] = ''.join(sha256(data).hexdigest() + '  ' + name + '\n'
                               for name, data in sorted(files.items())).encode()
with ZipFile(output, 'w', compression=ZIP_DEFLATED) as archive:
    for name, data in sorted(files.items()):
        info = ZipInfo(prefix + name, date_time=(2026, 12, 16, 0, 0, 0))
        info.compress_type = ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        archive.writestr(info, data)
output.with_suffix('.zip.sha256').write_text(sha256(output.read_bytes()).hexdigest()+'  '+output.name+'\n')
print(output)
