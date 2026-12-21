"""List application images on main that can be added to signed-v4."""

import argparse
from hashlib import sha256
from pathlib import Path

import goats_firmware_catalog as catalog
import goats_firmware_usb as usb


MODELS = {
    "GUITION_43": ("guition-43", "1.0.1"),
    "RLCD_MONO_42": ("rlcd-42", "RC1"),
    "OSPTEK_TOUCH_42": ("osptek-rlcd-42-touch", "0.0.1"),
}


def release_order(version):
    number = version.partition("-")[0]
    return (not number.startswith("RC"), catalog.version_number(number))


def signed_entry(path, model, channel, minimum):
    if path.exists():
        return catalog.verify_catalog(path.read_bytes(), model, usb.MODELS[model][1], minimum, channel)
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distribution", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    pending, historical, conflicts = [], [], []

    for model, (folder, minimum) in MODELS.items():
        prefix = f"GOATS-{model}-"
        for binary in (root / "firmware" / folder / "usb").glob(f"{prefix}*.bin"):
            version = binary.stem.removeprefix(prefix)
            channel = catalog.channel_for_version(version, model)
            if channel == "pinout-v2":
                minimum_for_channel = "1.0.0"
            elif channel == "n16r8":
                minimum_for_channel = usb.minimum_release(model, channel)
            else:
                minimum_for_channel = minimum
            directory = args.distribution / "signed-v4" / model / channel
            sidecar = directory / f"{binary.stem}.catalog.json"
            current = signed_entry(directory / "catalog.json", model, channel, minimum_for_channel)
            archived = signed_entry(sidecar, model, channel, minimum_for_channel)
            if archived and archived["version"] != version:
                raise ValueError(f"Versione inattesa nel manifesto firmato: {sidecar}")
            signed = archived or (current if current and current["version"] == version else None)
            row = (model, version, channel)
            if signed:
                if signed["sha256"] != sha256(binary.read_bytes()).hexdigest():
                    conflicts.append(row)
            elif current and release_order(version) < release_order(current["version"]):
                historical.append(row)
            else:
                pending.append(row)

    print("## Firmware da firmare\n")
    if pending:
        print("| Modello | Versione | Variante |")
        print("| --- | --- | --- |")
        for model, version, channel in sorted(pending, key=lambda row: (row[0], release_order(row[1]))):
            print(f"| `{model}` | `{version}` | `{channel}` |")
        print("\nCopia modello e versione in **Pubblica firmware signed-v4 → Run workflow**.")
    else:
        print("Nessuna nuova versione in attesa di firma.")
    for label, rows in (
        ("Versioni precedenti all’indice attuale, candidabili soltanto per l’archivio.", historical),
        ("Versioni già firmate con un binario diverso.", conflicts),
    ):
        if rows:
            print(f"\n{label}\n")
            for model, version, _ in sorted(rows):
                print(f"- `{model}` · `{version}`")


if __name__ == "__main__":
    main()
