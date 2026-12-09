"""0.68.0 : outils des tests pour multiACE 1.99. En 1.99, le mode multi passe par le planificateur « par tête » : plans
loadout (Comme chargé) / optimize / layer / color, cibles « slot-<ace>-<voie> », et le fichier préparé porte les marques
de restauration (« ;MA+ », « ;MA~ », dernière ligne « ; multiACE original: »). Avant (1.91…1.97) : plan « slicer »
(Comme tranché), mapping avec « slot » = {ace, slot}, bobines imposées en ace*4+voie.
Usage : exec(open("/home/claude/prive/test/v199.py").read())"""


def HM(rep):
    """Rapport « par tête » (mode tête, ou mode multi avec multiACE 1.99+)."""
    return bool((rep or {}).get("head_mode"))


def BASE(rep):
    """Le plan de base : « Comme chargé » (loadout) en 1.99, « Comme tranché » (slicer) avant."""
    return "loadout" if "loadout" in ((rep or {}).get("plans") or {}) else "slicer"


def slot_of(m):
    """La bobine d'une ligne de mapping, au format d'avant ({ace, slot}) quel que soit le planificateur."""
    s = (m or {}).get("slot")
    if isinstance(s, dict):
        return s
    tid = str((m or {}).get("target_id") or "")
    if tid.startswith("slot-"):
        a, v = tid.split("-")[1:3]
        return {"ace": int(a), "slot": int(v)}
    return None


def forced_for(rep, forced):
    """Bobines imposées au format de la version : {t: ace*4+voie} avant 1.99, {t: "slot-a-v"} en 1.99."""
    if not HM(rep):
        return dict(forced)
    return {str(t): ("slot-%d-%d" % (v // 4, v % 4) if isinstance(v, int) else v) for t, v in forced.items()}


def strip_marks(t):
    """Le texte d'un fichier préparé sans les marques de restauration de multiACE 1.99 (rien à retirer avant)."""
    out = []
    for line in t.split("\n"):
        if line.startswith("; multiACE original:") or line.startswith(" ;MA~ "):
            continue
        if line.endswith(" ;MA+"):
            line = line[:-len(" ;MA+")]
        k = line.find(" ;MA~ ")
        if k >= 0:
            line = line[:k]
        out.append(line)
    return "\n".join(out)
