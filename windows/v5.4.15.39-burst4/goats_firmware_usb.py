"""Update GOATS firmware through the ESP32-S3 ROM loader."""

from binascii import crc32
from hashlib import md5, sha256
import json
from pathlib import Path
from struct import Struct
import sys
import secrets
from time import sleep, monotonic
from tempfile import TemporaryDirectory, mkdtemp
from urllib.error import HTTPError
from urllib.request import urlopen

import goats_firmware_catalog as catalog

from esptool import FatalError, detect_chip, main as esptool_main
from serial.tools.list_ports import comports
from goats_device_identity import Identity, read_device_identity
from goats_update_access import Access, require_owned_device


MODELS = {
    "GUITION_43": (
        b"goats-rt-laptimer-v2", 0x1C0000,
        "45e2c4086233cc7a1167262b7ad6d44288e6b131e7b7f0061ddd2438997b807d",
    ),
    "RLCD_MONO_42": (
        b"goats-rlcd-mg902-rc2", 0x7C0000,
        "1a0727f7935aff03694457fb7f5c76e289a7b0f71017b8c649e4ae9e4034028f",
    ),
    "OSPTEK_TOUCH_42": (
        b"goats-osptek-rc33-v", 0x3C0000,
        "6664b08a14a9cdc170e322823db29fbe485d87db9c4ec42759d9372028953dca",
    ),
}
DOWNLOAD_VERSIONS = {"GUITION_43": "1.0.23", "RLCD_MONO_42": "RC3.9.6", "OSPTEK_TOUCH_42": "0.0.11"}
IDENTITY_MINIMUM_VERSIONS = {"GUITION_43": "1.0.23", "RLCD_MONO_42": "RC3.9.6",
                             "OSPTEK_TOUCH_42": "1.0.0"}
APPROVED_IMAGES = {
    "OSPTEK_TOUCH_42": {
        "0.0.11": "5af00e4f16cd6ca06b6b2e15f7b7d257877c9597c6c83caeab8bf2f83d477a2c",
    },
    "GUITION_43": {
        "RC3": "ef1da62b21a7b68d95caa2395d099e3b75539eb0297ae82f459aba74857e66b5",
        "RC3.1": "bac17785f949e09a59aa6809f513eda4cef15c0952432c53d8aa0270719ea707",
        "RC3.2": "4e560f2278d68dab84e4ae66298f12d33ff47e546f127ddbb18c19af5982dd80",
    },
    "RLCD_MONO_42": {
        "RC3": "851bdc7f6af2be034501816497970acbe9b261c2d5b9a2416e7718ef63957cf3",
        "RC3.1": "fada0dbe2714783268e1938c3b8397c67f0d2d2e3cb0a56fc8ca1227e9fcf921",
        "RC3.2": "e395e9dcef09ad479758d194a5a4849c1f15b4db55c257242ea3b0106d5876bb",
        "RC3.3": "7c9e4ba6d56610c06e3ad719598e9988405b194fa9b46cab32be15e455fc6655",
        "RC3.9.6-PitWall": "667a82444286e693517116723fa7098c5b82c063c56a238900042b39bac6fa47",
        "RC3.8-PitWall": "1ef11884d7337cb2153f6b1c905e5fb939d372d61563c9ecc1b3582d759c195d",
    },
}
# Checksums of the approved releases for identification in the active slot.
INSTALLED_FINGERPRINTS = {
    "OSPTEK_TOUCH_42": {},
    "GUITION_43": {
        "RC3": (1089728, "0a7faa0a30a48a4a7de3b72c3d77c5d8"),
        "RC3.1": (1089760, "e3c0eb6e8f3db5469f3099e1ba01e85f"),
        "RC3.2": (1089840, "774a5981269ff7439398c7d15b04c3bc"),
    },
    "RLCD_MONO_42": {
        "RC3": (645680, "ed4f688c1e53f16912503199de5f5d50"),
        "RC3.1": (645712, "a3390829e97777ea94f6efb2831d746b"),
        "RC3.2": (646240, "45be370a4e55a6108a3381c81211cbca"),
        "RC3.3": (646448, "62a7735903bc1e5bc070befdd4d4997e"),
        "RC3.6-PitWall": (910576, "c5302c9ee6797681bd464a602f3f0325"),
        "RC3.7-PitWall": (911216, "f3e3ceb543a6a7d999e4efe9e9715966"),
        "RC3.8-PitWall": (911840, "15bf15204e7bfa627f5623f463ec4981"),
        "RC3.9-PitWall": (942976, "f1dd787bcbd3c548b2f698e67c5c1d7e"),
    },
}
PACKAGE_ROOT = "https://raw.githubusercontent.com/ady1972/TELEMETRY/rc3-usb-packages"
CATALOG_DIRECTORY = "signed-v4"
CATALOG_ROOT = f"{PACKAGE_ROOT}/{CATALOG_DIRECTORY}"
APP_OFFSET = 0x10000
TABLE_OFFSET = 0x8000
TABLE_LENGTH = 0xC00
OTA_DATA_OFFSET = 0x9000
OTA_DATA_LENGTH = 0x2000
OTA_DATA_SECTOR_SIZE = 0x1000
OTA_SELECTOR = Struct("<I20xII")
OTA_PENDING_STATES = (0, 1)
OTA_CONFIRMED_STATES = (2, 0xFFFFFFFF)
OTA_REJECTED_STATES = (3, 4)
ESPRESSIF_USB_SERIAL_JTAG = (0x303A, 0x1001)


def osptek_project_identity(project):
    legacy = {b"goats-osptek-42-touch": "0.0.4", b"goats-osptek-rc33": "0.0.5"}
    if project in legacy:
        return legacy[project], "standard"
    if project == b"goats-osptek-rc33-v0100":
        return "0.1.00", "pinout-v2"
    if project == b"goats-osptek-n16r8-v100":
        return "1.0.0", "n16r8"
    n16r8_prefix = b"goats-osptek-n16r8-pw-v11"
    if project.startswith(n16r8_prefix):
        patch = project[len(n16r8_prefix):]
        if 1 <= len(patch) <= 6 and patch.isdigit() and patch == str(int(patch)).encode():
            return f"1.1.{int(patch)}", "n16r8"
        raise ValueError("Identità applicativa Osptek N16R8 non riconosciuta.")
    v2_prefix = b"goats-osptek-v2-v"
    if project.startswith(v2_prefix):
        patch = project[len(v2_prefix):]
        if 3 <= len(patch) <= 8 and patch.startswith(b"10") and patch[2:].isdigit():
            if patch[2:] == str(int(patch[2:])).encode():
                return f"1.0.{int(patch[2:])}", "pinout-v2"
        raise ValueError("Identità applicativa Osptek PINOUT_V2 non riconosciuta.")
    prefix = MODELS["OSPTEK_TOUCH_42"][0]
    suffix = project.removeprefix(prefix)
    if project.startswith(prefix) and len(suffix) == 3 and suffix.isdigit() and int(suffix) >= 6:
        return f"0.0.{int(suffix)}", "standard"
    raise ValueError("Identità applicativa Osptek non riconosciuta.")



def osptek_project_version(project):
    return osptek_project_identity(project)[0]

def validate_image(model, image):
    project, slot_limit, _ = MODELS[model]
    if (len(image) < 112 or len(image) > slot_limit
            or image[0] != 0xE9
            or image[12:14] != b"\x09\x00"
            or image[32:36] != b"\x32\x54\xcd\xab"):
        raise ValueError("Immagine applicativa ESP32-S3 incompatibile con il modello.")
    detected = image[80:112].split(b"\0", 1)[0]
    if model == "OSPTEK_TOUCH_42":
        osptek_project_version(detected)
    elif detected != project:
        raise ValueError("Immagine applicativa ESP32-S3 incompatibile con il modello.")


def load_firmware(model, manifest_path):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("model") != model:
        raise ValueError("Il manifesto deve indicare il modello rilevato.")
    version = manifest.get("version")
    require_identity_release(model, version)
    approved = APPROVED_IMAGES[model]
    if not isinstance(version, str):
        raise ValueError("La versione indicata nel manifesto non è supportata.")
    expected_digest = approved.get(version)
    if expected_digest is None:
        sidecar = manifest_path.with_suffix(".catalog.json")
        if not catalog.enabled(model) or not sidecar.is_file():
            raise ValueError("La versione indicata nel manifesto non è supportata.")
        with sidecar.open("rb") as stream:
            signed = stream.read(catalog.MAX_CATALOG_BYTES + 1)
        entry = catalog.verify_catalog(signed, model, MODELS[model][1],
                                       minimum_release(model, catalog.channel_for_version(version, model), historical=True),
                                       catalog.channel_for_version(version, model))
        if any(manifest.get(field) != entry[field] for field in ("version", "size", "sha256")):
            raise ValueError("Il manifesto non corrisponde al catalogo firmware firmato.")
        expected_digest = entry["sha256"]
    image_path = manifest_path.with_suffix(".bin")
    size = image_path.stat().st_size
    if not 112 <= size <= MODELS[model][1]:
        raise ValueError("Dimensione del file firmware fuori dai limiti dello slot.")
    image = image_path.read_bytes()
    validate_image(model, image)
    if model == "OSPTEK_TOUCH_42":
        image_version, image_channel = osptek_project_identity(image[80:112].split(b"\0", 1)[0])
        if (image_version, image_channel) != (version, catalog.channel_for_version(version, model)):
            raise ValueError("Versione o cablaggio dell’immagine Osptek incompatibile con il pacchetto.")
    digest = sha256(image).hexdigest()
    if manifest.get("size") != len(image) or manifest.get("sha256") != digest:
        raise ValueError("Dimensione o SHA-256 del firmware differente dal manifesto.")
    if digest != expected_digest:
        raise ValueError(f"SHA-256 diverso dal firmware {version} pubblicato per questo modello.")
    return version, image


def require_identity_release(model, version):
    if model == 'RLCD_MONO_42':
        if (not isinstance(version, str) or not version.endswith('-PitWall')
                or catalog.version_number(version.partition('-')[0]) < (3, 9, 6)):
            raise ValueError('Serve una release RLCD con identità USB: RC3.9.6-PitWall o successiva.')
    elif model == 'GUITION_43':
        if (not isinstance(version, str) or not catalog.GUITION_VERSION.fullmatch(version)
                or catalog.version_number(version) < (1, 0, 23)):
            raise ValueError('Serve Guition 1.0.23 o successivo con identità USB. I pacchetti RC3 precedenti sono esclusi.')
    elif model == "OSPTEK_TOUCH_42":
        channel = catalog.channel_for_version(version, model)
        if channel == "standard" and version not in ("0.0.10", "0.0.11"):
            raise ValueError("Pacchetto Osptek standard con cablaggio incompatibile.")
    else:
        raise ValueError("Modello firmware non supportato.")


def selected_boot_slot(ota_data):
    if len(ota_data) != OTA_DATA_LENGTH:
        raise ValueError("Lettura incompleta dei dati di avvio.")
    if ota_data == b"\xff" * OTA_DATA_LENGTH:
        return 0

    # ESP-IDF stores one 32-byte selector per sector. The CRC covers ota_seq only.
    selectors = []
    for offset in (0, OTA_DATA_SECTOR_SIZE):
        sequence, state, checksum = OTA_SELECTOR.unpack_from(ota_data, offset)
        if sequence in (0, 0xFFFFFFFF) or state in OTA_REJECTED_STATES:
            continue
        if crc32(ota_data[offset:offset + 4], 0xFFFFFFFF) == checksum:
            selectors.append((sequence, state))

    if not selectors:
        raise ValueError("Selezione dello slot di avvio non verificabile.")
    sequence, state = max(selectors, key=lambda selector: selector[0])
    if state in OTA_PENDING_STATES:
        raise ValueError("Lo slot di avvio è in attesa di convalida.")
    if state not in OTA_CONFIRMED_STATES:
        raise ValueError("Stato dello slot di avvio non riconosciuto.")
    return (sequence - 1) % 2


def firmware_target(loader, *, include_version=False):
    table = loader.read_flash(TABLE_OFFSET, TABLE_LENGTH)
    fingerprint = sha256(table).hexdigest()
    for model, (project, slot_size, expected_table) in MODELS.items():
        if fingerprint != expected_table:
            continue
        slot = selected_boot_slot(loader.read_flash(OTA_DATA_OFFSET, OTA_DATA_LENGTH))
        # Both verified GOATS layouts have two contiguous, equal-size application slots.
        address = APP_OFFSET + slot * slot_size
        header = loader.read_flash(address, 112)
        if len(header) != 112:
            raise ValueError("Lettura incompleta dell’intestazione del firmware installato.")
        validate_image(model, header)
        if model == "OSPTEK_TOUCH_42":
            version = osptek_project_version(header[80:112].split(b"\0", 1)[0])
            return (model, slot, address, version) if include_version else (model, slot, address)
        if header[32:36] == b"\x32\x54\xcd\xab" and header[80:112].split(b"\0", 1)[0] != project:
            raise ValueError("La tabella e l'identità dell'applicazione indicano modelli diversi.")
        if include_version:
            version=header[48:80].split(b"\0",1)[0].decode("ascii",errors="replace")
            return model, slot, address, version
        return model, slot, address
    raise ValueError("Il dispositivo USB non ha un layout GOATS RC3 riconosciuto.")


def check_device(device):
    if device.CHIP_NAME != "ESP32-S3" or device.secure_download_mode:
        raise ValueError("Serve un ESP32-S3 in modalità BOOT con lettura flash abilitata.")


def supports_usb_reset(device):
    return (device.vid, device.pid) == ESPRESSIF_USB_SERIAL_JTAG


def connect_bootloader(port, *, allow_usb_reset=False):
    for mode in ("no_reset", "usb_reset"):
        if mode == "usb_reset":
            if not allow_usb_reset or not any(
                device.device == port and supports_usb_reset(device) for device in comports()
            ):
                break
            print(f"Avvio in modalità BOOT via USB su {port}…", flush=True)
        try:
            return detect_chip(port, connect_mode=mode, connect_attempts=2)
        except FatalError as error:
            if not str(error).startswith("Failed to connect to "):
                raise
            connection_error = error

    raise ValueError(
        f"Il bootloader non risponde su {port}. Metti il laptimer in modalità BOOT, "
        "aggiorna l’elenco delle porte e seleziona di nuovo la sua COM.\n"
        f"{str(connection_error).splitlines()[0]}"
    ) from connection_error


def factory_mac(device):
    mac = bytes(device.read_mac()).hex().upper()
    if len(mac) != 12 or mac in ('000000000000','FFFFFFFFFFFF'):
        raise ValueError('MAC di fabbrica non valido.')
    return mac


def read_touch_mac(port, expected):
    try:
        with connect_bootloader(port, allow_usb_reset=True) as device:
            check_device(device)
            mac = factory_mac(device)
            loader = device.run_stub()
            try:
                model, _, address = firmware_target(loader)
                if model != expected or model not in ('GUITION_43','OSPTEK_TOUCH_42'):
                    raise RuntimeError('Modello USB diverso da quello scelto.')
                validate_image(model, loader.read_flash(address, 112))
                return mac
            finally:
                restart_application(loader)
    except (FatalError, ValueError, OSError) as exc:
        raise RuntimeError('Lettura non riuscita. Prova la porta in modalità BOOT e controlla il firmware GOATS.') from exc


def require_firmware(mac):
    import requests
    import re
    if not re.fullmatch('[A-F0-9]{12}', mac):
        raise ValueError('Ripeti il rilevamento USB per verificare il MAC.')
    try:
        config = json.loads(Path(__file__).with_name('goats_project.json').read_text(encoding='utf-8-sig'))
        base, key = config['project'], config['publishable']
        if not re.fullmatch(r'https://[a-z0-9]{20}\.supabase\.co',base) or not key.startswith('sb_publishable_'):
            raise ValueError()
        response = requests.post(base + '/rest/v1/rpc/goats_fw_allowed', headers={'apikey':key},
                                 json={'p_mac':mac}, timeout=(4, 8), allow_redirects=False)
        if response.status_code != 200:
            raise ValueError()
        allowed = response.json()
        if type(allowed) is not bool:
            raise ValueError()
    except (requests.RequestException, OSError, TypeError, ValueError, KeyError) as exc:
        raise ValueError('Permesso non verificabile. Controlla Internet, goats_project.json e aggiornamento SQL 1.6.') from exc
    if not allowed:
        raise ValueError('Aggiornamenti firmware disabilitati per questo LapTimer. Contatta l’amministratore.')


def installed_osptek_identity(loader, address):
    header = loader.read_flash(address, 112)
    validate_image("OSPTEK_TOUCH_42", header)
    return osptek_project_identity(header[80:112].split(b"\0", 1)[0])


def require_osptek_channel(loader, address, channel):
    version, actual_channel = installed_osptek_identity(loader, address)
    if actual_channel != channel:
        raise ValueError("Pacchetto incompatibile con il cablaggio Osptek rilevato.")
    # Earlier boards have several wiring schemes. The published standard
    # channel describes the GPIO4/6/5/7 layout in 0.0.10 and 0.0.11.
    if channel == "standard" and version not in ("0.0.10", "0.0.11"):
        raise ValueError("Cablaggio Osptek standard non confermato per questa build.")
    return version


def detect_device(port, *, allow_usb_reset=False, include_mac=False, include_version=False):
    with connect_bootloader(port, allow_usb_reset=allow_usb_reset) as device:
        check_device(device)
        loader = device.run_stub()
        try:
            model, _, address, version = firmware_target(loader, include_version=True)
            if model == "OSPTEK_TOUCH_42":
                version, channel = installed_osptek_identity(loader, address)
            else:
                channel = "pitwall" if model == "RLCD_MONO_42" and version.endswith("-PitWall") else "standard"
            result = (model, channel, factory_mac(loader)) if include_mac else (model, channel)
            return (*result, version) if include_version else result
        finally:
            loader.soft_reset(stay_in_bootloader=True)


def detect_model(port, *, allow_usb_reset=False):
    return detect_device(port, allow_usb_reset=allow_usb_reset)[0]


def fetch_package_file(url, limit):
    with urlopen(url, timeout=30) as response:
        content = response.read(limit + 1)
    if not content or len(content) > limit:
        raise ValueError("Dimensione del download fuori dai limiti.")
    return content


def download_package(model, cache, channel="standard", version=None):
    _, slot_limit, _ = MODELS[model]
    if channel not in catalog.CHANNELS[model]:
        raise ValueError("Variante non disponibile per il modello rilevato.")
    package_root = f"{CATALOG_ROOT}/{model}/{channel}"
    if version is not None:
        require_identity_release(model, version)
        if catalog.channel_for_version(version, model) != channel:
            raise ValueError('La versione selezionata appartiene a un’altra variante.')
    catalog_file = f'GOATS-{model}-{version}.catalog.json' if version else 'catalog.json'
    try:
        signed = fetch_package_file(f"{package_root}/{catalog_file}", catalog.MAX_CATALOG_BYTES)
    except HTTPError as error:
        if error.code != 404:
            raise
        raise ValueError(
            "Catalogo con la nuova firma non ancora pubblicato per questo modello."
        ) from error
    minimum = minimum_release(model, channel, historical=version is not None)
    entry = catalog.verify_catalog(signed, model, slot_limit, minimum, channel)
    require_identity_release(model, entry['version'])
    if version is not None and entry['version'] != version:
        raise ValueError('Il catalogo non corrisponde alla versione richiesta.')
    download_version = entry["version"]
    name = f"GOATS-{model}-{download_version}"
    cache.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="goats-download-") as scratch:
        directory = Path(scratch)
        for extension, limit in (("json", 4096), ("bin", slot_limit)):
            filename = f"{name}.{extension}"
            (directory / filename).write_bytes(fetch_package_file(f"{package_root}/{filename}", limit))
        manifest = directory / f"{name}.json"
        metadata = json.loads(manifest.read_bytes())
        if not isinstance(metadata, dict) or any(
            metadata.get(field) != entry[field] for field in ("model", "version", "size", "sha256")
        ):
            raise ValueError("Il manifesto non corrisponde al catalogo firmware firmato.")
        manifest.with_suffix(".catalog.json").write_bytes(signed)
        version, image = load_firmware(model, manifest)
        if version != download_version:
            raise ValueError(f"Il pacchetto GitHub deve contenere il firmware {download_version}.")
        destination = Path(mkdtemp(prefix=f"{model}-", dir=cache))
        target = destination / manifest.name
        target.with_suffix(".bin").write_bytes(image)
        target.with_suffix(".catalog.json").write_bytes(signed)
        target.write_bytes(manifest.read_bytes())
        return target


def available_releases(model, channel):
    if channel not in {"GUITION_43": ("standard",), "RLCD_MONO_42": ("pitwall",),
                       "OSPTEK_TOUCH_42": ("pinout-v2", "standard", "n16r8")}.get(model, ()):
        raise ValueError('Modello o variante non compatibile con l’identità USB.')
    rows = {}
    # Included official images retain their pinned checksums and full validation.
    for manifest in Path(__file__).with_name('firmware').glob(f'GOATS-{model}-*.json'):
        if manifest.name.endswith('.catalog.json'):
            continue
        try:
            version, image = load_firmware(model, manifest)
            if catalog.channel_for_version(version, model) == channel:
                rows[version] = dict(version=version, source='bundled', manifest=str(manifest),
                                     sha256=sha256(image).hexdigest())
        except (OSError, ValueError, KeyError, TypeError):
            pass
    root = f'{CATALOG_ROOT}/{model}/{channel}'
    versions = set()
    warning = ''
    try:
        tree = json.loads(fetch_package_file(
            'https://api.github.com/repos/ady1972/TELEMETRY/git/trees/rc3-usb-packages?recursive=1', 4*1024*1024))
        if not isinstance(tree, dict) or tree.get('truncated') or not isinstance(tree.get('tree'), list):
            raise ValueError('Archivio incompleto.')
        prefix = f'{CATALOG_DIRECTORY}/{model}/{channel}/GOATS-{model}-'
        suffix = '.catalog.json'
        for item in tree['tree']:
            path = item.get('path', '')
            if item.get('type') == 'blob' and path.startswith(prefix) and path.endswith(suffix):
                version = path[len(prefix):-len(suffix)]
                try:
                    require_identity_release(model, version)
                    if catalog.channel_for_version(version, model) == channel:
                        versions.add(version)
                except ValueError:
                    pass
        if len(versions) > 128:
            raise ValueError('Archivio firmware oltre il limite.')
    except (OSError, ValueError, KeyError, TypeError):
        warning = 'Archivio online non completo: mostro le versioni verificate disponibili.'
    # The latest entry also works if the public GitHub directory API is unavailable.
    files = ['catalog.json'] + [f'GOATS-{model}-{v}.catalog.json' for v in sorted(versions)]
    for filename in files:
        try:
            signed = fetch_package_file(f'{root}/{filename}', catalog.MAX_CATALOG_BYTES)
            minimum = minimum_release(model, channel, historical=filename != 'catalog.json')
            entry = catalog.verify_catalog(signed, model, MODELS[model][1], minimum, channel)
            version = entry['version']
            require_identity_release(model, version)
            if filename != 'catalog.json' and filename != f'GOATS-{model}-{version}.catalog.json':
                raise ValueError('Versione archivio diversa dal catalogo.')
            pinned = APPROVED_IMAGES[model].get(version)
            if pinned is not None and pinned != entry['sha256']:
                raise ValueError('Immagine diversa dalla versione ufficiale inclusa.')
            # Keep a usable bundled copy when exactly the same release is included.
            if version not in rows:
                rows[version] = dict(version=version, source='online', sha256=entry['sha256'])
        except (OSError, ValueError, KeyError, TypeError):
            warning = 'Alcuni pacchetti online non sono disponibili o verificabili. Mostro solo quelli validi.'
    return sorted(rows.values(), key=lambda r: release_number(r['version']), reverse=True), warning


def minimum_release(model, channel, *, historical=False):
    if model == "OSPTEK_TOUCH_42":
        if channel == "n16r8":
            return "1.1.1"
        return "1.0.0" if channel == "pinout-v2" else DOWNLOAD_VERSIONS[model]
    return IDENTITY_MINIMUM_VERSIONS[model] if historical else DOWNLOAD_VERSIONS[model]


def installed_release(loader, address):
    header = loader.read_flash(address, 112)
    if not isinstance(header, (bytes, bytearray)) or len(header) != 112:
        raise ValueError('Versione installata non leggibile. Ripeti l’identificazione USB.')
    version = header[48:80].split(b'\0', 1)[0].decode('ascii', errors='replace')
    catalog.channel_for_version(version)
    return version


def verify_target(loader, model):
    detected_model, slot, address = firmware_target(loader)
    if detected_model != model:
        raise ValueError("Dispositivo diverso da quello richiesto dal pacchetto.")
    return slot, address


def matches_installed_image(loader, address, image):
    # esptool can checksum the active image on-device. Approved packages use SHA-256.
    return loader.flash_md5sum(address, len(image)).lower() == md5(image, usedforsecurity=False).hexdigest()


def release_number(version):
    number = catalog.version_number(version.partition("-")[0])
    return number + (0,) * (3 - len(number))


def check_installed_firmware(model, manifest_path, port, identity=None):
    version, image = load_firmware(model, manifest_path)
    with connect_bootloader(port) as device:
        check_device(device)
        loader = device.run_stub()
        try:
            if identity is not None:
                verify_boot_identity(loader, identity, model)
            detected_model, _, address, installed_version = firmware_target(loader, include_version=True)
            if detected_model != model:
                raise ValueError("Dispositivo diverso da quello richiesto dal pacchetto.")
            if model == "OSPTEK_TOUCH_42":
                require_osptek_channel(loader, address, catalog.channel_for_version(version, model))
            if matches_installed_image(loader, address, image):
                return "same"
            target_version = release_number(version)
            try:
                same_channel = (model == "OSPTEK_TOUCH_42" or
                                catalog.channel_for_version(installed_version, model) == catalog.channel_for_version(version, model))
                current_version = release_number(installed_version)
            except ValueError:
                same_channel = False
            if same_channel:
                if target_version == current_version:
                    return "different"
                return "newer" if target_version > current_version else "older"
            for installed_version, (size, checksum) in INSTALLED_FINGERPRINTS[model].items():
                if installed_version != version and loader.flash_md5sum(address, size).lower() == checksum:
                    current_version = release_number(installed_version)
                    if target_version != current_version:
                        return "newer" if target_version > current_version else "older"
                    return "different"
            return "different"
        finally:
            loader.soft_reset(stay_in_bootloader=True)


def restart_application(loader):
    if loader.uses_usb_jtag_serial():
        # Clear the bootloader flag before the watchdog resets the chip.
        loader.write_reg(loader.RTC_CNTL_OPTION1_REG, 0, loader.RTC_CNTL_FORCE_DOWNLOAD_BOOT_MASK)
        loader.watchdog_reset()
    else:
        loader.hard_reset()


def restart_laptimer(model, port):
    with connect_bootloader(port) as device:
        check_device(device)
        loader = device.run_stub()
        verify_target(loader, model)
        restart_application(loader)
    print("Riavvio del laptimer richiesto. Attendi il ritorno alla schermata normale.", flush=True)


def verify_boot_identity(loader, identity, model):
    if not isinstance(identity, Identity) or identity.serial is None or identity.firmware_model != model:
        raise ValueError('Identità commerciale USB mancante o incompatibile.')
    slot, address = verify_target(loader, model)
    if factory_mac(loader) != identity.mac:
        raise ValueError('Dispositivo cambiato dopo la lettura del seriale. Nessuna scrittura eseguita.')
    return slot, address


def identify_for_update(port, access, *, include_version=False):
    identity = read_device_identity(port)
    verified = Access(access.base, access.key, access.session, identity)
    require_owned_device(verified)
    require_firmware(identity.mac)
    result = detect_device(port, allow_usb_reset=True, include_mac=True, include_version=True)
    model, channel, mac, version = result
    if mac != identity.mac or model != identity.firmware_model:
        raise ValueError('Il dispositivo in BOOT è diverso da quello identificato.')
    return (identity, channel, version) if include_version else (identity, channel)


def authorize_connected(port, model, access, channel=None):
    require_owned_device(access)
    require_firmware(access.identity.mac)
    with connect_bootloader(port) as device:
        check_device(device)
        loader = device.run_stub()
        try:
            _, address = verify_boot_identity(loader, access.identity, model)
            if model == "OSPTEK_TOUCH_42":
                require_osptek_channel(loader, address, channel)
        finally:
            loader.soft_reset(stay_in_bootloader=True)


def verify_after_restart(port, identity):
    deadline = monotonic() + 15
    while monotonic() < deadline:
        ports = [port] + [p.device for p in comports() if supports_usb_reset(p) and p.device != port]
        for candidate in ports:
            try:
                if read_device_identity(candidate) == identity:
                    print('Identità commerciale confermata dopo il riavvio.', flush=True)
                    return
            except (OSError, RuntimeError, ValueError):
                pass
        sleep(0.5)
    raise ValueError('Flash completato, ma identità dopo riavvio non confermata. Non riscrivere il seriale: controlla Info dispositivo e ripeti la lettura USB.')


def update_firmware(model, manifest_path, port, *, access=None, commit=None, allow_downgrade=False):
    if not isinstance(access, Access) or access.identity is None or not callable(commit):
        raise ValueError('Aggiornamento richiesto senza sessione e identità USB verificate.')
    if type(allow_downgrade) is not bool:
        raise ValueError('Conferma downgrade non valida.')
    version, image = load_firmware(model, manifest_path)
    with connect_bootloader(port, allow_usb_reset=True) as device:
        check_device(device)
        loader = device.run_stub()
        print("Controllo partizioni e firmware installato…", flush=True)
        slot, address = verify_boot_identity(loader, access.identity, model)
        if matches_installed_image(loader, address, image):
            loader.soft_reset(stay_in_bootloader=True)
            print(f"Il firmware {version} è già installato.", flush=True)
            return False

        try:
            if model == "OSPTEK_TOUCH_42":
                current_version = require_osptek_channel(loader, address, catalog.channel_for_version(version, model))

            else:
                current_version = installed_release(loader, address)
            if (current_version != "0.1.00" and release_number(version) < release_number(current_version)
                    and not allow_downgrade):
                raise ValueError('Downgrade non confermato. Ripeti il confronto e conferma la versione precedente.')
            require_owned_device(access)
            require_firmware(factory_mac(loader))
            commit()
        except ValueError:
            loader.soft_reset(stay_in_bootloader=True)
            raise
        print(f"Scrittura e verifica del firmware nello slot {slot} (0x{address:x})…", flush=True)
        with TemporaryDirectory(prefix="goats-firmware-") as scratch:
            firmware = Path(scratch) / "application.bin"
            firmware.write_bytes(image)
            # The active stub already read the partition table on this connection.
            esptool_main([
                "--chip", "esp32s3", "--port", port, "--before", "no_reset",
                "--no-stub", "--after", "no_reset_stub", "write_flash", "--compress",
                hex(address), str(firmware),
            ], esp=loader)
        print("Scrittura verificata. Riavvio automatico…", flush=True)
        restart_application(loader)
    print(f"Riavvio richiesto. Controlla l'indicazione {version} sul display.", flush=True)
    verify_after_restart(port, access.identity)
    return True


def read_access(stream):
    line = stream.readline(16385)
    if len(line) > 16384 or not line.endswith('\n'):
        raise ValueError('Contesto account assente o non valido.')
    try:
        return Access.from_dict(json.loads(line))
    except (TypeError, ValueError) as exc:
        raise ValueError('Accedi di nuovo e ripeti l’identificazione USB.') from exc


def await_commit(stream, timeout=30):
    # The GUI rechecks its account epoch before permitting an operation.
    from queue import Queue, Empty
    from threading import Thread
    nonce = secrets.token_hex(16)
    print('GOATS_READY=' + nonce, flush=True)
    answer = Queue()
    Thread(target=lambda: answer.put(stream.readline(256)), daemon=True).start()
    try:
        message = json.loads(answer.get(timeout=timeout))
        if message != {'commit': nonce}:
            raise ValueError()
    except (Empty, TypeError, ValueError):
        raise ValueError('Operazione annullata: sessione cambiata o conferma scaduta.') from None


def main(args=None, stream=None):
    args = list(sys.argv[1:] if args is None else args)
    stream = sys.stdin if stream is None else stream
    try:
        if not args:
            raise ValueError('Azione firmware mancante.')
        action, *args = args
        if action in ('identify', 'download', 'compare', 'update'):
            access = read_access(stream)
        if action == 'identify':
            identity, channel, version = identify_for_update(args[0], access, include_version=True)
            print("GOATS_INSTALLED=" + version, flush=True)
            print('GOATS_IDENTITY=' + json.dumps(identity.to_dict()), flush=True)
            print('GOATS_MODEL=' + identity.firmware_model, flush=True)
            print('GOATS_CHANNEL=' + channel, flush=True)
        elif action in ('detect', 'detect_usb_boot'):
            model, channel, mac = detect_device(args[0], allow_usb_reset=(action == 'detect_usb_boot'), include_mac=True)
            print(f'GOATS_MAC={mac}', flush=True)
            print(f'GOATS_MODEL={model}', flush=True)
            print(f'GOATS_CHANNEL={channel}', flush=True)
        elif action == 'download':
            if len(args) not in (4, 5):
                raise ValueError('Parametri download non validi.')
            model, cache, channel, port = args[:4]
            version = args[4] if len(args) == 5 else None
            if model == "OSPTEK_TOUCH_42":
                authorize_connected(port, model, access, channel)
            else:
                authorize_connected(port, model, access)
            await_commit(stream)
            print(f'GOATS_PACKAGE={download_package(model, Path(cache), channel, version)}', flush=True)
        elif action == 'compare':
            if access.identity is None:
                raise ValueError('Rileggi l’identità USB prima di scegliere un pacchetto.')
            comparison = check_installed_firmware(args[0], Path(args[1]), args[2], access.identity)
            print(f'GOATS_COMPARISON={comparison}', flush=True)
        elif action == 'restart':
            restart_laptimer(args[0], args[1])
        elif action == 'restart_connected':
            with connect_bootloader(args[0]) as device:
                check_device(device)
                loader = device.run_stub()
                firmware_target(loader)
                restart_application(loader)
        elif action == 'update':
            if len(args) not in (3, 4) or (len(args) == 4 and args[3] != '--allow-downgrade'):
                raise ValueError('Parametri aggiornamento non validi.')
            written = update_firmware(args[0], Path(args[1]), args[2], access=access,
                                      commit=lambda: await_commit(stream), allow_downgrade=len(args) == 4)
            if not written:
                print('GOATS_COMPARISON=same', flush=True)
            else:
                print('GOATS_UPDATED=verified', flush=True)
        else:
            raise ValueError('Azione firmware sconosciuta.')
        return 0
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, FatalError) as exc:
        print(f'Aggiornamento USB interrotto: {exc}', file=sys.stderr, flush=True)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
