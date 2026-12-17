"""Public inventory only. USB permissions and update policy are independent."""
import base64
import re
import requests
from goats_firmware_catalog import verify_catalog, MAX_CATALOG_BYTES

BASELINE = [
    "GUITION_43/RC3.1",
    "GUITION_43/RC3.2",
    "GUITION_43/RC3",
    "RLCD_MONO_42/RC3.8-PitWall",
    "RLCD_MONO_42/RC3.1",
    "RLCD_MONO_42/RC3.2",
    "RLCD_MONO_42/RC3.3",
    "RLCD_MONO_42/RC3.6",
    "RLCD_MONO_42/RC3"
]

def filter_rows(selected, packages, get_json, models, version):
    from goats_firmware_usb import MODELS
    data = get_json('/contents/firmware_visible.json', {'ref': 'main'})
    import json
    config = json.loads(base64.b64decode(data['content']))
    if not isinstance(config, dict) or set(config) - {'_hiddenSigned'} != set(models):
        raise ValueError('Configurazione firmware incompleta')
    hidden = config.get('_hiddenSigned', BASELINE)
    if not isinstance(hidden, list) or not all(isinstance(k, str) for k in hidden):
        raise ValueError('Filtro non valido')
    for model in models:
        if not isinstance(config[model], list) or not all(
                isinstance(v, str) and re.fullmatch(version, v) for v in config[model]):
            raise ValueError('Versioni non valide')
    files = {n['path'] for n in packages['tree'] if n.get('type') == 'blob'}
    result = {}
    for key, row in selected.items():
        model, v, channel = key
        if v in config[model]:
            result[key] = row
            continue
        if model + '/' + v in hidden:
            continue
        stem = f'signed-v4/{model}/{channel}/GOATS-{model}-{v}'
        if stem+'.bin' not in files or stem+'.catalog.json' not in files:
            continue
        sha = packages['sha']
        if not re.fullmatch('[a-f0-9]{40}', sha):
            raise ValueError()
        url = f'https://raw.githubusercontent.com/ady1972/TELEMETRY/{sha}/{stem}.catalog.json'
        response = requests.get(url, timeout=(4,12), allow_redirects=False)
        if response.status_code != 200 or len(response.content) > MAX_CATALOG_BYTES:
            raise ValueError()
        entry = verify_catalog(response.content, model, MODELS[model][1], v.partition('-')[0], channel)
        if entry['version'] != v:
            raise ValueError()
        result[key] = row
    return result
