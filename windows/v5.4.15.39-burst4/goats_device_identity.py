"""Commercial USB identity shared by registration and firmware updates."""
from dataclasses import asdict, dataclass
import re

MODELS = {'R42': 'RLCD_MONO_42', 'G43': 'GUITION_43', 'T42': 'OSPTEK_TOUCH_42'}
CATEGORIES = ('DEV', 'BETA', 'PRODUCTION')


@dataclass(frozen=True)
class Identity:
    model: str
    mac: str
    serial: str | None
    category: str | None

    def __post_init__(self):
        if self.model not in MODELS or not re.fullmatch('[0-9A-F]{12}', self.mac or '') or self.mac in ('0'*12, 'F'*12):
            raise ValueError('Modello o MAC USB non valido.')
        if self.serial is None and self.category is None:
            return
        if (not re.fullmatch('GOATS-' + self.model + '-[0-9]{6}', self.serial or '')
                or self.serial.endswith('-000000') or self.category not in CATEGORIES):
            raise ValueError('Seriale o categoria USB non validi.')

    @property
    def firmware_model(self):
        return MODELS[self.model]

    def to_dict(self):
        return asdict(self)


def exchange(link, command):
    link.write((command + '\n').encode('ascii'))
    line = link.readline(128).decode('ascii', errors='replace').strip()
    if line == 'GID_ERR MENU':
        raise RuntimeError('Apri Info dispositivo sul LapTimer, a sessione ferma, per consentire la scrittura.')
    if line.startswith('GID_ERR'):
        raise RuntimeError('Identità USB: ' + line + '. Nessuna associazione effettuata.')
    return line


def identify(link):
    line = exchange(link, 'GID_GET')
    parts = line.split(' ')
    if len(parts) != 5 or parts[0] != 'GID_DATA':
        raise RuntimeError('Identità USB non disponibile. Usa il firmware con GID_GET in modalità normale, chiudi le altre applicazioni sulla COM e riprova.')
    model, mac, number, category = parts[1:]
    try:
        return Identity(model, mac, None if number == '-' else number, None if category == '-' else category)
    except ValueError as exc:
        raise RuntimeError(str(exc)) from exc


def read_device_identity(port):
    import serial
    with serial.Serial(port, 115200, timeout=3, write_timeout=2) as link:
        link.reset_input_buffer()
        return identify(link)


def synchronize_device(port, expected, number, category, ensure_current=None):
    import serial
    target = Identity(expected.model, expected.mac, number, category)
    if expected.serial is not None:
        raise RuntimeError('Il dispositivo ha già un seriale: nessuna sostituzione consentita.')
    with serial.Serial(port, 115200, timeout=3, write_timeout=2) as link:
        link.reset_input_buffer()
        if identify(link) != expected:
            raise RuntimeError('Identità cambiata. Ripeti la lettura USB.')
        if ensure_current is not None:
            ensure_current()
        payload = f'{target.mac} {target.serial} {target.category}'
        if exchange(link, 'GID_SET ' + payload) != 'GID_OK ' + payload or identify(link) != target:
            raise RuntimeError('Scrittura non confermata: rileggi il dispositivo prima di registrarlo.')
    return target
