# FolioScan 0.5.1 — Windows y Android

Esta entrega parte de 0.4.0 y se centra en Windows. La APK estable no se ha modificado. El estilo se inspira en Material 3 Expressive, implementado con Qt/PySide; no es una aplicación que utilice los componentes Android de Material.

## Revisión visual — 26 de noviembre de 2026

Se recuperan los azules de 0.4.0. Los paneles tienen un fondo más claro y las pestañas activas comparten su color; los botones ganan contraste. Se eliminan los marcos duplicados de la biblioteca y las franjas de los desplegables. El editor ya no muestra el aviso de recorte y cabe sin desplazamiento a su tamaño inicial; conserva desplazamiento de seguridad para pantallas pequeñas.

## Cambios

- Preparar salida: vista previa a la izquierda; papel, dimensiones, posición, giros y salida a la derecha. El panel puede desplazarse en pantallas pequeñas; Hecho y Cancelar permanecen fuera de ese desplazamiento. Cambiar la orientación no agranda la ventana.
- Unidades mm, px, inch sincronizadas entre ancho y alto. Cambiar la unidad no modifica el documento. Escribir dimensiones cambia el preset a Personalizado. Los píxeles introducidos manualmente usan 150 ppp para su equivalencia física; los presets grandes limitan la resolución automática.
- Escala y desplazamientos tienen campo numérico, botones ± y desplazamiento de un punto porcentual con las flechas. Arrastrar el escaneo en la vista previa sigue disponible.
- Rotar escaneo y Rotar hoja son independientes, con dirección izquierda/derecha y ángulo editable entre 0° y 360°, incluidos presets cada 45°. Rotar hoja cambia el papel, sin girar la imagen. Los ángulos oblicuos recortan el contenido al contorno de la hoja girada; PDF/JPG/PNG se guardan en el rectángulo que la contiene, con blanco fuera del papel. Los originales no se modifican.
- Aplicar a todas copia los ajustes de la página actual, incluidos los giros; las demás páginas mantienen copias independientes.
- Gestor PDF: previsualización lateral con navegación entre páginas. Carga en segundo plano y resolución acotada. La selección más reciente prevalece si se cambia rápido de archivo.
- Pestañas unidas visualmente a su panel, desplegables sin marcos internos superpuestos y estilo claro/oscuro azul.
- La ventana principal abre a 820 × 600 píxeles lógicos o se adapta al espacio disponible; el editor abre a 900 × 650 o menos. Windows aplica su escala de pantalla.

## PDF protegidos

La unión inspecciona todos los documentos antes de pedir destino y muestra los afectados. Los primeros ocho aparecen en el resumen; Mostrar detalles contiene la lista completa con rutas. Unir de todas formas permite continuar si todos se pueden abrir, aunque tengan restricciones de edición. Si un PDF requiere contraseña de apertura, se ofrece Introducir contraseñas; una contraseña incorrecta no se omite ni se adivina. Los archivos corruptos impiden continuar.

PDFium, ya incluido, abre los PDF cifrados compatibles y prepara una copia descifrada en memoria. No se añaden paquetes criptográficos ni se guarda la contraseña en preferencias. La salida de la unión no está cifrada. Las firmas digitales no se conservan como firmas válidas al recomponer un PDF. Los originales permanecen intactos y las salidas se escriben de forma transaccional. Los permisos de uso de los documentos siguen correspondiendo al usuario.

## Qué probar

1. Abrir el EXE en una carpeta escribible. Utiliza Datos junto a ese EXE; no cambia automáticamente los documentos de la versión estable.
2. Importar dos fotos, preparar salida y alternar papel, unidades, giro y salida PDF/PNG. Revisar que la exportación corresponde a la vista previa.
3. Seleccionar varios PDF, navegar por la previsualización, reordenarlos y unirlos. Probar un documento con restricciones y otro con contraseña conocida.
4. Reducir la ventana, alternar tema y comprobar los controles con la escala de Windows habitual.

Las pruebas automatizadas emplean documentos sintéticos e incluyen RC4 y AES-256. No sustituyen la comprobación en todas las pantallas, webcams y colecciones de documentos reales.

## Siguiente fase: Android

Adaptar la composición sin saturar la pantalla; una columna en teléfonos estrechos y dos paneles en tablets y plegables abiertos. Conservar el estado al plegar, desplegar, girar o cambiar el tamaño de ventana; respetar bisagra, barras del sistema y áreas seguras. Integrar ajustes con el tema del sistema y revisar el aviso de PDF protegidos. Mantener Documentos/FolioScan como ámbito normal y la opción amplia con aviso. La adaptación completa a plegables queda pendiente; la revisión visual de Android se entrega ya como 0.5.0-preview.

## Fuentes consultadas

- https://m3.material.io/foundations/desktop/components
- https://m3.material.io/
- https://pypdf.readthedocs.io/en/stable/user/encryption-decryption.html
- https://pdfium.googlesource.com/pdfium.git/+/873ded4e412f8be6878aae8fce78b1c0de06153d/public/fpdf_save.h

El PDF de requisitos y las capturas personales se conservan en Registros/Interfaz-PC, fuera del código distribuido.

## Android 0.5.0-preview — 26 de noviembre de 2026

APK con versionCode 9: mantiene los azules de 0.4.0 y aplica fondos diferenciados de panel, pestañas activas del mismo tono, botones con mayor contraste y eliminación del aviso de recorte. Conserva la firma de publicación existente. Los cambios de escritorio específicos de Qt no se trasladan literalmente: Android mantiene sus controles nativos y el desplazamiento necesario en pantallas pequeñas. No incluye todavía el rediseño completo para plegables ni las nuevas funciones exclusivas del editor de PC.

## Revisión del 1 de diciembre de 2026

Android: editor sin ScrollView, organizado en Hoja, Imagen, Posición y Salida. Vista previa y acciones de guardar/cancelar persistentes; distribución lateral desde 600 dp. Giro de imagen de 90° a izquierda o derecha independiente de la orientación de hoja, conservado por página y aplicado a PDF/JPG/PNG sin modificar originales. La pantalla de esquinas de Google sigue siendo independiente. No se afirma todavía compatibilidad completa con todas las bisagras ni conservación del editor al recrear la actividad.

Panel lateral de ajustes no flotante, fondo hasta las barras del sistema y contenido con márgenes seguros. Orden: tema, idioma, permisos, Escoger carpeta, análisis del dispositivo, ayuda y licencias. APK versionCode 10, misma versión de prueba y firma.

Windows: icono global de QApplication y AppUserModelID estable antes de mostrar ventanas. Referencia: https://learn.microsoft.com/en-us/windows/win32/api/shobjidl_core/nf-shobjidl_core-setcurrentprocessexplicitappusermodelid

## Entrega 0.5.1

Windows admite selección múltiple y arrastre acumulativo en todos los modos. Los modos PDF rechazan imágenes y viceversa. Separar y convertir varios PDF genera un ZIP con carpetas numeradas por documento; con un solo PDF mantiene el formato anterior. La opción de Configuración para abrir el PDF después de unir se recuerda y solo actúa tras un guardado correcto. Android integra los cambios anteriores con versionCode 11.

## Revisión Windows — 2 de diciembre de 2026

Se elimina Administración de permisos del menú de PC. El acceso a ajustes de cámara aparece si falla la webcam. El engranaje permite abrir/cerrar ajustes y consume el clic de cierre para evitar reapertura. Las pestañas reservan el ancho del texto en negrita y no saltan de ancho al seleccionarlas. RESUMEN_PROYECTO.txt recoge decisiones, arquitectura y guía de colaboración. Android conserva el mismo APK 0.5.1.
