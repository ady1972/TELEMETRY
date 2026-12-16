import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, Mock
from PySide6.QtCore import QSettings, QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication
import goats_firmware_inventory as inv
import goats_firmware_inventory_ui as ui

DATE='2026-12-16T13:50:19Z'
PATH='firmware/rlcd-42/usb/GOATS-RLCD_MONO_42-RC3.9.7-PitWall.bin'
def tree(*paths):return dict(tree=[dict(type='blob',path=p,sha='a'*40) for p in paths],truncated=False)
ROW=inv.candidates('main',tree(PATH))[0]

class InventoryTests(unittest.TestCase):
    def test_all_models_variants_and_archives_deduplicated(self):
        distribution=tree('GOATS-RLCD_MONO_42-RC3.bin',
            'signed-v4/RLCD_MONO_42/pitwall/GOATS-RLCD_MONO_42-RC3.9.7-PitWall.bin',
            'signed-v4/GUITION_43/standard/GOATS-GUITION_43-1.0.23.bin',
            'signed-v4/OSPTEK_TOUCH_42/standard/GOATS-OSPTEK_TOUCH_42-0.0.11.bin')
        main=tree(PATH,'firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V004/download/GOATS_OSPTEK_V004.factory.bin',
            'windows/v5.4.15.27-burst4/firmware/GOATS-RLCD_MONO_42-RC3.9.6-PitWall.bin',
            'windows/v5.4.15.32-burst4/firmware/GOATS-RLCD_MONO_42-RC3.9.6-PitWall.bin')
        def api(path,params):
            if path.startswith('/git/trees/'):return main if path.endswith('/main') else distribution
            return [dict(commit=dict(committer=dict(date=DATE)))]
        with patch.object(inv,'get_json',side_effect=api):rows,warning=inv.fetch_inventory()
        self.assertEqual(len(rows),6);self.assertFalse(warning)
        self.assertEqual({r['model'] for r in rows},set(inv.MODELS))
        self.assertEqual(sum(r['version']=='RC3.9.7-PitWall' for r in rows),1)
        self.assertEqual(next(r for r in rows if r['version']=='RC3.9.6-PitWall')['path'].split('/')[1],'v5.4.15.27-burst4')
        self.assertTrue(all(r['published_at']==DATE for r in rows))
    def test_dates_reused_only_for_identical_blob(self):
        cached=[dict(ROW,published_at=DATE)]
        with patch.object(inv,'get_json',side_effect=[tree(),tree(PATH)]) as api:
            rows,warning=inv.fetch_inventory(cached)
        self.assertEqual(api.call_count,2);self.assertEqual(rows[0]['published_at'],DATE)
        with patch.object(inv,'get_json',side_effect=[tree(),dict(tree=[dict(type='blob',path=PATH,sha='b'*40)]),[dict(commit=dict(committer=dict(date='2026-12-17T00:00:00Z')))]]):
            rows,_=inv.fetch_inventory(cached)
        self.assertEqual(rows[0]['published_at'],'2026-12-17T00:00:00Z')
    def test_missing_dates_not_invented_and_truncated_tree_rejected(self):
        with patch.object(inv,'get_json',side_effect=[tree(),tree(PATH),ValueError('rate limit')]):
            rows,warning=inv.fetch_inventory()
        self.assertIsNone(rows[0]['published_at']);self.assertTrue(warning)
        with self.assertRaises(ValueError):inv.candidates('main',dict(tree=[],truncated=True))
    def test_foreign_models_and_wrong_channels_ignored(self):
        rows=inv.candidates('rc3-usb-packages',tree(
            'signed-v4/GUITION_43/pitwall/GOATS-RLCD_MONO_42-RC3.9.7-PitWall.bin',
            'signed-v4/RLCD_MONO_42/standard/GOATS-RLCD_MONO_42-RC3.9.7-PitWall.bin',
            'GOATS-UNKNOWN-RC3.bin','GOATS-RT-Manager-Windows-V5.zip'))
        self.assertFalse(rows)
    def test_public_request_has_no_account_credentials_and_rate_limit_clear(self):
        response=Mock(status_code=200,content=b'{}');response.json.return_value={}
        with patch.object(inv.requests,'get',return_value=response) as get:
            self.assertEqual(inv.get_json('/commits'),{})
        self.assertNotIn('Authorization',get.call_args.kwargs['headers'])
        response.status_code=403
        with patch.object(inv.requests,'get',return_value=response):
            with self.assertRaisesRegex(ValueError,'Limite'):inv.get_json('/commits')

class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup)
        self.settings=QSettings(str(Path(self.temp.name)/'inventory.ini'),QSettings.IniFormat)
    def cleanup_widget(self, widget):
        widget.close()
        widget.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)
    def dialog(self):
        with patch.object(ui,'Thread'),patch.object(ui,'QSettings',return_value=self.settings):
            dialog=ui.FirmwareListDialog()
        self.addCleanup(self.cleanup_widget,dialog)
        return dialog
    def test_offline_list_all_models_dates_and_read_only(self):
        d=self.dialog();self.assertGreater(d.table.rowCount(),0)
        models={d.table.item(i,0).text() for i in range(d.table.rowCount())}
        self.assertEqual(models,set(inv.MODELS.values()))
        count=d.table.rowCount();d.received(None,'Rete non disponibile')
        self.assertEqual(d.table.rowCount(),count);self.assertIn('salvato',d.status.text())
        d.received([dict(ROW,published_at=DATE)],'')
        self.assertEqual(d.table.item(0,3).text(),'2026-12-16 13:50')
        self.assertEqual(json.loads(self.settings.value('snapshot'))[0]['published_at'],DATE)
    def test_corrupt_cache_falls_back_and_close_ignores_late_results(self):
        self.settings.setValue('snapshot','not JSON')
        d=self.dialog();self.assertGreater(d.table.rowCount(),0)
        d.reject();previous=d.table.rowCount();d.received([], '')
        self.assertTrue(d.cancelled.is_set());self.assertEqual(d.table.rowCount(),previous)
    def test_account_button_opens_one_dialog_on_click_only(self):
        from goats_account import Account
        account=Account();self.addCleanup(self.cleanup_widget,account)
        self.assertEqual(account.firmware_list.text(),'Firmware disponibili per modello')
        self.assertIsNone(account.firmware_list_dialog)
        with patch.object(ui,'Thread'),patch.object(ui,'QSettings',return_value=self.settings):
            account.firmware_list.click()
            dialog=account.firmware_list_dialog
            self.assertIsNotNone(dialog);account.firmware_list.click()
            self.assertIs(account.firmware_list_dialog,dialog)
        dialog.reject();self.assertIsNone(account.firmware_list_dialog)

if __name__=='__main__':unittest.main()
