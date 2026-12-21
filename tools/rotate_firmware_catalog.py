"""Re-sign verified GOATS packages locally and export a publishable signed-v4 ZIP."""

import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
# Use the shipped legacy verifier, including its original key and pinned BINs.
sys.path.insert(0, str(ROOT / "windows/old versions/v5.4.15.25-burst4"))
import goats_firmware_catalog as legacy_catalog
import goats_firmware_usb as legacy_usb


def collect_packages(previous):
    roots = [previous, previous / "signed-v2", previous / "signed-v3"]
    manifests = list(roots[0].glob("GOATS-*.json"))
    for directory in roots[1:]:
        manifests.extend(sorted(directory.glob("*/*/GOATS-*.json")))
    manifests.append(
        ROOT / "windows/old versions/v5.4.15.25-burst4/firmware/GOATS-OSPTEK_TOUCH_42-0.0.11.json"
    )

    packages = {}
    for manifest in manifests:
        if manifest.name.endswith((".catalog.json", "-catalog.json")):
            continue
        model = json.loads(manifest.read_text(encoding="utf-8"))["model"]
        version, image = legacy_usb.load_firmware(model, manifest)
        identity = (model, legacy_catalog.channel_for_version(version), version)
        if identity in packages and packages[identity].with_suffix(".bin").read_bytes() != image:
            raise ValueError(f"Binari diversi per la stessa release: {identity}")
        packages[identity] = manifest

    expected = {(model, channel) for model, channels in legacy_catalog.CHANNELS.items() for channel in channels}
    if {identity[:2] for identity in packages} != expected:
        raise ValueError("Il checkout precedente non contiene tutti i modelli e canali GOATS.")
    return packages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("key", type=Path, help="Nuova chiave privata raw, conservata sul PC")
    parser.add_argument("previous", type=Path, help="Checkout del ramo rc3-usb-packages")
    parser.add_argument("output", type=Path, help="Nuovo file ZIP da pubblicare")
    args = parser.parse_args()
    packages = collect_packages(args.previous)
    latest = {}
    for model, channel, version in packages:
        group = (model, channel)
        if group not in latest or legacy_usb.release_number(version) > legacy_usb.release_number(latest[group]):
            latest[group] = version

    with tempfile.TemporaryDirectory() as work:
        staging = Path(work)
        for (model, channel, version), manifest in sorted(packages.items()):
            command = [
                sys.executable, str(ROOT / "tools/sign_firmware_catalog.py"),
                model, version, str(manifest.with_suffix(".bin")),
                str(args.key.resolve()), str(staging),
            ]
            if latest[(model, channel)] != version:
                command.append("--historical")
            subprocess.run(command, check=True)

        with ZipFile(args.output, "x", ZIP_DEFLATED) as bundle:
            for path in sorted((staging / "signed-v4").rglob("*")):
                if path.is_file():
                    bundle.write(path, path.relative_to(staging).as_posix())
    print(f"{len(packages)} pacchetti e {len(latest)} indici firmati: {args.output}")


if __name__ == "__main__":
    main()
