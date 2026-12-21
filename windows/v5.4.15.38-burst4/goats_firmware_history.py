"""Local, account/device-scoped firmware receipts. Contains no login credentials."""
from datetime import datetime, timezone
from hashlib import sha256
import json
from PySide6.QtCore import QSettings

from goats_device_identity import Identity
from goats_firmware_catalog import channel_for_version, version_number


def release_number(version):
    value = version_number(version.partition('-')[0])
    return value + (0,) * (3 - len(value))


def owned_devices(rows, uid):
    devices = {}
    for row in rows:
        if row.get('owner_id') != uid or row.get('firmware_enabled') is not True:
            continue
        try:
            identity = Identity(row['model'], row['mac'], row['serial'], row['category'])
            if not identity.serial:
                continue
        except (KeyError, ValueError, TypeError):
            continue
        # Same ownership policy as the USB page, including duplicate rejection.
        from goats_update_access import validate_owned_row
        candidates = [r for r in rows if r.get('mac') == identity.mac or r.get('serial') == identity.serial]
        try:
            validate_owned_row(candidates, uid, identity)
        except ValueError:
            continue
        devices[identity.mac] = identity
    return list(devices.values())


class History:
    def __init__(self, settings):
        self.settings = settings

    def key(self, project, uid):
        return 'firmware-v1/' + sha256((project + '\n' + uid).encode()).hexdigest()

    def rows(self, project, uid):
        try:
            rows = json.loads(self.settings.value(self.key(project, uid), '[]'))
            if not isinstance(rows, list) or not all(isinstance(r, dict) for r in rows):
                raise ValueError()
            return rows
        except (TypeError, ValueError) as exc:
            raise ValueError('Storico firmware locale non leggibile. Nessuna ricevuta è stata sostituita.') from exc

    def record(self, project, uid, identity, version, digest, state):
        if state not in ('downloaded', 'installed') or identity.serial is None:
            raise ValueError('Ricevuta firmware non valida.')
        channel = channel_for_version(version, identity.firmware_model)
        rows = self.rows(project, uid)
        receipt = dict(mac=identity.mac, serial=identity.serial, model=identity.firmware_model,
                       channel=channel, version=version, sha256=digest, state=state,
                       at=datetime.now(timezone.utc).isoformat(timespec='seconds'))
        same = lambda r: all(r.get(k) == receipt[k] for k in ('mac', 'model', 'channel', 'version', 'sha256', 'state'))
        rows = [r for r in rows if not same(r)] + [receipt]
        self.settings.setValue(self.key(project, uid), json.dumps(rows, ensure_ascii=False))
        self.settings.sync()
        if self.settings.status() != QSettings.Status.NoError:
            raise ValueError('Impossibile salvare lo storico firmware su questo PC.')

    def needs_update(self, project, uid, identity, entry):
        for row in reversed(self.rows(project, uid)):
            if (row.get('mac') != identity.mac or row.get('model') != identity.firmware_model
                    or row.get('channel') != entry['channel'] or row.get('state') != 'installed'):
                continue
            try:
                installed, available = release_number(row['version']), release_number(entry['version'])
            except (ValueError, KeyError, TypeError):
                continue
            return not (installed > available or (installed == available and row.get('sha256') == entry['sha256']))
        return True
