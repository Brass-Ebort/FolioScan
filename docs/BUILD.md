# Compilación y arquitectura / Building & Architecture

## Arquitectura / Architecture

- **Android (`app/src/main/java/es/folioscan/app`):** Java, Gradle 8.11.1, AndroidX, Google ML Kit Document Scanner y PDFBox Android (`minSdk 26`, `targetSdk 35`).
- **Windows (`desktop/`):** Python 3.12 x64, PySide6/Qt, Pillow, OpenCV, `pypdf`, `pypdfium2` (PDFium) y `reportlab`, empaquetado como ejecutable portable único con PyInstaller.
  - `app.py` y `v3.py`: interfaz principal, escáner, gestor de PDF y biblioteca local.
  - `core.py`: procesamiento de imágenes y operaciones PDF transaccionales.
  - `modern_editor.py` y `document_preview.py`: editor de salida y vista previa.
  - `expressive.py`: paleta azul, temas claro/oscuro y widgets Qt compartidos.
- **Traducciones (`shared/translations.tsv`):** catálogo común en 11 idiomas (`es`, `en`, `fr`, `it`, `pt`, `nl`, `uk`, `ru`, `sv`, `pl`, `cs`). Sincronizable con `python scripts/sync_translations.py`.

---

## Compilar Android / Building Android

Requisitos: **JDK 17**, **Android SDK (API 35, Build Tools 35.0.0)** y credenciales de firma externas.

1. Configura `JAVA_HOME` y `ANDROID_HOME` (o `local.properties` con `sdk.dir`).
2. Coloca las credenciales de firma fuera del repositorio en `~/.folioscan/signing/release.properties` (o la ruta indicada por `FOLIOSCAN_SIGNING_PROPERTIES`) con `storeFile`, `storePassword`, `keyAlias` y `keyPassword`. **Nunca subas claves ni `release.properties` al repositorio.**
3. Ejecuta desde la raíz en PowerShell:

```powershell
./Compilar.ps1
```

O con Gradle directamente:

```powershell
./gradlew.bat :app:assembleRelease :app:testDebugUnitTest :app:lintDebug
```

Salida: `app/build/outputs/apk/release/app-release.apk`.

---

## Compilar Windows / Building Windows

Requisitos: **Python 3.12 x64** y Visual Studio Community con redistribuibles C++ (VC/Redist) para el empaquetado portable.

```powershell
cd desktop
py -3.12 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe launcher.py
./Compilar-Windows.ps1
```

Salida: `desktop/dist/FolioScan-<version>-portable.exe`.

### Pruebas y verificación / Tests & Verification

```powershell
# Android (pruebas unitarias y Lint)
./gradlew.bat :app:testDebugUnitTest :app:lintDebug

# Windows (pruebas unitarias y de interfaz)
cd desktop
./.venv/Scripts/python.exe -m unittest test_core test_ui test_v3 test_drop test_runtime_terms test_modern -v

# Verificación aislada del EXE portable y empaquetado
./.venv/Scripts/python.exe ../scripts/verify_portable.py
./.venv/Scripts/python.exe ../scripts/audit_windows_binary_inventory.py
./.venv/Scripts/python.exe ../scripts/package_pc_preview.py --output <carpeta_destino>
```

> Las pruebas automáticas usan documentos e imágenes sintéticos; no sustituyen a pruebas físicas de cámara, hardware específico o dispositivos reales. Para reemplazo de bibliotecas Qt LGPL, consulta [AVISO_QT_LGPL.md](../AVISO_QT_LGPL.md).
