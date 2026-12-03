# Módulos opcionales de FolioScan (Windows — Experimental)

> **Estado:** capacidad experimental y completamente opcional disponible en la versión de Windows. Permite ampliar FolioScan (por ejemplo con nuevas operaciones en el *Gestor de PDF* como PDF a Word o extracción de texto) sin modificar el núcleo ni añadir dependencias pesadas a la aplicación base.

---

## Dónde se guardan los módulos

Los módulos se almacenan en la carpeta **`Datos/Modulos`** situada junto al ejecutable portable (`FolioScan.exe`), junto con un archivo `estado.json` que recuerda si cada módulo está habilitado y su fecha de instalación.

> **Importante sobre portabilidad:** si mueves únicamente `FolioScan.exe` a otra carpeta u otro equipo, **no** se trasladarán tus módulos ni los documentos y preferencias de tu biblioteca. Para conservarlo todo, mueve siempre la carpeta **`Datos`** junto al ejecutable.

---

## Cómo instalar o gestionar módulos

1. Pulsa el icono de **Configuración (`⚙`)** en la esquina superior derecha.
2. Abre **Configuración de módulos**.
3. Pulsa **Añadir** y selecciona el archivo `.py` del módulo.
4. Puedes activarlo o desactivarlo con la casilla **Habilitado**, recargar la carpeta con **Actualizar** o eliminarlo con **Eliminar**.

---

## Cómo crear tu propio módulo

Un módulo es un archivo Python (`.py`) que define opcionalmente `MODULE_NAME` y `MODULE_VERSION`, y expone una función `register(registry)` que añade una o más operaciones `ToolSpec` al registro del Gestor de PDF.

### Plantilla de ejemplo (`mi_modulo.py`)

```python
from tools_registry import ToolSpec

MODULE_NAME = "Mi herramienta PDF"
MODULE_VERSION = "0.1"


def ejecutar(paths, destination, paper_format, progress):
    """
    paths: list[str] -> rutas de los archivos seleccionados por el usuario.
    destination: str -> ruta de salida elegida en el diálogo Guardar.
    paper_format: str -> formato de papel seleccionado (si supports_paper_format=True).
    progress: Callable[[int], None] -> callback opcional de progreso (0..100).
    Devuelve la ruta final guardada.
    """
    # Implementa aquí tu lógica local (p. ej. con pypdf, Pillow o librerías propias)
    progress(100)
    return destination


def register(registry):
    registry.register(
        ToolSpec(
            tool_id="mi_herramienta_pdf",
            title="Mi herramienta PDF",
            input_kind="pdf",          # "pdf" o "image"
            min_files=1,               # mínimo de archivos requeridos
            output_filter="PDF (*.pdf)",
            default_filename="salida.pdf",
            supports_paper_format=False,
            optional=True,
            runner=ejecutar,
        )
    )
```

### Buenas prácticas y seguridad
- Ejecuta únicamente módulos en los que confíes: un módulo `.py` se ejecuta en local con los mismos permisos que la aplicación.
- Evita modificar los archivos de entrada en su sitio; escribe siempre en `destination` (o en un temporal y reemplaza al terminar).
- Respeta la licencia de cualquier biblioteca adicional que utilices en tu extensión.
