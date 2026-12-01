"""Compact two-pane editor extending the existing, tested composition model."""
import math
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap,QDoubleValidator
from PySide6.QtWidgets import (QWidget,QVBoxLayout,QHBoxLayout,QGridLayout,QLabel,QPushButton,
    QSpinBox,QScrollArea,QSplitter,QDialogButtonBox,QSizePolicy)
from expressive import CleanCombo,fit_window
from layout_editor import LayoutEditor as LegacyEditor
from i18n import tr
import core


class LayoutEditor(LegacyEditor):
    def __init__(self,paths,parent):
        self.unit='mm';self.units=[];self.values={};self.ready=False
        super().__init__(paths,parent)
        for spec in self.specs:spec.update(width=210*72/25.4,height=297*72/25.4)
        outer=self.layout()
        # Reparent controls before disposing of the obsolete vertical layouts.
        controls=[self.preview,self.number,self.paper,self.output,self.w,self.h,self.pw,self.ph,*self.controls.values()]
        for widget in controls:widget.setParent(self)
        def clear(layout):
            while layout.count():
                item=layout.takeAt(0)
                if item.layout():clear(item.layout())
                elif item.widget() and item.widget() not in controls:item.widget().hide();item.widget().deleteLater()
        clear(outer)
        outer.setContentsMargins(16,16,16,12);outer.setSpacing(10)
        self.split=QSplitter(Qt.Horizontal);self.split.setChildrenCollapsible(False)
        left=QWidget();column=QVBoxLayout(left);column.setContentsMargins(0,0,0,0)
        self.preview.setMinimumSize(180,160);self.preview.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Expanding)
        column.addWidget(self.preview,1);nav=QHBoxLayout()
        self.previous=QPushButton('‹');self.next=QPushButton('›');self.number.setAlignment(Qt.AlignCenter)
        self.previous.clicked.connect(lambda:self.change(-1));self.next.clicked.connect(lambda:self.change(1))
        self.previous.setAccessibleName(tr('Página anterior'));self.next.setAccessibleName(tr('Página siguiente'))
        nav.addWidget(self.previous);nav.addWidget(self.number,1);nav.addWidget(self.next);column.addLayout(nav)
        self.split.addWidget(left)
        panel=QWidget();column=QVBoxLayout(panel);column.setContentsMargins(12,4,12,4);column.setSpacing(6)
        title=QLabel(tr('Configuración del documento'));title.setObjectName('section');title.setWordWrap(True);column.addWidget(title)
        column.addWidget(QLabel(tr('Formato de papel')));column.addWidget(self.paper)
        grid=QGridLayout()
        for row,(label,spin) in enumerate([('Ancho',self.w),('Alto',self.h)]):
            unit=CleanCombo();unit.addItems(['mm','px','inch']);unit.setFixedWidth(94);self.units.append(unit)
            spin.setKeyboardTracking(False);spin.setAccessibleName(tr(label))
            spin.setMinimumWidth(90);spin.setSizePolicy(QSizePolicy.Ignored,QSizePolicy.Fixed)
            spin.setButtonSymbols(QSpinBox.PlusMinus)
            spin.valueChanged.disconnect();spin.valueChanged.connect(self.dimensions_changed)
            unit.currentTextChanged.connect(self.unit_changed)
            grid.addWidget(QLabel(tr(label)),row,0);grid.addWidget(unit,row,1);grid.addWidget(spin,row,2)
        column.addLayout(grid)
        for spin in (self.pw,self.ph):spin.hide();spin.valueChanged.disconnect();spin.valueChanged.connect(self.pixel_changed)
        for name,key in [('Escala','scale'),('Horizontal','x'),('Vertical','y')]:
            row=QHBoxLayout();label=QLabel(tr(name));label.setMinimumWidth(65);row.addWidget(label);slider=self.controls[key]
            slider.setSingleStep(1);slider.setPageStep(1);slider.setAccessibleName(tr(name));slider.valueChanged.disconnect()
            value=QSpinBox();value.setRange(slider.minimum(),slider.maximum());value.setSuffix(' %');value.setMaximumWidth(92);value.setAccessibleName(tr(name))
            value.setButtonSymbols(QSpinBox.PlusMinus)
            minus=QPushButton('−');plus=QPushButton('+')
            for button in (minus,plus):button.setObjectName('small');button.setFixedWidth(28)
            minus.clicked.connect(lambda checked=False,s=slider:s.setValue(s.value()-1));plus.clicked.connect(lambda checked=False,s=slider:s.setValue(s.value()+1))
            slider.valueChanged.connect(lambda n,k=key:self.position_changed(k,n));value.valueChanged.connect(slider.setValue)
            self.values[key]=value
            for widget in (minus,slider,plus,value):row.addWidget(widget)
            column.addLayout(row)
        center=QPushButton(tr('Centrar'));center.clicked.connect(self.center);column.addWidget(center)
        self.rotations={}
        for key,title in [('scan','Rotar escaneo'),('paper','Rotar hoja')]:
            row=QHBoxLayout();button=QPushButton(tr(title));angle=CleanCombo();angle.setEditable(True)
            button.setText('\n'.join(tr(title).rsplit(' ',1)))
            button.setFixedWidth(112);button.setMinimumHeight(40)
            button.setStyleSheet('padding:2px 4px;')
            angle.addItems([str(n) for n in range(0,361,45)]);angle.setCurrentText('90');angle.setFixedWidth(88)
            validator=QDoubleValidator(0,360,2,angle);validator.setNotation(QDoubleValidator.StandardNotation);angle.lineEdit().setValidator(validator)
            angle.setAccessibleName(tr(title)+' (°)');direction=CleanCombo();direction.addItems([tr('Derecha'),tr('Izquierda')]);direction.setFixedWidth(114)
            self.rotations[key]=(angle,direction);button.clicked.connect(lambda checked=False,k=key:self.rotate(k))
            row.addWidget(button,1);row.addWidget(angle);row.addWidget(QLabel('°'));row.addWidget(direction);column.addLayout(row)
        apply=QPushButton(tr('Aplicar a todas'));apply.clicked.connect(self.all_pages);column.addWidget(apply)
        row=QHBoxLayout();row.addWidget(QLabel(tr('Salida')));row.addWidget(self.output,1);column.addLayout(row)
        column.addStretch()
        scroll=QScrollArea();scroll.setWidgetResizable(True);scroll.setWidget(panel)
        panel.ensurePolished()
        # Give translated controls their real minimum width; only vertical scrolling is needed.
        scroll.setMinimumWidth(max(365,panel.minimumSizeHint().width()+20))
        self.split.addWidget(scroll);self.split.setStretchFactor(0,1);self.split.setStretchFactor(1,0);self.split.setSizes([420,390]);outer.addWidget(self.split,1)
        buttons=QDialogButtonBox(QDialogButtonBox.Save|QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText(tr('Hecho'));buttons.button(QDialogButtonBox.Save).setObjectName('primary')
        buttons.button(QDialogButtonBox.Cancel).setText(tr('Cancelar'));buttons.accepted.connect(self.accept);buttons.rejected.connect(self.reject);outer.addWidget(buttons)
        self.ready=True;self.load_page();fit_window(self,900,650)

    def load_page(self):
        from PIL.ImageQt import ImageQt
        with core.layout_source(self.paths[self.index],self.specs[self.index]) as image:self.pixmap=QPixmap.fromImage(ImageQt(image))
        self.load_controls()

    def load_controls(self):
        if not self.ready:return super().load_controls()
        self.loading=True;s=self.specs[self.index]
        self.number.setText(f'{self.index+1} / {len(self.paths)}');self.previous.setEnabled(self.index>0);self.next.setEnabled(self.index<len(self.paths)-1)
        self.paper.setCurrentIndex((['Original']+list(core.FORMATS)+['Custom']).index(s['format']))
        for combo in self.units:combo.setCurrentText(self.unit)
        for spin,key,pixels in [(self.w,'width','pixelsWide'),(self.h,'height','pixelsHigh')]:
            spin.setDecimals(0 if self.unit=='px' else 2)
            spin.setRange(*((64,6000) if self.unit=='px' else ((4/25.4,1411/25.4) if self.unit=='inch' else (4,1411))))
            spin.setValue(s[pixels] if self.unit=='px' else s[key]/72*(25.4 if self.unit=='mm' else 1))
        self.pw.setValue(s['pixelsWide']);self.ph.setValue(s['pixelsHigh'])
        for key,slider in self.controls.items():slider.setValue(round(s[key]*100));self.values[key].setValue(round(s[key]*100))
        self.loading=False;self.preview.update()

    def unit_changed(self,unit):
        if self.loading:return
        self.unit=unit;self.load_controls()

    def dimensions_changed(self,*_):
        if self.loading:return
        s=self.specs[self.index];s['format']='Custom';s.pop('paperBasis',None);s.pop('paperRotation',None)
        if self.unit=='px':
            s['pixelsWide']=round(self.w.value());s['pixelsHigh']=round(self.h.value());s['width']=s['pixelsWide']*72/150;s['height']=s['pixelsHigh']*72/150
        else:
            factor=72/(25.4 if self.unit=='mm' else 1);s['width']=self.w.value()*factor;s['height']=self.h.value()*factor;self.sync_pixels(s)
        self.load_controls()

    def pixel_changed(self,*_):
        if self.loading:return
        s=self.specs[self.index];s.update(format='Custom',pixelsWide=self.pw.value(),pixelsHigh=self.ph.value())
        s.pop('paperBasis',None);s.pop('paperRotation',None)
        s['width']=s['pixelsWide']*72/150;s['height']=s['pixelsHigh']*72/150;self.load_controls()

    @staticmethod
    def sync_pixels(s):
        factor=min(150/72,4096/max(s['width'],s['height']));s['pixelsWide']=max(64,round(s['width']*factor));s['pixelsHigh']=max(64,round(s['height']*factor))

    def position_changed(self,key,value):
        if self.loading:return
        self.specs[self.index][key]=value/100;self.values[key].blockSignals(True);self.values[key].setValue(value);self.values[key].blockSignals(False);self.preview.update()

    def changed(self,*_):
        if not self.ready:return super().changed(*_)
        self.preview.update()

    def paper_changed(self,index):
        if self.loading:return
        s=self.specs[self.index];s['format']=(['Original']+list(core.FORMATS)+['Custom'])[index]
        s.pop('paperBasis',None);s.pop('paperRotation',None)
        if s['format']!='Custom':s['width'],s['height']=core.page_size(s['format'],(self.pixmap.width(),self.pixmap.height()))
        self.sync_pixels(s);self.load_controls()

    def rotate(self,kind):
        angle,direction=self.rotations[kind];number,ok=angle.locale().toDouble(angle.currentText())
        if not ok or not 0<=number<=360:return
        number*=(-1 if direction.currentIndex()==1 else 1);s=self.specs[self.index]
        if kind=='scan':s['scanRotation']=(s.get('scanRotation',0)+number)%360;self.load_page()
        else:
            s.setdefault('paperBasis',[s['width'],s['height']]);s['paperRotation']=(s.get('paperRotation',0)+number)%360
            radians=math.radians(s['paperRotation']);c=abs(math.cos(radians));sn=abs(math.sin(radians));width,height=s['paperBasis']
            s['width'],s['height']=width*c+height*sn,width*sn+height*c;s['format']='Custom';self.sync_pixels(s);self.load_controls()

    def all_pages(self):
        super().all_pages();self.load_page()
