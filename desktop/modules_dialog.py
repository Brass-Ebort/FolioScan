"""PC dialog for managing optional experimental FolioScan modules in Datos/Modulos."""
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView,
    QCheckBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)
import i18n


class ModulesDialog(QDialog):
    """Manage optional `.py` modules stored under `Datos/Modulos`."""

    def __init__(self, parent, registry, settings, on_changed=None):
        super().__init__(parent)
        self.registry = registry
        self.settings = settings
        self.on_changed = on_changed
        self.setWindowTitle(i18n.tr("Configuración de módulos"))
        self.setMinimumSize(640, 400)
        self.resize(700, 430)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 14)
        layout.setSpacing(12)

        self.table = QTableWidget(0, 4, self)
        self.table.setHorizontalHeaderLabels(
            [
                i18n.tr("Nombre"),
                i18n.tr("Versión"),
                i18n.tr("Añadido"),
                i18n.tr("Habilitado"),
            ]
        )
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(False)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setStretchLastSection(True)
        header.setMinimumSectionSize(72)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.table.setColumnWidth(0, 290)
        self.table.setColumnWidth(1, 100)
        self.table.setColumnWidth(2, 120)
        self.table.setColumnWidth(3, 110)
        self.table.itemSelectionChanged.connect(self._sync_buttons)
        layout.addWidget(self.table, 1)

        footer = QHBoxLayout()
        footer.setSpacing(10)
        self.btn_add = QPushButton(i18n.tr("Añadir"))
        self.btn_add.setMinimumHeight(34)
        self.btn_add.clicked.connect(self._add_module)
        self.btn_remove = QPushButton(i18n.tr("Eliminar"))
        self.btn_remove.setMinimumHeight(34)
        self.btn_remove.clicked.connect(self._remove_module)
        self.btn_refresh = QPushButton(i18n.tr("Actualizar"))
        self.btn_refresh.setMinimumHeight(34)
        self.btn_refresh.setEnabled(False)
        self.btn_refresh.clicked.connect(self._refresh_modules)
        self.info_check = QCheckBox(
            i18n.tr("Habilitar mensaje de información en arranque")
        )
        self.info_check.setChecked(
            self.settings.value("modulesInfoOnOpen", True, type=bool)
        )
        self.info_check.toggled.connect(self._toggle_info_setting)
        footer.addWidget(self.btn_add)
        footer.addWidget(self.btn_remove)
        footer.addWidget(self.btn_refresh)
        footer.addStretch()
        footer.addWidget(self.info_check)
        layout.addLayout(footer)

        self._populate()

    def maybe_show_intro_notice(self):
        if self.settings.value("modulesInfoOnOpen", True, type=bool):
            QMessageBox.information(
                self,
                i18n.tr("Configuración de módulos"),
                i18n.tr(
                    "Esta es una capacidad experimental en fase de pruebas y completamente opcional para añadir funciones extra a futuro (temas, PDF a Word, OCR, etc.). En GitHub encontrarás la guía docs/MODULES.md con instrucciones para crear tus propias extensiones. Los módulos se guardan dentro de la carpeta Datos/Modulos junto al ejecutable: si mueves solo el EXE, ni los módulos ni los archivos de tu biblioteca se moverán con él."
                ),
            )

    def _toggle_info_setting(self, checked):
        self.settings.setValue("modulesInfoOnOpen", bool(checked))
        self.settings.sync()

    def _populate(self):
        self.table.setRowCount(0)
        for entry in self.registry.entries:
            row = self.table.rowCount()
            self.table.insertRow(row)
            name_item = QTableWidgetItem(entry.name)
            name_item.setData(Qt.UserRole, entry.filename)
            if entry.error:
                name_item.setToolTip(entry.error)
            ver_item = QTableWidgetItem(entry.version)
            ver_item.setTextAlignment(Qt.AlignCenter)
            date_item = QTableWidgetItem(entry.added)
            date_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row, 0, name_item)
            self.table.setItem(row, 1, ver_item)
            self.table.setItem(row, 2, date_item)
            holder = QWidget()
            hbox = QHBoxLayout(holder)
            hbox.setContentsMargins(0, 0, 0, 0)
            hbox.setAlignment(Qt.AlignCenter)
            box = QCheckBox()
            box.setChecked(entry.enabled)
            box.toggled.connect(
                lambda state, fname=entry.filename: self._toggle_module(fname, state)
            )
            hbox.addWidget(box)
            self.table.setCellWidget(row, 3, holder)
        self._sync_buttons()

    def _sync_buttons(self):
        self.btn_remove.setEnabled(self.table.currentRow() >= 0)

    def _notify_changed(self):
        if self.on_changed:
            self.on_changed()

    def _add_module(self):
        path, _ = QFileDialog.getOpenFileName(
            self, i18n.tr("Añadir módulo"), "", "Python (*.py)"
        )
        if not path:
            return
        try:
            self.registry.add_module(Path(path))
        except Exception as error:
            QMessageBox.warning(self, i18n.tr("Error"), str(error))
            return
        self._populate()
        self._notify_changed()

    def _remove_module(self):
        row = self.table.currentRow()
        if row < 0:
            return
        item = self.table.item(row, 0)
        if not item:
            return
        filename = item.data(Qt.UserRole)
        if (
            QMessageBox.question(
                self,
                i18n.tr("Eliminar"),
                item.text(),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return
        try:
            self.registry.remove_module(filename)
        except Exception as error:
            QMessageBox.warning(self, i18n.tr("Error"), str(error))
            return
        self._populate()
        self._notify_changed()

    def _toggle_module(self, filename, enabled):
        self.registry.set_enabled(filename, enabled)
        self._notify_changed()

    def _refresh_modules(self):
        self.registry.load_optional_modules()
        self._populate()
        self._notify_changed()
