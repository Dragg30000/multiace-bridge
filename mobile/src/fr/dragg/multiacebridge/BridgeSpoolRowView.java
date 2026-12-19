package fr.dragg.multiacebridge;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.DashPathEffect;
import android.graphics.Paint;
import android.graphics.RectF;
import android.graphics.Typeface;
import android.text.TextUtils;
import android.view.MotionEvent;
import android.view.View;

import java.util.List;

/**
 * multiACE Bridge Mobile : les 4 bobines d'un MMU dessinées comme dans le
 * panneau de multiACE Bridge : anneau à la couleur de la bobine (la part
 * colorée suit le reste), moyeu sombre, numéro du slot en pastille,
 * pastille turquoise « T1 » quand la bobine alimente une tête, nom de la
 * couleur dessous ; slot vide en pointillés « vide ». Toucher une bobine
 * -> Listener.onSpoolTap (même panneau qu'avant : charger, décharger,
 * couleur, matériau, quantité).
 */
final class BridgeSpoolRowView extends View {

    interface Listener {
        void onSpoolTap(int slotIndex);
    }

    static final int TEAL = Color.rgb(34, 179, 165);
    private static final int TEAL_INK = Color.rgb(6, 32, 29);
    private static final int TRACK = Color.rgb(53, 56, 61);
    private static final int HUB = Color.rgb(34, 36, 40);
    private static final int RULE = Color.rgb(76, 80, 87);
    private static final int CHALK = Color.rgb(233, 234, 236);
    private static final int FOG = Color.rgb(154, 158, 166);
    private static final int UNKNOWN = Color.rgb(138, 141, 145);

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final Paint text = new Paint(Paint.ANTI_ALIAS_FLAG);
    private List<AceStateParser.Slot> slots;
    private int[] headFedBySlot = {-1, -1, -1, -1};
    private int displayBase = 1;
    private int pressed = -1;
    /** Appli Android 1.1 : pastille PA par slot (true calibrée, false pas calibrée, null rien). */
    private Boolean[] calibration = new Boolean[4];
    private static final int OK_GREEN = Color.rgb(34, 179, 165);
    private static final int NO_RED = Color.rgb(232, 105, 94);
    private Listener listener;

    BridgeSpoolRowView(Context context) {
        super(context);
        setClickable(true);
        setFocusable(true);
        setContentDescription(I18n.t("Bobines de la MMU, toucher une bobine"));
    }

    void setListener(Listener listener) {
        this.listener = listener;
    }

    void setData(List<AceStateParser.Slot> slots, int[] headFedBySlot,
                 int displayBase) {
        this.slots = slots;
        this.headFedBySlot = headFedBySlot;
        this.displayBase = displayBase;
        StringBuilder desc = new StringBuilder(I18n.t("Bobines de la MMU :"));
        for (int i = 0; i < 4; i++) {
            AceStateParser.Slot s = slotAt(i);
            desc.append(" slot ").append(i + displayBase).append(' ')
                    .append(s == null ? "inconnu" : s.isEmpty() ? "vide"
                            : label(s));
            desc.append(i < 3 ? "," : ".");
        }
        setContentDescription(desc.toString());
        invalidate();
    }

    void setCalibration(Boolean[] calibration) {
        this.calibration = calibration == null ? new Boolean[4] : calibration;
        invalidate();
    }

    private float dp(float v) {
        return v * getResources().getDisplayMetrics().density;
    }

    @Override
    protected void onMeasure(int widthSpec, int heightSpec) {
        int width = MeasureSpec.getSize(widthSpec);
        setMeasuredDimension(width, Math.round(dp(124)));
    }

    private AceStateParser.Slot slotAt(int index) {
        if (slots == null) {
            return null;
        }
        for (AceStateParser.Slot s : slots) {
            if (s.slotIndex == index) {
                return s;
            }
        }
        return null;
    }

    /** Nom affiché sous la bobine : couleur (calcul de Bridge), sinon matériau. */
    static String label(AceStateParser.Slot s) {
        String name = BridgeColors.name(s.color);
        if (!name.isEmpty()) {
            return name;
        }
        return s.material.isEmpty() ? "?" : s.material;
    }

    /** Ligne fine sous le nom : matériau et reste (« PLA · 726 g »). */
    static String detail(AceStateParser.Slot s) {
        StringBuilder sb = new StringBuilder();
        if (!s.material.isEmpty() && !BridgeColors.name(s.color).isEmpty()) {
            sb.append(s.material);
        }
        if (!Double.isNaN(s.remainingGrams)) {
            if (sb.length() > 0) {
                sb.append(" · ");
            }
            sb.append(Math.round(s.remainingGrams)).append(" g");
        } else if (!Double.isNaN(s.remainingPercent)) {
            if (sb.length() > 0) {
                sb.append(" · ");
            }
            sb.append(Math.round(s.remainingPercent)).append(" %");
        }
        return sb.toString();
    }

    @Override
    protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        float w = getWidth();
        float col = w / 4f;
        float r = Math.min(dp(24), col / 2f - dp(8));
        float ring = Math.max(dp(6), r * 0.36f);
        float cy = dp(10) + r;
        for (int i = 0; i < 4; i++) {
            float cx = col * (i + 0.5f);
            AceStateParser.Slot s = slotAt(i);
            boolean empty = s == null || s.isEmpty();
            paint.setPathEffect(null);
            if (i == pressed) {
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(dp(2.5f));
                paint.setColor(TEAL);
                canvas.drawCircle(cx, cy, r + dp(5), paint);
            }
            if (empty) {
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(dp(2));
                paint.setColor(RULE);
                paint.setPathEffect(new DashPathEffect(new float[]{dp(4), dp(4)}, 0));
                canvas.drawCircle(cx, cy, r - dp(1), paint);
                paint.setPathEffect(null);
            } else {
                int rgb = BridgeColors.parse(s.color);
                int color = rgb < 0 ? UNKNOWN : (0xFF000000 | rgb);
                float mid = r - ring / 2f;
                RectF oval = new RectF(cx - mid, cy - mid, cx + mid, cy + mid);
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(ring);
                paint.setColor(TRACK);
                canvas.drawCircle(cx, cy, mid, paint);
                paint.setColor(color);
                float sweep = 360f * BridgeColors.remainingFraction(s.remainingPercent);
                canvas.drawArc(oval, -90f, sweep, false, paint);
                paint.setStyle(Paint.Style.FILL);
                paint.setColor(HUB);
                canvas.drawCircle(cx, cy, r - ring, paint);
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(dp(1.5f));
                paint.setColor(RULE);
                canvas.drawCircle(cx, cy, r - ring, paint);
                paint.setStyle(Paint.Style.FILL);
                paint.setColor(Color.rgb(76, 80, 87));
                canvas.drawCircle(cx, cy, Math.max(dp(3), (r - ring) * 0.38f), paint);
            }
            // numéro du slot (en haut à droite)
            float bx = cx + r * 0.78f;
            float by = cy - r * 0.78f;
            float br = dp(8);
            paint.setStyle(Paint.Style.FILL);
            paint.setColor(HUB);
            canvas.drawCircle(bx, by, br, paint);
            paint.setStyle(Paint.Style.STROKE);
            paint.setStrokeWidth(dp(1));
            paint.setColor(RULE);
            canvas.drawCircle(bx, by, br, paint);
            text.setTypeface(Typeface.DEFAULT_BOLD);
            text.setTextAlign(Paint.Align.CENTER);
            text.setTextSize(dp(9.5f));
            text.setColor(CHALK);
            canvas.drawText(String.valueOf(i + displayBase), bx, by + dp(3.4f), text);
            // tête alimentée (en haut à gauche) : pastille turquoise « T1 »
            int head = headFedBySlot != null && i < headFedBySlot.length ? headFedBySlot[i] : -1;
            if (!empty && head >= 0) {
                String t = "T" + (head + 1);
                text.setTextSize(dp(10));
                float tw = text.measureText(t) + dp(10);
                float th = dp(16);
                float px = cx - r * 0.78f;
                float py = cy - r * 0.78f;
                RectF pill = new RectF(px - tw / 2f, py - th / 2f, px + tw / 2f, py + th / 2f);
                paint.setStyle(Paint.Style.FILL);
                paint.setColor(TEAL);
                canvas.drawRoundRect(pill, th / 2f, th / 2f, paint);
                text.setColor(TEAL_INK);
                canvas.drawText(t, px, py + dp(3.6f), text);
            }
            // nom et détail
            float maxW = col - dp(6);
            text.setTextAlign(Paint.Align.CENTER);
            text.setTypeface(Typeface.DEFAULT_BOLD);
            text.setTextSize(dp(12.5f));
            text.setColor(empty ? FOG : CHALK);
            String name = s == null ? "—" : empty ? "vide" : label(s);
            float ny = cy + r + dp(17);
            canvas.drawText(ellipsize(name, maxW), cx, ny, text);
            if (!empty) {
                String d = detail(s);
                if (!d.isEmpty()) {
                    text.setTypeface(Typeface.DEFAULT);
                    text.setTextSize(dp(10.5f));
                    text.setColor(FOG);
                    canvas.drawText(ellipsize(d, maxW), cx, ny + dp(14), text);
                }
                Boolean cal = calibration != null && i < calibration.length ? calibration[i] : null;
                if (cal != null) {
                    String t = cal ? "✓ PA" : "✗ PA";
                    text.setTypeface(Typeface.DEFAULT_BOLD);
                    text.setTextSize(dp(10f));
                    float tw = text.measureText(t) + dp(10);
                    float top = ny + dp(21);
                    paint.setStyle(Paint.Style.FILL);
                    paint.setColor(((cal ? OK_GREEN : NO_RED) & 0x00FFFFFF) | 0x33000000);
                    canvas.drawRoundRect(new android.graphics.RectF(cx - tw / 2f, top, cx + tw / 2f, top + dp(15)),
                            dp(7.5f), dp(7.5f), paint);
                    text.setColor(cal ? OK_GREEN : NO_RED);
                    canvas.drawText(t, cx, top + dp(11), text);
                }
            }
        }
    }

    private String ellipsize(String s, float maxW) {
        if (text.measureText(s) <= maxW) {
            return s;
        }
        android.text.TextPaint tp = new android.text.TextPaint(text);
        return TextUtils.ellipsize(s, tp, maxW, TextUtils.TruncateAt.END).toString();
    }

    @Override
    public boolean onTouchEvent(MotionEvent event) {
        int index = Math.max(0, Math.min(3, (int) (event.getX() / (getWidth() / 4f))));
        switch (event.getActionMasked()) {
            case MotionEvent.ACTION_DOWN:
                pressed = index;
                invalidate();
                return true;
            case MotionEvent.ACTION_MOVE:
                if (index != pressed) {
                    pressed = -1;
                    invalidate();
                }
                return true;
            case MotionEvent.ACTION_UP:
                boolean hit = pressed == index;
                pressed = -1;
                invalidate();
                if (hit) {
                    performClick();
                    if (listener != null) {
                        listener.onSpoolTap(index);
                    }
                }
                return true;
            case MotionEvent.ACTION_CANCEL:
                pressed = -1;
                invalidate();
                return true;
            default:
                return true;
        }
    }

    @Override
    public boolean performClick() {
        return super.performClick();
    }
}
