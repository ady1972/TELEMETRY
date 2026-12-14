"""Publishable signed catalog entry for a GOATS USB firmware application image."""

import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "windows/v5.4.15.25-burst4"))
import goats_firmware_catalog as catalog
import goats_firmware_usb as usb


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=usb.MODELS)
    parser.add_argument("version")
    parser.add_argument("image", type=Path)
    parser.add_argument("key", type=Path, help="Path to the private raw Ed25519 key")
    parser.add_argument("destination", type=Path, help="Root of the rc3-usb-packages checkout")
    args = parser.parse_args()
    model, version = args.model, args.version
    channel = catalog.channel_for_version(version)
    if channel not in catalog.CHANNELS[model]:
        parser.error("Variante non disponibile per questo modello.")
    image = args.image.read_bytes()
    usb.validate_image(model, image)
    if model == "OSPTEK_TOUCH_42":
        if usb.osptek_project_version(image[80:112].split(b"\0", 1)[0]) != version:
            parser.error("La versione nell’immagine Osptek non corrisponde al pacchetto.")
    elif model == "RLCD_MONO_42":
        if f"RLCD {version}\0".encode() not in image:
            parser.error("La versione dello splash RLCD non corrisponde al pacchetto.")
    elif f"Build {version} USB\0".encode() not in image and image[48:80].split(b"\0", 1)[0] != version.encode():
        parser.error("La versione nell'immagine Guition non corrisponde al pacchetto.")
    key = Ed25519PrivateKey.from_private_bytes(args.key.read_bytes())
    if key.public_key().public_bytes_raw() != catalog.PUBLIC_KEY:
        parser.error("La chiave privata non corrisponde al catalogo del Manager.")

    metadata = dict(model=model, version=version, size=len(image), sha256=sha256(image).hexdigest())
    payload = json.dumps(dict(schema=1, channel=channel, **metadata), separators=(",", ":")).encode()
    envelope = json.dumps({
        "payload": b64encode(payload).decode(),
        "signature": b64encode(key.sign(payload)).decode(),
    }, indent=2).encode() + b"\n"
    minimum = usb.DOWNLOAD_VERSIONS[model]
    limit = usb.MODELS[model][1]
    catalog.verify_catalog(envelope, model, limit, minimum, channel)
    target = args.destination / usb.CATALOG_DIRECTORY / model / channel
    latest = target / "catalog.json"
    previous_catalog = latest if latest.exists() else args.destination / "signed-v2" / model / channel / "catalog.json"
    if previous_catalog.exists():
        previous = catalog.verify_catalog(previous_catalog.read_bytes(), model, limit, minimum, channel)
        if usb.release_number(version) < usb.release_number(previous["version"]):
            parser.error("Versione precedente a quella del catalogo.")
        if version == previous["version"] and metadata["sha256"] != previous["sha256"]:
            parser.error("Questa versione è già pubblicata con un binario diverso.")

    target.mkdir(parents=True, exist_ok=True)
    manifest = target / f"GOATS-{model}-{version}.json"
    app = manifest.with_suffix(".bin")
    if app.exists() and app.read_bytes() != image:
        parser.error("Il nome del binario è già in uso per un'altra build.")
    manifest.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    app.write_bytes(image)
    sidecar = manifest.with_suffix(".catalog.json")
    sidecar.write_bytes(envelope)
    usb.load_firmware(model, manifest)
    with ZipFile(manifest.with_suffix(".zip"), "w", ZIP_DEFLATED) as package:
        for entry in (manifest, app, sidecar):
            package.write(entry, entry.name)
    latest.write_bytes(envelope)


if __name__ == "__main__":
    main()
