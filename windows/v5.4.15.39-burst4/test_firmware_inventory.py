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
    def setUp(self):
        mock = patch.object(inv,'filter_rows',side_effect=lambda rows,*args:rows)
        mock.start()
        self.addCleanup(mock.stop)
    def test_all_models_variants_and_archives_deduplicated(self):
        distribution=tree('GOATS-RLCD_MONO_42-RC3.bin',
            'signed-v4/RLCD_MONO_42/pitwall/GOATS-RLCD_MONO_42-RC3.9.7-PitWall.bin',
            'signed-v4/GUITION_43/standard/GOATS-GUITION_43-1.0.23.bin',
            'signed-v4/OSPTEK_TOUCH_42/standard/GOATS-OSPTEK_TOUCH_42-0.0.11.bin')
        # Use maintained package paths; the older bundles moved to old versions/.
        main=tree(PATH,'firmware/osptek-rlcd-42-touch/GOATS_OSPTEK_V004/download/GOATS_OSPTEK_V004.factory.bin',
            'windows/v5.4.15.38-burst4/firmware/GOATS-RLCD_MONO_42-RC3.9.6-PitWall.bin',
            'windows/v5.4.15.39-burst4/firmware/GOATS-RLCD_MONO_42-RC3.9.6-PitWall.bin')
        def api(path,params):
            if path.startswith('/git/trees/'):return main if path.endswith('/main') else distribution
            return [dict(commit=dict(committer=dict(date=DATE)))]
        with patch.object(inv,'get_json',side_effect=api):rows,warning=inv.fetch_inventory()
        self.assertEqual(len(rows),6);self.assertFalse(warning)
        self.assertEqual({r['model'] for r in rows},set(inv.MODELS))
        self.assertEqual(sum(r['version']=='RC3.9.7-PitWall' for r in rows),1)
        self.assertEqual(next(r for r in rows if r['version']=='RC3.9.6-PitWall')['path'].split('/')[1],'v5.4.15.38-burst4')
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
    def panel(self):
        with patch.object(ui,'QSettings',return_value=self.settings):
            panel=ui.FirmwareInventoryPanel()
        self.addCleanup(self.cleanup_widget,panel)
        return panel
    def test_offline_list_all_models_dates_and_read_only(self):
        p=self.panel();self.assertGreater(p.table.rowCount(),0)
        models={p.table.item(i,0).text() for i in range(p.table.rowCount())}
        self.assertEqual(models,set(inv.MODELS.values()))
        count=p.table.rowCount();p.received(None,'Rete non disponibile')
        self.assertEqual(p.table.rowCount(),count);self.assertIn('salvato',p.status.text())
        p.received([dict(ROW,published_at=DATE)],'')
        self.assertEqual(p.table.item(0,3).text(),'2026-12-16 13:50')
        self.assertEqual(json.loads(self.settings.value('snapshot_visible_v34'))[0]['published_at'],DATE)
    def test_filter_all_three_models_and_back_without_network(self):
        p=self.panel();all_count=p.table.rowCount()
        for model in inv.MODELS:
            with patch.object(ui,'fetch_inventory') as network:
                p.model.setCurrentIndex(p.model.findData(model))
                network.assert_not_called()
            self.assertGreater(p.table.rowCount(),0)
            self.assertTrue(p.table.isColumnHidden(0))
            for i in range(p.table.rowCount()):self.assertEqual(p.table.item(i,0).text(),inv.MODELS[model])
        p.model.setCurrentIndex(0)
        self.assertEqual(p.table.rowCount(),all_count);self.assertFalse(p.table.isColumnHidden(0))
    def test_filter_preserved_after_refresh_error_and_empty_results(self):
        p=self.panel();p.model.setCurrentIndex(p.model.findData('GUITION_43'))
        p.received([dict(ROW,published_at=DATE)],'')
        self.assertEqual(p.table.rowCount(),0);self.assertIn('0 di 1',p.status.text())
        p.received(None,'Rete non disponibile')
        self.assertEqual(p.model.currentData(),'GUITION_43');self.assertIn('salvato',p.status.text())
        p.model.setCurrentIndex(p.model.findData('RLCD_MONO_42'))
        self.assertEqual(p.table.rowCount(),1)
    def test_changelog_for_selected_version_and_missing_notes(self):
        p=self.panel();p.received([dict(ROW,published_at=DATE)],'')
        p.table.selectRow(0)
        self.assertIn('16 KiB',p.details.text());self.assertIn('RC3.9.7-PitWall',p.details.text())
        unknown=dict(ROW,version='RC99.1-PitWall')
        p.received([unknown],'')
        self.assertIn('non disponibili',p.table.item(0,5).text())
        self.assertNotIn('16 KiB',p.details.text())
    def test_corrupt_cache_falls_back(self):
        self.settings.setValue('snapshot_visible_v34','not JSON')
        self.assertGreater(self.panel().table.rowCount(),0)
    def test_account_contains_panel_and_refresh_at_startup(self):
        from goats_account import Account
        with patch.object(ui,'Thread') as thread,patch.object(ui,'QSettings',return_value=self.settings):
            account=Account();self.addCleanup(self.cleanup_widget,account)
            p=account.firmware_inventory
            self.assertIs(p.parent(),account)
            self.assertFalse(p.isWindow());self.assertEqual(thread.call_count,1)
            account.show();self.app.processEvents()
            self.assertEqual(thread.call_count,1)
            p.model.setCurrentIndex(1);self.assertEqual(thread.call_count,1)
            p.refresh();self.assertEqual(thread.call_count,1) # No concurrent refresh.
    def test_destroyed_panel_cancels_worker_and_ignores_late_signal(self):
        with patch.object(ui,'QSettings',return_value=self.settings):p=ui.FirmwareInventoryPanel()
        cancelled=p.cancelled
        p.deleteLater();QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete)
        self.assertTrue(cancelled.is_set())
        p.received([], '') # Must not touch a deleted QWidget.

if __name__=='__main__':unittest.main()
