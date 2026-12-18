"""Offline regression tests for the Osptek wiring boundary."""
import base64
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import Mock, patch

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

import goats_firmware_usb as usb
from goats_device_identity import Identity, identify
from test_goats_update_policy import BASE, KEY, SESSION, UID, row
from goats_update_access import Access, validate_owned_row

MODEL = "OSPTEK_TOUCH_42"
APP = (Path(__file__).resolve().parents[2] /
       "firmware/osptek-rlcd-42-touch/usb/GOATS-OSPTEK_TOUCH_42-1.0.0.bin")
# RFC 8032 test vector. This is a public test fixture, never a production key.
KEY_FIXTURE = bytes.fromhex("9d61b19deffd5a60ba844af492ec2cc44449c5697b326919703bac031cae7f60")
T42 = Identity("T42", "112233445566", "GOATS-T42-000001", "BETA")


def application_header(project):
    header = bytearray(APP.read_bytes()[:112])
    header[80:112] = project.ljust(32, b"\0")
    return bytes(header)


class OsptekPinoutTests(unittest.TestCase):
    def test_application_disambiguates_guition_and_supports_only_known_pinouts(self):
        image = APP.read_bytes()
        usb.validate_image(MODEL, image)
        self.assertEqual(usb.osptek_project_version(image[80:112].split(b"\0")[0]), "1.0.0")
        with self.assertRaises(ValueError):
            usb.validate_image("GUITION_43", image)
        for project, channel, allowed in (
            (b"goats-osptek-v2-v100", "pinout-v2", True),
            (b"goats-osptek-rc33-v0100", "pinout-v2", True),
            (b"goats-osptek-rc33-v011", "standard", True),
            (b"goats-osptek-rc33-v011", "pinout-v2", False),
            (b"goats-osptek-v2-v100", "standard", False),
            (b"goats-osptek-rc33-v012", "standard", False),
            (b"unknown-osptek", "pinout-v2", False),
        ):
            with self.subTest(project=project, channel=channel):
                loader = Mock(read_flash=Mock(return_value=application_header(project)))
                if allowed:
                    usb.require_osptek_channel(loader, usb.APP_OFFSET, channel)
                else:
                    with self.assertRaises(ValueError):
                        usb.require_osptek_channel(loader, usb.APP_OFFSET, channel)

    def test_signed_package_download_and_manual_channel_mismatch(self):
        key = Ed25519PrivateKey.from_private_bytes(KEY_FIXTURE)
        image = APP.read_bytes()
        manifest = dict(model=MODEL, version="1.0.0", size=len(image), sha256=sha256(image).hexdigest())
        def envelope(channel):
            payload = json.dumps(dict(schema=1, channel=channel, **manifest)).encode()
            return json.dumps(dict(payload=base64.b64encode(payload).decode(),
                                   signature=base64.b64encode(key.sign(payload)).decode())).encode()
        def fetch(url, limit):
            self.assertIn(f"/{MODEL}/pinout-v2/", url)
            if url.endswith("/catalog.json"):
                return envelope("pinout-v2")
            return json.dumps(manifest).encode() if url.endswith(".json") else image

        with TemporaryDirectory() as tmp, patch.object(usb.catalog, "PUBLIC_KEY", key.public_key().public_bytes_raw()):
            with patch.object(usb, "fetch_package_file", side_effect=fetch) as requested:
                package = usb.download_package(MODEL, Path(tmp), "pinout-v2")
                self.assertEqual(usb.load_firmware(MODEL, package), ("1.0.0", image))
                with self.assertRaises(ValueError):
                    usb.download_package(MODEL, Path(tmp), "standard", "1.0.0")
                self.assertEqual(requested.call_count, 3)
            package.with_suffix(".catalog.json").write_bytes(envelope("standard"))
            with self.assertRaises(ValueError):
                usb.load_firmware(MODEL, package)

    def test_manual_update_never_writes_to_other_wiring(self):
        device = Mock()
        device.run_stub.return_value.read_flash.return_value = application_header(b"goats-osptek-rc33-v011")
        boot = Mock()
        boot.__enter__ = Mock(return_value=device)
        boot.__exit__ = Mock(return_value=False)
        commit = Mock()
        with (patch.object(usb, "load_firmware", return_value=("1.0.0", APP.read_bytes())),
              patch.object(usb, "connect_bootloader", return_value=boot),
              patch.object(usb, "check_device"),
              patch.object(usb, "verify_boot_identity", return_value=(0, usb.APP_OFFSET)),
              patch.object(usb, "matches_installed_image", return_value=False),
              patch.object(usb, "esptool_main") as write):
            with self.assertRaisesRegex(ValueError, "cablaggio Osptek"):
                usb.update_firmware(MODEL, Path("manual.json"), "COM7", access=Access(BASE, KEY, SESSION, T42),
                                    commit=commit, allow_downgrade=True)
            commit.assert_not_called()
            write.assert_not_called()

    def test_registry_reuses_t42_identity_and_rejects_duplicate_rows(self):
        link = Mock(readline=Mock(return_value=b"GID_DATA T42 112233445566 GOATS-T42-000001 BETA\n"))
        for _ in range(2):
            self.assertEqual(identify(link), T42)
        self.assertEqual(validate_owned_row([row(T42)], UID, T42)["serial"], T42.serial)
        with self.assertRaises(ValueError):
            validate_owned_row([row(T42), row(T42)], UID, T42)

    def test_inventory_recognizes_v100_and_omits_wrong_catalog_path(self):
        from goats_firmware_inventory import candidates

        def tree(*paths):
            return {"tree": [{"type": "blob", "path": path, "sha": "a" * 40} for path in paths]}

        main = candidates("main", tree(
            "firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V100/download/GOATS_OSPTEK_V100.factory.bin"))
        catalog = candidates("rc3-usb-packages", tree(
            f"signed-v4/{MODEL}/pinout-v2/GOATS-{MODEL}-1.0.0.bin",
            f"signed-v4/{MODEL}/standard/GOATS-{MODEL}-1.0.0.bin"))
        self.assertEqual(len(main), 1)
        self.assertEqual(len(catalog), 1)
        for actual in (main[0], catalog[0]):
            self.assertEqual((actual["model"], actual["version"], actual["channel"]),
                             (MODEL, "1.0.0", "pinout-v2"))
