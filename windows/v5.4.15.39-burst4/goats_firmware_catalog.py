"""Verify the signed release entry used by the firmware download and flash paths."""

import base64
import binascii
import json
import re

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


# Trust anchor for the versioned download catalogs.
PUBLIC_KEY = bytes.fromhex("899815cb3a3769f0e00606f260cd2aa2cd6c8e81e3db74c6edacc814d81c4530")
CHANNELS = {"GUITION_43": ("standard",), "RLCD_MONO_42": ("standard", "pitwall"),
            "OSPTEK_TOUCH_42": ("standard", "pinout-v2", "n16r8")}
MAX_CATALOG_BYTES = 8192
VERSION = re.compile(r"RC[1-9][0-9]{0,5}(?:\.(?:0|[1-9][0-9]{0,5})){0,2}")

OSPTEK_VERSION = re.compile(r"0\.0\.([1-9][0-9]{0,2})")
OSPTEK_V2_VERSION = re.compile(r"1\.0\.(?:0|[1-9][0-9]{0,5})")
OSPTEK_N16R8_VERSION = re.compile(r"1\.1\.(?:0|[1-9][0-9]{0,5})")
GUITION_VERSION = re.compile(r"1\.0\.([1-9][0-9]{0,5})")

def version_number(version):
    if isinstance(version, str) and (OSPTEK_VERSION.fullmatch(version) or OSPTEK_V2_VERSION.fullmatch(version)
                                     or OSPTEK_N16R8_VERSION.fullmatch(version)):
        return tuple(map(int, version.split(".")))
    if not isinstance(version, str) or VERSION.fullmatch(version) is None:
        raise ValueError("Versione nel catalogo firmware non valida.")
    return tuple(map(int, version[2:].split(".")))


def enabled(model):
    return model in CHANNELS and PUBLIC_KEY is not None


def channel_for_version(version, model=None):
    if not isinstance(version, str):
        raise ValueError("Versione firmware non valida.")
    number, suffix, variant = version.partition("-")
    version_number(number)
    if OSPTEK_N16R8_VERSION.fullmatch(number):
        if model == "OSPTEK_TOUCH_42" and not suffix:
            return "n16r8"
        raise ValueError("Versione riservata al cablaggio Osptek N16R8.")
    if model == "OSPTEK_TOUCH_42":
        if not suffix and OSPTEK_V2_VERSION.fullmatch(number):
            return "pinout-v2"
        if not suffix and OSPTEK_VERSION.fullmatch(number):
            return "standard"
        raise ValueError("Versione Osptek incompatibile con il catalogo.")
    if not suffix:
        return "standard"
    if variant == "PitWall":
        return "pitwall"
    raise ValueError("Variante firmware non valida.")


def verify_catalog(envelope, model, slot_limit, minimum_version, channel="standard"):
    if not enabled(model):
        raise ValueError("Catalogo firmware firmato non configurato.")
    if len(envelope) > MAX_CATALOG_BYTES:
        raise ValueError("Catalogo firmware oltre il limite di dimensione.")
    try:
        signed = json.loads(envelope)
        payload = base64.b64decode(signed["payload"], validate=True)
        signature = base64.b64decode(signed["signature"], validate=True)
        Ed25519PublicKey.from_public_bytes(PUBLIC_KEY).verify(signature, payload)
        entry = json.loads(payload)
    except (TypeError, KeyError, ValueError, binascii.Error, InvalidSignature) as exc:
        raise ValueError("Firma del catalogo firmware non valida.") from exc

    if not isinstance(entry, dict) or entry.get("schema") != 1 or entry.get("model") != model:
        raise ValueError("Catalogo firmware incompatibile con il modello.")
    version = entry.get("version")
    if (channel not in CHANNELS[model] or entry.get("channel") != channel
            or channel_for_version(version, model) != channel):
        raise ValueError("Variante nel catalogo firmware incompatibile.")
    if model != "OSPTEK_TOUCH_42" and OSPTEK_VERSION.fullmatch(version):
        raise ValueError("Versione firmware incompatibile con il modello.")
    if model != "OSPTEK_TOUCH_42" and OSPTEK_V2_VERSION.fullmatch(version):
        if model != "GUITION_43" or not GUITION_VERSION.fullmatch(version):
            raise ValueError("Versione Guition usata per un altro modello.")
    if version_number(version.partition("-")[0]) < version_number(minimum_version):
        raise ValueError("Versione del catalogo precedente alla versione integrata nel Manager.")
    if type(entry.get("size")) is not int or not 112 <= entry["size"] <= slot_limit:
        raise ValueError("Dimensione firmware nel catalogo fuori dai limiti dello slot.")
    digest = entry.get("sha256")
    if not isinstance(digest, str) or re.fullmatch(r"[0-9a-f]{64}", digest) is None:
        raise ValueError("SHA-256 nel catalogo firmware non valido.")
    return entry
