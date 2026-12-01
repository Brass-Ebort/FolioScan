# FolioScan 0.5.0-preview — desktop review

Windows-only preview based on 0.4.0. Android remains unchanged. The blue Qt interface is inspired by Material 3 Expressive; it does not use Android Material components.

The output editor places the preview on the left and scrollable settings on the right. Confirm/cancel stays visible on small screens. Units (mm, px, inch) are synchronized; switching units preserves geometry. Manual pixel dimensions use 150 dpi. Numeric percentage fields, one-step +/- and keyboard controls complement dragging. Scan and paper rotations are independent, with editable 0–360 degree angles and 45-degree presets. Oblique paper is clipped to its rotated outline inside a rectangular output canvas. Original images are never edited.

The PDF manager adds a bounded-resolution background preview with page navigation. Merge preflight lists affected documents. Restriction-only PDFs can be merged after explicit confirmation. PDFs requiring an opening password need the correct password; invalid files block the operation. PDFium decrypts compatible documents into memory without saving passwords. Merged output is unencrypted; recomposition does not preserve valid digital signatures. Output writes remain transactional.

The startup size adapts to the available screen. Both themes, dropdowns, units, rotation, library and existing drag/drop workflows have automated checks using synthetic documents. Hardware camera tests and every possible display/real-world PDF are outside this validation.

Android adaptation is the next phase after desktop review: compact versus two-pane layouts, foldable state preservation, hinge/system insets and the same protected-document workflow. The stable APK is not part of this PC preview.
