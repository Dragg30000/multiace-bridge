package fr.dragg.multiacebridge;

import android.app.Dialog;
import android.content.Context;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.ColorDrawable;
import android.graphics.drawable.GradientDrawable;
import android.text.Editable;
import android.text.TextWatcher;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.Window;
import android.view.WindowManager;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;

import java.util.List;
import java.util.Map;

/**
 * Appli Android : feuille du bas « Bobines enregistrées » pour un slot,
 * au style du menu « Plus » : recherche intelligente, cartes rangées par
 * famille de couleur (pastille, nom, matière, emplacement, poids restant).
 */
final class SpoolPickerSheet {

    interface Listener {
        void onPick(AceStateParser.Spool spool);
    }

    private static final int BAR = Color.rgb(34, 36, 40);
    private static final int CARD = Color.rgb(38, 40, 44);
    private static final int CARD_LINE = Color.rgb(53, 56, 61);
    private static final int TEXT = Color.rgb(233, 234, 236);
    private static final int MUTED = Color.rgb(154, 158, 166);
    private static final int TEAL = Color.rgb(34, 179, 165);
    private static final int RED = Color.rgb(232, 105, 94);
    private static final int TRACK = Color.rgb(53, 56, 61);

    private final Context ctx;
    private final List<AceStateParser.Spool> spools;
    private final int ace;
    private final int slot;
    private final Listener listener;
    private final Dialog sheet;
    private final LinearLayout list;
    private final TextView count;

    private SpoolPickerSheet(Context ctx, List<AceStateParser.Spool> spools, int ace, int slot,
                             Listener listener) {
        this.ctx = ctx;
        this.spools = spools;
        this.ace = ace;
        this.slot = slot;
        this.listener = listener;
        sheet = new Dialog(ctx);
        sheet.requestWindowFeature(Window.FEATURE_NO_TITLE);

        LinearLayout root = new LinearLayout(ctx);
        root.setOrientation(LinearLayout.VERTICAL);
        root.setPadding(dp(16), dp(10), dp(16), dp(12));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(BAR);
        float r = dp(22);
        bg.setCornerRadii(new float[]{r, r, r, r, 0, 0, 0, 0});
        root.setBackground(bg);

        View handle = new View(ctx);
        handle.setBackground(rounded(Color.rgb(76, 80, 87), 3));
        LinearLayout.LayoutParams hlp = new LinearLayout.LayoutParams(dp(40), dp(5));
        hlp.gravity = Gravity.CENTER_HORIZONTAL;
        hlp.bottomMargin = dp(12);
        root.addView(handle, hlp);

        LinearLayout head = new LinearLayout(ctx);
        head.setGravity(Gravity.CENTER_VERTICAL);
        LinearLayout titles = new LinearLayout(ctx);
        titles.setOrientation(LinearLayout.VERTICAL);
        TextView title = new TextView(ctx);
        title.setText("📦 " + I18n.t("Bobines enregistrées"));
        title.setTextColor(TEXT);
        title.setTextSize(20);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        titles.addView(title);
        TextView sub = new TextView(ctx);
        sub.setText(I18n.t("Pour") + " MMU " + (ace + 1) + ", slot " + (slot + 1));
        sub.setTextColor(TEAL);
        sub.setTextSize(13);
        titles.addView(sub);
        head.addView(titles, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));
        TextView close = new TextView(ctx);
        close.setText("✕");
        close.setTextColor(MUTED);
        close.setTextSize(20);
        close.setPadding(dp(12), dp(4), dp(4), dp(4));
        close.setContentDescription(I18n.t("Fermer"));
        close.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                sheet.dismiss();
            }
        });
        head.addView(close);
        root.addView(head);

        final EditText search = new EditText(ctx);
        search.setSingleLine(true);
        search.setHint("🔎 " + I18n.t("rouge, PETG, elegoo, >500g, stock, ace2…"));
        search.setHintTextColor(Color.rgb(154, 158, 166));
        search.setTextColor(TEXT);
        search.setTextSize(15);
        search.setPadding(dp(14), dp(10), dp(14), dp(10));
        GradientDrawable sbg = rounded(CARD, 14);
        sbg.setStroke(dp(1), CARD_LINE);
        search.setBackground(sbg);
        LinearLayout.LayoutParams slp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        slp.topMargin = dp(12);
        root.addView(search, slp);

        count = new TextView(ctx);
        count.setTextColor(MUTED);
        count.setTextSize(12);
        count.setPadding(dp(4), dp(6), 0, dp(4));
        root.addView(count);

        list = new LinearLayout(ctx);
        list.setOrientation(LinearLayout.VERTICAL);
        ScrollView scroll = new ScrollView(ctx);
        scroll.addView(list);
        int h = (int) (ctx.getResources().getDisplayMetrics().heightPixels * 0.62f);
        root.addView(scroll, new LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, h));

        search.addTextChangedListener(new TextWatcher() {
            @Override public void beforeTextChanged(CharSequence s, int a, int b, int c) {
            }

            @Override public void onTextChanged(CharSequence s, int a, int b, int c) {
            }

            @Override public void afterTextChanged(Editable s) {
                fill(s.toString());
            }
        });
        fill("");

        sheet.setContentView(root);
        sheet.setCanceledOnTouchOutside(true);
        Window w = sheet.getWindow();
        if (w != null) {
            w.setBackgroundDrawable(new ColorDrawable(Color.TRANSPARENT));
            w.setLayout(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
            w.setGravity(Gravity.BOTTOM);
            w.setDimAmount(0.6f);
            w.setSoftInputMode(WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE
                    | WindowManager.LayoutParams.SOFT_INPUT_STATE_HIDDEN);
        }
    }

    /** Crée la feuille (à montrer par l'appelant). */
    static Dialog create(Context ctx, List<AceStateParser.Spool> spools, int ace, int slot, Listener listener) {
        return new SpoolPickerSheet(ctx, spools, ace, slot, listener).sheet;
    }

    private void fill(String query) {
        list.removeAllViews();
        List<AceStateParser.Spool> found = SpoolsLogic.search(spools, query);
        int n = found.size();
        count.setText(n == 0 ? I18n.t("Aucune bobine ne correspond.")
                : n + (n > 1 ? I18n.t(" bobines") : I18n.t(" bobine")) + I18n.t(" · touche pour la poser"));
        Map<String, List<AceStateParser.Spool>> blocks =
                SpoolsLogic.blocks(found, SpoolsLogic.SORT_COLOR, 0, 1);
        for (Map.Entry<String, List<AceStateParser.Spool>> e : blocks.entrySet()) {
            TextView h = new TextView(ctx);
            h.setText(e.getKey().toUpperCase(java.util.Locale.ROOT) + "  ·  " + e.getValue().size());
            h.setTextColor(MUTED);
            h.setTextSize(12);
            h.setTypeface(Typeface.DEFAULT_BOLD);
            h.setLetterSpacing(0.06f);
            h.setPadding(dp(4), dp(12), 0, dp(6));
            list.addView(h);
            for (AceStateParser.Spool sp : e.getValue()) {
                list.addView(card(sp));
            }
        }
    }

    private View card(final AceStateParser.Spool sp) {
        boolean here = sp.aceIndex == ace && sp.slotIndex == slot;
        LinearLayout c = new LinearLayout(ctx);
        c.setOrientation(LinearLayout.HORIZONTAL);
        c.setGravity(Gravity.CENTER_VERTICAL);
        c.setPadding(dp(12), dp(10), dp(12), dp(10));
        GradientDrawable cbg = rounded(CARD, 16);
        cbg.setStroke(dp(here ? 2 : 1), here ? TEAL : CARD_LINE);
        c.setBackground(cbg);
        LinearLayout.LayoutParams clp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        clp.bottomMargin = dp(8);
        c.setLayoutParams(clp);

        View dot = new View(ctx);
        int rgb = BridgeColors.parse(sp.color);
        GradientDrawable d = new GradientDrawable();
        d.setShape(GradientDrawable.OVAL);
        d.setColor(rgb < 0 ? Color.rgb(119, 119, 119) : (0xFF000000 | rgb));
        d.setStroke(dp(2), Color.rgb(122, 126, 134));
        dot.setBackground(d);
        LinearLayout.LayoutParams dlp = new LinearLayout.LayoutParams(dp(38), dp(38));
        dlp.rightMargin = dp(12);
        c.addView(dot, dlp);

        LinearLayout mid = new LinearLayout(ctx);
        mid.setOrientation(LinearLayout.VERTICAL);
        TextView t = new TextView(ctx);
        String cname = BridgeColors.name(sp.color);
        t.setText(sp.name.isEmpty() ? (cname.isEmpty() ? I18n.t("Couleur inconnue") : cname) : sp.name);
        t.setTextColor(TEXT);
        t.setTextSize(15);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setSingleLine(true);
        t.setEllipsize(android.text.TextUtils.TruncateAt.END);
        mid.addView(t);
        StringBuilder sb = new StringBuilder();
        for (String p : new String[]{sp.material, sp.vendor, sp.subtype}) {
            if (!p.isEmpty() && sb.indexOf(p) < 0) {
                sb.append(sb.length() > 0 ? " · " : "").append(p);
            }
        }
        if (!sp.name.isEmpty() && !cname.isEmpty()) {
            sb.append(sb.length() > 0 ? " · " : "").append(cname);
        }
        TextView dt = new TextView(ctx);
        dt.setText(sb.toString());
        dt.setTextColor(MUTED);
        dt.setTextSize(12);
        dt.setSingleLine(true);
        dt.setEllipsize(android.text.TextUtils.TruncateAt.END);
        mid.addView(dt);
        TextView place = new TextView(ctx);
        place.setText(here ? "✓ " + I18n.t("déjà ici") : (sp.inAce() ? "📍 " : "📦 ") + SpoolsLogic.placeText(sp));
        place.setTextSize(11);
        place.setTypeface(Typeface.DEFAULT_BOLD);
        boolean busy = sp.inAce() || sp.feederHead >= 0;
        place.setTextColor(here ? Color.rgb(6, 32, 29) : busy ? Color.rgb(240, 167, 60) : TEAL);
        place.setPadding(dp(8), dp(2), dp(8), dp(2));
        place.setBackground(rounded(here ? TEAL : Color.rgb(38, 40, 44), 10));
        LinearLayout.LayoutParams plp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        plp.topMargin = dp(5);
        mid.addView(place, plp);
        c.addView(mid, new LinearLayout.LayoutParams(0, ViewGroup.LayoutParams.WRAP_CONTENT, 1f));

        LinearLayout right = new LinearLayout(ctx);
        right.setOrientation(LinearLayout.VERTICAL);
        right.setGravity(Gravity.END | Gravity.CENTER_VERTICAL);
        boolean low = SpoolsLogic.isLow(sp);
        TextView g = new TextView(ctx);
        g.setText(Double.isNaN(sp.weightGrams) ? "? g" : Math.round(sp.weightGrams) + " g");
        g.setTextColor(low ? RED : TEXT);
        g.setTextSize(15);
        g.setTypeface(Typeface.DEFAULT_BOLD);
        g.setGravity(Gravity.END);
        right.addView(g);
        LinearLayout bar = new LinearLayout(ctx);
        bar.setBackground(rounded(TRACK, 3));
        bar.setWeightSum(1f);
        View fillv = new View(ctx);
        fillv.setBackground(rounded(low ? RED : TEAL, 3));
        bar.addView(fillv, new LinearLayout.LayoutParams(0, dp(5),
                Math.max(0.001f, SpoolsLogic.fraction(sp))));
        LinearLayout.LayoutParams blp = new LinearLayout.LayoutParams(dp(64), dp(5));
        blp.topMargin = dp(6);
        right.addView(bar, blp);
        TextView id = new TextView(ctx);
        id.setText("#" + sp.id);
        id.setTextColor(Color.rgb(154, 158, 166));
        id.setTextSize(11);
        id.setGravity(Gravity.END);
        id.setPadding(0, dp(4), 0, 0);
        right.addView(id);
        LinearLayout.LayoutParams rlp = new LinearLayout.LayoutParams(
                ViewGroup.LayoutParams.WRAP_CONTENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        rlp.leftMargin = dp(10);
        c.addView(right, rlp);

        c.setContentDescription(t.getText() + ", " + dt.getText() + ", " + place.getText() + ", " + g.getText());
        c.setOnClickListener(new View.OnClickListener() {
            @Override public void onClick(View v) {
                sheet.dismiss();
                listener.onPick(sp);
            }
        });
        return c;
    }

    private GradientDrawable rounded(int color, int radiusDp) {
        GradientDrawable g = new GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radiusDp));
        return g;
    }

    private int dp(int v) {
        return Math.round(v * ctx.getResources().getDisplayMetrics().density);
    }
}
