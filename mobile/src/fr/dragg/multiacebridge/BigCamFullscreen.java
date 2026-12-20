package fr.dragg.multiacebridge;

import android.app.Activity;
import android.content.pm.ActivityInfo;
import android.graphics.Bitmap;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.TextView;

/**
 * « Caméra en grand » en plein écran paysage, comme l'onglet U1 de Bridge :
 * en haut l'état, les températures, la lumière, « Têtes », « Commandes » et
 * la croix ✕ pour revenir (le retour Android aussi) ; dessous les cartes
 * T1-T4 (couleur, matière, marque, MMU/emplacement, bobine, grammes
 * restants, température) ; la caméra avec l'avancement par-dessus ; à
 * droite les commandes de la caméra en grand (capot, réglages en direct,
 * babystep, pause/arrêt). Toucher l'image masque ou réaffiche têtes,
 * commandes et avancement ; pincer pour zoomer, glisser pour se déplacer,
 * double-toucher pour zoomer ou revenir à l'image entière.
 *
 * Posée au-dessus de toute l'activité (android.R.id.content) : en-tête et
 * barre du bas sont couverts. L'orientation d'avant est rendue à la
 * fermeture ; barres système masquées et écran gardé allumé pendant.
 */
final class BigCamFullscreen {

    interface Listener {
        void onLightToggle();
        /** Rend le panneau de commandes prêté à l'ouverture. */
        void onClosed(View sidePanel);
    }

    private static final int TEAL = Color.rgb(34, 179, 165);
    private static final int AMBER = Color.rgb(240, 167, 60);
    private static final int TEXT = Color.rgb(233, 234, 236);
    private static final int MUTED = Color.rgb(190, 194, 200);
    private static final int SCRIM = Color.argb(150, 0, 0, 0);
    private static final int BAR_BG = Color.rgb(28, 29, 32);
    private static final int CARD = Color.rgb(38, 40, 44);
    private static final int ORANGE = Color.rgb(240, 140, 60);

    private final Activity activity;
    private final Listener listener;
    private FrameLayout root;
    private ZoomImageView image;
    private LinearLayout topBar;
    private LinearLayout bottomBar;
    private LinearLayout headsRow;
    private android.widget.ScrollView side;
    private View sidePanel;
    private boolean headsShown = true;
    private boolean sideShown = true;
    private TextView headsBtn;
    private TextView sideBtn;
    private final HeadViews[] heads = new HeadViews[4];

    private static final class HeadViews {
        LinearLayout card;
        GradientDrawable bg;
        TextView title;
        TextView temp;
        View dot;
        GradientDrawable dotBg;
        TextView name;
        TextView source;
        TextView spool;
        ProgressBar bar;
    }
    private TextView chip;
    private TextView temps;
    private TextView light;
    private TextView progressText;
    private ProgressBar progressBar;
    private TextView camError;
    private boolean open;
    private boolean overlayShown = true;
    private int previousOrientation;
    private int previousUiFlags;

    BigCamFullscreen(Activity activity, Listener listener) {
        this.activity = activity;
        this.listener = listener;
    }

    boolean isOpen() {
        return open;
    }

    void open(Bitmap current, View panel) {
        if (open) {
            return;
        }
        if (root == null) {
            build();
        }
        sidePanel = panel;
        side.removeAllViews();
        if (panel != null) {
            side.addView(panel, new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));
        }
        ViewGroup content = (ViewGroup) activity.findViewById(android.R.id.content);
        if (root.getParent() == null) {
            content.addView(root, new FrameLayout.LayoutParams(
                    ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        }
        root.setVisibility(View.VISIBLE);
        root.bringToFront();
        if (current != null) {
            image.setImageBitmap(current);
        }
        image.resetZoom();
        overlayShown = true;
        applyOverlay();
        previousOrientation = activity.getRequestedOrientation();
        activity.setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_SENSOR_LANDSCAPE);
        View decor = activity.getWindow().getDecorView();
        previousUiFlags = decor.getSystemUiVisibility();
        decor.setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
                | View.SYSTEM_UI_FLAG_FULLSCREEN
                | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                | View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
        activity.getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        open = true;
    }

    /** Ferme le plein écran ; false s'il n'était pas ouvert (retour Android). */
    boolean close() {
        if (!open) {
            return false;
        }
        open = false;
        root.setVisibility(View.GONE);
        side.removeAllViews();
        View panel = sidePanel;
        sidePanel = null;
        activity.getWindow().getDecorView().setSystemUiVisibility(previousUiFlags);
        activity.getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        activity.setRequestedOrientation(previousOrientation);
        listener.onClosed(panel);
        return true;
    }

    void setImage(Bitmap bitmap) {
        if (open && bitmap != null) {
            image.setImageBitmap(bitmap);
            camError.setVisibility(View.GONE);
        }
    }

    void setCameraError(String text) {
        if (open) {
            camError.setText(text);
            camError.setVisibility(text == null || text.isEmpty() ? View.GONE : View.VISIBLE);
        }
    }

    /** État, températures et lumière (multiACE print-control). */
    void setControl(String chipText, int chipColor, boolean chipFilled, String tempsText,
                    boolean hasLight, boolean lightOn, boolean lightEnabled) {
        if (!open) {
            return;
        }
        chip.setText(chipText);
        chip.setBackground(rounded(chipFilled ? chipColor : Color.argb(170, 38, 40, 44), 10));
        chip.setTextColor(chipFilled ? Color.rgb(6, 32, 29) : TEXT);
        temps.setText(tempsText == null ? "" : tempsText);
        light.setVisibility(hasLight ? View.VISIBLE : View.GONE);
        light.setText(lightOn ? I18n.t("💡 Lumière allumée") : I18n.t("Lumière éteinte"));
        light.setEnabled(lightEnabled);
        light.setAlpha(lightEnabled ? 1f : 0.55f);
        light.setBackground(rounded(lightOn ? Color.argb(90, 240, 167, 60) : CARD, 8));
    }

    /** Cartes T1-T4. */
    void setHeads(java.util.List<BigCamLogic.HeadCard> cards) {
        if (!open || cards == null) {
            return;
        }
        for (int i = 0; i < heads.length && i < cards.size(); i++) {
            BigCamLogic.HeadCard c = cards.get(i);
            HeadViews h = heads[i];
            h.title.setText(c.title);
            h.temp.setText(c.temp);
            int color = parseColor(c.color);
            h.dot.setVisibility(color != 0 ? View.VISIBLE : View.GONE);
            if (color != 0) {
                h.dotBg.setColor(color);
            }
            h.name.setText(c.name);
            h.name.setTextColor(c.empty ? MUTED : TEXT);
            h.source.setText(c.source);
            h.source.setVisibility(c.source.isEmpty() ? View.GONE : View.VISIBLE);
            h.spool.setText(c.spool);
            h.spool.setVisibility(c.spool.isEmpty() ? View.GONE : View.VISIBLE);
            boolean bar = !Double.isNaN(c.fraction);
            h.bar.setVisibility(bar ? View.VISIBLE : View.INVISIBLE);
            if (bar) {
                h.bar.setProgress((int) Math.round(c.fraction * 1000));
                h.bar.setProgressTintList(android.content.res.ColorStateList.valueOf(
                        color != 0 ? color : TEAL));
            }
            h.bg.setStroke(dp(c.active ? 2 : 1), c.active ? ORANGE : Color.rgb(60, 63, 69));
        }
    }

    private static int parseColor(String hex) {
        if (hex == null || !hex.matches("#[0-9A-Fa-f]{6}")) {
            return 0;
        }
        return 0xFF000000 | Integer.parseInt(hex.substring(1), 16);
    }

    /** Avancement (Moonraker) ; status null ou sans impression : barre masquée. */
    void setProgress(PrinterStatus s) {
        if (!open) {
            return;
        }
        String text = BigCamLogic.progressLine(s, System.currentTimeMillis());
        progressText.setText(text == null ? "" : text);
        if (text != null) {
            double p = s.progressAt(System.currentTimeMillis());
            progressBar.setProgress((int) Math.round(Math.max(0, Math.min(1, p)) * 1000));
        }
        applyOverlay();
    }

    private void build() {
        root = new FrameLayout(activity);
        root.setBackgroundColor(BAR_BG);
        root.setClickable(true);
        root.setElevation(dp(60));
        LinearLayout column = new LinearLayout(activity);
        column.setOrientation(LinearLayout.VERTICAL);
        root.addView(column, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));

        // Barre du haut : U1, état, températures, lumière, Têtes, Commandes, ✕.
        topBar = new LinearLayout(activity);
        topBar.setOrientation(LinearLayout.HORIZONTAL);
        topBar.setGravity(Gravity.CENTER_VERTICAL);
        topBar.setPadding(dp(12), dp(4), dp(4), dp(4));
        TextView u1 = new TextView(activity);
        u1.setText("U1");
        u1.setTextColor(Color.WHITE);
        u1.setTextSize(17);
        u1.setTypeface(Typeface.DEFAULT_BOLD);
        u1.setPadding(0, 0, dp(10), 0);
        topBar.addView(u1);
        chip = new TextView(activity);
        chip.setTextSize(12);
        chip.setSingleLine(true);
        chip.setPadding(dp(10), dp(3), dp(10), dp(3));
        topBar.addView(chip);
        temps = new TextView(activity);
        temps.setTextColor(TEXT);
        temps.setTextSize(13);
        temps.setSingleLine(true);
        temps.setEllipsize(android.text.TextUtils.TruncateAt.END);
        temps.setPadding(dp(10), 0, dp(6), 0);
        topBar.addView(temps, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        light = pill("");
        light.setVisibility(View.GONE);
        light.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { listener.onLightToggle(); }
        });
        topBar.addView(light, pillParams());
        headsBtn = pill(I18n.t("Têtes"));
        headsBtn.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                headsShown = !headsShown;
                applyOverlay();
            }
        });
        topBar.addView(headsBtn, pillParams());
        sideBtn = pill(I18n.t("Commandes"));
        sideBtn.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                sideShown = !sideShown;
                applyOverlay();
            }
        });
        topBar.addView(sideBtn, pillParams());
        TextView closeBtn = new TextView(activity);
        closeBtn.setText("✕");
        closeBtn.setTextColor(Color.WHITE);
        closeBtn.setTextSize(24);
        closeBtn.setGravity(Gravity.CENTER);
        closeBtn.setContentDescription(I18n.t("Fermer"));
        closeBtn.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { close(); }
        });
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(dp(48), dp(44));
        cp.leftMargin = dp(4);
        topBar.addView(closeBtn, cp);
        column.addView(topBar, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        // Cartes T1-T4.
        headsRow = new LinearLayout(activity);
        headsRow.setOrientation(LinearLayout.HORIZONTAL);
        headsRow.setPadding(dp(6), 0, dp(6), dp(6));
        for (int i = 0; i < 4; i++) {
            heads[i] = headCard();
            LinearLayout.LayoutParams hp = new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f);
            hp.leftMargin = dp(3);
            hp.rightMargin = dp(3);
            headsRow.addView(heads[i].card, hp);
        }
        column.addView(headsRow, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT));

        // Caméra (avancement par-dessus) + commandes à droite.
        LinearLayout body = new LinearLayout(activity);
        body.setOrientation(LinearLayout.HORIZONTAL);
        column.addView(body, new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, 0, 1f));
        FrameLayout cam = new FrameLayout(activity);
        cam.setBackgroundColor(Color.BLACK);
        body.addView(cam, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.MATCH_PARENT, 1f));

        image = new ZoomImageView(activity);
        image.setContentDescription(I18n.t("Caméra de la U1"));
        cam.addView(image, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.MATCH_PARENT));
        image.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                overlayShown = !overlayShown;
                applyOverlay();
            }
        });
        camError = new TextView(activity);
        camError.setTextColor(AMBER);
        camError.setTextSize(14);
        camError.setGravity(Gravity.CENTER);
        camError.setVisibility(View.GONE);
        cam.addView(camError, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.CENTER));

        bottomBar = new LinearLayout(activity);
        bottomBar.setOrientation(LinearLayout.VERTICAL);
        bottomBar.setBackgroundColor(SCRIM);
        bottomBar.setPadding(dp(14), dp(6), dp(14), dp(8));
        progressText = new TextView(activity);
        progressText.setTextColor(TEXT);
        progressText.setTextSize(13);
        progressText.setTypeface(Typeface.DEFAULT_BOLD);
        progressText.setSingleLine(true);
        progressText.setEllipsize(android.text.TextUtils.TruncateAt.END);
        bottomBar.addView(progressText);
        progressBar = new ProgressBar(activity, null, android.R.attr.progressBarStyleHorizontal);
        progressBar.setMax(1000);
        progressBar.setProgressTintList(android.content.res.ColorStateList.valueOf(TEAL));
        LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(8));
        pp.topMargin = dp(4);
        bottomBar.addView(progressBar, pp);
        bottomBar.setVisibility(View.GONE);
        cam.addView(bottomBar, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.BOTTOM));

        side = new android.widget.ScrollView(activity);
        side.setPadding(dp(4), 0, dp(4), 0);
        body.addView(side, new LinearLayout.LayoutParams(dp(300), ViewGroup.LayoutParams.MATCH_PARENT));
    }

    private HeadViews headCard() {
        HeadViews h = new HeadViews();
        h.card = new LinearLayout(activity);
        h.card.setOrientation(LinearLayout.VERTICAL);
        h.card.setPadding(dp(8), dp(5), dp(8), dp(5));
        h.bg = new GradientDrawable();
        h.bg.setColor(CARD);
        h.bg.setCornerRadius(dp(8));
        h.bg.setStroke(dp(1), Color.rgb(60, 63, 69));
        h.card.setBackground(h.bg);
        LinearLayout top = new LinearLayout(activity);
        top.setGravity(Gravity.CENTER_VERTICAL);
        h.title = cardText(12, Color.WHITE, true);
        top.addView(h.title, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        h.temp = cardText(11, TEXT, false);
        top.addView(h.temp);
        h.card.addView(top);
        LinearLayout nameRow = new LinearLayout(activity);
        nameRow.setGravity(Gravity.CENTER_VERTICAL);
        h.dot = new View(activity);
        h.dotBg = new GradientDrawable();
        h.dotBg.setShape(GradientDrawable.OVAL);
        h.dotBg.setStroke(dp(1), Color.rgb(154, 158, 166));
        h.dot.setBackground(h.dotBg);
        LinearLayout.LayoutParams dotParams = new LinearLayout.LayoutParams(dp(12), dp(12));
        dotParams.rightMargin = dp(5);
        nameRow.addView(h.dot, dotParams);
        h.name = cardText(12, TEXT, true);
        nameRow.addView(h.name, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        h.card.addView(nameRow);
        h.source = cardText(11, MUTED, false);
        h.card.addView(h.source);
        h.spool = cardText(11, MUTED, false);
        h.card.addView(h.spool);
        h.bar = new ProgressBar(activity, null, android.R.attr.progressBarStyleHorizontal);
        h.bar.setMax(1000);
        LinearLayout.LayoutParams bp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(4));
        bp.topMargin = dp(3);
        h.card.addView(h.bar, bp);
        h.bar.setVisibility(View.INVISIBLE);
        return h;
    }

    private TextView cardText(int sp, int color, boolean bold) {
        TextView t = new TextView(activity);
        t.setTextSize(sp);
        t.setTextColor(color);
        t.setSingleLine(true);
        t.setEllipsize(android.text.TextUtils.TruncateAt.END);
        if (bold) {
            t.setTypeface(Typeface.DEFAULT_BOLD);
        }
        return t;
    }

    private TextView pill(String text) {
        TextView t = new TextView(activity);
        t.setText(text);
        t.setTextColor(TEXT);
        t.setTextSize(12);
        t.setSingleLine(true);
        t.setGravity(Gravity.CENTER);
        t.setPadding(dp(10), dp(7), dp(10), dp(7));
        t.setBackground(rounded(CARD, 8));
        return t;
    }

    private LinearLayout.LayoutParams pillParams() {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        p.leftMargin = dp(6);
        return p;
    }

    private void applyOverlay() {
        headsRow.setVisibility(overlayShown && headsShown ? View.VISIBLE : View.GONE);
        side.setVisibility(overlayShown && sideShown ? View.VISIBLE : View.GONE);
        bottomBar.setVisibility(overlayShown && progressText.length() > 0 ? View.VISIBLE : View.GONE);
        headsBtn.setBackground(rounded(headsShown ? Color.argb(90, 34, 179, 165) : CARD, 8));
        sideBtn.setBackground(rounded(sideShown ? Color.argb(90, 34, 179, 165) : CARD, 8));
    }

    private GradientDrawable rounded(int color, int radiusDp) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(color);
        d.setCornerRadius(dp(radiusDp));
        return d;
    }

    private int dp(int v) {
        return Math.round(v * activity.getResources().getDisplayMetrics().density);
    }
}
