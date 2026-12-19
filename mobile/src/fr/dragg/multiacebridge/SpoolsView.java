package fr.dragg.multiacebridge;

import android.app.AlertDialog;
import android.content.Context;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.widget.EditText;
import android.widget.HorizontalScrollView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.List;
import java.util.Map;

/**
 * Appli Android 1.1 : écran « Mes bobines » (menu Plus et onglet MultiACE),
 * comme la fenêtre « Mes bobines » de Bridge : tout le stock de multiACE,
 * rangé par couleur, par emplacement ou par poids restant ; toucher une
 * bobine pour changer son nom ou son poids ; « + Ajouter » pour une
 * nouvelle bobine en stock. Les modifications passent par l'API de
 * multiACE (POST /multiace/api/macro), comme Bridge.
 */
final class SpoolsView extends ScrollView {

    private static final int COLOR_BG = Color.rgb(28, 29, 32);
    private static final int COLOR_CARD = Color.rgb(38, 40, 44);
    private static final int COLOR_TEXT = Color.rgb(233, 234, 236);
    private static final int COLOR_MUTED = Color.rgb(154, 158, 166);
    private static final int TEAL = Color.rgb(34, 179, 165);
    private static final int RED = Color.rgb(232, 105, 94);
    private static final int TRACK = Color.rgb(53, 56, 61);

    private final LinearLayout content;
    private final LinearLayout sortRow;
    private final LinearLayout filterRow;
    private final LinearLayout list;
    private final TextView status;
    private final Handler handler = new Handler(Looper.getMainLooper());
    private String serverUrl;
    private AceStateParser.State state;
    private String sort = SpoolsLogic.SORT_COLOR;
    private String filter = SpoolsLogic.FILTER_ALL;
    private boolean running;
    private boolean busy;
    private int generation;

    private final Runnable tick = new Runnable() {
        @Override public void run() {
            if (running) {
                fetch();
                handler.postDelayed(this, 10000);
            }
        }
    };

    private String query = "";

    SpoolsView(Context context) {
        super(context);
        setFillViewport(true);
        setBackgroundColor(COLOR_BG);
        content = new LinearLayout(context);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(14), dp(12), dp(14), dp(24));
        addView(content, new LayoutParams(LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT));

        LinearLayout head = new LinearLayout(context);
        head.setOrientation(LinearLayout.HORIZONTAL);
        head.setGravity(Gravity.CENTER_VERTICAL);
        TextView title = new TextView(context);
        title.setText(I18n.t("Mes bobines"));
        title.setTextColor(COLOR_TEXT);
        title.setTextSize(22);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        head.addView(title, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        TextView add = chip(I18n.t("+ Ajouter"), true);
        add.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { onAdd(); }
        });
        head.addView(add);
        content.addView(head);

        TextView intro = new TextView(context);
        intro.setText(I18n.t("Tout ton stock de multiACE, rangé par couleur. Le poids est une estimation de multiACE (longueur extrudée) : corrige-le après une pesée."));
        intro.setTextColor(COLOR_MUTED);
        intro.setTextSize(13);
        intro.setPadding(0, dp(4), 0, dp(8));
        content.addView(intro);

        final android.widget.EditText search = new android.widget.EditText(context);
        search.setSingleLine(true);
        search.setHint("🔎 " + I18n.t("rouge, PETG, elegoo, >500g, stock, ace2…"));
        search.setHintTextColor(Color.rgb(154, 158, 166));
        search.setTextColor(COLOR_TEXT);
        search.setTextSize(15);
        search.setPadding(dp(14), dp(10), dp(14), dp(10));
        GradientDrawable sbg = rounded(COLOR_CARD, 14);
        sbg.setStroke(dp(1), Color.rgb(76, 80, 87));
        search.setBackground(sbg);
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        slp.bottomMargin = dp(8);
        content.addView(search, slp);
        search.addTextChangedListener(new android.text.TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int a, int b, int c) {
            }

            @Override public void onTextChanged(CharSequence s, int a, int b, int c) {
            }

            @Override public void afterTextChanged(android.text.Editable s) {
                query = s.toString();
                render();
            }
        });

        sortRow = new LinearLayout(context);
        content.addView(scrolling(sortRow));
        filterRow = new LinearLayout(context);
        content.addView(scrolling(filterRow));

        status = new TextView(context);
        status.setTextColor(COLOR_MUTED);
        status.setTextSize(14);
        status.setPadding(0, dp(12), 0, 0);
        content.addView(status);

        list = new LinearLayout(context);
        list.setOrientation(LinearLayout.VERTICAL);
        content.addView(list);
        render();
    }

    void setServerUrl(String url) {
        if (url == null ? serverUrl != null : !url.equals(serverUrl)) {
            serverUrl = url;
            state = null;
            generation++;
            render();
        }
    }

    void start() {
        if (!running) {
            running = true;
            handler.post(tick);
        }
    }

    void stop() {
        running = false;
        handler.removeCallbacks(tick);
    }

    void refresh() {
        fetch();
    }

    private HorizontalScrollView scrolling(LinearLayout row) {
        row.setOrientation(LinearLayout.HORIZONTAL);
        HorizontalScrollView h = new HorizontalScrollView(getContext());
        h.setHorizontalScrollBarEnabled(false);
        h.addView(row);
        h.setPadding(0, dp(4), 0, dp(4));
        return h;
    }

    private void fetch() {
        final String url = serverUrl;
        if (url == null || url.isEmpty()) {
            return;
        }
        final int gen = generation;
        new Thread(new Runnable() {
            @Override public void run() {
                AceStateParser.State parsed = null;
                try {
                    parsed = AceStateParser.parse(httpGet(ServerConfig.multiaceStateUrl(url)
                            + "?_=" + System.currentTimeMillis()));
                } catch (Exception ignored) {
                    // garde l'état précédent
                }
                final AceStateParser.State result = parsed;
                handler.post(new Runnable() {
                    @Override public void run() {
                        if (gen != generation) {
                            return;
                        }
                        if (result != null && result.parseOk) {
                            state = result;
                        } else if (state == null) {
                            status.setText(I18n.t("Imprimante injoignable. Vérifie qu'elle est allumée et sur le même Wi-Fi (ou Tailscale connecté)."));
                            return;
                        }
                        render();
                    }
                });
            }
        }, "spools-fetch").start();
    }

    private void render() {
        sortRow.removeAllViews();
        addChoice(sortRow, I18n.t("Par couleur"), SpoolsLogic.SORT_COLOR, true);
        addChoice(sortRow, I18n.t("Par emplacement"), SpoolsLogic.SORT_PLACE, true);
        addChoice(sortRow, I18n.t("Par poids restant"), SpoolsLogic.SORT_WEIGHT, true);
        filterRow.removeAllViews();
        addChoice(filterRow, I18n.t("Toutes les bobines"), SpoolsLogic.FILTER_ALL, false);
        List<AceStateParser.Spool> spools = state == null ? null : state.spools;
        if (spools != null) {
            for (String m : SpoolsLogic.materials(spools)) {
                addChoice(filterRow, m, SpoolsLogic.FILTER_MATERIAL + m, false);
            }
        }
        addChoice(filterRow, I18n.t("Dans les MMU"), SpoolsLogic.FILTER_IN, false);
        addChoice(filterRow, I18n.t("Presque vides"), SpoolsLogic.FILTER_LOW, false);

        list.removeAllViews();
        if (state == null) {
            status.setText(serverUrl == null ? I18n.t("Adresse de l'imprimante non configurée.") : I18n.t("En attente de la U1…"));
            return;
        }
        if (spools == null) {
            status.setText(I18n.t("Cette version de multiACE ne tient pas de table des bobines."));
            return;
        }
        List<AceStateParser.Spool> shown = SpoolsLogic.search(SpoolsLogic.filter(spools, filter), query);
        Map<String, List<AceStateParser.Spool>> blocks = SpoolsLogic.blocks(shown, sort,
                Math.max(state.aces.size(), 1), state.displayIndexBase);
        if (blocks.isEmpty()) {
            status.setText(spools.isEmpty()
                    ? I18n.t("Aucune bobine dans la table de multiACE. Ajoute la première avec « + Ajouter ».")
                    : I18n.t("Aucune bobine pour ce filtre."));
            return;
        }
        status.setText(spools.size() + (spools.size() > 1 ? I18n.t(" bobines") : I18n.t(" bobine")) + I18n.t(" dans la table de multiACE."));
        for (Map.Entry<String, List<AceStateParser.Spool>> e : blocks.entrySet()) {
            TextView h = new TextView(getContext());
            h.setText(e.getKey() + " (" + e.getValue().size() + ")");
            h.setTextColor(COLOR_MUTED);
            h.setTextSize(13);
            h.setTypeface(Typeface.DEFAULT_BOLD);
            h.setPadding(dp(2), dp(16), 0, dp(6));
            list.addView(h);
            for (AceStateParser.Spool sp : e.getValue()) {
                list.addView(row(sp));
            }
        }
    }

    private void addChoice(LinearLayout row, String label, final String value, final boolean isSort) {
        boolean on = isSort ? value.equals(sort) : value.equals(filter);
        TextView c = chip(label, on);
        c.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                if (isSort) {
                    sort = value;
                } else {
                    filter = value;
                }
                render();
            }
        });
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(
                LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT);
        lp.rightMargin = dp(6);
        row.addView(c, lp);
    }

    private View row(final AceStateParser.Spool sp) {
        LinearLayout r = new LinearLayout(getContext());
        r.setOrientation(LinearLayout.HORIZONTAL);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(dp(12), dp(10), dp(12), dp(10));
        r.setBackground(rounded(COLOR_CARD, 12));
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        rlp.bottomMargin = dp(6);
        r.setLayoutParams(rlp);

        View dot = new View(getContext());
        int rgb = BridgeColors.parse(sp.color);
        GradientDrawable d = new GradientDrawable();
        d.setShape(GradientDrawable.OVAL);
        d.setColor(rgb < 0 ? Color.rgb(119, 119, 119) : (0xFF000000 | rgb));
        d.setStroke(dp(1), Color.rgb(122, 126, 134));
        dot.setBackground(d);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(dp(28), dp(28));
        dlp.rightMargin = dp(12);
        r.addView(dot, dlp);

        LinearLayout mid = new LinearLayout(getContext());
        mid.setOrientation(LinearLayout.VERTICAL);
        TextView t = new TextView(getContext());
        t.setText(SpoolsLogic.title(sp));
        t.setTextColor(COLOR_TEXT);
        t.setTextSize(15);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        mid.addView(t);
        TextView dt = new TextView(getContext());
        dt.setText(SpoolsLogic.detail(sp, state.displayIndexBase)
                + (sp.name.isEmpty() ? I18n.t(" · sans nom") : ""));
        dt.setTextColor(COLOR_MUTED);
        dt.setTextSize(12);
        mid.addView(dt);
        // barre du reste
        LinearLayout bar = new LinearLayout(getContext());
        bar.setBackground(rounded(TRACK, 3));
        View fill = new View(getContext());
        fill.setBackground(rounded(SpoolsLogic.isLow(sp) ? RED : TEAL, 3));
        float f = SpoolsLogic.fraction(sp);
        bar.setWeightSum(1f);
        bar.addView(fill, new LinearLayout.LayoutParams(0, dp(5), Math.max(0.001f, f)));
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(LayoutParams.MATCH_PARENT, dp(5));
        blp.topMargin = dp(6);
        mid.addView(bar, blp);
        r.addView(mid, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));

        TextView g = new TextView(getContext());
        g.setText(Double.isNaN(sp.weightGrams) ? "?" : Math.round(sp.weightGrams) + " g"
                + (SpoolsLogic.isLow(sp) ? I18n.t("\npresque vide") : ""));
        g.setTextColor(SpoolsLogic.isLow(sp) ? RED : COLOR_TEXT);
        g.setTextSize(14);
        g.setGravity(Gravity.END);
        g.setPadding(dp(10), 0, 0, 0);
        r.addView(g);

        r.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { onEdit(sp); }
        });
        return r;
    }

    private void onEdit(final AceStateParser.Spool sp) {
        LinearLayout box = form();
        final EditText name = field(box, I18n.t("Nom de la bobine"), sp.name, false);
        final EditText weight = field(box, I18n.t("Poids restant (g)"),
                Double.isNaN(sp.weightGrams) ? "" : String.valueOf(Math.round(sp.weightGrams)), true);
        TextView note = new TextView(getContext());
        note.setText(I18n.t("Bobine #") + sp.id + " · " + SpoolsLogic.paSummary(sp)
                + I18n.t("\nPour la poser sur une voie, utilise l'onglet MultiACE."));
        note.setTextColor(COLOR_MUTED);
        note.setTextSize(12);
        note.setPadding(0, dp(10), 0, 0);
        box.addView(note);
        new AlertDialog.Builder(getContext())
                .setTitle(SpoolsLogic.title(sp))
                .setView(box)
                .setNegativeButton(I18n.t("Annuler"), null)
                .setPositiveButton(I18n.t("Enregistrer"), new android.content.DialogInterface.OnClickListener() {
                    @Override public void onClick(android.content.DialogInterface dialog, int which) {
                        String n = name.getText().toString();
                        Integer w = parseGrams(weight.getText().toString());
                        if (w != null && w < 0) {
                            toast(I18n.t("Poids invalide."));
                            return;
                        }
                        String json;
                        try {
                            json = SpoolsLogic.setJson(sp.id, n.trim().equals(sp.name) ? null : n, w);
                        } catch (IllegalArgumentException e) {
                            toast(e.getMessage());
                            return;
                        }
                        if (json == null) {
                            toast(I18n.t("Rien à changer."));
                            return;
                        }
                        send(json, I18n.t("Bobine #") + sp.id + I18n.t(" mise à jour"));
                    }
                })
                .show();
    }

    private void onAdd() {
        if (serverUrl == null) {
            toast(I18n.t("Adresse de l'imprimante non configurée."));
            return;
        }
        final String[] picked = {"#FFFFFF", "PLA"};
        LinearLayout box = form();
        final TextView colorBtn = chip(I18n.t("Couleur : Blanc"), false);
        colorBtn.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                final String[][] choices = AcePhotoLogic.COLOR_CHOICES;
                CharSequence[] labels = new CharSequence[choices.length];
                for (int i = 0; i < choices.length; i++) {
                    labels[i] = "● " + choices[i][0];
                }
                new AlertDialog.Builder(getContext()).setTitle(I18n.t("Couleur"))
                        .setItems(labels, new android.content.DialogInterface.OnClickListener() {
                            @Override public void onClick(android.content.DialogInterface d, int i) {
                                picked[0] = choices[i][1];
                                colorBtn.setText(I18n.t("Couleur : ") + choices[i][0]);
                            }
                        }).show();
            }
        });
        box.addView(colorBtn);
        final TextView matBtn = chip(I18n.t("Matière : PLA"), false);
        matBtn.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                final String[] mats = AcePhotoLogic.MATERIAL_CHOICES;
                new AlertDialog.Builder(getContext()).setTitle(I18n.t("Matière"))
                        .setItems(mats, new android.content.DialogInterface.OnClickListener() {
                            @Override public void onClick(android.content.DialogInterface d, int i) {
                                picked[1] = mats[i];
                                matBtn.setText(I18n.t("Matière : ") + mats[i]);
                            }
                        }).show();
            }
        });
        LinearLayout.LayoutParams mlp = new LinearLayout.LayoutParams(
                LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT);
        mlp.topMargin = dp(8);
        box.addView(matBtn, mlp);
        final EditText brand = field(box, I18n.t("Marque"), "", false);
        final EditText name = field(box, I18n.t("Nom de la bobine"), "", false);
        final EditText weight = field(box, I18n.t("Poids (g)"), "1000", true);
        new AlertDialog.Builder(getContext())
                .setTitle(I18n.t("Nouvelle bobine (en stock)"))
                .setView(box)
                .setNegativeButton(I18n.t("Annuler"), null)
                .setPositiveButton(I18n.t("Ajouter la bobine"), new android.content.DialogInterface.OnClickListener() {
                    @Override public void onClick(android.content.DialogInterface dialog, int which) {
                        Integer w = parseGrams(weight.getText().toString());
                        String json;
                        try {
                            json = SpoolsLogic.addJson(picked[0], picked[1], brand.getText().toString(),
                                    name.getText().toString(), w);
                        } catch (IllegalArgumentException e) {
                            toast(e.getMessage());
                            return;
                        }
                        send(json, I18n.t("Bobine ajoutée au stock"));
                    }
                })
                .show();
    }

    /** null si vide, -1 si illisible. */
    private static Integer parseGrams(String text) {
        String t = text == null ? "" : text.trim();
        if (t.isEmpty()) {
            return null;
        }
        try {
            return (int) Math.round(Double.parseDouble(t.replace(',', '.')));
        } catch (NumberFormatException e) {
            return -1;
        }
    }

    private void send(final String json, final String okText) {
        final String url = serverUrl;
        if (url == null || busy) {
            return;
        }
        busy = true;
        toast(I18n.t("Envoi à la U1…"));
        new Thread(new Runnable() {
            @Override public void run() {
                String msg;
                try {
                    postJson(ServerConfig.originOf(url) + "/multiace/api/macro", json);
                    msg = okText + ".";
                } catch (Exception e) {
                    msg = I18n.t("Refusé par la U1 : ") + (e.getMessage() == null ? "injoignable" : e.getMessage());
                }
                final String m = msg;
                handler.post(new Runnable() {
                    @Override public void run() {
                        busy = false;
                        toast(m);
                        fetch();
                    }
                });
            }
        }, "spools-send").start();
    }

    static void postJson(String url, String json) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        try {
            c.setConnectTimeout(4000);
            c.setReadTimeout(60000);
            c.setRequestMethod("POST");
            c.setDoOutput(true);
            c.setRequestProperty("Content-Type", "application/json");
            OutputStream o = c.getOutputStream();
            o.write(json.getBytes("UTF-8"));
            o.close();
            int code = c.getResponseCode();
            if (code < 200 || code >= 300) {
                String body = read(c.getErrorStream());
                String detail = AceStateParser.errorMessage(body);
                throw new Exception("HTTP " + code + (detail.isEmpty() ? "" : " — " + detail));
            }
            read(c.getInputStream());
        } finally {
            c.disconnect();
        }
    }

    static String httpGet(String url) throws Exception {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        try {
            c.setConnectTimeout(3000);
            c.setReadTimeout(6000);
            c.setUseCaches(false);
            int code = c.getResponseCode();
            if (code < 200 || code >= 300) {
                throw new Exception("HTTP " + code);
            }
            return read(c.getInputStream());
        } finally {
            c.disconnect();
        }
    }

    static String read(InputStream in) throws Exception {
        if (in == null) {
            return "";
        }
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buf = new byte[8192];
        int n;
        while ((n = in.read(buf)) > 0) {
            out.write(buf, 0, n);
        }
        in.close();
        return out.toString("UTF-8");
    }

    private LinearLayout form() {
        LinearLayout box = new LinearLayout(getContext());
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(dp(20), dp(8), dp(20), 0);
        return box;
    }

    private EditText field(LinearLayout box, String label, String value, boolean number) {
        TextView l = new TextView(getContext());
        l.setText(label);
        l.setTextSize(13);
        l.setPadding(0, dp(10), 0, 0);
        box.addView(l);
        EditText e = new EditText(getContext());
        e.setText(value);
        e.setSingleLine(true);
        e.setInputType(number ? InputType.TYPE_CLASS_NUMBER : InputType.TYPE_CLASS_TEXT);
        box.addView(e);
        return e;
    }

    private TextView chip(String text, boolean on) {
        TextView c = new TextView(getContext());
        c.setText(text);
        c.setTextSize(13);
        c.setTextColor(on ? Color.rgb(6, 32, 29) : COLOR_TEXT);
        c.setTypeface(on ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT);
        c.setPadding(dp(12), dp(7), dp(12), dp(7));
        GradientDrawable bg = rounded(on ? TEAL : COLOR_CARD, 16);
        if (!on) {
            bg.setStroke(dp(1), Color.rgb(76, 80, 87));
        }
        c.setBackground(bg);
        return c;
    }

    private GradientDrawable rounded(int color, int radiusDp) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radiusDp));
        return g;
    }

    private void toast(String text) {
        Toast.makeText(getContext(), text, Toast.LENGTH_LONG).show();
    }

    private int dp(int v) {
        return Math.round(v * getResources().getDisplayMetrics().density);
    }
}
