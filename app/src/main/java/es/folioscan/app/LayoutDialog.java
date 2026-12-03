package es.folioscan.app;

import android.app.*;
import android.graphics.*;
import android.os.Bundle;
import android.view.*;
import android.widget.*;
import java.io.File;
import java.util.function.Consumer;

/** Post-scan layout editor. Each page has independent scale and translation. */
public final class LayoutDialog extends Dialog {
  private File[] files;
  private LayoutSpec[] pages;
  private final File dir;
  private final Consumer<LayoutSpec[]> saved;
  private final boolean dark;
  private final int paperColor, panelColor, cardColor, softColor, accentColor, accentInk, inkColor, borderColor;
  private int index;
  private boolean loading;
  private boolean skipDeleteWarning;
  private Preview preview;
  private TextView number;
  private Button removePageBtn, moveLeftBtn, moveRightBtn;
  private Spinner format, output;
  private EditText width, height, pw, ph;
  private SeekBar zoom, x, y;
  private Bitmap bitmap;
  private final Activity activity;

  public LayoutDialog(Activity a, File dir, Consumer<LayoutSpec[]> callback) {
    super(a, a.getPreferences(0).getBoolean("dark",(a.getResources().getConfiguration().uiMode & android.content.res.Configuration.UI_MODE_NIGHT_MASK)==android.content.res.Configuration.UI_MODE_NIGHT_YES) ? R.style.DarkTheme : R.style.AppTheme);
    requestWindowFeature(Window.FEATURE_NO_TITLE);
    activity = a;
    this.dir = dir;
    boolean systemDark = (a.getResources().getConfiguration().uiMode & android.content.res.Configuration.UI_MODE_NIGHT_MASK) == android.content.res.Configuration.UI_MODE_NIGHT_YES;
    dark = a.getPreferences(0).getBoolean("dark", systemDark);
    paperColor = Color.parseColor(dark ? "#101B2B" : "#F3F7FC");
    panelColor = Color.parseColor(dark ? "#20364D" : "#EAF1FA");
    cardColor = Color.parseColor(dark ? "#1B2D44" : "#FFFFFF");
    softColor = Color.parseColor(dark ? "#365678" : "#DFEBF8");
    accentColor = Color.parseColor(dark ? "#8EC5FF" : "#2167B1");
    accentInk = Color.parseColor(dark ? "#10243C" : "#FFFFFF");
    inkColor = Color.parseColor(dark ? "#F1F6FC" : "#17334F");
    borderColor = Color.parseColor(dark ? "#456584" : "#B8CBE0");
    files = ScanModel.images(dir);
    saved = callback;
    pages = new LayoutSpec[files.length];
    for (int i = 0; i < pages.length; i++) pages[i] = new LayoutSpec();
  }

  private int dp(int value) {return Math.round(value*activity.getResources().getDisplayMetrics().density);}
  private LinearLayout column() {LinearLayout v=new LinearLayout(activity);v.setOrientation(LinearLayout.VERTICAL);return v;}
  private void requestSafeWindow() {
    androidx.core.view.WindowCompat.setDecorFitsSystemWindows(getWindow(),false);
    getWindow().setStatusBarColor(Color.TRANSPARENT);getWindow().setNavigationBarColor(Color.TRANSPARENT);
  }
  private void rotateImage(int degrees) {
    try {readFields();pages[index].rotation=(pages[index].rotation+degrees+360)%360;loadPage();}
    catch(Exception e){invalid();}
  }

  private android.graphics.drawable.GradientDrawable pill(int fill, int stroke, int radiusDp) {
    android.graphics.drawable.GradientDrawable d = new android.graphics.drawable.GradientDrawable();
    d.setColor(fill);
    if (stroke != 0) d.setStroke(dp(1), stroke);
    d.setCornerRadius(dp(radiusDp));
    return d;
  }

  private TextView label(String text) {
    TextView v = new TextView(activity);
    v.setText(I18n.t(text));
    v.setTextColor(inkColor);
    v.setPadding(8, 8, 8, 4);
    return v;
  }

  private Button button(String title, Runnable action) {
    return button(title, false, action);
  }

  private Button button(String title, boolean primary, Runnable action) {
    Button b = new Button(activity);
    b.setText(I18n.t(title));
    b.setAllCaps(false);
    b.setTextColor(primary ? accentInk : inkColor);
    b.setBackground(pill(primary ? accentColor : softColor, 0, 12));
    b.setPadding(dp(10), dp(6), dp(10), dp(6));
    b.setOnClickListener(v -> action.run());
    return b;
  }

  private void styleEditorTab(Button b, boolean active) {
    android.graphics.drawable.GradientDrawable d = new android.graphics.drawable.GradientDrawable();
    d.setColor(active ? panelColor : paperColor);
    d.setStroke(dp(1), borderColor);
    d.setCornerRadii(new float[] {dp(10), dp(10), dp(10), dp(10), 0, 0, 0, 0});
    b.setBackground(d);
    b.setTextColor(inkColor);
    b.setSelected(active);
    b.setTypeface(null, active ? Typeface.BOLD : Typeface.NORMAL);
  }

  private Spinner select(String[] items) {
    Spinner s = new Spinner(activity);
    s.setAdapter(
        new ArrayAdapter<>(activity, android.R.layout.simple_spinner_dropdown_item, items));
    return s;
  }

  @Override
  // Restaura preferencias, registra resultados del sistema y construye la interfaz.
  protected void onCreate(Bundle state) {
    super.onCreate(state);
    getWindow().setTitle(I18n.t("Preparar salida"));
    requestSafeWindow();
    LinearLayout body = column();
    body.setBackgroundColor(paperColor);
    body.setPadding(dp(12), dp(8), dp(12), dp(8));
    setContentView(body);
    androidx.core.view.ViewCompat.setOnApplyWindowInsetsListener(body,(view,insets)->{
      androidx.core.graphics.Insets bars=insets.getInsets(androidx.core.view.WindowInsetsCompat.Type.systemBars() | androidx.core.view.WindowInsetsCompat.Type.ime());
      view.setPadding(dp(12)+bars.left,dp(8)+bars.top,dp(12)+bars.right,dp(8)+bars.bottom);return insets;
    });
    LinearLayout nav = new LinearLayout(activity);
    LinearLayout.LayoutParams navBtnLp = new LinearLayout.LayoutParams(0, dp(44), 1);
    navBtnLp.setMargins(dp(3), 0, dp(3), dp(6));
    nav.addView(button("‹", () -> change(-1)), navBtnLp);
    number = label(""); number.setGravity(Gravity.CENTER);
    nav.addView(number, new LinearLayout.LayoutParams(0, dp(44), 1));
    nav.addView(button("›", () -> change(1)), navBtnLp);
    moveLeftBtn = button("←", () -> movePage(-1));
    moveRightBtn = button("→", () -> movePage(1));
    removePageBtn = button("Quitar", this::confirmRemoveCurrentPage);
    removePageBtn.setSingleLine(true);
    removePageBtn.setTextSize(11);
    removePageBtn.setPadding(dp(4), dp(4), dp(4), dp(4));
    nav.addView(moveLeftBtn, navBtnLp);
    nav.addView(moveRightBtn, navBtnLp);
    nav.addView(removePageBtn, navBtnLp);
    body.addView(nav);
    LinearLayout workspace = new LinearLayout(activity);
    boolean wide = activity.getResources().getConfiguration().screenWidthDp >= 600;
    workspace.setOrientation(wide ? LinearLayout.HORIZONTAL : LinearLayout.VERTICAL);
    body.addView(workspace, new LinearLayout.LayoutParams(-1, 0, 1));
    preview = new Preview();
    workspace.addView(preview, wide ? new LinearLayout.LayoutParams(0,-1,1) : new LinearLayout.LayoutParams(-1,0,1));
    LinearLayout controls = column();
    controls.setPadding(dp(6), dp(6), dp(6), dp(6));
    workspace.addView(controls, wide ? new LinearLayout.LayoutParams(dp(340),-1) : new LinearLayout.LayoutParams(-1,-2));
    LinearLayout tabs = new LinearLayout(activity);
    tabs.setOutlineProvider(null);
    tabs.setTranslationZ(dp(1));
    controls.addView(tabs);
    ViewFlipper categories = new ViewFlipper(activity);
    android.graphics.drawable.GradientDrawable catBg = new android.graphics.drawable.GradientDrawable();
    catBg.setColor(panelColor);
    catBg.setStroke(dp(1), borderColor);
    catBg.setCornerRadii(new float[] {0, 0, 0, 0, dp(10), dp(10), dp(10), dp(10)});
    categories.setBackground(catBg);
    categories.setPadding(dp(10), dp(8), dp(10), dp(8));
    LinearLayout.LayoutParams catLp = new LinearLayout.LayoutParams(-1, -2);
    catLp.topMargin = -dp(1);
    controls.addView(categories, catLp);
    LinearLayout sheet = column(), image = column(), position = column(), export = column();
    for (LinearLayout pane : new LinearLayout[]{sheet,image,position,export}) categories.addView(pane);
    String[] titles = {"Hoja","Imagen","Posición","Salida"};
    Button[] tabButtons = new Button[4];
    for(int i=0;i<4;i++) {
      final int selected=i;
      tabButtons[i]=button(titles[i], () -> {
        try { readFields(); } catch(Exception e) { invalid(); return; }
        categories.setDisplayedChild(selected);
        for(int j=0;j<4;j++) styleEditorTab(tabButtons[j], j == selected);
      });
      tabButtons[i].setTextSize(12); tabButtons[i].setPadding(0,0,0,0);
      styleEditorTab(tabButtons[i], i == 0);
      tabs.addView(tabButtons[i],new LinearLayout.LayoutParams(0,dp(44),1));
    }
    sheet.addView(label("Formato de papel"));
    String[] formats = new String[PageFormats.NAMES.length + 1];
    System.arraycopy(PageFormats.NAMES, 0, formats, 0, PageFormats.NAMES.length);
    formats[formats.length - 1] = I18n.t("Personalizado");
    format = select(formats); sheet.addView(format);
    LinearLayout dimensions = new LinearLayout(activity);
    width = field(dimensions, "Ancho (mm)"); height = field(dimensions, "Alto (mm)");
    sheet.addView(dimensions);sheet.addView(button("Girar hoja 90°", this::rotateSheet));
    LinearLayout rotation = new LinearLayout(activity);
    LinearLayout.LayoutParams rotLeft = new LinearLayout.LayoutParams(0, dp(40), 1);
    rotLeft.setMargins(0, dp(4), dp(5), dp(6));
    LinearLayout.LayoutParams rotRight = new LinearLayout.LayoutParams(0, dp(40), 1);
    rotRight.setMargins(dp(5), dp(4), 0, dp(6));
    rotation.addView(button("↶ 90°", () -> rotateImage(-90)), rotLeft);
    rotation.addView(button("↷ 90°", () -> rotateImage(90)), rotRight);
    image.addView(label("Girar imagen"));
    image.addView(rotation);
    LinearLayout.LayoutParams sheetRotLp = new LinearLayout.LayoutParams(-1, dp(40));
    sheetRotLp.setMargins(0, dp(2), 0, dp(8));
    image.addView(button("Girar hoja 90°", this::rotateSheet), sheetRotLp);
    zoom = slider(image,"Escala",390);
    x = slider(position,"Horizontal",200);y = slider(position,"Vertical",200);
    position.addView(button("Centrar", () -> { pages[index].x=pages[index].y=0;loadControls(); }));
    export.addView(label("Salida"));output=select(new String[]{"PDF","JPG","PNG"});export.addView(output);
    LinearLayout pixels = new LinearLayout(activity);
    pw=field(pixels,"Ancho (px)");ph=field(pixels,"Alto (px)");export.addView(pixels);
    export.addView(button("Aplicar a todas", () -> {
      try {readFields();for(int i=0;i<pages.length;i++) pages[i]=pages[index].copy();}
      catch(Exception e){invalid();}
    }));
    LinearLayout footer = new LinearLayout(activity);
    LinearLayout.LayoutParams footLp = new LinearLayout.LayoutParams(0, dp(46), 1);
    footLp.setMargins(dp(4), dp(8), dp(4), 0);
    footer.addView(button("Cancelar", false, this::dismiss), footLp);
    footer.addView(button("Guardar", true, () -> {
      try {
        readFields();
        for (LayoutSpec spec : pages) spec.validate();
        persistPageOrder();
        saved.accept(pages);
        dismiss();
      } catch (Exception e) { invalid(); }
    }), footLp);
    body.addView(footer);
    format.setOnItemSelectedListener(
        new AdapterView.OnItemSelectedListener() {
          public void onNothingSelected(AdapterView<?> p) {}

          public void onItemSelected(AdapterView<?> p, View v, int position, long id) {
            if (loading) return;
            LayoutSpec s = pages[index];
            String selected = position < PageFormats.NAMES.length ? PageFormats.NAMES[position] : "Custom";
            // Cargar otra página no debe reiniciar su orientación guardada.
            if (selected.equals(s.format)) return;
            s.format = selected;
            if (position == 0 && bitmap != null) {
              s.width = bitmap.getWidth() * 72f / 150;
              s.height = bitmap.getHeight() * 72f / 150;
            } else if (position < PageFormats.NAMES.length) {
              int[] size = PageFormats.points(s.format, false);
              s.width = size[0];
              s.height = size[1];
            }
            float resolution = Math.min(150f / 72, 4096 / Math.max(s.width, s.height));
            s.pixelsWide = Math.max(64, Math.round(s.width * resolution));
            s.pixelsHigh = Math.max(64, Math.round(s.height * resolution));
            loadControls();
          }
        });
    output.setOnItemSelectedListener(
        new AdapterView.OnItemSelectedListener() {
          public void onNothingSelected(AdapterView<?> p) {}

          public void onItemSelected(AdapterView<?> p, View v, int position, long id) {
            if (!loading) {
              String value = new String[] {"PDF", "JPG", "PNG"}[position];
              for (LayoutSpec s : pages) {
                s.output = value;
                if (!value.equals("PDF")) {
                  s.width = s.pixelsWide * 72f / 150;
                  s.height = s.pixelsHigh * 72f / 150;
                }
              }
              loadControls();
            }
          }
        });
    for (EditText field : new EditText[] {width, height, pw, ph})
      field.setOnFocusChangeListener(
          (v, focus) -> {
            if (!focus && !loading)
              try {
                readFields();
              } catch (Exception ignored) {
              }
          });
    loadPage();
  }

  private EditText field(LinearLayout parent, String title) {
    LinearLayout column = new LinearLayout(activity);
    column.setOrientation(LinearLayout.VERTICAL);
    column.addView(label(title));
    EditText e = new EditText(activity);
    e.setSingleLine(true);
    e.setInputType(8194);
    column.addView(e);
    parent.addView(column, new LinearLayout.LayoutParams(0, -2, 1));
    return e;
  }

  private SeekBar slider(LinearLayout parent, String title, int max) {
    parent.addView(label(title));
    SeekBar bar = new SeekBar(activity);
    bar.setMax(max);
    bar.setOnSeekBarChangeListener(
        new SeekBar.OnSeekBarChangeListener() {
          public void onStartTrackingTouch(SeekBar b) {}

          public void onStopTrackingTouch(SeekBar b) {}

          public void onProgressChanged(SeekBar b, int value, boolean user) {
            if (loading || !user) return;
            LayoutSpec s = pages[index];
            if (b == zoom) s.scale = (value + 10) / 100f;
            else if (b == x) s.x = (value - 100) / 100f;
            else s.y = (value - 100) / 100f;
            preview.invalidate();
          }
        });
    parent.addView(bar);
    return bar;
  }

  private void readFields() {
    LayoutSpec s = pages[index];
    s.width = Float.parseFloat(width.getText().toString()) * 72 / 25.4f;
    s.height = Float.parseFloat(height.getText().toString()) * 72 / 25.4f;
    s.pixelsWide = Integer.parseInt(pw.getText().toString());
    s.pixelsHigh = Integer.parseInt(ph.getText().toString());
    if (!s.output.equals("PDF")) {
      s.width = s.pixelsWide * 72f / 150;
      s.height = s.pixelsHigh * 72f / 150;
    }
    s.validate();
    preview.invalidate();
  }

  private void invalid() {
    new I18n.Builder(activity)
        .setMessage("Ancho/alto: 4–1411 mm; imagen: 64–6000 px, máximo 24 megapíxeles.")
        .setPositiveButton("Entendido", null)
        .show();
  }

  // Alterna vertical/horizontal sin girar ni modificar la fotografía original.
  private void rotateSheet() {
    try {
      readFields();
      LayoutSpec s = pages[index];
      float previousWidth = s.width;
      s.width = s.height;
      s.height = previousWidth;
      int previousPixels = s.pixelsWide;
      s.pixelsWide = s.pixelsHigh;
      s.pixelsHigh = previousPixels;
      loadControls();
    } catch (Exception e) {
      invalid();
    }
  }

  // Cambia de página conservando los ajustes de la anterior.
  private void change(int delta) {
    int next = index + delta;
    if (next < 0 || next >= pages.length) return;
    try {
      readFields();
      index = next;
      loadPage();
    } catch (Exception e) {
      invalid();
    }
  }

  private void loadPage() {
    try {
      if (bitmap != null) bitmap.recycle();
      bitmap = pages[index].rotateBitmap(PdfTools.decode(files[index]));
      loadControls();
    } catch (Exception e) {
      dismiss();
    }
  }

  // Permite reordenar páginas o quitar una captura accidental sin perder el resto.
  private void movePage(int delta) {
    int target = index + delta;
    if (target < 0 || target >= pages.length) return;
    try {
      readFields();
      File tmpFile = files[index];
      files[index] = files[target];
      files[target] = tmpFile;
      LayoutSpec tmpSpec = pages[index];
      pages[index] = pages[target];
      pages[target] = tmpSpec;
      index = target;
      loadPage();
    } catch (Exception e) {
      invalid();
    }
  }

  private void confirmRemoveCurrentPage() {
    if (pages.length <= 1) return;
    if (skipDeleteWarning) {
      removeCurrentPage();
      return;
    }
    LinearLayout box = column();
    box.setPadding(dp(20), dp(10), dp(20), dp(4));
    box.addView(label("¿Seguro que quieres eliminar esta página? Tendrás que volver a escanearla si quieres recuperarla."));
    CheckBox check = new CheckBox(activity);
    check.setText(I18n.t("No volver a mostrar en este escaneo"));
    check.setTextColor(inkColor);
    box.addView(check);
    new I18n.Builder(activity)
        .setTitle("Eliminar")
        .setView(box)
        .setNegativeButton("Cancelar", null)
        .setPositiveButton("Eliminar", (d, w) -> {
          if (check.isChecked()) skipDeleteWarning = true;
          removeCurrentPage();
        })
        .show();
  }

  private void removeCurrentPage() {
    if (pages.length <= 1) return;
    try { readFields(); } catch (Exception ignored) {}
    File removed = files[index];
    File[] nextFiles = new File[files.length - 1];
    LayoutSpec[] nextPages = new LayoutSpec[pages.length - 1];
    for (int i = 0, j = 0; i < files.length; i++) {
      if (i == index) continue;
      nextFiles[j] = files[i];
      nextPages[j] = pages[i];
      j++;
    }
    files = nextFiles;
    pages = nextPages;
    if (removed != null && removed.exists()) removed.delete();
    if (index >= pages.length) index = pages.length - 1;
    loadPage();
  }

  private void persistPageOrder() {
    File imagesDir = new File(dir, "imagenes");
    if (!imagesDir.isDirectory()) return;
    File[] temps = new File[files.length];
    for (int i = 0; i < files.length; i++) {
      File tmp = new File(imagesDir, String.format(java.util.Locale.ROOT, "tmp-%03d.jpg", i + 1));
      if (files[i].renameTo(tmp)) temps[i] = tmp;
      else temps[i] = files[i];
    }
    for (int i = 0; i < temps.length; i++) {
      File dest = new File(imagesDir, String.format(java.util.Locale.ROOT, "pagina-%03d.jpg", i + 1));
      if (temps[i].renameTo(dest)) files[i] = dest;
    }
  }

  private void loadControls() {
    loading = true;
    LayoutSpec s = pages[index];
    number.setText((index + 1) + " / " + pages.length);
    if (moveLeftBtn != null) moveLeftBtn.setVisibility(pages.length > 1 ? View.VISIBLE : View.GONE);
    if (moveRightBtn != null) moveRightBtn.setVisibility(pages.length > 1 ? View.VISIBLE : View.GONE);
    if (removePageBtn != null) removePageBtn.setVisibility(pages.length > 1 ? View.VISIBLE : View.GONE);
    width.setText(String.format(java.util.Locale.ROOT, "%.2f", s.width * 25.4 / 72));
    height.setText(String.format(java.util.Locale.ROOT, "%.2f", s.height * 25.4 / 72));
    pw.setText("" + s.pixelsWide);
    ph.setText("" + s.pixelsHigh);
    zoom.setProgress(Math.round(s.scale * 100) - 10);
    x.setProgress(Math.round(s.x * 100) + 100);
    y.setProgress(Math.round(s.y * 100) + 100);
    int position = java.util.Arrays.asList(PageFormats.NAMES).indexOf(s.format);
    format.setSelection(position < 0 ? PageFormats.NAMES.length : position);
    output.setSelection(java.util.Arrays.asList("PDF", "JPG", "PNG").indexOf(s.output));
    loading = false;
    preview.invalidate();
  }

  @Override
  public void show() {
    super.show();
    getWindow().setLayout(-1, -1);
  }

  @Override
  public void dismiss() {
    if (bitmap != null) {
      bitmap.recycle();
      bitmap = null;
    }
    super.dismiss();
  }

  private final class Preview extends View {
    private float lastX, lastY, factor;

    Preview() {
      super(activity);
    }

    @Override
    protected void onDraw(Canvas canvas) {
      canvas.drawColor(Color.DKGRAY);
      if (bitmap == null) return;
      LayoutSpec s = pages[index];
      factor = Math.min((getWidth() - 20) / s.width, (getHeight() - 20) / s.height);
      canvas.save();
      canvas.translate((getWidth() - s.width * factor) / 2, (getHeight() - s.height * factor) / 2);
      canvas.scale(factor, factor);
      canvas.clipRect(0, 0, s.width, s.height);
      canvas.drawColor(Color.WHITE);
      float[] b = s.box(bitmap.getWidth(), bitmap.getHeight());
      canvas.drawBitmap(
          bitmap,
          null,
          new RectF(b[0], b[1], b[0] + b[2], b[1] + b[3]),
          new Paint(Paint.FILTER_BITMAP_FLAG));
      canvas.restore();
    }

    @Override
    public boolean onTouchEvent(MotionEvent e) {
      if (e.getAction() == MotionEvent.ACTION_DOWN) {
        lastX = e.getX();
        lastY = e.getY();
        getParent().requestDisallowInterceptTouchEvent(true);
        return true;
      }
      if (e.getAction() == MotionEvent.ACTION_MOVE && factor > 0) {
        LayoutSpec s = pages[index];
        s.x = Math.max(-1, Math.min(1, s.x + (e.getX() - lastX) / factor / s.width));
        s.y = Math.max(-1, Math.min(1, s.y + (e.getY() - lastY) / factor / s.height));
        lastX = e.getX();
        lastY = e.getY();
        invalidate();
        return true;
      }
      if (e.getAction() == MotionEvent.ACTION_UP) {
        performClick();
        loadControls();
      }
      return true;
    }

    @Override
    public boolean performClick() {
      super.performClick();
      return true;
    }
  }
}
