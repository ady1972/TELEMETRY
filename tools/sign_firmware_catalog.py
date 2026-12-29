"""Publishable signed catalog entry for a GOATS USB firmware application image."""

import argparse
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=("GUITION_43", "RLCD_MONO_42", "OSPTEK_TOUCH_42"))
    parser.add_argument("version")
    parser.add_argument("image", type=Path)
    parser.add_argument("key", type=Path, help="Path to the private raw Ed25519 key")
    parser.add_argument("destination", type=Path, help="Root of the rc3-usb-packages checkout")
    parser.add_argument("--historical", action="store_true", help="Sign an archived package without updating the online index.")
    args = parser.parse_args()
    model, version = args.model, args.version
    identity_guition = model == "GUITION_43" and version.startswith("1.0.")
    manager = "v5.4.15.31-burst4" if identity_guition else "v5.4.15.26-burst4"
    if model == "OSPTEK_TOUCH_42" and version.startswith("1.0."):
        manager = "v5.4.15.36-burst4"
    if model == "OSPTEK_TOUCH_42" and version.startswith("1.1."):
        manager = "v5.4.15.38-burst4"
    manager_path = Path(manager)
    if manager in ("v5.4.15.26-burst4", "v5.4.15.31-burst4"):
        manager_path = Path("old versions") / manager_path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "windows" / manager_path))
    import goats_firmware_catalog as catalog
    import goats_firmware_usb as usb

    channel = (catalog.channel_for_version(version, model) if manager in ("v5.4.15.36-burst4", "v5.4.15.38-burst4")
               else catalog.channel_for_version(version))
    if channel not in catalog.CHANNELS[model]:
        parser.error("Variante non disponibile per questo modello.")
    image = args.image.read_bytes()
    usb.validate_image(model, image)
    if model == "OSPTEK_TOUCH_42":
        if usb.osptek_project_version(image[80:112].split(b"\0", 1)[0]) != version:
            parser.error("La versione nell’immagine Osptek non corrisponde al pacchetto.")
    elif model == "RLCD_MONO_42":
        app_version = image[48:80].split(b"\0", 1)[0].decode("ascii", errors="replace")
        cron_c_splash = {
            "RC3.9.8-PitWall": "RLCD RC3.9.6-PitWall-cron-C",
            "RC3.9.9-PitWall": "RLCD RC3.9.9-PitWall-cron-C",
        }.get(version)
        cron_c = (cron_c_splash is not None and app_version == version
                  and (cron_c_splash + "\0").encode() in image)
        if f"RLCD {version}\0".encode() not in image and not cron_c:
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
    minimum = (usb.minimum_release(model, channel) if channel == "n16r8"
               else "1.0.0" if channel == "pinout-v2" else usb.DOWNLOAD_VERSIONS[model])
    limit = usb.MODELS[model][1]
    catalog.verify_catalog(envelope, model, limit, version.partition("-")[0] if args.historical else minimum, channel)
    target = args.destination / usb.CATALOG_DIRECTORY / model / channel
    latest = target / "catalog.json"
    if latest.exists() and not args.historical:
        previous_minimum = "1.0.1" if identity_guition else minimum
        previous = catalog.verify_catalog(latest.read_bytes(), model, limit, previous_minimum, channel)
        replaces_legacy = identity_guition and previous["version"].startswith("RC")
        if not replaces_legacy and usb.release_number(version) < usb.release_number(previous["version"]):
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
    if not args.historical:
        latest.write_bytes(envelope)


if __name__ == "__main__":
    main()
