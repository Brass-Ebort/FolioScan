# 1.0.0 — 2026-12-03

Primera versión estable unificada para **Windows** y **Android** (`versionCode 14`, misma firma de publicación):
- **Interfaz definitiva y esquinas corregidas (PC y Android):**
  - Windows: eliminada la esquina interior saliente de `QWidget#workspace`, tabla de *Configuración de módulos* ajustada a todo el ancho con columnas redimensionables y botón *Actualizar* deshabilitado temporalmente, opción **Exportar inmediatamente** (activada por defecto) y todas las opciones activables agrupadas juntas en el menú *Configuración*.
  - Android: retiradas las curvas sobrantes en las esquinas superiores del editor *Preparar salida*, *Mis documentos* y paneles compactos; eliminada la línea intermedia bajo las pestañas en modo horizontal/plegable; flechas de volver arriba (`↑`) asignadas al lado físico (izquierda/derecha) independientemente del orden de pestañas; botones más espaciados en la pestaña *Imagen* y `Quitar` en una sola línea.
- **Confirmaciones y controles adicionales (Android):**
  - Aviso desactivable al iniciar escaneo explicando el comportamiento del botón *Atrás* dentro de la cámara de Google Play Services.
  - Confirmación al borrar una página en *Preparar salida* (desactivable para el escaneo en curso, reactivándose en cada nuevo escaneo).
  - Reordenador de pestañas con botones **↑ Subir / ↓ Bajar** igual que en Windows.
- **Traducciones verificadas al 100 %:** auditoría automática de los 4 tutoriales (*Escáner*, *Preparar salida*, *Avanzado*, *Gestor de PDF*) y todos los diálogos en los 11 idiomas (268 cadenas sincronizadas).

# 0.6.2 — 2026-12-03

- **Interfaz y esquinas pulidas (Windows y Android):**
  - Windows: esquinas redondeadas en los paneles de pestañas (manteniendo recta la esquina superior izquierda donde encaja la pestaña), vista previa redondeada en el Gestor de PDF, tabla de *Configuración de módulos* con esquinas limpias y columnas redimensionables, margen simétrico en el panel del escáner y retirada del botón redundante *Girar 90°*.
  - Android: editor *Preparar salida* (`LayoutDialog`) y diálogos/menús flotantes (`I18n.Builder`) completamente adaptados a la paleta azul clara/oscura, y borde completo hasta el final en *Mis documentos*.
- **Opciones y personalización (Windows y Android):**
  - Nuevo interruptor **Mensajes IA slop** (activado por defecto, justo encima de *¿Cómo funciona?*) para ocultar las frases decorativas (*«Del papel a tu bolsillo»*, *«Tus PDF, a tu manera»*, etc.).
  - Nueva opción **Orden de pestañas** para reordenar *Escáner* y *Gestor de PDF* tanto en pestañas como en modo doble pantalla.
  - Aviso de confirmación en Windows al pulsar **Buscar PDF** mostrando exactamente qué carpetas se van a explorar.
  - Nueva acción **Unir con otros sin exportar…** en el menú de documentos de *Sin exportar* en ambas plataformas.
- **Plegables, navegación y editor (Android):**
  - Barra superior fija (`⚙` siempre visible al desplazarse), scroll independiente en cada mitad en modo plegable/horizontal con sus pestañas visibles arriba, y flechas flotantes de volver arriba (`↑`) a la izquierda (Escáner) y a la derecha (Gestor PDF).
  - En *Preparar salida*: botones `←`, `→` y `Quitar` para reordenar páginas o eliminar una captura sobrante sin perder el resto del escaneo.
- **Cuatro tutoriales guiados (Windows y Android):** añadido **Tutorial: Preparar salida** junto a *Escáner* (explicando el paso por *Sin exportar* en móvil), *Avanzado* (sin referencias a *Girar 90°*) y *Gestor de PDF*, traducidos a los 11 idiomas (`versionCode 13`, misma firma).

# 0.6.0 — 2026-12-03

- **Pestañas e interfaz (Windows y Android):** eliminadas las líneas residuales de las pestañas inactivas y la unión inferior de la pestaña activa en ambas plataformas, manteniendo intacta la paleta azul clara/oscura.
- **Limpieza visual:** textos de arrastre movidos al interior de sus recuadros vacíos, estado vacío en *Mis documentos*, retirada de frases redundantes (*«Selecciona un archivo y usa las flechas...»* y *«Listo»* en reposo), botones deshabilitados cuando no aplican, tecla `Supr` para quitar elementos y divisor vertical ajustable en Windows.
- **Editor de hoja (Android):** duplicado el botón **Girar hoja 90°** tanto en la pestaña *Hoja* como en *Imagen*.
- **Tutorial interactivo opcional (Windows y Android):** guía paso a paso con *spotlight* en el primer arranque (siempre con botón *Saltar*) incluyendo cómo procesar una hoja y el acceso a Opciones, más **Tutorial: Avanzado** y **Tutorial: Gestor de PDF** relanzables desde *¿Cómo funciona?*, traducidos a los 11 idiomas.
- **Gestor experimental de módulos opcionales (Windows):** nueva ventana **Configuración de módulos** en *Opciones* (tabla *Nombre / Versión / Añadido / Habilitado*, botones *Añadir*, *Eliminar*, *Actualizar*, aviso experimental opcional al abrir y almacenamiento en `Datos/Modulos`), documentación para desarrolladores en `docs/MODULES.md`, y registro modular equivalente (`ToolRegistry.java`) en Android.
- **Soporte para móviles plegables (Android):** al abrir el teléfono (`≥ 600 dp`) se muestran a la vez el *Escáner* y el *Gestor de PDF* lado a lado, con bloqueo de acción exclusivo para evitar ventanas o selectores simultáneos en conflicto.
- **Documentación y versionado:** consolidación de `docs/` en `docs/BUILD.md`, `docs/PRIVACY.md` y `docs/MODULES.md`, retirada de informes internos redundantes y actualización de versiones a `0.6.0` (`versionCode 12` en Android, misma firma de publicación).

# 0.5.1 — 2026-12-01

Windows: selección múltiple, arrastre acumulativo y filtros de entrada coherentes en las cuatro operaciones. ZIP por documento para separar/renderizar lotes. Apertura automática opcional del PDF unido. Integra el icono global y la identidad de Windows. Android: integra editor por pestañas, giros independientes y nuevo panel lateral; versionCode 11 y firma conservada.

# PC 0.5.0-preview — 2026-11-21

Editor de salida en dos columnas, medidas mm/px/inch sincronizadas, controles numéricos y giros independientes del papel y escaneo. Vista previa del gestor PDF en segundo plano. Estilo azul inspirado en Material Expressive y ventanas adaptadas al espacio disponible. Unión de PDF con listado de archivos protegidos, continuación explícita para restricciones y contraseña de apertura cuando corresponda. PDFium existente admite AES en memoria. Android sin cambios; su adaptación queda pendiente. Fuentes y EXE de prueba separados de 0.4.0.

# 0.4.0 — 2026-11-20

Android y Windows usan la misma numeración. Android: Documentos/FolioScan por defecto mediante SAF, modo de dispositivo completo opcional con aviso, búsqueda cancelable y acotada, tema inicial del sistema y Bouncy Castle 1.87. versionCode 8, misma firma de publicación. Windows conserva funciones y empaquetado autónomo, con metadatos 0.4.0. Fuentes, pruebas e informes actualizados.

# CorrecciÃ³n Android V3.2 â€” orientaciÃ³n de hoja

AÃ±ade Girar hoja 90Â° en Preparar salida. Conserva los ajustes por pÃ¡gina y cambia tambiÃ©n las dimensiones de salida JPG/PNG. versionCode 7; Windows sin cambios.

# V3.2 â€” 2026-11-12

Ajustes de navegaciÃ³n y configuraciÃ³n Android/Windows, idioma inicial del sistema, formato de papel contextual en Windows y eliminaciÃ³n del selector previo Android. Mantiene la clave de publicaciÃ³n de V3.1 corregida.

# Historial

## V3.1 / 3.1 â€” 2026-11-12

- Paleta azul clara y oscura; pestaÃ±a seleccionada mÃ¡s oscura y marcada para accesibilidad, tambiÃ©n en la biblioteca Android.
- Arrastrar fotos/PDF al escÃ¡ner de Windows y archivos al gestor de PDF. Se mantiene la reordenaciÃ³n interna.
- ImportaciÃ³n por lotes de fotos y pÃ¡ginas PDF, con reversiÃ³n del lote si falla.
- OrganizaciÃ³n del proyecto en herramientas de desarrollo, Versiones y Registros; eliminaciÃ³n de instaladores, duplicados y compilaciones regenerables.
- Android conserva paquete y firma; versiÃ³n 3.1, cÃ³digo 5.


## V3 / 3.0 â€” 2026-10-29

- Recupera el nombre FolioScan; conserva identificador Android y firma de actualizaciÃ³n.
- PestaÃ±as compactas junto al engranaje y tÃ­tulo en una lÃ­nea. Elimina mensajes y controles redundantes solicitados.
- Tema persistente y selector de once idiomas.
- Biblioteca Sin exportar / Del dispositivo; bÃºsqueda, apertura, renombrado y borrado de PDF.
- AmpliaciÃ³n de PDF con confirmaciÃ³n, preparaciÃ³n temporal y copia de recuperaciÃ³n.
- Editor posterior al escaneo con A0â€“A10, Original, tamaÃ±o personalizado, escala, desplazamiento y vista previa. PDF, JPG y PNG.
- Windows portable con ajustes, sesiÃ³n y biblioteca junto al ejecutable; selecciÃ³n de destino en cada exportaciÃ³n.
- Conserva uniÃ³n, separaciÃ³n a ZIP, PDF a JPG y fotos a PDF.
- Fuente comentada, guÃ­a de lectura lÃ­nea por lÃ­nea, pruebas y paquetes separados.
- Licencia no comercial para cÃ³digo propio y avisos separados para dependencias.

## V2 / 2.0

Modo oscuro persistente, herramientas PDF y primera versiÃ³n de escritorio. CorrecciÃ³n del empaquetado de DLL de Qt en Windows.

## RevisiÃ³n Windows V3.2 â€” 2026-11-18
- pypdf 7.1.0 y setuptools 84.2.1: correcciÃ³n de avisos conocidos.
- libffi 3.4.4 oficial, hash y aviso exacto verificados.
- DLL Microsoft excluidas: requisito de runtime oficial x64 externo, con iniciador de comprobaciÃ³n.
- 20 pruebas y autoprueba del EXE correctas; sin rediseÃ±o ni cambios Android.

## 2026-11-20 — EXE portable autónomo V3.2
Sustituye la entrega de carpeta/runtime externo por un EXE con dependencias integradas. CRT release de Visual Studio Community instalado, avisos y condiciones de primer inicio; sustitución LGPL opcional mediante Bibliotecas. Sin cambios Android ni rediseño.
