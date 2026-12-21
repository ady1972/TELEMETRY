"""Check the real Osptek factory layout, local package and signed download path."""
from base64 import b64encode
from hashlib import sha256
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

ROOT = Path(__file__).resolve().parents[2]
MANAGER = ROOT / "windows/old versions/v5.4.15.25-burst4"
sys.path.insert(0, str(MANAGER))
import goats_firmware_catalog as catalog
import goats_firmware_usb as usb

MODEL = "OSPTEK_TOUCH_42"
VERSION = "0.0.11"
MANIFEST = MANAGER / f"firmware/GOATS-{MODEL}-{VERSION}.json"
FACTORY = (
    ROOT / "firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V011/download/GOATS_OSPTEK_V011.factory.bin"
).read_bytes()


class SimulatedFlash:
    def __init__(self, *, project=None, slot=0):
        self.project = project
        self.slot = slot

    def read_flash(self, address, length):
        if address == usb.OTA_DATA_OFFSET:
            if self.slot == 0:
                return b"\xff" * length
            from zlib import crc32
            seq = (2).to_bytes(4, "little")
            data = usb.OTA_SELECTOR.pack(2, 2, crc32(seq, 0xFFFFFFFF))
            return data.ljust(length, b"\xff")
        if address in (0x10000, 0x3D0000):
            assert address == 0x10000 + self.slot * 0x3C0000
            header = FACTORY[0x10000:0x10000 + length]
            if self.project is not None:
                header = header[:80] + self.project.ljust(32, b"\0")
            return header
        return FACTORY[address:address + length]


class OsptekUSBTests(unittest.TestCase):
    def test_detects_same_model_on_multiple_devices_and_both_slots(self):
        for slot in (0, 1):
            with self.subTest(slot=slot):
                self.assertEqual(
                    usb.firmware_target(SimulatedFlash(slot=slot), include_version=True),
                    (MODEL, slot, 0x10000 + slot * 0x3C0000, VERSION),
                )
        self.assertEqual(
            usb.firmware_target(SimulatedFlash(project=b"goats-osptek-rc33-v010"), include_version=True)[-1],
            "0.0.10",
        )
        with self.assertRaises(ValueError):
            usb.firmware_target(SimulatedFlash(project=b"goats-rlcd-mg902-rc2"))

    def test_package_matches_factory_application(self):
        version, image = usb.load_firmware(MODEL, MANIFEST)
        self.assertEqual(version, VERSION)
        self.assertEqual(image, FACTORY[0x10000:0x10000 + len(image)])
        with self.assertRaises(ValueError):
            usb.validate_image(MODEL, FACTORY)

    def test_online_package_requires_trusted_signature(self):
        meta = json.loads(MANIFEST.read_text())
        image = MANIFEST.with_suffix(".bin").read_bytes()
        self.assertEqual(meta["sha256"], sha256(image).hexdigest())
        key = Ed25519PrivateKey.generate()
        payload = json.dumps(dict(meta, schema=1, channel="standard")).encode()
        envelope = json.dumps({
            "payload": b64encode(payload).decode(),
            "signature": b64encode(key.sign(payload)).decode(),
        }).encode()
        def fetch(url, limit):
            self.assertIn(f"/signed-v3/{MODEL}/standard/", url)
            if url.endswith("/catalog.json"):
                return envelope
            if url.endswith(".json"):
                return MANIFEST.read_bytes()
            if url.endswith(".bin"):
                return image
            self.fail(url)

        with patch.object(usb, "fetch_package_file", side_effect=fetch), tempfile.TemporaryDirectory() as work:
            with self.assertRaisesRegex(ValueError, "Firma"):
                usb.download_package(MODEL, Path(work))
            with patch.object(catalog, "PUBLIC_KEY", key.public_key().public_bytes_raw()):
                package = usb.download_package(MODEL, Path(work))
                self.assertEqual(usb.load_firmware(MODEL, package)[0], VERSION)


if __name__ == "__main__":
    unittest.main()
