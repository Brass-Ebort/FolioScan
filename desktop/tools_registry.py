"""Modular registry and manager for built-in and optional FolioScan PC modules.

Optional add-ons (such as future PDF-to-Word, OCR, or custom themes) live in
`Datos/Modulos` beside the portable executable. Each `.py` module may define:
  - MODULE_NAME: str (optional display name)
  - MODULE_VERSION: str (optional version string, e.g. "0.1")
  - register(registry): callable registering one or more ToolSpec entries
"""
from dataclasses import dataclass
from datetime import datetime
import importlib.util
import json
from pathlib import Path
import shutil
from typing import Callable, Optional


@dataclass(frozen=True)
class ToolSpec:
    tool_id: str
    title: str
    input_kind: str = "pdf"  # "pdf" or "image"
    min_files: int = 1
    output_filter: str = "PDF (*.pdf)"
    default_filename: str = "resultado.pdf"
    supports_paper_format: bool = False
    optional: bool = False
    runner: Optional[Callable] = None


@dataclass
class ModuleEntry:
    filename: str
    path: Path
    name: str
    version: str
    added: str
    enabled: bool = True
    error: str = ""


BUILTIN_TOOLS = (
    ToolSpec("merge", "Unir varios PDF", "pdf", 2, "PDF (*.pdf)", "unido.pdf"),
    ToolSpec("split", "Separar PDF en páginas · ZIP", "pdf", 1, "ZIP (*.zip)", "paginas.zip"),
    ToolSpec("render", "PDF a imágenes JPG · ZIP", "pdf", 1, "ZIP (*.zip)", "imagenes.zip"),
    ToolSpec("images", "Imágenes a PDF", "image", 1, "PDF (*.pdf)", "documento.pdf", True),
)


class ToolRegistry:
    """Ordered catalog of PDF Manager tools and optional PC modules in Datos/Modulos."""

    def __init__(self, modules_dir: Optional[Path] = None):
        self._tools: list[ToolSpec] = list(BUILTIN_TOOLS)
        self.modules_dir: Optional[Path] = Path(modules_dir) if modules_dir else None
        self.entries: list[ModuleEntry] = []
        self.load_errors: list[tuple[str, str]] = []

    @property
    def tools(self) -> list[ToolSpec]:
        return list(self._tools)

    def get(self, index: int) -> ToolSpec:
        if 0 <= index < len(self._tools):
            return self._tools[index]
        return self._tools[0]

    def register(self, spec: ToolSpec) -> None:
        if not spec.tool_id or not spec.title:
            raise ValueError("ToolSpec requires tool_id and title")
        if spec.input_kind not in ("pdf", "image"):
            raise ValueError("input_kind must be 'pdf' or 'image'")
        if any(existing.tool_id == spec.tool_id for existing in self._tools):
            raise ValueError(f"Duplicate tool_id: {spec.tool_id}")
        self._tools.append(spec)

    def _state_file(self, directory: Path) -> Path:
        return directory / "estado.json"

    def _read_state(self, directory: Path) -> dict:
        state_path = self._state_file(directory)
        try:
            data = json.loads(state_path.read_text("utf-8"))
            if isinstance(data, dict):
                return data
        except (OSError, ValueError):
            pass
        return {}

    def _write_state(self, directory: Path, state: dict) -> None:
        directory.mkdir(parents=True, exist_ok=True)
        staged = self._state_file(directory).with_suffix(".tmp")
        staged.write_text(json.dumps(state, indent=2, ensure_ascii=False), "utf-8")
        staged.replace(self._state_file(directory))

    def _inspect_metadata(self, path: Path) -> tuple[str, str]:
        name = path.stem
        version = "0.1"
        try:
            source = path.read_text("utf-8", errors="ignore")
            for line in source.splitlines()[:40]:
                stripped = line.strip()
                if stripped.startswith("MODULE_NAME") and "=" in stripped:
                    val = stripped.split("=", 1)[1].strip().strip("\"'")
                    if val:
                        name = val
                elif stripped.startswith("MODULE_VERSION") and "=" in stripped:
                    val = stripped.split("=", 1)[1].strip().strip("\"'")
                    if val:
                        version = val
        except OSError:
            pass
        return name, version

    def load_optional_modules(self, directory: Optional[Path] = None) -> list[ToolSpec]:
        """Reload all optional *.py modules from `directory` (defaults to Datos/Modulos)."""
        target = Path(directory) if directory else self.modules_dir
        if target is not None:
            self.modules_dir = target
        self._tools = list(BUILTIN_TOOLS)
        self.entries = []
        self.load_errors = []
        loaded: list[ToolSpec] = []
        if target is None or not target.is_dir():
            return loaded
        state = self._read_state(target)
        changed = False
        before = len(self._tools)
        for path in sorted(target.glob("*.py")):
            if path.name.startswith("_"):
                continue
            meta = state.get(path.name)
            if not isinstance(meta, dict):
                mtime = datetime.fromtimestamp(path.stat().st_mtime).strftime("%d/%m/%Y")
                meta = {"added": mtime, "enabled": True}
                state[path.name] = meta
                changed = True
            enabled = bool(meta.get("enabled", True))
            added = str(meta.get("added") or datetime.now().strftime("%d/%m/%Y"))
            mod_name, mod_version = self._inspect_metadata(path)
            entry = ModuleEntry(
                filename=path.name,
                path=path,
                name=mod_name,
                version=mod_version,
                added=added,
                enabled=enabled,
            )
            if enabled:
                try:
                    spec = importlib.util.spec_from_file_location(
                        f"folioscan_mod_{path.stem}", str(path)
                    )
                    if spec is not None and spec.loader is not None:
                        module = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(module)
                        entry.name = str(getattr(module, "MODULE_NAME", entry.name))
                        entry.version = str(getattr(module, "MODULE_VERSION", entry.version))
                        register_fn = getattr(module, "register", None)
                        if callable(register_fn):
                            register_fn(self)
                except Exception as error:
                    entry.error = str(error)
                    self.load_errors.append((path.name, str(error)))
            self.entries.append(entry)
        if changed:
            try:
                self._write_state(target, state)
            except OSError:
                pass
        loaded.extend(self._tools[before:])
        return loaded

    def add_module(self, source_path: Path) -> ModuleEntry:
        """Copy a `.py` module into Datos/Modulos, record its date, and reload."""
        if self.modules_dir is None:
            raise ValueError("No modules directory configured")
        src = Path(source_path)
        if not src.is_file() or src.suffix.lower() != ".py":
            raise ValueError("El módulo debe ser un archivo .py válido.")
        self.modules_dir.mkdir(parents=True, exist_ok=True)
        dest = self.modules_dir / src.name
        shutil.copy2(src, dest)
        state = self._read_state(self.modules_dir)
        state[dest.name] = {
            "added": datetime.now().strftime("%d/%m/%Y"),
            "enabled": True,
        }
        self._write_state(self.modules_dir, state)
        self.load_optional_modules(self.modules_dir)
        return next(e for e in self.entries if e.filename == dest.name)

    def remove_module(self, filename: str) -> None:
        """Remove an installed module from Datos/Modulos and reload."""
        if self.modules_dir is None:
            return
        target = (self.modules_dir / filename).resolve()
        if self.modules_dir.resolve() not in target.parents:
            raise ValueError("Invalid module path")
        if target.is_file():
            target.unlink()
        state = self._read_state(self.modules_dir)
        state.pop(filename, None)
        self._write_state(self.modules_dir, state)
        self.load_optional_modules(self.modules_dir)

    def set_enabled(self, filename: str, enabled: bool) -> None:
        """Persist enabled/disabled state for a module and reload."""
        if self.modules_dir is None:
            return
        state = self._read_state(self.modules_dir)
        entry = state.get(filename) or {"added": datetime.now().strftime("%d/%m/%Y")}
        entry["enabled"] = bool(enabled)
        state[filename] = entry
        self._write_state(self.modules_dir, state)
        self.load_optional_modules(self.modules_dir)
