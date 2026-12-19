package fr.dragg.multiacebridge;

import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Build;
import android.os.Bundle;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;

/**
 * Appli Android 1.1 : fenêtre d'alerte au premier plan, comme celle de
 * Bridge 0.70 : elle passe devant tout (même écran verrouillé), avec la photo
 * de la U1 au moment de l'alerte, et reste jusqu'à « J'ai vu ». Le son
 * d'erreur peut se répéter toutes les 2 min tant qu'elle est ouverte.
 */
public final class AlertActivity extends Activity {

    static final String EXTRA_TITLE = "title";
    static final String EXTRA_TEXT = "text";
    static final String EXTRA_URL = "url";
    static final String EXTRA_KIND = "kind";      // "done" ou "err"
    static final String EXTRA_TEST = "test";

    private static final long REPEAT_MS = 2 * 60 * 1000L;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private boolean muted;
    private int others;
    private TextView othersView;
    private LinearLayout box;

    private final Runnable repeat = new Runnable() {
        @Override public void run() {
            if (!muted && !isFinishing()) {
                AlertSounds.play(AlertActivity.this, AlertSounds.soundErr(AlertActivity.this));
                handler.postDelayed(this, REPEAT_MS);
            }
        }
    };

    /** Intent qui ouvre l'alerte (aussi utilisé comme « full-screen intent » de la notification). */
    static Intent intent(Context c, String title, String text, String url, String kind, boolean test) {
        Intent i = new Intent(c, AlertActivity.class);
        i.putExtra(EXTRA_TITLE, title);
        i.putExtra(EXTRA_TEXT, text);
        i.putExtra(EXTRA_URL, url);
        i.putExtra(EXTRA_KIND, kind);
        i.putExtra(EXTRA_TEST, test);
        i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_SINGLE_TOP);
        return i;
    }

    @Override
    protected void onCreate(Bundle state) {
        super.onCreate(state);
        if (Build.VERSION.SDK_INT >= 27) {
            setShowWhenLocked(true);
            setTurnScreenOn(true);
        } else {
            getWindow().addFlags(WindowManager.LayoutParams.FLAG_SHOW_WHEN_LOCKED
                    | WindowManager.LayoutParams.FLAG_TURN_SCREEN_ON);
        }
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        ScrollView scroll = new ScrollView(this);
        scroll.setBackgroundColor(Color.rgb(11, 13, 16));
        box = new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(18), dp(24), dp(18), dp(24));
        scroll.addView(box);
        setContentView(scroll);
        show(getIntent());
    }

    @Override
    protected void onNewIntent(Intent intent) {
        super.onNewIntent(intent);
        // Plusieurs alertes : une seule fenêtre, la plus récente en haut.
        others++;
        show(intent);
    }

    private void show(Intent in) {
        box.removeAllViews();
        final String kind = in.getStringExtra(EXTRA_KIND);
        boolean err = !"done".equals(kind);
        String title = in.getStringExtra(EXTRA_TITLE);
        String text = in.getStringExtra(EXTRA_TEXT);
        final String url = in.getStringExtra(EXTRA_URL);

        TextView app = small(I18n.t("multiACE Bridge – Alerte"), Color.rgb(160, 166, 178));
        box.addView(app);
        TextView t = new TextView(this);
        t.setText((err ? "⚠ " : "✓ ") + (title == null ? "" : title));
        t.setTextColor(err ? Color.rgb(255, 120, 100) : Color.rgb(46, 204, 113));
        t.setTextSize(24);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setPadding(0, dp(6), 0, dp(6));
        box.addView(t);
        if (text != null && !text.isEmpty()) {
            TextView m = small((err ? I18n.t("Message de la U1 :\n") : "") + text, Color.rgb(242, 243, 245));
            m.setTextSize(16);
            box.addView(m);
        }
        if (in.getBooleanExtra(EXTRA_TEST, false)) {
            box.addView(small(I18n.t("Ceci est un essai : rien ne se passe sur la U1."), Color.rgb(230, 162, 60)));
        }
        othersView = small("", Color.rgb(230, 162, 60));
        box.addView(othersView);
        if (others > 0) {
            othersView.setText(others == 1 ? I18n.t("1 autre alerte") : others + I18n.t(" autres alertes"));
        }

        final ImageView photo = new ImageView(this);
        photo.setAdjustViewBounds(true);
        photo.setBackgroundColor(Color.BLACK);
        photo.setVisibility(View.GONE);
        LinearLayout.LayoutParams pp = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
        pp.topMargin = dp(12);
        box.addView(photo, pp);
        final TextView photoLabel = small("", Color.rgb(160, 166, 178));
        box.addView(photoLabel);
        if (url != null && !url.isEmpty()) {
            new Thread(new Runnable() {
                @Override public void run() {
                    final Bitmap b = snapshot(url);
                    handler.post(new Runnable() {
                        @Override public void run() {
                            if (b != null) {
                                photo.setImageBitmap(b);
                                photo.setVisibility(View.VISIBLE);
                                photoLabel.setText(I18n.t("Photo de la U1 au moment de l’alerte"));
                            }
                        }
                    });
                }
            }, "alert-photo").start();
        }

        Button seen = button(I18n.t("J’ai vu"), true);
        seen.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                AlertSounds.stop();
                finish();
            }
        });
        box.addView(seen, full(16));
        Button mute = button(I18n.t("Couper le son"), false);
        mute.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                muted = true;
                handler.removeCallbacks(repeat);
                AlertSounds.stop();
                v.setEnabled(false);
            }
        });
        box.addView(mute, full(8));
        Button open = button(I18n.t("Ouvrir l’appli"), false);
        open.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                AlertSounds.stop();
                Intent i = new Intent(AlertActivity.this, MainActivity.class);
                i.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
                startActivity(i);
                finish();
            }
        });
        box.addView(open, full(8));
        box.addView(small(I18n.t("Cette fenêtre reste devant les autres jusqu’à ce que tu touches « J’ai vu »."),
                Color.rgb(160, 166, 178)));

        handler.removeCallbacks(repeat);
        if (err && !muted && AlertSounds.repeatErr(this)) {
            handler.postDelayed(repeat, REPEAT_MS);
        }
    }

    @Override
    protected void onDestroy() {
        handler.removeCallbacks(repeat);
        super.onDestroy();
    }

    private static Bitmap snapshot(String serverUrl) {
        try {
            HttpURLConnection c = (HttpURLConnection) new URL(ServerConfig.snapshotUrl(serverUrl)).openConnection();
            c.setConnectTimeout(3000);
            c.setReadTimeout(6000);
            try {
                if (c.getResponseCode() != 200) {
                    return null;
                }
                InputStream in = c.getInputStream();
                Bitmap b = BitmapFactory.decodeStream(in);
                in.close();
                return b;
            } finally {
                c.disconnect();
            }
        } catch (Exception e) {
            return null;
        }
    }

    private TextView small(String text, int color) {
        TextView v = new TextView(this);
        v.setText(text);
        v.setTextColor(color);
        v.setTextSize(13);
        v.setPadding(0, dp(4), 0, 0);
        return v;
    }

    private Button button(String text, boolean primary) {
        Button b = new Button(this);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextSize(16);
        b.setTextColor(primary ? Color.rgb(6, 32, 29) : Color.rgb(242, 243, 245));
        GradientDrawable g = new GradientDrawable();
        g.setColor(primary ? Color.rgb(34, 179, 165) : Color.rgb(35, 41, 52));
        g.setCornerRadius(dp(12));
        b.setBackground(g);
        b.setGravity(Gravity.CENTER);
        return b;
    }

    private LinearLayout.LayoutParams full(int top) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(
                LinearLayout.LayoutParams.MATCH_PARENT, dp(54));
        p.topMargin = dp(top);
        return p;
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }
}
