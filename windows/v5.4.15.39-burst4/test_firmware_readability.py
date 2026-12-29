import unittest
from unittest.mock import patch

from PySide6.QtCore import QCoreApplication, QEvent, Qt
from PySide6.QtGui import QTextCursor
from PySide6.QtWidgets import QApplication, QTextEdit
import test_goats_update_policy as policy


class ReadabilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        for name in ('goats_firmware_usb_ui.ReleaseLoader.start', 'goats_firmware_notices.Thread',
                     'goats_firmware_inventory_ui.Thread'):
            mock = patch(name)
            mock.start()
            self.addCleanup(mock.stop)
        helper = policy.ProcessFlowTests()
        helper.app = self.app
        self.window = helper.setup_panel()
        helper.identify_and_choose(self.window)
        self.controls = self.window.firmware_controls
        self.window.setStyleSheet('QWidget { font-size: 10pt; } QPushButton { padding: 8px 12px; }')
        self.window.resize(810, 580) # Available page area at the Manager's 1100x700 minimum.
        self.window.show()
        self.app.processEvents()

    def tearDown(self):
        self.window.goats_account.deleteLater()
        self.window.close()
        self.window.deleteLater()
        QCoreApplication.sendPostedEvents(None, QEvent.DeferredDelete)

    def test_both_readouts_show_multiple_lines_at_small_and_large_sizes(self):
        for size in ((810, 580), (1300, 850)):
            self.window.resize(*size)
            self.app.processEvents()
            for name in ('changelog', 'log'):
                editor = self.controls[name]
                self.assertIsInstance(editor, QTextEdit)
                self.assertTrue(editor.isVisible())
                self.assertTrue(editor.isReadOnly())
                lines = editor.viewport().height() // editor.fontMetrics().lineSpacing()
                self.assertGreaterEqual(lines, 6, (size, name, lines))
            self.assertEqual(self.controls['page_split'].orientation(), Qt.Horizontal)
            self.assertEqual(self.controls['readouts'].orientation(), Qt.Vertical)
            self.assertFalse(self.controls['readouts'].childrenCollapsible())
            self.assertGreaterEqual(self.window.width(), self.window.minimumSizeHint().width())

    def test_changelog_and_log_scroll_independently(self):
        notes, log = self.controls['changelog'], self.controls['log']
        notes.setPlainText('\n'.join('Novità ' + str(i) for i in range(80)))
        self.window.firmware_update_process.feed('\n'.join('Writing ' + str(i) for i in range(160))+'\n')
        self.app.processEvents()
        notes.verticalScrollBar().setValue(12)
        log.verticalScrollBar().setValue(0)
        position = notes.verticalScrollBar().value()
        self.window.firmware_update_process.feed('Writing at 0x00123456... (75 %)\n')
        self.app.processEvents()
        self.assertEqual(notes.verticalScrollBar().value(), position)
        self.assertEqual(log.verticalScrollBar().value(), 0)
        self.assertIn('(75 %)', log.toPlainText())

    def test_output_appends_at_end_preserving_selection_and_follows_only_at_bottom(self):
        log = self.controls['log']
        log.clear()
        process = self.window.firmware_update_process
        process.feed('\n'.join('Flash line '+str(i) for i in range(150))+'\n')
        self.app.processEvents()
        self.assertEqual(log.verticalScrollBar().value(), log.verticalScrollBar().maximum())
        cursor = log.textCursor()
        cursor.movePosition(QTextCursor.Start)
        cursor.movePosition(QTextCursor.NextWord, QTextCursor.KeepAnchor)
        log.setTextCursor(cursor)
        log.verticalScrollBar().setValue(0)
        selected = log.textCursor().selectedText()
        process.feed('Final verification\n')
        self.assertTrue(log.toPlainText().endswith('Final verification\n'))
        self.assertEqual(log.textCursor().selectedText(), selected)
        self.assertEqual(log.verticalScrollBar().value(), 0)
        log.verticalScrollBar().setValue(log.verticalScrollBar().maximum())
        process.feed('Done\n')
        self.assertEqual(log.verticalScrollBar().value(), log.verticalScrollBar().maximum())

if __name__ == '__main__':
    unittest.main()
