package fr.dragg.multiacebridge;

import android.app.AlertDialog;
import android.content.Context;
import android.content.DialogInterface;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.BitmapFactory;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.net.Uri;
import android.os.Handler;
import android.os.Looper;
import android.view.Gravity;
import android.view.View;
import android.widget.Button;
import android.widget.CompoundButton;
import android.widget.Switch;
import android.widget.EditText;
import android.content.ClipData;
import android.content.ClipboardManager;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ProgressBar;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;
import android.widget.Toast;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Locale;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Écran « MakerWorld → U1 » (v8.0, menu Plus), en 3 étapes :
 * 1 Récupérer (page MakerWorld officielle, import, partage),
 * 2 Convertir (profil auteur gardé, machine U1, mapping couleurs),
 * 3 Trancher et imprimer (slicer U1 compagnon, retour G-code,
 * envoi Moonraker confirmé).
 *
 * Aucune API MakerWorld non officielle, aucun mot de passe Bambu
 * saisi ni stocké par l'application : la connexion se fait sur la
 * page officielle, dans la WebView, par l'utilisateur lui-même.
 */
final class MakerWorldView extends ScrollView {

    interface Listener {
        void onOpenMakerWorld(String url);
        void onImportFile(boolean gcode);
        void onOpenWebMultiAce();
        void onPrintStarted(String filename);
    }

    static final String SLICER_PACKAGE = "com.u1.slicer.orca";
    static final String SLICER_INSTALL_URL =
            "https://github.com/taylormadearmy/u1-slicer-for-android/releases";
    private static final long MAX_MODEL_BYTES = 150L * 1024 * 1024;
    private static final long MAX_GCODE_BYTES = 300L * 1024 * 1024;

    private static final int COLOR_BG = Color.rgb(28, 29, 32);
    private static final int COLOR_CARD = Color.rgb(38, 40, 44);
    private static final int COLOR_BORDER = Color.rgb(53, 56, 61);
    private static final int COLOR_TEXT = Color.rgb(233, 234, 236);
    private static final int COLOR_MUTED = Color.rgb(154, 158, 166);
    private static final int COLOR_ORANGE = Color.rgb(34, 179, 165);
    private static final int COLOR_GREEN = Color.rgb(34, 179, 165);
    private static final int COLOR_RED = Color.rgb(232, 105, 94);

    private final LinearLayout content;
    private final EditText linkInput;
    private final LinearLayout libraryBox;
    private final TextView statusText;
    private final LinearLayout detailBox;
    /** Nouveau modèle + Mes modèles, cachés pendant le parcours d'un modèle. */
    private final LinearLayout pickerBox;
    private final Handler mainHandler = new Handler(Looper.getMainLooper());
    private final ExecutorService network = Executors.newSingleThreadExecutor();

    private Listener listener;
    private String serverUrl;
    private String aceStateJson;
    private File selected;
    /** Parcours Imprimer : 1 Bobines, 2 Conversion, 3 Envoi. */
    private int wizardStep = 1;
    /** Changements de tête prévus dans le G-code choisi (-1 inconnu). */
    private int selectedToolChanges = -1;
    private boolean keepWizardStep;
    private boolean autoSliceAfterConvert;
    private ThreeMfConverter.Summary selectedSummary;
    private MakerWorldLogic.GcodeSummary selectedGcode;
    private int[] filamentToHead;
    private boolean busy;
    private SlicerLogic.Overrides sliceOverrides;
    private ProgressBar sliceProgressBar;
    private TextView sliceProgressText;
    private Button sliceHereButton;
    private Button sliceCancelButton;
    private String lastSliceDiagnostic = "";
    private GcodePreviewLogic.Preview selectedPreview;
    private Bitmap selectedThumbnail;
    private String lastUploadDiagnostic = "";
    private ProgressBar uploadProgressBar;
    private TextView uploadProgressText;
    private boolean previewPlaying;
    private final Runnable previewPlayStep = new Runnable() {
        @Override public void run() {
            if (!previewPlaying || selectedPreview == null
                    || previewSeek == null) {
                return;
            }
            int next = previewSeek.getProgress() + 1;
            if (next >= selectedPreview.layerCount()) {
                previewPlaying = false;
                if (previewPlayButton != null) {
                    previewPlayButton.setText(I18n.t("▶ Lire les couches"));
                }
                return;
            }
            previewSeek.setProgress(next);
            mainHandler.postDelayed(this, 90);
        }
    };
    private SeekBar previewSeek;
    private Button previewPlayButton;
    /** Têtes voulues par filament du G-code tranché (v9.7). */
    private int[] gcodeWantedHeads;
    private boolean[] gcodeUsedSlots;
    private int previewLayerIndex = -1;
    private Bitmap toolheadBase;
    private final Map<Integer, Bitmap> toolheadCache = new HashMap<>();

    MakerWorldView(Context context) {
        super(context);
        setFillViewport(true);
        setBackgroundColor(COLOR_BG);
        content = new LinearLayout(context);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(14), dp(12), dp(14), dp(28));
        addView(content, new ScrollView.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT));

        TextView title = new TextView(context);
        title.setText(I18n.t("Imprimer"));
        title.setTextColor(COLOR_TEXT);
        title.setTextSize(24);
        title.setTypeface(Typeface.create("sans-serif-medium", Typeface.BOLD));
        content.addView(title);
        TextView intro = muted(I18n.t("Un modèle, tes bobines, et c’est parti."));
        intro.setPadding(0, dp(2), 0, dp(4));
        content.addView(intro);

        // ---- Le modèle choisi (parcours en 3 étapes), en haut
        detailBox = new LinearLayout(context);
        detailBox.setOrientation(LinearLayout.VERTICAL);
        content.addView(detailBox, topMargin(matchWrap(), 8));

        // ---- Nouveau modèle
        pickerBox = new LinearLayout(context);
        pickerBox.setOrientation(LinearLayout.VERTICAL);
        content.addView(pickerBox);
        LinearLayout step1 = card();
        step1.addView(sectionTitle(I18n.t("Nouveau modèle")));
        linkInput = new EditText(context);
        linkInput.setHint(I18n.t("Coller un lien MakerWorld, Printables, Thingiverse…"));
        linkInput.setTextColor(COLOR_TEXT);
        linkInput.setHintTextColor(COLOR_MUTED);
        linkInput.setTextSize(15);
        linkInput.setSingleLine(true);
        linkInput.setPadding(dp(14), 0, dp(14), 0);
        GradientDrawable fieldBg = new GradientDrawable();
        fieldBg.setColor(Color.rgb(34, 36, 40));
        fieldBg.setCornerRadius(dp(12));
        linkInput.setBackground(fieldBg);
        LinearLayout.LayoutParams linkParams = new LinearLayout.LayoutParams(
                LayoutParams.MATCH_PARENT, dp(48));
        linkParams.topMargin = dp(10);
        step1.addView(linkInput, linkParams);
        String[][] sites = {
                {"MakerWorld", "https://makerworld.com/"},
                {"Printables", "https://www.printables.com/"},
                {"Thingiverse", "https://www.thingiverse.com/"},
                {"Cults3D", "https://cults3d.com/"},
                {"Snapmaker Space", "https://space.snapmaker.com/"}};
        LinearLayout grid = null;
        for (int i = 0; i < sites.length; i++) {
            if (i % 2 == 0) {
                grid = new LinearLayout(context);
                grid.setOrientation(LinearLayout.HORIZONTAL);
                step1.addView(grid, topMargin(matchWrap(), i == 0 ? 10 : 8));
            }
            final String home = sites[i][1];
            Button site = i == 0 ? primaryButton(sites[i][0]) : secondaryButton(sites[i][0]);
            site.setMinHeight(dp(48));
            site.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) { openSite(home); }
            });
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f);
            if (i % 2 == 1) {
                lp.leftMargin = dp(8);
            }
            grid.addView(site, lp);
        }
        Button importButton = secondaryButton("📱  " + I18n.t("Fichier du téléphone"));
        importButton.setMinHeight(dp(48));
        importButton.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                if (listener != null) {
                    listener.onImportFile(false);
                }
            }
        });
        step1.addView(importButton, topMargin(matchWrap(), 8));
        TextView hint = muted(I18n.t("Colle un lien puis touche son site, ou ouvre un site pour chercher. Le fichier téléchargé arrive tout seul dans « Mes modèles »."));
        hint.setTextSize(12);
        hint.setPadding(0, dp(8), 0, 0);
        step1.addView(hint);
        pickerBox.addView(step1, topMargin(matchWrap(), 10));

        // ---- Mes modèles
        LinearLayout library = card();
        library.addView(sectionTitle(I18n.t("Mes modèles")));
        libraryBox = new LinearLayout(context);
        libraryBox.setOrientation(LinearLayout.VERTICAL);
        library.addView(libraryBox, topMargin(matchWrap(), 6));
        pickerBox.addView(library, topMargin(matchWrap(), 10));

        statusText = muted("");
        statusText.setPadding(dp(2), dp(10), dp(2), 0);
        content.addView(statusText);
    }

    void setListener(Listener listener) {
        this.listener = listener;
    }

    void setServerUrl(String serverUrl) {
        this.serverUrl = serverUrl;
    }

    /** État MultiACE déjà lu par l’Accueil, pour proposer les bobines. */
    void setAceStateJson(String json) {
        boolean firstState = this.aceStateJson == null && json != null;
        this.aceStateJson = json;
        if (firstState && selected != null) {
            // Les bobines réelles par tête viennent d'arriver :
            // rafraîchir l'affectation des couleurs (v9.7).
            renderDetailKeepingScroll();
        }
    }

    static File libraryDir(Context context) {
        File dir = new File(context.getFilesDir(), "makerworld");
        if (!dir.exists()) {
            dir.mkdirs();
        }
        return dir;
    }

    void start() {
        refreshLibrary(null);
    }

    /** Après import/partage/téléchargement : sélectionner le fichier. */
    void onFileArrived(File file) {
        refreshLibrary(file);
        setStatus(I18n.t("Fichier reçu : ") + file.getName()
                + I18n.t(". Vérifie le résumé, puis convertis."));
    }

    // ---------------------------------------------------------- Étape 1

    /** Champ rempli : ouvre le lien collé ; vide : la page d'accueil du site touché. */
    private void openSite(String home) {
        String raw = linkInput.getText() == null ? "" : linkInput.getText().toString();
        if (raw.trim().isEmpty()) {
            if (listener != null) {
                listener.onOpenMakerWorld(home);
            }
            return;
        }
        openMakerWorld();
    }

    private void openMakerWorld() {
        String raw = linkInput.getText() == null
                ? "" : linkInput.getText().toString();
        String url = MakerWorldLogic.normalizeMakerWorldUrl(raw);
        if (url == null) {
            if (raw.trim().isEmpty()) {
                url = "https://makerworld.com/";
            } else {
                Toast.makeText(getContext(),
                        I18n.t("Ce lien n’est pas un lien MakerWorld, Printables, Thingiverse, Cults3D ou Snapmaker Space. Laisse le champ vide pour ouvrir la page d’accueil du site."),
                        Toast.LENGTH_LONG).show();
                return;
            }
        }
        if (listener != null) {
            listener.onOpenMakerWorld(url);
        }
    }

    // ------------------------------------------------------- Bibliothèque

    private void refreshLibrary(File select) {
        libraryBox.removeAllViews();
        File[] files = libraryDir(getContext()).listFiles();
        List<File> models = new ArrayList<>();
        if (files != null) {
            for (File file : files) {
                String name = file.getName().toLowerCase(Locale.ROOT);
                if (file.isFile() && (name.endsWith(".3mf")
                        || name.endsWith(".stl")
                        || name.endsWith(".gcode"))) {
                    models.add(file);
                }
            }
        }
        models.sort(new Comparator<File>() {
            @Override public int compare(File a, File b) {
                return Long.compare(b.lastModified(), a.lastModified());
            }
        });
        if (models.isEmpty()) {
            libraryBox.addView(paddedMuted(I18n.t("Aucun modèle pour l’instant. Récupère un .3mf MakerWorld ou importe un fichier.")));
        }
        for (final File file : models) {
            LinearLayout row = new LinearLayout(getContext());
            row.setOrientation(LinearLayout.HORIZONTAL);
            row.setGravity(Gravity.CENTER_VERTICAL);
            row.setPadding(dp(10), dp(10), dp(6), dp(10));
            GradientDrawable rowBg = new GradientDrawable();
            rowBg.setColor(Color.rgb(34, 36, 40));
            rowBg.setCornerRadius(dp(14));
            row.setBackground(rowBg);
            String lowerName = file.getName().toLowerCase(Locale.ROOT);
            boolean gcode = lowerName.endsWith(".gcode");
            TextView badge = new TextView(getContext());
            badge.setText(gcode ? "G" : lowerName.endsWith(".stl") ? "STL" : "3MF");
            badge.setTextSize(gcode ? 15 : 11);
            badge.setTypeface(Typeface.DEFAULT_BOLD);
            badge.setGravity(Gravity.CENTER);
            badge.setTextColor(gcode ? Color.rgb(6, 32, 29) : COLOR_TEXT);
            GradientDrawable badgeBg = new GradientDrawable();
            badgeBg.setColor(gcode ? COLOR_ORANGE : Color.rgb(53, 56, 61));
            badgeBg.setCornerRadius(dp(10));
            badge.setBackground(badgeBg);
            row.addView(badge, new LinearLayout.LayoutParams(dp(40), dp(40)));
            LinearLayout texts = new LinearLayout(getContext());
            texts.setOrientation(LinearLayout.VERTICAL);
            texts.setPadding(dp(12), 0, dp(8), 0);
            TextView name = new TextView(getContext());
            name.setText(file.getName());
            name.setTextColor(COLOR_TEXT);
            name.setTextSize(14);
            name.setMaxLines(2);
            name.setEllipsize(android.text.TextUtils.TruncateAt.END);
            texts.addView(name);
            TextView meta = muted((gcode ? I18n.t("Prêt à imprimer") + " · " : "")
                    + formatDate(file.lastModified()) + " · "
                    + MakerWorldLogic.formatSize(file.length()));
            meta.setTextSize(12);
            texts.addView(meta);
            row.addView(texts, new LinearLayout.LayoutParams(
                    0, LayoutParams.WRAP_CONTENT, 1f));
            TextView delete = new TextView(getContext());
            delete.setText("✕");
            delete.setTextSize(16);
            delete.setGravity(Gravity.CENTER);
            delete.setTextColor(COLOR_MUTED);
            delete.setContentDescription(I18n.t("Supprimer"));
            delete.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) {
                    confirmDelete(file);
                }
            });
            row.addView(delete, new LinearLayout.LayoutParams(dp(44), dp(44)));
            row.setClickable(true);
            row.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) { selectFile(file); }
            });
            libraryBox.addView(row, topMargin(matchWrap(), 8));
        }
        if (select != null && select.isFile()) {
            selectFile(select);
        } else if (selected != null && !selected.isFile()) {
            selected = null;
            selectedSummary = null;
            selectedGcode = null;
            renderDetail();
        }
    }

    /** Efface la copie locale d'un G-code envoyé (seulement dans la bibliothèque de l'appli). */
    private boolean removeSentGcode(File file) {
        try {
            if (file == null || !file.getName().toLowerCase(Locale.ROOT).endsWith(".gcode")
                    || !libraryDir(getContext()).getCanonicalPath()
                            .equals(file.getParentFile().getCanonicalPath())
                    || !file.delete()) {
                return false;
            }
        } catch (Exception e) {
            return false;
        }
        if (selected != null && file.getAbsolutePath().equals(selected.getAbsolutePath())) {
            selected = null;
            selectedSummary = null;
            selectedGcode = null;
            renderDetail();
        }
        refreshLibrary(null);
        return true;
    }

    private void confirmDelete(final File file) {
        new AlertDialog.Builder(getContext())
                .setTitle(I18n.t("Supprimer ce fichier ?"))
                .setMessage(file.getName() + I18n.t("\n\nSeule la copie dans l’application part. Rien n’est touché sur l’imprimante ni sur MakerWorld."))
                .setNegativeButton(I18n.t("Annuler"), null)
                .setPositiveButton(I18n.t("Supprimer"),
                        new DialogInterface.OnClickListener() {
                            @Override public void onClick(
                                    DialogInterface dialog, int which) {
                                if (file.delete()) {
                                    if (selected != null && file.getAbsolutePath()
                                            .equals(selected.getAbsolutePath())) {
                                        selected = null;
                                        selectedSummary = null;
                                        selectedGcode = null;
                                        renderDetail();
                                    }
                                    refreshLibrary(null);
                                } else {
                                    Toast.makeText(getContext(),
                                            I18n.t("Suppression impossible."),
                                            Toast.LENGTH_LONG).show();
                                }
                            }
                        })
                .show();
    }

    private void selectFile(final File file) {
        if (busy) {
            return;
        }
        selected = file;
        selectedSummary = null;
        selectedGcode = null;
        selectedPreview = null;
        selectedThumbnail = null;
        selectedToolChanges = -1;
        previewPlaying = false;
        filamentToHead = null;
        gcodeWantedHeads = null;
        gcodeUsedSlots = null;
        previewLayerIndex = -1;
        sliceOverrides = null;
        if (!keepWizardStep) {
            wizardStep = 1;
            autoSliceAfterConvert = false;
        }
        keepWizardStep = false;
        refreshLibrary(null);
        renderDetail();
        setStatus(I18n.t("Lecture de ") + file.getName() + "…");
        busy = true;
        network.execute(new Runnable() {
            @Override public void run() {
                final String name = file.getName().toLowerCase(Locale.ROOT);
                ThreeMfConverter.Summary summary = null;
                MakerWorldLogic.GcodeSummary gcode = null;
                GcodePreviewLogic.Preview preview = null;
                Bitmap thumbnail = null;
                int toolChanges = -1;
                String error = null;
                try {
                    if (name.endsWith(".gcode")) {
                        if (file.length() > MAX_GCODE_BYTES) {
                            error = I18n.t("G-code trop gros pour être lu ici (")
                                    + MakerWorldLogic.formatSize(file.length())
                                    + ").";
                        } else {
                            gcode = MakerWorldLogic.analyzeGcode(
                                    readHead(file, 512 * 1024));
                            // Aperçu du fichier tranché (v9.2),
                            // en arrière-plan, mémoire bornée.
                            try {
                                preview = GcodePreviewLogic.parse(
                                        new FileInputStream(file));
                            } catch (Exception ignored) {
                                preview = null;
                            }
                            // Miniature image (v9.3) : ajoutée au
                            // G-code s'il n'en a pas encore (ex.
                            // fichier tranché avant la 9.3), pour
                            // l'écran U1 et l'onglet Fichiers.
                            thumbnail = GcodeThumbnailRenderer
                                    .ensureThumbnail(file, null,
                                            preview);
                            try {
                                toolChanges = ToolChangeLogic.countInGcode(
                                        new FileInputStream(file));
                            } catch (Exception ignored) {
                                toolChanges = -1;
                            }
                        }
                    } else if (name.endsWith(".stl")) {
                        summary = stlSummary();
                    } else if (file.length() > MAX_MODEL_BYTES) {
                        error = I18n.t("Modèle trop gros pour être converti sur le téléphone (")
                                + MakerWorldLogic.formatSize(file.length())
                                + ").";
                    } else {
                        summary = ThreeMfConverter.analyze(file);
                    }
                } catch (Exception e) {
                    error = I18n.t("Lecture impossible : ") + e.getMessage();
                }
                final ThreeMfConverter.Summary resultSummary = summary;
                final MakerWorldLogic.GcodeSummary resultGcode = gcode;
                final GcodePreviewLogic.Preview resultPreview = preview;
                final Bitmap resultThumbnail = thumbnail;
                final String resultError = error;
                final int resultToolChanges = toolChanges;
                mainHandler.post(new Runnable() {
                    @Override public void run() {
                        busy = false;
                        if (selected == null || !file.getAbsolutePath()
                                .equals(selected.getAbsolutePath())) {
                            return;
                        }
                        selectedSummary = resultSummary;
                        selectedGcode = resultGcode;
                        selectedPreview = resultPreview;
                        selectedThumbnail = resultThumbnail;
                        selectedToolChanges = resultToolChanges;
                        if (resultSummary != null && resultSummary.ok) {
                            filamentToHead = defaultMapping(resultSummary);
                        }
                        if (resultGcode != null) {
                            initGcodeAssignment(resultGcode,
                                    resultPreview);
                        }
                        setStatus(resultError == null ? "" : resultError);
                        renderDetail();
                        if (autoSliceAfterConvert && resultError == null
                                && resultSummary != null && resultSummary.ok) {
                            autoSliceAfterConvert = false;
                            sliceHere();
                        }
                    }
                });
            }
        });
    }

    /** Mapping par défaut : tête i pour la couleur i, fusion au plus proche au-delà de 4. */
    private int[] defaultMapping(ThreeMfConverter.Summary summary) {
        int count = summary.filaments.size();
        int[] mapping = new int[count];
        for (int i = 0; i < count; i++) {
            if (i < 4) {
                mapping[i] = i;
            } else {
                List<String> colors = new ArrayList<>();
                List<String> materials = new ArrayList<>();
                for (int j = 0; j < 4; j++) {
                    colors.add(summary.filaments.get(j).color);
                    materials.add(summary.filaments.get(j).type);
                }
                int nearest = MakerWorldLogic.nearestSpoolIndex(
                        summary.filaments.get(i).color,
                        summary.filaments.get(i).type, colors, materials);
                mapping[i] = nearest >= 0 ? nearest : 0;
            }
        }
        return mapping;
    }

    // ----------------------------------------------------- Étapes 2 et 3

    private void renderDetail() {
        detailBox.removeAllViews();
        pickerBox.setVisibility(selected == null ? View.VISIBLE : View.GONE);
        if (selected == null) {
            return;
        }
        TextView all = linkText("‹ " + I18n.t("Mes modèles"));
        all.setPadding(0, dp(4), 0, dp(8));
        all.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                if (busy || SlicerEngine.isSlicing()) {
                    return;
                }
                selected = null;
                selectedSummary = null;
                selectedGcode = null;
                wizardStep = 1;
                refreshLibrary(null);
                renderDetail();
                scrollTo(0, 0);
            }
        });
        detailBox.addView(all);
        TextView fileTitle = sectionTitle(selected.getName());
        fileTitle.setTextSize(18);
        fileTitle.setPadding(0, 0, 0, dp(6));
        detailBox.addView(fileTitle);
        String name = selected.getName().toLowerCase(Locale.ROOT);
        if (name.endsWith(".gcode")) {
            renderGcodeDetail();
        } else {
            renderModelDetail();
        }
    }

    private void renderModelDetail() {
        final String lower = selected.getName().toLowerCase(Locale.ROOT);
        final boolean alreadyConverted = lower.endsWith("-u1.3mf");
        final boolean isStl = lower.endsWith(".stl");

        detailBox.addView(wizardStepper(wizardStep));
        if (wizardStep >= 2 && selectedSummary != null && selectedSummary.ok) {
            renderConversionStep(alreadyConverted, isStl);
            return;
        }
        // ---- Étape 1 : le modèle, en un coup d'œil, puis les bobines
        LinearLayout model = card();
        model.addView(cardHeader("🧩", I18n.t("Le modèle"),
                alreadyConverted ? I18n.t("Prêt pour la U1") : isStl ? I18n.t("Fichier STL")
                        : I18n.t("À convertir pour la U1"),
                alreadyConverted || isStl));
        if (selectedSummary == null) {
            model.addView(paddedMuted(I18n.t("Lecture du fichier…")));
            detailBox.addView(model);
            return;
        }
        if (!selectedSummary.ok) {
            model.addView(banner("⛔", I18n.t("Ce fichier ne peut pas être converti : ") + selectedSummary.error, COLOR_RED));
            detailBox.addView(model);
            return;
        }
        ThreeMfConverter.Summary s = selectedSummary;
        List<String[]> facts = new ArrayList<>();
        facts.add(new String[]{"🖨️", s.sourcePrinter.isEmpty() ? I18n.t("Inconnue") : s.sourcePrinter, I18n.t("Imprimante source")});
        facts.add(new String[]{"🎨", String.valueOf(s.filaments.size()), s.filaments.size() > 1 ? I18n.t("couleurs") : I18n.t("couleur")});
        if (!s.layerHeight.isEmpty()) {
            facts.add(new String[]{"📏", s.layerHeight + " mm", I18n.t("couche")});
        }
        if (s.plateCount > 1) {
            facts.add(new String[]{"🗂️", String.valueOf(s.plateCount), I18n.t("plaques")});
        }
        if (s.boundsWidthMm > 0 || s.boundsDepthMm > 0) {
            facts.add(new String[]{"📐", Math.round(s.boundsWidthMm) + " × " + Math.round(s.boundsDepthMm) + " mm",
                    s.outOfBed ? I18n.t("dépasse le plateau !") : I18n.t("sur le plateau")});
        }
        if (!s.infill.isEmpty()) {
            facts.add(new String[]{"🧱", s.infill, I18n.t("remplissage")});
        }
        model.addView(factGrid(facts), topMargin(matchWrap(), 10));
        if (!s.hasAuthorProfile) {
            model.addView(banner("ℹ️", I18n.t("Pas de profil auteur : réglages U1 génériques."), COLOR_MUTED), topMargin(matchWrap(), 8));
        }
        if (s.outOfBed) {
            model.addView(banner("⚠️", I18n.t("La pièce dépasse le plateau 270 × 270 mm de la U1."), COLOR_AMBER), topMargin(matchWrap(), 8));
        }
        model.addView(detailsToggle(s), topMargin(matchWrap(), 6));
        detailBox.addView(model);

        // ---- Couleurs → têtes, bobines de toutes les MMU
        if (!s.filaments.isEmpty()) {
            detailBox.addView(modelAssignmentBlock(alreadyConverted));
        }
        Button next = bigPrimaryButton(I18n.t("Continuer"));
        next.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                wizardStep = 2;
                renderDetail();
            }
        });
        detailBox.addView(next, topMargin(matchWrap(), 14));
    }

    /** Étape 2 : options de lancement, puis conversion et tranchage d'un seul bouton. */
    private void renderConversionStep(final boolean alreadyConverted, final boolean isStl) {
        detailBox.addView(backLink(I18n.t("Bobines"), 1));
        detailBox.addView(chosenSpoolsCard(), topMargin(matchWrap(), 8));
        detailBox.addView(printOptionsCard(), topMargin(matchWrap(), 10));
        LinearLayout slice = card();
        slice.addView(cardHeader("🔪", I18n.t("Conversion"),
                alreadyConverted || isStl ? I18n.t("Déjà prêt pour la U1 : il reste à trancher")
                        : I18n.t("Conversion pour la U1 puis tranchage sur le téléphone"), false));
        if (sliceOverrides == null) {
            sliceOverrides = SlicerLogic.defaultsFromSummary(selectedSummary);
        }
        View settings = sliceSettingsRow();
        slice.addView(settings);
        sliceHereButton = bigPrimaryButton(alreadyConverted || isStl
                ? I18n.t("Trancher") : I18n.t("Convertir"));
        sliceHereButton.setEnabled(!SlicerEngine.isSlicing() && !busy);
        sliceHereButton.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                if (alreadyConverted || isStl) {
                    sliceHere();
                } else {
                    convertSelected();
                }
            }
        });
        slice.addView(sliceHereButton, topMargin(matchWrap(), 12));
        sliceProgressBar = new ProgressBar(getContext(), null, android.R.attr.progressBarStyleHorizontal);
        sliceProgressBar.setMax(100);
        sliceProgressBar.setProgress(0);
        sliceProgressBar.setVisibility(SlicerEngine.isSlicing() ? View.VISIBLE : View.GONE);
        slice.addView(sliceProgressBar, topMargin(matchWrap(), 10));
        sliceProgressText = muted("");
        slice.addView(sliceProgressText);
        sliceCancelButton = secondaryButton(I18n.t("Annuler le tranchage"));
        sliceCancelButton.setVisibility(SlicerEngine.isSlicing() ? View.VISIBLE : View.GONE);
        sliceCancelButton.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                SlicerEngine.cancel();
                setStatus(I18n.t("Annulation du tranchage…"));
            }
        });
        slice.addView(sliceCancelButton, topMargin(matchWrap(), 8));
        if (alreadyConverted) {
            Button reconvert = smallButton("↻ " + I18n.t("Reconvertir pour la U1"));
            reconvert.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) { convertSelected(); }
            });
            slice.addView(reconvert, topMargin(matchWrap(), 8));
        }
        if (!SlicerEngine.isAvailable()) {
            slice.addView(banner("⚠️", I18n.t("Le moteur embarqué ne démarre pas sur ce téléphone (arm64 requis). Utilise le slicer externe ci-dessous."), COLOR_AMBER), topMargin(matchWrap(), 8));
        }
        final LinearLayout more = new LinearLayout(getContext());
        more.setOrientation(LinearLayout.VERTICAL);
        more.setVisibility(View.GONE);
        final TextView moreToggle = linkText("⋯ " + I18n.t("Autres options"));
        moreToggle.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                more.setVisibility(more.getVisibility() == View.VISIBLE ? View.GONE : View.VISIBLE);
            }
        });
        slice.addView(moreToggle, topMargin(matchWrap(), 10));
        Button external = secondaryButton(I18n.t("Trancher avec le slicer externe (repli)"));
        external.setEnabled(alreadyConverted || isStl);
        external.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { sendToSlicer(); }
        });
        more.addView(external, topMargin(matchWrap(), 6));
        Button importGcode = secondaryButton(I18n.t("Importer le G-code tranché (.gcode)"));
        importGcode.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                if (listener != null) {
                    listener.onImportFile(true);
                }
            }
        });
        more.addView(importGcode, topMargin(matchWrap(), 8));
        if (!lastSliceDiagnostic.isEmpty()) {
            Button diagnostic = secondaryButton(I18n.t("Copier le diagnostic du dernier tranchage"));
            diagnostic.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) {
                    ClipboardManager clipboard = (ClipboardManager)
                            getContext().getSystemService(Context.CLIPBOARD_SERVICE);
                    if (clipboard != null) {
                        clipboard.setPrimaryClip(ClipData.newPlainText(
                                I18n.t("Diagnostic slicer"), lastSliceDiagnostic));
                        Toast.makeText(getContext(),
                                I18n.t("Diagnostic copié : colle-le dans ton message si ça bloque."),
                                Toast.LENGTH_LONG).show();
                    }
                }
            });
            more.addView(diagnostic, topMargin(matchWrap(), 8));
        }
        slice.addView(more);
        detailBox.addView(slice, topMargin(matchWrap(), 10));
    }

    // ------------------------------------------- Parcours Imprimer en 3 étapes

    /** Trois barres : 1 Bobines, 2 Conversion, 3 Envoi. */
    private View wizardStepper(int step) {
        LinearLayout row = new LinearLayout(getContext());
        row.setOrientation(LinearLayout.HORIZONTAL);
        row.setPadding(0, dp(4), 0, dp(10));
        String[] labels = {I18n.t("Bobines"), I18n.t("Conversion"), I18n.t("Envoi")};
        for (int i = 0; i < 3; i++) {
            LinearLayout col = new LinearLayout(getContext());
            col.setOrientation(LinearLayout.VERTICAL);
            View bar = new View(getContext());
            GradientDrawable bg = new GradientDrawable();
            bg.setCornerRadius(dp(2));
            bg.setColor(i < step ? COLOR_ORANGE : Color.rgb(53, 56, 61));
            bar.setBackground(bg);
            col.addView(bar, new LinearLayout.LayoutParams(LayoutParams.MATCH_PARENT, dp(4)));
            TextView label = new TextView(getContext());
            label.setText((i + 1) + "  " + labels[i]);
            label.setTextSize(12);
            label.setPadding(0, dp(6), 0, 0);
            boolean current = i == step - 1;
            label.setTextColor(current ? COLOR_ORANGE : COLOR_MUTED);
            label.setTypeface(current ? Typeface.DEFAULT_BOLD : Typeface.DEFAULT);
            col.addView(label);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f);
            if (i > 0) {
                lp.leftMargin = dp(6);
            }
            row.addView(col, lp);
        }
        return row;
    }

    private TextView backLink(String label, final int toStep) {
        TextView back = linkText("‹ " + label);
        back.setPadding(0, dp(4), 0, dp(4));
        back.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                wizardStep = toStep;
                renderDetail();
            }
        });
        return back;
    }

    /** Rappel compact des couleurs choisies à l'étape 1. */
    private View chosenSpoolsCard() {
        LinearLayout c = card();
        LinearLayout row = new LinearLayout(getContext());
        row.setGravity(Gravity.CENTER_VERTICAL);
        int count = selectedSummary == null ? 0 : selectedSummary.filaments.size();
        StringBuilder heads = new StringBuilder();
        for (int i = 0; i < count && i < 8; i++) {
            View dot = new View(getContext());
            GradientDrawable bg = new GradientDrawable();
            bg.setShape(GradientDrawable.OVAL);
            bg.setColor(parseColor(selectedSummary.filaments.get(i).color));
            bg.setStroke(dp(2), COLOR_CARD);
            dot.setBackground(bg);
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(dp(22), dp(22));
            lp.rightMargin = -dp(6);
            row.addView(dot, lp);
            int head = filamentToHead != null && i < filamentToHead.length ? filamentToHead[i] : i % 4;
            if (heads.indexOf("T" + (head + 1)) < 0) {
                heads.append(heads.length() > 0 ? " · " : "").append("T").append(head + 1);
            }
        }
        LinearLayout texts = new LinearLayout(getContext());
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setPadding(dp(16), 0, 0, 0);
        TextView title = sectionTitle(count + " " + (count > 1 ? I18n.t("couleurs choisies") : I18n.t("couleur choisie")));
        title.setTextSize(14);
        texts.addView(title);
        TextView sub = muted(heads.toString());
        sub.setTextSize(12);
        texts.addView(sub);
        row.addView(texts, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        c.addView(row);
        return c;
    }

    /** Options de lancement (comme Bridge) : interrupteurs, gardés d'une fois sur l'autre. */
    private View printOptionsCard() {
        LinearLayout c = card();
        TextView head = muted(I18n.t("OPTIONS"));
        head.setTextSize(12);
        head.setTypeface(Typeface.DEFAULT_BOLD);
        c.addView(head);
        c.addView(optionRow(PrintPrefs.KEY_BED, I18n.t("Calibration du plateau"), I18n.t("Maillage avant de lancer")));
        c.addView(optionRow(PrintPrefs.KEY_FLOW, I18n.t("Calibration du flux (PA)"), I18n.t("Sur chaque tête chargée")));
        c.addView(optionRow(PrintPrefs.KEY_CAM, I18n.t("Time-lapse de la U1"), I18n.t("Vidéo de la caméra de la U1")));
        return c;
    }

    private View optionRow(final String key, String title, String subtitle) {
        LinearLayout row = new LinearLayout(getContext());
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.setMinimumHeight(dp(56));
        row.setPadding(0, dp(6), 0, dp(6));
        LinearLayout texts = new LinearLayout(getContext());
        texts.setOrientation(LinearLayout.VERTICAL);
        TextView t = new TextView(getContext());
        t.setText(title);
        t.setTextColor(COLOR_TEXT);
        t.setTextSize(15);
        texts.addView(t);
        TextView sub = muted(subtitle);
        sub.setTextSize(12);
        texts.addView(sub);
        row.addView(texts, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        final Switch sw = new Switch(getContext());
        sw.setChecked(PrintPrefs.get(getContext(), key));
        sw.setContentDescription(title);
        sw.setOnCheckedChangeListener(new CompoundButton.OnCheckedChangeListener() {
            @Override public void onCheckedChanged(CompoundButton b, boolean checked) {
                PrintPrefs.set(getContext(), key, checked);
            }
        });
        row.addView(sw);
        row.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { sw.toggle(); }
        });
        return row;
    }

    private Button bigPrimaryButton(String text) {
        Button b = primaryButton(text);
        b.setTextSize(16);
        b.setMinHeight(dp(56));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(COLOR_ORANGE);
        bg.setCornerRadius(dp(16));
        b.setBackground(bg);
        return b;
    }

    // ------------------------------------------- Briques visuelles (style Bridge)

    private static final int COLOR_AMBER = Color.rgb(240, 167, 60);

    /** En-tête de carte : pastille emoji, titre, sous-titre (vert si prêt). */
    private View cardHeader(String emoji, String title, String subtitle, boolean ready) {
        LinearLayout row = new LinearLayout(getContext());
        row.setGravity(Gravity.CENTER_VERTICAL);
        TextView icon = new TextView(getContext());
        icon.setText(emoji);
        icon.setTextSize(20);
        icon.setGravity(Gravity.CENTER);
        GradientDrawable ib = new GradientDrawable();
        ib.setColor(Color.argb(40, 34, 179, 165));
        ib.setCornerRadius(dp(12));
        icon.setBackground(ib);
        row.addView(icon, new LinearLayout.LayoutParams(dp(42), dp(42)));
        LinearLayout texts = new LinearLayout(getContext());
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setPadding(dp(12), 0, 0, 0);
        TextView t = new TextView(getContext());
        t.setText(title);
        t.setTextColor(COLOR_TEXT);
        t.setTextSize(16);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setSingleLine(true);
        t.setEllipsize(android.text.TextUtils.TruncateAt.MIDDLE);
        texts.addView(t);
        TextView st = new TextView(getContext());
        st.setText((ready ? "✓ " : "") + subtitle);
        st.setTextColor(ready ? COLOR_ORANGE : COLOR_MUTED);
        st.setTextSize(12);
        texts.addView(st);
        row.addView(texts, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        return row;
    }

    /** Grille de petites tuiles « emoji + valeur + légende », 2 par ligne. */
    private View factGrid(List<String[]> facts) {
        LinearLayout grid = new LinearLayout(getContext());
        grid.setOrientation(LinearLayout.VERTICAL);
        LinearLayout row = null;
        for (int i = 0; i < facts.size(); i++) {
            if (i % 2 == 0) {
                row = new LinearLayout(getContext());
                LinearLayout.LayoutParams rp = matchWrap();
                if (i > 0) {
                    rp.topMargin = dp(8);
                }
                grid.addView(row, rp);
            }
            String[] f = facts.get(i);
            LinearLayout tile = new LinearLayout(getContext());
            tile.setGravity(Gravity.CENTER_VERTICAL);
            tile.setPadding(dp(10), dp(8), dp(10), dp(8));
            GradientDrawable tb = new GradientDrawable();
            tb.setColor(Color.rgb(38, 40, 44));
            tb.setCornerRadius(dp(12));
            tile.setBackground(tb);
            TextView e = new TextView(getContext());
            e.setText(f[0]);
            e.setTextSize(16);
            tile.addView(e);
            LinearLayout tx = new LinearLayout(getContext());
            tx.setOrientation(LinearLayout.VERTICAL);
            tx.setPadding(dp(8), 0, 0, 0);
            TextView v = new TextView(getContext());
            v.setText(f[1]);
            v.setTextColor(COLOR_TEXT);
            v.setTextSize(13);
            v.setTypeface(Typeface.DEFAULT_BOLD);
            v.setSingleLine(true);
            v.setEllipsize(android.text.TextUtils.TruncateAt.END);
            tx.addView(v);
            TextView l = new TextView(getContext());
            l.setText(f[2]);
            l.setTextColor(COLOR_MUTED);
            l.setTextSize(11);
            l.setSingleLine(true);
            tx.addView(l);
            tile.addView(tx, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f);
            if (i % 2 == 1) {
                lp.leftMargin = dp(8);
            }
            row.addView(tile, lp);
        }
        if (facts.size() % 2 == 1 && row != null) {
            LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, 1, 1f);
            lp.leftMargin = dp(8);
            row.addView(new View(getContext()), lp);
        }
        return grid;
    }

    /** Petit bandeau coloré, une ou deux lignes. */
    private View banner(String emoji, String text, int color) {
        LinearLayout b = new LinearLayout(getContext());
        b.setPadding(dp(10), dp(8), dp(10), dp(8));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.argb(34, Color.red(color), Color.green(color), Color.blue(color)));
        bg.setCornerRadius(dp(10));
        b.setBackground(bg);
        TextView e = new TextView(getContext());
        e.setText(emoji);
        e.setTextSize(13);
        b.addView(e);
        TextView t = new TextView(getContext());
        t.setText(text);
        t.setTextColor(color == COLOR_MUTED ? COLOR_MUTED : color);
        t.setTextSize(12);
        t.setPadding(dp(8), 0, 0, 0);
        b.addView(t, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        return b;
    }

    private TextView linkText(String text) {
        TextView t = new TextView(getContext());
        t.setText(text);
        t.setTextColor(COLOR_ORANGE);
        t.setTextSize(13);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setPadding(0, dp(6), 0, dp(6));
        return t;
    }

    /** « Détails de la conversion » : repliés par défaut. */
    private View detailsToggle(final ThreeMfConverter.Summary s) {
        LinearLayout box = new LinearLayout(getContext());
        box.setOrientation(LinearLayout.VERTICAL);
        final TextView toggle = linkText("▸ " + I18n.t("Détails de la conversion"));
        final LinearLayout body = new LinearLayout(getContext());
        body.setOrientation(LinearLayout.VERTICAL);
        body.setVisibility(View.GONE);
        StringBuilder head = new StringBuilder();
        if (!s.processName.isEmpty()) {
            head.append(I18n.t("Profil : ")).append(s.processName);
        }
        if (!s.wallLoops.isEmpty()) {
            head.append(head.length() > 0 ? "\n" : "").append(I18n.t("Parois : ")).append(s.wallLoops);
        }
        if (!s.supports.isEmpty()) {
            head.append(head.length() > 0 ? "\n" : "").append(I18n.t("Supports : ")).append(s.supports);
        }
        if (!s.speeds.isEmpty()) {
            head.append(head.length() > 0 ? "\n" : "").append(I18n.t("Vitesses : ")).append(s.speeds);
        }
        if (head.length() > 0) {
            TextView h = muted(head.toString());
            h.setTextSize(12);
            body.addView(h);
        }
        addList(body, "✓ " + I18n.t("Gardé"), s.kept, COLOR_ORANGE);
        addList(body, "↺ " + I18n.t("Adapté"), s.adapted, COLOR_MUTED);
        addList(body, "⚠ " + I18n.t("Avertissements"), s.warnings, COLOR_AMBER);
        toggle.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                boolean open = body.getVisibility() != View.VISIBLE;
                body.setVisibility(open ? View.VISIBLE : View.GONE);
                toggle.setText((open ? "▾ " : "▸ ") + I18n.t("Détails de la conversion"));
            }
        });
        box.addView(toggle);
        box.addView(body);
        return box;
    }

    private void addList(LinearLayout body, String title, List<String> lines, int color) {
        if (lines == null || lines.isEmpty()) {
            return;
        }
        TextView t = new TextView(getContext());
        t.setText(title);
        t.setTextColor(color);
        t.setTextSize(12);
        t.setTypeface(Typeface.DEFAULT_BOLD);
        t.setPadding(0, dp(8), 0, dp(2));
        body.addView(t);
        for (String l : lines) {
            TextView v = muted("• " + l);
            v.setTextSize(12);
            body.addView(v);
        }
    }

    /** ① Convertir — ② Trancher, avec l'étape faite cochée. */
    private View stepper(boolean converted, boolean sliced) {
        LinearLayout row = new LinearLayout(getContext());
        row.setGravity(Gravity.CENTER_VERTICAL);
        row.addView(stepPill(converted ? "✓ " + I18n.t("Converti") : "① " + I18n.t("Convertir"), converted, !converted));
        View line = new View(getContext());
        line.setBackgroundColor(COLOR_BORDER);
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, dp(2), 1f);
        lp.leftMargin = dp(6);
        lp.rightMargin = dp(6);
        row.addView(line, lp);
        row.addView(stepPill(sliced ? "✓ " + I18n.t("Tranché") : "② " + I18n.t("Trancher"), sliced, converted && !sliced));
        return row;
    }

    private TextView stepPill(String text, boolean done, boolean current) {
        TextView p = new TextView(getContext());
        p.setText(text);
        p.setTextSize(12);
        p.setTypeface(Typeface.DEFAULT_BOLD);
        p.setPadding(dp(12), dp(6), dp(12), dp(6));
        GradientDrawable bg = new GradientDrawable();
        bg.setCornerRadius(dp(14));
        if (done) {
            bg.setColor(Color.argb(50, 34, 179, 165));
            p.setTextColor(COLOR_ORANGE);
        } else if (current) {
            bg.setColor(COLOR_ORANGE);
            p.setTextColor(Color.BLACK);
        } else {
            bg.setColor(Color.rgb(38, 40, 44));
            p.setTextColor(COLOR_MUTED);
        }
        p.setBackground(bg);
        return p;
    }

    /** Pastille d'état courte (✓ OK, ⚠ matière, ✗ vide…). */
    private TextView statusPill(String text, int color) {
        TextView p = new TextView(getContext());
        p.setText(text);
        p.setTextSize(11);
        p.setTypeface(Typeface.DEFAULT_BOLD);
        p.setTextColor(color);
        p.setPadding(dp(8), dp(2), dp(8), dp(2));
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.argb(38, Color.red(color), Color.green(color), Color.blue(color)));
        bg.setCornerRadius(dp(10));
        p.setBackground(bg);
        return p;
    }

    /** Réglages essentiels, hérités de l’auteur, modifiables au toucher. */
    private View sliceSettingsRow() {
        LinearLayout box = new LinearLayout(getContext());
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(0, dp(10), 0, 0);
        final float[] layers = {0.08f, 0.12f, 0.16f, 0.2f, 0.24f, 0.28f};
        final Button layer = smallButton(layerLabel());
        layer.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                int index = 3;
                for (int i = 0; i < layers.length; i++) {
                    if (Math.abs(sliceOverrides.layerHeight - layers[i])
                            < 0.001f) {
                        index = i;
                    }
                }
                sliceOverrides.layerHeight =
                        layers[(index + 1) % layers.length];
                layer.setText(layerLabel());
            }
        });
        final int[] infills = {0, 10, 15, 20, 30, 50, 80, 100};
        final Button infill = smallButton(infillLabel());
        infill.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                int index = 2;
                for (int i = 0; i < infills.length; i++) {
                    if (sliceOverrides.infillPercent == infills[i]) {
                        index = i;
                    }
                }
                sliceOverrides.infillPercent =
                        infills[(index + 1) % infills.length];
                infill.setText(infillLabel());
            }
        });
        final Button walls = smallButton(wallsLabel());
        walls.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                int current = sliceOverrides.wallLoops > 0
                        ? sliceOverrides.wallLoops : 2;
                sliceOverrides.wallLoops = current >= 6 ? 1 : current + 1;
                walls.setText(wallsLabel());
            }
        });
        final Button supports = smallButton(supportsLabel());
        supports.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                sliceOverrides.supports =
                        sliceOverrides.supports == 1 ? 0 : 1;
                supports.setText(supportsLabel());
            }
        });
        LinearLayout row1 = new LinearLayout(getContext());
        row1.setOrientation(LinearLayout.HORIZONTAL);
        row1.addView(layer, new LinearLayout.LayoutParams(
                0, LayoutParams.WRAP_CONTENT, 1f));
        LinearLayout.LayoutParams infillParams = new LinearLayout.LayoutParams(
                0, LayoutParams.WRAP_CONTENT, 1f);
        infillParams.leftMargin = dp(8);
        row1.addView(infill, infillParams);
        box.addView(row1);
        LinearLayout row2 = new LinearLayout(getContext());
        row2.setOrientation(LinearLayout.HORIZONTAL);
        row2.setPadding(0, dp(8), 0, 0);
        row2.addView(walls, new LinearLayout.LayoutParams(
                0, LayoutParams.WRAP_CONTENT, 1f));
        LinearLayout.LayoutParams supportsParams =
                new LinearLayout.LayoutParams(
                        0, LayoutParams.WRAP_CONTENT, 1f);
        supportsParams.leftMargin = dp(8);
        row2.addView(supports, supportsParams);
        box.addView(row2);
        return box;
    }

    private String layerLabel() {
        return sliceOverrides.layerHeight > 0
                ? I18n.t("Couche ") + String.format(Locale.ROOT, "%.2f",
                        sliceOverrides.layerHeight) + " mm"
                : I18n.t("Couche : auteur");
    }

    private String infillLabel() {
        return sliceOverrides.infillPercent >= 0
                ? I18n.t("Remplissage ") + sliceOverrides.infillPercent + " %"
                : I18n.t("Remplissage : auteur");
    }

    private String wallsLabel() {
        return sliceOverrides.wallLoops > 0
                ? I18n.t("Parois ") + sliceOverrides.wallLoops
                : I18n.t("Parois : auteur");
    }

    private String supportsLabel() {
        return sliceOverrides.supports == 1 ? I18n.t("Supports : oui")
                : sliceOverrides.supports == 0 ? I18n.t("Supports : non")
                : I18n.t("Supports : auteur");
    }

    private ThreeMfConverter.Summary stlSummary() {
        ThreeMfConverter.Summary summary = new ThreeMfConverter.Summary();
        summary.ok = true;
        summary.sourcePrinter = I18n.t("Fichier STL");
        summary.processName = "0.20mm Standard @Snapmaker U1";
        ThreeMfConverter.Filament filament = new ThreeMfConverter.Filament();
        filament.index = 1;
        filament.color = "#FFFFFF";
        filament.type = "PLA";
        filament.nozzleTemp = "220";
        filament.bedTemp = "60";
        summary.filaments.add(filament);
        summary.layerHeight = "0.2";
        summary.wallLoops = "2";
        summary.infill = "15%";
        summary.supports = "non";
        return summary;
    }

    /** Tranchage embarqué, en arrière-plan, avec progression. */
    private void sliceHere() {
        if (selected == null || SlicerEngine.isSlicing()) {
            return;
        }
        final File model = selected;
        final ThreeMfConverter.Summary summary = selectedSummary;
        final boolean isStl = model.getName().toLowerCase(Locale.ROOT)
                .endsWith(".stl");
        final boolean converted = model.getName()
                .toLowerCase(Locale.ROOT).endsWith("-u1.3mf");
        // STL : géométrie sur T1, pas de choix de tête. Modèle
        // converti avec têtes modifiées : reconversion d'abord
        // (l'affectation géométrique vit dans le .3mf), puis
        // tranchage en identité. Jamais de températures déplacées
        // sans la géométrie.
        final boolean reconvertFirst = converted && summary != null
                && ColorAssignmentLogic.mappingChanged(
                        ColorAssignmentLogic.identityMapping(
                                summary.filaments.size()),
                        filamentToHead);
        final int[] mapping = isStl
                ? ColorAssignmentLogic.identityMapping(1)
                : filamentToHead == null ? null : filamentToHead.clone();
        final SlicerLogic.Overrides overrides = sliceOverrides;
        if (sliceHereButton != null) {
            sliceHereButton.setEnabled(false);
        }
        if (sliceProgressBar != null) {
            sliceProgressBar.setVisibility(View.VISIBLE);
            sliceProgressBar.setProgress(0);
        }
        if (sliceCancelButton != null) {
            sliceCancelButton.setVisibility(View.VISIBLE);
        }
        setStatus(I18n.t("Tranchage dans l’application… laisse l’application ouverte, ça peut prendre un moment selon le modèle."));
        network.execute(new Runnable() {
            @Override public void run() {
                ThreeMfConverter.Summary sliceSummary = summary;
                int[] sliceMapping = mapping;
                String reconvertError = null;
                if (reconvertFirst) {
                    try {
                        ThreeMfConverter.Result result =
                                ThreeMfConverter.convert(model, model,
                                        mapping);
                        if (!result.ok) {
                            reconvertError = I18n.t("Reconversion avec les nouvelles têtes impossible : ")
                                    + result.error;
                        } else {
                            sliceSummary = result.summary;
                            sliceMapping = ColorAssignmentLogic
                                    .identityMapping(
                                            sliceSummary.filaments.size());
                            // Resynchroniser l'écran : le fichier
                            // porte maintenant ces têtes, un second
                            // tranchage ne doit pas ré-appliquer
                            // le mapping.
                            final ThreeMfConverter.Summary synced =
                                    sliceSummary;
                            mainHandler.post(new Runnable() {
                                @Override public void run() {
                                    if (selected != null && model
                                            .getAbsolutePath().equals(
                                                    selected
                                                            .getAbsolutePath())) {
                                        selectedSummary = synced;
                                        filamentToHead = ColorAssignmentLogic
                                                .identityMapping(synced
                                                        .filaments.size());
                                    }
                                }
                            });
                        }
                    } catch (Exception e) {
                        reconvertError = I18n.t("Reconversion avec les nouvelles têtes impossible : ")
                                + e.getMessage();
                    }
                }
                if (reconvertError != null) {
                    final String error = reconvertError;
                    mainHandler.post(new Runnable() {
                        @Override public void run() {
                            setStatus(error);
                            renderDetailKeepingScroll();
                        }
                    });
                    return;
                }
                final SlicerEngine.Outcome outcome = SlicerEngine.slice(
                        getContext(), model, sliceSummary, sliceMapping,
                        overrides,
                        new SlicerEngine.Progress() {
                            @Override public void onProgress(
                                    final int percentage,
                                    final String stage) {
                                mainHandler.post(new Runnable() {
                                    @Override public void run() {
                                        if (sliceProgressBar != null) {
                                            sliceProgressBar.setProgress(
                                                    percentage);
                                        }
                                        if (sliceProgressText != null) {
                                            sliceProgressText.setText(
                                                    percentage + " % · "
                                                            + stage);
                                        }
                                    }
                                });
                            }
                        });
                mainHandler.post(new Runnable() {
                    @Override public void run() {
                        lastSliceDiagnostic = outcome.diagnostic;
                        if (sliceProgressBar != null) {
                            sliceProgressBar.setVisibility(View.GONE);
                        }
                        if (sliceCancelButton != null) {
                            sliceCancelButton.setVisibility(View.GONE);
                        }
                        if (outcome.ok && outcome.gcodeFile != null) {
                            StringBuilder message = new StringBuilder(
                                    I18n.t("Tranché ici : "))
                                    .append(outcome.gcodeFile.getName());
                            String duration = SlicerLogic.formatDuration(
                                    outcome.estimatedTimeSeconds);
                            if (!duration.isEmpty()) {
                                message.append(I18n.t(" · environ "))
                                        .append(duration);
                            }
                            if (outcome.estimatedFilamentGrams > 0) {
                                message.append(" · ")
                                        .append(String.format(Locale.ROOT,
                                                "%.0f g",
                                                outcome
                                                        .estimatedFilamentGrams));
                            }
                            if (!outcome.filamentPerHead.isEmpty()) {
                                message.append(" (")
                                        .append(outcome.filamentPerHead)
                                        .append(")");
                            }
                            if (outcome.totalLayers > 0) {
                                message.append(" · ")
                                        .append(outcome.totalLayers)
                                        .append(I18n.t(" couches"));
                            }
                            message.append(I18n.t(". Vérifie, puis envoie à l’imprimante ci-dessous."));
                            setStatus(message.toString());
                            keepWizardStep = true;
                            wizardStep = 3;
                            refreshLibrary(outcome.gcodeFile);
                        } else {
                            setStatus(outcome.error);
                            renderDetail();
                        }
                    }
                });
            }
        });
    }

    // ------------------------------------- Affectation des couleurs

    private interface HeadChangeListener {
        void onHead(int newHead);
    }

    /** Bobine réelle de chaque tête, d'après l'état MultiACE lu. */
    private ColorAssignmentLogic.HeadSpool[] headSpools() {
        AceStateParser.State state = aceStateJson == null
                ? null : AceStateParser.parse(aceStateJson);
        return ColorAssignmentLogic.resolveHeads(state);
    }

    private void renderDetailKeepingScroll() {
        final int scrollY = getScrollY();
        if (previewSeek != null) {
            previewLayerIndex = previewSeek.getProgress();
        }
        renderDetail();
        post(new Runnable() {
            @Override public void run() {
                scrollTo(0, scrollY);
            }
        });
    }

    /**
     * Carte « Couleurs → têtes » du modèle (une seule fois) : pour chaque
     * couleur, pastille, nom, matière, la tête choisie (T1-T4 au toucher)
     * et la bobine réelle de cette tête, avec une pastille d'état courte.
     */
    private View modelAssignmentBlock(boolean converted) {
        LinearLayout box = card();
        final boolean isStl = selected.getName().toLowerCase(Locale.ROOT).endsWith(".stl");
        int n = selectedSummary.filaments.size();
        box.addView(cardHeader("🎨", I18n.t("Couleurs → têtes"),
                isStl ? I18n.t("STL : une couleur, sur T1")
                        : n > 4 ? n + I18n.t(" couleurs pour 4 têtes : choisis la tête de chaque couleur")
                        : I18n.t("Touche T1 à T4 pour choisir la tête"), false));
        ColorAssignmentLogic.HeadSpool[] heads = headSpools();
        List<AceStateParser.Slot> spools = occupiedSpools();
        for (int i = 0; i < n; i++) {
            final int index = i;
            ThreeMfConverter.Filament filament = selectedSummary.filaments.get(i);
            int head = filamentToHead != null && index < filamentToHead.length
                    ? filamentToHead[index] : Math.min(index, 3);
            String proposed = ColorAssignmentLogic.warningFor(filament.type, heads[head])
                    == ColorAssignmentLogic.Warning.OK ? "" : proposedSpool(filament, spools);
            String colorName = BridgeColors.name(filament.color);
            String title = (index + 1) + " · " + (colorName.isEmpty() ? I18n.t("Couleur") : colorName);
            String sub = (filament.type.isEmpty() ? "PLA" : filament.type)
                    + (filament.nozzleTemp.isEmpty() ? "" : " · " + filament.nozzleTemp + " °C");
            box.addView(assignmentRow(title + "\n" + sub, filament.color,
                    filament.type, head, heads[head], !isStl, proposed,
                    new HeadChangeListener() {
                        @Override public void onHead(int newHead) {
                            filamentToHead[index] = newHead;
                            renderDetailKeepingScroll();
                        }
                    }), topMargin(matchWrap(), 10));
        }
        if (n > 4) {
            box.addView(banner("🔀", I18n.t("Le téléphone tranche 4 têtes au plus : les couleurs qui partagent une tête seront imprimées avec la même bobine."), COLOR_AMBER), topMargin(matchWrap(), 10));
        } else if (ColorAssignmentLogic.duplicateHeadAmongFirstFour(filamentToHead)) {
            box.addView(banner("🔀", I18n.t("Deux couleurs partent sur la même tête : une seule bobine les imprimera."), COLOR_AMBER), topMargin(matchWrap(), 10));
        }
        if (converted && ColorAssignmentLogic.mappingChanged(
                ColorAssignmentLogic.identityMapping(n), filamentToHead)) {
            box.addView(banner("↻", I18n.t("Têtes changées : « Trancher ici » reconvertit d'abord le modèle."), COLOR_ORANGE), topMargin(matchWrap(), 8));
        }
        LinearLayout.LayoutParams lp = matchWrap();
        lp.topMargin = dp(10);
        box.setLayoutParams(lp);
        return box;
    }

    /** Filaments du G-code tranché : têtes figées = identité. */
    private void initGcodeAssignment(MakerWorldLogic.GcodeSummary gcode,
                                     GcodePreviewLogic.Preview preview) {
        int count = gcode == null ? 0 : gcode.filamentCount;
        if (preview != null) {
            count = Math.max(count, preview.filamentColors.size());
            count = Math.max(count, preview.filamentTypes.size());
            for (int i = 0; i < Math.min(4, preview.toolsUsed.length);
                    i++) {
                if (preview.toolsUsed[i]) {
                    count = Math.max(count, i + 1);
                }
            }
        }
        count = Math.min(ColorAssignmentLogic.HEAD_COUNT, count);
        gcodeWantedHeads = ColorAssignmentLogic.identityMapping(count);
        if (mapTableAllowed() && preview != null && !preview.filamentColors.isEmpty()) {
            int[] proposal = ColorAssignmentLogic.proposeHeads(
                    preview.filamentColors, preview.filamentTypes, headSpools());
            for (int i = 0; i < count && i < proposal.length; i++) {
                gcodeWantedHeads[i] = proposal[i];
            }
        }
        gcodeUsedSlots = new boolean[count];
        for (int i = 0; i < count; i++) {
            gcodeUsedSlots[i] = preview == null
                    || i >= preview.toolsUsed.length
                    || preview.toolsUsed[i]
                    || !anyToolUsed(preview);
        }
    }

    private boolean anyToolUsed(GcodePreviewLogic.Preview preview) {
        for (boolean used : preview.toolsUsed) {
            if (used) {
                return true;
            }
        }
        return false;
    }

    /**
     * Sans multiACE, la U1 sait appliquer une autre tête au lancement
     * (MAP_TABLE, comme Snapmaker Orca) : pas besoin de re-trancher.
     * Avec multiACE, c'est son Preflight qui décide.
     */
    private boolean mapTableAllowed() {
        if (aceStateJson == null) {
            return true;
        }
        try {
            return AceStateParser.parse(aceStateJson).aces.isEmpty();
        } catch (Exception e) {
            return false;
        }
    }

    /** Vrai si l'affectation voulue diffère du G-code tranché. */
    private boolean gcodeAssignmentChanged() {
        return gcodeWantedHeads != null && ColorAssignmentLogic
                .mappingChanged(ColorAssignmentLogic.identityMapping(
                        gcodeWantedHeads.length), gcodeWantedHeads);
    }

    /**
     * Bloc affectation du projet déjà tranché, comme l'application
     * officielle : chaque filament du G-code → tête T1-T4 → bobine
     * ACE réelle. Un changement après tranchage n'est jamais
     * appliqué en réécrivant le G-code (macros et températures par
     * extrudeur) : il impose de re-trancher, et l'envoi est bloqué
     * en attendant.
     */
    private View gcodeAssignmentBlock() {
        LinearLayout box = new LinearLayout(getContext());
        box.setOrientation(LinearLayout.VERTICAL);
        TextView title = sectionTitle(I18n.t("Couleurs avant impression"));
        title.setPadding(0, dp(12), 0, dp(2));
        box.addView(title);
        if (gcodeWantedHeads == null || gcodeWantedHeads.length == 0) {
            box.addView(muted(I18n.t("Filaments du G-code non lisibles : vérifie les bobines sur les têtes avant d'imprimer.")));
            return box;
        }
        box.addView(muted(I18n.t("Touche T1 à T4 pour choisir la tête")));
        ColorAssignmentLogic.HeadSpool[] heads = headSpools();
        for (int i = 0; i < gcodeWantedHeads.length; i++) {
            if (gcodeUsedSlots != null && i < gcodeUsedSlots.length
                    && !gcodeUsedSlots[i]) {
                continue;
            }
            final int slot = i;
            String color = selectedPreview != null
                    && slot < selectedPreview.filamentColors.size()
                    ? selectedPreview.filamentColors.get(slot) : "";
            String type = selectedPreview != null
                    && slot < selectedPreview.filamentTypes.size()
                    ? selectedPreview.filamentTypes.get(slot) : "";
            String cname = BridgeColors.name(color);
            StringBuilder label = new StringBuilder().append(slot + 1).append(" · ")
                    .append(cname.isEmpty() ? I18n.t("Filament") : cname)
                    .append("\n").append(type.isEmpty() ? "?" : type)
                    .append(I18n.t(" · tranché pour T")).append(slot + 1);
            int head = gcodeWantedHeads[slot];
            box.addView(assignmentRow(label.toString(), color, type,
                    head, heads[head], true, "",
                    new HeadChangeListener() {
                        @Override public void onHead(int newHead) {
                            gcodeWantedHeads[slot] = newHead;
                            renderDetailKeepingScroll();
                        }
                    }));
        }
        if (gcodeAssignmentChanged() && mapTableAllowed()) {
            box.addView(banner("✓", I18n.t("La U1 appliquera ces têtes au lancement (comme Snapmaker Orca) : pas besoin de re-trancher."), COLOR_GREEN), topMargin(matchWrap(), 8));
            Button reset = secondaryButton(I18n.t("Revenir aux têtes du G-code"));
            reset.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) {
                    gcodeWantedHeads = ColorAssignmentLogic.identityMapping(gcodeWantedHeads.length);
                    renderDetailKeepingScroll();
                }
            });
            box.addView(reset, topMargin(matchWrap(), 8));
        } else if (gcodeAssignmentChanged()) {
            TextView banner = paddedMuted(I18n.t("⚠ Affectation modifiée après tranchage : le G-code contient les températures et macros de chaque tête, on ne peut pas le réécrire sans risque. Re-tranche le modèle avec ces têtes (étape 2/3 du modèle), ou reviens aux têtes du G-code ci-dessous. Envoi bloqué en attendant."));
            banner.setTextColor(COLOR_RED);
            box.addView(banner);
            Button reset = secondaryButton(
                    I18n.t("Revenir aux têtes du G-code"));
            reset.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) {
                    gcodeWantedHeads = ColorAssignmentLogic
                            .identityMapping(gcodeWantedHeads.length);
                    renderDetailKeepingScroll();
                }
            });
            box.addView(reset, topMargin(matchWrap(), 8));
        }
        return box;
    }

    /**
     * Une couleur : pastille du modèle, nom + matière, sélecteur T1-T4,
     * puis la bobine réelle de la tête (point de couleur) et une pastille
     * d'état courte. La bobine proposée n'apparaît qu'en cas de souci.
     */
    private View assignmentRow(String label, String modelColor,
                               String modelType, final int head,
                               ColorAssignmentLogic.HeadSpool spool,
                               boolean headEditable, String proposed,
                               final HeadChangeListener listener) {
        LinearLayout card = new LinearLayout(getContext());
        card.setOrientation(LinearLayout.VERTICAL);
        card.setPadding(dp(10), dp(10), dp(10), dp(10));
        GradientDrawable cb = new GradientDrawable();
        cb.setColor(Color.rgb(38, 40, 44));
        cb.setCornerRadius(dp(14));
        card.setBackground(cb);

        LinearLayout top = new LinearLayout(getContext());
        top.setGravity(Gravity.CENTER_VERTICAL);
        View chip = new View(getContext());
        GradientDrawable chipBg = new GradientDrawable();
        chipBg.setShape(GradientDrawable.OVAL);
        chipBg.setColor(parseColor(modelColor));
        chipBg.setStroke(dp(2), Color.rgb(122, 126, 134));
        chip.setBackground(chipBg);
        chip.setContentDescription(I18n.t("Couleur du modèle ") + modelColor);
        top.addView(chip, new LinearLayout.LayoutParams(dp(32), dp(32)));
        String[] parts = label.split("\n", 2);
        LinearLayout texts = new LinearLayout(getContext());
        texts.setOrientation(LinearLayout.VERTICAL);
        texts.setPadding(dp(10), 0, dp(6), 0);
        TextView labelText = new TextView(getContext());
        labelText.setText(parts[0]);
        labelText.setTextColor(COLOR_TEXT);
        labelText.setTextSize(14);
        labelText.setTypeface(Typeface.DEFAULT_BOLD);
        labelText.setSingleLine(true);
        labelText.setEllipsize(android.text.TextUtils.TruncateAt.END);
        texts.addView(labelText);
        if (parts.length > 1) {
            TextView subText = muted(parts[1]);
            subText.setTextSize(12);
            subText.setSingleLine(true);
            texts.addView(subText);
        }
        top.addView(texts, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        // Sélecteur de tête : T1 T2 T3 T4, la tête choisie en turquoise.
        LinearLayout seg = new LinearLayout(getContext());
        GradientDrawable sb = new GradientDrawable();
        sb.setColor(Color.rgb(20, 23, 29));
        sb.setCornerRadius(dp(12));
        seg.setBackground(sb);
        seg.setPadding(dp(2), dp(2), dp(2), dp(2));
        for (int h = 0; h < ColorAssignmentLogic.HEAD_COUNT; h++) {
            final int target = h;
            TextView t = new TextView(getContext());
            t.setText("T" + (h + 1));
            t.setTextSize(12);
            t.setGravity(Gravity.CENTER);
            t.setTypeface(Typeface.DEFAULT_BOLD);
            boolean on = h == head;
            t.setTextColor(on ? Color.BLACK : headEditable ? COLOR_TEXT : Color.rgb(122, 126, 134));
            if (on) {
                GradientDrawable ob = new GradientDrawable();
                ob.setColor(COLOR_ORANGE);
                ob.setCornerRadius(dp(10));
                t.setBackground(ob);
            }
            t.setContentDescription(I18n.t("Tête T") + (h + 1) + (on ? " ✓" : ""));
            if (headEditable && !on) {
                t.setOnClickListener(new OnClickListener() {
                    @Override public void onClick(View v) { listener.onHead(target); }
                });
            }
            seg.addView(t, new LinearLayout.LayoutParams(dp(34), dp(30)));
        }
        top.addView(seg);
        card.addView(top);

        // Bobine réelle sur la tête choisie + état.
        LinearLayout bottom = new LinearLayout(getContext());
        bottom.setGravity(Gravity.CENTER_VERTICAL);
        bottom.setPadding(dp(42), dp(8), 0, 0);
        View dot = new View(getContext());
        GradientDrawable db = new GradientDrawable();
        db.setShape(GradientDrawable.OVAL);
        boolean has = spool != null && spool.present;
        db.setColor(has && !spool.color.isEmpty() ? parseColor(spool.color) : Color.rgb(53, 56, 61));
        db.setStroke(dp(1), Color.rgb(122, 126, 134));
        dot.setBackground(db);
        bottom.addView(dot, new LinearLayout.LayoutParams(dp(14), dp(14)));
        String where;
        if (spool == null || !spool.stateKnown) {
            where = "T" + (head + 1) + " · " + I18n.t("état inconnu");
        } else if (!spool.present) {
            where = "T" + (head + 1) + " · " + I18n.t("aucune bobine");
        } else {
            String cn = BridgeColors.name(spool.color);
            where = "T" + (head + 1) + " · " + (spool.material + " " + cn).trim()
                    + (spool.sourceLabel.isEmpty() ? "" : " · " + spool.sourceLabel);
        }
        TextView whereText = muted(where);
        whereText.setTextSize(12);
        whereText.setSingleLine(true);
        whereText.setEllipsize(android.text.TextUtils.TruncateAt.END);
        whereText.setPadding(dp(6), 0, dp(6), 0);
        bottom.addView(whereText, new LinearLayout.LayoutParams(0, LayoutParams.WRAP_CONTENT, 1f));
        ColorAssignmentLogic.Warning w = ColorAssignmentLogic.warningFor(modelType, spool);
        TextView pill;
        switch (w) {
            case OK:
                pill = statusPill("✓ OK", COLOR_ORANGE);
                break;
            case ABSENT:
                pill = statusPill("✗ " + I18n.t("vide"), COLOR_RED);
                break;
            case MATERIAL_MISMATCH:
                pill = statusPill("⚠ " + (spool.material.isEmpty() ? "?" : spool.material)
                        + " ≠ " + (modelType == null || modelType.isEmpty() ? "PLA" : modelType), COLOR_AMBER);
                break;
            default:
                pill = statusPill("? " + I18n.t("à vérifier"), COLOR_MUTED);
                break;
        }
        bottom.addView(pill);
        card.addView(bottom);
        if (proposed != null && !proposed.isEmpty()) {
            TextView p = muted("💡 " + proposed.replace(I18n.t("Bobine proposée : "), I18n.t("Mieux : ")));
            p.setTextSize(12);
            p.setPadding(dp(42), dp(4), 0, 0);
            card.addView(p);
        }
        return card;
    }

    /**
     * Dessin de tête de l'Accueil (toolhead_dessin), tube recoloré
     * à la couleur de la bobine réelle de la tête, neutre si
     * absente ou inconnue. Bitmaps cachés par couleur.
     */
    private ImageView headDrawing(ColorAssignmentLogic.HeadSpool spool) {
        ImageView image = new ImageView(getContext());
        int tube = ToolheadDrawingLogic.tubeColor(
                spool != null && spool.present && !spool.color.isEmpty()
                        ? parseColor(spool.color) : 0,
                spool == null || !spool.present);
        Bitmap bitmap = toolheadCache.get(tube);
        if (bitmap == null) {
            if (toolheadBase == null) {
                toolheadBase = BitmapFactory.decodeResource(
                        getResources(), R.drawable.toolhead_dessin);
            }
            if (toolheadBase != null) {
                bitmap = toolheadBase.copy(Bitmap.Config.ARGB_8888, true);
                int width = bitmap.getWidth();
                int height = bitmap.getHeight();
                int[] pixels = new int[width * height];
                bitmap.getPixels(pixels, 0, width, 0, 0, width, height);
                for (int p = 0; p < pixels.length; p++) {
                    pixels[p] = ToolheadDrawingLogic.recolorPixel(
                            pixels[p], tube);
                }
                bitmap.setPixels(pixels, 0, width, 0, 0, width, height);
                if (toolheadCache.size() >= 24) {
                    toolheadCache.clear();
                }
                toolheadCache.put(tube, bitmap);
            }
        }
        if (bitmap != null) {
            image.setImageBitmap(bitmap);
        }
        image.setContentDescription(I18n.t("Tête T")
                + ((spool == null ? 0 : spool.head) + 1));
        image.setLayoutParams(new LinearLayout.LayoutParams(
                dp(40), dp(40)));
        return image;
    }

    private List<AceStateParser.Slot> occupiedSpools() {
        List<AceStateParser.Slot> spools = new ArrayList<>();
        if (aceStateJson == null) {
            return spools;
        }
        AceStateParser.State state = AceStateParser.parse(aceStateJson);
        for (AceStateParser.AceUnit ace : state.aces) {
            for (AceStateParser.Slot slot : ace.slots) {
                if (slot.isOccupied()) {
                    spools.add(slot);
                }
            }
        }
        if (spools.isEmpty()) {
            for (AceStateParser.Slot slot : state.liveSlots) {
                if (slot.isOccupied()) {
                    spools.add(slot);
                }
            }
        }
        return spools;
    }

    private String proposedSpool(ThreeMfConverter.Filament filament,
                                 List<AceStateParser.Slot> spools) {
        if (spools.isEmpty()) {
            return "";
        }
        List<String> colors = new ArrayList<>();
        List<String> materials = new ArrayList<>();
        for (AceStateParser.Slot slot : spools) {
            colors.add(slot.color);
            materials.add(slot.material);
        }
        int nearest = MakerWorldLogic.nearestSpoolIndex(
                filament.color, filament.type, colors, materials);
        if (nearest < 0) {
            return "";
        }
        AceStateParser.Slot slot = spools.get(nearest);
        StringBuilder text = new StringBuilder(I18n.t("Bobine proposée : "));
        if (slot.aceIndex >= 0 && slot.slotIndex >= 0) {
            text.append("MMU ").append(slot.aceIndex + 1)
                    .append(I18n.t(" · emplacement ")).append(slot.slotIndex + 1)
                    .append(" · ");
        }
        if (!slot.material.isEmpty()) {
            text.append(slot.material).append(" ");
        }
        text.append(slot.color);
        return text.toString().trim();
    }

    private void convertSelected() {
        if (busy || selected == null) {
            return;
        }
        busy = true;
        setStatus(I18n.t("Conversion pour la U1…"));
        final File source = selected;
        final int[] mapping = filamentToHead == null
                ? null : filamentToHead.clone();
        network.execute(new Runnable() {
            @Override public void run() {
                String error = null;
                File output = null;
                ThreeMfConverter.Result result = null;
                try {
                    output = new File(libraryDir(getContext()),
                            MakerWorldLogic.convertedName(source.getName()));
                    result = ThreeMfConverter.convert(source, output,
                            mapping);
                    if (!result.ok) {
                        error = result.error;
                        output = null;
                    }
                } catch (Exception e) {
                    error = I18n.t("Conversion impossible : ") + e.getMessage();
                }
                final File converted = output;
                final String resultError = error;
                mainHandler.post(new Runnable() {
                    @Override public void run() {
                        busy = false;
                        if (converted != null) {
                            setStatus(I18n.t("Converti : ") + converted.getName());
                            if (wizardStep == 2) {
                                keepWizardStep = true;
                                autoSliceAfterConvert = SlicerEngine.isAvailable();
                            }
                            refreshLibrary(converted);
                        } else {
                            setStatus(resultError == null
                                    ? I18n.t("Conversion impossible.") : resultError);
                        }
                    }
                });
            }
        });
    }

    private void sendToSlicer() {
        if (selected == null) {
            return;
        }
        if (selected.getName().toLowerCase(Locale.ROOT)
                .endsWith("-u1.3mf") && selectedSummary != null
                && ColorAssignmentLogic.mappingChanged(
                        ColorAssignmentLogic.identityMapping(
                                selectedSummary.filaments.size()),
                        filamentToHead)) {
            Toast.makeText(getContext(),
                    I18n.t("Têtes modifiées après conversion : reconvertis d'abord (étape 2) pour appliquer l'affectation, puis envoie au slicer."),
                    Toast.LENGTH_LONG).show();
            return;
        }
        Uri uri = ShareFileProvider.uriFor(getContext(), selected);
        boolean installed;
        try {
            getContext().getPackageManager().getPackageInfo(SLICER_PACKAGE, 0);
            installed = true;
        } catch (PackageManager.NameNotFoundException e) {
            installed = false;
        }
        if (installed) {
            Intent intent = new Intent(Intent.ACTION_VIEW);
            intent.setDataAndType(uri, "model/3mf");
            intent.setPackage(SLICER_PACKAGE);
            intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            try {
                getContext().startActivity(intent);
                setStatus(I18n.t("Fichier envoyé au slicer U1. Après le tranchage, partage ou importe le G-code ici pour imprimer."));
                return;
            } catch (Exception e) {
                // Repli partage ci-dessous.
            }
        }
        new AlertDialog.Builder(getContext())
                .setTitle(I18n.t("Slicer U1 du téléphone"))
                .setMessage(installed
                        ? I18n.t("Le slicer U1 n’a pas accepté le fichier directement. Tu peux le partager vers un autre slicer.")
                        : I18n.t("Le tranchage se fait avec « Your One Slicer », le slicer Android pour la U1 (moteur Snapmaker Orca, gratuit, non officiel). Installe-le une fois, puis reviens ici : le bouton enverra le fichier converti directement dedans."))
                .setNegativeButton(I18n.t("Plus tard"), null)
                .setNeutralButton(I18n.t("Partager vers un autre slicer"),
                        new DialogInterface.OnClickListener() {
                            @Override public void onClick(
                                    DialogInterface dialog, int which) {
                                shareFile(selected, "model/3mf");
                            }
                        })
                .setPositiveButton(installed ? I18n.t("Ouvrir la page du slicer")
                                : I18n.t("Installer le slicer U1"),
                        new DialogInterface.OnClickListener() {
                            @Override public void onClick(
                                    DialogInterface dialog, int which) {
                                try {
                                    getContext().startActivity(new Intent(
                                            Intent.ACTION_VIEW,
                                            Uri.parse(SLICER_INSTALL_URL)));
                                } catch (Exception e) {
                                    Toast.makeText(getContext(),
                                            I18n.t("Impossible d’ouvrir le navigateur."),
                                            Toast.LENGTH_LONG).show();
                                }
                            }
                        })
                .show();
    }

    private void shareFile(File file, String type) {
        Intent intent = new Intent(Intent.ACTION_SEND);
        intent.setType(type);
        intent.putExtra(Intent.EXTRA_STREAM,
                ShareFileProvider.uriFor(getContext(), file));
        intent.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
        try {
            getContext().startActivity(Intent.createChooser(
                    intent, I18n.t("Envoyer le modèle au slicer")));
        } catch (Exception e) {
            Toast.makeText(getContext(),
                    I18n.t("Aucune application pour recevoir ce fichier."),
                    Toast.LENGTH_LONG).show();
        }
    }

    // ------------------------------------------------------------ G-code

    private void renderGcodeDetail() {
        detailBox.addView(wizardStepper(3));
        detailBox.addView(printOptionsCard());
        LinearLayout step3 = card();
        step3.addView(cardHeader("🖨️", I18n.t("Prêt à imprimer"), I18n.t("G-code prêt pour la U1"), true));
        if (selectedGcode == null) {
            step3.addView(paddedMuted(I18n.t("Lecture du G-code…")));
        } else if (!selectedGcode.ok) {
            // En-têtes sans estimation lisible : on peut quand même
            // envoyer, simplement sans durée/filament annoncés.
            step3.addView(paddedMuted(I18n.t("Estimations non lisibles dans l’en-tête de ce G-code : vérifie le fichier dans le slicer avant d’imprimer.")));
        } else {
            TextView summary = muted(selectedGcode.summaryText()
                    + (selectedToolChanges >= 0 ? "\n" + I18n.t("Prévu : ") + HeadMaintenanceLogic.changesLabel(selectedToolChanges) : ""));
            summary.setTextSize(13);
            summary.setPadding(0, dp(6), 0, 0);
            step3.addView(summary);
            for (String shortage : spoolShortages()) {
                step3.addView(banner("⚠️", shortage, COLOR_AMBER), topMargin(matchWrap(), 8));
            }
            if (selectedGcode.filamentCount > 4) {
                step3.addView(banner("🔀", I18n.t("Plus de 4 filaments : envoie-le en attente, puis prépare les bobines dans MultiACE (Preflight)."), COLOR_AMBER), topMargin(matchWrap(), 8));
            }
        }
        // Miniature image du G-code (v9.3), celle que verront
        // l'écran U1 et l'onglet Fichiers.
        if (selectedThumbnail != null) {
            ImageView thumb = new ImageView(getContext());
            thumb.setImageBitmap(selectedThumbnail);
            thumb.setContentDescription(
                    I18n.t("Miniature image de ") + selected.getName());
            LinearLayout.LayoutParams thumbParams =
                    new LinearLayout.LayoutParams(dp(200), dp(200));
            thumbParams.gravity = Gravity.CENTER_HORIZONTAL;
            thumbParams.topMargin = dp(10);
            step3.addView(thumb, thumbParams);
        }
        // Aperçu 3D du fichier tranché (v9.4) : glisser pour
        // tourner, pincement zoom, boutons Vue 3D/Dessus/Face,
        // curseur de couches + lecture combinables.
        TextView previewTitle = new TextView(getContext());
        previewTitle.setText(I18n.t("Aperçu 3D du fichier tranché"));
        previewTitle.setTextColor(COLOR_TEXT);
        previewTitle.setTextSize(15);
        previewTitle.setTypeface(Typeface.DEFAULT_BOLD);
        previewTitle.setPadding(0, dp(12), 0, dp(6));
        step3.addView(previewTitle);
        final GcodePreviewView previewView =
                new GcodePreviewView(getContext());
        previewView.setPreview(selectedPreview);
        step3.addView(previewView, matchWrap());
        LinearLayout viewRow = new LinearLayout(getContext());
        viewRow.setOrientation(LinearLayout.HORIZONTAL);
        Button view3d = secondaryButton(I18n.t("Vue 3D"));
        view3d.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                previewView.view3d();
            }
        });
        Button viewTop = secondaryButton(I18n.t("Dessus"));
        viewTop.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                previewView.viewTop();
            }
        });
        Button viewFront = secondaryButton(I18n.t("Face"));
        viewFront.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                previewView.viewFront();
            }
        });
        LinearLayout.LayoutParams viewParams =
                new LinearLayout.LayoutParams(0,
                        LayoutParams.WRAP_CONTENT, 1f);
        viewParams.rightMargin = dp(4);
        viewRow.addView(view3d, viewParams);
        LinearLayout.LayoutParams viewParams2 =
                new LinearLayout.LayoutParams(0,
                        LayoutParams.WRAP_CONTENT, 1f);
        viewParams2.leftMargin = dp(4);
        viewParams2.rightMargin = dp(4);
        viewRow.addView(viewTop, viewParams2);
        LinearLayout.LayoutParams viewParams3 =
                new LinearLayout.LayoutParams(0,
                        LayoutParams.WRAP_CONTENT, 1f);
        viewParams3.leftMargin = dp(4);
        viewRow.addView(viewFront, viewParams3);
        step3.addView(viewRow, topMargin(matchWrap(), 8));
        TextView previewHint = muted(I18n.t("Glisse sur l’aperçu pour tourner autour de la pièce, pince pour zoomer, double-tap pour recentrer."));
        previewHint.setPadding(0, dp(4), 0, 0);
        step3.addView(previewHint);
        final TextView layerLabel = muted(selectedPreview == null
                ? I18n.t("Aperçu en préparation…")
                : selectedPreview.dimensionsText());
        layerLabel.setPadding(0, dp(6), 0, 0);
        step3.addView(layerLabel);
        if (selectedPreview != null && selectedPreview.ok) {
            final int layers = selectedPreview.layerCount();
            previewSeek = new SeekBar(getContext());
            previewSeek.setMax(Math.max(0, layers - 1));
            previewSeek.setProgress(previewLayerIndex >= 0
                    && previewLayerIndex < layers
                    ? previewLayerIndex : layers - 1);
            final GcodePreviewLogic.Preview previewRef = selectedPreview;
            previewSeek.setOnSeekBarChangeListener(
                    new SeekBar.OnSeekBarChangeListener() {
                        @Override public void onProgressChanged(
                                SeekBar bar, int value, boolean fromUser) {
                            previewView.setLayerIndex(value);
                            layerLabel.setText(previewRef.dimensionsText()
                                    + I18n.t("\nCouche ") + (value + 1) + "/"
                                    + layers + " · Z "
                                    + String.format(Locale.FRANCE, "%.2f",
                                            previewRef.layers.get(value).z)
                                    + " mm");
                        }
                        @Override public void onStartTrackingTouch(
                                SeekBar bar) { }
                        @Override public void onStopTrackingTouch(
                                SeekBar bar) { }
                    });
            step3.addView(previewSeek, topMargin(matchWrap(), 4));
            previewPlayButton = secondaryButton(I18n.t("▶ Lire les couches"));
            previewPlayButton.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) {
                    if (previewPlaying) {
                        previewPlaying = false;
                        previewPlayButton.setText(I18n.t("▶ Lire les couches"));
                        return;
                    }
                    if (previewSeek.getProgress() >= layers - 1) {
                        previewSeek.setProgress(0);
                    }
                    previewPlaying = true;
                    previewPlayButton.setText(I18n.t("⏸ Pause"));
                    mainHandler.postDelayed(previewPlayStep, 90);
                }
            });
            step3.addView(previewPlayButton, topMargin(matchWrap(), 6));
        }
        step3.addView(gcodeAssignmentBlock());
        uploadProgressBar = new ProgressBar(getContext(), null,
                android.R.attr.progressBarStyleHorizontal);
        uploadProgressBar.setMax(100);
        uploadProgressBar.setProgress(0);
        uploadProgressBar.setVisibility(View.GONE);
        step3.addView(uploadProgressBar, topMargin(matchWrap(), 10));
        uploadProgressText = muted("");
        step3.addView(uploadProgressText);
        final boolean printBlocked = gcodeAssignmentChanged() && !mapTableAllowed();
        Button print = bigPrimaryButton(printBlocked
                ? I18n.t("Re-trancher pour appliquer les têtes")
                : I18n.t("Envoyer et imprimer"));
        print.setEnabled(!printBlocked);
        print.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { confirmPrint(); }
        });
        step3.addView(print, topMargin(matchWrap(), 12));
        // multiACE Bridge Mobile : passage par le Preflight de multiACE
        // (conseillé en multicolore, comme Bridge sur le PC).
        Button preflight = secondaryButton(
                I18n.t("Préparer avec le Preflight de multiACE"));
        preflight.setEnabled(!gcodeAssignmentChanged());
        preflight.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { sendToMultiAcePreflight(); }
        });
        step3.addView(preflight, topMargin(matchWrap(), 8));
        TextView preflightHint = muted(I18n.t("Conseillé en multicolore : multiACE prépare les couleurs et les échanges de bobines, puis tu lances depuis sa page."));
        step3.addView(preflightHint);
        Button uploadOnly = secondaryButton(
                I18n.t("Envoyer sans lancer"));
        uploadOnly.setEnabled(!gcodeAssignmentChanged());
        uploadOnly.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) { uploadGcode(false); }
        });
        step3.addView(uploadOnly, topMargin(matchWrap(), 8));
        Button shareGcode = secondaryButton(I18n.t("Partager / enregistrer le G-code"));
        shareGcode.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                shareFile(selected, "text/x-gcode");
            }
        });
        step3.addView(shareGcode, topMargin(matchWrap(), 8));
        if (!lastUploadDiagnostic.isEmpty()) {
            Button diagnostic = secondaryButton(
                    I18n.t("Copier le diagnostic du dernier envoi"));
            diagnostic.setOnClickListener(new OnClickListener() {
                @Override public void onClick(View v) {
                    ClipboardManager clipboard = (ClipboardManager)
                            getContext().getSystemService(
                                    Context.CLIPBOARD_SERVICE);
                    if (clipboard != null) {
                        clipboard.setPrimaryClip(ClipData.newPlainText(
                                I18n.t("Diagnostic envoi"), lastUploadDiagnostic));
                        Toast.makeText(getContext(),
                                I18n.t("Diagnostic copié : colle-le dans ton message si ça bloque."),
                                Toast.LENGTH_LONG).show();
                    }
                }
            });
            step3.addView(diagnostic, topMargin(matchWrap(), 8));
        }
        step3.addView(paddedMuted(I18n.t("Surveille la première couche de la première impression d’un nouveau modèle.")));
        detailBox.addView(step3, topMargin(matchWrap(), 10));
    }

    /** Bobines qui ne suffiront pas pour ce G-code (poids de « Mes bobines »). */
    private List<String> spoolShortages() {
        if (aceStateJson == null || selectedGcode == null) {
            return new ArrayList<>();
        }
        try {
            return SpoolsLogic.shortages(AceStateParser.parse(aceStateJson),
                    gcodeWantedHeads, selectedGcode.gramsPerFilament);
        } catch (Exception e) {
            return new ArrayList<>();
        }
    }

    /** Résumé filament → tête → bobine, pour la confirmation. */
    private String gcodeAssignmentSummary() {
        if (gcodeWantedHeads == null || gcodeWantedHeads.length == 0) {
            return "";
        }
        ColorAssignmentLogic.HeadSpool[] heads = headSpools();
        StringBuilder text = new StringBuilder();
        for (int i = 0; i < gcodeWantedHeads.length; i++) {
            if (gcodeUsedSlots != null && i < gcodeUsedSlots.length
                    && !gcodeUsedSlots[i]) {
                continue;
            }
            String color = selectedPreview != null
                    && i < selectedPreview.filamentColors.size()
                    ? selectedPreview.filamentColors.get(i) : "";
            String type = selectedPreview != null
                    && i < selectedPreview.filamentTypes.size()
                    ? selectedPreview.filamentTypes.get(i) : "";
            int head = gcodeWantedHeads[i];
            if (text.length() > 0) {
                text.append("\n");
            }
            text.append(I18n.t("Filament ")).append(i + 1);
            if (!color.isEmpty()) {
                text.append(' ').append(color);
            }
            if (!type.isEmpty()) {
                text.append(' ').append(type);
            }
            text.append(" → ")
                    .append(ColorAssignmentLogic.spoolLine(heads[head]));
            String warning = ColorAssignmentLogic.warningText(
                    type, heads[head]);
            if (!warning.isEmpty()) {
                text.append("\n").append(warning);
            }
        }
        return text.toString();
    }

    private void confirmPrint() {
        if (selected == null || busy) {
            return;
        }
        if (gcodeAssignmentChanged() && !mapTableAllowed()) {
            Toast.makeText(getContext(),
                    I18n.t("Affectation modifiée après tranchage : re-tranche le modèle avec ces têtes."),
                    Toast.LENGTH_LONG).show();
            return;
        }
        StringBuilder message = new StringBuilder(selected.getName());
        if (selectedGcode != null && selectedGcode.ok) {
            message.append("\n").append(selectedGcode.summaryText());
        }
        String assignment = gcodeAssignmentSummary();
        if (!assignment.isEmpty()) {
            message.append(I18n.t("\n\nCouleurs avant impression :\n"))
                    .append(assignment);
        }
        for (String shortage : spoolShortages()) {
            message.append("\n\n⚠️ ").append(shortage);
        }
        message.append(I18n.t("\n\nPlateau libre et propre ? L’imprimante démarrera immédiatement. Surveille la première couche."));
        new AlertDialog.Builder(getContext())
                .setTitle(I18n.t("Lancer l’impression ?"))
                .setMessage(message.toString())
                .setNegativeButton(I18n.t("Annuler"), null)
                .setPositiveButton(I18n.t("Plateau libre, imprimer"),
                        new DialogInterface.OnClickListener() {
                            @Override public void onClick(
                                    DialogInterface dialog, int which) {
                                uploadGcode(true);
                            }
                        })
                .show();
    }

    private void uploadGcode(final boolean startAfter) {
        if (busy || selected == null) {
            return;
        }
        if (gcodeAssignmentChanged() && !(startAfter && mapTableAllowed())) {
            // Jamais d'envoi d'un G-code dont l'affectation voulue
            // diffère de celle tranchée : re-tranchage obligatoire.
            setStatus(I18n.t("Affectation modifiée après tranchage : re-tranche le modèle avec ces têtes, ou reviens aux têtes du G-code."));
            return;
        }
        final String origin = serverUrl == null
                ? "" : ServerConfig.originOf(serverUrl);
        if (origin.isEmpty()) {
            Toast.makeText(getContext(),
                    I18n.t("Aucune imprimante configurée."), Toast.LENGTH_LONG).show();
            return;
        }
        busy = true;
        setStatus(startAfter
                ? I18n.t("Vérification de l’imprimante, envoi du G-code…")
                : I18n.t("Envoi du G-code en attente…"));
        final File file = selected;
        final String mapCommand = startAfter && gcodeAssignmentChanged() && mapTableAllowed()
                ? ColorAssignmentLogic.taskParametersCommand(gcodeWantedHeads,
                        PrintPrefs.get(getContext(), PrintPrefs.KEY_BED),
                        PrintPrefs.get(getContext(), PrintPrefs.KEY_FLOW),
                        PrintPrefs.get(getContext(), PrintPrefs.KEY_CAM))
                : null;
        network.execute(new Runnable() {
            @Override public void run() {
                String error = null;
                boolean started = false;
                boolean uploaded = false;
                String remoteName = file.getName();
                try {
                    if (startAfter) {
                        Boolean busyPrinter = fetchPrinterBusy(origin);
                        String decision =
                                MakerWorldLogic.printGuardDecision(busyPrinter);
                        if ("unknown".equals(decision)) {
                            error = I18n.t("État de l’imprimante inconnu : lancement annulé par prudence. Vérifie la connexion puis réessaie.");
                        } else if ("busy".equals(decision)) {
                            error = I18n.t("Une impression est déjà en cours ou en pause : lancement annulé. Tu peux envoyer le fichier en attente.");
                        }
                    }
                    if (error == null) {
                        // multiACE Bridge Mobile : envoi compressé (.ufp)
                        // quand c'est utile, comme Bridge 0.70.2.
                        File toSend = file;
                        try {
                            toSend = PrintPrefs.withPrefs(file, getContext().getCacheDir(),
                                    PrintPrefs.get(getContext(), PrintPrefs.KEY_BED),
                                    PrintPrefs.get(getContext(), PrintPrefs.KEY_FLOW),
                                    PrintPrefs.get(getContext(), PrintPrefs.KEY_CAM));
                        } catch (Exception prefsError) {
                            toSend = file;
                        }
                        MoonrakerUpload.Result result =
                                MoonrakerUpload.uploadAuto(origin, toSend,
                                        getContext().getCacheDir(),
                                        UploadPrefs.compressEnabled(getContext()),
                                        uploadProgress());
                        if (toSend != file) {
                            //noinspection ResultOfMethodCallIgnored
                            toSend.delete();
                        }
                        uploaded = result.ok;
                        if (result.ok && !result.remoteName.isEmpty()) {
                            remoteName = result.remoteName;
                        }
                        if (!uploaded) {
                            error = result.errorFr;
                            lastUploadDiagnostic = result.diagnostic;
                        } else {
                            lastUploadDiagnostic = "";
                        }
                    }
                    if (error == null && startAfter) {
                        // Revérification juste avant le lancement.
                        Boolean busyPrinter = fetchPrinterBusy(origin);
                        String decision =
                                MakerWorldLogic.printGuardDecision(busyPrinter);
                        if (!"ok".equals(decision)) {
                            error = I18n.t("Fichier envoyé, mais lancement annulé : ")
                                    + ("busy".equals(decision)
                                            ? I18n.t("impression en cours ou en pause.")
                                            : I18n.t("état de l’imprimante inconnu."));
                        } else {
                            // Lumière de chambre (v9.7, réglage activé
                            // par défaut) : découverte + allumage juste
                            // avant le lancement, échec sans conséquence.
                            PrintLight.turnOnBeforePrint(getContext(), origin);
                            if (mapCommand != null) {
                                httpPostEmpty(origin + "/printer/gcode/script?script="
                                        + Uri.encode(mapCommand));
                            }
                            int code = httpPostEmpty(origin
                                    + "/printer/print/start?filename="
                                    + Uri.encode(remoteName, "/"));
                            started = code >= 200 && code < 300;
                            if (!started) {
                                error = I18n.t("Fichier envoyé, lancement refusé (HTTP ") + code + ").";
                            }
                        }
                    }
                } catch (Exception e) {
                    error = I18n.t("Imprimante injoignable : ")
                            + MoonrakerUpload.stripAddresses(
                                    String.valueOf(e.getMessage()));
                    lastUploadDiagnostic = MoonrakerUpload.diagnostic(
                            file.getName(), file.length(), 0, "",
                            String.valueOf(e.getMessage()));
                }
                final boolean okStarted = started;
                final boolean okUploaded = uploaded;
                final String resultError = error;
                mainHandler.post(new Runnable() {
                    @Override public void run() {
                        busy = false;
                        if (uploadProgressBar != null) {
                            uploadProgressBar.setVisibility(View.GONE);
                        }
                        if (uploadProgressText != null) {
                            uploadProgressText.setText("");
                        }
                        // Comme Bridge 0.70.4 : une fois le G-code bien
                        // arrivé sur la U1, la copie du téléphone est
                        // effacée (rien n'est effacé si l'envoi échoue).
                        final boolean cleaned = okUploaded && removeSentGcode(file);
                        if (okStarted) {
                            setStatus(I18n.t("Impression lancée : ") + file.getName()
                                    + I18n.t(". Surveille la première couche."));
                            Toast.makeText(getContext(),
                                    I18n.t("Impression lancée : ") + file.getName(),
                                    Toast.LENGTH_LONG).show();
                            if (listener != null) {
                                listener.onPrintStarted(file.getName());
                            }
                        } else if (resultError != null) {
                            setStatus(resultError);
                            Toast.makeText(getContext(), resultError,
                                    Toast.LENGTH_LONG).show();
                            renderDetail();
                        } else if (okUploaded) {
                            setStatus(I18n.t("G-code envoyé en attente : ")
                                    + file.getName() + I18n.t(". Tu le retrouveras dans Fichiers, ou prépare-le dans MultiACE si plus de 4 filaments."));
                            if (selectedGcode != null
                                    && selectedGcode.filamentCount > 4
                                    && listener != null) {
                                listener.onOpenWebMultiAce();
                            }
                        }
                        if (cleaned) {
                            Toast.makeText(getContext(),
                                    I18n.t("G-code effacé du téléphone : il est maintenant sur l’imprimante (Fichiers)."),
                                    Toast.LENGTH_SHORT).show();
                        }
                    }
                });
            }
        });
    }

    /**
     * multiACE Bridge Mobile : avancement de l'envoi, avec l'étape en
     * cours (« Compression du fichier », « Envoi compressé (98 → 29 Mo) »…).
     */
    private MoonrakerUpload.Progress uploadProgress() {
        final String[] label = {I18n.t("Envoi à l’imprimante")};
        return new MoonrakerUpload.Progress() {
            @Override public void onStage(String text) {
                label[0] = text;
            }

            @Override public void onProgress(final int percent,
                    long sent, long total) {
                final String text = label[0] + " : " + percent + " %";
                mainHandler.post(new Runnable() {
                    @Override public void run() {
                        if (uploadProgressBar != null) {
                            uploadProgressBar.setVisibility(View.VISIBLE);
                            uploadProgressBar.setProgress(percent);
                        }
                        if (uploadProgressText != null) {
                            uploadProgressText.setText(text);
                        }
                    }
                });
            }
        };
    }

    /**
     * multiACE Bridge Mobile : envoie le G-code d'origine au Preflight
     * de multiACE (boîte d'arrivée), puis ouvre la page multiACE où la
     * préparation se termine (couleurs, échanges, lancement).
     */
    private void sendToMultiAcePreflight() {
        if (busy || selected == null) {
            return;
        }
        if (gcodeAssignmentChanged()) {
            setStatus(I18n.t("Affectation modifiée après tranchage : re-tranche le modèle avec ces têtes, ou reviens aux têtes du G-code."));
            return;
        }
        final String origin = serverUrl == null
                ? "" : ServerConfig.originOf(serverUrl);
        if (origin.isEmpty()) {
            Toast.makeText(getContext(),
                    I18n.t("Aucune imprimante configurée."), Toast.LENGTH_LONG).show();
            return;
        }
        busy = true;
        setStatus(I18n.t("Envoi au Preflight de multiACE…"));
        final File file = selected;
        network.execute(new Runnable() {
            @Override public void run() {
                String error = null;
                try {
                    MoonrakerUpload.Result result = MoonrakerUpload
                            .uploadToInbox(origin, file, uploadProgress());
                    if (!result.ok) {
                        error = result.errorFr;
                        lastUploadDiagnostic = result.diagnostic;
                    } else {
                        lastUploadDiagnostic = "";
                    }
                } catch (Exception e) {
                    error = I18n.t("Imprimante injoignable : ")
                            + MoonrakerUpload.stripAddresses(
                                    String.valueOf(e.getMessage()));
                    lastUploadDiagnostic = MoonrakerUpload.diagnostic(
                            file.getName(), file.length(), 0, "",
                            String.valueOf(e.getMessage()));
                }
                final String resultError = error;
                mainHandler.post(new Runnable() {
                    @Override public void run() {
                        busy = false;
                        if (uploadProgressBar != null) {
                            uploadProgressBar.setVisibility(View.GONE);
                        }
                        if (uploadProgressText != null) {
                            uploadProgressText.setText("");
                        }
                        if (resultError != null) {
                            setStatus(resultError);
                            Toast.makeText(getContext(), resultError,
                                    Toast.LENGTH_LONG).show();
                            renderDetail();
                            return;
                        }
                        setStatus(I18n.t("Fichier dans multiACE : termine la préparation dans la page multiACE (couleurs, échanges), puis lance l’impression depuis cette page."));
                        if (listener != null) {
                            listener.onOpenWebMultiAce();
                        }
                    }
                });
            }
        });
    }

    private Boolean fetchPrinterBusy(String origin) {
        try {
            String json = httpGetText(
                    origin + "/printer/objects/query?print_stats");
            PrinterStatus status = PrinterStatus.fromMoonrakerJson(json);
            if (status.state == null || status.state.isEmpty()) {
                return null;
            }
            return status.isActiveJob();
        } catch (Exception e) {
            return null;
        }
    }

    private String httpGetText(String url) throws Exception {
        HttpURLConnection connection =
                (HttpURLConnection) new URL(url).openConnection();
        connection.setConnectTimeout(4000);
        connection.setReadTimeout(6000);
        try {
            int code = connection.getResponseCode();
            if (code < 200 || code >= 300) {
                throw new IllegalStateException("HTTP " + code);
            }
            InputStream in = connection.getInputStream();
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            int read;
            while ((read = in.read(buffer)) != -1) {
                out.write(buffer, 0, read);
                if (out.size() > 256 * 1024) {
                    break;
                }
            }
            in.close();
            return out.toString("UTF-8");
        } finally {
            connection.disconnect();
        }
    }

    private int httpPostEmpty(String url) throws Exception {
        HttpURLConnection connection =
                (HttpURLConnection) new URL(url).openConnection();
        connection.setConnectTimeout(4000);
        connection.setReadTimeout(10000);
        connection.setRequestMethod("POST");
        connection.setDoOutput(true);
        connection.setFixedLengthStreamingMode(0);
        OutputStream out = connection.getOutputStream();
        out.close();
        int code = connection.getResponseCode();
        connection.disconnect();
        return code;
    }

    // ------------------------------------------------------------ Divers

    private void setStatus(String text) {
        statusText.setText(text == null ? "" : text);
        statusText.setTextColor(text != null && !text.isEmpty()
                ? COLOR_ORANGE : COLOR_MUTED);
    }

    private static String readHead(File file, int maxBytes) throws Exception {
        InputStream in = new FileInputStream(file);
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        byte[] buffer = new byte[8192];
        int read;
        while (out.size() < maxBytes
                && (read = in.read(buffer, 0,
                        Math.min(buffer.length, maxBytes - out.size()))) != -1) {
            out.write(buffer, 0, read);
        }
        in.close();
        return out.toString("UTF-8");
    }


    private static void writeUtf8(OutputStream out, String text)
            throws Exception {
        out.write(text.getBytes("UTF-8"));
    }

    private static int parseColor(String hex) {
        if (hex == null) {
            return Color.GRAY;
        }
        try {
            String value = hex.trim();
            if (value.startsWith("#")) {
                value = value.substring(1);
            }
            if (value.length() == 8) {
                value = value.substring(2);
            }
            return Color.parseColor("#" + value);
        } catch (Exception e) {
            return Color.GRAY;
        }
    }

    private static String formatDate(long millis) {
        return new SimpleDateFormat("dd/MM/yyyy HH:mm", Locale.FRANCE)
                .format(new Date(millis));
    }

    private LinearLayout card() {
        LinearLayout card = new LinearLayout(getContext());
        card.setOrientation(LinearLayout.VERTICAL);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(COLOR_CARD);
        bg.setCornerRadius(dp(14));
        bg.setStroke(dp(1), COLOR_BORDER);
        card.setBackground(bg);
        card.setPadding(dp(14), dp(12), dp(14), dp(14));
        return card;
    }

    private void addCard(View card) {
        LinearLayout.LayoutParams params = matchWrap();
        params.topMargin = dp(10);
        content.addView(card, params);
    }

    private TextView sectionTitle(String text) {
        TextView title = new TextView(getContext());
        title.setText(text);
        title.setTextColor(COLOR_TEXT);
        title.setTextSize(16);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        return title;
    }

    private TextView muted(String text) {
        TextView view = new TextView(getContext());
        view.setText(text);
        view.setTextColor(COLOR_MUTED);
        view.setTextSize(13);
        return view;
    }

    private TextView paddedMuted(String text) {
        TextView view = muted(text);
        view.setPadding(0, dp(8), 0, 0);
        return view;
    }

    private Button primaryButton(String text) {
        Button button = new Button(getContext());
        button.setText(text);
        button.setAllCaps(false);
        button.setTextColor(Color.rgb(6, 32, 29));
        button.setTypeface(Typeface.DEFAULT_BOLD);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(COLOR_ORANGE);
        bg.setCornerRadius(dp(10));
        button.setBackground(bg);
        button.setPadding(dp(14), dp(10), dp(14), dp(10));
        return button;
    }

    private Button secondaryButton(String text) {
        Button button = new Button(getContext());
        button.setText(text);
        button.setAllCaps(false);
        button.setTextColor(COLOR_TEXT);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.rgb(53, 56, 61));
        bg.setCornerRadius(dp(10));
        bg.setStroke(dp(1), COLOR_BORDER);
        button.setBackground(bg);
        button.setPadding(dp(14), dp(10), dp(14), dp(10));
        return button;
    }

    private Button smallButton(String text) {
        Button button = secondaryButton(text);
        button.setTextSize(12);
        button.setPadding(dp(10), dp(6), dp(10), dp(6));
        return button;
    }

    private LinearLayout.LayoutParams matchWrap() {
        return new LinearLayout.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
    }

    private LinearLayout.LayoutParams topMargin(
            LinearLayout.LayoutParams params, int marginDp) {
        params.topMargin = dp(marginDp);
        return params;
    }

    private int dp(int value) {
        return Math.round(value
                * getResources().getDisplayMetrics().density);
    }

    // Référence pour éviter un import inutilisé selon les variantes.
    @SuppressWarnings("unused")
    private static final List<String> KNOWN_TYPES =
            Arrays.asList("model/3mf", "text/x-gcode");
}
