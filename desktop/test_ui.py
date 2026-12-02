import os

os.environ["QT_QPA_PLATFORM"] = "offscreen"
import unittest
import tempfile
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
from app import Window, configure_fonts


class UiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        cls.app.setStyle("Fusion")
        configure_fonts()

    def test_tabs_keep_geometry_and_settings_toggle(self):
        from v3 import WindowV3
        from PySide6.QtCore import Qt,QPointF,QEvent
        from PySide6.QtGui import QMouseEvent
        with tempfile.TemporaryDirectory() as temp:
            window=WindowV3(data_root=Path(temp));window.show();self.app.processEvents()
            for tabs in (window.tabs,window.library_tabs):
                before=[tabs.tabBar().tabRect(i).size() for i in range(tabs.count())]
                for i in range(tabs.count()):
                    tabs.setCurrentIndex(i);self.app.processEvents()
                    self.assertEqual(before,[tabs.tabBar().tabRect(j).size() for j in range(tabs.count())])
            window.settings_menu();self.app.processEvents();menu=window._settings_popup
            self.assertTrue(menu.isVisible())
            self.assertFalse(any('permisos' in action.text().lower() for action in menu.actions()))
            window.settings_menu();self.assertFalse(menu.isVisible())
            window.settings_menu();self.app.processEvents()
            global_point=window.gear.mapToGlobal(window.gear.rect().center())
            event=QMouseEvent(QEvent.MouseButtonPress,QPointF(menu.mapFromGlobal(global_point)),QPointF(global_point),Qt.LeftButton,Qt.LeftButton,Qt.NoModifier)
            self.app.sendEvent(menu,event)
            self.assertFalse(menu.isVisible());self.assertTrue(menu.testAttribute(Qt.WA_NoMouseReplay))
            window.close()

    def test_camera_settings_only_shown_on_failure(self):
        from app import CameraDialog
        from unittest.mock import patch,MagicMock
        with tempfile.TemporaryDirectory() as temp,patch('app.QTimer.singleShot'),patch('cv2.VideoCapture') as capture:
            camera=MagicMock();camera.isOpened.return_value=False;capture.return_value=camera
            dialog=CameraDialog(temp,None)
            self.assertTrue(dialog.camera_settings.isHidden())
            dialog.start();self.assertFalse(dialog.camera_settings.isHidden())
            with patch('app.os.startfile') as open_settings:
                dialog.camera_settings.click();open_settings.assert_called_once_with('ms-settings:privacy-webcam')
            dialog.reject();camera.release.assert_called_once()

    def test_theme_order_and_all_tools(self):
        with tempfile.TemporaryDirectory() as temp:
            settings = QSettings(str(Path(temp) / "prefs.ini"), QSettings.IniFormat)
            window = Window(settings)
            window.show()
            self.app.processEvents()
            window.add_item(
                window.scan_files,
                str(Path(__file__).parent / "qa" / "foto.png"),
                "Hoja de prueba",
            )
            window.scan_files.setCurrentRow(0)
            self.app.processEvents()
            window.grab().save(
                str(Path(__file__).parent / "qa" / "escritorio-claro.png")
            )
            window.toggle_theme()
            self.app.processEvents()
            self.assertTrue(settings.value("dark", False, type=bool))
            window.grab().save(
                str(Path(__file__).parent / "qa" / "escritorio-oscuro.png")
            )
            window.tabs.setCurrentIndex(1)
            for i in range(4):
                window.operation.setCurrentIndex(i)
                self.app.processEvents()
            window.operation.setCurrentIndex(0)
            window.add_item(window.tool_files, "uno.pdf")
            window.add_item(window.tool_files, "dos.pdf")
            window.tool_files.setCurrentRow(1)
            window.move(window.tool_files, -1)
            self.assertEqual(window.paths(window.tool_files), ["dos.pdf", "uno.pdf"])
            self.app.processEvents()
            window.grab().save(str(Path(__file__).parent / "qa" / "gestor-pdf.png"))
            window.scan_files.clear()
            window.close()
            reopened = Window(
                QSettings(str(Path(temp) / "prefs.ini"), QSettings.IniFormat)
            )
            self.assertTrue(reopened.settings.value("dark", False, type=bool))
            reopened.close()


if __name__ == "__main__":
    unittest.main(verbosity=2)
