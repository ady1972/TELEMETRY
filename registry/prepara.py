"""Generate private distribution files outside the checkout."""
import hashlib
import json
from pathlib import Path
import re
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
NAME = 'GOATS-RT-Manager-Windows-V5.4.15.31.zip'


def build(config, target):
    base = config['project'].rstrip('/')
    key = config['publishable']
    if not re.fullmatch(r'https://[a-z0-9]{20}\.supabase\.co', base) or not re.fullmatch(r'sb_publishable_[A-Za-z0-9_-]+', key):
        raise ValueError('Usa Project URL e solo Publishable key.')
    if target.resolve().is_relative_to(ROOT.parent):
        raise ValueError('Scegli una cartella esterna al repository.')
    target.mkdir(parents=True, exist_ok=False)
    panel = ROOT / 'GOATS-Admin-1.6.html'
    (target / panel.name).write_text(panel.read_text(encoding='utf8').replace('__PROJECT__', base).replace('__PUBLISHABLE__', key), encoding='utf8')
    with ZipFile(ROOT.parent/'windows'/'old versions'/NAME) as src, ZipFile(target/NAME, 'x', ZIP_DEFLATED) as out:
        files = {path: src.read(path) for path in src.namelist() if path != 'SHA256SUMS.txt'}
        files['goats_project.json'] = json.dumps(dict(project=base, publishable=key)).encode()
        for path, data in files.items():
            out.writestr(path, data)
        out.writestr('SHA256SUMS.txt', ''.join(f'{hashlib.sha256(data).hexdigest()}  {path}\n' for path, data in sorted(files.items())))


if __name__ == '__main__':
    import sys
    build(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')), Path(sys.argv[2]))
