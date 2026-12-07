"""0.65.1 : multiACE 1.99, marques de restauration. Fausse U1 servant le vrai code de multiACE : main (1.99 pré-version)
et v1.91 (sans marques). Vérifie : le fichier préparé par Bridge (toutes ses étapes) porte les marques, imprime
exactement la même chose qu'avant, et le code de la U1 retrouve l'export d'OrcaSlicer ; un fichier déjà préparé est
remis en état d'export avant l'analyse ; l'étape d'export ne l'ignore plus ; rien ne change avec une U1 plus ancienne."""
import sys, os, re, time, types, subprocess, shutil
exec(open("/home/claude/prive/test/u1code_test.py").read().split("plans = {k")[0])     # mb, c, g, host, SRC, LIVE, UP


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        sys.exit(1)


def git_src(ref):
    def gs(p):
        try:
            return subprocess.check_output(["git", "-C", "/home/claude/src/multiACE", "show", "%s:multiace/%s" % (ref, p)],
                                           stderr=subprocess.DEVNULL).decode()
        except subprocess.CalledProcessError:
            return None
    out = {k: gs(p) for k, p in (("postprocess", "tools/post_process_virtual_toolheads.py"),
                                 ("core", "web/backend/preflight_core.py"), ("swap_cost", "tools/swap_cost.py"))}
    return {k: v for k, v in out.items() if v is not None}


def use(ref):
    SRC.clear(); SRC.update(git_src(ref)); mb._u1code.update(sha=None)


def text(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


EXPORT = text("/tmp/g/real.gcode")
# export « plateau entier » (comme u1full_test) pour que le maillage sur la zone imprimée change une ligne
full = g + ".full.gcode"
open(full, "w", encoding="utf-8").write(re.sub(r"^BED_MESH_CALIBRATE mesh_min=.*$", "BED_MESH_CALIBRATE PROBE_COUNT=11,11",
                                               EXPORT, count=1, flags=re.M))
FULL = text(full)
PREFS = {"bed": True, "zone": True, "flow": True, "flow_heads": [0], "cam": False, "soft": True, "unload_heads": [0, 1, 2, 3]}

# ---------------------------------------------------------------- 1. multiACE 1.99 (main) : marques écrites
use("main")
rep, live, sha = mb.u1_report(c, full, "real.gcode")
caps = mb._u1code["caps"]
ok(caps.get("journal") and caps.get("restore"), "code de la U1 en 1.99 : journal et restauration reconnus (%s)" % sha)
ok(not rep.get("restored"), "export normal : rien à remettre en état")
t0 = time.time()
final = mb.u1_prepare(c, full, "real.gcode", "slicer", PREFS, mb._signature(live))
dt_marks = time.time() - t0
final = shutil.copy(final, g + ".marked.gcode")       # les fichiers de u1run servent à la préparation suivante
out = text(final)
ok(mb._RESTORE["ok"] is True and out.rstrip("\n").splitlines()[-1].startswith("; multiACE original: sha1="),
   "fichier préparé : dernière ligne « ; multiACE original: sha1=… »")
ok(";MA+" in out and ";MA~ " in out, "lignes ajoutées « ;MA+ » et changées « ;MA~ <ligne d'origine> »")
for mark, what in (("; multiACE preflight prefs:", "préférences de lancement (code de la U1)"),
                   ("; multiACE Bridge skipped: ", "flux limité aux têtes cochées"),
                   ("maillage limite a la zone imprimee", "maillage sur la zone imprimée"),
                   ("deplacement doux vers la ligne d'amorce", "départ en douceur"),
                   ("; multiACE Bridge: unload at print end", "déchargement à la fin")):
    ok(mark in out, "étape présente dans le fichier marqué : %s" % what)
ok(text(full) == FULL, "export d'OrcaSlicer jamais modifié")

# le G-code imprimé ne change pas : sans les marques, c'est exactement le fichier sans journal
def strip_marks(t):
    res = []
    for line in t.split("\n"):
        if line.startswith("; multiACE original:") or line.startswith(" ;MA~ "):
            continue                     # dernière ligne, et lignes d'origine retirées en fin de fichier
        if line.endswith(" ;MA+"):
            line = line[:-len(" ;MA+")]
        k = line.find(" ;MA~ ")
        if k >= 0:
            line = line[:k]
        res.append(line)
    return "\n".join(res)


mb._u1code["caps"] = dict(caps, journal=False)
t0 = time.time()
plain = text(mb.u1_prepare(c, full, "real.gcode", "slicer", PREFS, mb._signature(live)))
dt_plain = time.time() - t0
mb._u1code["caps"] = caps
ok(mb._RESTORE["ok"] is None and "; multiACE original:" not in plain and ";MA+" not in plain, "sans journal : aucune marque")
ok(strip_marks(out) == plain, "marques retirées : exactement le G-code d'une préparation sans journal (%d lignes)" % len(plain.split("\n")))
print("INFO préparation de %d lignes : %.1f s avec marques, %.1f s sans" % (len(plain.split("\n")), dt_marks, dt_plain))
ok(dt_marks < max(60, dt_plain * 3), "temps de préparation raisonnable avec les marques")

# le code de la U1 retrouve l'export d'OrcaSlicer
pp, core = mb._u1code["pp"], mb._u1code["core"]
back = g + ".back"
res, why = pp.restore_original_to_file(final, back)
ok(res and text(back) == FULL, "code de la U1 : export d'OrcaSlicer retrouvé à l'identique (somme de contrôle)")
ok(core.used_ace_slots_file(final) == core.used_ace_slots_file(mb.u1_prepare(c, full, "real.gcode", "slicer", PREFS, mb._signature(live))),
   "voies utilisées lues pareil avec les marques")
ok("décharge T1, T2" in mb.end_unload_note(final, PREFS) or "décharge T" in mb.end_unload_note(final, PREFS),
   "message « À la fin, multiACE décharge … » toujours trouvé : %s" % mb.end_unload_note(final, PREFS).strip())
ok(mb.launch_prefs(core, final) == {"bed_mesh": True, "camera": False, "flow_cal": True}, "préférences de lancement lues sur la marque")
ok(mb.autoload_heads(final) is not None, "bloc de chargement automatique lu")
facts = mb.gcode_facts(final)
ok(facts["processed"] and facts["restorable"], "fichier marqué : déjà traité ET restaurable")
ok(not mb.gcode_facts(full)["processed"], "export normal : pas traité")

# ---------------------------------------------------------------- 2. fichier déjà préparé : remis en état avant l'analyse
again = g + ".again.gcode"
open(again, "w", encoding="utf-8").write(out)
rep2, live2, _ = mb.u1_report(c, again, "again.gcode")
ok(rep2.get("restored") and text(again) == FULL, "fichier marqué : remis en état d'export par la U1, puis analysé")
ok(rep2.get("plans") and sorted(rep2["plans"]) == sorted(rep["plans"]), "nouvelle proposition calculée (plans %s)" % sorted(rep2["plans"]))
final2 = mb.u1_prepare(c, again, "again.gcode", "slicer", PREFS, mb._signature(live2))
ok(strip_marks(text(final2)) == strip_marks(out), "préparé à nouveau : même résultat")
rep3, _l, _s = mb.u1_report(c, again, "again.gcode")
ok(not rep3.get("restored"), "deuxième lecture : rien à remettre en état")
# fichier marqué puis modifié : la U1 refuse, message clair
bad = g + ".bad.gcode"
lines = out.split("\n"); k = next(i for i, l in enumerate(lines) if l.startswith("G1 ") and ";" not in l and i > 5000)
lines[k] = lines[k] + " X1"
open(bad, "w", encoding="utf-8").write("\n".join(lines))
try:
    mb.u1_report(c, bad, "bad.gcode"); ok(False, "fichier modifié accepté")
except mb.MultiAceError as e:
    ok("ne retrouve pas l'export" in str(e) and "réexporte" in str(e), "fichier marqué puis modifié : %s" % e)
ok(text(bad) == "\n".join(lines), "fichier refusé laissé tel quel")
# fenêtre : bandeau gardé aux relectures
open(again, "w", encoding="utf-8").write(out)
W = mb._U1PF; sent = []; W._send = lambda d: sent.append(d)
W.start(again, "again.gcode", host, delay=0)
for _ in range(120):
    time.sleep(0.25)
    if sent and sent[-1].get("report"):
        break
ok(sent and sent[-1].get("banner") == mb.RESTORED_TXT, "fenêtre : « Ce fichier avait déjà été préparé par multiACE… »")
W._post_quiet = lambda d: sent.append(d)
W.start(again, "again.gcode", host, delay=0, quiet=True)
ok(sent[-1].get("banner") == mb.RESTORED_TXT and not sent[-1]["report"].get("restored"), "relecture : bandeau gardé")
mb._LANG["v"] = "en"
en = mb.tr(mb.RESTORED_TXT); en2 = mb.tr("ce fichier a déjà été préparé par multiACE et le code de la U1 ne retrouve pas "
                                       "l'export d'OrcaSlicer (checksum does not match) : réexporte-le depuis OrcaSlicer")
mb._LANG["v"] = "fr"
ok(en.startswith("This file had already been prepared") and "(checksum does not match)" in en2 and en2.startswith("this file"),
   "textes traduits : %s / %s" % (en[:40], en2[:60]))

# ---------------------------------------------------------------- 3. étape d'export
calls = []
orca_ns = sys.modules["orca"]
R = types.SimpleNamespace(success=lambda *a: ("success",) + a, failure=lambda *a: ("failure",) + a,
                          skipped=lambda *a: ("skipped",) + a)
orca_ns.ExecutionResult = R; orca_ns.PluginResult = types.SimpleNamespace(RecoverableError="R", FatalError="F")
orca_ns.slicing.Step = types.SimpleNamespace(psGCodePostProcess="pp")
mb.orca = orca_ns
mb.target_host = lambda ctx: host
real_start = W.start
W.start = lambda *a, **k: calls.append(a)
pipe = mb.SendToPreflight(); pipe.get_config = lambda: "{}"
def run(path, nm):
    mb._recent_sends.clear()
    return pipe.execute(types.SimpleNamespace(step="pp", gcode_path=path, host="File", output_name=nm, config_value=lambda k: ""))
r = run(final, "deja.gcode")
ok(r[0] == "success" and calls and text(mb.last_gcode_paths()[0]) == out, "export déjà préparé AVEC marques : plus ignoré, part dans la fenêtre (%s)" % (r[1:],))
use("v1.91"); plain191 = None
mb._u1code.update(sha=None)
rep_o, live_o, _ = mb.u1_report(c, g, "real.gcode")
plain191 = shutil.copy(mb.u1_prepare(c, g, "real.gcode", "slicer", {"bed": True}, mb._signature(live_o)), g + ".v191.gcode")
calls.clear(); r = run(plain191, "ancien.gcode")
ok(r[0] == "skipped" and not calls, "export déjà préparé SANS marques (multiACE 1.91) : ignoré comme avant")
calls.clear(); r = run(g, "real.gcode")
ok(r[0] == "success" and calls, "export normal : fenêtre comme avant")
W.start = real_start

# ---------------------------------------------------------------- 4. U1 plus ancienne : rien ne change
ok(not mb._u1code["caps"].get("journal") and not mb._u1code["caps"].get("restore"), "multiACE 1.91 : ni journal ni restauration")
t191 = text(plain191)
ok("; multiACE original:" not in t191 and ";MA+" not in t191 and mb._RESTORE["ok"] is None, "multiACE 1.91 : fichier sans marques")
o2 = mb.u1_prepare(c, full, "real.gcode", "slicer", PREFS, mb._signature(live_o))
ok("deplacement doux" in text(o2) and "unload at print end" in text(o2) and mb.end_unload_note(o2, PREFS).startswith(" À la fin"),
   "multiACE 1.91 : étapes de Bridge comme avant")
try:
    open(again, "w", encoding="utf-8").write(out); mb.u1_report(c, again, "x.gcode"); ok(False, "1.91 accepte un fichier traité")
except mb.MultiAceError as e:
    ok("already" in str(e).lower() or "processed" in str(e).lower(), "multiACE 1.91 : fichier déjà préparé refusé par son Preflight, comme avant")
# un journal qui échoue : le fichier part sans marques
use("main"); mb.u1_code(c)
real_fin = mb._u1code["core"].finish_restore
mb._u1code["core"].finish_restore = lambda j, s, cur, nxt: cur
o3 = mb.u1_prepare(c, full, "real.gcode", "slicer", PREFS, mb._signature(mb.u1_report(c, full, "real.gcode")[1]))
ok(mb._RESTORE["ok"] is False and "; multiACE original:" not in text(o3) and strip_marks(text(o3)) == plain,
   "marques impossibles : fichier sans marques, impression identique")
mb._u1code["core"].finish_restore = real_fin

# ---------------------------------------------------------------- 4b. 0.67.10 : première 1.99-pre (avec _jio) et 1.99-pre du 6/12 (sans _jio)
for ref, has_jio in (("c456883", True), ("main", False)):
    use(ref); mb.u1_code(c)
    core_r = mb._u1code["core"]
    ok(hasattr(core_r, "_jio") == has_jio and mb._u1code["caps"].get("journal"),
       "multiACE %s (%s _jio) : journal reconnu" % (ref, "avec" if has_jio else "sans"))
    o5 = mb.u1_prepare(c, full, "real.gcode", "slicer", PREFS, mb._signature(mb.u1_report(c, full, "real.gcode")[1]))
    t5 = text(o5)
    ok(mb._RESTORE["ok"] is True and t5.rstrip("\n").splitlines()[-1].startswith("; multiACE original: sha1="),
       "multiACE %s : fichier préparé avec ses marques" % ref)
    ok(strip_marks(t5) == plain, "multiACE %s : marques retirées, même G-code qu'une préparation sans journal" % ref)
    ok(mb._u1code["pp"].restore_original_to_file(o5, back)[0] and text(back) == FULL,
       "multiACE %s : export d'OrcaSlicer retrouvé à l'identique" % ref)
use("main"); mb.u1_code(c)

# ---------------------------------------------------------------- 5. option « Fichiers restaurables » (Options)
st = mb.load_settings()
ok(st["restore_marks"] is True and "restore_marks" in mb.SETUP_OPTS and "restore_marks" not in mb.SETUP_KEYS,
   "option cochée par défaut, dans les Options, sans rouvrir la fenêtre de départ toute seule")
ok(mb._SETUP.data()["opts"].get("restore_marks") is True and 'opt("restore_marks",' in mb.DEPART_PAGE, "case présente dans la fenêtre Options")
st["restore_marks"] = False; mb.save_settings(st)
ok(mb.load_settings()["restore_marks"] is False and mb._SETUP.data()["opts"]["restore_marks"] is False, "case décochée : réglage gardé")
o4 = mb.u1_prepare(c, full, "real.gcode", "slicer", PREFS, mb._signature(mb.u1_report(c, full, "real.gcode")[1]))
ok(mb._RESTORE["ok"] is None and "; multiACE original:" not in text(o4) and text(o4) == plain,
   "case décochée : pas de marques, même fichier qu'avant (multiACE 1.99)")
st["restore_marks"] = True; mb.save_settings(st)
for lg, start in (("en", "Restorable files"), ("de", "Wiederherstellbare Dateien"), ("zh", "可还原的文件")):
    mb._LANG["v"] = lg
    ok(mb.tr(OPT := "Fichiers restaurables (multiACE 1.99 et plus)").startswith(start), "option traduite (%s) : %s" % (lg, mb.tr(OPT)))
mb._LANG["v"] = "fr"
print("ÉCHECS : 0")
