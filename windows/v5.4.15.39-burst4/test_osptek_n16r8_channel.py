import unittest
from unittest.mock import Mock

import goats_firmware_usb as usb
from goats_firmware_inventory import candidates
from test_osptek_pinout import application_header


class N16R8ChannelTests(unittest.TestCase):
    def test_application_markers_select_only_the_matching_channel(self):
        for project, version in (
            (b"goats-osptek-n16r8-pw-v110", "1.1.0"),
            (b"goats-osptek-n16r8-pw-v111", "1.1.1"),
        ):
            header = application_header(project)
            loader = Mock(read_flash=Mock(return_value=header))
            self.assertEqual(usb.require_osptek_channel(loader, usb.APP_OFFSET, "n16r8"), version)
            for channel in ("pinout-v2", "standard"):
                with self.assertRaises(ValueError):
                    usb.require_osptek_channel(loader, usb.APP_OFFSET, channel)

        for project in (b"goats-osptek-v2-v100", b"goats-osptek-v3-v100", b"goats-osptek-rc33-v011"):
            loader = Mock(read_flash=Mock(return_value=application_header(project)))
            with self.assertRaises(ValueError):
                usb.require_osptek_channel(loader, usb.APP_OFFSET, "n16r8")
        with self.assertRaises(ValueError):
            usb.catalog.channel_for_version("1.1.1", "GUITION_43")

    def test_signed_inventory_uses_only_the_n16r8_path(self):
        model = "OSPTEK_TOUCH_42"
        tree = {"tree": [
            {"type": "blob", "path": f"signed-v4/{model}/{channel}/GOATS-{model}-1.1.1.bin", "sha": "a" * 40}
            for channel in ("n16r8", "pinout-v2")
        ]}
        rows = candidates("rc3-usb-packages", tree)
        self.assertEqual([(r["model"], r["version"], r["channel"]) for r in rows],
                         [(model, "1.1.1", "n16r8")])

    def test_real_v100_factory_detects_n16r8_despite_shared_display_version(self):
        from pathlib import Path
        from unittest.mock import patch

        root = Path(__file__).resolve().parents[2] / "firmware/osptek-rlcd-42-touch"
        for variant, channel in (("GOATS_OSPTEK_V100_N16R8", "n16r8"), ("GOATS_OSPTEK_V100", "pinout-v2")):
            image = (root / variant / "download" / f"{variant}.factory.bin").read_bytes()
            loader = Mock(read_flash=Mock(side_effect=lambda address, size: image[address:address + size]))
            with patch.object(usb, "connect_bootloader") as boot, patch.object(usb, "check_device"):
                boot.return_value.__enter__.return_value.run_stub.return_value = loader
                self.assertEqual(usb.detect_device("COM7", include_version=True),
                                 ("OSPTEK_TOUCH_42", channel, "1.0.0"))
            self.assertEqual(usb.require_osptek_channel(loader, usb.APP_OFFSET, channel), "1.0.0")
            with self.assertRaises(ValueError):
                usb.require_osptek_channel(loader, usb.APP_OFFSET, "pinout-v2" if channel == "n16r8" else "n16r8")
