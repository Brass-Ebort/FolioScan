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
