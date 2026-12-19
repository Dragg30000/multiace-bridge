package fr.dragg.multiacebridge;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Color;
import android.graphics.DashPathEffect;
import android.graphics.Paint;
import android.graphics.Typeface;
import android.text.TextPaint;
import android.text.TextUtils;
import android.view.MotionEvent;
import android.view.View;

/**
 * multiACE Bridge Mobile : carte « Filament » de l'Accueil, comme dans
 * l'appli officielle (4 pastilles numérotées 1-4 avec le matériau),
 * dessinée dans le style de multiACE Bridge : anneau à la couleur de la
 * bobine chargée, numéro de la tête dans le moyeu, tête active entourée
 * de turquoise, nom de la couleur dessous. Toucher une tête -> Listener.
 */
final class HeadSpoolsView extends View {

    interface Listener {
        void onHeadTap(int head);
    }

    private static final int TEAL = Color.rgb(34, 179, 165);
    private static final int TRACK = Color.rgb(53, 56, 61);
    private static final int HUB = Color.rgb(34, 36, 40);
    private static final int RULE = Color.rgb(76, 80, 87);
    private static final int CHALK = Color.rgb(233, 234, 236);
    private static final int FOG = Color.rgb(154, 158, 166);
    private static final int UNKNOWN = Color.rgb(138, 141, 145);

    private final Paint paint = new Paint(Paint.ANTI_ALIAS_FLAG);
    private final TextPaint text = new TextPaint(Paint.ANTI_ALIAS_FLAG);
    private final String[] colors = {"", "", "", ""};
    private final String[] materials = {"", "", "", ""};
    private final boolean[] empty = new boolean[4];
    private int active = -1;
    private int pressed = -1;
    private String signature = "";
    private Listener listener;

    HeadSpoolsView(Context context) {
        super(context);
        setClickable(true);
        setFocusable(true);
        setContentDescription(I18n.t("Filament des têtes T1 à T4, toucher une tête"));
    }

    void setListener(Listener listener) {
        this.listener = listener;
    }

    /** Une tête : couleur « #RRGGBB » ou "", matériau, vide ou non. */
    void setHead(int head, String color, String material, boolean isEmpty) {
        colors[head] = color == null ? "" : color;
        materials[head] = material == null ? "" : material;
        empty[head] = isEmpty;
    }

    void setActive(int head) {
        active = head;
    }

    /** Redessine seulement si quelque chose de visible a changé (pas de clignotement). */
    void commit() {
        StringBuilder sb = new StringBuilder().append(active);
        StringBuilder desc = new StringBuilder(I18n.t("Filament :"));
        for (int i = 0; i < 4; i++) {
            sb.append('|').append(colors[i]).append(',').append(materials[i]).append(',').append(empty[i]);
            desc.append(" T").append(i + 1).append(' ').append(empty[i] ? "vide" : label(i));
        }
        if (!sb.toString().equals(signature)) {
            signature = sb.toString();
            setContentDescription(desc.toString());
            invalidate();
        }
    }

    private String label(int i) {
        String name = BridgeColors.name(colors[i]);
        return name.isEmpty() ? (materials[i].isEmpty() ? "?" : materials[i]) : name;
    }

    private float dp(float v) {
        return v * getResources().getDisplayMetrics().density;
    }

    @Override
    protected void onMeasure(int widthSpec, int heightSpec) {
        setMeasuredDimension(MeasureSpec.getSize(widthSpec), Math.round(dp(108)));
    }

    @Override
    protected void onDraw(Canvas canvas) {
        super.onDraw(canvas);
        float col = getWidth() / 4f;
        float r = Math.min(dp(25), col / 2f - dp(10));
        float ring = Math.max(dp(6), r * 0.34f);
        float cy = dp(8) + r;
        for (int i = 0; i < 4; i++) {
            float cx = col * (i + 0.5f);
            paint.setPathEffect(null);
            if (i == active || i == pressed) {
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(dp(2.5f));
                paint.setColor(TEAL);
                canvas.drawCircle(cx, cy, r + dp(5), paint);
            }
            if (empty[i]) {
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(dp(2));
                paint.setColor(RULE);
                paint.setPathEffect(new DashPathEffect(new float[]{dp(4), dp(4)}, 0));
                canvas.drawCircle(cx, cy, r - dp(1), paint);
                paint.setPathEffect(null);
            } else {
                int rgb = BridgeColors.parse(colors[i]);
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(ring);
                paint.setColor(rgb < 0 ? UNKNOWN : (0xFF000000 | rgb));
                canvas.drawCircle(cx, cy, r - ring / 2f, paint);
                paint.setStyle(Paint.Style.FILL);
                paint.setColor(HUB);
                canvas.drawCircle(cx, cy, r - ring, paint);
                paint.setStyle(Paint.Style.STROKE);
                paint.setStrokeWidth(dp(1.5f));
                paint.setColor(TRACK);
                canvas.drawCircle(cx, cy, r - ring, paint);
            }
            text.setTextAlign(Paint.Align.CENTER);
            text.setTypeface(Typeface.DEFAULT_BOLD);
            text.setTextSize(dp(14));
            text.setColor(i == active ? TEAL : CHALK);
            canvas.drawText(String.valueOf(i + 1), cx, cy + dp(5), text);
            float maxW = col - dp(6);
            float ny = cy + r + dp(18);
            text.setTextSize(dp(13));
            text.setColor(empty[i] ? FOG : CHALK);
            String top = empty[i] ? "vide" : (materials[i].isEmpty() ? label(i) : materials[i]);
            canvas.drawText(TextUtils.ellipsize(top, text, maxW, TextUtils.TruncateAt.END).toString(), cx, ny, text);
            if (!empty[i] && !materials[i].isEmpty()) {
                String name = BridgeColors.name(colors[i]);
                if (!name.isEmpty()) {
                    text.setTypeface(Typeface.DEFAULT);
                    text.setTextSize(dp(11));
                    text.setColor(FOG);
                    canvas.drawText(TextUtils.ellipsize(name, text, maxW, TextUtils.TruncateAt.END).toString(),
                            cx, ny + dp(15), text);
                }
            }
        }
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
                if (index != pressed && pressed != -1) {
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
                        listener.onHeadTap(index);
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
