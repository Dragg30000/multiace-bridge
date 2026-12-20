package fr.dragg.multiacebridge;

import java.util.List;

import java.util.Locale;

/**
 * Affectation des couleurs avant impression (v9.7), logique pure.
 *
 * Chaque couleur/filament du projet est assigné à une tête précise
 * T1-T4 ; on montre la bobine ACE réelle présente sur cette tête
 * (état MultiACE déjà lu par l'Accueil) et on avertit si la tête
 * est vide ou si la matière de la bobine diffère de celle du
 * modèle.
 *
 * Après tranchage, changer de tête n'est PAS appliqué en réécrivant
 * le G-code : le fichier contient des macros par extrudeur avec
 * températures liées à l'index (SM_PRINT_AUTO_FEED EXTRUDER=n,
 * SM_PRINT_FLOW_CALIBRATE / SM_PRINT_START_LINE INDEX=n
 * TARGET_TEMP=…, M104/M109 T=n, listes filament_colour/type par
 * extrudeur lues par MultiACE). Un remapping des seuls T0-T3
 * chaufferait les mauvaises têtes. Tout changement après tranchage
 * impose donc de re-trancher avec le nouveau mapping
 * (mappingChanged ci-dessous, prouvé par ColorAssignmentLogicTest).
 */
final class ColorAssignmentLogic {

    static final int HEAD_COUNT = 4;

    /** Bobine réelle d'une tête, d'après l'état MultiACE. */
    static final class HeadSpool {
        int head;                 // 0-based, affiché T(head+1)
        boolean stateKnown;       // l'état de cette tête est connu
        boolean present;          // une bobine alimente la tête
        String material = "";
        String color = "";        // "#RRGGBB" ou ""
        String sourceLabel = "";  // "MMU 1 · emplacement 3", I18n.t("chargé à la main")…
    }

    enum Warning { OK, ABSENT, MATERIAL_MISMATCH, UNKNOWN }

    private ColorAssignmentLogic() {
    }

    /**
     * Bobine de chaque tête T1-T4. Priorité : tête déclarée par
     * MultiACE (matière/couleur + ACE/emplacement source), sinon
     * identité manuelle par tête (chargement sans ACE). Sans donnée
     * pour une tête, stateKnown reste faux : on n'affirme jamais
     * « vide » sans preuve.
     */
    static HeadSpool[] resolveHeads(AceStateParser.State state) {
        HeadSpool[] heads = new HeadSpool[HEAD_COUNT];
        for (int i = 0; i < HEAD_COUNT; i++) {
            HeadSpool spool = new HeadSpool();
            spool.head = i;
            heads[i] = spool;
            if (state == null || !state.hasData()) {
                continue;
            }
            AceStateParser.Toolhead toolhead = state.toolheadAt(i);
            if (toolhead != null) {
                spool.stateKnown = true;
                if (toolhead.hasFilament()) {
                    spool.present = true;
                    spool.material = safe(toolhead.material);
                    spool.color = safe(toolhead.color);
                    if (toolhead.sourceAce >= 0
                            && toolhead.sourceSlot >= 0) {
                        spool.sourceLabel = "MMU "
                                + state.displayIndex(toolhead.sourceAce)
                                + I18n.t(" · emplacement ")
                                + state.displayIndex(toolhead.sourceSlot);
                    }
                }
                continue;
            }
            String manualMaterial = i < state.manualMaterial.length
                    ? safe(state.manualMaterial[i]) : "";
            if (!manualMaterial.isEmpty()) {
                spool.stateKnown = true;
                spool.present = true;
                spool.material = manualMaterial;
                spool.color = i < state.manualColor.length
                        ? safe(state.manualColor[i]) : "";
                spool.sourceLabel = I18n.t("chargé à la main");
            }
        }
        return heads;
    }

    /** Avertissement pour une couleur du modèle sur cette tête. */
    static Warning warningFor(String modelMaterial, HeadSpool spool) {
        if (spool == null || !spool.stateKnown) {
            return Warning.UNKNOWN;
        }
        if (!spool.present) {
            return Warning.ABSENT;
        }
        if (!safe(modelMaterial).isEmpty()
                && !spool.material.isEmpty()
                && !materialsMatch(modelMaterial, spool.material)) {
            return Warning.MATERIAL_MISMATCH;
        }
        return Warning.OK;
    }

    /**
     * Même famille de matière : « PLA Basic » = « PLA », mais
     * « PLA-CF » ≠ « PLA » (réglages différents). On compare le
     * premier mot, ponctuation retirée, casse ignorée.
     */
    static boolean materialsMatch(String a, String b) {
        String left = normalizeMaterial(a);
        String right = normalizeMaterial(b);
        return !left.isEmpty() && left.equals(right);
    }

    private static String normalizeMaterial(String material) {
        String value = safe(material).trim().toUpperCase(Locale.ROOT);
        int space = value.indexOf(' ');
        if (space > 0) {
            value = value.substring(0, space);
        }
        return value.replaceAll("[^A-Z0-9+]", "");
    }

    /** Ligne bobine : « T2 : ACE 1 · emplacement 3 · PLA #FF0000 ». */
    static String spoolLine(HeadSpool spool) {
        String head = "T" + (spool.head + 1);
        if (!spool.stateKnown) {
            return head + I18n.t(" : état MMU inconnu");
        }
        if (!spool.present) {
            return head + I18n.t(" : aucune bobine");
        }
        StringBuilder text = new StringBuilder(head).append(" : ");
        if (!spool.sourceLabel.isEmpty()) {
            text.append(spool.sourceLabel).append(" · ");
        }
        if (!spool.material.isEmpty()) {
            text.append(spool.material).append(' ');
        }
        text.append(spool.color);
        return text.toString().trim();
    }

    /** Texte d'avertissement, "" si tout va bien. */
    static String warningText(String modelMaterial, HeadSpool spool) {
        switch (warningFor(modelMaterial, spool)) {
            case ABSENT:
                return I18n.t("⚠ Aucune bobine sur T") + (spool.head + 1)
                        + I18n.t(" : charge une bobine ou choisis une autre tête.");
            case MATERIAL_MISMATCH:
                return I18n.t("⚠ Matière différente : le modèle demande ")
                        + safe(modelMaterial) + I18n.t(", la bobine sur T")
                        + (spool.head + 1) + I18n.t(" est en ") + spool.material
                        + I18n.t(" (températures du modèle).");
            case UNKNOWN:
                return I18n.t("État MMU inconnu : vérifie la bobine sur T")
                        + (spool.head + 1) + I18n.t(" avant d'imprimer.");
            default:
                return "";
        }
    }

    /** Tête suivante au toucher, T1→T2→T3→T4→T1. */
    static int nextHead(int head) {
        return ((head % HEAD_COUNT) + HEAD_COUNT + 1) % HEAD_COUNT;
    }

    /** Mapping identité : le filament i part sur la tête i. */
    static int[] identityMapping(int count) {
        int[] mapping = new int[Math.max(0, count)];
        for (int i = 0; i < mapping.length; i++) {
            mapping[i] = i;
        }
        return mapping;
    }

    /**
     * Vrai si l'affectation voulue diffère de celle déjà figée
     * (conversion ou tranchage). Dans ce cas l'impression du
     * fichier existant est bloquée : re-conversion / re-tranchage
     * obligatoire, jamais de réécriture du G-code.
     */
    static boolean mappingChanged(int[] frozen, int[] wanted) {
        if (frozen == null || wanted == null) {
            return frozen != wanted;
        }
        if (frozen.length != wanted.length) {
            return true;
        }
        for (int i = 0; i < frozen.length; i++) {
            if (frozen[i] != wanted[i]) {
                return true;
            }
        }
        return false;
    }

    /**
     * Deux couleurs du modèle (parmi les 4 premières) sur la même
     * tête : une seule bobine imprimera les deux. Au-delà de 4
     * couleurs la fusion est forcée et déjà signalée ailleurs.
     */
    static boolean duplicateHeadAmongFirstFour(int[] mapping) {
        if (mapping == null) {
            return false;
        }
        int count = Math.min(HEAD_COUNT, mapping.length);
        for (int i = 0; i < count; i++) {
            for (int j = i + 1; j < count; j++) {
                if (mapping[i] == mapping[j]) {
                    return true;
                }
            }
        }
        return false;
    }

    /**
     * Proposition au lancement (idée de la carte Home Assistant
     * Ironoxx/ha-snapmaker-u1-card, MIT) : chaque filament du G-code
     * sur la tête chargée la plus proche (matière puis couleur), une
     * tête par filament tant que possible ; sinon la tête tranchée.
     */
    static int[] proposeHeads(List<String> colors, List<String> materials, HeadSpool[] heads) {
        int count = colors == null ? 0 : Math.min(HEAD_COUNT, colors.size());
        int[] out = identityMapping(count);
        if (heads == null) {
            return out;
        }
        boolean[] taken = new boolean[HEAD_COUNT];
        for (int f = 0; f < count; f++) {
            List<String> c = new java.util.ArrayList<>();
            List<String> m = new java.util.ArrayList<>();
            List<Integer> idx = new java.util.ArrayList<>();
            for (HeadSpool h : heads) {
                if (h != null && h.present && !taken[h.head] && !h.color.isEmpty()) {
                    c.add(h.color);
                    m.add(h.material);
                    idx.add(h.head);
                }
            }
            String mat = materials != null && f < materials.size() ? materials.get(f) : "";
            int best = MakerWorldLogic.nearestSpoolIndex(colors.get(f), mat, c, m);
            if (best >= 0) {
                out[f] = idx.get(best);
                taken[out[f]] = true;
            } else if (!taken[f]) {
                taken[f] = true;
            }
        }
        return out;
    }

    /** Commande firmware du lancement : filament (tête tranchée) → tête réelle, options. */
    static String taskParametersCommand(int[] wanted, boolean bed, boolean flow, boolean cam) {
        StringBuilder b = new StringBuilder("SET_PRINT_TASK_PARAMETERS MAP_TABLE=[");
        for (int i = 0; wanted != null && i < wanted.length; i++) {
            b.append(i > 0 ? "," : "").append('[').append(i).append(',').append(wanted[i]).append(']');
        }
        b.append("] BED_LEVEL=").append(bed ? 1 : 0)
                .append(" FLOW_CALIBRATE=").append(flow ? 1 : 0)
                .append(" TIME_LAPSE_CAMERA=").append(cam ? 1 : 0);
        return b.toString();
    }

    private static String safe(String value) {
        return value == null ? "" : value.trim();
    }
}
