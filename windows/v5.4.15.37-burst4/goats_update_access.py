"""Fail-closed update policy using only the existing Supabase endpoints."""
from dataclasses import dataclass
import re
from uuid import UUID

import requests
from goats_device_identity import Identity


@dataclass(frozen=True, repr=False)
class Access:
    base: str
    key: str
    session: tuple
    identity: Identity | None = None

    @classmethod
    def from_dict(cls, data):
        try:
            session = tuple(data['session'])
            if (len(session) != 3 or not all(isinstance(s, str) and s for s in session)
                    or len(session[0]) > 12000 or str(UUID(session[1])) != session[1]
                    or not re.fullmatch(r'https://[a-z0-9]{20}\.supabase\.co', data['base'])
                    or not re.fullmatch(r'sb_publishable_[a-zA-Z0-9_-]+', data['key'])):
                raise ValueError()
            identity = Identity(**data['identity']) if data.get('identity') else None
            return cls(data['base'], data['key'], session, identity)
        except (KeyError, TypeError, ValueError, AttributeError) as exc:
            raise ValueError('Accedi di nuovo e ripeti l’identificazione USB.') from exc

    def to_dict(self):
        return dict(base=self.base, key=self.key, session=list(self.session),
                    identity=self.identity.to_dict() if self.identity else None)


def validate_owned_row(rows, uid, identity):
    if identity is None or identity.serial is None:
        raise ValueError('Seriale commerciale assente. Sincronizza il dispositivo prima di aggiornarlo.')
    if not isinstance(rows, list) or len(rows) != 1 or not isinstance(rows[0], dict):
        raise ValueError('Il dispositivo collegato non risulta associato univocamente al tuo account.')
    row = rows[0]
    if any(row.get(field) != value for field, value in (
            ('owner_id', uid), ('serial', identity.serial), ('mac', identity.mac), ('model', identity.model))):
        raise ValueError('Seriale, MAC, modello o proprietario non corrispondono al dispositivo collegato.')
    if row.get('firmware_enabled') is not True:
        raise ValueError('Aggiornamenti firmware disabilitati per questo LapTimer.')
    return row


def require_owned_device(access):
    if not isinstance(access, Access) or access.identity is None or access.identity.serial is None:
        raise ValueError('Login e identità USB completa richiesti per gli aggiornamenti.')
    # Validate even programmatically constructed contexts, not just stdin JSON.
    access = Access.from_dict(access.to_dict())
    headers = {'apikey': access.key, 'Authorization': 'Bearer ' + access.session[0]}
    try:
        user = requests.get(access.base + '/auth/v1/user', headers=headers,
                            timeout=(4, 8), allow_redirects=False)
        if user.status_code != 200 or user.json().get('id') != access.session[1]:
            raise ValueError('Sessione scaduta. Accedi di nuovo.')
        response = requests.get(access.base + '/rest/v1/goats_rlcd', headers=headers,
            params={'select': 'serial,mac,model,owner_id,firmware_enabled',
                    'serial': 'eq.' + access.identity.serial, 'mac': 'eq.' + access.identity.mac,
                    'owner_id': 'eq.' + access.session[1], 'limit': '2'},
            timeout=(4, 8), allow_redirects=False)
        if response.status_code != 200:
            raise ValueError('Registro non disponibile. Nessun aggiornamento autorizzato.')
        return validate_owned_row(response.json(), access.session[1], access.identity)
    except (requests.RequestException, TypeError, AttributeError) as exc:
        raise ValueError('Permesso non verificabile. Controlla la rete e accedi di nuovo.') from exc
