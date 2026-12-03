package es.folioscan.app;

import android.app.Activity;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.Paint;
import android.graphics.Path;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.util.ArrayList;
import java.util.List;

/**
 * Superposición interactiva paso a paso que resalta los controles principales
 * con un recorte iluminado y una tarjeta flotante usando la paleta propia.
 */
public final class TutorialOverlay extends FrameLayout {

  public static final class Step {
    public final View target;
    public final String title;
    public final String body;

    public Step(View target, String title, String body) {
      this.target = target;
      this.title = title;
      this.body = body;
    }
  }

  private final List<Step> steps = new ArrayList<>();
  private final Runnable onFinish;
  private final Paint scrimPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final Paint borderPaint = new Paint(Paint.ANTI_ALIAS_FLAG);
  private final RectF highlight = new RectF();
  private final LinearLayout card;
  private final TextView stepLabel;
  private final TextView titleLabel;
  private final TextView bodyLabel;
  private final Button prevBtn;
  private final Button nextBtn;
  private int index;

  public TutorialOverlay(Activity activity, List<Step> rawSteps, boolean dark, Runnable onFinish) {
    super(activity);
    this.onFinish = onFinish;
    for (Step step : rawSteps) {
      if (step != null && step.target != null) steps.add(step);
    }
    setWillNotDraw(false);
    setClickable(true);
    setFocusable(true);

    int surface = Color.parseColor(dark ? "#1B2D44" : "#FFFFFF");
    int ink = Color.parseColor(dark ? "#F1F6FC" : "#17334F");
    int muted = Color.parseColor(dark ? "#BACCE0" : "#506782");
    int accent = Color.parseColor(dark ? "#8EC5FF" : "#2167B1");
    int accentInk = Color.parseColor(dark ? "#10243C" : "#FFFFFF");
    int soft = Color.parseColor(dark ? "#365678" : "#DFEBF8");
    int border = Color.parseColor(dark ? "#456584" : "#B8CBE0");

    scrimPaint.setColor(Color.argb(168, 10, 18, 30));
    borderPaint.setColor(accent);
    borderPaint.setStyle(Paint.Style.STROKE);
    borderPaint.setStrokeWidth(dp(2));

    card = new LinearLayout(activity);
    card.setOrientation(LinearLayout.VERTICAL);
    card.setPadding(dp(18), dp(14), dp(18), dp(14));
    GradientDrawable cardBg = new GradientDrawable();
    cardBg.setColor(surface);
    cardBg.setCornerRadius(dp(16));
    cardBg.setStroke(dp(1), border);
    card.setBackground(cardBg);

    stepLabel = new TextView(activity);
    stepLabel.setTextColor(muted);
    stepLabel.setTextSize(12);
    stepLabel.setTypeface(null, Typeface.BOLD);

    titleLabel = new TextView(activity);
    titleLabel.setTextColor(ink);
    titleLabel.setTextSize(16);
    titleLabel.setTypeface(null, Typeface.BOLD);
    titleLabel.setPadding(0, dp(4), 0, dp(4));

    bodyLabel = new TextView(activity);
    bodyLabel.setTextColor(ink);
    bodyLabel.setTextSize(14);
    bodyLabel.setPadding(0, 0, 0, dp(12));

    card.addView(stepLabel);
    card.addView(titleLabel);
    card.addView(bodyLabel);

    LinearLayout actions = new LinearLayout(activity);
    actions.setOrientation(LinearLayout.HORIZONTAL);
    actions.setGravity(Gravity.CENTER_VERTICAL);

    Button skipBtn = makeButton(activity, "Saltar", soft, ink, this::finish);
    prevBtn = makeButton(activity, "Anterior", soft, ink, () -> {
      if (index > 0) {
        index--;
        refresh();
      }
    });
    nextBtn = makeButton(activity, "Siguiente", accent, accentInk, () -> {
      if (index + 1 < steps.size()) {
        index++;
        refresh();
      } else {
        finish();
      }
    });

    actions.addView(skipBtn);
    View spacer = new View(activity);
    actions.addView(spacer, new LinearLayout.LayoutParams(0, 1, 1));
    LinearLayout.LayoutParams prevLp = new LinearLayout.LayoutParams(-2, dp(40));
    prevLp.setMarginEnd(dp(8));
    actions.addView(prevBtn, prevLp);
    actions.addView(nextBtn, new LinearLayout.LayoutParams(-2, dp(40)));
    card.addView(actions);

    FrameLayout.LayoutParams cardLp = new FrameLayout.LayoutParams(-1, -2);
    cardLp.leftMargin = dp(16);
    cardLp.rightMargin = dp(16);
    addView(card, cardLp);

    ViewGroup root = activity.findViewById(android.R.id.content);
    if (root != null) {
      root.addView(this, new ViewGroup.LayoutParams(-1, -1));
      post(this::refresh);
    } else {
      finish();
    }
  }

  private Button makeButton(Activity activity, String text, int bg, int fg, Runnable action) {
    Button b = new Button(activity);
    b.setText(I18n.t(text));
    b.setAllCaps(false);
    b.setTextColor(fg);
    b.setTextSize(13);
    b.setMinimumHeight(dp(40));
    b.setMinimumWidth(dp(64));
    b.setPadding(dp(12), dp(6), dp(12), dp(6));
    GradientDrawable shape = new GradientDrawable();
    shape.setColor(bg);
    shape.setCornerRadius(dp(10));
    b.setBackground(shape);
    b.setOnClickListener(v -> action.run());
    return b;
  }

  private int dp(int value) {
    return Math.round(value * getResources().getDisplayMetrics().density);
  }

  private void refresh() {
    if (steps.isEmpty()) {
      finish();
      return;
    }
    Step current = steps.get(index);
    stepLabel.setText((index + 1) + " / " + steps.size());
    titleLabel.setText(I18n.t(current.title));
    bodyLabel.setText(I18n.t(current.body));
    prevBtn.setVisibility(index > 0 ? View.VISIBLE : View.GONE);
    nextBtn.setText(I18n.t(index == steps.size() - 1 ? "Finalizar" : "Siguiente"));

    int[] rootLoc = new int[2];
    int[] targetLoc = new int[2];
    getLocationInWindow(rootLoc);
    current.target.getLocationInWindow(targetLoc);
    int pad = dp(4);
    highlight.set(
        targetLoc[0] - rootLoc[0] - pad,
        targetLoc[1] - rootLoc[1] - pad,
        targetLoc[0] - rootLoc[0] + current.target.getWidth() + pad,
        targetLoc[1] - rootLoc[1] + current.target.getHeight() + pad);

    card.post(() -> {
      FrameLayout.LayoutParams lp = (FrameLayout.LayoutParams) card.getLayoutParams();
      int ch = card.getHeight();
      int h = getHeight();
      int margin = dp(16);
      int below = Math.round(highlight.bottom) + dp(14);
      int above = Math.round(highlight.top) - ch - dp(14);
      if (below + ch <= h - margin) {
        lp.topMargin = below;
      } else if (above >= margin) {
        lp.topMargin = above;
      } else {
        lp.topMargin = Math.max(margin, Math.min(h - ch - margin, below));
      }
      card.setLayoutParams(lp);
      invalidate();
    });
    invalidate();
  }

  public void finish() {
    if (getParent() instanceof ViewGroup) {
      ((ViewGroup) getParent()).removeView(this);
    }
    if (onFinish != null) onFinish.run();
  }

  @Override
  protected void onDraw(Canvas canvas) {
    super.onDraw(canvas);
    Path path = new Path();
    path.setFillType(Path.FillType.EVEN_ODD);
    path.addRect(0, 0, getWidth(), getHeight(), Path.Direction.CW);
    if (!highlight.isEmpty()) {
      path.addRoundRect(highlight, dp(12), dp(12), Path.Direction.CW);
    }
    canvas.drawPath(path, scrimPaint);
    if (!highlight.isEmpty()) {
      canvas.drawRoundRect(highlight, dp(12), dp(12), borderPaint);
    }
  }
}
