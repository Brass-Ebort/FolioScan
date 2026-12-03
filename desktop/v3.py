"""V3 desktop shell: persistent local library and explicit export destinations.

The scanning/cropping controls are reused from app.py. File processing stays in
core.py, so its transaction and geometry rules can be tested without a GUI.
"""

import json
import os
import shutil
import sys
import uuid
from pathlib import Path
from types import SimpleNamespace

from PySide6.QtCore import Qt, QSettings, QLocale, QTimer
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTabWidget,
    QListWidget,
    QListWidgetItem,
    QAbstractItemView,
    QPushButton,
    QFileDialog,
    QMessageBox,
    QMenu,
    QDialog,
    QComboBox,
    QDialogButtonBox,
    QInputDialog,
    QSplitter,
)
from app import Window, Worker
from modern_editor import LayoutEditor
from expressive import CleanCombo as QComboBox, PlaceholderList, StableTabBar
from document_preview import DocumentPreview
from version import VERSION
import core
import i18n
from drop_files import FileDropFilter, IMAGE_EXTENSIONS
from tools_registry import ToolRegistry
from tutorial import TutorialOverlay
from modules_dialog import ModulesDialog


class WindowV3(Window):
    """A portable workspace lives beside the executable, including preferences."""

    def __init__(self, settings=None, data_root=None):
        base = (
            Path(sys.executable).parent
            if getattr(sys, "frozen", False)
            else Path(__file__).parent
        )
        self.data_root = Path(data_root or base / "Datos")
        self.data_root.mkdir(parents=True, exist_ok=True)
        self.tool_registry = ToolRegistry(self.data_root / "Modulos")
        self.tool_registry.load_optional_modules()
        self.drafts = self.data_root / "Biblioteca"
        self.drafts.mkdir(exist_ok=True)
        settings = settings or QSettings(
            str(self.data_root / "preferencias.ini"), QSettings.IniFormat
        )
        system_language = QLocale.system().name().split("_")[0]
        i18n.language = str(settings.value("language", system_language))
        if i18n.language not in i18n.CODES:
            i18n.language = "en"
        super().__init__(settings)
        # Replace the temporary scan workspace with a persistent portable one.
        self.session.cleanup()
        session = self.data_root / "Sesion"
        session.mkdir(exist_ok=True)
        self.session = SimpleNamespace(name=str(session), cleanup=lambda: None)
        self.manifest = session / "paginas.json"
        try:
            for path in json.loads(self.manifest.read_text("utf-8")):
                candidate = session / Path(path).name
                if candidate.is_file():
                    self.add_item(self.scan_files, candidate)
        except (OSError, ValueError):
            pass  # A first launch has no saved session yet.
        # Move the gear into the same row as the two actual tabs.
        outer = self.centralWidget().layout()
        header = outer.takeAt(0).layout()
        while header.count():
            item = header.takeAt(0)
            if item.widget() and item.widget() is not self.gear:
                item.widget().hide()
                item.widget().setParent(None)
                item.widget().deleteLater()
        self.gear.setText("⚙")
        self.gear.setToolTip(i18n.tr("Configuración"))
        self.tabs.setCornerWidget(self.gear, Qt.TopRightCorner)
        # Sin cartel permanente: el progreso solo ocupa espacio durante el trabajo.
        self.status.hide()
        self.refresh_library()
        for listing in (self.scan_files, self.tool_files):
            listing.currentRowChanged.connect(self.sync_action_states)
            listing.model().rowsInserted.connect(self.sync_action_states)
            listing.model().rowsRemoved.connect(self.sync_action_states)
            listing.model().rowsMoved.connect(self.sync_action_states)
        self.scan_files.model().rowsMoved.connect(self.persist_session)
        self.scan_files.model().rowsRemoved.connect(self.persist_session)
        self.sync_action_states()
        self.apply_ia_slop_visibility()
        self.apply_tab_order()
        self.translator = i18n.start_timer(self)
        i18n.apply(self)
        # Se aceptan archivos sobre toda la pestaña, no solo sobre su lista.
        self.scan_drop = FileDropFilter(
            self._scanner_page, self.accept_scan_drop, self.import_paths
        )
        self.pdf_drop = FileDropFilter(
            self._pdf_page, self.accept_tool_drop, self.receive_tool_files
        )

    def placeholder_file_list(self, placeholder):
        result = PlaceholderList(placeholder, removable=True)
        result.setDragDropMode(QAbstractItemView.InternalMove)
        result.setSelectionMode(QAbstractItemView.SingleSelection)
        result.setMinimumHeight(80)
        return result

    def build_list_controls(self, files):
        row = QHBoxLayout()
        up = self.button("↑ Subir", lambda: self.move(files, -1))
        down = self.button("↓ Bajar", lambda: self.move(files, 1))
        remove = self.button(
            "Quitar",
            lambda: (
                files.takeItem(files.currentRow())
                if files.currentRow() >= 0
                else None
            ),
        )
        for btn in (up, down, remove):
            row.addWidget(btn)
        return row, (up, down, remove)

    def sync_action_states(self, *_):
        scount = self.scan_files.count()
        srow = self.scan_files.currentRow()
        self.btn_prepare_output.setEnabled(scount > 0)
        self.btn_scan_crop.setEnabled(srow >= 0)
        self.scan_up.setEnabled(srow > 0)
        self.scan_down.setEnabled(0 <= srow < scount - 1)
        self.scan_remove.setEnabled(srow >= 0)
        tcount = self.tool_files.count()
        trow = self.tool_files.currentRow()
        tool = self.tool_registry.get(self.operation.currentIndex())
        self.btn_process_tools.setEnabled(tcount >= tool.min_files)
        self.tool_up.setEnabled(trow > 0)
        self.tool_down.setEnabled(0 <= trow < tcount - 1)
        self.tool_remove.setEnabled(trow >= 0)

    def apply_ia_slop_visibility(self):
        show = self.settings.value("iaSlopMessages", True, type=bool)
        if hasattr(self, "hero_label"):
            self.hero_label.setVisible(show)

    def tab_order(self):
        raw = str(self.settings.value("tabOrder", "scanner,pdf"))
        order = [k for k in raw.split(",") if k in ("scanner", "pdf")]
        for k in ("scanner", "pdf"):
            if k not in order:
                order.append(k)
        return order

    def apply_tab_order(self):
        order = self.tab_order()
        current_widget = self.tabs.currentWidget()
        pages = {
            "scanner": (self._scanner_page, "Escáner de documentos"),
            "pdf": (self._pdf_page, "Gestor de PDF"),
        }
        while self.tabs.count():
            self.tabs.removeTab(0)
        for key in order:
            page, title = pages[key]
            self.tabs.addTab(page, i18n.tr(title))
        if current_widget is not None:
            idx = self.tabs.indexOf(current_widget)
            if idx >= 0:
                self.tabs.setCurrentIndex(idx)

    # Construye los controles de captura, previsualización y edición del escáner.
    def scanner_tab(self):
        widget = QWidget()
        widget.setObjectName("workspace")
        self._scanner_page = widget
        layout = QVBoxLayout(widget)
        self.hero_label = self.label("Del papel a tu bolsillo.", "hero")
        self.hero_label.setWordWrap(False)
        layout.addWidget(self.hero_label)
        row = QHBoxLayout()
        self.btn_import_scan = self.button("Importar fotos", self.import_scan)
        row.addWidget(self.btn_import_scan)
        row.addWidget(self.button("Abrir webcam", self.camera))
        self.btn_prepare_output = self.button("Preparar salida", self.save_scan_pdf, True)
        row.addWidget(self.btn_prepare_output)
        layout.addLayout(row)
        split = QSplitter()
        split.setChildrenCollapsible(False)
        left = QWidget()
        column = QVBoxLayout(left)
        column.setContentsMargins(0, 0, 10, 0)
        self.scan_files = self.placeholder_file_list(
            "Arrastra fotos o PDF aquí para añadir páginas."
        )
        self.scan_files.currentItemChanged.connect(self.preview_scan)
        self.scan_files.itemDoubleClicked.connect(lambda _: self.crop())
        column.addWidget(self.scan_files)
        controls_row, (self.scan_up, self.scan_down, self.scan_remove) = (
            self.build_list_controls(self.scan_files)
        )
        column.addLayout(controls_row)
        self.btn_scan_crop = self.button("Ajustar bordes / color", self.crop)
        column.addWidget(self.btn_scan_crop)
        split.addWidget(left)
        self.preview = QLabel("Selecciona una página para verla")
        self.preview.setAlignment(Qt.AlignCenter)
        self.preview.setObjectName("preview")
        self.preview.setMinimumSize(220, 150)
        from PySide6.QtWidgets import QSizePolicy
        self.preview.setSizePolicy(QSizePolicy.Ignored, QSizePolicy.Expanding)
        split.addWidget(self.preview)
        library_box = QWidget()
        library_layout = QVBoxLayout(library_box)
        library_layout.setContentsMargins(0, 4, 0, 0)
        library_layout.addWidget(self.label("Mis documentos"))
        self.library_tabs = QTabWidget()
        self.library_tabs.setTabBar(StableTabBar())
        self.library_tabs.setObjectName("library")
        self.internal_files = PlaceholderList("No hay documentos.")
        self.internal_files.setMinimumHeight(70)
        self.device_files = PlaceholderList("No hay documentos.")
        self.internal_files.itemDoubleClicked.connect(
            lambda item: self.library_menu(item, True)
        )
        self.device_files.itemDoubleClicked.connect(
            lambda item: self.library_menu(item, False)
        )
        for listing, internal in [
            (self.internal_files, True),
            (self.device_files, False),
        ]:
            listing.setObjectName("libraryList")
            listing.setContextMenuPolicy(Qt.CustomContextMenu)
            listing.customContextMenuRequested.connect(
                lambda point, w=listing, own=internal: self.library_menu(
                    w.itemAt(point), own
                )
            )
        self.library_tabs.addTab(self.internal_files, "Sin exportar")
        device = QWidget()
        area = QVBoxLayout(device)
        area.setContentsMargins(0, 0, 0, 0)
        row = QHBoxLayout()
        row.addWidget(self.button("Buscar PDF", self.confirm_search_device))
        row.addWidget(self.button("Elegir carpeta", self.choose_root))
        area.addLayout(row)
        area.addWidget(self.device_files)
        self.library_tabs.addTab(device, "Del dispositivo")
        library_layout.addWidget(self.library_tabs, 1)
        vertical_split = QSplitter(Qt.Vertical)
        vertical_split.setChildrenCollapsible(False)
        vertical_split.addWidget(split)
        vertical_split.addWidget(library_box)
        vertical_split.setStretchFactor(0, 2)
        vertical_split.setStretchFactor(1, 1)
        layout.addWidget(vertical_split, 1)
        return widget

    # Construye el gestor de PDF y conecta las cuatro operaciones disponibles.
    def pdf_tab(self):
        widget = QWidget()
        widget.setObjectName("workspace")
        self._pdf_page = widget
        layout = QVBoxLayout(widget)
        self.operation = QComboBox()
        self.operation.addItems([tool.title for tool in self.tool_registry.tools])
        self.operation.currentIndexChanged.connect(self.operation_changed)
        layout.addWidget(self.operation)
        row = QHBoxLayout()
        row.addWidget(self.button("Selecciona archivos", self.add_tools))
        row.addStretch()
        self.pdf_format_label = QLabel(i18n.tr("Formato de papel"))
        row.addWidget(self.pdf_format_label)
        self.pdf_format = self.format_box()
        row.addWidget(self.pdf_format)
        self.pdf_format.hide()
        self.pdf_format_label.hide()
        layout.addLayout(row)
        self.tool_files = self.placeholder_file_list(
            "Arrastra aquí los archivos de la operación seleccionada."
        )
        self.pdf_preview = DocumentPreview()
        self.tool_files.currentItemChanged.connect(lambda item, previous:
            self.pdf_preview.select(item.data(Qt.UserRole) if item else None))
        self.pdf_split = QSplitter()
        self.pdf_split.setChildrenCollapsible(False)
        self.pdf_split.addWidget(self.tool_files)
        self.pdf_split.addWidget(self.pdf_preview)
        self.pdf_split.setSizes([400,400])
        layout.addWidget(self.pdf_split, 1)
        tcontrols, (self.tool_up, self.tool_down, self.tool_remove) = (
            self.build_list_controls(self.tool_files)
        )
        layout.addLayout(tcontrols)
        self.btn_process_tools = self.button("Procesar", self.process_tools, True)
        layout.addWidget(self.btn_process_tools)
        return widget

    def process_tools(self):
        tool = self.tool_registry.get(self.operation.currentIndex())
        paths = self.paths(self.tool_files)
        if tool.optional and tool.runner:
            if len(paths) < tool.min_files:
                return
            target, _ = QFileDialog.getSaveFileName(
                self, i18n.tr("Guardar"), tool.default_filename, tool.output_filter
            )
            if not target:
                return
            paper = self.pdf_format.currentText()
            self.run_job(
                lambda progress: tool.runner(paths, target, paper, progress),
                self.completed,
            )
            return
        if self.operation.currentIndex() != 0:
            return super().process_tools()
        if len(paths) < 2:
            return super().process_tools()
        self.check_merge(paths, {})

    def check_merge(self, paths, passwords):
        findings = []
        def inspect(progress):
            findings.extend(core.inspect_pdf_access(paths, passwords))
            return ""
        def inspected(_):
            self.confirm_merge_access(paths, findings, passwords)
        self.run_job(inspect, inspected)

    def confirm_merge_access(self, paths, findings, passwords):
        from PySide6.QtWidgets import QLineEdit
        if findings:
            dialog = QMessageBox(self)
            dialog.setWindowTitle(i18n.tr("Revisa los archivos"))
            labels = {'restricted': i18n.tr('Se puede abrir sin contraseña'),
                      'password': i18n.tr('Necesita contraseña de apertura'),
                      'invalid': i18n.tr('Archivo no válido')}
            dialog.setText(i18n.tr('Documentos que requieren atención'))
            summary="\n".join(Path(f['path']).name+" — "+labels[f['kind']] for f in findings[:8])
            if len(findings)>8:summary+=f"\n… (+{len(findings)-8})"
            dialog.setInformativeText(summary)
            dialog.setDetailedText("\n".join(f['path']+("\n"+f['detail'] if f['detail'] else '') for f in findings))
            dialog.addButton(QMessageBox.Cancel)
            invalid = any(f['kind']=='invalid' for f in findings)
            locked = [f for f in findings if f['kind']=='password']
            proceed = dialog.addButton(i18n.tr('Unir de todas formas'), QMessageBox.AcceptRole) if not invalid and not locked else None
            unlock = dialog.addButton(i18n.tr('Introducir contraseñas'), QMessageBox.ActionRole) if locked and not invalid else None
            dialog.exec()
            if unlock is not None and dialog.clickedButton() is unlock:
                for finding in locked:
                    password, accepted = QInputDialog.getText(self, i18n.tr('Contraseña de apertura'),
                        Path(finding['path']).name, QLineEdit.Password)
                    if not accepted:return
                    passwords[finding['path']] = password
                self.check_merge(paths, passwords)
                return
            if proceed is None or dialog.clickedButton() is not proceed:return
        target = self.destination(i18n.tr('Guardar resultado: elige la carpeta de destino'), '.pdf')
        if not target:return
        # Passwords live only in this operation's closure, never settings or logs.
        self.run_job(lambda progress: core.merge_pdfs(paths, target, progress,
            allow_restricted=True, passwords=passwords), self.merge_completed)

    # Vacía la selección anterior para no mezclar tipos de archivo entre operaciones.
    def operation_changed(self):
        self.tool_files.clear()
        tool = self.tool_registry.get(self.operation.currentIndex())
        self.pdf_format.setVisible(tool.supports_paper_format)
        self.pdf_format_label.setVisible(tool.supports_paper_format)
        self.sync_action_states()

    # Actualiza el manifiesto de páginas con reemplazo atómico para poder reabrir la sesión.
    def persist_session(self, *_):
        if not hasattr(self, "manifest"):
            return
        # Atomic manifest updates preserve the previous list if writing is interrupted.
        staged = self.manifest.with_suffix(".tmp")
        staged.write_text(
            json.dumps([Path(p).name for p in self.paths(self.scan_files)]), "utf-8"
        )
        os.replace(staged, self.manifest)

    # Normaliza las fotos importadas y las incorpora a la lista de páginas.
    def import_scan(self):
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            i18n.tr("Importar fotos"),
            "",
            "PDF / imágenes (*.pdf *.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff)",
        )
        if paths:
            self.import_paths([Path(path) for path in paths])

    def accept_scan_drop(self, paths):
        return not (self.worker and self.worker.isRunning()) and all(
            path.suffix.lower() in IMAGE_EXTENSIONS | {".pdf"} for path in paths
        )

    def add_tools(self):
        tool = self.tool_registry.get(self.operation.currentIndex())
        images = tool.input_kind == "image"
        file_filter="Imágenes (*.jpg *.jpeg *.png *.bmp *.webp *.tif *.tiff)" if images else "PDF (*.pdf)"
        paths,_=QFileDialog.getOpenFileNames(self,i18n.tr("Seleccionar archivos"),"",file_filter)
        self.receive_tool_files([Path(path) for path in paths])

    def merge_completed(self, target):
        self.completed(target)
        if self.settings.value("openMergedPdf",False,type=bool):
            from PySide6.QtGui import QDesktopServices
            from PySide6.QtCore import QUrl
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(str(Path(target).resolve()))):
                QMessageBox.warning(self,i18n.tr("Abrir PDF"),i18n.tr("No se pudo abrir el PDF guardado."))

    def accept_tool_drop(self, paths):
        if self.worker and self.worker.isRunning():
            return False
        tool = self.tool_registry.get(self.operation.currentIndex())
        extensions = IMAGE_EXTENSIONS if tool.input_kind == "image" else {".pdf"}
        return bool(paths) and all(path.is_file() and path.suffix.lower() in extensions for path in paths)

    def receive_tool_files(self, paths):
        # All operations accumulate multiple inputs, restricted to their supported type.
        if not self.accept_tool_drop(paths):
            return
        for path in paths:
            self.add_item(self.tool_files, path)

    def import_paths(self, paths):
        if not paths or not self.accept_scan_drop(paths):
            return
        imported = []

        def prepare(progress):
            imported.extend(core.import_scan_files(paths, self.session.name, progress))
            return ""

        # Detiene el temporizador y libera el dispositivo de cámara.
        def done(_):
            for path, label in imported:
                self.add_item(self.scan_files, path, label)
            if imported:
                self.scan_files.setCurrentRow(self.scan_files.count() - 1)
            self.persist_session()
            self.status.setText(i18n.tr("Listo"))

        self.run_job(prepare, done)

    # Abre la captura de cámara y añade las fotos obtenidas a la sesión.
    def camera(self):
        super().camera()
        self.persist_session()

    # Abre el editor de cuatro esquinas y conserva el resultado como una nueva imagen.
    def crop(self):
        super().crop()
        self.persist_session()

    # Gira la imagen seleccionada 90 grados y actualiza su previsualización.
    def rotate(self):
        super().rotate()
        self.persist_session()

    # Cambia el orden de una página; el orden visible será el orden exportado.
    def move(self, files, delta):
        super().move(files, delta)
        self.persist_session()

    # Abre la composición posterior al escaneo y prepara una copia en la biblioteca local.
    def save_scan_pdf(self):
        paths = self.need_images()
        if not paths:
            return
        editor = LayoutEditor(paths, self)
        if editor.exec() != QDialog.Accepted:
            return
        directory = self.drafts / uuid.uuid4().hex
        directory.mkdir()
        kind = editor.output.currentText()

        def prepare(progress):
            # Keep originals with the draft; later edits never depend on session files.
            images = directory / "originales"
            images.mkdir()
            copies = []
            for index, source in enumerate(paths):
                destination = images / f"{index:03}.jpg"
                shutil.copy2(source, destination)
                copies.append(str(destination))
            core.layout_pdf(copies, directory / "Documento.pdf", editor.specs, progress)
            if kind != "PDF":
                core.layout_images(
                    copies, directory / "imagenes", editor.specs, kind, progress
                )
            (directory / "salida.json").write_text(
                json.dumps({"kind": kind, "specs": editor.specs}), "utf-8"
            )
            return str(directory / "Documento.pdf")

        def after_prepare(path):
            self.refresh_library()
            if self.settings.value("exportImmediately", True, type=bool):
                self.export_draft(Path(path))

        self.run_job(prepare, after_prepare)

    # Muestra únicamente documentos completos que aún no tienen marca de exportación.
    def refresh_library(self):
        self.internal_files.clear()
        for file in sorted(self.drafts.glob("*/Documento.pdf")):
            if not (file.parent / ".exported").exists():
                name = file.parent / "nombre.txt"
                self.add_item(
                    self.internal_files,
                    file,
                    (
                        name.read_text("utf-8")
                        if name.exists()
                        else "Documento · " + file.parent.name[:8]
                    ),
                )

    # Pregunta el destino y marca como exportado solamente después de guardar con éxito.
    def export_draft(self, path):
        metadata = path.parent / "salida.json"
        kind = (
            json.loads(metadata.read_text("utf-8"))["kind"]
            if metadata.exists()
            else "PDF"
        )
        # An appended document must export the full PDF, never its old image subset.
        if (path.parent / ".extended").exists():
            kind = "PDF"
        if kind == "PDF":
            target = self.destination(
                i18n.tr("Guardar PDF: elige la carpeta de destino"), ".pdf"
            )
            if not target:
                return

            # Escribe el archivo seleccionado en el URI de destino concedido por Android.
            def export(progress):
                with core.atomic_output(target, [path]) as staged:
                    shutil.copyfile(path, staged)
                return target

        else:
            directory = QFileDialog.getExistingDirectory(
                self, i18n.tr("Elige dónde guardar las fotos")
            )
            if not directory:
                return
            # A fresh subfolder prevents accidental replacement of other image files.
            target = str(Path(directory) / ("Documento-" + uuid.uuid4().hex[:8]))

            # Escribe el archivo seleccionado en el URI de destino concedido por Android.
            def export(progress):
                shutil.copytree(path.parent / "imagenes", target)
                return target

        # Detiene el temporizador y libera el dispositivo de cámara.
        def done(result):
            (path.parent / ".exported").touch()
            self.refresh_library()
            self.remember_root(Path(result).parent)
            self.completed(result)

        # The previous worker may be emitting completed; wait for its finished event.
        from PySide6.QtCore import QTimer

        QTimer.singleShot(0, lambda: self.run_job(export, done))

    # Recupera las carpetas de búsqueda configuradas para este equipo.
    def roots(self):
        return json.loads(
            str(
                self.settings.value(
                    "roots",
                    json.dumps(
                        [str(Path.home() / "Documents"), str(Path.home() / "Downloads")]
                    ),
                )
            )
        )

    # Añade una carpeta a la búsqueda sin duplicar entradas existentes.
    def remember_root(self, root):
        roots = self.roots()
        if str(root) not in roots:
            roots.append(str(root))
        self.settings.setValue("roots", json.dumps(roots))

    # Pide al usuario una carpeta accesible y actualiza los resultados.
    def choose_root(self):
        directory = QFileDialog.getExistingDirectory(self, i18n.tr("Elegir carpeta"))
        if directory:
            self.remember_root(directory)
            self.search_device()

    # Avisa al usuario de qué carpetas se van a explorar antes de buscar PDF.
    def confirm_search_device(self):
        folders = "\n".join(f"• {r}" for r in self.roots())
        question = (
            i18n.tr("FolioScan buscará archivos PDF únicamente en estas carpetas:")
            + "\n\n"
            + folders
            + "\n\n"
            + i18n.tr("¿Quieres continuar?")
        )
        if (
            QMessageBox.question(
                self,
                i18n.tr("Buscar PDF"),
                question,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.Yes,
            )
            == QMessageBox.Yes
        ):
            self.search_device()

    # Busca PDF fuera del hilo gráfico para que la ventana siga respondiendo.
    def search_device(self):
        roots = self.roots()
        found = []

        def search(progress):
            found.extend(core.discover_pdfs(roots))
            return ""

        # Detiene el temporizador y libera el dispositivo de cámara.
        def done(_):
            self.device_files.clear()
            for path in found:
                self.add_item(self.device_files, path)
            self.status.setText(i18n.tr("Listo"))

        self.run_job(search, done)

    # Ofrece acciones sobre la ruta del documento seleccionado, no sobre su etiqueta visible.
    def library_menu(self, item, internal):
        if item is None or (self.worker and self.worker.isRunning()):
            return
        path = Path(item.data(Qt.UserRole))
        menu = QMenu(self)
        menu.addAction(i18n.tr("Ver PDF"), lambda: os.startfile(str(path)))
        menu.addAction(i18n.tr("Añadir hojas"), lambda: self.append_menu(path))
        if internal:
            menu.addAction(i18n.tr("Guardar PDF…"), lambda: self.export_draft(path))
            if self.internal_files.count() >= 2:
                menu.addAction(
                    i18n.tr("Unir con otros sin exportar…"),
                    lambda: self.merge_unexported_drafts(path),
                )
        menu.addAction(
            i18n.tr("Cambiar nombre"), lambda: self.rename_document(path, internal)
        )
        menu.addAction(
            i18n.tr("Eliminar"), lambda: self.delete_document(path, internal)
        )
        from PySide6.QtGui import QCursor

        menu.exec(QCursor.pos())

    # Valida el nombre y evita reemplazar otro archivo al renombrar.
    def rename_document(self, path, internal):
        name, accepted = QInputDialog.getText(
            self, i18n.tr("Cambiar nombre"), i18n.tr("Nombre del documento")
        )
        if not accepted:
            return
        if (
            not name.strip()
            or any(char in name for char in '/\\:*?"<>|')
            or name.startswith(".")
        ):
            QMessageBox.warning(self, i18n.tr("Error"), i18n.tr("Nombre no válido"))
            return
        try:
            if internal:
                (path.parent / "nombre.txt").write_text(name.strip(), "utf-8")
                self.refresh_library()
            else:
                target = path.with_name(
                    name if name.lower().endswith(".pdf") else name + ".pdf"
                )
                if target.exists():
                    raise ValueError(i18n.tr("Nombre ya usado o no disponible"))
                path.rename(target)
                self.search_device()
        except (OSError, ValueError) as error:
            self.failed(str(error))

    # Pide confirmación; limita el borrado recursivo a una carpeta propia de la biblioteca.
    def delete_document(self, path, internal):
        if (
            QMessageBox.question(
                self,
                i18n.tr("Eliminar"),
                path.name,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return
        try:
            if internal:
                # Only delete a known child of the application's own library.
                if path.parent.parent.resolve() != self.drafts.resolve():
                    raise ValueError("Invalid library path")
                shutil.rmtree(path.parent)
                self.refresh_library()
            else:
                path.unlink()
                self.search_device()
        except OSError as error:
            self.failed(str(error))

    # Permite elegir entre añadir PDF existentes o las páginas actuales del escáner.
    def append_menu(self, target):
        menu = QMenu(self)
        menu.addAction(i18n.tr("Añadir PDF"), lambda: self.append_from_pdf(target))
        menu.addAction(
            i18n.tr("Añadir páginas del escáner"), lambda: self.append_from_scan(target)
        )
        from PySide6.QtGui import QCursor

        menu.exec(QCursor.pos())

    # Selecciona los documentos que se añadirán al PDF original.
    def append_from_pdf(self, target):
        paths, _ = QFileDialog.getOpenFileNames(
            self, i18n.tr("Añadir PDF"), "", "PDF (*.pdf)"
        )
        if paths:
            self.confirm_append(target, paths)

    # Compone primero las nuevas páginas; solo después solicita reemplazar el original.
    def append_from_scan(self, target):
        paths = self.need_images()
        if not paths:
            return
        editor = LayoutEditor(paths, self)
        if editor.exec() != QDialog.Accepted:
            return
        addition = Path(self.session.name) / (uuid.uuid4().hex + ".pdf")
        self.run_job(
            lambda progress: core.layout_pdf(paths, addition, editor.specs, progress),
            lambda _: self.confirm_append(target, [addition]),
        )

    # Presenta la advertencia explícita de sobrescritura antes de ejecutar la transacción.
    def confirm_append(self, target, additions):
        question = i18n.tr(
            "Se añadirán las páginas y se sobrescribirá el PDF original. Se conservará una copia de recuperación. ¿Continuar?"
        )
        if (
            QMessageBox.warning(
                self,
                i18n.tr("Añadir hojas"),
                question + "\n\n" + str(target),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            != QMessageBox.Yes
        ):
            return

        # Detiene el temporizador y libera el dispositivo de cámara.
        def done(result):
            if target.parent.parent == self.drafts:
                (target.parent / ".extended").touch()
            self.completed(result)

        from PySide6.QtCore import QTimer

        QTimer.singleShot(
            0,
            lambda: self.run_job(
                lambda progress: core.append_pdf(target, additions, progress), done
            ),
        )

    # Deshabilita acciones mientras trabaja el hilo y entrega resultados cuando este termina.
    def run_job(self, fn, on_success=None):
        if self.worker and self.worker.isRunning():
            return
        self.tabs.setEnabled(False)
        self.gear.setEnabled(False)
        self.status.setText(i18n.tr("Procesando…"))
        self.status.show()
        self.worker = Worker(fn)
        self.worker.progress.connect(self.status.setText)
        # Deliver the result only after QThread has stopped, allowing chained jobs.
        result = {}
        self.worker.completed.connect(lambda value: result.update(value=value))
        self.worker.failed.connect(self.failed)

        def finished():
            self.finish_job()
            self.status.hide()
            if "value" in result:
                (on_success or self.completed)(result["value"])

        self.worker.finished.connect(finished)
        self.worker.start()

    # Despliega tema, permisos, idioma y ayuda sin un botón redundante de cierre.
    def settings_menu(self):
        from expressive import SettingsMenu
        menu=getattr(self,"_settings_popup",None)
        if menu is not None and menu.isVisible():
            menu.close();return
        if menu is None:
            menu=SettingsMenu(self,self.gear);self._settings_popup=menu
        menu.clear()
        dark = self.settings.value("dark", False, type=bool)
        menu.addAction(
            i18n.tr("Cambiar a modo claro" if dark else "Cambiar a modo noche"),
            self.toggle_theme,
        )
        menu.addAction(i18n.tr("Idioma"), self.choose_language)
        menu.addAction(i18n.tr("Orden de pestañas"), self.choose_tab_order)
        menu.addAction(i18n.tr("Configuración de módulos"), self.open_modules)
        menu.addSeparator()
        export_now = menu.addAction(i18n.tr("Exportar inmediatamente"))
        export_now.setCheckable(True)
        export_now.setChecked(self.settings.value("exportImmediately", True, type=bool))
        def remember_export(enabled):
            self.settings.setValue("exportImmediately", enabled)
            self.settings.sync()
        export_now.toggled.connect(remember_export)
        auto_open = menu.addAction(i18n.tr("Abrir PDF después de unir"))
        auto_open.setCheckable(True)
        auto_open.setChecked(self.settings.value("openMergedPdf", False, type=bool))
        def remember(enabled):
            self.settings.setValue("openMergedPdf", enabled)
            self.settings.sync()
        auto_open.toggled.connect(remember)
        ia_slop = menu.addAction(i18n.tr("Mensajes IA slop"))
        ia_slop.setCheckable(True)
        ia_slop.setChecked(self.settings.value("iaSlopMessages", True, type=bool))
        def toggle_ia_slop(enabled):
            self.settings.setValue("iaSlopMessages", enabled)
            self.settings.sync()
            self.apply_ia_slop_visibility()
        ia_slop.toggled.connect(toggle_ia_slop)
        menu.addSeparator()
        menu.addAction(i18n.tr("¿Cómo funciona?"), self.help)
        menu.addAction(i18n.tr("Información adicional"), self.additional_info)
        menu.popup(self.gear.mapToGlobal(self.gear.rect().bottomLeft()))

    def merge_unexported_drafts(self, initial_path=None):
        dialog = QDialog(self)
        dialog.setWindowTitle(i18n.tr("Unir con otros sin exportar…"))
        layout = QVBoxLayout(dialog)
        layout.addWidget(self.label(i18n.tr("Marca los documentos que quieres unir:")))
        listing = QListWidget()
        for i in range(self.internal_files.count()):
            src = self.internal_files.item(i)
            item = QListWidgetItem(src.text())
            item.setData(Qt.UserRole, src.data(Qt.UserRole))
            item.setFlags(item.flags() | Qt.ItemIsUserCheckable)
            checked = initial_path is not None and Path(src.data(Qt.UserRole)) == Path(initial_path)
            item.setCheckState(Qt.Checked if checked else Qt.Unchecked)
            listing.addItem(item)
        layout.addWidget(listing)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() != QDialog.Accepted:
            return
        selected = [
            listing.item(i).data(Qt.UserRole)
            for i in range(listing.count())
            if listing.item(i).checkState() == Qt.Checked
        ]
        if len(selected) < 2:
            QMessageBox.information(
                self, i18n.tr("Unir varios PDF"), i18n.tr("Selecciona al menos dos documentos.")
            )
            return
        target = self.destination(i18n.tr("Guardar PDF unido"), ".pdf")
        if not target:
            return
        self.run_job(lambda progress: core.merge_pdfs(selected, target, progress), self.merge_completed)

    def choose_tab_order(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(i18n.tr("Orden de pestañas"))
        layout = QVBoxLayout(dialog)
        listing = QListWidget()
        labels = {"scanner": "Escáner de documentos", "pdf": "Gestor de PDF"}
        for key in self.tab_order():
            item = QListWidgetItem(i18n.tr(labels[key]))
            item.setData(Qt.UserRole, key)
            listing.addItem(item)
        listing.setCurrentRow(0)
        layout.addWidget(listing)
        row = QHBoxLayout()
        row.addWidget(self.button("↑ Subir", lambda: self.move(listing, -1)))
        row.addWidget(self.button("↓ Bajar", lambda: self.move(listing, 1)))
        layout.addLayout(row)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() == QDialog.Accepted:
            new_order = [listing.item(i).data(Qt.UserRole) for i in range(listing.count())]
            self.settings.setValue("tabOrder", ",".join(new_order))
            self.settings.sync()
            self.apply_tab_order()

    def reload_tool_operations(self):
        current_id = self.tool_registry.get(self.operation.currentIndex()).tool_id
        self.operation.blockSignals(True)
        self.operation.clear()
        self.operation.addItems([i18n.tr(tool.title) for tool in self.tool_registry.tools])
        idx = next(
            (i for i, t in enumerate(self.tool_registry.tools) if t.tool_id == current_id),
            0,
        )
        self.operation.setCurrentIndex(idx)
        self.operation.blockSignals(False)
        self.operation_changed()

    def open_modules(self):
        self.tool_registry.load_optional_modules()
        dialog = ModulesDialog(
            self, self.tool_registry, self.settings, on_changed=self.reload_tool_operations
        )
        QTimer.singleShot(0, dialog.maybe_show_intro_notice)
        dialog.exec()

    def additional_info(self):
        """Versión y agradecimiento en una ventana accesible desde Configuración."""
        dialog = QDialog(self)
        dialog.setWindowTitle(i18n.tr("Información adicional"))
        layout = QVBoxLayout(dialog)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        layout.addWidget(QLabel("FolioScan · v" + VERSION))
        layout.addWidget(QLabel(i18n.tr("Gracias por descargar la aplicación.")))
        link = QLabel('<a href="https://github.com/Brass-Ebort">github.com/Brass-Ebort</a>')
        link.setOpenExternalLinks(True)
        layout.addWidget(link)
        qt_notice = QLabel("Qt / PySide6 / Shiboken6 · LGPLv3")
        layout.addWidget(qt_notice)
        # Avisos externos y legibles también cuando se sustituyen las bibliotecas LGPL.
        legal = QPushButton(i18n.tr("Licencias y avisos"))
        def open_legal():
            from app import ASSETS
            from PySide6.QtCore import QUrl
            from PySide6.QtGui import QDesktopServices
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(ASSETS / "legal")))
        legal.clicked.connect(open_legal)
        layout.addWidget(legal)
        dialog.exec()

    # Persiste el idioma seleccionado y actualiza la interfaz con el catálogo local.
    def choose_language(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(i18n.tr("Idioma"))
        layout = QVBoxLayout(dialog)
        choices = QComboBox()
        choices.addItems(i18n.NAMES)
        choices.setCurrentIndex(i18n.CODES.index(i18n.language))
        layout.addWidget(choices)
        notice = QLabel(
            i18n.tr("¿Falta tu idioma? Contacta conmigo en GitHub.")
            + '<br><a href="https://github.com/Brass-Ebort">github.com/Brass-Ebort</a>'
        )
        notice.setOpenExternalLinks(True)
        layout.addWidget(notice)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        if dialog.exec() == QDialog.Accepted:
            i18n.language = i18n.CODES[choices.currentIndex()]
            self.settings.setValue("language", i18n.language)
            self.settings.sync()
            i18n.apply(self)
            for listing in (self.scan_files, self.tool_files, self.internal_files, self.device_files):
                listing.viewport().update()

    # Muestra el tutorial interactivo opcional al primer arranque en entorno gráfico real.
    def showEvent(self, event):
        super().showEvent(event)
        if (
            not getattr(self, "_tutorial_scheduled", False)
            and os.environ.get("QT_QPA_PLATFORM") != "offscreen"
            and not self.settings.value("tutorialSeen", False, type=bool)
        ):
            self._tutorial_scheduled = True
            QTimer.singleShot(350, lambda: self.start_tutorial("scanner"))

    # Lanza el tutorial guiado resaltando los controles principales de Escáner o Gestor PDF.
    def start_tutorial(self, mode="scanner"):
        existing = getattr(self, "_tutorial_overlay", None)
        if existing is not None:
            existing.finish()
        if mode == "pdf":
            self.tabs.setCurrentIndex(self.tabs.indexOf(self._pdf_page))
            steps = [
                (
                    self.operation,
                    "Elegir operación",
                    "Elige si quieres unir PDF, separarlos, pasar a JPG o crear un PDF desde imágenes.",
                ),
                (
                    self.tool_files,
                    "Selecciona archivos",
                    "Añade o arrastra aquí los archivos para la operación elegida.",
                ),
                (
                    self.btn_process_tools,
                    "Procesar",
                    "Cuando tengas los archivos listos, pulsa Procesar para generar y guardar el resultado.",
                ),
            ]
        elif mode == "layout":
            self.tabs.setCurrentIndex(self.tabs.indexOf(self._scanner_page))
            steps = [
                (
                    self.btn_prepare_output,
                    "Preparar salida",
                    "Pulsa Preparar salida con tus páginas cargadas para abrir el editor de hoja, escala, posición y exportación.",
                ),
                (
                    self.preview,
                    "Vista previa en directo",
                    "En el editor verás la vista previa a la izquierda y a la derecha el formato de papel (DIN A o personalizado en mm/px/pulgadas).",
                ),
                (
                    self.library_tabs,
                    "Formato y guardado",
                    "Puedes girar escaneo y hoja por separado, aplicar a todas las páginas y exportar como PDF, JPG o PNG; si cancelas el destino, queda en Sin exportar.",
                ),
            ]
        elif mode == "advanced":
            self.tabs.setCurrentIndex(self.tabs.indexOf(self._scanner_page))
            steps = [
                (
                    self.btn_scan_crop,
                    "Ajustar bordes / color",
                    "Corrige la perspectiva por cuatro esquinas y mejora contraste o color sin alterar la foto original.",
                ),
                (
                    self.btn_prepare_output,
                    "Preparar salida",
                    "Elige papel DIN A o medidas personalizadas, escala, posición y giro independiente de imagen y hoja.",
                ),
                (
                    self.library_tabs,
                    "Ampliar PDF existentes",
                    "Haz doble clic o clic derecho en un PDF para abrirlo, renombrarlo, unir borradores o añadir hojas con copia .recovery.",
                ),
            ]
        else:
            self.tabs.setCurrentIndex(self.tabs.indexOf(self._scanner_page))
            steps = [
                (
                    self.btn_import_scan,
                    "Añadir páginas",
                    "Importa fotos o PDF, o captura hojas con la webcam.",
                ),
                (
                    self.scan_files,
                    "Ordena y revisa",
                    "Aquí verás tus páginas. Arrastra para ordenar o pulsa Supr para quitar.",
                ),
                (
                    self.btn_prepare_output,
                    "Procesar y exportar hoja",
                    "Pulsa Preparar salida para ajustar tamaño, rotación y guardar tu documento en PDF, JPG o PNG.",
                ),
                (
                    self.library_tabs,
                    "Mis documentos",
                    "Tus borradores sin exportar y los PDF de tu equipo aparecen aquí.",
                ),
                (
                    self.gear,
                    "Configuración",
                    "Aquí puedes repetir este tutorial, abrir los demás tutoriales, cambiar tema/idioma o gestionar módulos.",
                ),
            ]
        dark = self.settings.value("dark", False, type=bool)

        def done():
            self._tutorial_overlay = None
            self.settings.setValue("tutorialSeen", True)
            self.settings.sync()

        self._tutorial_overlay = TutorialOverlay(self, steps, dark=dark, on_finish=done)

    # Muestra instrucciones, límites reales, portabilidad de Datos y acceso a los tutoriales.
    def help(self):
        dialog = QDialog(self)
        dialog.setWindowTitle(i18n.tr("¿Cómo funciona?"))
        layout = QVBoxLayout(dialog)
        layout.setSpacing(12)
        info = self.label(
            i18n.tr(
                "Escanea o importa páginas, ajusta sus bordes y prepara la salida: papel, píxeles, escala y posición. En Mis documentos puedes añadir hojas a un PDF tras confirmar; queda una copia .recovery. Los PDF del dispositivo requieren permiso o elegir carpeta. Cada exportación pide destino. Procesamiento local; Android requiere Servicios de Google Play y una descarga inicial. Los pliegues fuertes y el texto oculto no se reconstruyen. Haz una copia antes de desinstalar. FolioScan — código disponible para uso no comercial."
            )
            + "\n\n"
            + i18n.tr(
                "Portabilidad en Windows: tus preferencias, biblioteca y módulos opcionales (Datos/Modulos) se guardan en la carpeta Datos junto al ejecutable. Si mueves solo el EXE, esos archivos no se moverán con él."
            )
        )
        layout.addWidget(info)
        tutorials_row1 = QHBoxLayout()
        tutorials_row1.addWidget(
            self.button(
                i18n.tr("Tutorial: Escáner"),
                lambda: (dialog.accept(), QTimer.singleShot(0, lambda: self.start_tutorial("scanner"))),
            )
        )
        tutorials_row1.addWidget(
            self.button(
                i18n.tr("Tutorial: Preparar salida"),
                lambda: (dialog.accept(), QTimer.singleShot(0, lambda: self.start_tutorial("layout"))),
            )
        )
        layout.addLayout(tutorials_row1)
        tutorials_row2 = QHBoxLayout()
        tutorials_row2.addWidget(
            self.button(
                i18n.tr("Tutorial: Avanzado"),
                lambda: (dialog.accept(), QTimer.singleShot(0, lambda: self.start_tutorial("advanced"))),
            )
        )
        tutorials_row2.addWidget(
            self.button(
                i18n.tr("Tutorial: Gestor de PDF"),
                lambda: (dialog.accept(), QTimer.singleShot(0, lambda: self.start_tutorial("pdf"))),
            )
        )
        layout.addLayout(tutorials_row2)
        close_btn = self.button(i18n.tr("Entendido"), dialog.accept, True)
        layout.addWidget(close_btn)
        dialog.setMinimumWidth(460)
        dialog.exec()

    # Impide cerrar durante una escritura y conserva preferencias y sesión.
    def closeEvent(self, event):
        if (self.worker and self.worker.isRunning()) or self.pdf_preview.running():
            event.ignore()
            return
        self.persist_session()
        self.settings.sync()
        event.accept()
