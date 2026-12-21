"""Public firmware inventory. Metadata only; does not authorize or install images."""
from goats_visibility import filter_rows
from goats_firmware_catalog import channel_for_version
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
import re

import requests

API = 'https://api.github.com/repos/ady1972/TELEMETRY'
MODELS = {'GUITION_43': 'Guition 4.3', 'RLCD_MONO_42': 'RLCD 4.2 monocromatico',
          'OSPTEK_TOUCH_42': 'Osptek RLCD 4.2 touch a colori'}
VERSION = r'(?:RC[1-9][0-9]*(?:\.[0-9]+){0,2}(?:-PitWall)?|1\.[01]\.[0-9]+|0\.0\.[0-9]+)'
PACKAGE = re.compile(r'(?:signed-v([0-9]+)/([^/]+)/(standard|pitwall|pinout-v2|n16r8)/)?GOATS-('
                     + '|'.join(MODELS) + r')-(' + VERSION + r')\.bin')


def get_json(path, params=None):
    try:
        response = requests.get(API + path, params=params,
            headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'GOATS-RT-Manager'},
            timeout=(4, 12), allow_redirects=False)
        if response.status_code in (403, 429):
            raise ValueError('Limite richieste GitHub raggiunto. Riprova più tardi.')
        if response.status_code != 200 or len(response.content) > 8 * 1024 * 1024:
            raise ValueError('Elenco firmware GitHub non disponibile.')
        return response.json()
    except (requests.RequestException, requests.exceptions.JSONDecodeError) as exc:
        raise ValueError('Connessione a GitHub non disponibile.') from exc


def candidates(branch, tree):
    if not isinstance(tree, dict) or tree.get('truncated') or not isinstance(tree.get('tree'), list):
        raise ValueError('Elenco firmware incompleto: riprova più tardi.')
    rows = []
    for node in tree['tree']:
        if node.get('type') != 'blob':
            continue
        path = node.get('path', '')
        model = version = None
        rank = 0
        if branch == 'rc3-usb-packages':
            match = PACKAGE.fullmatch(path)
            if match:
                generation, declared_model, declared_channel, model, version = match.groups()
                try:
                    channel = channel_for_version(version, model)
                except ValueError:
                    continue
                if generation and (declared_model != model or declared_channel != channel):
                    continue
                rank = 100 + int(generation or 0)
        elif branch == 'main':
            match = re.fullmatch(r'firmware/(?:guition-43|rlcd-42)/usb/GOATS-('
                + '|'.join(MODELS) + ')-(' + VERSION + r')\.bin', path)
            if match:
                model, version = match.groups()
                rank = 200
            else:
                match = re.fullmatch(r'firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V([0-9]{3})/download/[^/]+\.factory\.bin', path)
                if match:
                    model = 'OSPTEK_TOUCH_42'
                    version = '1.0.0' if match[1] == '100' else '0.0.' + str(int(match[1]))
                else:
                    match = re.fullmatch(r'firmware/rlcd-42/GOATS_RLCD_(RC[0-9]+(?:_[0-9]+){1,2})(_PITWALL)?/download/[^/]+\.factory\.bin', path)
                    if match and not path.endswith('_2.factory.bin'):
                        model, version = 'RLCD_MONO_42', match[1].replace('_', '.') + ('-PitWall' if match[2] else '')
        if branch == 'main' and model is None:
            match = re.fullmatch(r'windows/v[0-9.]+-burst4/firmware/GOATS-('
                + '|'.join(MODELS) + ')-(' + VERSION + r')\.bin', path)
            if match:
                model, version = match.groups()
                rank = 50
        if model and re.fullmatch('[0-9a-f]{40,64}', node.get('sha', '')):
            try:
                channel = channel_for_version(version, model)
            except ValueError:
                continue
            rows.append(dict(model=model, version=version,
                channel=channel,
                branch=branch, path=path, blob=node['sha'], rank=rank))
    return rows


def identity(row):
    return row['model'], row['version'], row['channel']


def cache_key(row):
    return row['branch'], row['path'], row['blob']


def valid_date(value):
    try:
        return isinstance(value, str) and value.endswith('Z') and datetime.fromisoformat(value[:-1] + '+00:00') is not None
    except ValueError:
        return False


def order(row):
    number = row['version'].partition('-')[0].removeprefix('RC')
    parts = tuple(map(int, number.split('.')))
    date = row.get('published_at')
    timestamp = datetime.fromisoformat(date[:-1] + '+00:00').timestamp() if valid_date(date) else 0
    return row['model'], -timestamp, tuple(-n for n in (parts + (0,) * (3-len(parts)))), row['channel']


def fetch_inventory(cached=(), cancelled=lambda: False):
    previous = {cache_key(r): r.get('published_at') for r in cached if isinstance(r, dict)
                and all(k in r for k in ('branch','path','blob')) and valid_date(r.get('published_at'))}
    selected = {}
    for branch in ('rc3-usb-packages', 'main'):
        if cancelled():
            return [], ''
        tree = get_json('/git/trees/' + branch, {'recursive': '1'})
        if branch == 'rc3-usb-packages':
            packages = tree
        for row in candidates(branch, tree):
            key = identity(row)
            if key not in selected or row['rank'] > selected[key]['rank']:
                selected[key] = row
    try:
        selected = filter_rows(selected, packages, get_json, MODELS, VERSION)
    except (ValueError, KeyError, TypeError, requests.RequestException):
        return None, 'Filtro o catalogo GitHub non disponibile o non valido.'
    errors = []
    def dated(row):
        row = dict(row)
        date = previous.get(cache_key(row))
        if not date and not cancelled():
            try:
                commits = get_json('/commits', {'sha': row['branch'], 'path': row['path'], 'per_page': '1'})
                if not isinstance(commits, list) or not commits:
                    raise ValueError('Data pubblicazione non disponibile.')
                date = commits[0]['commit']['committer']['date']
                if not valid_date(date):
                    raise ValueError('Data pubblicazione non disponibile.')
            except (ValueError, KeyError, TypeError):
                date = None
        row['published_at'] = date
        return row
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = list(pool.map(dated, selected.values()))
    if any(not r['published_at'] for r in rows):
        errors.append('Alcune date non sono disponibili: GitHub potrebbe limitare le richieste. Riprova più tardi.')
    return sorted(rows, key=order), ' '.join(errors)
