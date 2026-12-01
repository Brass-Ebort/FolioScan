"""Render synthetic fixtures only; never capture a user's PDFs or desktop."""
import os
os.environ['QT_QPA_PLATFORM']='offscreen'
import tempfile,time
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QSettings
from app import configure_fonts
from v3 import WindowV3
from modern_editor import LayoutEditor
import core,i18n

app=QApplication([]);app.setStyle('Fusion');configure_fonts()
out=Path(__file__).parents[3]/'Registros/Interfaz-PC/capturas';out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp);picture=root/'page.png';image=Image.new('RGB',(900,1250),'white');draw=ImageDraw.Draw(image)
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',30);large=ImageFont.truetype('C:/Windows/Fonts/segoeuib.ttf',52)
    draw.rectangle((60,65,840,78),fill='#235DA8');draw.text((60,110),'FolioScan',font=large,fill='#182B44')
    draw.text((60,210),'Documento de prueba',font=font,fill='#52647A')
    for i in range(12):draw.line((60,340+i*48,790-(i%3)*90,340+i*48),fill='#BCD0E7',width=7)
    draw.text((60,1100),'Vista previa · contenido sintético',font=font,fill='#52647A');image.save(picture)
    pdf=root/'Informe.pdf';core.images_to_pdf([picture,picture],pdf,'A4')
    for dark in (False,True):
        data=root/str(dark);data.mkdir();settings=QSettings(str(data/'prefs.ini'),QSettings.IniFormat);settings.setValue('language','es');settings.setValue('dark',dark)
        window=WindowV3(settings,data);window.show();app.processEvents();window.resize(900,640)
        window.add_item(window.scan_files,picture,'Página 1');window.scan_files.setCurrentRow(0);app.processEvents()
        window.grab().save(str(out/f'scanner-{dark}.png'))
        window.tabs.setCurrentIndex(1);window.add_item(window.tool_files,pdf);window.tool_files.setCurrentRow(0)
        deadline=time.monotonic()+10
        while window.pdf_preview.running() and time.monotonic()<deadline:app.processEvents();time.sleep(.01)
        app.processEvents();window.grab().save(str(out/f'pdf-{dark}.png'))
        editor=LayoutEditor([str(picture)]*2,window);editor.show();app.processEvents();editor.resize(900,650);app.processEvents()
        editor.grab().save(str(out/f'editor-{dark}.png'))
        editor.rotate('paper');app.processEvents();editor.grab().save(str(out/f'editor-horizontal-{dark}.png'))
        editor.paper.showPopup();app.processEvents();editor.paper.view().window().grab().save(str(out/f'popup-{dark}.png'));editor.paper.hidePopup()
        editor.close();window.close();app.processEvents()
print(out)
