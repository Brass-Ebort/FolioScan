"""Bounded-resolution PDF/image preview, with coalesced background rendering."""
from pathlib import Path
from PySide6.QtCore import Qt,QThread,Signal,QTimer,QRectF
from PySide6.QtGui import QPixmap,QPainter,QPainterPath,QPen,QColor
from PySide6.QtWidgets import QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QSizePolicy
from i18n import tr


class Render(QThread):
    result=Signal(int,object,int,str)
    def __init__(self,generation,path,page,parent):
        super().__init__(parent);self.generation=generation;self.path=path;self.page=page
    def run(self):
        from PIL.ImageQt import ImageQt
        import core
        import pypdfium2 as pdfium
        try:
            if Path(self.path).suffix.lower()=='.pdf':
                with core.PDFIUM_LOCK, pdfium.PdfDocument(self.path) as document:
                    count=len(document)
                    page=document[min(self.page,count-1)]
                    try:
                        bitmap=page.render(scale=min(1.5,1200/max(page.get_size())))
                        try:
                            image=bitmap.to_pil().convert('RGB')
                            try:result=ImageQt(image).copy()
                            finally:image.close()
                        finally:bitmap.close()
                    finally:page.close()
            else:
                count=1
                with core.normalized_image(self.path) as image:
                    image.thumbnail((1200,1200));result=ImageQt(image).copy()
            self.result.emit(self.generation,result,count,'')
        except Exception:
            self.result.emit(self.generation,None,0,tr('No se puede previsualizar este archivo. Puede requerir contraseña.'))


class Canvas(QWidget):
    def __init__(self):
        super().__init__();self.pixmap=None;self.message=tr('Selecciona un archivo para verlo')
        self.setMinimumSize(180,140);self.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Expanding)
    def paintEvent(self,event):
        painter=QPainter(self);painter.setRenderHint(QPainter.Antialiasing,True)
        rect=QRectF(self.rect()).adjusted(0.5,0.5,-0.5,-0.5)
        path=QPainterPath();path.addRoundedRect(rect,18,18)
        painter.fillPath(path,self.palette().base())
        dark=self.palette().window().color().lightness()<128
        painter.setPen(QPen(QColor('#456584' if dark else '#B8CBE0'),1))
        painter.drawPath(path)
        if self.pixmap:
            painter.setClipPath(path)
            shown=self.pixmap.scaled(max(1,self.width()-24),max(1,self.height()-24),Qt.KeepAspectRatio,Qt.SmoothTransformation)
            painter.drawPixmap((self.width()-shown.width())//2,(self.height()-shown.height())//2,shown)
        else:
            painter.setPen(self.palette().text().color());painter.drawText(self.rect().adjusted(16,16,-16,-16),Qt.AlignCenter|Qt.TextWordWrap,self.message)
        painter.end()


class DocumentPreview(QWidget):
    def __init__(self,parent=None):
        super().__init__(parent);self.setObjectName('documentPreview');self.path=None;self.page=0;self.count=0;self.generation=0;self.worker=None;self.pending=None
        outer=QVBoxLayout(self);self.canvas=Canvas();outer.addWidget(self.canvas,1)
        row=QHBoxLayout();self.previous=QPushButton('‹');self.next=QPushButton('›');self.number=QLabel('—');self.number.setAlignment(Qt.AlignCenter)
        self.previous.clicked.connect(lambda:self.change(-1));self.next.clicked.connect(lambda:self.change(1))
        self.previous.setAccessibleName(tr('Página anterior'));self.next.setAccessibleName(tr('Página siguiente'))
        row.addWidget(self.previous);row.addWidget(self.number,1);row.addWidget(self.next);outer.addLayout(row);self.update_nav()
    def update_nav(self):
        self.previous.setEnabled(self.page>0);self.next.setEnabled(self.page+1<self.count)
        self.number.setText(f'{self.page+1} / {self.count}' if self.count else '—')
    def select(self,path):
        self.path=str(path) if path else None;self.page=0;self.count=0;self.request()
    def change(self,delta):
        if self.path and 0<=self.page+delta<self.count:self.page+=delta;self.request()
    def request(self):
        self.generation+=1;self.canvas.pixmap=None
        self.canvas.message=tr('Cargando vista previa…') if self.path else tr('Selecciona un archivo para verlo');self.canvas.update();self.update_nav()
        self.pending=(self.generation,self.path,self.page) if self.path else None
        self.start_pending()
    def start_pending(self):
        if self.worker is not None or self.pending is None:return
        generation,path,page=self.pending;self.pending=None
        self.worker=Render(generation,path,page,self);self.worker.result.connect(self.result);self.worker.finished.connect(self.finished);self.worker.start()
    def result(self,generation,image,count,error):
        if generation!=self.generation:return
        self.count=count;self.canvas.pixmap=QPixmap.fromImage(image) if image is not None else None
        self.canvas.message=error;self.canvas.update();self.update_nav()
    def finished(self):
        self.worker.deleteLater();self.worker=None;self.start_pending()
    def running(self):
        return self.worker is not None
