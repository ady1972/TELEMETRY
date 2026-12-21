"""Verify the complete release inventory and produce a reproducible ZIP."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

root = Path(__file__).resolve().parents[2]
source = root / 'windows/old versions/v5.4.15.32-burst4'
names = []
for line in (source / 'SHA256SUMS.txt').read_text().splitlines():
    digest, name = line.split('  ', 1)
    assert sha256((source/name).read_bytes()).hexdigest() == digest, name
    names.append(name)
output = root / 'windows/old versions/GOATS-RT-Manager-Windows-V5.4.15.32.zip'
with ZipFile(output, 'w', compression=ZIP_DEFLATED) as archive:
    for name in sorted(names + ['SHA256SUMS.txt']):
        info = ZipInfo('GOATS_RT_Manager_V5.4.15.32/' + name, date_time=(2026, 12, 16, 0, 0, 0))
        info.compress_type = ZIP_DEFLATED
        info.external_attr = 0o100644 << 16
        archive.writestr(info, (source/name).read_bytes())
output.with_suffix('.zip.sha256').write_text(sha256(output.read_bytes()).hexdigest()+'  '+output.name+'\n')
print(output)
