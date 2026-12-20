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
 * « Caméra en grand » en plein écran paysage, comme la fenêtre caméra de
 * Bridge : l'image de la U1 sur tout l'écran, les informations par-dessus
 * (état, températures, avancement, couche, restant, heure de fin), la
 * lumière et une croix ✕ pour revenir (le retour Android aussi). Toucher
 * l'image masque ou réaffiche les informations.
 *
 * Posée au-dessus de toute l'activité (android.R.id.content) : en-tête et
 * barre du bas sont couverts. L'orientation d'avant est rendue à la
 * fermeture ; barres système masquées et écran gardé allumé pendant.
 */
final class BigCamFullscreen {

    interface Listener {
        void onLightToggle();
        void onClosed();
    }

    private static final int TEAL = Color.rgb(34, 179, 165);
    private static final int AMBER = Color.rgb(240, 167, 60);
    private static final int TEXT = Color.rgb(233, 234, 236);
    private static final int MUTED = Color.rgb(190, 194, 200);
    private static final int SCRIM = Color.argb(150, 0, 0, 0);

    private final Activity activity;
    private final Listener listener;
    private FrameLayout root;
    private ImageView image;
    private LinearLayout topBar;
    private LinearLayout bottomBar;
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

    void open(Bitmap current) {
        if (open) {
            return;
        }
        if (root == null) {
            build();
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
        activity.getWindow().getDecorView().setSystemUiVisibility(previousUiFlags);
        activity.getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        activity.setRequestedOrientation(previousOrientation);
        listener.onClosed();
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
    }

    /** Avancement (Moonraker) ; status null ou sans impression : barre masquée. */
    void setProgress(PrinterStatus s) {
        if (!open) {
            return;
        }
        String text = BigCamLogic.progressLine(s, System.currentTimeMillis());
        boolean show = text != null;
        progressBar.setVisibility(show ? View.VISIBLE : View.GONE);
        progressText.setVisibility(show ? View.VISIBLE : View.GONE);
        if (show) {
            double p = s.progressAt(System.currentTimeMillis());
            progressBar.setProgress((int) Math.round(Math.max(0, Math.min(1, p)) * 1000));
            progressText.setText(text);
        }
    }

    private void build() {
        root = new FrameLayout(activity);
        root.setBackgroundColor(Color.BLACK);
        root.setClickable(true);
        root.setElevation(dp(60));

        image = new ImageView(activity);
        image.setScaleType(ImageView.ScaleType.FIT_CENTER);
        image.setContentDescription(I18n.t("Caméra de la U1"));
        root.addView(image, new FrameLayout.LayoutParams(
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
        root.addView(camError, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.CENTER));

        // Barre du haut : état, températures, lumière, ✕.
        topBar = new LinearLayout(activity);
        topBar.setOrientation(LinearLayout.HORIZONTAL);
        topBar.setGravity(Gravity.CENTER_VERTICAL);
        topBar.setBackgroundColor(SCRIM);
        topBar.setPadding(dp(14), dp(6), dp(6), dp(6));
        chip = new TextView(activity);
        chip.setTextSize(13);
        chip.setTypeface(Typeface.DEFAULT_BOLD);
        chip.setPadding(dp(10), dp(4), dp(10), dp(4));
        topBar.addView(chip);
        temps = new TextView(activity);
        temps.setTextColor(TEXT);
        temps.setTextSize(14);
        temps.setSingleLine(true);
        temps.setPadding(dp(12), 0, dp(8), 0);
        topBar.addView(temps, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        light = new TextView(activity);
        light.setTextColor(TEXT);
        light.setTextSize(13);
        light.setPadding(dp(12), dp(8), dp(12), dp(8));
        light.setBackground(rounded(Color.argb(170, 38, 40, 44), 10));
        light.setVisibility(View.GONE);
        light.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { listener.onLightToggle(); }
        });
        topBar.addView(light);
        TextView closeBtn = new TextView(activity);
        closeBtn.setText("✕");
        closeBtn.setTextColor(Color.WHITE);
        closeBtn.setTextSize(24);
        closeBtn.setGravity(Gravity.CENTER);
        closeBtn.setContentDescription(I18n.t("Fermer"));
        closeBtn.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) { close(); }
        });
        LinearLayout.LayoutParams cp = new LinearLayout.LayoutParams(dp(52), dp(52));
        cp.leftMargin = dp(6);
        topBar.addView(closeBtn, cp);
        root.addView(topBar, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.TOP));

        // Barre du bas : avancement.
        bottomBar = new LinearLayout(activity);
        bottomBar.setOrientation(LinearLayout.VERTICAL);
        bottomBar.setBackgroundColor(SCRIM);
        bottomBar.setPadding(dp(16), dp(8), dp(16), dp(10));
        progressText = new TextView(activity);
        progressText.setTextColor(TEXT);
        progressText.setTextSize(14);
        progressText.setTypeface(Typeface.DEFAULT_BOLD);
        progressText.setSingleLine(true);
        bottomBar.addView(progressText);
        progressBar = new ProgressBar(activity, null, android.R.attr.progressBarStyleHorizontal);
        progressBar.setMax(1000);
        progressBar.setProgressTintList(android.content.res.ColorStateList.valueOf(TEAL));
        LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, dp(8));
        pp.topMargin = dp(6);
        bottomBar.addView(progressBar, pp);
        progressText.setVisibility(View.GONE);
        progressBar.setVisibility(View.GONE);
        root.addView(bottomBar, new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT, Gravity.BOTTOM));

        TextView hint = new TextView(activity);
        hint.setText(I18n.t("Touche l'image pour masquer ou afficher les infos"));
        hint.setTextColor(MUTED);
        hint.setTextSize(11);
        bottomBar.addView(hint);
    }

    private void applyOverlay() {
        int v = overlayShown ? View.VISIBLE : View.GONE;
        topBar.setVisibility(v);
        bottomBar.setVisibility(v);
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
