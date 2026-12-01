"""Regression coverage for precise geometry, adaptive layouts and encrypted PDF batches."""
import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import unittest,tempfile,hashlib,time
from pathlib import Path
from PIL import Image,ImageDraw
from pypdf import PdfReader,PdfWriter
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication
from PySide6.QtTest import QTest
from modern_editor import LayoutEditor
from v3 import WindowV3
import core,i18n


class ModernTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication([]);cls.app.setStyle('Fusion')
        from app import configure_fonts
        configure_fonts()
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name);self.image=self.root/'page.png'
        image=Image.new('RGB',(300,500),'white');ImageDraw.Draw(image).rectangle((0,0,90,120),fill='red');image.save(self.image);i18n.language='es'
    def tearDown(self):self.temp.cleanup()
    def wait_preview(self,window):
        deadline=time.monotonic()+10
        while window.pdf_preview.running() and time.monotonic()<deadline:self.app.processEvents();time.sleep(.01)
        self.app.processEvents();self.assertFalse(window.pdf_preview.running())
    def test_units_precise_controls_and_compact_editor(self):
        editor=LayoutEditor([str(self.image)]*2,None);editor.resize(820,570);editor.show();self.app.processEvents()
        self.assertLessEqual(editor.height(),570)
        # Qt stylesheet regressions can leave numeric text in a one-pixel edit field.
        self.assertGreater(editor.w.lineEdit().width(),30)
        self.assertGreater(editor.values['scale'].lineEdit().width(),30)
        before=dict(editor.specs[0])
        editor.units[0].setCurrentText('inch');self.assertEqual(editor.units[1].currentText(),'inch')
        self.assertAlmostEqual(before['width'],editor.specs[0]['width'])
        editor.w.setValue(8);self.assertAlmostEqual(editor.specs[0]['width'],576)
        self.assertEqual(editor.specs[0]['format'],'Custom')
        editor.units[1].setCurrentText('px');editor.w.setValue(800);editor.h.setValue(400)
        self.assertEqual(editor.specs[0]['pixelsWide'],800);self.assertEqual(editor.specs[0]['pixelsHigh'],400)
        slider=editor.controls['x'];slider.setFocus();QTest.keyClick(slider,Qt.Key_Right)
        self.assertEqual(editor.values['x'].value(),1);self.assertAlmostEqual(editor.specs[0]['x'],.01)
        editor.values['scale'].setValue(75);self.assertEqual(editor.controls['scale'].value(),75)
        editor.change(1);editor.change(-1);self.assertEqual(editor.values['scale'].value(),75)
        editor.close()
    def test_rotations_export_match_and_do_not_touch_source(self):
        editor=LayoutEditor([str(self.image)],None);before=self.image.read_bytes();size=editor.size()
        editor.rotate('scan');self.assertEqual(editor.specs[0]['scanRotation'],90)
        self.assertGreater(editor.pixmap.width(),editor.pixmap.height())
        editor.rotate('paper');self.assertGreater(editor.specs[0]['width'],editor.specs[0]['height']);self.assertEqual(editor.size(),size)
        editor.rotations['scan'][0].setCurrentText('45');editor.rotate('scan')
        core.layout_pdf([self.image],self.root/'out.pdf',editor.specs)
        core.layout_images([self.image],self.root/'images',editor.specs)
        self.assertEqual(self.image.read_bytes(),before)
        with core.layout_source(self.image,editor.specs[0]) as rotated:self.assertEqual((rotated.width,rotated.height),(editor.pixmap.width(),editor.pixmap.height()))
        with Image.open(self.root/'images/Pagina-001.png') as image:self.assertEqual(image.size,(editor.specs[0]['pixelsWide'],editor.specs[0]['pixelsHigh']))
        page=PdfReader(self.root/'out.pdf').pages[0];self.assertAlmostEqual(float(page.mediabox.width),editor.specs[0]['width'],places=3)
        editor.close()
    def test_batch_reports_all_protected_and_never_bypasses_open_password(self):
        paths=[]
        for name,password in [('permissions',''),('locked','secret')]:
            path=self.root/(name+'.pdf')
            with PdfWriter() as writer:writer.add_blank_page(100,200);writer.encrypt(password,owner_password='owner');writer.write(path)
            paths.append(path)
        findings=core.inspect_pdf_access(paths);self.assertEqual([f['kind'] for f in findings],['restricted','password'])
        target=self.root/'merged.pdf';target.write_bytes(b'previous')
        with self.assertRaises(ValueError):core.merge_pdfs(paths,target,allow_restricted=True)
        self.assertEqual(target.read_bytes(),b'previous')
        core.merge_pdfs(paths,target,allow_restricted=True,passwords={str(paths[1]):'secret'})
        self.assertEqual(len(PdfReader(target).pages),2)
        self.assertTrue(PdfReader(paths[1]).is_encrypted)
    def test_pdf_preview_navigation_and_latest_selection(self):
        window=WindowV3(data_root=self.root/'data');window.resize(900,640);window.show();window.tabs.setCurrentIndex(1)
        pdf=self.root/'two.pdf';core.images_to_pdf([self.image,self.image],pdf,'A4')
        window.add_item(window.tool_files,pdf);window.tool_files.setCurrentRow(0);self.wait_preview(window)
        self.assertEqual(window.pdf_preview.count,2);self.assertIsNotNone(window.pdf_preview.canvas.pixmap)
        window.pdf_preview.change(1);self.wait_preview(window);self.assertEqual(window.pdf_preview.page,1)
        window.pdf_preview.select(pdf);window.pdf_preview.select(self.image);self.wait_preview(window)
        self.assertEqual(window.pdf_preview.count,1)
        window.close()

    def test_aes_password_and_permissions_use_bundled_pdfium(self):
        fixtures=Path(__file__).parent/'fixtures'
        paths=[fixtures/'aes-permissions.pdf',fixtures/'aes-password.pdf']
        before=[p.read_bytes() for p in paths]
        self.assertEqual([x['kind'] for x in core.inspect_pdf_access(paths)],['restricted','password'])
        with self.assertRaises(ValueError):core.merge_pdfs(paths,self.root/'aes.pdf',allow_restricted=True)
        self.assertFalse((self.root/'aes.pdf').exists())
        core.merge_pdfs(paths,self.root/'aes.pdf',allow_restricted=True,passwords={str(paths[1]):'fixture-password'})
        self.assertEqual(len(PdfReader(self.root/'aes.pdf').pages),2)
        self.assertEqual(before,[p.read_bytes() for p in paths])

    def test_oblique_sheet_clipping_and_inverse_rotation(self):
        editor=LayoutEditor([str(self.image)],None);original=dict(editor.specs[0])
        editor.rotations['paper'][0].setCurrentText('45');editor.rotate('paper')
        polygon=core.paper_polygon(editor.specs[0]);self.assertGreater(polygon[0][0],0)
        self.assertAlmostEqual(polygon[0][1],0,places=6)
        core.layout_images([self.image],self.root/'oblique',editor.specs)
        core.layout_pdf([self.image],self.root/'oblique.pdf',editor.specs)
        with Image.open(self.root/'oblique/Pagina-001.png') as image:self.assertEqual(image.getpixel((0,0)),(255,255,255))
        editor.rotations['paper'][1].setCurrentIndex(1);editor.rotate('paper')
        self.assertAlmostEqual(editor.specs[0]['width'],original['width']);self.assertAlmostEqual(editor.specs[0]['height'],original['height'])
        editor.close()

    def test_all_languages_fit_compact_editor_without_horizontal_scroll(self):
        from PySide6.QtWidgets import QScrollArea
        window=WindowV3(data_root=self.root/'languages')
        for code in i18n.CODES:
            i18n.language=code
            editor=LayoutEditor([str(self.image)],window);editor.resize(768,600);editor.show();self.app.processEvents()
            self.assertEqual(editor.findChild(QScrollArea).horizontalScrollBar().maximum(),0,code)
            editor.close()
        window.close();i18n.language='es'

if __name__=='__main__':unittest.main(verbosity=2)
