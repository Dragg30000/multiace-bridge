package fr.dragg.multiacebridge;

import android.app.AlertDialog;
import android.content.Context;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.os.Handler;
import android.os.Looper;
import android.text.InputType;
import android.view.View;
import android.widget.Button;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.UUID;

/**
 * Écran « Entretien » (v5.0, menu Plus) : compteurs de
 * l'imprimante active (heures et impressions depuis l'historique
 * Moonraker), rappels configurables en heures ou en jours,
 * bouton « Fait », ajout de rappels personnels, journal.
 * État local par profil d'imprimante.
 */
final class MaintenanceView extends ScrollView {

    private static final int COLOR_BG = Color.rgb(28, 29, 32);
    private static final int COLOR_CARD = Color.rgb(38, 40, 44);
    private static final int COLOR_CARD_BORDER = Color.rgb(38, 40, 44);
    private static final int COLOR_TEXT = Color.rgb(233, 234, 236);
    private static final int COLOR_MUTED = Color.rgb(154, 158, 166);
    private static final int COLOR_BLUE = Color.rgb(34, 179, 165);
    private static final int COLOR_ORANGE = Color.rgb(34, 179, 165);
    private static final int COLOR_GREEN = Color.rgb(34, 179, 165);
    private static final int COLOR_RED = Color.rgb(232, 105, 94);

    private final LinearLayout content;
    private final TextView countersText;
    private final LinearLayout remindersBox;
    private final LinearLayout journalBox;
    private final LinearLayout headBox;
    private boolean resetArmed;
    private String serverUrl;
    private boolean refreshing;

    MaintenanceView(Context context) {
        super(context);
        setFillViewport(true);
        setBackgroundColor(COLOR_BG);
        content = new LinearLayout(context);
        content.setOrientation(LinearLayout.VERTICAL);
        content.setPadding(dp(14), dp(12), dp(14), dp(24));
        addView(content, new ScrollView.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT));

        TextView title = new TextView(context);
        title.setText(I18n.t("Entretien"));
        title.setTextColor(COLOR_TEXT);
        title.setTextSize(20);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        content.addView(title);

        LinearLayout countersCard = card();
        countersCard.addView(sectionTitle(I18n.t("Compteurs de l'imprimante active")));
        countersText = new TextView(context);
        countersText.setTextColor(COLOR_TEXT);
        countersText.setTextSize(14);
        countersText.setPadding(0, dp(6), 0, 0);
        countersCard.addView(countersText);
        TextView countersHint = mutedText(I18n.t("Heures et nombre d'impressions d'après l'historique Moonraker (500 dernières impressions), plus les entrées supprimées depuis l'application : les compteurs ne bougent pas quand tu supprimes une ligne d'historique. Tout reste sur ce téléphone, par imprimante. Une notification prévient quand un rappel devient dû."));
        countersHint.setTextSize(12);
        countersHint.setPadding(0, dp(8), 0, 0);
        countersCard.addView(countersHint);
        Button adjustButton = secondaryButton(
                I18n.t("Ajuster les compteurs (suppressions hors application)"));
        adjustButton.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                showCounterAdjustForm();
            }
        });
        LinearLayout.LayoutParams adjustParams =
                new LinearLayout.LayoutParams(
                        LayoutParams.MATCH_PARENT,
                        LayoutParams.WRAP_CONTENT);
        adjustParams.topMargin = dp(10);
        countersCard.addView(adjustButton, adjustParams);
        addCard(countersCard);

        headBox = card();
        addCard(headBox);

        TextView remindersTitle = sectionTitle(I18n.t("Rappels"));
        remindersTitle.setPadding(dp(2), dp(16), dp(2), dp(4));
        content.addView(remindersTitle);
        remindersBox = new LinearLayout(context);
        remindersBox.setOrientation(LinearLayout.VERTICAL);
        content.addView(remindersBox);

        Button addButton = secondaryButton(I18n.t("Ajouter un rappel"));
        addButton.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                showReminderForm(null);
            }
        });
        LinearLayout.LayoutParams addParams = new LinearLayout.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        addParams.topMargin = dp(12);
        content.addView(addButton, addParams);

        TextView journalTitle = sectionTitle(I18n.t("Historique d'entretien"));
        journalTitle.setPadding(dp(2), dp(16), dp(2), dp(4));
        content.addView(journalTitle);
        journalBox = new LinearLayout(context);
        journalBox.setOrientation(LinearLayout.VERTICAL);
        content.addView(journalBox);
    }

    void setServerUrl(String serverUrl) {
        this.serverUrl = serverUrl;
    }

    void start() {
        refresh();
        refreshCounters();
    }

    void refresh() {
        PrinterProfiles.Profile profile = PrinterProfiles.active(getContext());
        if (profile == null) {
            countersText.setText(I18n.t("Aucune imprimante configurée."));
            remindersBox.removeAllViews();
            journalBox.removeAllViews();
            return;
        }
        MaintenanceLogic.State state =
                MaintenanceStore.load(getContext(), profile.id);
        StringBuilder counters = new StringBuilder(profile.name);
        if (state.cachedTotalHours >= 0) {
            counters.append("\n").append(
                    MaintenanceLogic.formatHours(state.cachedTotalHours))
                    .append(I18n.t(" d'impression cumulées · "))
                    .append(state.cachedPrintCount).append(I18n.t(" impression(s)"));
            if (state.countersUpdatedAtMillis > 0) {
                counters.append(I18n.t("\nCompteurs mis à jour le "))
                        .append(formatDate(state.countersUpdatedAtMillis));
            }
            String kept = MaintenanceLogic.countersKeptLabel(state);
            if (!kept.isEmpty()) {
                counters.append("\n").append(kept);
            }
        } else {
            counters.append(I18n.t("\nCompteurs pas encore récupérés : l'imprimante doit être joignable."));
        }
        countersText.setText(counters.toString());
        renderHeadMaintenance(profile);

        remindersBox.removeAllViews();
        long now = System.currentTimeMillis();
        for (MaintenanceLogic.Reminder reminder : state.reminders) {
            remindersBox.addView(reminderCard(profile, state, reminder, now));
        }
        if (state.reminders.isEmpty()) {
            TextView empty = mutedText(I18n.t("Aucun rappel. Ajoutes-en un ci-dessous."));
            empty.setPadding(dp(2), dp(8), dp(2), dp(8));
            remindersBox.addView(empty);
        }

        journalBox.removeAllViews();
        if (state.journal.isEmpty()) {
            TextView empty = mutedText(I18n.t("Rien pour le moment : le bouton « Fait » d'un rappel journalisera l'entretien ici."));
            empty.setPadding(dp(2), dp(8), dp(2), dp(8));
            journalBox.addView(empty);
        } else {
            for (MaintenanceLogic.JournalEntry entry : state.journal) {
                TextView line = mutedText("✓ " + entry.reminderName + " · "
                        + formatDate(entry.doneAtMillis)
                        + (entry.totalHoursAtDone >= 0
                                ? I18n.t(" · à ") + MaintenanceLogic.formatHours(
                                        entry.totalHoursAtDone)
                                : ""));
                line.setPadding(dp(2), dp(5), dp(2), dp(5));
                journalBox.addView(line);
            }
        }
    }

    private View reminderCard(final PrinterProfiles.Profile profile,
                              final MaintenanceLogic.State state,
                              final MaintenanceLogic.Reminder reminder,
                              long now) {
        LinearLayout card = card();
        boolean due = MaintenanceLogic.isDue(
                reminder, state.cachedTotalHours, now);
        double remaining = MaintenanceLogic.remaining(
                reminder, state.cachedTotalHours, now);

        TextView name = new TextView(getContext());
        name.setText((due ? "⚠ " : "") + reminder.name);
        name.setTextColor(due ? COLOR_ORANGE : COLOR_TEXT);
        name.setTextSize(15);
        name.setTypeface(Typeface.DEFAULT_BOLD);
        card.addView(name);

        StringBuilder detail = new StringBuilder(
                MaintenanceLogic.thresholdLabel(reminder));
        if (due) {
            detail.append(I18n.t(" · à faire maintenant"));
        } else if (remaining >= 0) {
            detail.append(I18n.t(" · encore ")).append(
                    reminder.type == MaintenanceLogic.ThresholdType.DAYS
                            ? Math.ceil(remaining) + I18n.t(" jour(s)")
                            : MaintenanceLogic.formatHours(remaining));
        } else {
            detail.append(I18n.t(" · compteurs inconnus pour le moment"));
        }
        if (reminder.lastDoneAtMillis > 0) {
            detail.append(I18n.t("\nDernier : "))
                    .append(formatDate(reminder.lastDoneAtMillis));
        }
        TextView detailText = mutedText(detail.toString());
        detailText.setPadding(0, dp(4), 0, 0);
        card.addView(detailText);

        LinearLayout buttons = new LinearLayout(getContext());
        buttons.setOrientation(LinearLayout.HORIZONTAL);
        buttons.setPadding(0, dp(10), 0, 0);
        Button done = primaryButton(I18n.t("Fait"));
        done.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                synchronized (MaintenanceStore.class) {
                    MaintenanceLogic.State current =
                            MaintenanceStore.load(getContext(), profile.id);
                    for (MaintenanceLogic.Reminder candidate : current.reminders) {
                        if (candidate.id.equals(reminder.id)) {
                            MaintenanceLogic.markDone(current, candidate,
                                    current.cachedTotalHours,
                                    System.currentTimeMillis());
                            break;
                        }
                    }
                    MaintenanceStore.save(getContext(), profile.id, current);
                }
                Toast.makeText(getContext(),
                        reminder.name + I18n.t(" : noté, compteur remis à zéro."),
                        Toast.LENGTH_LONG).show();
                refresh();
            }
        });
        buttons.addView(done);
        buttons.addView(actionButton(I18n.t("Modifier"), new OnClickListener() {
            @Override public void onClick(View v) {
                showReminderForm(reminder);
            }
        }));
        buttons.addView(actionButton(I18n.t("Supprimer"), new OnClickListener() {
            @Override public void onClick(View v) {
                confirmDelete(profile, reminder);
            }
        }));
        card.addView(buttons);
        return cardWithMargin(card);
    }

    /** Formulaire ajout/modification : nom, type, seuil. */
    private void showReminderForm(final MaintenanceLogic.Reminder existing) {
        final PrinterProfiles.Profile profile =
                PrinterProfiles.active(getContext());
        if (profile == null) {
            return;
        }
        LinearLayout layout = new LinearLayout(getContext());
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(dp(20), dp(8), dp(20), dp(4));
        final EditText nameInput = new EditText(getContext());
        nameInput.setHint(I18n.t("Nom (ex. Filtre à air)"));
        nameInput.setSingleLine(true);
        nameInput.setTextColor(COLOR_TEXT);
        nameInput.setHintTextColor(COLOR_MUTED);
        if (existing != null) {
            nameInput.setText(existing.name);
        }
        layout.addView(nameInput);
        final EditText thresholdInput = new EditText(getContext());
        thresholdInput.setHint(I18n.t("Seuil (nombre)"));
        thresholdInput.setSingleLine(true);
        thresholdInput.setInputType(InputType.TYPE_CLASS_NUMBER
                | InputType.TYPE_NUMBER_FLAG_DECIMAL);
        thresholdInput.setTextColor(COLOR_TEXT);
        thresholdInput.setHintTextColor(COLOR_MUTED);
        if (existing != null) {
            double threshold = existing.threshold;
            thresholdInput.setText(threshold == Math.floor(threshold)
                    ? String.valueOf((long) threshold)
                    : String.valueOf(threshold));
        }
        layout.addView(thresholdInput);
        final String[] types = {I18n.t("Heures d'impression"), I18n.t("Jours")};
        final int[] selectedType = {existing != null
                && existing.type == MaintenanceLogic.ThresholdType.DAYS ? 1 : 0};
        TextView typeLabel = mutedText(I18n.t("Type de seuil : ")
                + types[selectedType[0]] + I18n.t(" (toucher pour changer)"));
        typeLabel.setPadding(0, dp(10), 0, dp(4));
        typeLabel.setClickable(true);
        typeLabel.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                selectedType[0] = 1 - selectedType[0];
                ((TextView) v).setText(I18n.t("Type de seuil : ")
                        + types[selectedType[0]] + I18n.t(" (toucher pour changer)"));
            }
        });
        layout.addView(typeLabel);

        new AlertDialog.Builder(getContext())
                .setTitle(existing == null ? I18n.t("Ajouter un rappel")
                        : I18n.t("Modifier le rappel"))
                .setView(layout)
                .setNegativeButton(I18n.t("Annuler"), null)
                .setPositiveButton(I18n.t("Enregistrer"),
                        new android.content.DialogInterface.OnClickListener() {
                            @Override public void onClick(
                                    android.content.DialogInterface dialog,
                                    int which) {
                                saveReminderForm(profile, existing,
                                        nameInput.getText().toString(),
                                        thresholdInput.getText().toString(),
                                        selectedType[0] == 1);
                            }
                        })
                .show();
    }

    private void saveReminderForm(PrinterProfiles.Profile profile,
                                  MaintenanceLogic.Reminder existing,
                                  String name, String thresholdText,
                                  boolean days) {
        String cleanName = name == null ? "" : name.trim();
        double threshold;
        try {
            threshold = Double.parseDouble(
                    thresholdText.trim().replace(',', '.'));
        } catch (Exception e) {
            Toast.makeText(getContext(), I18n.t("Seuil invalide : entre un nombre."),
                    Toast.LENGTH_LONG).show();
            return;
        }
        if (cleanName.isEmpty()) {
            Toast.makeText(getContext(), I18n.t("Donne un nom au rappel."),
                    Toast.LENGTH_LONG).show();
            return;
        }
        synchronized (MaintenanceStore.class) {
            MaintenanceLogic.State state =
                    MaintenanceStore.load(getContext(), profile.id);
            MaintenanceLogic.ThresholdType type = days
                    ? MaintenanceLogic.ThresholdType.DAYS
                    : MaintenanceLogic.ThresholdType.HOURS;
            if (existing == null) {
                MaintenanceLogic.Reminder reminder = MaintenanceLogic.reminder(
                        UUID.randomUUID().toString(), cleanName, type,
                        threshold, System.currentTimeMillis());
                // Nouveau rappel en heures : départ au total connu.
                if (type == MaintenanceLogic.ThresholdType.HOURS
                        && state.cachedTotalHours >= 0) {
                    reminder.hoursAtLastDone = state.cachedTotalHours;
                }
                state.reminders.add(reminder);
            } else {
                for (MaintenanceLogic.Reminder candidate : state.reminders) {
                    if (candidate.id.equals(existing.id)) {
                        candidate.name = cleanName;
                        candidate.type = type;
                        candidate.threshold =
                                MaintenanceLogic.sanitizeThreshold(threshold);
                        candidate.notified = false;
                        break;
                    }
                }
            }
            MaintenanceStore.save(getContext(), profile.id, state);
        }
        refresh();
    }

    private void confirmDelete(final PrinterProfiles.Profile profile,
                               final MaintenanceLogic.Reminder reminder) {
        new AlertDialog.Builder(getContext())
                .setTitle(I18n.t("Supprimer ce rappel ?"))
                .setMessage(reminder.name
                        + I18n.t("\nLe journal d'entretien est conservé."))
                .setNegativeButton(I18n.t("Non"), null)
                .setPositiveButton(I18n.t("Supprimer"),
                        new android.content.DialogInterface.OnClickListener() {
                            @Override public void onClick(
                                    android.content.DialogInterface dialog,
                                    int which) {
                                synchronized (MaintenanceStore.class) {
                                    MaintenanceLogic.State state =
                                            MaintenanceStore.load(
                                                    getContext(), profile.id);
                                    for (int i = state.reminders.size() - 1;
                                         i >= 0; i--) {
                                        if (state.reminders.get(i).id
                                                .equals(reminder.id)) {
                                            state.reminders.remove(i);
                                        }
                                    }
                                    MaintenanceStore.save(
                                            getContext(), profile.id, state);
                                }
                                refresh();
                            }
                        })
                .show();
    }

    /**
     * Ajustement manuel des compteurs, pour rattraper des
     * suppressions d'historique faites hors application
     * (Fluidd/Mainsail) ou avant la 7.13, non compensables
     * automatiquement. Heures et impressions à AJOUTER.
     */
    private void showCounterAdjustForm() {
        final PrinterProfiles.Profile profile =
                PrinterProfiles.active(getContext());
        if (profile == null) {
            return;
        }
        final MaintenanceLogic.State state =
                MaintenanceStore.load(getContext(), profile.id);
        LinearLayout layout = new LinearLayout(getContext());
        layout.setOrientation(LinearLayout.VERTICAL);
        layout.setPadding(dp(20), dp(8), dp(20), dp(4));
        TextView explain = mutedText(I18n.t("À utiliser seulement si des entrées d'historique ont été supprimées hors de l'application (Fluidd, Mainsail) ou avant la 7.13. Les suppressions depuis l'application sont déjà compensées toutes seules, ne les rajoute pas ici."));
        layout.addView(explain);
        final EditText hoursInput = new EditText(getContext());
        hoursInput.setHint(I18n.t("Heures à ajouter (ex. 12,5)"));
        hoursInput.setSingleLine(true);
        hoursInput.setInputType(InputType.TYPE_CLASS_NUMBER
                | InputType.TYPE_NUMBER_FLAG_DECIMAL);
        hoursInput.setTextColor(COLOR_TEXT);
        hoursInput.setHintTextColor(COLOR_MUTED);
        if (state.manualAdjustHours > 0) {
            hoursInput.setText(String.valueOf(state.manualAdjustHours)
                    .replace('.', ','));
        }
        layout.addView(hoursInput);
        final EditText countInput = new EditText(getContext());
        countInput.setHint(I18n.t("Impressions à ajouter (ex. 5)"));
        countInput.setSingleLine(true);
        countInput.setInputType(InputType.TYPE_CLASS_NUMBER);
        countInput.setTextColor(COLOR_TEXT);
        countInput.setHintTextColor(COLOR_MUTED);
        if (state.manualAdjustCount > 0) {
            countInput.setText(String.valueOf(state.manualAdjustCount));
        }
        layout.addView(countInput);
        new AlertDialog.Builder(getContext())
                .setTitle(I18n.t("Ajuster les compteurs"))
                .setView(layout)
                .setNegativeButton(I18n.t("Annuler"), null)
                .setPositiveButton(I18n.t("Enregistrer"),
                        new android.content.DialogInterface.OnClickListener() {
                            @Override public void onClick(
                                    android.content.DialogInterface dialog,
                                    int which) {
                                double hours;
                                int count;
                                try {
                                    String h = hoursInput.getText()
                                            .toString().trim()
                                            .replace(',', '.');
                                    String c = countInput.getText()
                                            .toString().trim();
                                    hours = h.isEmpty() ? 0
                                            : Double.parseDouble(h);
                                    count = c.isEmpty() ? 0
                                            : Integer.parseInt(c);
                                } catch (Exception e) {
                                    Toast.makeText(getContext(),
                                            I18n.t("Nombres invalides."),
                                            Toast.LENGTH_LONG).show();
                                    return;
                                }
                                if (hours < 0 || count < 0
                                        || Double.isNaN(hours)) {
                                    Toast.makeText(getContext(),
                                            I18n.t("Valeurs positives seulement."),
                                            Toast.LENGTH_LONG).show();
                                    return;
                                }
                                synchronized (MaintenanceStore.class) {
                                    MaintenanceLogic.State current =
                                            MaintenanceStore.load(
                                                    getContext(), profile.id);
                                    if (current.cachedTotalHours >= 0) {
                                        current.cachedTotalHours += hours
                                                - current.manualAdjustHours;
                                        current.cachedPrintCount += count
                                                - current.manualAdjustCount;
                                    }
                                    current.manualAdjustHours = hours;
                                    current.manualAdjustCount = count;
                                    MaintenanceStore.saveCommit(
                                            getContext(), profile.id,
                                            current);
                                }
                                refresh();
                                refreshCounters();
                            }
                        })
                .show();
    }

    /** Entretien des têtes (comme Bridge 0.71) : une barre par tête et une pour toutes. */
    private void renderHeadMaintenance(final PrinterProfiles.Profile profile) {
        headBox.removeAllViews();
        headBox.addView(sectionTitle(I18n.t("Entretien des têtes")));
        HeadMaintenanceLogic.Stats st = MaintenanceStore.loadHeadStats(getContext(), profile.id);
        if (st == null) {
            TextView none = mutedText(I18n.t("Compteurs des têtes pas encore lus : la U1 doit être joignable (firmware récent)."));
            none.setPadding(0, dp(6), 0, 0);
            headBox.addView(none);
            return;
        }
        int level = st.level();
        TextView status = new TextView(getContext());
        status.setText(HeadMaintenanceLogic.statusText(level));
        status.setTextSize(15);
        status.setTypeface(Typeface.DEFAULT_BOLD);
        status.setTextColor(levelColor(level));
        status.setPadding(0, dp(6), 0, dp(4));
        headBox.addView(status);
        for (int i = 0; i < 4; i++) {
            if (st.switchCount[i] < 0) {
                continue;
            }
            String extra = "";
            if (st.retryCount[i] > 0 || st.errorCount[i] > 0) {
                extra = " · " + I18n.t("reprises ") + Math.max(0, st.retryCount[i])
                        + " · " + I18n.t("erreurs ") + Math.max(0, st.errorCount[i]);
            }
            headBox.addView(maintenanceBar("T" + (i + 1), st.sinceMaintenance(i), st.headThreshold, extra));
        }
        headBox.addView(maintenanceBar(I18n.t("Toutes les têtes"), st.totalSinceMaintenance(), st.totalThreshold, ""));

        final Button done = secondaryButton(I18n.t("Entretien fait"));
        done.setOnClickListener(new OnClickListener() {
            @Override public void onClick(View v) {
                if (!resetArmed) {
                    resetArmed = true;
                    done.setText(I18n.t("Confirmer : compteurs d'entretien à zéro"));
                    return;
                }
                resetArmed = false;
                done.setEnabled(false);
                final Context appContext = getContext().getApplicationContext();
                new Thread(new Runnable() {
                    @Override public void run() {
                        final String error = MaintenanceStore.resetHeadMaintenance(appContext, profile);
                        new Handler(Looper.getMainLooper()).post(new Runnable() {
                            @Override public void run() {
                                android.widget.Toast.makeText(getContext(), error == null
                                        ? I18n.t("Compteurs d'entretien des têtes remis à zéro.") : error,
                                        android.widget.Toast.LENGTH_LONG).show();
                                refresh();
                            }
                        });
                    }
                }, "head-maintenance-reset").start();
            }
        });
        LinearLayout.LayoutParams doneParams = new LinearLayout.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        doneParams.topMargin = dp(10);
        headBox.addView(done, doneParams);

        android.widget.Switch notify = new android.widget.Switch(getContext());
        notify.setText(I18n.t("Me prévenir quand l'entretien approche"));
        notify.setTextColor(COLOR_TEXT);
        notify.setChecked(MaintenanceStore.headNotifyEnabled(getContext()));
        notify.setOnCheckedChangeListener(new android.widget.CompoundButton.OnCheckedChangeListener() {
            @Override public void onCheckedChanged(android.widget.CompoundButton b, boolean on) {
                MaintenanceStore.setHeadNotifyEnabled(getContext(), on);
            }
        });
        notify.setPadding(0, dp(10), 0, dp(4));
        headBox.addView(notify);

        java.util.List<ToolChangeLogic.Record> records = ToolChangeLogic.records(getContext(), profile.id);
        if (!records.isEmpty()) {
            TextView recent = mutedText(I18n.t("Changements de tête des dernières impressions"));
            recent.setTypeface(Typeface.DEFAULT_BOLD);
            recent.setPadding(0, dp(10), 0, dp(2));
            headBox.addView(recent);
            for (int i = 0; i < records.size() && i < 5; i++) {
                ToolChangeLogic.Record r = records.get(i);
                String name = r.filename;
                int slash = name.lastIndexOf('/');
                if (slash >= 0) {
                    name = name.substring(slash + 1);
                }
                TextView line = mutedText(name + " · " + HeadMaintenanceLogic.changesLabel(r.changes));
                line.setTextSize(12);
                line.setPadding(0, dp(2), 0, dp(2));
                headBox.addView(line);
            }
        }
    }

    private int levelColor(int level) {
        if (level == HeadMaintenanceLogic.LEVEL_NOW) {
            return Color.rgb(232, 105, 94);
        }
        if (level == HeadMaintenanceLogic.LEVEL_SOON) {
            return Color.rgb(240, 167, 60);
        }
        return Color.rgb(34, 179, 165);
    }

    private View maintenanceBar(String label, int count, int threshold, String extra) {
        LinearLayout box = new LinearLayout(getContext());
        box.setOrientation(LinearLayout.VERTICAL);
        box.setPadding(0, dp(8), 0, 0);
        TextView text = new TextView(getContext());
        text.setText(label + "   " + String.format(java.util.Locale.FRANCE, "%,d / %,d", Math.max(0, count), threshold) + extra);
        text.setTextColor(COLOR_TEXT);
        text.setTextSize(13);
        box.addView(text);
        int level = HeadMaintenanceLogic.levelOf(count, threshold);
        float ratio = threshold <= 0 ? 0f : Math.min(1f, Math.max(0, count) / (float) threshold);
        LinearLayout track = new LinearLayout(getContext());
        GradientDrawable trackBg = new GradientDrawable();
        trackBg.setColor(Color.rgb(53, 56, 61));
        trackBg.setCornerRadius(dp(4));
        track.setBackground(trackBg);
        View fill = new View(getContext());
        GradientDrawable fillBg = new GradientDrawable();
        fillBg.setColor(levelColor(level));
        fillBg.setCornerRadius(dp(4));
        fill.setBackground(fillBg);
        track.addView(fill, new LinearLayout.LayoutParams(0, dp(8), Math.max(0.001f, ratio)));
        track.addView(new View(getContext()), new LinearLayout.LayoutParams(0, dp(8), Math.max(0.001f, 1f - ratio)));
        LinearLayout.LayoutParams tp = new LinearLayout.LayoutParams(LayoutParams.MATCH_PARENT, dp(8));
        tp.topMargin = dp(4);
        box.addView(track, tp);
        return box;
    }

    private void refreshCounters() {
        if (refreshing) {
            return;
        }
        final PrinterProfiles.Profile profile =
                PrinterProfiles.active(getContext());
        if (profile == null) {
            return;
        }
        refreshing = true;
        final Context appContext = getContext().getApplicationContext();
        new Thread(new Runnable() {
            @Override public void run() {
                MaintenanceStore.refreshCounters(appContext, profile);
                new Handler(Looper.getMainLooper()).post(new Runnable() {
                    @Override public void run() {
                        refreshing = false;
                        refresh();
                    }
                });
            }
        }, "maintenance-counters").start();
    }

    private static String formatDate(long millis) {
        return new SimpleDateFormat("d MMM yyyy", Locale.FRANCE)
                .format(new Date(millis));
    }

    // ------------------------------------------------------------ Fabriques

    private TextView mutedText(String text) {
        TextView view = new TextView(getContext());
        view.setText(text);
        view.setTextColor(COLOR_MUTED);
        view.setTextSize(13);
        return view;
    }

    private TextView sectionTitle(String text) {
        TextView title = new TextView(getContext());
        title.setText(text);
        title.setTextColor(COLOR_TEXT);
        title.setTextSize(15);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        return title;
    }

    private LinearLayout card() {
        LinearLayout card = new LinearLayout(getContext());
        card.setOrientation(LinearLayout.VERTICAL);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(COLOR_CARD);
        bg.setCornerRadius(dp(16));
        bg.setStroke(dp(1), COLOR_CARD_BORDER);
        card.setBackground(bg);
        card.setPadding(dp(16), dp(14), dp(16), dp(14));
        return card;
    }

    private void addCard(View card) {
        content.addView(cardWithMargin(card));
    }

    private View cardWithMargin(View card) {
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LayoutParams.MATCH_PARENT, LayoutParams.WRAP_CONTENT);
        params.topMargin = dp(12);
        card.setLayoutParams(params);
        return card;
    }

    private Button primaryButton(String text) {
        Button button = new Button(getContext());
        button.setText(text);
        button.setAllCaps(false);
        button.setTextColor(Color.rgb(6, 32, 29));
        button.setTypeface(Typeface.DEFAULT_BOLD);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(COLOR_BLUE);
        bg.setCornerRadius(dp(12));
        button.setBackground(bg);
        button.setPadding(dp(18), dp(8), dp(18), dp(8));
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT);
        params.rightMargin = dp(8);
        button.setLayoutParams(params);
        return button;
    }

    private Button secondaryButton(String text) {
        Button button = new Button(getContext());
        button.setText(text);
        button.setAllCaps(false);
        button.setTextColor(COLOR_TEXT);
        GradientDrawable bg = new GradientDrawable();
        bg.setColor(Color.rgb(53, 56, 61));
        bg.setCornerRadius(dp(12));
        button.setBackground(bg);
        button.setPadding(dp(16), dp(10), dp(16), dp(10));
        return button;
    }

    private Button actionButton(String text, OnClickListener listener) {
        Button button = secondaryButton(text);
        button.setTextSize(13);
        button.setOnClickListener(listener);
        LinearLayout.LayoutParams params = new LinearLayout.LayoutParams(
                LayoutParams.WRAP_CONTENT, LayoutParams.WRAP_CONTENT);
        params.rightMargin = dp(8);
        button.setLayoutParams(params);
        return button;
    }

    private int dp(int value) {
        return Math.round(value * getResources().getDisplayMetrics().density);
    }
}
