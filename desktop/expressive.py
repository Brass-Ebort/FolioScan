"""Blue Material Expressive-inspired Qt widgets, shared by both desktop workspaces."""
from PySide6.QtCore import Qt,QSize
from PySide6.QtGui import QColor, QPalette, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QApplication, QComboBox, QListView, QListWidget, QFrame, QProxyStyle, QStyle, QTabBar, QMenu


class ListPopupStyle(QProxyStyle):
    """Disable native menu gutters above and below a combo's list."""
    def styleHint(self, hint, option=None, widget=None, returnData=None):
        if hint == QStyle.SH_ComboBox_Popup:
            return 0
        return super().styleHint(hint, option, widget, returnData)


class CleanCombo(QComboBox):
    """Use a regular list popup, without native menu gutters or nested frames."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.popup_style = ListPopupStyle('Fusion')
        self.popup_style.setParent(self)
        self.setStyle(self.popup_style)
        view = QListView(self)
        view.setFrameShape(QFrame.NoFrame)
        view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        view.setSpacing(2)
        self.setView(view)
        self.setMaxVisibleItems(11)

    def minimumSizeHint(self):
        # Qt's native menu gutters otherwise inflate the minimum for every list item.
        return QSize(64,super().minimumSizeHint().height())


def fit_window(widget, width, height):
    """Work in Qt logical pixels, including scaled displays and the Windows taskbar."""
    screen = widget.screen() or QApplication.primaryScreen()
    available = screen.availableGeometry()
    widget.setMinimumSize(min(widget.minimumWidth(),max(320,available.width()-32)),
                          min(widget.minimumHeight(),max(300,available.height()-64)))
    widget.resize(min(width, max(320, available.width()-32)),
                  min(height, max(300, available.height()-64)))


def apply_theme(window, assets):
    dark = window.settings.value('dark', False, type=bool)
    bg, surface, ink, muted, accent, tonal, border = (
        ('#101B2B','#1B2D44','#F1F6FC','#BACCE0','#8EC5FF','#365678','#456584') if dark else
        ('#F3F7FC','#FFFFFF','#17334F','#506782','#2167B1','#DFEBF8','#B8CBE0'))
    panel = '#20364D' if dark else '#EAF1FA'
    library = '#2D4663' if dark else '#FFFFFF'
    disabled_ink = '#5A738E' if dark else '#8DA2B8'
    palette = QPalette()
    for role, color in [(QPalette.Window,bg),(QPalette.WindowText,ink),(QPalette.Base,surface),
            (QPalette.Text,ink),(QPalette.Button,tonal),(QPalette.ButtonText,ink),
            (QPalette.Highlight,accent),(QPalette.HighlightedText,'#10243C' if dark else '#FFFFFF'),
            (QPalette.Link,accent),(QPalette.AlternateBase,tonal)]:
        palette.setColor(role,QColor(color))
    QApplication.instance().setPalette(palette)
    arrow=(assets/('arrow-dark.png' if dark else 'arrow-light.png')).as_posix()
    plus=(assets/'spin-plus.svg').as_posix();minus=(assets/'spin-minus.svg').as_posix()
    window.setStyleSheet(f'''
      QWidget {{font-family:'Segoe UI';font-size:13px;color:{ink};}}
      QMainWindow,QDialog {{background:{bg};}}
      QLabel#hero {{font-size:26px;font-weight:700;padding:4px 0 8px;}}
      QLabel#section {{font-size:17px;font-weight:600;padding:4px 0;}}
      QLabel#muted {{color:{muted};font-size:12px;}}
      QLabel#status {{background:{tonal};border-radius:12px;padding:8px;}}
      QLabel#preview,QWidget#documentPreview {{background:{surface};border:1px solid {border};border-radius:18px;}}
      QPushButton {{background:{tonal};border:1px solid transparent;border-radius:10px;padding:6px 12px;font-weight:600;}}
      QPushButton:hover {{background:{surface};border-color:{accent};}}
      QPushButton:focus {{border:2px solid {accent};}}
      QPushButton:pressed {{background:{border};}}
      QPushButton:disabled {{color:{disabled_ink};background:{bg};border:1px solid {border};}}
      QPushButton#primary {{background:{accent};color:{'#10243C' if dark else '#FFFFFF'};border-radius:14px;}}
      QPushButton#primary:disabled {{color:{disabled_ink};background:{bg};border:1px solid {border};}}
      QPushButton#small {{padding:3px;min-width:24px;border-radius:10px;}}
      QComboBox,QDoubleSpinBox,QSpinBox,QLineEdit {{background:{surface};border:1px solid {border};border-radius:10px;padding:6px 10px;min-height:22px;selection-background-color:{tonal};}}
      QComboBox {{padding-right:28px;}}
      QComboBox QLineEdit,QSpinBox QLineEdit,QDoubleSpinBox QLineEdit {{background:transparent;border:0;padding:0;min-height:0;}}
      QComboBox::drop-down {{subcontrol-origin:padding;subcontrol-position:top right;width:26px;border:0;background:transparent;}}
      QComboBox::down-arrow {{image:url("{arrow}");width:14px;height:14px;}}
      QDoubleSpinBox::up-button,QSpinBox::up-button {{subcontrol-origin:border;subcontrol-position:top right;width:16px;border:0;background:{tonal};border-top-right-radius:8px;}}
      QDoubleSpinBox::down-button,QSpinBox::down-button {{subcontrol-origin:border;subcontrol-position:bottom right;width:16px;border:0;background:{tonal};border-bottom-right-radius:8px;}}
      QDoubleSpinBox::up-arrow,QSpinBox::up-arrow {{image:url("{plus}");width:10px;height:10px;}}
      QDoubleSpinBox::down-arrow,QSpinBox::down-arrow {{image:url("{minus}");width:10px;height:10px;}}
      QComboBox QAbstractItemView {{background:{surface};color:{ink};border:0;padding:4px;outline:0;selection-background-color:{tonal};selection-color:{ink};}}
      QComboBox QAbstractItemView::item {{min-height:28px;padding:3px 8px;border:0;border-radius:6px;}}
      QFrame#controls {{background:{surface};border-radius:18px;}}
      QListWidget {{background:{surface};border:1px solid {border};border-radius:16px;padding:6px;outline:0;}}
      QListWidget::item {{padding:9px;border:1px solid transparent;border-radius:9px;}}
      QListWidget::item:selected {{background:{tonal};color:{ink};border-color:{accent};}}
      QTableWidget {{background:{surface};border:1px solid {border};border-radius:12px;outline:0;selection-background-color:{tonal};selection-color:{ink};}}
      QTableWidget::item {{padding:6px 10px;border-bottom:1px solid {border};}}
      QHeaderView {{background:transparent;border:0;}}
      QHeaderView::section {{background:{panel};color:{ink};padding:8px 10px;border:0;border-right:1px solid {border};border-bottom:1px solid {border};font-weight:600;}}
      QHeaderView::section:first {{border-top-left-radius:11px;}}
      QHeaderView::section:last {{border-top-right-radius:11px;border-right:0;}}
      QTabWidget::pane {{border:1px solid {border};border-top-left-radius:0px;border-top-right-radius:12px;border-bottom-left-radius:12px;border-bottom-right-radius:12px;background:{panel};top:-1px;}}
      QTabWidget::tab-bar {{left:0px;}}
      QTabBar {{qproperty-drawBase:0;background:transparent;}}
      QTabBar::tab {{padding:10px 18px;background:{bg};border:1px solid {border};border-bottom:1px solid {border};border-top-left-radius:12px;border-top-right-radius:12px;margin-right:3px;}}
      QTabBar::tab:selected {{background:{panel};font-weight:700;border-bottom:1px solid {panel};}}
      QTabWidget#library::pane {{background:{library};border:1px solid {border};border-top-left-radius:0px;border-top-right-radius:12px;border-bottom-left-radius:12px;border-bottom-right-radius:12px;top:-1px;}}
      QTabWidget#library QTabBar::tab:selected {{background:{library};border-bottom:1px solid {library};}}
      QWidget#workspace {{background:transparent;}}
      QListWidget#libraryList {{background:transparent;border:0;}}
      QTabBar::tab:hover {{color:{accent};}}
      QMenu {{background:{surface};border:1px solid {border};padding:6px;}}
      QMenu::item {{padding:8px 18px;border-radius:8px;}}
      QMenu::item:selected {{background:{tonal};}}
      QScrollArea {{background:transparent;border:0;}}
      QScrollBar:vertical {{background:transparent;width:9px;margin:0;}}
      QScrollBar::handle:vertical {{background:{border};border-radius:4px;min-height:28px;}}
      QScrollBar::add-line:vertical,QScrollBar::sub-line:vertical {{height:0;}}
      QSlider::groove:horizontal {{height:6px;background:{tonal};border-radius:3px;}}
      QSlider::sub-page:horizontal {{background:{accent};border-radius:3px;}}
      QSlider::handle:horizontal {{background:{accent};width:8px;margin:-6px 0;border-radius:4px;}}
      QSplitter::handle {{background:transparent;width:8px;}}
    ''')


class PlaceholderList(QListWidget):
    """QListWidget with centered empty-state hint and optional Delete-key removal."""
    def __init__(self, placeholder='', removable=False, parent=None):
        super().__init__(parent)
        self._placeholder = placeholder
        self._removable = removable

    def keyPressEvent(self, event):
        if self._removable and event.key() == Qt.Key_Delete and self.currentRow() >= 0:
            self.takeItem(self.currentRow())
            event.accept()
            return
        super().keyPressEvent(event)

    def paintEvent(self, event):
        super().paintEvent(event)
        if self.count() == 0 and self._placeholder:
            import i18n
            painter = QPainter(self.viewport())
            color = self.palette().color(QPalette.Text)
            color.setAlpha(145)
            painter.setPen(color)
            rect = self.viewport().rect().adjusted(18, 12, -18, -12)
            painter.drawText(rect, Qt.AlignCenter | Qt.TextWordWrap, i18n.tr(self._placeholder))
            painter.end()


class StableTabBar(QTabBar):
    """Reserve bold label width for every tab, independently of selection."""
    def __init__(self,parent=None):
        super().__init__(parent);self.setDrawBase(False)
    def tabSizeHint(self,index):
        size=super().tabSizeHint(index)
        font=QFont(self.font());font.setBold(True)
        size.setWidth(QFontMetrics(font).horizontalAdvance(self.tabText(index))+48)
        return size


class SettingsMenu(QMenu):
    """Consume the outside click on the gear instead of replaying it as a new open."""
    def __init__(self,parent,gear):
        super().__init__(parent);self.gear=gear
    def mousePressEvent(self,event):
        point=self.gear.mapFromGlobal(event.globalPosition().toPoint())
        if self.gear.rect().contains(point):
            self.setAttribute(Qt.WA_NoMouseReplay,True)
            self.close();event.accept();return
        super().mousePressEvent(event)
