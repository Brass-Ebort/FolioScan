# Privacidad y permisos / Privacy & Permissions

## Español

FolioScan no incluye cuentas, publicidad, telemetría propia ni servidores propios. El procesamiento de imágenes, conversión, composición y gestión de PDF se realiza localmente en tu dispositivo.

### Android y Google ML Kit
- El escáner de documentos en Android utiliza **Google ML Kit Document Scanner** a través de **Google Play Services**.
- Según la documentación oficial de Google, las imágenes de entrada y los resultados se procesan en el dispositivo y no se envían a los servidores de Google para procesarlos.
- Google Play Services puede descargar componentes o modelos necesarios y comunicar métricas técnicas de uso y rendimiento a Google. La ausencia del permiso `INTERNET` en FolioScan no impide las comunicaciones propias de Google Play Services.
- Referencias oficiales: [ML Kit Terms](https://developers.google.com/ml-kit/terms) · [Android Data Disclosure](https://developers.google.com/ml-kit/android-data-disclosure).

### Almacenamiento y permisos en Android
- **Modo normal (por defecto):** accede únicamente a `Documentos/FolioScan` (y sus subcarpetas) mediante el selector de carpetas del sistema (SAF).
- **Analizar todo el dispositivo (opcional):** requiere confirmación explícita y permiso amplio de almacenamiento del sistema. La búsqueda está acotada, puede cancelarse y omite `Android/data` y `Android/obb`. Para revocar el permiso del sistema tras desactivarlo, hazlo desde los ajustes de Android.
- **Copias de seguridad:** la copia automática de la biblioteca privada está desactivada. Exporta tus documentos importantes antes de desinstalar.

### Windows
- La webcam solo se utiliza cuando la abres explícitamente y con el permiso del sistema.
- Las preferencias, sesiones y biblioteca local se guardan en la carpeta `Datos` junto al ejecutable. FolioScan no añade cifrado propio en reposo: cualquier usuario con acceso a esas carpetas podrá leer los archivos.
- Al añadir páginas a un PDF existente se crea una copia temporal `.recovery` con la versión anterior.

### Compartir y nube
- Si compartes o exportas un archivo hacia Google Drive, correo u otra aplicación, esa transferencia se realiza bajo tu elección y queda sujeta a las condiciones del destino elegido.

---

## English

FolioScan includes no accounts, advertisements, first-party telemetry, or document servers. Image processing, PDF operations, layout composition, and file discovery run locally on your device.

### Android & Google ML Kit
- The Android document scanner uses **Google ML Kit Document Scanner** through **Google Play Services**.
- Per Google's official terms, document inputs and results are processed on-device and are not uploaded to Google servers for processing.
- Google Play Services may download required components/models and send technical usage/performance metrics to Google. FolioScan omitting the `INTERNET` permission does not prevent Google Play Services' own network activity.
- Official references: [ML Kit Terms](https://developers.google.com/ml-kit/terms) · [Android Data Disclosure](https://developers.google.com/ml-kit/android-data-disclosure).

### Storage & Permissions
- **Android default mode:** searches only `Documents/FolioScan` and its subfolders via the system folder picker (SAF).
- **Whole-device scan (optional):** requires explicit confirmation and broad storage permission. Search is bounded, cancellable, and skips `Android/data` and `Android/obb`.
- **Backups & encryption:** Android private library auto-backup is disabled; export documents before uninstalling. On Windows, data is stored unencrypted in `Datos` beside the executable; `.recovery` files store the previous PDF version when appending pages.
